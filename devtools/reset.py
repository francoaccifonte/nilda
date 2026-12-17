from pathlib import Path

from devtools.clone import clone
from devtools.cluster import Cluster
from devtools.migrate import Migrate, migrate
from devtools.migrations_on_disk import Migration
from devtools.refusal import Refusal
from devtools.worktree_db_name import MAIN_DB


def reset(
    cluster: Cluster,
    current: str,
    disk: set[Migration],
    checkout: Path,
    migrate: Migrate = migrate,
) -> None:
    """Replace a worktree's database with a fresh copy of main's."""
    if current == MAIN_DB:
        raise Refusal(
            f"{MAIN_DB} is main's own database; db-reset runs in linked worktrees"
        )
    cluster.drop(current)
    clone(cluster, current, disk, checkout, migrate)
