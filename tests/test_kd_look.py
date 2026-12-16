"""หน้าตาเดียวของทุกหน้า (static/kd-look.css) — บ้านหลังเดียว · แผนจัดหน้าตา ขั้นที่ 1 · 15 ธ.ค. 2569

พี่คิงเปิดดูเว็บแล้วบอกว่า "ดูเละเทะมาก" "เหมือนทำคนละคน" — ตรวจแล้ว 25 จาก 31 หน้าตั้งสีเอง
(ทอง 7 เฉด ตัวอักษรขาว 3 แบบ หัวข้อ Cinzel/Orbitron/Noto ปนกัน พื้นหลังต่างกัน)
ไฟล์กลางนี้ทำให้ทุกหน้าใช้ชุดสี พื้นหลัง ตัวอักษร หัวข้อ การ์ด ปุ่ม และช่องกรอกชุดเดียวกับหน้าแรก
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "static"
CSS = (STATIC / "kd-look.css").read_text(encoding="utf-8")
LINK = '<link rel="stylesheet" href="/static/kd-look.css">'

# หน้าแรกกับห้องตัวอย่างใช้ app.css อยู่แล้ว · ท้องฟ้าจริงสีต้องไม่เพี้ยน · หน้าฉุกเฉินไม่แตะ (เหมือน tests/test_brand_css.py)
SKIP = {"index.html", "kit.html", "sky.html", "safe.html"}
PAGES = sorted(p.name for p in STATIC.glob("*.html") if p.name not in SKIP)


def _css_without_comments():
    return re.sub(r"/\*.*?\*/", "", CSS, flags=re.S)


def test_every_page_loads_the_shared_look_once_and_last():
    assert len(PAGES) >= 27
    for f in PAGES:
        s = (STATIC / f).read_text(encoding="utf-8")
        assert s.count(LINK) == 1, f
        head_end = s.index("</head>")
        at = s.index(LINK)
        assert at < head_end, f
        # โหลดหลังสไตล์ของหน้าเอง ตัวแปรชุดเดียวจึงชนะชื่อเดิมของหน้า
        for m in re.finditer(r"<style\b|<link rel=\"stylesheet\"", s[:head_end]):
            assert m.start() <= at, f"{f}: มีสไตล์โหลดหลัง kd-look.css"


def test_pages_left_alone_on_purpose_do_not_load_it():
    for f in SKIP:
        assert "kd-look.css" not in (STATIC / f).read_text(encoding="utf-8"), f


def test_no_page_loads_the_old_tone_file_twice_over():
    for f in STATIC.glob("*.html"):
        assert "brand/brand.css" not in f.read_text(encoding="utf-8"), f.name


def test_raw_colors_live_only_in_the_token_block():
    css = _css_without_comments()
    first = re.search(r":root\s*\{.*?\n\}", css, re.S)
    rest = css[first.end():]
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(", rest), "สีดิบนอกบล็อก token แรก"
    assert "!important" not in css and "@import" not in css and "url(" not in css


def test_old_page_variables_point_to_one_palette():
    css = _css_without_comments()
    # ชื่อตัวแปรที่หน้าต่างๆ ใช้ซ้ำกันมากที่สุด (นับ 15 ธ.ค.) ต้องชี้มาที่ชุดเดียว
    for name in ("--void", "--bg", "--gold", "--gold-hi", "--line", "--tx-hi", "--tx", "--tx-lo", "--txt", "--dim",
                 "--ink", "--ink-2", "--ink-3", "--red", "--ok", "--latte"):
        m = re.search(re.escape(name) + r"\s*:\s*([^;]+);", css)
        assert m and m.group(1).strip().startswith("var(--kd-"), name


def test_one_font_for_body_and_headings():
    css = _css_without_comments()
    for name in ("--f", "--f-body", "--f-display", "--f-title", "--f-serif"):
        assert re.search(re.escape(name) + r"\s*:\s*var\(--kd-f\);", css), name
    assert "Cinzel" not in css and "Orbitron" not in css
    assert re.search(r":where\(h1,h2,h3\)[^{]*\{[^}]*letter-spacing:normal", css)   # ไทยถ่างตัวแล้วอ่านยาก


def test_background_glow_never_covers_content():
    css = _css_without_comments()
    rule = re.search(r"html:root::before\{([^}]*)\}", css).group(1)
    assert "pointer-events:none" in rule and "z-index:-1" in rule
    assert "animation" not in css


def test_shared_menu_is_never_restyled():
    # แถบบนกับเมนูกลาง (kd_nav.js) มีหน้าตาของตัวเองแล้ว — ทุกกฎที่แตะองค์ประกอบทั่วไปต้องเว้น .kdn และ .kdn-sheet
    css = _css_without_comments()
    for sel in re.findall(r"(html:root body[^{]*)\{", css):
        if sel.strip() == "html:root body":
            continue
        assert ":not(.kdn *,.kdn-sheet *)" in sel, sel
