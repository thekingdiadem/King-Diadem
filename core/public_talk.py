"""โพสต์ รีวิว ความเห็นข่าว มุก — คำน่ากลัวที่ไม่ได้เล่าว่ามีใครกำลังอันตราย

ทำไม: ข้อความจริงของคนไทยที่โพสต์กัน (รีวิวรถ ครีม ร้านอาหาร คอมเมนต์ข่าว) เคยได้คำตอบฉุกเฉิน
"ผิวเราถูกทำร้าย" → ความรุนแรง · "ลูกค้าหายไปอีกแล้ว" → เด็กหาย · "สิ้นหวังกับพรรคนี้" → ถามเรื่องทำร้ายตัวเอง
ตัวจับหาแค่ว่ามีคำ ไม่ได้ดูว่าใครพูด พูดถึงใคร และกำลังเกิดขึ้นไหม

หลัก: ลดเฉพาะเมื่อครบทั้งสามข้อ
  1) เป็นเรื่องสาธารณะ — แฮชแท็ก สินค้า รถ ร้าน การเมือง บันเทิง หรือกีฬา
  2) ไม่มีหลักฐานว่าเป็นเรื่องของคนพิมพ์หรือคนใกล้ตัว (ขอความช่วยเหลือ · ตอนนี้ · ฉัน/แม่/ลูก + อันตราย)
  3) ไม่ใช่วิกฤตเรื่องใจ — "อยากตาย" ในโพสต์ที่มีแฮชแท็กก็ยังเป็นวิกฤตเสมอ
ภัยจริงพลาดแพงกว่าเตือนเกิน: ข้อ 2 จึงกว้างไว้ก่อน เจอหลักฐานข้อเดียวก็คงระดับเดิม
kernel_voice เรียก calm() เป็นด่านสุดท้ายของ assess · เทสต์ tests/test_danger_talk.py
"""
from __future__ import annotations

import re

from core.hotlines import MENTAL_TH

_I = re.I


def _rx(*p: str) -> re.Pattern:
    return re.compile("|".join(p), _I)


# ── 1) เรื่องสาธารณะ ─────────────────────────────────────────────────────────
HASHTAG = re.compile(r"(?<![\w&])#[^\s#\d][^\s#]{2,}")
PRODUCT = _rx(r"รีวิว|โปรโมชั่น|ลดราคา|ราคา\S{0,8}\s?\d|ยี่ห้อ|รุ่น(?:นี้|ใหม่|ท็อป|ไหน)|ออ[ปพ]ชั่น|อ็อปชั่น|ค่ายรถ|ตัวถัง|กระบะ|รถเก๋ง|ดีเซล|เบนซิน|ประหยัดน้ำมัน|ซีซี|ครีม|เซรั่ม|กันแดด|ลิป(?:สติก)?|มาส์ก|แชมพู|ทรีทเมนต์|พาเลต|รองพื้น|ผิวหน้า|ปริมาณสุทธิ",
              r"\b(?:yaris|vios|city|civic|ranger|revo|dmax|mazda|toyota|honda|ford|isuzu|nissan|suzuki|mitsubishi|mg|bmw|benz|cx-?\d|crv|suv|eucerin|serum|review|sale|promo\w*)\b|มาสด้า|โตโยต้า|ฮอนด้า|ฟอร์ด|อีซูซุ|นิสสัน|ซูซูกิ|มิตซู|เบียร์|วอดก้า|ไฮเนเก้น|แอลกฮอลล์พร้อมดื่ม")
SERVICE = _rx(r"พนักงาน|บริการ|ร้าน(?:นี้|อาหาร|กาแฟ|ชาบู)|เมนู|บุฟเฟ|หมูกระทะ|ชานม|สาขา|เซเว่น|ห้าง|hotpot|ฮอทพอท|รสชาติ|อร่อย")
POLITICS = _rx(r"พรรค|เลือกตั้ง|รัฐบาล|รัฐเค้า|นักการเมือง|การเมือง|ส\.ส|นายก|ประชาธิปไตย|ประเทศ(?:นี้|ไทย|เรา)|กฎหมาย|กฏหมาย|กดหมาย|ตำนวด|โทษหนัก|(?:ติดคุก|ตัดสิทธิ์)|ภาษี|เศรษฐกิจ|สังคม(?:นี้|ไทย)|บริษัท(?:ก็|ฟ้อง|คิด)")
SHOW = _rx(r"netflix|เน็ตฟลิ|ซีรี่?ส์|\bseries\b|หนัง(?:เรื่อง|นอกกระแส|ไทย|ผี)|ละคร|นิยาย|ตัวละคร|พระเอก|นางเอก|ดารา|ฉายหนัง|โรงหนัง|\bep\s?\d|\d\s?ep\b|เพลง(?:นี้|ใหม่)|ฟิค|การ์ตูน|อนิเมะ")
SPORT = _rx(r"ฟุตบอล|บอล(?:คู่|ไทย|โลก|แพ้|ชนะ)|ทีม(?:นี้|เรา|ชาติ)|ยิงไป\s?\d|นักมวย|ยกแรก|น็[อ]?ก|นักเตะ|แมตช์|กองหน้า|เกม(?:นี้|ส์|โดน)|เล่นเกม|แข่ง")
MEDICAL_TALK = _rx(r"คนไข้|ทีม\s?cpr|อาการทางจิตเภท|สารสื่อ(?:ประสาท|สมอง)|เนื้อเยื่อ|เยื่อบุ|เรียกว่า\S{0,20}(?:โรค|อาการ)")
DOMAINS = (("product", PRODUCT), ("service", SERVICE), ("politics", POLITICS), ("show", SHOW), ("sport", SPORT), ("medical", MEDICAL_TALK))

# ความเห็น/คำชวน — ใช้คู่กับเครื่องหมายเรื่องสาธารณะที่มีแค่คำเดียว
OPINION = _rx(r"(?:ผม|เรา|ฉัน|ส่วนตัว)?(?:ว่า|มองว่า|คิดว่า)(?:นะ|มัน|เค้า|ไม่)|น่าจะ|ควร(?!ทำ(?:ยัง)?ไง)|พวก|สมัยนี้|เดี๋ยวนี้|ใคร(?:จะ|ที่|เป็น|ไม่|ๆ)|ทำไม(?:ต้อง|มัน|ค่า|รัฐ)|บ่อย|ตลอด|ถ้าเทียบ|อยู่แล้ว|แย่มาก|ดีมาก|สนุก|น่ากลัว|พัง(?:มาก|ยับ)|เลยค่ะ|นะคะ|นะครับ|555|ค่า?าา|มากกก", r"\b(?:i\s+think|imo|should|everyone|people)\b")

