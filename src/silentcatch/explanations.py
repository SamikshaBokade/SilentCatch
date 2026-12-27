from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RuleExplanation:
    title: str
    why_it_matters: str
    how_to_fix: tuple[str, ...]
    example_before: str
    example_after: str


RULE_EXPLANATIONS = {
    "except-no-log": RuleExplanation(
        title="Silent exception",
        why_it_matters=(
            "The exception is caught but not recorded. This can hide a real "
            "failure and make production problems hard to diagnose."
        ),
        how_to_fix=(
            "Keep the exception handler.",
            "Call logger.exception() to record the traceback.",
            "Add useful context such as the operation or user ID.",
        ),
        example_before="""try:
    load_user()
except Exception:
    pass""",
        example_after="""try:
    load_user()
except Exception:
    logger.exception("Could not load the user")""",
    ),
    "http-status-unchecked": RuleExplanation(
        title="HTTP response status is unchecked",
        why_it_matters=(
            "A request can return an error status without raising an exception. "
            "If the status is never checked, the program may use an error page "
            "as if it were valid data."
        ),
        how_to_fix=(
            "Call response.raise_for_status() after the request.",
            "Or check response.status_code for the expected result.",
            "Handle the error path before reading response data.",
        ),
        example_before="response = requests.get(url, timeout=5)",
        example_after="""response = requests.get(url, timeout=5)
response.raise_for_status()""",
    ),
    "print-instead-of-log": RuleExplanation(
        title="Print used instead of logging",
        why_it_matters=(
            "print() sends text to standard output without levels or useful "
            "log metadata. It is harder to filter and can disappear in "
            "production."
        ),
        how_to_fix=(
            "Create a module logger.",
            "Replace print() with an appropriate logger method.",
            "Choose a level that matches the message.",
        ),
        example_before="print('Status ready')",
        example_after='logger.info("Status ready")',
    ),
    "requests-no-timeout": RuleExplanation(
        title="Requests call has no timeout",
        why_it_matters=(
            "A request without a timeout can wait forever when a server or "
            "network is unavailable. This can block a worker and slow down "
            "the whole application."
        ),
        how_to_fix=(
            "Add a timeout keyword to the request.",
            "Use a positive number or a project timeout policy.",
            "Handle timeout exceptions in the surrounding error handler.",
        ),
        example_before="requests.get(url)",
        example_after="requests.get(url, timeout=5)",
    ),
    "secret-in-log": RuleExplanation(
        title="Secret written to a log",
        why_it_matters=(
            "A secret in a log can be copied into files, dashboards, or alerts. "
            "Anyone who sees the log may be able to reuse it."
        ),
        how_to_fix=(
            "Remove the secret from the log message.",
            "Log a safe request ID or other non-secret context.",
            "Use a masking helper only if the masked value is still needed.",
        ),
        example_before='logger.error("token=%s", token)',
        example_after=(
            'logger.error("Authentication failed", extra={"request_id": request_id})'
        ),
    ),
    "secret-in-print": RuleExplanation(
        title="Secret printed to output",
        why_it_matters=(
            "Printing a secret exposes it in terminals, CI logs, and captured "
            "output. It can also be stored longer than expected."
        ),
        how_to_fix=(
            "Do not print the secret value.",
            "Print a safe status message instead.",
            "Use a logger with a suitable level when the event needs audit history.",
        ),
        example_before="print(password)",
        example_after='logger.error("Authentication failed")',
    ),
    "duplicate-log-message": RuleExplanation(
        title="Repeated log message",
        why_it_matters=(
            "The same message is logged more than once in the same file. "
            "Repeated text can make alerts noisy and hide which event is unique."
        ),
        how_to_fix=(
            "Use one clear message for the same event.",
            "Add distinct context when two events are genuinely different.",
            "Reuse a constant if the message is intentionally shared.",
        ),
        example_before="""logger.info("Request failed")
logger.warning("Request failed")""",
        example_after="""logger.info("Request failed")
logger.warning("Request retrying", extra={"attempt": attempt})""",
    ),
    "api-db-no-error-log": RuleExplanation(
        title="API or database call has no error log",
        why_it_matters=(
            "The call can fail, but the current handler does not record the "
            "failure. This makes network and database errors difficult to "
            "trace."
        ),
        how_to_fix=(
            "Catch the expected exception type.",
            "Log the exception with logger.exception().",
            "Add context about the API or database operation.",
        ),
        example_before="""try:
    requests.get(url)
except requests.RequestException:
    pass""",
        example_after="""try:
    requests.get(url)
except requests.RequestException:
    logger.exception("Request failed for %s", url)""",
    ),
    "syntax-error": RuleExplanation(
        title="Python syntax error",
        why_it_matters=(
            "Python cannot parse this file, so SilentCatch cannot safely inspect "
            "its rules. The file will also fail to run."
        ),
        how_to_fix=(
            "Open the reported line and nearby lines.",
            "Fix the missing or extra Python punctuation.",
            "Run the Python compiler or tests again.",
        ),
        example_before="def broken(:",
        example_after="def broken():",
    ),
}


def get_rule_explanation(rule_id: str) -> RuleExplanation:
    return RULE_EXPLANATIONS[rule_id]
