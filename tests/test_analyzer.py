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


def test_math_log_is_not_treated_as_logging(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def calculate():
    try:
        math.log(2)
    except Exception:
        pass
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["except-no-log"]


def test_bare_reraise_is_not_reported(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def load():
    try:
        risky()
    except Exception:
        raise
""",
        encoding="utf-8",
    )

    assert analyze_file(source) == []


def test_max_tokens_is_not_a_secret_but_password_subscript_is(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """logger.info("max_tokens=%s", max_tokens)
logger.error("password=%s", data["password"])
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["secret-in-log"]


def test_masked_password_is_not_flagged(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        "logger.info('password=%s', mask(password))\n",
        encoding="utf-8",
    )

    assert analyze_file(source) == []


def test_indirect_secret_variable_is_flagged(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """password = get_password()
message = f"{password}"
logger.info(message)
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["secret-in-log"]
