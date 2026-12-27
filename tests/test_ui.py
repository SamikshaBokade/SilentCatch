from silentcatch.analyzer import Finding
from silentcatch.ui import filter_findings, finding_key, matches_search


def make_finding(rule_id="except-no-log", problem="An exception is not logged"):
    return Finding(
        file="sample.py",
        line=10,
        rule_id=rule_id,
        problem=problem,
        severity="ERROR",
        suggested_level="ERROR",
        suggested_fix="Log the exception.",
    )


def test_finding_key_is_stable():
    finding = make_finding()

    assert finding_key(finding) == (
        "sample.py:10:except-no-log:An exception is not logged"
    )


def test_search_matches_file_rule_function_and_problem():
    finding = make_finding()

    assert matches_search(finding, "sample")
    assert matches_search(finding, "except-no-log")
    assert matches_search(finding, "exception")
    assert not matches_search(finding, "secret")


def test_filter_findings_applies_severity_rule_search_and_hidden():
    finding = make_finding()
    hidden = finding_key(finding)

    assert (
        filter_findings(
            [finding],
            severities={"ERROR"},
            rule_ids={"except-no-log"},
            query="sample",
            hidden_findings={hidden},
            show_hidden=False,
        )
        == []
    )
    assert filter_findings(
        [finding],
        severities={"ERROR"},
        rule_ids={"except-no-log"},
        query="sample",
        hidden_findings={hidden},
        show_hidden=True,
    ) == [finding]
