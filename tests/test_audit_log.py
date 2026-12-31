"""บันทึกตรวจสอบย้อนหลัง (core/audit_log.py) — แก้บรรทัดกลางไฟล์แล้วต้องจับได้ และต้องไม่มีข้อความผู้ใช้

เดิมระบบมีแค่ civilization node ที่เขียนทับทั้งไฟล์ (เก็บ 500 node ล่าสุด) ผู้ตรวจจึงพิสูจน์ไม่ได้ว่าบันทึกไม่ถูกแก้
"""
import json
import os

from core import audit_log
from tests._front import front_page


def _rows(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def test_chain_verifies_and_detects_tampering(tmp_path):
    audit_log._last.clear()
    for r in (10, 85, 40):
        audit_log.record({"kind": "decision", "route": "talk", "risk": r, "topics": ["money"]}, root=str(tmp_path))
    path = str(next(tmp_path.glob("audit-*.jsonl")))
    assert audit_log.verify(path) == {"ok": True, "rows": 3, "broken_at": None}

    rows = _rows(path)
    rows[1]["risk"] = 5                                   # มีคนแก้คะแนนความเสี่ยงย้อนหลัง
    with open(path, "w", encoding="utf-8") as f:
        f.write("".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows))
    assert audit_log.verify(path)["broken_at"] == 2

    with open(path, "w", encoding="utf-8") as f:         # ลบบรรทัดกลางทิ้ง
        f.write("".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in (rows[0], rows[2])))
    assert not audit_log.verify(path)["ok"]


def test_user_text_never_enters_the_log(tmp_path):
    audit_log._last.clear()
    row = audit_log.record({"kind": "decision", "text": "อยากตาย", "email": "a@b.c", "response": "...", "risk": 90},
                           root=str(tmp_path))
    raw = open(next(tmp_path.glob("audit-*.jsonl")), encoding="utf-8").read()
    assert "text" not in row and "email" not in row and "อยากตาย" not in raw and "a@b.c" not in raw


def test_retention_never_deletes_by_itself(tmp_path):
    for name in ("audit-2025-01.jsonl", "audit-2026-10.jsonl"):
        (tmp_path / name).write_text("")
    now = 1793923200                                       # 6 พ.ย. 2026
    assert audit_log.prunable(root=str(tmp_path), now=now) == ["audit-2025-01.jsonl"]
    assert os.path.exists(tmp_path / "audit-2025-01.jsonl")


def test_epoch_zero_is_a_valid_explicit_timestamp(tmp_path):
    assert os.path.basename(audit_log._file(0, str(tmp_path))) == "audit-1970-01.jsonl"
    (tmp_path / "audit-2025-01.jsonl").write_text("")
    assert audit_log.prunable(root=str(tmp_path), now=0) == []


def test_front_page_says_lyla_is_ai():
    """EU AI Act Art. 50: ผู้ใช้ต้องรู้ว่ากำลังคุยกับ AI ตั้งแต่ก่อนพิมพ์ ไม่ใช่ต่อเมื่อถาม"""
    page = front_page()
    assert 'id="ai-note"' in page and "เป็นระบบ AI ไม่ใช่คน" in page


def test_governance_documents_exist():
    root = os.path.join(os.path.dirname(__file__), "..", "docs", "governance")
    for name in ("AI_POLICY.md", "RISK_REGISTER.md", "INCIDENT_RUNBOOK.md", "VENDOR_RISK.md"):
        assert os.path.getsize(os.path.join(root, name)) > 500


# ── เก็บในฐานข้อมูล (Turso) ──
# เดิมเป็นไฟล์ในเครื่อง ซึ่งแผนฟรีของ Render ล้างทุกครั้งที่ deploy — บันทึกจึงเก็บครบ 6 เดือนไม่ได้
def _conn():
    from DATABASE.db import get_conn
    return get_conn()


def _clear():
    audit_log.flush()
    c = _conn()
    audit_log._ensure(c)
    c.execute("DELETE FROM decision_audit")
    c.commit()
    c.close()


def test_records_go_to_the_database_and_survive_a_new_server():
    _clear()
    for r in (10, 85, 40):
        audit_log.record({"kind": "decision", "route": "talk", "risk": r, "topics": ["money"], "text": "ห้ามเก็บ"})
    v = audit_log.verify_db()                      # เปิด connection ใหม่ทุกครั้ง = เหมือนเซิร์ฟเวอร์ตัวใหม่มาอ่าน
    assert v["ok"] and v["rows"] == v["checked"] == 3
    c = _conn()
    raw = " ".join(r[0] for r in c.execute("SELECT body FROM decision_audit").fetchall())
    c.close()
    assert "ห้ามเก็บ" not in raw and "text" not in raw


