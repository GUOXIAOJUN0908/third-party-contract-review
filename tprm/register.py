"""Loads the findings into SQLite and runs the register, concentration and KRI queries."""
import csv
import sqlite3
from pathlib import Path

SQL = Path(__file__).parent / "sql" / "register.sql"


def connect(answers, data, as_of):
    con = sqlite3.connect(":memory:")
    con.row_factory = sqlite3.Row
    con.executescript("""
        CREATE TABLE settings (as_of TEXT);
        CREATE TABLE fields (contract_id TEXT PRIMARY KEY, supplier TEXT, supplier_group TEXT, annual_fee_sgd INTEGER,
                             start_date TEXT, expiry_date TEXT, hosting_provider TEXT);
        CREATE TABLE findings (contract_id TEXT, requirement TEXT, status TEXT, PRIMARY KEY (contract_id, requirement));
        CREATE TABLE tiers (contract_id TEXT PRIMARY KEY, service TEXT, criticality TEXT);
        CREATE TABLE questionnaire (contract_id TEXT, requirement TEXT, supplier_says TEXT);""")
    con.execute("INSERT INTO settings VALUES (?)", [as_of.isoformat()])
    names = ["supplier", "supplier_group", "annual_fee_sgd", "start_date", "expiry_date", "hosting_provider"]
    con.executemany("INSERT INTO fields VALUES (?,?,?,?,?,?,?)",
                    [[cid] + [a["fields"][n] for n in names] for cid, a in answers.items()])
    con.executemany("INSERT INTO findings VALUES (?,?,?)",
                    [(cid, c["id"], c["status"]) for cid, a in answers.items() for c in a["checks"]])
    for table, name in [("tiers", "supplier_tiers.csv"), ("questionnaire", "supplier_questionnaire.csv")]:
        with open(Path(data) / name) as f:
            con.executemany(f"INSERT INTO {table} VALUES (?,?,?)", list(csv.reader(f))[1:])
    con.executescript(SQL.read_text())
    return con


def rows(con, sql):
    return [dict(r) for r in con.execute(sql)]
