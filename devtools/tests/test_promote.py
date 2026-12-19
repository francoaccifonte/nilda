import pytest

from devtools.promote import promote
from devtools.tests.conftest import Shell


def test_promote_backs_up_and_replaces_the_main_database(shell: Shell) -> None:
    promote()

    assert shell.commands == [
        "dropdb --if-exists --force nilda_backup",
        "createdb nilda_backup",
        "pg_dump --no-owner nilda",
        "psql -q -v ON_ERROR_STOP=1 nilda_backup",
        "dropdb --force nilda",
        "createdb nilda",
        "pg_dump --no-owner nilda_feat",
        "psql -q -v ON_ERROR_STOP=1 nilda",
    ]


def test_promote_refuses_to_run_in_the_main_checkout(
    shell: Shell, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgres://nilda@localhost:5432/nilda")

    with pytest.raises(RuntimeError, match="linked worktree"):
        promote()
    assert shell.commands == []
