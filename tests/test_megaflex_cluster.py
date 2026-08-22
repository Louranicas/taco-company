from __future__ import annotations

import importlib.util
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "ops" / "synops" / "megaflex_cluster.py"


def load():
    spec = importlib.util.spec_from_file_location("megaflex_cluster", MODULE)
    assert spec and spec.loader
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_weekly_limit_is_hollow():
    m = load()
    assert m.is_hollow(
        "You've hit your weekly limit · resets Aug 23, 5pm (Australia/Sydney)"
    )
    assert m.is_hollow("ok_steps=3\nYou've hit your weekly limit")


def test_real_advisory_is_not_hollow():
    m = load()
    assert not m.is_hollow(
        "Edge-of-chaos Class-IV: store like order, process like chaos."
    )


def test_receipt_schema_and_fabric_has_zero_authority():
    m = load()
    rec = m.build_receipt(
        fabric={
            "doctor_ok": True,
            "shim_http": 200,
            "hollow": True,
            "note": "weekly-limit",
        },
        surfaces={"google": {"ok": True}, "linear": {"ok": True}},
    )
    assert rec["schema"] == "taco.megaflex.cluster.v1"
    assert rec["fabric"]["authority_weight"] == 0
    assert rec["effects_authorized"] is False
    assert rec["github_scope"] == ["Louranicas/taco-company", "Louranicas/hermes-agent"]


def test_parse_herdr_version_and_status():
    m = load()
    status = """client:
  version: 0.8.0-heb.1
  channel: stable
  protocol: 20

server:
  status: running
  version: 0.8.0-heb.1
  protocol: 20
  compatible: yes
"""

    assert m._parse_herdr("herdr 0.8.0-heb.1\n", status) == {
        "ok": True,
        "version": "0.8.0-heb.1",
        "running": True,
        "protocol": 20,
    }
