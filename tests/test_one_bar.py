"""แถบบนเดียวทุกหน้า — ขั้นที่ 2 ของการเก็บงานหน้าตา (พี่คิงสั่ง 17 ธ.ค. 2569)

พี่คิงบอกว่าหน้าเว็บ "เหมือนทำคนละคน": บางหน้ามีแถบกลาง แล้วใต้แถบยังมีลิงก์ "← หน้าหลัก" "← BACK"
หรือแถวโลโก้ KING DIADEM ของตัวเองซ้ำอีกชั้น บางหน้า (เข้าสู่ระบบ สมัคร แอดมิน) ไม่มีทางกลับบ้านเลย
เทสต์นี้กันไม่ให้กลับไปเป็นแบบนั้น:
  1. หน้าที่ยังไม่มีแถบ ได้แถบกลางแล้ว
  2. ก่อนหัวข้อแรกของหน้า ไม่มีลิงก์กลับหน้าแรกของหน้าเอง (แถบกลางมีปุ่มกลับบ้านแล้ว)
  3. ไม่มีแถวโลโก้หรือแถบหัวที่สองซ้ำใต้แถบกลาง
  4. ตัวเลือกภาษาของหน้าราคาอาหารและภัยใกล้ตัวยังอยู่ — สองหน้านี้มี 7 และ 13 ภาษา
     (พม่า ลาว เขมร สำหรับแรงงานข้ามชาติ) ส่วนเมนูกลางมีแค่ไทย/อังกฤษ
อ่านไฟล์ตรงๆ ไม่ต้องเปิดเซิร์ฟเวอร์"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S = ROOT / "static"
TAG = re.compile(r'<script src="/static/kd_nav\.js"([^>]*)\bdefer\b[^>]*></script>')

NEWLY_BARRED = ["login.html", "register.html", "kit.html",
                "admin_label.html", "admin_medical.html", "admin_security.html"]
# หน้าแรกมีแถบของแอปเอง · หน้าออฟไลน์เปิดตอนไม่มีเน็ต เมนูพาไปหน้าไหนก็เปิดไม่ได้
NO_BAR = {"index.html", "offline.html"}


def _read(name):
    return (S / name).read_text(encoding="utf-8")


def _bar_pages():
    out = []
    for p in sorted(S.glob("*.html")):
        m = TAG.search(p.read_text(encoding="utf-8"))
        if m and "float" not in m.group(1) and "none" not in m.group(1):
            out.append(p.name)
    return out


def test_pages_that_had_no_way_home_now_have_the_bar():
    for f in NEWLY_BARRED:
        m = TAG.search(_read(f))
        assert m and "data-mode" not in m.group(1), f


def test_every_page_has_the_shared_nav_except_home_and_offline():
    missing = [p.name for p in S.glob("*.html")
               if p.name not in NO_BAR and "kd_nav.js" not in p.read_text(encoding="utf-8")]
    assert not missing, f"หน้าเหล่านี้ยังไม่มีแถบบนกลาง: {missing}"


def test_no_own_home_link_above_the_first_heading():
    # ลิงก์กลับท้ายหน้า (เช่น "กลับไปใช้งาน →") ยังมีได้ เพราะอ่านจบแล้วไปต่อ — ห้ามแค่ที่ซ้ำกับแถบด้านบน
    for f in _bar_pages():
        src = _read(f)
        body = src[src.index("<body"):]
        h1 = re.search(r"<h1\b", body)
        assert h1, f
        top = body[:h1.start()]
        own = [a for a in re.findall(r'<a [^>]*href="/(?:\?[^"]*)?"[^>]*>', top) if "err-btn" not in a]
        assert not own, f"{f}: มีลิงก์กลับหน้าแรกซ้ำใต้แถบกลาง {own}"


def test_no_second_logo_row_or_brand_bar():
    for f in _bar_pages():
        src = _read(f)
        assert '<div class="top"><img src="/static/logo.png"' not in src, f
        assert 'class="nav-brand"' not in src, f
        assert "← BACK" not in src and 'class="back-link' not in src and '<a class="back"' not in src, f


def test_circuit_header_keeps_only_its_title():
    assert "<header><h1>วงจรระบบ</h1></header>" in _read("circuit.html")


def test_food_and_nearby_keep_their_many_languages():
    for f, n in (("food.html", 7), ("nearby.html", 13)):
        src = _read(f)
        sel = re.search(r'<select id="lang"[^>]*>(.*?)</select>', src, re.S)
        assert sel and sel.group(1).count("<option") == n, f
        assert 'data-t="back"' not in src and '<nav class="top">' not in src, f


def test_login_card_stays_centred_under_the_bar():
    css = (S / "portal.css").read_text(encoding="utf-8")
    assert "body.kdn-on #app { min-height: calc(100vh - 52px); min-height: calc(100dvh - 52px); }" in css
