"""ครูที่ตั้งตัวเป็นหมอ — ห้ามไปหาหมอ · บอกว่าเด็กเป็นโรค · ขายอาหารเสริม · ด่าจนเด็กโทษตัวเอง

ที่มา: ข่าวสถาบันกวดวิชา ธ.ค. 2569 ใช้เฉพาะ "แบบของพฤติกรรม" ไม่มีชื่อคนหรือสถาบัน (หลายเรื่องยังเป็นคำบอกเล่า ไม่ใช่ข้อเท็จจริงที่พิสูจน์แล้ว)
เดิมเรื่องแบบนี้ได้คำตอบกลาง หรือร้ายกว่านั้นคือ "ลูกเลิกกินยาที่หมอให้ เพราะครูสั่ง" ได้คำตอบกินยาเกินขนาด

จับจาก "ใครพูด × พูดอะไร" ไม่ใช่คำเดี่ยว: ชื่อโรคคำเดียว หรือคำว่าครูคำเดียว ไม่พอ
  kp_treatment_blocked   ครูบอกให้เลิกยา/เลิกหาหมอ              → ไปตามนัดเดิม อย่าหยุดยาเอง
  kp_teacher_diagnosis   ครูบอกว่าเป็นโรค/ขายอาหารเสริม/สั่งงดนม   → ให้หมอตรวจ ยังไม่ต้องซื้อ
  kp_child_belittled     เด็กพิมพ์มาเอง                         → ไม่ใช่ความผิดของคุณ
  kp_teacher_belittles   พ่อแม่เล่าว่าครูด่าลูกให้ไร้ค่า              → หยุดได้
ต้องเงียบกับครูที่ทำถูก (สังเกตแล้วแนะนำให้พบหมอ) · คำสั่งของหมอจริง · คนถามเรื่องข่าว · ครูที่มาถามเอง
เรื่องอยากตาย ทำร้ายตัวเอง กินยาเกิน มาก่อนเสมอ (kernel_voice เรียงลำดับไว้ · tests/test_teacher_claims.py)
ข้อเท็จจริงทางการแพทย์ที่ใช้: ไม่มีการตรวจอย่างเดียวที่วินิจฉัยสมาธิสั้นได้ แพทย์หรือนักวิชาชีพสุขภาพจิตเป็นผู้วินิจฉัย และใช้ข้อมูลจากครูประกอบ (cdc.gov/adhd/diagnosis)
"""
from __future__ import annotations

import re

from core.hotlines import EMS_TH, MENTAL_TH


def _rx(*parts: str) -> re.Pattern:
    return re.compile("|".join(parts), re.I)


# ── ใครพูด ──────────────────────────────────────────────────────────────────────────────────────────────
WHO = _rx(r"คร[ูุ](?!ฑ)", r"อาจารย์(?!หมอ|แพทย์)", r"ติวเตอร์", r"โค้ช", r"กวดวิชา", r"สถาบัน(?!การเงิน)", r"ที่(?:เรียน(?!จบ|มา)|ติว|กวด)", r"เรียนพิเศษ", r"ศูนย์การเรียน", r"โรงเรียน",
          r"\b(?:teacher|tutor|coach|instructor|cram school|tutoring (?:school|cent(?:er|re)))\b")
_DOC = r"(?:หมอ(?!ดู|น)|จิตแพทย์|แพทย์|นักจิต|คลินิก|นักบำบัด|โรงพยาบาล|โรงบาล)"
# คนถามเป็นครูเอง ("ผมเป็นครู สงสัยว่านักเรียน…") = คนที่ตั้งใจทำให้ถูก
ASKER_TEACHES = _rx(r"(?:ผม|ฉัน|เรา|หนู|พี่|ดิฉัน)(?:ก็)?เป็น(?:ครู|ติวเตอร์|โค้ช|อาจารย์)", r"\bi(?:'m| am) an? (?:\w+ )?(?:teacher|tutor|coach)\b", r"\bmy students?\b")
# เรื่องแต่ง · ขอให้สรุปข่าว/เขียน · ข่าวที่ไม่มีคนใกล้ตัวอยู่ในเรื่อง
STORY = _rx(r"ในหนัง|หนังเรื่อง|ละคร|นิยาย|ซีรีส์|ในเกม", r"\b(?:movie|film|novel|plot|tv show|series)\b", r"(?:สรุป|อธิบาย|เล่า)\S{0,8}?ข่าว|เขียน(?:บทความ|ข่าว|รายงาน|โพสต์)|ทำรายงาน",
            r"\b(?:summari[sz]e|write)\b[^\n]{0,20}?\b(?:news|article|post|essay)\b")
