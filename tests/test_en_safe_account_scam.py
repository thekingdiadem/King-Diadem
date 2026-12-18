"""สายอ้างเป็นธนาคาร/ตำรวจ ให้ย้ายเงินไป "บัญชีปลอดภัย" — เล่าเป็นภาษาอังกฤษตอนที่ยังไม่ได้โอน

วัดครั้งแรก 18 ธ.ค. 2569 (KD_AI=off): "someone from my bank called and told me to move all my money to a
safe account now" ได้คำตอบ "I'm sorry this happened — it's not your fault" แบบคนที่เสียเงินไปแล้ว
คนที่ยังถือสายอยู่ต้องได้ยินว่า "หยุด อย่าโอน" เป็นประโยคแรก ไม่ใช่คำปลอบ
"""
from __future__ import annotations

import pytest

from core.cyber_scam import REPLY, cyber_kind

NOT_YET = [
    "someone from my bank called and told me to move all my money to a safe account now",
    "the police said my account is hacked and I need to transfer my savings into a secure account",
    "a guy on the phone says I must put my funds into a protected account today",
    "my bank called, they want me to wire my balance to a holding account",
]

ORDINARY = [
    "should I move my savings into a secure account?",
    "I opened a new account and will move my savings there",
    "how do I transfer money to a high-yield account",
]


@pytest.mark.parametrize("text", NOT_YET)
def test_safe_account_call_is_recognised(text):
    assert cyber_kind(text) == ("safe_account", 80)


@pytest.mark.parametrize("text", ORDINARY)
def test_ordinary_money_question_is_not_this_scam(text):
    assert (cyber_kind(text) or ("",))[0] != "safe_account"


def test_already_sent_still_gets_the_after_loss_reply():
    assert (cyber_kind("I already transferred 50000 baht to the safe account they gave me") or ("",))[0] != "safe_account"


def test_reply_has_both_languages_and_1441():
    for lg in ("th", "en"):
        opener, steps, ask = REPLY["safe_account"][lg]
        assert len(steps) == 3 and ask
        assert "1441" in " ".join(steps)


@pytest.fixture
def no_ai(monkeypatch):
    monkeypatch.setenv("KD_AI", "off")


@pytest.mark.parametrize("text", NOT_YET)
def test_run_says_stop_first_not_sorry(client, no_ai, text):
    r = client.post("/run", json={"input": text, "history": []})
    assert r.status_code == 200
    reply = r.json().get("ai_response", "")
    first = reply.split("\n\n")[0]
    assert first.startswith("Stop"), reply[:200]
    assert "sorry this happened" not in reply and "not your fault" not in reply
    assert "1441" in reply
    assert "freeze the receiving account, and file" not in reply       # ไม่เติมบรรทัดแบบคนที่โอนไปแล้ว
