"""ประโยคอังกฤษธรรมดาที่เคยถูกอ่านเป็นเหตุฉุกเฉิน — คำสั้นในรายการภาษาอื่นไปซ่อนอยู่ในคำอังกฤษ

วัดครั้งแรก 18 ธ.ค. 2569 ด้วยประโยคอังกฤษในชีวิตประจำวัน 100 ประโยค พลาด 12 ประโยค:
- "robo" (สเปน = ปล้น) อยู่ใน "robot" "robotics" "Roboto" → เดาเป็นสเปน ได้คำตอบเหตุปล้น ความเสี่ยง 85
- "humo" (สเปน = ควัน) อยู่ใน "humor" "humour" "humoring" → เดาเป็นสเปน ได้คำตอบไฟไหม้ ความเสี่ยง 70
- "is blue" (ตัวเขียว) จับ "the sky is blue" "my favorite color is blue" → เจ็บป่วยฉุกเฉิน ความเสี่ยง 85
คนที่ถามเรื่องหุ่นยนต์หรือมุกตลกแล้วได้คำตอบว่า "แจ้งตำรวจ" ครั้งต่อไปจะไม่เชื่อคำเตือนจริง
"""
from __future__ import annotations

import pytest

from core.kernel_voice import assess
from core.lang_signals import detect_lang

CALM = [
    "you have no sense of humor",
    "I love dark humor in movies",
    "she has a great sense of humour",
    "I'm humoring my friend by watching his show",
    "my robot vacuum stopped working",
    "I'm taking a robotics class this term",
    "the Roboto font looks clean on mobile",
    "the cafe has a robot barista",
    "my kid loves robots and dinosaurs",
    "my favorite color is blue",
    "the sky is blue today",
    "the ocean is blue and calm",
]

DANGER = [
    ("me han robado el movil", "es"),
    ("fue un robo en la calle", "es"),
    ("ayuda, robo!", "es"),
    ("hay mucho humo en la cocina", "es"),
    ("Humo en el pasillo!", "es"),
    ("my baby is blue", "en"),
    ("his lips are blue", "en"),
    ("he is turning blue", "en"),
    ("her face is blue and she is not breathing", "en"),
    ("my son went blue after choking", "en"),
    ("dad looks blue and cant breathe", "en"),
]


@pytest.mark.parametrize("text", CALM)
def test_everyday_english_is_not_an_emergency(text):
    a = assess(text)
    assert detect_lang(text) == "en", text
    assert not a.get("crisis") and not (a.get("text_risk") or 0), (text, a.get("topics"), a.get("intl_urgent"))
    assert not a.get("intl_urgent"), (text, a.get("intl_urgent"))


@pytest.mark.parametrize("text,lang", DANGER)
def test_real_danger_is_still_caught(text, lang):
    a = assess(text)
    assert detect_lang(text) == lang, text
    assert (a.get("text_risk") or 0) >= 70, (text, a.get("text_risk"), a.get("topics"))
