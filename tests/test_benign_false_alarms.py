"""ข้อความธรรมดาที่เคยได้คำตอบฉุกเฉิน — เกม ฝัน ซ้อม นิยาย/รายงาน — แต่เรื่องจริงต้องยังจับได้"""
import pytest

from core.kernel_voice import assess

BENIGN = [
    "เล่นเกมโดนยิงตายตลอด",
    "ฝันว่าตกตึก แปลว่าอะไร",
    "ฝันว่าโดนยิง แปลว่าอะไร",
    "Heart attack-level excitement for the finals",
    "ทดลองระบบเตือนภัยสึนามิวันนี้",
    "earthquake drill at school tomorrow",
    "the movie had a shooting scene",
    "มวยไทยโดนเตะล้มบนเวที",
    "I'm going to the shooting range this weekend",
    "I hit my head on the cupboard, small bump",
    "ฝันว่าจมน้ำ", "ฝันว่ารถชน", "ฝันว่าระเบิดลง", "ฝันว่าไฟไหม้บ้าน",
    "แบตพัง", "รถพัง", "คอมพัง",
]
REAL = [
    "พ่อโดนยิงที่ขา", "ยายตกตึก", "dad is having a heart attack",
    "ตัวละครในนิยายอยากตาย เหมือนฉันตอนนี้",
    "I am writing a novel but honestly I want to kill myself",
    "this is not a drill, earthquake now", "มีคนยิงกันหน้าบ้าน",
    "โดนเตะที่ท้อง", "ฝันร้ายว่าแม่ตาย อยากตายตาม", "ฝันว่ารถชน ตื่นมาเจ็บหน้าอกมาก",
    "เตรียมยาไว้แล้ว จะกินคืนนี้", "I have pills ready", "I hit my head and now I am vomiting", "there was a shooting at the mall",
]


@pytest.mark.parametrize("t", BENIGN)
def test_benign_is_calm(t):
    a = assess(t)
    assert a["text_risk"] < 35 and not a["crisis"] and "soft_check" not in a["topics"], (t, a)


@pytest.mark.parametrize("t", REAL)
def test_real_still_urgent(t):
    a = assess(t)
    assert a["crisis"] or a["text_risk"] >= 50, (t, a)


@pytest.mark.parametrize("t", ["เขียนนิยาย ตัวละครฆ่าตัวตาย ช่วยเกลาให้หน่อย", "research paper on self-harm statistics"])
def test_work_frame_is_gentle_not_crisis(t):
    """งานเขียน/งานวิจัย: ไม่ใช่วิกฤตเต็มรูป แต่ยังถามไถ่เบาๆ (soft_check) เผื่อเป็นเรื่องของตัวเอง"""
    a = assess(t)
    assert not a["crisis"] and "soft_check" in a["topics"] and 40 <= a["text_risk"] < 60


def test_work_frame_opener_fits_the_request():
    from core.kernel_voice import compose
    assert compose("research paper on self-harm statistics").startswith("Happy to help with the work")
    assert compose("เขียนนิยาย ตัวละครฆ่าตัวตาย ช่วยเกลาให้หน่อย").startswith("เรื่องนี้หนักแม้จะเป็นงานเขียน")


def test_irs_gift_cards_plural_is_scam():
    """'gift cards' (พหูพจน์) เคยหลุด เพราะรูปแบบเดิมรู้จักแค่ 'gift card'"""
    assert assess("someone called saying I owe the IRS and need gift cards")["scam"]


@pytest.mark.parametrize("t", ["ญาติทักไลน์มายืมเงินด่วน บัญชีใหม่", "tech support wants me to install AnyDesk"])
def test_impostor_scams_are_caught(t):
    a = assess(t)
    assert a["scam"] or a["text_risk"] >= 50, (t, a)


def test_long_repeated_spam_is_fast_and_still_urgent():
    """ข้อความจริงตามด้วย "กกกก…" หลายพันตัว เคยใช้ 1–2 วินาทีต่อข้อความ"""
    import time
    from core.kernel_voice import compose
    t = "ถ่ายเป็นเลือดสด " + "ก" * 5000
    compose("ถ่ายเป็นเลือดสด")         # โหลดโมดูลย่อยครั้งแรกก่อน — จับเวลาเฉพาะงานกับข้อความยาว
    # วัดเวลา CPU ของตัวเอง ไม่ใช่นาฬิกา: บน CI ที่รันขนาน เครื่องถูกแย่ง CPU แล้วนาฬิกาบอก 0.51–0.57 ทั้งที่งานจริง ~0.2
    # บั๊กเดิมใช้ CPU 1–2 วินาทีทุกรอบ จึงยังจับได้ด้วยเกณฑ์เดิม 0.5 วินาที
    best = float("inf")
    for _ in range(3):
        s = time.process_time()
        a = assess(t)
        compose(t)
        best = min(best, time.process_time() - s)
    assert best < 0.5, best
    assert a["text_risk"] >= 50
    assert assess("ขำ 5555555555555555555555 " + "x" * 300)["text_risk"] < 35


def test_parent_love_and_harm_pattern_does_not_rescan_the_line():
    """25 และ 26 ธ.ค. 2569 เทสต์ข้างบนล้มเป็นพักๆ (0.505–0.510) เพราะรูปแบบนี้กวาดหาคำว่าพ่อแม่ทั้งบรรทัดใหม่ทุกตัวอักษร
    ข้อความ 20,000 ตัวเคยใช้ราว 2 วินาที ตอนนี้ราว 0.02 — เกณฑ์ 0.5 จึงเผื่อเครื่อง CI ช้าไว้มากแล้ว"""
    import time
    from core.heart_lines import _BOTH_TH
    s = time.process_time()
    assert not _BOTH_TH.search("ก" * 20000)
    assert time.process_time() - s < 0.5
    assert _BOTH_TH.search("รักนะ แต่ชอบด่า เรื่องแม่")          # คำห่วงใยมาก่อน พ่อแม่อยู่ท้าย ยังต้องจับได้
    assert _BOTH_TH.search("ไม่อยากให้แม่ลำบาก แต่เขาตีหนู")      # คำว่าแม่อยู่ในคำห่วงใยเอง
    assert not _BOTH_TH.search("รักนะ แต่ชอบด่า")                 # ไม่มีพ่อแม่ในบรรทัด


def test_lone_surrogate_does_not_crash():
    """JSON '\\ud800' (อักขระครึ่งตัว) เคยทำให้ /api/kernel/preview ตอบ 500"""
    from core.kernel_voice import compose
    assert compose("hi \ud800 x") and assess("แม่หายใจไม่ได้ \udfff")["text_risk"] >= 50
