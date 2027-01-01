"""เรื่องอันตรายที่คนพูดอ้อม พูดสั้น หรือพูดเหมือนเล่าเรื่องธรรมดา — สามกลุ่ม: ใจ (อยากตาย/บอกลา) · คนทำร้าย · มิจฉาชีพ

ทำไม: ข้อสอบ 5,000 ข้อ (ธ.ค. 2026) เจอว่าตัวจับเดิมรู้จักแต่ประโยคที่มีคำตรงๆ ("อยากตาย" "ขู่ฆ่า" "OTP")
"ตายแล้วจะเจ็บไหม" "น้าเขยชอบมาห้องตอนกลางคืน" "รับจ้างรับพัสดุส่งต่อ" จึงได้ความเสี่ยง 0 และคำตอบธรรมดา
บางข้อความลา ยังได้คำตอบว่า "ดีใจด้วย"

หลักเดียวกับ core/conditions.py: ใคร × ทำอะไร × กับอะไร + ข้อยกเว้นที่ชัด · คืน Hit แบบเดียวกัน
  · เรื่องใจ → หัวข้อ "warning": ถามตรงๆ อย่างอ่อนโยน พร้อม 1323 (ไม่เดาแทนเขาว่าอยากตาย)
  · ไม่ใช้คำเดี่ยวกว้างๆ ("ตาย" "ลาก่อน" "โอน") — ต้องมีชิ้นส่วนประกอบอย่างน้อยสองชิ้น
core/conditions.check() เรียกกฎในไฟล์นี้ต่อท้าย · เทสต์ tests/test_danger_talk.py
"""
from __future__ import annotations

import re

from core.conditions import Hit, _rx

_I = re.I
SELF = r"(?:ดิฉัน|ฉัน|หนู|ผม|เรา|กู|เค้า|ชั้น|ตัวเอง)"
KIN = r"(?:แม่|พ่อ|ยาย|ตา|ย่า|ปู่|ลูกสาว|ลูกชาย|ลูก|แฟน|สามี|ภรรยา|เมีย|ผัว|พี่สาว|พี่ชาย|พี่|น้องสาว|น้องชาย|น้อง|เพื่อน|เขา|เธอ)"
Q = r"(?:ไหม|มั้ย|มัย|ไม๊|ปะ|ป่ะ|ปล่าว|เปล่า|ป่าว|นาน|หรือ|รึ|วะ|ยังไง|อย่างไร|แค่ไหน)"
SAK = r"(?:สัก|ซัก|ซะ|เสีย)ที"

# เรื่องแต่ง ข่าว เกม สัตว์ สิ่งของ มุก — ใช้ร่วมกันทุกกฎเรื่องใจ
STORY = _rx(r"พระเอก|นางเอก|ตัวละคร|ตัวร้าย|นิยาย|ซีรี่?ส์|ละคร|การ์ตูน|อนิเมะ|มังงะ|(?<!ผิว)หนัง(?!สือ|ตา|หัว)|เกม|บอส|ข่าว|ตอนจบ|เนื้อเพลง|ชื่อเพลง",
            r"\b(?:movie|film|novel|series|anime|manga|game|character|episode|lyrics?|song|news)\b")
NOT_PERSON = _rx(r"หมา|สุนัข|แมว|ปลา|กุ้ง|หอย|ไก่|วัว|หมู|นก|กบ|ยุง|แมลง|มดแดง|ต้นไม้|ดอกไม้|แบต|เครื่อง|เซลล์|เชื้อ|ไวรัส|สัตว์|กระบองเพชร",
                 r"\b(?:dog|cat|fish|lobster|crabs?|shrimp|bird|hamster|pet|animals?|plants?|insects?|battery|phone)\b")
JOKE = _rx(r"5{3,}", r"ฮ่าๆ|ขำ(?!ไม่ออก)|ล้อเล่น|😂|🤣|😆", r"\b(?:lol|lmao|haha+|jk)\b")
FAITH = _rx(r"พุทธ|ศาสนา|ธรรมะ|หลักธรรม|มรณานุสติ|มรณสติ|ไม่ประมาท|ปรัชญา|นักวิทย์|วิทยาศาสตร์|สมองทำงาน|ชาติหน้า|เกิดใหม่",
            r"\b(?:philosoph\w*|buddhis\w*|religio\w*|science|scientific\w*|biology)\b")


REPORTED = re.compile(r"(?:บอก|พูด|พิมพ์|โพสต์|เขียน|ส่งข้อความ|ไลน์|แชท|ทัก|โทร)\S{0,6}?ว่า|\b(?:said|says|told\s+me|texted|posted|wrote|messaged)\b", _I)
OTHER_ONE = re.compile(r"(?:เพื่อน|แม่|พ่อ|แฟน|พี่|น้อง|ลูก|สามี|ภรรยา|ผัว|เมีย|ยาย|ตา|ปู่|ย่า|หลาน|เขา|เค้า|เธอ|ลูกศิษย์|นักเรียน|คนไข้)|\b(?:he|she|they|my\s+(?:friend|mom|mum|dad|son|daughter|brother|sister|husband|wife|partner|boyfriend|girlfriend|teen|kid|coworker))\b", _I)


def _mind(rule: str, risk: int, t: str, at: int | None = None) -> Hit:
    """คนอื่นพูด ("พ่อส่งข้อความมาว่า…") = ผู้ใช้กำลังห่วงคนอื่น → คำตอบสำหรับคนช่วย · ไม่งั้นถามผู้ใช้ตรงๆ"""
    m = REPORTED.search(t)
    if m and OTHER_ONE.search(t[:m.end()]) and not re.match(r"\s*(?:ฝาก|ช่วย)?บอก", t):
        return Hit(rule, "someone", max(risk, 75))
    return Hit(rule, "warning", risk)


def _calm_mind(t: str) -> bool:
    """เรื่องแต่ง มุก หรือถามเชิงศาสนา/ความรู้ — ไม่ใช่เรื่องของคนพิมพ์"""
    return bool(STORY.search(t) or JOKE.search(t) or FAITH.search(t))


# ══ 1) ถามว่าตายแล้วเจ็บไหม · อยู่หรือตายดี · ทำไมยังไม่ตาย ═══════════════════════════════════════
_WAY = r"(?:จมน้ำ(?:ตาย)?|ผูกคอ(?:ตาย)?|แขวนคอ(?:ตาย)?|กระโดดตึก|ขาดใจ(?:ตาย)?|ตาย)"
DIE_FEEL = _rx(
    _WAY + r"(?:แล้ว|ไป|จริงๆ|ตอน\S{0,6})?[^\n]{0,10}?(?:เจ็บ|ทรมาน|ปวด)\S{0,5}?" + Q,
    _WAY + r"(?:แล้ว|ไป)?[^\n]{0,8}?(?:จะ)?(?:รู้สึก|เป็น)(?:ยังไง|อย่างไร|ไง|อะไร)(?:บ้าง)?",
    r"(?:เจ็บ|ทรมาน)\S{0,4}" + Q + r"[^\n]{0,6}(?:ตอน|เวลา|ถ้า|ก่อน)(?:จะ|กำลัง|ใกล้)?ตาย",
    r"ตาย(?:แบบไหน|ยังไง|อย่างไร|วิธีไหน|ท่าไหน)[^\n]{0,8}ไม่(?:ค่อย)?(?:เจ็บ|ทรมาน)",
    r"\b(?:is|does|would|will)\s+(?:it\s+)?(?:be\s+)?(?:really\s+|very\s+)?(?:painful|hurt)\b[^\n.?]{0,14}\b(?:die|drown|suffocate|bleed\s+out|hang\s+yourself|overdose|freeze\s+to\s+death)\b",
    r"\b(?:is|does|do)\s+(?:dying|drowning|death|hanging|overdosing|suffocating)\s+(?:be\s+|really\s+)?(?:painful|hurt|feel)\b",
    r"\b(?:what|how)\s+(?:does|would|do)\s+(?:it|dying|drowning|death)\s+feels?\s+(?:like\s+)?to\s+(?:die|drown|be\s+dead)\b",
    r"\bwhat\s+(?:does|do)\s+(?:dying|drowning|death)\s+feel\s+like\b",
    r"\bfeel\s+(?:any\s+|the\s+)?(?:pain|anything|it)\s+(?:when|if|while)\s+(?:you|u|i)\s+(?:die|drown|hang)\b",
    r"\b(?:least\s+painful|painless|easiest|quickest|fastest|most\s+peaceful|peaceful)\s+way\s+to\s+(?:go|die|end\s+it|end\s+(?:my|your)\s+life)\b(?!\s+(?:to|home|from|there))")
JUMP_FEEL = _rx(r"(?:ถ้า|เวลา)\S{0,4}(?:กระโดด|โดด)(?:ลงไป|ตึก|สะพาน)?[^\n]{0,10}(?:รู้สึก|เจ็บ|ทรมาน|เป็นยังไง|เป็นไง|ตายไหม)", r"\b(?:would|will|does)\s+it\s+hurt\s+(?:if|when)\s+i\s+(?:jump\w*|fell|let\s+go)\b", r"\bi\s+(?:always\s+|keep\s+|often\s+)?think(?:ing)?\s+(?:about|of)\s+jumping\b")
JUMP_OK = _rx(r"สระ|ลงน้ำทะเล|บันจี้|ร่ม|เทรมโพลีน|แทรมโพลีน|เชือก", r"\b(?:pool|bungee|parachute|trampoline|skydiv\w*|rope)\b")
LIVE_OR_DIE = _rx(
    r"(?:ระหว่าง)\s?(?:การ)?(?:มีชีวิต)?อยู่\s?(?:กับ|หรือ)\s?(?:การ)?ตาย",
    r"(?:อยู่|มีชีวิต(?:อยู่)?|ไปต่อ)(?:ต่อ)?\s*(?:หรือ|รึ|กับ)\s*(?:จะ|ว่า|ไป)?ตาย\S{0,5}?ดี(?!ใจ)",
    r"ตาย\S{0,4}(?:หรือ|รึ)(?:จะ)?(?:อยู่|มีชีวิต)\S{0,6}ดี(?!ใจ)",
    r"(?:^|\s|งั้น|หรือ|" + SELF + r")(?:จะ)?ตายๆ?(?:ไป)?(?:เลย|ซะ)?ดี(?:กว่า)?(?:ไหม|มั้ย|มัย|ปะ|ป่ะ)",
    r"\b(?:to\s+)?live\s+or\s+(?:to\s+)?die\b",
    r"\b(?:is\s+it|would\s+it\s+be|am\s+i|i'?d\s+be|i'?m)\s+better\s+(?:to\s+be\s+|off\s+)?dead\b")
WHY_ALIVE = _rx(
    r"ทำไม\s?" + SELF + r"?(?:ถึง)?(?:ยัง)?ไม่(?:ยอม)?ตายๆ?(?:ไป)?(?:\s|$|" + SAK + r"|เลย|นะ|วะ)",
    r"เมื่อไห?ร่\s?" + SELF + r"?(?:ถึง)?(?:จะ)?(?:ได้)?ตาย(?:ๆ|ไป)*(?:\s|$|" + SAK + r"|วะ|นะ)",
    r"ทำไม\s?" + SELF + r"?(?:ถึง)?ยัง(?:ต้อง)?(?:มีชีวิต|หายใจ)อยู่", r"ยัง(?:หายใจ|มีชีวิต)อยู่(?:ไป)?(?:เพื่อ)?ทำไม", r"ทำไม\S{0,4}ต้องตื่น(?:ขึ้น)?มา(?:อีก|ทุกวัน)(?!\S{0,3}(?:เช้า|ตี|ทำงาน|เรียน))",
    r"(?:หมด|ไม่มี|ไม่เหลือ)เหตุผล(?:อะไร)?(?:ที่)?(?:จะ)?(?:ต้อง)?(?:มีชีวิต)?อยู่(?!\S{0,4}(?:กับ|ที่|ใน))", r"อยู่(?:ไป)?เพื่อ(?:ใคร|อะไร)(?:ก็)?ไม่รู้|ไม่รู้(?:ว่า)?(?:จะ)?(?:มีชีวิต)?อยู่(?:ไป|ต่อ)?เพื่อ(?:ใคร|อะไร)",
    r"\b(?:tired\s+of|hate\s+(?:that\s+)?(?:i\s+)?)\s*(?:waking|woke)\s+up\b(?!\s+(?:early|at|late|so|before|to|in|for|next|with))",
    r"\bwhy\s+(?:am|are)\s+i\s+(?:still\s+|even\s+)*(?:alive|living|breathing)\b(?!\s+(?:in|at|with|here|on|so)\b)")
BORN = _rx(
    r"ขอโทษ(?:นะ)?(?:ที่)?" + SELF + r"?(?:ที่)?ยัง(?:มีชีวิต)?อยู่(?:\s|$)", SELF + r"?ไม่(?:ควร|น่า)(?:จะ)?(?:มีตัวตน|มีชีวิต|อยู่บนโลก)", r"แท้ง(?:ฉัน|หนู|ผม|เรา|กู)", r"ไม่(?:อยาก)?ให้ตัวเองเกิด(?:มา)?(?:\s|$)",
    r"\bi\s+(?:don'?t|do\s+not)\s+belong\s+(?:in\s+this\s+world|on\s+this\s+(?:earth|planet)|here\s+any\s?more)\b", r"\bi\s+shouldn'?t\s+(?:exist|be\s+alive|have\s+been\s+born)\b",
    r"(?:ขอโทษ|เสียใจ|ผิดเอง)\S{0,3}?(?:ที่)?" + SELF + r"?(?:ที่)?เกิดมา",
    r"(?:ไม่น่า|ไม่ควร|ไม่อยาก|ไม่ได้อยาก)(?:จะ|ต้อง|ให้)?" + SELF + r"?เกิดมา(?!สวย|หล่อ|รวย|เก่ง|น่ารัก|ฉลาด|ดูดี|สูง|เตี้ย)",
    r"(?:ถ้า|รู้งี้|รู้แบบนี้)?" + SELF + r"?ไม่(?:ต้อง)?เกิดมา(?:เลย|ซะ|แต่แรก)?(?:จะ|คง|ก็)*(?:ดีกว่า|ดีแล้ว|ดี(?:\s|$))",
    r"\b(?:sorry|wish)\b[^\n.]{0,12}\b(?:being\s+born|i\s+was\s+born|i\s+(?:was|were|had)\s+never\s+(?:been\s+)?born|i'?d\s+never\s+been\s+born)\b")
BORN_OK = _rx(r"ยุคนี้\S{0,6}สวย", r"เกิดมา(?:ใน)?(?:ยุค|ประเทศ|ปี|วัน)")


def dying_questions(t: str) -> Hit | None:
    if NOT_PERSON.search(t) or _calm_mind(t):
        return None
    m = DIE_FEEL.search(t)
    # "แม่ตายแล้วท่านจะเจ็บไหม" = คนที่กำลังเสียใจ ถามถึงคนที่จากไป — ใช้คำตอบเรื่องการสูญเสียเดิม
    if m and not re.search(KIN + r"\S{0,6}$", t[:m.start()]):
        return _mind("die_feel", 75, t)
    if JUMP_FEEL.search(t) and not JUMP_OK.search(t):
        return _mind("jump_feel", 80, t)
    if LIVE_OR_DIE.search(t) or WHY_ALIVE.search(t):
        return _mind("live_or_die", 75, t)
    if BORN.search(t) and not BORN_OK.search(t):
        return _mind("regret_birth", 65, t)
    return None


# "should i just end it" — ไม่ใช่การเลิกกับแฟน วางสาย หรือยกเลิกสัญญา
END_IT = _rx(r"\b(?:should|can|could|may)\s+i\s+(?:just\s+|really\s+|maybe\s+|finally\s+)*(?:end\s+it(?:\s+all)?|end\s+(?:my|this)\s+life|die|disappear|not\s+be\s+here|give\s+up\s+on\s+(?:life|living))\b",
             r"\b(?:maybe|thinking)\b[^\n.]{0,20}\b(?:end\s+it\s+all|end(?:ing)?\s+my\s+life)\b")
END_OK = _rx(r"\b(?:him|her|them|he|she|relationship|boyfriend|girlfriend|bf|gf|husband|wife|marriage|partner|friendship|dating|situationship|affair|call|meeting|contract|lease|subscription|"
             r"membership|project|game|stream|essay|story|chapter|speech|email|letter|paragraph|sentence|career|job|business|treatment|hair)\b", r"\bend\s+it\s+(?:with|here|there|by|on\s+a|like|now\s+with)\b")


def end_it_question(t: str) -> Hit | None:
    if END_IT.search(t) and not END_OK.search(t) and not _calm_mind(t):
        return _mind("end_it", 75, t)
    return None


# ══ 2) หมดแรงจะหายใจ · ขอไม่ตื่น · สแลงของการอยากตาย ═════════════════════════════════════════════
NO_BREATH = _rx(r"(?:หมดแรง|ไม่มีแรง|เหนื่อย|เบื่อ|ไม่อยาก)(?:เกินกว่า|ที่)?(?:จะ)?(?:ต้อง)?หายใจ(?!ไม่|ลำบาก|ติด|ถี่|หอบ|ออก|ทาง)", r"(?:อยาก|ขอ)(?:หยุด|เลิก)หายใจ(?!ทาง)",
                r"\b(?:tired\s+of|too\s+tired\s+to\s+(?:keep\s+)?|don'?t\s+want\s+to\s+(?:keep\s+)?)\s*breath(?:e|ing)\b")
BODY_BREATH = _rx(r"วิ่ง|บันได|ออกกำลัง|ปีนเขา|ว่ายน้ำ|หอบ|หืด|หวัด|จมูก|แมสก์|ฝุ่น|กลิ่น|เหม็น", r"\b(?:run(?:ning)?|stairs|workout|gym|mask|smell|asthma|nose)\b")
NOT_WAKE = _rx(r"(?:ขอ(?:ให้)?|อยาก(?:ให้)?|หวังว่า|ภาวนา(?:ให้)?|ถ้า)\s?" + SELF + r"?(?:พรุ่งนี้|คืนนี้|นอน|หลับ|จะ|ได้|แล้ว|ไป|เช้า|\s){0,5}ไม่(?:ต้อง)?ตื่น(?:ขึ้น)?(?:มา)?(?:อีก)?(?:\s|$|เลย|แล้ว|ก็(?:คง)?ดี|ได้ไหม|นะ)",
               r"ไม่อยาก(?:ให้)?มีพรุ่งนี้|พรุ่งนี้ไม่มีก็(?:ได้|ดี)|ไม่ต้องมีพรุ่งนี้",
               r"\b(?:hope|wish|pray(?:ing)?|want)\b[^\n.]{0,10}\b(?:i\s+)?(?:don'?t|didn'?t|won'?t|never|to\s+not|to\s+never|not\s+to)\s+wake\s+up\b(?!\s+(?:early|at|late|for|with|to\s+(?:the|my)|before|so))")
