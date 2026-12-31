"""Pick a recorded verify trace from a menu and open it in Playwright's trace viewer."""

import subprocess
import sys
from pathlib import Path

from devtools.browse import screenshot_dir


def choose(title: str, options: list[str], up: str) -> int | None:
    """The picked option's index, -1 for `up`, or None to quit."""
    print(title)
    for number, option in enumerate(options, 1):
        print(f"  {number}) {option}")
    print(f"  0) {up}\n  q) quit")
    while True:
        answer = input("> ").strip()
        if answer == "q":
            return None
        if answer.isdigit() and int(answer) <= len(options):
            return int(answer) - 1


def pick(branch: Path) -> Path | None:
    while True:
        found = sorted(branch.glob("*/*.trace.zip"))
        names = [str(trace.relative_to(branch)) for trace in found]
        picked = choose(f"Traces in {branch.name}:", names, "other branches")
        if picked is None or picked >= 0:
            return None if picked is None else found[picked]
        branches = sorted(p for p in branch.parent.iterdir() if p.is_dir())
        picked = choose("Branches:", [b.name for b in branches], "back")
        if picked is None:
            return None
        if picked >= 0:
            branch = branches[picked]


def replay() -> None:
    trace = pick(screenshot_dir())
    if trace:
        command = [sys.executable, "-m", "playwright", "show-trace", str(trace)]
        subprocess.run(command, check=True)
