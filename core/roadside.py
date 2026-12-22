"""
core/roadside.py — รถเสีย: ข้อความแบบไหนคือรถเสียอยู่ตอนนี้ ติดอยู่กลางทางหรือเปล่า แล้วต้องบอกอะไรก่อน

ที่มาของเรื่อง (22 ธ.ค. 2569): คนที่รถเสียกลางแดดแล้วถาม AI มักได้ตำราซ่อมรถยาวๆ โดยไม่ถูกถามว่ามีเครื่องมือไหม
ทั้งที่ตอนนั้นต้องการแค่ออกจากตรงนั้น และที่ตั้งอู่ใกล้ๆ คือสิ่งที่ช่วยได้จริง
กติกาของไฟล์นี้จึงเป็น: คนพ้นแดดพ้นรถก่อน → ปุ่มอู่กับเบอร์ช่วย → ถาม 1 ข้อ · ไม่มีวิธีซ่อม

kind(text) → "road" (รถเสียและติดอยู่กลางทาง) | "broken" (รถเสีย ไม่รู้ว่าอยู่ที่ไหน) | None
  ทั้งสองแบบได้ปุ่มอู่ (core/engine_bridge.nearby) · เฉพาะ "road" ที่นับเป็นหัวข้อติดค้าง (stranded)
only_the_car(text, assess, history) → True เมื่อคุยแค่เรื่องรถจริงๆ หน้าเว็บจึงไม่ขึ้นการ์ดแดงเพราะเห็นแค่เลขเบอร์ในคำตอบ
guard(text, reply) ตรวจหลัง AI ตอบ: ตัดเบอร์ที่ไม่อยู่ในทะเบียนกับคำรับปากว่าจะหาเบอร์ แล้วเติมปุ่มกับเบอร์จริงถ้าขาด

ที่มา (เปิดดูต้นฉบับก่อนแก้):
  UK Highway Code ข้อ 277 (gov.uk) — เปิดไฟฉุกเฉิน ออกทางฝั่งที่ห่างรถวิ่ง ไม่ยืนตรงที่รถเราอาจถูกชนมาทับ ไม่ซ่อมเองริมทาง
  การทางพิเศษฯ (EXAT) ผ่าน motorexpo.co.th/blog/2767 — บนทางด่วนให้รอในรถ คาดเข็มขัด ห้ามออกมายืน โทร 1543
  ตำรวจทางหลวง 1193 — ช่วยรถเสีย ยางแบน น้ำมันหมดบนทางหลวง 24 ชม. (tnews.co.th 26 มี.ค. 2569)
  เดลินิวส์ "รู้ก่อนเหยียบ" 13 มิ.ย. 2568 — ความร้อนขึ้น จอดที่ปลอดภัย รอเครื่องเย็นก่อนเปิดฝาหม้อน้ำ
"""
import re

from core import hotlines as _hl
from core.hotlines import EMS_TH

_I = re.I

# ── ไทย ──────────────────────────────────────────────────────────────────────
# "รถ" ที่อู่ช่วยได้ — ไม่ใช่รถไฟ รถเมล์ รถเข็น รถของเล่น
_CAR = (r"(?:(?<!ค่า)รถ(?!ไฟ|เมล์|เข็น|ทัวร์|บัส|ของเล่น|บังคับ|ถัง|ไถ|ราง|ใต้ดิน|ชน|ติด(?!เครื่อง))|มอเตอร์ไซค์|มอเตอร์ไซด์|มอไซค์|มอไซ|กระบะ|สิบล้อ|หกล้อ|เก๋ง)")
_HOT = r"(?:โอเวอร์ฮี[ทตดธ]|โอเวอร์ฮิ[ทต]|โอเว่อร์ฮี[ทตด]|(?:ความร้อน|ฮี[ทต])(?:มัน)?ขึ้น)"
_DEAD = (r"(?:เสีย(?!ภาษี|ดาย|เวลา|หลัก|เงิน|ค่า|ใจ|ชีวิต|หาย|การ|สมดุล|เปรียบ|สละ|ความ|ตังค์|บาท|ที่แพง|ที่ราคา|ตรงที่|อย่างเดียว)|พัง|(?:เครื่อง)?ดับ(?!ไฟ|เพลิง)|"
         r"(?:สตาร์ท|สตาร์ต|สตาท)(?:เครื่อง)?ไม่ติด|(?:(?:ไป|ขับ)ต่อ|วิ่ง(?:ต่อ)?)ไม่(?:ได้|ไหว)|แบต(?:เตอรี่)?หมด|" + _HOT + r")(?!\s?(?:ไหม|มั้ย|มัย|หรือเปล่า|หรือยัง))")
