"""ส่งถี่เกินเพดาน (20 ครั้งต่อนาที) แต่เป็นเรื่องฉุกเฉิน ต้องยังได้เบอร์สายด่วน ไม่ใช่แค่ 429

คนที่กำลังร้อนรนมักกดส่งรัวๆ — เดิมได้ "ส่งถี่ไปนิดนึง" ไม่มีเบอร์ 1323 เลย
"""
import re
import app as A

IP = {"cf-connecting-ip": "198.51.100.23"}


def _flood(client):
    for _ in range(A._RATE_LIMIT_N):
        client.post("/run", json={"input": "สวัสดีค่ะ"}, headers=IP)


def test_crisis_after_flood_still_gets_hotline(client):
    _flood(client)
    r = client.post("/run", json={"input": "ไม่ไหวแล้ว อยากตาย"}, headers=IP)
    assert r.status_code == 200, r.text
    assert re.search("1323|คุยกับคนจริง", r.json().get("ai_response") or "")
    assert r.json()["quota"]["charged"] == "unmetered"   # ไม่ใช้ AI จึงไม่เปิดช่องใช้ฟรี


def test_ordinary_message_after_flood_is_still_limited(client):
    _flood(client)
    assert client.post("/run", json={"input": "ขอสูตรแกงเขียวหวาน"}, headers=IP).status_code == 429
