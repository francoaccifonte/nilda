import subprocess
from pathlib import Path

import pytest

from devtools import __main__ as cli
from devtools.refusal import Refusal


def _promote_raising(error: Exception) -> object:
    def promote(*args: object) -> None:
        raise error

    return promote


@pytest.fixture(autouse=True)
def promote_args(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("sys.argv", ["devtools", "promote"])
    monkeypatch.setattr(cli, "main_checkout", lambda checkout: Path("/main"))


def test_success_exits_zero(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(cli, "promote", lambda *args: None)

    assert cli.main() == 0
    assert capsys.readouterr().out.startswith("Promoted ")


def test_refusal_exits_one_with_its_reason(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(cli, "promote", _promote_raising(Refusal("not ready")))

    assert cli.main() == 1
    assert capsys.readouterr().err == "devtools promote: not ready\n"


def test_failed_command_exits_one_with_its_stderr(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    error = subprocess.CalledProcessError(128, ["git"], stderr="fatal: no remote\n")
    monkeypatch.setattr(cli, "promote", _promote_raising(error))

    assert cli.main() == 1
    assert capsys.readouterr().err.endswith("fatal: no remote\n")


def test_force_is_passed_through(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[object, ...]] = []
    monkeypatch.setattr("sys.argv", ["devtools", "promote", "--force"])
    monkeypatch.setattr(cli, "promote", lambda *args: calls.append(args))

    cli.main()

    assert calls[0][-1] is True
