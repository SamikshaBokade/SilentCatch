from silentcatch.analyzer import Finding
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
    )

    prompt = build_prompt(finding)

    assert "secret_project.py" not in prompt
    assert "Rule: secret-in-log" in prompt
    assert "A secret may be written" in prompt


def test_redact_secrets_masks_assignments():
    assert redact_secrets("token=abc123 password: hunter2") == "[REDACTED] [REDACTED]"