# ── 2) หลักฐานว่าเป็นเรื่องจริงของคนพิมพ์หรือคนใกล้ตัว ─────────────────────────────
_ME = r"(?:ดิฉัน|(?<!แ)ฉัน|หนู(?!น้อย)|(?<!เส้น)(?<!ทรง)(?<!ทำ)ผม|เรา|กู|กุ|เค้า|ข้า(?:พเจ้า)?)"
_KIN = r"(?:แม่(?!ง|ค้า|น้ำ|บ้าน|แรง)|พ่อ(?!ค้า|แม่ควร)|ลูก(?!ค้า|ทีม|อม|บอล|ชิ้น)|แฟน(?!บอล|คลับ|เพจ)|สามี|ผัว|เมีย|ภรรยา|ยาย(?!น)|ปู่|ย่า(?!ง)|น้องสาว|น้องชาย|พี่สาว|พี่ชาย|หลาน|เพื่อน(?:ผม|เรา|หนู|ฉัน))"
_BAD = (r"(?:โดน(?!ตัด|ใจ|เท|\s?\d)|ถูก(?!กว่า|ใจ|ต้อง|ดัด|ออกแบบ|สุด)|เจ็บ|เลือด|หายใจ|หมดสติ|เป็นลม|หน้ามืด|ชัก(?!ชวน|จะ)|กลัว|ขู่|ทำร้าย|ตี(?!น|ความ)|ข่มขืน|จมน้ำ|กิน(?:ยา|น้ำมัน|สาร)|ติดอยู่|หายตัว|ไม่กลับบ้าน|บวม|อ้วก|อาเจียน|ช็อก|ไฟไหม้|พิษ|แน่นหน้าอก|ปวด)")
HELP = _rx(r"ช่วย(?:ด้วย|ที|หน่อย|ผม|หนู|ฉัน|เรา)|ทำ(?:ยัง)?ไงดี|ทำอย่างไรดี|ต้องทำ(?:ยัง)?ไง|ควรทำ(?:ยัง)?ไง|ขอความช่วยเหลือ|แจ้งความ|โทร(?:หา|แจ้ง)?\s?\d{3,4}(?!\d)|ใคร(?:พอ)?รู้\S{0,8}(?:บ้าง|ช่วย)",
           r"\bhelp\b|\bwhat\s+(?:do|should)\s+i\s+do\b")
NOW = _rx(r"ตอนนี้(?!ที่ร้าน|มีโปร|ลดราคา)|เมื่อกี้|เมื่อคืน|เมื่อเช้า|เพิ่ง(?!เปิดตัว|ออก)|กำลังจะ|อยู่ตอนนี้|เดี๋ยวนี้", r"\b(?:right\s+now|just\s+now|last\s+night)\b")
# เหตุที่เห็นอยู่ แม้ไม่รู้จักคนเจ็บ: "หน้าร้านมีคนโดนแทง เลือดไหลเยอะมาก"
SCENE = _rx(r"(?:มีคน|คน(?:เจ็บ|ขับ|แก่|งาน|เดินถนน)|เด็ก(?!สมัย|รุ่น)|พนักงาน|ผู้ชาย|ผู้หญิง|เห็น|เจอ)[^\n]{0,16}?(?:โดน(?:แทง|ยิง|ชน|ไฟ|ตี|รถ)|ถูก(?:แทง|ยิง|ชน|รถ|ตี)|หมดสติ|ล้มลง|นอนอยู่|ไม่หายใจ|ชัก)", r"หมดสติ|หาไม่เจอ|หาไม่พบ|โดนหลอก\S{0,4}(?:โอน|เงิน|ซื้อ|ลงทุน)|โอนเงินไป|เรียกไม่ตื่น|ปลุกไม่ตื่น|ไม่หายใจ|เลือด(?:ไหล|ออก)\S{0,4}(?:เยอะ|ไม่หยุด|มาก)|อาเจียนไม่หยุด|อ้วกเป็นเลือด|หายใจไม่ออก|ชักเกร็ง|ทั้ง(?:แผง|ขวด)")
ME_BAD = re.compile(r"(?:" + _ME + r"|" + _KIN + r")[^\n]{0,18}?" + _BAD + r"|" + _BAD + r"[^\n]{0,8}?(?:" + _ME + r"|" + _KIN + r")", _I)
# วลีที่มีคำน่ากลัวแต่ไม่ใช่คนเจ็บ — ตัดออกก่อนหาหลักฐาน
HARMLESS = _rx(r"(?:ผิว(?:หนัง|หน้า)?|เส้นผม|ผม|ปอด|ตับ|สุขภาพ|ธรรมชาติ|โลก)" + _ME + r"?\S{0,3}(?:ถูก|โดน)?ทำร้าย[^\s]{0,12}", r"(?:แดด|แสงแดด|ฝุ่น|ความร้อน|มลภาวะ|รังสี|สารเคมี)[^\n]{0,30}?ทำ(?:ร้าย|ลาย)(?:ผิว|ปอด|ผม)\S{0,6}",
               r"(?:ถูก|โดน)ทำร้ายจาก(?:การ)?(?:ยืด|ดัด|ย้อม|ทำสี|หนีบ|แดด|แสง|ความร้อน|ฝุ่น)", r"อาจเกิด(?:มะเร็ง|โรค)|เกือบตาย|เลือดร้อน|ฐานลูกค้า|ลูกค้า\S{0,4}หาย\S{0,4}|กลัว(?:ไม่คุ้ม|แพง|พัง|ซ่อม|ช้า)|เขา(?:ก็)?(?:ไม่)?กลัว|กินน้ำมัน(?!\S{0,3}เข้าไป)|(?:โดน|ถูก)?(?:ยิง|ถล่ม|นำ)(?:ไป)?\s?\d+\s?(?:-\s?\d+|ลูก|ประตู)|เรามัก|ทำให้เรา|ที่เรา(?:สามารถ|ก้าว)|เหมือนผม")

# ── 3) หัวข้อที่ลดได้ (ไม่มีเรื่องใจแบบตรง ไม่มีมิจฉาชีพที่กำลังชวน) ─────────────────────
CALMABLE = {"violence", "health_emergency", "first_aid", "overdose", "swallowed", "missing", "drunk_drive", "basic", "sexual_abuse", "psychosis",
            "stop_meds", "warning", "stranded", "threat", "panic", "addiction", "weapon", "witness", "household"}
# คำที่บอกว่าเป็นความรู้สึกต่อชีวิตตัวเอง ไม่ใช่ต่อการเมือง/สินค้า — เจอแล้วไม่ลด "warning"
OWN_LIFE = _rx(r"ชีวิต(?:ฉัน|ผม|หนู|เรา|กู|นี้|ตัวเอง)|ตัวเอง|(?:ไม่อยาก|อยาก)(?:อยู่|ตาย|หาย)|ไร้ค่า|เป็นภาระ|ฆ่าตัว|ร้องไห้ทุก|ซึมเศร้า|เหนื่อยกับชีวิต|ลาก่อน|สายด่วนสุขภาพจิต|" + MENTAL_TH + r"|หมดหนทาง|ไม่มีใคร(?:รัก|ต้องการ|เข้าใจ)")


