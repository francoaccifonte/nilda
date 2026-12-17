import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

from devtools.cluster import Cluster
from devtools.migrate import migrate
from devtools.schema_file import REPO


def test_applies_the_checkouts_migrations(
    cluster: Cluster, make_db: Callable[[], str]
) -> None:
    db = make_db()

    migrate(REPO, cluster.url(db))

    assert ("accounts", "0001_initial") in cluster.applied_migrations(db)


def test_fails_outside_a_django_checkout(tmp_path: Path) -> None:
    with pytest.raises(subprocess.CalledProcessError):
        migrate(tmp_path, "postgres://nilda@localhost:5432/unused")