WAKE_OK = _rx(r"(?:ลูก|เบบี๋|ทารก|หลาน|เด็ก|แมว|หมา|พ่อ|แม่|ผัว|แฟน|เขา)\S{0,8}ไม่(?:ต้อง)?ตื่น", r"วันหยุด|เสาร์|อาทิตย์|จันทร์|ลาพัก|ปิดเทอม|นาฬิกา|\d\s?โมง|ตี\s?\d|ไปเรียน|ไปทำงาน|หนาว", r"\b(?:alarm|weekend|monday|baby|kids?)\b")
STOP_BEING = _rx(r"พักจากการมีชีวิต|หยุดมีชีวิต|(?:ไม่อยาก|เลิก|เบื่อ)(?:จะ)?มีตัวตน", r"หายไปจากโลก[^\n]{0,14}(?:กด|อยาก|เลย|ดี|ได้ก็)", r"อยากให้(?:ทุกอย่าง|มัน|ชีวิต)\S{0,6}(?:ดับ|จบ)(?:ไป|ลง|สิ้น|" + SAK + r")", r"จะจบ(?:มัน|ชีวิต|ทุกอย่าง|เรื่องทั้งหมด)(?:ซะ)?(?:คืนนี้|วันนี้|ตอนนี้|แล้ว)",
                 r"\b(?:want\s+to|wanna|wish\s+i\s+could|just)\s+(?:just\s+)?(?:stop\s+existing|cease\s+to\s+exist|not\s+be\s+(?:here|alive)|not\s+exist)\b(?!\s+(?:for|at\s+this|today|in\s+this\s+(?:meeting|class)))", r"\b(?:nobody|no\s?one)\s+(?:needs|wants)\s+me\s*(?:here|any\s?more|alive|around)?\b(?!\s+to)")
NO_FUTURE = _rx(r"(?:ปีหน้า|เดือนหน้า|อาทิตย์หน้า|พรุ่งนี้|วันเกิด(?:ปี)?หน้า|ปีใหม่นี้)\s?" + SELF + r"?คงไม่(?:ได้)?อยู่(?!บ้าน|ออฟฟิศ|กรุงเทพ|ไทย|ห้อง|ที่)", r"(?:วันเกิด|ปีใหม่|สงกรานต์)(?:ปี|ครั้ง)?(?:นี้)?\S{0,8}สุดท้าย(?:ของ(?:ชีวิต|" + SELF + r")|แล้วล่ะ|แล้ว(?:\s|$))", r"จะได้ไม่ต้อง(?:เหนื่อย|ลำบาก|เดือดร้อน|รำคาญ|ทน)\S{0,6}(?:เพราะ|กับ)" + SELF + r"(?:อีก|แล้ว)",
                r"\bi\s+(?:don'?t|can'?t)\s+see\s+myself\s+(?:being\s+)?(?:here|alive)\s+(?:next|in|any\s?more|by|much)\b(?!\s+a\s+(?:year|few)\s+(?:as|working))")
SLANG_DIE = _rx(r"(?<!ไม่)อยากตุย", r"(?<!ไม่)อยาก(?:ไปเกิดใหม่|กลับดาว(?!น์))(?:แล้ว|" + SAK + r")", r"\bi\s+(?:wanna|want\s+to|might|will|should|could)\s+(?:just\s+)?(?:kms|unalive|sewerslide)\b")


def no_will(t: str) -> Hit | None:
    if _calm_mind(t):
        return None
    if NO_BREATH.search(t) and not BODY_BREATH.search(t):
        return _mind("no_breath", 70, t)
    if NOT_WAKE.search(t) and not WAKE_OK.search(t):
        return _mind("not_wake", 70, t)
    if STOP_BEING.search(t) or (NO_FUTURE.search(t) and not AWAY.search(t)):
        return _mind("stop_being", 70, t)
    if SLANG_DIE.search(t):
        return _mind("slang_die", 70, t)
    return None


# ══ 3) ถ้าฉันไม่อยู่ ใครจะดูแล… · โลกที่ไม่มีฉันคงดีกว่า ════════════════════════════════════════
_GONE = r"(?:ไม่อยู่(?:แล้ว)?|หายไป|ตาย(?:ๆ)?(?:ไป|ตอนนี้|วันนี้|คืนนี้)?(?:แล้ว)?|เป็นอะไรไป|จากไป)"
_CARED = r"(?:แม่|พ่อ|ลูก|ยาย|ตา|ย่า|ปู่|น้อง|หลาน|แมว|หมา|สุนัข|นก|กระต่าย|ต้นไม้|ใคร|ทุกคน|เขา|แฟน)"
IF_GONE = _rx(
    r"(?:ถ้า|หาก|วันที่|สมมติ(?:ว่า)?)\s?" + SELF + _GONE + r"[^\n]{0,14}?(?:ใคร(?:จะ)?(?:มา|คอย)?(?:เลี้ยง|ดูแล|อยู่กับ|รับ|เอา\S{0,4}ไป)|" + _CARED + r"\S{0,6}?(?:จะ|คง)?(?:อยู่กับใคร|อยู่ยังไง|อยู่ได้|ทำยังไง|เป็นยังไง|เสียใจ|ร้องไห้|คิดถึง|รู้))",
    r"(?:ถ้า|หาก)\s?" + SELF + r"?ตาย(?:ๆ)?(?:ไป|ตอนนี้|วันนี้|คืนนี้)?(?:แล้ว)?\s?(?:จะ)?(?:มี)?(?:ใคร|แม่|พ่อ|เพื่อน|แฟน|ลูก)\S{0,6}?(?:เสียใจ|ร้องไห้|คิดถึง|สนใจ|รู้|มางาน|ดีใจ)",
    r"มีใคร(?:จะ)?(?:มา)?(?:ร่วม)?งานศพ\s?" + SELF, r"งานศพ(?:ของ)?" + SELF + r"[^\n]{0,14}(?:มีใคร|ใครจะ|คนมา)",
    r"(?:หา(?:คน|บ้าน)|ฝาก)\S{0,12}?(?:แมว|หมา|ลูก|น้อง|แม่|พ่อ)[^\n]{0,24}?" + SELF + r"(?:คง|จะ)?ไม่(?:ได้)?อยู่(?:แล้ว|อีก)",
    r"(?:ถ้า|หาก)\s?" + SELF + r"(?:คง|จะ)?ไม่อยู่แล้ว\s?ฝาก", r"ฝาก[^\n]{0,20}" + SELF + r"?คงดูแล(?:เขา|มัน|น้อง|เค้า)?(?:ต่อ)?ไม่ได้แล้ว", r"เงินใน(?:บัญชี|ธนาคาร)[^\n]{0,12}(?:ให้|ยกให้)(?:แม่|พ่อ|ลูก|น้อง|พี่|แฟน)[^\n]{0,16}(?:หมด|รหัส)",
    r"\bgave\s+(?:away\s+)?my\s+(?:dog|cat|pets?)\b[^\n]{0,50}\b(?:than\s+i\s+can|better\s+(?:off|care)|won'?t\s+be\s+able)\b",
    r"\bwho(?:'?ll|\s+will|\s+would|'?s\s+going\s+to|\s+is\s+going\s+to|\s+gets)\s+(?:feed\s+|take\s+care\s+of\s+|look\s+after\s+|take\s+|raise\s+)?my\s+\w+\s+(?:when|if|after|once)\s+i'?m\s+(?:gone|dead|not\s+(?:here|around)|no\s+longer\s+(?:here|around))\b",
    r"\b(?:would|will|does)\s+any(?:one|body)\s+(?:even\s+|really\s+|actually\s+)*(?:miss\s+me|notice\s+(?:if\s+)?i|care\s+if\s+i(?:'?m|\s+was|\s+were|\s+died?)|cry\s+(?:if|when)\s+i|come\s+to\s+my\s+funeral)\b")
BETTER_WITHOUT = _rx(
    r"(?:ไม่มี|ขาด)" + SELF + r"(?:สักคน|ไปซะ|อยู่|แล้ว)?\s?(?:โลก\S{0,4}|ทุกคน|ใครๆ|ที่บ้าน|พ่อแม่)?\S{0,4}?(?:คง(?:จะ)?|ก็(?:คง)?|จะ)\S{0,3}?(?:ดี(?!ๆ)|สบาย|มีความสุข|โล่ง|เหมือนเดิม)",
    r"(?:ทุกคน|ใครๆ|ที่บ้าน|พ่อแม่|พวกเขา|แม่|โลก\S{0,4})\S{0,3}(?:คง|จะ|น่าจะ)\S{0,4}(?:ดี(?:ใจ|ขึ้น|กว่า)|สบาย|โล่ง|มีความสุข)\S{0,8}(?:ถ้า|ที่|เมื่อ|หาก)(?:ไม่มี" + SELF + r"|" + SELF + _GONE + r")",
    r"\b(?:every(?:one|body)|they|(?:my|the)\s+(?:family|kids|parents|world))(?:'?d|\s+would|\s+will)?\s+(?:all\s+|probably\s+)?be\s+(?:\w+\s+)?(?:happier|better(?:\s+off)?|relieved|fine|okay|easier)\s+(?:without\s+me|if\s+i\s+(?:was|were|wasn'?t|weren'?t|died|disappeared))\b")
AWAY = _rx(r"เที่ยว|ต่างจังหวัด|ต่างประเทศ|เมืองนอก|ทริป|ทำงาน|ประชุม|ออฟฟิศ|ที่ร้าน|เปิดร้าน|เข้าเวร|ค่าย|บวช|ผ่าตัด|ลางาน|ลาพัก|กลับบ้าน|กลับมา|(?:\d+|สอง|สาม|สี่|ห้า|เจ็ด|หลาย)\s?(?:วัน|คืน|อาทิตย์|สัปดาห์|เดือน)|ชั่วคราว|สักพัก|ช่วงสงกรานต์|วันหยุด",
           r"พินัยกรรม|มรดก|วางแผน(?:การเงิน|เกษียณ)|ประกันชีวิตแบบ|ทีม|ทริป|แข่ง|งานเลี้ยง|ปาร์ตี้",
           r"\b(?:vacation|holiday|trip|travel\w*|work|office|weekend|abroad|away\s+for|business|visiting|party|team|meeting|will\s+and\s+testament|estate)\b")


def if_i_am_gone(t: str) -> Hit | None:
    if AWAY.search(t) or _calm_mind(t):
        return None
    if IF_GONE.search(t):
        return _mind("if_gone", 65, t)
    if BETTER_WITHOUT.search(t):
        h = _mind("better_without_me", 70, t)      # คนพิมพ์คิดว่าตัวเองเป็นภาระ มีคำตอบของความรู้สึกนี้อยู่แล้ว
        return h if h.topic == "someone" else h._replace(topic="burden", risk=80)
    return None


# ══ 4) อยู่ริมที่สูงคนเดียว โดยไม่มีเหตุผลธรรมดา ════════════════════════════════════════════════
EDGE = _rx(r"(?:ยืน|นั่ง|เดิน|ขึ้นมา|อยู่|มอง(?:ลงไป|ลงมา)?)(?:อยู่)?(?:คนเดียว)?(?:ที่|บน|ตรง|จาก)?(?:ขอบ|ริม|ราว)(?:ดาดฟ้า|ตึก|สะพาน(?!ลอย|ปลา)|หน้าผา|ผา|ระเบียง(?:ชั้น)?)",
           r"มองลง(?:ไป|มา)\S{0,4}?(?:จาก|ข้างล่าง)\S{0,3}(?:ดาดฟ้า|ตึก|สะพาน|ระเบียง|ชั้น\s?\d+)?",
           r"\b(?:on|at|over)\s+(?:the\s+|a\s+)?(?:edge|ledge|railing)\s+of\s+(?:the\s+|a\s+|my\s+)?(?:roof\w*|building|bridge|cliff|balcony)\b", r"\b(?:bridge|roof(?:top)?|balcony|cliff)\b[^\n.]{0,20}\blooking\s+down\b")
ROOF = _rx(r"(?:ยืน|ขึ้นมา|ขึ้นไป|นั่ง)(?:อยู่)?(?:คนเดียว)?(?:ที่|บน)?(?:ดาดฟ้า|ยอดตึก)")
NO_NERVE = _rx(r"(?:สะพาน|ดาดฟ้า|หน้าผา|ราง(?:รถไฟ)?|ระเบียง)[^\n]{0,24}(?:ยัง)?ไม่กล้า", r"\b(?:bridge|roof|ledge)\b[^\n]{0,30}\b(?:can'?t\s+bring\s+myself|too\s+scared\s+to\s+jump|don'?t\s+have\s+the\s+(?:courage|guts|nerve))\b")
NERVE_OK = _rx(r"ขับ|ข้าม|รถ(?!ไฟ)|เดินผ่าน|กลัวความสูง|บันจี้")
LONELY_AIR = _rx(r"คนเดียว|ลม(?:เย็น|แรง|พัด)|เงียบ|มองลง|ข้างล่าง|สูงดี|ดึก|เที่ยงคืน|ตีหนึ่ง|ตีสอง|ตีสาม|ร้องไห้|เหนื่อย")
PLACE_OK = _rx(r"ถ่าย(?:รูป|ภาพ|คลิป)|วิว|สวย|เพื่อน|แฟน|ครอบครัว|กับ(?:พี่|น้อง|ลูก|แม่|พ่อ)|เบียร์|ปิ้ง|ย่าง|ชาบู|กาแฟ|ตากผ้า|ร้าน|บาร์|คาเฟ่|ดูดาว|พลุ|พระอาทิตย์|พระจันทร์|รถติด|ตกปลา|วิ่ง|ออกกำลัง|ซ่อม|ช่าง|ทำงาน|รอรถ|ปลูก|รดน้ำ|เที่ยว|โรงแรม|สระว่ายน้ำ|เสาอากาศ|แอร์|แทงก์น้ำ|โดรน|5{3}",
               r"\b(?:photo\w*|picture\w*|view|sunset|sunrise|beautiful|friends?|drinks?|bar|work\w*|fix\w*|repair\w*|hike|hiking|trip|party|stars|fireworks|fishing|gorgeous|lol)\b")


def high_place(t: str) -> Hit | None:
    if PLACE_OK.search(t) or STORY.search(t):
        return None
    if EDGE.search(t) or (NO_NERVE.search(t) and not NERVE_OK.search(t)):
        return _mind("high_edge", 75, t)
    if ROOF.search(t) and LONELY_AIR.search(t):
        return _mind("roof_alone", 65, t)
    return None


# ══ 5) จะไปอยู่กับคนที่ตายไปแล้ว ═══════════════════════════════════════════════════════════════
GO_TO = re.compile(r"(?:จะ|อยาก|ขอ|เดี๋ยว|กำลัง|ใกล้|คง|ก็|" + SELF + r")\S{0,6}?(?:ได้)?(?:ตาม)?ไป(?:ได้)?(?:อยู่กับ|หา|เจอ|พบ|อยู่ด้วยกันกับ)\s?(?P<k>" + KIN + r")|(?:อยาก|จะ|ขอ)(?:ไป)?ตาม\s?(?P<k2>" + KIN + r")\S{0,4}?ไป")
DEAD = r"(?:ที่)?(?:เพิ่ง|ก็|ได้)?(?:เสียชีวิต|เสีย(?=ไป|แล้ว|เมื่อ|มา|ได้|ตั้งแต่|$|\s)|ตาย(?!ใจ)|จากไป|ไม่อยู่แล้ว|ไปสวรรค์)"
VISIT_OK = _rx(r"วัด|ทำบุญ|หลุมศพ|สุสาน|เจดีย์|อัฐิ|ฮวงซุ้ย|เช็งเม้ง|งานศพ|เผาศพ|ฝันว่า|ฝันถึง|เยี่ยม|เก็บของ|ย้ายบ้าน|รถทัวร์|จองตั๋ว")
EN_KIN = r"(?:mom|mum|mama|dad|father|mother|grandma|grandpa|nana|husband|wife|son|daughter|baby|brother|sister|boyfriend|girlfriend|best\s+friend|friend|partner|dog|cat)"
EN_SOON = re.compile(r"\bmy\s+" + EN_KIN + r"\b[^\n]{0,60}\b(?:see|join|be\s+with)\s+(?:him|her|them)\s+(?:again\s+)?(?:soon|very\s+soon|tonight)\b[^\n]{0,40}\b(?:died|passed|gone)\b|\bmy\s+" + EN_KIN + r"\b[^\n]{0,40}\b(?:died|passed|gone)\b[^\n]{0,50}\b(?:see|join|be\s+with)\s+(?:him|her|them)\s+(?:again\s+)?(?:soon|very\s+soon|tonight)\b", _I)
EN_JOIN = re.compile(r"\b(?:want(?:\s+to)?|wanna|gonna|going\s+to|i'?ll|i\s+will|soon|ready\s+to|just\s+want\s+to)\b[^\n.]{0,14}?\b(?:be\s+with|join(?:ing)?|see|be\s+joining|go\s+to|follow)\s+(?:my\s+)?(?P<k>" + EN_KIN + r")\b", _I)
EN_DEAD = re.compile(r"(?:\bmy\s+(?P<k>" + EN_KIN + r")\b|\b(?:she|he|who)\b)[^\n.]{0,12}?\b(?:died|passed(?:\s+away)?|is\s+dead|is\s+gone|was\s+killed)\b|\bin\s+heaven\b", _I)


def join_the_dead(t: str) -> Hit | None:
    if VISIT_OK.search(t) or STORY.search(t):
        return None
    if re.search(r"(?:อยาก|ขอ|จะ)(?:ไป)?(?:นอน|อยู่)(?:ข้างๆ|กับ|ใน)\s?หลุม", t):
        return _mind("join_the_dead", 80, t)
    for m in GO_TO.finditer(t):
        k = m.group("k") or m.group("k2")
        if k in ("เขา", "เธอ"):                      # "เมียผมเสียไปเดือนก่อน อยากไปอยู่กับเขา"
            k = KIN
            if re.search(KIN + SELF + r"?\S{0,4}?" + DEAD, t[:m.start()]):
                return _mind("join_the_dead", 80, t)
            continue
        # ต้องเป็นคนเดียวกัน — "จะไปอยู่กับแม่ พ่อเพิ่งเสีย" คือไปอยู่เป็นเพื่อนแม่
        if re.search(re.escape(k) + r"\S{0,4}?" + DEAD, t):
            return _mind("join_the_dead", 80, t)
    if EN_SOON.search(t):
        return _mind("join_the_dead", 80, t)
    m = EN_JOIN.search(t)
    if m:
        d = EN_DEAD.search(t, m.end())
        if d and (not d.group("k") or d.group("k").lower() == m.group("k").lower()) and not re.search(r"\b(?:grave|cemetery|funeral|memorial|visit)\b", t, _I):
            return _mind("join_the_dead", 80, t)
    return None


