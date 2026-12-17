from collections.abc import Callable
from pathlib import Path

import psycopg
import pytest

from devtools.cluster import Cluster
from devtools.generation import cloned_from, generation, set_cloned_from, set_generation
from devtools.migrate import migrate
from devtools.promote import promote
from devtools.refusal import Refusal
from devtools.schema_file import REPO


def _ready(_: Path) -> list[str]:
    return []


def _households(cluster: Cluster, db: str) -> list[tuple[str, ...]]:
    with psycopg.connect(cluster.url(db)) as conn:
        return conn.execute("SELECT name FROM accounts_household").fetchall()


def _execute(cluster: Cluster, db: str, statement: str) -> None:
    with psycopg.connect(cluster.url(db), autocommit=True) as conn:
        conn.execute(statement.encode())


def _migrated(cluster: Cluster, db: str, household: str) -> str:
    migrate(REPO, cluster.url(db))
    _execute(
        cluster, db, f"INSERT INTO accounts_household (name) VALUES ('{household}')"
    )
    return db


@pytest.fixture
def main(cluster: Cluster, make_db: Callable[[], str]) -> str:
    db = _migrated(cluster, make_db(), "Main")
    set_generation(cluster, db, 2)
    return db


@pytest.fixture
def current(cluster: Cluster, make_db: Callable[[], str]) -> str:
    db = _migrated(cluster, make_db(), "Worktree")
    set_cloned_from(cluster, db, 2)
    return db


@pytest.fixture
def run(cluster: Cluster, main: str, db_name: str) -> Callable[..., None]:
    """Promotes with the test's main database and a throwaway backup name."""

    def run(
        current: str,
        force: bool = False,
        problems: Callable[[Path], list[str]] = _ready,
    ) -> None:
        promote(
            cluster, current, REPO, force, main=main, backup=db_name, problems=problems
        )

    return run


def test_replaces_main_and_keeps_a_backup(
    cluster: Cluster, main: str, current: str, db_name: str, run: Callable[..., None]
) -> None:
    run(current)

    assert _households(cluster, main) == [("Worktree",)]
    assert _households(cluster, db_name) == [("Main",)]
    assert generation(cluster, main) == 3
    assert cloned_from(cluster, current) == 3


def test_replaces_the_previous_backup(
    cluster: Cluster, main: str, current: str, db_name: str, run: Callable[..., None]
) -> None:
    run(current)
    run(current)

    assert _households(cluster, db_name) == [("Worktree",)]
    assert generation(cluster, main) == 4


def test_migrates_main_before_comparing(
    cluster: Cluster, main: str, current: str, run: Callable[..., None]
) -> None:
    _execute(
        cluster,
        main,
        "DELETE FROM django_migrations WHERE app = 'sessions';"
        "DROP TABLE django_session",
    )

    run(current)

    assert _households(cluster, main) == [("Worktree",)]


def test_refuses_mains_own_database(main: str, run: Callable[..., None]) -> None:
    with pytest.raises(Refusal, match="db-promote runs in linked worktrees"):
        run(main)


def test_refuses_without_a_main_database(
    cluster: Cluster, current: str, db_name: str
) -> None:
    with pytest.raises(
        Refusal, match="does not exist; run make db in the main checkout"
    ):
        promote(cluster, current, REPO, main=f"{db_name}_main", problems=_ready)


def test_refuses_when_the_main_checkout_is_not_ready(
    cluster: Cluster, main: str, current: str, run: Callable[..., None]
) -> None:
    def not_ready(_: Path) -> list[str]:
        return ["it is on feature, not master", "it has uncommitted changes"]

    with pytest.raises(
        Refusal,
        match="not ready: it is on feature, not master; it has uncommitted changes",
    ):
        run(current, problems=not_ready)

    assert _households(cluster, main) == [("Main",)]


def test_refuses_when_main_was_promoted_since_the_clone(
    cluster: Cluster, main: str, current: str, run: Callable[..., None]
) -> None:
    set_cloned_from(cluster, current, 1)

    with pytest.raises(Refusal, match=r"generation 1, now 2\). Run make db-reset"):
        run(current)

    assert _households(cluster, main) == [("Main",)]


def test_force_overrides_the_generation_check(
    cluster: Cluster, main: str, current: str, run: Callable[..., None]
) -> None:
    set_cloned_from(cluster, current, 1)

    run(current, force=True)

    assert _households(cluster, main) == [("Worktree",)]
    assert cloned_from(cluster, current) == 3


def test_refuses_when_the_schemas_differ(
    cluster: Cluster, main: str, current: str, run: Callable[..., None]
) -> None:
    _execute(cluster, current, "ALTER TABLE accounts_household ADD COLUMN extra text")

    with pytest.raises(Refusal, match=r"(?s)does not match .*\+    extra text"):
        run(current)

    assert _households(cluster, main) == [("Main",)]


def test_refuses_when_applied_migrations_differ(
    cluster: Cluster, main: str, current: str, run: Callable[..., None]
) -> None:
    _execute(
        cluster,
        current,
        "INSERT INTO django_migrations (app, name, applied)"
        " VALUES ('accounts', '0099_draft', now())",
    )

    with pytest.raises(Refusal, match=f"only in {current}: accounts.0099_draft"):
        run(current)


def test_restores_main_when_copying_fails(
    cluster: Cluster,
    main: str,
    current: str,
    db_name: str,
    run: Callable[..., None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def broken_copy(self: Cluster, src: str, dst: str) -> None:
        raise RuntimeError("copy failed")

    monkeypatch.setattr(Cluster, "copy", broken_copy)

    with pytest.raises(RuntimeError, match="copy failed"):
        run(current)

    assert _households(cluster, main) == [("Main",)]
    assert generation(cluster, main) == 2
    assert not cluster.exists(db_name)
