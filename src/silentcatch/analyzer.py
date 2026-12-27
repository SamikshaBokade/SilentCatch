from __future__ import annotations

import ast
import io
import re
import tokenize
from dataclasses import dataclass, replace
from pathlib import Path

from .config import RULE_IDS as RULE_IDS
from .config import SilentCatchConfig
from .security import mask_secrets


@dataclass(frozen=True)
class CodeLine:
    number: int
    text: str
    is_problem: bool


@dataclass(frozen=True)
class Finding:
    file: str
    line: int
    rule_id: str
    problem: str
    severity: str
    suggested_level: str
    suggested_fix: str
    confidence: str = "Medium"
    function_name: str = "<module>"
    code_preview: tuple[CodeLine, ...] = ()


RULE_CONFIDENCE = {
    "api-db-no-error-log": "Medium",
    "duplicate-log-message": "Low",
    "except-no-log": "Medium",
    "http-status-unchecked": "Medium",
    "print-instead-of-log": "Medium",
    "requests-no-timeout": "Medium",
    "secret-in-log": "High",
    "secret-in-print": "High",
    "syntax-error": "High",
}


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

KNOWN_LOGGER_NAMES = {"log", "logger"}
MASK_METHODS = {"mask", "masked", "redact", "sanitize", "anonymize", "hide"}
SESSION_CONSTRUCTORS = {"session", "client", "clientsession"}
API_METHODS = {"get", "post", "put", "patch", "delete", "request", "head", "options"}
IGNORE_PATTERN = re.compile(r"#\s*silentcatch\s*:\s*ignore\b", re.IGNORECASE)


def _call_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Call):
        return _call_name(node.func)
    if isinstance(node, ast.Attribute):
        prefix = _call_name(node.value)
        return f"{prefix}.{node.attr}" if prefix else node.attr
    return ""


def _canonical_name(name: str, aliases: dict[str, str]) -> str:
    if name in aliases:
        return aliases[name]
    parts = name.split(".")
    if parts[0] in aliases:
        return ".".join((aliases[parts[0]], *parts[1:]))
    return name


def _is_log_call(
    node: ast.AST,
    logger_variables: set[str] | None = None,
    import_aliases: dict[str, str] | None = None,
    custom_wrappers: set[str] | None = None,
) -> bool:
    if not isinstance(node, ast.Call):
        return False
    name = _canonical_name(
        _call_name(node.func),
        import_aliases or {},
    )
    lower_name = name.lower()
    if lower_name in {"math.log", "warnings.warn"}:
        return False

    parts = lower_name.split(".")
    if parts[-1] in (custom_wrappers or set()):
        return True
    if parts[-1] not in LOG_METHODS:
        return False

    prefix = ".".join(parts[:-1])
    if prefix == "logging":
        return True

    known_logger_names = logger_variables or set()
    if prefix in known_logger_names or prefix.split(".")[0] in known_logger_names:
        return True
    return prefix.split(".")[-1] in KNOWN_LOGGER_NAMES


def _is_session_constructor_call(
    node: ast.AST,
    import_aliases: dict[str, str] | None = None,
) -> bool:
    if not isinstance(node, ast.Call):
        return False
    name = _canonical_name(
        _call_name(node.func),
        import_aliases or {},
    )
    return name.lower().split(".")[-1] in SESSION_CONSTRUCTORS


def _is_logger_constructor_call(
    node: ast.AST,
    import_aliases: dict[str, str] | None = None,
) -> bool:
    if not isinstance(node, ast.Call):
        return False
    name = _canonical_name(
        _call_name(node.func),
        import_aliases or {},
    )
    return name.lower() == "logging.getlogger"


