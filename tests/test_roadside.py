"""รถเสีย (core/roadside.py): ปุ่มอู่ขึ้นตั้งแต่ข้อความแรก และคำตอบพาคนพ้นแดดก่อน ไม่ใช่ตำราซ่อมรถ

เดิม "รถพังกลางทาง แดดร้อน ทำไงดี" ไม่มีปุ่มอู่ และตอนไม่มี AI ได้ "เขียนสิ่งที่เกิดขึ้นเป็นประโยคเดียว"
ข้อความทั้งหมดในไฟล์นี้แต่งขึ้นเอง ยังไม่ใช่ข้อความจริงจากผู้ใช้
"""
import re

import pytest

from core import hotlines as hl
from core.engine_bridge import nearby
from core.kernel_voice import assess, compose
from core.roadside import coach_hint, kind, reply

ROAD = [
    "รถพังกลางทาง แดดร้อน ทำไงดี", "รถใหญ่เสียข้างทาง เครื่องโอเวอร์ฮีท", "รถเสียข้างทาง", "ยางแตกบนทางด่วน",
    "หม้อน้ำแตก รถไปต่อไม่ได้", "มอไซค์ดับกลางทาง", "รถบรรทุกความร้อนขึ้น จอดอยู่ไหล่ทาง", "ขับอยู่ดีๆ เครื่องดับกลางถนน",
    "รถสตาร์ทไม่ติด อยู่ข้างถนน", "รถพังกลางทาง ไม่มีเงินซ่อม", "รถเพิ่งซื้อมา เสียกลางทาง", "รถเสียข้างทาง กลัวรถชนท้าย",
    "รถเสียที่มุกดาหาร ตากแดดอยู่", "รถเสียกลางทาง โทรประกันรถไม่ติด", "เปลี่ยนแบตเดือนที่แล้ว ตอนนี้รถสตาร์ทไม่ติดอยู่กลางทาง",
    "my car broke down on the highway", "truck overheated on the side of the road, what do I do", "flat tire on the freeway",
    "we broke down on the side of the road", "my motorbike died and I'm stuck in the sun",
    "car broke down on the highway, can you show me a garage", "my car broke down at night and I'm scared",
]
BROKEN = ["รถพัง มีอู่ใกล้ฉันไหม", "รถพัง", "ยางแบน ทำไงดี", "เมื่อวานรถเสีย ยังไม่ได้ซ่อม", "my car won't start"]
NOT = [
    # จบแล้ว มีคนช่วยแล้ว ขายแล้ว
    "รถเสีย ซ่อมเสร็จแล้ว", "เมื่อวานรถเสียกลางทาง เหนื่อยมาก", "ปีที่แล้วรถพังกลางทาง", "รถเสีย รอช่างอยู่ในปั๊ม", "ขายรถที่พังไปแล้ว",
    "my car is fixed now after it broke down", "my car broke down last year", "I sold my car after it broke down",
    # เรื่องเล่า มุก สำนวน ยังไม่เกิด
    "ดูหนังแล้วรถพระเอกพังกลางทาง", "ข่าวรถทัวร์เสียกลางทาง", "เล่นเกมแข่งรถแล้วรถพัง 555", "มุกตลก: รถเสียเพราะอะไร",
    "ชีวิตเหมือนรถเสียกลางทาง", "ถ้ารถเสียกลางทางต้องทำยังไง", "กลัวรถเสียกลางทาง", "the car broke down in the movie",
    "I broke down crying in the car", "negotiations broke down on the road to peace",
    # เรื่องเงิน หรือคำพ้อง
    "ไม่มีเงินซ่อมรถ", "รถพัง ไม่มีเงินซ่อม", "can't afford to fix it, my car broke down", "รถเสียภาษีหรือยัง", "ค่ารถเสียไป 500",
    "รถติดมาก เสียเวลา", "รถเข็นพัง", "รถเมล์เสีย", "รถของเล่นลูกพัง", "สีรถเสียไหม จอดกลางแดด", "ยางลบแตก", "คอมพัง", "my laptop is overheating",
    # มีคำตอบของมันเอง
    "รถเสียหลักชนต้นไม้", "น้ำท่วมรถดับ", "ขับรถไปงานศพพ่อเสีย", "รถไปรับพ่อ พ่อเสียแล้ว", "the car where my dad died", "boat engine died at sea",
]


def _labels(text):
    a = assess(text)
    return [x["label"] for x in nearby(text, a.get("disaster"), a.get("relationship"))]


@pytest.mark.parametrize("text", ROAD)
def test_stuck_on_the_road(text):
    assert kind(text) == "road"
    assert _labels(text) == (["อู่ซ่อมรถ"] if re.search(r"[ก-๙]", text) else ["Mechanic"])


