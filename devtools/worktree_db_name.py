import re
from pathlib import Path

MAIN_DB = "nilda"


def worktree_db_name(worktree: Path, main_db: str = MAIN_DB) -> str:
    """The database a checkout uses; mirrors DB_NAME in the Makefile."""
    git = worktree / ".git"
    if git.is_dir():
        return main_db
    gitdir = Path(git.read_text().removeprefix("gitdir:").strip())
    return f"{main_db}_" + re.sub(r"[^a-z0-9]", "_", gitdir.name.lower())
