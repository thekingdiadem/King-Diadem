"""สภา 6 เสียงตอบคำถามธุรกิจให้ตรงและใช้ได้ — ไม่ตอบแบบธรรมะจนงง

พี่คิงลองถามสภาด้วยคำถามธุรกิจ (16 ธ.ค. 2569): LYLA กับ VEGA ตอบดี แต่ตัวอื่นตอบพื้นๆ
  เดิม "อยากขยายสาขาที่สอง" → PATICCA "ต้นเหตุที่เห็นคือความอยากได้"
  เดิม "ร้านกาแฟยอดตก" → PATICCA "เรื่องนี้เริ่มจากอะไร" · CIVIL "ทุกการตัดสินใจมีคนอื่นอยู่ในนั้นเสมอ"
  เดิม "ตั้งราคาคอร์สออนไลน์" → รายชื่อคอร์สเรียนฟรี · "ลูกค้าค้างจ่าย" → วิธีใช้หนี้ของตัวเอง
"""
import re

import pytest

from core.kernel_voice import compose_council

VOICES = ("LYLA", "VEGA", "PATICCA", "TITAN", "COSMOS", "CIVIL")

# คำตอบแบบธรรมะหรือประโยคกลางที่ใช้กับเรื่องไหนก็ได้ — ไม่ควรโผล่ในคำตอบธุรกิจ
VAGUE = re.compile(r"ความอยากได้|ความยึดติด|ตัณหา|อุปาทาน|ปฏิจ|เหตุปัจจัย|ทุกสรรพสิ่ง|ปล่อยวาง|"
                   r"ทุกการตัดสินใจมีคนอื่นอยู่ในนั้นเสมอ|เรื่องนี้เริ่มจากอะไร|ถ้าเรื่องนี้คลี่คลายแล้ว|"
                   r"เขียนสิ่งที่เกิดขึ้นเป็นประโยคเดียว")
# อย่างน้อยต้องพูดถึงเรื่องจริงของร้าน: ลูกค้า ยอด กำไร ต้นทุน เงินสด ราคา คน
BIZ_WORD = re.compile(r"ลูกค้า|ยอด|กำไร|ต้นทุน|เงินสด|ราคา|พนักงาน|ขาย|ซัพพลายเออร์|ฟรีแลนซ์|ค่าจ้าง|งาน|ร้าน|เงิน")

BUSINESS_QUESTIONS = [
    "ร้านกาแฟยอดขายตกช่วงบ่าย ควรทำโปรอะไรดี",
    "จะตั้งราคาคอร์สออนไลน์เท่าไหร่ดี ต้นทุนทำ 20000 บาท",
    "ลูกค้าค้างจ่ายเงิน 3 เดือน จะทวงยังไงไม่ให้เสียลูกค้า",
    "อยากขยายสาขาที่สอง มีเงินเก็บ 500000 ดีไหม",
    "ร้านออนไลน์ขายเสื้อผ้า ยอดไลค์เยอะแต่ไม่มีคนซื้อ ทำไง",
    "จ้างพนักงานเพิ่มหรือใช้ฟรีแลนซ์ดี",
    "ซัพพลายเออร์ขึ้นราคาวัตถุดิบ ร้านควรทำยังไง",
    "อยากให้ธุรกิจเล็กๆ ของตัวเองโตขึ้น เริ่มตรงไหนดี",
]


def _voices(text: str) -> dict:
    r = compose_council(text, footer=False)
    out = {}
    for v in VOICES:
        m = re.search(rf"{v} \S —(.*?)(?=\n\n(?:LYLA|VEGA|PATICCA|TITAN|COSMOS|CIVIL|มติสภา)|\Z)", r, re.S)
        assert m, f"ไม่มีเสียง {v} ใน: {r}"
        out[v] = m.group(1).strip()
    return out


@pytest.mark.parametrize("text", BUSINESS_QUESTIONS)
def test_every_voice_answers_business_in_business_terms(text):
    vs = _voices(text)
    for v, said in vs.items():
        assert not VAGUE.search(said), f"{v} ตอบลอย/แบบธรรมะ: {said}"
    for v in ("PATICCA", "COSMOS", "CIVIL", "VEGA"):
        assert BIZ_WORD.search(vs[v]), f"{v} ไม่ได้พูดเรื่องธุรกิจของเขา: {vs[v]}"


def test_voices_differ_from_each_other():
    vs = _voices("ร้านออนไลน์ขายเสื้อผ้า ยอดไลค์เยอะแต่ไม่มีคนซื้อ ทำไง")
    assert len(set(vs.values())) == len(VOICES)