_BROKEN_TH = re.compile(_CAR + r"[^\s]{0,18}?\s?(?:มัน|ดัน|มา|ก็)?" + _DEAD + r"|" + _CAR + r"[^\n]{0,24}?" + _HOT + r"|เครื่อง(?:ยนต์|รถ)?\s?" + _HOT + r"|"
                        r"เครื่อง(?:ยนต์)?ดับ[^\n]{0,12}?(?:กลางทาง|กลางถนน|ข้างทาง|ทางด่วน|กลางแยก)|"
                        r"ยาง(?!ลบ|พารา|มะตอย|มัด|ยืด)(?:รถ|หน้า|หลัง|ล้อ)?\S{0,4}(?:แตก|แบน|ระเบิด|รั่ว)|หม้อน้ำ(?:รถ)?\S{0,4}(?:แตก|รั่ว|เดือด|แห้ง|พัง)")
_ROAD_TH = re.compile(r"กลางทาง|ข้างทาง|ริมทาง|ริมถนน|ข้างถนน|กลางถนน|บนถนน|ไหล่ทาง|ทางด่วน|ทางหลวง|มอเตอร์เวย์|โทลล์เวย์|กลางแยก|กลางสะพาน|บนสะพาน|"
                      r"แดด(?:ร้อน|เปรี้ยง|แรง|จัด)|กลางแดด|ตากแดด|กลางฝน|ตากฝน|(?:ไป|วิ่ง|ขับ)ต่อไม่(?:ได้|ไหว)|ติดอยู่|จอดตาย|ไม่มีสัญญาณ|กลางดึก|กลางคืน|คนเดียว")
_NOW_TH = re.compile(r"ตอนนี้|ทำไง|ทำยังไง|ทำอย่างไร|ช่วยด้วย|ช่วยที|มีอู่|หาอู่|อู่ไหน|เรียกช่าง|ยังไม่(?:ได้)?ซ่อม")

# เรื่องที่มีคำว่ารถเสียแต่อู่ไม่ใช่คำตอบ
_NOT_TH = re.compile(
    r"(?:ซ่อม|เปลี่ยน|ปะ)(?:ยาง|รถ|หม้อน้ำ)?(?:เสร็จ|แล้ว|เรียบร้อย)(?!\S{0,8}(?:อีก|ดับ|เสีย|พัง|ไม่))|(?<!ไม่)หายแล้ว|ใช้ได้แล้ว|กลับมาวิ่ง|วิ่งได้แล้ว|ถึงบ้านแล้ว|"  # จบแล้ว
    r"รอ(?:ช่าง|รถยก|รถลาก|ประกัน|กู้ภัย)|(?:ช่าง|รถยก|รถลาก|กู้ภัย)(?:กำลังมา|มาแล้ว|มาถึง)|(?:เข้า|อยู่(?:ที่|ใน)?|ส่ง|ถึง)อู่(?:แล้ว|อยู่)|อยู่ที่อู่|รถอยู่อู่|รับรถ|"  # มีคนช่วยแล้ว
    r"ขาย(?:รถ|ซาก|ไป|ทิ้ง|แล้ว)|รับซื้อ|"                                                                              # ขายไปแล้ว
    r"(?:ถ้า|หาก|เผื่อ|กลัว|(?<!ประ)กัน|ป้องกัน|สมมติ|สมมุติ|เวลา)(?:ว่า)?" + _CAR + r"\S{0,12}?" + _DEAD + r"|"                     # ยังไม่เกิด
    r"(?:ถ้า|หาก|เผื่อ|กลัว)(?:ยาง|หม้อน้ำ|เครื่อง)|(?:ไม่ให้|อย่าให้)\S{0,8}(?:เสีย|พัง|แตก|ดับ)|"
    r"หนัง(?!สือ|ตา)|ละคร|ซีรีส์|ซีรี่ส์|นิยาย|นิทาน|การ์ตูน|ข่าว|สารคดี|ในเกม|เล่นเกม|เพลง|ความฝัน|ฝันว่า|ฝันเห็น|มุก(?!ดา)|เล่าขำ|ขำๆ|555|"           # เรื่องเล่า
    r"(?:เหมือน|ยังกับ|อย่างกับ|ราวกับ|เปรียบ)\S{0,4}รถ(?!จะ|ไม่|มัน)|"                                                       # สำนวน
    r"น้ำท่วม|ถนนขาด|สีรถ|งานศพ|เรือ(?!น)|เครื่องบิน|รถ\S{0,10}ชน|ชน(?:กัน|ท้าย|ประสาน)|โดนชน|ถูกชน|อุบัติเหตุ|พลิกคว่ำ|รถคว่ำ|"       # มีคำตอบของมันเอง
    r"ตอนเด็ก|ตอนนั้น|สมัยก่อน|เคย\S{0,8}(?:เสีย|พัง|แตก|ดับ)|(?:รถ|ยาง)เคย")
