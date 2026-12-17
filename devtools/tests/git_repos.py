"""Builds throwaway git repositories with a bare origin for devtools tests."""

import subprocess
from pathlib import Path


def git(checkout: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(checkout), *args], check=True, capture_output=True, text=True
    ).stdout.strip()


def commit(checkout: Path, name: str) -> None:
    (checkout / name).write_text(name)
    git(checkout, "add", name)
    git(checkout, "commit", "-q", "-m", name)


def repo_with_origin(root: Path) -> Path:
    """A main checkout on master, pushed to a bare origin under root."""
    origin, main = root / "origin.git", root / "main"
    subprocess.run(
        ["git", "init", "-q", "--bare", "-b", "master", str(origin)], check=True
    )
    subprocess.run(["git", "clone", "-q", str(origin), str(main)], check=True)
    commit(main, "first")
    git(main, "push", "-q", "origin", "master")
    return main
