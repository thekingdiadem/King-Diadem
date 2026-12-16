"""LYLA รู้จักภาษาพม่า ลาว เขมร อินโดนีเซีย (ฮินดี อาหรับ มีอยู่แล้ว) และสั่งให้ตอบภาษาเดียวกันอย่างเป็นธรรมชาติ"""
import pytest

from core.lang_signals import SCRIPT_NAME, prompt_lang
from core.llm_gemini import _lang_directive


@pytest.mark.parametrize("text,lang", [
    ("ကျွန်တော် ဘာလုပ်ရမလဲ", "my"),
    ("ຂ້ອຍບໍ່ສະບາຍໃຈ", "lo"),
    ("ខ្ញុំខ្លាចណាស់", "km"),
    ("saya takut sekali, tolong", "id"),
    ("aku capek banget hari ini", "id"),
    ("Banjir di rumah saya", "id"),
    ("मुझे डर लग रहा है", "hi"),
    ("أنا خائف جدا", "ar"),
])
def test_detects_new_languages(text, lang):
    assert prompt_lang(text) == lang


@pytest.mark.parametrize("text,lang", [
    ("ฉันเหนื่อยมาก", "th"),           # ลาวอยู่ติดช่วงอักษรไทย ต้องไม่ทับกัน
    ("I am so tired today", "en"),
    ("I want to die", "en"),
    ("hola estoy triste", "es"),
    ("hôm nay vui quá", "vi"),
])
def test_existing_languages_unchanged(text, lang):
    assert prompt_lang(text) == lang


@pytest.mark.parametrize("lang", ["my", "lo", "km", "id", "hi", "ar"])
def test_directive_answers_in_same_language(lang):
    d = _lang_directive(f"x\n\n[ภาษาผู้ใช้: {lang}]")
    assert SCRIPT_NAME[lang] in d
    assert "ห้ามตอบภาษาไทย" in d
    assert "ชีวิตประจำวัน" in d          # ให้พูดเป็นธรรมชาติ ไม่ใช่สำนวนแปล
    assert "1669" in d                   # เบอร์ช่วยเหลือในไทยยังอยู่


def test_lao_and_khmer_must_not_mix_thai_script():
    assert "ห้ามใช้อักษรไทย" in _lang_directive("x [ภาษาผู้ใช้: lo]")
    assert "ห้ามใช้อักษรไทย" in _lang_directive("x [ภาษาผู้ใช้: km]")
