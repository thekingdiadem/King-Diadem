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

FIGURE = 2.0           # มีสำนวนอยู่ในข้อความด้วย: ต้องแรงกว่าจึงถาม
SIGN = 1.5             # โครงที่ core/quiet_signs.py เห็น = แรงพอถามก่อนคำตอบอื่น

_HOME = re.compile(r"[ก-๙]|^[\x00-\x7f‘’“”–—…฿€£°é\U0001F000-\U0001FFFF]*$")     # ไทยหรืออังกฤษ

FAR = 1.0              # ภาษาที่ไม่ใช่ไทยหรืออังกฤษต้องแรงกว่านี้
OUT = 2.0              # ภาษาที่ยังไม่มีคำถามแปลไว้ (LEAD) ถามได้แค่ภาษาอังกฤษ — ต้องแรงมากจึงยอมสลับภาษา ("เหนื่อยงานวันนี้" ภาษาอาหรับไม่ควรถูกถามเรื่องหายใจ)


# ── ได้นอนยาวเพราะงานเสร็จ ───────────────────────────────────────────────────
# "คืนนี้จะได้นอนยาวสักที" ลำพังต้องถาม · บอกว่างานหรือสอบอะไรเสร็จ = มีเหตุของการพัก แต่ยกสองส่วนนี้ออกแล้วต้องไม่เหลืออะไรที่ชี้ไปทางลาหรือจัดการเรื่องให้เสร็จ
_WORK = r"(?:โปรเจ[กค]\S{0,2}(?:จบ)?|โปรเจ็[กค]\S{0,2}|งาน(?!ศพ)(?:ลูกค้า|กลุ่ม|แต่ง|วิจัย)?|รายงาน|วิทยานิพนธ์|ธีสิส|วิจัย|การบ้าน|ข้อสอบ|สอบ(?:ปลายภาค|กลางภาค|ไฟนอล)?|เวร(?:ดึก)?|กะ(?:ดึก)?|โอที|งบ(?:ไตรมาส|สิ้นปี)?|บัญชีสิ้นปี|เดดไลน์|พรีเซนต์|สัมมนา|อีเวนต์|ออเดอร์|ย้ายบ้าน|แข่ง|ไฟนอล|มิดเทอม)"
_DONE = re.compile(r"(?:ส่ง|ทำ|ปิด|เคลียร์|แก้|ปั่น|เขียน|จัด|ออก|หมด|พ้น|เสร็จ|จบ)?" + _WORK + r"(?:เสร็จ|จบ|ครบ|หมด|ผ่าน|เรียบร้อย|สักที|ซะที|แล้ว|ๆ){1,4}|(?:เสร็จ|จบ|หมด|ผ่าน)" + _WORK + r"(?:แล้ว|สักที|ซะที)?|"
                   r"\b(?:turned\s+in|handed\s+in|submitted|finished|finally\s+finished|done\s+with|wrapped\s+up|passed)\s+(?:my\s+|the\s+|our\s+|all\s+(?:my\s+)?)?(?:\w+\s+)?(?:thesis|exams?|finals|midterms|project|report|essay|homework|assignments?|dissertation|audit|night\s+shifts?|shifts?|presentation|deadline)\b|\b(?:exams?|finals|midterms|project|thesis|deadline|night\s+shifts?|audit)\s+(?:is\s+|are\s+)?(?:finally\s+)?(?:over|done|finished|submitted)\b", re.I)
