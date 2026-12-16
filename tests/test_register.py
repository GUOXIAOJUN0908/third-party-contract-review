import contract_data
from tprm import register


def make(data, perfect, tmp_path):
    contract_data.write(tmp_path)
    return register.connect(perfect, tmp_path, contract_data.AS_OF)


def test_register_matches_the_answer_key(data, perfect, tmp_path):
    _, key, answers = data
    con = make(data, perfect, tmp_path)
    for row in register.rows(con, "SELECT * FROM register"):
        checks = key[row["contract_id"]]["checks"].values()
        assert row["gaps"] == sum(c["status"] != "met" for c in checks)
    expected = sum(a["supplier_says"] == "yes" and key[a["contract_id"]]["checks"][a["requirement"]]["status"] != "met" for a in answers)
    assert register.rows(con, "SELECT COUNT(*) AS n FROM contradicted_claims")[0]["n"] == expected


def test_concentration_adds_up(data, perfect, tmp_path):
    _, key, _ = data
    con = make(data, perfect, tmp_path)
    for kind, field in [("supplier group", "supplier_group"), ("hosting provider", "hosting_provider")]:
        got = register.rows(con, f"SELECT * FROM concentration WHERE kind = '{kind}'")
        assert abs(sum(r["share"] for r in got) - 1) < 1e-9
        spend = {}
        for k in key.values():
            spend[k["fields"][field]] = spend.get(k["fields"][field], 0) + k["fields"]["annual_fee_sgd"]
        assert {r["name"]: r["spend"] for r in got} == spend


def test_kri_ratings_follow_the_thresholds(data, perfect, tmp_path):
    for k in register.rows(make(data, perfect, tmp_path), "SELECT * FROM kri"):
        assert k["rating"] == ("red" if k["value"] >= k["red"] else "amber" if k["value"] >= k["amber"] else "green")
