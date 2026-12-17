from pathlib import Path

from devtools.git import git


def main_checkout(checkout: Path) -> Path:
    """The main checkout of the repository that checkout belongs to."""
    common = git(checkout, "rev-parse", "--path-format=absolute", "--git-common-dir")
    return Path(common).parent


def readiness_problems(main: Path) -> list[str]:
    """Why main is not a clean, up to date master; empty when it is."""
    git(main, "fetch", "--quiet", "origin", "master")
    problems = []
    branch = git(main, "branch", "--show-current")
    if branch != "master":
        problems.append(f"it is on {branch or 'a detached HEAD'}, not master")
    if git(main, "status", "--porcelain"):
        problems.append("it has uncommitted changes")
    if git(main, "rev-parse", "HEAD") != git(main, "rev-parse", "origin/master"):
        problems.append("it is not at origin/master")
    return problems