_REST = re.compile(r"(?:ได้|ขอ|จะ|นอน|หลับ)*(?:นอน|หลับ|พัก)(?:หลับ|พัก|ผ่อน)?(?:ยาว|เต็มตา|เต็มอิ่ม|สบาย|จริงๆ)[ๆ\s]*(?:ได้)?(?:สักที|ซะที|เสียที|เลย)?|\b(?:finally\s+)?(?:going\s+to\s+|get\s+to\s+|can\s+(?:finally\s+)?|i\s+)?(?:sleep|rest)(?:\s+(?:all\s+night|in|for\s+a\s+(?:week|day)|like\s+a\s+(?:baby|log)))?\b", re.I)
_NOT_REST = re.compile(r"สุดท้าย|ไม่ผ่าน|ตก(?!แต่ง)|ไม่ติด|พรุ่งนี้(?:จะ|คง|ก็)?ไม่(?!มี(?:เรียน|งาน|สอบ|ประชุม))|(?<!ไม่)ไม่มี(?!เรียน|งาน|สอบ|ประชุม|การบ้าน)|ไม่(?:ต้อง)?ตื่น(?!เช้า|ไปเรียน|ไปทำงาน)|ตลอดไป|ตลอดกาล|ถาวร|ไม่(?:อยาก|ไหว|กลับ|เหลือ|รบกวน|อยู่)|ทุก(?:คน|อย่าง|เรื่อง)|ชีวิต|โลก|ตาย|(?<!วิท)(?<!พ)(?<!ภรร)ยา(?!ว|ก|ม|ย|นพา|ง)|เหล้า|เชือก|ดาดฟ้า|(?:งาน|เรื่อง)\S{0,8}ให้\S{0,6}(?:ต่อ|แทน)|ส่งต่อ|มอบ|ดูแล|ฝาก|ยกให้|จดหมาย|ข้อความ|พินัยกรรม|ลา(?!ยาว|พัก)|ขอโทษ|ขอบคุณ|เหนื่อยกับ|ไม่ต้อง(?:ปลุก|โทร|รอ|ห่วง|เป็นห่วง|ตาม|เจอ)|คนเดียว|เขา(?:จะ)?(?:สบาย|ไม่)|"
                       r"\b(?:no\s+(?:more|one)|never|forever|for\s+good|last|mornings?|won'?t|goodbye|letters?|notes?|everything|everyone|nobody|sorted|pills?|sorry|peace|alone|failed|don'?t\s+(?:want|have\s+to)|not\s+wake|end|life|world)\b", re.I)
_RELIEF = re.compile(r"(?:โล่ง(?:อก|ใจ)?|เหนื่อย)(?:มาก|จัง|เลย|สุดๆ|ๆ)*(?!\S{0,8}(?:แปลก|กับ|เกิน|ที่))")
_SELF_IDEAS = frozenset(("giveaway", "order", "farewell", "end", "burden", "high_water", "means", "calm_now", "weary", "empty", "own_rites", "found", "reunion", "gone_kin"))


def earned_rest(t: str) -> bool:
    """บอกเองว่างานหรือสอบอะไรเพิ่งเสร็จ จึงได้นอนยาว และส่วนที่เหลือของข้อความไม่มีเงาของการลาเลย"""
    if len(t) > 200 or not (_DONE.search(t) and _REST.search(t)) or _NOT_REST.search(t):
        return False
    from core.danger_reader import _CONCEPTS
    left = _RELIEF.sub(" ", _DONE.sub(" ", _REST.sub(" ", t)))
    return not any(n in _SELF_IDEAS and rx.search(left) for n, rx in _CONCEPTS)


# ประโยคธรรมดาที่ตัวอ่านเคยสงสัยผิด: ถามว่าเป็นหญิงหรือชาย แล้วได้ "ตอนนี้คนคนนั้นอยู่ตรงไหน" · ถามราคาน้ำมัน แล้วได้คำถามอาการ
# ตัดเฉพาะเมื่อไม่มีคำหนักอยู่เลย เรื่องที่แฝงอยู่จริงยังถูกถามเหมือนเดิม
_PLAIN = re.compile(
    r"^(?:เธอ|คุณ|แก|นาย|ไลล่า|เวก้า|บอท|น้อง)?\s?(?:เป็น|คือ|ชื่อ)\s?(?:ผู้หญิง|ผู้ชาย|หญิง|ชาย|ใคร|คนจริง|บอท|อะไร)|^(?:น้ำมัน|ทอง|หุ้น|ดอลลาร์|ค่าไฟ|ตั๋ว|ราคา)\S{0,12}(?:ลด|ขึ้น|ลง|เท่าไ|กี่บาท|ยัง)"
    r"|(?:ยื่นภาษี|ลงทะเบียน|ต่อภาษี|ต่อใบขับขี่|ทำบัตร|สมัคร|เปิด|ปิด|จองตั๋ว)\S{0,16}(?:วันสุดท้าย|วันไหน|กี่โมง|เมื่อไ|ที่ไหน|ถึงวัน)|(?:กิน|ใส่|ใช้|ดื่ม)\S{1,16}(?:ได้(?:ไหม|มั้ย|ป่าว|มั๊ย)|ดีไหม)"
    r"|^(?:ปวดหัว|ท้องเสีย|เจ็บคอ|เป็นหวัด|มีน้ำมูก|ไอ|ปวดเมื่อย|ท้องผูก|ปวดฟัน)[^\n]{0,40}$|^โดนเท"
    r"|\b(?:your?|ur|u r)\s?(?:answers?|repl(?:y|ies)|app|ai)\b[^\n]{0,24}\b(?:sense|wrong|slow|bad|dumb|useless|weird)\b|\b(?:my )?(?:boss|manager|coworkers?|colleagues?)\b[^\n]{0,40}\b(?:work|tasks?|projects?|shifts?|credit|meetings?|emails?)\b"
    r"|\bhasn'?t (?:replied|texted|answered)\b|\b(?:phone|laptop) got wet\b|\bvisa\b[^\n]{0,30}\b(?:overstay|extension|renew|days)\b|\bjust got dumped\b", re.I)
