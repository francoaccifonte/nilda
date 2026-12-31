"""Stand-ins for the Playwright objects `devtools.browse` drives."""

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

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


class BrokenTracing(Tracing):
    """A trace that cannot be saved, as when the browser crashed."""

    def stop(self, path: Path) -> None:
        raise RuntimeError("Target closed")
