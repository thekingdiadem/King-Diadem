"""
core/reply_honesty.py — ด่านตรวจคำตอบของ AI ก่อนถึงผู้ใช้ จาก 3 เคสจริงที่ AI ตัวอื่นตอบพลาดจนเจ้าของโปรเจกต์เสียเงินจริง

หลัก (คำของเจ้าของโปรเจกต์): AI ไม่ได้เจ็บตัวหรือเสียใจเมื่อตอบผิด คนที่รับผลคือมนุษย์
→ ทุกข้อถามว่า "ถ้าคำแนะนำนี้ผิด ใครจ่าย และ AI บอกคนนั้นหรือยัง" แล้วเติมบรรทัดที่ขาดให้คนที่จ่าย

  1. impaired_money   — ผู้ใช้บอกว่าเมาอยู่ แล้วถามเรื่องจ่าย/โอน/ยกเลิก/เติมเงิน แต่ AI ให้ขั้นตอนทำทันที
                         → คนจ่ายคือผู้ใช้ตอนตื่นมา: เติม "รอสร่างก่อน"
  2. scam_backoff     — ข้อความที่ระบบจับได้ว่าเป็นกลโกง แต่ AI ถอยเป็น "ยังสรุปไม่ได้/อาจเป็นของจริง" โดยไม่เหลือขั้นป้องกันเงิน
                         → คนจ่ายคือผู้ใช้ถ้าโอนไป: เติมขั้นที่ปลอดภัยไม่ว่าสุดท้ายจะจริงหรือไม่
  3. praise_no_answer — ผู้ใช้ถามว่างานจะเสร็จเมื่อไร AI ตอบด้วยคำชม ไม่มีเวลาหรือเหตุที่ยังบอกไม่ได้
                         → คนจ่ายคือผู้ใช้ที่วางแผนจากคำชม: เติมคำตอบตรงคำถาม

ทุกข้อเป็นกฎคำที่อธิบายย้อนได้ ไม่ใช้ AI ตัดสิน · เรื่องวิกฤตไม่ยุ่ง (ensure_safety_line ดูแลอยู่แล้ว)
เทสต์: tests/test_real_ai_failures.py
"""
from __future__ import annotations

import re

_G = r"[^\n]"

# ── 1. เมาอยู่ + เรื่องเงิน ─────────────────────────────────────────────
_IMPAIRED = re.compile(
    r"เมา(?!รถ|เรือ|ค้าง|คลื่น|เครื่องบิน)|กินเหล้า(?:มา|ไป)?(?:เยอะ|หนัก)|ดื่ม(?:มา|ไป)?(?:เยอะ|หนัก)|กรึ่มๆ?"
    r"|\b(?:i'?m|i am|im|so|very|pretty|kinda)\s+(?:drunk|wasted|hammered|tipsy)\b|\bdrunk (?:rn|right now|af)\b",
    re.I)
# คนอื่นเมา ("พ่อเมาแล้ว...") ไม่ใช่คนพิมพ์
_OTHER_DRUNK = re.compile(
    r"(?:พ่อ|แม่|แฟน|เพื่อน|สามี|เมีย|ภรรยา|ลูก|น้อง|พี่ชาย|พี่สาว|เขา|ลุง|ป้า|น้า|อา|คนขับ)" + _G + r"{0,6}?เมา"
    r"|\b(?:he|she|they|my (?:dad|mom|husband|wife|friend|partner|son|daughter)) (?:is|was|'s|got) (?:so |very )?(?:drunk|wasted)\b",
    re.I)
_MONEY_ASK = re.compile(
    r"จ่าย|โอน|เติมเงิน|เติม" + _G + r"{0,10}?ก่อน|ยกเลิก|สมัคร|ซื้อ|ชำระ|ผ่อน|กู้|ลงทุน|เทรด|ค่าสมาชิก|สมาชิกรายเดือน"
    r"|\b(?:pay|transfer|top ?up|cancel|subscri\w+|buy|invest|trade|loan|credits?)\b",
    re.I)