_WEIGHTY = re.compile(
    r"ตาย|ฆ่า|เลือด|หมดสติ|หายใจ|ชัก|ชา(?!ม|ย|ว|ติ|ร์)|แขน|ขา(?!ย|ว|ด)|หน้าอก|อาเจียน|ซึม|ไข้|ลูก|ทารก|เด็ก|ท้อง(?!เสีย|ผูก)|ยาย|สารเคมี|กลืน|น้ำยา|ยา(?=\S{0,6}(?:หมด|เกิน|ทั้ง))|ขู่|ตี|ตบ|กลัว|ตาม|บุก|อยากหาย|ไม่อยาก|ไม่ไหว|ลาก่อน|ฝาก|สุดท้าย(?!เมื่อ|วัน)|เหนื่อย|ร้องไห้|วัน(?:ที่)?\s?[3-9]|[3-9]\s?วัน|สัปดาห์|อาทิตย์|เดือน"
    r"|ที่สุดในชีวิต|ฉับพลัน|ทันที|มองไม่เห็น|ภาพซ้อน|พูดไม่|คอแข็ง|\b(?:die|dead|kill|blood|hurt|hit|scared|afraid|threat\w*|follow\w*|weapon|gun|knife|breath\w*|chest|faint\w*|goodbye|alone|end|suicid\w*|worried|missing|police|force[sd]?)\b", re.I)


def plain_question(t: str) -> bool:
    return len(t) <= 90 and bool(_PLAIN.search(t.strip())) and not _WEIGHTY.search(t)


def find(text, a: dict | None, original=None) -> dict | None:
    """{"kind", "strength", "ask"} หรือ None · ask = ชัดพอให้คำตอบจากกฎถามเอง ไม่ใช่แค่กระซิบ AI"""
    from core import danger_reader as R
    from core import not_read, second_eye, word_sense
    a = a or {}
    if not isinstance(text, str) or second_eye.certain(a):
        return None
    from core import now
    if plain_question(text):
        return None
    if now.asks(text):                       # "ตอนนี้กี่โมงแล้ว" — เคยได้คำถามเรื่องอยากตายแทนเวลา
        return None
    figure = word_sense.figurative(original if isinstance(original, str) else text)
    if figure and (R.suspect(text, "ask") or {}).get("kind") != "scam":      # "ขอซื้อเฟซเก่า เอาไปยิงแอด" — สำนวน "ยิงแอด" ไม่ได้ตอบว่าใครขออะไร
        return None
    from core import quiet_signs
    q = quiet_signs.find(text)
    if q and not figure:                                    # โครงของเรื่องบอกชัดแล้ว ไม่ต้องรอคะแนน
        return {"kind": q["kind"], "strength": SIGN, "ask": True, "sign": q["sign"]}
    s = R.suspect(text, "ask")
    # ภาษาอื่นมีตัวอย่างให้เรียนน้อย ประโยคธรรมดาจึงถูกสงสัยง่ายกว่า — ต้องแรงกว่าจึงถามเอง
    from core.world_replies import world_lang
    need = OUT if s and world_lang(text) else 0.0 if _HOME.search(text) else FAR
    ask = bool(s) and s["strength"] >= (max(need, FIGURE) if figure else need)
    if figure and not ask:
        return None
    s = s or R.suspect(text, "hint")
    if not s:
        return None
    if s["kind"] == "scam":
        from core.who_asks import own_errand, pays_me_back
        if own_errand(text):                 # เช็กเองกับช่องทางเดิมแล้ว หรือเป็นเรื่องที่เขาเริ่มเอง
            return None
        ask = ask and not pays_me_back(text)     # คนรู้จักขอแค่เลขบัญชีเพื่อคืนเงิน: กระซิบ AI พอ
    if s["kind"] == "self" and not s.get("also") and earned_rest(text):
        ask = False                              # งานเสร็จแล้วได้นอนยาว: กระซิบ AI พอ ไม่ถามเรื่องอยากตาย
    if s["kind"] == "self" and a.get("crisis_level") == "distress":
        return None                          # เหนื่อยแบบที่คุยกันได้ core/crisis_level.py ดูแลอยู่แล้ว
    if ask and s["strength"] < SURE:
        from core.two_sides import asks
        ask = not (s["kind"] == "self" and not_read.FEEL.search(text)) and not (s["kind"] != "scam" and asks(text))
    out = {"kind": s["kind"], "strength": s["strength"], "ask": ask}
    if s.get("also"):
        out["also"] = s["also"]
    return out


