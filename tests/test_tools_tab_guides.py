"""การ์ด "เครื่องมือและคู่มือ" ในแท็บเครื่องมือ — บ้านหลังเดียว ขั้นที่ 2 (พี่คิงสั่ง 15 ธ.ค. 2569)

เดิมหน้าภัยใกล้ตัว ราคาอาหาร คู่มือเอาชีวิตรอด ดูแลไต คู่มือคนท้อง และเรียนรู้ระบบ เป็นบ้านแยก
เข้าได้แค่จากลิงก์เล็กท้ายเมนูข้าง หรือไม่มีทางเข้าจากแอปเลย การ์ดนี้รวมไว้ในแท็บเครื่องมือ แตะเดียวถึง
เทสต์นี้กันไม่ให้การ์ดกับเมนูกลาง (static/kd_nav.js) เพี้ยนจากกัน และกันลิงก์พาไปหน้า 404"""
import re
from pathlib import Path

from tests._front import front_page
from tests.test_shared_nav import NAV, NO_SCRIPT, PAGES

ROOT = Path(__file__).resolve().parent.parent
HTML = (ROOT / "static" / "index.html").read_text(encoding="utf-8")


def _card():
    m = re.search(r'<div class="card glass" id="card-guides">(.*?)</nav>', HTML, re.S)
    assert m, "แท็บเครื่องมือต้องมีการ์ด id=card-guides"
    return m.group(1)


def _tiles():
    return re.findall(r'<a class="tool-tile" href="(/[^"]*)">', _card())


def _menu_tools():
    block = re.search(r"\['เครื่องมือ', 'Tools', \[(.*?)\]\]", NAV, re.S).group(1)
    return [h for h in re.findall(r"\['(/[^']*)',", block) if not h.startswith("/?")]


def test_card_sits_inside_the_tools_tab():
    tools = HTML[HTML.index('id="view-tools"'):HTML.index('id="view-system"')]
    assert 'id="card-guides"' in tools


def test_card_lists_every_tool_page_in_the_shared_menu():
    assert _tiles() == _menu_tools(), "การ์ดกับกลุ่มเครื่องมือในเมนูกลางต้องมีหน้าเดียวกัน เรียงเหมือนกัน"


def test_every_tile_opens_a_real_page():
    for h in _tiles():
        assert h in PAGES or h in NO_SCRIPT, f"{h} ไม่มีหน้าจริง"


def test_each_tile_has_a_name_and_a_line_about_it():
    for a in re.findall(r'<a class="tool-tile"[^>]*>(.*?)</a>', _card(), re.S):
        assert re.search(r"<b>[^<]*[ก-๙][^<]*</b>", a) and re.search(r"<span>[^<]*[ก-๙][^<]*</span>", a), a


def test_tiles_are_styled_and_easy_to_tap():
    page = front_page()
    assert ".tool-grid{display:grid" in page
    assert re.search(r"\.tool-grid \.tool-tile\{[^}]*min-height:44px", page)       # จุดแตะไม่เล็กกว่า 44px
    assert "onclick" not in _card()                                                 # CSP: ไม่มี on* ในแท็ก
