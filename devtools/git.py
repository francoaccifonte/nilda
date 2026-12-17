import subprocess
from pathlib import Path


def git(checkout: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(checkout), *args], check=True, capture_output=True, text=True
    ).stdout.strip()


def git_ok(checkout: Path, *args: str) -> bool:
    """Whether a git command, such as merge-base --is-ancestor, succeeds."""
    command = subprocess.run(["git", "-C", str(checkout), *args], capture_output=True)
    return command.returncode == 0
