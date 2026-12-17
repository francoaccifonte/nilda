import subprocess
from pathlib import Path


def main_checkout(checkout: Path) -> Path:
    """The main checkout of the repository that checkout belongs to."""
    common = _git(checkout, "rev-parse", "--path-format=absolute", "--git-common-dir")
    return Path(common).parent


def readiness_problems(main: Path) -> list[str]:
    """Why main is not a clean, up to date master; empty when it is."""
    _git(main, "fetch", "--quiet", "origin", "master")
    problems = []
    branch = _git(main, "branch", "--show-current")
    if branch != "master":
        problems.append(f"it is on {branch or 'a detached HEAD'}, not master")
    if _git(main, "status", "--porcelain"):
        problems.append("it has uncommitted changes")
    if _git(main, "rev-parse", "HEAD") != _git(main, "rev-parse", "origin/master"):
        problems.append("it is not at origin/master")
    return problems


def _git(checkout: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(checkout), *args], check=True, capture_output=True, text=True
    ).stdout.strip()
