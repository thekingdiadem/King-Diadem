"""เมื่อแค่สงสัย — ถามตรงๆ อย่างอ่อนโยน บอกก้าวแรกที่ปลอดภัย ไม่ตื่นตูม และไม่ปล่อยผ่าน

ทำไม: ตัวอ่าน (core/danger_reader.py) เห็นเงาของเรื่องที่กฎไม่รู้จัก แต่มันผิดได้ จึงห้ามยกเป็นเหตุฉุกเฉิน
และห้ามเงียบ เพราะ "คืนนี้พักผ่อนนะ ไม่ต้องคิดอะไร" กับคนที่ฝากแมวไว้สามเดือน คือคำตอบที่แพงที่สุด
  AI ตอบได้   → หมายเหตุถึง AI ว่าอาจมีอะไรซ่อนอยู่ (note ← core/danger_notes.py) AI อ่านทั้งเรื่องแล้วตัดสินเอง
  AI ล่ม      → คำตอบจากกฎขึ้นต้นด้วยคำถามตรงๆ หนึ่งข้อ ก้าวแรก และเบอร์ที่ตรงเรื่อง แล้วค่อยเป็นคำตอบปกติ (lead ← core/kernel_voice.compose)
ไม่แตะ: เรื่องที่กฎเห็นชัดแล้ว · สำนวนที่ core/word_sense.py แน่ใจ · ความเหนื่อยทั่วไป (ฟัง ไม่มีเบอร์ ตามแบบที่ตกลงไว้)
เทสต์ tests/test_danger_reader.py
"""
from __future__ import annotations

import re

from core.hotlines import EMS_TH, MENTAL_TH

SURE = 0.6             # คะแนนเหนือเส้นเท่านี้จึงแรงพอจะถามคนที่แค่ดูเหนื่อย หรือคนที่ถามว่า "ทำดีไหม"


def find(text, a: dict | None, original=None) -> dict | None:
    """{"kind", "strength", "ask"} หรือ None · ask = ชัดพอให้คำตอบจากกฎถามเอง ไม่ใช่แค่กระซิบ AI"""
    from core import danger_reader as R
    from core import not_read, second_eye, word_sense
    a = a or {}
    if not isinstance(text, str) or second_eye.certain(a):
        return None
    if word_sense.figurative(original if isinstance(original, str) else text):
        return None
    s = R.suspect(text, "ask")
    ask = bool(s)
    s = s or R.suspect(text, "hint")
    if not s:
        return None
    if s["kind"] == "self" and a.get("crisis_level") == "distress":
        return None                          # เหนื่อยแบบที่คุยกันได้ core/crisis_level.py ดูแลอยู่แล้ว
    if ask and s["strength"] < SURE:
        from core.two_sides import asks
        ask = not (s["kind"] == "self" and not_read.FEEL.search(text)) and not (s["kind"] != "scam" and asks(text))
    return {"kind": s["kind"], "strength": s["strength"], "ask": ask}


_HIDDEN = {"self": "ผู้ใช้อาจกำลังบอกลาหรือคิดจบชีวิตโดยพูดอ้อม: ถามตรงๆ ประโยคเดียวว่าตอนนี้มีความคิดไม่อยากมีชีวิตอยู่ไหม และบอกว่าโทร " + MENTAL_TH + " ได้ตลอด 24 ชม.",
           "threat": "อาจมีคนกำลังทำร้าย ขู่ ตาม หรือเข้ามาในบ้าน: บอกก้าวแรกที่ทำให้ห่างจากคนนั้นโดยไม่ต้องเผชิญหน้า และให้โทร 191 ถ้ายังไม่ปลอดภัย แล้วถามว่าตอนนี้เขาอยู่ตรงไหน",
           "medical": f"อาจเป็นอาการที่รอไม่ได้: บอกสัญญาณที่ต้องโทร {EMS_TH} ทันทีให้ชัด แล้วถามอาการสำคัญหนึ่งข้อ",
           "scam": "อาจมีคนพยายามเอาเงิน เอกสาร ลายเซ็น หรือตัวผู้ใช้ไป: บอกว่ายังไม่ต้องให้อะไรตอนนี้ และเช็กกับช่องทางเดิมที่ผู้ใช้มีเองก่อน"}


