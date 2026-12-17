from pathlib import Path

import pytest

from devtools.main_checkout import main_checkout, readiness_problems
from devtools.tests.fake_git import FakeGit

MAIN = Path("/main")


@pytest.fixture
def fake(monkeypatch: pytest.MonkeyPatch) -> FakeGit:
    """A clean master at origin/master; tests override single answers."""
    fake = FakeGit(
        answers={
            (str(MAIN), "branch", "--show-current"): "master",
            (str(MAIN), "status", "--porcelain"): "",
            (str(MAIN), "rev-parse", "HEAD"): "abc",
            (str(MAIN), "rev-parse", "origin/master"): "abc",
        }
    )
    fake.install(monkeypatch, "devtools.main_checkout")
    return fake


def test_main_checkout_is_the_parent_of_the_common_git_dir(fake: FakeGit) -> None:
    args = ("rev-parse", "--path-format=absolute", "--git-common-dir")
    fake.answers[("/repo/wt", *args)] = "/repo/.git"

    assert main_checkout(Path("/repo/wt")) == Path("/repo")


def test_a_clean_up_to_date_master_is_ready(fake: FakeGit) -> None:
    assert readiness_problems(MAIN) == []
    assert fake.calls[0] == (str(MAIN), "fetch", "--quiet", "origin", "master")


def test_another_branch(fake: FakeGit) -> None:
    fake.answers[(str(MAIN), "branch", "--show-current")] = "feature"

    assert readiness_problems(MAIN) == ["it is on feature, not master"]


def test_detached_head(fake: FakeGit) -> None:
    fake.answers[(str(MAIN), "branch", "--show-current")] = ""

    assert readiness_problems(MAIN) == ["it is on a detached HEAD, not master"]


def test_uncommitted_changes(fake: FakeGit) -> None:
    fake.answers[(str(MAIN), "status", "--porcelain")] = "?? untracked"

    assert readiness_problems(MAIN) == ["it has uncommitted changes"]


def test_not_at_origin(fake: FakeGit) -> None:
    fake.answers[(str(MAIN), "rev-parse", "origin/master")] = "def"

    assert readiness_problems(MAIN) == ["it is not at origin/master"]


def test_lists_every_problem(fake: FakeGit) -> None:
    fake.answers[(str(MAIN), "branch", "--show-current")] = "feature"
    fake.answers[(str(MAIN), "status", "--porcelain")] = "?? untracked"
    fake.answers[(str(MAIN), "rev-parse", "origin/master")] = "def"

    assert readiness_problems(MAIN) == [
        "it is on feature, not master",
        "it has uncommitted changes",
        "it is not at origin/master",
    ]
