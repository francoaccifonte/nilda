from pathlib import Path

from devtools.worktree_db_name import worktree_db_name


def test_main_checkout_uses_nilda(tmp_path: Path) -> None:
    (tmp_path / ".git").mkdir()

    assert worktree_db_name(tmp_path) == "nilda"


def test_linked_worktree_uses_its_gitdir_name(tmp_path: Path) -> None:
    (tmp_path / ".git").write_text("gitdir: /repo/.git/worktrees/Agent-A0f1.x\n")

    assert worktree_db_name(tmp_path) == "nilda_agent_a0f1_x"


def test_relative_gitdir(tmp_path: Path) -> None:
    (tmp_path / ".git").write_text("gitdir: ../../.git/worktrees/refactor\n")

    assert worktree_db_name(tmp_path) == "nilda_refactor"


def test_custom_main_database(tmp_path: Path) -> None:
    (tmp_path / ".git").write_text("gitdir: /repo/.git/worktrees/refactor\n")

    assert worktree_db_name(tmp_path, "nilda_t_1") == "nilda_t_1_refactor"
