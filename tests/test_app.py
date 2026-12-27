from pathlib import Path

import streamlit as st
from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).parents[1] / "app.py"


def get_button(app, label):
    return next(button for button in app.button if button.label == label)


def test_demo_scan_persists_when_severity_filter_changes():
    app = AppTest.from_file(APP_PATH).run()

    app.radio[0].set_value("Demo").run()
    get_button(app, "Scan").click().run()
    assert [(metric.label, metric.value) for metric in app.metric] == [
        ("Findings", "5"),
        ("High", "3"),
        ("Warning", "2"),
    ]

    app.multiselect[0].set_value(["WARNING"]).run()
    assert [(metric.label, metric.value) for metric in app.metric] == [
        ("Findings", "2"),
        ("High", "0"),
        ("Warning", "2"),
    ]


def test_ai_explanation_buttons_are_per_issue():
    app = AppTest.from_file(APP_PATH).run()
    app.radio[0].set_value("Demo").run()
    get_button(app, "Scan").click().run()
    app.checkbox[1].check().run()

    assert [button.label for button in app.button].count("Explain this issue") == 5


def test_demo_scan_shows_relative_file_paths():
    app = AppTest.from_file(APP_PATH).run()

    app.radio[0].set_value("Demo").run()
    get_button(app, "Scan").click().run()

    assert app.dataframe[0].value["file"].tolist() == ["sample_project.py"] * 5


def test_sidebar_has_one_scan_button_and_main_tabs():
    app = AppTest.from_file(APP_PATH).run()

    assert [button.label for button in app.button] == ["❓ Help", "Scan"]
    assert app.radio[0].options == ["Demo", "ZIP", "Folder"]

    app.radio[0].set_value("Demo").run()
    get_button(app, "Scan").click().run()

    assert [tab.label for tab in app.tabs] == ["Overview", "Issues"]


def test_empty_folder_shows_clear_message(tmp_path):
    app = AppTest.from_file(APP_PATH).run()

    app.radio[0].set_value("Folder").run()
    app.text_input[1].set_value(str(tmp_path)).run()
    get_button(app, "Scan").click().run()

    assert "No issues found" in app.info[0].value


def test_missing_folder_shows_clear_error(tmp_path):
    app = AppTest.from_file(APP_PATH).run()
    missing = tmp_path / "missing"

    app.radio[0].set_value("Folder").run()
    app.text_input[1].set_value(str(missing)).run()
    get_button(app, "Scan").click().run()

    assert "does not exist" in app.error[0].value


def test_search_and_rule_filter_reduce_demo_findings():
    app = AppTest.from_file(APP_PATH).run()
    app.radio[0].set_value("Demo").run()
    get_button(app, "Scan").click().run()

    app.text_input[0].set_value("secret").run()
    assert app.metric[0].value == "1"

    app.text_input[0].set_value("").run()
    app.multiselect[1].set_value(["print-instead-of-log"]).run()
    assert app.metric[0].value == "1"


def test_hide_false_positive_removes_and_can_restore_finding():
    app = AppTest.from_file(APP_PATH).run()
    app.radio[0].set_value("Demo").run()
    get_button(app, "Scan").click().run()

    get_button(app, "Hide false positive").click().run()
    assert app.metric[0].value == "4"

    app.checkbox[0].check().run()
    assert app.metric[0].value == "5"


def test_help_opens_and_scan_results_stay_after_closing(monkeypatch):
    monkeypatch.setattr(st, "dialog", lambda *args, **kwargs: lambda fn: fn)
    app = AppTest.from_file(APP_PATH).run()
    app.radio[0].set_value("Demo").run()
    get_button(app, "Scan").click().run()

    assert app.metric[0].value == "5"

    get_button(app, "❓ Help").click().run()
    assert [tab.label for tab in app.tabs][:2] == ["User Manual", "FAQ"]
    assert app.metric[0].value == "5"

    get_button(app, "Close Help").click().run()
    assert app.metric[0].value == "5"
