from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).parents[1] / "app.py"


def test_demo_scan_persists_when_severity_filter_changes():
    app = AppTest.from_file(APP_PATH).run()

    app.button[2].click().run()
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
    app.button[2].click().run()
    app.checkbox[0].check().run()

    assert [button.label for button in app.button].count("Explain this issue") == 5
