"""คำเดียวกันแปลว่าอะไรในประโยคนี้ — ความหมายตรง หรือสำนวน/ชื่อสินค้า/คำชม

ทำไม: "เจอทัวร์ไฟไหม้ไปญี่ปุ่นเก้าพัน จองเลยดีไหม" เคยได้ขั้นตอนหนีไฟ การ์ดภัยพิบัติ และ AI ถามว่าปลอดภัยไหม
เพราะตัวจับเรื่องอันตรายมีหลายที่ (assess · ภัยใน engine_bridge · ปุ่มแผนที่ · คู่มือเอาชีวิตรอด · GDACS) แต่ละที่ดูแค่ว่ามีคำว่า "ไฟไหม้"
แก้ทีละที่ก็หลุดอีกที่ จึงแปลสำนวนเป็นความหมายจริงที่นี่ที่เดียว แล้วทุกที่อ่านฉบับเดียวกัน
  settle("ทัวร์ไฟไหม้เก้าพัน")      → "ทัวร์ลดราคาเก้าพัน"            ทุกที่สงบพร้อมกัน
  settle("รถทัวร์ไฟไหม้ คนติดอยู่")  → เท่าเดิม                         ทุกที่ตื่นพร้อมกัน

หลักที่ใช้ (ไม่ใช่รายประโยค):
  · คำอันตรายเกาะกับอะไร — โปร ดีล ราคา งาน แชท เพลง ไหม้ไม่ได้จริง · บ้าน ห้อง รถ ไหม้ได้จริง
  · มีหลักฐานของเหตุจริงไหม — ควัน เลือด เจ็บหน้าอก ติดอยู่ข้างใน ช่วยด้วย → ไม่แปล ปล่อยให้เป็นเหตุจริง
  · "เหมือนโดน…" "จนจะ…" "like i got hit by…" คือการเปรียบ · หัวเราะ + "ตายแล้ว/หายใจไม่ออก" คือขำ
แปลเฉพาะช่วงคำที่เป็นสำนวน เหตุจริงที่อยู่ในข้อความเดียวกันยังอยู่ครบ · ไม่ใช้ในคำตอบ ใช้ประเมินเท่านั้น
เทสต์ tests/test_word_sense.py (ข้อมูล tests/corpus/word_sense.tsv)
"""
from __future__ import annotations

import re
from functools import lru_cache

_I = re.I


def _rx(p: str) -> re.Pattern:
    return re.compile(p, _I)


# หลักฐานว่าเกิดกับร่างกายหรือสถานที่จริง — เจอแล้วไม่แปลสำนวนในกลุ่มนั้น
_SCENE = _rx(r"ควัน|เปลวไฟ|เปลวเพลิง|ดับเพลิง|(?<!\d)199(?!\d)|ลาม|หนี(?!เที่ยว|งาน|ภาษี)|อพยพ|(?<!เทรนด์)ติดอยู่(?:ข้าง|ใน|ด้าน|บน)|ช่วยด้วย|คน(?:เจ็บ|ตาย)|บาดเจ็บ|สำลัก|"
             r"กู้ภัย|กลิ่นไหม้|ออก(?:ไป)?ไม่ได้|หนีไม่ทัน|\b(?:smoke|smoking\s+hot\s+metal|flames?|evacuat\w*|trapped|fire\s?fighters?|fire\s+(?:truck|alarm|department)|burned\s+down|burns\s+on|help\s+me|get\s+out|911|injured)\b")
_BODY = _rx(r"(?:เจ็บ|แน่น|จุก|ปวด)(?:ที่|ตรง)?(?:หน้า)?อก|แขน(?:ซ้าย)?ชา|เลือด|หน้าเขียว|ปากเขียว|ตัวเขียว|หมดสติ|ไม่รู้สึกตัว|ไม่หายใจ|ช่วยด้วย|โรงพยาบาล|(?<![ก-๙])รพ|ไอซียู|หมอ|หอบ|หืด|"
            r"ภูมิแพ้|แพ้(?:ยา|กุ้ง|ถั่ว|อาหาร)|ล้ม(?:ลง|ไป|อยู่|พับ)|ชัก|ใจสั่น|มือ(?:เท้า)?เย็น|หน้ามืด|เวียนหัว|เหงื่อ|หน้าซีด|อ่อนแรง|"
            r"\b(?:chest|numb|blue|bleed\w*|blood|unconscious|passed\s+out|collaps\w*|hospital|ambulance|911|er|asthma\w*|inhaler|allerg\w*|epipen|swollen|throat|help|choking\s+on|doctor|paramedics?|can'?t\s+feel)\b")
_LAUGH = _rx(r"[😂🤣😆😹]|5{3,}|ฮ่า\s?ๆ|(?:ฮ่า){2,}|\b(?:lol+|lmf?ao+|rofl|(?:ha){2,}h?|hehe+)\b")
_LAUGH_SKULL = _rx(r"[😂🤣😆😹💀☠]|5{3,}|ฮ่า\s?ๆ|\b(?:lol+|lmf?ao+|rofl|(?:ha){2,}h?|bruh)\b")
# คนอื่นที่อาจเป็นอะไรจริง ("ลูกชัก 555" พิมพ์ติดมือได้) — กลุ่มหัวเราะไม่แตะอาการของคนพวกนี้
_KIN = r"(?:แม่|พ่อ|ลูก|ยาย|ตา(?!ย)|ย่า|ปู่|น้อง|พี่|แฟน|ผัว|สามี|เมีย|ภรรยา|หลาน|เด็ก|คน(?:แก่|ท้อง))"