_PAST_TH = re.compile(r"เมื่อวาน|เมื่อคืน|เมื่อเช้า|วันก่อน|(?:ปี|เดือน|อาทิตย์|สัปดาห์)(?:ที่แล้ว|ก่อน)")
_FEAR_HIT = re.compile(r"กลัว\S{0,14}ชน\S*|\b(?:afraid|scared|worried)\b[^.\n]{0,24}?\bhit\b(?: by \w+(?: \w+)?)?", _I)   # "กลัวรถชนท้าย" = ยังไม่ชน
# ใช้เฉพาะตอนไม่ได้บอกว่าติดอยู่กลางทาง: เรื่องเงิน · ซื้อรถมือสอง · "รถไปงาน… พ่อเสีย" (พ่อเสียชีวิต)
_SOFT_TH = re.compile(r"ไม่มี(?:เงิน|ตังค์)\S{0,6}ซ่อม|(?:เงิน|ตังค์)ไม่พอ\S{0,4}ซ่อม|(?:ผ่อน|กู้|ยืม)[^\n]{0,14}ซ่อม|ค่าซ่อม|ซื้อ(?:รถ|มา)|"
                      r"(?:พ่อ|แม่|ยาย|ตา|ปู่|ย่า|พี่|น้อง|ลูก|แฟน|สามี|ภรรยา|เพื่อน|ญาติ|เขา|คน|หมา|แมว)\s?เสีย")

# ── อังกฤษ ────────────────────────────────────────────────────────────────────
_VEH = r"(?:car|truck|lorry|van|pickup|suv|motorbike|motorcycle|moto|scooter|vehicle|jeep)"
_CAR_EN = r"\b" + _VEH + r"\b"
_BROKEN_EN = re.compile(
    _CAR_EN + r"[^.\n]{0,20}?\b(?:broke(?:n)? down|breaks? down|breaking down|is dead|stalled|(?:is )?overheat(?:ed|ing)|won'?t (?:start|move|run)|stopped working)\b|\b" + _VEH + r"(?: (?:just|has|suddenly|engine|battery)){0,2} died\b|"
    r"\b(?:engine|radiator)\b[^.\n]{0,12}?\b(?:overheat(?:ed|ing)|died|is (?:steaming|smoking|leaking)|blew|burst|stalled)\b|"
    r"\b(?:flat tyre|flat tire|blown tyre|blown tire|(?:tyre|tire) (?:blew(?: out)?|burst|is flat|went flat))\b|"
    r"\b(?:i|we)(?:'ve| have)? (?:just )?(?:broke|broken) down (?:on|at|by|near|in the middle of) (?:the |a )?(?:\w+ )?(?:road|roadside|highway|motorway|freeway|side)\b", _I)
_ROAD_EN = re.compile(r"\b(?:side of the road|roadside|by the road|on the road|middle of (?:the road|nowhere)|highway|motorway|freeway|expressway|interstate|hard shoulder|"
                      r"stranded|stuck|in the (?:sun|heat|rain)|at night|alone|so hot|freezing|no (?:signal|service)|can'?t (?:drive|go|continue))\b", _I)
