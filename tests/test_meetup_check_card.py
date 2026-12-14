"""การ์ด "เช็กก่อนนัดเจอ" บนหน้าเครื่องมือ (เรียก /api/meetup-check · เทสต์ API อยู่ tests/test_meetup_check_api.py)
คนวางแชทกับคนที่จะนัดเจอหรือคนที่ขอเงิน → เห็นบรรทัดที่มีสัญญาณ + ทางที่ยังเลือกได้ · ไม่ใช้ AI · ไม่เก็บข้อความ"""
import re

from tests._front import front_page

PAGE = front_page()


def _card():
    i = PAGE.index('id="card-meet"')
    return PAGE[i:PAGE.index('id="card-img"', i)]


def test_card_sits_in_tools_view_and_says_what_happens_to_the_text():
    tools = PAGE[PAGE.index('id="view-tools"'):]
    assert 'id="card-meet"' in tools
    card = _card()
    for need in ('id="meet-input"', 'maxlength="8000"', 'id="meet-run"', 'id="meet-out"', 'aria-live="polite"'):
        assert need in card, need
    assert "ไม่ส่งให้ AI และไม่เก็บข้อความ" in card and "191" in card


def test_card_is_csp_safe_and_uses_kit_colours_only():
    assert not re.search(r"<[^>]+\son[a-z]+=", _card())                     # ไม่มี onclick ในแท็ก
    assert 'style="' not in _card()
    css = PAGE[PAGE.index("/* เช็กก่อนนัดเจอ (#card-meet)"):]
    css = css[:css.index("</style>")]
    assert not re.findall(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", css)


def test_result_box_is_not_rewritten_by_the_page_dictionary():
    """ข้อความในผลมาจากแชทของคนนั้นเอง พจนานุกรมหน้าเว็บห้ามไปแปลงคำในนั้น"""
    out = re.search(r'<div[^>]*id="meet-out"[^>]*>', PAGE).group(0)
    assert "data-i18n-skip" in out


def test_script_calls_the_api_and_escapes_what_it_shows():
    js = PAGE[PAGE.index("function meetRender"):PAGE.index("/* ── ภาพจำลองอนาคต 12 เดือน")]
    assert "$('#meet-run').addEventListener('click'" in js and "'/api/meetup-check'" in js
    for field in ("g.quote", "g.label", "g.why", "d.headline", "d.note"):
        assert "esc(" + field in js, field                                      # แชทของคนอื่น ห้ามแทรกเป็น HTML ดิบ
    assert js.index("d.urgent") < js.index("d.options") < js.index("d.signals")  # เบอร์ก่อน ทางเลือกก่อนสัญญาณ

