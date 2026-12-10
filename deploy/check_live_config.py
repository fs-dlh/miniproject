#!/usr/bin/env python3
"""Compare the committed deployment configuration against the live Coolify application.

`deploy/coolify.json` says what the deployment must look like. This script asks the instance what it
actually is and reports every difference, so a setting that exists only in the Coolify UI cannot drift
away from the repository unnoticed (RVW-090). It is an operator check, not a pytest test: it needs the
API token, which the test suite must never carry.

Usage:  python3 deploy/check_live_config.py
Exit:   0 if live == committed, 1 on any drift, 2 if the file or the credentials are missing.
"""

import json
import subprocess
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "deploy" / "coolify.json"


def load_config(path: Path) -> dict:
    """JSON, read with the standard library: adding a YAML dependency for this would spend budget on nothing."""
    return json.loads(path.read_text(encoding="utf-8"))


def env(key: str) -> str:
    out = subprocess.run(
        [sys.executable, str(ROOT / ".opencode/tools/deploy.py"), "env-get", key],
        capture_output=True, text=True, check=True,
    ).stdout
    return json.loads(out)["value"]


def api(base: str, token: str, path: str) -> dict:
    req = Request(f"{base}/api/v1{path}",
                  headers={"Authorization": f"Bearer {token}", "Accept": "application/json"})
    try:
        return json.loads(urlopen(req, timeout=60).read() or "{}")
    except HTTPError as exc:
        sys.exit(f"GET {path} failed {exc.code}: {exc.read().decode()[:200]}")


def main() -> int:
    if not CONFIG.exists():
        print(f"missing {CONFIG}", file=sys.stderr)
        return 2
    want = load_config(CONFIG)
    uuid = want["app"]["uuid"]
    base = env("COOLIFY_URL").rstrip("/")
    token = env("COOLIFY_API_TOKEN")

    app = api(base, token, f"/applications/{uuid}")
    stores = api(base, token, f"/applications/{uuid}/storages")

    checks = {
        "url": (app.get("fqdn"), want["app"]["url"]),
        "build pack": (app.get("build_pack"), want["build"]["pack"]),
        "dockerfile": (app.get("dockerfile_location"), want["build"]["dockerfile"]),
        "port": (str(app.get("ports_exposes") or ""), str(want["build"]["port"])),
        "storage": (
            sorted(s.get("mount_path") for s in stores.get("persistent_storages") or []),
            sorted(s["mount_path"] for s in want["storage"]),
        ),
        "post-deployment command": (
            app.get("post_deployment_command"),
            " ".join(want["post_deployment_command"].split()),
        ),
    }

    drift = 0
    for name, (live, committed) in checks.items():
        live_s = " ".join(str(live).split()) if isinstance(live, str) else live
        if live_s == committed:
            print(f"  ok    {name}")
        else:
            drift += 1
            print(f"  DRIFT {name}\n        live:      {live_s}\n        committed: {committed}")
    print(f"\n{drift} difference(s)" if drift else "\nlive configuration matches deploy/coolify.json")
    return 1 if drift else 0


if __name__ == "__main__":
    sys.exit(main())
