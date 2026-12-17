import difflib
import subprocess
from pathlib import Path

import pytest
from django.db import connection

from devtools.cluster import Cluster
from devtools.schema_file import SCHEMA_FILE, regenerate


def _leftovers(cluster: Cluster) -> list[str]:
    return [db for db in cluster.list_databases() if db.startswith("nilda_schema_")]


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


def test_regenerate_writes_the_schema(cluster: Cluster, tmp_path: Path) -> None:
    path = tmp_path / "db" / "schema.sql"

    regenerate(cluster, path)

    assert "CREATE TABLE public.accounts_user" in path.read_text()
    assert _leftovers(cluster) == []


def test_regenerate_drops_its_database_when_migrating_fails(
    cluster: Cluster, tmp_path: Path
) -> None:
    path = tmp_path / "schema.sql"

    with pytest.raises(subprocess.CalledProcessError):
        regenerate(cluster, path, checkout=tmp_path)

    assert not path.exists()
    assert _leftovers(cluster) == []