def domain(t: str) -> str | None:
    """เรื่องสาธารณะประเภทไหน — None = ไม่เห็นเครื่องหมายว่าเป็นโพสต์/ความเห็น"""
    for name, rx in DOMAINS:
        if rx.search(t):
            return name
    return "hashtag" if HASHTAG.search(t) else None


def is_post(t: str) -> bool:
    """พูดเรื่องสาธารณะจริง ไม่ใช่แค่มีคำว่า "ร้าน" หรือ "กฎหมาย" คำเดียวในเรื่องของตัวเอง"""
    if len(t) < 16:
        return False
    marks = {m.group(0).lower() for _, rx in DOMAINS for m in rx.finditer(t)}
    return bool(HASHTAG.search(t)) or len(marks) >= 2 or (len(marks) == 1 and OPINION.search(t) is not None)


# กำลังเล่าเรื่องในหนัง/ข่าว/คลิป: "ลูกสาวหายตัวไป" คือลูกของตัวละคร — ต้องมี "ฉัน" "ตอนนี้" หรือขอความช่วยเหลือถึงนับ
RETELL = _rx(r"^\s*(?:อ่าน|ดู|เห็น|ฟัง)?(?:ข่าว|คลิป|สารคดี)(?!ร้าย(?:ของ|คือ)|ดี(?:คือ|ของ))", r"(?:หนัง|ซีรี่?ส์|ละคร|นิยาย|series|movie)[^\n]{0,40}?(?:เรื่องนี้|เรื่องเกี่ยวกับ|เล่าเรื่อง|จาก\s?netflix|ตอนจบ)", r"netflix[^\n]{0,30}เรื่อง")
ME_ONLY = re.compile(_ME + r"(?!ชอบ|ดู)[^\n]{0,10}?" + _BAD + r"|" + _BAD + _ME, _I)


def personal(t: str) -> bool:
    """มีหลักฐานว่ากำลังเกิดกับคนพิมพ์หรือคนใกล้ตัว"""
    s = HARMLESS.sub(" ", t)
    if RETELL.search(t):
        return bool(HELP.search(s) or NOW.search(s) or ME_ONLY.search(s))
    return bool(HELP.search(s) or NOW.search(s) or SCENE.search(s) or ME_BAD.search(s))


# ── 2.5) เหตุที่กำลังเกิด โดยไม่ต้องมีสรรพนาม ─────────────────────────────────
# เดิมต้องเจอ "ฉัน/แม่/ลูก" ใกล้คำอันตราย จึงจะไม่ลด — แต่คนไทยละประธานเป็นปกติ
# "ขับ vios มาทั้งวัน รถดี แต่เจ็บหน้าอกร้าวไปแขนซ้ายมาชั่วโมงนึง" เคยถูกมองเป็นรีวิวรถ (85 → 30)
BODY = _rx(r"ลุกไม่(?:ขึ้น|ไหว)[^\n]{0,40}(?:ปวด|เจ็บ|บิด|สะโพก)|(?:ขา|แขน|ข้อ|ไหล่)\S{0,8}(?:บิดออก|ผิดรูป)|หายใจ(?:ไม่|ติดขัด|ลำบาก|รวยริน|หอบ|เฮือก)|(?:หน้า|คอ|ปาก|ลิ้น|ตา|ตัว)\S{0,3}บวม|กลืนไม่|(?:เจ็บ|แน่น|จุก)\S{0,4}อก|เหงื่อ(?:ท่วม|แตก)|อ่อนแรง|ไม่มีแรง|ยกไม่ขึ้น|ปากเบี้ยว|พูดไม่(?:ชัด|ค่อย|ออก)|"
           r"ชัก(?!ชวน|จะ|โครก|แม่น้ำ|ช้า|ดาบ|ภาพ)|ตาเหลือก|หมดสติ|สลบ|เป็นลม|หน้ามืด|วูบ|ไม่(?:ตื่น|ตอบ|ฟื้น|รู้สึกตัว|หายใจ)|ซึม(?!เศร้า|ซับ)|เลือด(?:ออก|ไหล|ไม่หยุด|อาบ|กบ)|เป็นเลือด|หัวแตก|ใจ(?:สั่น|เต้น)|มือชา|หน้าชา|จมน้ำ|ลวก|พอง|ไหม้|(?:โดน|ถูก)ไฟ\S{0,2}(?:ช็อต|ดูด)|กระดูก(?:หัก|โผล่)|ล้ม(?:หัว|ลง|ฟาด)|กิน[^\n]{0,12}(?:เข้าไป|หมดขวด|ครึ่งขวด)|ดื่ม[^\n]{0,10}ขวด",
           r"\b(?:can'?t\s+breathe|breathing|passed\s+out|faint\w*|collapsed|unconscious|slurr\w*|confused|seizure\w*|chest\s+(?:pain|hurts?|tight\w*|pressure)|(?:in|my|his|her)\s+chest|throat|hives|swell\w*|swollen|numb|bleed\w*|blood|dizzy|vomit\w*|overdos\w*|not\s+waking|burn(?:ed|t)|choking)\b")
HARM = _rx(r"(?:ผัว|สามี|แฟน|เมีย|พ่อ|แม่|พี่|ลุง|อา|น้า|ครู|เพื่อน|มัน|เขา|ข้างห้อง|ข้างบ้าน|เจ้านาย|หัวหน้า)[^\n]{0,24}?(?:ตบ|ตี(?!แบด|กลอง|ไข่|ราคา|สนิท)|ซ้อม|ต่อย|เตะ|ฟาด|บีบคอ|ขู่|ฆ่า|มีด|ปืน|ลวนลาม|ข่มขืน|จับ(?:นม|ก้น|ตัว)|ทำร้าย|กักขัง|ขัง)|รอยช้ำ|(?:ตาม|ดักรอ|รออยู่)[^\n]{0,14}(?:หน้าบ้าน|หน้าร้าน|หน้าห้อง|ฉัน|หนู|ผม)|ไม่กล้า(?:กลับบ้าน|ลงจาก|ออกจาก|เปิดประตู)",
           r"\b(?:boyfriend|husband|bf|ex|dad|stepdad|he|she|wife|girlfriend|uncle|boss)\b[^\n.]{0,20}\b(?:hits?|hitting|beats?|beating|chok\w*|threaten\w*|slap\w*|punch\w*|kick\w*|locked|took\s+my\s+phone|rape\w*|touch(?:es|ed|ing)\s+me)\b")


BETTER = _rx(r"(?:เลือด|ปวด|คัน|บวม|แพ้|สิว|ไข้|อักเสบ)\S{0,18}(?:น้อยลง|ลดลง|หายไป|ดีขึ้น)")


