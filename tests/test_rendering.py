from silentcatch.analyzer import CodeLine, Finding
from silentcatch.rendering import code_preview_html


def test_code_preview_html_escapes_code_and_highlights_problem():
    finding = Finding(
        file="sample.py",
        line=1,
        rule_id="print-instead-of-log",
        problem="print() is used.",
        severity="WARNING",
        suggested_level="INFO",
        suggested_fix="Use logging.",
        code_preview=(CodeLine(1, '<script>alert("x")</script>', True),),
    )

    rendered = code_preview_html(finding)

    assert "<script>" not in rendered
    assert "&lt;script&gt;" in rendered
    assert "problem-line" in rendered
    assert "#b7ff4a" in rendered
