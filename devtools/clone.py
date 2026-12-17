from pathlib import Path

from devtools.cluster import Cluster
from devtools.generation import generation, set_cloned_from
from devtools.migrate import Migrate, migrate
from devtools.migrations_on_disk import Migration, unknown
from devtools.refusal import Refusal
from devtools.worktree_db_name import MAIN_DB


def clone(
    cluster: Cluster,
    dst: str,
    disk: set[Migration],
    checkout: Path,
    migrate: Migrate = migrate,
) -> None:
    """Create a worktree's database as a migrated copy of main's.

    With no main database the new one is left empty. Any failure drops it, so the
    next run starts clean.
    """
    cluster.create(dst)
    if not cluster.exists(MAIN_DB):
        return
    try:
        source_generation = generation(cluster, MAIN_DB)
        cluster.copy(MAIN_DB, dst)
        foreign = unknown(cluster.applied_migrations(dst), disk)
        if foreign:
            raise Refusal(
                f"{MAIN_DB} has migrations this worktree does not define: "
                f"{', '.join(foreign)}. Migrate {MAIN_DB} back or update this "
                "worktree, then run make db again."
            )
        set_cloned_from(cluster, dst, source_generation)
        migrate(checkout, cluster.url(dst))
    except BaseException:
        cluster.drop(dst)
        raise
