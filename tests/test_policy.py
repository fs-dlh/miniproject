"""Policy tests — rules about the project's shape, checked without running the app.

TST-027 — the coverage floor is enforced where the suite actually runs.
TST-032 — Playwright stays out of the runtime and dev groups, so it cannot enter the image.
"""

import re
import tomllib

import pytest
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


def _defined_ids() -> set[str]:
    """TST ids attached to an actual test definition — not merely mentioned in a file.

    Two accepted shapes, both used in this project:
      * the id is in the function name: `def test_TST_017_…`
      * the id is in a comment within 3 lines above a `def test_…` line
    Shell suites (`tests/e2e/*.sh`) are accepted when the id appears in their header, because the file
    *is* the test.
    """
    found: set[str] = set()
    tests_root = ROOT / "tests"

    for path in tests_root.rglob("*.py"):
        lines = path.read_text(errors="replace").splitlines()
        for index, line in enumerate(lines):
            match = re.match(r"\s*def (test_\w+)", line)
            if not match:
                continue
            found |= {f"TST-{n}" for n in re.findall(r"TST_(\d{3})", match.group(1))}
            for back in range(1, 4):
                if index - back < 0:
                    break
                found |= set(re.findall(r"(TST-\d{3})", lines[index - back]))

    for path in (tests_root / "e2e").glob("*.sh"):
        header = "\n".join(path.read_text(errors="replace").splitlines()[:10])
        found |= set(re.findall(r"(TST-\d{3})", header))

    return found


def test_TST_034_every_declared_tst_has_a_test_definition():
    """TST-034 — REQ-102 c1: a declared TST must be backed by a test, not by a comment (RVW-055).

    Reads `pyproject.toml -> [tool.gse] declared_tsts`, which ships with the image, so this runs in the
    build too (RVW-056). TST-037 checks that the manifest matches the strategies.
    """
    declared = set(_pyproject()["tool"]["gse"]["declared_tsts"])
    assert declared, "declared_tsts is empty — the manifest lost its content"

    defined = _defined_ids()
    missing = sorted(tst for tst in declared if tst not in defined)
    assert not missing, (
        f"declared in the manifest but backed by no test definition in tests/: {missing}"
    )


def test_TST_037_the_manifest_matches_the_strategies():
    """TST-037 — REQ-102 c1: the shipped manifest and the strategies cannot drift apart (RVW-056)."""
    sprints = ROOT / "docs" / "sprints"
    if not sprints.exists():
        pytest.skip("docs/ is excluded from the image build — TST-034 still runs there on the manifest")

    declared = {m.group(1) for m in re.finditer(r"^### (TST-\d{3})", open_strategies(sprints), re.M)}
    manifest = set(_pyproject()["tool"]["gse"]["declared_tsts"])

    assert declared == manifest, (
        f"strategies declare {sorted(declared - manifest)}, manifest has {sorted(manifest - declared)}"
    )


def open_strategies(sprints) -> str:
    return "\n".join(p.read_text() for p in sorted(sprints.glob("sprint-*/test-strategy.md")))