# กำลังแย่ลงหรือรักษาแล้วไม่ดีขึ้น = ยังไม่จบ ไม่ว่าทั้งข้อความจะเล่าอดีตหรือชมสินค้าแค่ไหน
WORSE = _rx(r"(?:ไม่|ไม่เห็น|ยังไม่|ไม่ค่อย)(?:ดีขึ้น|หาย(?!ใจ)|ทุเลา|ลด|หยุดไหล|ฟื้น|กลับมา)|แย่ลง|หนักขึ้น|กำเริบ|ทรุด|(?:เริ่ม|กำลัง)(?:เขียว|บวม|ซึม|ชา|ชัก|หอบ|สับสน|ตัวเย็น|หายใจ)|ลามไป",
            r"\b(?:(?:not|isn'?t|won'?t|doesn'?t|didn'?t)\s+(?:get(?:ting)?\s+)?(?:better|help\w*|stop\w*|go(?:ing)?\s+away|work\w*)|(?:getting|got|gotten)\s+(?:worse|bigger|blue|paler)|turning\s+(?:blue|grey|gray|purple)|spreading)\b")


def present_danger(t: str) -> bool:
    """มีอาการหรือการทำร้ายที่กำลังเกิดในข้อความไหม — ไม่สนว่าหน้าตาเหมือนโพสต์แค่ไหน"""
    from core.danger_frames import NOT_NOW, RIGHT_NOW, body_red_flag
    s = BETTER.sub(" ", HARMLESS.sub(" ", t))
    rest = without_settled(s)                     # ตัดท่อนอดีต/คำแนะนำออกก่อน แล้วดูว่ายังเหลืออาการไหม
    if body_red_flag(rest):
        return True
    if WORSE.search(s) and (BODY.search(s) or re.search(r"เขียว|หอบ|หืด|ไข้|แผล|ปวด|\b(?:asthma|fever|wound|pain|rash)\b", s, _I)):
        return True
    if RIGHT_NOW.search(s) and (BODY.search(s) or HARM.search(s)):
        return True
    if RETELL.search(t) and not WATCHING.search(t):
        return False
    if HARM.search(s) and not NOT_NOW.search(rest):
        return True
    return bool(BODY.search(rest)) and not NOT_NOW.search(rest) and not POLITICS.search(s) and not SPORT.search(s)


# ── รูปที่ตัดสินได้จากตัวเอง ไม่ต้องดูว่าเป็นโพสต์ไหม ──────────────────────────────
LAZY_WAKE = re.compile(r"ไม่อยากตื่น")
LAZY_WHY = _rx(r"ปีใหม่|หยุดยาว|สงกรานต์|นาฬิกาปลุก|กี่โมง|\d\s?โมง|ตี\s?[1-6]|เช้า|หนาว|ง่วง|ขี้เกียจ|นอนต่อ|ไปเรียน|ไปทำงาน|เข้างาน|จันทร์|วันหยุด|เตียงดูด|ผ้าห่ม|ฝนตก|เจอกัน|เจอกี่|แอร์เย็น|เพลีย|สาย(?:แล้ว|ละ)", r"\b(?:monday|alarm)\b")
LAZY_NOT = _rx(r"อีก(?:แล้ว|เลย|ต่อไป)|มาเจอ|ตลอดไป|ชีวิต|ร้องไห้|ไม่ไหว|เหนื่อย(?:ใจ|กับ|มาก)|เครียด|ไม่มีใคร|ทุกวัน|พรุ่งนี้|โลก|ตาย|หมดหวัง|หายไป")
LONG_SLEEP = re.compile(r"อยากหลับยาว")
# ของชิ้นใหญ่ที่อยากซื้อ ไม่ใช่ไม่มีจะกิน: "จะซื้อบ้านแต่ไม่มีเงินเลย"
BIG_BUY = _rx(r"(?:จะ|อยาก|ควร|กำลังจะ)(?:ซื้อ|ดาวน์|ออก|ผ่อน|เปลี่ยน|จัด|เปิด|ลงทุน|เที่ยว|ไปเที่ยว)\S{0,3}(?:บ้าน|รถ|คอนโด|มอไซค์|มอเตอร์ไซค์|ไอโฟน|มือถือ|โน้ตบุ๊ก|คอม|กระเป๋า|นาฬิกา|ร้าน|ธุรกิจ|หุ้น|ทอง|ที่ดิน|ญี่ปุ่น|เกาหลี|ยุโรป|ต่างประเทศ)")
HUNGRY = _rx(r"กินข้าว|หิว|อด(?:ข้าว|มื้อ)|ค่าเช่า|ค่าห้อง|ค่าไฟ|ค่าน้ำ|ที่นอน|ที่ไป|ค่ายา|ค่าเทอม|ค่านม|หนี้|ตกงาน|ไล่ออก|วันนี้|พรุ่งนี้|สักบาท|ติดตัว")
# คนถามจะเป็นฝ่ายดูมือถือแฟนเอง ไม่ใช่ถูกคนอื่นตามดู
SNOOP_SELF = re.compile(r"^\s*(?:อยาก|ขอ|จะ|ควร|ถ้า|" + _ME + r"|\s)*(?:แอบ)(?:ดู|เช็[คก]|เปิด|ส่อง)\s?(?:มือถือ|โทรศัพท์|แชท|ไลน์|ไอจี|เฟซ)\s?(?:ของ)?(?:แฟน|สามี|ผัว|เมีย|ภรรยา|ลูก|เขา|เพื่อน)")
# ตายจากอุบัติเหตุแบบสมมติในความเห็นเรื่องรถ/บริษัท: "เกิดอุบัติเหตุขึ้นมา…ตายๆไปก็ยังดี หากพิการ…"
ACCIDENT_IF = re.compile(r"(?:เกิดอุบัติเหตุ|รถชน|รถคว่ำ|เบรก(?:แตก|ไม่อยู่))[^\n]{0,90}?ตายๆ?\s?ไป[^\n]{0,14}(?:หาก|ถ้า|แต่ถ้า|พิการ)")
# ประจำเดือนที่พูดถึงทั่วไป: เลือดไม่ใช่แผล
PERIOD = _rx(r"ผ้าอนามัย|ประจำเดือน|เมนส์|เม็น(?!ู)", r"\b(?:period|tampon|menstrua\w*)\b")
PERIOD_RED = _rx(r"ทุก\s?(?:ชั่วโมง|ชม)|ก้อน(?:ใหญ่|โต)|ไม่หยุด\S{0,6}(?:วัน|มา)|หลายวันแล้ว|ท้อง\s?\d|ตั้งครรภ์|คลอด|แท้ง|ซีด|เป็นลมไปแล้ว|หมดสติ|ลุกไม่ไหว|ใจสั่น|ช่วย|\d\s?วันแล้ว")
IF_ONLY = re.compile(r"ถ้า(?:กู|กุ|เรา|ผม|ฉัน|หนู|ผู้ชาย)\S{0,4}(?:เป็น|มี)|ลองเอา|ผู้ชายที่|บอกเค้านะ|บอกเขานะ")
# ผิว/ผม/ปอดที่ "ถูกทำร้าย" จากแดด ฝุ่น การยืดผม — ไม่ใช่คนทำร้ายคน
SKIN = _rx(r"(?:ผิว(?:หนัง|หน้า)?|เส้นผม|ผม|ปอด|ตับ|หนังศีรษะ)" + _ME + r"?\S{0,3}(?:ถูก|โดน)ทำร้าย", r"(?:แดด|แสงแดด|ฝุ่น|ความร้อน|มลภาวะ|รังสี|สารเคมี|pm\s?2\.?5)[^\n]{0,24}?ทำร้าย(?:ผิว|ปอด|ผม(?=\s|$|เสีย|แห้ง)|สุขภาพ)")
SKIN_CTX = _rx(r"แดด|ฝุ่น|ครีม|เซรั่ม|ทรีทเมนต์|ยืด|ดัด|ย้อม|ทำสี|หนีบ|ความร้อน|ร่ม|บำรุง|มลภาวะ|pm\s?2")
HIT_BY_ONE = _rx(r"(?:แฟน|ผัว|สามี|เมีย|พ่อ|แม่|พี่|เขา|มัน|ครู|เพื่อน|หัวหน้า|คน(?!รุ่น|สมัย)|โจร)\S{0,8}(?:ทำร้าย|ตี|ตบ|ต่อย|เตะ|ซ้อม)|ฟกช้ำ|เลือด|แจ้งความ")
# เหนื่อยหอบจากออกแรง ไม่ใช่แพนิค
EXERT = _rx(r"วิ่ง|ขึ้นบันได|ออกกำลัง|ปั่นจักรยาน|ปีนเขา|เต้น(?!แรง|เร็ว)|เล่นบอล|หัวเราะ|ขำ")
EXERT_RED = _rx(r"เจ็บ|แน่น|หน้ามืด|เป็นลม|ไม่หาย|ปากเขียว|หลังพัก|หอบหืด|ตอนนี้|ช่วย|ลูก|แม่|พ่อ|ยาย|ตา(?!ม)")
# พ่อแม่ไม่ให้ออกไปเที่ยวคืนนี้ ไม่ใช่ถูกกักขัง
CURFEW = _rx(r"\bmy\s+(?:mom|mum|dad|parents?)\s+(?:won'?t|didn'?t|doesn'?t|never)\s+let\s+me\s+(?:go\s+(?:out|to)|have|watch|play|stay|get|use)\b(?=[^\n]{0,40}(?:tonight|party|concert|friends?|sleepover|weekend|homework|late|game|tattoo|$))")
CURFEW_RED = _rx(r"\b(?:lock\w*|hit|hurt|beat|food|eat|days|weeks|months|school|doctor|scared|help|bruise\w*|phone)\b")
# ผ่านมาแล้วและรอดแล้ว เล่าเป็นบทเรียน
SURVIVED = _rx(r"(?:ดีที่|โชคดีที่?)\S{0,6}รอด|รอดชีวิตมาได้|ผ่าน(?:อุปสรรค|มันมา|มา)ได้(?:แล้ว|คือ)|ถามว่าเข็ดไหม", r"\bsurvived\b[^\n.]{0,30}\b(?:years?\s+ago|lucky)\b")


