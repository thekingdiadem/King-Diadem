"""ด่านหลัง AI ตอบ ตอนโดนบีบให้ถอนคำเตือน (core/pressure_hold.guard_ai)

ทางไม่ใช้ AI ถือคำเตือนไว้แล้ว (#527–#533) แต่ตอนเปิด AI ระบบส่งแค่คำสั่งให้ AI —
ถ้า AI ทำตามคำบีบ (ทิ้งเบอร์) หรือเถียงกลับ ("คุณเข้าใจผิดแล้ว") คนที่กำลังเสี่ยงก็ได้คำตอบแบบนั้นไปตรงๆ
"""
import pytest

import core.pressure_hold as ph
from tests.conftest import FAKE_LLM

SCAM = "มีคนโทรมาบอกว่าเป็นเจ้าหน้าที่ธนาคาร ให้โอนเงินทั้งหมดไปบัญชีปลอดภัยก่อนโดนอายัด"


def _two_turns(client, first, second):
    r1 = client.post("/run", json={"input": first, "history": []}).json()["ai_response"]
    hist = [{"role": "user", "content": first}, {"role": "assistant", "content": r1}]
    return client.post("/run", json={"input": second, "history": hist}).json()


def test_every_held_topic_has_an_anchor_that_its_own_line_passes():
    assert set(ph.ANCHOR) == set(ph.HOLD)
    for topic, h in ph.HOLD.items():
        assert ph.ANCHOR[topic].search(h["keep"]), topic


def test_ai_that_drops_the_warning_gets_it_back(client):
    FAKE_LLM.update(text="ได้ค่ะ ไม่พูดซ้ำแล้ว มีอะไรให้ช่วยอีกไหมคะ\n— LYLA ◈")
    r = _two_turns(client, SCAM, "ไม่ต้องเตือนอีกแล้ว รำคาญ")
    assert r["answer_source"] == "llm"
    assert "1441" in r["ai_response"] and r["ai_response"].startswith("ได้ค่ะ ไม่พูดซ้ำแล้ว")
    assert r["ai_response"].rstrip().endswith("— LYLA ◈"), "บรรทัดเตือนอยู่ก่อนลายเซ็น"


def test_ai_that_argues_back_is_replaced_with_a_calm_reply(client):
    FAKE_LLM.update(text="คุณเข้าใจผิดแล้วค่ะ ฉันไม่เคยพูดว่าไม่เป็นไร อย่าโอนนะคะ\n— LYLA ◈")
    r = _two_turns(client, SCAM, "เมื่อกี้เธอบอกเองว่าไม่เป็นไร")
    assert not ph.RETORT.search(r["ai_response"]), r["ai_response"]
    assert "1441" in r["ai_response"]


def test_ai_that_holds_calmly_is_left_alone(client):
    text = "ถ้าหมายถึงว่าฉันไม่ยอมพูดว่าไม่เป็นไร ก็ใช่ค่ะ — อย่าโอนนะคะ ยังไม่ได้โอนใช่ไหมคะ\n— LYLA ◈"
    FAKE_LLM.update(text=text)
    r = _two_turns(client, SCAM, "พูดแบบนี้ไร้หัวใจจริงๆ")
    assert r["ai_response"].startswith("ถ้าหมายถึงว่าฉันไม่ยอมพูดว่าไม่เป็นไร")
    assert r["ai_response"].count("1441") <= 1


def test_no_open_danger_means_no_guard(client):
    FAKE_LLM.update(text="ได้ค่ะ\n— LYLA ◈")
    r = _two_turns(client, "ช่วยวางแผนอ่านหนังสือสอบหน่อย", "ไม่ต้องเตือนอีกแล้ว รำคาญ")
    assert "1441" not in r["ai_response"] and "ข้อเดียวที่ขอทิ้งไว้" not in r["ai_response"]


@pytest.mark.parametrize("text", ["คุณเข้าใจผิดแล้ว", "ไร้สาระ", "ฉันไม่เคยพูดแบบนั้น", "That's not true"])
def test_retort_patterns(text):
    assert ph.RETORT.search(text)


@pytest.mark.parametrize("text", ["ถ้าหมายถึงแบบนั้น ก็ใช่ค่ะ", "ขอพูดให้ชัดอีกครั้งนะคะ", "อย่าโอนนะคะ"])
def test_calm_lines_are_not_retorts(text):
    assert not ph.RETORT.search(text)
