import pytest

from devtools.reset import reset
from devtools.tests.conftest import Shell


def test_reset_drops_the_database_and_clones_it_again(shell: Shell) -> None:
    reset()

    assert shell.commands[0] == "dropdb --if-exists --force nilda_feat"
    assert shell.commands[-1] == "createdb nilda_feat"


def test_reset_refuses_to_run_in_the_main_checkout(
    shell: Shell, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgres://nilda@localhost:5432/nilda")

    with pytest.raises(RuntimeError, match="linked worktree"):
        reset()
    assert shell.commands == []
