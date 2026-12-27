from __future__ import annotations

from .analyzer import Finding


def finding_key(finding: Finding) -> str:
    return f"{finding.file}:{finding.line}:{finding.rule_id}:{finding.problem}"


def matches_search(finding: Finding, query: str) -> bool:
    if not query:
        return True
    searchable = " ".join(
        (
            finding.file,
            str(finding.line),
            finding.function_name,
            finding.rule_id,
            finding.problem,
        )
    ).lower()
    return query.lower() in searchable


def filter_findings(
    findings: list[Finding],
    *,
    severities: set[str],
    rule_ids: set[str],
    query: str,
    hidden_findings: set[str],
    show_hidden: bool,
) -> list[Finding]:
    return [
        finding
        for finding in findings
        if finding.severity in severities
        and finding.rule_id in rule_ids
        and matches_search(finding, query)
        and (show_hidden or finding_key(finding) not in hidden_findings)
    ]
