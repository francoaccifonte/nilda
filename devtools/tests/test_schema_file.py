import difflib
from pathlib import Path

import pytest
from django.db import connection

from devtools.cluster import Cluster
from devtools.schema_file import SCHEMA_FILE, regenerate
from devtools.tests.fake_cluster import FakeCluster, FakeMigrate


@pytest.mark.django_db
def test_committed_schema_matches_the_migrations(cluster: Cluster) -> None:
    # pytest-django migrates its test database from scratch on every run.
    actual = cluster.schema_dump(connection.settings_dict["NAME"])
    committed = SCHEMA_FILE.read_text() if SCHEMA_FILE.exists() else ""

    diff = "".join(
        difflib.unified_diff(
            committed.splitlines(keepends=True),
            actual.splitlines(keepends=True),
            "db/schema.sql",
            "migrations",
        )
    )
    assert not diff, f"db/schema.sql is out of date; run make schema\n{diff}"


def test_regenerate_writes_the_schema_of_a_fresh_migrated_database(
    tmp_path: Path,
) -> None:
    cluster = FakeCluster()
    migrate = FakeMigrate(cluster, {("accounts", "0001_initial")}, schema="CREATE")
    path = tmp_path / "db" / "schema.sql"

    regenerate(cluster, path, tmp_path, migrate)

    assert path.read_text() == "CREATE"
    assert migrate.calls[0][0] == tmp_path
    assert cluster.dbs == {}


def test_regenerate_drops_its_database_when_migrating_fails(tmp_path: Path) -> None:
    cluster = FakeCluster()

    def failing(checkout: Path, url: str) -> None:
        raise RuntimeError("migrate failed")

    with pytest.raises(RuntimeError, match="migrate failed"):
        regenerate(cluster, tmp_path / "schema.sql", tmp_path, failing)

    assert not (tmp_path / "schema.sql").exists()
    assert cluster.dbs == {}