def _is_api_db_call(
    node: ast.AST,
    session_aliases: set[str] | None = None,
    import_aliases: dict[str, str] | None = None,
) -> bool:
    if not isinstance(node, ast.Call):
        return False

    name = _canonical_name(
        _call_name(node.func),
        import_aliases or {},
    ).lower()
    if _is_session_constructor_call(node, import_aliases):
        return False

    api_names = ("requests.", "httpx.", "urllib.", "aiohttp.")
    if name.startswith(api_names):
        return True

    parts = name.split(".")
    if (
        session_aliases
        and len(parts) >= 2
        and parts[-2] in session_aliases
        and parts[-1] in API_METHODS
    ):
        return True

    db_objects = {"cursor", "db", "database", "session", "connection", "conn", "engine"}
    db_methods = {"execute", "query", "commit", "connect"}
    return len(parts) >= 2 and parts[-2] in db_objects and parts[-1] in db_methods


def _is_requests_call(
    node: ast.AST,
    session_aliases: set[str] | None = None,
    import_aliases: dict[str, str] | None = None,
) -> bool:
    if not isinstance(node, ast.Call):
        return False

    name = _canonical_name(
        _call_name(node.func),
        import_aliases or {},
    ).lower()
    parts = name.split(".")
    if name.startswith("requests.") and parts[-1] in API_METHODS:
        return True
    return bool(
        session_aliases
        and len(parts) >= 2
        and parts[-2] in session_aliases
        and parts[-1] in API_METHODS
    )


def _has_timeout(node: ast.Call) -> bool:
    for keyword in node.keywords:
        if keyword.arg == "timeout":
            return not (
                isinstance(keyword.value, ast.Constant) and keyword.value.value is None
            )
    return False


def get_ignored_lines(source: str) -> set[int]:
    ignored_lines: set[int] = set()
    try:
        tokens = tokenize.generate_tokens(io.StringIO(source).readline)
        for token in tokens:
            if token.type != tokenize.COMMENT:
                continue
            if not IGNORE_PATTERN.search(token.string):
                continue

            line_number = token.start[0]
            ignored_lines.add(line_number)
            if token.string.strip().lower() == "# silentcatch: ignore":
                ignored_lines.add(line_number + 1)
    except (IndentationError, tokenize.TokenError):  # silentcatch: ignore
        pass
    return ignored_lines


def _contains_log_call(
    node: ast.AST,
    logger_variables: set[str] | None = None,
    import_aliases: dict[str, str] | None = None,
) -> bool:
    return any(
        _is_log_call(child, logger_variables, import_aliases)
        for child in ast.walk(node)
    )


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


def _is_secret_identifier(name: str) -> bool:
    normalized = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", name).lower()
    parts = tuple(part for part in re.split(r"[^a-z0-9]+", normalized) if part)
    if normalized in {"apikey", "api_key"}:
        return True
    if not parts:
        return False
    if parts[-1] in {
        "password",
        "passwd",
        "secret",
        "credential",
        "credentials",
        "token",
    }:
        return True
    return "api" in parts and "key" in parts


def _is_mask_call(node: ast.Call) -> bool:
    method = _call_name(node.func).lower().split(".")[-1]
    return method in MASK_METHODS or method.startswith(
        ("mask_", "redact_", "sanitize_")
    )


class _SecretReferenceVisitor(ast.NodeVisitor):
    def __init__(self, secret_variables: set[str]) -> None:
        self.secret_variables = secret_variables
        self.found = False

    def visit_Call(self, node: ast.Call) -> None:
        if not _is_mask_call(node):
            self.generic_visit(node)

    def visit_Name(self, node: ast.Name) -> None:
        if node.id in self.secret_variables or _is_secret_identifier(node.id):
            self.found = True

    def visit_Attribute(self, node: ast.Attribute) -> None:
        if _is_secret_identifier(node.attr):
            self.found = True
        self.generic_visit(node)

    def visit_Subscript(self, node: ast.Subscript) -> None:
        if (
            isinstance(node.slice, ast.Constant)
            and isinstance(node.slice.value, str)
            and _is_secret_identifier(node.slice.value)
        ):
            self.found = True
        self.generic_visit(node)


def _contains_secret_reference(
    node: ast.AST,
    secret_variables: set[str] | None = None,
) -> bool:
    visitor = _SecretReferenceVisitor(secret_variables or set())
    visitor.visit(node)
    return visitor.found


