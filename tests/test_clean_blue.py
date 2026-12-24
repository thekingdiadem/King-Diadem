"""ชุดสี CLEAN BLUE (static/clean.css) — พี่คิง 23 ธ.ค. 2569:
"สีแย่ลงมาก ทุกหน้าเลย แสบตามาก ไม่คลีนตาเหมือนคลาวด์ อยากได้ฟ้าน้ำเงินโทนมืดที่คลีนมากราวกับขาว ทุกหน้าจริงๆ ตั้งแต่หน้าแรก"
เทสต์นี้กันไม่ให้สีจัด แสงส้ม หรือตัวหนังสือจางกลับมา"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS = (ROOT / "static/clean.css").read_text(encoding="utf-8")
BODY = re.sub(r"/\*.*?\*/", "", CSS, flags=re.S)


def _tok(name):
    m = re.search(r"--" + name + r":(#[0-9a-fA-F]{6})", CSS)
    assert m, name
    return m.group(1)


def _lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def _cr(a, b):
    a, b = sorted([_lum(a), _lum(b)], reverse=True)
    return (a + .05) / (b + .05)


def test_loaded_last_on_the_first_page():
    html = (ROOT / "static/index.html").read_text(encoding="utf-8")
    assert html.index("/static/clean.css") > html.index("/static/scenes/scenes.css") > html.index("/static/app.css")


def test_raw_colours_only_in_the_palette_block():
    first = re.search(r":root\{.*?\n\}", BODY, re.S)
    assert first
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", BODY[first.end():]), "สีดิบต้องอยู่ในบล็อก :root เท่านั้น"


def test_dark_text_is_aaa_on_page_and_cards():
    for bg in ("c-bg", "c-surface", "c-surface-2"):
        for ink in ("c-ink", "c-ink-2", "c-ink-3", "c-accent", "c-data", "c-gold", "c-ok", "c-bad"):
            assert _cr(_tok(ink), _tok(bg)) >= 7, (ink, bg)


def test_light_text_is_aaa_on_white_cards():
    for bg in ("l-surface", "l-surface-2"):
        for ink in ("l-ink", "l-ink-2", "l-ink-3", "l-accent", "l-data", "l-gold", "l-ok"):
            assert _cr(_tok(ink), _tok(bg)) >= 7, (ink, bg)


def test_buttons_are_readable():
    assert _cr(_tok("c-on-accent"), _tok("c-btn-2")) >= 7
    assert _cr(_tok("l-on-btn"), _tok("l-btn")) >= 7


def test_background_is_calm_blue_not_black():
    r, g, b = (int(_tok("c-bg")[i:i + 2], 16) for i in (1, 3, 5))
    assert b > r and b > g and 0.005 < _lum(_tok("c-bg")) < 0.02      # น้ำเงินมืด ไม่ดำสนิท ไม่สว่างจนแสบ


def test_no_warm_haze_and_no_gold_rims():
    assert "html::before,html.opening::before,html.kd-lite::before{background:none!important}" in BODY
    assert re.search(r":is\(\.card,\.glass,\.u-link,\.u-legend\)::before\{background:none!important\}", BODY)
    look = (ROOT / "static/kd-look.css").read_text(encoding="utf-8")
    assert "--kd-glow:none;" in look and "--kd-bg:#0f1729;" in look           # หน้าอื่นทั้งเว็บใช้พื้นเดียวกัน


def test_theme_menu_is_opaque():
    rule = re.search(r"\.theme-menu\{([^}]*)\}", BODY).group(1)
    assert "background:var(--c-surface)" in rule and "backdrop-filter:none" in rule


def test_scene_pictures_are_toned_down():
    assert re.search(r"\.scene \.sc-img\{filter:saturate\(\.\d+\)", BODY)


def test_top_pictures_are_tinted_dark_blue():
    """พี่คิง 24 ธ.ค.: "ย้อมเป็นน้ำเงินเลย" — ภาพบนสุดหน้าเครื่องมือกับหน้าระบบเป็นขาวดำแล้วย้อมด้วยน้ำเงินเข้มชั้นเดียว"""
    assert re.search(r"--c-tint:#[0-9a-f]{6}", BODY)
    assert re.search(r"\.scene :is\(\.sc-img,\.sc-lit\)\{filter:grayscale\(1\)", BODY)
    assert re.search(r"::after\{[^}]*background:var\(--c-tint\);mix-blend-mode:color", BODY)
    tint = re.search(r"--c-tint:#([0-9a-f]{6})", BODY).group(1)
    r, g, b = (int(tint[i:i + 2], 16) for i in (0, 2, 4))
    assert b > g > r and b - r >= 40          # เฉดน้ำเงินชัด ไม่ใช่เทา


ROOT_BLOCK = re.search(r":root\{(.*?)\}", BODY, re.S).group(1)
TOKENS = dict(re.findall(r"(--[cl]-[a-z0-9-]+):(#[0-9a-f]{6,8})", ROOT_BLOCK))


def test_every_colour_has_a_job_written_down():
    """docs/COLOR.md คือหวี: ทุกสีใน :root ต้องมีหน้าที่เขียนไว้ และทุกสีในตารางต้องมีอยู่จริง"""
    doc = (Path(__file__).resolve().parents[1] / "docs" / "COLOR.md").read_text(encoding="utf-8")
    listed = set(re.findall(r"^\| `(--[cl]-[a-z0-9-]+)` \|", doc, re.M))
    assert set(TOKENS) == listed, (set(TOKENS) ^ listed)


def _hue(hexv):
    import colorsys
    r, g, b = (int(hexv[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return colorsys.rgb_to_hls(r, g, b)[0] * 360


def test_one_accent_per_mode_and_one_blue_family():
    accents = [k for k in TOKENS if re.fullmatch(r"--[cl]-accent\d*", k)]      # ห้ามมีสีเน้นที่สอง
    assert sorted(accents) == ["--c-accent", "--l-accent"]
    for k in ("--c-bg", "--c-surface", "--c-surface-2", "--c-tint", "--c-orb", "--l-ink", "--l-btn"):
        assert 205 <= _hue(TOKENS[k]) <= 235, (k, _hue(TOKENS[k]))


LIGHT = 'html[data-ink="dark"] body:not([data-view="universe"])'


def test_light_mode_text_uses_only_readable_ink():
    """โหมดสว่าง: ทุกกฎที่ตั้งสีตัวหนังสือต้องใช้หมึกโหมดสว่าง (ซึ่งคมกว่าพื้นขาว 7:1 ตามเทสต์ด้านบน)
    เดิมแถบข้างบนคอมเป็นตัวหนังสือสีอ่อนบนพื้นขาว อ่านไม่ออก (24 ธ.ค.)"""
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", BODY):
        if LIGHT not in sel:
            continue
        for val in re.findall(r"(?<![-\w])color:([^;!}]+)", body):
            val = val.strip()
            assert val in ("currentColor", "inherit") or re.fullmatch(r"var\(--l-(ink(-[23])?|accent|data|gold|ok|on-btn)\)", val), (sel.strip()[:90], val)


def test_sidebar_text_has_dark_ink_in_light_mode():
    """ชื่อแบรนด์ ปุ่มแชทใหม่ หน้าที่เลือกอยู่ และแชทที่เปิดอยู่ ต้องมีหมึกโหมดสว่างของตัวเอง ไม่ใช่สีอ่อนจากโหมดมืด"""
    for part in ("#sidebar .brand b", "#new-chat", ".nav button.on", ".sess.on button.t"):
        assert re.search(re.escape(LIGHT) + r" " + re.escape(part) + r"\{[^}]*color:var\(--l-", BODY), part


def test_observatory_roles_stay_apart():
    """ชุดหอดูดาว (พี่คิงเลือก 24 ธ.ค.): ทองหม่น = ของที่เลือก · ฟ้าหม่น = ข้อมูล · เสจ = สถานะดี
    สามสีต้องต่างกันจนแยกด้วยตาได้ และสีข้อมูลยังอยู่ในตระกูลน้ำเงิน"""
    import colorsys
    def hue(h):
        h = h.lstrip("#")[:6]
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        return colorsys.rgb_to_hls(r, g, b)[0] * 360
    assert 30 <= hue(_tok("c-accent")) <= 50
    assert 195 <= hue(_tok("c-data")) <= 225
    assert 120 <= hue(_tok("c-ok")) <= 160


def test_cut_pass_keeps_decoration_off():
    """รอบตัดจุดสะดุดตา (24 ธ.ค.): แสงเรืองและเส้นซ้อนที่ตัดแล้วต้องไม่กลับมา"""
    css = CSS
    for rule in ("#view-title{text-shadow:none!important}", ".dot.ok{box-shadow:none!important}", ".pill{box-shadow:none!important}"):
        assert rule in css, rule
    assert ".radio-row label:has(input:checked){border-color:var(--c-accent)!important" in css
