#!/usr/bin/env python3
"""Push suite 4 (ptr) to dzianisv/NonFinancialAdviceAgents main via the
GitHub Git Data API, using gh_api.py for auth. Usage: python3 push_ptr.py
Re-reads main HEAD at push time (no force-push; fails if the ref moved).
Files pushed: the ptr suite + the PLAN.md status line only.
"""
import base64
import json
import subprocess
import sys

GH = ["python3", "/home/hatch/workspace/custom-connectors/custom.github/bin/gh_api.py"]
REPO = "dzianisv/NonFinancialAdviceAgents"
ROOT = "/home/hatch/workspace/backtest"

FILES = [
    "backtests/ptr/ptr_backtest.py",
    "backtests/ptr/README.md",
    "backtests/ptr/ptr-backtest-2026-12-12.json",
    "backtests/ptr/data/ptr-trades-2020-2026.json.gz",
    "backtests/ptr/merge_ptr_cache.py",
    "backtests/ptr/salvage_cache.py",
    "backtests/ptr/report/img/ptr-oos-median.png",
    "backtests/PLAN.md",
]


def gh(method, path, data=None):
    args = GH + [method, path]
    if data is not None:
        payload = "/tmp/push_ptr_payload.json"
        with open(payload, "w") as f:
            json.dump(data, f)
        args += ["--data", "@" + payload]
    out = subprocess.run(args, capture_output=True, text=True, timeout=600)
    if out.returncode != 0:
        print(out.stdout, out.stderr, file=sys.stderr)
        raise SystemExit(f"gh_api {method} {path} failed rc={out.returncode}")
    body = out.stdout.split("\n", 1)[1] if "\n" in out.stdout else ""
    status = out.stdout.split("\n", 1)[0]
    if not status.startswith("HTTP 2"):
        print(out.stdout[:2000], out.stderr[:1000], file=sys.stderr)
        raise SystemExit(f"gh_api {method} {path} -> {status}")
    return json.loads(body) if body.strip() else {}


def main():
    ref = gh("GET", f"/repos/{REPO}/git/ref/heads/main")
    head = ref["object"]["sha"]
    print("main HEAD:", head)
    head_commit = gh("GET", f"/repos/{REPO}/git/commits/{head}")
    base_tree = head_commit["tree"]["sha"]
    print("base tree:", base_tree)

    entries = []
    for rel in FILES:
        with open(f"{ROOT}/{rel}", "rb") as f:
            raw = f.read()
        blob = gh("POST", f"/repos/{REPO}/git/blobs",
                  {"content": base64.b64encode(raw).decode(),
                   "encoding": "base64"})
        print(f"blob {rel} ({len(raw)} bytes) -> {blob['sha'][:10]}")
        entries.append({"path": rel, "mode": "100644", "type": "blob",
                        "sha": blob["sha"]})

    tree = gh("POST", f"/repos/{REPO}/git/trees",
              {"base_tree": base_tree, "tree": entries})
    print("tree:", tree["sha"])

    commit = gh("POST", f"/repos/{REPO}/git/commits",
                {"message": "backtests: ptr suite — filing-date signal vs "
                            "random timing (21d PASS, 42d INCONCLUSIVE, "
                            "63d FAIL OOS)",
                 "tree": tree["sha"], "parents": [head]})
    print("commit:", commit["sha"])

    upd = gh("PATCH", f"/repos/{REPO}/git/refs/heads/main",
             {"sha": commit["sha"], "force": False})
    print("main now:", upd["object"]["sha"])
    assert upd["object"]["sha"] == commit["sha"]
    print("PUSHED", commit["sha"])


if __name__ == "__main__":
    main()
