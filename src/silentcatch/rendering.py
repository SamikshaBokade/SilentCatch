from __future__ import annotations

from html import escape

from .analyzer import Finding


def code_preview_html(finding: Finding) -> str:
    rows = []
    for line in finding.code_preview:
        problem_class = "problem-line" if line.is_problem else ""
        problem_style = (
            "background:#3c2f00; border-left:3px solid #b7ff4a;"
            if line.is_problem
            else ""
        )
        rows.append(
            '<div class="code-line '
            f'{problem_class}" style="display:flex; white-space:pre; '
            f'{problem_style}">'
            '<span style="width:3em; padding-right:0.75em; '
            'text-align:right; color:#888;">'
            f"{escape(str(line.number))}</span>"
            f"<code>{escape(line.text)}</code></div>"
        )

    return (
        '<div class="code-preview" '
        'style="font-family:monospace; background:#171717; '
        'border:1px solid #333; padding:0.5em;">' + "".join(rows) + "</div>"
    )