_NOW_EN = re.compile(r"\b(?:now|what (?:do|should|can) (?:i|we)|help|near me|nearby)\b", _I)
_NOT_EN = re.compile(
    r"\b(?:(?:got|is|was|been|already) (?:it )?(?:fixed|repaired)|fixed (?:it|now|already)|running again|back on the road|home now|at the (?:garage|mechanic|shop)|"
    r"waiting for (?:a |the )?(?:tow|mechanic|recovery)|tow truck is (?:coming|here)|sold|selling|"
    r"(?:if|in case|afraid|scared|worried)(?: that)? (?:my|the|a|our|your) " + _VEH + r"|prevent|"
    r"movie|film|novel|song|lyrics|joke|video game|tv show|documentary|the news|dream(?:ed|t)?|like a " + _VEH + r"|"
    r"crash(?:ed)?|accident|(?:got|was|were) hit|collided|years? ago|used to|when i was|boat|ship|plane|bus|train|toy|remote control|rc car|lol)\b", _I)
_PAST_EN = re.compile(r"\b(?:yesterday|last (?:night|week|month|year|summer|winter)|the other day)\b", _I)
_SOFT_EN = re.compile(r"\b(?:can'?t afford|no money|not enough money|loan|borrow|bought|buy(?:ing)?)\b", _I)

# ── สิ่งที่เปลี่ยนคำตอบ ─────────────────────────────────────────────────────────
_EXPRESSWAY = re.compile(r"ทางด่วน|โทลล์เวย์|ทางพิเศษ|\bexpressway\b|\btollway\b", _I)
_HIGHWAY = re.compile(r"ทางหลวง|มอเตอร์เวย์|\b(?:highway|motorway|freeway|interstate)\b", _I)
_OVERHEAT = re.compile(_HOT + r"|หม้อน้ำ|\boverheat|\bradiator\b|\bsteaming\b", _I)
_NIGHT = re.compile(r"กลางคืน|กลางดึก|มืด|ดึกแล้ว|เปลี่ยว|คนเดียว|\bat night\b|\bdark\b|\balone\b", _I)


def kind(text: str) -> str | None:
    """"road" | "broken" | None — ดูหัวไฟล์"""
    t = _FEAR_HIT.sub(" ", str(text or "")[:3000])
    if _BROKEN_TH.search(t):
        road, now, no, past, soft = _ROAD_TH, _NOW_TH, _NOT_TH, _PAST_TH, _SOFT_TH
    elif _BROKEN_EN.search(t):
        road, now, no, past, soft = _ROAD_EN, _NOW_EN, _NOT_EN, _PAST_EN, _SOFT_EN
    else:
        return None
    if no.search(t) or (past.search(t) and not now.search(t)):
        return None
    if road.search(t):
        return "road"
    return None if soft.search(t) else "broken"


# ── คำตอบตอนไม่มี AI + คำใบ้ให้ AI ───────────────────────────────────────────────
_OPEN = {"th": "เอาตัวเองให้พ้นอันตรายก่อน รถค่อยว่ากัน", "en": "Get yourself safe first. The vehicle can wait."}
_NOW = {
    "th": {"day": "เปิดไฟฉุกเฉิน ออกจากรถฝั่งที่ไม่มีรถวิ่ง แล้วไปรอในที่ร่มที่ห่างถนน",
           "night": "เปิดไฟฉุกเฉิน ส่งตำแหน่งให้คนที่ไว้ใจ (แชร์ location) ถ้าข้างนอกไม่น่าไว้ใจ ให้ล็อกประตูรอในรถ",
           "expressway": "เปิดไฟฉุกเฉิน รอในรถและคาดเข็มขัดไว้ อย่าออกมายืนบนทางด่วน แล้วโทร 1543 (24 ชม.)"},
    "en": {"day": "Hazard lights on, get out on the side away from traffic, and wait in the shade well off the road.",
           "night": "Hazard lights on, share your live location with someone you trust, and wait inside with the doors locked if outside feels unsafe.",
           "expressway": "Hazard lights on. In Thailand, stay in the car with your seat belt on, don't stand on the expressway, and call 1543 (24h)."},
}
_BUTTON = {"th": "กดปุ่มอู่ซ่อมรถด้านล่าง แล้วโทรถามว่ามาหาถึงที่ได้ไหม", "en": "Tap the mechanic button below and ask if they can come to you."}
# เบอร์ต่างกันตามถนน — ห้ามบอกเบอร์เดียวเหมือนใช้ได้ทุกที่ (เบอร์ดึงจากทะเบียน core/hotlines.py)
HIGHWAY, EXPRESSWAY = _hl.th("1193").number, _hl.th("1543").number
_NUM_HIGHWAY = {"th": f"บนทางหลวง โทร {HIGHWAY} (ตำรวจทางหลวง)", "en": f"On a highway in Thailand, call {HIGHWAY} (Highway Police)."}
_NUM_EXPRESSWAY = {"th": f"บนทางด่วน รอในรถ แล้วโทร {EXPRESSWAY}", "en": f"On an expressway in Thailand, stay in the car and call {EXPRESSWAY}."}
_ELSEWHERE_EN = " Elsewhere, call your roadside assistance or insurer."


