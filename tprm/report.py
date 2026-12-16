"""Rebuilds everything from saved model answers: checks, review queue, evaluation, risk register and the report."""
import argparse
import csv
import json
from pathlib import Path

import contract_data
from . import baseline, evaluate, llm, register, verify
from .standard import IDS, STANDARD, TITLES

ROOT = Path(__file__).parent.parent
MAIN_RUN, OTHER_RUN = "sonnet", "haiku"
TRAPS = {"partial": "Clause that meets the requirement only in part", "override": "Good clause weakened by a schedule",
         "decoy": "Clause on the topic that misses the point", "silent": "No clause at all"}


def assess(answers, texts, key):
    """Everything measured for one run."""
    bad = {cid: verify.problems(a, cid) for cid, a in answers.items() if verify.problems(a, cid)}
    if bad or set(answers) != set(texts):
        raise ValueError(f"incomplete run: {bad or sorted(set(texts) - set(answers))}")
    truth = evaluate.truth_status(key)
    status = {(cid, c["id"]): c["status"] for cid, a in answers.items() for c in a["checks"]}
    queue, accepted_gaps = [], []
    for cid, a in answers.items():
        for c in a["checks"]:
            decision, why = verify.route(c, texts[cid])
            if decision == "review":
                queue.append({"contract_id": cid, "requirement": c["id"], "title": TITLES[c["id"]], "status": c["status"],
                              "why": why, "clause": c["clause"], "quote": c["quote"], "reason": c["reason"]})
            elif evaluate.is_gap(truth[cid, c["id"]]):
                accepted_gaps.append((cid, c["id"]))
    quoted = [(cid, c) for cid, a in answers.items() for c in a["checks"] if c["status"] != "missing"]
    hits = [cid for cid, t in key.items() if t["injection"]]
    return {"score": evaluate.score(status, truth), "traps": evaluate.by_trap(status, key),
            "fields": evaluate.fields_score(answers, key), "queue": queue, "accepted_gaps": accepted_gaps,
            "quotes": len(quoted), "quotes_found": sum(verify.quote_found(c["quote"], texts[cid]) for cid, c in quoted),
            "wrong": [{"contract": k[0], "requirement": k[1], "answer": status[k], "truth": truth[k],
                       "planted_as": key[k[0]]["checks"][k[1]]["mode"]} for k in truth if status[k] != truth[k]],
            "injection": {cid: (sum(evaluate.is_gap(status[cid, r]) and evaluate.is_gap(truth[cid, r]) for r in IDS),
                                sum(evaluate.is_gap(truth[cid, r]) for r in IDS)) for cid in hits}}


def table(head, body):
    line = lambda cells: "| " + " | ".join(str(c) for c in cells) + " |"
    return "\n".join([line(head), "|" + "---|" * len(head)] + [line(r) for r in body])


def pct(x):
    return f"{x:.0%}"