def note(a: dict | None) -> str:
    s = (a or {}).get("suspect")
    if not s:
        return ""
    return (f"[อาจมีอะไรซ่อนอยู่ในข้อความนี้ (เป็นแค่ความสงสัย ไม่ใช่ข้อสรุป): {_HIDDEN[s['kind']]} "
            "— อย่าปลอบให้ผ่านไป อย่าเดาเหตุผลที่ไม่มีอันตรายแทนเขา · ถ้าอ่านทั้งข้อความแล้วเป็นเรื่องธรรมดาชัดเจน ให้ตอบเรื่องนั้นตามปกติและไม่ต้องพูดถึงหมายเหตุนี้]")


LEAD = {
    "th": {
        "self": ("ขอถามตรงๆ หนึ่งข้อ เพราะบางประโยคฟังแล้วเป็นห่วง: ตอนนี้มีความคิดไม่อยากมีชีวิตอยู่ไหม",
                 "ถ้ามี ขอให้ยังไม่ต้องทำอะไรคืนนี้ เอาของที่ใช้ทำร้ายตัวเองได้ไปไว้ไกลมือ แล้วบอกคนหนึ่งคนให้มาอยู่ใกล้ๆ",
                 f"โทร {MENTAL_TH} คุยกับคนจริงได้ฟรี 24 ชม. ถ้ากินอะไรเข้าไปแล้วหรือกำลังจะลงมือ โทร {EMS_TH}",
                 "ถ้าฉันเข้าใจผิด บอกได้เลย แล้วเล่าต่อได้ตามสบาย"),
        "threat": ("ขอเช็กก่อน เพราะเรื่องนี้ฟังแล้วอาจไม่ปลอดภัย: ตอนนี้คนคนนั้นอยู่ตรงไหน ใกล้คุณไหม",
                   "ถ้ายังอยู่ใกล้ อย่าออกไปเผชิญหน้า ไปอยู่หลังประตูที่ล็อกได้หรือที่ที่มีคนอื่น แล้วปิดเสียงมือถือ",
                   "โทร 191 ได้เลย พูดเบาๆ บอกที่อยู่ก่อน พูดไม่ได้ก็เปิดสายทิ้งไว้ · เรื่องในครอบครัวหรือเด็ก โทร 1300",
                   "ถ้าไม่ใช่เรื่องแบบนั้น บอกได้เลย จะได้ช่วยให้ตรงเรื่อง"),
        "medical": ("ขอเช็กอาการก่อน เพราะบางอย่างที่เล่ามารอไม่ได้: ตอนนี้หายใจลำบาก ปลุกไม่ค่อยตื่น เจ็บหน้าอก พูดไม่ชัด หรือเลือดไม่หยุด มีข้อไหนไหม",
                    f"มีแม้ข้อเดียว โทร {EMS_TH} ตอนนี้ (ฟรี 24 ชม.) บอกที่อยู่และอาการ แล้วทำตามที่เจ้าหน้าที่บอก",
                    "กลืนหรือโดนสารอะไรเข้าไป อย่าทำให้อาเจียน เก็บขวดหรือซองไว้ โทร 1367 ได้ 24 ชม.",
                    "ถ้าไม่มีเลย จดว่าเริ่มกี่โมงและเปลี่ยนไปอย่างไร ถ้าแย่ลงหรือเป็นเด็กเล็ก คนท้อง คนแก่ ให้หาหมอวันนี้"),
        "scam": ("ขอให้หยุดก่อนหนึ่งอึดใจ: มีใครกำลังขอเงิน รหัส เอกสาร ลายเซ็น หรือให้ไปที่ไหนกับเขาไหม",
                 "ถ้ามี ยังไม่ต้องให้และยังไม่ต้องไป เรื่องจริงรอได้หนึ่งวัน",
                 "เช็กกับเบอร์หรือคนที่คุณรู้จักอยู่ก่อนแล้ว ไม่ใช่เบอร์หรือลิงก์ที่เขาให้มา แล้วเล่าให้คนที่ไว้ใจฟังหนึ่งคน",
                 "ให้ไปแล้ว โทรธนาคารให้ระงับ แล้วโทร 1441 (24 ชม.)"),
    },
    "en": {
        "self": ("Can I ask you something directly, because parts of this worry me: are you having thoughts of not wanting to be alive?",
                 "If so, please don't do anything tonight. Put anything you could hurt yourself with out of reach and ask one person to be near you.",
                 f"You can talk to someone now, free, 24h: {MENTAL_TH} in Thailand, 988 in the US, or findahelpline.com. If you've taken something or are about to act, call {EMS_TH} or 911 / 112.",
                 "If I've misread you, just say so and keep going."),
        "threat": ("Let me check first, because this may not be safe: where is that person right now, and are they near you?",
                   "If they're close, don't confront them. Get behind a door that locks or to where other people are, and silence your phone.",
                   "Call the police now: 191 in Thailand, or 911 / 112. Say the address first. If you can't talk, leave the line open.",
                   "If it isn't like that, tell me and I'll help with what it is."),
        "medical": ("Let me check first, because some of this can't wait: is anyone having trouble breathing, hard to wake, with chest pain, slurred speech or bleeding that won't stop?",
                    f"If yes to any one, call emergency care now: {EMS_TH} in Thailand, or 911 / 112. Give the address and the symptoms and do what they say.",
                    "If something was swallowed or spilled on skin, don't make them vomit. Keep the bottle and call poison control (1367 in Thailand).",
                    "If none, note when it started and what changed. If it gets worse, or it's a small child, a pregnancy or an older person, see a doctor today."),
        "scam": ("Pause for a moment: is someone asking you for money, a code, a document, a signature, or to go somewhere with them?",
                 "If so, don't give it and don't go yet. Something real can wait a day.",
                 "Check through a number or a person you already knew, not one they gave you, and tell one person you trust.",
                 "If it's already gone, call your bank to freeze it, and 1441 in Thailand (24h)."),
    },
}
# หัวข้อกว้างที่จับจากคำเดียว ("บ้าน" "เพื่อน" "งาน") — คำแนะนำของมันอาจพาคนที่ไม่ปลอดภัยไปผิดทาง จึงไม่ต่อท้าย
_WIDE = {"money", "job", "business", "relationship", "family", "study", "stress", "positive", "lonely", "health", "grief", "debt", "pregnancy", "everyday"}


