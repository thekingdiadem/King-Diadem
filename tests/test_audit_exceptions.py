"""ช่องโหว่ของไลบรารี: เมื่อไหร่ CI แดง เมื่อไหร่แค่เตือน (scripts/audit_deps.py)

22 ธ.ค. 2569 ช่องโหว่ใหม่ของ Pillow ที่ยังไม่มีรุ่นแก้ทำให้ทุก PR แดงพร้อมกัน ทั้งที่ไม่มีใครแก้อะไรใน PR นั้นได้
เคยยกเว้นด้วย --ignore-vuln ซึ่งต้องมีคนจำมาลบ ตอนนี้ไม่มีข้อยกเว้นแล้ว: มีรุ่นแก้เมื่อไหร่ก็นับเหมือนช่องโหว่อื่นเอง"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from scripts import audit_deps as A

ROOT = Path(__file__).resolve().parent.parent
FLOWS = {p.name: p.read_text(encoding="utf-8") for p in (ROOT / ".github" / "workflows").glob("*.yml")}
NOW = datetime(2027, 1, 10, tzinfo=timezone.utc)
PILLOW = "CVE-2026-137940"


def _report(fixes, vid="GHSA-aaaa", aliases=(PILLOW,)):
    return {"dependencies": [{"name": "ok", "version": "1", "vulns": []},
                             {"name": "pillow", "version": "13.0.0",
                              "vulns": [{"id": vid, "aliases": list(aliases), "fix_versions": fixes}]}]}


def _out(days):
    return lambda name, ver: None if days is None else NOW - timedelta(days=days)


@pytest.mark.parametrize("fixes,days,fix,block", [
    ([], 0, None, False),                    # ยังไม่มีรุ่นแก้
    (["13.1.0"], None, None, False),         # ประกาศเลขรุ่นแล้ว แต่ยังไม่ขึ้น PyPI
    (["13.1.0"], 1, "13.1.0", False),        # เพิ่งออก
    (["13.1.0"], 4, "13.1.0", True),         # ออกมาเกิน 3 วันแล้วยังไม่อัป
])
def test_red_only_when_there_is_something_to_upgrade_to(fixes, days, fix, block):
    f, = A.review(_report(fixes), _out(days), NOW)
    assert (f["id"], f["fix"], f["block"]) == (PILLOW, fix, block)


def test_a_vulnerability_with_an_old_fix_blocks_at_once():
    """ใครล็อกรุ่นเก่าที่มีช่องโหว่รู้กันอยู่แล้ว = แดงทันที เหมือนเดิม"""
    assert A.review(_report(["12.0"], "PYSEC-1", ()), _out(400), NOW)[0]["block"]


def test_not_knowing_is_red(monkeypatch, tmp_path):
    """ถามวันที่ออกไม่ได้ = ถือว่าออกนานแล้ว · ตรวจไม่ครบหรือไม่ได้ตรวจ = ล้ม"""
    monkeypatch.setattr(A.urllib.request, "urlopen", lambda *a, **k: (_ for _ in ()).throw(OSError("offline")))
    monkeypatch.setattr(A.time, "sleep", lambda s: None)
    assert A.review(_report(["13.1.0"]), now=NOW)[0]["block"]
    for bad in ({"dependencies": []}, {"dependencies": [{"name": "x", "skip_reason": "?"}]}):
        with pytest.raises(ValueError):
            A.review(bad)
    with pytest.raises(OSError):
        A.main([str(tmp_path / "missing.json")])      # pip-audit ล่มก่อนเขียนผล


def test_owner_is_told_once_per_stage():
    unfixed = [{"id": "CVE-1", "package": "x", "version": "1", "fix": None, "block": False}]
    fixed = [{**unfixed[0], "fix": "2"}]
    a, b = A.issues(unfixed * 2), A.issues(fixed)
    assert len(a) == len(b) == 1 and a[0]["title"] != b[0]["title"] and "x==2" in b[0]["body"]


def test_blocked_hole_stays_quiet_until_a_fix_exists():
    """Pillow: ปิดทางไว้แล้วจึงไม่ต้องกวน แต่พอมีรุ่นแก้ รายการนี้หมดผลเอง ไม่ต้องมีใครกลับมาลบ"""
    assert A.issues(A.review(_report([]), _out(None), NOW)) == []
    late, = A.review(_report(["13.1.0"]), _out(4), NOW)
    assert late["block"] and len(A.issues([late])) == 1


def test_exit_code_and_issue_file(tmp_path, monkeypatch):
    rep, out = tmp_path / "audit.json", tmp_path / "issues.json"
    rep.write_text(json.dumps(_report([])), encoding="utf-8")
    assert A.main([str(rep), "--issues", str(out)]) == 0 and json.loads(out.read_text(encoding="utf-8")) == []
    monkeypatch.setattr(A, "review", lambda r: [{"id": "CVE-1", "package": "x", "version": "1", "fix": "2", "block": True}])
    assert A.main([str(rep), "--issues", str(out)]) == 1 and len(json.loads(out.read_text(encoding="utf-8"))) == 1


def test_workflows_use_the_policy_and_ignore_nothing():
    assert not [n for n, t in FLOWS.items() if "--ignore-vuln" in t]
    audit = FLOWS["tests.yml"].split("\n  audit:\n", 1)[1]
    assert "pip-audit -r requirements.txt -f json -o audit.json" in audit and "scripts/audit_deps.py audit.json" in audit
    assert "dep-issues" in audit and "dep-issues" in FLOWS["self-check.yml"]


def test_pillow_upgrades_propose_themselves():
    bot = (ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8")
    name = next(ln.split("==")[0] for ln in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
                if ln.lower().startswith("pillow=="))
    assert f"dependency-name: {name}\n" in bot and "interval: daily" in bot and "package-ecosystem: pip" in bot