def numbers_line(text: str, lang: str) -> str:
    """เบอร์ช่วยรถเสียที่ตรงกับถนนที่ผู้ใช้บอก — ไม่บอกถนน ให้ทั้งสองเบอร์พร้อมบอกว่าเบอร์ไหนใช้ที่ไหน"""
    t = str(text or "")
    if _EXPRESSWAY.search(t):
        return _NUM_EXPRESSWAY[lang]
    if _HIGHWAY.search(t):
        return _NUM_HIGHWAY[lang] + (_ELSEWHERE_EN if lang == "en" else "")
    return (_NUM_HIGHWAY[lang] + (" · " if lang == "th" else " ") + _NUM_EXPRESSWAY[lang]) + (_ELSEWHERE_EN if lang == "en" else "")


# เพลียแดดขณะรอ — ขั้นเดียวกับคู่มือ /survival (core/survival_guide.py หัวข้อ heat)
_SICK = {"th": f"เข้าที่ร่มหรือที่เย็นเดี๋ยวนี้ นอนยกขา จิบน้ำทีละน้อย · ไม่ดีขึ้นใน 30 นาที หรือเริ่มสับสน โทร {EMS_TH}",
         "en": f"Get into shade or somewhere cool now, lie down with your legs raised, and sip water. Not better in 30 minutes, or confused: call {EMS_TH} (Thailand) or your emergency number."}
_ASK_SICK = {"th": "มีใครอยู่ด้วยตอนนี้ไหม?", "en": "Is someone with you right now?"}
_AFTER_EXPRESSWAY = {"th": "พอลงจากทางด่วนแล้ว ค่อยกดปุ่มอู่ซ่อมรถด้านล่าง", "en": "Once you're off the expressway, use the mechanic button below."}
# ไม่รู้ว่ารถอยู่ที่ไหน — ถามก่อน ไม่สั่งให้ออกจากรถทั้งที่อาจจอดอยู่บ้าน
_BROKEN = {"th": ("ให้ช่างดูก่อน ดีกว่านั่งเดาอาการ", "กดปุ่มอู่ซ่อมรถด้านล่าง แล้วโทรถามว่ามาดูถึงที่ได้ไหม และคิดค่ามาดูเท่าไหร่",
                  "ตอนนี้รถอยู่ที่บ้าน หรือค้างอยู่กลางทาง?"),
           "en": ("Let a mechanic look before guessing at the fault.", "Tap the mechanic button below and ask if they can come to you, and what a call-out costs.",
                  "Is the vehicle at home, or are you stuck on the road?")}
_HOT_LINE = {"th": "เครื่องร้อนอยู่ ให้ดับเครื่อง และอย่าเพิ่งเปิดฝาหม้อน้ำ น้ำเดือดพุ่งลวกได้",
             "en": "Switch the engine off and don't open the radiator cap while it's hot. It can spray boiling water."}
_ASK_EXPRESSWAY = {"th": "ตอนนี้ทุกคนในรถปลอดภัยดีไหม?", "en": "Is everyone in the car safe right now?"}
_ASK = {"th": "ตอนนี้อยู่ในที่ปลอดภัยหรือยัง แล้วมีเครื่องมือติดรถไหม?", "en": "Are you somewhere safe now, and do you have any tools with you?"}


def _place(text: str) -> str:
    return "expressway" if _EXPRESSWAY.search(text) else "night" if _NIGHT.search(text) else "day"