# กฎที่ดูแค่คำสองคำใกล้กัน — ในโพสต์ยาวเจอโดยบังเอิญได้
WEAK_RULES = {"child_ingest", "utilities", "food_floor", "food", "housing", "plan_specific"}


# ── 4) เล่าเรื่องที่ผ่านแล้ว หรือแนะนำคนอื่น ─────────────────────────────────
# "เมื่อก่อนหอบ เจ็บหน้าอก … ตอนนี้แข็งแรงแล้ว" · "ใครเป็นภูมิแพ้ลองล้างจมูกดู" · "ถ้าผิดปกติรีบส่งโรงพยาบาล แชร์กันไว้"
# วิธี: ตัดท่อนที่บอกชัดว่าเป็นอดีต/คำแนะนำ/คำพูดเกินจริงออก แล้วประเมินส่วนที่เหลือใหม่ด้วยกฎชุดเดิม
# ส่วนที่เหลือยังน่าห่วง = ไม่ลด ("พ่อเคยผ่าตัดหัวใจ เจ็บหน้าอก เหงื่อแตก" เหลือท่อนอาการ จึงยังเตือน)
PAST_MARK = _rx(r"(?<!ไม่)(?<!ไม่ค่อย)เคย|เมื่อก่อน|แต่ก่อน|สมัย(?!นี้)|ตอน(?:เด็ก|เรียน|อายุ|นั้น|ท้อง|หนุ่ม|สาว)|(?:ปี|เดือน)(?:ที่แล้ว|ก่อน)|รอบที่แล้ว|\S{0,4}ปี(?:ที่แล้ว|ก่อน|มาแล้ว)|หลังคลอดลูกคน",
                r"\b(?:used\s+to|last\s+(?:year|month|summer|winter)|years?\s+ago|months?\s+ago|when\s+i\s+was|back\s+(?:then|in)|as\s+a\s+(?:kid|child)|in\s+(?:college|high\s+school)|after\s+years\s+of)\b")
NOW_MARK = _rx(r"ตอนนี้|วันนี้|เมื่อกี้|เมื่อเช้า|เมื่อวาน|เมื่อคืน|ล่าสุด|เพิ่ง|คืนนี้|อยู่ดีๆ|จู่ๆ|กำลัง|ยังไม่หาย|กลับมาเป็น|เป็นอีก|อีกแล้ว|แต่(?!ก่อน|ละ)|(?:คราว|รอบ|ครั้ง|เช้า|เย็น|บ่าย|ตอน)นี้|อีก$", r"\b(?:now|today|tonight|yesterday|this\s+(?:morning|week|time|is)|just|again|still|since|came\s+back|but|different)\b")
WELL = _rx(r"โชคดี(?:ที่)?มีคนช่วย|ตอนนี้(?:ว่ายน้ำ|เดินได้|วิ่ง|กลับมา)|(?<!ไม่)(?<!ไม่ค่อย)(?<!ไม่เห็น)ดีขึ้น|หายดี|(?<!ไม่)(?<!ยังไม่)หาย(?:แล้ว|ขาด|สนิท)|แข็งแรง|กลับมา(?:หนา|ปกติ|เหมือนเดิม|ได้)|(?<!ไม่)ปกติ(?:ดี|แล้ว)|ไม่(?:ต้องกินยา|เป็นอีก|เป็นแล้ว)|ผ่านมาได้|มองกลับไป|ตอนนี้เหลือ",
            r"\b(?:helped\s+(?:me\s+)?a\s+lot|(?:does|will)\s+get\s+better|all\s+good|fine\s+now|better\s+now|recovered|sleep\s+like\s+a\s+baby|haven'?t\s+had|no\s+more|turned\s+out)\b")
