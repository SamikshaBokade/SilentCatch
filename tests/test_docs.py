import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_manual_test_cases_have_twenty_blank_results():
    with (ROOT / "docs" / "test-cases.csv").open(
        encoding="utf-8",
        newline="",
    ) as cases_file:
        rows = list(csv.DictReader(cases_file))

    assert len(rows) == 20
    assert all(row["actual_result"] == "" for row in rows)
    assert all(row["status"] == "" for row in rows)
