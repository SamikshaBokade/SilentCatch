from pathlib import Path

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def test_app_theme_uses_requested_palette_and_reduced_motion():
    source = APP_PATH.read_text(encoding="utf-8")

    assert "--bg: #0D1117" in source
    assert "--panel: #161B22" in source
    assert "--lime: #B6FF3C" in source
    assert "--violet: #A78BFA" in source
    assert "--red: #FF5C7A" in source
    assert "--amber: #FFC857" in source
    assert "prefers-reduced-motion" in source
