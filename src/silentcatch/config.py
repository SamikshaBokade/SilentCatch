from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

CONFIG_FILE_NAME = ".silentcatch.json"

RULE_IDS = frozenset(
    {
        "api-db-no-error-log",
        "duplicate-log-message",
        "except-no-log",
        "http-status-unchecked",
        "print-instead-of-log",
        "requests-no-timeout",
        "secret-in-log",
        "secret-in-print",
        "syntax-error",
    }
)


@dataclass(frozen=True)
class SilentCatchConfig:
    enabled_rules: frozenset[str] = frozenset(RULE_IDS)
    custom_loggers: frozenset[str] = frozenset()
    custom_wrappers: frozenset[str] = frozenset()


def load_config(root: Path) -> SilentCatchConfig:
    config_file = root / CONFIG_FILE_NAME
    if not config_file.exists():
        return SilentCatchConfig()

    try:
        data = json.loads(config_file.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(f"Could not read {CONFIG_FILE_NAME}: {error}") from error

    if not isinstance(data, dict):
        raise ValueError(f"{CONFIG_FILE_NAME} must contain a JSON object.")

    rules_data = data.get("rules", {})
    if not isinstance(rules_data, dict):
        raise ValueError("'rules' must be a JSON object.")

    unknown_rules = set(rules_data) - set(RULE_IDS)
    if unknown_rules:
        raise ValueError(f"Unknown rule in config: {sorted(unknown_rules)[0]}")

    enabled_rules = set(RULE_IDS)
    for rule_id, enabled in rules_data.items():
        if not isinstance(enabled, bool):
            raise ValueError(f"Rule '{rule_id}' must be true or false.")
        if not enabled:
            enabled_rules.remove(rule_id)

    custom_loggers = _read_name_list(data, "custom_loggers")
    custom_wrappers = _read_name_list(data, "custom_wrappers")
    return SilentCatchConfig(
        enabled_rules=frozenset(enabled_rules),
        custom_loggers=frozenset(custom_loggers),
        custom_wrappers=frozenset(custom_wrappers),
    )


def _read_name_list(data: dict[str, object], key: str) -> list[str]:
    value = data.get(key, [])
    if not isinstance(value, list) or not all(
        isinstance(item, str) and item for item in value
    ):
        raise ValueError(f"'{key}' must be a list of non-empty strings.")
    return value