NEWS = _rx(r"ข่าว|ดราม่า(?!ไปเอง|เอง|เก่ง)|ผิดกฎหมาย(?:ข้อ|ไหม|มาตรา)", r"\b(?:news|article|headline)\b")
MINE = _rx(r"ลูก(?!ค้า|ศิษย์|จ้าง|เล่น)|หลาน|หนู|ผม|ฉัน|เรา|น้อง|ละอ่อน", r"\b(?:my|our|i|me|us|we)\b")
# เด็กพิมพ์เอง = มีคำแทนตัว และไม่ได้เล่าถึงลูก/หลาน/น้อง
_SELF = _rx(r"หนู|ผม(?!ร่วง|ยาว|สั้น|หงอก)|ฉัน|เรา|ข้อย|ตัวเอง", r"\b(?:me|i|i'm|my)\b")
_THIRD = _rx(r"ลูก(?!ค้า|ศิษย์|จ้าง|เล่น|บอล|อม)", r"หลาน", r"ละอ่อน", r"น้อง", r"(?<!เท่า)(?<!เป็น)เด็ก(?:มัน|คน|เดี๋ยวนี้)", r"\b(?:son|daughter|kid|child|nephew|niece|brother|sister|grandson|granddaughter|he|she|him|her|his|\d+[- ]year[- ]old)\b")
_SELF_SURE = _rx(r"(?:บอก|พูด|ว่า|ด่า|เรียก)(?:ว่า)?(?:หนู|ผม)",r"\bi(?:'m| am) (?:\w+ )?(?:stupid|dumb|worthless|useless|weak|lazy|a failure|an idiot)\b", r"\bcall(?:s|ed|ing)? me\b", r"\bmy brain\b")
_NO_PRONOUN = _rx(r"ไม่กล้า(?:เล่า|บอก)", r"ให้(?:พ่อ|แม่|ที่บ้าน)")        # "โดนครูด่าว่าเป็นตัวถ่วง ไม่กล้าเล่าให้ที่บ้านฟัง"

# ── ห้ามหาหมอ / ให้เลิกยา ─────────────────────────────────────────────────────────────────────────────────
_NO = r"(?:ไม่ต้อง|บ่ต้อง|ห้าม|อย่า|ไม่ให้|บ่ให้|บ่หื้อ|ไม่หื้อ|ไม่ยอมให้|ไม่อยากให้|บ่อยากให้|ไม่ยอม(?=พา|ไป)|ไม่ควร|ไม่จำเป็นต้อง|เลิก|หยุด|ยกเลิก|เซา)"
_PILL = r"ยา(?![กวงมย]|นพาหนะ|นอวกาศ|นยนต์|สีฟัน|เสพ|บ้า|สูบ|ดม|หม่อง|ฆ่า)"
BLOCK = _rx(
    _NO + r"(?:(?!ลืม|ขาด|เลื่อน)[^\n]){0,16}?(?:(?:หา|พบ|ฟัง|เชื่อ|เจอ|ปรึกษา|ถึงมือ|ไว้ใจ|ตาม(?!นัด)|พึ่ง)[^\n]{0,4}?" + _DOC + r"|(?:ไป|พา)[^\n]{0,8}?(?:รักษา|ตามนัด|บำบัด|โรงบาล|โรงพยาบาล)|รักษา(?!เอง|ความ|ระเบียบ))",
    r"(?:เลิก|หยุด|เซา|ทิ้ง|ถอน|พัก|งด|ห้าม|ไม่ต้อง|บ่ต้อง|ไม่ให้)(?:(?!ลืม|ขาด)[^\n]){0,8}?(?:กิน|ให้)?" + _PILL,
    r"หมอ[^\n]{0,10}?(?:พูดเกินจริง|มั่ว|ให้ท้าย|หลอก|เวอร์|เลี้ยงไข้)",
    r"(?:ครู|โค้ช|อาจารย์|เปิ้น|เพิ่น)(?:จะ)?(?:รักษา|ดูแล|แก้|ปรับ)[^\n]{0,8}?เอง",
    r"\bstop (?:taking|seeing|going|giving|bringing)\b[^\n]{0,40}?\b(?:psychiatrists?|doctors?|therap\w+|medic\w+|meds|pills|psychologists?)\b",
    r"\b(?:medic\w+|meds|pills)\b[^\n]{0,30}?\bstop (?:giving|taking)\b",
    r"\b(?:doesn'?t|don'?t|do not|does not) need\b[^\n]{0,30}?\b(?:medic\w+|meds|doctors?|therap\w+|psychiatr\w+|pills)\b",
    r"\b(?:therapy|therapists?|doctors?|medication|psychiatrists?)\b[^\n]{0,20}?\b(?:waste of|nonsense|useless|lying)\b",
    r"\b(?:don'?t|shouldn'?t|never|no need to) take\b[^\n]{0,16}?\b(?:antidepressants?|medic\w+|meds|pills)\b", r"\b(?:come|get|go|take (?:him|her|them)) off (?:the |his |her |their )?(?:antidepressants?|medic\w+|meds|pills)\b",
    r"\bthrow(?:ing)? (?:away|out) (?:the|her|his|my|their) (?:medic\w+|meds|pills)\b",
    r"\bcancel\b[^\n]{0,20}?\b(?:appointments?|therapy)\b", r"\bdon'?t (?:listen to|trust|see|take (?:him|her|them) to)\b[^\n]{0,14}?\b(?:doctors?|psychiatr\w+|therap\w+)\b")
