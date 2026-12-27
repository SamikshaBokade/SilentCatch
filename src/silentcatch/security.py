from __future__ import annotations

import re

SECRET_ASSIGNMENT_PATTERN = re.compile(
    r"(?i)(\b(?:password|passwd|secret|token|api[_-]?key|credential(?:s)?)"
    r"\b\s*[:=]\s*)([^,\n;]+)"
)


def mask_secrets(text: str) -> str:
    return SECRET_ASSIGNMENT_PATTERN.sub(
        lambda match: f"{match.group(1)}[REDACTED]",
        text,
    )
