"""/api/meetup-check — เรียกตัวตรวจแชทก่อนนัดเจอ (core/meetup_check.py) ผ่านเว็บ · ไม่ใช้ AI · ไม่เก็บข้อความ"""
import inspect


def _client():
    from fastapi.testclient import TestClient
    import app
    return TestClient(app.app)


def test_api_points_out_the_line_and_the_options():
    r = _client().post("/api/meetup-check", json={"text": "สวัสดีครับ\nโอนค่ารถมาก่อน 1500 แล้วค่อยเจอกัน"})
    assert r.status_code == 200
    d = r.json()
    assert d["ok"] is True and d["level"] in ("watch", "high")
    assert any(s["kind"] == "money_before" and s["line"] == 2 for s in d["signals"])
    assert 1 <= len(d["options"]) <= 4


def test_api_puts_191_first_when_danger_is_happening_now():
    d = _client().post("/api/meetup-check", json={"text": "เขาล็อกประตูไม่ให้ออก ยึดโทรศัพท์ไปแล้ว"}).json()
    assert d["level"] == "now" and d["urgent"][0]["number"] == "191"


def test_api_asks_for_the_chat_when_nothing_was_pasted():
    c = _client()
    for body in ({}, {"text": "   "}, {"text": 123}):
        r = c.post("/api/meetup-check", json=body)
        assert r.status_code == 400 and r.json()["ok"] is False


def test_api_keeps_nothing():
    """ไม่มีการเขียนแชทลงที่ไหน: ไม่มี log ไม่มีฐานข้อมูล ไม่ส่งต่อให้ AI"""
    import app
    body = inspect.getsource(app.post_meetup_check).split('"""', 2)[-1].lower()
    for bad in ("log", "db.", "store", "save", "write", "ai_", "gemini", "openai"):
        assert bad not in body, bad