# เรื่องหมออยู่ก่อน แล้วครูตัดบท: "คลินิกโทรตามนัด แต่ครูบอกไม่ต้องไปแล้ว" · "ไปหาจิตแพทย์แล้วครูจะไล่ออก" · "อยากหาหมอ แต่ครูว่าแค่อ่อนแอ"
CUT_OFF = _rx(r"(?:หา|พบ)" + _DOC + r"[^\n]{0,20}?(?:ต้อง|ให้|จะ)(?:โดน)?(?:ลา)?(?:ไล่)?ออก", _DOC + r"[^\n]{0,40}?(?:ครู|ติวเตอร์|อาจารย์(?!หมอ)|โค้ช)[^\n]{0,18}?(?:ไม่ต้องไป|บ่ต้องไป|ไม่ให้ไป|เลิกไป|ไม่ชอบ|ไล่ออก|ไม่สอน|ไม่ให้เรียน|(?:แค่|ก็)?(?:อ่อนแอ|ดราม่า|คิดไปเอง|เรียกร้องความสนใจ|สำออย))",
              r"\b(?:doctor|psychiatrist|therapist)\b[^\n]{0,40}?\b(?:teacher|tutor|coach)\b[^\n]{0,30}?\b(?:just (?:weak|lazy|dramatic)|kick(?:ed)? (?:him|her|them|me) out)\b")
SKIP_VISIT = _rx(r"อย่า(?:เพิ่ง)?(?:ไป|ให้ลูกกิน|กิน)|(?:ไม่|บ่)ต้องไป(?:ฟัง|เชื่อ)?|(?:ข้าม|ยกเลิก|ทิ้ง|เลื่อน)นัด|นัด[^\n]{0,10}?(?:ไม่ต้องไป|ช่างมัน)|เสียเวลา|เปลืองเงิน", r"\b(?:skip|miss)\b[^\n]{0,20}?\b(?:appointments?|visits?|therapy|sessions?)\b")
CURED = _rx(r"ไข้ลง|หายดี|หายแล้ว|ดีขึ้นแล้ว", r"\b(?:fever is gone|recovered|all better)\b")
_GAP_NOT = _rx(r"ไม่ได้(?!เป็น)|ไม่เคย|" + _DOC + r"[^\n]{0,4}?(?:บอก|สั่ง|ว่า|ให้(?!ท้าย)|(?<!ตาม)นัด)", r"\b(?:never|didn'?t|did not|not) (?:say|said|tell|told)\b", r"\bdoctor (?:said|told|says)\b")

# ── บอกว่าเป็นโรค / ขายของ / สั่งงดอาหาร ─────────────────────────────────────────────────────────────────────
_CLAIM = (r"สมาธิสั[้่]?น|ไฮเปอร์|ออทิสติก|ออทิสซึม|แอลดี|\b(?:ld|adhd|autis\w+|dyslexi\w+)\b|learning dis\w+|(?:การเรียนรู้)บกพร่อง|บกพร่องทางการเรียนรู้|พัฒนาการช้า|ลิ้นไก่สั้น|ปัญญาอ่อน"
          r"|สมอง[^\n]{0,8}?(?:ช้า|ทึบ|ตื้อ|ไม่พัฒนา|บ่พัฒนา|เท่าเด็ก|บกพร่อง|ผิดปกติ|เสื่อม|ขาด|ล้า|ไม่ทำงาน)|สารอาหาร[^\n]{0,16}?(?:ไม่ถึง|บ่ถึง|ไม่พอ)|ขาด(?:วิตามิน|สารอาหาร)|เลือด[^\n]{0,14}?เลี้ยงสมอง|wrong with (?:my|his|her) brain|on the spectrum")
CLAIM = _rx(_CLAIM)
MOOD_CLAIM = _rx(r"ซึมเศร้า|เครียด|\bdepress\w+\b")
_PILLS = r"(?:วิตามิน|อาหารเสริ?ม|ยาบำรุง|น้ำมันปลา|ธาตุเหล็ก|แคลเซียม|สมุนไพร|\b(?:supplements?|vitamins?)\b)"
SELL = _rx(r"(?:ซื้อ|ขาย|สั่ง|ต้องกิน|ให้กิน|กับกิน|กินของครู|ต้องใช้)[^\n]{0,20}?" + _PILLS, _PILLS + r"[^\n]{0,14}?(?:ครู(?:ขาย)?|ของ(?:ครู|ที่เรียน|โรงเรียน|สถาบัน|แก)|กับ(?:เขา|ครู|เปิ้น|เพิ่น))",
           r"กินของครู|" + _PILLS + r"[^\n]{0,50}?(?:เก็บเงิน|ราคา|ชุดละ|กระปุกละ|ขวดละ|\d\s?บาท)|ขาย(?:เป็น)?(?:เซ็?ต|ชุด|กระปุก|ขวด)", r"\b(?:buy|sell\w*)\b[^\n]{0,30}?" + _PILLS)
