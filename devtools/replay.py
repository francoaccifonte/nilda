"""Pick a recorded verify trace from a menu and open it in Playwright's trace viewer."""

import curses
import subprocess
import sys
from pathlib import Path

from devtools.browse import screenshot_dir

HELP = "↑↓ move  enter pick  ← up  q quit"


def choose(
    title: str, options: list[str], up: str, start: int | None = None
) -> int | None:
    """The picked option's index, -1 for `up`, or None to quit."""
    return curses.wrapper(menu, title, options, up, start)


def menu(
    screen: curses.window,
    title: str,
    options: list[str],
    up: str,
    start: int | None = None,
) -> int | None:
    """↑↓ move from `start` (default the last option), Enter or → picks,
    ← or the `..` row goes up, q quits."""
    curses.curs_set(0)
    rows = [f".. {up}", *options]
    cursor = len(options) if start is None else start + 1
    while True:
        screen.erase()
        height, width = screen.getmaxyx()
        screen.addnstr(0, 0, title, width - 1, curses.A_BOLD)
        visible = height - 2
        top = max(0, cursor - visible + 1)
        for line, row in enumerate(rows[top : top + visible], 1):
            picked = top + line - 1 == cursor
            screen.addnstr(line, 0, row, width - 1, curses.A_REVERSE * picked)
        screen.addnstr(height - 1, 0, HELP, width - 1, curses.A_DIM)
        key = screen.getch()
        if key == curses.KEY_UP:
            cursor = max(0, cursor - 1)
        elif key == curses.KEY_DOWN:
            cursor = min(len(rows) - 1, cursor + 1)
        elif key in (curses.KEY_ENTER, curses.KEY_RIGHT, 10, 13):
            return cursor - 1
        elif key == curses.KEY_LEFT:
            return -1
        elif key == ord("q"):
            return None


def pick(branch: Path) -> Path | None:
    while True:
        found = sorted(branch.glob("*/*.trace.zip"))
        names = [str(trace.relative_to(branch)) for trace in found]
        picked = choose(f"Traces in {branch.name}:", names, "other branches")
        if picked is None or picked >= 0:
            return None if picked is None else found[picked]
        # No run recorded yet means no .screenshots folder at all.
        folders = branch.parent.iterdir() if branch.parent.is_dir() else ()
        branches = sorted(p for p in folders if p.is_dir())
        here = branches.index(branch) if branch in branches else None
        picked = choose("Branches:", [b.name for b in branches], "back", here)
        if picked is None:
            return None
        if picked >= 0:
            branch = branches[picked]


def replay() -> None:
    trace = pick(screenshot_dir())
    if trace:
        command = [sys.executable, "-m", "playwright", "show-trace", str(trace)]
        subprocess.run(command, check=True)
