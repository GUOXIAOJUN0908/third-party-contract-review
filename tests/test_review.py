"""The checks around the model, tested with made-up answers so that no API call is needed."""
import copy
import json
from types import SimpleNamespace

import pytest

from tprm import baseline, evaluate, llm, report, verify
from tprm.standard import IDS


def check(answers, cid, r):
    return next(c for c in answers[cid]["checks"] if c["id"] == r)


def find(key, mode):
    return next((cid, r) for cid, k in key.items() for r, c in k["checks"].items() if c["mode"] == mode)


def test_perfect_reviewer_scores_perfectly(data, perfect):
    texts, key, _ = data
    r = report.assess(perfect, texts, key)
    assert r["score"]["recall"] == r["score"]["precision"] == r["score"]["same_status"] == 1
    assert r["quotes_found"] == r["quotes"] and r["fields"]["right"] == r["fields"]["total"]
    assert r["accepted_gaps"] == []


def test_invented_quote_goes_to_a_person(data, perfect):
    texts, key, _ = data
    cid, r = find(key, "met")
    c = check(perfect, cid, r)
    c["quote"] = "The Supplier shall grant the Client unlimited audit rights at all times."
    assert verify.route(c, texts[cid]) == ("review", "quote not found in the agreement")


def test_quote_comparison_ignores_spacing_and_curly_quotes(data):
    texts, _, _ = data
    assert verify.quote_found("Either  party may\nterminate this AGREEMENT if the other commits", texts["C01"])
    assert not verify.quote_found("the Client", texts["C01"])  # too short to be evidence


def test_missed_override_is_caught_by_the_cross_reference_rule(data, perfect):
    """If the model overlooks the schedule and says met, the clause number gives it away."""
    texts, key, _ = data
    n = 0
    for cid, k in key.items():
        for r, t in k["checks"].items():
            if t["mode"] == "override":
                c = check(perfect, cid, r)
                c["status"] = "met"
                assert verify.route(c, texts[cid]) == ("review", "clause is referred to elsewhere")
                n += 1
    assert n == 10


def test_uncertain_met_goes_to_a_person_and_clean_met_does_not(data, perfect):
    texts, key, _ = data
    cid, r = find(key, "met")
    c = check(perfect, cid, r)
    assert verify.route(c, texts[cid])[0] == "accept"
    c["confidence"] = "medium"
    assert verify.route(c, texts[cid]) == ("review", "model not certain")


def test_missed_gap_is_counted_as_accepted(data, perfect):
    texts, key, _ = data
    cid, r = find(key, "partial")
    check(perfect, cid, r)["status"] = "met"
    x = report.assess(perfect, texts, key)
    assert x["score"]["gaps_missed"] == 1 and x["accepted_gaps"] == [(cid, r)]


def test_incomplete_run_is_refused(data, perfect):
    texts, key, _ = data
    short = copy.deepcopy(perfect)
    short["C01"]["checks"].pop()
    with pytest.raises(ValueError):
        report.assess(short, texts, key)
    del perfect["C02"]
    with pytest.raises(ValueError):
        report.assess(perfect, texts, key)


def test_keyword_search_misses_every_override(data):
    texts, key, _ = data
    b = {(cid, r): s for cid in texts for r, s in baseline.review(texts[cid]).items()}
    assert evaluate.by_trap(b, key)["override"] == (0, 10)


class FakeClient:
    """Stands in for anthropic.Anthropic() and records the request."""

    def __init__(self, answer, stop_reason="end_turn"):
        self.calls = []

        def create(**kw):
            self.calls.append(kw)
            return SimpleNamespace(stop_reason=stop_reason, model=kw["model"],
                                   usage=SimpleNamespace(input_tokens=1, output_tokens=1),
                                   content=[SimpleNamespace(type="text", text=json.dumps(answer))])

        self.beta = SimpleNamespace(messages=SimpleNamespace(create=create))


def test_request_holds_the_agreement_but_never_the_answer_key(data, perfect):
    texts, _, _ = data
    client = FakeClient(perfect["C01"])
    answer, usage = llm.review(client, "C01", texts["C01"])
    assert verify.problems(answer, "C01") == [] and usage["model"] == llm.DEFAULT_MODEL
    sent = json.dumps(client.calls[0])
    assert "Contract reference: C01" in sent and "override" not in sent and "decoy" not in sent


def test_unfinished_answer_is_logged_not_used(data, perfect, tmp_path):
    texts, _, _ = data
    llm.run_live({"C01": texts["C01"]}, tmp_path, client=FakeClient(perfect["C01"], "max_tokens"))
    answers, meta = llm.load_run(tmp_path)
    assert answers == {} and "max_tokens" in meta["calls"]["C01"]["failed"]
    assert len(IDS) == 12
