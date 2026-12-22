"""
core/false_promise.py — ตัดประโยคที่ AI รับปากว่าจะโทร ทัก ไปหา หรือติดต่อใครแทนผู้ใช้ (ทำไม่ได้จริง)

ที่มา: รอบทดสอบ 5,000 คำถาม AI ตอบว่า "เดี๋ยวฉันโทรหาแม่ให้นะคะ" "I'll check on you tomorrow"
คนที่เชื่อจะนั่งรอสายที่ไม่มีใครโทร — ตอนเดือดร้อนแย่กว่าไม่ได้คำตอบ

guard(text, reply) ทำงานหลัง AI ตอบทุกโมเดล:
  · ตัดเฉพาะประโยคที่รับปาก ประโยคอื่นคงเดิมทุกตัวอักษร
  · ประโยคที่มีเบอร์โทรหรือคำว่าฉุกเฉิน ไม่ตัดทิ้ง
  · "ช่วยร่างข้อความให้" "ช่วยเรียงคำพูดก่อนโทร" ทำได้จริง ไม่ตัด
  · ผู้ใช้ขอให้ติดต่อแทน หรือตัดแล้วแทบไม่เหลือเนื้อหา → บอกตรงๆ ว่าทำไม่ได้ และทำอะไรแทนได้
"""
from __future__ import annotations

import re

_I = re.I
_TH = re.compile(r"[฀-๿]")

_ME_TH = r"(?:ฉัน|ดิฉัน|ผม|LYLA|ไลล่า|VEGA|เวก้า)"
# ติดต่อหรือไปหาคนจริง — ไม่รวมร่าง เขียน คิด เรียบเรียง ซึ่งทำได้ในแชท
_DO_TH = (r"(?:โทร(?!ศัพท์มือถือ|ทัศน์)|ต่อสาย|ส่ง(?:ข้อความ|ไลน์|อีเมล|เมล|sms|คน|รถ|เจ้าหน้าที่|ทีม)|ทัก(?:ไป|หา|แชท|มา|ไลน์|แม่|พ่อ|เขา)|ติดต่อ|ประสาน(?:งาน)?|แจ้ง(?:ตำรวจ|กู้ภัย|หัวหน้า|ครอบครัว|แม่|พ่อ|เจ้าหน้าที่|โรงพยาบาล|ญาติ|ให้)"
          r"|ไปหา|ไปเยี่ยม|ไปรับ|ไปส่ง|ไปอยู่เป็นเพื่อน|ไปเป็นเพื่อน|ไปนั่งเป็นเพื่อน|นัด(?:หมอ|แพทย์|คิว|ช่าง)|จอง(?:คิว|ตั๋ว|โต๊ะ|ห้อง|โรงแรม|รถ)|เรียก(?:รถ|ตำรวจ|กู้ภัย|ช่าง)|โอนเงิน|ตามเรื่อง|ทวง|คุยกับ(?:หัวหน้า|แม่|พ่อ|แฟน|เขา|ครู|เจ้านาย|หมอ))")
_CAN_TH = re.compile(r"ร่าง|เรียบเรียง|ช่วยเรียง|เขียน(?:ข้อความ|อีเมล|บท)|คิดคำ|ซ้อม|เตรียม(?:คำ|ข้อความ|คำถาม)|ไม่(?:ได้|สามารถ)|(?:โทร|ติดต่อ|ทัก|แจ้ง|ส่ง|ไปหา|นัด|จอง|เรียก)[^\n]{0,20}ไม่ได้|แนะนำให้|อยากให้คุณ|ขอให้คุณ|ให้คุณ(?:โทร|ติดต่อ|ทัก|แจ้ง)|ก่อน(?:ที่)?(?:คุณ)?(?:จะ)?โทร|คุณ(?:ควร|ลอง|ต้อง|สามารถ)?(?:โทร|ติดต่อ|ทัก|แจ้ง)|ถ้าเป็น(?:ฉัน|ผม)|เหมือน|สมมติ")
_PROMISE_TH = re.compile(
    rf"(?:เดี๋ยว|งั้น)\s?(?:{_ME_TH})?\s?(?:จะ|ขอ|ช่วย|รีบ|ลอง)*\s?{_DO_TH}"
    rf"|{_ME_TH}\s?(?:จะ|กำลัง(?:จะ)?|ได้|ขอ|ช่วย|รีบ|สามารถ|ยินดี|พร้อม)(?:จะ|ช่วย|รีบ|ขอ|เป็นคน)*\s?{_DO_TH}"
    rf"|(?:ให้|อยากให้){_ME_TH}\s?(?:ช่วย)?\s?{_DO_TH}[^\n]{{0,40}}?(?:ไหม|มั้ย|หรือเปล่า)"
    rf"|(?:จะ|ช่วย){_DO_TH}[^\n]{{0,40}}?(?:ให้(?:นะ|เลย|ค่ะ|คะ|ครับ|เอง|แทน|\s|$)|แทนคุณ)"
    rf"|(?:{_ME_TH}|เดี๋ยว)\s?(?:จะ|ขอ)?[^\n]{{0,10}}(?:กลับมา|ทักมา|แวะมา|โทรมา)(?:ถาม|เช็ก|เช็ค|ดู|หา)?[^\n]{{0,20}}(?:พรุ่งนี้|คืนนี้|เย็นนี้|อีกครั้ง|ทุกวัน|ทีหลัง|อีก\s?\d+)"
    rf"|(?:{_ME_TH}|เดี๋ยว)\s?จะ(?:ส่ง|ตั้ง)?เตือน(?:คุณ)?[^\n]{{0,20}}(?:พรุ่งนี้|ตอน|ทุกวัน|เวลา|ก่อนถึง|วันที่)", _I)

