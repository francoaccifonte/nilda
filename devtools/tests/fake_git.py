"""Canned git answers, so tests need no repositories."""

from dataclasses import dataclass, field
from pathlib import Path

import pytest


@dataclass
class FakeGit:
    """Answers git(checkout, *args) from `answers`; git_ok from `succeeds`.

    Unknown queries return "" and False; every call is recorded.
    """

    answers: dict[tuple[str, ...], str] = field(default_factory=dict)
    succeeds: set[tuple[str, ...]] = field(default_factory=set)
    calls: list[tuple[str, ...]] = field(default_factory=list)

    def git(self, checkout: Path, *args: str) -> str:
        self.calls.append((str(checkout), *args))
        return self.answers.get((str(checkout), *args), "")

    def git_ok(self, checkout: Path, *args: str) -> bool:
        return (str(checkout), *args) in self.succeeds

    def install(self, monkeypatch: pytest.MonkeyPatch, module: str) -> None:
        monkeypatch.setattr(f"{module}.git", self.git)
        monkeypatch.setattr(f"{module}.git_ok", self.git_ok, raising=False)
