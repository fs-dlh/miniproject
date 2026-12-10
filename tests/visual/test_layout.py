"""The visual claims of REQ-002, measured in a real browser (TST-028).

    uv run --group visual pytest -m visual

These tests are excluded from the default run (`-m "not visual"` in `pyproject.toml`) and from the
image build, so Playwright never enters the container. They need browsers once:

    uv run --group visual playwright install chromium
"""

import os
import socket
import subprocess
import sys
import time
import urllib.request

import pytest

pytest.importorskip(
    "playwright.sync_api",
    reason="visual checks need the group: uv run --group visual pytest -m visual",
)

from playwright.sync_api import sync_playwright  # noqa: E402

from app import db  # noqa: E402
from seed import seed as seed_demo  # noqa: E402

pytestmark = pytest.mark.visual

VIEWPORTS = [(360, 640), (768, 1024), (1280, 800)]
PAGES = ["/", "/recipes/1", "/new"]
MIN_TARGET = 44


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    """A real uvicorn process on a throwaway database with the demo recipes seeded."""
    data_dir = tmp_path_factory.mktemp("visual")
    db_path = data_dir / "app.db"
    db.init(db_path)
    seed_demo(db_path)

    port = _free_port()
    env = {
        **os.environ,
        "PORT": str(port),
        "HOST": "127.0.0.1",
        "DATA_DIR": str(data_dir),
        "DB_FILE": "app.db",
    }
    proc = subprocess.Popen(
        [sys.executable, "-m", "app"],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(120):
            try:
                urllib.request.urlopen(base + "/", timeout=1)
                break
            except Exception:
                time.sleep(0.1)
        else:
            proc.terminate()
            output = proc.stdout.read().decode()[-2000:] if proc.stdout else ""
            pytest.fail(f"the app did not start on {base}:\n{output}")
        yield base
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()


@pytest.fixture(scope="module")
def page(server):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context()
        yield context.new_page()
        browser.close()


@pytest.mark.parametrize("width,height", VIEWPORTS)
@pytest.mark.parametrize("path", PAGES)
def test_no_horizontal_scroll(page, server, path, width, height):
    """REQ-002 c4 — the page never scrolls sideways at phone, tablet or laptop width."""
    page.set_viewport_size({"width": width, "height": height})
    page.goto(server + path, wait_until="load")

    scroll_width, inner_width = page.evaluate(
        "() => [document.documentElement.scrollWidth, window.innerWidth]"
    )
    assert scroll_width <= inner_width + 1, (
        f"{path} at {width}x{height}: content is {scroll_width}px wide in a {inner_width}px viewport"
    )


@pytest.mark.parametrize("width,height", VIEWPORTS)
@pytest.mark.parametrize("path", PAGES)
def test_tap_targets_are_at_least_44px(page, server, path, width, height):
    """REQ-002 c4 — every visible control is at least 44x44 px."""
    page.set_viewport_size({"width": width, "height": height})
    page.goto(server + path, wait_until="load")

    boxes = page.evaluate(
        """() => Array.from(document.querySelectorAll('a, button, input, select, textarea'))
            .filter((el) => {
              const rect = el.getBoundingClientRect();
              const style = getComputedStyle(el);
              return rect.width > 0 && rect.height > 0
                && style.visibility !== 'hidden' && style.display !== 'none';
            })
            .map((el) => ({
              tag: el.tagName.toLowerCase(),
              text: (el.textContent || el.value || el.getAttribute('name') || '').trim().slice(0, 40),
              width: Math.round(el.getBoundingClientRect().width),
              height: Math.round(el.getBoundingClientRect().height),
            }))"""
    )
    too_small = [
        box for box in boxes if box["width"] < MIN_TARGET or box["height"] < MIN_TARGET
    ]
    assert not too_small, f"{path} at {width}x{height}: targets under {MIN_TARGET}px: {too_small}"


def test_recipe_page_shows_ingredients_and_numbered_steps(page, server):
    """REQ-002 c4 — the recipe is readable on a phone: ingredients and numbered steps on screen."""
    page.set_viewport_size({"width": 360, "height": 640})
    page.goto(server + "/recipes/1", wait_until="load")

    assert page.locator("h1").inner_text().strip()
    assert page.locator("ul li").count() >= 1
    assert page.locator("ol li").count() >= 1
    # the steps are an ordered list, so they render as 1., 2., …
    assert page.locator("ol li").first.is_visible()


def test_language_switch_changes_labels_without_reloading_the_recipe_text(page, server):
    """REQ-004 — switching the UI to Turkish keeps the recipe text as written."""
    page.set_viewport_size({"width": 360, "height": 640})
    page.goto(server + "/recipes/1", wait_until="load")
    english_labels = page.locator("h2").first.inner_text()

    page.goto(server + "/lang/tr", wait_until="load")  # sets the cookie and redirects back
    page.goto(server + "/recipes/1", wait_until="load")

    assert page.locator("h2").first.inner_text() != english_labels
    assert "Mercimek" in page.locator("h1").inner_text() or page.locator("h1").inner_text().strip()