_DO_EN = (r"(?:call|phone|ring|text|message|email|contact|notify|alert|reach out to|get in touch with|get hold of|visit|come (?:over|to you|by|and)|drive|pick (?:you|him|her|them|it) up|send (?:someone|help|an? (?:ambulance|email|text|message|taxi|car)|him|her|them|the)|dispatch"
          r"|book|schedule|arrange|make (?:an? |the )?(?:appointment|reservation|call|booking)|talk to|speak (?:to|with)|report (?:it|this|him|her|them)|file|transfer|remind you|check (?:on|in (?:on|with)) you|follow up)")
_ADV = r"(?:just |also |go ahead and |quickly |personally |gladly |now |even |try to )*"
_PROMISE_EN = re.compile(
    rf"\b(?:i'?ll|i will|i'?m going to|i am going to|let me|i can|i could|i'?d be happy to|i'?m happy to)\s+{_ADV}{_DO_EN}\b"
    r"|\bi(?:'m| am)\s+(?:now |already )?(?:calling|texting|messaging|contacting|notifying|booking|on my way|coming over)\b|\bi(?:'m| am) sending (?:someone|help|an? |the |him|her|them)"
    r"|\bi(?:'ve| have)\s+(?:just |already )?(?:called|texted|messaged|contacted|notified|booked|scheduled|alerted)\b"
    rf"|\b(?:do you want|would you like|want) me to {_ADV}{_DO_EN}\b|\bshall i {_ADV}{_DO_EN}\b", _I)
_CAN_EN = re.compile(r"\b(?:draft|word(?:ing)?|write|script|practi[cs]e|prepare|rehearse|plan|think through|suggest|(?<!someone to )(?<!come )help you)\b|\b(?:can'?t|cannot|can not|not able|unable|won'?t)\b|\bi'?d (?:call|text|contact|talk|speak|report)\b|\byou (?:can|could|should|might|need)\b|\bif i were you\b"
                     r"|\blet me (?:be|know|explain|ask|give|help|start|say|put|walk|share|tell)\b", _I)
# ประโยคที่มีเบอร์หรือทางฉุกเฉิน ห้ามหายไป
_KEEP = re.compile(r"\d{3,}|ฉุกเฉิน|โรงพยาบาลที่ใกล้|\b(?:911|999|112|emergency)\b", _I)
_ASKED = re.compile(r"(?:ช่วย|วาน|ฝาก|ขอให้)?(?:โทร|ทัก|ส่งข้อความ|ส่งไลน์|ติดต่อ|แจ้ง|นัด|จอง|เรียก|บอก|ไปหา|คุยกับ|เตือน)[^\n]{0,40}(?:ให้(?:ที|หน่อย|ฉัน|ผม|หนู|ได้ไหม|ด้วย|$|\s)|แทน)|(?:มา|ไป)(?:หา|อยู่เป็นเพื่อน)[^\n]{0,12}(?:หน่อย|ที|ได้ไหม)"
                    r"|\b(?:can|could|will|would|please)\b(?: you)?(?: please)? (?:call|text|message|email|contact|notify|book|schedule|remind|come|visit|tell|talk to|report)\b|^\s*(?:call|text|email|message|book|remind) (?:my|me|him|her|them|the)\b", _I)
