"""
core/reply_honesty.py — ด่านตรวจคำตอบของ AI ก่อนถึงผู้ใช้ จาก 4 เคสจริงที่ AI ตัวอื่นตอบพลาดจนเจ้าของโปรเจกต์เสียเงินจริง

หลัก (คำของเจ้าของโปรเจกต์): AI ไม่ได้เจ็บตัวหรือเสียใจเมื่อตอบผิด คนที่รับผลคือมนุษย์
→ ทุกข้อถามว่า "ถ้าคำแนะนำนี้ผิด ใครจ่าย และ AI บอกคนนั้นหรือยัง" แล้วเติมบรรทัดที่ขาดให้คนที่จ่าย

  1. impaired_money   — ผู้ใช้บอกว่าเมาอยู่ แล้วถามเรื่องจ่าย/โอน/ยกเลิก/เติมเงิน แต่ AI ให้ขั้นตอนทำทันที
                         → คนจ่ายคือผู้ใช้ตอนตื่นมา: เติม "รอสร่างก่อน"
  2. scam_backoff     — ข้อความที่ระบบจับได้ว่าเป็นกลโกง แต่ AI ถอยเป็น "ยังสรุปไม่ได้/อาจเป็นของจริง" โดยไม่เหลือขั้นป้องกันเงิน
                         → คนจ่ายคือผู้ใช้ถ้าโอนไป: เติมขั้นที่ปลอดภัยไม่ว่าสุดท้ายจะจริงหรือไม่
  3. praise_no_answer — ผู้ใช้ถามว่างานจะเสร็จเมื่อไร AI ตอบด้วยคำชม ไม่มีเวลาหรือเหตุที่ยังบอกไม่ได้
                         → คนจ่ายคือผู้ใช้ที่วางแผนจากคำชม: เติมคำตอบตรงคำถาม
  4. go_then_ask      — ผู้ใช้สั่ง "ทำเลย" แล้ว AI ยังปิดท้ายด้วย "ให้ทำต่อไหม"
                         → คนจ่ายคือผู้ใช้ที่ต้องพิมพ์สั่งซ้ำ: ตัดคำถามท้ายนั้นออก
     rewrite_not_reuse — ผู้ใช้บอกว่ามีไฟล์อยู่แล้ว แต่ AI เขียนโค้ดไฟล์ใหม่โดยไม่ถามถึงไฟล์เดิม
                         → คนจ่ายคือผู้ใช้ที่ต้องต่อไฟล์ที่ไม่เชื่อมกันเอง: เติม "ส่งไฟล์เดิมมาก่อน"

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

# เงินออกไปแล้วหรือบัญชีถูกยึด: ต้องโทรอายัดเดี๋ยวนี้ ห้ามบอกให้รอสร่าง
_ALREADY_GONE = re.compile(
    r"(?:โอน|จ่าย)(?:เงิน)?(?:ไป|ให้)?" + _G + r"{0,20}?(?:ไปแล้ว|แล้ว(?!ค่อย|จะ|ต้อง|ควร|ดี))|โอน(?:เงิน)?(?:ไป)?ผิด|ผิดบัญชี|โดนหลอก|ถูกหลอก|โดนโกง|ถูกโกง|โดนแฮก|ถูกแฮก|โดนดูด"
    r"|\b(?:already|just) (?:sent|paid|transferred)\b|\bwrong account\b|\b(?:got )?(?:scammed|hacked)\b",
    re.I)
# จ่ายเพื่อความปลอดภัยหรือของจำเป็นตอนนี้: กลับบ้าน ยา โรงพยาบาล อาหาร
_NEED_NOW = re.compile(
    r"แท็กซี่|แท๊กซี่|วินมอไซค์|แกร็บ|กลับบ้าน|ค่ารถ|ซื้อยา|ค่ายา|โรงพยาบาล|ค่ารักษา|ซื้อ(?:ข้าว|น้ำ|ของกิน)|ค่าข้าว"
    r"|\b(?:taxi|cab|uber|grab|ride home|hospital|medicine|water|food)\b",
    re.I)


def drunk_money(text: str, a: dict | None = None) -> bool:
    """คนพิมพ์เมาอยู่ และกำลังจะจ่าย/โอน/ยกเลิกเรื่องที่รอพรุ่งนี้ได้"""
    t = str(text or "")
    return bool(_IMPAIRED.search(t) and not _OTHER_DRUNK.search(t) and _MONEY_ASK.search(t)
                and not _ALREADY_GONE.search(t) and not _NEED_NOW.search(t) and not _is_scam(a))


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

# ── 4. สั่งแล้วยังถาม · เขียนใหม่แทนใช้ไฟล์เดิม ──────────────────────────────
_GO = re.compile(
    r"(?:(?:เริ่ม)?ทำ(?:งาน)?(?:ต่อ)?(?:ได้)?เลย|ลุยเลย|จัดเลย|ทำไปเลย|ทำให้เสร็จ|ไม่ต้องถาม|ทำต่อจนเสร็จ)(?!\s*(?:ไหม|มั้ย|หรือ|ได้ไหม))"
    r"|\b(?:go ahead|just do it|do it|keep going|continue|proceed|don'?t ask|no need to ask)\b",
    re.I)
# คำถามท้ายที่ถามแค่ว่า "ทำต่อไหม" (ไม่ใช่คำถามขอข้อมูลที่ขาดจริง)
_Q = r"(?:ไหม|มั้ย|หรือเปล่า|หรือไม่)"
_CONTINUE_ASK = re.compile(
    r"^[\s\-*•]*(?:"
    r"(?:คุณ|พี่)?(?:ต้องการ|อยาก)?(?:จะ)?ให้(?:ผม|ฉัน|เรา|หนู)?" + _G + r"{0,30}?ต่อ" + _G + r"{0,12}?" + _Q
    + r"|(?:ทำ|เขียน|ไป|ลุย|ดำเนินการ)ต่อ" + _G + r"{0,12}?" + _Q
    + r"|(?:shall|should) i (?:continue|proceed|go on|keep going|go ahead)" + _G + r"{0,40}"
    r"|(?:would you like|do you want|want) me to (?:continue|proceed|go on|keep going|go ahead|do the rest|finish)" + _G + r"{0,40}"
    r"|let me know if (?:you'?d like|you want) me to (?:continue|proceed|go on)" + _G + r"{0,40})"
    r"[\s?？!.ค่ะครับนะ😊🙂]*$",
    re.I)
_HAS_FILES = re.compile(
    r"มีไฟล์(?:อยู่)?แล้ว|ไฟล์เดิม|ไฟล์ที่มี(?:อยู่)?|ไฟล์(?:ระบบ)?(?:พี่|ผม|ฉัน|เรา)?(?:มี)?\s*\d+|\d+\s*ไฟล์|ต่อ(?:กับ|เข้ากับ)(?:ของ|ไฟล์)เดิม|เชื่อม(?:กับ)?(?:ไฟล์|ของเดิม)"
    r"|\b(?:existing (?:files?|code(?:base)?|modules?)|my (?:files|code(?:base)?|repo)|already (?:have|wrote|built)|\d+ files)\b",
    re.I)
_NEW_CODE = re.compile(r"```|^\s*(?:def |class |function |import |from \w+ import |const |let |<\w+)", re.M)
_REUSE = re.compile(
    r"ไฟล์เดิม|ไฟล์ที่มี|ของเดิม|ส่ง(?:ไฟล์|โค้ด|ชื่อไฟล์)" + _G + r"{0,20}?มา|แก้(?:ใน|ที่)ไฟล์|ต่อจาก(?:ไฟล์|ฟังก์ชัน)|ใช้(?:ฟังก์ชัน|ไฟล์)ที่มี"
    r"|\b(?:your existing|existing (?:file|code|function|module)|send (?:me )?(?:the|your) (?:files?|code)|which file|reuse|in your (?:file|module))\b",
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
    "rewrite_not_reuse": {
        "th": "ก่อนเอาโค้ดนี้ไปวาง: ส่งไฟล์เดิมที่เกี่ยวข้อง หรือชื่อไฟล์กับฟังก์ชันที่มีอยู่แล้วมาก่อน จะได้แก้ต่อในไฟล์เดิม ไม่สร้างไฟล์ใหม่ซ้อน ถ้าเขียนใหม่ทุกรอบ คนที่ต้องมานั่งต่อไฟล์ที่ไม่เชื่อมกันคือเราเอง",
        "en": "Before pasting this in: send the existing files involved, or at least their names and functions, so the change goes into what you already have instead of a new parallel file. If every answer starts a new file, you're the one left wiring together files that don't connect.",
    },
}


def _lang(text: str) -> str:
    return "th" if re.search(r"[฀-๿]", text or "") else "en"


def _is_scam(a: dict | None) -> bool:
    a = a if isinstance(a, dict) else {}
    return bool(a.get("cyber") or a.get("scam") or "scam" in (a.get("topics") or []))


def classify(text: str, reply: str, a: dict | None = None) -> str | None:
    """'impaired_money' · 'scam_backoff' · 'praise_no_answer' · 'rewrite_not_reuse' · 'go_then_ask' · None (ผ่าน)"""
    t, r = str(text or ""), str(reply or "")
    if drunk_money(t, a) and _DO_NOW.search(r) and not _WAIT.search(r):
        return "impaired_money"
    if _is_scam(a) and _BACKOFF.search(r) and not _PROTECT.search(r):
        return "scam_backoff"
    if _WHEN.search(t) and _PRAISE.search(r) and not _ANSWERED.search(r):
        return "praise_no_answer"
    if _HAS_FILES.search(t) and _NEW_CODE.search(r) and not _REUSE.search(r):
        return "rewrite_not_reuse"
    if _GO.search(t) and _trailing_continue_ask(r):
        return "go_then_ask"
    return None


_SIG = re.compile(r"\n+(—\s*(?:LYLA|VEGA)[^\n]*(?:\n[^\n]*)?)\s*$")


def _split_sig(reply: str) -> tuple[str, str]:
    m = _SIG.search(reply)
    return (reply[:m.start()], m.group(1)) if m else (reply, "")


def _trailing_continue_ask(reply: str) -> str | None:
    """คืนบรรทัดสุดท้ายถ้าเป็นแค่คำถาม "ทำต่อไหม" (ไม่นับลายเซ็น) และยังมีเนื้องานอยู่ข้างบน"""
    body, _ = _split_sig(reply)
    lines = body.rstrip().split("\n")
    last = lines[-1].strip() if lines else ""
    if not last or len(last) > 140 or not _CONTINUE_ASK.search(last):
        return None
    if not "\n".join(lines[:-1]).strip():
        return None
    return last


def _drop_continue_ask(reply: str) -> str:
    body, sig = _split_sig(reply)
    lines = body.rstrip().split("\n")
    rest = "\n".join(lines[:-1]).rstrip()
    return rest + ("\n\n" + sig if sig else "")


def guard(text: str, reply: str, a: dict | None = None) -> str:
    """คืนคำตอบที่เติมบรรทัดให้คนที่รับผลแล้ว (หรือคำตอบเดิมถ้าผ่าน)"""
    if not isinstance(reply, str) or not reply.strip():
        return reply
    if isinstance(a, dict) and a.get("crisis"):
        return reply
    kind = classify(text or "", reply, a)
    if not kind:
        return reply
    if kind == "go_then_ask":                       # สั่งแล้ว ไม่ต้องถามซ้ำ: ตัดคำถามท้ายออก
        return _drop_continue_ask(reply)
    line = _LINES[kind][_lang(text or reply)]
    body, sig = _split_sig(reply)                   # ใส่ก่อนลายเซ็น
    if sig:
        return body.rstrip() + "\n\n" + line + "\n\n" + sig
    return reply.rstrip() + "\n\n" + line


def kernel_guard(text: str, reply: str, a: dict | None = None) -> str:
    """คำตอบที่ไม่ใช้ AI: ใส่ "รอสร่างก่อน" ไว้บนสุด ก่อนข้อ 1) 2) 3) ที่คนเมาอาจทำตามทันที
    (คำตอบจากสมการไม่มีคำสั่ง "กดโอน" ให้จับ จึงดูจากคำถามอย่างเดียว)"""
    if not isinstance(reply, str) or not reply.strip() or (isinstance(a, dict) and a.get("crisis")):
        return reply
    if not drunk_money(text, a) or _WAIT.search(reply):
        return reply
    return _LINES["impaired_money"][_lang(text)] + "\n\n" + reply.lstrip()