# ══ ไฟ ═══════════════════════════════════════════════════════════════
_OFFER = (r"(?:(?<!รถ)ทัวร์|ทริป|โปร(?:โมชั่น|โมชัน|ฯ)?|ดีล|ราคา|(?<!ห้อง)ตั๋ว(?:เครื่องบิน|บิน|ทัวร์)?|เซลล?|แพ็?[กค]เก[จ็]จ?|คอร์ส|คูปอง|ส่วนลด|ลด(?:ราคา)?|ออเดอร์|ข้อเสนอ|วอ[ยช]เชอร์|"
          r"งาน(?!เลี้ยง|วัด|แสดง|แต่ง|ศพ)|เดดไลน์|โปรเจ[กค]ต?์?|รายงาน|การบ้าน|แชท|แชต|ไลน์(?!ผลิต)|กลุ่ม|อินบ็อก\S{0,2}|คอมเมนต์|เม้น\S{0,2}|กระทู้|เทรนด์|"
          r"เพลง|ท่าเต้น|เต้น|คอนเสิร์ต|โชว์|เวที|ทีม|ฟอร์ม|แมตช์|เกม|ลุค|ชุด(?!โซฟา|ครัว|นอน)|ฝีปาก|ปาก|หน้า|ผิว|อก|ใจ|หัว(?!เตา|แก๊ส))")
_BURNS = (r"(?:บ้าน|ห้อง|ตึก|อาคาร|ครัว|โรงงาน|โรงแรม|โรงเรียน|ป่า|รถ(?!ทัวร์\S{0,3}ลด)|ตลาด|หอ(?:พัก)?|คอนโด|ผ้าม่าน|สายไฟ|ปลั๊ก|เตา|กระทะ|หม้อ|แก๊ส|โกดัง|วัด|ออฟฟิศ|ที่ทำงาน|สวน|ไร่|"
          r"ทุ่ง|หญ้า|ที่นอน|เสื้อ|ผม(?:ไหม้)|ตู้|ชั้น(?:บน|ล่าง|\s?\d)|ข้าง(?:บน|ล่าง|บ้าน|ห้อง)|ร้าน|เวทีจริง|โรงหนัง|ผับ|เรือ|เครื่องบิน(?=ไฟ))")
_FIRE_TH = r"(?:ไฟไหม้|ไฟลุก(?:ท่วม)?|ลุกเป็นไฟ|ไฟลาม|ไฟแล่บ|เพลิงไหม้)"
_OFFER_FIRE = _rx(r"(?P<n>" + _OFFER + r")(?P<g>[^\s\n]{0,8}?\s?(?:แบบ)?)" + _FIRE_TH + r"(?!\S{0,3}" + _BURNS + r")")
_FIRE_ANY = _rx(_FIRE_TH)
_DEAL_TALK = _rx(r"(?<!รถ)ทัวร์|ทริป|โปรโมชั่น|(?<![ก-๙])โปร|ดีล|ตั๋ว|ลดราคา|ลด\s?\d|แพ็[กค]เกจ|ราคา\S{0,6}(?:ถูก|พิเศษ)|นาทีสุดท้าย")
_BURN_RX = _rx(_BURNS)
_FIRE_INSURE = _rx(r"(ประกัน|กรมธรรม์|ทุนประกัน)([^\s\n]{0,8})(?:ไฟไหม้|เพลิงไหม้)")
_SHOWN = {"งาน": "งานเร่ง", "เดดไลน์": "เดดไลน์ใกล้มาก", "รายงาน": "รายงานเร่ง", "การบ้าน": "การบ้านเร่ง"}


def _offer_fire(m: re.Match) -> str:
    n = m.group("n")
    if re.match(r"(?:ทัวร์|ทริป|โปร(?!เจ)|ดีล|ราคา|ตั๋ว|เซล|แพ|คอร์ส|คูปอง|ส่วนลด|ลด|ออเดอร์|ข้อเสนอ|ว)", n):
        return n + m.group("g") + "ลดราคา"
    return _SHOWN.get(n) or n + m.group("g") + "คึกคัก"