def _steps(text: str, lang: str, hot_sick: bool = False) -> list:
    """สูงสุด 3 บรรทัด — คนอ่านกลางแดดอ่านยาวไม่ไหว"""
    if hot_sick:
        return [_SICK[lang], _BUTTON[lang] + (" · " if lang == "th" else " ") + numbers_line(text, lang)]
    place = _place(text)
    out = [_NOW[lang][place], _AFTER_EXPRESSWAY[lang] if place == "expressway" else _BUTTON[lang] + (" · " if lang == "th" else " ") + numbers_line(text, lang)]
    if _OVERHEAT.search(text):
        out.append(_HOT_LINE[lang])
    return out


def reply(text: str, lang: str = "th", status: str = "", sign: str = "— LYLA ◈", footer: str = "", hot_sick: bool = False) -> str:
    text = str(text or "")
    mid = f"\n\n{status}" if status else ""
    if kind(text) == "broken" and not hot_sick:
        first, now, ask = _BROKEN[lang]
        return f"{first}{mid}\n\n- {now}\n\n{ask}\n\n{sign}{footer}"
    ask = (_ASK_SICK if hot_sick else _ASK_EXPRESSWAY if _place(text) == "expressway" else _ASK)[lang]
    body = "\n".join(f"{i}) {s}" for i, s in enumerate(_steps(text, lang, hot_sick), 1))
    return f"{_OPEN[lang]}{mid}\n\n{body}\n\n{ask}\n\n{sign}{footer}"


_NO_PROMISE = ("ห้ามแต่งชื่อหรือเบอร์อู่ เบอร์รถยก หรือเบอร์อื่นที่ไม่ได้อยู่ในนี้ · ห้ามรับปากว่าจะหาเบอร์หรือหาอู่ให้ (คุณค้นไม่ได้) และไม่ต้องขอพิกัด "
               f"· {EMS_TH} คือเจ็บป่วยฉุกเฉิน ใส่เฉพาะเมื่อมีคนเจ็บหรือไม่สบาย "
               "· ไม่ไล่สาเหตุและไม่สอนวิธีซ่อม จนกว่าเขาจะบอกว่ามีเครื่องมือและอยากซ่อมเอง")


def coach_hint(k: str, text: str = "", hot_sick: bool = False, followup: bool = False) -> str:
    """คำใบ้ให้ AI — ห้ามกลายเป็นตำราซ่อมรถ · AI ไม่ทำตามก็ได้ จึงมี guard() ตรวจหลังตอบอีกชั้น"""
    if followup:      # ปุ่มอยู่ใต้คำตอบก่อนหน้า ไม่ใช่ใต้คำตอบนี้
        return (f"[ต่อจากเรื่องรถเสีย (ถ้าเขาเปลี่ยนเรื่องแล้ว ตอบเรื่องใหม่ตามปกติ): บอกขั้นถัดไปแค่ 1–2 ข้อสั้นๆ · ปุ่มอู่ซ่อมรถอยู่ใต้คำตอบแรกของเรื่องนี้ · เบอร์ที่ใช้ได้: {numbers_line(text, 'th')} · {_NO_PROMISE}]")
    rule = f"ต้องบอกให้กดปุ่มอู่ซ่อมรถใต้คำตอบนี้ · ไม่เกิน 3 ขั้นสั้นๆ · {_NO_PROMISE}"
    if k == "road":
        return (f"[รถเสียและติดอยู่กลางทาง: คนอยากออกจากตรงนั้น ไม่ใช่อ่านตำรา · เปิดด้วยความปลอดภัยของคน · บอกให้ครบ: {' / '.join(_steps(text, 'th', hot_sick))} "
                f"· ถามข้อเดียว: {(_ASK_SICK if hot_sick else _ASK_EXPRESSWAY if _place(text) == 'expressway' else _ASK)['th']} · {rule}]")
    return f"[รถเสีย แต่ไม่ได้บอกว่าอยู่ที่ไหน: ถามข้อเดียวว่าตอนนี้รถอยู่ที่บ้านหรือค้างอยู่กลางทาง · {rule}]"


def followup_kind(history, text: str) -> str | None:
    """ข้อความสั้นที่ตอบต่อจากเรื่องรถเสีย ("อยู่แถวบางนา" "ไม่มีเครื่องมือ") — แบบของข้อความก่อนหน้า หรือ None"""
    if kind(text) or len(str(text or "").strip()) > 200 or _NOT_TH.search(str(text or "")) or _NOT_EN.search(str(text or "")) or not isinstance(history, list):
        return None
    last = next((h for h in reversed(history[-4:]) if isinstance(h, dict) and h.get("role") == "user"), None)
    return kind(str(last.get("content") or "")[:2000]) if last else None