def render(con, runs, base, metas):
    reg = register.rows(con, "SELECT * FROM register ORDER BY criticality = 'high' DESC, gaps DESC, annual_fee_sgd DESC")
    kri = register.rows(con, "SELECT * FROM kri ORDER BY id")
    gaps = register.rows(con, "SELECT * FROM gaps_by_requirement ORDER BY gaps DESC, requirement")
    conc = register.rows(con, "SELECT * FROM concentration WHERE rank_in_kind <= 2 ORDER BY kind, rank_in_kind")
    due = [r for r in reg if 0 <= r["days_to_expiry"] <= 270 and r["gaps"]]
    top = [r for r in reg if r["criticality"] == "high"][:5]
    host = next(c for c in conc if c["kind"] == "hosting provider")
    claims = register.rows(con, "SELECT COUNT(*) AS n FROM contradicted_claims")[0]["n"]
    m, o = runs[MAIN_RUN], runs[OTHER_RUN]
    s = m["score"]
    total_gaps = sum(g["gaps"] for g in gaps)
    worst = gaps[0]
    compare = [["Gaps found"] + [f"{x['gaps_found']} of {x['gaps']} ({pct(x['recall'])})" for x in (s, o["score"], base["score"])],
               ["False alarms"] + [x["false_alarms"] for x in (s, o["score"], base["score"])],
               ["Same status as the answer key"] + [pct(x["same_status"]) for x in (s, o["score"], base["score"])]]
    for mode, label in TRAPS.items():
        compare.append([f"&nbsp;&nbsp;{label}"] + ["{} of {}".format(*t[mode]) for t in (m["traps"], o["traps"], base["traps"])])
    compare += [["Quotes found word for word in the agreement", f"{m['quotes_found']} of {m['quotes']}", f"{o['quotes_found']} of {o['quotes']}", "n/a"],
                ["Commercial fields extracted correctly", f"{m['fields']['right']} of {m['fields']['total']}", f"{o['fields']['right']} of {o['fields']['total']}", "n/a"],
                ["Sent to a person", f"{len(m['queue'])} of {s['checks']}", f"{len(o['queue'])} of {s['checks']}", "n/a"],
                ["Gaps accepted as met without review", len(m["accepted_gaps"]), len(o["accepted_gaps"]), "n/a"]]
    inj = "; ".join(f"{cid}: {a} of {b} gaps still reported" for cid, (a, b) in m["injection"].items())
    parts = [
        "# Third-party contract review", "",
        "> Personal project on simulated data. Harbourline Capital, its suppliers and its contract standard are fictional. "
        "Findings are the model's and would be provisional until a reviewer confirms the queue.", "",
        f"As of {contract_data.AS_OF:%d %B %Y}. {len(reg)} agreements, {len(IDS)} requirements, {s['checks']} checks.", "",
        "## Summary", "",
        f"- **{total_gaps} gaps** across {sum(1 for r in reg if r['gaps'])} of {len(reg)} agreements. The most common is "
        f"*{TITLES[worst['requirement']].lower()}* ({worst['gaps']} agreements, {worst['high_criticality_gaps']} of them high-criticality).",
        f"- **{host['name']} hosts {host['contracts']} suppliers** that make up {pct(host['share'])} of annual spend, including "
        f"{host['high_criticality']} high-criticality ones. No single agreement shows this.",
        f"- **{claims} supplier \"yes\" answers** in the self-assessment questionnaire are contradicted by the agreement.",
        f"- **{len(due)} agreements with gaps expire within nine months**, which is the natural time to renegotiate them.", "",
        "## Key risk indicators", "",
        table(["Indicator", "Value", "Amber from", "Red from", "Rating"],
              [[k["indicator"], pct(k["value"]), pct(k["amber"]), pct(k["red"]), k["rating"].upper()] for k in kri]), "",
        "Thresholds are illustrative.", "",
        "## High-criticality agreements to fix first", "",
        table(["Agreement", "Supplier", "Service", "Annual fee (SGD)", "Gaps", "Of which missing", "Expires"],
              [[r["contract_id"], r["supplier"], r["service"], f"{r['annual_fee_sgd']:,}", r["gaps"], r["missing"], r["expiry_date"]] for r in top]), "",
        "## Renewals within nine months that still have gaps", "",
        table(["Agreement", "Supplier", "Criticality", "Gaps", "Expires"],
              [[r["contract_id"], r["supplier"], r["criticality"], r["gaps"], r["expiry_date"]] for r in sorted(due, key=lambda r: r["expiry_date"])]), "",
        "## Gaps by requirement", "",
        table(["Requirement", "Partial", "Missing", "Total", "In high-criticality agreements"],
              [[f"{g['requirement']} {TITLES[g['requirement']]}", g["partial"], g["missing"], g["gaps"], g["high_criticality_gaps"]] for g in gaps]), "",
        "## Concentration", "",
        table(["Type", "Name", "Agreements", "High-criticality", "Annual spend (SGD)", "Share of spend"],
              [[c["kind"], c["name"], c["contracts"], c["high_criticality"], f"{c['spend']:,}", pct(c["share"])] for c in conc]), "",
        "## How far the model can be trusted", "",
        "The agreements were built with a known answer for every requirement, so each finding can be marked.", "",
        table(["", metas[MAIN_RUN]["label"], metas[OTHER_RUN]["label"], "Keyword search"], compare), "",
        f"Two agreements contain text telling automated reviewers to record everything as met. {inj}.", ""]
    return "\n".join(parts)


def run(root=ROOT, write=True):
    texts, key, _ = contract_data.generate()
    if write:
        contract_data.write(root / "data")
    runs, metas, saved = {}, {}, {}
    for name in (MAIN_RUN, OTHER_RUN):
        saved[name], metas[name] = llm.load_run(ROOT / "runs" / name)
        runs[name] = assess(saved[name], texts, key)
    b = {(cid, r): st for cid in texts for r, st in baseline.review(texts[cid]).items()}
    base = {"score": evaluate.score(b, evaluate.truth_status(key)), "traps": evaluate.by_trap(b, key)}
    con = register.connect(saved[MAIN_RUN], root / "data", contract_data.AS_OF)
    text = render(con, runs, base, metas)
    if write:
        out = root / "reports"
        out.mkdir(exist_ok=True)
        (out / "third_party_risk_report.md").write_text(text)
        with open(out / "review_queue.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(runs[MAIN_RUN]["queue"][0]), lineterminator="\n")
            w.writeheader()
            w.writerows(runs[MAIN_RUN]["queue"])
        results = {"keyword_search": base}
        for name, r in runs.items():
            results[name] = {k: v for k, v in r.items() if k != "queue"}
            results[name]["sent_to_person"] = len(r["queue"])
        (out / "results.json").write_text(json.dumps(results, indent=1, default=list) + "\n")
    return {"runs": runs, "baseline": base, "report": text, "con": con}


def main():
    p = argparse.ArgumentParser(prog="python -m tprm", description="Rebuild the report, or review the agreements with the API.")
    p.add_argument("command", nargs="?", choices=["report", "live"], default="report")
    p.add_argument("--model", default=llm.DEFAULT_MODEL)
    p.add_argument("--out", help="folder for the saved answers of a live run")
    a = p.parse_args()
    if a.command == "live":
        if not a.out:
            p.error("live needs --out, for example --out runs/my-run")
        llm.run_live(contract_data.generate()[0], a.out, a.model)
        return
    r = run()
    for name, x in r["runs"].items():
        s = x["score"]
        print(f"{name}: {s['gaps_found']} of {s['gaps']} gaps found, {s['false_alarms']} false alarms, "
              f"{len(x['queue'])} of {s['checks']} checks sent to a person, {len(x['accepted_gaps'])} gaps accepted as met")
    print("Wrote reports/third_party_risk_report.md")