@pytest.mark.parametrize("text", BROKEN)
def test_broken_but_place_unknown_still_gets_the_button(text):
    assert kind(text) == "broken"
    assert _labels(text) == (["อู่ซ่อมรถ"] if re.search(r"[ก-๙]", text) else ["Mechanic"])
    assert "stranded" not in assess(text)["topics"]


@pytest.mark.parametrize("text", NOT)
def test_other_stories_get_no_garage_button(text):
    assert kind(text) is None
    assert not {"อู่ซ่อมรถ", "Mechanic"} & set(_labels(text))


def test_answer_gets_the_person_out_of_the_sun_first():
    out = compose("รถพังกลางทาง แดดร้อน ทำไงดี")
    assert "ที่ร่ม" in out and "ปุ่มอู่ซ่อมรถ" in out and "มีเครื่องมือติดรถไหม" in out
    assert out.index("ที่ร่ม") < out.index("ปุ่มอู่ซ่อมรถ")
    assert "เขียนสิ่งที่เกิดขึ้นเป็นประโยคเดียว" not in out and "หลงในป่า" not in out
    en = compose("truck overheated on the side of the road, what do I do")
    assert "in the shade" in en and "mechanic button" in en and "Write what happened in one sentence" not in en


def test_answer_stays_short_enough_to_read_in_the_sun():
    for text in ROAD:
        lang = "th" if re.search(r"[ก-๙]", text) else "en"
        assert len(re.findall(r"^\d\) ", reply(text, lang), re.M)) <= 3


def test_place_unknown_asks_where_instead_of_a_generic_plan():
    out = compose("รถพัง มีอู่ใกล้ฉันไหม")
    assert "ค้างอยู่กลางทาง?" in out and "ปุ่มอู่ซ่อมรถ" in out and "ออกจากรถ" not in out
    assert "เขียนสิ่งที่เกิดขึ้นเป็นประโยคเดียว" not in out
    assert "stuck on the road?" in compose("my car won't start")


def test_radiator_warning_only_when_the_engine_is_hot():
    assert "ฝาหม้อน้ำ" in reply("รถใหญ่เสียข้างทาง เครื่องโอเวอร์ฮีท")
    assert "ฝาหม้อน้ำ" not in reply("ยางแตกข้างทาง")


def test_expressway_and_night_change_the_first_step():
    ex = reply("ยางแตกบนทางด่วน")
    assert "รอในรถ" in ex and "1543" in ex and "ออกจากรถฝั่ง" not in ex
    assert "1193" not in ex and "เครื่องมือ" not in ex            # ไม่ชวนลงมาซ่อมบนทางด่วน
    assert "แชร์ location" in reply("รถเสียกลางทาง ตอนกลางคืนคนเดียว")


def test_heat_symptoms_come_before_the_car():
    for w in ("รถพัง", "รถเสีย"):
        out = compose(f"{w}กลางทาง ตากแดดอยู่ เวียนหัว หน้ามืด")
        assert "ร่ม" in out and "1669" in out and "ล็อกประตูรอ" not in out


def test_danger_around_the_breakdown_is_urgent_whatever_word_is_used():
    """เดิม "รถเสีย" ได้ 75 แต่ "รถพัง" เรื่องเดียวกันได้ 0"""
    for w in ("รถเสีย", "รถพัง"):
        a = assess(f"{w}กลางทาง ไม่มีสัญญาณ หนาวมาก มีเด็กเล็กอยู่ด้วย")
        assert "stranded" in a["topics"] and a["risk_shown"] >= 75


def test_numbers_in_the_answers_are_registered():
    text = " ".join(reply(t, "th") for t in ROAD)
    nums = set(re.findall(r"(?<!\d)1\d{3}(?!\d)", text))
    assert nums == {"1193", "1543"} and nums <= hl.all_numbers()


def test_ai_is_told_not_to_write_a_repair_manual(client):
    from tests.conftest import FAKE_LLM
    d = client.post("/run", json={"input": "รถพังกลางทาง แดดร้อน ทำไงดี"}).json()
    assert [x["label"] for x in d["help_links"]] == ["อู่ซ่อมรถ"]
    sent = " ".join(FAKE_LLM["systems"][-1:] + FAKE_LLM["prompts"][-1:])
    assert "ไม่สอนวิธีซ่อม" in sent
    assert "นอนยกขา" in coach_hint("road", "รถพังกลางแดด หน้ามืด", hot_sick=True)
    assert "ไม่แต่งชื่อหรือเบอร์อู่" in coach_hint("broken")