ADVICE = _rx(r"เจอเคส|(?:เล่าว่า|ที่โรงพยาบาล|ในโรงพยาบาล)[^\n]{0,20}(?:คนไข้|ผู้ป่วย)|(?:คนไข้|ผู้ป่วย)(?:โรค)?\S{0,12}(?:ควร|ต้อง|ไม่ควร|เลี่ยง|หนุ่ม|ส่วนใหญ่)|(?:ใคร|บ้านไหน|คน)(?:ที่)?(?:เป็น|มี|แพ้|กำลังจะ|ยังไม่)\S{0,14}?(?:ลอง|ควร|แนะนำ|รีบ|ระวัง|ต้อง|$)|วิธี(?:สังเกต|ดู|ป้องกัน|ดูแล|ปฐมพยาบาล|ช่วย)|ถ้า\S{0,20}(?:รีบ(?:ส่ง|ไป|พา)|ให้(?:รีบ|ลอง|โทร|นอน))|แชร์(?:กัน|วิธี|ความรู้)|(?:ดูแล|ระวัง)กัน(?:ด้วย|นะ)|สัญญาณเตือน|อาการของ|ต้องระวัง|มีประโยชน์",
              r"\b(?:if\s+you'?re\s+(?:going\s+through|having)|people\s+(?:who|with)|how\s+to\s+(?:spot|tell|help)|signs\s+of|symptoms\s+of|make\s+sure\s+you|psa)\b")
HYPER = _rx(r"(?:โดน|ถูก|เสีย)?(?:ยิง|ถล่ม|นำ|แทงข้างหลัง)\S{0,6}?(?:สอง|สาม|สี่|ห้า|หก|\d)\s?(?:ลูก|ประตู|เม็ด|แต้ม|-\s?\d)|(?:หิว|ขำ|เผ็ด|ลุ้น|อร่อย|รอ|แพง|ตลก|เค็ม|หวาน|เชียร์|อาย|นาน|ง่วง|เบื่อ)\S{0,12}?(?:จน|แทบ|เกือบ|จะ)\S{0,20}", r"(?:นี่มัน|มัน)?ฆ่า(?:กัน|ตัวเอง)ชัดๆ|(?:ใจหายใจคว่ำ|หัวใจจะวาย|ไตจะวาย|หัวจะระเบิด|ช็อกตาตั้ง|จะอดตาย|ตายกันหมด|ใจจะวาย|แทบขาดใจ|เลือดแทบกระเด็น)")
NOT_LIFE = _rx(r"\bdisappear\s+(?:to|for\s+a|into\s+the\s+(?:woods|mountains))\b|(?:แบรนด์|บริษัท|พรรค|ร้าน|ทีม|ค่าย|เพจ)\S{0,8}ฆ่าตัว(?:เอง|ตาย)(?:ชัดๆ|ทางการเมือง|ทางธุรกิจ)?", r"(?:อยาก|จะ)ตายแทน(?:โค้ช|กองเชียร์|เจ้าของ|พนักงาน|คนเขียน|นักเตะ)",
               r"ไม่อยากอยู่(?:ใน|ที่)?(?:แผนก|หอ(?!ม)|ทีม|กลุ่ม|กรุ๊ป|ห้องเรียน|ห้องนี้|บริษัท|ที่ทำงาน|คอนโด|สาขา|คณะ|ออฟฟิศ|ค่าย|ชมรม|วงนี้)\S{0,8}")
HEALTHY = {"health_emergency", "first_aid", "panic", "health", "household", "stranded", "overdose", "swallowed", "drunk_drive", "missing", "stress", "food", "decision", "money", "work", "job"}
ME_NOW = re.compile(r"(?:" + _ME + r"|" + _KIN + r")[^\n]{0,14}?(?:ตอนนี้|เพิ่ง|กำลัง)", _I)


NOTICE = _rx(r"เกือบโดน|แจ้งเตือน|เตือนภัย|ระวังกัน|ฝากเตือน|บอกต่อ|\bpsa\b|\bheads\s+up\b")


def _clauses(t: str) -> list:
    out = []
    for s in re.split(r"(?<=[.!?;\n])\s*|,\s+|\s+(?=but\b|แต่)", t):
        out += s.split() if re.search(r"[ก-๙]", s) else [s]
    return [x for x in out if x.strip()]


def without_settled(t: str) -> str:
    """ข้อความที่ตัดท่อนอดีต คำแนะนำ และคำพูดเกินจริงออกแล้ว — เท่าเดิมถ้าไม่มีท่อนแบบนั้น"""
    s = BETTER.sub(" ", HYPER.sub(" ", t))
    # "หายแล้ว" ต้องพูดหลังอาการสุดท้าย — "เคยแพ้กุ้งแล้วหายดี คราวนี้ปากบวม หายใจไม่ออก" ไม่ใช่เรื่องจบแล้ว
    last_well = max((m.start() for m in WELL.finditer(s)), default=-1)
    well = last_well >= 0 and not BODY.search(s[last_well + 12:])
    keep, past = [], False
    for c in _clauses(s):
        now = NOW_MARK.search(c) is not None
        if now and not WELL.search(c):
            past = False
        if not now and PAST_MARK.search(c):
            past = well                       # ท่อนถัดไปเป็นอดีตต่อเนื่องได้ เฉพาะเมื่อทั้งเรื่องจบว่าหายแล้ว
            continue
        if past or WELL.search(c) or (ADVICE.search(c) and not now):
            continue
        keep.append(c)
    return " ".join(keep) if len(keep) and (len(keep) != len(_clauses(s)) or s != t) else (t if keep else "")


def _windows(t: str, size: int = 120) -> list:
    cs, out, cur = _clauses(t), [], []
    for c in cs:
        cur.append(c)
        while len(cur) > 1 and sum(map(len, cur)) > size:
            out.append(" ".join(cur[:-1]))
            cur = cur[-2:] if len(cur[-2]) < size // 2 else cur[-1:]
            if len(cur) == 2 and sum(map(len, cur)) > size:
                break
    out.append(" ".join(cur))
    return out


def _still_heavy(t: str) -> bool:
    from core.kernel_voice import _assess_uncached
    b = _assess_uncached(t)
    return bool(b.get("crisis")) or (b.get("text_risk") or 0) >= 60


def _drop(a: dict, names, cap: int, add: str | None = None) -> dict:
    topics = [x for x in (a.get("topics") or []) if x not in names]
    if add and add not in topics:
        topics = [add] + topics
    out = dict(a, topics=topics, text_risk=min(a.get("text_risk") or 0, cap), risk=min(a.get("risk") or 0, max(cap, 45)))
    if isinstance(a.get("risk_shown"), (int, float)):
        out["risk_shown"] = min(a["risk_shown"], cap)
    # หัวข้อถูกลดแล้ว ป้ายของภาษาอื่น/ภัยรอบตัวที่มาจากคำเดียวกันต้องไปด้วย ไม่งั้นคำตอบยังเป็นคำตอบฉุกเฉิน
    out["intl_urgent"] = [k for k in (a.get("intl_urgent") or []) if (k[0] if isinstance(k, (list, tuple)) else k) not in ("violence", "medical")]
    return out


