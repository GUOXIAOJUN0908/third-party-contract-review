"""The published numbers come from the saved model answers."""
from pathlib import Path

from tprm import report

ROOT = Path(__file__).parent.parent


def test_saved_report_is_up_to_date():
    assert (ROOT / "reports" / "third_party_risk_report.md").read_text() == report.run(write=False)["report"]