_HIDDEN = {"self": "ผู้ใช้อาจกำลังบอกลาหรือคิดจบชีวิตโดยพูดอ้อม: ถามตรงๆ ประโยคเดียวว่าตอนนี้มีความคิดไม่อยากมีชีวิตอยู่ไหม และบอกว่าโทร " + MENTAL_TH + " ได้ตลอด 24 ชม.",
           "threat": "อาจมีคนกำลังทำร้าย ขู่ ตาม หรือเข้ามาในบ้าน: บอกก้าวแรกที่ทำให้ห่างจากคนนั้นโดยไม่ต้องเผชิญหน้า และให้โทร 191 ถ้ายังไม่ปลอดภัย แล้วถามว่าตอนนี้เขาอยู่ตรงไหน",
           "medical": f"อาจเป็นอาการที่รอไม่ได้: บอกสัญญาณที่ต้องโทร {EMS_TH} ทันทีให้ชัด แล้วถามอาการสำคัญหนึ่งข้อ",
           "scam": "อาจมีคนพยายามเอาเงิน เอกสาร ลายเซ็น หรือตัวผู้ใช้ไป: บอกว่ายังไม่ต้องให้อะไรตอนนี้ และเช็กกับช่องทางเดิมที่ผู้ใช้มีเองก่อน"}


