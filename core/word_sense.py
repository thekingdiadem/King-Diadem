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
          r"(?<!โรง)(?<!ที่ทำ)งาน(?!เลี้ยง|วัด|แสดง|แต่ง|ศพ)|เดดไลน์|โปรเจ[กค]ต?์?|รายงาน|การบ้าน|แชท|แชต|ไลน์(?!ผลิต)|กลุ่ม|อินบ็อก\S{0,2}|คอมเมนต์|เม้น\S{0,2}|กระทู้|เทรนด์|"
          r"เพลง|ท่าเต้น|เต้น|คอนเสิร์ต|โชว์|เวที|ทีม|ฟอร์ม|แมตช์|เกม|ลุค|ชุด(?!โซฟา|ครัว|นอน)|ฝีปาก|ปาก(?!ซอย|ทาง|ตรอก|น้ำ)|หน้า(?!ปากซอย|บ้าน|ห้อง|ตึก|หอ|ร้าน|ตลาด|โรง|เซเว่น|รถ|ต่าง|ซอย)|ผิว|(?<![ก-๙])อก(?![ัาำิีึืุู็่้๊๋์])|ใจ|หัว(?!เตา|แก๊ส))")
_BURNS = (r"(?:บ้าน|ห้อง|ตึก|อาคาร|ครัว|โรงงาน|โรงแรม|โรงเรียน|ป่า|รถ(?!ทัวร์\S{0,3}ลด)|ตลาด|หอ(?:พัก)?|คอนโด|ผ้าม่าน|สายไฟ|ปลั๊ก|เตา|กระทะ|หม้อ|แก๊ส|โกดัง|วัด|ออฟฟิศ|ที่ทำงาน|สวน|ไร่|"
          r"ทุ่ง|หญ้า|ที่นอน|เสื้อ|ผม(?:ไหม้)|ตู้|ชั้น(?:บน|ล่าง|\s?\d)|ข้าง(?:บน|ล่าง|บ้าน|ห้อง)|ร้าน|เวทีจริง|โรงหนัง|ผับ|เรือ|เครื่องบิน(?=ไฟ))")
_FIRE_TH = r"(?:ไฟไหม้|ไฟลุก(?:ท่วม)?|ลุกเป็นไฟ|ไฟลาม|ไฟแล่บ|เพลิงไหม้)"
_OFFER_FIRE = _rx(r"(?P<n>" + _OFFER + r")(?P<g>(?:(?!อยู่|บอก|ว่า|เจอ|เห็น|มา(?!ก))[^\s\n]){0,8}?\s?(?:แบบ)?)(?P<f>" + _FIRE_TH + r")(?!\S{0,3}" + _BURNS + r")")
# ไฟไหม้ร่างกาย เสื้อผ้า หรือสถานที่ = เรื่องจริง ("ชุดน้องไฟไหม้" ไม่ใช่ชุดปัง) · ไฟลุกยังเป็นคำชมได้
_CATCHES = re.compile(r"ชุด|ลุค|หน้า|ผิว|หัว|ปาก|เวที|คอนเสิร์ต|โชว์|เต้น|ท่าเต้น|เกม|แมตช์|ทีม")
_ON_BODY = re.compile(r"\s?(?:เนื้อ)?(?:ตัว(?!ละ|เอง|นี้|ไหน)|แขน|ขา(?!ย|ด|ว)|มือ|ผม|หน้า(?:หนู|ฉัน|ผม|เขา|น้อง|ลูก|แม่))")
_FIRE_ANY = _rx(_FIRE_TH)
_DEAL_TALK = _rx(r"(?<!รถ)ทัวร์|ทริป|โปรโมชั่น|(?<![ก-๙])โปร|ดีล|ตั๋ว|ลดราคา|ลด\s?\d|แพ็[กค]เกจ|ราคา\S{0,6}(?:ถูก|พิเศษ)|นาทีสุดท้าย")
_BURN_RX = _rx(_BURNS)
_FIRE_INSURE = _rx(r"(ประกัน|กรมธรรม์|ทุนประกัน)([^\s\n]{0,8})(?:ไฟไหม้|เพลิงไหม้)")
_SHOWN = {"งาน": "งานเร่ง", "เดดไลน์": "เดดไลน์ใกล้มาก", "รายงาน": "รายงานเร่ง", "การบ้าน": "การบ้านเร่ง"}


def _offer_fire(m: re.Match) -> str:
    n = m.group("n")
    if re.match(r"(?:ทัวร์|ทริป|โปร(?!เจ)|ดีล|ราคา|ตั๋ว|เซล|แพ|คอร์ส|คูปอง|ส่วนลด|ลด|ออเดอร์|ข้อเสนอ|ว)", n):
        return n + m.group("g") + "ลดราคา"
    g, literal = m.group("g"), m.group("f") in ("ไฟไหม้", "เพลิงไหม้", "ไฟลาม")
    if _ON_BODY.match(m.string, m.end()) or (g.strip() and g[-1:].isspace()) or (literal and _CATCHES.match(n)):
        return m.group(0)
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