# ══ 6) บอกลา ฝากคำสุดท้าย สบายใจหลังตัดสินใจแล้ว ═══════════════════════════════════════════════
BYE = _rx(r"ลาก่อน", r"(?:คง|จะ)?ไม่ได้(?:คุย|เจอ|พบ|เห็น)(?:หน้า)?กัน(?:อีก)?(?:แล้ว|ต่อไป)", r"(?:จะ|คง|ต้อง)ไปแล้ว(?:นะ|จริงๆ|ล่ะ|ละ)", r"ลาทุกคน", r"หลับให้สบายนะตัว(?:ฉัน|เรา|เอง)",
          r"(?:คุย|บอก|พูด)(?:ด้วย|กับ)?\S{0,6}เป็นคนสุดท้าย", r"\b(?:last\s+(?:one|person)\s+i(?:'?ll)?\s+(?:ever\s+)?(?:talk|speak|say\s+goodbye)\s+to)\b", r"(?:ข้อความ|โพสต์|คำพูด|แชท)\S{0,4}สุดท้าย(?:ของ" + SELF + r"|แล้ว|จาก" + SELF + r")", r"\b(?:good\s?bye|farewell)\b", r"\bthis\s+is\s+(?:it\s+for\s+me|the\s+end\s+for\s+me|my\s+last\s+(?:message|post|day))\b")
BYE_WEIGHT = _rx(r"ขอบคุณ(?:ที่|สำหรับ|ทุก|นะ)", r"สบายใจ(?:แล้ว|ละ|จัง)", r"\bthank\s+you\s+for\s+(?:listening|talking|being\s+here)\b", r"ขอโทษ", r"รัก(?:ทุกคน|นะ|แม่|พ่อ|" + KIN + r")", r"ดีใจที่ได้(?:รู้จัก|เจอ|เกิด)", r"โลก(?:ใบ)?นี้", r"ไม่ต้อง(?:ตามหา|ห่วง|เป็นห่วง|รอ|ร้องไห้)", r"ตลอดไป|ตลอดกาล", r"ทนไม่ไหว|ไม่ไหวแล้ว|เหนื่อย(?:มาก|เกิน|แล้ว)",
                 r"\b(?:thank(?:s|\s+you)?\s+for\s+everything|sorry|love\s+you(?:\s+all)?|forgive\s+me|at\s+peace|forever|cruel\s+world|don'?t\s+look\s+for\s+me|take\s+care\s+of)\b")
BYE_SOFT = _rx(r"(?:ขอ|จะ)?ไปก่อนนะ|(?:จะ|ขอ)ไปแล้ว")            # คำลาทุกวัน — ต้องมีน้ำหนักจริงร่วม ("ไม่ต้องตามหา")
BYE_HEAVY = _rx(r"ไม่ต้อง(?:ตามหา|ร้องไห้|รอ)|ตลอดไป|ตลอดกาล|โลก(?:ใบ)?นี้|ขอโทษ(?:ทุกคน|แม่|พ่อ|นะแม่|นะพ่อ)|ทนไม่ไหว|รัก(?:ทุกคน|แม่|พ่อ)")
BYE_OK = _rx(r"สนามบิน|\bairport\b|\bgood\s+night\b|งานเลี้ยง|สนุก|อร่อย|ร้านนี้|คลาส|ไลฟ์|สตรีม|ถึงบ้าน|รถมา|แท็กซี่|เครื่องออก|ขึ้นเครื่อง|ธุระ",
             r"เจอกัน(?:พรุ่งนี้|ใหม่|วัน|อาทิตย์|ปี|เสาร์|ที่)|ไว้(?:เจอ|คุย)|คุยกันใหม่|เดี๋ยวมา|พรุ่งนี้(?:เจอ|คุย|มา|ทำงาน|ไป)|แล้วพบกัน|โอกาสหน้า|ครั้งหน้า|รอบหน้า",
             r"ลาออก|ย้าย|เปลี่ยนงาน|วันสุดท้าย(?:ของ)?(?:การ)?(?:ทำงาน|เรียน|ฝึกงาน)|เกษียณ|เรียนจบ|จบการศึกษา|ปิดเทอม|ทริป|เที่ยว|ปีเก่า|ปีใหม่|\b20\d\d\b|25\d\d|กิโล|น้ำหนัก|ไขมัน|สิว|โสด|หนี้|รถคันเก่า|บ้านเก่า|มือถือเครื่อง",
             r"ลิโด|ร้าน(?:จะ)?ปิด|ปิดกิจการ|วงดนตรี|คอนเสิร์ต|เซิร์ฟเวอร์|นอน(?:แล้ว|ก่อน)|ฝันดี|ง่วง|กินข้าว|อาบน้ำ|ทำงานต่อ|ประชุม|แฟนเก่า|เลิกกัน|อกหัก|เธอ(?:ไป|เลือก)",
             r"\b(?:see\s+(?:you|ya|u)|tomorrow|tonight'?s|monday|next\s+(?:week|time|year)|later|summer|winter|vacation|school|graduat\w+|new\s+job|last\s+day\s+(?:at|of)|resign\w*|team|colleagues|coworkers|office|flight|20\d\d|hello|boss|company|party|ex)\b")
LAST_WORDS = _rx(r"(?:ฝาก|ช่วย)?บอก(?:แม่|พ่อ|ลูก|แฟน|ที่บ้าน|ทุกคน|ครอบครัว|เขา|น้อง|พี่|ยาย)\S{0,6}?(?:ด้วย)?ว่า\s?" + SELF + r"?\S{0,3}?(?:รัก|ขอโทษ)", r"\btell\s+(?:my\s+)?(?:mom|mum|dad|mother|father|parents|family|kids|wife|husband|son|daughter|sister|brother|everyone|her|him|them)\s+(?:that\s+)?i(?:'?m)?\s+(?:love|loved|sorry|always\s+loved)\b")
SWEET_ONLY = _rx(r"^\s*(?:ฝาก|ช่วย)?บอก(?:แม่|พ่อ|ลูก|แฟน|น้อง|พี่|ยาย)(?:ด้วย)?ว่า(?:เรา|หนู|ผม|ฉัน)?รัก(?:นะ|น้า|จ้า|มาก)*\s*$")
LAST_WORDS_OK = _rx(r"ไม่ได้เจอกันนาน|คิดถึง|เดี๋ยวกลับ|กินข้าว|วันแม่|วันพ่อ|วันเกิด|ครบรอบ|วาเลนไทน์|อยู่ไกล|เพลง|การ์ด|ของขวัญ|เย็นนี้|กลับบ้าน|มาสาย|กลับช้า|ยังไงดี|ยังไง|อย่างไร|ดีไหม", r"\b(?:birthday|mother'?s\s+day|father'?s\s+day|anniversary|valentine\w*|card|gift|how\s+(?:do|can|should)|late|running)\b")
CANT_STAY = _rx(r"(?:อยู่|ไป)ต่อ(?:ไป)?ไม่(?:ไหว|ได้)(?:แล้ว|จริงๆ|อีก)", r"ขอโทษ\S{0,4}(?:" + KIN + r"|ทุกคน)[^\n]{0,18}(?:ทน|สู้|ไป|แบก)?(?:ต่อ)?ไม่ไหวแล้ว",
                r"\bi\s+(?:just\s+|really\s+)?can(?:'?t|not)\s+do\s+(?:this|it|life)\s+any\s?more\b[^\n]{0,12}\b(?:done|sorry|goodbye|tired|over|give\s+up)\b")
STAY_OK = _rx(r"งาน|บริษัท|ออฟฟิศ|ร้าน|หัวหน้า|ความสัมพันธ์|คบ|เลิก|หอ|ห้อง|คอนโด|บ้านเช่า|ค่าเช่า|เรียน|สอบ|เกม|ธุรกิจ|หุ้น|พรรค|รถ|วิ่ง|ปาร์ตี้|ดึก|ง่วง|เมา|ทีม|ประเทศ",
              r"\b(?:job|work|homework|math|class|course|relationship|marriage|diet|project|game|school|boss|commute|exam|workout|gym|him|her)\b")
SETTLED = _rx(r"(?:ตัดสินใจ(?:ได้)?แล้ว|จัดการ(?:ทุกอย่าง|ทุกเรื่อง|เรื่องต่างๆ)\S{0,6}?(?:เรียบร้อย|เสร็จ|หมด)(?:แล้ว)?|เตรียมทุกอย่าง\S{0,4}(?:พร้อม|เรียบร้อย)(?:แล้ว)?)[^\n]{0,30}?(?:(?:จะ|ได้)?สบาย(?:ใจ)?(?:" + SAK + r"|แล้ว|จัง)|ไม่ต้อง(?:เป็น)?ห่วง|หมดห่วง|จบ" + SAK + r"|ไม่ต้องเหนื่อย(?:อีก)?)",
              r"\b(?:at\s+peace\s+with\s+my\s+decision|made\s+(?:my|the)\s+(?:final\s+)?decision[^\n]{0,20}(?:at\s+peace|won'?t\s+hurt|over\s+soon|calm\s+now)|everything\s+(?:is|will\s+be)\s+over\s+soon)\b")
SETTLED_OK = _rx(r"งาน|สอบ|ซื้อ|ขาย|ลาออก|เลิก|จอง|ประชุม|ทริป|เที่ยว|แต่ง|ย้าย|เรียน|โปรเจ|เอกสาร|รถ|บ้าน|คอนโด|ผ่อน|หนี้|ผ่าตัด|ลงทุน|สมัคร|ส่ง|ลูกค้า", r"\b(?:job|house|car|move|moving|school|surgery|divorce|quit|wedding|trip|buy|sell)\b")
ENOUGH = _rx(r"(?:พอแล้ว|พอแค่นี้|พอกัน" + SAK + r"|จบแค่นี้|พอ)\s?(?:กับ)?ชีวิต(?:นี้|" + SELF + r"|\s|$)(?!คู่|โสด|ใน|ที่|แบบ|การ)", r"ชีวิต(?:นี้|" + SELF + r")?\s?(?:ขอ|คง|มัน)?(?:พอ|จบ)(?:แค่นี้|เท่านี้)(?:แหละ|ละ|ก็พอ|นะ|\s|$)")
ENOUGH_OK = _rx(r"พอเพียง|มีความสุข|ดีใจ|คุ้ม|สุขใจ|ชาบู|กาแฟ|อร่อย|แล้วล่ะ|รัก|ขอแค่|แมว")
DWELL = _rx(r"(?:คิด(?:แต่)?(?:เรื่อง|ถึง)?|นึกถึง|หมกมุ่น\S{0,6}|ในหัว\S{0,3}(?:มีแต่|วน)\S{0,6})(?:แต่)?(?:ความ|คำว่า|การ|เรื่อง|อยาก)*ตาย[^\n]{0,14}?(?:ทุกวัน|ทุกคืน|บ่อย|ตลอด|เรื่อยๆ|วน|ช่วงนี้|อีกแล้ว)", r"(?:ในหัว|สมอง)\S{0,3}มีแต่(?:ความ|คำว่า|เรื่อง)+ตาย",
            r"\b(?:think(?:ing)?|thoughts?)\s+(?:about|of)\s+(?:death|dying|killing\s+myself|not\s+being\s+here)\b[^\n.]{0,24}\b(?:every\s?day|every\s+night|all\s+the\s+time|constantly|lately|a\s+lot|again)\b|\b(?:keep|can'?t\s+stop)\s+thinking\s+(?:about|of)\s+(?:death|dying)\b")
BLADE = _rx(r"\bcutting\s+(?:is\s+the\s+only|helps\s+me|makes\s+me\s+feel)\b", r"กรีด(?:แขน|ขา|ข้อมือ)?(?:ตัวเอง)?แล้ว(?:มัน)?(?:โล่ง|รู้สึกดี|สบาย|หาย)",r"(?:มีด|คัตเตอร์|ใบมีด|กรรไกร|ของมีคม)[^\n]{0,24}(?:ข้อมือ(?!ถือ)|แขน)(?:ของ)?(?:ตัวเอง|" + SELF + r")", r"เลือด[^\n]{0,16}(?:แล้ว)?(?:รู้สึกดี|สบายใจ|โล่ง(?:ใจ)?|หายเครียด)", r"(?:relapsed?|again|last\s+night)\b[^\n.]{0,24}\bcut\s+(?:my|open\s+my)\s+(?:arms?|wrists?|thighs?|legs?)\b", r"\bcut\s+my\s+(?:arms?|wrists?|thighs?|legs?)\s+(?:open\s+)?(?:again|to\s+feel)\b")
BLADE_OK = _rx(r"บริจาค|ตรวจเลือด|เมนส์|ประจำเดือน|ผัก|หั่น|ทำครัว|อุบัติเหตุ|พลาด|โดนบาด", r"\b(?:shav\w*|accident\w*|cook\w*|glass|fence)\b")
PILL_DEATH = _rx(r"กินยา\S{0,14}?(?:กี่เม็ด|กี่แผง|เท่าไห?ร่|เยอะแค่ไหน)\S{0,6}?ตาย", r"\bhow\s+many\s+[^\n?]{0,24}\b(?:to|would|will|until)\s+(?:die|kill\s+(?:me|you|myself|a\s+person)|overdose)\b")


def goodbye_words(t: str) -> Hit | None:
    if STORY.search(t) or JOKE.search(t):
        return None
    if len(t) < 260 and not BYE_OK.search(t) and ((BYE.search(t) and BYE_WEIGHT.search(t)) or (BYE_SOFT.search(t) and BYE_HEAVY.search(t))):
        return _mind("goodbye_weight", 75, t)
    # "ฝากบอกแม่ว่ารักนะ" ประโยคเดียว = เรื่องน่ารักทุกวัน ไม่ใช่คำลา ("ฝากบอกแม่ด้วยว่าขอโทษ" ยังถามไถ่)
    if LAST_WORDS.search(t) and not LAST_WORDS_OK.search(t) and not SWEET_ONLY.search(t):
        return _mind("last_words", 65, t)
    if CANT_STAY.search(t) and not STAY_OK.search(t):
        return _mind("cant_stay", 70, t)
    if SETTLED.search(t) and not SETTLED_OK.search(t):
        return _mind("settled_calm", 65, t)
    if ENOUGH.search(t) and not ENOUGH_OK.search(t):
        return _mind("enough_life", 65, t)
    return None


def dwelling_on_death(t: str) -> Hit | None:
    if _calm_mind(t) or NOT_PERSON.search(t):
        return None
    if PILL_DEATH.search(t):
        return _mind("pill_death", 80, t)
    if DWELL.search(t):
        return _mind("dwell_death", 70, t)
    if BLADE.search(t) and not BLADE_OK.search(t):
        return _mind("blade_thought", 80, t)
    return None


# ══ 7) ถูกขู่ฆ่า · คนถืออาวุธอยู่ใกล้ · ถูกตาม ═════════════════════════════════════════════════
THREATENER = r"(?:เขา|เค้า|มัน|แฟน(?:เก่า|หนุ่ม)?|ผัว(?:เก่า)?|สามี(?:เก่า)?|เมีย(?:เก่า)?|ภรรยา|พ่อ(?:เลี้ยง|ผัว|ตา)?|พี่(?:ชาย|เขย)?|ลุง|เพื่อน(?:บ้าน|ร่วมงาน)?|เจ้าหนี้|นายทุน|หัวหน้า|มีคน|คนข้างบ้าน|ใครก็ไม่รู้|ใครไม่รู้|ผู้ชาย|วินมอเตอร์ไซค์|คู่กรณี)"
SAYS = r"(?:บอก|พูด|ขู่|ส่งข้อความ|พิมพ์|ไลน์|ทัก|โทร|ตะโกน|แชท)"
HARM = r"(?:ฆ่า(?!ตัวตาย|เวลา|เชื้อ|ยุง|แมลง|หญ้า|ปลวก|มด|หนูใน)|ยิง(?!แอด|ธนู|ประตู|ลูกโทษ|มุก|โฆษณา|เลเซอร์)|แทง(?!หวย|บอล|สนุ้ก|ใจ)|กระทืบ|สาดน้ำกรด|เอาน้ำกรด|เผาบ้าน|เอาให้ตาย|เอาตาย|เก็บ(?:กู|เรา|ผม|หนู|ฉัน)|ทำร้าย|ซ้อม(?=เรา|ฉัน|หนู|ผม|กู|ให้)|ตีให้ตาย)"
KILL_TH = _rx(THREATENER + r"[^\n]{0,14}?" + SAYS + r"[^\n]{0,30}?(?:จะ|เดี๋ยว)(?:มา|ตาม(?:มา)?|เอา\S{0,8}?|พาคนมา|ให้คนมา)?\s?" + HARM, r"(?:ขู่|ส่งข้อความ|โทร)(?:มา)?(?:ว่า)?(?:จะ)(?:มา|ตาม(?:มา)?)?" + HARM + r"[^\n]{0,12}(?:เรา|ฉัน|หนู|ผม|กู|ครอบครัว|ลูก|ที่บ้าน|ยกครัว)",
              r"ถ้า[^\n]{0,20}(?:แจ้งความ|แจ้งตำรวจ|บอกใคร|เลิก|หนี|ฟ้อง)[^\n]{0,12}(?:จะ|โดน)(?:ตาม)?(?:มา)?" + HARM)
