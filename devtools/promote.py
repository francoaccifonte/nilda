from collections.abc import Callable
from pathlib import Path

from devtools.cluster import Cluster
from devtools.database_diff import database_diff
from devtools.generation import cloned_from, generation, set_cloned_from, set_generation
from devtools.main_checkout import readiness_problems
from devtools.migrate import Migrate, migrate
from devtools.refusal import Refusal
from devtools.worktree_db_name import MAIN_DB

BACKUP_DB = f"{MAIN_DB}_backup"


def promote(
    cluster: Cluster,
    current: str,
    main_checkout: Path,
    force: bool = False,
    problems: Callable[[Path], list[str]] = readiness_problems,
    migrate: Migrate = migrate,
) -> None:
    """Replace main's database with a copy of a worktree's; the old one becomes backup.

    force skips only the check that main has not been promoted to since the clone.
    """
    main, backup = MAIN_DB, BACKUP_DB
    if current == main:
        raise Refusal(
            f"{main} is main's own database; db-promote runs in linked worktrees"
        )
    if not cluster.exists(main):
        raise Refusal(f"{main} does not exist; run make db in the main checkout")
    reasons = problems(main_checkout)
    if reasons:
        raise Refusal(f"The main checkout is not ready: {'; '.join(reasons)}")
    main_generation = generation(cluster, main)
    source_generation = cloned_from(cluster, current)
    if not force and source_generation != main_generation:
        raise Refusal(
            f"{main} was promoted to after this worktree cloned it (generation "
            f"{source_generation}, now {main_generation}). Run make db-reset, or "
            "make db-promote FORCE=1 to overwrite it."
        )
    migrate(main_checkout, cluster.url(main))
    diff = database_diff(cluster, main, current)
    if diff:
        raise Refusal(f"{current} does not match {main} migrated to master:\n{diff}")

    cluster.drop(backup)
    cluster.rename(main, backup)
    try:
        cluster.create(main)
        cluster.copy(current, main)
    except BaseException:
        cluster.drop(main)
        cluster.rename(backup, main)
        raise
    set_generation(cluster, main, main_generation + 1)
    set_cloned_from(cluster, current, main_generation + 1)
