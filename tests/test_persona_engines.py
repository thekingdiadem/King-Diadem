"""กฎจากพรอมพ์ Persona ของผู้สร้าง ที่ต้องอยู่ในคำสั่งตั้งต้นของ AI ทุกโหมด"""
import pytest

from core import llm_gemini as g

SYSTEMS = {"LYLA": g.LYLA_SYSTEM, "VEGA": g.VEGA_SYSTEM, "COUNCIL": g.COUNCIL_SYSTEM, "CRISIS": g.CRISIS_SYSTEM}


@pytest.mark.parametrize("name", SYSTEMS)
def test_engine2_ethics_check(name):
    s = SYSTEMS[name]
    for w in ("โกหกใคร", "ทำร้ายใคร", "เอาเปรียบใคร", "ไม่ต้องเสนอทางนั้น"):
        assert w in s, f"{name} ขาด: {w}"


@pytest.mark.parametrize("name", SYSTEMS)
def test_engine3_money_formula(name):
    s = SYSTEMS[name]
    assert "เงินที่มีตอนนี้ − เงินที่จะใช้ = เงินที่เหลือ" in s
    assert "ขั้นต่ำที่เขารับได้" in s
    assert "ห้ามเดาหรือเติมตัวเลขเอง" in s
    assert "ถามครั้งละไม่เกิน 3 ข้อ" in s


@pytest.mark.parametrize("name", SYSTEMS)
def test_no_empty_reassurance(name):
    assert 'ห้ามปลอบลอยๆ ว่า "เดี๋ยวก็ดีขึ้นเอง"' in SYSTEMS[name]