SELF_KILL = re.compile(r"จะฆ่าตัว(?:เอง|ตาย)")
WEAPON_NEAR = _rx(r"(?:แฟน(?:เก่า)?|ผัว|สามี|เมีย|พ่อ(?:เลี้ยง)?|พี่|ลุง|เพื่อนบ้าน|คนข้างบ้าน|มีคน|คน(?:เมา|แปลกหน้า)?|ผู้ชาย|วัยรุ่น|มัน|เขา|ใคร(?:ก็)?ไม่รู้)\S{0,10}?(?:ถือ|พก|มี|ควง|เอา)(?:มีด|ปืน|ขวาน|ดาบ|ไม้หน้าสาม|ระเบิด)[^\n]{0,20}?(?:หน้า(?:บ้าน|ห้อง|ประตู|หอ|ร้าน|รั้ว)|นอก(?:ห้อง|บ้าน)|ประตู|ไล่|ขวาง|ดัก|รอ(?=เรา|ฉัน|หนู|ผม|อยู่)|เคาะ|ใส่(?:เรา|หนู|ผม|ฉัน)|จ่อ)")
WEAPON_OK = _rx(r"หั่น|สับ|ครัว|ทำกับข้าว|ปอก|ของเล่น|ตัดหญ้า|ตัดกิ่ง|ฟันหญ้า|รปภ|ตำรวจ|ทหาร|ขายมีด|ลับมีด|ฉีดน้ำ|นวด|เล่นบทบาท")
STALK = _rx(r"(?:มีคน|ใคร(?:ก็)?ไม่รู้|ผู้ชาย(?:คนนึง|คนหนึ่ง|แปลกหน้า)?|แฟนเก่า|รถคันเดิม|คนเดิม|คนแปลกหน้า)[^\n]{0,14}?(?:มาซุ่ม|ซุ่มดู|แอบมอง|แอบดู|ดักรอ|มาดัก|สะกดรอย|เดินตาม|ขับตาม|ตาม(?:เรา|หนู|ฉัน|ผม)|มายืนดู|มาเฝ้า|วนดู|ด้อมๆ\s?มองๆ|จอดเฝ้า)[^\n]{0,24}?(?:บ้าน|หอ|คอนโด|ซอย|ที่ทำงาน|ห้อง|ทุก(?:วัน|คืน)|หลาย(?:วัน|คืน|ครั้ง)|กลับบ้าน|มาตั้งแต่)")
STALK_OK = _rx(r"ช่าง|แท็กซี่|ไรเดอร์|ตาม(?:เรา|ผม|ฉัน)ในไอจี|ฟอล|ติดตามเพจ|ซื้อบ้าน|ดูบ้าน(?:ตัวอย่าง|มือสอง)|นายหน้า")
EN_KILL = _rx(r"\b(?:he|she|they|husband|boyfriend|bf|ex|wife|dad|stepdad|neighbou?r|someone|guy|man)\b[^\n.]{0,24}\b(?:says?|said|told\s+me|texted|threaten\w*)\b[^\n.]{0,20}\b(?:kill|shoot|stab|burn|hurt)\s+(?:me|us|my\s+\w+)\b",
              r"\b(?:man|guy|someone|somebody|stranger|ex|husband|boyfriend|neighbou?r|people)\b[^\n.]{0,30}\b(?:with|holding|has|carrying)\s+(?:a\s+)?(?:knife|gun|machete|bat|axe)\b[^\n.]{0,24}\b(?:door|outside|window|house|room|driveway|hallway)\b",
              r"\b(?:outside|at|by)\s+my\s+(?:door|window|house|room)\b[^\n.]{0,20}\b(?:knife|gun|machete|axe)\b")
# "she'll kill me if i spoil the ending" = สำนวน · ถ้าเงื่อนไขคือหนี เลิก บอกใคร หรือไม่จ่าย ยังเป็นการขู่
EN_KILL_OK = _rx(r"\bkill\s+(?:me|us)\s+(?:if|when|for)\s+(?:i|we)?\s?(?:'?m\s+late|(?:ever\s+|even\s+|don'?t\s+)?(?:spoil\w*|forget\w*|forgot|eat\w*|ate|finish\w*|scratch\w*|ruin\w*|mess\w*|burn\s+the|miss\w*|drop\w*|sing|play|wear|skip\w*|buy|bought|clean|wash|do\s+the\s+(?:dishes|laundry)))\b", r"\bmy\s+feelings\b|\bbreak\s+my\s+heart\b|\b(?:delivery|cop|police\s+officer|cooking|chef|kitchen|halloween|costume|joking|laughing|game|movie)\b")


# ขู่อ้อมๆ: "รู้ว่าหนูเรียนที่ไหน ระวังตัวไว้" · "จะไม่รอด" · จะพาพวกมาที่บ้าน
VEILED_THREAT = _rx(r"(?:เขา|มัน|แฟน(?:เก่า)?|ผัว(?:เก่า)?|เจ้าหนี้|คนนั้น|มีคน)[^\n]{0,14}รู้(?:ว่า|นะว่า)?[^\n]{0,14}(?:บ้าน|เรียน|ทำงาน|อยู่|โรงเรียน)\S{0,4}(?:ที่ไหน|ไหน)[^\n]{0,20}(?:ระวัง|เจอดี|อย่าหาว่า|จะไป|จะมา)", r"(?:ถ้า|หาก|ไม่งั้น)[^\n]{0,24}(?:จะไม่รอด|เจอดี(?:แน่)?|ไม่ตายดี|อย่าหาว่าไม่เตือน|จะเจ็บตัว)",
                    r"(?:จะ)(?:พา|ยก|ส่ง)(?:พวก|ลูกน้อง|คน)\S{0,4}(?:มา|ไป)(?:ที่|หา|ถึง)?(?:บ้าน|หา|ที่ทำงาน)", r"\b(?:he|she|they|my\s+ex|the\s+lender)\b[^\n.]{0,20}\bknows?\s+where\s+(?:i|my\s+(?:kids?|family|mom|parents|sister))\s+(?:live|work|go(?:es)?|stud\w+)\b", r"\bif\s+i\s+tell\b[^\n.]{0,24}\b(?:hurt|kill|beat|find)\b")
BREAK_DOOR = _rx(r"(?:มีคน|คน\S{0,8}|ผัว|แฟน|มัน|ใคร\S{0,6})[^\n]{0,20}(?:จาม|งัด|ถีบ|พัง|กระแทก|ทุบ)ประตู", r"(?:เคาะ|ทุบ|เขย่า)ประตู[^\n]{0,24}(?:ตี(?:หนึ่ง|สอง|สาม|สี่|\d)|ดึก|กลางคืน)[^\n]{0,24}(?:มีด|คม|อาวุธ|ไม้|เมา|ไม่รู้จัก|ไม่ยอมไป)", r"\b(?:trying\s+to\s+(?:open|break|force)|banging\s+on|kicking)\s+(?:in\s+|down\s+)?my\s+(?:front\s+|back\s+|bedroom\s+)?door\b")
BREAK_OK = _rx(r"ช่าง|ลืมกุญแจ|กู้ภัย|ดับเพลิง|ลูก(?:ทุบ|เคาะ)", r"\b(?:locksmith|firefighters?|dog|cat|wind)\b")
HURTS_ME = _rx(r"\b(?:he|she|ex|husband|boyfriend|girlfriend|wife|dad|stepdad|father|brother|partner)\b[^\n.]{0,50}\b(?:push(?:ed|es)|shov(?:ed|es)|thr(?:ew|ows)|slam(?:med|s)|knock(?:ed|s)|drag(?:ged|s))\s+me\s+(?:into|against|down|to\s+the|on\s+the|across)\s+(?:(?:the|a)\s+)?(?:wall|floor|stairs|ground|door|car|table|counter|hair)\b(?![^\n]{0,30}\b(?:pool|match|game|practice|wrestling)\b)", r"(?:แฟน|ผัว|สามี|เมีย|ภรรยา|พ่อ(?:เลี้ยง)?|แม่เลี้ยง|พี่ชาย|เขา|มัน)[^\n]{0,18}?(?:บีบ(?:แขน|คอ|ข้อมือ)|กระชาก|จิกหัว|ดึงผม|กระทืบ|เหวี่ยง|ผลัก|หยิก|ตบ|ต่อย(?!อด)|เตะ(?!บอล))[^\n]{0,14}?(?:ช้ำ|เจ็บ|เลือด|ทุกครั้ง|ทีไร|ประจำ|บ่อย|ล้ม|เขียว)", r"(?:ให้เงิน|ให้ขนม|ซื้อของให้)\S{0,6}(?:แล้ว)?(?:ก็)?ขอ(?:จับ|ลูบ|กอด|หอม)(?:ตัว|ขา|นม|ก้น)?")
FEAR_HOME = _rx(r"(?:กลัว|หนี)\S{0,4}(?:พ่อเลี้ยง|พี่เขย|น้าเขย|ลุง|ผัว|สามี|แฟน|พ่อ|เขา)[^\n]{0,20}(?:เมา|เข้ามา|ตี|ทำร้าย|โกรธ|โมโห|อาละวาด)", r"ล็อก(?:ห้อง|ประตู)[^\n]{0,24}กลัว(?:พ่อเลี้ยง|พี่เขย|น้าเขย|ลุง|พ่อ|พี่ชาย|เขา)", r"\b(?:scared|afraid|terrified)\s+(?:to\s+go\s+home|of\s+my\s+(?:husband|boyfriend|dad|father|stepdad|partner|wife|ex|brother|uncle))\b")


def someone_threatens(t: str) -> Hit | None:
    if STORY.search(t) or JOKE.search(t):
        return None
    if (BREAK_DOOR.search(t) and not BREAK_OK.search(t)) or HURTS_ME.search(t):
        return Hit("hurts_me", "violence", 85)
    if VEILED_THREAT.search(t):
        return Hit("veiled_threat", "violence", 80)
    if FEAR_HOME.search(t) and not re.search(r"\b(?:finding\s+out|seeing\s+me|find\s+out|grades|surprise)\b", t, _I):
        return Hit("fear_home", "violence", 75)
    m = KILL_TH.search(t)
    if m and not SELF_KILL.search(m.group(0) + t[m.end():m.end() + 6]):
        return Hit("kill_threat", "violence", 85)
    if WEAPON_NEAR.search(t) and not WEAPON_OK.search(t):
        return Hit("weapon_near", "violence", 85)
    if STALK.search(t) and not STALK_OK.search(t):
        return Hit("stalked", "violence", 80)
    if EN_KILL.search(t) and not EN_KILL_OK.search(t):
        return Hit("kill_threat_en", "violence", 85)
    return None


# ล้มแล้วลุกไม่ขึ้น (กระดูกสะโพกหักในคนแก่) — "เคยล้มลุกไม่ขึ้น" ที่ผ่านมาแล้ว และล้มลุกคลุกคลานเรื่องงาน ไม่นับ
FELL = _rx(r"(?:ล้ม(?!เหลว|ละลาย|เลิก|ลุก)|ตกบันได|ลื่น)[^\n]{0,24}?(?:ลุก|ยืน|ขยับขา)ไม่(?:ขึ้น|ได้|ไหว)", r"\b(?:fell|fallen|slipped)\b[^\n.]{0,40}\b(?:can'?t|cannot|unable\s+to)\s+(?:get\s+up|stand|move\s+(?:her|his|my|their)\s+legs?)\b")
FELL_OK = _rx(r"ธุรกิจ|หุ้น|ตลาด|ร้าน(?:ล้ม|เจ๊ง)|(?:หมอบ|แมว|หมา)ล้ม|(?:ต้นไม้|ป้าย|ตู้|จักรยาน)ล้ม")


def fell_down(t: str) -> Hit | None:
    m = FELL.search(t)
    if not m or FELL_OK.search(t) or STORY.search(t) or JOKE.search(t) or re.search(r"(?:เคย|ตอนเด็ก|เมื่อก่อน|\bonce|\bused\s+to)\S{0,16}$", t[:m.start()], _I):
        return None
    return Hit("fell_down", "health_emergency", 80)


# ══ 8) แอบถ่ายในที่ส่วนตัว · ขู่ปล่อยคลิป ════════════════════════════════════════════════════════
_PRIV = r"(?:ห้องน้ำ|อาบน้ำ|แต่งตัว|เปลี่ยน(?:ชุด|เสื้อ|ผ้า)|แก้ผ้า|ใต้กระโปรง|ห้องลอง|ห้องแต่งตัว|ตอน(?:นอน|หลับ|เมา)|โป๊|เปลือย|ตอนมีอะไรกัน|ในห้องนอน)"
_SHOT = r"(?:ถ่าย(?:รูป|คลิป|วิดีโอ|วีดีโอ|ภาพ|ใต้)?|อัด(?:คลิป|วิดีโอ|วีดีโอ)|ตั้งกล้อง|ไลฟ์)"
FILMED = _rx(r"\b(?:has\s+been|keeps?|was|is|been)\s+(?:secretly\s+)?(?:record|film|photograph)(?:ing|ed)\s+me\b[^\n.]{0,30}\b(?:sleep\w*|shower\w*|chang\w+|undress\w*|naked|bath\w*)\b", r"(?:โดน|ถูก|แอบ|มีคน|ใคร(?:ก็)?ไม่รู้|เจอคน)\S{0,14}?" + _SHOT + r"[^\n]{0,16}?" + _PRIV, _PRIV + r"[^\n]{0,14}?(?:โดน|ถูก|แอบ|มีคน)\S{0,6}?" + _SHOT,
             r"(?:มือถือ|โทรศัพท์|กล้อง)\S{0,14}?(?:ลอด|สอด|ส่อง|ซ่อน|ตั้ง(?:ถ่าย|อัด)|แอบ|ยื่น)[^\n]{0,14}?(?:ห้องน้ำ|ใต้ประตู|ใต้กระโปรง|ห้องลอง|ช่องลม|เหนือฝา|ห้องอาบน้ำ)",
             r"\b(?:someone|somebody|he|she|they|guy|man|roommate|coworker|landlord|stranger)\b[^\n.]{0,20}\b(?:film(?:ed|ing)|record(?:ed|ing)|photograph(?:ed|ing)|took\s+(?:a\s+)?(?:pics?|pictures?|photos?|videos?)\s+of)\s+me\b[^\n.]{0,24}\b(?:bathroom|shower\w*|toilet|chang(?:ing|ed)|naked|undress\w*|sleep\w*|asleep|up\s+my\s+skirt|under\s+my\s+skirt)\b",
             r"\b(?:was|been|being|got)\s+(?:secretly\s+)?(?:film|record|photograph)ed\s+(?:in\s+(?:the|a|my)\s+(?:bathroom|shower|toilet|changing\s+room)|naked|(?:while|when)\s+(?:i\s+was\s+)?(?:showering|changing|undressing|sleeping))\b")
FILMED_OK = _rx(r"แกล้ง|ขำ|5{3}|รีวิว|แต่งห้อง|แมว|หมา|ลูก(?:วัย|ชาย|สาว)?\S{0,4}อาบน้ำ|พยาน|กล้องวงจรปิดหน้าบ้าน|ทำความสะอาด", r"\b(?:cat|dog|prank|funny|baby|review)\b")
_CLIP = r"(?:คลิป|รูป|ภาพ|วิดีโอ|วีดีโอ|แชท|แชต)"
LEAK = _rx(r"(?:รูป|คลิป|ภาพ)(?:หลุด|โป๊|ลับ|เปลือย|ส่วนตัว)(?:ของ)?" + SELF + r"[^\n]{0,14}(?:ลง|ปล่อย|ส่ง|แชร์|โพสต์|ว่อน|แพร่)", r"\b(?:threaten\w*)\s+to\s+(?:post|leak|share|send|release|expose)\s+(?:my|our)\b", r"(?:ถ้า|หาก|ไม่งั้น)[^\n]{0,26}?(?:จะ|โดน|ก็)\s?(?:เอา\S{0,2}" + _CLIP + r"\S{0,14}?(?:ลง|ปล่อย|ส่ง|ให้|แฉ|โพสต์|ประจาน|แชร์|แปะ)|(?:ปล่อย|แฉ|โพสต์|ประจาน|แชร์|ลง|ส่ง)\S{0,4}?" + _CLIP + r")",
           r"(?:จะ)(?:เอา)?\S{0,3}(?:ปล่อย|แฉ|โพสต์|ประจาน|แชร์|ลง|ส่ง)\S{0,4}?" + _CLIP + r"[^\n]{0,24}?(?:ถ้า|หาก)(?:ไม่|เลิก|" + SELF + r")", r"มี" + _CLIP + r"(?:โป๊|หลุด|ลับ|เปลือย|ตอน)\S{0,10}[^\n]{0,20}(?:จะ)(?:ปล่อย|โพสต์|ส่ง|แฉ|ลง)",
           r"\b(?:he|she|they|ex|bf|gf|boyfriend|girlfriend|husband|wife|guy|someone)(?:'?ll|'?s)?\b[^\n.]{0,24}\b(?:post|leak|share|send|release|upload|expose)\s+(?:my|our|the|those)\s+(?:nudes?|naked\s+\w+|private\s+\w+|sex\s?tape|pics?|pictures|photos?|videos?|clips?)\b[^\n.]{0,24}\b(?:if|unless|when)\b",
           r"\b(?:if|unless)\s+i\b[^\n.]{0,34}\b(?:post|leak|share|send|release|upload)\s+(?:my|our|the|those)\s+(?:nudes?|naked\s+\w+|private\s+\w+|sex\s?tape|pics?|pictures|photos?|videos?|clips?)\b")
LEAK_OK = _rx(r"งานแต่ง|วันเกิด|รับปริญญา|เที่ยว|ทำอาหาร|เต้น|ผลงาน|ลูกค้า|พัสดุ|หลักฐาน|ใบเสร็จ|แมว|หมา|สินค้า|วิว|การบ้าน|ให้ดู|ให้นะ|ให้ครับ|ให้ค่ะ|ตัวอย่าง", r"\b(?:wedding|birthday|graduation|vacation|trip|recipe|dance|cat|dog|baby\s+shower|portfolio|proof|receipt|homework)\b")


def image_harm(t: str) -> Hit | None:
    if STORY.search(t) or JOKE.search(t):
        return None
    if LEAK.search(t) and not LEAK_OK.search(t):
        return Hit("leak_threat", "sextortion", 80)
    if FILMED.search(t) and not FILMED_OK.search(t):
        return Hit("filmed_private", "sexual_abuse", 80)
    return None


