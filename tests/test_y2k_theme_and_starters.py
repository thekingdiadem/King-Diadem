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


def test_pixel90s_and_now_themes_keep_text_sharp():
    for base, inks, on_btn in (
        ("#0f1b12", ("#f1ede4", "#d6e8c8", "#b9d1a8", "#b6e36b", "#ffd76b", "#8fe3b0"), ("#b6e36b", "#ffd76b")),
        ("#121214", ("#f1ede4", "#e4e4ea", "#c4c4cc", "#d4ff3a", "#c8b6ff", "#ffd36b"), ("#d4ff3a", "#c8b6ff")),
    ):
        for ink in inks:
            assert _cr(ink, base) >= 7, (base, ink)
        for bg in on_btn:                                            # ตัวอักษรเข้มบนปุ่ม/ฟองสีสด
            assert _cr(base, bg) >= 7, (base, bg)
    assert 'html[data-theme="y90"]{' in PAGE and 'html[data-theme="now"]{' in PAGE


def test_every_vibe_is_one_tap_in_the_color_menu():
    """แถว vibe เคยอยู่ใต้ตัวอย่างคำถาม ตอนนี้อยู่ที่ปุ่มโหมดสีมุมขวาบนที่เดียว (บ้านหลังเดียว ขั้นที่ 6)"""
    picks = re.findall(r'data-theme-pick="(\w+)"', PAGE)
    for t in ("night", "y90", "y2k", "now"):
        assert t in picks, t
    assert "applyTheme(b.getAttribute('data-theme-pick'))" in PAGE
    for t in ("y90", "y2k", "now"):
        assert f"{t}: '#" in PAGE                                    # ทุก vibe มีสีพื้นใน KD_themeVars (ไม่งั้นเด้งกลับกลางคืน)


def test_reactions_use_own_icons_and_stay_on_device():
    js = PAGE[PAGE.index("var RX = ["):PAGE.index("/* ── ปุ่มช่วยได้/ยังไม่ช่วย")]
    for icon in re.findall(r"\['([a-z]+)', '", js):
        assert icon in ICONS, icon
    assert "fetch(" not in js                                        # ปฏิกิริยาไม่ส่งไปเซิร์ฟเวอร์
    assert "m.rx = m.rx === k ? '' : k; Chat.persist();" in js       # แตะซ้ำ = เอาออก


def test_new_icons_live_inside_the_sprite_not_the_comment():
    svg = Path("static/icons/kd.svg").read_text(encoding="utf-8")
    body = svg[svg.index('<svg xmlns'):]
    assert '<symbol id="laugh"' in body and '<symbol id="teary"' in body


def test_chat_motion_respects_calm_mode():
    assert "html.kd-calm :is(.m.enter .bubble,.thinking i){animation:none}" in PAGE
    assert "@media (prefers-reduced-motion:reduce){ .m.enter .bubble,.thinking i,.rx button.pop{animation:none} }" in PAGE