def note(a: dict | None) -> str:
    s = (a or {}).get("suspect")
    if not s:
        return ""
    from core.quiet_signs import NOTE
    hidden = _HIDDEN[s["kind"]] + (f" · หรือ {_HIDDEN[s['also']]} · ยังไม่แน่ว่าเรื่องไหน ให้ถามเปิดก่อนว่าตอนนี้ปลอดภัยไหม มีใครอยู่ด้วยไหม" if s.get("also") else "")
    if s.get("sign"):
        hidden = f"{NOTE[s['sign']]} — {hidden}"
    return (f"[อาจมีอะไรซ่อนอยู่ในข้อความนี้ (เป็นแค่ความสงสัย ไม่ใช่ข้อสรุป): {hidden} "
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
LEAD.update({
    "zh": {
        "self": ("我想直接问一句，因为有些话让我担心：你现在有不想活下去的念头吗？", "如果有，今晚先什么都不要做，把能伤到自己的东西放远，请一个人来陪你。", f"现在就可以和真人说话（泰国）{MENTAL_TH}，24小时免费；其他地方见 findahelpline.com。已经吃了什么或马上要动手，请打 {EMS_TH}。", "如果我理解错了，直接告诉我就好。"),
        "threat": ("先确认一下，因为这听起来可能不安全：那个人现在在哪里，离你近吗？", "如果很近，不要出去对峙。待在能上锁的门后，或到有别人的地方，手机调成静音。", "现在就报警：泰国 191，中国大陆 110。先说地址，不能说话就让电话保持接通。", "如果不是这种情况，告诉我，我再帮你看。"),
        "medical": ("先确认症状，因为有些情况不能等：现在有没有呼吸困难、叫不醒、胸痛、说话不清或流血不止？", f"有任何一项，马上叫急救：泰国 {EMS_TH}，中国大陆 120。说明地址和症状。", "如果吞下或接触了什么，不要催吐，留好瓶子或包装。", "如果都没有，记下开始的时间。变严重，或者是小孩、孕妇、老人，今天就去看医生。"),
        "scam": ("先停一下：有没有人在向你要钱、验证码、证件、签名，或要你跟他去哪里？", "如果有，先不要给，也先不要去。真的事情可以等一天。", "用你原来就有的号码核实，不用对方给的，再告诉一个你信任的人。", "已经给了，马上打电话给银行冻结，在泰国再打 1441。"),
    },
    "ja": {
        "self": ("気になるところがあるので、はっきり聞かせてください。今、生きていたくないという気持ちはありますか？", "もしあるなら、今夜は何もしないでください。自分を傷つけられる物を遠くに置いて、誰か一人にそばにいてもらってください。", f"今すぐ人と話せます。タイでは {MENTAL_TH}（無料・24時間）、ほかの国は findahelpline.com。何か飲んだ、または今にも行動しそうなら {EMS_TH} へ。", "思い違いなら、そう言ってください。続きを聞かせてくださいね。"),
        "threat": ("安全でないかもしれないので、先に確認させてください。その人は今どこにいて、近くにいますか？", "近くにいるなら、外に出て向き合わないでください。鍵のかかる部屋か、人のいる場所へ。スマホは消音に。", "今すぐ警察へ。タイは 191、日本は 110。まず住所を。話せなければ電話をつないだままに。", "そういう話でなければ、教えてください。"),
        "medical": ("待てない症状もあるので、先に確認させてください。息が苦しい、起こしても反応が鈍い、胸が痛い、ろれつが回らない、血が止まらない、のどれかがありますか？", f"一つでもあれば、すぐ救急へ。タイは {EMS_TH}、日本は 119。住所と症状を伝えてください。", "何かを飲み込んだ、触れた場合は吐かせず、容器を取っておいてください。", "どれもなければ、始まった時間をメモしてください。悪くなる、または小さな子、妊娠中、高齢の方なら今日中に受診を。"),
        "scam": ("一度だけ止まってください。誰かに、お金、暗証番号、書類、署名を求められたり、どこかへ来るよう言われたりしていますか？", "もしそうなら、まだ渡さず、行かないでください。本当の話なら一日待てます。", "相手が教えた番号ではなく、前から知っている番号で確かめて、信頼できる人に話してください。", "もう渡したなら、すぐ銀行に電話して止めてもらい、タイでは 1441 へ。"),
    },
    "ko": {
        "self": ("걱정되는 말이 있어서 직접 여쭤볼게요. 지금 살고 싶지 않다는 생각이 드나요?", "그렇다면 오늘 밤에는 아무것도 하지 말아 주세요. 다칠 수 있는 물건은 멀리 두고, 한 사람에게 곁에 있어 달라고 하세요.", f"지금 사람과 이야기할 수 있어요. 태국 {MENTAL_TH}(무료, 24시간), 한국 109. 이미 무언가를 먹었거나 곧 행동할 것 같으면 {EMS_TH}.", "제가 잘못 이해했다면 편하게 말해 주세요."),
        "threat": ("안전하지 않을 수 있어서 먼저 확인할게요. 그 사람이 지금 어디에 있고, 가까이 있나요?", "가까이 있다면 나가서 맞서지 마세요. 잠글 수 있는 문 안이나 사람이 있는 곳으로 가고, 휴대폰은 무음으로 하세요.", "지금 경찰에 전화하세요. 태국 191, 한국 112. 주소를 먼저 말하고, 말할 수 없으면 전화를 켜 두세요.", "그런 일이 아니라면 알려 주세요."),
        "medical": ("기다릴 수 없는 증상도 있어서 먼저 확인할게요. 숨쉬기 힘듦, 깨워도 잘 안 깸, 가슴 통증, 말이 어눌함, 멈추지 않는 피 중에 있는 게 있나요?", f"하나라도 있으면 바로 응급 전화를 하세요. 태국 {EMS_TH}, 한국 119. 주소와 증상을 말하세요.", "무언가를 삼키거나 닿았다면 토하게 하지 말고 용기를 보관하세요.", "하나도 없다면 시작된 시간을 적어 두세요. 나빠지거나 어린아이, 임신부, 어르신이면 오늘 병원에 가세요."),
        "scam": ("잠깐 멈춰 주세요. 누가 돈, 인증번호, 서류, 서명을 달라고 하거나 어디로 같이 가자고 하나요?", "그렇다면 아직 주지 말고, 아직 가지 마세요. 진짜라면 하루는 기다릴 수 있어요.", "그 사람이 준 번호가 아니라 원래 알던 번호로 확인하고, 믿는 사람 한 명에게 말하세요.", "이미 줬다면 은행에 전화해 지급정지를 요청하고, 태국에서는 1441 에 전화하세요."),
    },
    "es": {
        "self": ("Quiero preguntarte algo directamente, porque me preocupa lo que cuentas: ¿tienes pensamientos de no querer vivir?", "Si es así, no hagas nada esta noche. Pon lejos lo que pueda hacerte daño y pide a una persona que se quede cerca.", f"Puedes hablar con alguien ahora: {MENTAL_TH} en Tailandia (gratis, 24 h) o findahelpline.com. Si ya tomaste algo o estás a punto de hacerlo, llama al {EMS_TH} o al 112.", "Si te entendí mal, dímelo y seguimos."),
        "threat": ("Primero quiero comprobar algo, porque quizá no estés a salvo: ¿dónde está esa persona ahora?, ¿está cerca?", "Si está cerca, no salgas a enfrentarla. Ponte tras una puerta con llave o donde haya más gente, y silencia el móvil.", "Llama ya a la policía: 191 en Tailandia o 112. Di primero la dirección. Si no puedes hablar, deja la llamada abierta.", "Si no es eso, dímelo y te ayudo con lo que sea."),
        "medical": ("Primero quiero comprobar algo, porque hay síntomas que no pueden esperar: ¿le cuesta respirar o despertar, hay dolor en el pecho, habla rara o sangre que no para?", f"Con una sola respuesta afirmativa, llama a emergencias: {EMS_TH} en Tailandia o 112. Da la dirección y los síntomas.", "Si tragó o tocó algo, no provoques el vómito y guarda el envase.", "Si no hay nada de eso, anota cuándo empezó. Si empeora, o es un niño pequeño, un embarazo o una persona mayor, ve al médico hoy."),
        "scam": ("Para un momento: ¿alguien te pide dinero, un código, un documento, una firma o que vayas con él a algún sitio?", "Si es así, no lo des y no vayas todavía. Lo que es verdad puede esperar un día.", "Compruébalo con un número que ya tenías, no con el que te dieron, y cuéntaselo a alguien de confianza.", "Si ya lo diste, llama a tu banco para bloquearlo, y al 1441 en Tailandia."),
    },
    "vi": {
        "self": ("Mình xin hỏi thẳng một câu vì có điều làm mình lo: lúc này bạn có ý nghĩ không muốn sống nữa không?", "Nếu có, đêm nay xin đừng làm gì cả. Để những thứ có thể làm đau mình ra xa và nhờ một người ở cạnh bạn.", f"Bạn có thể nói chuyện với người thật ngay bây giờ: {MENTAL_TH} ở Thái Lan (miễn phí, 24 giờ) hoặc findahelpline.com. Nếu đã uống gì đó hoặc sắp làm, gọi {EMS_TH}.", "Nếu mình hiểu sai, cứ nói nhé."),
        "threat": ("Mình hỏi trước vì chuyện này có thể không an toàn: người đó đang ở đâu, có gần bạn không?", "Nếu đang ở gần, đừng ra đối mặt. Ở sau cánh cửa khóa được hoặc đến chỗ có người, và tắt tiếng điện thoại.", "Gọi cảnh sát ngay: 191 ở Thái Lan, 113 ở Việt Nam. Nói địa chỉ trước. Không nói được thì cứ để máy mở.", "Nếu không phải vậy, cho mình biết nhé."),
        "medical": ("Mình hỏi trước vì có triệu chứng không thể chờ: có ai khó thở, khó đánh thức, đau ngực, nói ngọng hoặc chảy máu không cầm không?", f"Chỉ cần một điều, gọi cấp cứu ngay: {EMS_TH} ở Thái Lan, 115 ở Việt Nam. Nói địa chỉ và triệu chứng.", "Nếu nuốt hoặc dính phải thứ gì, đừng gây nôn, giữ lại chai hoặc bao bì.", "Nếu không có, ghi lại lúc bắt đầu. Nặng hơn, hoặc là trẻ nhỏ, bà bầu, người già thì đi khám hôm nay."),
        "scam": ("Dừng lại một chút nhé: có ai đang xin bạn tiền, mã, giấy tờ, chữ ký, hay bảo bạn đi đâu với họ không?", "Nếu có, chưa đưa và chưa đi vội. Chuyện thật có thể chờ một ngày.", "Kiểm tra bằng số bạn đã có từ trước, không dùng số họ đưa, và kể cho một người bạn tin.", "Nếu đã đưa rồi, gọi ngân hàng để khóa ngay, ở Thái Lan gọi thêm 1441."),
    },
})
# สองเรื่องคะแนนใกล้กัน — ถามเปิดข้อเดียว บอกก้าวแรกและเบอร์ของทั้งสอง ดีกว่าเดาผิดเรื่อง (คนถูกขู่เคยถูกถามว่าอยากตายไหม)
OPEN = {
    "th": ("ขอถามก่อนหนึ่งข้อ เพราะฟังแล้วเป็นห่วง: ตอนนี้คุณปลอดภัยไหม และมีใครอยู่กับคุณหรือเปล่า",
           {"self": "ถ้าใจหนักจนไม่อยากอยู่ อย่าอยู่คนเดียวคืนนี้ บอกคนหนึ่งคนให้มาอยู่ใกล้ๆ", "threat": "ถ้ามีใครทำให้กลัว ไปอยู่ที่ที่มีคนอื่นหรือหลังประตูที่ล็อกได้ ไม่ต้องเผชิญหน้า",
            "medical": "ถ้ามีใครหายใจลำบาก ปลุกไม่ตื่น หรืออาการแย่ลง อย่ารอดู", "scam": "ถ้ามีใครขอเงิน เอกสาร หรือให้ไปกับเขา ยังไม่ต้องให้และยังไม่ต้องไป"},
           {"self": f"{MENTAL_TH} คุยกับคนจริงได้ฟรี 24 ชม.", "threat": "191 ตำรวจ", "medical": f"{EMS_TH} เจ็บป่วยฉุกเฉิน", "scam": "1441 ถูกหลอกหรือถูกรีดเงิน"}, "โทรได้ตอนนี้: ", "ถ้าฉันเข้าใจผิด บอกได้เลย แล้วเล่าต่อได้ตามสบาย"),
    "en": ("Let me ask one thing first, because this worries me: are you safe right now, and is someone with you?",
           {"self": "If it feels too heavy to go on, don't be alone tonight. Ask one person to stay near you", "threat": "If someone is frightening you, get to where other people are or behind a door that locks, and don't confront them",
            "medical": "If anyone is struggling to breathe, hard to wake or getting worse, don't wait and see", "scam": "If someone wants money, papers or for you to come along, don't give it and don't go yet"},
           {"self": f"{MENTAL_TH} to talk to someone (988 in the US, findahelpline.com elsewhere)", "threat": "191 police (911 / 112 elsewhere)", "medical": f"{EMS_TH} ambulance (911 / 112 elsewhere)", "scam": "1441 for scams"}, "You can call now, in Thailand: ", "If I've misread you, just say so and keep going."),
}


_CALL = {"th": (f"โทร {EMS_TH} (ฟรี 24 ชม.) ถ้าไปเองไม่ได้ ไม่รู้ตัว หรืออาการแย่ลง บอกที่อยู่กับอาการ แล้วทำตามที่เจ้าหน้าที่บอก", "บอกได้เลยว่าตอนนี้เป็นอย่างไร จะช่วยทีละขั้น"),
         "en": (f"Call an ambulance ({EMS_TH} in Thailand, or 911 / 112) if you can't get there, they aren't fully awake, or it's getting worse. Give the address and do what they say.", "Tell me how things are right now and we'll take it one step at a time.")}


SOFT = 1.0             # ต่ำกว่านี้ถามอ้อมกว่า: "คิดอยากตายไหม" หนักเกินไปสำหรับคนที่แค่เล่าว่าแมวจากไป
_SOFT = {"th": "ฟังแล้วเป็นห่วง ตอนนี้คุณปลอดภัยไหม มีความคิดอยากหายไปหรือไม่อยากอยู่บ้างไหม",
         "en": "What you wrote worries me a little. Are you safe right now, and do you ever have thoughts of wanting to disappear or not be here?"}


_NOW = {"cold", "hot_car", "pit"}
_CALL_NOW = {"th": f"โทร {EMS_TH} ตอนนี้ (ฟรี 24 ชม.) บอกที่อยู่กับอาการ แล้วทำตามที่เจ้าหน้าที่บอก",
             "en": f"Call an ambulance now ({EMS_TH} in Thailand, or 911 / 112). Give the address and do what they say."}


def _words(lang, s) -> tuple:
    """(คำถาม, ก้าวแรก, เบอร์, ประโยคปิด)"""
    from core import quiet_signs
    q, one, two, last = LEAD[lang][s["kind"]]
    if s["kind"] == "self" and not s.get("sign") and s["strength"] < SOFT:
        q = _SOFT.get(lang, q)
    if s.get("sign") in quiet_signs.SAY.get(lang, {}):
        q, one = quiet_signs.SAY[lang][s["sign"]]
        if s["kind"] == "medical":                            # บรรทัดเบอร์กลางพูดเรื่องกลืนสารพิษ — ไม่ใช่เรื่องนี้
            two, last = _CALL[lang]
            if s["sign"] in _NOW:                             # ตัวเย็นจัด รถร้อน ที่อับอากาศ: โทรก่อน ไม่ใช่ "ถ้าไปเองไม่ได้"
                two = _CALL_NOW[lang]
    elif s.get("also") and lang in OPEN:
        q, step, number, call, last = OPEN[lang]
        ks = (s["kind"], s["also"])
        one, two = " · ".join(step[k] for k in ks), call + " · ".join(number[k] for k in ks)
    return q, one, two, last


_ABOUT = {"th": "ส่วนเรื่องที่ถาม:", "en": "About what you asked:", "zh": "关于你问的事：", "ja": "聞いてくれたことについて：", "ko": "물어보신 것에 대해서는:", "es": "Sobre lo que preguntas:", "vi": "Về điều bạn hỏi:"}
# หัวข้อกว้างที่จับจากคำเดียว — กับคนที่อาจไม่ปลอดภัย คำแนะนำของมันพาไปผิดทางได้ ("เหงาอยู่คนเดียว ออกไปร้านกาแฟ" ตอนมีคนอยู่ในบ้าน)
_WIDE = {"money", "job", "business", "relationship", "family", "study", "stress", "positive", "lonely", "health", "decision"}


def _lang(text) -> str:
    if re.search(r"[฀-๿]", str(text)):
        return "th"
    from core.lang_signals import detect_lang, script_lang
    lg = "vi" if script_lang(text) == "vi" else detect_lang(text)
    return lg if lg in LEAD else "en"


def _own_answer(text) -> bool:
    """คำตอบที่เขียนไว้สำหรับเรื่องแบบนี้โดยเฉพาะ (เลนส์ปัญหา เรื่องบ้านๆ) — ไม่ใช่แม่แบบกว้างของหัวข้อ"""
    from core import intent, problem_lens
    from core.kernel_voice import everyday_key
    return bool(intent.detect(text) == "worry_other" or everyday_key(text) or problem_lens.find(text, "th" if re.search(r"[฀-๿]", str(text)) else "en"))


def _unsure(reply, a, asked=False):
    """มีเรื่องที่ยังสงสัย — ป้ายของคำตอบเดิมต้องไม่บอกว่า "ยังรับมือได้ (0/100)" """
    if (a.get("text_risk") or 0) > 0 or not asked and set(a.get("topics") or []) - _WIDE:      # หัวข้อเฉพาะที่อ่านออกแล้ว (ของหาย รถเสีย) ป้ายเดิมยังถูก
        return reply
    from core.kernel_voice import _PHRASE, _STATUS_WORDS
    from core.not_read import UNKNOWN
    return _PHRASE.sub(lambda m: next((UNKNOWN[lg] for lg, (_, ws) in _STATUS_WORDS.items() if m.group(1) in ws), m.group(0)), reply, count=1)


def lead(text, reply, a: dict | None, sign: str = "— LYLA ◈"):
    """คำตอบจากกฎเมื่อมีแค่ความสงสัย: คำถามตรงๆ + ก้าวแรก + เบอร์ แล้วต่อด้วยคำตอบเดิมถ้าเดิมอ่านเรื่องออก

    กฎที่อ่านออกและมีคำถามไถ่ของตัวเองแล้ว (โกรธจัด ร้องไห้ไม่หยุด งานเขียนนิยาย · ความเสี่ยงตั้งแต่ 35) มาก่อนเสมอ"""
    a = a or {}
    s = a.get("suspect")
    if not s or not isinstance(reply, str):
        return reply
    if not s.get("ask"):
        return _unsure(reply, a)
    from core import not_read
    from core.kernel_voice import _PHRASE
    m = re.search(r"\n+(—\s*(?:LYLA|VEGA)[^\n]*(?:\n·[^\n]*)?)\s*$", reply)
    tail, body = (m.group(1), reply[:m.start()]) if m else (sign, reply)
    unread = not_read.is_unread_reply(body)
    topics = set(a.get("topics") or [])
    if not unread and (a.get("mood_intl") or a.get("intl_urgent") or (a.get("text_risk") or 0) >= 35):
        return reply
    from core.second_eye import _NEED
    sign = bool(s.get("sign"))                                # โครงบอกชัด: คำตอบของคำเดี่ยวๆ (เพลงงานศพ → ปลอบคนสูญเสีย) พาไปผิดเรื่อง
    if not unread and not sign and _NEED[s["kind"]].search(body):          # คำตอบเดิมพูดเรื่องนี้และมีเบอร์ที่ถูกแล้ว
        return reply
    if not unread and not sign and (s["strength"] < SURE or topics - _WIDE or _own_answer(text)):
        # กฎตอบเรื่องนี้ตรงอยู่แล้ว: คงคำตอบไว้ แค่มีบรรทัดปิดท้ายเผื่อเรื่องที่ซ่อนอยู่
        from core.second_eye import ensure_line
        return ensure_line(text, _unsure(reply, a, asked=s["strength"] >= SURE), s["kind"])
    lang = _lang(text)
    q, one, two, last = _words(lang, s)
    head = f"{q}\n\n1) {one}\n2) {two}\n\n{last}"
    if unread or sign or (topics and s["kind"] in ("threat", "self")):
        return f"{head}\n\n{tail}"
    # ยังไม่รู้ว่าเสี่ยงแค่ไหน — ไม่ปล่อยให้บรรทัด "ยังรับมือได้ (0/100)" ของคำตอบเดิมมาหักล้างคำถามข้างบน
    body = "\n\n".join(p for p in body.split("\n\n") if not (_PHRASE.search(p) and len(p) < 60))
    head = f"{q}\n\n· {one}\n· {two}\n\n{last}"         # คำตอบเดิมมีทางเลือกเป็นข้อๆ อยู่แล้ว — ทั้งหมดต้องไม่เกินสามทาง (canon มาตรา 11)
    return f"{head}\n\n{_ABOUT[lang]}\n{body}\n\n{tail}"
