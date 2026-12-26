from silentcatch.analyzer import analyze_file


def test_analyzer_finds_api_call_without_error_log(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def fetch():
    try:
        requests.get('https://example.com')
    except requests.RequestException:
        pass
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert "api-db-no-error-log" in [finding.rule_id for finding in findings]


def test_analyzer_finds_database_call_without_error_log(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def query():
    try:
        cursor.execute('SELECT 1')
    except Exception:
        pass
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert "api-db-no-error-log" in [finding.rule_id for finding in findings]


def test_analyzer_finds_api_call_without_try(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text("requests.get('https://example.com')\n", encoding="utf-8")

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["api-db-no-error-log"]
