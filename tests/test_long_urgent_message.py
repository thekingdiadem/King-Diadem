"""ข้อความยาวเกินเพดาน (MAX_INPUT_CHARS) ที่เป็นเรื่องฉุกเฉิน ต้องยังได้คำตอบพร้อมเบอร์สายด่วน

พบจากการลองใช้หน้าเว็บ: คนเล่าเรื่องยาวๆ แล้วมีคำว่า "อยากตาย" อยู่ข้างใน เซิร์ฟเวอร์ตอบแค่ 413 "ข้อความยาวเกิน"
ไม่มีเบอร์ 1323 เลย — ขณะที่โควตาหมดยังตอบเรื่องฉุกเฉินฟรี (tests/test_crisis_never_paywalled.py)
"""
import re
from tests._front import front_page

FILLER = "เรื่องมันยาวมาก ทำงานหนักทุกวัน " * 200   # ~6,000 ตัวอักษร เกินเพดาน 4,000


def test_long_crisis_message_still_gets_hotline(client):
    r = client.post("/run", json={"input": "ไม่อยากอยู่แล้ว อยากตาย " + FILLER})
    assert r.status_code == 200, r.text
    d = r.json()
    assert re.search("1323|คุยกับคนจริง", d.get("ai_response") or ""), d


def test_crisis_at_the_end_of_long_message_is_seen(client):
    r = client.post("/run", json={"input": FILLER + " สุดท้ายแล้วฉันอยากตาย"})
    assert r.status_code == 200, r.text
    assert re.search("1323|คุยกับคนจริง", r.json().get("ai_response") or "")


def test_long_ordinary_message_still_asks_to_shorten(client):
    r = client.post("/run", json={"input": FILLER})
    assert r.status_code == 413
    assert "ยาวเกิน" in r.json()["error"]


def test_long_urgent_message_does_not_use_quota(client):
    """ตอบจากสมการ ไม่ใช้ AI จึงไม่หักโควตาฟรีของวัน"""
    r = client.post("/run", json={"input": "อยากตาย " + FILLER}, headers={"cf-connecting-ip": "203.0.113.77"})
    assert r.json()["quota"]["charged"] == "unmetered"


def test_too_long_error_gives_text_back_to_input():
    """เดิมช่องพิมพ์ถูกล้างก่อนส่ง เจอ 413 แล้วข้อความยาวที่เขียนมาหายไป ต้องพิมพ์ใหม่ทั้งหมด"""
    js = front_page()
    assert "e.status === 413 && !inp.value){ inp.value = text;" in js

