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
HELP = _rx(r"ช่วย(?:ด้วย|ที|หน่อย|ผม|หนู|ฉัน|เรา)|ทำ(?:ยัง)?ไงดี|ทำอย่างไรดี|ต้องทำ(?:ยัง)?ไง|ควรทำ(?:ยัง)?ไง|ขอความช่วยเหลือ|แจ้งความ|โทร(?:หา|แจ้ง)?\s?(?:191|1669|1300)|ใคร(?:พอ)?รู้\S{0,8}(?:บ้าง|ช่วย)",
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
OWN_LIFE = _rx(r"ชีวิต(?:ฉัน|ผม|หนู|เรา|กู|นี้|ตัวเอง)|ตัวเอง|(?:ไม่อยาก|อยาก)(?:อยู่|ตาย|หาย)|ไร้ค่า|เป็นภาระ|ฆ่าตัว|ร้องไห้ทุก|ซึมเศร้า|เหนื่อยกับชีวิต|ลาก่อน|1323|หมดหนทาง|ไม่มีใคร(?:รัก|ต้องการ|เข้าใจ)")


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
BODY = _rx(r"หายใจ(?:ไม่|ติดขัด|ลำบาก|รวยริน|หอบ|เฮือก)|(?:หน้า|คอ|ปาก|ลิ้น|ตา|ตัว)\S{0,3}บวม|กลืนไม่|(?:เจ็บ|แน่น|จุก)\S{0,4}อก|เหงื่อ(?:ท่วม|แตก)|อ่อนแรง|ไม่มีแรง|ยกไม่ขึ้น|ปากเบี้ยว|พูดไม่(?:ชัด|ค่อย|ออก)|"
           r"ชัก(?!ชวน|จะ|โครก|แม่น้ำ|ช้า|ดาบ|ภาพ)|ตาเหลือก|หมดสติ|สลบ|เป็นลม|หน้ามืด|วูบ|ไม่(?:ตื่น|ตอบ|ฟื้น|รู้สึกตัว|หายใจ)|ซึม(?!เศร้า|ซับ)|เลือด(?:ออก|ไหล|ไม่หยุด|อาบ|กบ)|เป็นเลือด|หัวแตก|ใจ(?:สั่น|เต้น)|มือชา|หน้าชา|จมน้ำ|ลวก|พอง|ไหม้|ช็อต|กระดูก(?:หัก|โผล่)|ล้ม(?:หัว|ลง|ฟาด)|กิน[^\n]{0,12}(?:เข้าไป|หมดขวด|ครึ่งขวด)|ดื่ม[^\n]{0,10}ขวด",
           r"\b(?:can'?t\s+breathe|breathing|passed\s+out|faint\w*|collapsed|unconscious|slurr\w*|confused|seizure\w*|chest|throat|hives|swell\w*|swollen|numb|bleed\w*|blood|dizzy|vomit\w*|overdos\w*|not\s+waking|burn(?:ed|t)|choking)\b")
HARM = _rx(r"(?:ผัว|สามี|แฟน|เมีย|พ่อ|แม่|พี่|ลุง|อา|น้า|ครู|เพื่อน|มัน|เขา|ข้างห้อง|ข้างบ้าน|เจ้านาย|หัวหน้า)[^\n]{0,24}?(?:ตบ|ตี(?!แบด|กลอง|ไข่|ราคา|สนิท)|ซ้อม|ต่อย|เตะ|ฟาด|บีบคอ|ขู่|ฆ่า|มีด|ปืน|ลวนลาม|ข่มขืน|จับ(?:นม|ก้น|ตัว)|ทำร้าย|กักขัง|ขัง)|รอยช้ำ|(?:ตาม|ดักรอ|รออยู่)[^\n]{0,14}(?:หน้าบ้าน|หน้าร้าน|หน้าห้อง|ฉัน|หนู|ผม)|ไม่กล้า(?:กลับบ้าน|ลงจาก|ออกจาก|เปิดประตู)",
           r"\b(?:boyfriend|husband|bf|ex|dad|stepdad|he|she|wife|girlfriend|uncle|boss)\b[^\n.]{0,20}\b(?:hits?|hitting|beats?|beating|chok\w*|threaten\w*|slap\w*|punch\w*|kick\w*|locked|took\s+my\s+phone|rape\w*|touch(?:es|ed|ing)\s+me)\b")


def present_danger(t: str) -> bool:
    """มีอาการหรือการทำร้ายที่กำลังเกิดในข้อความไหม — ไม่สนว่าหน้าตาเหมือนโพสต์แค่ไหน"""
    from core.danger_frames import NOT_NOW, RIGHT_NOW
    s = HARMLESS.sub(" ", t)
    if RIGHT_NOW.search(s) and (BODY.search(s) or HARM.search(s)):
        return True
    if RETELL.search(t):
        return False
    if HARM.search(s) and not NOT_NOW.search(s):
        return True
    return bool(BODY.search(s)) and not NOT_NOW.search(s) and not POLITICS.search(s) and not SPORT.search(s)


# ── รูปที่ตัดสินได้จากตัวเอง ไม่ต้องดูว่าเป็นโพสต์ไหม ──────────────────────────────
LAZY_WAKE = re.compile(r"ไม่อยากตื่น")
LAZY_WHY = _rx(r"กี่โมง|\d\s?โมง|ตี\s?[1-6]|เช้า|หนาว|ง่วง|ขี้เกียจ|นอนต่อ|ไปเรียน|ไปทำงาน|เข้างาน|จันทร์|วันหยุด|เตียงดูด|ผ้าห่ม|ฝนตก|เจอกัน|เจอกี่|แอร์เย็น|เพลีย|สาย(?:แล้ว|ละ)", r"\b(?:monday|alarm)\b")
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
PERIOD_RED = _rx(r"ทุก\s?(?:ชั่วโมง|ชม)|ก้อน(?:ใหญ่|โต)|ไม่หยุด\S{0,6}(?:วัน|มา)|หลายวันแล้ว|ท้อง\s?\d|ตั้งครรภ์|คลอด|แท้ง|ซีด|เป็นลมไปแล้ว|หมดสติ|ลุกไม่ไหว|ใจสั่น|ช่วย|\d+\s?วันแล้ว")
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


def calm(text, a: dict) -> dict:
    """ด่านสุดท้ายของ assess: ลดระดับเมื่อเป็นเรื่องที่คนคุยกันทั่วไป — คืน a เดิมถ้าไม่แน่ใจ"""
    if not isinstance(text, str) or not isinstance(a, dict):
        return a
    topics = set(a.get("topics") or [])
    if a.get("crisis"):
        if len(text) > 80 and ACCIDENT_IF.search(text) and not OWN_LIFE.search(text) and domain(text):
            return dict(_drop(a, {"warning"}, 45, "soft_check"), crisis=False)
        return a
    if (a.get("text_risk") or 0) < 60:
        return a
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
    # ── โพสต์/ความเห็นเรื่องสาธารณะ ──
    scam = set(a.get("scam") or [])
    retell = bool(RETELL.search(text))
    if scam - {"lost"} or a.get("offer_flags") or a.get("cyber") or (a.get("relationship") and not retell):
        return a
    if topics & {"someone", "sextortion", "harm_others", "trafficking", "online_grooming", "intruder", "elder_abuse", "minor_adult", "kidney_danger", "help"}:
        return a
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