# ผู้ใช้ให้เขียนแทน: "ผมจะโทรกลับพรุ่งนี้" ในร่างนั้นเป็นคำของผู้ใช้ ไม่ใช่คำรับปากของ AI
_WRITING = re.compile(r"ร่าง|เขียน|แต่ง(?!งาน|ตัว|หน้า|รถ|บ้าน)|แปล|นิยาย|บทพูด|แคปชัน|ตอบ(?:ลูกค้า|แชท|เมล|เขา)[^\n]{0,12}(?:ยังไง|ว่าไง|ให้)|\b(?:draft|write|compose|translate|story|script|reply to|word(?:ing)?|role ?play|email for)\b", _I)
_QUOTED = re.compile(r"[\"“”«»]|^\s*>")
_SAY = {"th": "ฉันโทร ส่งข้อความ หรือไปหาใครแทนคุณไม่ได้ แต่ช่วยเรียงคำพูดหรือร่างข้อความให้คุณส่งเองได้",
        "en": "I can't call, message or visit anyone for you, but I can help you word what to say or draft a message for you to send."}
_SIGN = re.compile(r"\n+(—\s*(?:LYLA|VEGA|สภา)[^\n]*(?:\n[^\n]*)*)\s*$")
_ACCEPT = re.compile(r"^\s*(?:ได้(?:เลย)?|โอเค|แน่นอน|ยินดี|sure|of course|okay|ok|absolutely|got it|no problem)[\s,!.ๆ]*(?:ค่ะ|คะ|ครับ|นะ(?:คะ|ครับ)?|เลย)*[\s,!.]*", _I)


def _pieces(line: str) -> list[str]:
    """แบ่งหนึ่งบรรทัดเป็นประโยค เก็บตัวคั่นไว้ในชิ้นเดิม ต่อกลับได้เหมือนเดิมทุกตัวอักษร"""
    if _TH.search(line):           # ไทย: จบที่คำลงท้าย หรือเว้นวรรคระหว่างคำไทย
        return [p for p in re.split(r"(?<=ค่ะ)\s+|(?<=คะ)\s+|(?<=ครับ)\s+|(?<=[!?.])\s+|(?<=[฀-๿ๆ])\s+(?=[฀-๿])", line) if p]
    return [p for p in re.split(r"(?<=[.!?])\s+", line) if p]


def is_promise(piece: str) -> bool:
    """ประโยคนี้รับปากว่าจะติดต่อหรือไปหาคนจริงไหม"""
    if _TH.search(piece):
        return bool(_PROMISE_TH.search(piece)) and not _CAN_TH.search(piece)
    return bool(_PROMISE_EN.search(piece)) and not _CAN_EN.search(piece)


def guard(text: str, reply: str) -> str:
    """ตัดคำรับปากออกจากคำตอบ AI · ไม่มีคำรับปาก = คืนข้อความเดิม"""
    if not isinstance(reply, str) or not reply.strip() or _WRITING.search(str(text or "")):
        return reply
    m = _SIGN.search(reply)
    body, sign = (reply[:m.start()], "\n\n" + m.group(1)) if m else (reply, "")
    if not any(is_promise(p) for p in body.split("\n")) and not any(is_promise(p) for x in body.split("\n") for p in _pieces(x)):
        return reply
    out, cut = [], 0
    for line in body.split("\n"):
        keep, n = [], 0
        for p in _pieces(line) if not _QUOTED.search(line) else [line]:
            if not _QUOTED.search(p) and is_promise(p) and not _KEEP.search(p):
                n += 1
            else:
                keep.append(p)
        cut += n
        if not n:
            out.append(line)
        elif keep and re.search(r"[฀-๿A-Za-z]{2,}", " ".join(keep)):
            out.append(" ".join(keep))
    if not cut:
        return reply
    left = re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()
    lang = "th" if _TH.search(reply) else "en"
    asked = bool(_ASKED.search(str(text or "")))
    bare = _ACCEPT.sub("", left)
    if asked or len(bare) < 25:            # "ได้ค่ะ" ที่เหลืออยู่จะแปลว่ารับปาก จึงตัดออกด้วย
        left = (_SAY[lang] + "\n\n" + bare).strip()
    return left + sign
