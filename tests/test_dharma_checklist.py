"""หัวข้อ 17 ของ KERNEL/dharma-governance-kernel.md: จำนวนที่บอกว่า "ทำแล้ว" ต้องนับได้จากโค้ดจริง

25 ธ.ค. 2569: เจ้าของถามว่าทำไปกี่ข้อแล้ว นับจริงได้ 65 จาก 74 — พละ 5 มีแต่ชื่อ · pure_axis_check · canon_gate
เขียนไว้แต่ไม่มีใครเรียก · drift_monitor วัดแค่ 1 ใน 5 มิติ · /dashboard มีเลขที่เขียนตายตัว (น้ำ 72.4)"""
import re
from pathlib import Path

from core.king_diadem_core import core_status, king_diadem_decision
from ENGINE.bodhipakkhiya_engine import BOJJHANGA, guardian_check, structural_check

ROOT = Path(__file__).resolve().parents[1]
DOC = (ROOT / "KERNEL" / "dharma-governance-kernel.md").read_text(encoding="utf-8")
HS = {"entropy": 40, "resource": 50, "stability": 60}
BALA = ["สัทธาพละ", "วิริยพละ", "สติพละ", "สมาธิพละ", "ปัญญาพละ"]


def _row(name):
    m = re.search(rf"\| \**{re.escape(name)}\** \| \**(\d+)\** \| \**(\d+)\** \| \**(\d+)\** \|", DOC[DOC.index("## 17."):])
    assert m, name
    return tuple(int(x) for x in m.groups())


def test_table_adds_up():
    rows = [_row(n) for n in ("โพธิปักขิยธรรม", "K1–K14", "โยนิโสมนสิการ 4 วิธี", "Engine map", "ด่าน Canon", "ตัววัดเตือนล่วงหน้า")]
    assert tuple(sum(c) for c in zip(*rows)) == _row("รวม") == (74, 65, 73)
    assert "73 of 74" in (ROOT / "README.md").read_text(encoding="utf-8")


def test_all_37_dhamma_are_checked():
    names = [x["name"] for L in structural_check("วันนี้อากาศดี", HS) for x in L["items"]]
    dhamma = [n for n in names if n not in ("VEGA gates", "โครงสร้าง")]            # 2 ข้อนี้เป็นตัววัดของระบบ ไม่ใช่ชื่อธรรม
    pairs = sum(n.count("–") for n in dhamma)                                      # "สัทธา–ปัญญา" = 2 ข้อ
    assert len(dhamma) + pairs + len(BOJJHANGA) == 37 == _row("โพธิปักขิยธรรม")[2]


def test_five_powers_really_react_to_the_message():
    bala = next(L for L in structural_check("โมโหมาก จะลาออกคืนนี้เลย", HS) if L["dhamma"] == "พละ 5")
    got = {x["name"]: x["ok"] for x in bala["items"]}
    assert set(BALA) <= set(got) and got["สติพละ"] is False
    calm = next(L for L in structural_check("วันนี้อากาศดี", HS) if L["dhamma"] == "พละ 5")
    assert all(x["ok"] for x in calm["items"])


def test_failed_powers_come_after_the_more_specific_items():
    failed = [x["name"] for x in guardian_check("โมโหมาก จะลาออกคืนนี้เลย", HS)["failed"]]
    flags = [n.endswith("พละ") for n in failed]
    assert any(flags) and flags == sorted(flags)


def test_every_engine_in_the_map_reports_its_status():
    s = core_status()
    names = re.findall(r"^(\w+)\s+→", DOC[DOC.index("**Engine map"):DOC.index("### Axiom Lock")], re.M)
    assert len(names) == 8 == _row("Engine map")[2]
    for n in names:
        assert s[n.removesuffix("_engine") if n.removesuffix("_engine") in s else n] == "ok", n


def test_canon_gates_are_used():
    r = king_diadem_decision("กรุงเทพ", 13.7, 100.5, 5, 5, 5)
    assert "pure_axis" in r["canon_check"]                                         # canon_gate → validate_output → pure_axis_check


def test_run_feeds_the_drift_monitor_without_personal_data(client, monkeypatch):
    from core import drift_monitor as D
    monkeypatch.setenv("KD_AI", "off")
    monkeypatch.setattr(D, "_drift_history", [])
    before = dict(D._session_history)
    client.post("/run", json={"input": "ควรลาออกจากงานไหม"})
    assert len(D._drift_history) == 1 and D._session_history == before
    assert not {"user_email", "session_id", "input"} & set(D._drift_history[0])
    assert client.get("/dashboard").json()["drift"]


def test_simulated_cycle_is_not_counted_as_a_real_reply(monkeypatch):
    """รอบจำลองวัด drift ด้วย แต่ต้องไม่ปนกับภาพรวมของคำตอบจริง (เดิมคำตอบเดียวนับ 2 ครั้ง)"""
    from core import drift_monitor as D
    from ENGINE.eternal_runtime import eternal_snapshot
    monkeypatch.setattr(D, "_drift_history", [])
    assert "drift_score" in eternal_snapshot({"entropy": 95, "resource": 5, "stability": 5})["drift"]
    assert D._drift_history == []


def test_dashboard_has_no_made_up_numbers(client, monkeypatch):
    from core import world_watch
    monkeypatch.setattr(world_watch, "snapshot", lambda: {})                       # ดึงแหล่งจริงไม่ได้
    r = client.get("/dashboard")
    d = r.json()
    assert "supply_chain" not in d and "72.4" not in r.text and "DECLINING" not in r.text
    assert d["world"]["water_stress"] is None and d["world"]["food_price_index"] is None
