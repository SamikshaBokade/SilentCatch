from __future__ import annotations

import argparse
import json
from pathlib import Path

from .report import analyze_folder, finding_to_dict


def _format_text(findings: list) -> str:
    if not findings:
        return "No logging issues found."

    lines = []
    for finding in findings:
        lines.append(
            f"{finding.file}:{finding.line} [{finding.severity}] {finding.problem} "
            f"Suggested level: {finding.suggested_level}. {finding.suggested_fix}"
        )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="silentcatch",
        description="Scan Python files for logging problems without running the code.",
    )
    parser.add_argument("folder", help="Local folder to scan")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--output", help="Optional report file path")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        findings = analyze_folder(args.folder)
    except (FileNotFoundError, NotADirectoryError) as error:
        print(f"Error: {error}")
        return 2

    if args.format == "json":
        output = json.dumps(
            [finding_to_dict(finding) for finding in findings], indent=2
        )
    else:
        output = _format_text(findings)

    if args.output:
        Path(args.output).write_text(output + "\n", encoding="utf-8")
    else:
        print(output)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
