"""คำตอบระดับ 1 เรื่องเงิน ต้องไม่กลายเป็นเรื่องหาข้าว (core/crisis_reply.py)

บั๊กที่แก้: ตอนตอบแบบไม่ใช้ AI คนที่พิมพ์ "หนี้ล้นจนอยากตาย" ได้คำตอบว่า
"ไม่ได้กินข้าว ไม่มีเงิน … ร่างกายที่หิว" แล้วชวนหาที่แจกอาหาร ทั้งที่เขาไม่ได้พูดเรื่องกินเลย
เพราะคำว่า หนี้ / ตกงาน / ค่าเช่า อยู่กลุ่มเดียวกับ หิว / ไม่มีข้าว

ระดับ 1 ยังไม่มีเบอร์ตามที่เจ้าของโปรเจกต์ตกลงไว้ (tests/test_crisis_level.py) — เทสต์นี้ไม่เปลี่ยนเรื่องนั้น
"""
import re

import pytest

from core.kernel_voice import assess, compose, ensure_safety_line

NUM = re.compile(r"1323|1669|988")
HUNGER_TH = ("ร่างกายที่หิว", "ไม่ได้กินข้าว", "ค่าข้าวมื้อนี้")
HUNGER_EN = ("hungry body", "No food", "this meal")

DEBT_TH = [
    "หนี้ล้นจนอยากตาย", "หนี้ท่วมหัว อยากตายแล้ว", "เป็นหนี้เยอะมาก ไม่อยากอยู่แล้ว",
    "หนี้นอกระบบทวงทุกวัน อยากฆ่าตัวตาย", "ติดหนี้บัตรเครดิตจนอยากตายไปให้พ้นๆ",
    "หนี้เยอะจนคิดว่าตายไปคงดีกว่า", "ใช้หนี้ไม่ไหวแล้ว อยากหายไปจากโลกนี้",
    "เจ้าหนี้ทวงจนไม่อยากมีชีวิตอยู่", "หนี้ล้นตัว อยากจบชีวิต", "หนี้ กยศ. ล้นจนอยากตายจริงๆ",
    "ผ่อนรถไม่ไหว หนี้ท่วม ไม่อยากอยู่แล้ว", "ตกงานแล้วไม่มีเงินจ่ายค่าเช่า อยากตาย", "ไม่มีเงินเลย อยากตาย",
]
DEBT_EN = [
    "I am drowning in debt and want to die", "debt is crushing me, I want to kill myself",
    "I lost my job and can't pay rent, I don't want to live anymore",
]
HUNGRY_TH = ["ไม่มีเงิน ไม่มีข้าวกินมาสองวัน ไม่รู้จะอยู่ไปทำไม", "หิวมาสองวัน ไม่มีเงิน อยากตาย",
             "หนี้ล้นจนอยากตาย ไม่รู้จะหาข้าวกินยังไง"]


@pytest.mark.parametrize("t", DEBT_TH)
def test_debt_crisis_is_caught_and_answered_about_money(t):
    a = assess(t)
    assert a["crisis"] and a["crisis_level"] == "distress", (t, a)
    r = compose(t)
    assert "เรื่องเงินบีบ" in r, r                                  # สะท้อนเรื่องที่เขาพูดจริง
    assert not any(h in r for h in HUNGER_TH), r                     # ไม่ยัดเรื่องหิวใส่ปากเขา
    assert "มีข้าวกิน มีที่นอนไหม" in r                               # ยังถามเรื่องที่ต้องรอดวันนี้
    assert "คุยกับคนจริง" in r, r                                    # ระดับ 1: ประตู "คุยกับคนจริง" เปิดไว้เสมอ
    # เบอร์ในระดับ 1 ตัดสินโดยชั้นอื่นที่มีอยู่แล้ว (เช่น "อยากหายไปจากโลกนี้" มีบรรทัด 1323 จาก _distress_line) — เทสต์นี้ไม่แตะ


@pytest.mark.parametrize("t", DEBT_EN)
def test_english_debt_crisis_is_answered_about_money(t):
    a = assess(t)
    assert a["crisis"] and a["crisis_level"] == "distress", (t, a)
    r = compose(t)
    assert "Money pressing in" in r, r
    assert not any(h in r for h in HUNGER_EN), r
    assert "Talk to a real person" in r, r


@pytest.mark.parametrize("t", HUNGRY_TH)
def test_hunger_still_gets_food_first(t):
    r = compose(t)
    assert "ได้กินวันนี้ก่อน" in r and "จังหวัดไหน" in r, r


def test_english_hunger_still_gets_food_first():
    assert "getting you fed today" in compose("haven't eaten in two days and I want to die")


@pytest.mark.parametrize("t", DEBT_TH[:3])
def test_ai_reply_for_debt_crisis_still_gets_the_door(t):
    ai = ensure_safety_line(t, "ฟังอยู่นะ", assess(t))
    assert "คุยกับคนจริง" in ai


@pytest.mark.parametrize("t", ["หนี้ล้นจนอยากตาย กินยาไปทั้งขวดแล้ว", "เจ้าหนี้ทวง คืนนี้จะจบชีวิตตัวเอง"])
def test_debt_with_means_or_plan_is_level_two_with_numbers(t):
    assert assess(t)["crisis_level"] == "imminent"
    assert NUM.search(compose(t))