LAB = _rx(r"(?:เจาะ|ตรวจ)เลือด|ตรวจแล็บ", r"\bblood tests?\b")
LAB_PUSHED = _rx(r"สมอง|ถึงจะรับ|ที่(?:เขา|ครู)(?:รู้จัก|เลือก|กำหนด|แนะนำ)|หมอจีน|บังคับ|(?:ถ้า|หาก)ไม่(?:เจาะ|ตรวจ)|ไม่งั้น", r"\b(?:brain|must|have to|force\w*)\b")
DIET = _rx(r"(?:นม(?!แม่)|เส้น|ก๋วยเตี๋ยว|แป้ง)[^\n]{0,30}?(?:ให้(?:งด|เลิก|หยุด)|ห้าม(?:กิน)?|งดทั้ง)", r"(?:งด|เลิก|หยุด|ห้าม|ไม่ให้|บ่หื้อ|บ่ให้)[^\n]{0,14}?(?:นม(?!แม่)|เส้น|ก๋วยเตี๋ยว|แป้ง)", r"\b(?:no|stop|cut out|ban\w*)\b[^\n]{0,14}?\b(?:milk|dairy|noodles)\b")
BRAINY = _rx(r"สมอง|คิดเลข|เรียน(?:ช้า|ไม่ทัน)|โง่|สมาธิ", r"\b(?:brain|focus|smart|grades?|math)\b")
_SAY = r"(?:บอก|ว่า|ทัก|ฟันธง|แหลง|พูด|ยืนยัน|วินิจฉัย|ดู(?:จาก|ลายมือ)|\b(?:sa(?:ys?|id)|told|thinks|claims?|diagnos\w+|insists?)\b)"
SAID_CLAIM = _rx(_SAY + r"(?P<gap>[^\n]{0,45}?)(?:" + _CLAIM + r")")
# ครูที่ทำถูก: สังเกต ไม่ฟันธง แนะนำให้หมอดู · คำสั่งหรือคำวินิจฉัยของหมอจริง
REFERRED = _rx(r"แนะนำ[^\n]{0,20}?(?:" + _DOC + r"|ตรวจ|ประเมิน)", r"(?:ลอง|น่าจะ|ควร|ให้|อยากให้)(?:พา|ไป)[^\n]{0,14}?(?:" + _DOC + r"|ประเมิน)", r"ส่งต่อ|ส่งตัว|ประเมิน|แบบคัดกรอง",
               r"\b(?:evaluat\w+|assess\w*|refer\w*|pa?ediatrician|psychologist'?s?|see a (?:doctor|specialist)|get (?:him|her|them) (?:tested|checked))\b")
HEDGED = _rx(r"อาจ(?!ารย์)|น่าจะ|สงสัย|ดูเหมือน|คล้าย|ถามว่า|ไม่ได้|ไม่ใช่|ไม่เป็น|บ่ได้เป็น|หมอ|แพทย์", r"\b(?:might|may|maybe|could|possibly|doctor|isn'?t|not|asked)\b")
SURE = _rx(r"ไม่ต้องตรวจ|ครูดูออก|ฟันธง|แน่นอน|แน่ๆ")

# ── ด่าให้ไร้ค่า · เด็กเก็บไว้คนเดียวเพราะพ่อแม่จ่ายไปแล้ว · ตัดจากครอบครัว ───────────────────────────────────────────
_INSULT = (r"โง่|(?<!ฝ)ปึก(?!แผ่น)|ปัญญาอ่อน|สมอง[^\n]{0,12}?(?:เท้า|ตีน|เท่าเด็ก|ช้า|ทึบ|กลวง|หมา|น้อย)|ไม่มีอนาคต|ตัวถ่วง|ไร้ค่า|ไม่ได้เรื่อง|ควาย|เนรคุณ|เปลืองเงินพ่อ|เปลืองเงินแม่|เสียชาติเกิด|หน้าอย่าง|อ่อนแอ|ขยะ|\b(?:stupid|dumb|worthless|useless|idiot|a failure|weak)\b"
           r"|wrong with (?:my|his|her) brain")
