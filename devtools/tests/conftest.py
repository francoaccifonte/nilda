import subprocess
from collections.abc import Iterator

import pytest


class Shell:
    """Records the commands devtools runs and answers them with canned output."""

    def __init__(self) -> None:
        self.commands: list[str] = []
        self.outputs: dict[str, str] = {}
        self.failing: set[str] = set()

    def run(self, cmd: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        line = self._record(cmd)
        output = next(
            (out for k, out in self.outputs.items() if line.startswith(k)), ""
        )
        return subprocess.CompletedProcess(cmd, 0, stdout=output)

    def popen(self, cmd: list[str], **_: object) -> Process:
        line = self._record(cmd)
        return Process(int(any(line.startswith(k) for k in self.failing)))

    def _record(self, cmd: list[str]) -> str:
        self.commands.append(" ".join(cmd))
        return self.commands[-1]


class Process:
    def __init__(self, returncode: int) -> None:
        self.stdout = None
        self.returncode = returncode

    def wait(self) -> int:
        return self.returncode


@pytest.fixture
def shell(monkeypatch: pytest.MonkeyPatch) -> Iterator[Shell]:
    fake = Shell()
    monkeypatch.setenv("DATABASE_URL", "postgres://nilda@localhost:5432/nilda_feat")
    monkeypatch.setattr(subprocess, "run", fake.run)
    monkeypatch.setattr(subprocess, "Popen", fake.popen)
    yield fake