# ── ตรวจหลัง AI ตอบ (ทุกโมเดล) ─────────────────────────────────────────────────────
# เว็บจริง 22 ธ.ค. 2569: LYLA ตอบสั้นดี แต่ไม่พูดถึงปุ่ม ไม่ให้เบอร์ และบอกว่า "เดี๋ยวฉันช่วยหาเบอร์รถยกหรือตำรวจทางหลวงให้ค่ะ"
# ทั้งที่ AI ค้นเบอร์ไม่ได้ ข้อความถัดไปจึงเสี่ยงได้เบอร์ที่แต่งขึ้น — เบอร์ผิดตอนรถเสียแย่กว่าไม่มีเบอร์
_PHONE = re.compile(r"(?<![\d.,/=\-])(?:\+66|0)[\s\-]?\d(?:[\s\-]?\d){6,8}(?![\d])")
_SHORT = re.compile(r"((?:โทร|เบอร์|สายด่วน|\b(?:call|dial|hotline|phone)\b)[^\d\n]{0,24}?)(?<![\d.,])(1\d{3})(?![\d.,]|\s*(?:บาท|baht|ปี|กม|km|เมตร))", _I)
_CUT = {"th": "(ตัดเบอร์ที่ยืนยันไม่ได้ออก)", "en": "(unverified number removed)"}
_PROMISE = re.compile(
    r"[ \t]*(?:(?:แล้ว|อยาก)?(?:ให้)?(?:เดี๋ยว|ฉัน|ผม|เรา|LYLA|VEGA)(?:(?!ปุ่ม|กด|แนะนำ)[^\n]){0,20}?(?:หา|ค้น|เช็ก|เช็ค)(?:ข้อมูล|ชื่อ)?(?:เบอร์|อู่|รถยก|รถลาก|ช่าง)(?:(?!ปุ่ม|กด)[^\n]){0,40}?ให้"
    r"(?:ได้|เลย|นะ|คะ|ค่ะ|ครับ|ไหม|มั้ย)*|"
    r"(?i:\b(?:i'?ll|i will|i can|let me)\b[^.\n?!]{0,24}?\b(?:find|look up|search for|get you)\b[^.\n?!]{0,40}?\b(?:numbers?|tow|garages?|mechanics?|police)\b[^.\n?!]*[.?!]?))")
_SIG = re.compile(r"\n+(—\s*(?:LYLA|VEGA)[^\n]*)\s*$")
_POINTS = re.compile(r"ปุ่ม|\bbutton\b", _I)


# เว็บจริง 22 ธ.ค. 2569: ขอเบอร์รถยก AI ใส่ "แจ้งเหตุฉุกเฉินทั่วไป: 1669" (เบอร์นี้คือเจ็บป่วยฉุกเฉิน)
_EMS_LABEL = re.compile(r"(?:แจ้ง)?เหตุ(?:ด่วน)?ฉุกเฉิน(?:ทั่วไป)?(?=[\s:*()\-]{0,8}(?:โทร\s?)?[\s*]{0,4}" + EMS_TH + r"(?!\d))")
# มีคำพวกนี้ = อาจมีคนเจ็บ ป่วย กลัว หรือไฟไหม้ — ยอมให้การ์ดแดงขึ้นเกิน ดีกว่าขาด
_PERSON = re.compile(
    r"เจ็บ|เลือด|หมดสติ|สลบ|หายใจ|หน้ามืด|เวียนหัว|วิงเวียน|เป็นลม|ไม่สบาย|ป่วย|ปวด|(?<!พวงมาลัย)สั่น|ชัก|อาเจียน|อ้วก|คลื่นไส้|เพลีย|ไม่ไหว|หัวใจ|แน่นหน้าอก|ท้องแก่|คนท้อง|ตั้งครรภ์|คลอด|"
    r"เป็นไข้|ตัวร้อน|กระดูก|แขนหัก|ขาหัก|แผล|ชน|คว่ำ|ตกน้ำ|ตกเขา|ไฟไหม้|ไฟลุก|ควัน|ฆ่า|อยากตาย|คนตาย|กลัว|ช่วยด้วย|"
    r"\b(?:hurt\w*|injur\w*|bleed\w*|blood|unconscious|faint\w*|dizzy|sick|ill|pain\w*|pregnan\w*|labou?r|crash\w*|colli\w*|fire|smoke|breath\w*|chest|collaps\w*|vomit\w*|"
    r"fever|broken (?:arm|leg|bone)|scared|afraid|die|dying|kill\w*|suicid\w*)\b", _I)