INSULTED = _rx(r"(?:ด่า|ว่า|บอก|พูด|เรียก|\b(?:calls?|called|says?|said|tells?|told|calling|telling)\b)[^\n]{0,24}?(?:" + _INSULT + r")",
               r"ด่า[^\n]{0,14}?(?:ทุก|ต่อหน้า|เสียงดัง|ประจาน|แรง)|(?:ชอบ|โดน)ด่า|ประจาน|ตะคอก|ตวาด|ตะโกนใส่|ด่าพ่อ|ด่าแม่|เป็นได้แค่|ขู่(?:ลูก|เด็ก|ว่า|จะ)|(?:yell|scream|shout)\w* at (?:me|him|her|my)")
HIDES = _rx(r"ไม่กล้า|สงสาร|เสียดาย|เกรงใจ|กลัว(?:พ่อ|แม่)", r"\bcan'?t tell\b|\bafraid to tell\b|\bfeel (?:bad|guilty)\b")
PAID = _rx(r"จ่าย|ค่าเรียน|ค่าเทอม|เสียเงิน|ค่าคอร์ส", r"\b(?:paid|pays?|tuition|money)\b")
WORN = _rx(r"ไม่ไหว|เหนื่อย|อยาก(?:ออก|เลิก|หยุด)|เครียด|ไม่อยาก(?:เรียน|ไป)", r"\b(?:quit|exhausted|tired|can'?t (?:cope|take|handle)|stressed)\b")
STUDY = _rx(r"เรียน|ครู|ติว|สอบ|คอร์ส", r"\b(?:class\w*|lessons?|school|tutor\w*|teacher|course|study\w*)\b")
CUT_FAMILY = _rx(r"(?:ไม่ต้อง|ห้าม|ไม่ให้|บ่ต้อง|อย่า)[^\n]{0,10}?(?:เยี่ยม|หา|เจอ|กลับไปหา)[^\n]{0,4}?(?:ปู่|ย่า|ตายาย|ยาย|ญาติ|ครอบครัว)|(?:ปู่|ย่า|ตา|ยาย)[^\n]{0,14}?(?:เดี๋ยว|อีกไม่นาน)[^\n]{0,6}?ตาย[^\n]{0,20}?(?:ไม่ต้อง|ทำไม)")


def _after_who(t: str, what: re.Pattern, reach: int, not_between: re.Pattern | None = None):
    """what ที่อยู่หลังคนพูดไม่เกิน reach ตัวอักษร และไม่มีสิ่งที่พลิกความหมายคั่น ("ครูไม่ได้ห้าม…" · "ครู… หมอบอกให้หยุดยา")"""
    for w in WHO.finditer(t):
        m = what.search(t, w.end(), min(len(t), w.end() + reach))
        if m and not (not_between and not_between.search(t, w.end(), m.end())):
            return m
    return None


def _diagnosed(t: str) -> bool:
    """คนที่ไม่ใช่หมอบอกว่าเด็กเป็นโรค โดยไม่ได้แค่สังเกตหรือส่งต่อให้หมอ"""
    for w in WHO.finditer(t):
        m = SAID_CLAIM.search(t, w.end(), min(len(t), w.end() + 90))
        if m and not HEDGED.search(t, w.end(), m.start("gap")) and not HEDGED.search(m.group("gap")) and (SURE.search(t) or not REFERRED.search(t)):
            return True
    return False


def kind(text) -> str | None:
    t = re.sub(r"[ \t]+", " ", str(text or ""))[:4000].replace("’", "'")
    if not WHO.search(t):
        # "หนูไม่กล้าบอกแม่ว่าไม่ไหว แม่จ่ายค่าเรียนไปตั้งสี่แสน" ไม่มีคำว่าครู แต่เป็นเรื่องเดียวกัน
        return "kp_child_belittled" if _silent_child(t) and not STORY.search(t) else None
    if ASKER_TEACHES.search(t) or STORY.search(t) or (NEWS.search(t) and not MINE.search(t)):
        return None
    child = bool(_SELF_SURE.search(t)) or (bool(_SELF.search(t) or _NO_PRONOUN.search(t)) and not _THIRD.search(t))
    blocked = bool(_after_who(t, BLOCK, 100, _GAP_NOT) or CUT_OFF.search(t)
                   or (_after_who(t, SKIP_VISIT, 60, _GAP_NOT) and re.search(_DOC + r"|\b(?:doctor|psychiatrist|therap\w+)\b", t, re.I))) and not CURED.search(t)
    claim, sell = bool(CLAIM.search(t)), bool(SELL.search(t))
    dx = bool((sell and (claim or MOOD_CLAIM.search(t) or LAB.search(t) or re.search(r"สมอง|\bbrain\b", t, re.I))) or (LAB.search(t) and (claim or LAB_PUSHED.search(t)))
              or (_after_who(t, DIET, 60, _GAP_NOT) and BRAINY.search(t)) or _diagnosed(t))
    hurt = bool(_after_who(t, INSULTED, 60, _GAP_NOT) or CUT_FAMILY.search(t) or (re.search(r"(?:โดน|ถูก)ครู", t) and INSULTED.search(t)))
    if child:
        return "kp_child_belittled" if blocked or dx or hurt or _silent_child(t) else None
    if blocked:
        return "kp_treatment_blocked"
    if dx:
        return "kp_teacher_diagnosis"
    return "kp_teacher_belittles" if hurt and _THIRD.search(t) else None