def _sequence_guarantees_log_or_reraise(
    statements: list[ast.stmt],
    logger_variables: set[str],
    import_aliases: dict[str, str],
    custom_wrappers: set[str],
) -> bool:
    for statement in statements:
        if isinstance(statement, ast.Raise):
            return True
        if (
            isinstance(statement, ast.Expr)
            and isinstance(statement.value, ast.Call)
            and _is_log_call(
                statement.value,
                logger_variables,
                import_aliases,
                custom_wrappers,
            )
        ):
            return True
        if isinstance(statement, ast.If):
            if (
                statement.orelse
                and _sequence_guarantees_log_or_reraise(
                    statement.body,
                    logger_variables,
                    import_aliases,
                    custom_wrappers,
                )
                and _sequence_guarantees_log_or_reraise(
                    statement.orelse,
                    logger_variables,
                    import_aliases,
                    custom_wrappers,
                )
            ):
                return True
        if isinstance(statement, ast.Try):
            if _sequence_guarantees_log_or_reraise(
                statement.body,
                logger_variables,
                import_aliases,
                custom_wrappers,
            ) and all(
                _sequence_guarantees_log_or_reraise(
                    handler.body,
                    logger_variables,
                    import_aliases,
                    custom_wrappers,
                )
                for handler in statement.handlers
            ):
                return True
    return False


def _handler_has_logging_on_every_path(
    handler: ast.ExceptHandler,
    logger_variables: set[str],
    import_aliases: dict[str, str],
    custom_wrappers: set[str],
) -> bool:
    return _sequence_guarantees_log_or_reraise(
        handler.body,
        logger_variables,
        import_aliases,
        custom_wrappers,
    )


