"""ทุกหน้าที่เราบอก Google ต้องมีหัวข้อจริงหนึ่งอัน และมีประโยคไทยที่คนอ่านแล้วรู้ว่าหน้านี้คืออะไร

29 ธ.ค. 2569: หน้าท้องฟ้าไม่มีหัวข้อเลย หน้าระบบสุริยะใช้ชื่อดวงที่กำลังเปิดเป็นหัวข้อ
หน้าวงจรกับถาม LYLA มีแค่ชื่อ และหน้าคู่มือไม่บอกว่าเป็นคู่มือของอะไร — คนมาจาก Google แล้วไม่รู้ว่ามาถึงไหน
"""
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

from tests.test_shared_nav import NO_SCRIPT, PAGES, _sitemap

ROOT = Path(__file__).resolve().parent.parent
STATIC_PAGES = {p: f for p, f in PAGES.items() if f.endswith(".html") and p in _sitemap()}
THAI = re.compile(r"[\u0e00-\u0e7f]")


class _Read(HTMLParser):
    def __init__(self):
        super().__init__()
        self.h1, self.p, self._in = [], [], None

    def handle_starttag(self, tag, attrs):
        if tag == "h1":
            self.h1.append("")
            self._in = self.h1
        elif tag == "p":
            self.p.append("")
            self._in = self.p

    def handle_endtag(self, tag):
        if tag in ("h1", "p"):
            self._in = None

    def handle_data(self, data):
        if self._in is not None:
            self._in[-1] += data


def _read(path):
    r = _Read()
    r.feed((ROOT / STATIC_PAGES[path]).read_text(encoding="utf-8"))
    return r


def test_every_sitemap_page_is_checked_here():
    left = set(_sitemap()) - set(STATIC_PAGES) - set(NO_SCRIPT) - {"/", "/ideas"}   # สามหน้านี้มีเทสของตัวเอง
    assert not left, left


@pytest.mark.parametrize("path", sorted(STATIC_PAGES))
def test_page_has_one_real_heading(path):
    h1 = [" ".join(x.split()) for x in _read(path).h1]
    assert len(h1) == 1 and len(h1[0]) >= 5, h1


@pytest.mark.parametrize("path", sorted(STATIC_PAGES))
def test_page_says_what_it_is_in_a_sentence(path):
    said = [t for t in (" ".join(x.split()) for x in _read(path).p[:3]) if len(t) >= 30 and THAI.search(t)]
    assert said, f"{path} ยังไม่มีประโยคบอกว่าหน้านี้คืออะไร"


def test_solar_system_heading_does_not_change_with_the_planet():
    page = (ROOT / "static" / "planets.html").read_text(encoding="utf-8")
    assert "<h1>ระบบสุริยะ</h1>" in page and '<h2 id="name">' in page


def test_no_calc_that_browsers_throw_away():
    # calc(a+b) ไม่มีช่องว่างรอบ + ทั้งบรรทัดใช้ไม่ได้ — หน้าถาม LYLA เคยไม่มีขอบเลย กล่องชิดขอบจอมือถือ
    bad = [f.name for f in (ROOT / "static").glob("*.html")
           if re.search(r"calc\((?:[^;{}]*\))?\+", f.read_text(encoding="utf-8"))]
    assert not bad, bad


def test_text_does_not_touch_the_planet_card_and_sky_sheet_clears_the_menu():
    planets = (ROOT / "static" / "planets.html").read_text(encoding="utf-8")
    pads = re.findall(r"\.panel\{[^}]*?padding:\d+px (\d+)px", planets)
    assert len(pads) == 2 and min(map(int, pads)) >= 16
    sky = (ROOT / "static" / "sky.html").read_text(encoding="utf-8")
    # แผงอยู่เหนือขอบล่าง 76px · ปุ่มเมนูลอยสูงถึง 50px จากขอบบน
    assert int(re.search(r"max-height:calc\(100svh - (\d+)px", sky).group(1)) - 76 >= 60


def test_guide_sentence_is_already_translated():
    # หน้าคู่มือแปลจากคลังคำ — ใช้ประโยคเดียวกับหน้าระบบ จึงไม่มีภาษาไหนตกค้างเป็นไทย
    said = re.search(r'class="guide-about">KING DIADEM <span>([^<]+)</span>', (ROOT / "static" / "guide.html").read_text(encoding="utf-8")).group(1)
    packs = [p for p in (ROOT / "static" / "i18n").glob("*.js") if p.name != "en-GB.js"]     # en-GB ใช้คำจาก en
    assert len(packs) > 50 and not [p.name for p in packs if said not in p.read_text(encoding="utf-8")]
