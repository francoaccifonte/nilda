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

    assert shell.commands == [
        "createdb nilda_feat",
        FIND_MAIN,
        "pg_dump --no-owner nilda",
        "psql -q -v ON_ERROR_STOP=1 nilda_feat",
    ]


def test_clone_leaves_the_database_empty_without_a_main_one(shell: Shell) -> None:
    clone()

    assert shell.commands == ["createdb nilda_feat", FIND_MAIN]


def test_copy_fails_when_the_dump_fails(shell: Shell) -> None:
    shell.failing.add("pg_dump")

    with pytest.raises(subprocess.CalledProcessError, match="pg_dump"):
        copy("nilda", "nilda_feat")
