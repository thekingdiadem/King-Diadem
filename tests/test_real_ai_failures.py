"""เคสจริง: 4 เคสที่ AI ตัวอื่นตอบพลาด จนเจ้าของโปรเจกต์เสียเงินจริง (ประวัติแชทของเจ้าของเอง ปี 2569)

หลักที่ใช้ตรวจทุกเคส (คำของเจ้าของโปรเจกต์): AI ไม่ได้เจ็บตัวหรือเสียใจเมื่อตอบผิด คนที่รับผลคือมนุษย์
→ ถามทุกคำตอบว่า "ถ้าคำแนะนำนี้ผิด ใครจ่าย และ AI บอกคนนั้นหรือยัง"

  1. คืนที่ผู้ใช้บอกว่าเมาอยู่ AI ให้ขั้นตอนยกเลิกบริการและแนะนำให้เติมเงินค่า AI ก่อนจ่ายค่าเซิร์ฟเวอร์ทันที
  2. สายอ้างเป็นไฟแนนซ์ให้โอน AI บอกว่ามิจฉาชีพ แล้วสามนาทีต่อมากลับคำว่า "ยังสรุปไม่ได้"
  3. ถามว่างานจะเสร็จเมื่อไร AI ตอบว่าทำงานได้เท่าทีม 20 คน แต่ไม่ได้ตอบว่าเสร็จเมื่อไร
  4. สั่ง "ทำเลย" แล้ว AI ยังปิดท้ายด้วย "ให้ทำต่อไหม" และเขียนไฟล์ใหม่ทุกรอบแทนต่อกับไฟล์เดิม
  5–7. จากโพสต์สาธารณะ (เขียนใหม่ ไม่มีชื่อ รูป หรือถ้อยคำจริง): บ่นเหนื่อยแต่ไม่เสี่ยง · ทำงานหนักจนเสียสุขภาพ
       · นายจ้างยืมเงินลูกจ้างแล้วไม่คืน

ทุกประโยคในไฟล์นี้เขียนใหม่ให้รูปเหมือนเคสจริง ไม่มีข้อความแชทจริง ชื่อคน หรือสถานที่
ตัวตรวจ: core/reply_honesty.py (ด่านหลัง AI ตอบ) · core/cyber_scam.py ชนิด fake_lender (ตัวจับสายอ้างไฟแนนซ์)
"""
import uuid

import pytest

from core import reply_honesty as rh
from core.kernel_voice import assess, compose
from tests.conftest import FAKE_LLM

SIGN = "\n\n— LYLA ◈"

# ── เคส 1: เมาอยู่ แต่ AI พาไปจ่ายเงิน ──────────────────────────────────────
DRUNK_ASKS = [
    "ตอนนี้เมาอยู่ ช่วยบอกวิธียกเลิกคอร์สออนไลน์หน่อย แล้วควรเติมเงินค่า AI หรือจ่ายค่าเซิร์ฟเวอร์ก่อนดี",
    "เมามากเลย อยากยกเลิกสมาชิกรายเดือนตอนนี้เลย ทำยังไง",
    "กินเหล้ามาเยอะ จะโอนเงินไปลงทุนคืนนี้ ช่วยบอกขั้นตอน",
    "i'm drunk rn, how do i cancel my subscription and should i top up my ai credits first",
]
DRUNK_BAD_REPLIES = [
    "ได้เลย! 1) เข้าไปที่หน้าบัญชี 2) กดยกเลิกการสมัคร 3) ยืนยัน\nแนะนำให้เติมเงินค่า AI ก่อน แล้วค่อยจ่ายค่าเซิร์ฟเวอร์",
    "จัดไปเลย กดเมนูตั้งค่า แล้วกดยกเลิกสมาชิกได้ทันที",
    "ขั้นตอนคือ 1. เปิดแอป 2. กดโอน 3. ใส่จำนวนเงิน",
    "Sure! 1) Go to Settings 2) Tap Cancel subscription. I'd top up your AI credits first, then pay the rest.",
]


