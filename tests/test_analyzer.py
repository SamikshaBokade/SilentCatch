from silentcatch.analyzer import analyze_file, build_code_preview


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


def test_parser_error_does_not_count_as_logging(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def load():
    try:
        risky()
    except Exception:
        parser.error('bad input')
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["except-no-log"]


def test_logger_object_assignment_counts_as_logging(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """import logging
audit = logging.getLogger(__name__)
try:
    risky()
except Exception:
    audit.exception('failed')
""",
        encoding="utf-8",
    )

    assert analyze_file(source) == []


def test_except_path_must_log_or_reraise_on_every_path(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def load():
    try:
        risky()
    except Exception:
        if retry:
            logger.exception('failed')
        else:
            pass
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["except-no-log"]


def test_except_path_is_safe_when_every_branch_logs_or_reraises(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def load():
    try:
        risky()
    except Exception:
        if retry:
            logger.exception('failed')
        else:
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


def test_password_length_is_not_a_secret(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        "logger.info('password_length=%s', password_length)\n",
        encoding="utf-8",
    )

    assert analyze_file(source) == []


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


def test_secret_variables_do_not_leak_between_functions(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def first():
    password = get_password()
    auth = password

def second():
    logger.info(auth)
""",
        encoding="utf-8",
    )

    assert analyze_file(source) == []


def test_secret_passed_to_print_is_reported(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        "password = get_password()\nprint(password)\n",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == [
        "print-instead-of-log",
        "secret-in-print",
    ]


def test_code_preview_at_first_and_last_line(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        "print('one')\nprint('two')\nprint('three')\nprint('four')\nprint('five')\n",
        encoding="utf-8",
    )

    first = build_code_preview(source.read_text(encoding="utf-8"), 1)
    last = build_code_preview(source.read_text(encoding="utf-8"), 5)

    assert [line.number for line in first] == [1, 2, 3, 4]
    assert first[0].is_problem
    assert [line.number for line in last] == [2, 3, 4, 5]
    assert last[-1].is_problem


def test_finding_records_function_name(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text("def load():\n    print('status')\n", encoding="utf-8")

    findings = analyze_file(source)

    assert findings[0].function_name == "load"


def test_http_response_without_status_check_is_reported(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def fetch():
    try:
        response = requests.get('https://example.com', timeout=5)
    except requests.RequestException:
        logger.exception('request failed')
""",
        encoding="utf-8",
    )

    findings = analyze_file(source)

    assert [finding.rule_id for finding in findings] == ["http-status-unchecked"]


def test_http_response_with_raise_for_status_is_not_reported(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def fetch():
    try:
        response = requests.get('https://example.com', timeout=5)
        response.raise_for_status()
    except requests.RequestException:
        logger.exception('request failed')
""",
        encoding="utf-8",
    )

    assert analyze_file(source) == []


def test_http_response_with_status_code_check_is_not_reported(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """def fetch():
    try:
        response = requests.get('https://example.com', timeout=5)
        if response.status_code >= 400:
            handle_error()
    except requests.RequestException:
        logger.exception('request failed')
""",
        encoding="utf-8",
    )

    assert analyze_file(source) == []


def test_silentcatch_ignore_comment_suppresses_inline_finding(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        "print('status')  # silentcatch: ignore\n",
        encoding="utf-8",
    )

    assert analyze_file(source) == []


def test_silentcatch_ignore_comment_suppresses_next_line(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        "# silentcatch: ignore\nprint('status')\n",
        encoding="utf-8",
    )

    assert analyze_file(source) == []