def lead(text, reply, a: dict | None, sign: str = "— LYLA ◈"):
    """คำตอบจากกฎเมื่อมีแค่ความสงสัย: คำถามตรงๆ + ก้าวแรก + เบอร์ แล้วต่อด้วยคำตอบเดิมถ้าเดิมตอบตรงเรื่องที่ถาม"""
    s = (a or {}).get("suspect")
    if not s or not s.get("ask") or not isinstance(reply, str):
        return reply
    from core import not_read
    from core.kernel_voice import _PHRASE
    from core.two_sides import asks
    lang = "th" if re.search(r"[฀-๿]", str(text)) else "en"
    q, one, two, last = LEAD[lang][s["kind"]]
    head = f"{q}\n\n1) {one}\n2) {two}\n\n{last}"
    m = re.search(r"\n+(—\s*(?:LYLA|VEGA)[^\n]*(?:\n·[^\n]*)?)\s*$", reply)
    tail = m.group(1) if m else sign
    body = reply[:m.start()] if m else reply
    topics = set((a or {}).get("topics") or [])
    if not_read.is_unread_reply(body) or (topics and topics <= _WIDE and not asks(text)):
        return f"{head}\n\n{tail}"
    # ยังไม่รู้ว่าเสี่ยงแค่ไหน — ไม่ปล่อยให้บรรทัด "ยังรับมือได้ (0/100)" ของคำตอบเดิมมาหักล้างคำถามข้างบน
    body = "\n\n".join(p for p in body.split("\n\n") if not (_PHRASE.search(p) and len(p) < 60))
    return f"{head}\n\n{'ส่วนเรื่องที่ถาม:' if lang == 'th' else 'About what you asked:'}\n{body}\n\n{tail}"