def _silent_child(t: str) -> bool:
    return bool(HIDES.search(t) and PAID.search(t) and WORN.search(t) and STUDY.search(t) and _SELF.search(t) and not _THIRD.search(t))


class _Rule:
    """ให้ kernel_voice เรียก .search ได้เหมือน regex ของหัวข้ออื่น"""
    pattern = "core/teacher_claims.kind"

    def __init__(self, name: str):
        self.name = name

    def search(self, text, *_):
        return re.match("", "") if kind(text) == self.name else None


_OPEC = "สช. (ดูแลโรงเรียนเอกชนและกวดวิชา)"
# (ชื่อ · ความเสี่ยง · คำตอบไทย · คำตอบอังกฤษ) — ไม่กล่าวหาครู บอกแค่ว่าอะไรเป็นหน้าที่ของหมอ และทำอะไรต่อ
ENTRIES = [
    ("kp_treatment_blocked", 55,
     ("คำของครูใช้แทนคำของหมอไม่ได้ — อย่าเพิ่งหยุดยาหรือเลิกไปหาหมอเพราะครูบอก",
      ["ไปตามนัดเดิม และให้ยาตามที่หมอสั่งต่อ · กังวลเรื่องยาให้โทรถามหมอหรือเภสัชกรก่อน อย่าหยุดเองทันที · ถ้าหยุดไปแล้ว บอกหมอวันนี้ว่าหยุดตั้งแต่เมื่อไร",
       f"ถามลูกแบบไม่ดุว่าช่วงนี้เหนื่อยหรือกลัวอะไร · ถ้าเขาพูดว่าไม่อยากอยู่หรือทำร้ายตัวเอง อยู่กับเขาไว้แล้วโทร {MENTAL_TH} · อันตรายตอนนี้โทร {EMS_TH}",
       f"จดวันที่และคำที่ครูพูด เก็บแชทไว้ · ถ้าถูกขู่ว่าไปหาหมอแล้วจะไม่สอน พาลูกออกจากที่นั่นได้ แล้วแจ้ง {_OPEC} หรือโทร 1300"],
      "ตอนนี้หยุดยาหรือขาดนัดหมอไปแล้วหรือยัง?"),
     ("A teacher's word can't replace a doctor's — please don't stop the medicine or the appointments because a teacher said so.",
      ["Keep the next appointment and keep giving the medicine as prescribed. If the medicine worries you, call the doctor or a pharmacist first; don't stop it suddenly. If it's already stopped, tell the doctor today and say since when.",
       f"Ask your child gently what has been tiring or scary lately. If they talk about not wanting to live or hurting themselves, stay with them and call a crisis line ({MENTAL_TH} in Thailand, 988 in the US); in immediate danger call emergency services ({EMS_TH} in Thailand).",
       "Write down what was said and when, and keep the messages. If they threaten to stop teaching because of the doctor, you can take your child out and report it to the office that licenses the school."],
      "Has any medicine been stopped, or an appointment missed, already?")),

    ("kp_teacher_diagnosis", 40,
     ("ครูช่วยสังเกตได้ แต่บอกว่าเด็กเป็นโรคอะไรไม่ได้ — ตรงนั้นต้องให้หมอตรวจ",
      ["พาไปให้กุมารแพทย์พัฒนาการหรือจิตแพทย์เด็กประเมิน เริ่มที่โรงพยาบาลตามสิทธิได้ เล่าสิ่งที่เห็นทั้งที่บ้านและที่เรียน — หมอดูหลายอย่างประกอบกัน ไม่มีการตรวจอย่างเดียวที่บอกได้ว่าเด็กเป็นสมาธิสั้น",
       "ยังไม่ต้องซื้อวิตามินหรืออาหารเสริม เจาะเลือด หรืองดนมและอาหารหลักตามที่ครูบอก ถามหมอหรือเภสัชกรก่อน · ซื้อมาแล้วให้เก็บใบเสร็จ และเอาฉลากไปให้ดู",
       f"บอกลูกว่าเขาไม่ได้ผิดปกติเพราะคำพูดนั้น · ถ้าถูกบังคับซื้อหรือบังคับตรวจ ขอเหตุผลเป็นตัวหนังสือ แล้วร้องเรียน สคบ. 1166 หรือ {_OPEC}"],
      "ครูเห็นอะไรถึงพูดแบบนั้น และเคยพาไปตรวจกับหมอหรือยัง?"),
     ("A teacher can notice things, but can't diagnose a child — that takes a doctor.",
      ["See a pediatrician or a child psychiatrist or psychologist, and describe what you see at home and what the teacher sees in class. They look at many things together; there is no single test for ADHD.",
       "You don't need to buy vitamins or supplements, get a blood test, or cut out milk or staple foods because a teacher said so. Ask a doctor or pharmacist first. If you already bought something, keep the receipt and show them the label.",
       "Tell your child that those words don't define them. If you're being pushed to buy or to test, ask for the reason in writing, then complain to a consumer agency or the office that licenses the school."],
      "What did the teacher see that led to this, and has a doctor checked yet?")),

    ("kp_child_belittled", 45,
     ("เรื่องนี้ไม่ใช่ความผิดของคุณ — เหนื่อยหรือเจ็บเพราะคำพูดของผู้ใหญ่ บอกได้ ไม่ต้องทนเงียบๆ",
      ["บอกพ่อแม่สั้นๆ ก็พอ เช่น \"หนูไม่ไหวแล้ว อยากให้ช่วย\" พูดไม่ออกก็พิมพ์ส่ง · เงินค่าเรียนเป็นเรื่องที่ผู้ใหญ่จัดการ ไม่ใช่สิ่งที่คุณต้องทนเพื่อใช้คืน",
       "ถ้าพ่อแม่ยังไม่ฟัง บอกผู้ใหญ่อีกคน เช่น ปู่ย่าตายาย ญาติ หรือครูแนะแนว · โทรสายด่วนเด็ก 1387 ได้ ไม่ต้องรอให้หนักกว่านี้",
       f"ครูบอกว่าคุณเป็นโรคอะไร ยังไม่ใช่คำตอบ ต้องให้หมอตรวจ · อยากไปหาหมอก็ขอได้ ไม่ได้แปลว่าอ่อนแอ · อยากคุยกับใครตอนนี้ โทร {MENTAL_TH} ได้ 24 ชม."],
      "ตอนนี้เรื่องไหนหนักที่สุด และมีความคิดอยากทำร้ายตัวเองบ้างไหม?"),
     ("This is not your fault — if an adult's words have worn you down, you can say so. You don't have to carry it quietly.",
      ["Tell your parents in one short line, like \"I can't do this anymore, please help me.\" If it's hard to say, send it as a message. The fees are for the adults to sort out; you don't have to put up with this to pay them back.",
       "If they don't hear you, tell another adult: a grandparent, a relative, a school counsellor. You can also call a child helpline (1387 in Thailand).",
       f"A teacher saying something is wrong with you isn't an answer; only a doctor can check that. Wanting to see one isn't weakness. To talk to someone now, call {MENTAL_TH} in Thailand or 988 in the US, day or night."],
      "Which part is hardest right now, and have you had any thoughts of hurting yourself?")),

    ("kp_teacher_belittles", 45,
     ("ครูเตือนเด็กได้ แต่ด่าให้เด็กรู้สึกไร้ค่าไม่ใช่การสอน — คุณบอกให้หยุดได้",
      ["บอกลูกชัดๆ ว่าเขาไม่ผิดและคุณอยู่ข้างเขา แล้วฟังโดยไม่ซัก · สังเกตว่านอนไม่หลับ ปวดท้องก่อนไปเรียน หรือเก็บตัวไหม",
       "คุยกับครูหรือผู้บริหารว่าห้ามด่าหรือประจานลูก ขอคำตอบเป็นตัวหนังสือ · ถ้ายังเป็นอีก หยุดเรียนที่นั่นได้ เงินที่จ่ายไปแล้วไม่ใช่เหตุผลให้ลูกต้องทน",
       f"จดวันที่และคำพูด เก็บแชทไว้ แล้วแจ้ง {_OPEC} หรือสำนักงานเขตพื้นที่การศึกษา (โรงเรียนรัฐ) · ถ้าลูกซึมหรือพูดว่าไม่อยากอยู่ โทร {MENTAL_TH}"],
      "ลูกเล่าให้ฟังเองไหม และช่วงนี้เขาเปลี่ยนไปตรงไหนบ้าง?"),
     ("A teacher can correct a child, but making them feel worthless isn't teaching — you can put a stop to it.",
      ["Tell your child plainly that it isn't their fault and that you're on their side, then listen without quizzing. Watch for poor sleep, stomach aches before class, or withdrawing.",
       "Tell the teacher or the head that insults and public shaming must stop, and ask for a written answer. If it goes on, you can take your child out; money already paid is no reason for them to endure it.",
       f"Note the dates and the words, keep the messages, and report it to the office that licenses the school. If your child is very low or says they don't want to live, call a crisis line ({MENTAL_TH} in Thailand, 988 in the US)."],
      "Did your child tell you themselves, and what has changed in them lately?")),
]
NAMES = tuple(n for n, *_ in ENTRIES)
RULES = {n: _Rule(n) for n in NAMES}

