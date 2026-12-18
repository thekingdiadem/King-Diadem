"""ชื่อเรื่องบนสุดของหน้า /universe ("THE UNIVERSE THAT RESTORES CHOICE") ต้องเป็น Cinzel ถ่างตัว

PR #504 (16 ธ.ค. 2569) ให้ kd-look.css ตั้งหัวข้อทุกหน้าเป็น Noto Sans Thai Looped ไม่ถ่างตัว
กฎนั้นทับ .hero-title ของหน้านี้ ชื่อเลยกลายเป็นตัวหัวกลมธรรมดา พี่คิงบอกว่าดูจืด อยากได้ Cinzel คืน
เทสต์นี้กันไม่ให้กฎกลางทับชื่อนี้อีก โดยยังให้ตัวไทยตกไปที่ฟอนต์ไทยได้ (Cinzel ไม่มีตัวไทย)
"""
import re
from pathlib import Path

STATIC = Path(__file__).resolve().parent.parent / "static"
PAGE = (STATIC / "king_diadem_universe.html").read_text(encoding="utf-8")
LOOK = (STATIC / "kd-look.css").read_text(encoding="utf-8")


def _rules(css, selector):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return [m.group(1) for m in re.finditer(re.escape(selector) + r"\s*\{([^}]*)\}", css)]


def test_hero_title_is_cinzel_with_wide_spacing():
    body = " ".join(_rules(PAGE, "#hero .hero-title"))
    fam = re.search(r"font-family:([^;}]*)", body)
    assert fam, "ชื่อเรื่องต้องตั้งฟอนต์ไว้ที่ #hero .hero-title (ชนะกฎหัวข้อของ kd-look.css)"
    fonts = [f.strip().strip("'\"") for f in fam.group(1).split(",")]
    assert fonts[0] == "Cinzel"
    assert "Noto Sans Thai Looped" in fonts, "ตัวไทยต้องมีฟอนต์ไทยรองรับ"
    assert re.search(r"letter-spacing:\s*\.18em", body)


def test_hero_rule_beats_shared_heading_rule():
    # กฎกลางของ kd-look ใช้ html:root body :where(h1,...):not(...) = ไม่มี id
    # ชื่อเรื่องใช้ #hero (มี id) จึงชนะได้โดยไม่ต้องแก้ลำดับโหลด kd-look.css ที่ต้องอยู่ท้ายสุด
    assert "html:root body :where(h1,h2,h3)" in LOOK
    assert "#" not in LOOK.split("html:root body :where(h1,h2,h3)")[1].split("{")[0]


def test_cinzel_font_is_loaded_on_the_page():
    assert re.search(r"fonts\.googleapis\.com/css2\?family=Cinzel", PAGE)