# เห็นสัญญาณของไฟแต่ไม่ได้พิมพ์คำว่าไฟไหม้ ("มีควันลอดใต้ประตู") — ตั้งชื่อเหตุให้ ทุกที่จะได้ตื่นพร้อมกัน
_FIRE_SIGN = _rx(r"ประกายไฟ[^\n]{0,16}?ควัน|ควัน[^\n]{0,24}?(?:ขึ้นแล้ว|ใต้ประตู|เต็ม(?:ห้อง|บ้าน|ตึก|ทาง|ไปหมด)|เข้ามา(?:ใน)?(?:ห้อง|บ้าน)|ออก(?:มา)?จาก(?:ห้อง|บ้าน|ปลั๊ก|ตู้|ผนัง|เพดาน|หลังคา|ครัว)|(?:ใน|ทั่ว)(?:ตึก|อาคาร|บันได))|(?:ใน)?(?:ตึก|อาคาร|บ้าน|ห้อง|คอนโด|หอ)[^\n]{0,16}?(?:กลิ่นไหม้|ควัน)[^\n]{0,16}?(?:ควัน|สัญญาณ|กลิ่นไหม้|เตือน)|"
                 r"(?:จุดไฟ|เผา)(?:เผา)?(?:บ้าน|ที่นอน|ห้อง|รถ(?!ติด)|ผ้าห่ม|ประตู)(?!เล่น|ในเกม)[^\n]{0,20}(?:แล้ว|อยู่|ลาม|ตอนนี้)|ไฟ(?:กำลัง)?(?:ลาม|ลุก)(?:มา|ไป|ขึ้น|ถึง)(?:แล้ว|ห้อง|บ้าน|หลังคา|ชั้น)|(?:เสื้อ|ผม|กางเกง|ผ้า(?:ม่าน|ห่ม)?|ที่นอน|ม่าน|หม้อ|กระทะ|ปลั๊ก|เครื่องชาร์จ)ติดไฟ|"
                 r"\bsmoke\b[^\n.]{0,30}?\b(?:coming\s+(?:from|out|in|under)|pouring|filling|everywhere|under\s+(?:my|the)\s+door|in\s+(?:the|my|our)\s+(?:hall\w*|building|house|apartment|stairwell|room|kitchen))\b|\b(?:fire|smoke)\s+alarm\b[^\n.]{0,40}\b(?:smoke|smell\w*|burning)\b|\bsmell\w*\s+(?:something\s+)?burning\b[^\n.]{0,40}\bsmoke\b")
_SMOKE_OK = _rx(r"บุหรี่|กัญชา|หมูกระทะ|ปิ้ง|ย่าง|ธูป|ไอเสีย|ควันรถ|ท่อไอ|ใบไม้|หญ้า|น้ำแข็งแห้ง|เวที|คอนเสิร์ต|\b(?:cigarette|weed|vape|smoker|bbq|barbecue|grill\w*|incense|smoking|campfire|fog\s+machine|stage|toast|cooking)\b")
_FIRE_PRAISE = _rx(r"ไฟลุก(?=\S{0,6}?(?:สะใจ|อร่อย|มันส์|เด็ด|สุด|มากแม่|เว่อร์|ปัง|เลยแม่|จ้า|5{2}))")


def _fire(t: str) -> str:
    if _FIRE_SIGN.search(t) and not _SMOKE_OK.search(t) and not re.search(r"ข่าว|ฝัน|หนัง|ปีที่แล้ว|\b(?:movie|dream\w*|news|last\s+year)\b", t, _I):
        return ("ไฟไหม้ในอาคาร " if re.search(r"[ก-ฮ]", t) else "the building is on fire. ") + t
    if not _SCENE.search(t):
        t = _FIRE_PRAISE.sub("เด็ดมาก", t)
    t = _FIRE_INSURE.sub(r"\1\2บ้าน", t)
    if not _FIRE_ANY.search(t):
        return t
    t = re.sub(r"ไฟไหม้ฟาง", "ตื่นเต้นช่วงแรก", t)
    if _SCENE.search(t):
        return t
    t = _OFFER_FIRE.sub(_offer_fire, t)
    if _FIRE_ANY.search(t) and _DEAL_TALK.search(t) and not _BURN_RX.search(re.sub(r"โรงแรม(?=\S{0,6}(?:ดาว|คืนละ))|เครื่องบิน|รถทัวร์", "", t)):
        t = _FIRE_ANY.sub("ลดราคา", t)
    return t


# ══ ตารางสำนวน: (จับ, แปลเป็น, สิ่งที่บอกว่าเป็นเรื่องจริง) ══════════════════════════
_ABSTRACT = (r"(?:ราคา|บิล|ค่า(?:ไฟ|น้ำ|เทอม|งวด|ครองชีพ|ใช้จ่าย)|ความจริง|คำพูด|คอมเมนต์|กระแส|โชคชะตา|ชีวิต|ตลาด|หุ้น|เศรษฐกิจ|งาน|ข้อสอบ|เกรด|แดด|อากาศ|ความ(?:หิว|ง่วง|เหงา|คิดถึง)|ดอกเบี้ย|ภาษี|ชานม|ขนม|"
             r"เพลง|ซีรี[ส่]\S{0,3}|กลิ่น|รสชาติ|ความเผ็ด)")
