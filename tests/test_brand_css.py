"""โทนเดียวกันทุกหน้า: หน้านอกหน้าแรกเคยเป็นพื้นดำเรียบ และหน้าสมัครมีลิงก์ข้อกำหนด/ความเป็นส่วนตัวเป็นน้ำเงินเข้มบนพื้นมืด อ่านแทบไม่ออก"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS = (ROOT / "static/brand/brand.css").read_text(encoding="utf-8")
PAGES = ["guide", "learn", "privacy", "terms", "support", "refund", "architecture", "notfound", "wallet", "register",
         "letter", "report", "ask", "offline"]   # ไม่รวม sky (ท้องฟ้าจริง สีต้องไม่เพี้ยน) และ safe (หน้าฉุกเฉิน ไม่แตะ)


def test_every_secondary_page_loads_the_shared_tone_once():
    # 15 ธ.ค. 2569: แสงสนธยาย้ายเข้า static/kd-look.css (หน้าตาเดียวทุกหน้า · tests/test_kd_look.py) — หน้าไม่โหลดซ้ำสองไฟล์
    for f in PAGES:
        s = (ROOT / f"static/{f}.html").read_text(encoding="utf-8")
        assert s.count('<link rel="stylesheet" href="/static/kd-look.css">') == 1, f
        assert "brand/brand.css" not in s, f


def test_shared_tone_is_light_touch():
    assert "pointer-events:none" in CSS                       # แสงบรรยากาศไม่บังการกด
    assert "url(" not in CSS and "animation" not in CSS and "@import" not in CSS
    assert ":where(a:not([class])){color:#ecd6a6" in CSS      # น้ำหนักศูนย์: สีลิงก์ที่หน้านั้นกำหนดเองยังชนะ


def test_login_uses_the_k_logo():
    """เจ้าของโปรเจกต์เปลี่ยนโลโก้เป็นตรา K: พื้นมือถือไม่มีโลโก้ซ้อนหลังการ์ด · โลโก้บนการ์ดพื้นโปร่ง (ไม่ใช่เหรียญพื้นดำ)"""
    from PIL import Image
    for f, size in (("hero.jpg", (2560, 1440)), ("hero_m.jpg", (1280, 720))):
        assert Image.open(ROOT / "static" / f).size == size
    for f in ("logo.png", "brand/k-logo.png"):
        im = Image.open(ROOT / "static" / f)
        assert im.mode == "RGBA" and im.getpixel((2, 2))[3] == 0 and im.getchannel("A").getextrema()[1] > 240
    assert (ROOT / "scripts/hero/build_k_hero.py").exists()
    for page in ("login.html", "register.html"):
        assert "The Universe that Restores Choice" in (ROOT / "static" / page).read_text(encoding="utf-8")
    css = (ROOT / "static/portal.css").read_text(encoding="utf-8")
    assert "brightness(.5)" not in css and "prefers-reduced-motion: no-preference) { #bg { animation" in css


def test_crest_keeps_the_original_barbed_wings():
    svg = (ROOT / "static/brand/crest.svg").read_text(encoding="utf-8")
    assert 'id="barb"' in svg and svg.count('href="#barb"') >= 5


def test_login_card_states_the_real_offer():
    """เจ้าของโปรเจกต์: คนเห็นหน้าเข้าสู่ระบบแล้วต้องเข้าใจว่าได้อะไรและอยากเติมเงิน — ตัวเลขต้องตรงกับที่ระบบคิดจริง"""
    import app as kd
    from fastapi.testclient import TestClient
    page = (ROOT / "static/login.html").read_text(encoding="utf-8")
    assert 'id="v-free"' in page and 'id="v-price"' in page and "fetch('/me'" in page
    me = TestClient(kd.app).get("/me").json()
    assert me["free_limit"] == kd.FREE_DAILY_RUNS and me["price_per_message"] == round(kd.RUN_COST * kd.THB_PER_CREDIT, 2)
    assert "เรื่องฉุกเฉินตอบฟรีเสมอ" in page          # app.py: ข้อความด่วนตอบแบบ unmetered แม้โควตาหมด
    assert "ระนาบการตัดสินใจ" not in page
