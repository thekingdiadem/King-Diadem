"""เฟส A ของ docs/UXUI_BLUEPRINT.md: ระบบออกแบบกลาง KD KIT
ชิ้นใหม่ต้องใช้ token เท่านั้น — สีดิบหรือตัวเลขดิบทำให้หน้าตาแตกเป็นหลายแบบอีก"""
import re

CSS = open("static/app.css", encoding="utf-8").read()
KIT = CSS[CSS.index("/* ══ KD KIT"):]


def test_tokens_exist():
    for t in ("--sp-1", "--sp-7", "--fs-xs", "--fs-2xl", "--r-sm", "--r-xl", "--t-fast", "--t-slow", "--tap"):
        assert t + ":" in KIT, t


def test_kit_uses_no_raw_colors():
    rules = KIT.split("*/", 1)[1]                                                  # ข้ามคำอธิบายหัวบล็อก
    assert not re.findall(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", rules), "ชิ้นใน KD KIT ต้องใช้ตัวแปรสีชุด TIMELESS"


def test_kit_components_and_tap_size():
    for c in (".kd-btn{", ".kd-card{", ".kd-chip{", ".kd-means{", ".kd-sheet{"):
        assert c in KIT, c
    assert "min-height:var(--tap)" in KIT.split(".kd-btn{", 1)[1].split("}", 1)[0]    # ปุ่มใหญ่พอสำหรับนิ้วผู้สูงอายุ
    assert "prefers-reduced-motion" in KIT


def test_pill_radius_is_one_token():
    assert "border-radius:999px" not in CSS


def test_showroom_page():
    page = open("static/kit.html", encoding="utf-8").read()
    for c in ("kd-btn", "kd-card", "kd-chip", "kd-means", "kd-sheet"):
        assert c in page, c
    assert 'name="robots" content="noindex"' in page
    assert not re.search(r"\son[a-z]+=", page)                                     # CSP: ไม่มี onclick ในแท็ก


def test_chat_cards_share_one_shape():
    """การ์ดในแชท 5 แบบใช้มุม ระยะ พื้นจาก KD KIT ชุดเดียว — ไม่ขรุขระ"""
    rule = KIT.split(".crisis-card,.help-card,.qk,.dz,.companion{", 1)[1].split("}", 1)[0]
    for t in ("var(--r-lg)", "var(--sp-3)", "var(--pane)", "var(--fs-sm)"):
        assert t in rule, t


# ── กันสีดิบงอกเพิ่ม (เฟส A) ──
# สีดิบเดิมในไฟล์ยังมีอยู่ (ธีมเก่า) แต่ห้ามเพิ่ม — ของใหม่ต้องใช้ตัวแปรสีจากชุด TIMELESS
# ลดสีดิบลงได้เมื่อไหร่ ให้ลดตัวเลขเพดานตามด้วย (ไม่ลดเพดาน = เปิดช่องให้งอกกลับ)
# +2 rgba (734 → 736): เงาโหมดสว่างของตรามงกุฎ PR 186 บนหน้าระบบ — เจ้าของโปรเจกต์ขอให้เหมือนเดิมเป๊ะ จึงคงค่าสีเดิมไว้
RAW_HEX_MAX, RAW_RGBA_MAX = 409, 736


def test_no_new_raw_colors_anywhere_in_app_css():
    css = CSS
    hexes = len(re.findall(r"#[0-9a-fA-F]{3,8}\b", css))
    rgbas = len(re.findall(r"rgba?\(", css))
    assert hexes <= RAW_HEX_MAX and rgbas <= RAW_RGBA_MAX, (
        f"สีดิบเพิ่มขึ้น (hex {hexes}/{RAW_HEX_MAX} · rgba {rgbas}/{RAW_RGBA_MAX}) — ใช้ var(--...) จากชุดสี TIMELESS แทน")


def test_old_buttons_chips_dialogs_use_kit_sizes():
    kit = KIT
    assert ".btn{min-height:var(--tap)" in kit and ".chip{min-height:32px" in kit
    assert "dialog:not(.axis){border-radius:var(--r-xl)}" in kit
