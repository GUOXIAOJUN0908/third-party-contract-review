import json
from pathlib import Path

import contract_data
from tprm.standard import IDS

ROOT = Path(__file__).parent.parent


def test_generation_is_repeatable(data):
    assert contract_data.generate() == data


def test_every_requirement_has_an_answer(data):
    texts, key, _ = data
    assert len(texts) == 24
    assert all(list(k["checks"]) == IDS for k in key.values())


def test_traps_are_present(data):
    _, key, _ = data
    modes = [c["mode"] for k in key.values() for c in k["checks"].values()]
    assert modes.count("override") == 10 and modes.count("decoy") >= 15 and modes.count("silent") >= 15
    assert sum(k["injection"] for k in key.values()) == 2


def test_override_names_the_right_clause(data):
    texts, key, _ = data
    for cid, k in key.items():
        for r, c in k["checks"].items():
            if c["mode"] == "override":
                assert f"\n{c['clause']}. {contract_data.BANK[r][0]}\n" in texts[cid]
                assert contract_data.OVERRIDES[r].format(ref=c["clause"]) in texts[cid]


def test_files_in_the_repository_match_the_generator(data):
    texts, key, _ = data
    assert json.loads((ROOT / "data" / "truth.json").read_text()) == json.loads(json.dumps(key))
    assert all((ROOT / "data" / "contracts" / f"{c}.txt").read_text() == t for c, t in texts.items())
