from __future__ import annotations

import json
import os
import re
import urllib.request

from .analyzer import Finding

OPENAI_CHAT_URL = "https://api.openai.com/v1/chat/completions"
SECRET_PATTERN = re.compile(
    r"(?i)(password|passwd|secret|token|api[_-]?key|credential)\s*[:=]\s*[^\s,;]+"
)


def redact_secrets(text: str) -> str:
    return SECRET_PATTERN.sub("[REDACTED]", text)


def build_prompt(finding: Finding) -> str:
    safe_details = redact_secrets(
        "\n".join(
            (
                f"Rule: {finding.rule_id}",
                f"Problem: {finding.problem}",
                f"Severity: {finding.severity}",
                f"Suggested level: {finding.suggested_level}",
                f"Rule fix: {finding.suggested_fix}",
            )
        )
    )
    return (
        "Explain this logging issue in simple terms and give a short Python fix. "
        "Do not ask for source code or invent project-specific details.\n\n"
        f"{safe_details}"
    )


def explain_finding(
    finding: Finding,
    api_key: str | None = None,
    model: str = "gpt-4o-mini",
) -> str:
    key = api_key or os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("Set OPENAI_API_KEY in .env or pass api_key explicitly.")

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "You explain logging findings clearly and safely.",
            },
            {"role": "user", "content": build_prompt(finding)},
        ],
        "temperature": 0,
    }
    request = urllib.request.Request(  # silentcatch: ignore
        OPENAI_CHAT_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]
    except (OSError, ValueError, KeyError, IndexError, TypeError) as error:
        raise RuntimeError(
            "The AI explanation could not be retrieved. Check the API key "
            "and internet connection."
        ) from error
