import json

from silentcatch.cli import main


def test_cli_outputs_json_report(tmp_path, capsys):
    (tmp_path / "sample.py").write_text(
        "try:\n    pass\nexcept Exception:\n    pass\n",
        encoding="utf-8",
    )

    assert main([str(tmp_path), "--format", "json"]) == 0

    report = json.loads(capsys.readouterr().out)
    assert report[0]["rule_id"] == "except-no-log"


def test_cli_returns_error_for_missing_folder(tmp_path, capsys):
    missing = tmp_path / "missing"

    assert main([str(missing)]) == 2
    assert "does not exist" in capsys.readouterr().out


def test_cli_returns_error_for_invalid_config(tmp_path, capsys):
    (tmp_path / ".silentcatch.json").write_text("{", encoding="utf-8")

    assert main([str(tmp_path)]) == 2
    assert "Could not read" in capsys.readouterr().out


def test_cli_outputs_sarif_report(tmp_path, capsys):
    (tmp_path / "sample.py").write_text(
        "try:\n    pass\nexcept Exception:\n    pass\n",
        encoding="utf-8",
    )

    assert main([str(tmp_path), "--format", "sarif"]) == 0

    report = json.loads(capsys.readouterr().out)
    assert report["version"] == "2.1.0"
    assert report["runs"][0]["results"][0]["ruleId"] == "except-no-log"


def test_cli_fails_on_serious_finding(tmp_path, capsys):
    (tmp_path / "sample.py").write_text(
        "try:\n    pass\nexcept Exception:\n    pass\n",
        encoding="utf-8",
    )

    assert main([str(tmp_path), "--fail-on-serious"]) == 1
    assert "An exception handler" in capsys.readouterr().out