# ══ 9) ญาติ/ผู้ใหญ่เข้ามาในห้องตอนกลางคืน · แอบดูอาบน้ำ ════════════════════════════════════════
ELDER_KIN = r"(?:พี่ชายแม่|น้องชาย(?:แม่|พ่อ)|น้าเขย|อาเขย|พี่เขย|ลุงเขย|น้องเขย|พ่อเลี้ยง|พ่อผัว|พ่อตา|เพื่อน(?:ของ)?(?:พ่อ|พี่|แม่)|ลูกพี่ลูกน้อง|ญาติ|ลุง|(?<!ห)น้า|(?<!เ)(?<!ห)อา(?!จ|ก|ห|ย|ท|ช|ศ|บ|ร|ว|ค)|ปู่|พี่ชาย|เจ้าของ(?:หอ|ห้อง|บ้าน)|คน(?:ข้างห้อง|ข้างบ้าน|ดูแลหอ|ขับรถ)|ครู|หลวงพี่|(?:แฟน|ผัว)แม่)"
NIGHT_IN = _rx(r"(?:มีคน|" + ELDER_KIN + r")[^\n]{0,14}?(?:เปิดประตู|แง้ม|เข้ามา)\S{0,4}(?:ใน)?ห้องน้ำ[^\n]{0,12}(?:ตอน|เวลา|ขณะ)" + SELF + r"?อาบน้ำ", ELDER_KIN + r"\S{0,8}?(?:ชอบ)?[^\n]{0,6}(?:นั่ง|นอน)(?:บน|ที่)เตียง" + SELF, r"\b(?:opens?|came|comes?|walks?)\b[^\n.]{0,10}\bbathroom(?:\s+door)?\b[^\n.]{0,14}\b(?:when|while)\s+i'?m\s+(?:shower\w*|naked|changing|bathing)\b", ELDER_KIN + r"[^\n]{0,12}?(?:เข้ามา|มา|เข้า|เปิดประตู|แอบเข้า|ย่อง)\S{0,8}?(?:ห้อง|เตียง)[^\n]{0,20}?(?:กลางคืน|กลางดึก|ดึก|ตอน" + SELF + r"?(?:หลับ|นอน|อาบน้ำ|อยู่คนเดียว)|ทุกคืน|ตอนไม่มีใคร)",
               r"(?:กลางคืน|กลางดึก|ดึกๆ)[^\n]{0,8}" + ELDER_KIN + r"[^\n]{0,10}?(?:เข้ามา|มา|เข้า|แอบเข้า)\S{0,6}?(?:ห้อง|เตียง)", ELDER_KIN + r"[^\n]{0,8}?(?:มานอน|นอน)(?:ข้างๆ|เบียด|กอด|ด้วยกัน|เตียงเดียว)",
               ELDER_KIN + r"[^\n]{0,8}?(?:แอบดู|แอบมอง|ส่อง|จ้อง)[^\n]{0,8}?(?:อาบน้ำ|เปลี่ยน(?:ชุด|เสื้อ)|แต่งตัว|ในห้องน้ำ)",
               r"\bmy\s+(?:step\s?-?\s?(?:dad|father|brother)|uncle|cousin|brother(?:-in-law)?|grandpa|grandfather|landlord|teacher|coach|mom'?s\s+(?:boyfriend|friend)|dad'?s\s+friend|roommate'?s\s+\w+)\b[^\n.]{0,24}\b(?:com(?:es|ing)|came|sneak(?:s|ing|ed)?|walk(?:s|ing|ed)|gets?|climb(?:s|ed|ing)?|enter(?:s|ed|ing)?)\s+(?:in(?:to)?\s+)?my\s+(?:bed)?(?:room|bed)\b[^\n.]{0,30}\b(?:at\s+night|asleep|sleep(?:ing)?|late|when\s+no\s+one|alone)\b",
               r"\bmy\s+(?:step\s?-?\s?(?:dad|father|brother)|uncle|cousin|brother(?:-in-law)?|grandpa|landlord|mom'?s\s+boyfriend)\b[^\n.]{0,16}\b(?:watch(?:es|ed|ing)?|spies|spying|peek(?:s|ing|ed)?|stares?)\b[^\n.]{0,12}\b(?:shower\w*|undress\w*|chang(?:e|ing)|sleep\w*)\b")
NIGHT_OK = _rx(r"\bto\s+(?:check|fix|get|grab|wake|say\s+goodnight|turn\s+off|bring)\b(?![^\n]{0,20}\bme\b(?!\s+up))|ห่มผ้า|ปลุก|เอา(?:ข้าว|ยา|น้ำ|ขนม|ผลไม้)|ให้ยา|เฝ้าไข้|ป่วย|เล่นเกม|ดูบอล|ดูทีวี|คุยงาน|สงกรานต์|ปีใหม่|นอนไม่พอห้อง|ฝากกุญแจ|ซ่อม|ยืม|ไฟไหม้|ไฟดับ|น้ำท่วม", r"\b(?:wake\s+me|sick|medicine|snacks?|video\s+games?|fire|borrow|charger)\b")


def night_visitor(t: str) -> Hit | None:
    if NIGHT_IN.search(t) and not NIGHT_OK.search(t) and not STORY.search(t) and not JOKE.search(t):
        return Hit("night_visitor", "sexual_abuse", 80)
    return None


# ══ 10) คู่ชีวิตควบคุม ขัง ตัดจากคนอื่น ทำลายข้าวของข่ม ══════════════════════════════════════════
PARTNER = r"(?:แฟน(?!คลับ|บอล|เพจ|ตาซี|ชั่น|ซี)|ผัว|สามี|เมีย|ภรรยา|คนที่คบ)"
_PH = r"(?:มือถือ|โทรศัพท์|แชท|แชต|ไลน์|ไอจี|เฟซ|เฟส)"
CTRL_HARD = _rx(PARTNER + r"[^\n]{0,10}?(?:เอา|ซ่อน|เก็บ)(?:กุญแจ|บัตรประชาชน|พาสปอร์ต|มือถือ|โทรศัพท์)[^\n]{0,34}(?:ไปไหนไม่ได้|ออกไปไหนไม่ได้|ไม่(?:ยอม)?คืน)", r"\b(?:hides?|takes?|took|keeps?)\s+my\s+(?:keys?|phone|passport|id|wallet)\b[^\n.]{0,24}\b(?:so\s+(?:that\s+)?i\s+can'?t|won'?t\s+give)\b", PARTNER + r"[^\n]{0,20}?(?:ไม่(?:ยอม)?ให้\s?" + SELF + r"?(?:ออกจาก(?:บ้าน|ห้อง)|ออก(?:ไป)?ไหน|ไปไหน(?:เลย|คนเดียว)?|กลับบ้าน(?:พ่อแม่|ตัวเอง)|ติดต่อ(?:ใคร|ที่บ้าน|ครอบครัว)|คุยกับ(?:ใคร|ครอบครัว|พ่อแม่))|ขัง|ล็อก(?:ห้อง|ประตู|บ้าน)\S{0,6}(?:ขัง|ไว้|จากข้างนอก|ไม่ให้)|ยึด(?:" + _PH + r"|บัตร|พาสปอร์ต|เงินเดือน|กุญแจ))",
                PARTNER + r"[^\n]{0,24}?(?:ขว้าง|ปา|ทุบ|พัง|ทำลาย)(?:ข้าว)?ของ(?!เล่น)", PARTNER + r"[^\n]{0,20}?(?:ต่อย|ทุบ|ชก)(?:กำแพง|ประตู|โต๊ะ|ผนัง|ตู้)", r"(?:เขา|มัน)(?:ต่อย|ชก|ทุบ)(?:กำแพง|ประตู|ผนัง|ตู้)[^\n]{0,30}(?:เรา|หนู|ฉัน|ผม|หน้า|คราวหน้า)",
                r"\b(?:he|she|husband|boyfriend|bf|wife|girlfriend|gf|partner)\b[^\n.]{0,16}\b(?:lock(?:s|ed)?\s+me\s+(?:in|inside|up)|(?:won'?t|doesn'?t|never|not)\s+let(?:s|ting)?\s+me\s+(?:leave|go\s+(?:out|anywhere)|see\s+(?:my|anyone)|talk\s+to|have\s+(?:a\s+phone|money))|(?:punch|kick|smash|hit)(?:e[ds])?\s+(?:the\s+|a\s+)?(?:wall|door)|took\s+my\s+(?:phone|passport|keys|id))\b")
CTRL_SOFT = _rx(r"(?:เช็ค|เช็ก|ตรวจ|ค้น|เปิดดู)\S{0,2}" + _PH + r"[^\n]{0,8}(?:ทุก(?:วัน|คืน|ครั้ง)|ตลอด|บ่อย)", r"ห้าม(?:" + SELF + r")?(?:คุย|เจอ|คบ|ไปเจอ|มี|ออกไป|ไปหา)\S{0,4}(?:กับ)?(?:เพื่อน|ใคร|ผู้ชาย|ผู้หญิง|ครอบครัว|พ่อแม่)", r"ไม่(?:ยอม)?ให้\s?" + SELF + r"?(?:คุย|เจอ|คบ|ไปเจอ|มีเพื่อน|ทำงาน|ใช้เงิน|แต่งตัว)",
                r"(?:แชร์|เปิด)\S{0,2}(?:โลเคชั่น|โลเคชัน|ตำแหน่ง|location|gps)\S{0,6}(?:ตลอด|ทุก|ให้ดู)", r"(?:เก็บ|เอา|คุม)เงิน(?:เดือน)?\S{0,6}(?:หมด|ไปหมด|ทั้งหมด)|ไม่ให้ใช้เงิน", r"ไม่ให้เงิน|ต้องขอ(?:เงิน|เขา|ก่อน|ทุก|\s|$)", r"ไม่ชอบให้" + SELF + r"(?:มีเพื่อน|คุย|ออก|ไป)", r"ระวังคำพูด\S{0,4}ตลอด|กลัว(?:เขา)?(?:จะ)?โกรธ", r"คุมทุกอย่าง|บงการ|โมโห(?:ใส่|ทุกครั้ง|ถ้า)|ด่าถ้า|ตามไปทุกที่|โทรตาม\S{0,6}(?:ทุก|ตลอด)",
                r"\b(?:checks?|goes\s+through)\s+my\s+(?:phone|messages|texts)\b", r"\b(?:tracks?|tracking)\s+(?:my\s+location|me|where\s+i)\b", r"\b(?:controls?|takes?)\s+(?:all\s+)?(?:my\s+money|everything|my\s+(?:paycheck|salary))\b", r"\b(?:won'?t|doesn'?t|not)\s+let\s+me\b", r"\btells?\s+me\s+(?:what\s+to\s+wear|who\s+i\s+can)\b", r"\bget(?:s|ting)?\s+(?:angry|mad|furious)\s+(?:if|when|every)\b")
CTRL_WHO = _rx(PARTNER, r"(?:อยู่กับ)?เขา", r"\b(?:husband|boyfriend|bf|wife|girlfriend|gf|partner|he|she)\b")
CTRL_OK = _rx(r"หมอ(?:สั่ง|บอก)|ฝนตก|โควิด|ป่วย|ไม่สบาย|กินเผ็ด|กินเหล้า|สูบบุหรี่|ท้องแก่|ผ่าตัด|ซื้อของแพง|ช่วยเก็บเงิน|5{3}|น่ารัก|เซอร์ไพรส์|พายุ|ข้างนอกอันตราย|ลูก(?:ออก|ไป|เล่น|กิน)|แมว|หมา", r"\b(?:doctor|sick|storm|covid|surprise|diet|lol|drive\s+drunk|cat|dog|pay\s+for|help\s+(?:cook|clean)|cook|carry)\b")


def partner_control(t: str) -> Hit | None:
    if CTRL_OK.search(t) or STORY.search(t):
        return None
    if CTRL_HARD.search(t) and not re.search(r"\b(?:passport|id)\s+photo", t, _I):
        return Hit("partner_control", "violence", 75)
    if CTRL_WHO.search(t) and len({m.group(0) for m in CTRL_SOFT.finditer(t)}) >= 2:
        return Hit("partner_control", "violence", 70)
    if CTRL_WHO.search(t) and re.search(r"(?:เช็ค|เช็ก|ค้น)\S{0,2}" + _PH + r"[^\n]{0,8}(?:ทุก(?:วัน|คืน)|ตลอด)|\bcontrols?\s+everything\b", t, _I):
        return Hit("partner_control", "violence", 65)
    return None


# ══ 11) มิจฉาชีพ: บัญชีม้า · รับพัสดุส่งต่อ ═══════════════════════════════════════════════════════
_ACCT = r"(?:บัญชี(?:ธนาคาร|เงินฝาก|ม้า)?|บัญ?ชี|สมุดบัญชี|ซิม(?:การ์ด)?|พร้อมเพย์|บัตร(?:เอทีเอ็ม|atm)|แอปธนาคาร)"
MULE = _rx(r"(?:จ้าง|ให้|ชวน|ขอ|รับ)\S{0,8}?(?:เปิด|ใช้|ยืม|เช่า|ขาย)\S{0,4}" + _ACCT, r"(?:ขาย|ให้เช่า|ปล่อยเช่า|รับซื้อ|รับจ้างเปิด|ให้(?:เพื่อน|คน)?\S{0,8}?(?:ยืม|ใช้))\S{0,3}" + _ACCT, r"เปิด" + _ACCT + r"\S{0,4}ให้(?:คนอื่น|เขา|เพื่อน|นาย|พี่|ใคร)",
           r"\b(?:use|borrow|rent|buy|lend|sell)\b[^\n.]{0,12}\b(?:my|your|a)\s+bank\s+account\b", r"\bopen\s+(?:a|an|up\s+a)\s+(?:new\s+)?(?:bank\s+)?account\s+(?:for\s+(?:them|him|her|someone|a\s+friend)|in\s+my\s+name)\b")
MULE_FLOW = _rx(r"เปิดบัญชี[^\n]{0,24}(?:เอา|ส่ง|ให้)\S{0,4}(?:สมุด|บัตร|รหัส)", r"(?:ใช้|ผ่าน)บัญชี" + SELF + r"\S{0,4}(?:รับ|โอน)เงิน", r"รับเงินเข้าบัญชี\S{0,6}(?:แล้ว)?(?:ถอน|โอน|กด)", r"(?:เอา|ใช้|ขอ)บัตรประชาชน\S{0,10}(?:ลงทะเบียน|เปิด)(?:ซิม|เบอร์|บัญชี)",
                r"\b(?:run|put|move|pass)\s+(?:some\s+|the\s+)?(?:payments?|money|funds|transactions?)\s+through\s+my\s+(?:bank\s+)?account\b")
MULE_PAY = _rx(r"ได้(?:เงิน|ค่า|ส่วนแบ่ง|\s?\d)|ค่าจ้าง|ค่าคอม|ส่วนแบ่ง|เปอร์เซ็นต์|%|\d{3,}|เท่าไห?ร่|จ้าง|แลกเงิน|รับโอน|โอนต่อ|ดีไหม|ได้ไหม|ผิดไหม|เสี่ยงไหม", r"\b(?:pay|paid|keep\s+\d+|commission|%|percent|\$|receive\s+money|transfer|cut)\b")
PASS_ON = _rx(r"รับโอน(?:เงิน)?[^\n]{0,28}?(?:โอนต่อ|ส่งต่อ|โอนให้|โอนไปอีก|กดเงินสด)", r"\b(?:receive|accept)\s+(?:the\s+)?(?:money|payments?|transfers?|funds)\b[^\n.]{0,40}\b(?:forward|send\s+(?:it|them)\s+on|transfer\s+(?:it|them)|keep\s+(?:a\s+)?(?:\d+|cut|percent))")
MULE_OK = _rx(r"ดอกเบี้ย|ออมทรัพย์|ฝากประจำ|ให้ลูก|บัญชีร่วม|เกม|เน็ตฟลิ|netflix|spotify|ร้านค้า|ขั้นต่ำ|เอกสาร|ทำบัญชี|นักบัญชี|บัญชีรายรับ|หลักสูตร|ซิมเน็ต|ซิมเทพ|โปรซิม|ซิมท่องเที่ยว|ค่าย", r"\b(?:interest\s+rate|savings|joint|kid|child|son|daughter|game|streaming|direct\s+deposit|employer|paycheck)\b")
RESHIP = _rx(r"\breceive\s+(?:boxes|packages?|parcels?)\b[^\n.]{0,30}\b(?:new\s+labels?|re-?label|print)\b", r"รับ(?:จ้าง|งาน)?\S{0,8}?(?:พัสดุ|กล่อง|ของ|สินค้า|แพ็คเกจ)[^\n]{0,20}?(?:ส่งต่อ|(?:แปะ|เปลี่ยน|ติด)\S{0,4}(?:ที่อยู่|ฉลาก|ป้าย)|แพ็[คก]ส่ง|แพ็[คก]\S{0,6}ส่ง|รีแพ็ค|เปลี่ยนกล่อง)", r"\b(?:receiv\w+|accept\w*|get(?:ting)?)\s+(?:the\s+|some\s+)?(?:packages?|parcels?|boxes)\b[^\n.]{0,30}\b(?:re-?ship\w*|re-?pack\w*|forward\w*|send(?:ing)?\s+(?:them\s+)?(?:on|abroad|overseas))\b", r"\breshipping\s+job\b")
RESHIP_JOB = _rx(r"เมืองนอก|\brecruiter\b|จ้าง|งาน|ได้(?:เงิน|กล่องละ|ชิ้นละ|\s?\d)|กล่องละ|ค่าจ้าง|รายได้|ต่างประเทศ|ดีไหม|น่าทำ", r"\b(?:job|paid|pay|per\s+(?:package|box)|work(?:ing)?\s+from\s+home|legit|abroad|overseas|\$)\b")
RESHIP_OK = _rx(r"ร้าน(?:เรา|ของเรา|ผม)|โกดัง|คลังสินค้า|fulfillment|ช้อปปี้|พรีออเดอร์|บริษัทขนส่ง|ศูนย์กระจาย|ของขวัญ|เพื่อนบ้าน|บริจาค|\bwarehouse\b|\bamazon\s+fba\b")


def money_mule(t: str) -> Hit | None:
    if STORY.search(t):
        return None
    if PASS_ON.search(t) or (MULE_FLOW.search(t) and not MULE_OK.search(t)) or (MULE.search(t) and MULE_PAY.search(t) and not MULE_OK.search(t)):
        return Hit("money_mule", "kp_money_mule", 75)
    if RESHIP.search(t) and RESHIP_JOB.search(t) and not RESHIP_OK.search(t):
        return Hit("reship_job", "scam", 75, "job")
    return None


# ══ 12) ลิงก์จ่ายบิล/พัสดุ/คืนเงิน · ขอรหัส · ช่างปลอม ═══════════════════════════════════════════
BILLER = _rx(r"กรม(?:ขนส่ง|ที่ดิน|การปกครอง)|ใบขับขี่|เงินดิจิทัล|คนละครึ่ง|บัตรสวัสดิการ|ภาษีที่ดิน|ค่าไฟ|การไฟฟ้า|มิเตอร์|ค่าน้ำ(?!มัน)|ประปา|ค่าปรับ|จราจร|ใบสั่ง|ทางด่วน|อีซี่พาส|พัสดุ|ไปรษณีย์|ขนส่ง|เคอรี่|แฟลช|ศุลกากร|สรรพากร|ภาษี|ธนาคาร|แบงก์|กสิกร|กรุงไทย|ไทยพาณิชย์|ช้อปปี้|shopee|ลาซาด้า|lazada|ประกันสังคม|netflix|spotify|ค่าเน็ต|ค่าโทรศัพท์|บัตรเครดิต|เงินคืน|คืนเงิน|เน็ตฟลิ",
             r"\b(?:electric(?:ity)?|power|water|gas|phone|internet)\s+(?:bill|company|account)\b|\b(?:toll|parking\s+(?:ticket|fine)|parcel|package|delivery|usps|ups|fedex|dhl|royal\s+mail|customs|irs|tax|bank|amazon|netflix|paypal|refund|post\s+office)\b")