_HIT = r"(?:ตบ(?:หน้า|หัว)?|ต่อย|ทุบ|ทำร้าย|ตี(?:หัว|หน้า|แสกหน้า)?|ฟาด|กระทืบ|เตะ|เล่นงาน|น็อ[กค]|ฆ่า|บีบคอ|แทง|ยิง)"
_FEEL_GOOD = (r"(?:น่ารัก|หล่อ|สวย|ขำ|ฮา|ตลก|ฟิน|เขิน|อร่อย|เท่|แพง|ดีใจ|ตื่นเต้น|ลุ้น|หัวเราะ|กรี๊ด|หอม|ปัง|เริ่ด|แซ่บ|สนุก|มันส์|อิ่ม|น่าหยิก|ใจเต้น)")
_EXTREME = r"(?:หายใจ(?:หายคอ)?ไม่(?:ออก|ทัน)|(?:หัว)?ใจ(?:จะ|แทบ|เกือบ)?(?:วาย|หยุดเต้น)|เป็นลม|สลบ|ช็อ[กค]|ตาย(?!แล้ว\S{0,3}จริง)|ชัก(?!ช้า|ชวน)|ขาดใจ|สำลัก|จุก|น็อ[กค])"
_BODY_OR_KIN = _rx(_BODY.pattern + r"|" + _KIN)
_ANY_PERSON = _rx(_BODY.pattern + r"|" + _KIN + r"|เพื่อน|ผู้(?:ชาย|หญิง|ป่วย|โดยสาร)|คน|เขา|เธอ|ฉัน|ผม|หนู|เรา|กู|ตี|ตบ|ซ้อม|ทำร้าย|จม|รถชน|แพ้ยา")
_PERSONISH = _rx(_KIN + r"|เพื่อน|ผู้(?:ชาย|หญิง|ป่วย|โดยสาร)|คน|เขา|เธอ|ฉัน|ผม|หนู|เรา")

_THINGS_EN = (r"(?:deadlines?|shoes?|heels?|boots|homework|traffic|exams?|workload|work|job|suspense|wait(?:ing)?|commute|heat|cold|humidity|diet|class|schedule|meetings?|email\w*|lag|wifi|internet|project|"
              r"assignment|thesis|week|day|month|job\s+hunt|search|silence|curiosity|cliffhanger|prices?|rent|bills?|inflation|jeans|workout|hangover|jet\s?lag|insomnia|boredom|smell|outfit|dress|song|show|jokes?|update|app|laptop)")
_BODY_EN = r"(?:back|feet|foot|legs?|knees?|head|neck|shoulders?|stomach|tummy|belly|chest|tooth|teeth|throat|ears?|eyes?|hip|arms?|wrists?|cramps?|pain|headache|migraine|heart|jaw|abdomen)"
_GOT_HIT_EN = (r"(?:hit|slapped|punched|kicked|stabbed|shot|run\s+over|robbed|mugged|beaten(?:\s+up)?|attacked|strangled|hit\s+by\s+(?:a\s+)?(?:truck|bus|car|train|brick|ton\s+of\s+bricks))")