def test_database_chain_detects_an_edit_and_a_deleted_row():
    _clear()
    for r in range(6):
        audit_log.record({"kind": "decision", "risk": r})
    audit_log.flush()
    c = _conn()
    ids = [r[0] for r in c.execute("SELECT id FROM decision_audit ORDER BY id").fetchall()]
    old = c.execute("SELECT body FROM decision_audit WHERE id = ?", (ids[2],)).fetchone()[0]
    c.execute("UPDATE decision_audit SET body = ? WHERE id = ?", (old.replace('"risk": 2', '"risk": 99'), ids[2]))
    c.commit()
    assert audit_log.verify_db(page=2)["broken_at"] == ids[2]
    assert audit_log.verify_db(last=2)["ok"]       # ตรวจแค่ท้ายไม่เห็นแถวเก่า จึงบอกจำนวนที่ตรวจไว้ด้วย
    assert audit_log.verify_db(last=2)["checked"] == 2
    c.execute("UPDATE decision_audit SET body = ? WHERE id = ?", (old, ids[2]))
    c.commit()
    assert audit_log.verify_db(page=2)["ok"]
    c.execute("DELETE FROM decision_audit WHERE id = ?", (ids[3],))
    c.commit()
    c.close()
    assert audit_log.verify_db()["broken_at"] == ids[4]
    _clear()


def _write_until_done(body):
    import sqlite3
    import time
    for _ in range(200):                           # ฐานข้อมูลไม่ว่าง = ลองใหม่ เหมือนที่ _save ทำ
        try:
            return audit_log._write_db([body])
        except sqlite3.OperationalError:
            time.sleep(0.02)
    raise AssertionError("เขียนไม่สำเร็จ")


def test_writing_the_log_never_holds_a_lock_other_writers_wait_for():
    """เดิมใช้ BEGIN IMMEDIATE ข้ามเน็ต: ระหว่างนั้นคำขอของผู้ใช้เขียนฐานข้อมูลไม่ได้ และได้คำตอบสำรองแทนคำตอบจริง"""
    import inspect
    assert "BEGIN" not in inspect.getsource(audit_log._write_db)


def test_two_servers_writing_together_keep_one_chain():
    """ตอน deploy เซิร์ฟเวอร์เก่ากับใหม่ทำงานซ้อนกันครู่หนึ่ง — โซ่ต้องไม่แตกเป็นสองกิ่ง"""
    import threading
    _clear()

    class _NoLock:
        def __enter__(self): return self
        def __exit__(self, *a): return False

    keep, audit_log._chain_lock = audit_log._chain_lock, _NoLock()     # คนละโปรเซสไม่ได้ใช้ล็อกตัวเดียวกัน
    try:
        ts = [threading.Thread(target=lambda n=n: [_write_until_done({"kind": "decision", "risk": n, "t": 1}) for _ in range(8)]) for n in range(3)]
        [t.start() for t in ts]
        [t.join() for t in ts]
    finally:
        audit_log._chain_lock = keep
    v = audit_log.verify_db()
    assert v["ok"] and v["rows"] == 24
    _clear()


def test_database_down_keeps_the_record_in_a_file(tmp_path, monkeypatch):
    _clear()
    monkeypatch.setattr(audit_log, "data_dir", lambda: str(tmp_path))
    monkeypatch.setattr(audit_log, "_write_db", lambda batch: (_ for _ in ()).throw(OSError("down")))
    audit_log._last.clear()
    audit_log.record({"kind": "decision", "risk": 77})
    audit_log.flush()
    path = next(tmp_path.glob("audit-*.jsonl"))
    assert _rows(path)[0]["risk"] == 77 and audit_log.verify(str(path))["ok"]


def test_status_says_so_when_it_cannot_check(monkeypatch):
    audit_log._cache.update(at=0.0, value=None)
    monkeypatch.setattr(audit_log, "verify_db", lambda **k: (_ for _ in ()).throw(OSError("down")))
    st = audit_log.status()
    assert st["ok"] is False and st["database"]["error"] == "OSError"
    monkeypatch.undo()
    st = audit_log.status()
    assert st["database"]["ok"] and "checked" in st["database"]


def test_server_flushes_the_log_before_it_stops():
    src = open(os.path.join(os.path.dirname(__file__), "..", "app.py"), encoding="utf-8").read()
    body = src.split("async def _lifespan", 1)[1].split("\ndef ", 1)[0]
    assert "_audit.flush" in body.split("yield", 1)[1]
