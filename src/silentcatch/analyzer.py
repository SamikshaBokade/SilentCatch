from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    file: str
    line: int
    rule_id: str
    problem: str
    severity: str
    suggested_level: str
    suggested_fix: str


LOG_METHODS = {
    "critical",
    "debug",
    "error",
    "exception",
    "info",
    "log",
    "warning",
    "warn",
}

SECRET_WORDS = ("password", "passwd", "secret", "token", "api_key", "apikey", "credential")


def _call_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = _call_name(node.value)
        return f"{prefix}.{node.attr}" if prefix else node.attr
    return ""


def _is_log_call(node: ast.AST) -> bool:
    return isinstance(node, ast.Call) and _call_name(node.func).split(".")[-1] in LOG_METHODS


def _is_api_db_call(node: ast.AST) -> bool:
    if not isinstance(node, ast.Call):
        return False

    name = _call_name(node.func).lower()
    api_names = ("requests.", "httpx.", "urllib.", "aiohttp.")
    if name.startswith(api_names):
        return True

    parts = name.split(".")
    db_objects = {"cursor", "db", "database", "session", "connection", "conn", "engine"}
    db_methods = {"execute", "query", "commit", "connect"}
    return len(parts) >= 2 and parts[-2] in db_objects and parts[-1] in db_methods


def _contains_log_call(node: ast.AST) -> bool:
    return any(_is_log_call(child) for child in ast.walk(node))


def _message_text(node: ast.AST) -> str:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value.lower()
    if isinstance(node, ast.JoinedStr):
        return "".join(
            part.value.lower()
            for part in node.values
            if isinstance(part, ast.Constant) and isinstance(part.value, str)
        )
    return ""


def _contains_secret_reference(node: ast.AST) -> bool:
    for child in ast.walk(node):
        if isinstance(child, ast.Name) and any(word in child.id.lower() for word in SECRET_WORDS):
            return True
        if isinstance(child, ast.Attribute) and any(word in child.attr.lower() for word in SECRET_WORDS):
            return True
    return False


class _RuleVisitor(ast.NodeVisitor):
    def __init__(self, file_name: str) -> None:
        self.file_name = file_name
        self.findings: list[Finding] = []
        self.logged_messages: dict[str, int] = {}

    def _add(
        self,
        node: ast.AST,
        rule_id: str,
        problem: str,
        severity: str,
        level: str,
        fix: str,
    ) -> None:
        self.findings.append(
            Finding(
                file=self.file_name,
                line=getattr(node, "lineno", 0),
                rule_id=rule_id,
                problem=problem,
                severity=severity,
                suggested_level=level,
                suggested_fix=fix,
            )
        )

    def visit_Try(self, node: ast.Try) -> None:
        for handler in node.handlers:
            if not _contains_log_call(handler):
                self._add(
                    handler,
                    "except-no-log",
                    "An exception handler does not log the error.",
                    "ERROR",
                    "ERROR",
                    "Log the exception with logger.exception() and include useful context.",
                )

                for statement in node.body:
                    for child in ast.walk(statement):
                        if _is_api_db_call(child):
                            self._add(
                                child,
                                "api-db-no-error-log",
                                "An API or database call has no error logging.",
                                "ERROR",
                                "ERROR",
                                "Wrap the call in error handling and log the exception with context.",
                            )
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        name = _call_name(node.func)
        if name == "print":
            self._add(
                node,
                "print-instead-of-log",
                "print() is used instead of a logging call.",
                "WARNING",
                "INFO",
                "Replace print() with a logger method and choose a level for the message.",
            )

        if _is_log_call(node):
            message = _message_text(node.args[0]) if node.args else ""
            if message:
                previous_line = self.logged_messages.get(message)
                if previous_line is not None:
                    self._add(
                        node,
                        "duplicate-log-message",
                        f"The log message was already used on line {previous_line}.",
                        "WARNING",
                        "WARNING",
                        "Reuse a constant or make the messages distinct and useful.",
                    )
                else:
                    self.logged_messages[message] = node.lineno

            if _contains_secret_reference(node):
                self._add(
                    node,
                    "secret-in-log",
                    "A secret or token reference may be written to the log.",
                    "ERROR",
                    "ERROR",
                    "Remove secrets from logs and log a safe identifier or masked value.",
                )

        self.generic_visit(node)


def analyze_file(path: str | Path) -> list[Finding]:
    file_path = Path(path)
    source = file_path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(file_path))
    visitor = _RuleVisitor(str(file_path))
    visitor.visit(tree)
    return sorted(visitor.findings, key=lambda finding: (finding.line, finding.rule_id))