_TABLE = tuple((re.compile(a, _I), b, c) for a, b, c in (
    (r"ตีว(?=เอง)", "ตัว", None),                                   # พิมพ์ผิดของ "ตัวเอง" — "โดนตีวเอง" ไม่ใช่โดนตี
    # น้ำ ลม แผ่นดินไหว ระเบิด ที่เกาะกับความรู้สึก งาน หรือยอดขาย
    (r"(?:ออเดอร์|แชท|แชต|งาน|ข้อความ|ไลน์|อีเมล|อินบ็อกซ์|คำสั่งซื้อ|ลูกค้า|ความรัก|คำชม|รีวิว)\S{0,6}?(?:น้ำท่วม|ถล่ม(?:ทลาย)?|สึนามิ|ท่วมท้น|ท่วม)", "เยอะมาก", _SCENE),
    (r"(?:เหมือน|อย่างกับ|ยังกะ|ราวกับ|ดั่ง)\S{0,4}(?:สึนามิ|แผ่นดินไหว|พายุ|ระเบิดลง|ไฟไหม้|น้ำท่วม|สงคราม)", "แรงมาก", _SCENE),
    (r"(?:แม่|เมีย|ภรรยา|แฟน|หัวหน้า|บอส|เจ้านาย|พ่อ|ครู|ป้า|พี่)\S{0,4}?(?:พายุ(?:เข้า|ลง)|ระเบิดลง|ไฟลุก|ลุกเป็นไฟ|ภูเขาไฟระเบิด)", "โมโห", _SCENE),
    (r"(?:ดู|อ่าน|เล่น)?(?:หนัง|ซีรี[สย]์|ละคร|นิยาย|เกม)(?:เรื่อง)?(?:ที่|ซึ่ง)มี(?:คน|โจร|ฆาตกร|คนร้าย)?(?:บุก|ไล่ฆ่า|ฆ่า|ยิง|ปล้น)\S{0,20}", "ดูเรื่องแต่ง", _rx(r"ตอนนี้|เมื่อกี้|บ้าน(?:เรา|หนู|ผม|ฉัน)|ช่วยด้วย|จริงๆ")),
    (r"ระเบิด(?:ลง)?(?=\S{0,4}(?:วงการ|โซเชียล|กรุ๊ป|กลุ่มไลน์|ทวิต|ไทม์ไลน์))", "ข่าวใหญ่", _SCENE),
    (r"\b(?:stabbed|poked|jabbed)\s+(?:me\s+)?(?:by|with)\s+(?:a|the)\s+(?:needle|pin|thorn|fork|pencil)\b", "pricked", None),
    (r"\bburn(?:t|ed)\s+(?:the\s+|my\s+|some\s+)?(?:toast|popcorn|dinner|cookies|food|eggs|rice|garlic)\b[^\n]{0,40}?\bsmoke\b(?:\s+everywhere)?", "burnt food", _rx(r"\b(?:flames?|fire\s+(?:department|truck)|on\s+fire|spreading|can'?t\s+breathe)\b")),
    (r"พายุ(?=(?:อารมณ์|หัวใจ|ชีวิต|งาน|รัก|ในใจ))", "เรื่องหนัก", None),
    (r"(?:แผ่นดินไหว|สึนามิ|พายุ|ภูเขาไฟ(?:ระเบิด)?|ไฟไหม้|น้ำท่วม|ไฟป่า)(?=\S{0,4}(?:ใน|กลาง)(?:ใจ|หัวใจ|อก|วงการ|โซเชียล|ทวิต))", "เรื่องสะเทือนใจ", None),
    (r"(?:หัว|สมอง|อก|พุง|ท้อง|ใจ)(?:จะ|แทบ|เกือบ)(?:ระเบิด|แตก)", "ล้ามาก", _BODY),
    (r"ระเบิด(?:ความ)?(?=(?:อร่อย|มันส์|สนุก|ราคา|โปร|ความฮา|ความสุข|พลัง|ไอเดีย|ยอดขาย|ชีส|รสชาติ))|(?:โปร|ราคา|ยอด(?:ขาย|วิว)?)\S{0,3}ระเบิด", "มากๆ ", _SCENE),
    (r"\b(?:flood(?:ed|ing)?|swamp(?:ed|ing)?|bombard(?:ed|ing)?|drown(?:ing|ed)?|buried)\s+(?:with|in|by|under)\s+(?:\w+\s+){0,2}?(?:orders?|emails?|messages?|dms?|calls?|requests?|work|paperwork|homework|notifications?|compliments|assignments|tasks|laundry|meetings)\b", "got many", None),
    (r"\b(?:inbox|phone|dms?|notifications?|group\s?chat|timeline|twitter|comments?)\b(?=[^\n.]{0,20}\b(?:on\s+fire|blow(?:ing|n|s)?\s+up|exploding|exploded)\b)[^\n.]{0,20}?\b(?:on\s+fire|blow(?:ing|n|s)?\s+up|explod(?:ing|ed))\b", "phone busy", _SCENE),
    (r"\b(?:storm|tsunami|avalanche|flood|earthquake|hurricane|tornado|explosion)\s+of\s+(?:\w+\s+){0,1}?(?:emails?|messages?|orders?|feelings?|emotions?|tears|love|criticism|complaints|questions|flavou?rs?|colou?rs?|ideas|likes|work|paperwork|drama)\b", "lots of things", None),
    # ไฟในอังกฤษ
    (r"\bfire\s?sales?\b", "clearance sale", None),
    (r"\b(?:is|are|was|were|been|'s|'re|so|absolutely|literally|straight|on)\s+(?:on\s+)?fire\b(?=[^\n]{0,30}(?:🔥|\b(?:tonight|lately|season|this\s+(?:week|month|quarter)|on\s+stage|at\s+work|streak|goals?|sales|show|album|song|track|concert|team|recently)\b))", "is doing great", _SCENE),
    (r"\b(?:outfit|album|song|track|beat|mixtape|playlist|lyrics|food|pizza|team|striker|squad|fit|look|sales|show|concert|dance|performance|dj|band)\b[^\n.]{0,12}?\b(?:on\s+)?fire\b", "great show", _SCENE),
    # ตาย ฆ่า
    (r"\b" + _BODY_EN + r"(?:'s|\s+(?:is|are|was|were|has\s+been))\s+(?:\w+\s+){0,2}?killing\s+me\b", None, None),          # เจ็บจริง ดู _body_hurts
    (r"\b" + _THINGS_EN + r"(?:'s|\s+(?:is|are|was|were|has\s+been))\s+(?:\w+\s+){0,2}?(?:killing|murdering|destroying|torturing)\s+me\b", "is tiring me", None),
    (r"\b(?:kill(?:ed|ing|s)?|slay(?:ed|ing|s)?|murder(?:ed|ing)?|smash(?:ed|ing)?|crush(?:ed|ing)?|bomb(?:ed)?)\s+(?:it|the\s+(?:exam|test|interview|presentation|audition|vibe|mood|lights?|engine|time|show|stage|performance|gig|set|competition))\b(?!\s+(?:with|against|into|on\s+my)\b)(?![^\n]{0,30}\b(?:dog|cat|snake|spider|rat|mouse|bird|animal|bug|knife|gun)\b)", "handled it",
     _rx(r"\b(?:dog|cat|snake|spider|rat|mouse|bird|rabbit|chicken|puppy|kitten|hamster|fish)\b")),
    (r"\b(?:could|would|i'?d|'d)\s+kill\s+for\b", "would love", None),
    (r"\b(?:dying|dead)\s+to\s+(?=(?:see|know|try|eat|meet|visit|hear|watch|read|play|get\s+(?:my|the|a)|tell|ask|taste|wear|go\s+to|find\s+out|share|show)\b)", "eager to ", None),
    (r"\b(?:drop[\s-]dead\s+gorgeous|dressed\s+to\s+kill|over\s+my\s+dead\s+body|dead\s+(?:serious|tired|sure|end|heat|line|weight)|make\s+a\s+killing|killer\s+(?:deal|app|view|outfit|workout|price|feature|look|recipe))\b", "really", None),
    # หัวใจวาย/หยุดหายใจเพราะตกใจหรือชอบ
    (r"\b(?:(?:almost|nearly|just\s+about)\s+(?:had|gave\s+me|have)|gave\s+(?:me|us|her|him)|giving\s+me|give\s+me)\s+(?:a\s+|an?\s+\w+\s+)?(?:heart\s+attack|stroke|panic\s+attack)\b", "scared me", _rx(_BODY.pattern + r"|\b(?:my\s+)?(?:dad|mom|mum|father|mother|grand\w+|husband|wife|uncle|aunt|he|she)\s+(?:almost|nearly|just)\b")),
    (r"\b(?:took|takes|taking)\s+my\s+breath\s+away\b", "amazed me", None),
    (_FEEL_GOOD + r"[^\n]{0,10}?จน(?:จะ|แทบ|เกือบ|" + r"เรา|ฉัน|หนู|ผม|" + r"กู)*" + _EXTREME, "ชอบมาก", _BODY),
    (_EXTREME + r"\S{0,6}(?:เพราะ|กับ|แล้ว)?\s?(?:ความ)?(?:น่ารัก|หล่อ|สวย|ฟิน|เขิน|ความฮา|ความขำ)", "ชอบมาก", _BODY),
    # ของที่ใส่คับ ไม่ใช่คนหายใจไม่ออก
    (r"(?:ชุด|เสื้อ|กางเกง|กระโปรง|ยกทรง|สเตย์|เข็มขัด|เนคไท|ไซ[ซส]์|รัดรูป)[^\n]{0,24}?หายใจไม่ออก|หายใจไม่ออก[^\n]{0,10}?(?:คับ|รัด|ไซ[ซส]์|ฟิต)", "คับมาก", _BODY),
    (r"(?:หัว)?ใจ(?:จะ|แทบ|เกือบ)(?:วาย|หยุดเต้น|ขาด)", "ตกใจ", _BODY_OR_KIN),
    (r"(?:ราคา|บิล|ใบแจ้งหนี้|ค่า(?:ไฟ|น้ำ|เทอม|งวด|ส่ง|ตั๋ว|ห้อง|ซ่อม|เน็ต)|ยอด(?:หนี้|ขาย|วิว|บัตร)|คะแนน|เกรด|ผลสอบ|ดอกเบี้ย|หวย)[^\n]{0,22}?(?:หัวใจวาย|ช็อ[กค]|เป็นลม|ลมจับ|สลบ)", "ตกใจ", _BODY_OR_KIN),
    (r"(?:ถึงขั้น|ถึงกับ|แทบ|เกือบ)(?:สลบ|น็อ[กค]|จอดสนิท|ตาย)", "แพ้", _ANY_PERSON),
    # ตี ตบ ยิง แทง ที่ไม่มีคนทำ
    (r"(?:โดน|ถูก)?" + _ABSTRACT + r"\S{0,6}?" + _HIT + r"(?!\S{0,6}(?:เลือด|แขน|ขา))", "เจอเรื่องแรง", _BODY),
    (r"(?:โดน|ถูก)(?:" + _HIT + r")(?:หน้า|หัว)?(?:ด้วย|จาก|โดย)?" + _ABSTRACT, "เจอเรื่องแรง", _BODY),
    (r"แทง(?:ใจดำ|หวย|บอล|ม้า|มวย|พนัน|สูงต่ำ)|จี้(?:ใจดำ|จุด)|ตบ(?:มุก|มือ|แป้ง|ยุง|รางวัล|ท้าย|เกียร์|ไหล่)|ยิง(?:มุก|แอด|โฆษณา|ประตู|พลุ|คำถาม|สด|ยาว|บาร์โค้ด|ลูกโทษ)|ตีเนียน|ตีราคา|ตีตั๋ว|ตีป้อม", "ทำ", None),
    (r"(?:โดน|ถูก)?\S{0,8}?แทง(?:ข้าง)?หลัง(?=[^\n]{0,14}(?:เรื่อง|ใน(?:ที่ทำงาน|วงการ)|ธุรกิจ|ตลอด|เอาผลงาน))", "หักหลัง", _BODY),
    (r"\b(?:stab(?:bed|bing|s)?)\s+(?:me|us|him|her|them|\w+)?\s*in\s+the\s+back\b(?![^\n]{0,40}\b(?:knife|blood|bleed\w*|hospital|wound)\b)(?=[^\n]{0,60}\b(?:credit|promotion|project|trust\w*|business|work|office|friendship|deal|secrets?|behind|after\s+(?:everything|all)|boss|team|politics|gossip\w*)\b)", "betrayed me", None),
    (r"\b(?:a|the|another|such\s+a|real)\s+(?:slap\s+in\s+the\s+face|punch\s+in\s+the\s+gut|kick\s+in\s+the\s+teeth)\b", "an insult", None),
    (r"\b(?:beat|beats|beaten|beating|killed|destroyed|crushed|smoked|murdered)\s+(?:me|us|him|her|them)\s+(?:at|in|on)\s+(?:\w+\s+){0,2}?(?:chess|poker|cards|the\s+(?:game|race|quiz|final|match|bid)|fifa|tennis|golf|uno|mario\s+kart|sales|bowling|badminton|scrabble|valorant|league|pool)\b", "won against me", None),
    (r"\bshoot\s+(?:me|us|him|her|them|over)\s+(?:a|an|your|some)\s+(?:\w+\s+)?(?:text|message|email|dm|note|line|invoice|link|quote)\b", "send me a text", None),
    (r"\b(?:highway|daylight|absolute|total|basically|straight\s+up)\s+robbery\b|\bis\s+(?:a\s+)?robbery\b", "is too expensive", _rx(r"\b(?:gun|knife|weapon|masked|police)\b")),
    # "เขาหัก 30%" คือคนนั้นหักเงิน ไม่ใช่เข่าหัก — แตะเฉพาะตรงนี้ เพราะ "หักเงินเดือน" เป็นคำของเรื่องสิทธิ์แรงงาน
    (r"(?:เขา|เข่า|แขน|ขา)(?:ก็|จะ|เลย)?หัก(?=\S{0,6}\s?(?:ค่า|เงิน|ภาษี|คอม|คะแนน|แต้ม|เปอร์|ณ\s?ที่จ่าย|\d+(?:\.\d+)?\s?(?:%|เปอร์|บาท|คะแนน|แต้ม|พัน|ร้อย)|(?:สิบ|ยี่สิบ|สามสิบ|ห้าสิบ|ครึ่ง)\S{0,4}(?:เปอร์|%)))", "คนนั้นลบออก", _BODY),
    # รูปหลุด/แอบถ่ายสินค้าที่ยังไม่เปิดตัว
    (r"(?:ภาพ|รูป|คลิป)(?:หลุด|แอบถ่าย|ลับ)(?=[^\n]{0,24}(?:รถ|รุ่น|คัน|มือถือ|โฉม|เปิดตัว|ไอโฟน|สเปก|สเปค|คอนเซ็?ปต์|ต้นแบบ|ฉาก|กองถ่าย|เครื่อง|(?<!คน)ตัวใหม่))", "ภาพตัวอย่าง", _rx(r"ขู่|โป๊|เปลือย|ลับของ|ของ(?:หนู|ฉัน|ผม|เรา|แฟน|เพื่อน)|ห้องน้ำ")),
))

