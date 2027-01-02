import subprocess
from collections.abc import Iterator

import pytest


class Shell:
    """Records the commands devtools runs and answers them with canned output."""

    def __init__(self) -> None:
        self.commands: list[str] = []
        self.outputs: dict[str, str] = {}
        self.errors: dict[str, str] = {}

    def run(self, cmd: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        self.commands.append(" ".join(cmd))
        line = self.commands[-1]
        output = next((v for k, v in self.outputs.items() if line.startswith(k)), "")
        error = next((v for k, v in self.errors.items() if line.startswith(k)), None)
        if error is None:
            return subprocess.CompletedProcess(cmd, 0, stdout=output, stderr="")
        return subprocess.CompletedProcess(cmd, 1, stdout="", stderr=error)


@pytest.fixture
def shell(monkeypatch: pytest.MonkeyPatch) -> Iterator[Shell]:
    fake = Shell()
    monkeypatch.setenv("DATABASE_URL", "postgres://nilda@localhost:5432/nilda_feat")
    monkeypatch.setattr(subprocess, "run", fake.run)
    yield fake
