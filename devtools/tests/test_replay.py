import curses
import subprocess
import sys
from pathlib import Path
from typing import cast

import pytest

from devtools import replay as replay_module
from devtools.replay import menu, pick, replay

UP, DOWN, LEFT, RIGHT = (
    curses.KEY_UP,
    curses.KEY_DOWN,
    curses.KEY_LEFT,
    curses.KEY_RIGHT,
)
ENTER, Q = 10, ord("q")


class Screen:
    """Answers getch() with scripted keys and keeps the rows drawn last."""

    def __init__(self, keys: list[int], height: int = 24) -> None:
        self.keys = keys
        self.height = height
        self.rows: dict[int, tuple[str, int]] = {}

    def erase(self) -> None:
        self.rows = {}

    def getmaxyx(self) -> tuple[int, int]:
        return self.height, 80

    def addnstr(self, y: int, x: int, text: str, n: int, attr: int) -> None:
        self.rows[y] = (text[:n], attr)

    def getch(self) -> int:
        return self.keys.pop(0)


def press(
    keys: list[int], options: list[str], height: int = 24, start: int | None = None
) -> int | None:
    screen = cast(curses.window, Screen(keys, height))
    return menu(screen, "Pick:", options, "up", start)


@pytest.fixture(autouse=True)
def no_terminal(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(curses, "curs_set", lambda _: None)


@pytest.fixture
def answers(monkeypatch: pytest.MonkeyPatch) -> list[int | None]:
    """What each choose() call returns: an index, -1 for up, None to quit."""
    queue: list[int | None] = []
    monkeypatch.setattr(replay_module, "choose", lambda *_, **__: queue.pop(0))
    return queue


@pytest.fixture
def shots(tmp_path: Path) -> Path:
    for path in [
        "main/2026-12-30-001-old/old.trace.zip",
        "feat/2026-12-31-001-log/log.trace.zip",
        "feat/2026-12-31-002-invite/invite.trace.zip",
        "feat/2026-12-31-002-invite/invite-other.trace.zip",
    ]:
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_bytes(b"zip")
    return tmp_path


def test_menu_starts_on_the_newest_option_and_enter_picks_it() -> None:
    assert press([ENTER], ["a", "b", "c"]) == 2


def test_menu_starts_on_the_given_option() -> None:
    assert press([ENTER], ["a", "b", "c"], start=0) == 0
    assert press([DOWN, ENTER], ["a", "b", "c"], start=0) == 1


def test_menu_arrows_move_and_stop_at_the_ends() -> None:
    assert press([UP, UP, DOWN, RIGHT], ["a", "b", "c"]) == 1
    assert press([DOWN, ENTER], ["a", "b"]) == 1
    assert press([UP, UP, UP, UP, DOWN, ENTER], ["a", "b"]) == 0


def test_menu_goes_up_from_the_top_row_or_with_left() -> None:
    assert press([UP, UP, ENTER], ["a", "b"]) == -1
    assert press([LEFT], ["a", "b"]) == -1


def test_menu_quits_on_q_and_ignores_other_keys() -> None:
    assert press([ord("x"), Q], ["a"]) is None


def test_menu_highlights_the_cursor_row() -> None:
    screen = Screen([UP, Q])
    menu(cast(curses.window, screen), "Pick:", ["a", "b"], "up")
    assert screen.rows[2] == ("a", curses.A_REVERSE)
    assert screen.rows[3] == ("b", 0)
    assert screen.rows[1] == (".. up", 0)


def test_menu_scrolls_to_keep_the_cursor_on_screen() -> None:
    screen = Screen([Q], height=4)
    menu(cast(curses.window, screen), "Pick:", ["a", "b", "c"], "up")
    assert [screen.rows[y][0] for y in (1, 2)] == ["b", "c"]


def test_pick_lists_the_branchs_traces_in_run_order(
    shots: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shown: list[list[str]] = []

    def choose(title: str, options: list[str], up: str) -> int:
        shown.append(options)
        return 2

    monkeypatch.setattr(replay_module, "choose", choose)
    assert pick(shots / "feat") == shots / "feat/2026-12-31-002-invite/invite.trace.zip"
    assert shown[0][0] == "2026-12-31-001-log/log.trace.zip"


def test_pick_opens_the_branch_list_on_the_branch_being_left(
    shots: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (shots / "zeta/2026-12-31-001-z").mkdir(parents=True)
    (shots / "zeta/2026-12-31-001-z/z.trace.zip").write_bytes(b"zip")
    starts: list[int | None] = []
    answers: list[int | None] = [-1, 2, -1, None]

    def choose(
        title: str, options: list[str], up: str, start: int | None = None
    ) -> int | None:
        if title == "Branches:":
            starts.append(start)
        return answers.pop(0)

    monkeypatch.setattr(replay_module, "choose", choose)
    assert pick(shots / "feat") is None
    assert starts == [0, 2]  # feat, then zeta after visiting it


def test_pick_goes_up_to_another_branch(shots: Path, answers: list[int | None]) -> None:
    answers += [-1, 1, 0]
    assert pick(shots / "feat") == shots / "main/2026-12-30-001-old/old.trace.zip"


def test_pick_comes_back_from_the_branch_list(
    shots: Path, answers: list[int | None]
) -> None:
    answers += [-1, -1, 0]
    assert pick(shots / "feat") == shots / "feat/2026-12-31-001-log/log.trace.zip"


def test_pick_lists_no_branches_before_any_run(
    tmp_path: Path, answers: list[int | None]
) -> None:
    answers += [-1, -1, None]
    assert pick(tmp_path / ".screenshots" / "feat") is None


def test_pick_quits_from_either_list(shots: Path, answers: list[int | None]) -> None:
    answers += [None, -1, None]
    assert pick(shots / "feat") is None
    assert pick(shots / "feat") is None


def test_replay_opens_the_picked_trace_in_the_viewer(
    shots: Path, answers: list[int | None], monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[list[str]] = []
    monkeypatch.setattr(replay_module, "screenshot_dir", lambda: shots / "feat")
    monkeypatch.setattr(subprocess, "run", lambda cmd, **_: calls.append(cmd))
    answers.append(0)
    replay()
    trace = str(shots / "feat/2026-12-31-001-log/log.trace.zip")
    assert calls == [[sys.executable, "-m", "playwright", "show-trace", trace]]


def test_replay_opens_nothing_when_quit(
    shots: Path, answers: list[int | None], monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[list[str]] = []
    monkeypatch.setattr(replay_module, "screenshot_dir", lambda: shots / "feat")
    monkeypatch.setattr(subprocess, "run", lambda cmd, **_: calls.append(cmd))
    answers.append(None)
    replay()
    assert calls == []