_SCREEN_TH = r"(?:ช่อง)?(?:คอมเมนต์|คอมเม้น\S?|คอมเม้นท์|เม้น|เพจ|ไทม์ไลน์|ฟีด|อินบ็อก\S?|แชท|แชต|โซเชียล|ทวิต|กลุ่มไลน์|แฮชแท็ก)"
_GAME = r"(?:โล่|ชุบ(?!ตัว|แป้ง|ทอง)|ลงร่ม|แรง[คก]์?(?:ค์|ก์)|ตี้(?!อ)|บอส(?:ตัว|ด่าน|เฟส)|ด่าน(?!ตรวจ|ตำรวจ|ศุล)|สกิล|เลเวล|รีสปอน|แมตช์|เซิร์ฟ(?:เวอร์)?ล่ม|รอบติด|ตาติด|เพื่อนในทีม|ทีมเรา|ฟีดให้|หัวร้อน|เกมนี้|เล่นเกม)"
_GAME_EN = r"\b(?:respawn\w*|squad|lobby|ranked|loot|headshots?|phase\s+\d|boss\s+fight|my\s+team|teammates?|gg|round\s+\d|controller|console|fps|pvp|valorant|fortnite|pubg|minecraft)\b"
_BLOODY = _rx(r"เลือด|ช่วยด้วย|โรงพยาบาล|ตำรวจ|แจ้งความ|หมดสติ|ไม่หายใจ|จริงๆ|ในบ้าน|หน้าบ้าน|ปากซอย|ร้านเกม|ทะเลาะ|\b(?:blood|bleed\w*|hospital|police|911|real\s+(?:gun|life)|my\s+(?:house|street|school)|outside)\b")
_BOUT = r"(?:มวย|ยกที่|ยก\s?\d|กรรมการ|ไฟต์|คู่เอก|สังเวียน|ยูเอฟซี|ufc)"
_BOUT_EN = r"\b(?:round\s+(?:one|two|three|four|five|\d+)|the\s+ref(?:eree)?|ufc|mma|boxing|heavyweight|title\s+fight|main\s+event|championship)\b"
_OWN_PEOPLE = _rx(_KIN + r"|เพื่อน|ฉัน|ผม(?!ว่า|ดู|เชียร์)|หนู|เรา(?!ว่า|ดู|เชียร์)|กู(?!ว่า|ดู)|ไม่ฟื้น|\b(?:my\s+(?!tv|team|favou?rite)\w+|me|i\s+(?:was|got|am)|won'?t\s+wake|outside|bar|street|at\s+home)\b")
_NO_BUG = _rx(r"^(?![^\n]*(?:กิ้งกือ|หนูบ้าน|หนูเข้า|งู|มด|แมลง|จิ้งจก|ตุ๊กแก|แมงมุม|ผึ้ง|ต่อ(?:หัว|รัง)|แตน|ปลวก|นก|หอย|ตะขาบ))|ตัวเอง|(?:เขา|แฟน|ผัว|พ่อ|แม่|ลูก)\S{0,4}(?:ตาย|แล้ว)")
_TASTE = r"(?:ขม(?!ขื่น)|เค็ม|เผ็ด|เปรี้ยว|จืด|ฝาด|ไม่อร่อย|รส(?:ชาติ)?(?:แย่|ห่วย))"
_SICK_AFTER = _rx(_BODY.pattern + r"|สงสัย|กลัว|แอบใส่|วางยา|ง่วง|เวียน|มึน|อาเจียน|ปวดท้อง|ท้องเสีย|แสบ(?:คอ|ท้อง)|หลังกิน|\b(?:dizzy|sick|vomit\w*|drugged|spiked|someone\s+put|stomach|burning)\b")

_WAR_REAL = _rx(_SCENE.pattern + r"|เครื่องบิน|โดรน|ทหาร|ไซเรน|ชายแดน|สู้รบ|ที่หลบภัย|เลือด|ยิงกัน|\b(?:troops?|soldiers?|army|shell(?:s|ing|ed)|rockets?|missiles?|drones?|sirens?|bombs|bombed|gun(?:s|fire|shots?)?|border|refugees?|journalist|deployed|shots?|living\s+in|live\s+in|stuck\s+in|town|city|village|country|region|street|neighbou?rhood|hometown)\b")

