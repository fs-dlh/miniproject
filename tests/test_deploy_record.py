"""TST-038 — a deploy evidence record is checked, not trusted.

DES-009 and DEC-011 say a deploy PASS counts only when the record carries the identifiers and the
ordering that make survival attributable, and that a record failing this is **rejected, not
downgraded**. Until RVW-075 that rule existed only in prose: the same actor deployed and certified,
and nothing read the record. This is the enforcer.

It runs wherever `docs/` is present (the repo checkout and DELIVER's suite), and skips inside the
image build, which excludes `docs/` — the same shape as TST-034 and TST-037.

A record already marked "Superseded by TCP-NNN" is history and is not validated: the point of
superseding is that the newer record carries the claim. If *every* record is superseded, the test
fails — a claim with no live evidence is exactly what this guards against.
"""

import re
from datetime import datetime
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "docs" / "sprints"

SUPERSEDED = re.compile(r"Superseded by TCP-\d+")
ISO = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z")
NAME = re.compile(r"`([a-z0-9_]+)")

# Every field DES-009 requires a live record to carry (RVW-074/075).
REQUIRED = (
    "url", "phase1_at", "phase2_at", "deploy_before", "deploy_after",
    "container_name_before", "container_name_after", "image_before", "image_after",
    "marker_id", "marker", "phase1_status", "phase2_status", "seed",
)


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _fields(text: str) -> dict[str, str]:
    """Map field name -> value from the record's markdown table.

    Handles combined rows (`marker_id` / `marker`) and unbackticked names (`seed`).
    """
    out: dict[str, str] = {}
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = _cells(line)
        if len(cells) < 2:
            continue
        names = NAME.findall(cells[0])
        if not names:
            first = cells[0].split()[0].strip("`*") if cells[0].split() else ""
            names = [first] if re.fullmatch(r"[a-z][a-z0-9_]*", first) else []
        for name in names:
            out.setdefault(name, cells[1])
    return out


def _instant(raw: str) -> datetime:
    match = ISO.search(raw)
    if not match:
        raise AssertionError(f"no ISO timestamp in {raw!r}")
    return _parse(match.group(0))


def _parse(stamp: str) -> datetime:
    text = stamp.replace("Z", "+00:00")
    if "." in text:
        head, frac = text.split(".")
        digits = re.match(r"\d+", frac).group(0)
        text = f"{head}.{(digits + '000000')[:6]}+00:00"
    return datetime.fromisoformat(text)


def _window(raw: str) -> tuple[datetime, datetime]:
    parts = re.split(r"→", raw)
    if len(parts) != 2:
        raise AssertionError(f"expected a 'start → finish' window, got {raw!r}")
    return _instant(parts[0]), _instant(parts[1])


def problems(text: str, name: str = "record") -> list[str]:
    """Return every way this record fails DES-009. Empty list == accepted."""
    fields = _fields(text)
    missing = [f for f in REQUIRED if f not in fields]
    if missing:
        return [f"{name}: missing required fields {missing}"]

    found: list[str] = []
    try:
        phase1, phase2 = _instant(fields["phase1_at"]), _instant(fields["phase2_at"])
        started, ended = _window(fields["deploy_after"])
    except AssertionError as exc:
        return [f"{name}: {exc}"]

    if not phase1 < started < ended < phase2:
        found.append(
            f"{name}: ordering violated — phase1 {phase1.isoformat()} / deploy "
            f"{started.isoformat()}→{ended.isoformat()} / phase2 {phase2.isoformat()}"
        )
    if fields["container_name_before"] == fields["container_name_after"]:
        found.append(f"{name}: same container before and after — that is a restart, not a redeploy")
    if fields["image_before"] == fields["image_after"]:
        found.append(f"{name}: same image manifest — no rebuild was observed")
    for key in ("phase1_status", "phase2_status"):
        if "0" not in fields[key]:
            found.append(f"{name}: {key} is {fields[key]!r}, not a zero exit status")
    if "Nothing to do" not in fields["seed"]:
        found.append(
            f"{name}: the seed witness is absent — a replacement container that seeds from empty "
            "cannot testify that /data survived"
        )
    return found


def _records() -> list[Path]:
    if not REPORTS.exists():
        pytest.skip("docs/ is excluded from the image build — no deploy record to check here")
    found = sorted(REPORTS.glob("sprint-*/test-reports/deploy-*.md"))
    if not found:
        pytest.skip("no deploy record in this project yet")
    return found


def test_TST_038_every_live_deploy_record_satisfies_the_evidence_contract():
    """TST-038 — DES-009/DEC-011: a live record must carry the identifiers and the ordering."""
    records = _records()
    live = [r for r in records if not SUPERSEDED.search(r.read_text())]
    assert live, (
        "every deploy record is marked superseded — the project is claiming a deployment with no "
        f"live evidence (found {len(records)} record(s), all historical)"
    )

    found: list[str] = []
    for record in live:
        found.extend(problems(record.read_text(), record.name))
    assert not found, "deploy evidence rejected:\n  " + "\n  ".join(found)

    # The check must be able to fail: remove the ordering proof from a passing record and it must
    # be rejected. Without this, a green run could mean the parser found nothing to complain about.
    text = live[0].read_text()
    broken = re.sub(r"(`phase2_at` \| \*\*`)[^`]+(`)", r"\g<1>2026-01-01T00:00:00Z\g<2>", text)
    assert broken != text, "the negative control did not modify the record — the check is vacuous"
    assert problems(broken, "negative-control"), (
        "a record whose phase 2 predates the redeploy was accepted — the enforcer is not enforcing"
    )
