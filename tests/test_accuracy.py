from scripts.accuracy import CaseResult, calculate_metrics, load_case_results


def test_accuracy_dataset_has_tuning_and_held_out_cases():
    results = load_case_results()

    assert len(results) == 45
    assert len([result for result in results if result.split == "tuning"]) == 35
    assert len([result for result in results if result.split == "held_out"]) == 10


def test_accuracy_metrics_count_tp_tn_fp_and_fn():
    metrics = calculate_metrics(
        [
            CaseResult(
                split="tuning",
                file="caught.py",
                expected=frozenset({"except-no-log"}),
                actual=frozenset({"except-no-log"}),
            ),
            CaseResult(
                split="tuning",
                file="correct.py",
                expected=frozenset(),
                actual=frozenset(),
            ),
            CaseResult(
                split="tuning",
                file="missed.py",
                expected=frozenset({"secret-in-log"}),
                actual=frozenset(),
            ),
            CaseResult(
                split="tuning",
                file="alarm.py",
                expected=frozenset(),
                actual=frozenset({"print-instead-of-log"}),
            ),
        ]
    )

    assert metrics.true_positives == 1
    assert metrics.true_negatives == 1
    assert metrics.false_negatives == 1
    assert metrics.false_positives == 1
    assert metrics.precision == 0.5
    assert metrics.recall == 0.5
    assert metrics.accuracy == 0.5