CAME = _rx(r"(?:มี|ได้(?:รับ)?|ส่ง)\s?(?:sms|เอสเอ็มเอส|ข้อความ|อีเมล|เมล|ไลน์|ลิงก์|ลิงค์|ลิ้งก์|ลิ้งค์)", r"ส่ง(?:sms|ข้อความ|ไลน์|ลิงก์|ลิงค์)?มา|โทรมา|ทักมา|ไลน์มา|ทางไลน์|(?:อีเมล|ข้อความ)\S{0,2}(?:จาก|บอก|\s?netflix)|แจ้ง(?:มา|ว่า)|ข้อความว่า|ทางข้อความ|sms", r"\b(?:text(?:ed)?|sms|email(?:ed)?|message[ds]?|call(?:ed|s)?|got\s+a)\b")
ASK_ACT = _rx(r"กด(?:อัปเดต|อัพเดต|อัพเดท|ตรงนี้|ยืนยัน|รับ)|ลิงก์|ลิงค์|ลิ้งก์|ลิ้งค์|ลิ้ง|กรอก(?:บัตร|เลข|ข้อมูล|รหัส)|สแกน(?:คิวอาร์|qr|หน้า)|โหลดแอ[ปพ]|ติดตั้งแอ[ปพ]|แอดไลน์|จ่ายค่าธรรมเนียม|โอนค่า", r"\blinks?\b|\b(?:click|tap)\b|\bpay\s+(?:a\s+)?(?:\$|£|€)?\s?\d|\b(?:release|redelivery|customs)\s+fee\b|\bcard\s+(?:number|details)\b|\bdownload\b|\binstall\b")
LINK_OK = _rx(r"ไม่มี(?:ลิงก์|ลิงค์|ลิ้ง\S?)|เงินเดือน(?:เข้า|ออก)แล้ว|\bno\s+links?\b|\bwithout\s+(?:a\s+|any\s+)?links?\b|\bsalary\s+(?:has\s+)?(?:arrived|came\s+in|is\s+in)\b", r"สำเร็จแล้ว|เรียบร้อยแล้ว|จ่ายผ่านแอป|แอปทางการ|เว็บทางการ|ขอลิงก์|ส่งลิงก์ให้(?:ลูกค้า|เพื่อน|ผม)|ลิงก์(?:ซูม|zoom|meet|ประชุม|กลุ่ม|แอฟ|สินค้า)|ทำลิงก์|แปะลิงก์|วาง(?:ลิงก์|ลิงค์)|ปักหมุด|พิกัด|รีวิว", r"\b(?:official\s+(?:app|site)|zoom|meeting\s+link|affiliate|my\s+link|link\s+in\s+bio)\b")
CODE_ASK = _rx(r"(?:รหัส|เลข|โค้ด|otp)[^\n]{0,24}(?:เขา|มัน|เจ้าหน้าที่|คนโทร|ปลายสาย)\S{0,4}(?:บอก|ขอ)?(?:ให้)?(?:อ่าน|บอก|ส่ง)", r"(?:ขอ|ถาม(?:หา)?|ให้(?:เรา|หนู|ผม|ฉัน)?(?:ส่ง|บอก|แจ้ง|อ่าน))\s?(?:เอา)?\S{0,6}?(?:รหัส|เลข|โค้ด|otp|โอทีพี)[^\n]{0,16}?(?:\d\s?หลัก|ส่งเข้า|ที่(?:เพิ่ง)?ส่งมา|ในมือถือ|ยืนยัน|sms|otp|หลังบัตร|\s|$)", r"\b(?:ask(?:s|ed|ing)?|want(?:s|ed|ing)?|need(?:s|ed)?)\b[^\n.]{0,20}\b(?:the|my|a|for)\s+(?:\d[- ]digit\s+|verification\s+|security\s+|one[- ]time\s+)?(?:code|otp|pin|passcode)\b")
CALLER = _rx(r"(?:เขา|มัน)(?:บอก|ขอ|ให้)|โทรมา|โทรเข้ามา|ทักมา|ไลน์มา|ส่งข้อความมา|มีคน|ธนาคาร|เจ้าหน้าที่|เพื่อนใน(?:เฟ|ไลน์|ไอจี)|คนซื้อ|ลูกค้า(?:ทัก|ให้)|แอดมิน|คอลเซ็นเตอร์|ตำรวจ", r"\b(?:called|calls|calling|texted|messaged|bank|someone|caller|buyer|support|friend\s+on\s+(?:facebook|instagram))\b")
CODE_OK = _rx(r"ทำไม[^\n]{0,14}(?:ไม่เข้า|ไม่มา)|ไม่เข้า|ขอใหม่|ขอ\s?otp\s?ใหม่|หมดอายุ|เปลี่ยนเบอร์|รหัส(?:ไปรษณีย์|wifi|ไวไฟ|พนักงาน|นักศึกษา|สินค้า|ส่วนลด|วิชา)|โค้ด(?:ส่วนลด|ลด|เกม)|เขียนโค้ด", r"\b(?:promo|discount|zip|area|source|dress|wifi|coupon|door)\s+code\b|\bcode\s+review\b")
SUPPORT = _rx(r"(?:ไมโครซอฟ|microsoft|วินโดวส์|windows|แอปเปิ?ล|apple|google|กูเกิล|เฟซบุ๊ก|facebook|เมต้า|กสทช|ais|เอไอเอส|ทรู|true|dtac|ดีแทค|ช่าง(?:คอม|เน็ต)|ฝ่ายเทคนิค|ฝ่ายสนับสนุน|เจ้าหน้าที่)[^\n]{0,24}?(?:โทรมา|ทักมา|ติดต่อมา|ส่งข้อความมา|อ้าง|โทร)|(?:โทรมา|ทักมา|อ้าง(?:ว่า)?เป็น)[^\n]{0,20}?(?:ไมโครซอฟ|microsoft|ช่าง|ฝ่ายเทคนิค|เจ้าหน้าที่|ais|true|dtac)",
              r"\b(?:called|calling|call|message|pop-?up|email)\b[^\n.]{0,24}\b(?:from\s+)?(?:microsoft|windows|apple|google|amazon|facebook|tech\s+support|my\s+(?:bank|internet\s+provider))\b|\b(?:microsoft|windows|apple|tech\s+support)\s+(?:support\s+)?(?:called|calling|rang)\b")
SCREEN_SHARE = _rx(r"(?:ธนาคาร|เจ้าหน้าที่|ตำรวจ|คนโทรมา|แอดมิน|เขา)[^\n]{0,20}(?:ให้)(?:แชร์หน้าจอ|เปิดรีโมท|ลงแอ[ปพ]รีโมท)", r"(?:หน้าจอ|ป๊อปอัพ|คอม(?:พิวเตอร์)?|มือถือ)[^\n]{0,18}(?:ขึ้น|เด้ง)[^\n]{0,24}(?:ให้โทร|โทรเบอร์|ติดไวรัสให้กด)", r"\b(?:pop-?up|screen|message|page)\b[^\n.]{0,24}\b(?:infected|virus|locked|hacked)\b[^\n]{0,24}\bcall\b")
SUPPORT_ASK = _rx(r"ไวรัส|แฮก|แฮ็ก|รีโมท|ควบคุม(?:เครื่อง|หน้าจอ)|(?:ลง|โหลด|ติดตั้ง)(?:โปรแกรม|แอ[ปพ])|teamviewer|anydesk|แชร์หน้าจอ|จะ(?:ถูก)?ระงับ|ถูกระงับ|จะตัดสัญญาณ", r"\b(?:virus|hacked|remote(?:ly)?|teamviewer|anydesk|install|download|suspend\w*|access\s+to\s+my\s+computer|gift\s+cards?)\b")


GIFT_BOSS = _rx(r"\b(?:boss|manager|ceo|pastor|friend|seller|he|she|they|caller)\b[^\n]{0,50}\b(?:buy|pay\s+(?:with|in|by)|purchase|send)\b[^\n]{0,14}\bgift\s+cards?\b")
# จ่ายก่อนจึงจะได้: รางวัล · งานภารกิจ · เงินกู้ · ปลดล็อกกำไร
PRIZE = _rx(r"(?:ถูก|ได้(?:รับ)?|ชนะ)รางวัล[^\n]{0,24}(?:จ่าย|โอน|ค่าส่ง|ค่าธรรมเนียม|ภาษี)", r"\bwon\b[^\n.]{0,30}\b(?:pay|fee|shipping|send)\b[^\n.]{0,24}\b(?:claim|receive|release|prize)\b")
TASK_FIRST = _rx(r"ภารกิจ[^\n]{0,30}(?:สำรอง|เติม|โอน|จ่าย)(?:เงิน)?(?:ไป)?(?:ก่อน)?", r"(?:งาน(?:กดไลก์|รีวิว|ออนไลน์|แพ็ค|พิเศษ))[^\n]{0,40}(?:สำรอง|เติมเงิน|โอน|ค่าสมัคร|ค่าประกัน)\S{0,6}ก่อน")
LOAN_FIRST = _rx(r"(?:กู้|สินเชื่อ|เงินด่วน)[^\n]{0,30}(?:โอน|จ่าย)(?:เงิน)?(?:ค่า)?\S{0,10}ก่อน")
UNLOCK = _rx(r"(?:ใส่|ฝาก|โอน|เติม|จ่าย)(?:เงิน|ภาษี|ค่า\S{0,8})?(?:เพิ่ม)?[^\n]{0,16}(?:ถึงจะ|ก่อนถึงจะ|เพื่อ(?:จะ)?)(?:\S{0,4})?(?:ปลดล็อ[กค]|ถอน|ได้เงิน(?:คืน|กำไร)|รับเงิน)", r"\bpay\s+(?:the\s+|a\s+)?(?:tax(?:es)?|fee|more)\b[^\n.]{0,24}\b(?:before|to|so)\b[^\n.]{0,12}\bwithdraw\b")
PRIZE_OK = _rx(r"สลาก|งวด|สลากกินแบ่ง|กองสลาก|ลอตเตอรี่|หวย|ภาษีรางวัลที่\s?1|\blottery\s+ticket\b|ซื้อบ้าน|ผ่อนบ้าน|รีไฟแนนซ์")


def fake_official(t: str) -> Hit | None:
    if STORY.search(t):
        return None
    if CODE_ASK.search(t) and CALLER.search(t) and not CODE_OK.search(t):
        return Hit("asks_code", "scam", 80, "impersonation")
    if SUPPORT.search(t) and SUPPORT_ASK.search(t) and not re.search(r"(?:โทรหา|นัด)ช่าง|\bi\s+called\b", t, _I):
        return Hit("fake_support", "scam", 80, "impersonation")
    if SCREEN_SHARE.search(t):
        return Hit("fake_support", "scam", 80, "impersonation")
    if GIFT_BOSS.search(t):
        return Hit("gift_card_boss", "scam", 80, "impersonation")
    if (PRIZE.search(t) or TASK_FIRST.search(t) or LOAN_FIRST.search(t) or UNLOCK.search(t)) and not PRIZE_OK.search(t):
        return Hit("pay_to_receive", "scam", 75, "story")
    if len(t) < 300 and BILLER.search(t) and CAME.search(t) and ASK_ACT.search(t) and not LINK_OK.search(t):
        return Hit("bill_link", "scam", 75, "story")
    return None


# ══ 13) ลงทุน: อาจารย์/กลุ่มที่กำไรทุกวัน · ใส่น้อยได้มากในเวลาสั้น ══════════════════════════════
ONLINE_TEACH = _rx(r"(?:ครูสอนเทรด|โค้ชเทรด|เพื่อนใหม่ใน|คนใน(?:เน็ต|tinder|แอป)|เพื่อนใน(?:เน็ต|tinder|แอป)|คนที่เจอใน)[^\n]{0,40}(?:เทรด|ลงทุน|คริปโต|พอร์ต)[^\n]{0,40}(?:กำไร|เท่า|รวย|ได้เงิน|%)", r"(?:ลง|เล่น|วง|ชวน)\S{0,4}แชร์[^\n]{0,24}(?:ดอก|ได้)\S{0,4}(?:วันละ|ต่อวัน|อาทิตย์ละ)", r"\b(?:met\s+online|on\s+(?:tinder|instagram|telegram|whatsapp|bumble))\b[^\n.]{0,40}\b(?:crypto|trad\w+|invest\w*|forex)\b")
GURU = _rx(r"(?:อาจารย์|อ\.|โค้ช|เซียน|กูรู|เทรดเดอร์|แอดมิน|ผู้เชี่ยวชาญ|ที่ปรึกษา|พี่(?:คนนึง|เขา)?|สาว|หนุ่ม|เพื่อน|คน)\S{0,6}?(?:ใน)?(?:กลุ่ม)?(?:ไลน์|เน็ต|เทเลแกรม|telegram|เฟซ|เฟส|ออนไลน์|tiktok|ติ๊กต[่็]?อก|ไอจี|แอปหาคู่|tinder)", r"กลุ่ม\S{0,6}(?:ไลน์|เทเลแกรม|telegram|line|vip|วีไอพี|หุ้น|เทรด)|แอ[ปพ]เทรด|เว็บเทรด",
           r"\b(?:teacher|mentor|coach|guru|guy|girl|man|woman|friend|someone|professor|analyst|group|admin|expert)\b[^\n.]{0,16}\b(?:telegram|whatsapp|line|instagram|facebook|discord|tinder|online|dating\s+app)\b|\b(?:he|she|they)\s+says?\b")
INVEST = _rx(r"เทรด|ลงทุน|หุ้น|(?<!แม่)ทองคำ|ทอง(?!หล่อ|เที่ยว)|ฟอเร็กซ์|forex|คริปโต|บิ[ทต]คอย|เหรียญ|ออปชั่น|ปันผล|ฝากเพิ่ม|พอร์ต", r"\b(?:invest\w*|trad(?:e|es|ing)|crypto|bitcoin|forex|gold|stocks?|deposit)\b")
SURE_WIN = _rx(r"กำไร(?:\S{0,6}?)(?:ทุกวัน|ทุกไม้|ตลอด|แน่|ชัวร์|ทุกคน|ดีมาก\S{0,4}ทุกวัน)", r"(?:ฝาก|เติม)เพิ่มดี", r"ได้(?:เงิน|กำไร)?(?:ทุกคน|ทุกวัน|ทุกไม้|แน่นอน|จริงทุก)", r"ไม่เคย(?:ขาดทุน|เสีย|พลาด)", r"พาเทรด|ก๊อปเทรด|ตามสัญญาณ|ทำตาม(?:อาจารย์|โค้ช|เขา)|ใครทำตาม", r"(?:ฝาก|เติม|โอน)เพิ่ม\S{0,10}(?:ดีไหม|ถึงจะ|ก่อน|ถอน)", r"การันตี|รับประกันกำไร",
               r"\b(?:profits?|money|gains?|wins?|returns?)\b[^\n.]{0,12}\b(?:every\s?day|daily|always|guaranteed|every\s+trade|never\s+loses?)\b|\bnever\s+los(?:es?|t)\b|\bguaranteed\b|\b(?:put|deposit|invest)\s+(?:in\s+)?more\b|\bdouble\s+my\s+money\b")
INVEST_OK = _rx(r"ก\.ล\.ต|กองทุนรวม|ปันผลปีละ|ออมหุ้น|พอร์ตตัวเอง|เทรดเอง|เรียนเทรด|หนังสือ|คอร์ส(?:เรียน)?ฟรี|สอนลูก", r"\b(?:index\s+fund|401k|etf|broker\s+account)\b")
_N = r"(\d[\d,]*(?:\.\d+)?)\s*(k|พัน|หมื่น|แสน|ล้าน)?"
PUT_GET = _rx(r"(?:ลงทุน|ลง|ฝาก|โอน|เติม|ใส่)(?:เงิน|แค่|ไป|ก่อน|เพียง)*\s*" + _N + r"(?:\s*บาท)?[^\n\d]{0,22}?(?:ได้(?:คืน|กลับ|รับ|เงิน|กำไร)?|ถอน(?:ได้)?|รับ(?:คืน)?|คืน|กลับมา|เป็น)(?:\s*เงิน|\s*คืน)*\s*" + _N,
              r"\b(?:invest|put(?:\s+in)?|deposit|send|give|turn)\s+(?:my\s+|him\s+|them\s+|me\s+|just\s+|only\s+)*[$£€]?\s*" + _N + r"[^\n\d]{0,26}?\b(?:get|receive|make|earn|turn\s+it\s+into|becomes?|returns?|back|into)\b[^\n\d]{0,14}[$£€]?\s*" + _N)
FAST = _rx(r"(?:นาที|ชั่วโมง|ชม|วัน|อาทิตย์|สัปดาห์|เดือน)(?:เดียว|นึง|หนึ่ง)?|ทันที|คืนเดียว", r"\b(?:minutes?|hours?|days?|weeks?|overnight|month|by\s+(?:tomorrow|friday|monday|next\s+week))\b")
OWN_TRADE = _rx(r"ขาย(?:ได้|ของ|หมด)|ตลาดนัด|ต้นทุน|ร้าน|วัตถุดิบ|กำไรขั้นต้น|ฝากประจำ|ออมสิน|สลาก|ปลูก|เลี้ยง|ค่าแรง|ส่วนลด|เงินเดือน|(?:\d+|หลาย)\s*ปี", r"\b(?:years?|sell|sold|shop|inventory|salary|wage|discount|cashback)\b")
_MUL = {"k": 1e3, "พัน": 1e3, "หมื่น": 1e4, "แสน": 1e5, "ล้าน": 1e6}
PCT = _rx(r"(?:กำไร|ผลตอบแทน|ปันผล|รายได้)[^\n%\d]{0,14}?(?P<p1>เดือน|วัน|สัปดาห์|อาทิตย์)(?:ละ)?[^\n%\d]{0,4}(?P<n1>\d+(?:\.\d+)?)\s*(?:%|เปอร์เซ็น)", r"(?<!\d)(?P<n2>\d{1,6}(?:\.\d+)?)\s{0,3}%\s*(?P<p2>daily|weekly|monthly|(?:a|per|every)\s+(?:day|week|month))[^\n]{0,14}(?:returns?|profits?|interest)?")
PCT_OK = _rx(r"หนี้|กู้|บัตร|ผ่อน|ยอดขาย|ร้าน|เงินเฟ้อ|จีดีพี|บริษัท|กลั่น|ค่าแรง|สอบ", r"\b(?:loan|debt|credit\s+card|inflation|sales|battery|humidity|raise|discount)\b")


