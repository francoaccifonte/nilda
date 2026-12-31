"""Drive a running nilda in Chromium as a fresh user, saving numbered screenshots.

with browse() as run:
    run.page.goto(run.url("/"))
    run.shot("home")
"""

import subprocess
import sys
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from playwright.sync_api import APIResponse, Browser, Page, sync_playwright

CHROMIUM = "/usr/bin/chromium"
PASSWORD = "verify-password-1"


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], capture_output=True, text=True, check=True
    ).stdout.strip()


def screenshot_dir() -> Path:
    """<main checkout>/.screenshots/<branch>, the same for every worktree."""
    common = git("rev-parse", "--path-format=absolute", "--git-common-dir")
    branch = git("branch", "--show-current").replace("/", "-")
    return Path(common).parent / ".screenshots" / branch


def run_dir(name: str) -> Path:
    """<branch dir>/<YYYY-MM-DD>-<NNN>-<name>, NNN counting up per branch."""
    branch = screenshot_dir()
    numbers = [int(p.name[11:14]) for p in branch.glob("????-??-??-[0-9][0-9][0-9]-*")]
    number = max(numbers, default=0) + 1
    return branch / f"{date.today().isoformat()}-{number:03d}-{name}"


class Run:
    def __init__(
        self, browser: Browser, base_url: str, folder: Path, name: str
    ) -> None:
        self.browser = browser
        self.context = browser.new_context()
        self.context.tracing.start(screenshots=True, snapshots=True, sources=True)
        self.page: Page = self.context.new_page()
        self.base_url = base_url
        self.folder = folder
        self.name = name
        self.others: list[Run] = []
        folder.mkdir(parents=True, exist_ok=True)

    def save_trace(self) -> Path:
        path = self.folder / f"{self.name}.trace.zip"
        self.context.tracing.stop(path=path)
        print(path)
        return path

    def url(self, path: str) -> str:
        return self.base_url + path

    def shot(self, step: str) -> Path:
        number = len(list(self.folder.glob("*.png"))) + 1
        path = self.folder / f"{number:02d}-{step}.png"
        self.page.screenshot(path=path, full_page=True)
        print(path)
        return path

    def api(self, method: str, path: str, data: object = None) -> APIResponse:
        cookies = self.page.context.cookies()
        token = next((c["value"] for c in cookies if c["name"] == "csrftoken"), "")
        headers = {"X-CSRFToken": token, "Referer": self.base_url}
        url = self.url("/api/v1" + path)
        return self.page.request.fetch(url, method=method, data=data, headers=headers)

    def sign_up(self, email: str = "", household: str = "Verify") -> str:
        email = email or f"verify-{uuid.uuid4().hex[:8]}@example.com"
        self.page.request.get(self.url("/api/v1/auth/csrf"))
        body = {"email": email, "password": PASSWORD, "household_name": household}
        response = self.api("POST", "/auth/signup", body)
        if not response.ok:
            raise RuntimeError(f"Sign-up failed: {response.status} {response.text()}")
        return email

    def other_user(self) -> Run:
        """A second, signed-out user in its own cookie jar, sharing the folder."""
        other = Run(self.browser, self.base_url, self.folder, self.name + "-other")
        self.others.append(other)
        return other


@contextmanager
def browse(
    base_url: str = "http://localhost:8765", sign_up: bool = True
) -> Iterator[Run]:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=CHROMIUM)
        name = Path(sys.argv[0]).stem
        run = Run(browser, base_url, run_dir(name), name)
        try:
            if sign_up:
                run.sign_up()
            yield run
        finally:
            for traced in [run, *run.others]:
                traced.save_trace()
            browser.close()