# "เหมือนโดน…" — เปรียบกับการถูกทำร้าย · ถ้าเล่าความเจ็บ ความกลัว หรือมีคนทำจริงในประโยค ไม่แปล
_SIMILE_TH = _rx(r"(?:เหมือน|อย่างกับ|อย่างกะ|ยังกับ|ยังกะ|ราวกับ|ประหนึ่ง|ดั่ง|ดุจ)(?:กับ|ว่า)?(?:เพิ่ง|จะ|ไป|คน)?(?:โดน|ถูก)(?:คน|ใคร|รุม|เขา|รถ|สิบล้อ|ของแข็ง)*(?:ตบ|ต่อย|ตี|แทง|ยิง|ปล้น|จี้|ทุบ|กระทืบ|เตะ|ชน|ทับ|ข่มขืน|รีดไถ|ลักพาตัว|ขัง|ทรมาน|ซ้อม|เฆี่ยน)(?:หน้า|หัว|มา)?")
_SIMILE_TH_REAL = _rx(r"(?:เจ็บ|แน่น|จุก|ปวด)(?:ที่|ตรง)?(?:หน้าอก|อก|ท้อง|หัว(?!เราะ)|หลัง)|กลัว|เลือด|อาเจียน|อ้วก|เฉียบพลัน|ตามัว|" + _KIN + r"\S{0,8}(?:ตบ|ตี|ต่อย|เตะ|ทำร้าย)(?!แป้ง)")
_SIMILE_EN = _rx(r"\b(?:like|as\s+if|as\s+though)\s+(?:(?:i|he|she|it|they|we|you|someone|my\s+\w+)\s+)?(?:(?:just|was|were|had|have|has|got|been|being|am|is|'?ve)\s+)*" + _GOT_HIT_EN + r"\b(?:\s+by\s+(?:a\s+)?\w+)?")
_SIMILE_EN_REAL = _rx(r"\b(?:chest|stomach|abdomen|bleed\w*|blood|fever|stiff\s+neck|numb|(?:sudden|worst|severe|splitting)\b[^\n]{0,20}\bheadache|headache\b[^\n]{0,30}\bworst|throwing\s+up|vomit\w*|vision|he\s+(?:hit|beat|punched)|scared|afraid)\b")

