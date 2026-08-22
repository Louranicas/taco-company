#!/usr/bin/env python3
"""On-demand MEGAFLEX surface cluster.

taco.megaflex.cluster.v1 — observe Google/Linear/Airtable/Hostinger/Composio
plus fabric doctor. Exit 0 after a completed write. Never send mail, never
VPS mutate, never call fabric -p when hollow. GitHub: two repos only.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/mnt/mint-nvme15t/advanced-claude-workspace/Hermes/workspace")
COMPANY = ROOT / "taco-company"
RECEIPTS = COMPANY / "receipts" / "megaflex"
SCHEMA = "taco.megaflex.cluster.v1"
PY_CANDIDATES = [
    Path(
        "/mnt/mint-nvme15t/advanced-claude-workspace/Hermes/hermes-agent/.venv/bin/python"
    ),
    Path(
        "/mnt/mint-nvme15t/advanced-claude-workspace/Hermes/hermes-agent/venv/bin/python"
    ),
]
GAPI_REL = Path(
    "/mnt/mint-nvme15t/advanced-claude-workspace/Hermes/hermes-agent/skills/productivity/google-workspace/scripts/google_api.py"
)
LIN = Path(
    "/mnt/mint-nvme15t/advanced-claude-workspace/Hermes/skills/productivity/linear/scripts/linear_api.py"
)
DRIVE_ROOT = "1bJQ1VXJOayLTNjF_0EIVUunNJA3mRD3h"
DOC_HUB = "1m1pGlqdWpZSth1o_X68RomjWxyFWGFiXH5r2_sQTUVI"
SHEET_OPS = "1ZccwJlsEzj-LLNmS0lmeue53dpPn8kDQPA5I13wkw9s"


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _run(cmd: list[str], timeout: int = 40, env: dict | None = None) -> dict:
    e = os.environ.copy()
    if env:
        e.update(env)
    try:
        p = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            env=e,
            check=False,
        )
        return {
            "rc": p.returncode,
            "out": p.stdout or "",
            "err": (p.stderr or "")[:800],
        }
    except (OSError, subprocess.SubprocessError) as ex:
        return {"rc": 99, "out": "", "err": str(ex)[:400]}


def _hermes_py() -> str:
    for p in PY_CANDIDATES:
        if p.is_file() and os.access(p, os.X_OK):
            return str(p)
    return sys.executable


def _jsonish(text: str):
    t = (text or "").strip()
    if not t:
        return None
    if t.startswith("Using config"):
        t = t.split("\n", 1)[-1]
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        start = t.find("{")
        start_l = t.find("[")
        idxs = [i for i in (start, start_l) if i >= 0]
        if not idxs:
            return None
        i = min(idxs)
        try:
            return json.loads(t[i:])
        except json.JSONDecodeError:
            return None


def is_hollow(text: str) -> bool:
    t = (text or "").lower()
    return "weekly limit" in t or "you've hit your weekly" in t


def _parse_herdr(version_text: str, status_text: str) -> dict:
    version = (version_text or "").strip().removeprefix("herdr ") or None
    section = None
    server = {}
    for line in (status_text or "").splitlines():
        if line and not line[0].isspace() and line.endswith(":"):
            section = line[:-1]
            continue
        if section != "server" or ":" not in line:
            continue
        key, value = line.strip().split(":", 1)
        server[key] = value.strip()

    protocol_text = server.get("protocol", "")
    protocol = int(protocol_text) if protocol_text.isdigit() else None
    running = server.get("status") == "running"
    return {
        "ok": version is not None and running and protocol is not None,
        "version": version,
        "running": running,
        "protocol": protocol,
    }


def build_receipt(*, fabric: dict, surfaces: dict) -> dict:
    f = dict(fabric)
    f["authority_weight"] = 0
    ok_n = sum(1 for s in surfaces.values() if isinstance(s, dict) and s.get("ok"))
    return {
        "schema": SCHEMA,
        "ts": datetime.now(timezone.utc).isoformat(),
        "effects_authorized": False,
        "github_scope": ["Louranicas/taco-company", "Louranicas/hermes-agent"],
        "fabric": f,
        "surfaces": surfaces,
        "ok_surfaces": ok_n,
        "n_surfaces": len(surfaces),
        "fabric_invoke": not bool(f.get("hollow")),
        "next_hop": "python3 taco-company/ops/synops/megaflex_cluster.py",
        "falsifier": "fabric.hollow weekly-limit until 2026-08-23 17:00 AEST"
        if f.get("hollow")
        else None,
    }


def probe() -> dict:
    py = _hermes_py()
    gapi = [py, str(GAPI_REL)]
    # Linear helper reads ~/.hermes/.env itself; do not dump secrets here.
    surfaces = {}

    doc = _run(["taco-fabric", "doctor"], timeout=25)
    reset = datetime(2026, 8, 23, 7, 0, tzinfo=timezone.utc)
    hollow = is_hollow(doc["out"] + doc["err"]) or datetime.now(timezone.utc) < reset
    fabric_meta = {
        "ok": doc["rc"] == 0,
        "hollow": hollow,
        "doctor_ok": doc["rc"] == 0,
        "doctor_rc": doc["rc"],
        "note": "advisory only; do not -p while hollow",
    }

    herdr_version = _run(["herdr", "--version"], timeout=10)
    herdr_status = _run(["herdr", "status"], timeout=10)
    herdr = _parse_herdr(herdr_version["out"], herdr_status["out"])
    herdr["ok"] = herdr["ok"] and herdr_version["rc"] == 0 and herdr_status["rc"] == 0
    surfaces["herdr"] = herdr

    gmail = _run(gapi + ["gmail", "search", "in:inbox", "--max", "3"], timeout=40)
    gj = _jsonish(gmail["out"])
    surfaces["google_gmail"] = {
        "ok": gmail["rc"] == 0 and isinstance(gj, list),
        "n": len(gj) if isinstance(gj, list) else 0,
        "lane": "WS1",
    }
    cal = _run(gapi + ["calendar", "list"], timeout=40)
    cj = _jsonish(cal["out"])
    surfaces["google_calendar"] = {
        "ok": cal["rc"] == 0 and isinstance(cj, list),
        "n": len(cj) if isinstance(cj, list) else 0,
        "lane": "WS2",
        "empty_ok": True,
    }
    drv = _run(gapi + ["drive", "get", DRIVE_ROOT], timeout=40)
    dj = _jsonish(drv["out"])
    surfaces["google_drive"] = {
        "ok": drv["rc"] == 0 and isinstance(dj, dict) and dj.get("id") == DRIVE_ROOT,
        "name": (dj or {}).get("name") if isinstance(dj, dict) else None,
        "lane": "WS3",
    }
    docs = _run(gapi + ["docs", "get", DOC_HUB], timeout=40)
    doj = _jsonish(docs["out"])
    surfaces["google_docs"] = {
        "ok": docs["rc"] == 0
        and isinstance(doj, dict)
        and doj.get("documentId") == DOC_HUB,
        "title": (doj or {}).get("title") if isinstance(doj, dict) else None,
        "lane": "WS4",
    }
    sh = _run(gapi + ["sheets", "get", SHEET_OPS, "A1:F3"], timeout=40)
    sj = _jsonish(sh["out"])
    surfaces["google_sheets"] = {
        "ok": sh["rc"] == 0 and isinstance(sj, list) and len(sj) >= 1,
        "rows": len(sj) if isinstance(sj, list) else 0,
        "lane": "WS4",
    }

    lin = _run([sys.executable, str(LIN), "whoami"], timeout=25)
    lj = _jsonish(lin["out"])
    surfaces["linear"] = {
        "ok": lin["rc"] == 0 and isinstance(lj, dict) and "id" in lj,
        "name": (lj or {}).get("name") if isinstance(lj, dict) else None,
    }

    at = _run(
        [sys.executable, str(COMPANY / "scripts" / "airtable_ctl.py"), "whoami"],
        timeout=30,
    )
    surfaces["airtable_native"] = {
        "ok": at["rc"] == 0 and "LIVE_OK" in at["out"],
        "bases": 1 if "appFwHM3YaAUq2Xmp" in at["out"] else 0,
    }

    env_h = os.environ.copy()
    env_h["PATH"] = str(Path.home() / ".local/bin") + ":" + env_h.get("PATH", "")
    hv = _run(["hostinger-vps", "get", "--format", "json"], timeout=25, env=env_h)
    hj = _jsonish(hv["out"])
    if isinstance(hj, list) and hj:
        hj = hj[0]
    surfaces["hostinger"] = {
        "ok": hv["rc"] == 0 and isinstance(hj, dict) and hj.get("id") == 1828956,
        "state": (hj or {}).get("state") if isinstance(hj, dict) else None,
        "plan": (hj or {}).get("plan") if isinstance(hj, dict) else None,
    }

    env_c = os.environ.copy()
    env_c["PATH"] = str(Path.home() / ".composio") + ":" + env_c.get("PATH", "")
    cw = _run(["composio", "whoami"], timeout=25, env=env_c)
    cc = _run(["composio", "connections", "list"], timeout=30, env=env_c)
    cd = _jsonish(cc["out"]) or {}
    active = []
    expired = []
    if isinstance(cd, dict):
        for tk, rows in cd.items():
            if not isinstance(rows, list):
                continue
            if any((r.get("status") or "").upper() == "ACTIVE" for r in rows):
                active.append(tk)
            elif any((r.get("status") or "").upper() == "EXPIRED" for r in rows):
                expired.append(tk)
    surfaces["composio"] = {
        "ok": cw["rc"] == 0,
        "active": sorted(set(active)),
        "expired": sorted(set(expired)),
        "airtable_active": "airtable" in active,
        "parse_ok": isinstance(cd, dict) and bool(cd),
    }

    return build_receipt(fabric=fabric_meta, surfaces=surfaces)


def main() -> int:
    RECEIPTS.mkdir(parents=True, exist_ok=True)
    rec = probe()
    stamp = _now()
    dated = RECEIPTS / f"cluster-{stamp}.json"
    latest = RECEIPTS / "cluster-latest.json"
    text = json.dumps(rec, indent=2) + "\n"
    dated.write_text(text)
    latest.write_text(text)
    print(
        json.dumps(
            {
                "schema": SCHEMA,
                "ok_surfaces": rec["ok_surfaces"],
                "n_surfaces": rec["n_surfaces"],
                "fabric_hollow": rec.get("fabric", {}).get("hollow"),
                "airtable_composio": rec["surfaces"]
                .get("composio", {})
                .get("airtable_active"),
                "receipt": str(dated),
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
