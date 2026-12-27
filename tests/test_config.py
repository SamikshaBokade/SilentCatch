import json

import pytest

from silentcatch.analyzer import analyze_file
from silentcatch.config import SilentCatchConfig, load_config
from silentcatch.report import analyze_folder


def test_config_file_can_disable_a_rule(tmp_path):
    (tmp_path / ".silentcatch.json").write_text(
        json.dumps({"rules": {"except-no-log": False}}),
        encoding="utf-8",
    )
    (tmp_path / "sample.py").write_text(
        "try:\n    risky()\nexcept Exception:\n    pass\n",
        encoding="utf-8",
    )

    assert analyze_folder(tmp_path) == []


def test_config_can_name_a_custom_logger(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """try:
    risky()
except Exception:
    audit.exception('failed')
""",
        encoding="utf-8",
    )
    config = SilentCatchConfig(custom_loggers=frozenset({"audit"}))

    assert analyze_file(source, config=config) == []


def test_config_can_name_a_custom_wrapper(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        """try:
    risky()
except Exception:
    custom_log('failed')
""",
        encoding="utf-8",
    )
    config = SilentCatchConfig(custom_wrappers=frozenset({"custom_log"}))

    assert analyze_file(source, config=config) == []


def test_config_file_loads_custom_logger_and_wrapper_names(tmp_path):
    (tmp_path / ".silentcatch.json").write_text(
        json.dumps(
            {
                "custom_loggers": ["audit"],
                "custom_wrappers": ["custom_log"],
            }
        ),
        encoding="utf-8",
    )

    config = load_config(tmp_path)

    assert config.custom_loggers == frozenset({"audit"})
    assert config.custom_wrappers == frozenset({"custom_log"})


def test_config_rejects_unknown_rule(tmp_path):
    (tmp_path / ".silentcatch.json").write_text(
        json.dumps({"rules": {"unknown-rule": False}}),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Unknown rule"):
        load_config(tmp_path)
