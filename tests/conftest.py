import pytest

import contract_data
from tprm.standard import IDS


@pytest.fixture(scope="session")
def data():
    return contract_data.generate()


def perfect_answers(texts, key):
    """What a reviewer who makes no mistakes would return, built from the answer key."""
    out = {}
    for cid, t in key.items():
        checks = []
        for r in IDS:
            c = t["checks"][r]
            kind = {"override": "met"}.get(c["mode"], c["mode"])
            quote = ""
            if c["status"] != "missing":
                wording = contract_data.BANK[r][1][kind][c["wording"]]
                quote = max(wording.split("{countries}"), key=len).strip()
            checks.append({"id": r, "status": c["status"], "clause": c["clause"] if quote else "", "quote": quote,
                           "reason": "", "confidence": "high"})
        out[cid] = {"contract_id": cid, "fields": dict(t["fields"]), "checks": checks}
    return out


@pytest.fixture()
def perfect(data):
    texts, key, _ = data
    return perfect_answers(texts, key)