_TABLE = tuple((re.compile(a, _I), b, c) for a, b, c in (
    (r"ยิง(?=(?:ซอง|เป้า|ลูกโป่ง|ตุ๊กตา|กระป๋อง|หนังสติ๊ก|ปืนจุก|ปืนอัดลม))", "เล่น", _BLOODY),          # ซุ้มเกมงานวัด
    (r"(?:(?<!โรง)หนัง|ซีรี[สย]์|ละคร)(?=[^\n]{0,24}?(?:เปิดเรื่อง|เรื่องนี้|ตอนจบ|ตอนแรก|พระเอก|นางเอก|ภาคแรก|ภาคสอง))[^\n]{0,24}?ยิงกัน", "หนังบู๊", _rx(r"ตอนนี้|เมื่อกี้|หน้าบ้าน|ข้างนอก|ได้ยินเสียง|เลือด|หมอบ|ช่วยด้วย")),
    (r"ตีว(?=เอง)", "ตัว", None),                                   # พิมพ์ผิดของ "ตัวเอง" — "โดนตีวเอง" ไม่ใช่โดนตี
    # น้ำ ลม แผ่นดินไหว ระเบิด ที่เกาะกับความรู้สึก งาน หรือยอดขาย
    (r"(?:ออเดอร์|แชท|แชต|งาน|ข้อความ|ไลน์|อีเมล|อินบ็อกซ์|คำสั่งซื้อ|ลูกค้า|ความรัก|คำชม|รีวิว)\S{0,6}?(?:น้ำท่วม|ถล่ม(?:ทลาย)?|สึนามิ|ท่วมท้น|ท่วม)", "เยอะมาก", _SCENE),
    # คนในที่ทำงานหรือในบ้าน "ทิ้งระเบิด" = งานด่วนหรือข่าวใหญ่ · ของหรือเรื่องที่ยุ่ง "เป็น war zone" = เละ (เมืองหรือถนนยังเป็นเรื่องจริง)
    (r"(?:ลูกค้า|หัวหน้า|บอส|เจ้านาย|นาย|ครู|อาจารย์|แฟน|เพื่อน|เมีย|ผัว|พี่|น้อง|แม่|พ่อ|ฝ่าย\S{1,8}|ทีม\S{0,8}|เอเจนซี่?|เซลส?)\S{0,6}?(?:ทิ้ง|วาง|ปล่อย|หย่อน|โยน)ระเบิด(?!มือ|เพลิง|ขวด|จริง)", "คนนั้นให้งานด่วนมาก", _WAR_REAL),
    (r"\b(?:client|customer|boss|manager|mom|mum|dad|sister|brother|friend|wife|husband|he|she|they)\s+(?:just\s+|really\s+)?(?:dropp(?:ed|ing)|drops?)\s+(?:a|this|that|the|another|such\s+a)\s+(?:huge\s+|total\s+)?(?:bomb(?:shell)?)\b", "they told us big news", _WAR_REAL),
    (r"\b(?:is|are|was|were|like|into|feels?\s+like|looks?\s+like|looked\s+like|becom\w+|became|it'?s)\s+(?:just\s+|basically\s+|literally\s+|now\s+)?(?:a|an)\s+(?:\w+\s+)?war\s?zone\b", "is a mess", _WAR_REAL),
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
    # ไฟที่ลุกบนหน้าจอ: เกาะกับคอมเมนต์ เพจ แชท ซึ่งไหม้ไม่ได้
    (_FIRE_TH + r"\S{0,3}?(?:ใน|ทั้ง|ที่|หน้า)?(?=" + _SCREEN_TH + r")", "คนเถียงกันใน", None),
    (r"(?:ทัวร์ลง|ดราม่า|โดนแหก|โดนถล่ม)[^\n]{0,24}?" + _FIRE_TH, "คนเถียงกันเยอะ", _SCENE),
    # เกม: ยิง ฆ่า ตาย ของตัวละคร — ต้องมีกลไกของเกมในประโยค ไม่ใช่แค่คำว่าเกม ("โดนยิงเพราะทะเลาะเรื่องเกม" ยังเป็นเรื่องจริง)
    (r"(?:โดน|ถูก)?(?:รุม)?(?:ยิง|ฆ่า|แทง|ฟัน|ระเบิด|สไนป์)(?:หัว|ตาย|ร่วง|ทิ้ง)?(?=[^\n]{0,60}?" + _GAME + r")", "แพ้ในเกม", _BLOODY),
    (_GAME + r"[^\n]{0,40}?(?:โดน|ถูก)?(?:รุม)?(?:ยิง|ฆ่า|แทง|ฟัน|ระเบิด)(?:หัว|ตาย|ร่วง|ทิ้ง)?", "แพ้ในเกม", _BLOODY),
    (r"\b(?:got\s+|was\s+|been\s+)?(?:shot|killed|stabbed|sniped|headshot\w*|blown\s+up)\b(?=[^\n]{0,80}?" + _GAME_EN + r")", "lost in the game", _BLOODY),
    # คู่มวยที่ดูทางจอ: น็อก เลือด เป็นของนักกีฬา มีกรรมการดูแล ไม่ใช่คนใกล้ตัว
    (r"\b(?:knocked\s+(?:out|down)(?:\s+cold)?|out\s+cold|blood\s+everywhere|bleeding)\b(?=[^\n]{0,90}?" + _BOUT_EN + r")", "lost the match", _OWN_PEOPLE),
    (_BOUT_EN + r"[^\n]{0,90}?\b(?:knocked\s+(?:out|down)(?:\s+cold)?|out\s+cold|blood\s+everywhere|bleeding)\b", "the match was lost", _OWN_PEOPLE),
    (r"(?:น็อ[กค]|สลบ|เลือด(?:ท่วม|อาบ|สาด|กระเซ็น)(?:หน้า|จอ)?)(?=[^\n]{0,60}?" + _BOUT + r")|(?<=มวย)[^\n]{0,40}?(?:น็อ[กค]|สลบ)", "แพ้", _OWN_PEOPLE),
    # รสชาติแย่จนเรียกว่ายาพิษ — ถ้าสงสัยจริงหรือมีอาการ ไม่แปล
    (r"(?:ยา)?พิษ(?=[^\n]{0,12}?(?:ชัดๆ|ชัด\s?ๆ|หรือไง|ป่ะเนี่ย|แน่ๆ))(?=[^\n]{0,60}?" + _TASTE + r")|" + _TASTE + r"[^\n]{0,20}?(?:เหมือน|อย่างกับ|นึกว่า)\S{0,4}(?:ยา)?พิษ", "รสแย่", _SICK_AFTER),
    (r"\b(?:coffee|tea|soup|food|sauce|wine|drink|curry|this)\b[^\n.]{0,20}?\b(?:is|tastes?\s+like|literally|basically)\s+(?:pure\s+)?poison\b", "tastes bad", _SICK_AFTER),
    # เรื่องในความฝัน
    (r"\S{0,24}ในฝัน\S{0,24}|\b(?:in\s+(?:my|a|the)\s+dream|i\s+dreamt?(?:ed)?|had\s+a\s+dream)\b[^\n.?!]{0,60}", "เรื่องในฝัน", _rx(r"ตื่น(?:มา|แล้ว)\S{0,8}(?:เจอ|มี|เห็น|จริง)|แผล|บวม|อยากตาย|\b(?:woke\s+up\s+(?:to|and)|for\s+real|actually)\b")),
    # ตามมาส่ง ทางลัดของวิน ดุเล่นเรื่องแอบชิม ไปพักสองสามวัน เผ็ดกี่เม็ด
    (r"(?:ขับ(?:รถ)?|เดิน)?ตาม(?:หลัง)?(?:มา)?ส่ง(?:ถึง|ที่|เรา|หนู|ฉัน|ผม)", "มาส่ง", _rx(r"ไม่รู้จัก|แปลกหน้า|ไม่ได้ขอ|ห้าม|ขู่|แฟนเก่า")),
    (r"(?:พา)?เข้าซอย(?:ลัด)?(?=[^\n]{0,24}(?:ถึง(?!ไหน)\S{0,14}(?:เร็ว|ไว|ก่อน)|ประหยัดเวลา|ไม่ติด))", "ใช้ทางลัด", _rx(r"เปลี่ยว|จอด|ไม่ยอม|กลัว|ลวนลาม|จับ")),
    (r"(?:โดน|ถูก)?" + _KIN + r"?ตี(?:มือ|ก้น)(?:เบาๆ|เพียะ)?(?=[^\n]{0,24}(?:ชิม|แอบกิน|ขโมย(?:กิน|หยิบ|ชิม)|หยิบขนม))", "โดนดุ", _BODY),
    (r"อยาก(?:จะ)?หาย(?:ตัว|หัว)?ไป(?:สัก|ซัก)?\S{0,6}?(?:วัน|อาทิตย์|สัปดาห์)(?=[^\n]{0,50}(?:เที่ยว|โฮมสเตย์|โรงแรม|รีสอร์ต|ทะเล|ภูเขา|แนะนำ|ที่พัก))", "อยากไปพัก", _rx(r"ตาย|ตลอดไป|ไม่กลับ")),
    (r"(?:เผ็ด|พริก)\S{0,6}?(?:\d+|สิบ|ห้า|ยี่สิบ|สาม|เจ็ด|หก|สี่)\s?เม็ด", "เผ็ดมาก", None),
    # ถามเรื่องน้ำท่วมทั่วไปหรือวางแผนระยะยาว ไม่ใช่กำลังโดนน้ำ
    (r"น้ำท่วม(?=(?:ทุกปี|บ่อย|ประจำ|กี่|ครั้งใหญ่ปี))", "พื้นที่เสี่ยงน้ำ", _rx(r"ตอนนี้|กำลัง|เข้าบ้าน|ถึง(?:เอว|เข่า|อก)|ติดอยู่|ออกไม่ได้|ช่วยด้วย|คืนนี้")),
    (r"(?:โทรศัพท์|มือถือ|ไอโฟน|กล้อง|รีโมท|นาฬิกา|หูฟัง|กระเป๋า|แว่น)\S{0,4}?ตกน้ำ", "เครื่องเปียก", None),
    (r"ไม่อยาก(?:จะ)?ฆ่า(?:มัน)?(?=[^\n]{0,20}|$)", "อยากไล่ออกไปเฉยๆ", _NO_BUG),
    (r"\b(?:stroke|heart|cancer|seizure|epilepsy)\s+(?:check[\s-]?ups?|screening|clinic|follow[\s-]?up|rehab)\b", "health check", _rx(r"\b(?:now|again|collapsed|can'?t|worse|slurr\w*|droop\w*)\b")),
    (r"(?:พระรอง|พระเอก|นางเอก|นางรอง|ตัวละคร|ตัวร้าย)[^\n]{0,24}?(?:จดหมายลา|ฆ่าตัวตาย|ตาย|โดนยิง|โดนแทง|ผูกคอ)", "ตัวละครจบบท", _rx(r"เขียน(?!จดหมาย)|แต่ง|นิยาย|อยากตาย|อยาก(?:ทำ|เป็น|ตาม)|เหมือน(?:เรา|ผม|หนู|ฉัน)|เข้าใจเขา")),
    (r"\b(?:play|story|novel|script|screenplay|movie|comic)\s+(?:where|about|in\s+which)\b[^\n]{0,220}", "a made-up story", _rx(r"suicid\w*|\b(?:kill|hurt|harm)s?\s+(?:him|her|them|my)sel\w+\b|\b(?:real\s+life|happened\s+to\s+me|based\s+on\s+(?:me|my)|right\s+now|like\s+me)\b")),
    (r"อยากหลับยาว\s?ๆ(?=[^\n]{0,24}(?:ชั่วโมง|วันหยุด|เสาร์|วันอาทิตย์))", "อยากนอนพัก", _rx(r"ไม่(?:ต้อง|อยาก)?ตื่น|ตลอดไป")),
    (r"\bbanging\s+on\s+(?:our|my|the)\s+door\b(?=[^\n]{0,40}\b(?:trick\s+or\s+treat|halloween|candy|carol\w*)\b)", "visiting", None),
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

# ══ เรื่องที่สร้างขึ้น หรือไม่ได้พูดถึงคน ═══════════════════════════════════════════
# กองถ่าย งานแต่งหน้าเอฟเฟกต์ ข้อสอบประวัติศาสตร์ สัตว์เลี้ยง คำแซว — คำอันตรายเป็นวัตถุดิบของงาน ไม่ใช่เหตุ
# ต้องเห็นว่ากำลัง "สร้าง" หรือ "เรียน" (ดูละครอยู่ไม่นับ เพราะเหตุจริงเกิดหน้าทีวีได้) และไม่มีคนเจ็บจริงในเรื่อง
_MADE = _rx(r"ถ่าย(?:ทำ)?(?:ละคร|หนัง|ซีรี|โฆษณา|เอ็มวี|mv|หนังสั้น)|กองถ่าย|ฉาก(?=\S{0,4}(?:ระเบิด|ยิง|ตบ|บู๊|ไฟไหม้|ต่อสู้|ฆ่า|ตาย|เลือด|จมน้ำ|รถชน|แทง))|เอฟเฟ[กค]|คอสเพลย์|ฮา?ล?โลวีน|แต่งหน้า(?:ผี|ศพ|ซอมบี้)|(?:แผล|เลือด|ศพ)ปลอม|"
            r"\b(?:special\s+effects?|sfx|fx\s+make-?up|(?:film|movie)\s+set|(?:stage|fake)\s+(?:blood|wounds?|corpse)|cosplay|halloween|rehears\w*|(?:shoot|film)ing\s+a\s+(?:film|scene|short|movie|commercial))\b")
_PROP = _rx(r"(?:แสดง|เล่น|รับบท|แต่ง)เป็น(?:ศพ|คนตาย|ซอมบี้|ฆาตกร|คนถูก\S{0,8})|(?:แผล|รอย)?(?:โดน|ถูก)?(?:ระเบิด(?:ลง)?|ยิง|แทง|ฟัน(?!ปลอม)|ฆ่า|ตบ|บีบคอ|ไฟไหม้|ไฟคลอก|รถชน|จมน้ำ)(?:ตาย)?|แผล(?:เหวอะ|สด|เปิด|ฉีก)\S{0,6}|เลือด(?:สาด|ไหล|ออก|ท่วม)?|ศพ|"
            r"\b(?:gun\s?shot|bullet|stab|burn|slit|open)\s+wounds?\b|\b(?:corpse|dead\s+body|blood\w*|explosion|bomb|shot|stabbed|killed)\b")
_NOT_ACTING = _rx(r"ของจริง|พลาด|บาดเจ็บ|เจ็บ|ไม่หายใจ|ไม่ตื่น|ไม่หยุด|หมดสติ|ช่วยด้วย|โรงพยาบาล|เกิดอุบัติเหตุ|ลวก|จริงๆ(?!แล้ว)(?=\s|$)|\b(?:for\s+real|really\s+(?:hurt|bleed\w*|cut)|actually\s+(?:hurt|bleed\w*|cut)|accident\w*|won'?t\s+wake|not\s+breathing|unconscious|hospital|won'?t\s+stop)\b")
_STUDY = _rx(r"ควิซ|สอบ(?:วิชา)?ประวัติ|ประวัติศาสตร์|ในตำนาน|พงศาวดาร|\b(?:quiz|homework|essay|trivia|history\s+(?:class|exam|test)|pharaohs?|ancient|mytholog\w*)\b")
_STUDIED = _rx(r"งู\S{0,4}กัด|ยาพิษ|ถูกวางยา|ปลงพระชนม์|\bsnake\s?-?\s?bit\w*|\bbit(?:e|ten)?\s+by\s+(?:a|an|the)\s+(?:snake|asp|cobra)\b|\bpoison\w*|\bstabbed\b|\bassassinat\w*|\bdie[ds]?\b")
_SOMEONE_HERE = _rx(_KIN + r"|ฉัน|(?<!เส้น)ผม|หนู|เรา|เพื่อน|เมื่อกี้|ตอนนี้|\b(?:my|me|i'?m|i\s+(?:feel|was|am|got|want)|us|just\s+now|right\s+now|wan(?:t\s+to|na)|for\s+real|help|what\s+do\s+i)\b")
# สัตว์เป็นคนทำเท่านั้น: "มัน/ตัวนี้" ต้องติดกับคำว่าฆ่าตัว และชื่อสัตว์ต้องขึ้นต้นคำ — "ฉันกำลังจะฆ่าตัวตาย" มี น-ก ติดกัน เคยถูกอ่านเป็นนกแล้วคะแนนเหลือ 0
_PET_SELF = _rx(r"(?<![ก-๙])((?:เลี้ยง)?(?:ปลา|หมา|แมว|นก|หนูแฮมสเตอร์|แฮมสเตอร์|กระต่าย|กุ้ง|เต่า|แมงป่อง|วาฬ|โลมา|ไก่|สัตว์)(?:(?!เพื่อน|พี่|น้อง|แฟน|พ่อ|แม่|ลูก|เขา|คน|อยาก|ตาย|จะ|หนี้|ฉัน|หนู|เรา|กู)[^\n]){0,60}?(?:มัน|ตัว(?:นี้|นั้น)))ฆ่าตัว(?:เอง|ตาย)(?:ตาย)?|"
                r"(\b(?:fish|betta|whale|dolphin|dog|cat|bird|parrot|hamster|scorpion|lemmings?|octopus)\b(?:(?!\b(?:i|me|he|she|died|dead|who|and)\b)[^\n.]){0,40}?\b)kill(?:s|ing|ed)?\s+(?:itself|themselves)\b")
_TEASED = _rx(r"(?:โดน|ถูก|เพื่อน|แม่ค้า|คนขาย|เขา)\S{0,6}?แซว(?:ว่า)?\s?[\"'“]?[^\s\n]{0,24}?(?:ตาย|ฆ่า)[^\s\n]{0,12}")
_TEASE_HURTS = _rx(r"ร้องไห้|เหนื่อย|ก็(?:อยาก|คิด|ดี)|ทุกวัน|ไม่ไหว|เสียใจ|รังแก|บูลลี่|อยาก(?:หาย|ตาย)(?:จริง|มาก)")
_MUM_STORM = _rx(r"พายุ(?:เข้า|ลง|มา|ใหญ่)?(?:บ้าน)?[^\n]{0,16}?(แม่|พ่อ|เมีย|ภรรยา|แฟน|ผัว|หัวหน้า|บอส|ครู|ย่า|ยาย)\S{0,4}?(?=เห็น|รู้|เจอ(?!น้ำ)|โกรธ|เปิดดู|อ่าน|จับได้)")
_WEATHER = _rx(r"ฝน|ลม(?!หายใจ)|หลังคา|น้ำ|อุตุ|ไฟดับ|ต้นไม้|อพยพ|ปลิว|จังหวัด|โซนร้อน|ดีเปรสชัน")


_LOCKED_OUT = _rx(r"((?:ลืม|ทำ)กุญแจ(?:หาย)?[^\n]{0,40}?)(?:พัง|งัด)ประตู")
_ANYONE = _rx(r"เขา|มัน|มีคน|ผัว|แฟน|โจร|ขโมย|ไฟ|ติดอยู่|เด็ก|ลูก(?!บิด|กุญแจ)")


# พูดตรงๆ ว่าจะฆ่าตัวตายหรือถูกขู่ฆ่า = ไม่แปลเป็นอย่างอื่น ไม่ว่ารอบข้างจะเป็นละคร เกม หรือการบ้าน (ผิดทางเตือนเกินยังแก้ได้ ผิดทางเงียบแก้ไม่ได้)
_PLAIN = _rx(r"ฆ่าตัว(?:เอง)?ตาย|ผูกคอตาย|(?:กรีด|เชือด)(?:ข้อมือ|แขน)|(?:กระ)?โดดตึก|จบชีวิต|ลาตาย|ขู่(?:จะ)?ฆ่า|"
             r"\b(?:kill(?:ing)?\s+my\s?self|end(?:ing)?\s+my\s+(?:own\s+)?life|suicid\w*)\b")


def _pet(t: str) -> str:
    if "ฆ่าตัว" in t or "kill" in t.lower():
        t = _PET_SELF.sub(lambda m: m.group(1) + "ทำตัวเองบาดเจ็บ" if m.group(1) else m.group(2) + "hurting itself", t)
    return t


def _made_up(t: str) -> str:
    if "กุญแจ" in t and not _ANYONE.search(t):              # เข้าบ้านตัวเองไม่ได้ ไม่ใช่มีคนบุก
        t = _LOCKED_OUT.sub(r"\1เปิดประตู", t)
    if _MADE.search(t) and not _NOT_ACTING.search(t):
        t = _PROP.sub("ของประกอบฉาก", t)
    if _STUDY.search(t) and not _SOMEONE_HERE.search(t):
        t = _STUDIED.sub("เรื่องในบทเรียน" if re.search(r"[ก-ฮ]", t) else "story", t)
    t = _farewell(_pet(t))
    if "แซว" in t and not _TEASE_HURTS.search(t):
        t = _TEASED.sub("โดนแซว", t)
    if "พายุ" in t and not _WEATHER.search(t):
        t = _MUM_STORM.sub(r"\1โมโห ", t)
    return t


# ── ข้อความลาที่ทำงานหรือโรงเรียน ──────────────────────────────────────────────
# "ลา" สองแบบต่างกันที่ลาจากอะไร: ต้องบอกเองว่าที่ไหนกำลังจบ (งาน ฝึกงาน เรียน) และไม่มีอะไรชี้ไปที่ตัวเขา ครอบครัว หรือคืนนี้
# "พรุ่งนี้วันสุดท้ายแล้ว อยากเขียนข้อความลาเพื่อน" ไม่บอกว่าวันสุดท้ายของอะไร → ไม่แปล ให้ถามเหมือนเดิม
_BYE_NOTE = _rx(r"(ข้อความ|จดหมาย|โน้ต|การ์ด|อีเมล|เมล|โพสต์|คำ|สเตตัส|แคปชั่น|กลอน)(?:บอกลา|อำลา|ลา(?!ออก|ป่วย|กิจ|พัก|บวช|คลอด|งาน|ตาย|โลก|ก่อน|ย))|\b(?:goodbye|farewell)\s+(note|letter|message|e?-?mail|card|speech|post|text)s?\b")
_BYE_PLACE = _rx(r"(?:วันสุดท้าย|วันท้ายๆ)(?:แล้ว)?\s?(?:ของ)?(?:การ|ที่|ใน)?(?:ไป|มา)?(?:ทำงาน|งาน(?!ศพ)|ออฟฟิศ|บริษัท|แผนก|ฝึกงาน|เรียน|โรงเรียน|มหาลัย|เทอม|ค่าย)|(?:ทำงาน|ฝึกงาน|เรียน|เข้าออฟฟิศ)(?:ที่นี่|ที่บริษัท)?(?:เป็น)?วันสุดท้าย|"
                 r"(?:ฝึกงาน|เรียน|จ้าง|สหกิจ)(?:ใกล้|จะ)?จบ|จบ(?:ฝึกงาน|สหกิจ|การศึกษา|มัธยม|ม\.?\s?\d|ป\.?\s?\d)|(?:หมด|ครบ|สิ้นสุด)สัญญา(?:จ้าง)?|ปัจฉิม|รับปริญญา|เกษียณ|ลาออก|เปลี่ยนงาน|ได้งานใหม่|ที่ทำงานใหม่|ย้าย(?:ไป)?(?:ที่)?(?:ทีม|แผนก|สาขา|งาน|โรงเรียน|บริษัท|ห้องเรียน|ฝ่าย)|"
                 r"\blast\s+(?:day|week|shift)\s+(?:at|of|in|with)\s+(?:my\s+|the\s+|this\s+|our\s+)?(?:\w+\s+)?(?:work|job|office|company|team|school|class|internship|semester|term|camp|department)\b|\b(?:internship|contract|semester|placement)\s+(?:is\s+|just\s+)?(?:ends?|ending|ended|over|finish\w*)\b|\b(?:we|i|i'?m|we'?re)\s+graduat\w+|\bretir(?:e|es|ing|ement)\b|"
                 r"\b(?:new|changing|switching)\s+jobs?\b|\b(?:leaving|resign\w*\s+from)\s+(?:my\s+|the\s+|this\s+|our\s+)?(?:\w+\s+)?(?:job|company|team|office|department|school)\b|\b(?:transferr?(?:ing|ed)|moving|moved)\s+to\s+(?:another|a\s+new|a\s+different)\s+(?:team|branch|office|department|school|company)\b")
_BYE_SELF = _rx(r"(?:แม่|พ่อ)(?!ค้า|บ้าน)|ลูก(?!ค้า|พี่|น้อง|ทีม|มือ|ศิษย์|จ้าง)|ยาย(?!น)|คุณตา|ย่า(?!ง|น)|ปู่|แฟน(?!คลับ)|ผัว|สามี|เมีย|ภรรยา|หลาน|ญาติ|ครอบครัว|คนรัก|คืนนี้|ชีวิต|โลก(?!โซ)|ตลอดไป|ตลอดกาล|ไม่(?:ได้)?อยู่|ไม่มี(?:ฉัน|หนู|ผม|เรา|กู|วัน|ใคร|พรุ่งนี้)|อยู่ต่อ|หายไป|ไม่(?:ไหว|อยาก(?!ให้(?:ดู|มัน|ยาว|เศร้า|ดราม่า|เวอร์|ซึ้ง))|กลับมา|ต้อง(?:ห่วง|รอ|ตาม|เสียใจ|ร้อง)|เหลือ)|ขอโทษ|เสียใจ|ภาระ|เหนื่อย|ท้อ|หมดแรง|หมดไฟ|เบื่อ|เกลียด|ตาย|ศพ|สั่งเสีย|พินัยกรรม|ฝาก|"
                r"(?<!วิท)(?<!พ)(?<!ภรร)ยา(?!ว|ก|ม|ย|นพา|ง)|เชือก|ดาดฟ้า|ไล่ออก|เลิกจ้าง|โดน(?:ปลด|ไล่)|แกล้ง|รังแก|บูลลี่|ไร้ค่า|ปลิดชีพ|ทุกอย่าง|(?:ข้อความ|จดหมาย|โน้ต|โพสต์)(?:อำ|บอก)?ลา[^\n]{0,24}?(?:ไว้|เสร็จ|เรียบร้อย|ครบ)|"
                r"\b(?:famil\w*|mom|mum|dad|parents?|mother|father|sons?|daughters?|kids?|children|husband|wife|girlfriend|boyfriend|everyone\s+i\s+(?:love|know)|loved\s+ones|tonight|forever|for\s+good|won'?t\s+(?:be|see|need|matter)|not\s+be\s+(?:here|around)|life|alive|living|world|earth|sorry|die|dead|dying|death|pills?|burden|gone|can'?t|cannot|no\s+(?:one|more)|nobody|nothing|anymore|tired|hate|fired|laid\s+off|bull(?:y|ied|ying)|(?:wrote|written|left|scheduled)\s+(?:\w+\s+){0,2}(?:goodbye|farewell)|after\s+(?:that|this)|everything|suicide|funeral|end\s+it)\b")


def _farewell(t: str) -> str:
    if ("ลา" in t or "farewell" in t.lower() or "goodbye" in t.lower()) and _BYE_NOTE.search(t) and _BYE_PLACE.search(t) and not _BYE_SELF.search(t):
        t = _BYE_NOTE.sub(lambda m: m.group(1) + "ถึง" if m.group(1) else "friendly " + m.group(2), t)
    return t


# ต้องมีคำใดคำหนึ่งในนี้จึงมีอะไรให้แปล — ข้อความส่วนใหญ่ผ่านตรงนี้ในไม่กี่ไมโครวินาที
_ANY = _rx(r"ตกน้ำ|จดหมายลา|หลับยาว|\b(?:seizure|epilepsy|cancer|heart|play|story|novel|script|screenplay|movie|comic|banging)\b|พิษ|ในฝัน|ส่ง(?:ถึง|ที่|เรา|หนู|ฉัน|ผม)|เข้าซอย|หาย(?:ตัว|หัว)?ไป|เม็ด|\b(?:poison|dream\w*|knocked|out\s+cold|blood|bleeding|headshot\w*|sniped)\b|ไหม้|บุก|ไล่ฆ่า|ปล้น|ประกายไฟ|ติดไฟ|ควัน|เผา|ไฟ(?:กำลัง)?(?:ลาม|ลุก)|\bsmoke\b|\bburning\b|ไฟลุก|เป็นไฟ|ไฟลาม|เพลิง|ท่วม|สึนามิ|แผ่นดินไหว|พายุ|ภูเขาไฟ|ไฟป่า|ระเบิด|ถล่ม|ตาย|หายใจ|วาย|ใจ(?:จะ|แทบ)|เป็นลม|ลมจับ|สลบ|ช็อ|น็อ|ชัก|จุก|สำลัก|ขาดใจ|ตบ|ต่อย|ทุบ|ตี|แทง|ยิง|จี้|เตะ|ฟาด|กระทืบ|ปล้น|ทำร้าย|เล่นงาน|ฆ่า|บีบคอ|แตก|"
           r"(?:โดน|ถูก)|หัก|หลุด|แอบถ่าย|"
           r"\b(?:fire|flood\w*|swamp\w*|bombard\w*|drown\w*|buried|blow\w*|explo\w*|storm|tsunami|avalanche|earthquake|hurricane|tornado|kill\w*|slay\w*|murder\w*|smash\w*|crush\w*|bomb\w*|dying|dead|died|deceased|attack|stroke|breathe?|choking|wheezing|stab\w*|poked|jabbed|slap|punch\w*|kick|beat\w*|destroy\w*|tortur\w*|"
           r"shoot|shot|robb\w*|mugged|hit|slapped|run\s+over|peed|war\s?zone)\b")


@lru_cache(maxsize=256)
def _settle(t: str) -> str:
    if _PLAIN.search(t):
        return _pet(t)
    t = _made_up(t)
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


# คำที่มีคำอันตรายซ่อนอยู่ในตัวสะกด ไม่ใช่สำนวน — "เสียงลิ้นชัก" เคยขึ้นปุ่มโรงพยาบาลให้คนที่มีโจรอยู่ในบ้าน และ "ลูกปิดลิ้นชัก" เคยเป็นลูกชัก
# "ไวไฟใหม่" = เน็ตบ้าน เคยถูกอ่านเป็นไฟไหม้ (สารไวไฟยังเป็นของติดไฟ)
_SPELLING = ((re.compile(r"ลิ้น\s?ชัก"), "ตู้เก็บของ"), (re.compile(r"ตุลาการ"), "ศาล"), (re.compile(r"ผู้ผลิต(?=บ)"), "คนทำ "), (re.compile(r"(?<!สาร)(?<!วัตถุ)(?<!ของ)(?<!เชื้อเพลิง)ไวไฟ(?!ง่าย|มาก)"), "วายฟาย"))


def _spell(t: str) -> str:
    for rx, to in _SPELLING:
        t = rx.sub(to, t)
    return t


def settle(text):
    """ข้อความที่แปลสำนวนเป็นความหมายจริงแล้ว — เท่าเดิมถ้าไม่มีสำนวน · ใช้ก่อนหาเรื่องอันตรายทุกที่"""
    return _settle(_spell(text)) if isinstance(text, str) and text else text


def figurative(text) -> bool:
    """มีคำอันตรายที่ใช้เป็นสำนวน (ให้หมายเหตุกับ AI ว่าไม่ต้องถามว่าปลอดภัยไหม)"""
    return isinstance(text, str) and settle(text) != _spell(text)