class _RuleVisitor(ast.NodeVisitor):
    def __init__(
        self,
        file_name: str,
        ignored_lines: set[int] | None = None,
        config: SilentCatchConfig | None = None,
    ) -> None:
        config = config or SilentCatchConfig()
        self.file_name = file_name
        self.findings: list[Finding] = []
        self.logged_messages: dict[str, int] = {}
        self._try_api_calls: set[int] = set()
        self._reported_api_calls: set[int] = set()
        self._module_secret_variables: set[str] = set()
        self._secret_variables = self._module_secret_variables
        self._module_session_aliases: set[str] = set()
        self._session_aliases = self._module_session_aliases
        self._module_logger_variables = set(KNOWN_LOGGER_NAMES) | set(
            config.custom_loggers
        )
        self._logger_variables = self._module_logger_variables
        self._module_import_aliases: dict[str, str] = {}
        self._import_aliases = self._module_import_aliases
        self._function_stack: list[str] = []
        self._ignored_lines = ignored_lines or set()
        self._enabled_rules = config.enabled_rules
        self._custom_wrappers = set(config.custom_wrappers)
        self._http_responses: dict[str, ast.Call] = {}
        self._checked_http_responses: set[str] = set()

    def _add(
        self,
        node: ast.AST,
        rule_id: str,
        problem: str,
        severity: str,
        level: str,
        fix: str,
    ) -> None:
        if rule_id not in self._enabled_rules:
            return
        if getattr(node, "lineno", 0) in self._ignored_lines:
            return
        self.findings.append(
            Finding(
                file=self.file_name,
                line=getattr(node, "lineno", 0),
                rule_id=rule_id,
                problem=problem,
                severity=severity,
                suggested_level=level,
                suggested_fix=fix,
                confidence=RULE_CONFIDENCE.get(rule_id, "Medium"),
                function_name=".".join(self._function_stack) or "<module>",
            )
        )

    def _add_api_db_finding(self, node: ast.Call) -> None:
        if id(node) in self._reported_api_calls:
            return
        self._reported_api_calls.add(id(node))
        self._add(
            node,
            "api-db-no-error-log",
            "An API or database call has no error logging.",
            "ERROR",
            "ERROR",
            "Wrap the call in error handling and log the exception with context.",
        )

    def _record_target_names(self, targets: list[ast.expr], value: ast.AST) -> None:
        if _contains_secret_reference(value, self._secret_variables):
            for target in targets:
                if isinstance(target, ast.Name):
                    self._secret_variables.add(target.id)
                elif isinstance(target, (ast.List, ast.Tuple)):
                    self._record_target_names(list(target.elts), value)

    def _record_import_alias(self, local_name: str, canonical_name: str) -> None:
        self._import_aliases[local_name] = canonical_name
        if not self._function_stack:
            self._module_import_aliases[local_name] = canonical_name

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            if alias.name in {"logging", "requests"}:
                local_name = alias.asname or alias.name
                self._record_import_alias(local_name, alias.name)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.module not in {"logging", "requests"}:
            return
        for alias in node.names:
            local_name = alias.asname or alias.name
            self._record_import_alias(
                local_name,
                f"{node.module}.{alias.name}",
            )

    def _record_logger_target(self, targets: list[ast.expr], value: ast.AST) -> None:
        if not _is_logger_constructor_call(value, self._import_aliases):
            return
        for target in targets:
            if isinstance(target, ast.Name):
                self._logger_variables.add(target.id)

    def _record_session_target(
        self,
        targets: list[ast.expr],
        value: ast.AST,
    ) -> None:
        if not _is_session_constructor_call(value, self._import_aliases):
            return
        for target in targets:
            if isinstance(target, ast.Name):
                self._session_aliases.add(target.id)

    def _record_http_response(
        self,
        targets: list[ast.expr],
        value: ast.AST,
    ) -> None:
        if not _is_requests_call(
            value,
            self._session_aliases,
            self._import_aliases,
        ):
            return
        for target in targets:
            if isinstance(target, ast.Name):
                self._http_responses[target.id] = value

    def _flush_http_responses(self) -> None:
        for variable, call in self._http_responses.items():
            if variable in self._checked_http_responses:
                continue
            self._add(
                call,
                "http-status-unchecked",
                "An HTTP response status is never checked.",
                "WARNING",
                "WARNING",
                "Call raise_for_status() or check response.status_code.",
            )

    def visit_Assign(self, node: ast.Assign) -> None:
        self._record_target_names(node.targets, node.value)
        self._record_http_response(node.targets, node.value)
        self._record_logger_target(node.targets, node.value)
        self._record_session_target(node.targets, node.value)
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        if node.value is not None:
            self._record_target_names([node.target], node.value)
            self._record_http_response([node.target], node.value)
            self._record_logger_target([node.target], node.value)
            self._record_session_target([node.target], node.value)
        self.generic_visit(node)

    def _visit_function(self, node: ast.AST) -> None:
        previous_secret_variables = self._secret_variables
        previous_session_aliases = self._session_aliases
        previous_logger_variables = self._logger_variables
        previous_import_aliases = self._import_aliases
        previous_http_responses = self._http_responses
        previous_checked_http_responses = self._checked_http_responses
        self._secret_variables = set(self._module_secret_variables)
        self._session_aliases = set(self._module_session_aliases)
        self._logger_variables = set(self._module_logger_variables)
        self._import_aliases = dict(self._module_import_aliases)
        self._http_responses = {}
        self._checked_http_responses = set()
        function_name = getattr(node, "name", "")
        self._function_stack.append(function_name)
        try:
            self.generic_visit(node)
        finally:
            self._flush_http_responses()
            self._function_stack.pop()
            self._secret_variables = previous_secret_variables
            self._session_aliases = previous_session_aliases
            self._logger_variables = previous_logger_variables
            self._import_aliases = previous_import_aliases
            self._http_responses = previous_http_responses
            self._checked_http_responses = previous_checked_http_responses

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._visit_function(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._visit_function(node)

    def visit_Try(self, node: ast.Try) -> None:
        api_calls = [
            child
            for statement in node.body
            for child in ast.walk(statement)
            if _is_api_db_call(
                child,
                self._session_aliases,
                self._import_aliases,
            )
        ]
        self._try_api_calls.update(id(call) for call in api_calls)

        if not node.handlers:
            for call in api_calls:
                self._add_api_db_finding(call)

        for handler in node.handlers:
            if not _handler_has_logging_on_every_path(
                handler,
                self._logger_variables,
                self._import_aliases,
                self._custom_wrappers,
            ):
                self._add(
                    handler,
                    "except-no-log",
                    "An exception handler does not log the error.",
                    "ERROR",
                    "ERROR",
                    "Log the exception with logger.exception() and include "
                    "useful context.",
                )

            if not _handler_has_logging_on_every_path(
                handler,
                self._logger_variables,
                self._import_aliases,
                self._custom_wrappers,
            ):
                for call in api_calls:
                    self._add_api_db_finding(call)
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        name = _call_name(node.func)
        if _is_requests_call(
            node,
            self._session_aliases,
            self._import_aliases,
        ) and not _has_timeout(node):
            self._add(
                node,
                "requests-no-timeout",
                "A requests call has no timeout.",
                "WARNING",
                "WARNING",
                "Set timeout to a positive number or a clear timeout policy.",
            )

        if (
            isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id in self._http_responses
            and node.func.attr == "raise_for_status"
        ):
            self._checked_http_responses.add(node.func.value.id)

        if name == "print":
            self._add(
                node,
                "print-instead-of-log",
                "print() is used instead of a logging call.",
                "WARNING",
                "INFO",
                "Replace print() with a logger method and choose a level "
                "for the message.",
            )
            if _contains_secret_reference(node, self._secret_variables):
                self._add(
                    node,
                    "secret-in-print",
                    "A secret or token reference may be written to standard output.",
                    "ERROR",
                    "ERROR",
                    "Remove secrets from print() and log a safe identifier "
                    "or masked value.",
                )

        if (
            _is_api_db_call(
                node,
                self._session_aliases,
                self._import_aliases,
            )
            and id(node) not in self._try_api_calls
        ):
            self._add_api_db_finding(node)

        if _is_log_call(
            node,
            self._logger_variables,
            self._import_aliases,
            self._custom_wrappers,
        ):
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

            if _contains_secret_reference(node, self._secret_variables):
                self._add(
                    node,
                    "secret-in-log",
                    "A secret or token reference may be written to the log.",
                    "ERROR",
                    "ERROR",
                    "Remove secrets from logs and log a safe identifier "
                    "or masked value.",
                )

        self.generic_visit(node)

    def visit_Attribute(self, node: ast.Attribute) -> None:
        if (
            isinstance(node.value, ast.Name)
            and node.value.id in self._http_responses
            and node.attr in {"ok", "status", "status_code"}
        ):
            self._checked_http_responses.add(node.value.id)
        self.generic_visit(node)


def analyze_file(
    path: str | Path,
    *,
    config: SilentCatchConfig | None = None,
) -> list[Finding]:
    file_path = Path(path)
    source = file_path.read_text(encoding="utf-8-sig")
    tree = ast.parse(source, filename=str(file_path))
    visitor = _RuleVisitor(
        str(file_path),
        get_ignored_lines(source),
        config=config,
    )
    visitor.visit(tree)
    visitor._flush_http_responses()
    findings = [
        replace(
            finding,
            code_preview=build_code_preview(source, finding.line),
        )
        for finding in visitor.findings
    ]
    return sorted(findings, key=lambda finding: (finding.line, finding.rule_id))


def build_code_preview(
    source: str,
    problem_line: int,
    *,
    context_lines: int = 3,
) -> tuple[CodeLine, ...]:
    lines = source.splitlines()
    if problem_line <= 0 or problem_line > len(lines):
        return ()

    start = max(1, problem_line - context_lines)
    end = min(len(lines), problem_line + context_lines)
    return tuple(
        CodeLine(
            number=line_number,
            text=mask_secrets(lines[line_number - 1]),
            is_problem=line_number == problem_line,
        )
        for line_number in range(start, end + 1)
    )
