from __future__ import annotations

import ast
from pathlib import Path

from .analyzer import Finding, analyze_file
from .scanner import scan_python_files


def analyze_folder(folder: str | Path) -> list[Finding]:
    root = Path(folder)
    findings: list[Finding] = []

    for file_path in scan_python_files(root):
        try:
            findings.extend(analyze_file(file_path))
        except (SyntaxError, UnicodeError) as error:
            findings.append(
                Finding(
                    file=str(file_path),
                    line=getattr(error, "lineno", 0) or 0,
                    rule_id="syntax-error",
                    problem=f"The file could not be parsed: {error}",
                    severity="ERROR",
                    suggested_level="ERROR",
                    suggested_fix="Fix the Python syntax error before scanning the file.",
                )
            )

    return sorted(findings, key=lambda finding: (finding.file, finding.line, finding.rule_id))


def finding_to_dict(finding: Finding) -> dict[str, str | int]:
    return {
        "file": finding.file,
        "line": finding.line,
        "rule_id": finding.rule_id,
        "problem": finding.problem,
        "severity": finding.severity,
        "suggested_level": finding.suggested_level,
        "suggested_fix": finding.suggested_fix,
    }