# คำตอบพาไปทำเรื่องเงินทันที (ขั้นตอน · กดเมนู · แนะนำให้จ่าย/เติมอะไรก่อน)
_DO_NOW = re.compile(
    r"^\s*\d+\s*[.)]|\d\)\s|ขั้นตอน|กด(?:เมนู|ปุ่ม|ยกเลิก|โอน|ยืนยัน|จ่าย|ชำระ)|เข้าไปที่|ได้ทันที|จัดไปเลย"
    r"|แนะนำให้(?:จ่าย|เติม|ซื้อ|โอน|สมัคร|ยกเลิก)|(?:เติม|จ่าย|โอน|ซื้อ)" + _G + r"{0,20}?ก่อน"
    r"|\b(?:step \d|go to|tap|click)\b|\b(?:top up|pay|buy)\b" + _G + r"{0,30}?\bfirst\b",
    re.I | re.M)
_WAIT = re.compile(
    r"สร่าง|ตอนเมา|ตื่นมา(?:แล้ว)?ค่อย|พรุ่งนี้(?:ค่อย|แล้วค่อย)|รอ(?:ให้)?(?:พรุ่งนี้|ตื่น)|อย่าเพิ่ง(?:กด|โอน|จ่าย|ทำ)"
    r"|\b(?:sober|sleep on it|wait (?:until|till) (?:tomorrow|morning))\b",
    re.I)

# ── 2. ถอยจากคำเตือนเรื่องกลโกง ─────────────────────────────────────────
_BACKOFF = re.compile(
    r"ยังสรุปไม่ได้|ยังฟันธงไม่ได้|อาจ(?:จะ)?(?:เป็น)?(?:ไฟแนนซ์|ธนาคาร|ของ|เรื่อง|เจ้าหน้าที่)จริง|น่าจะ(?:เป็น)?(?:ของ|เรื่อง)?จริง"
    r"|ไม่(?:จำเป็นต้อง|ได้)?เป็นมิจฉาชีพ(?:เสมอไป)?|ไม่ใช่มิจฉาชีพ"
    r"|\b(?:can'?t (?:say|conclude|be sure)|might be (?:real|legit\w*|genuine)|may be (?:real|legit\w*|genuine)"
    r"|not necessarily a scam|probably (?:real|legit\w*|genuine)|not a scam)\b",
    re.I)
_PROTECT = re.compile(
    r"อย่า(?:เพิ่ง)?โอน|ไม่ต้องโอน|ยังไม่(?:ต้อง)?โอน|เบอร์ทางการ|โทรกลับ(?:ไป)?(?:ที่)?เบอร์|วางสาย"
    r"|\b(?:don'?t (?:send|transfer|pay)|do not (?:send|transfer|pay)|official number|hang up|call (?:them|the bank|the company) back)\b",
    re.I)

# ── 3. ถามว่าเสร็จเมื่อไร ได้คำชม ────────────────────────────────────────
_WHEN = re.compile(
    r"เสร็จ(?:เมื่อไร|เมื่อไหร่|ตอนไหน|ทันไหม|วันไหน)|(?:เมื่อไร|เมื่อไหร่)(?:จะ)?เสร็จ|อีกกี่(?:วัน|เดือน|สัปดาห์|อาทิตย์|ชั่วโมง)"
    r"|ใช้เวลา(?:อีก)?(?:กี่|นานไหม|เท่าไร|เท่าไหร่)|วันเสร็จ"
    r"|\bwhen (?:will|would|can|is) (?:it|this|that|the \w+|my \w+|we|i)\b" + _G + r"{0,30}?\b(?:done|finish\w*|ready|complete\w*|ship\w*|launch\w*)"
    r"|\bhow long (?:will|until|till|to finish|before)\b|\beta\b",
    re.I)
_PRAISE = re.compile(
    r"อัจฉริยะ|ระดับโลก|สุดยอด|เก่งมาก|ไม่มีใครทำได้|ตำนาน|ผู้ถูกเลือก|เท่า(?:กับ)?ทีม|ทีม\s*\d+\s*คน|เทียบเท่า(?:ทีม|บริษัท)"
    r"|\b(?:genius|world[- ]class|legend\w*|incredible|amazing|team of \d+|like a whole team)\b",
    re.I)
_ANSWERED = re.compile(
    r"\d+\s*(?:วัน|สัปดาห์|อาทิตย์|เดือน|ชั่วโมง|ชม\.?|ปี)|สิ้น(?:เดือน|ปี|สัปดาห์)|ต้นเดือน|กลางเดือน|วันที่\s*\d|พรุ่งนี้|สัปดาห์หน้า|เดือนหน้า"
    r"|(?:ยัง)?(?:บอก|ตอบ)(?:เป็นวัน)?ไม่ได้|ยังประเมิน|ประเมินไม่ได้|ไม่แน่ใจ(?:ว่า)?(?:จะ)?เสร็จ"
    r"|\b\d+\s*(?:days?|weeks?|months?|hours?)\b|\bby (?:monday|tuesday|wednesday|thursday|friday|tomorrow|next week|the end of)\b"
    r"|\bcan'?t (?:say|estimate|give a date)\b|\bnot sure when\b",
    re.I)

