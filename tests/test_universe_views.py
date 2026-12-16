"""บ้านหลังเดียว ขั้นที่ 3 — หลุมดำ ท้องฟ้าคืนนี้ ระบบสุริยะ เปิดเป็นมุมมองในแท็บจักรวาล ไม่หลุดออกจากแอป

เดิม: ท้องฟ้ากับระบบสุริยะเป็นปุ่มลิงก์ กดแล้วไปหน้าอื่น · หลุมดำ (/saturn) ไม่มีทางเข้าจากแอปเลย
ตอนนี้: ทั้ง 3 อยู่ในแถบมุมมองดาวของแท็บจักรวาล เปิดในกรอบ (iframe เว็บเดียวกัน) มีปุ่มกลับจักรวาลของฉัน
เซิร์ฟเวอร์ยอมให้ฝังเฉพาะ 3 หน้านี้ และเฉพาะในเว็บเราเอง · หน้าอื่นยังห้ามฝังเหมือนเดิม (กัน clickjacking)"""
import re
from pathlib import Path

from tests._front import front_page

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "static"
PAGE = front_page()
JS = (STATIC / "app.js").read_text(encoding="utf-8")
NAV = (STATIC / "kd_nav.js").read_text(encoding="utf-8")
VIEWS = {"saturn": "/saturn", "sky": "/sky", "planets": "/static/planets.html"}


def test_dock_has_the_three_views_as_real_links():
    """ปุ่มมุมมองดาวเป็นลิงก์จริง — ไม่มี JS ก็ยังเปิดหน้าเต็มได้ · หลุมดำมีทางเข้าจากแอปแล้ว"""
    dock = re.search(r'<nav class="u-dock" id="u-dock"[^>]*>(.*?)</nav>', PAGE, re.S)
    assert dock, "แท็บจักรวาลต้องมีแถบมุมมองดาว #u-dock"
    for key, href in VIEWS.items():
        assert f'href="{href}" data-uv="{key}"' in dock.group(1), key
    assert dock.group(1).count('class="u-orb"') == 3


def test_view_panel_has_back_button_frame_and_full_screen_link():
    for needle in ('id="u-view"', 'id="u-back"', 'id="u-frame"', 'id="u-pop"', 'id="u-trails"', 'allow="geolocation"'):
        assert needle in PAGE, needle
    assert 'target="_top"' in PAGE.split('id="u-pop"')[1].split(">")[0]


def test_no_inline_handlers_in_new_markup():
    """CSP ไม่มี 'unsafe-inline' — handler ในแท็กไม่ทำงาน ต้องผูกใน app.js"""
    part = PAGE[PAGE.index('id="u-dock"'):PAGE.index('id="u-frame"') + 200]
    assert not re.search(r"\son[a-z]+=", part)


def test_app_opens_and_closes_views_in_the_tab():
    assert "var UView = (function(){" in JS
    assert "UI_SEL = '.u-top,#u-card,.u-legend,.u-empty,#u-view'" in JS, "แตะในมุมมองดาวต้องไม่ไปเลือกดาวของจักรวาลข้างหลัง"
    assert "if(v !== 'universe') UView.close(true);" in JS, "ออกจากแท็บจักรวาลต้องปิดมุมมองดาว หน้าในกรอบไม่วิ่งค้าง"
    assert "F.src = 'about:blank'" in JS
    assert "e.ctrlKey || e.metaKey || e.shiftKey" in JS, "กดค้าง/เปิดแท็บใหม่ ยังเป็นลิงก์ปกติ"
    assert "UView.open(qs.get('view'))" in JS, "ลิงก์ ?tab=universe&view=sky เปิดมุมมองตรงได้"


def test_star_trails_look_has_each_view():
    """เอกลักษณ์: ลายดาวหมุนวง วาดด้วยโค้ด (ไม่ใช้ไฟล์ภาพ) มีครบทั้ง 3 มุมมอง"""
    for key in VIEWS:
        assert re.search(rf"\b{key}:\s*\{{ x:", JS), key
    css = (STATIC / "app.css").read_text(encoding="utf-8")
    assert "@keyframes u-turn" in css
    assert re.search(r"prefers-reduced-motion[^{]*\{[^}]*\.u-view", css, re.S) or "html.kd-calm .u-view" in css


def test_shared_nav_steps_aside_when_embedded():
    """หน้าในกรอบไม่วาดแถบเมนูซ้ำ (แอปมีแล้ว) และลิงก์ไปหน้าอื่นเปิดเต็มหน้าต่าง"""
    assert "window.top.location.origin === location.origin" in NAV
    assert "kdn-embed" in NAV and "window.top.location.href = a.href" in NAV
    assert "body.kdn-embed #sky-home{display:none}" in (STATIC / "sky.html").read_text(encoding="utf-8")
    assert "body.kdn-embed .top .brand{visibility:hidden}" in (STATIC / "planets.html").read_text(encoding="utf-8")


def test_only_the_three_views_may_be_framed_and_only_by_us(client):
    for path in ("/saturn", "/sky", "/static/planets.html", "/static/sky.html", "/static/black_saturn.html"):
        h = client.get(path).headers
        assert h.get("x-frame-options") == "SAMEORIGIN", path
        csp = h.get("content-security-policy", "")
        assert "frame-ancestors 'self'" in csp and "frame-ancestors 'none'" not in csp, path
        assert "default-src 'self'" in csp and "object-src 'none'" in csp, path
    for path in ("/", "/health", "/static/king_diadem_universe.html", "/circuit", "/static/index.html"):
        h = client.get(path).headers
        assert h.get("x-frame-options") == "DENY", path
        assert "frame-ancestors 'none'" in h.get("content-security-policy", ""), path
