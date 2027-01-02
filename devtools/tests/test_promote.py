import pytest

from devtools.promote import promote
from devtools.tests.conftest import Shell

BUSY = 'createdb: error: source database "x" is being accessed by other users'


def test_promote_backs_up_and_replaces_the_main_database(shell: Shell) -> None:
    promote()

    assert shell.commands == [
        "dropdb --if-exists --force nilda_promoting",
        "dropdb --if-exists --force nilda_backup",
        "createdb -T nilda_feat nilda_promoting",
        "createdb -T nilda nilda_backup",
        "dropdb --force nilda",
        'psql -d postgres -c ALTER DATABASE "nilda_promoting" RENAME TO "nilda"',
    ]


def test_promote_keeps_the_main_database_when_a_copy_fails(shell: Shell) -> None:
    shell.errors["createdb -T nilda "] = BUSY

    with pytest.raises(RuntimeError, match="Retry"):
        promote()
    assert "dropdb --force nilda" not in shell.commands


def test_promote_refuses_to_run_in_the_main_checkout(
    shell: Shell, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgres://nilda@localhost:5432/nilda")

    with pytest.raises(RuntimeError, match="linked worktree"):
        promote()
    assert shell.commands == []
