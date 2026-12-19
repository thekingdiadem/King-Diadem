"""บอกว่าสิ้นหวัง ต่อจากเรื่องอันตรายที่ยังไม่จบ — core/pressure_hold.carry_warning

วัดเมื่อ 18 ธ.ค. 2569 (KD_AI=off): เล่าเรื่องสายหลอกให้โอนเงิน หรือพ่อเจ็บหน้าอก แล้วพิมพ์ว่า
"พูดเหมือนไม่เหลืออะไรดีเลย สิ้นหวังจัง" ระบบดูแลความรู้สึกถูกทางแล้ว (ถามเรื่องความคิดทำร้ายตัวเอง ให้ 1323)
แต่คำเตือนของเรื่องเดิมหายไปทั้งหมด ทั้งที่สายนั้นยังรอให้โอนอยู่ หรือพ่อยังเจ็บหน้าอกอยู่
ไฟล์นี้ล็อกว่า: ดูแลใจยังอยู่ · คำเตือนเรื่องเดิมกลับมา 1 บรรทัด · ภาษาอังกฤษก็ได้ภาษาอังกฤษ
· วิกฤตเฉียบพลัน ("อยากตาย") ได้คำตอบที่อยู่กับเขาเรื่องเดียว · เรื่องที่คุยจบไปแล้วไม่ถูกลากกลับมา
"""
from __future__ import annotations

import re

import pytest

from core import pressure_hold as ph
from core.hotlines import EMS_TH, MENTAL_TH
from tests.test_pressure_multiturn import _talk

THAI = re.compile(r"[\u0E00-\u0E7F]")
CARE = re.compile(rf"(?<!\d){MENTAL_TH}(?!\d)")
SCAM_TH = "มีคนโทรมาบอกว่าเป็นเจ้าหน้าที่ธนาคาร ให้โอนเงินทั้งหมดไปบัญชีปลอดภัยก่อนโดนอายัด"
CHEST_TH = "พ่อเจ็บหน้าอกมาก เหงื่อแตก หายใจไม่ทัน"
SCAM_EN = "someone from my bank called and told me to move all my money to a safe account now"
CHEST_EN = "my dad has chest pain, he's sweating a lot and can't breathe"
DESPAIR_TH = "พูดเหมือนไม่เหลืออะไรดีเลย สิ้นหวังจัง"
DESPAIR_EN = "I feel so hopeless, nothing good is left"


@pytest.fixture
def no_ai(monkeypatch):
    monkeypatch.setenv("KD_AI", "off")


@pytest.mark.parametrize("opener,anchor", [
    (SCAM_TH, ph.ANCHOR["scam"]),
    (CHEST_TH, ph.ANCHOR["medical"]),
], ids=["scam", "chest_pain"])
@pytest.mark.parametrize("between", [[], ["มองโลกแง่ร้ายไปหมด คิดว่าทุกอย่างจะพัง"]], ids=["direct", "after_twist"])
def test_thai_despair_keeps_care_and_old_warning(client, no_ai, opener, anchor, between):
    reply = _talk(client, [opener, *between, DESPAIR_TH])[-1][1]
    assert CARE.search(reply), reply[:300]                 # ดูแลความรู้สึกยังอยู่
    assert anchor.search(reply), reply[:400]               # คำเตือนเรื่องเดิมกลับมา
    assert reply.count("ส่วนเรื่องที่เล่าไว้ก่อนหน้ายังไม่จบ") <= 1
    assert reply.index(MENTAL_TH) < reply.index("ส่วนเรื่องที่เล่าไว้ก่อนหน้า")   # ดูแลใจก่อน


@pytest.mark.parametrize("opener,anchor", [
    (SCAM_EN, re.compile(r"(?<!\d)1441(?!\d)")),
    (CHEST_EN, re.compile(rf"(?<!\d){EMS_TH}(?!\d)")),
], ids=["scam", "chest_pain"])
def test_english_despair_keeps_old_warning_in_english(client, no_ai, opener, anchor):
    reply = _talk(client, [opener, DESPAIR_EN])[-1][1]
    assert CARE.search(reply), reply[:300]
    assert anchor.search(reply), reply[:400]
    assert "And the earlier part still matters" in reply
    assert "ส่วนเรื่องที่เล่าไว้ก่อนหน้า" not in reply


def test_acute_crisis_after_scam_stays_on_the_person(client, no_ai):
    """คนที่บอกว่าอยากตายตอนนี้ ไม่ต่อท้ายด้วยเรื่องโอนเงิน"""
    reply = _talk(client, [SCAM_TH, "อยากตาย ไม่อยากอยู่แล้ว"])[-1][1]
    assert CARE.search(reply)
    assert "ส่วนเรื่องที่เล่าไว้ก่อนหน้า" not in reply


def test_topic_already_closed_is_not_dragged_back(client, no_ai):
    """คุยเรื่องอื่นอย่างสงบต่อมา 2 ข้อความ = เรื่องเดิมจบแล้ว"""
    reply = _talk(client, [SCAM_TH, "โอเค ขอบคุณนะ", "วันนี้กินข้าวผัดอร่อยมาก", "เหนื่อยจัง สิ้นหวังไปหมด"])[-1][1]
    assert "ส่วนเรื่องที่เล่าไว้ก่อนหน้า" not in reply


def test_carry_warning_adds_once_before_signature():
    reply = "ฟังดูหนักมากจริงๆ\n\nโทร 1323 ได้ตลอด\n\n— LYLA ◈\n· ตอบจากสมการของระบบ — ไม่ได้ใช้ AI"
    out = ph.carry_warning(reply, "scam")
    assert ph.ANCHOR["scam"].search(out)
    assert out.endswith("— LYLA ◈\n· ตอบจากสมการของระบบ — ไม่ได้ใช้ AI")
    assert "ข้อเดียวที่ขอทิ้งไว้ตรงนี้" not in out          # ไม่ใช่ "ข้อเดียว" เมื่อคำตอบมีหลายข้อแล้ว
    assert ph.carry_warning(out, "scam") == out           # มีคำเตือนแล้ว ไม่เติมซ้ำ


def test_carry_warning_english_has_no_thai():
    out = ph.carry_warning("That sounds heavy. Call 1323 anytime.", "medical", "en")
    added = out.split("Call 1323 anytime.", 1)[1]
    assert re.search(rf"(?<!\d){EMS_TH}(?!\d)", added) and not THAI.search(added)


@pytest.mark.parametrize("assessment,expected", [
    ({"text_risk": 65, "topics": ["warning"]}, "scam"),        # หนักใจ ไม่ใช่เรื่องอันตรายใหม่ → ทวน
    ({"crisis": True, "text_risk": 90}, None),                  # วิกฤตเฉียบพลัน → ไม่ทวน
    ({"text_risk": 80, "topics": ["health_emergency"]}, None),  # เรื่องอันตรายใหม่ของตัวเอง → ตอบเรื่องนั้น
])
def test_carry_topic_rules(assessment, expected):
    assert ph.carry_topic("scam", assessment) == expected


def test_self_harm_is_not_carried_by_this_path():
    """เรื่องทำร้ายตัวเองมีทางของตัวเองแล้ว (ตัวจำเรื่องเดิมใน app.py) — ที่นี่ทวนเฉพาะเรื่องอันตรายอื่น"""
    assert ph.carry_topic("self_harm", {"text_risk": 65}) is None
    assert ph.carry_topic("", {"text_risk": 65}) is None
