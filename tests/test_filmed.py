"""โดนแอบถ่าย — หน้า /filmed กับแชตที่พาไปหน้านั้น (core/image_abuse.py · static/filmed.html)

พี่คิง (16 ธ.ค. 2569) ส่งเหตุการณ์จริงมา: มือถือลอดใต้ประตูห้องน้ำ กล้องหน้าห้องเสีย คนทำหนีไป
แล้วบอกว่าอย่าดูแค่เคสเดียว — จึงครอบคลุม 7 แบบที่เจอบ่อย · กติกาของพี่: ไม่มีชื่อคน บัญชี หรือสถานที่จากเหตุการณ์จริง
ประโยคในเทสต์นี้ Claude เขียนเอง (ไม่ใช่ข้อความจากผู้ใช้จริง) — ใช้กันถอยหลัง ไม่ได้บอกว่าจับข้อความจริงได้แค่ไหน
"""
import re
from pathlib import Path

import pytest

from core import hotlines as hl
from core.image_abuse import GUIDE, KINDS, coach_hint, followup_kind, kind, reply_th

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "static" / "filmed.html").read_text(encoding="utf-8")

CASES = {
    "restroom": ["เมื่อกี้มีคนเอามือถือลอดใต้ประตูห้องน้ำ", "เพื่อนโดนแอบถ่ายตอนอาบน้ำในหอ",
                 "someone filmed me in the bathroom at work", "there was a phone under the stall door"],
    "hidden-camera": ["เจอกล้องซ่อนในห้องพักโรงแรม", "มีกล้องรูเข็มในห้องน้ำคอนโดที่เช่า", "I found a hidden camera in my airbnb"],
    "public": ["มีผู้ชายแอบถ่ายใต้กระโปรงบนบันไดเลื่อน", "บนรถไฟฟ้ามีคนแอบถ่ายหนู", "a guy took photos up my skirt on the train"],
    "partner": ["แฟนแอบถ่ายตอนเรามีอะไรกัน", "my boyfriend secretly recorded us having sex"],
    "leaked": ["คลิปเราหลุดไปอยู่ในกลุ่มขายคลิป", "my nudes were leaked online"],
    "threat": ["แฟนเก่าขู่จะปล่อยคลิปลับ ถ้าไม่โอนเงิน", "he says he will post my pics unless I pay"],
    "deepfake": ["มีคนเอารูปหน้าเราไปตัดต่อเป็นภาพโป๊ด้วย AI", "someone made a deepfake nude of me"],
}
NOT_FILMED = ["ติดกล้องวงจรปิดหน้าบ้านดีไหม", "แอบถ่ายแมวตอนนอนน่ารักมาก", "ถ่ายรูปรับปริญญาที่ไหนสวย", "ห้องน้ำที่บ้านรั่ว",
              "how to set up a security camera", "my photos from the trip were shared on facebook", "ราคากล้องถ่ายรูป"]


@pytest.mark.parametrize("want,text", [(k, t) for k, ts in CASES.items() for t in ts])
def test_each_kind_is_recognised(want, text):
    assert kind(text) == want


@pytest.mark.parametrize("text", NOT_FILMED)
def test_everyday_messages_are_left_alone(text):
    assert kind(text) is None


def test_every_kind_has_a_section_and_a_hint():
    for k in KINDS:
        assert f'<details id="{k}">' in PAGE, k          # ลิงก์ /filmed#<แบบ> จากแชตต้องเปิดหัวข้อได้จริง
        assert set(GUIDE[k]) == {"open", "now", "why", "then", "ask"}, k


def test_chat_shows_a_button_to_the_matching_section():
    from core.engine_bridge import nearby
    links = nearby("เมื่อกี้มีคนเอามือถือลอดใต้ประตูห้องน้ำ")
    assert {"label": "ขั้นตอนทั้งหมด ถ้าอยากอ่านเอง", "url": "/filmed#restroom"} in links
    en = nearby("I found a hidden camera in my airbnb")
    assert any(l["url"] == "/filmed?lang=en#hidden-camera" for l in en)
    assert not any("/filmed" in l["url"] for l in nearby("ห้องน้ำที่บ้านรั่ว"))


