"""ส่วนล่างของแชทโล่งขึ้น (บ้านหลังเดียว ขั้นที่ 6)

แถวเลือก vibe ใต้ตัวอย่างคำถามซ้ำกับปุ่มโหมดสีมุมขวาบน จึงเหลือไว้ที่เดียว
ใต้ตัวอย่างคำถามเหลือปุ่มสุ่มเรื่องอื่นปุ่มเดียว ปุ่มอื่นในช่องพิมพ์ยังอยู่ครบ
"""
import re
from tests._front import front_page

PAGE = front_page()


def _starters():
    return PAGE[PAGE.index('<div class="starters" id="starters">'):PAGE.index('<div class="comp-row1" id="comp-opts">')]


def test_no_vibe_row_under_the_starters():
    assert 'id="vibe"' not in PAGE
    assert "data-vibe=" not in PAGE
    assert "#vibe" not in PAGE                                       # JS และ CSS ที่ค้างไว้ก็ออกด้วย


def test_starters_keep_four_questions_and_the_shuffle_button():
    st = _starters()
    assert len(re.findall(r'class="st-chip"', st)) == 4
    foot = st[st.index('<div class="st-foot">'):]
    assert re.findall(r'<button\b', foot) == ['<button']            # ใต้ตัวอย่างคำถามเหลือปุ่มเดียว
    assert 'id="st-more"' in foot


def test_color_menu_still_has_every_vibe():
    menu = PAGE[PAGE.index('id="theme-menu"'):]
    menu = menu[:menu.index('id="upgrade-pill"')]
    for t in ("night", "y90", "y2k", "now"):
        assert f'data-theme-pick="{t}"' in menu, t
    themes = menu[:menu.index('id="halloween-btn"')]               # ชุดสีอยู่ติดกันบนสุด ไม่ต้องเลื่อนผ่านเฟรมเรต
    for t in ("night", "day", "latte", "pastel", "y90", "now", "y2k"):
        assert f'data-theme-pick="{t}"' in themes, t


def test_composer_keeps_its_modes_and_buttons():
    for needle in ('data-m="talk"', 'data-m="dz"', 'data-m="img"', 'id="opts-btn"', 'id="mic"', 'id="send"', 'id="ai-note"'):
        assert needle in PAGE, needle
