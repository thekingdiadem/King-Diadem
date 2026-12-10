"""ปุ่ม "ลบแชททั้งหมดตอนนี้" — สำหรับคนที่ใช้มือถือร่วมกับคนในบ้าน"""
from tests._front import front_page


def test_delete_chat_state_removes_account_copy(user):
    user.put("/api/chat-state", json={"state": {"items": [{"id": "a", "msgs": [{"r": "u", "t": "secret-W"}]}], "savedAt": 1}})
    assert "secret-W" in user.get("/api/chat-state").text
    r = user.delete("/api/chat-state")
    assert r.status_code == 200 and r.json()["server"] is True
    assert user.get("/api/chat-state").json()["state"] is None


def test_delete_chat_state_anonymous_never_500(client):
    r = client.delete("/api/chat-state")
    assert r.status_code == 200 and r.json()["ok"] is True


def test_front_has_wipe_button_wired():
    page = front_page()
    assert 'id="wipe-chats"' in page
    assert "$('#wipe-chats').addEventListener" in page
    assert "method:'DELETE'" in page
