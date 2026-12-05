"""คำพิมพ์ผิดตอนตกใจ: กดปุ่มข้างกันบนแป้นเกษมณี หรือสลับตัวอักษรติดกัน (core/thai_typo.py)"""
import pytest

from core.kernel_voice import assess
from core.thai_typo import TYPO_TABLE, fix


@pytest.mark.parametrize("typo,right", [
    ("ช่วยด้วบ", "ช่วยด้วย"),        # ย → บ ปุ่มข้างกัน
    ("หายใจไม่ออด", "หายใจไม่ออก"),  # ก → ด
    ("ไฟไหท้", "ไฟไหม้"),            # ม → ท แถวเดียวกัน
    ("จม้นำ", "จมน้ำ"),              # สลับตัวอักษรติดกัน
    ("อยากตาบ", "อยากตาย"),
])
def test_fixes_adjacent_key_typos(typo, right):
    assert fix(typo) == right


@pytest.mark.parametrize("text", [
    "ไปกินข้าวมา อร่อบมาก", "เลือกออกไปเที่ยวทะเลดีกว่า", "ไม่หยุกหยิกแล้ว", "hello world", "",
])
def test_leaves_normal_text_alone(text):
    assert fix(text) == text


def test_never_maps_to_two_phrases_or_real_words():
    assert "เลือกออก" not in TYPO_TABLE
    assert all(v for v in TYPO_TABLE.values())


@pytest.mark.parametrize("text", ["ลูกหายใจไม่ออด หน้าเขียว", "พ่อเจ็บหน้าอด เหงื่อแตก", "แม่ปลุกไม่ตื่ร ตัวเย็น"])
def test_typo_emergency_is_detected(text):
    assert assess(text)["topics"]


def test_typo_wish_to_die_is_crisis():
    assert assess("อยากตาบ ไม่ไหวแล้วจริงๆ")["crisis"]
