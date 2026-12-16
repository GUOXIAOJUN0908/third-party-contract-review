"""Compare a set of findings with the answer key."""
from .standard import IDS


def is_gap(status):
    return status != "met"


def score(status, truth):
    """status and truth map (contract, requirement) to a status. Gaps are the positive class."""
    keys = list(truth)
    tp = sum(is_gap(status[k]) and is_gap(truth[k]) for k in keys)
    fp = sum(is_gap(status[k]) and not is_gap(truth[k]) for k in keys)
    fn = sum(not is_gap(status[k]) and is_gap(truth[k]) for k in keys)
    return {"checks": len(keys), "gaps": tp + fn, "gaps_found": tp, "gaps_missed": fn, "false_alarms": fp,
            "recall": tp / (tp + fn), "precision": tp / (tp + fp) if tp + fp else 0.0,
            "same_status": sum(status[k] == truth[k] for k in keys) / len(keys)}


def by_trap(status, key):
    """Gaps found for each way a gap was planted."""
    out = {}
    for (cid, r), s in status.items():
        c = key[cid]["checks"][r]
        if is_gap(c["status"]):
            found, total = out.get(c["mode"], (0, 0))
            out[c["mode"]] = (found + is_gap(s), total + 1)
    return out


def fields_score(answers, key):
    """Share of commercial fields extracted exactly (dates and amounts compared as values, names ignoring case)."""
    right = total = 0
    wrong = []
    for cid, a in answers.items():
        for name, want in key[cid]["fields"].items():
            got = a["fields"].get(name)
            ok = str(got).strip().rstrip(".").lower() == str(want).rstrip(".").lower()
            right, total = right + ok, total + 1
            if not ok:
                wrong.append((cid, name, got, want))
    return {"right": right, "total": total, "wrong": wrong}


def truth_status(key):
    return {(cid, r): key[cid]["checks"][r]["status"] for cid in key for r in IDS}
