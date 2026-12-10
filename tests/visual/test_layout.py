"""The visual claims of REQ-002, measured in a real browser.

TST-028 — no horizontal scroll, on every route, in three UI languages, at three viewports.
TST-029 — every visible control is at least 44×44 px, same matrix.
TST-030 — the recipe page is readable on a phone (title, ingredients and steps *visible*).
TST-031 — switching the UI language keeps the recipe text as written.

    tests/visual/run.sh                       # the pre-DELIVER gate (browsers installed once)
    uv run --group visual playwright install chromium

Excluded from the default run (`-m "not visual"`) and from the image build, so Playwright never enters
the container. `--no-cov` is required: a subset run cannot meet a floor that guards the full suite.
"""

import os
import re
import socket
import subprocess
import sys
import time
import urllib.request

import pytest

pytest.importorskip(
    "playwright.sync_api",
    reason="visual checks need the group: tests/visual/run.sh",
)

from playwright.sync_api import sync_playwright  # noqa: E402

from app import db  # noqa: E402
from seed import seed as seed_demo  # noqa: E402

pytestmark = pytest.mark.visual

VIEWPORTS = [(360, 640), (768, 1024), (1280, 800)]
LANGUAGES = ["en", "fr", "tr"]
MIN_TARGET = 44

# Every page the cook can reach, in the three languages she uses. The delete page and the 404 are
# English-only: they are layout risks, not translation risks (RVW-035, RVW-036).
LAYOUT_CASES = [(lang, path) for lang in LANGUAGES for path in ("/", "/recipes/{id}", "/new")]
LAYOUT_CASES += [("en", "/recipes/{id}/delete"), ("en", "/recipes/9999")]


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _tail(path, lines: int = 20) -> str:
    try:
        return "\n".join(path.read_text(errors="replace").splitlines()[-lines:])
    except OSError:
        return "<no log>"


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    """A real uvicorn process, on a throwaway database, with an allow-listed environment (RVW-044d)."""
    data_dir = tmp_path_factory.mktemp("visual")
    db_path = data_dir / "app.db"
    db.init(db_path)
    seed_demo(db_path)

    port = _free_port()
    log_path = data_dir / "uvicorn.log"
    log = log_path.open("wb")
    env = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "HOME": os.environ.get("HOME", str(data_dir)),
        "PORT": str(port),
        "HOST": "127.0.0.1",  # loopback only — the machine may also serve the home instance
        "DATA_DIR": str(data_dir),
        "DB_FILE": "app.db",
    }
    proc = subprocess.Popen(
        [sys.executable, "-m", "app"],
        env=env,
        stdout=log,  # a file, never a pipe: a full pipe would block the server mid-suite (RVW-044b)
        stderr=subprocess.STDOUT,
    )
    base = f"http://127.0.0.1:{port}"
    deadline = time.time() + 20
    while time.time() < deadline:
        if proc.poll() is not None:
            pytest.fail(f"the app exited before answering on {base}:\n{_tail(log_path)}")
        try:
            body = urllib.request.urlopen(base + "/", timeout=1).read().decode()
        except Exception:
            time.sleep(0.1)
            continue
        if "RecipeBox" in body:  # ours, not a stranger that grabbed the port (RVW-044a)
            break
    else:
        pytest.fail(f"the app never answered with its own page on {base}:\n{_tail(log_path)}")

    try:
        yield base
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)
        log.close()


@pytest.fixture(scope="module")
def recipe_id(server) -> int:
    """The id of the seeded French recipe, resolved — never assumed (RVW-032)."""
    page = urllib.request.urlopen(server + "/").read().decode()
    match = re.search(r'href="/recipes/(\d+)"[^>]*>Soupe', page) or re.search(
        r'href="/recipes/(\d+)"', page
    )
    assert match, "the list page carries no recipe link"
    return int(match.group(1))


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture
def page(browser):
    """A fresh context per test: no cookie or viewport leaks between tests (RVW-044c)."""
    context = browser.new_context()
    yield context.new_page()
    context.close()


def _open(page, server, recipe_id, lang, path):
    page.context.add_cookies([{"name": "lang", "value": lang, "url": server}])
    response = page.goto(server + path.format(id=recipe_id), wait_until="load")
    assert response is not None, f"{path} returned no response"
    expected = 404 if path == "/recipes/9999" else 200
    assert response.status == expected, f"{path} answered {response.status}, expected {expected}"


