
from pathlib import Path
import pathspec

SUPPORTED_EXTENSIONS = {
    ".py", ".js", ".ts", ".jsx", ".tsx",
    ".java", ".cpp", ".c", ".go",
    ".md", ".txt", ".json", ".yaml", ".yml"
}

IGNORED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    "dist",
    "build"
}

IGNORED_FILES = {
    ".env",
    ".env.local",
    ".env.production",
    "id_rsa",
    "id_ed25519"
}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 1 MB


def load_gitignore(root):
    gitignore_path = root / ".gitignore"

    if not gitignore_path.exists():
        return pathspec.PathSpec.from_lines("gitwildmatch", [])

    patterns = gitignore_path.read_text(
        encoding="utf-8",
        errors="ignore"
    ).splitlines()

    return pathspec.PathSpec.from_lines("gitwildmatch", patterns)


def is_binary(file):
    try:
        with file.open("rb") as f:
            chunk = f.read(1024)

        return b"\x00" in chunk

    except OSError:
        return True


def scan_repository(root_path):
    root = Path(root_path).resolve()
    gitignore = load_gitignore(root)

    for file in root.rglob("*"):

        if not file.is_file():
            continue

        relative_path = file.relative_to(root).as_posix()

        if gitignore.match_file(relative_path):
            continue

        if any(part in IGNORED_DIRS for part in file.relative_to(root).parts):
            continue

        if file.name in IGNORED_FILES:
            continue

        if file.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        try:
            # Skip empty files
            if file.stat().st_size == 0:
                continue

            # Skip oversized files
            if file.stat().st_size > MAX_FILE_SIZE:
                continue

            # Skip binary files
            if is_binary(file):
                continue

            content = file.read_text(
                encoding="utf-8",
                errors="ignore"
            )

            yield {
                "file_path": relative_path,
                "content": content
            }

        except OSError as error:
            print(f"Could not read {file}: {error}")
