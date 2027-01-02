import subprocess

import pytest

from devtools.clone import clone, copy, target
from devtools.tests.conftest import Shell

FIND_MAIN = "psql -d postgres -tAc SELECT 1 FROM pg_database WHERE datname='nilda'"


def test_target_is_the_database_of_database_url(shell: Shell) -> None:
    assert target() == "nilda_feat"


def test_clone_copies_the_main_database_when_it_exists(shell: Shell) -> None:
    shell.outputs[FIND_MAIN] = "1\n"

    clone()

    assert shell.commands == [FIND_MAIN, "createdb -T nilda nilda_feat"]


def test_clone_creates_an_empty_database_without_a_main_one(shell: Shell) -> None:
    clone()

    assert shell.commands == [FIND_MAIN, "createdb nilda_feat"]


def test_copy_asks_to_retry_when_the_source_has_connections(shell: Shell) -> None:
    shell.errors["createdb"] = (
        'createdb: error: source database "nilda" is being accessed by other users'
    )

    with pytest.raises(RuntimeError, match="open connections.*Retry"):
        copy("nilda", "nilda_feat")


def test_copy_fails_on_any_other_error(shell: Shell) -> None:
    shell.errors["createdb"] = 'createdb: error: database "nilda_feat" exists'

    with pytest.raises(subprocess.CalledProcessError):
        copy("nilda", "nilda_feat")