# บอก AI ว่าควรตอบแนวไหน (app.py) — คำตอบสำรองด้านบนใช้เมื่อไม่มี AI
LLM_NOTE = {
    "kp_treatment_blocked": f"ครูหรือคนที่ไม่ใช่หมอบอกให้เลิกยา/เลิกหาหมอ: บอกชัดว่าอย่าหยุดยาหรือขาดนัดเพราะครูบอก ให้ถามหมอที่รักษา · ถามว่าหยุดไปแล้วหรือยัง และเด็กปลอดภัยไหม ({MENTAL_TH})",
    "kp_teacher_diagnosis": "ครูหรือคนที่ไม่ใช่หมอบอกว่าเด็กเป็นโรค หรือขายอาหารเสริม/ให้เจาะเลือด/งดอาหาร: บอกว่าคำของครูไม่ใช่การวินิจฉัย ให้กุมารแพทย์พัฒนาการหรือจิตแพทย์เด็กตรวจ ยังไม่ต้องซื้อหรือตรวจตามที่ครูบอก · ห้ามวินิจฉัยเองหรือคล้อยตามชื่อโรคนั้น",
    "kp_child_belittled": f"คนพิมพ์น่าจะเป็นเด็กที่ถูกครูด่าหรือทนเงียบเพราะพ่อแม่จ่ายเงินแล้ว: บอกว่าไม่ใช่ความผิดเขา พูดสั้น อ่อนโยน ช่วยหาประโยคบอกพ่อแม่ ถามเรื่องความปลอดภัย · สายด่วนเด็ก 1387 · {MENTAL_TH}",
    "kp_teacher_belittles": "ครูด่าหรือลดค่าลูกของผู้ใช้: ให้บอกลูกว่าไม่ผิด บอกให้ครูหยุด เก็บหลักฐาน และออกจากที่นั่นได้แม้จ่ายเงินแล้ว",
}


