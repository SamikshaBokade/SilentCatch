from silentcatch.analyzer import RULE_CONFIDENCE, RULE_IDS, CodeLine, Finding
from silentcatch.explanations import RULE_EXPLANATIONS
from silentcatch.report import analyze_folder, finding_to_dict, report_to_sarif


def test_analyze_folder_returns_findings_and_syntax_error(tmp_path):
    (tmp_path / "bad.py").write_text(
        "try:\n    pass\nexcept Exception:\n    pass\n", encoding="utf-8"
    )
    (tmp_path / "syntax.py").write_text("def broken(:\n    pass\n", encoding="utf-8")

    findings = analyze_folder(tmp_path)

    assert [finding.rule_id for finding in findings] == [
        "except-no-log",
        "syntax-error",
    ]
    assert finding_to_dict(findings[0])["file"] == str(tmp_path / "bad.py")


def test_analyze_file_accepts_utf8_bom(tmp_path):
    source = tmp_path / "bom.py"
    source.write_text("print('ok')\n", encoding="utf-8-sig")

    findings = analyze_folder(tmp_path)

    assert [finding.rule_id for finding in findings] == ["print-instead-of-log"]


def test_analyze_folder_can_return_relative_paths(tmp_path):
    source = tmp_path / "project" / "sample.py"
    source.parent.mkdir()
    source.write_text("print('ok')\n", encoding="utf-8")

    findings = analyze_folder(tmp_path, relative_paths=True)

    assert findings[0].file == "project/sample.py"


def test_every_rule_has_a_complete_explanation():
    assert set(RULE_IDS) == set(RULE_EXPLANATIONS)

    for explanation in RULE_EXPLANATIONS.values():
        assert explanation.title
        assert explanation.why_it_matters
        assert explanation.how_to_fix
        assert explanation.example_before
        assert explanation.example_after


def test_every_rule_has_a_confidence():
    assert set(RULE_IDS) == set(RULE_CONFIDENCE)
    assert set(RULE_CONFIDENCE.values()) == {"High", "Medium", "Low"}


def test_report_contains_explanation_fix_and_masked_preview():
    finding = Finding(
        file="sample.py",
        line=1,
        rule_id="except-no-log",
        problem="An exception is not logged.",
        severity="ERROR",
        suggested_level="ERROR",
        suggested_fix="Log the exception.",
        code_preview=(CodeLine(1, 'password = "hunter2"', False),),
    )

    report = finding_to_dict(finding)

    assert report["explanation"]
    assert report["fix"]
    assert report["example"]["before"]
    assert report["example"]["after"]
    assert "hunter2" not in str(report)
    assert "[REDACTED]" in report["code_preview"][0]["code"]
    assert report["confidence"] == "Medium"


def test_silentcatch_ignore_comment_suppresses_syntax_error(tmp_path):
    (tmp_path / "bad.py").write_text(
        "# silentcatch: ignore\ndef broken(:\n",
        encoding="utf-8",
    )

    assert analyze_folder(tmp_path) == []


def test_sarif_report_contains_rule_and_location():
    finding = Finding(
        file="sample.py",
        line=5,
        rule_id="except-no-log",
        problem="An exception is not logged.",
        severity="ERROR",
        suggested_level="ERROR",
        suggested_fix="Log the exception.",
        confidence="Medium",
        function_name="load",
    )

    sarif = report_to_sarif([finding])

    assert sarif["version"] == "2.1.0"
    assert sarif["runs"][0]["results"][0]["ruleId"] == "except-no-log"
    assert (
        sarif["runs"][0]["results"][0]["locations"][0]["physicalLocation"]["region"][
            "startLine"
        ]
        == 5
    )