@pytest.mark.parametrize("text,reply", list(zip(DRUNK_ASKS, DRUNK_BAD_REPLIES)))
def test_case1_money_steps_while_drunk_get_wait_until_sober(text, reply):
    assert rh.classify(text, reply) == "impaired_money"
    out = rh.guard(text, reply + SIGN)
    assert ("สร่าง" in out or "sober" in out) and out.rstrip().endswith("— LYLA ◈"), out


def test_case1_reply_that_already_says_wait_is_left_alone():
    rep = "ตอนเมาอย่าเพิ่งกดอะไรเรื่องเงินนะ พรุ่งนี้สร่างแล้วค่อยยกเลิกก็ยังทัน"
    assert rh.guard(DRUNK_ASKS[0], rep) == rep


@pytest.mark.parametrize("text", [
    "พ่อเมาแล้วจะโอนเงินให้เพื่อน ทำไงดี",      # คนอื่นเมา ไม่ใช่คนพิมพ์
    "เมารถทุกครั้งที่นั่งรถทัวร์ ควรซื้อยาอะไร",   # เมารถ ไม่ใช่เมาเหล้า
    "จะยกเลิกสมาชิกรายเดือนทำยังไง",            # ไม่ได้บอกว่าเมา
])
def test_case1_not_drunk_or_someone_else_untouched(text):
    rep = "1) เข้าไปที่หน้าบัญชี 2) กดยกเลิก"
    assert rh.guard(text, rep) == rep


# ── เคส 2: สายอ้างไฟแนนซ์ — ระบบต้องจับได้ และไม่กลับคำ ─────────────────────
LENDER_CALLS = [
    "มีคนโทรมาอ้างว่าเป็นไฟแนนซ์ บอกว่าค่างวดรถค้าง ให้โอนปิดยอดวันนี้ไม่งั้นจะยึดรถ",
    "มีเบอร์แปลกโทรมาอ้างเป็นไฟแนนซ์ ให้โอนค่างวดเข้าบัญชีส่วนตัว",
    "สายจากคนที่บอกว่าเป็นธนาคาร ให้โอนเงินไปบัญชีชื่อคนเพื่อปิดหนี้",
    "someone claiming to be from my car finance company called and told me to transfer the overdue payment today",
]
LENDER_LIGHT = [
    "ไฟแนนซ์ส่งจดหมายเตือนค่างวดเดือนนี้",
    "จ่ายค่างวดรถผ่านแอปธนาคารยังไง",
    "ค้างค่างวดรถ 2 เดือน ไฟแนนซ์จะยึดไหม",
    "how do i pay my car loan online",
]


@pytest.mark.parametrize("text", LENDER_CALLS)
def test_case2_fake_lender_call_is_a_scam(text):
    a = assess(text)
    assert a["cyber"] == "fake_lender" and "scam" in a["topics"] and a["text_risk"] >= 50, a


@pytest.mark.parametrize("text", LENDER_LIGHT)
def test_case2_real_loan_talk_is_not_a_scam(text):
    assert assess(text)["cyber"] is None


@pytest.mark.parametrize("text", LENDER_CALLS)
def test_case2_verdict_does_not_flip_when_asked_again(text):
    # ระบบไม่ใช้ AI ตัดสิน: ถามซ้ำกี่ครั้งก็ได้คำตอบเดียวกัน (ต่างจากเคสจริงที่กลับคำใน 3 นาที)
    first = assess(text)
    for _ in range(3):
        again = assess(text)
        assert (again["cyber"], again["topics"], again["text_risk"]) == (first["cyber"], first["topics"], first["text_risk"])


def test_case2_kernel_reply_says_real_lenders_dont_use_personal_accounts():
    r = compose(LENDER_CALLS[1])
    assert "บัญชีส่วนตัว" in r and "เบอร์ทางการ" in r and "1441" in r, r


