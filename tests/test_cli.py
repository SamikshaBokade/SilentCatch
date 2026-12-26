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
