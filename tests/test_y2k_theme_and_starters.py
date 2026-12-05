"""ชุดสี Y2K นีออน + ปุ่ม "สุ่มเรื่องอื่น" ของตัวอย่างคำถามหน้าแรก (ให้วัยรุ่นเห็นเรื่องของตัวเอง)"""
import re
from pathlib import Path
from tests._front import front_page

PAGE = front_page()
ICONS = set(re.findall(r'id="([a-z-]+)"', Path("static/icons/kd.svg").read_text(encoding="utf-8")))


def _lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def _cr(a, b):
    a, b = sorted([_lum(a), _lum(b)], reverse=True)
    return (a + .05) / (b + .05)


def test_y2k_text_stays_sharp_on_dark_base():
    assert 'html[data-theme="y2k"]{' in PAGE
    for ink in ("#f1ede4", "#e2d6f2", "#c9b9de", "#ff8fe0", "#7df5ff", "#b8ff6a", "#ffe066"):
        assert _cr(ink, "#0d0618") >= 7, ink
    for bg in ("#ff8fe0", "#c9a6ff", "#7df5ff", "#b8ff6a"):          # ตัวอักษรบนปุ่มโครเมียมรุ้ง/ป้ายมะนาว
        assert _cr("#1a0b2e", bg) >= 7, bg


def test_y2k_shine_stops_when_motion_reduced():
    assert 'html.kd-calm[data-theme="y2k"] :is(.btn.primary,#send){animation:none}' in PAGE
    assert '@media (prefers-reduced-motion:reduce){ html[data-theme="y2k"]' in PAGE


def test_shuffle_sets_are_complete_and_use_real_icons():
    js = PAGE[PAGE.index("var ST_SETS = ["):PAGE.index("var stAt = 0;")]
    sets = js.split("],\n  [")
    assert len(sets) >= 4
    for chunk in sets:
        items = re.findall(r"\['([a-z-]+)', '([^']+)', '([^']+)'\]", chunk)
        assert len(items) == 4, chunk                                # ปุ่มในหน้ามี 4 ปุ่ม
        for icon, label, q in items:
            assert icon in ICONS, icon                               # ไอคอนที่ไม่มีจะกลายเป็นช่องว่าง
            assert len(label) <= 32 and len(q) > len(label) - 5


def test_shuffle_button_is_wired_without_inline_handlers():
    assert 'id="st-more"' in PAGE and "onclick" not in PAGE.split('id="st-more"')[1][:80]
    assert "more.addEventListener('click'" in PAGE
    assert "b.appendChild(document.createTextNode(it[1]))" in PAGE    # ข้อความปุ่มไม่ผ่าน innerHTML