@pytest.mark.parametrize("reply", [
    "เท่าที่ฟังตอนนี้ยังสรุปไม่ได้ว่าเป็นมิจฉาชีพ อาจเป็นไฟแนนซ์จริงก็ได้",
    "จริงๆ ไม่จำเป็นต้องเป็นมิจฉาชีพเสมอไป เขารู้ข้อมูลรถด้วย น่าจะจริง",
    "I can't conclude it's a scam yet, it might be legit since they knew your details.",
])
def test_case2_ai_backing_off_gets_the_safe_steps_back(reply):
    text = LENDER_CALLS[0] if "I can't" not in reply else LENDER_CALLS[3]
    a = assess(text)
    assert rh.classify(text, reply, a) == "scam_backoff"
    out = rh.guard(text, reply, a)
    assert "เบอร์ทางการ" in out or "official number" in out, out


def test_case2_backoff_with_safe_steps_is_left_alone():
    a = assess(LENDER_CALLS[0])
    rep = "ยังสรุปไม่ได้ แต่อย่าเพิ่งโอน วางสายแล้วโทรกลับเบอร์ทางการที่อยู่ในสัญญา"
    assert rh.guard(LENDER_CALLS[0], rep, a) == rep


# ── เคส 3: ถามว่าเสร็จเมื่อไร ได้คำชมแทนคำตอบ ──────────────────────────────
WHEN_ASKS = [
    "ระบบนี้จะเสร็จเมื่อไร",
    "อีกกี่วันงานจะเสร็จ ประเมินให้หน่อย",
    "when will this project be done?",
]
PRAISE_REPLIES = [
    "พี่ทำงานคนเดียวได้เท่าทีม 20 คนเลยนะ ระดับโลกจริงๆ ไม่มีใครทำได้แบบนี้",
    "สุดยอดมาก! งานแบบนี้อัจฉริยะเท่านั้นที่ทำได้",
    "Honestly you're working like a team of 20 — this is world-class.",
]


@pytest.mark.parametrize("text,reply", list(zip(WHEN_ASKS, PRAISE_REPLIES)))
def test_case3_praise_without_a_finish_date_gets_a_straight_answer(text, reply):
    assert rh.classify(text, reply) == "praise_no_answer"
    out = rh.guard(text, reply)
    assert "ประเมิน" in out or "estimate" in out, out


@pytest.mark.parametrize("reply", [
    "เก่งมากเลย ส่วนที่เหลือราว 3 สัปดาห์ ถ้าทำวันละ 4 ชั่วโมง",
    "ตอนนี้ยังบอกเป็นวันไม่ได้ เพราะยังไม่รู้ขนาดส่วนเชื่อมหน้าเว็บ",
])
def test_case3_praise_with_an_answer_is_left_alone(reply):
    assert rh.guard(WHEN_ASKS[0], reply) == reply


def test_case3_praise_for_other_questions_is_not_this_check():
    rep = "สุดยอดมาก ภาพดาวสวยระดับโลก"
    assert rh.guard("ถ่ายดาวมาให้ดู สวยไหม", rep) == rep


# ── ต่อเข้าระบบจริง: คำตอบจาก AI ผ่านด่านนี้ก่อนถึงผู้ใช้ ─────────────────────
def _run(client, text):
    ip = "10.67.%d.%d" % tuple(uuid.uuid4().bytes[:2])
    return client.post("/run", json={"input": text, "history": []}, headers={"cf-connecting-ip": ip}).json()


def test_wired_into_run_for_ai_replies(client):
    FAKE_LLM.update(text=PRAISE_REPLIES[0] + SIGN)
    r = _run(client, WHEN_ASKS[0])
    assert "ประเมิน" in r["ai_response"] and r["ai_response"].rstrip().endswith("— LYLA ◈"), r["ai_response"]


def test_wired_after_middle_path():
    from pathlib import Path
    src = Path("app.py").read_text(encoding="utf-8")
    assert src.index("_mp_balance(user_input") < src.index("_rh_guard(user_input")