def only_the_car(text: str, assess: dict | None, history=None) -> bool:
    """คุยแค่เรื่องรถเสีย ไม่มีสัญญาณว่ามีคนเจ็บ ป่วย หรือทุกข์ใจ ทั้งข้อความนี้และข้อความก่อนหน้าในแชต
    True → เลขเจ็บป่วยฉุกเฉินที่ AI แถมมาไม่ใช่เหตุให้ขึ้นการ์ดแดง "คิดทำร้ายตัวเอง" · ไม่แน่ใจ = False (การ์ดขึ้นตามเดิม)"""
    a = assess if isinstance(assess, dict) and assess else None
    if a is None or a.get("crisis") or a.get("crisis_level") or a.get("text_risk", 0) >= 60 or set(a.get("topics") or ()) - {"stranded"}:
        return False
    if not (kind(text) or followup_kind(history, text)):
        return False
    said = [str(h.get("content") or "") for h in (history if isinstance(history, list) else []) if isinstance(h, dict) and h.get("role") == "user"]
    return not any(_PERSON.search(s) for s in [str(text or ""), *said])


def _digits(s: str) -> str:
    d = re.sub(r"\D", "", str(s or ""))
    return "0" + d[2:] if d.startswith("66") and len(d) > 9 else d


def _cut_unknown(reply: str, known_text: str, lang: str) -> str:
    """ตัดเบอร์ที่ไม่อยู่ในทะเบียน (core/hotlines.py) และผู้ใช้ไม่ได้พิมพ์มาเอง"""
    ok = {_digits(n) for n in _hl.all_numbers()} | {_digits(m) for m in re.findall(r"\+?\d[\d\s\-]{2,14}\d", known_text or "")}
    out = _PHONE.sub(lambda m: m.group(0) if _digits(m.group(0)) in ok else _CUT[lang], reply)
    return _SHORT.sub(lambda m: m.group(0) if m.group(2) in ok else m.group(1) + _CUT[lang], out)


def guard(text: str, reply: str, history=None) -> str:
    """คำตอบ AI เรื่องรถเสีย: ตัดเบอร์ที่ยืนยันไม่ได้และคำรับปากว่าจะหาเบอร์ แล้วเติมปุ่มกับเบอร์จริงถ้ายังขาด
    เรื่องอื่นคืนข้อความเดิม · ข้อความที่ตอบต่อ (ไม่มีปุ่มใต้คำตอบ) ตรวจเบอร์อย่างเดียว"""
    if not isinstance(reply, str) or not reply.strip():
        return reply
    text = str(text or "")
    k = kind(text)
    if not k and not followup_kind(history, text):
        return reply
    lang = "th" if re.search(r"[ก-๙]", text) else "en"
    said = text + "\n" + "\n".join(str(h.get("content") or "") for h in (history if isinstance(history, list) else [])
                                   if isinstance(h, dict) and h.get("role") == "user")
    m = _SIG.search(reply)
    body, sig = (reply[:m.start()], "\n\n" + m.group(1)) if m else (reply.rstrip(), "")
    fixed = _EMS_LABEL.sub("เจ็บป่วยฉุกเฉิน", _PROMISE.sub("", _cut_unknown(body, said, lang)))
    fixed = re.sub(r"\n{3,}", "\n\n", fixed).strip()
    add = []
    if k and not _POINTS.search(fixed):
        add.append((_AFTER_EXPRESSWAY if _EXPRESSWAY.search(text) else _BUTTON)[lang])
    if k == "road":
        need = [EXPRESSWAY] if _EXPRESSWAY.search(text) else [HIGHWAY] if _HIGHWAY.search(text) else [HIGHWAY, EXPRESSWAY]
        if not all(n in fixed for n in need):
            add.append(numbers_line(text, lang))
    if not add and fixed == body.strip():
        return reply
    return "\n\n".join(x for x in (fixed, "\n".join(add)) if x) + sig
