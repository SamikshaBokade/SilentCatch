from silentcatch.analyzer import analyze_file


def test_analyzer_finds_unlogged_exception_and_print(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def load():
    try:
        risky()
    except Exception:
        pass

print('status')
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == [
        "except-no-log",
        "print-instead-of-log",
    ]


def test_analyzer_finds_secret_in_log_and_duplicate_message(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """logger.info('request failed')
logger.warning('request failed')
logger.error('token=%s', token)
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == [
        "duplicate-log-message",
        "secret-in-log",
    ]