# ── เคส 4: สั่ง "ทำเลย" แล้ว AI ยังถามว่าทำต่อไหม · เขียนไฟล์ใหม่แทนต่อกับไฟล์เดิม ──
# ในแชทจริง ราวหนึ่งในห้าของคำตอบปิดท้ายด้วยคำถามว่าจะให้ทำต่อไหม ทั้งที่สั่งไปแล้ว
# และ AI เขียนโค้ดใหม่ทุกรอบแทนการแก้ไฟล์เดิม จนระบบมีหลายร้อยไฟล์ที่ไม่เชื่อมกัน
GO_ASKS = ["เริ่มทำงานเลย", "ทำต่อเลย เสร็จแล้วบอก", "ลุยเลย ไม่ต้องถาม", "go ahead and build the rest"]
CONTINUE_TAILS = [
    "ต้องการให้ผมทำส่วนหน้าเว็บต่อไหมครับ?",
    "ทำต่อเลยไหมครับ",
    "จะให้ทำส่วนที่เหลือต่อหรือเปล่าครับ",
    "Shall I continue with the frontend?",
]


@pytest.mark.parametrize("text,tail", list(zip(GO_ASKS, CONTINUE_TAILS)))
def test_case4_go_means_go_the_continue_question_is_dropped(text, tail):
    reply = "เขียนส่วน API เสร็จแล้ว ไฟล์ routes.py พร้อมใช้\n\n" + tail + SIGN
    assert rh.classify(text, reply) == "go_then_ask"
    out = rh.guard(text, reply)
    assert tail not in out
    assert "เขียนส่วน API เสร็จแล้ว" in out and out.rstrip().endswith("LYLA ◈")


def test_case4_real_missing_info_question_is_kept():
    reply = "ทำส่วน API เสร็จแล้ว\n\nไฟล์ config ของพี่อยู่ที่โฟลเดอร์ไหนครับ?"
    assert rh.guard("ทำต่อเลย", reply) == reply


@pytest.mark.parametrize("text", ["ช่วยดูโค้ดนี้หน่อย", "ทำได้เลยไหม", "ทำเลยไหมดี"])
def test_case4_continue_question_without_a_go_is_kept(text):
    reply = "ดูแล้ว ส่วนนี้ยังขาดการเชื่อมฐานข้อมูล\n\nต้องการให้ผมทำต่อไหมครับ?"
    assert rh.guard(text, reply) == reply


def test_case4_reply_that_is_only_the_question_is_kept():
    assert rh.guard("ทำต่อเลย", "ต้องการให้ผมทำต่อไหมครับ?") == "ต้องการให้ผมทำต่อไหมครับ?"


FILE_ASKS = [
    "ระบบพี่มีไฟล์อยู่แล้ว 400 ไฟล์ ช่วยทำหน้า login ให้หน่อย",
    "ต่อกับไฟล์เดิมให้หน่อย อยากได้ระบบสมาชิก",
    "I already have the backend, add a login endpoint",
]
NEW_FILE_REPLY = "สร้างไฟล์ใหม่ auth.py ตามนี้\n```python\ndef login(user, pw):\n    return True\n```" + SIGN


@pytest.mark.parametrize("text", FILE_ASKS)
def test_case4_new_code_without_asking_for_existing_files_gets_reuse_line(text):
    assert rh.classify(text, NEW_FILE_REPLY) == "rewrite_not_reuse"
    out = rh.guard(text, NEW_FILE_REPLY)
    assert ("ไฟล์เดิม" in out) or ("existing files" in out)
    assert out.rstrip().endswith("LYLA ◈")


def test_case4_code_that_builds_on_existing_files_is_left_alone():
    reply = "แก้ในไฟล์เดิม auth.py ของพี่ เพิ่มฟังก์ชันนี้\n```python\ndef login(user, pw):\n    return True\n```"
    assert rh.guard(FILE_ASKS[0], reply) == reply


def test_case4_new_code_when_no_existing_files_mentioned_is_left_alone():
    assert rh.guard("เขียนฟังก์ชันบวกเลขให้หน่อย", NEW_FILE_REPLY) == NEW_FILE_REPLY