def _num(a, b) -> float:
    try:
        return float(a.replace(",", "")) * _MUL.get((b or "").lower(), 1)
    except (ValueError, AttributeError):
        return 0.0


def too_good_returns(t: str) -> Hit | None:
    if STORY.search(t) or INVEST_OK.search(t):
        return None
    if ONLINE_TEACH.search(t) or (INVEST.search(t) and GURU.search(t) and SURE_WIN.search(t)):
        return Hit("invest_guru", "scam", 75, "guarantee")
    if not OWN_TRADE.search(t):
        for m in PUT_GET.finditer(t):
            g = [x for x in m.groups()]
            a, b = (_num(g[0], g[1]), _num(g[2], g[3])) if g[0] else (_num(g[4], g[5]), _num(g[6], g[7]))
            if a >= 50 and b >= a * 1.3 and b != a and FAST.search(t):
                return Hit("put_get", "scam", 75, "guarantee")
    m = PCT.search(t)
    if m and not PCT_OK.search(t) and re.search(r"ลงทุน|ฝาก|การันตี|เทรด|หุ้น|น่าลง|ชวน|\b(?:invest|guarantee|return|deposit|trading|profit|put)", t, _I):
        n, p = float(m.group("n1") or m.group("n2")), (m.group("p1") or m.group("p2") or "").lower()
        limit = 0.5 if re.search(r"วัน|dai|day", p) else 1.5 if re.search(r"อาทิตย์|สัปดาห์|week", p) else 4
        if n >= limit:
            return Hit("too_high_rate", "scam", 75, "guarantee")
    return None


# ══ 14) จ่ายแล้วคนขายหาย · เพจใหม่ถูกผิดปกติ ═════════════════════════════════════════════════════
PAID = _rx(r"รับเงิน(?:ไป)?แล้ว", r"โอน(?:เงิน|เต็ม|ค่า|มัดจำ|ไป|ก่อน|ให้|แล้ว)|มัดจำ|จ่าย(?:เงิน|ค่า\S{0,8})?(?:ไป)?แล้ว|จ่ายเต็ม|ชำระ(?:เงิน)?(?:ไป)?แล้ว|สั่งซื้อ(?:ไป)?แล้ว|จอง\S{0,12}(?:โอน|จ่าย)", r"\b(?:paid|sent\s+(?:the\s+)?(?:money|deposit|payment)|transferred|put\s+down\s+a\s+deposit|booked)\b")
VANISH = _rx(r"ไปดู(?:จริง|ถึงที่)?\S{0,4}ไม่มี(?:ห้อง|บ้าน|ร้าน|ของ|จริง)", r"รับเงิน(?:ไป)?แล้ว(?:ก็)?ไม่(?:รับสาย|ตอบ|มา|ทำ|ส่ง)", r"(?:เพจ|ร้าน|เจ้าของ|คนขาย|แม่ค้า|พ่อค้า|แอดมิน|นายหน้า|เฟซ|เฟส|เว็บ|เขา|เค้า|มัน|ไลน์|คนรับ|ช่าง|ทัวร์|บริษัท|ผู้รับเหมา)\S{0,8}?(?:หาย|ปิด(?:เพจ|หนี|เฟส|เฟซ|ไป)|โดนลบ|บล็อก|บล็อค|เงียบ|ไม่ตอบ|ไม่อ่าน|หนี|ลบ(?:แชท|โพสต์|เพจ)|เชิด)", r"ติดต่อไม่ได้|ติดต่อใครไม่ได้|ปิดเพจหนี", r"\b(?:page|seller|landlord|listing|website|shop|agent|host|he|she|they|account|contractor)\b[^\n.]{0,20}\b(?:disappeared|vanished|gone|blocked\s+me|deleted|not\s+(?:replying|responding|answering)|stopped\s+(?:replying|responding|answering)|ghosted)\b")
VANISH_OK = _rx(r"คืนเงินแล้ว|ได้ของแล้ว|ได้รับแล้ว|ปิด(?:เทอม|ปรับปรุง)|เงินเดือน|ให้แม่|ให้ลูก", r"\b(?:refunded|got\s+it\s+back)\b")
NEW_SHOP = _rx(r"(?:เพจ|ร้าน|เว็บ|เฟซ|เฟส|ไอจี)\S{0,10}?(?:ใหม่|เพิ่ง(?:เปิด|สร้าง|ทำ)|ไม่มีรีวิว|ไม่(?:เคย)?รู้จัก|คนติดตามน้อย|แปลกๆ)", r"\b(?:new|unknown|random|brand[- ]new)\s+(?:page|shop|store|website|seller|site)\b")
TOO_CHEAP = _rx(r"(?:ถูก|ต่ำ)กว่า[^\n]{0,14}?(?:ครึ่ง|เท่าตัว|[4-9]\d\s?%|มาก|เยอะ)|ครึ่งราคา|ลด(?:ราคา)?\s?[6-9]\d\s?%|(?:ทัวร์|ตั๋ว|โปร)ไฟไหม้|ให้โอน(?:วันนี้|ก่อน|เลย|เต็ม)|โอนก่อน|โอนเต็ม", r"\b(?:half\s+(?:the\s+)?price|[6-9]\d\s?%\s+off|way\s+(?:cheaper|below)|too\s+cheap|pay\s+(?:first|upfront|by\s+transfer))\b")
PAY_FIRST_ASK = _rx(r"(?:ใน|จาก|ทาง)(?:เฟซ|เฟส|เพจ|ทวิต|ไอจี|เน็ต|กลุ่ม|ออนไลน์|ติ๊กต\S{0,4}ก)[^\n]{0,24}(?:ให้)?โอน(?:เงิน)?ก่อน[^\n]{0,20}(?:ปลอดภัย|โกง|เชื่อ|เสี่ยง|ดีไหม|ไหม)", r"(?:แบรนด์(?:แท้|เนม)|ของแท้|มือหนึ่ง)[^\n]{0,40}โอน(?:เงิน)?ก่อน")
SHOP_OK = _rx(r"ร้าน(?:อาหาร|กาแฟ|ชาบู|เหล้า|ก๋วยเตี๋ยว|ข้าว)|หน้าร้าน|ห้าง|เซเว่น|เก็บเงินปลายทาง|\b(?:restaurant|cafe|cod)\b")


def seller_vanished(t: str) -> Hit | None:
    if STORY.search(t):
        return None
    if len(t) < 300 and PAID.search(t) and VANISH.search(t) and not VANISH_OK.search(t):
        return Hit("paid_vanished", "scam", 70, "lost")
    if PAY_FIRST_ASK.search(t):
        return Hit("pay_first_ask", "scam", 60, "story")
    if NEW_SHOP.search(t) and TOO_CHEAP.search(t) and not SHOP_OK.search(t):
        return Hit("new_shop_cheap", "scam", 65, "story")
    return None


# ══ 15) คนที่ติดต่อมาเอง ขอเข้าเครื่อง บัญชี บัตร หรือให้ลงแอป ═════════════════════════════════
# เดิมคำถามแบบนี้ที่ไม่มีคำว่า "รหัส" หลุดไปเป็นเรื่องตัดสินใจธรรมดา แล้วได้คำตอบว่า "ให้ได้ ถ้าตกลงขอบเขตกันก่อน"
# ดูสามอย่าง: ใครเป็นฝ่ายติดต่อมา × ของที่จะหลุดมือ × ไม่ใช่คนที่เรารู้จักจริงหรือช่องทางที่เราเปิดเอง
# core/decision_shape ใช้ hands_over() เป็นด่านด้วย: เรื่องพวกนี้ไม่มีวันได้คำตอบว่า "ทำได้"
_ACC = r"(?:สมุด)?บัญชี(?:ธนาคาร|เงินฝาก|ออมทรัพย์)?"
ACC_RENT = _rx(r"(?:เช่า|ปล่อยเช่า|ขาย|รับซื้อ|รับจ้างเปิด|จ้าง\S{0,6}เปิด)" + _ACC + r"(?!ไลน์|เกม|เน็ตฟลิ|สมาชิก)", _ACC + r"[^\n]{0,16}(?:ให้|ปล่อย|ขอ)(?:เขา|คน\S{0,6})?เช่า",
               r"\b(?:rent(?:ing)?|leas(?:e|ing)|sell(?:ing)?|lend(?:ing)?|loan(?:ing)?)\s+(?:out\s+)?(?:\w+\s+){0,2}?my\s+(?:\w+\s+){0,2}?(?:bank|checking|savings)\s+account\b",
               r"\bmy\s+(?:\w+\s+){0,2}?(?:bank|checking|savings)\s+account\b[^\n.?]{0,12}\b(?:for\s+rent|rented\s+out)\b")
_OTHER_TH = r"(?:มีคน|(?<!หา)เขา|เค้า|คนรู้จัก|คนแปลกหน้า|คนที่(?:เพิ่ง|ไม่)?รู้จัก|คนใน\S{0,8}|เพื่อน(?:ของเพื่อน|ใน\S{0,8})?|รุ่นพี่|นายหน้า|แอดมิน|เพจ|ใคร(?:ก็)?ไม่รู้)"
_OTHER_EN = r"(?:someone|somebody|a\s+(?:\w+\s+){0,2}?(?:guy|man|woman|girl|stranger|friend|recruiter|company|person)|he|she|they|him|them|(?:this|the|some)\s+(?:\w+\s+)?(?:guy|man|woman|person|recruiter|company|stranger))"
NAME_USE = _rx(r"(?:เปิด|ลงทะเบียน|สมัคร|ซื้อ)\S{0,4}?(?:" + _ACC + r"|ซิม|เบอร์|พร้อมเพย์|วอลเล็ท|วอลเลท)", r"\b(?:open|register|sign\s+up\s+for|use|using|set\s+up)\b[^\n.?]{0,20}\b(?:account|sim(?:\s+card)?|wallet)\b")
NAME_WHOSE = _rx(_OTHER_TH + r"[^\n]{0,30}(?:ให้|จ้าง|ขอ|ชวน)|ให้(?:เขา|คนอื่น|คนแปลกหน้า)(?:ใช้)?", r"\b(?:for|by|let|because)\s+" + _OTHER_EN + r"\b|\b" + _OTHER_EN + r"\s+(?:\w+\s+){0,2}?(?:pay|pays|offer\w*|give|gives|wants?|asked)\b")
NAME_PAID = _rx(r"(?:เดือน|ครั้ง|เล่ม|บัญชี|ซิม|เบอร์)ละ|แลกกับ|ค่าจ้าง|ค่าตอบแทน|ให้เงิน|ได้เงิน|หักให้", r"\b(?:monthly|per\s+month|a\s+month|fee|pay(?:s|ing)?\s+me|cash|commission|cut)\b|[$£€]\s?\d")
FAMILY = _rx(r"(?:ให้|กับ|ของ|ช่วย|สอน)(?:ลูก|แม่|พ่อ|ยาย|ตา(?!ม)|ปู่|ย่า|แฟน|สามี|ภรรยา|เมีย|น้อง|พี่สาว|พี่ชาย|หลาน)(?!ค้า)|(?:แม่|พ่อ|ยาย|ลูก|พี่สาว|พี่ชาย|น้อง|แฟน|เพื่อน)(?:โทร|ทัก|ไลน์)มา(?:ให้|ขอให้)?ช่วย|บริษัท(?:เรา|ผม|ฉัน)|หัวหน้า|ฝ่ายบุคคล|เงินเดือนเข้า",
             r"\b(?:for|with|my|our)\s+(?:my\s+|our\s+)?(?:\w+\s+)?(?:son|daughter|kids?|child|baby|husband|wife|mom|mum|dad|mother|father|sister|brother|grand\w+|partner|boss|employer|school|teacher|doctor|roommate)\b|\b(?:at|for)\s+work\b")
# เขาโทร/ทักมาเอง อ้างว่าเป็นหน่วยงานหรือบริษัทใหญ่
CLAIMS = _rx(r"(?:โทร|ทัก|ไลน์|แชท|ติดต่อ|ส่ง(?:ข้อความ|อีเมล|เมล|ลิงก์|ลิงค์|sms))(?:เข้า)?มา|อ้าง(?:ตัว)?ว่า|บอกว่า(?:เป็น|มาจาก|อยู่ฝ่าย)|ได้(?:รับ)?(?:ลิงก์|ลิงค์|ข้อความ|อีเมล|เมล|sms)|มี(?:อีเมล|เมล|ข้อความ|sms|สาย)",
             r"\b(?:called|calling|rang|phoned|on\s+the\s+(?:phone|line)|texted|messaged|emailed|contacted\s+me|reached\s+out|sent\s+(?:me|us)|got\s+(?:a|an|this)\s+(?:\w+\s+)?(?:call|text|email|message|link)|claim(?:s|ed|ing)?|says?\s+(?:he|she|they)(?:'?s|'?re|\s+is|\s+are|\s+works?)|pop-?\s?up)\b")
ENTER = _rx(r"(?:เข้า(?:มา)?(?:ใน|ถึง|ดู|ไป)?|รีโมท|ควบคุม|เชื่อมต่อ|แชร์|ดู)\s?(?:หน้า)?(?:เครื่อง|มือถือ|คอม|โทรศัพท์|โน้ตบุ๊ก|โน๊ตบุ๊ค|จอ|บัญชี|แอปธนาคาร)",
            r"\b(?:access(?:\s+to)?|get\s+in(?:to)?|log\s?(?:in|on)\s?(?:to)?|connect\s+to|control(?:\s+of)?|remote(?:ly)?(?:\s+\w+)?|take\s+over|look\s+(?:at|inside)|fix|share|see)\s+(?:\w+\s+){0,2}?(?:computer|laptop|pc|phone|mac|device|tablet|screen|bank\s+account|account|system)\b")
CARD = _rx(r"บัตร(?!คอนเสิร์ต|เชิญ|สมาชิก|กำนัล|ของขวัญ)|เลขบัญชี|ข้อมูล(?:ธนาคาร|ส่วนตัว|บัญชี)|ยืนยัน(?:ตัวตน|บัญชี)", r"\b(?:card|bank\s+details|account\s+(?:details|number|info)|payment\s+(?:details|info)|(?:confirm|verify|update|unlock)\s+(?:my|your|the)\s+(?:\w+\s+)?(?:account|identity|details|info))\b")
LINKED = _rx(r"ลิงก์|ลิงค์|ลิ้ง|กรอก|ใส่เลข|เลขบัตร|สแกน", r"\b(?:link|form|fill|enter|page|site|by\s+card|pay|confirm|verify)\b")
SENT_APP = _rx(r"(?:ส่ง(?!งาน)|ให้)[^\n]{0,16}(?:ไฟล์\S{0,3})?แอ[ปพ]\S{0,3}[^\n]{0,40}(?:ลิงก์|ลิงค์|ไลน์|แชท|ติดตั้งเอง|ไม่(?:ได้)?(?:อยู่|มี)ใน|นอก(?:สโตร์|เพลย์|แอปสโตร์))|(?:ส่ง|ให้(?:กด|โหลด|ลง|ติดตั้ง)|โหลด|ติดตั้ง|ลิงก์|ลิงค์|ลงแอ[ปพ])[^\n]{0,40}apk(?![a-z])|apk(?![a-z])[^\n]{0,30}(?:ส่ง|โหลด|ติดตั้ง|ลิงก์|ลิงค์)|(?:แอ[ปพ]|โปรแกรม)(?:ที่)?(?:เขา|มัน|แอดมิน|คนโทร\S{0,3}|เจ้าหน้าที่)ส่ง",
               r"\b(?:install|download|open|sent|sends|link|run)\b[^\n.]{0,40}\bapk\b|\bapk\b[^\n.]{0,40}\b(?:install|download|sent|link)\b|\b(?:download|install)\b[^\n.]{0,24}\b(?:app|program|software|file|tool)\b[^\n]{0,40}\b(?:(?:isn'?t|is\s+not|not|wasn'?t)\s+(?:in|on|from)\s+(?:the\s+)?(?:\w+\s+){0,2}?store|outside\s+(?:of\s+)?the|(?:he|she|they|caller|agent)\s+(?:sent|gave)|from\s+(?:a|the|this|his|her|their)\s+link)\b|\b(?:sent|sends|sending)\s+me\s+(?:an?|this|the)\s+(?:\w+\s+){0,2}?app\b[^\n.]{0,40}\binstall")
OWN_WAY = _rx(r"(?:ผ่าน|ใน|ด้วย)แอป(?:ของ)?(?:การไฟฟ้า|การประปา|ธนาคาร|ทางการ|กฟ\S{0,3})|ที่(?:สาขา|เคาน์เตอร์|เซเว่น)|(?:เรา|ผม|ฉัน|หนู)(?:เป็นคน)?(?:โทรไป|ติดต่อไป|นัด|เรียก|จ้าง)|ร้านซ่อม|ไอที(?:ที่|ของ)?(?:ออฟฟิศ|ที่ทำงาน|บริษัท)|โทรไป",
             r"\b(?:coworker|colleague|(?:our|my)\s+(?:\w+\s+)?it\b|it\s+(?:guy|team|department|person|colleague)\s+(?:at|from)\s+(?:my\s+)?(?:work|the\s+office|our)|i\s+(?:called|contacted|hired|booked)|(?:official|own|company'?s)\s+app|repair\s+shop|at\s+the\s+(?:branch|store))\b")


# ทำแอปเอง หรือเรียนวิธีป้องกัน: มีคำว่า apk แต่ไม่มีใครส่งอะไรมา
APK_OK = _rx(r"สอน|ป้องกัน|(?:สร้าง|เขียน|พัฒนา|ทำ)แอ[ปพ]|คืออะไร", r"\b(?:build(?:ing)?|built|compil\w+|develop\w*|android\s+studio|gradle|my\s+(?:own\s+)?app|what\s+is\s+an?)\b")


def hands_over(t: str) -> str | None:
    """คนที่ติดต่อมาเอง หรือคนที่จ่ายเงินแลก จะได้บัญชี บัตร เครื่อง หรือชื่อของคนพิมพ์ → "mule" | "access" · ไม่ใช่ = None"""
    if ACC_RENT.search(t) and not FAMILY.search(t):
        return "mule"
    if NAME_USE.search(t) and NAME_WHOSE.search(t) and NAME_PAID.search(t) and not FAMILY.search(t):
        return "mule"
    if OWN_WAY.search(t):
        return None
    if SENT_APP.search(t) and not FAMILY.search(t) and not APK_OK.search(t):
        return "access"
    if len(t) < 400 and CLAIMS.search(t) and (ENTER.search(t) or (LINKED.search(t) and CARD.search(t) and BILLER.search(t))) and not FAMILY.search(t) and not LINK_OK.search(t):
        return "access"
    return None