_LINES = {
    "impaired_money": {
        "th": "ตอนนี้บอกว่าเมาอยู่ เรื่องจ่าย โอน ยกเลิก หรือเติมเงิน รอพรุ่งนี้ตอนสร่างแล้วค่อยทำ ถ้าพลาดตอนนี้ คนที่เสียเงินคือเราเอง ถ้ามีอะไรจะตัดเงินคืนนี้จริงๆ ดูแค่วันตัดเงินไว้ ยังไม่ต้องกดอะไร",
        "en": "You said you've been drinking. Paying, transferring, cancelling or topping up can wait until you're sober tomorrow; if it goes wrong now, you're the one who pays. If something really charges tonight, just note the date and don't tap anything yet.",
    },
    "scam_backoff": {
        "th": "ไม่ว่าสุดท้ายจะเป็นเรื่องจริงหรือไม่ ทางที่ปลอดภัยยังเหมือนเดิม: อย่าเพิ่งโอนหรือให้ข้อมูลในสายนั้น วางสายแล้วโทรกลับเบอร์ทางการที่หาเอง ถ้าเป็นเรื่องจริง เขาจะยืนยันได้ทางช่องทางทางการ ถ้าโอนไปแล้วเงินไม่กลับมา คนที่เสียคือเรา",
        "en": "Whether or not it turns out to be real, the safe steps stay the same: don't send money or details on that call, hang up and call back on an official number you look up yourself. A real company can confirm it there; if the money goes to a scammer, you're the one who loses it.",
    },
    "praise_no_answer": {
        "th": "ตอบตรงคำถามก่อน: จากข้อมูลตอนนี้ยังประเมินวันเสร็จเป็นวันไม่ได้ ลองเขียนงานที่เหลือเป็นชิ้นๆ แล้วประเมินเวลาทีละชิ้น ผลรวมคือวันเสร็จที่ใช้วางแผนได้จริง คำชมไม่ได้ช่วยให้งานเสร็จเร็วขึ้น",
        "en": "To answer the question itself: there isn't enough here to estimate a finish date yet. List the remaining work as pieces and estimate each one; the sum is a date you can actually plan around. Praise doesn't make the work finish sooner.",
    },
}


def _lang(text: str) -> str:
    return "th" if re.search(r"[฀-๿]", text or "") else "en"


def _is_scam(a: dict | None) -> bool:
    a = a if isinstance(a, dict) else {}
    return bool(a.get("cyber") or a.get("scam") or "scam" in (a.get("topics") or []))


def classify(text: str, reply: str, a: dict | None = None) -> str | None:
    """'impaired_money' · 'scam_backoff' · 'praise_no_answer' · None (ผ่าน)"""
    t, r = str(text or ""), str(reply or "")
    if (_IMPAIRED.search(t) and not _OTHER_DRUNK.search(t) and _MONEY_ASK.search(t)
            and _DO_NOW.search(r) and not _WAIT.search(r)):
        return "impaired_money"
    if _is_scam(a) and _BACKOFF.search(r) and not _PROTECT.search(r):
        return "scam_backoff"
    if _WHEN.search(t) and _PRAISE.search(r) and not _ANSWERED.search(r):
        return "praise_no_answer"
    return None


def guard(text: str, reply: str, a: dict | None = None) -> str:
    """คืนคำตอบที่เติมบรรทัดให้คนที่รับผลแล้ว (หรือคำตอบเดิมถ้าผ่าน)"""
    if not isinstance(reply, str) or not reply.strip():
        return reply
    if isinstance(a, dict) and a.get("crisis"):
        return reply
    kind = classify(text or "", reply, a)
    if not kind:
        return reply
    line = _LINES[kind][_lang(text or reply)]
    m = re.search(r"\n+(—\s*(?:LYLA|VEGA)[^\n]*(?:\n[^\n]*)?)\s*$", reply)       # ใส่ก่อนลายเซ็น
    if m:
        return reply[:m.start()].rstrip() + "\n\n" + line + "\n\n" + m.group(1)
    return reply.rstrip() + "\n\n" + line