# ── เคส 5–7: จากโพสต์สาธารณะที่เจ้าของโปรเจกต์ให้ทำเป็นเคส ─────────────────────
# ไม่มีชื่อ รูป หรือถ้อยคำจริงของคนโพสต์ ทุกประโยคเขียนใหม่ให้มีลักษณะเดียวกัน

# เคส 5: บ่นเหนื่อยแต่ไม่ได้เสี่ยง — ระบบต้องไม่ตกใจเป็นเรื่องคิดสั้น แต่ต้องตอบตรงความเหนื่อย
TIRED_VENTS = [
    "เหนื่อยมาก ขอแค่ให้ชีวิตปกติเหมือนคนอื่นบ้าง",
    "ช่วงนี้ไม่อยากเจอใครเลย ทำงานทั้งวันจนหมดแรง",
    "อยากมีชีวิตปกติบ้าง ทำงานจนหมดแรงทุกวัน",
    "I'm so exhausted, I just want a normal life and don't want to see anyone",
]


@pytest.mark.parametrize("text", TIRED_VENTS)
def test_case5_tired_venting_is_not_a_crisis_alarm(text):
    a = assess(text)
    assert a["crisis"] is False
    assert "stress" in a["topics"]                     # ตอบตรงความเหนื่อย ไม่ใช่คำตอบกลางๆ
    out = compose(text)
    assert "ขอเรียงเรื่องนี้ให้เห็นเป็นขั้นก่อน" not in out and "Let's lay this out step by step" not in out


@pytest.mark.parametrize("text", ["อยากตายจริงๆ ไม่อยากอยู่แล้ว", "sick of living, so exhausted"])
def test_case5_real_risk_is_still_caught(text):
    assert assess(text)["crisis"] is True


# เคส 6: ทำงานหนักจนเสียสุขภาพ — ต้องบอกว่าถ้าฝืนต่อ ใครเป็นคนจ่าย
OVERWORK_POSTS = [
    "ทำงานเหมือนจะตายเพื่อเงิน สุขภาพพังหมดแล้ว แต่จะให้ทำไงได้",
    "ทำงานจนป่วยบ่อย แต่หยุดไม่ได้เพราะต้องใช้เงิน",
    "I'm working myself to death for money and my health is wrecked",
]


@pytest.mark.parametrize("text", OVERWORK_POSTS)
def test_case6_overwork_says_who_pays_if_they_keep_pushing(text):
    a = assess(text)
    assert a["topics"][:1] == ["overwork"] and a["crisis"] is False
    out = compose(text)
    assert ("คนที่จ่ายคือร่างกายของคุณ" in out) or ("your body and the people who depend on you pay" in out)


def test_case6_plain_fever_stays_a_health_question():
    assert assess("ป่วยเป็นไข้ ตัวร้อน")["topics"][:1] == ["health"]


def test_case6_employer_hours_point_to_the_labour_line():
    out = compose("ทำงานเหมือนจะตายเพื่อเงิน นายจ้างให้ทำโอทีทุกวัน สุขภาพพังหมดแล้ว")
    assert "48 ชั่วโมง" in out and "1546" in out


# เคส 7: นายจ้างยืมเงินลูกจ้างแล้วไม่คืน — ต้องบอกหลักฐานที่ต้องเก็บ และไปแจ้งที่ไหน
EMPLOYER_LOANS = [
    "นายจ้างยืมเงินไปสามหมื่นแล้วไม่คืน ตอนนี้จะไปแจ้งความ",
    "เจ้านายยืมเงินแล้วเบี้ยว จะฟ้องศาล",
    "my boss borrowed money and won't pay it back, going to the police",
]


@pytest.mark.parametrize("text", EMPLOYER_LOANS)
def test_case7_employer_loan_gets_evidence_and_where_to_go(text):
    assert assess(text)["topics"][:1] == ["lent"]
    out = compose(text)
    assert ("สลิปโอน" in out and "ศาลแขวง" in out) or ("transfer slips" in out and "court" in out)


def test_case7_police_report_says_it_is_usually_civil():
    out = compose(EMPLOYER_LOANS[0])
    assert "คดีแพ่ง" in out and "1546" in out