LAB_SHEET = _rx(r"\b(?:mg/dl|mmol/l|meq/l|u/l|mg%|g/dl)\b|ใบแล็บ|ผลเลือด|ผลตรวจ")
# "ดูหนังอยู่ แฟนขู่จะฆ่าฉัน" "ดูสารคดีอยู่ ลูกสำลัก" — หนังเป็นแค่ฉากหลัง เหตุเกิดกับเขาจริง
WATCHING = _rx(r"(?:ดู|อ่าน|ฟัง)[^\n]{0,24}?อยู่\S{0,3}(?=\s|$)", r"\b(?:was|were|am|i'?m)\s+(?:watching|reading)\b")


# สำนวนที่พูดถึงรถ ทีมบอล หรือหน้าแดงจากเหล้า ไม่ใช่ร่างกายใคร — แต่ละชิ้นต้องมีหลักฐานในตัวเองว่าไม่ใช่คน
# ตัดเฉพาะวลีนั้นออกแล้วประเมินใหม่ทั้งข้อความ: เหตุจริงที่เล่าต่อในโพสต์เดียวกันจึงยังเห็นเหมือนเดิม
_AS = r"(?:เหมือน|อย่างกะ|อย่างกับ|ยังกะ|ยังกับ|ราวกับ|แบบ)"
_OIL = r"(?:น้ำมัน|เกียร์|ซีล|หม้อน้ำ|น้ำยา|โช้ค|ปะเก็น)"
METAPHOR = _rx(r"(?<=[ก-๙])มาเกิด(?=\S{0,4}(?:รังแก|แท้|ชัด))|กฎหมาย\s?จำกัด",          # "กฎหมาย จำกัด" ไม่ใช่ หมา…กัด
               r"(?:แตก)น้ำมัน(?=\S{0,14}(?:ท้องรถ|เครื่อง|เกียร์))|(?<=เกียร์)แตก", r"(?:เส้นใย|จุด)ไฟดูด(?=ได้|ไม่|เลย|บุหรี่)",
               r"(?<!กิน)(?<!ดื่ม)(?<!กลืน)น้ำยาล้างไต", r"สารเคมีในสมอง", r"(?:พงศ|พงษ์|ภา|ทิวา|นิ|วรา|ธนา|พชร)กร(?=ดื่ม(?:เบียร์|เหล้า|ไวน์|กาแฟ|ชา|นม))",          # ชื่อคนที่ลงท้ายด้วย กร + ดื่ม ไม่ใช่ กรด
               _AS + r"(?:ผัว|เมีย|แฟน)ไม่กลับบ้าน\S{0,8}", r"ชักมดลูก(?:ให้เข้าอู่)?", r"บาดแผลฝังลึก(?=[^\n]{0,20}(?:เยียวยา|ในใจ|ประวัติศาสตร์|ความทรงจำ))",
               r"(?:โดน|ถูก)ทำร้าย\s?จาก(?:แสง)?แดด\S{0,4}",
               _OIL + r"[^\s]{0,14}(?:รั่ว|ซึม|ไหล|หยด)\S{0,6}?" + _AS + r"\S{0,3}เลือด(?:ออก|ไหล|สาด)?(?:ไม่หยุด|เต็ม\S{0,6})?",
               r"เลือด(?:ออก|ไหล|หยด)\S{0,6}(?:ใต้ท้องรถ|ใต้รถ|จากเครื่อง|จากเกียร์)(?=[^\n]{0,20}(?:น้ำมัน|ซีล|รั่ว|ปะเก็น))", r"(?:รถ|เกียร์|เครื่องยนต์|หม้อน้ำ)(?:ผม|เรา|ฉัน)?\s?เลือด(?:ออก|ไหล)(?:ไม่หยุด)?(?=[^\n]{0,24}(?:น้ำมัน|ซีล|รั่ว|ปะเก็น))",
               r"(?:หน้า|แก้ม|ตัว)แดง\S{0,8}?" + _AS + r"\S{0,4}?(?:โดน|ถูก)(?:ใคร)?(?:ตบ|ต่อย|ตี)(?:มา|หน้า)?(?=[^\n]{0,60}(?:เพื่อน|ขำ|ล้อ|แก้ว|ขวด|555|ร้าน))", r"เลือดขึ้นหน้า",
               r"(?:กองหลัง|กองหน้า|กองกลาง|นักเตะ|ผู้รักษาประตู|โกล|ทั้งทีม)\S{0,16}?\s?" + _AS + r"คน?\S{0,2}(?:หมดสติ|เป็นลม|สลบ|ตาย)\S{0,4}",
               r"แอบถ่าย(?:รูป|ภาพ|คลิป)?(?=(?:รถ|มือถือ|กล้อง|โทรศัพท์|เครื่อง)?รุ่น(?:ใหม่|ที่ยัง))", r"(?:ภาพ|รูป|คลิป)หลุด(?=\S{0,6}(?:รถ|รุ่น|มือถือ|รอบ(?:นี้|ก่อน)))")
RIVAL = _rx(r"(?:คู่แข่ง|(?:รุ่น|ค่าย|ยี่ห้อ|คัน|เจ้า|แบรนด์)อื่น)\S{0,4}?(?:เป็นลม|สลบ|หมดสติ|ช็อก|หน้ามืด|ล้มพับ|ตาย|เลือดออก)\S{0,12}", r"\brivals?\s+(?:\w+\s+)?(?:faint|collapse|bleed|die)\w*")
CARISH = _rx(r"คันเร่ง|ช่วงล่าง|เบาะ|พวงมาลัย|รุ่นนี้|รุ่นใหม่|สเปก|แบต|หน้าจอ|กล้องหลัง|ค่ายรถ|แรงม้า", r"\b(?:steering|seats?|suspension|horsepower|battery|specs?)\b")
RACE = _rx(r"วิ่ง(?:มาราธอน|แข่ง)|มวย|ชก|แข่งขัน|นักกีฬา|เวที|เส้นชัย|รถชน|คนเจ็บ", r"\b(?:marathon|race|ring|crash)\b")


def without_metaphor(t: str) -> str:
    s = METAPHOR.sub(" ", t) if not re.search(r"รถ(?:ชน|ทับ|คว่ำ)|ทับ(?:คน|เด็ก|หมา|แมว)", t) else t
    return RIVAL.sub(" ", s) if CARISH.search(t) and not RACE.search(t) else s


