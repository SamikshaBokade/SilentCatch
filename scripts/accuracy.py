from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path

from silentcatch.analyzer import analyze_file

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "accuracy_dataset"


@dataclass(frozen=True)
class CaseResult:
    split: str
    file: str
    expected: frozenset[str]
    actual: frozenset[str]


@dataclass(frozen=True)
class Metrics:
    cases: int
    true_positives: int
    true_negatives: int
    false_positives: int
    false_negatives: int
    precision: float
    recall: float
    accuracy: float
    misses: tuple[str, ...]
    false_alarms: tuple[str, ...]


def load_case_results(dataset: Path = DATASET) -> list[CaseResult]:
    results: list[CaseResult] = []
    with (dataset / "labels.csv").open(encoding="utf-8", newline="") as labels_file:
        rows = csv.DictReader(labels_file)
        for row in rows:
            expected = (
                frozenset()
                if row["expected_rules"] == "none"
                else frozenset(row["expected_rules"].split("|"))
            )
            source = dataset / row["split"] / row["file"]
            try:
                actual = frozenset(finding.rule_id for finding in analyze_file(source))
            except SyntaxError:
                actual = frozenset({"syntax-error"})

            results.append(
                CaseResult(
                    split=row["split"],
                    file=row["file"],
                    expected=expected,
                    actual=actual,
                )
            )
    return results


def calculate_metrics(results: list[CaseResult]) -> Metrics:
    true_positives = 0
    true_negatives = 0
    false_positives = 0
    false_negatives = 0
    misses: list[str] = []
    false_alarms: list[str] = []

    for result in results:
        missed = result.expected - result.actual
        alarmed = result.actual - result.expected
        true_positives += len(result.expected & result.actual)
        false_negatives += len(missed)
        false_positives += len(alarmed)

        if not result.expected and not result.actual:
            true_negatives += 1

        misses.extend(
            f"{result.split}/{result.file}:{rule_id}" for rule_id in sorted(missed)
        )
        false_alarms.extend(
            f"{result.split}/{result.file}:{rule_id}" for rule_id in sorted(alarmed)
        )

    predicted = true_positives + false_positives
    relevant = true_positives + false_negatives
    total = true_positives + true_negatives + false_positives + false_negatives
    return Metrics(
        cases=len(results),
        true_positives=true_positives,
        true_negatives=true_negatives,
        false_positives=false_positives,
        false_negatives=false_negatives,
        precision=true_positives / predicted if predicted else 1.0,
        recall=true_positives / relevant if relevant else 1.0,
        accuracy=(true_positives + true_negatives) / total if total else 1.0,
        misses=tuple(misses),
        false_alarms=tuple(false_alarms),
    )


def metrics_to_dict(metrics: Metrics) -> dict[str, object]:
    return {
        "cases": metrics.cases,
        "true_positives": metrics.true_positives,
        "true_negatives": metrics.true_negatives,
        "false_positives": metrics.false_positives,
        "false_negatives": metrics.false_negatives,
        "precision": round(metrics.precision, 4),
        "recall": round(metrics.recall, 4),
        "accuracy": round(metrics.accuracy, 4),
        "misses": list(metrics.misses),
        "false_alarms": list(metrics.false_alarms),
    }


def build_report(results: list[CaseResult]) -> dict[str, object]:
    tuning = [result for result in results if result.split == "tuning"]
    held_out = [result for result in results if result.split == "held_out"]
    return {
        "tuning": metrics_to_dict(calculate_metrics(tuning)),
        "held_out": metrics_to_dict(calculate_metrics(held_out)),
        "combined": metrics_to_dict(calculate_metrics(results)),
    }


def print_report(report: dict[str, object]) -> None:
    print("SilentCatch accuracy baseline")
    for name in ("tuning", "held_out", "combined"):
        metrics = report[name]
        print(
            f"\n{name}: cases={metrics['cases']} "
            f"precision={metrics['precision']:.4f} "
            f"recall={metrics['recall']:.4f} "
            f"accuracy={metrics['accuracy']:.4f}"
        )
        print(f"  Misses: {', '.join(metrics['misses']) or 'none'}")
        print(f"  False alarms: {', '.join(metrics['false_alarms']) or 'none'}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, default=DATASET)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)

    report = build_report(load_case_results(args.dataset))
    print_report(report)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(report, indent=2) + "\n",
            encoding="utf-8",
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
