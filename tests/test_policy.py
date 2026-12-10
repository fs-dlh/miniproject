"""Policy tests — rules about the project's shape, checked without running the app.

TST-027 — the coverage floor is enforced where the suite actually runs.
TST-032 — Playwright stays out of the runtime and dev groups, so it cannot enter the image.
"""

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _pyproject() -> dict:
    return tomllib.loads((ROOT / "pyproject.toml").read_text())


def test_TST_027_the_coverage_floor_is_enforced_where_the_suite_runs():
    """TST-027 — REQ-102: one owner for the floor, and the deployment runs it (RVW-039/040/045).

    The floor lives in `pyproject.toml → [tool.gse] coverage_floor`, not in `.gse/config.yaml`: the
    Docker build excludes `.gse/`, so a test that read it would fail inside the image (sprint-3
    delivery-integrity pass). The `Dockerfile` half runs only where the file is present — it is in the
    build context, but a test must not assume it.
    """
    config = _pyproject()
    floor = str(config["tool"]["gse"]["coverage_floor"])

    dockerfile = ROOT / "Dockerfile"
    if dockerfile.exists():
        test_cmd = re.search(r'^ARG TEST_CMD="(.+)"', dockerfile.read_text(), re.M)
        assert test_cmd, "the Dockerfile declares no TEST_CMD"
        assert f"--cov-fail-under={floor}" in test_cmd.group(1), (
            f"the image build runs {test_cmd.group(1)!r} without the {floor}% floor"
        )

    # the floor must not sit in the global addopts: a subset run cannot meet a whole-suite threshold
    addopts = config["tool"]["pytest"]["ini_options"].get("addopts", "")
    assert "--cov-fail-under" not in addopts, (
        "the floor is back in addopts; a single-file run would fail on coverage instead of on its tests"
    )


def test_TST_032_playwright_stays_out_of_the_runtime_and_dev_groups():
    """TST-032 — a lock file must not drag a browser into the image (RVW-043)."""
    config = _pyproject()
    runtime = config["project"]["dependencies"]
    dev = config["dependency-groups"]["dev"]
    visual = config["dependency-groups"]["visual"]

    assert not any("playwright" in dep for dep in runtime), "playwright is a runtime dependency"
    assert not any("playwright" in dep for dep in dev), "playwright is in the dev group, so the image gets it"
    assert any("playwright" in dep for dep in visual), "playwright is no longer declared in the visual group"