def test_page_is_served(client):
    r = client.get("/filmed")
    assert r.status_code == 200 and "สงสัยว่าโดนแอบถ่าย" in r.text


def test_every_number_on_the_page_is_in_the_registry():
    nums = set(re.findall(r'href="tel:(\d+)"', PAGE))
    assert nums and nums <= hl.all_numbers()


def test_page_sends_nothing_and_never_asks_for_the_images():
    assert "fetch(" not in PAGE and "XMLHttpRequest" not in PAGE and "sendBeacon" not in PAGE
    assert "<form" not in PAGE and "<input" not in PAGE
    assert "อย่าโพสต์ภาพหรือชื่อผู้เสียหาย" in PAGE                  # คนที่อยากช่วยมักเผลอทำซ้ำ


def test_every_thai_line_has_english():
    # ทุกบรรทัดที่เป็นข้อความต้องมี data-en (หน้าเปลี่ยนภาษาด้วยการแทนข้อความ)
    for tag in re.findall(r"<(?:li|summary|h1|h2)\b[^>]*>", PAGE):
        assert "data-en=" in tag, tag


# ── AI อธิบายเอง ไม่ใช่ส่งไปอ่าน (พี่คิง 16 ธ.ค.: "ทำให้มนุษย์เข้าใจโดยที่เขาไม่ต้องอ่านอะไรมาก") ──
def test_first_reply_is_short_and_asks_one_thing():
    from core.cosmic_latte_canon import offered_choices
    for k in KINDS:
        r = reply_th(k)
        assert offered_choices(r) == 1, k           # ทางไปต่อ 1 ทาง — สิ่งที่ทำได้ตอนนี้
        assert len(r) < 400, k                      # อ่านจบในไม่กี่วินาที
        assert r.count("?") == 1, k                 # ถามข้อเดียว
        assert GUIDE[k]["now"] in r and GUIDE[k]["then"][0] not in r, k   # ขั้นถัดไปเก็บไว้ก่อน


def test_restroom_reply_does_not_talk_about_paying():
    # เดิมเข้าหัวข้อขู่ปล่อยคลิป คนที่โดนถ่ายในห้องน้ำได้ "ไม่จ่ายเงิน" ทั้งที่ไม่มีใครเรียกเงิน
    from core.kernel_voice import _compose
    r = _compose("เมื่อกี้มีคนเอามือถือลอดใต้ประตูห้องน้ำ")
    assert GUIDE["restroom"]["now"] in r and "จ่าย" not in r and "โอน" not in r


def test_ai_gets_the_knowledge_and_how_to_explain_it():
    h = coach_hint("leaked")
    assert GUIDE["leaked"]["now"] in h and GUIDE["leaked"]["why"] in h
    assert "ภาษาบ้าน" in h and "ไม่ส่งเขาไปอ่านหน้าเว็บ" in h and "คำถามเดียว" in h
    nxt = coach_hint("leaked", followup=True)
    assert "ขั้นถัดไปแค่ 1–2 ข้อ" in nxt and GUIDE["leaked"]["then"][0] in nxt


def test_short_answer_after_the_story_continues_the_same_kind():
    hist = [{"role": "user", "content": "เจอกล้องซ่อนในห้องพักโรงแรม"}, {"role": "assistant", "content": "..."}]
    assert followup_kind(hist, "ออกมาแล้ว ต้องทำไงต่อ") == "hidden-camera"
    assert followup_kind([], "ออกมาแล้ว ต้องทำไงต่อ") is None
    assert followup_kind([{"role": "user", "content": "ราคากล้องถ่ายรูป"}], "แล้วรุ่นไหนดี") is None


def test_app_feeds_the_guide_to_the_ai():
    src = (ROOT / "app.py").read_text(encoding="utf-8")
    assert "_filmed_hint(_fk, followup=_fk_next)" in src
    assert 'if (not _fk or _fk == "threat") and "sextortion" in k_topics:' in src   # ถูกขู่ยังได้คำใบ้ "ไม่จ่าย" เดิม
