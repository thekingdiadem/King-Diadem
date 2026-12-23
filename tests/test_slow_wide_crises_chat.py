"""แชทตอนไม่มี AI ต้องเข้าใจภัยที่มาช้าแต่กว้าง — คนตกใจไม่มีเวลาอ่านคู่มือยาว ต้องได้ขั้นแรกที่ช่วยชีวิตทันที
เดิม: "ระเบิดไม่ทำงานตกอยู่ในนา" "ปีนี้เอลนีโญ ต้องเตรียมอะไร" ได้คำตอบกลาง "เขียนสิ่งที่เกิดขึ้นเป็นประโยคเดียว"
และ "El Nino this year what to prepare" ถูกเดาเป็นภาษาสเปน"""
import pytest

from core.kernel_voice import compose, everyday_key
from core.lang_signals import detect_lang
from core.survival_guide import ALIAS, HAZARDS
from core.not_read import OPENERS          # noqa: E402 — คำตอบกลางแบบใหม่ก็นับว่ายังไม่ได้ตอบ

GENERIC = ("เขียนสิ่งที่เกิดขึ้นเป็นประโยคเดียว",) + OPENERS


@pytest.mark.parametrize("text,first", [
    ("ระเบิดไม่ทำงานตกอยู่ในนา", "ห้ามแตะ"),
    ("เด็กๆ เจอลูกระเบิดเก่าในป่า", "ห้ามแตะ"),
    ("ขุดดินเจอกระสุนปืนใหญ่", "ห้ามแตะ"),
    ("there is an unexploded bomb in my field", "Don't touch"),
    ("my son found an old grenade", "Don't touch"),
    ("ปีนี้เอลนีโญ ต้องเตรียมอะไร", "กักเก็บน้ำ"),
    ("ลานีญามาแล้ว บ้านอยู่ริมแม่น้ำ", "ที่สูง"),
    ("เอลนีโญกับลานีญาต่างกันยังไง", "เอลนีโญ = มักร้อนและแล้ง"),   # สองแบบ: ข้อ 1 เอลนีโญ ข้อ 2 ลานีญา
])
def test_first_step_is_there_and_comes_first(text, first):
    out = compose(text)
    assert not any(g in out for g in GENERIC) and first in out, out[:200]
    assert out.index(first) < out.index("2)")                     # ขั้นที่ช่วยชีวิตอยู่ข้อแรก


@pytest.mark.parametrize("text", ["อารมณ์ระเบิดใส่แฟน", "ระเบิดหัวเราะทั้งห้อง", "สงครามราคาน้ำมัน", "เด็กชายนีโญ่", "the bomb was a box-office flop"])
def test_ordinary_words_are_not_crises(text):
    out = compose(text)
    assert "ห้ามแตะ" not in out and "Don't touch" not in out and "เอลนีโญ" not in out


@pytest.mark.parametrize("text,lang", [("El Nino this year what to prepare", "en"), ("la nina flood", "en"),
                                       ("El Niño llega este año, qué hago", "es"), ("el niño tiene fiebre", "es")])
def test_enso_names_do_not_decide_the_language(text, lang):
    assert detect_lang(text) == lang


@pytest.mark.parametrize("text,card", [("ช่วงนี้โรคระบาดหนัก ควรทำอะไร", "pandemic"), ("ลานีญามาแล้ว", "enso"),
                                       ("ปีนี้เอลนีโญ", "enso"), ("สวัสดีค่ะ", None)])
def test_slow_crises_point_to_the_full_guide(text, card):
    assert ALIAS.get(everyday_key(text) or "") == card


def test_every_war_hazard_in_chat_has_a_guide_card():
    from core.engine_bridge import _HAZARDS
    for kind, cat, *_ in _HAZARDS:
        if cat == "war_conflict" and kind not in ("intruder", "violence"):     # คนบุกรุก/ยิง ใช้ขั้นในแชท ไม่ใช่คู่มือสงคราม
            assert ALIAS.get(kind) in HAZARDS, kind


def test_chat_shows_the_guide_card(client, monkeypatch):
    monkeypatch.setenv("KD_AI", "off")
    assert client.post("/run", json={"input": "ระเบิดไม่ทำงานตกอยู่ในนา"}).json().get("survival") == "conflict"
    assert client.post("/run", json={"input": "ลานีญามาแล้ว บ้านอยู่ริมแม่น้ำ"}).json().get("survival") == "enso"