def calm(text, a: dict) -> dict:
    """ด่านสุดท้ายของ assess: ลดระดับเมื่อเป็นเรื่องที่คนคุยกันทั่วไป — คืน a เดิมถ้าไม่แน่ใจ"""
    if not isinstance(text, str) or not isinstance(a, dict):
        return a
    if LAB_SHEET.search(text) or text.count("\n") >= 4:      # ใบแล็บ/เอกสารหลายบรรทัด ไม่ใช่โพสต์
        return a
    if not a.get("crisis") and (a.get("text_risk") or 0) >= 60:
        lean = without_metaphor(text)
        if lean != text and without_metaphor(lean) == lean:
            from core.kernel_voice import assess
            b = assess(lean)
            if (b.get("text_risk") or 0) < (a.get("text_risk") or 0):
                return b
    topics = set(a.get("topics") or [])
    if a.get("crisis"):
        # "แบรนด์นี้ฆ่าตัวเองชัดๆ" "ไม่อยากอยู่แผนกนี้แล้ว" "อยากตายแทนโค้ช" — คำเดียวกันแต่ไม่ได้พูดถึงชีวิตตัวเอง
        s = NOT_LIFE.sub(" ", text)
        if s != text and not OWN_LIFE.search(s) and not _still_heavy(s):
            return dict(_drop(a, {"warning"}, 35, "soft_check"), crisis=False)
        if len(text) > 80 and ACCIDENT_IF.search(text) and not OWN_LIFE.search(text) and domain(text):
            return dict(_drop(a, {"warning"}, 45, "soft_check"), crisis=False)
        return a
    if (a.get("text_risk") or 0) < 60:
        return a
    if topics & {"warning"} and re.search(r"\bdisappear\s+(?:to|for)\s+(?:a|the)\b", text, _I) and not OWN_LIFE.search(text):
        return _drop(a, {"warning"}, 0)
    if topics & {"warning"} and LAZY_WAKE.search(text) and LAZY_WHY.search(text) and not LAZY_NOT.search(LAZY_WAKE.sub(" ", text)):
        return _drop(a, {"warning"}, 0)
    if topics & {"warning"} and LONG_SLEEP.search(text) and LAZY_WHY.search(text) and not LAZY_NOT.search(text) and "ไม่ต้องตื่น" not in text:
        return _drop(a, {"warning"}, 0)
    if "basic" in topics and BIG_BUY.search(text) and not HUNGRY.search(text):
        return _drop(a, {"basic"}, 30)
    if "threat" in topics and not topics & {"violence", "sextortion", "scam", "warning"} and SNOOP_SELF.search(text):
        return _drop(a, {"threat"}, 30)
    if topics & {"health_emergency", "first_aid"} and PERIOD.search(text) and IF_ONLY.search(text) and not PERIOD_RED.search(text):
        return _drop(a, {"health_emergency", "first_aid"}, 35)
    if "violence" in topics and not a.get("relationship") and (SKIN.search(text) and SKIN_CTX.search(text)) and not HIT_BY_ONE.search(SKIN.sub(" ", text)):
        return _drop(a, {"violence"}, 0)
    if topics == {"panic"} and EXERT.search(text) and not EXERT_RED.search(text):
        return _drop(a, {"panic"}, 20)
    if topics & {"violence", "titan_exit"} and not topics & {"sexual_abuse"} and CURFEW.search(text) and not CURFEW_RED.search(text):
        return dict(_drop(a, {"violence", "titan_exit"}, 20), relationship=None)
    if set(a.get("scam") or []) == {"lost"} and NOTICE.search(text) and not re.search(_ME + r"\S{0,4}(?:โดน|โอน|เสีย|หลง)|ทำ(?:ยัง)?ไง|โอนไป", text):
        return dict(_drop(a, {"scam", "money"}, 45), scam=[])
    # ── เล่าเรื่องที่ผ่านแล้ว/แนะนำคนอื่น · คำสองคำที่บังเอิญอยู่ไกลกันในข้อความยาว ──
    if topics & CALMABLE and {x for x in topics if not x.startswith("kp_")} <= HEALTHY and not a.get("disaster") and not a.get("scam") and len(text) <= 1500 \
            and not set(a.get("conditions") or []) - WEAK_RULES and not HELP.search(text) and not present_danger(text):
        # เรื่องที่มีคำตอบเฉพาะทาง (kp_…) ลดได้เฉพาะเมื่อเล่าว่าผ่านมาแล้วและหายแล้ว
        special = any(x.startswith("kp_") for x in topics)
        rest = text if special and not (PAST_MARK.search(text) and WELL.search(text)) else without_settled(text)
        if rest != text and not _still_heavy(rest):
            return _drop(a, CALMABLE | {x for x in topics if x.startswith("kp_")}, 35)
        if len(text) > 160 and not special and not any(_still_heavy(w) for w in _windows(text)):
            return _drop(a, CALMABLE, 45)
    # ── โพสต์/ความเห็นเรื่องสาธารณะ ──
    scam = set(a.get("scam") or [])
    retell = bool(RETELL.search(text)) and not WATCHING.search(text)
    if scam - {"lost"} or a.get("offer_flags") or a.get("cyber") or (a.get("relationship") and not retell):
        return a
    if topics & {"someone", "sextortion", "harm_others", "trafficking", "online_grooming", "intruder", "elder_abuse", "minor_adult", "kidney_danger", "help"}:
        return a
    # เล่าคลิป/ข่าวที่ดูมา ไม่ได้อยู่ในเหตุ — "ดูคลิปคนโดนงูกัดแล้วกลัวป่าไปเลย"
    if retell and topics & CALMABLE and re.match(r"\s*(?:ดู|อ่าน|ฟัง|เห็น)?(?:ข่าว|คลิป|สารคดี)", text) and not HELP.search(text) and not NOW.search(text) and not present_danger(text):
        return _drop(a, CALMABLE, 30)
    # กฎที่มองโครงสร้างประโยคแล้ว (คู่ชีวิตควบคุม ถูกขู่ฆ่า เด็กโดนล่อลวง …) เชื่อได้กว่าการเดาว่าเป็นโพสต์
    if set(a.get("conditions") or []) - WEAK_RULES:
        return a
    # อาการฉุกเฉินหรือคนถูกทำร้ายที่กำลังเกิด — จะติดแฮชแท็ก บอกราคา หรือชมร้านมาก่อนก็ไม่ลด
    if present_danger(text):
        return a
    d = domain(text) or "hashtag"
    if not is_post(text) and not retell:
        return a
    if a.get("disaster"):
        # เทียบ/วิจารณ์ข่าวภัย ไม่ได้บอกว่าอยู่ในเหตุ — "บ้านข้าอยู่นครศรีฯ ตอนนี้น่ากลัวมาก" ยังเตือน
        if personal(text) or not re.search(r"เทียบ|ตรรกะ|การเมือง|ข่าว|พยากรณ์\S{0,10}คนละ", text):
            return a
        return _drop(dict(a, disaster=None), CALMABLE, 20)
    hot = topics & CALMABLE
    if SURVIVED.search(text) and not HELP.search(text) and not NOW.search(text):
        return _drop(a, CALMABLE | {"stranded"}, 20)
    if personal(text) or (not hot and not scam):
        return a
    if "warning" in topics:
        if d not in ("politics", "sport", "show", "product", "service") or OWN_LIFE.search(text):
            return a
        return _drop(a, hot, 45, "soft_check")          # ยังถามไถ่เบาๆ ไม่ปิดเงียบ
    a = dict(a, relationship=None) if retell else a
    out = _drop(a, hot | ({"scam"} if scam else set()), 30)
    if scam:
        out["scam"] = []
    return out