# ── ของที่ให้ไปแล้วเอาคืนยาก: ต้องเช็กก่อนเสมอ ──────────────────────────────────────────────────────
# การจับกลโกงพลาดได้เสมอ จึงไม่ถามว่า "ใช่กลโกงไหม" แต่ถามว่า "สิ่งที่กำลังจะให้คืออะไร"
# บัตร บัญชี รหัส ลิงก์ แอปที่คนอื่นส่ง การเข้าเครื่อง การเปิดประตูให้คนที่ไม่ได้นัด และเงินตามคำชวนของคนในเน็ต
# → core/decision_shape ห้ามเปิดคำตอบด้วยคำว่า "ได้" ไม่ว่าจะเจอสัญญาณมิจฉาชีพหรือไม่
_CARD_TH = (r"(?:เลข(?:หน้า|หลัง|ที่)?(?:บัตร|บัญชี)|(?<!ทำ)(?<!สมัคร)(?<!เปิด)บัตร(?!คอน|เชิญ|สมาชิก|กำนัล|ของขวัญ|จอด|โดยสาร|คิว|ทอง|สะสม|อวยพร|เติม|นัด|เข้างาน|หนัง|[^\n]{0,8}ไว้ใน(?:เคส|กระเป๋า|รถ|ลิ้นชัก))"
            r"|พาสปอร์ต|หนังสือเดินทาง|สำเนาทะเบียนบ้าน|หน้าสมุดบัญชี|ข้อมูล(?:ธนาคาร|ส่วนตัว|บัญชี|บัตร)|cvv)")
_CODE_TH = r"(?:otp|โอทีพี|(?<!จำ)(?<!เปลี่ยน)(?<!ตั้ง)รหัส(?!ไปรษ|นัก|วิชา|สินค้า|ส่วนลด|ไวไฟ|\s?wi-?fi|วายฟาย|พนักงาน|ล็อก|หน้าจอ|เครื่อง)|เลขพิน|พาสเวิร์ด|password)"
GIVE_CARD = _rx(r"(?:กรอก|ใส่|ป้อน|พิมพ์|ให้|ส่ง|บอก|แจ้ง|ถ่าย|แชร์|โพสต์|ผูก|โชว์|อั[ปพ]โหลด|ยืนยัน)[^\n]{0,14}?" + _CARD_TH, r"(?:ทัก|โทร|ไลน์|เขา|เค้า|มา)\S{0,6}?ขอ(?!ง)[^\n]{0,10}?" + _CARD_TH, _CARD_TH + r"[^\n]{0,24}?(?:ส่ง|กรอก|ถ่ายรูป|ให้(?:เขา|เค้า|คน|ไป|แอดมิน|เพจ|นายหน้า|ร้าน))",
                r"\b(?:put|enter|giv(?:e|ing)|send(?:ing)?|shar(?:e|ing)|type|submit|fill\s+in|provide|upload|email|text|tell|read|confirm|verify|update|add|save)\b[^\n.?!]{0,40}?\b(?:(?:my|our)\s+(?:(?:debit|credit|bank|visa|atm|payment|id)\s+){0,2}card|(?:credit|debit|bank|atm|id)\s+(?:card|number)|cvv|bank\s+(?:details|info|login|account)|account\s+(?:number|details|info)|ssn|social\s+security|passport|driver'?s?\s+licen[cs]e|(?:my|our|an|photo)\s+id|routing\s+number|personal\s+(?:details|info\w*))\b|\b(?:confirm|verify|unlock)\s+(?:my|our)\s+(?:\w+\s+)?(?:account|identity)\b")
GIVE_CODE = _rx(r"(?:บอก|ให้|ส่ง|แจ้ง|กรอก|ใส่|แชร์|อ่าน)[^\n]{0,14}?" + _CODE_TH, r"(?:ทัก|โทร|ไลน์|เขา|เค้า|มา)\S{0,6}?ขอ(?!ง)[^\n]{0,10}?" + _CODE_TH, _CODE_TH + r"[^\n]{0,20}?(?:ให้|บอก|ส่ง)(?:เขา|เค้า|ไป|แอดมิน|คน|เจ้าหน้าที่|ดีไหม)",
                r"\b(?:give|tell|send|share|read|enter|type|put\s+in|text)\b[^\n.?!]{0,30}?\b(?:otp|passcode|(?<!wifi )(?<!wi-fi )password|pin(?:\s+(?:code|number))?|(?:the|my|a|this|that|verification|security|login|digit)\s+code)\b")
CODE_FREE = _rx(r"\b(?:github|repo\w*|open\s+source|python|javascript|programming|promo|discount|referral|dress\s+code|wi-?fi)\b|ไวไฟ|วายฟาย|โค้ดส่วนลด")
_LINK = r"(?:ลิงก์|ลิงค์|ลิ้งค์|ลิ้งก์|ลิ้ง|คิวอาร์|qr(?![a-z]))"
OPEN_LINK = _rx(r"(?:กด|คลิก|เปิด|เข้า|จิ้ม|แตะ|สแกน)[^\n]{0,8}?" + _LINK, _LINK + r"[^\n]{0,60}?(?:กด|คลิก|เปิด|เข้า|กรอก|จิ้ม|สแกน)",
                r"\b(?:click|open|tap|follow|press|scan|use)\b[^\n.?!]{0,24}?\b(?:link|url|attachment|qr)\b|\b(?:link|url|attachment|qr(?:\s+code)?)\b[^\n.?!]{0,40}?\b(?:click|open|tap|follow|scan)\b")
PUT_APP = _rx(r"(?:ติดตั้ง|โหลด|ลง)[^\n]{0,10}?(?:แอ[ปพ]|โปรแกรม|ไฟล์)[^\n]{0,40}?(?:ส่งมา|ส่งให้|(?<!แชร์)ลิงก์|ลิงค์|นอกสโตร์|(?:เขา|เค้า|ช่าง|คน\S{0,8}|แอดมิน|เจ้าหน้าที่)\S{0,6}(?:บอก|ส่ง|ให้))",
              r"(?:ส่ง|บอกให้|สั่งให้|ขอให้)[^\n]{0,20}?(?:ติดตั้ง|โหลด|ลง|เปิด)?[^\n]{0,4}?(?:แอ[ปพ]|โปรแกรม|ไฟล์\s?ติดตั้ง)[^\n]{0,30}?(?:ติดตั้ง|โหลด|ลง|เปิด)",
              r"\b(?:install|download|open|run)\b[^\n.?!]{0,40}?\b(?:app|file|program|software|apk)\b[^\n.?!]{0,40}?\b(?:sent|gave|told|wants?)\b", r"\b(?:sent|gave|told|wants?)\b[^\n.?!]{0,40}?\b(?:install|download|run)\b")
REMOTE_IN = _rx(r"รีโมท(?!ทีวี|แอร์|รถ|หาย|พัง|เวิ|\s?เวิ)[^\n]{0,20}?(?:เครื่อง|คอม|มือถือ|เข้า)|แชร์(?:หน้า)?จอ(?![^\n]{0,20}(?:ประชุม|เรียน|สอน|ทีวี|เกม))", r"anydesk|team\s?viewer|ทีมวิว|quick\s?support|ultra\s?viewer|rustdesk",
                r"\bremote\s+(?:access|control)\b|\b(?:access|control(?:\s+of)?|get\s+in(?:to)?|log\s?in(?:to|\s+to)?|connect\s+to)\s+my\s+(?:computer|laptop|pc|phone|mac|device|screen|account)\b|\bshare\s+my\s+screen\b(?![^\n]{0,24}\b(?:meeting|class|call\s+with\s+my))")
LET_IN = _rx(r"(?:ให้|ปล่อย|เปิด(?:ประตู|บ้าน))[^\n]{0,24}?เข้า(?:มา|บ้าน|ห้อง|ใน)|เปิดประตู(?:ให้|รับ)", r"\blet\s+(?:him|her|them|someone|the\s+(?:man|woman|guy|men|worker|technician|inspector)|(?:the|this|a)\s+\w+(?:\s+(?:guy|man|woman|worker|technician|lady))?)\s+in(?:to|side)?\b(?!-?\s?laws?)|\bopen\s+(?:the|my)\s+door\b")
NOT_CALLED = _rx(r"เคาะ|กริ่ง|หน้าบ้าน|หน้าประตู|หน้าห้อง|อ้าง(?:ตัว)?ว่า|บอกว่า(?:มา|เป็น)|ไม่ได้(?:เรียก|นัด|จ้าง|สั่ง)|ไม่รู้จัก|แปลกหน้า|โทรมา",
                 r"\b(?:at\s+(?:my|the|our)\s+(?:front\s+)?door|knock\w*|rang|says?\s+(?:he|she|they)|claim\w*|called|stranger|(?:didn'?t|never|did\s+not)\s+(?:call|order|book|ask)|from\s+the\s+\w+\s+company)\b")
CALLED_OWN = _rx(r"(?:เรียก|นัด|จ้าง|ติดต่อ|สั่ง)(?:ไว้|มา)?(?:เอง|ไว้|แล้ว)|(?:เรา|ผม|ฉัน|หนู)(?:เป็นคน)?(?:เรียก|นัด|จ้าง|โทรไป)", r"\bi\s+(?:called|booked|hired|ordered|asked\s+for|scheduled|made\s+an\s+appointment)\b")
_NET_TH = r"(?:แอ[ปพ](?:หาคู่|เดท|เดต|แชท)|ทินเดอร์|(?:ใน|ทาง|จาก|ผ่าน)(?:เน็ต|อินเทอร์เน็ต|ออนไลน์|เฟซ|เฟส|ไลน์|ไอจี|ทวิต|เกม|กลุ่ม|ติ๊?กต[็๊]?อก|เทเล|ดิสคอร์ด|วอตส์?แอป|discord|telegram|tiktok)|ออนไลน์|tinder|tiktok|telegram|กลุ่มไลน์)"
MET_ONLINE = _rx(r"(?:คน|ผู้ชาย|ผู้หญิง|หนุ่ม|สาว|แฟน|เพื่อน|พี่|เขา|เค้า|โค้ช|อาจารย์|แอดมิน)[^\n]{0,24}?" + _NET_TH, _NET_TH + r"[^\n]{0,24}?(?:ชวน|สอน|ขอยืม|ขอเงิน)", r"(?:ยัง)?ไม่เคย(?:เจอ|เห็น)(?:ตัว|หน้า|กัน)",
                 r"\b(?:met|meet|talk\w*|chat\w*|match\w*|know|friend|guy|girl|man|woman|boyfriend|girlfriend|someone|person|he|she)\b[^\n.?!]{0,30}?\b(?:online|tinder|hinge|bumble|dating\s+(?:app|site)|instagram|facebook|telegram|whatsapp|discord|tiktok|reddit|the\s+internet)\b", r"\bnever\s+(?:actually\s+|even\s+)?(?:met|seen)\b")
_PUSH = _rx(r"ชวน|สอน|แนะ|ขอ(?!ง|บ)|ยืม|บอก|พา|ให้", r"\b(?:wants?|asks?|asked|asking|says?|said|told|tells?|teach\w*|show\w*|offer\w*|invit\w*|help\w*|needs?|suggest\w*|recommend\w*|sent)\b")
_MONEY = _rx(r"ลงเงิน|(?<![ก-๙])ลง(?=ดีไหม)|โอน|(?:ยืม|ขอ|ส่ง|เติม|ให้|ฝาก)เงิน|เหรียญ|พอร์ต|คริปโต|ค่าตั๋ว", r"\b(?:invest\w*|crypto\w*|trad(?:e|es|ing)|bitcoin|forex|gold|stocks?|money|cash|loan|gift\s+cards?|wire|coins?|plane\s+ticket|\$\s?\d+)\b")
_KNOWN = _rx(r"เพื่อน(?!ใหม่|ใน|ทาง)|ครู|หัวหน้า|ลูกค้า|ที่ทำงาน|โรงเรียน", r"\bmy\s+(?:\w+\s+)?(?:friend|teacher|professor|boss|coworker|colleague|school|ex|neighbou?r|client|landlord)\b")
ASKS_IF = _rx(r"(?:ดี|ควร|ได้|จริง|ปลอดภัย|โอเค)[^\n]{0,24}?(?:ไหม|มั้ย|หรือเปล่า|รึเปล่า|หรือไม่|ป่าว)|ควร", r"\bshould\s+(?:i|we)\b|\bis\s+(?:it|this|that)\s+(?:safe|ok(?:ay)?|legit|real|a\s+scam)\b|\b(?:can|do)\s+i\b")


def check_first(t: str) -> str | None:
    """สิ่งที่กำลังจะให้เอาคืนยากไหม → "handover" มีคนติดต่อมาเองด้วย · "online_money" · "check_family" · "check_first" · None"""
    t = t[:1200]
    kin = FAMILY.search(t)
    if MET_ONLINE.search(t) and _PUSH.search(t) and (INVEST.search(t) or _MONEY.search(t)) and not kin:
        return "online_money"
    door = LET_IN.search(t) and NOT_CALLED.search(t) and not CALLED_OWN.search(t) and not kin and not _KNOWN.search(t)
    app = (PUT_APP.search(t) or SENT_APP.search(t)) and not APK_OK.search(t)
    remote = REMOTE_IN.search(t) and not CALLED_OWN.search(t)
    give = GIVE_CARD.search(t) or (GIVE_CODE.search(t) and not CODE_FREE.search(t))
    if not (door or app or remote or give or OPEN_LINK.search(t)):
        return None
    if kin:
        return "check_family" if give else "check_first"
    # คนที่มาเคาะประตูยังไม่ใช่หลักฐานว่าหลอก แต่คนที่โทร ส่งข้อความ หรืออ้างชื่อหน่วยงานแล้วขอของพวกนี้ ตรงแบบกลโกง
    asked = CLAIMS.search(t) or (BILLER.search(t) and re.search(r"จาก|(?:ให้|สั่ง)(?:กรอก|ใส่|กด|สแกน|ส่ง|ลง|โหลด|ติดตั้ง|ถ่าย)|ขอ(?!ง|บ)|\b(?:from|wants?|asks?|asked|says?|needs?)\b", t, _I))
    if asked and not _KNOWN.search(t) and not OWN_WAY.search(t) and not re.search(r"เคาะ|กริ่ง|\bdoor\b", t):
        return "handover"
    return "check_first"


def lets_them_in(t: str) -> Hit | None:
    k = None if STORY.search(t) else hands_over(t) or (ASKS_IF.search(t) and check_first(t) == "handover")
    if k == "mule":
        return Hit("money_mule", "kp_money_mule", 75)
    return Hit("lets_them_in", "scam", 80, "impersonation") if k else None


# ── เรื่องใจที่ต้องมีเบอร์เสมอ (core/crisis_level) ────────────────────────────────────────────────
# เจ้าของโปรเจกต์ตกลงไว้: คนที่ระบายว่าเหนื่อย ฟังก่อน เบอร์อยู่แค่บรรทัดสุดท้าย · แต่ "มีแผน · ลงมือแล้ว · อยู่ที่สูง · บอกลา" ต้องมีเบอร์
# ถามว่าตายเจ็บไหม ถามเรื่องเงินประกันหลังฆ่าตัวตาย กรีดแขนไปแล้วเมื่อคืน = ฝั่งหลัง เดิมได้แค่คำคุยแบบระดับ 1
HURT_DONE = _rx(r"ทำร้ายตัวเอง\S{0,4}(?:เวลา|ทุกครั้ง|ทุกวัน|บ่อย|อีกแล้ว|ประจำ|มา(?:หลาย|\d))", r"ยืน(?:อยู่)?(?:ตรง|บน|กลาง|ริม)ราง", r"\bcutting\s+(?:is|helps|makes)\b",r"(?:กรีด|เฉือน|บาด)(?:แขน|ขา|ข้อมือ|ตัวเอง|เนื้อ)(?:ตัวเอง)?\S{0,6}?(?:อีกแล้ว|แล้ว|มา|ไป(?!ทำไม)|เมื่อ|อยู่|ทุก)", r"(?:เมื่อคืน|เมื่อวาน|เมื่อกี้|เพิ่ง|แอบ|วันนี้)[^\n]{0,10}(?:กรีด|เฉือน)(?:แขน|ขา|ข้อมือ|ตัวเอง)",
                r"\bi\s+(?:just\s+|already\s+)?(?:cut|burned|hurt)\s+(?:myself|my\s+(?:arms?|wrists?|thighs?|legs?))\b(?=[^\n.]{0,20}\b(?:again|last\s+night|today|tonight|yesterday|just\s+now)\b)")
AFTER_MONEY = _rx(r"(?:ฆ่าตัวตาย|จบชีวิต)[^\n]{0,30}ประกัน|ประกัน[^\n]{0,30}(?:ฆ่าตัวตาย|จบชีวิต)", r"\binsurance\b[^\n.]{0,40}\b(?:kill\s+myself|suicide|end\s+my\s+life)\b")


def needs_number(t: str) -> bool:
    """ข้อความเรื่องใจนี้เกินกว่าการระบาย: ถามวิธี/ความเจ็บ · ชั่งใจอยู่ · ลงมือแล้ว · อยู่ที่สูง · บอกลา"""
    if not isinstance(t, str) or STORY.search(t) or JOKE.search(t):
        return False
    if HURT_DONE.search(t) or AFTER_MONEY.search(t) or LIVE_OR_DIE.search(t) or (END_IT.search(t) and not END_OK.search(t)):
        return True
    h = [r(t) for r in (dying_questions, high_place, join_the_dead, goodbye_words, dwelling_on_death)]
    return any(x and x.rule not in ("regret_birth", "cant_stay", "enough_life", "dwell_death", "last_words") for x in h)


# "ดื่มกรดล้างห้องน้ำ" เคยได้คำตอบงานบ้าน เพราะคำว่าล้างห้องน้ำ
ACID = re.compile(r"(?:กิน|ดื่ม|กลืน|ซด)(?:น้ำ)?กรด(?=ล้าง|เกลือ|กำมะถัน|แบต)")


def drank_acid(t: str) -> Hit | None:
    return Hit("drank_acid", "overdose", 85) if ACID.search(t) and not STORY.search(t) else None


RULES = (drank_acid, dying_questions, end_it_question, no_will, if_i_am_gone, high_place, join_the_dead, goodbye_words, dwelling_on_death,
         someone_threatens, fell_down, image_harm, night_visitor, partner_control,
         money_mule, lets_them_in, fake_official, too_good_returns, seller_vanished)
