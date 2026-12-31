import sys
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Any, cast

import pytest
from playwright.sync_api import Browser

from devtools import browse as browse_module
from devtools.browse import Run, browse, run_dir, screenshot_dir
from devtools.tests.conftest import Shell

BASE = "http://localhost:8765"


class Response:
    def __init__(self, status: int) -> None:
        self.status = status
        self.ok = status < 400

    def text(self) -> str:
        return '{"detail": "Email taken"}'


class Request:
    def __init__(self, status: int) -> None:
        self.status = status
        self.calls: list[tuple[str, str, dict[str, Any]]] = []

    def get(self, url: str) -> Response:
        self.calls.append(("GET", url, {}))
        return Response(204)

    def fetch(self, url: str, **kwargs: Any) -> Response:
        self.calls.append((kwargs["method"], url, kwargs))
        return Response(self.status)


class Tracing:
    def start(self, **_: bool) -> None:
        pass

    def stop(self, path: Path) -> None:
        path.write_bytes(b"zip")


class Context:
    def __init__(self, status: int) -> None:
        self.status = status
        self.tracing = Tracing()

    def cookies(self) -> list[dict[str, str]]:
        return [
            {"name": "sessionid", "value": "s"},
            {"name": "csrftoken", "value": "t"},
        ]

    def new_page(self) -> Page:
        return Page(self.status, self)


class Page:
    def __init__(self, status: int, context: Context) -> None:
        self.request = Request(status)
        self.context = context

    def screenshot(self, path: Path, full_page: bool) -> None:
        path.write_bytes(b"png")


class FakeBrowser:
    def __init__(self, status: int = 201) -> None:
        self.status = status

    def new_context(self) -> Context:
        return Context(self.status)

    def close(self) -> None:
        pass


class Chromium:
    def launch(self, executable_path: str) -> FakeBrowser:
        return FakeBrowser()


class Playwright:
    chromium = Chromium()


@contextmanager
def fake_playwright() -> Iterator[Playwright]:
    yield Playwright()


def run(tmp_path: Path, status: int = 201) -> Run:
    return Run(cast(Browser, FakeBrowser(status)), BASE, tmp_path / "shots", "flow")


@pytest.fixture
def traced(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(browse_module, "sync_playwright", fake_playwright)
    monkeypatch.setattr(browse_module, "screenshot_dir", lambda: tmp_path)
    monkeypatch.setattr(sys, "argv", ["/scripts/flow.py"])
    return tmp_path


def request(r: Run) -> Request:
    return cast(Request, cast(Any, r.page).request)


def test_screenshot_dir_is_per_branch_under_the_main_checkout(shell: Shell) -> None:
    shell.outputs["git rev-parse"] = "/repo/.git\n"
    shell.outputs["git branch"] = "feat/a\n"
    assert screenshot_dir() == Path("/repo/.screenshots/feat-a")


def test_shot_numbers_continue_after_existing_screenshots(tmp_path: Path) -> None:
    (tmp_path / "shots").mkdir()
    (tmp_path / "shots" / "01-old.png").write_bytes(b"")
    r = run(tmp_path)
    assert r.shot("new").name == "02-new.png"
    assert r.shot("next").name == "03-next.png"


def test_api_sends_the_csrf_cookie_as_a_header(tmp_path: Path) -> None:
    r = run(tmp_path)
    r.api("PATCH", "/me", {"language": "es"})
    method, url, kwargs = request(r).calls[0]
    assert (method, url) == ("PATCH", BASE + "/api/v1/me")
    assert kwargs["headers"] == {"X-CSRFToken": "t", "Referer": BASE}
    assert kwargs["data"] == {"language": "es"}


def test_sign_up_fetches_csrf_then_posts_the_user(tmp_path: Path) -> None:
    r = run(tmp_path)
    email = r.sign_up(household="Home")
    calls = request(r).calls
    assert calls[0][:2] == ("GET", BASE + "/api/v1/auth/csrf")
    assert calls[1][2]["data"]["email"] == email
    assert calls[1][2]["data"]["household_name"] == "Home"


def test_sign_up_raises_when_the_server_refuses(tmp_path: Path) -> None:
    with pytest.raises(RuntimeError, match="Sign-up failed: 409"):
        run(tmp_path, status=409).sign_up("taken@example.com")


def test_other_user_gets_its_own_page_and_the_same_folder(tmp_path: Path) -> None:
    r = run(tmp_path)
    other = r.other_user()
    assert other.page is not r.page
    assert other.folder == r.folder


def test_other_user_gets_its_own_context(tmp_path: Path) -> None:
    r = run(tmp_path)
    assert r.other_user().context is not r.context


TODAY = date.today().isoformat()


def test_run_dir_counts_up_across_the_branchs_runs(traced: Path) -> None:
    (traced / "2026-01-01-007-old").mkdir()
    (traced / "notes").mkdir()
    assert run_dir("flow") == traced / f"{TODAY}-008-flow"


def test_run_dir_starts_at_one(traced: Path) -> None:
    assert run_dir("flow").name == f"{TODAY}-001-flow"


def test_browse_writes_a_trace_per_user_in_its_run_folder(traced: Path) -> None:
    with browse(sign_up=False) as r:
        r.other_user()
    assert (traced / f"{TODAY}-001-flow" / "flow.trace.zip").exists()
    assert (traced / f"{TODAY}-001-flow" / "flow-other.trace.zip").exists()


def test_browse_keeps_earlier_runs(traced: Path) -> None:
    for _ in range(2):
        with browse(sign_up=False):
            pass
    assert (traced / f"{TODAY}-001-flow" / "flow.trace.zip").exists()
    assert (traced / f"{TODAY}-002-flow" / "flow.trace.zip").exists()


def test_browse_writes_the_trace_when_the_flow_raises(traced: Path) -> None:
    with pytest.raises(RuntimeError, match="boom"), browse(sign_up=False):
        raise RuntimeError("boom")
    assert (traced / f"{TODAY}-001-flow" / "flow.trace.zip").exists()
