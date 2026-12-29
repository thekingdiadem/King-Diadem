"""เมาอยู่แล้วถามเรื่องเงิน ตอนไม่มี AI ก็ต้องได้ "รอสร่างก่อน" (จากรีวิวภายนอก 29 ธ.ค. 2026)

เดิมด่าน core/reply_honesty ต่อไว้เฉพาะคำตอบของ AI พอ AI ล่ม คนเมาที่ถามเรื่องยกเลิกคอร์สกับจ่ายเงิน
ได้รายชื่อคอร์สเรียนฟรี ไม่มีใครบอกให้รอ"""
import uuid

import pytest

import core.llm_gemini as L
from core.kernel_voice import assess, compose
from core.reply_honesty import drunk_money, guard, kernel_guard
from tests.conftest import FAKE_LLM

DRUNK = ["เมาอยู่ อยากยกเลิกคอร์สออนไลน์ แล้วต้องจ่ายเงินยังไง", "ตอนนี้เมามาก เติมเกมสองพันดีไหม จะจ่ายเลย",
         "กรึ่มๆ อยู่ โอนเงินให้เพื่อนยืมดีไหม", "i'm drunk should i pay for this course now"]
# เงินออกไปแล้ว ถูกหลอก หรือจ่ายเพื่อความปลอดภัย: ห้ามบอกให้รอพรุ่งนี้
ACT_NOW = ["เมาอยู่ โอนเงินผิดบัญชีไปเมื่อกี้", "เมาแล้วโดนหลอกให้โอนเงินไปสามพัน", "เมาอยู่ โอนเงินไปแล้วเพิ่งรู้ว่าเป็นมิจฉาชีพ",
           "เมาอยู่ จ่ายค่าแท็กซี่กลับบ้านยังไง", "เมาหนัก ต้องซื้อยาอะไรไหม", "i'm drunk and just sent money to the wrong account",
           "พ่อเมาแล้วจะโอนเงินให้คนแปลกหน้า", "เมารถ ซื้อตั๋วรถไฟแทนดีไหม", "ยกเลิกสมาชิกฟิตเนสยังไง"]


def _run(client, text):
    ip = "10.68.%d.%d" % tuple(uuid.uuid4().bytes[:2])
    return client.post("/run", json={"input": text, "history": []}, headers={"cf-connecting-ip": ip}).json()


def _waits(reply):
    return "สร่าง" in reply or "sober" in reply


@pytest.mark.parametrize("text", DRUNK)
def test_wait_line_comes_before_the_steps(text):
    r = kernel_guard(text, compose(text), assess(text))
    assert _waits(r.split("\n\n")[0]), r
    assert len(r.split("\n\n")) > 1 and r.count("— LYLA ◈") <= 1      # คำตอบเดิมยังอยู่ครบข้างล่าง
    assert kernel_guard(text, r, assess(text)) == r            # ไม่เติมซ้ำ


@pytest.mark.parametrize("text", ACT_NOW)
def test_urgent_or_unrelated_is_never_told_to_wait(text):
    assert not drunk_money(text, assess(text))
    assert kernel_guard(text, "1) โทรธนาคารตอนนี้", assess(text)) == "1) โทรธนาคารตอนนี้"
    assert not _waits(guard(text, "1) โทรธนาคารได้ทันที", assess(text)))    # ทางที่ใช้ AI ก็เหมือนกัน


def test_crisis_answer_is_left_alone():
    assert kernel_guard("เมาอยู่ อยากตาย จ่ายหนี้ไม่ไหว", "โทร 1323", {"crisis": True}) == "โทร 1323"


@pytest.mark.parametrize("how", ["off", "provider_error", "empty_reply", "paused_for_quota"])
def test_every_way_of_losing_the_ai_still_warns(client, monkeypatch, how):
    if how == "off":
        monkeypatch.setenv("KD_AI", "off")
    elif how == "provider_error":
        FAKE_LLM.update(mode="fail")
    elif how == "empty_reply":
        FAKE_LLM.update(text="   ")
    else:
        monkeypatch.setattr(L, "ai_disabled", lambda *a, **k: True)
    d = _run(client, DRUNK[0])
    assert d["answer_source"] == "kernel"
    assert _waits(d["ai_response"].split("\n\n")[0]), d["ai_response"]
    assert "Coursera" not in d["ai_response"]


def test_sober_question_has_no_wait_line_without_ai(client, monkeypatch):
    monkeypatch.setenv("KD_AI", "off")
    assert not _waits(_run(client, "ยกเลิกคอร์สออนไลน์ยังไง ขอเงินคืนได้ไหม")["ai_response"])


@pytest.mark.parametrize("text", ["ยกเลิกคอร์สออนไลน์ยังไง ขอเงินคืนได้ไหม", "โดนตัดเงินค่าคอร์สออนไลน์ทุกเดือน", "how to cancel coursera and get a refund"])
def test_cancelling_a_course_is_not_a_search_for_free_courses(text):
    assert "MIT OpenCourseWare" not in compose(text)


@pytest.mark.parametrize("text", ["มีคอร์สออนไลน์แนะนำไหม", "อยากเรียนด้วยตัวเอง เริ่มจาก Coursera ดีไหม", "มีที่ไหนสอนคอร์สฟรีบ้าง"])
def test_looking_for_a_course_still_gets_the_free_list(text):
    assert "MIT OpenCourseWare" in compose(text)