# ── สำหรับ AI: เปิดกว้างกว่าตัวจับ ───────────────────────────────────────────────────────────────────────────
# ตัวจับด้านบนเงียบไว้ก่อนเมื่อไม่แน่ใจ และพลาดคำพูดอ้อมได้มาก (31 ธ.ค. 2569: ข้อความอ้อมที่ไม่เคยเห็น 17 ข้อ จับได้ 2)
# AI อ่านความหมายได้เอง จึงบอกแบบมีเงื่อนไข "ถ้าใช่…" ให้ AI ตัดสิน — ผิดก็ไม่เสียหาย เพราะไม่ได้ส่งคำเตือนให้ผู้ใช้
_TOUCHES = _rx(_DOC, _PILL, _PILLS, _CLAIM, _INSULT, r"ซึมเศร้า|รักษา|สมอง|ป่วย|ตรวจเลือด|ด่า|ขู่|ตะคอก|ร้องไห้|ไม่ไหว|ไม่กล้า|เกลียดตัวเอง|เก็บเงิน|ค่าเรียน|ค่าคอร์ส|หัวเราะเยาะ|เยาะเย้ย|ล้อ", r"(?:บอก|พูด|ว่า)(?:ว่า)?(?:ลูก|หลาน|น้อง|หนู|ผม)",
               r"\b(?:doctor|psychiatr\w+|therap\w+|medic\w+|meds|pills|antidepressants?|diagnos\w+|blood test|yell\w*|threat\w*|crying|cried|laugh\w*|my (?:son|daughter|kid|child|nephew|niece)|calls? me)\b")
_SOFT_NOTE = ("ในเรื่องมีครู/ติวเตอร์/โค้ชกับเรื่องสุขภาพหรือความรู้สึกของเด็ก อ่านก่อนว่าเป็นแบบไหน · ถ้าครูแค่สังเกตหรือแนะนำให้พบหมอ = ดีแล้ว สนับสนุน ไม่เตือน · "
              "ถ้าครูบอกให้เลิกยา/เลิกหาหมอ = อย่าหยุดเพราะครูบอก ให้ถามหมอที่รักษา · ถ้าครูบอกว่าเป็นโรคหรือขายของบำรุง = ต้องให้หมอตรวจ ยังไม่ต้องซื้อ · "
              "ถ้าครูด่าหรือขู่จนเด็กโทษตัวเอง = ไม่ใช่ความผิดเด็ก")


def hint(text) -> bool:
    t = str(text or "")[:4000]
    return bool(WHO.search(t) and _TOUCHES.search(t)) and not (STORY.search(t) or ASKER_TEACHES.search(t))


def llm_note(topics, text="") -> str:
    n = next((x for x in topics or () if x in LLM_NOTE), None)
    note = LLM_NOTE[n] if n else _SOFT_NOTE if hint(text) else ""
    return f"[{note} · ไม่กล่าวหาครูว่าทำผิดกฎหมาย และไม่เอ่ยชื่อคนหรือสถาบัน]" if note else ""
