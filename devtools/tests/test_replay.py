import subprocess
import sys
from pathlib import Path

import pytest

from devtools import replay as replay_module
from devtools.replay import choose, pick, replay


@pytest.fixture
def answers(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    queue: list[str] = []
    monkeypatch.setattr("builtins.input", lambda _: queue.pop(0))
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


def test_choose_asks_again_until_the_answer_is_an_option(answers: list[str]) -> None:
    answers += ["7", "x", "2"]
    assert choose("Pick:", ["a", "b"], "up") == 1


def test_choose_returns_minus_one_for_up_and_none_to_quit(
    answers: list[str],
) -> None:
    answers += ["0", "q"]
    assert choose("Pick:", ["a"], "up") == -1
    assert choose("Pick:", ["a"], "up") is None


def test_pick_lists_the_branchs_traces_in_run_order(
    shots: Path, answers: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    answers.append("3")
    assert pick(shots / "feat") == shots / "feat/2026-12-31-002-invite/invite.trace.zip"
    assert "1) 2026-12-31-001-log/log.trace.zip" in capsys.readouterr().out


def test_pick_goes_up_to_another_branch(shots: Path, answers: list[str]) -> None:
    answers += ["0", "2", "1"]
    assert pick(shots / "feat") == shots / "main/2026-12-30-001-old/old.trace.zip"


def test_pick_comes_back_from_the_branch_list(shots: Path, answers: list[str]) -> None:
    answers += ["0", "0", "1"]
    assert pick(shots / "feat") == shots / "feat/2026-12-31-001-log/log.trace.zip"


def test_pick_quits_from_either_list(shots: Path, answers: list[str]) -> None:
    answers += ["q", "0", "q"]
    assert pick(shots / "feat") is None
    assert pick(shots / "feat") is None


def test_replay_opens_the_picked_trace_in_the_viewer(
    shots: Path, answers: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[list[str]] = []
    monkeypatch.setattr(replay_module, "screenshot_dir", lambda: shots / "feat")
    monkeypatch.setattr(subprocess, "run", lambda cmd, **_: calls.append(cmd))
    answers.append("1")
    replay()
    trace = str(shots / "feat/2026-12-31-001-log/log.trace.zip")
    assert calls == [[sys.executable, "-m", "playwright", "show-trace", trace]]


def test_replay_opens_nothing_when_quit(
    shots: Path, answers: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[list[str]] = []
    monkeypatch.setattr(replay_module, "screenshot_dir", lambda: shots / "feat")
    monkeypatch.setattr(subprocess, "run", lambda cmd, **_: calls.append(cmd))
    answers.append("q")
    replay()
    assert calls == []