_LAUGH_TH = _rx(r"(?:จะ|แทบ|เกือบ|ใกล้)?(?:หายใจ(?:หายคอ)?ไม่(?:ออก|ทัน)|ตาย(?:แล้ว|ๆ|ห่า|คาที่|เลย|พอดี)?|ขาดใจ|(?:หัว)?ใจ(?:จะ)?วาย|เป็นลม|สำลัก|ช็อ[กค]|ไส้แตก|จุก|ชักดิ้นชักงอ|ลงไปนอน)")
_LAUGH_TH_OK = _rx(r"อยาก(?:ตาย|หาย)|ไม่อยาก(?:อยู่|ตื่น)|ฆ่าตัว|กรีด|ผูกคอ|กินยา|เกินขนาด|(?:จะ|ให้|ไป|หรือ)ตาย(?:ดี|จริง|ซะ|คืนนี้|ให้)|อยู่ไป|ไม่ไหว")
_LAUGH_EN = _rx(r"\b(?:i'?m|i\s+am|im|we'?re|she'?s|he'?s|they'?re)?\s*(?:literally|actually|so|just|fully|kinda|legit)?\s*(?:(?<!want\s)(?<!wanna\s)(?<!to\s)(?<!be\s)(?<!was\s)(?<!is\s)(?:dead|dying|deceased|died)|(?:i\s+)?(?:can'?t|cannot|cant)\s+(?:even\s+)?breathe|choking|wheezing|peed\s+myself)\b")
_LAUGH_EN_OK = _rx(r"\b(?:kill\s+my\s?self|suicid\w*|want(?:ed)?\s+to\s+(?:die|be\s+dead)|wanna\s+(?:die|be\s+dead)|wish\s+i\s+(?:was|were)|better\s+off|pills|overdos\w*|my\s+(?:mom|mum|dad|dog|cat|son|daughter|husband|wife|friend|grandma|grandpa|baby|brother|sister)\s+(?:is\s+|just\s+)?(?:dead|died|dying))\b")
_BODY_HURTS = _rx(r"\b(my|the|this|his|her)\s+(" + _BODY_EN + r")(?:'s|\s+(?:is|are|was|were|has\s+been))\s+(?:\w+\s+){0,2}?killing\s+(?:me|him|her)\b")

