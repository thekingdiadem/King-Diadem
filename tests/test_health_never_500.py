"""/health ต้องไม่ตอบ 500 เพราะส่วนเดียวพัง — UptimeRobot/Render จะแจ้งว่าเว็บล่มทั้งที่แชทยังใช้ได้
และวันของ katanyana ต้องเป็นเวลาไทยเหมือน app (ช่วงเที่ยงคืน–ตีเจ็ดเคยนับผิดวัน)"""
from datetime import datetime, timedelta, timezone


def test_health_survives_a_broken_part(client, app_module, monkeypatch):
    def boom():
        raise RuntimeError("db hiccup")
    monkeypatch.setattr(app_module, "_ai_health", boom)
    monkeypatch.setattr(app_module, "_reply_ms", boom)
    monkeypatch.setitem(app_module._HEALTH, "v", None)
    r = client.get("/health")
    assert r.status_code == 200
    d = r.json()
    assert d["status"].startswith("alive")
    assert d["ai"] == {"error": "RuntimeError"} and d["reply_ms"] == {"error": "RuntimeError"}
    assert "db hiccup" not in r.text                       # ไม่โชว์รายละเอียดภายใน


def test_katanyana_day_matches_app_day(app_module):
    from core import katanyana
    assert katanyana._today() == app_module._today() == datetime.now(timezone(timedelta(hours=7))).strftime("%Y-%m-%d")


def test_sensitive_checkin_date_is_thai_day(monkeypatch):
    """บันทึก "เคยเล่าเรื่องหนัก (เมื่อ ...)" ต้องเป็นวันตามเวลาไทย — เดิมใช้วันของเครื่อง (UTC) เที่ยงคืน–ตีเจ็ดเลยเป็นเมื่อวาน"""
    from DATABASE import db
    saved = {}
    monkeypatch.setattr(db, "save_memory", lambda e, k, v, *a, **kw: saved.setdefault(k, v))
    monkeypatch.setattr("core.kernel_voice.assess", lambda t: {"crisis": True, "topics": []})
    db.auto_extract_memory("a@b.co", "ไม่ไหวแล้ว", "crisis")
    day = datetime.now(timezone(timedelta(hours=7))).strftime("%Y-%m-%d")
    assert f"(เมื่อ {day})" in saved["sensitive_checkin"]
