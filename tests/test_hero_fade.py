"""หัวเว็บบนหน้าโลก: เดิมตัวหนังสือค้างกลางจอตอนหมุนโลก ดูแข็ง
ตอนนี้ขึ้นให้อ่านตามปกติ จางหายเมื่อเริ่มลาก/หมุน/ซูม และกลับมาเองเมื่อปล่อยไว้ 8 วินาที"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JS = (ROOT / "static/cockpit_earth.js").read_text(encoding="utf-8")
HTML = (ROOT / "static/king_diadem_universe.html").read_text(encoding="utf-8")


def test_touch_hides_hero_and_idle_brings_it_back():
    assert "var HERO_IDLE = 8000" in JS
    assert "classList.add('kd-touch')" in JS and "classList.remove('kd-touch')" in JS
    for ev in ("'pointerdown', heroTouch", "'wheel', heroTouch", "if (e.buttons) heroTouch();"):
        assert ev in JS
    assert ".ec-zoom .ec-z" in JS


def test_css_fades_softly_and_respects_reduced_motion():
    assert "html.kd-touch #hero>div:not(.cockpit):not(.earth-ctl){transition:opacity .5s ease;opacity:0;pointer-events:none}" in HTML
    assert "@media (prefers-reduced-motion:reduce){html.kd-touch #hero" in HTML


def test_controls_stay_visible():
    """ปุ่มซูม/ค้นหา (.earth-ctl) และตัวโลก (.cockpit) ต้องไม่ถูกซ่อนไปด้วย"""
    rule = HTML[HTML.index("html.kd-touch #hero"):].split("}", 1)[0]
    assert ":not(.cockpit):not(.earth-ctl)" in rule