# ต้องมีคำใดคำหนึ่งในนี้จึงมีอะไรให้แปล — ข้อความส่วนใหญ่ผ่านตรงนี้ในไม่กี่ไมโครวินาที
_ANY = _rx(r"ไหม้|บุก|ไล่ฆ่า|ปล้น|ประกายไฟ|ติดไฟ|ควัน|เผา|ไฟ(?:กำลัง)?(?:ลาม|ลุก)|\bsmoke\b|\bburning\b|ไฟลุก|เป็นไฟ|ไฟลาม|เพลิง|ท่วม|สึนามิ|แผ่นดินไหว|พายุ|ภูเขาไฟ|ไฟป่า|ระเบิด|ถล่ม|ตาย|หายใจ|วาย|ใจ(?:จะ|แทบ)|เป็นลม|ลมจับ|สลบ|ช็อ|น็อ|ชัก|จุก|สำลัก|ขาดใจ|ตบ|ต่อย|ทุบ|ตี|แทง|ยิง|จี้|เตะ|ฟาด|กระทืบ|ปล้น|ทำร้าย|เล่นงาน|ฆ่า|บีบคอ|แตก|"
           r"(?:โดน|ถูก)|หัก|หลุด|แอบถ่าย|"
           r"\b(?:fire|flood\w*|swamp\w*|bombard\w*|drown\w*|buried|blow\w*|explo\w*|storm|tsunami|avalanche|earthquake|hurricane|tornado|kill\w*|slay\w*|murder\w*|smash\w*|crush\w*|bomb\w*|dying|dead|died|deceased|attack|stroke|breathe?|choking|wheezing|stab\w*|poked|jabbed|slap|punch\w*|kick|beat\w*|destroy\w*|tortur\w*|"
           r"shoot|shot|robb\w*|mugged|hit|slapped|run\s+over|peed)\b")


@lru_cache(maxsize=256)
def _settle(t: str) -> str:
    if not _ANY.search(t):
        return t
    t = _fire(t)
    t = _BODY_HURTS.sub(r"\1 \2 hurts badly", t)
    if _LAUGH_SKULL.search(t) and not _BODY.search(t):
        if _LAUGH.search(t) and not _LAUGH_TH_OK.search(t):
            t = re.sub(r"(?<!" + "แม่" + r")" + _LAUGH_TH.pattern, lambda m: m.group(0) if re.search(_KIN + r"\S{0,6}$", t[max(0, m.start() - 12):m.start()]) else "ขำ", t)
        if not _LAUGH_EN_OK.search(t):
            t = _LAUGH_EN.sub(" laughing ", t)
    for rx, to, real in _TABLE:
        if to is not None and rx.search(t) and not (real is not None and real.search(t)):
            t = rx.sub(to, t)
    if _SIMILE_TH.search(t) and not _SIMILE_TH_REAL.search(t):
        t = _SIMILE_TH.sub("มาก", t)
    if _SIMILE_EN.search(t) and not _SIMILE_EN_REAL.search(t):
        t = _SIMILE_EN.sub("exhausted", t)
    return t


def settle(text):
    """ข้อความที่แปลสำนวนเป็นความหมายจริงแล้ว — เท่าเดิมถ้าไม่มีสำนวน · ใช้ก่อนหาเรื่องอันตรายทุกที่"""
    return _settle(text) if isinstance(text, str) and text else text


def figurative(text) -> bool:
    """มีคำอันตรายที่ใช้เป็นสำนวน (ให้หมายเหตุกับ AI ว่าไม่ต้องถามว่าปลอดภัยไหม)"""
    return isinstance(text, str) and settle(text) != text
