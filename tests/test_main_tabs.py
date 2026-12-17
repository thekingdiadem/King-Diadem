"""ขั้นที่ 3 ของการจัดหน้าให้เป็นระบบเดียว — แท็บหลักของหน้าแรก
พี่คิงบอกว่าหน้าดูเหมือนคนละคนทำ: แท็บจักรวาลมีหัวข้อ "จักรวาล" ซ้ำกับแถบบน และปุ่มสองแถวปนกัน
ตอนนี้หัวข้อเหลือที่แถบบนที่เดียว และดวงกลมกับปุ่มไปหน้าเต็มอยู่แถวเดียวกัน (เลื่อนข้างได้บนมือถือ)"""
import re
from pathlib import Path

from tests._front import front_page

ROOT = Path(__file__).resolve().parent.parent
PAGE = front_page()
CSS = (ROOT / "static/app.css").read_text(encoding="utf-8")


def _universe():
    i = PAGE.index('<section class="view" id="view-universe"')
    return PAGE[i:PAGE.index("</section>", i)]


def test_universe_title_is_not_repeated_inside_the_tab():
    u = _universe()
    assert "<b>จักรวาล</b>" not in u                     # ชื่อแท็บอยู่ที่แถบบน (#view-title) แล้ว
    assert '<div class="u-title"><span id="u-count">—</span></div>' in u
    assert ".u-title b{" not in CSS                         # ไม่เหลือกฎของหัวข้อที่เอาออกไปแล้ว


def test_orbs_and_full_page_links_share_one_row():
    u = _universe()
    dock = re.search(r'<nav class="u-dock" id="u-dock"[^>]*>(.*?)</nav>', u, re.S).group(1)
    ports = [m.start() for m in re.finditer(r'class="u-port"', dock)]
    links = [m.start() for m in re.finditer(r'class="u-link glass"', dock)]
    assert len(ports) == 3 and len(links) == 2
    assert max(ports) < min(links)                          # ดวงกลมก่อน แล้วตามด้วยปุ่มไปหน้าเต็ม
    outside = u.replace(dock, "")
    assert 'class="u-link' not in outside                   # ไม่มีปุ่มแถวที่สองนอกแถบอีก
    assert 'href="/circuit"' in dock and 'href="/static/king_diadem_universe.html"' in dock


def test_links_in_the_row_match_the_orb_height():
    assert ".u-dock{flex-basis:100%;display:flex;align-items:center;" in CSS
    assert ".u-dock .u-link{flex:0 0 auto;min-height:52px;padding:0 16px;white-space:nowrap}" in CSS


def test_links_are_not_opened_in_the_star_view_frame():
    # ปุ่มใน #u-dock ที่ไม่ใช่ .u-port ต้องเป็นลิงก์ปกติ ไม่ถูกดึงไปเปิดในกรอบมุมมองดาว
    js = (ROOT / "static/app.js").read_text(encoding="utf-8")
    assert "var a = e.target.closest('.u-port'); if(!a) return;" in js