def test_course_pricing_is_about_price_not_free_courses():
    vs = _voices("จะตั้งราคาคอร์สออนไลน์เท่าไหร่ดี ต้นทุนทำ 20000 บาท")
    whole = " ".join(vs.values())
    assert "เรียนได้ฟรี" not in whole and "Thai MOOC" not in whole
    # จุดคืนทุนคิดจากตัวเลขของเขาเอง: 20,000 ÷ 500 = 40 · 20,000 ÷ 1,000 = 20
    assert "20,000 บาท" in vs["VEGA"] and "ต้องขาย 40 ชิ้น" in vs["VEGA"] and "ต้องขาย 20 ชิ้น" in vs["VEGA"]


def test_unpaid_customer_is_collecting_not_paying_own_debt():
    vs = _voices("ลูกค้าค้างจ่ายเงิน 3 เดือน จะทวงยังไงไม่ให้เสียลูกค้า")
    assert "ใบแจ้งหนี้" in vs["TITAN"]
    assert "ดอกเบี้ยต่อปี" not in " ".join(vs.values())


def test_asked_question_wins_over_background():
    # ถามว่าทำโปรอะไรดี — ตอบเรื่องโปร ไม่ใช่แค่ "หาสาเหตุยอดตกก่อน"
    vs = _voices("ร้านกาแฟยอดขายตกช่วงบ่าย ควรทำโปรอะไรดี")
    assert "โปร" in vs["LYLA"] and "โปร" in vs["TITAN"]


def test_hire_question_compares_both_ways():
    vs = _voices("จ้างพนักงานเพิ่มหรือใช้ฟรีแลนซ์ดี")
    assert "ฟรีแลนซ์" in vs["LYLA"] and "ชั่วโมง" in vs["TITAN"]


def test_branch_expansion_is_not_called_craving():
    vs = _voices("อยากขยายสาขาที่สอง มีเงินเก็บ 500000 ดีไหม")
    assert "ความอยาก" not in vs["PATICCA"] and "กำไร" in vs["PATICCA"]


# ── ความปลอดภัยยังมาก่อนเสียงธุรกิจ ─────────────────────────────────────

def test_business_crisis_is_not_answered_as_business():
    # คนที่บอกว่าอยากตาย ต้องได้คำตอบดูแลใจ ไม่ใช่สภาวิเคราะห์ธุรกิจ
    r = compose_council("ร้านเจ๊ง หนี้ล้นตัว อยากตาย")
    assert "PATICCA" not in r and "ยอดขาย =" not in r


def test_business_scam_offer_still_warned():
    r = compose_council("มีคนชวนลงทุนร้านการันตีกำไร 30% ต่อเดือน")
    assert "หลอกลงทุน" in r


def test_owner_carrying_it_alone_still_offered_support():
    vs = _voices("ร้านขาดทุนทุกเดือน ไม่มีใครช่วยเลย ทำยังไงดี")
    assert "1300" in vs["CIVIL"]


def test_non_business_council_unchanged():
    # เรื่องที่ไม่ใช่ธุรกิจยังใช้เสียงเดิม (CIVIL นับคนในครอบครัว)
    vs = _voices("ลังเลว่าจะย้ายไปอยู่กับแฟนดีไหม แม่ไม่ค่อยเห็นด้วย")
    assert "ลูกค้าประจำ" not in vs["CIVIL"]


# ── ทางที่ใช้ AI: คำสั่งของสภาต้องบอกให้ตอบตรงและไม่ใช้ศัพท์ธรรมะกับเรื่องธุรกิจ ─────────

def test_council_prompt_answers_the_question_first():
    from core.llm_gemini import COUNCIL_SYSTEM
    assert "ตอบสิ่งที่เขาถามก่อน" in COUNCIL_SYSTEM and "ไม่ใช้ศัพท์ธรรมะ" in COUNCIL_SYSTEM
    for voice in ("PATICCA = ต้นเหตุทางธุรกิจ", "COSMOS = 6–12 เดือน", "CIVIL = คนที่ได้รับผลจริง"):
        assert voice in COUNCIL_SYSTEM
    assert "ต้นเหตุคือความอยากได้" in COUNCIL_SYSTEM.split("ใช้ไม่ได้:")[1].split("ใช้ได้:")[0]


def test_council_roles_are_plain_language():
    from AI.council_engine import COUNCIL_MEMBERS
    assert "ภาษาธรรมดา" in COUNCIL_MEMBERS["PATICCA"]
    assert "ทุกสรรพสิ่ง" not in COUNCIL_MEMBERS["COSMOS"] and "ตัวเลข" in COUNCIL_MEMBERS["COSMOS"]
