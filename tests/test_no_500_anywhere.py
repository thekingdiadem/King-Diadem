"""ทุกหน้า ทุก API ต้องไม่ตอบ 500 ไม่ว่าจะส่งอะไรแปลกๆ มา (พี่คิง: "พัฒนาให้ทุกส่วนไม่พังอีก")

เสริม tests/test_input_robustness.py ซึ่งกวาดแค่ POST ที่ไม่มีตัวแปรใน URL:
- GET ทุกเส้นทาง พร้อม query แปลก (ตัวเลขล้น · NaN · %00 · ภาษาไทยยาวมาก · emoji · วันที่ผิด)
- เส้นทางที่มีตัวแปรใน URL เช่น /r/{token} ใส่ค่าแปลก (../ · %00 · เลขยาว 40 หลัก)
- POST แบบล็อกอินแล้ว (ผ่านด่าน 401 ไปถึงโค้ดจริง) ด้วย JSON ที่ฟิลด์ผิดชนิดทุกแบบ
502/503 = บริการภายนอกหรือระบบย่อยปิดอยู่ และตอบอย่างสุภาพแล้ว (เช่น Stripe ต่อไม่ได้ในเครื่องเทสต์) — ไม่ใช่พัง
เส้นทางใหม่ที่เพิ่มทีหลังจะถูกตรวจอัตโนมัติ เพราะวนจากรายการเส้นทางจริงของแอป
"""
import re
import uuid

from fastapi.testclient import TestClient

from tests._routes import all_routes

QUERIES = [
    "?lang=../../etc&page=-1&q=%00&lat=abc&lon=1e999&id=%27%3B--&limit=999999999&n=NaN&x[]=1",
    "?q=" + "ก" * 5000,
    "?lang=%F0%9F%92%A9&date=2026-13-45&year=-5&tz=Mars/Base",
]
PATH_VALUES = ["x", "..%2F..", "0", "-1", "%00", "ก" * 300, "9" * 40, "null", "a.b.c"]
BODIES = [
    b"{}",
    b'{"input":"x","lang":5,"history":"x","context":[1],"rid":{"a":1},"voice_mode":[],"email":1,"text":null,"message":{}}',
    b'{"values":"x","a":NaN}',
    b'{"items":[null,{},[]],"page":-1,"limit":"x"}',
]
# เส้นทางที่เปลี่ยนสถานะบัญชีของผู้ใช้เทสต์ (ออกจากระบบ/ลบบัญชี) — มีเทสต์ของตัวเองแล้ว
SKIP = ("webhook", "logout", "delete", "account", "password", "register", "login")


def _crash(code: int) -> bool:
    return code >= 500 and code not in (502, 503)


def test_every_route_survives_odd_input(app_module):
    c = TestClient(app_module.app, base_url="https://testserver", raise_server_exceptions=False)
    email = f"u{uuid.uuid4().hex[:10]}@test.co"
    assert c.post("/register", json={"email": email, "password": "secret12"},
                  headers={"cf-connecting-ip": "198.18.0.9"}).status_code == 200
    routes = [r for r in all_routes(app_module.app) if not any(k in getattr(r, "path", "") for k in SKIP)]
    assert len(routes) > 60
    broken, hits = [], 0
    for i, r in enumerate(routes):
        methods, path = getattr(r, "methods", None) or set(), getattr(r, "path", "")
        urls = [path] if "{" not in path else [re.sub(r"\{[^}]+\}", v, path) for v in PATH_VALUES]
        for j, url in enumerate(urls):
            ip = {"cf-connecting-ip": f"203.1.{i % 250}.{j + 1}"}
            if "GET" in methods:
                for q in QUERIES:
                    res = c.get(url + q, headers=ip)
                    hits += 1
                    if _crash(res.status_code):
                        broken.append(("GET", url + q[:40], res.status_code))
            if "POST" in methods:
                for b in BODIES:
                    res = c.post(url, content=b, headers={**ip, "content-type": "application/json"})
                    hits += 1
                    if _crash(res.status_code):
                        broken.append(("POST", url, b[:30], res.status_code))
    assert hits > 300
    assert not broken, broken
