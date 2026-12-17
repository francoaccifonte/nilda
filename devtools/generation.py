"""Tracks which version of main's database a worktree database was copied from.

Main's database comment holds `generation=N`, bumped on every promote; a clone's holds
`cloned_from=N`. A missing value counts as 0.
"""

from devtools.cluster import Cluster


def generation(cluster: Cluster, db: str) -> int:
    return _read(cluster, db, "generation")


def cloned_from(cluster: Cluster, db: str) -> int:
    return _read(cluster, db, "cloned_from")


def set_generation(cluster: Cluster, db: str, value: int) -> None:
    cluster.set_comment(db, f"generation={value}")


def set_cloned_from(cluster: Cluster, db: str, value: int) -> None:
    cluster.set_comment(db, f"cloned_from={value}")


def _read(cluster: Cluster, db: str, key: str) -> int:
    name, _, value = cluster.comment(db).partition("=")
    return int(value) if name == key and value.isdigit() else 0
