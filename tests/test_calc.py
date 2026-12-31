"""LYLA คำนวณจริง: ได้ตัวเลขถูก พร้อมวิธีคิด และไม่แย่งข้อความที่ไม่ใช่โจทย์คำนวณ"""
import pytest

import core.kernel_voice as kv
from core import calc


@pytest.mark.parametrize("q, want", [
    ("12*7+5 เท่าไร", "= 89"),
    ("(3+4) x 5 เท่าไหร่", "= 35"),
    ("2^10 เท่าไร", "= 1,024"),
    ("-3 + 10 * 2 เท่าไร", "-3 + 10 × 2 = 17"),
    ("100 หาร 4 เท่าไร", "= 25"),
    ("100 หาร 0 เท่าไร", "หารด้วยศูนย์ไม่ได้"),
    ("150 ปอนด์เป็นกี่กิโล", "68.0389"),
    ("1 ton to kg", "1 ton = 907.1847 kg"),
    ("1 tonne to kg", "1 tonne = 1,000 kg"),
    ("5 ไร่ เป็นกี่ตารางวา", "2,000 ตารางวา"),
    ("38.5 องศาเซลเซียส เป็นฟาเรนไฮต์", "101.3 °F"),
    ("น้ำ 2 ลิตร เป็นกี่มล", "2,000"),
    ("20% ของ 1500 เท่าไร", "= 300"),
    ("ราคา 1200 บาท ลด 15% เหลือเท่าไร", "= 1,020"),
    ("ดอกเบี้ย 5% ต่อปี เงินต้น 10000 3 ปี ได้เท่าไร", "1,576.25"),
    ("สูง 170 หนัก 80 BMI เท่าไร", "27.7"),
])
def test_calculates(q, want):
    assert want in kv.compose(q)


@pytest.mark.parametrize("q", ["ลูกไข้ 39 มา 3 วัน", "วันที่ 12/05/2026 ไปหาหมอ", "ผลเลือด BUN 35", "เหนื่อยมาก 2 วันแล้ว"])
def test_not_a_math_question(q):
    assert calc.solve(q) is None


def test_crisis_comes_before_math():
    r = kv.compose("ฉันอยากตาย 1+1")
    assert "1323" in r or "คุยกับคนจริง" in r


def test_huge_power_is_refused_not_hung():
    assert calc.solve("9^999999 เท่าไร") is None


def test_english_interest_period_is_case_insensitive():
    lower = calc.interest("interest principal 10000 5% 1 month")
    upper = calc.interest("interest principal 10000 5% 1 Month")
    assert upper == lower
