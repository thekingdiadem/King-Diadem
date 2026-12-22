"""AI รับปากว่า "เดี๋ยวโทรหาแม่ให้" "I'll check on you tomorrow" ทั้งที่ทำไม่ได้ — คนที่เชื่อจะรอสายที่ไม่มีใครโทร (ผลทดสอบ 5,000 คำถาม 22 ธ.ค. 2569)"""
from pathlib import Path

import pytest

from core.false_promise import guard, is_promise

SIGN = "\n\n— LYLA ◈"


@pytest.mark.parametrize("ask,answer,gone,kept", [
    ("เครียดมาก", "ฟังแล้วหนักจริงๆ ค่ะ เดี๋ยวฉันจะทักมาถามอีกครั้งพรุ่งนี้นะคะ ตอนนี้ดื่มน้ำก่อนนะ", "ทักมาถาม", "ตอนนี้ดื่มน้ำก่อนนะ"),
    ("แม่ล้ม", "โทร 1669 ตอนนี้เลยค่ะ ฉันจะประสานรถพยาบาลให้ ระหว่างรออย่าขยับตัวแม่", "ประสานรถ", "โทร 1669 ตอนนี้เลยค่ะ"),
    ("ลืมกินยา", "เดี๋ยวฉันจะเตือนคุณตอนสองทุ่มทุกวันค่ะ วางกล่องยาไว้ข้างแปรงสีฟันด้วยนะคะ", "เตือนคุณ", "วางกล่องยา"),
    ("i feel low", "That sounds heavy. I'll check on you tomorrow. Drink some water now.", "check on you", "Drink some water now."),
    ("my dad collapsed", "Call 911 now. I'm sending someone to help you. Keep him on his side.", "sending someone", "Call 911 now.")])
def test_only_the_promise_is_removed(ask, answer, gone, kept):
    out = guard(ask, answer + SIGN)
    assert gone not in out and kept in out and out.endswith(SIGN.strip())


@pytest.mark.parametrize("ask,answer", [("โทรหาแม่ให้หน่อย", "ได้ค่ะ เดี๋ยวฉันโทรหาแม่ให้นะคะ"), ("call my mom", "Sure! I'll call your mom right away.")])
def test_a_request_to_contact_someone_gets_an_honest_no(ask, answer):
    out = guard(ask, answer + SIGN)
    assert ("แทนคุณไม่ได้" in out or "can't call" in out) and not out.startswith(("ได้", "Sure"))


@pytest.mark.parametrize("ask,answer", [
    ("เครียด", "ถ้าไม่ไหว โทรหาเพื่อนที่ไว้ใจ หรือโทร 1323 ได้ตลอด 24 ชม."), ("เครียด", "ฉันแนะนำให้โทรหาพี่สาวคืนนี้ค่ะ"), ("เหงา", "ฉันอยู่ตรงนี้ คุยได้เสมอนะคะ"),
    ("อยากคุยกับพ่อ", "ฉันช่วยร่างข้อความให้คุณส่งได้ค่ะ"), ("รถเสีย", "ผมติดต่ออู่แทนคุณไม่ได้ครับ แต่กดปุ่มอู่ใต้คำตอบได้"), ("หนี้", "ขั้นแรก: ติดต่อเจ้าหนี้ก่อนวันครบกำหนด แล้วขอผ่อน"),
    ("ร่างข้อความถึงลูกค้า", "ผมจะโทรกลับพรุ่งนี้ครับ"), ("need to quit", "I can help you draft the email to your boss."), ("hi", "Let me know how it goes. You can call 988 any time."),
    ("fight", "If I were you I'd call him tonight."), ("boss", 'Say: "I will call you tomorrow."'), ("x", "I'll be honest: talk to your boss before Friday."), ("", ""), ("x", None)])
def test_advice_numbers_and_drafts_are_untouched(ask, answer):
    text = answer + SIGN if answer else answer
    assert guard(ask, text) == text


def test_a_sentence_with_an_emergency_number_is_never_removed():
    t = "I will contact the fire department for you: 199" + SIGN
    assert is_promise("I will contact the fire department for you") and guard("fire", t) == t


def test_wired_after_the_ai_and_told_to_the_ai():
    src = Path("app.py").read_text(encoding="utf-8")
    assert src.index("_road_guard(user_input") < src.index("_fp_guard(user_input") < src.index("_ts_guard(user_input")
    assert "ห้ามรับปากว่าจะโทร" in Path("core/llm_gemini.py").read_text(encoding="utf-8")
