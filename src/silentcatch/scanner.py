from pathlib import Path

DEFAULT_EXCLUDED_DIRS = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "env",
    "generated",
    "site-packages",
    "test",
    "tests",
    "venv",
}

GENERATED_FILE_MARKERS = (".generated.", "_generated.", "_pb2.", "_pb2_grpc.")


def is_generated_file(path: Path) -> bool:
    name = path.name.lower()
    return name.startswith("generated_") or any(
        marker in name for marker in GENERATED_FILE_MARKERS
    )


def scan_python_files(folder: str | Path) -> list[Path]:
    root = Path(folder)
    if not root.exists():
        raise FileNotFoundError(f"Folder does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Path is not a folder: {root}")

    files: list[Path] = []
    for path in root.rglob("*.py"):
        relative_parts = path.relative_to(root).parts
        if any(part.lower() in DEFAULT_EXCLUDED_DIRS for part in relative_parts[:-1]):
            continue
        if is_generated_file(path):
            continue
        files.append(path)

    return sorted(files)
