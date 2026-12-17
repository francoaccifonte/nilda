import difflib

from devtools.cluster import Cluster


def database_diff(cluster: Cluster, a: str, b: str) -> str:
    """How two databases' applied migrations and schemas differ; empty when equal."""
    applied_a, applied_b = cluster.applied_migrations(a), cluster.applied_migrations(b)
    lines = [
        f"only in {a}: {app}.{name}\n" for app, name in sorted(applied_a - applied_b)
    ]
    lines += [
        f"only in {b}: {app}.{name}\n" for app, name in sorted(applied_b - applied_a)
    ]
    lines += difflib.unified_diff(
        cluster.schema_dump(a).splitlines(keepends=True),
        cluster.schema_dump(b).splitlines(keepends=True),
        a,
        b,
    )
    return "".join(lines)
