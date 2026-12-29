"""รายงานแชร์ได้: สร้างเมื่อผู้ใช้กดแชร์เท่านั้น · หมดอายุ · เจ้าของลบได้

เดิมทุกครั้งที่ถาม /run สร้างลิงก์ /report/<id> ที่ใครมีลิงก์ก็อ่านได้ ไม่มีวันหมดอายุ และลบไม่ได้
คนที่เล่าเรื่องส่วนตัว (หนี้ ความสัมพันธ์ อยากทำร้ายตัวเอง) จึงมีข้อความค้างอยู่ในลิงก์สาธารณะโดยไม่รู้ตัว
"""
import sqlite3

from fastapi.testclient import TestClient
from tests._front import front_page  # noqa: E402


def _count(app_module):
    import report_engine
    report_engine.init_report_table()
    conn = report_engine.get_conn()
    try:
        return conn.execute("SELECT COUNT(*) FROM decision_reports").fetchone()[0]
    finally:
        conn.close()


def test_run_does_not_create_a_public_report(client, app_module):
    before = _count(app_module)
    d = client.post("/run", json={"input": "เป็นหนี้สองแสน ไม่รู้จะทำยังไงดี"}).json()
    assert "report_id" not in d and "share_url" not in d
    assert d.get("share_token")
    assert _count(app_module) == before


def test_share_creates_report_once_from_the_real_answer(client, app_module):
    d = client.post("/run", json={"input": "ควรลาออกไหม"}).json()
    r1 = client.post("/api/report/share", json={"token": d["share_token"]})
    assert r1.status_code == 200
    rid = r1.json()["report_id"]
    rep = client.get(f"/api/report/{rid}").json()
    assert rep["input_text"] == "ควรลาออกไหม" and rep["ai_response"] == d["ai_response"]
    assert rep["user_submitted"] is False
    assert client.post("/api/report/share", json={"token": d["share_token"]}).json()["report_id"] == rid   # กดซ้ำได้ลิงก์เดิม


def test_unknown_or_expired_token_is_refused(client, app_module, monkeypatch):
    assert client.post("/api/report/share", json={"token": "nope"}).status_code == 410
    d = client.post("/run", json={"input": "ทดสอบหมดเวลา"}).json()
    app_module._share_cache[d["share_token"]]["t"] -= app_module._SHARE_TTL + 1
    assert client.post("/api/report/share", json={"token": d["share_token"]}).status_code == 410


def test_another_account_cannot_share_my_answer(user, app_module):
    d = user.post("/run", json={"input": "เรื่องส่วนตัวของฉัน"}).json()
    other = TestClient(app_module.app, base_url="https://testserver", headers={"cf-connecting-ip": "10.251.0.9"})
    other.post("/register", json={"email": "other-share@test.co", "password": "secret12"})
    assert other.post("/api/report/share", json={"token": d["share_token"]}).status_code == 403


def test_owner_can_delete_and_others_cannot(user, app_module):
    d = user.post("/run", json={"input": "ลบได้ไหม"}).json()
    rid = user.post("/api/report/share", json={"token": d["share_token"]}).json()["report_id"]
    anon = TestClient(app_module.app, base_url="https://testserver", headers={"cf-connecting-ip": "10.251.0.10"})
    assert anon.delete(f"/api/report/{rid}").status_code == 401
    assert user.delete(f"/api/report/{rid}").status_code == 200
    assert user.get(f"/api/report/{rid}").status_code == 404


def _other(app_module, ip):
    return TestClient(app_module.app, base_url="https://testserver", headers={"cf-connecting-ip": ip})


def test_guest_who_shared_can_delete_with_the_key_only_they_got(client, app_module):
    """หน้าความเป็นส่วนตัวบอกว่า "ลบเองได้" แต่เดิมคนที่ไม่ล็อกอินลบไม่ได้เลย"""
    d = client.post("/run", json={"input": "เรื่องที่ไม่อยากให้ใครอ่านแล้ว"}).json()
    r = client.post("/api/report/share", json={"token": d["share_token"]})
    rid, key = r.json()["report_id"], r.json()["delete_key"]
    assert len(key) >= 32 and r.headers["cache-control"] == "no-store"
    reader = _other(app_module, "10.251.0.11")
    assert reader.delete(f"/api/report/{rid}").status_code == 401
    assert reader.delete(f"/api/report/{rid}", headers={"X-Report-Key": "เดา".encode().hex()}).status_code == 404
    assert client.get(f"/api/report/{rid}").status_code == 200
    # กุญแจของรายงานหนึ่งลบอีกรายงานไม่ได้
    d2 = client.post("/run", json={"input": "อีกเรื่องหนึ่ง"}).json()
    rid2 = client.post("/api/report/share", json={"token": d2["share_token"]}).json()["report_id"]
    assert client.delete(f"/api/report/{rid2}", headers={"X-Report-Key": key}).status_code == 404
    assert client.delete(f"/api/report/{rid}", headers={"X-Report-Key": key}).status_code == 200
    assert reader.get(f"/api/report/{rid}").status_code == 404 and reader.get(f"/api/report/{rid2}").status_code == 200


