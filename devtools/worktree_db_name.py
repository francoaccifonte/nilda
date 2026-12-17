import re
from pathlib import Path

MAIN_DB = "nilda"


def worktree_db_name(worktree: Path) -> str:
    """The database a checkout uses; mirrors DB_NAME in the Makefile."""
    git = worktree / ".git"
    if git.is_dir():
        return MAIN_DB
    gitdir = Path(git.read_text().removeprefix("gitdir:").strip())
    return f"{MAIN_DB}_" + re.sub(r"[^a-z0-9]", "_", gitdir.name.lower())
