from silentcatch.report import analyze_folder, finding_to_dict


def test_analyze_folder_returns_findings_and_syntax_error(tmp_path):
    (tmp_path / "bad.py").write_text("try:\n    pass\nexcept Exception:\n    pass\n", encoding="utf-8")
    (tmp_path / "syntax.py").write_text("def broken(:\n    pass\n", encoding="utf-8")

    findings = analyze_folder(tmp_path)

    assert [finding.rule_id for finding in findings] == ["except-no-log", "syntax-error"]
    assert finding_to_dict(findings[0])["file"] == str(tmp_path / "bad.py")