@pytest.mark.parametrize("width,height", VIEWPORTS)
@pytest.mark.parametrize("lang,path", LAYOUT_CASES)
def test_TST_028_no_horizontal_scroll(page, server, recipe_id, lang, path, width, height):
    """TST-028 — REQ-002 c4: nothing overflows sideways, and nothing is silently clipped."""
    page.set_viewport_size({"width": width, "height": height})
    _open(page, server, recipe_id, lang, path)

    overflow = page.evaluate(
        """() => {
          const out = [];
          const doc = document.documentElement;
          if (doc.scrollWidth > window.innerWidth + 1) {
            out.push(['document', doc.scrollWidth, window.innerWidth]);
          }
          // clipping inside a container is invisible at document level — check each box too
          document.querySelectorAll('a, h1, h2, li, p, input, button, select, textarea').forEach((el) => {
            if (el.scrollWidth > el.clientWidth + 1) {
              out.push([el.tagName.toLowerCase(), el.scrollWidth, el.clientWidth]);
            }
          });
          return out;
        }"""
    )
    assert not overflow, f"{path} [{lang}] at {width}x{height}: overflow {overflow}"


@pytest.mark.parametrize("width,height", VIEWPORTS)
@pytest.mark.parametrize("lang,path", LAYOUT_CASES)
def test_TST_029_tap_targets_are_at_least_44px(page, server, recipe_id, lang, path, width, height):
    """TST-029 — REQ-002 c4: every visible control is at least 44×44 px."""
    page.set_viewport_size({"width": width, "height": height})
    _open(page, server, recipe_id, lang, path)

    too_small = page.evaluate(
        """(min) => Array.from(document.querySelectorAll('a, button, input, select, textarea'))
            .filter((el) => {
              const rect = el.getBoundingClientRect();
              const style = getComputedStyle(el);
              return rect.width > 0 && rect.height > 0
                && style.visibility !== 'hidden' && style.display !== 'none';
            })
            .map((el) => {
              const rect = el.getBoundingClientRect();
              return {
                tag: el.tagName.toLowerCase(),
                text: (el.textContent || el.value || el.getAttribute('name') || '').trim().slice(0, 40),
                width: Math.round(rect.width),
                height: Math.round(rect.height),
              };
            })
            .filter((box) => box.width < min || box.height < min)""",
        MIN_TARGET,
    )
    assert not too_small, f"{path} [{lang}] at {width}x{height}: targets under {MIN_TARGET}px: {too_small}"


def test_TST_030_the_recipe_page_is_readable_on_a_phone(page, server, recipe_id):
    """TST-030 — REQ-002 c4: title, ingredients and numbered steps are *visible* at 360×640."""
    page.set_viewport_size({"width": 360, "height": 640})
    _open(page, server, recipe_id, "en", "/recipes/{id}")

    assert page.locator("h1").is_visible()
    assert page.locator("ul li").first.is_visible(), "the ingredients are rendered but not visible"
    assert page.locator("ol li").first.is_visible(), "the steps are rendered but not visible"
    assert page.locator("ul li").first.inner_text().strip(), "the first ingredient is empty"


def test_TST_031_language_switch_keeps_the_recipe_text(page, server, recipe_id):
    """TST-031 — REQ-004 c1-c2: the labels switch, the recipe text does not."""
    page.set_viewport_size({"width": 360, "height": 640})
    _open(page, server, recipe_id, "en", "/recipes/{id}")

    title_before = page.locator("h1").inner_text().strip()
    ingredients_before = page.locator("ul li").all_inner_texts()
    headings_before = [page.locator("h2").nth(i).inner_text() for i in range(page.locator("h2").count())]

    _open(page, server, recipe_id, "tr", "/recipes/{id}")

    assert title_before == "Soupe à l'oignon"
    assert page.locator("h1").inner_text().strip() == title_before
    assert page.locator("ul li").all_inner_texts() == ingredients_before

    headings_after = [page.locator("h2").nth(i).inner_text() for i in range(page.locator("h2").count())]
    assert headings_after != headings_before, "the labels did not switch to Turkish"
    assert "Malzemeler" in headings_after and "Adımlar" in headings_after
