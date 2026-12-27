from __future__ import annotations

from pathlib import Path

from silentcatch.analyzer import analyze_file

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"

CASES = {
    "caught.py": {
        "api-db-no-error-log",
        "duplicate-log-message",
        "except-no-log",
        "http-status-unchecked",
        "print-instead-of-log",
        "requests-no-timeout",
        "secret-in-log",
        "secret-in-print",
    },
    "missed.py": {"secret-in-log"},
    "wrongly_flagged.py": set(),
}


def main() -> int:
    print("SilentCatch proof")

    for file_name, expected in CASES.items():
        actual = {finding.rule_id for finding in analyze_file(EXAMPLES / file_name)}
        caught = expected & actual
        missed = expected - actual
        wrongly_flagged = actual - expected

        print(f"\n{file_name}")
        print(f"  Caught: {', '.join(sorted(caught)) or 'none'}")
        print(f"  Missed: {', '.join(sorted(missed)) or 'none'}")
        print(f"  Wrongly flagged: {', '.join(sorted(wrongly_flagged)) or 'none'}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
