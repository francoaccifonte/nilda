from pathlib import Path

from devtools.cluster import Cluster
from devtools.generation import generation, set_cloned_from
from devtools.migrate import migrate
from devtools.migrations_on_disk import Migration, unknown
from devtools.refusal import Refusal
from devtools.worktree_db_name import MAIN_DB


def clone(
    cluster: Cluster,
    dst: str,
    disk: set[Migration],
    checkout: Path,
    main: str = MAIN_DB,
) -> None:
    """Create a worktree's database as a migrated copy of main's.

    With no main database the new one is left empty. Any failure drops it, so the
    next run starts clean.
    """
    if dst == main:
        raise Refusal(f"{main} is main's own database; clone runs in linked worktrees")
    cluster.create(dst)
    if not cluster.exists(main):
        return
    try:
        source_generation = generation(cluster, main)
        cluster.copy(main, dst)
        foreign = unknown(cluster.applied_migrations(dst), disk)
        if foreign:
            raise Refusal(
                f"{main} has migrations this worktree does not define: "
                f"{', '.join(foreign)}. Migrate {main} back or update this worktree, "
                "then run make db again."
            )
        set_cloned_from(cluster, dst, source_generation)
        migrate(checkout, cluster.url(dst))
    except BaseException:
        cluster.drop(dst)
        raise