def test_delete_key_is_stored_as_a_hash_and_never_shown_to_readers(client, app_module):
    import report_engine
    d = client.post("/run", json={"input": "ควรย้ายบ้านไหม"}).json()
    s = client.post("/api/report/share", json={"token": d["share_token"]}).json()
    body = client.get(f"/api/report/{s['report_id']}").json()
    assert "delete_hash" not in body and "delete_key" not in body and s["delete_key"] not in str(body)
    conn = report_engine.get_conn()
    try:
        row = tuple(conn.execute("SELECT * FROM decision_reports WHERE id=?", (s["report_id"],)).fetchone())
    finally:
        conn.close()
    assert s["delete_key"] not in str(row)


def test_sharing_again_after_delete_makes_a_new_working_link(client, app_module):
    d = client.post("/run", json={"input": "แชร์ ลบ แล้วแชร์ใหม่"}).json()
    s = client.post("/api/report/share", json={"token": d["share_token"]}).json()
    again = client.post("/api/report/share", json={"token": d["share_token"]}).json()
    assert again["delete_key"] == s["delete_key"]              # กดซ้ำ (หรือเน็ตหลุดตอนได้คำตอบ) ยังได้กุญแจเดิม
    assert client.delete(f"/api/report/{s['report_id']}", headers={"X-Report-Key": s["delete_key"]}).status_code == 200
    new = client.post("/api/report/share", json={"token": d["share_token"]}).json()
    assert new["report_id"] != s["report_id"] and client.get(f"/api/report/{new['report_id']}").status_code == 200


def test_old_guest_report_without_a_key_cannot_be_deleted_by_anyone_with_the_link(client, app_module):
    import report_engine
    rid = report_engine.create_report("anonymous", "ของเก่า", {"ai_response": "x"})
    assert client.delete(f"/api/report/{rid}", headers={"X-Report-Key": "x"}).status_code == 404
    assert not report_engine.delete_report(rid, "anonymous") and not report_engine.delete_report(rid, "", "")


def test_delete_button_exists_where_the_privacy_page_says(app_module):
    from pathlib import Path
    static = Path(__file__).resolve().parent.parent / "static"
    app_js, report = (static / "app.js").read_text(encoding="utf-8"), (static / "report.html").read_text(encoding="utf-8")
    assert 'data-act="report-del"' in app_js and "'X-Report-Key': ReportKeys.get(id)" in app_js
    assert 'id="delBtn"' in report and "reportKey(d.id||id) ?" in report        # คนที่แค่ได้ลิงก์ไปไม่เห็นปุ่ม
    assert "kd-report-keys" in app_js and "kd-report-keys" in report
    assert "ไม่ต้องล็อกอิน" in (static / "privacy.html").read_text(encoding="utf-8")


def test_reports_expire(client, app_module):
    import report_engine
    d = client.post("/run", json={"input": "รายงานหมดอายุ"}).json()
    rid = client.post("/api/report/share", json={"token": d["share_token"]}).json()["report_id"]
    conn = report_engine.get_conn()
    try:
        exp = conn.execute("SELECT julianday(expires_at) - julianday(created_at) FROM decision_reports WHERE id=?", (rid,)).fetchone()[0]
        assert round(exp) == report_engine.REPORT_TTL_DAYS
        conn.execute("UPDATE decision_reports SET expires_at = datetime('now', '-1 minute') WHERE id=?", (rid,))
        conn.commit()
    finally:
        conn.close()
    assert client.get(f"/api/report/{rid}").status_code == 404


def test_old_reports_without_expiry_get_one(tmp_path, monkeypatch):
    """รายงานเก่าที่สร้างอัตโนมัติ (ไม่มีวันหมดอายุ) ได้อายุนับจากวันสร้าง · ที่เก่าเกินถูกลบตอนเริ่มระบบ"""
    import report_engine
    db = tmp_path / "old.db"
    monkeypatch.setattr(report_engine, "get_conn", lambda: _conn(db))
    monkeypatch.setattr(report_engine, "_TABLE_READY", False)
    c = _conn(db)
    c.executescript("""CREATE TABLE decision_reports (id TEXT PRIMARY KEY, user_email TEXT, input_text TEXT, route TEXT,
        persona TEXT, ai_response TEXT, governance TEXT, risk_score REAL, consensus TEXT, fate_audit TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP, expires_at DATETIME);
        INSERT INTO decision_reports (id, created_at) VALUES ('old', datetime('now', '-400 days')), ('new', datetime('now', '-1 day'));""")
    c.commit(); c.close()
    report_engine.init_report_table()
    c = _conn(db)
    ids = [r[0] for r in c.execute("SELECT id FROM decision_reports WHERE expires_at IS NOT NULL")]
    c.close()
    assert ids == ["new"]


def _conn(path):
    c = sqlite3.connect(path)
    c.row_factory = sqlite3.Row
    return c


def test_chat_ui_has_share_button_not_auto_link():
    from pathlib import Path
    html = front_page()
    assert "share: d.share_token || ''" in html and 'data-act="share"' in html
    assert "fetch('/api/report/share'" in html
