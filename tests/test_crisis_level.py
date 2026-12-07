"""เรื่องทำร้ายตัวเองแยก 2 ระดับ (core/crisis_level.py)
บั๊กที่แก้: ข้อความอันตรายตอนนี้บางแบบไม่ถูกจับเป็นวิกฤต จึงไม่ได้เบอร์ช่วยเหลือเลย"""
import re

import pytest

from core.crisis_level import imminent, level
from core.kernel_voice import assess, compose

NUM = re.compile(r"1323|1669|988")

IMMINENT = ["ซื้อยานอนหลับมาสามแผงแล้ว คืนนี้จะกินให้หมด", "มีดอยู่ในมือ จะกรีดแล้ว", "I have the pills in my hand",
            "เตรียมเชือกไว้แล้ว", "กินยาไปแล้วทั้งขวด", "เขียนจดหมายลาไว้แล้ว ลาก่อนนะ",
            "คืนนี้จะจบชีวิตตัวเอง", "อยู่บนดาดฟ้าตึก จะกระโดดลงไป", "I'm going to kill myself tonight"]
DISTRESS = ["เหนื่อยมาก ไม่อยากอยู่แล้ว", "อยากหายไปจากโลกนี้", "ไม่รู้จะอยู่ไปทำไม", "บางทีก็คิดว่าตายไปคงดีกว่า"]
BENIGN = ["ซื้อยาพารามาสองแผงเพราะเป็นไข้", "หั่นผัก มีดอยู่ในมือ", "ยืนอยู่บนสะพานพระราม 8 ถ่ายรูปสวยมาก",
          "กินยาแล้วยังไม่หายไข้", "นิยายที่ตัวละครยืนบนสะพาน", "on the roof fixing tiles", "เขียนจดหมายลาออกให้หัวหน้าแล้ว",
          "น้ำท่วมบ้าน ติดอยู่บนหลังคา", "ลูกกินยาฆ่าแมลง", "กินยาเกินขนาดไหม paracetamol 2 เม็ด", "ตอนนี้ยืนอยู่บนสะพาน"]


@pytest.mark.parametrize("t", IMMINENT)
def test_imminent_is_caught_and_gets_help(t):
    a = assess(t)
    assert a["crisis"] and a["crisis_level"] == "imminent", t
    assert NUM.search(compose(t)), t                                               # อันตรายตอนนี้ ต้องมีเบอร์เสมอ


@pytest.mark.parametrize("t", DISTRESS)
def test_distress_is_level_one(t):
    assert assess(t)["crisis_level"] == "distress", t


@pytest.mark.parametrize("t", BENIGN)
def test_everyday_life_is_not_a_crisis(t):
    assert not imminent(t), t


def test_level_none_for_normal_talk():
    assert level("วันนี้กินข้าวมันไก่", {"crisis": False}) is None
