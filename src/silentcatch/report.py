from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from .analyzer import (
    Finding,
    analyze_file,
    build_code_preview,
    get_ignored_lines,
)
from .config import SilentCatchConfig, load_config
from .explanations import get_rule_explanation
from .scanner import scan_python_files
from .security import mask_secrets


def analyze_folder(
    folder: str | Path,
    *,
    relative_paths: bool = False,
    config: SilentCatchConfig | None = None,
) -> list[Finding]:
    root = Path(folder)
    config = config or load_config(root)
    findings: list[Finding] = []

    for file_path in scan_python_files(root):
        display_file = (
            file_path.relative_to(root).as_posix() if relative_paths else str(file_path)
        )
        try:
            findings.extend(
                replace(finding, file=display_file)
                for finding in analyze_file(file_path, config=config)
            )
        except (SyntaxError, UnicodeError) as error:  # silentcatch: ignore
            line = getattr(error, "lineno", 0) or 0
            try:
                source = file_path.read_text(encoding="utf-8-sig")
            except UnicodeError:  # silentcatch: ignore
                source = ""
            if line in get_ignored_lines(source):
                continue
            if "syntax-error" not in config.enabled_rules:
                continue
            findings.append(
                Finding(
                    file=display_file,
                    line=line,
                    rule_id="syntax-error",
                    problem=f"The file could not be parsed: {error}",
                    severity="ERROR",
                    suggested_level="ERROR",
                    suggested_fix=(
                        "Fix the Python syntax error before scanning the file."
                    ),
                    confidence="High",
                    function_name="<unknown>",
                    code_preview=build_code_preview(source, line),
                )
            )

    return sorted(
        findings, key=lambda finding: (finding.file, finding.line, finding.rule_id)
    )


def finding_to_dict(finding: Finding) -> dict[str, object]:
    explanation = get_rule_explanation(finding.rule_id)
    return {
        "file": finding.file,
        "line": finding.line,
        "function_name": finding.function_name,
        "rule_id": finding.rule_id,
        "problem": finding.problem,
        "severity": finding.severity,
        "suggested_level": finding.suggested_level,
        "suggested_fix": finding.suggested_fix,
        "confidence": finding.confidence,
        "code_preview": [
            {
                "line": line.number,
                "code": mask_secrets(line.text),
                "is_problem": line.is_problem,
            }
            for line in finding.code_preview
        ],
        "title": explanation.title,
        "explanation": explanation.why_it_matters,
        "fix": list(explanation.how_to_fix),
        "example": {
            "before": explanation.example_before,
            "after": explanation.example_after,
        },
    }


def report_to_sarif(findings: list[Finding]) -> dict[str, object]:
    rule_ids = sorted({finding.rule_id for finding in findings})
    rules = []
    for rule_id in rule_ids:
        explanation = get_rule_explanation(rule_id)
        rules.append(
            {
                "id": rule_id,
                "name": explanation.title,
                "shortDescription": {"text": explanation.title},
                "help": {
                    "text": (
                        f"{explanation.why_it_matters}\n\n"
                        f"{' '.join(explanation.how_to_fix)}"
                    )
                },
            }
        )

    results = [
        {
            "ruleId": finding.rule_id,
            "level": "error" if finding.severity == "ERROR" else "warning",
            "message": {"text": finding.problem},
            "locations": [
                {
                    "physicalLocation": {
                        "artifactLocation": {"uri": finding.file.replace("\\", "/")},
                        "region": {"startLine": finding.line},
                    }
                }
            ],
            "properties": {
                "confidence": finding.confidence,
                "function": finding.function_name,
            },
        }
        for finding in findings
    ]
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "SilentCatch",
                        "rules": rules,
                    }
                },
                "results": results,
            }
        ],
    }
