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
    source.write_text(
        "requests.get('https://example.com', timeout=5)\n",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["api-db-no-error-log"]


def test_analyzer_finds_api_call_in_try_finally_without_except(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def fetch():
    try:
        requests.get('https://example.com', timeout=5)
    finally:
        cleanup()
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["api-db-no-error-log"]


def test_analyzer_finds_session_alias_call_without_error_log(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """session = requests.Session()
session.get('https://example.com', timeout=5)
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["api-db-no-error-log"]


def test_analyzer_finds_requests_import_alias_call(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """import requests as r
r.get('https://example.com', timeout=5)
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["api-db-no-error-log"]


def test_analyzer_finds_direct_requests_import_call(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """from requests import get
get('https://example.com', timeout=5)
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["api-db-no-error-log"]


def test_requests_call_without_timeout_is_reported(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def fetch():
    try:
        requests.get('https://example.com')
    except requests.RequestException:
        logger.exception('request failed')
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["requests-no-timeout"]


def test_requests_import_alias_without_timeout_is_reported(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """import requests as r
try:
    r.get('https://example.com')
except r.RequestException:
    logger.exception('request failed')
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["requests-no-timeout"]


def test_direct_requests_import_without_timeout_is_reported(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """from requests import get
try:
    get('https://example.com')
except requests.RequestException:
    logger.exception('request failed')
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["requests-no-timeout"]


def test_requests_call_with_timeout_is_not_reported(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def fetch():
    try:
        requests.get('https://example.com', timeout=5)
    except requests.RequestException:
        logger.exception('request failed')
""",
        encoding="utf-8",
    )

    assert analyze_file(source) == []


def test_requests_call_with_timeout_none_is_reported(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def fetch():
    try:
        requests.get('https://example.com', timeout=None)
    except requests.RequestException:
        logger.exception('request failed')
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["requests-no-timeout"]


def test_requests_session_call_without_timeout_is_reported(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def fetch():
    session = requests.Session()
    try:
        session.get('https://example.com')
    except requests.RequestException:
        logger.exception('request failed')
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["requests-no-timeout"]


def test_bare_reraise_does_not_flag_session_api_call(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """session = requests.Session()
try:
    session.get('https://example.com', timeout=5)
except requests.RequestException:
    raise
""",
        encoding="utf-8",
    )

    assert analyze_file(source) == []


def test_session_alias_does_not_leak_between_functions(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def first():
    session = requests.Session()

def second():
    session.get('https://example.com', timeout=5)
""",
        encoding="utf-8",
    )

    assert analyze_file(source) == []


def test_warnings_warn_is_not_treated_as_logging(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def load():
    try:
        risky()
    except Exception:
        warnings.warn('careful')
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["except-no-log"]
