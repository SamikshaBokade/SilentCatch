import pytest

from silentcatch.analyzer import CodeLine, Finding
from silentcatch.llm import build_prompt, redact_secrets


def test_prompt_contains_only_finding_metadata():
    finding = Finding(
        file="secret_project.py",
        line=10,
        rule_id="secret-in-log",
        problem="A secret may be written to the log.",
        severity="ERROR",
        suggested_level="ERROR",
        suggested_fix="Remove the secret from the log.",
        code_preview=(CodeLine(1, "private_source = 'do not send'", True),),
    )

    prompt = build_prompt(finding)

    assert "secret_project.py" not in prompt
    assert "private_source" not in prompt
    assert "Rule: secret-in-log" in prompt
    assert "A secret may be written" in prompt


def test_redact_secrets_masks_assignments():
    assert redact_secrets("token=abc123 password: hunter2") == "[REDACTED] [REDACTED]"


def test_explain_finding_wraps_network_errors(monkeypatch):
    from silentcatch import llm

    finding = Finding(
        file="sample.py",
        line=1,
        rule_id="except-no-log",
        problem="An exception is not logged.",
        severity="ERROR",
        suggested_level="ERROR",
        suggested_fix="Log the exception.",
    )

    def fail_request(*args, **kwargs):
        raise OSError("offline")

    monkeypatch.setattr(llm.urllib.request, "urlopen", fail_request)

    with pytest.raises(RuntimeError, match="Check the API key and internet connection"):
        llm.explain_finding(finding, api_key="test-key")
