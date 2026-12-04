"""ไฟล์หลักของหน้าแรกแคชได้นาน: ลิงก์มี ?v=<hash เนื้อไฟล์> + Cache-Control immutable

เดิมทุกครั้งที่เปิดแอป เบราว์เซอร์ต้องถามเซิร์ฟเวอร์ซ้ำว่า app.js/app.css เปลี่ยนไหม
บนมือถือเน็ตช้าแค่การถามไปกลับก็ช้าแล้ว — ตอนนี้เปิดครั้งที่สองใช้ของในเครื่องได้ทันที
และไฟล์เปลี่ยนเมื่อไหร่ ลิงก์ก็เปลี่ยนตาม ไม่มีทางค้างตัวเก่า
"""
import hashlib
import re
from pathlib import Path

from core import http_guard as G

ROOT = Path(__file__).resolve().parent.parent


def test_front_page_links_carry_content_hash(client):
    html = client.get("/").text
    for n in ("app.js", "app.css", "i18n.js"):
        want = hashlib.sha256((ROOT / "static" / n).read_bytes()).hexdigest()[:10]
        assert f'"/static/{n}?v={want}"' in html, n
        assert f'"/static/{n}"' not in html


def test_versioned_assets_are_immutable(client):
    v = G.asset_version("app.js")
    r = client.get(f"/static/app.js?v={v}")
    assert r.status_code == 200 and "immutable" in r.headers["cache-control"]


def test_unversioned_assets_still_revalidate(client):
    """ลิงก์แบบเดิม (หน้าอื่นที่ยังไม่มี ?v=) ต้องเช็กเวอร์ชันทุกครั้งเหมือนเดิม — กันค้างตัวเก่า"""
    assert client.get("/static/app.js").headers["cache-control"] == "no-cache"
    assert client.get("/static/app.css?x=1").headers["cache-control"] == "no-cache"


def test_service_worker_keeps_versioned_files_for_offline():
    sw = (ROOT / "static" / "service-worker.js").read_text(encoding="utf-8")
    assert re.search(r"/\^\\\?v=\[0-9a-f\]\+\$/", sw)            # ?v=<hash> แคชได้ query อื่นไม่แตะ
    assert "ignoreSearch" in sw                                  # ออฟไลน์ยังใช้ตัวที่เก็บไว้ได้
