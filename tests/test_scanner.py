from silentcatch.scanner import scan_python_files


def test_scan_python_files_skips_excluded_paths(tmp_path):
    (tmp_path / "app.py").write_text("print('ok')", encoding="utf-8")
    (tmp_path / "venv" / "lib").mkdir(parents=True)
    (tmp_path / "venv" / "lib" / "ignored.py").write_text("", encoding="utf-8")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_app.py").write_text("", encoding="utf-8")
    (tmp_path / "generated_schema.py").write_text("", encoding="utf-8")

    assert scan_python_files(tmp_path) == [tmp_path / "app.py"]


def test_scan_python_files_raises_for_missing_folder(tmp_path):
    missing = tmp_path / "missing"

    try:
        scan_python_files(missing)
    except FileNotFoundError:
        pass
    else:
        raise AssertionError("Expected FileNotFoundError")
