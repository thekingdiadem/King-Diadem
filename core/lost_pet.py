"""
core/lost_pet.py — สัตว์เลี้ยงหาย: ข้อความแบบไหนคือเรื่องนี้ เป็นสัตว์ชนิดไหน หายมานานเท่าไร แล้ว LYLA ควรบอกอะไรก่อน

พี่คิง (19 ธ.ค. 2569): เม่นแคระของพี่มุดคอกที่ขาดออกไป หาในที่ดินกว้างติดป่าและคลองมา 8 วันยังไม่เจอ
แล้วขอให้ทำเป็นระบบช่วยคนอื่น "ให้ฉลาดกว่าระบบตามหาสัตว์ที่เคยมีมา แต่ไม่หนักเครื่อง"
กติกา: ไม่มีชื่อสัตว์ ชื่อคน หรือสถานที่จากเหตุการณ์จริงในโค้ด หน้าเว็บ หรือเทสต์

ระบบตามหาสัตว์ทั่วไปเน้นหมากับแมว และให้คำแนะนำชุดเดียวทุกตัว ทั้งที่สัตว์แต่ละชนิดหนีและซ่อนต่างกันจริง
(หมาวิ่งไป แมวซ่อนเงียบ สัตว์เล็กออกตอนกลางคืน) และสิ่งที่ควรทำชั่วโมงแรกกับสัปดาห์ที่สองก็ไม่เหมือนกัน
ตัวนี้จึงแยก 3 อย่าง: ชนิดสัตว์ (kind) · หายมานานแค่ไหน (stage) · หลุดจากคอก/กรงหรือเปล่า (escaped)
แล้วให้ LYLA บอกสิ่งที่ทำได้ตอนนี้อย่างเดียว พร้อมเหตุผลและคำถามเดียว แบบเดียวกับ core/image_abuse.py

kind(text) → "scam" | "found" | "dog" | "cat" | "small" | "bird" | "reptile" | "pet" | None
  scam  = มีคนอ้างว่าเจอสัตว์ของเรา แล้วขอเงินก่อน (มาก่อนทุกแบบ เพราะเสียเงินได้ทันที)
  found = เราเป็นคนเจอสัตว์หลง อยากหาเจ้าของ
  pet   = หลุด/หายแต่ไม่บอกชนิด
ชื่อแบบตรงกับ id ของหัวข้อในหน้า /lost (static/lost.html) — แชตส่งลิงก์ /lost#<แบบ>

ที่มาของตัวเลข (อย่าแก้ตัวเลขโดยไม่เปิดดูต้นฉบับ):
  Huang et al. 2018, Animals 8(1):5 — แมว 75% เจอภายใน 500 ม. จากจุดที่หาย · แมวเลี้ยงในบ้านล้วน 75% อยู่ภายใน 137 ม.
    · ได้คืนแบบยังมีชีวิตสะสม 34% ใน 7 วัน 50% ใน 30 วัน · การเดินหาเองช่วยมากที่สุด
  Lord et al. 2007, JAVMA 230(2) — หมาที่ได้คืน 35% เจอที่ศูนย์พักพิง มากกว่า 1 ใน 4 ได้คืนเพราะป้ายชื่อ · แมว 66% กลับบ้านเอง
  Albrecht (Maddie's Fund) — แมวที่ตกใจซ่อนเงียบใกล้บ้าน ไม่ร้อง · แมวขี้กลัวอาจใช้ 10–12 วันกว่าจะยอมออกมา · อย่าวิ่งไล่หมา
  MSD Veterinary Manual — เม่นแคระอยู่สบายที่ 22–32°C ถ้าเย็นหรือร้อนเกินอาจซึมไม่ขยับ ซึ่งไม่ดีต่อสุขภาพ
    · ปีนเก่งและมุดรูเล็กได้ คอกควรมีฝาปิด
  BBB (Better Business Bureau) — มิจฉาชีพอ้างว่าเจอสัตว์ แล้วเลี่ยงส่งรูปและเร่งให้จ่ายเงิน
"""
import re

from core.hotlines import MENTAL_TH

_I = re.I

# ── ชนิดสัตว์ ─────────────────────────────────────────────────────────────────
# "นก" ต้องไม่ใช่ "เงินกู้" (เงิ+นก) หรือ "ตั้งนก" · "หนู" ตัวเดียวคือสรรพนาม จึงนับแค่ชื่อสายพันธุ์
_SPECIES = (
    ("dog", r"หมา|สุนัข|\b(?:dogs?|pupp(?:y|ies)|pup)\b"),
    ("cat", r"แมว|\b(?:cats?|kittens?|kitty)\b"),
    ("small", r"เม่น|แฮมสเตอร์|แฮมเตอร์|หนูแกสบี้|แกสบี้|หนูตะเภา|กระต่าย|ชูก้าไกลเดอร์|ชูการ์ไกลเดอร์|ชูก้า|เฟอร์เร็ท|เฟอเรท|"
              r"ชินชิลล่า|กระรอก|เดกู|\b(?:hedgehogs?|hamsters?|guinea pigs?|rabbits?|bunn(?:y|ies)|sugar gliders?|ferrets?|"
              r"chinchillas?|gerbils?|degus?|pet rats?|pet mice|pet mouse)\b"),
    ("bird", r"(?<!เงิ)(?<!ตั)(?<!เงิน)นก(?![ูรลาวัิี็ำ่้])|\b(?:birds?|parrots?|budgies?|cockatiels?|lovebirds?|parakeets?|conures?)\b"),
    ("reptile", r"เต่า|งู(?!าน)|กิ้งก่า|อิกัวน่า|เบียร์ดดราก้อน|\b(?:tortoises?|turtles?|snakes?|lizards?|geckos?|iguanas?|bearded dragons?)\b"),
    ("pet", r"สัตว์เลี้ยง|\bpets?\b"),
)
_HEDGEHOG = re.compile(r"เม่น|\bhedgehogs?\b", _I)

# ── หาย / หลุด ────────────────────────────────────────────────────────────────
# "หาย" ที่ไม่ได้แปลว่าหายตัว: หายใจ หายป่วย หายดี หายไข้ หายาก หายเจ็บ ...
_GONE_TH = (r"(?:หาย(?!ใจ|ป่วย|ดี|ไข้|เจ็บ|เหนื่อย|ท้อง|าก|ปวด|คัน|ซึม|เครียด|หิว|ง่วง|จาม|อาเจียน|ขาด|ห่วง|โกรธ|เบื่อ)|"
            r"หลุด(?!พ้น)|หนี(?!บ)|ไม่กลับ(?:บ้าน|มา)|ออกจากบ้าน|มุด(?:ออก|รั้ว|คอก|กรง|ลวด)|ปีน(?:ออก|รั้ว|คอก|กรง)|"
            r"บิน(?:หนี|ออก|หาย|ไป)|หลง(?:ทาง)?(?:ใน|ไป|อยู่)|เปิดประตู(?:ออก|หนี)|หาไม่เจอ|ไม่เจอ(?:ตัว)?)")
_GONE_EN = (r"(?:is missing|went missing|has been missing|been missing|is lost|got lost|ran away|ran off|run away|escaped|"
            r"got out|slipped (?:out|(?:its|his|her|their) (?:collar|harness|leash))|disappeared|is gone|flew away|flew off|"
            r"hasn'?t come (?:home|back)|didn'?t come (?:home|back)|never came (?:home|back)|can'?t find)")
# หลุดจากคอก/กรง/สายจูง = รู้จุดที่หลุดแน่นอน ใช้เป็นศูนย์กลางการค้น และต้องซ่อมก่อนเอาตัวอื่นกลับเข้า
_ESCAPE = re.compile(r"(?:หลุด|มุด|ปีน|หนี|ออก)(?:ออก)?(?:จาก)?(?:คอก|กรง|กล่อง|ตู้|รั้ว|ลวด|ตาข่าย|สายจูง|ปลอกคอ)|คอก(?:ขาด|พัง|รั่ว|เปิด)|กรง(?:เปิด|พัง)|"
                     r"\b(?:escaped|got out|climbed out|squeezed out|slipped out)\b[^.\n]{0,25}?\b(?:cage|enclosure|pen|tank|hutch|crate|fence|yard|collar|harness|leash)\b|"
                     r"\b(?:cage|enclosure|pen|hutch|crate) (?:was )?(?:open|broken|torn)\b", _I)

# ข้อความที่มีคำพวกนี้แต่ไม่ใช่สัตว์หาย: อาการป่วยที่ "หาย" · ซื้อ/รับเลี้ยง · สัตว์ตายแล้ว (มีคำตอบเรื่องสูญเสียของมันเอง)
_NOT = re.compile(r"(?:กัน|ป้องกัน|ไม่ให้)\S{0,10}(?:หนี|หลุด|หาย)|\bhow (?:do i |to |can i )?(?:stop|keep|prevent)\b|"
                  r"(?:ขน|อาการ|เสียง|ไข้|แผล|เห็บ|หมัด|ผื่น|ความอยาก(?:อาหาร)?|ท้องเสีย|ฉี่|อึ)\S{0,4}หาย|"
                  r"หา(?:แมว|หมา|สุนัข|เม่น|กระต่าย|นก)\S{0,6}(?:มาเลี้ยง|เลี้ยง|ซื้อ|รับเลี้ยง)|"
                  r"(?:ตาย|เสียชีวิต|ไปสบาย|จากไปแล้ว|ไม่อยู่แล้ว|ฝังแล้ว)|"
                  r"\b(?:died|passed away|put (?:him|her|them|it) down|put to sleep|euthani[sz]ed|was killed)\b|"
                  r"\b(?:buy|adopt|get) (?:a |an )?(?:dog|cat|puppy|kitten|hedgehog|rabbit|bird)\b|"
                  r"\b(?:is missing|lost) (?:a |its |his |her )?(?:tooth|teeth|fur|hair|weight|appetite|leg)\b", _I)

# ── เราเป็นคนเจอ ─────────────────────────────────────────────────────────────
_SP_ANY = "|".join(rx for _, rx in _SPECIES)
_FOUND = re.compile(r"(?:เจอ|เก็บ|พบ)(?:ได้)?\S{0,8}(?:" + _SP_ANY + r")\S{0,14}?(?:หลง|หลุด|ไม่มีเจ้าของ|เดินมา|เข้ามา|มาอยู่|มาหน้าบ้าน|ใส่ปลอกคอ|ข้างทาง|ริมถนน)|"
                    r"(?:" + _SP_ANY + r")\S{0,6}หลง(?:มา|เข้า)|ตามหาเจ้าของ|ใครเป็นเจ้าของ|"
                    r"\bfound (?:a|an|this|some(?:one'?s)?) (?:\w+ ){0,3}?(?:" + _SP_ANY + r")\b|\bstray (?:\w+ )?(?:dog|cat|puppy|kitten)\b[^.\n]{0,30}?\b(?:showed up|came|is in|follow)|"
                    r"\b(?:find|looking for) (?:the|its|this \w+'?s?) owners?\b", _I)

# ── มีคนอ้างว่าเจอแล้วขอเงิน ─────────────────────────────────────────────────
_SCAM = re.compile(r"(?:โทร|ทัก|ไลน์|ข้อความ|อินบ็อกซ์|เพจ|คน)\S{0,25}?(?:เจอ|เก็บ|อยู่กับ)\S{0,20}?[^\n]{0,60}?"
                   r"(?:โอน|ค่าส่ง|ค่ารถ|ค่าไถ่|มัดจำ|จ่ายก่อน|ค่าเลี้ยง|ค่ารักษา|ขอเงิน|รหัส\s?OTP|รหัสยืนยัน)|"
                   r"\b(?:someone|a (?:man|woman|guy|person)|they|caller|stranger|texted|called|messaged)\b[^.\n]{0,50}?\b(?:found|has|have|got)\b[^.\n]{0,25}?"
                   r"\b(?:my|our)\b[^.\n]{0,60}?\b(?:pay|send (?:money|cash)|wire|gift cards?|venmo|zelle|cash ?app|fee|deposit|ransom|verification code|code)\b", _I)


def _species_hits(t: str) -> list:
    """[(ตำแหน่ง, ชนิด)] ของชนิดสัตว์ที่อยู่ติดกับคำว่าหาย/หลุด — เลือกตัวที่ใกล้คำนั้นที่สุด"""
    out = []
    for name, sp in _SPECIES:
        th = re.compile(r"(?:" + sp + r")\S{0,14}?" + _GONE_TH + r"|(?:ตามหา|ประกาศหา|ช่วยหา|ออกหา|ใครเห็น)\S{0,6}(?:" + sp + r")", _I)
        en = re.compile(r"(?:\b(?:my|our|the|a)\b[^.\n]{0,25}?)?\b(?:" + sp + r")[^.\n]{0,30}?\b" + _GONE_EN + r"|"
                        r"\b(?:lost|missing) (?!my\b|our\b|his\b|her\b)(?:\w+ ){0,2}?(?:" + sp + r")\b(?![^.\n]{0,20}\b(?:last (?:week|month|year)|years? ago)\b)", _I)
        m = th.search(t) or en.search(t)
        if m:
            out.append((m.start(), name))
    return out


def kind(text: str) -> str | None:
    """แบบของเรื่องสัตว์เลี้ยงหาย — None ถ้าไม่ใช่เรื่องนี้"""
    t = str(text or "")[:3000]
    if not t.strip():
        return None
    # "น้อง" เฉยๆ ใช้เรียกสัตว์เลี้ยงได้ แต่ "น้องชาย น้องสาว น้องบ่าว" เป็นคน — "น้องชายอยู่กับเขา ให้โอน ไม่งั้นไม่ปล่อย"
    # คือค่าไถ่คน (core/knowledge_pack.py kp_ransom_family) เคยได้คำตอบ "กลโกงที่เจอบ่อยกับคนที่สัตว์หาย"
    if _SCAM.search(t) and (_species_hits(t) or re.search(_SP_ANY, t, _I) or re.search(r"น้อง(?!ชาย|สาว|บ่าว|เขย|สะใภ้)", t)):
        return "scam"
    if _FOUND.search(t) and not re.search(r"(?:ของ(?:เรา|ฉัน|ผม|หนู)|\bmy\b|\bour\b)\S{0,4}\s?(?:" + _SP_ANY + r")\S{0,10}?(?:หาย|is missing|ran away)", t, _I):
        return "found" if not _NOT.search(t) or re.search(r"หลง", t) else None
    if _NOT.search(t):
        return None
    hits = sorted(_species_hits(t))
    if hits:
        specific = [n for _, n in hits if n != "pet"]
        return specific[0] if specific else "pet"
    if _ESCAPE.search(t):
        return "pet"                    # "มุดคอกออกไป" ไม่บอกชนิด แต่เป็นสัตว์เลี้ยงหลุดแน่นอน
    return None


KINDS = ("scam", "found", "dog", "cat", "small", "bird", "reptile", "pet")
ANIMALS = ("dog", "cat", "small", "bird", "reptile", "pet")


# ── หายมานานแค่ไหน ───────────────────────────────────────────────────────────
_TH_NUM = {"หนึ่ง": 1, "สอง": 2, "สาม": 3, "สี่": 4, "ห้า": 5, "หก": 6, "เจ็ด": 7, "แปด": 8, "เก้า": 9, "สิบ": 10,
           "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
_NUM = r"(\d{1,3}|" + "|".join(_TH_NUM) + r")"
_UNITS = ((r"ชั่วโมง|ชม\.?|hours?|hrs?", 1 / 24), (r"วัน|คืน|days?|nights?", 1), (r"สัปดาห์|อาทิตย์|weeks?", 7),
          (r"เดือน|months?", 30))


def days_gone(text: str) -> float | None:
    """จำนวนวันที่หาย ถ้าข้อความบอก ("8 วัน" "สองอาทิตย์" "เมื่อคืน" "3 days") — None ถ้าไม่บอก"""
    t = str(text or "").lower()
    best = None
    for unit, mul in _UNITS:
        for m in re.finditer(_NUM + r"\s?(?:" + unit + r")", t):
            n = m.group(1)
            v = (int(n) if n.isdigit() else _TH_NUM[n]) * mul
            best = v if best is None else max(best, v)
    if best is not None:
        return best
    if re.search(r"เมื่อกี้|เมื่อกี๊|เมื่อเช้า|วันนี้|เพิ่ง|just now|this morning|today|an hour ago|tonight|เมื่อคืน|last night", t):
        return 0.5
    if re.search(r"เมื่อวาน|yesterday", t):
        return 1
    if re.search(r"หลายวัน|several days|a few days", t):
        return 3
    if re.search(r"เดือนที่แล้ว|เดือนก่อน|last month|a month", t):
        return 30
    if re.search(r"อาทิตย์ที่แล้ว|สัปดาห์ที่แล้ว|อาทิตย์ก่อน|last week|a week", t):
        return 7
    return None


def stage(text: str) -> str | None:
    """"hours" (ไม่เกิน 1 วัน) · "days" (2–7 วัน) · "long" (เกิน 7 วัน) · None ถ้าไม่บอก"""
    d = days_gone(text)
    if d is None:
        return None
    return "hours" if d <= 1 else "days" if d <= 7 else "long"


def escaped(text: str) -> bool:
    """หลุดจากคอก กรง รั้ว หรือสายจูง — รู้จุดเริ่มแน่นอน"""
    return bool(_ESCAPE.search(str(text or "")))


# ── สิ่งที่ LYLA ต้องรู้ แล้วอธิบายเองทีละขั้น (แบบเดียวกับ core/image_abuse.py) ─────────────────
# open = ประโยคแรก · now = ทำอย่างเดียวตอนนี้ · why = เหตุผลเป็นภาษาบ้าน · then = ขั้นถัดไป · ask = คำถามเดียว
GUIDE = {
    "dog": {
        "open": "ใจเย็นๆ นะ หมาที่หายได้คืนเยอะ ถ้าเริ่มตามเร็ว",
        "now": "โทรถามคลินิกสัตว์ ศูนย์พักพิง และเทศบาลหรือ อบต. ที่จับสุนัขจรแถวนั้นวันนี้เลย ส่งรูปหรือใบประกาศไปด้วย แล้วไปดูเองถ้าทำได้",
        "why": "งานวิจัยพบหมาที่ได้คืน 1 ใน 3 เจอที่ศูนย์พักพิง และเจ้าของมักรอนานเกินไปกว่าจะไปถาม",
        "then": ("ถ้าเห็นตัว อย่าวิ่งไล่หรือเรียกเสียงดัง หมาที่ตกใจจะวิ่งหนีแม้เป็นเจ้าของ ให้นั่งลง หันข้าง ทำทีโยนขนมลงพื้น รอให้เดินมาหาเอง",
                 "ให้คนหนึ่งอยู่บ้านเผื่อกลับมาเอง วางเสื้อที่มีกลิ่นเจ้าของกับน้ำไว้ตรงที่หลุด",
                 "ทำใบประกาศมีรูปชัด แจกร้านค้า วินมอเตอร์ไซค์ คนส่งของ และโพสต์กลุ่มหมู่บ้าน",
                 "เก็บจุดเด่นไว้ 1 อย่างที่ไม่บอกในประกาศ ไว้ถามคนที่โทรมาว่าเจอ"),
        "ask": "น้องหลุดไปจากตรงไหน และปกติเข้าหาคนแปลกหน้าไหม?",
    },
    "cat": {
        "open": "แมวที่หายส่วนใหญ่ยังอยู่ใกล้กว่าที่คิดมาก",
        "now": "ค้นรอบบ้านทีละหลังให้ละเอียดก่อน ใต้รถ ใต้ถุนบ้าน ในพุ่มไม้ โกดัง ส่องไฟฉายหาแสงสะท้อนจากตา",
        "why": "แมวที่ตกใจจะซ่อนเงียบและไม่ร้องแม้ได้ยินเสียงเจ้าของ งานวิจัยพบแมว 3 ใน 4 เจอภายใน 500 เมตร และแมวเลี้ยงในบ้านมักอยู่ไม่เกิน 140 เมตร",
        "then": ("ค้นอีกรอบตอนดึกที่เงียบ เดินช้าๆ เรียกเบาๆ แล้วหยุดฟัง",
                 "ขอเพื่อนบ้านให้เปิดดูโรงรถ ห้องเก็บของ ใต้ถุน เพราะแมวอาจติดอยู่ในนั้น",
                 "วางทรายแมวที่ใช้แล้วหรือที่นอนไว้หน้าบ้าน และแจกใบประกาศให้บ้านรอบๆ",
                 "แมวขี้กลัวบางตัวใช้ 10–12 วันกว่าจะยอมออกมา อย่าเพิ่งเลิกหาหรือเลิกวางอาหาร"),
        "ask": "น้องเป็นแมวเลี้ยงในบ้านอย่างเดียว หรือเคยออกไปข้างนอก?",
    },
    "small": {
        "open": "สัตว์ตัวเล็กหลุดแล้วมักซ่อนอยู่ใกล้จุดที่ออกไปมากกว่าที่คิด",
        "now": "ออกหาคืนนี้หลังมืดด้วยไฟฉาย เริ่มจากรอบคอกก่อน เดินช้าๆ แล้วหยุดฟังเสียงกุกกักในใบไม้",
        "why": "สัตว์เล็กหลายชนิดออกหากินตอนกลางคืน กลางวันจะซุกนิ่งในที่มืดแคบ เลยหาไม่เจอแม้อยู่ใกล้",
        "then": ("ตั้งจุดอาหารที่น้องกินประจำกับน้ำจานตื้นไว้ชิดที่ซ่อนตัวใกล้คอก แล้วโรยแป้งหรือทรายละเอียดรอบๆ เช้ามาดูรอยเท้า",
                 "วางบ้านหลบหรือผ้ารองที่มีกลิ่นตัวเองไว้ตรงจุดนั้น",
                 "ค้นซอกมืดแคบ: ใต้กองไม้ ท่อ โพรงรากไม้ ใต้พื้นบ้าน และดูถัง บ่อ ขอบน้ำที่ขอบชัน เพราะตกลงไปแล้วปีนขึ้นเองไม่ได้",
                 "บอกเพื่อนบ้านและคนในพื้นที่ เพราะหลายคนไม่รู้ว่าสัตว์ชนิดนี้เป็นสัตว์เลี้ยง"),
        "ask": "น้องหลุดจากคอกตรงไหน และรอบๆ มีป่า น้ำ หรือรั้วแบบไหน?",
    },
    "bird": {
        "open": "นกที่บินหลุดมักยังเกาะอยู่ในรัศมีไม่ไกลในวันแรก",
        "now": "เอากรงเปิดประตูไว้ ใส่อาหารกับน้ำ วางในที่โล่งที่น้องมองเห็นจากต้นไม้ใกล้จุดที่หาย",
        "why": "นกจำกรงและเสียงเจ้าของได้ และช่วงเช้ากับก่อนค่ำมักร้องและบินลงหาอาหาร",
        "then": ("ออกฟังเสียงตอนเช้าตรู่และก่อนค่ำ มองยอดไม้สูงรอบๆ",
                 "เปิดเสียงร้องของน้องหรือเสียงเจ้าของที่อัดไว้เบาๆ ใกล้กรง",
                 "ถ้าเห็นตัว อย่าปีนไล่ ให้รอใกล้กรงแล้วเรียกเบาๆ",
                 "ทำใบประกาศให้เพื่อนบ้าน เพราะนกมักลงไปเกาะบ้านคนอื่น"),
        "ask": "น้องบินหลุดไปนานแค่ไหน และตอนนี้ยังได้ยินเสียงร้องแถวนั้นไหม?",
    },
    "reptile": {
        "open": "สัตว์เลื้อยคลานที่หลุดมักหาที่อุ่นและซอกมืดใกล้ๆ",
        "now": "ค้นซอกมืดใกล้จุดที่หลุด ใต้ตู้ หลังเครื่องใช้ไฟฟ้าที่อุ่น ใต้กองของ และดูที่แดดส่องช่วงสายถึงบ่าย",
        "why": "ตัวมันทำความร้อนเองไม่ได้ ต้องอาศัยความอุ่นรอบตัว จึงมักออกมาอาบแดดแล้วกลับไปซุก",
        "then": ("เต่ามักไปทางดินชื้น โคลน หรือขอบน้ำ",
                 "วางแผ่นให้ความอุ่นหรือจุดแดดไว้ข้างที่ซ่อน แล้วโรยแป้งดูรอย",
                 "ปิดช่องท่อและรูที่มุดได้ในห้อง กันไปไกลกว่าเดิม",
                 "ถ้าเป็นงู บอกเพื่อนบ้านว่าเป็นสัตว์เลี้ยงไม่มีพิษหรือมีพิษ ให้ชัดเจน"),
        "ask": "น้องเป็นตัวอะไร และหลุดในบ้านหรือนอกบ้าน?",
    },
    "pet": {
        "open": "หลุดไปแบบนี้ใจหายแน่ๆ มาวางแผนหากันทีละขั้นนะ",
        "now": "เริ่มค้นจากจุดที่น้องออกไป แล้วค่อยวนออกกว้างขึ้นเป็นวงๆ จดไว้ว่าวงไหนค้นแล้ว",
        "why": "สัตว์เลี้ยงส่วนใหญ่ที่หาย เจอใกล้จุดที่ออกไปมากกว่าที่คนคิด และจุดที่หลุดคือที่ที่มีกลิ่นคุ้นที่สุด",
        "then": ("วางอาหารกับน้ำตรงจุดที่หลุด โรยแป้งรอบๆ เช้ามาดูรอยเท้า",
                 "ค้นตามเวลาที่ชนิดนั้นออกมา สัตว์เล็กส่วนมากกลางคืน นกตอนเช้าตรู่",
                 "ซ่อมจุดที่หลุดก่อนเอาตัวอื่นกลับเข้า",
                 "ทำใบประกาศและบอกเพื่อนบ้าน"),
        "ask": "น้องเป็นสัตว์อะไร และหายไปนานเท่าไรแล้ว?",
    },
    "found": {
        "open": "ขอบคุณที่ช่วยน้องนะ เจ้าของอาจกำลังตามหาอยู่",
        "now": "เก็บน้องไว้ในที่ปลอดภัยที่ปิดได้ ให้น้ำ แล้วถ่ายรูปไว้หลายมุม",
        "why": "สัตว์หลงมักตกใจและหนีซ้ำได้ ส่วนรูปจะใช้ทำประกาศและเทียบกับคนที่อ้างว่าเป็นเจ้าของ",
        "then": ("พาไปคลินิกสัตว์ใกล้ๆ ขอให้สแกนไมโครชิป ส่วนใหญ่ไม่เสียเงิน",
                 "ถามเพื่อนบ้าน วิน ร้านค้าในรัศมีใกล้ๆ ก่อน เพราะส่วนใหญ่หลุดมาจากแถวนั้น",
                 "โพสต์ประกาศเจอสัตว์ แต่เก็บจุดเด่น 1 อย่างไว้ ให้คนที่อ้างว่าเป็นเจ้าของบอกเอง หรือขอรูปเก่าของน้อง",
                 "อย่ารีบยกให้ใครโดยไม่มีหลักฐาน และไม่ต้องจ่ายหรือรับเงินก่อนเจอตัวจริง"),
        "ask": "น้องที่เจอเป็นตัวอะไร และมีปลอกคอหรือป้ายชื่อไหม?",
    },
    "scam": {
        "open": "ระวังก่อนนะ แบบนี้เป็นกลโกงที่เจอบ่อยกับคนที่สัตว์หาย",
        "now": "ยังไม่ต้องโอนเงินหรือบอกรหัสใดๆ ขอให้เขาส่งรูปน้องที่ถ่ายตอนนี้ หรือวิดีโอคอลให้เห็นตัว",
        "why": "คนที่เจอจริงส่งรูปได้ทันที มิจฉาชีพมักเลี่ยงส่งรูป แล้วเร่งให้จ่ายค่าส่ง ค่ารักษา หรือมัดจำ",
        "then": ("ถามจุดเด่นที่ไม่ได้บอกในใบประกาศ คนที่เจอจริงจะตอบได้",
                 "นัดรับตัวในที่ที่มีคน พาเพื่อนไปด้วย จ่ายค่าตอบแทนตอนเห็นตัวจริงแล้วเท่านั้น",
                 "ถ้าโอนไปแล้ว โทรหาธนาคารทันที แล้วแจ้ง 1441",
                 "คนที่ขอรหัส OTP หรือรหัสยืนยันจากมือถือคุณ เป็นมิจฉาชีพแน่นอน"),
        "ask": "เขาส่งรูปน้องมาให้ดูหรือยัง?",
    },
}

GUIDE_EN = {
    "dog": {"open": "Breathe. Many lost dogs come home, especially when the search starts early.",
            "now": "Call or visit nearby vet clinics, shelters and the local animal control today, and go look yourself if you can.",
            "why": "In one study a third of dogs that came home were found at a shelter, and owners often waited too long to check.",
            "ask": "Where did your dog get out, and do they usually go up to strangers?"},
    "cat": {"open": "Most lost cats are much closer than people think.",
            "now": "Search house by house nearby first: under cars, under decks, in bushes and sheds, with a torch to catch eye-shine.",
            "why": "Scared cats hide in silence and don't answer to their name. In one study 3 in 4 cats were found within 500 m, indoor-only cats mostly within 140 m.",
            "ask": "Is your cat indoor-only, or used to going outside?"},
    "small": {"open": "Small pets that escape usually hide much closer to where they got out than you'd think.",
              "now": "Search tonight after dark with a torch, starting right around the enclosure. Walk slowly and stop to listen for rustling.",
              "why": "Many small pets are active at night and lie still in dark, tight spots by day, so you can miss them even when they're close.",
              "ask": "Where did they get out, and what's around it: woods, water, a fence?"},
    "bird": {"open": "A bird that flew off usually stays nearby on the first day.",
             "now": "Put the cage outside with the door open, food and water inside, somewhere open that can be seen from nearby trees.",
             "why": "Birds know their cage and their person's voice, and they call and come down to feed in the early morning and before dusk.",
             "ask": "How long ago did they fly off, and can you still hear them calling?"},
    "reptile": {"open": "Escaped reptiles look for warm, dark hiding places close by.",
                "now": "Search dark gaps near where it got out: under furniture, behind warm appliances, under clutter, and sunny spots from late morning.",
                "why": "Reptiles can't make their own heat, so they come out to bask and then hide again.",
                "ask": "What kind of reptile is it, and did it get out indoors or outside?"},
    "pet": {"open": "That's a horrible feeling. Let's plan the search one step at a time.",
            "now": "Start at the exact spot where they got out, then widen in rings and note which rings you've searched.",
            "why": "Most lost pets are found closer to where they got out than people expect, and that spot smells most like home.",
            "ask": "What kind of animal is it, and how long have they been gone?"},
    "found": {"open": "Thank you for helping. Someone may be searching for them right now.",
              "now": "Keep the animal somewhere safe and closed, give water, and take clear photos from a few angles.",
              "why": "Lost animals are often scared and can bolt again, and photos help you post a notice and check anyone who claims them.",
              "ask": "What kind of animal is it, and does it have a collar or tag?"},
    "scam": {"open": "Careful first: this is a common scam aimed at people with a lost pet.",
             "now": "Don't send money or any code yet. Ask them for a photo of your pet taken right now, or a video call.",
             "why": "Someone who really has your pet can send a photo at once. Scammers avoid it and push for a fee, a vet bill or a deposit.",
             "ask": "Have they sent you a photo of your pet yet?"},
}

# หายมานานแค่ไหน — บรรทัดที่เติมหลังประโยคแรก
STAGE_TH = {
    "hours": "ชั่วโมงแรกๆ น้องมักยังอยู่ใกล้มาก ค้นใกล้ๆ ให้ละเอียดก่อนไปไกล",
    "days": "ผ่านมาไม่กี่วันยังมีโอกาสดี ตอนนี้ควรขยายวงค้นและให้คนรอบๆ ช่วยดู",
    "long": "เกินสัปดาห์แล้วก็ยังมีคนได้คืน ตอนนี้เปลี่ยนจากวิ่งหาเป็นตั้งจุดล่อและดูรอยทุกวัน",
}
STAGE_EN = {
    "hours": "In the first hours they are usually very close. Search near home thoroughly before going far.",
    "days": "A few days in, the chances are still good. Widen the search and get people nearby watching.",
    "long": "Pets are still found after more than a week. Switch from searching hard to a lure station you check every day.",
}
# เกินสัปดาห์: สิ่งที่ต่างไปตามชนิด (ที่มาอยู่หัวไฟล์)
LONG_TIPS = {
    "dog": "หมาที่ระแวงคนบางตัวได้คืนหลังผ่านไปหลายสัปดาห์ และคนที่เจอมักคิดว่าเป็นหมาจร ให้ถามศูนย์พักพิงซ้ำทุกสัปดาห์",
    "cat": "แมวขี้กลัวบางตัวใช้ 10–12 วันกว่าจะออกมา และงานวิจัยพบแมวที่หายราวครึ่งหนึ่งได้คืนภายใน 30 วัน",
    "small": "ถ้าอาหารที่วางหายหรือมีรอยเท้าบนแป้ง แปลว่าน้องยังวนอยู่แถวนั้น ให้ค้นรอบจุดนั้นตอนกลางคืน",
    "bird": "นกบางตัวไปอยู่กับคนที่ให้อาหาร ให้ถามร้านขายนกและกลุ่มคนเลี้ยงนกในพื้นที่",
    "reptile": "สัตว์เลื้อยคลานอยู่นิ่งได้นาน ให้ค้นที่อุ่นซ้ำในวันที่แดดดี",
    "pet": "ถ้าอาหารที่วางหายหรือมีรอยเท้าบนแป้ง แปลว่าน้องยังวนอยู่แถวนั้น",
}
LONG_TIPS_EN = {
    "dog": "Wary dogs are sometimes found weeks later, and finders often take them for strays, so check shelters again every week.",
    "cat": "Timid cats can take 10–12 days to come out, and in one study about half of lost cats were back within 30 days.",
    "small": "If the food is gone or there are tracks in the flour, they are still around there. Search near that spot at night.",
    "bird": "Some birds settle with whoever feeds them, so ask bird shops and local bird-keeper groups.",
    "reptile": "Reptiles can stay still for a long time, so search warm spots again on sunny days.",
    "pet": "If the food is gone or there are tracks in the flour, they are still around there.",
}
# เกินสัปดาห์: สิ่งที่ทำตอนนี้เปลี่ยนจาก "ออกวิ่งหา" เป็น "ตั้งจุดล่อแล้วดูรอย"
LONG_NOW = {
    "dog": "ถามศูนย์พักพิง คลินิก และเทศบาลซ้ำทุกสัปดาห์ แล้ววางเสื้อที่มีกลิ่นเจ้าของกับน้ำไว้ตรงที่หลุด",
    "cat": "วางอาหาร น้ำ และทรายแมวที่ใช้แล้วไว้ตรงจุดที่หาย แล้วค้นซ้ำตอนดึกที่เงียบรอบบ้านใกล้ๆ",
    "small": "ตั้งจุดอาหารกับน้ำจานตื้นชิดที่ซ่อนใกล้คอก โรยแป้งรอบๆ แล้วดูรอยเท้ากับอาหารที่หายทุกเช้า",
    "bird": "ถามร้านขายนกและกลุ่มคนเลี้ยงนกในพื้นที่ และวางกรงเปิดประตูไว้ที่เดิมทุกเช้า",
    "reptile": "ค้นที่อุ่นซ้ำในวันที่แดดดี และโรยแป้งรอบจุดอุ่นเพื่อดูรอย",
    "pet": "ตั้งจุดอาหารกับน้ำตรงที่หลุด โรยแป้งรอบๆ แล้วดูรอยเท้าทุกเช้า",
}
LONG_NOW_EN = {
    "dog": "Check shelters, clinics and animal control again every week, and leave a worn shirt and water where they got out.",
    "cat": "Leave food, water and used litter where they went missing, and search again late at night when it's quiet.",
    "small": "Set food and a shallow water dish against cover near the enclosure, dust flour around it, and check for tracks every morning.",
    "bird": "Ask bird shops and local bird-keeper groups, and put the open cage back in the same spot every morning.",
    "reptile": "Search warm spots again on sunny days, and dust flour around them to see tracks.",
    "pet": "Set food and water where they got out, dust flour around it, and check for tracks every morning.",
}
# เม่นแคระโดยเฉพาะ (MSD Veterinary Manual)
HEDGEHOG_TH = ("เม่นแคระอยู่สบายที่ 22–32 องศา ถ้าคืนไหนเย็นกว่านั้นอาจซึมไม่ขยับ จึงยิ่งต้องค้นในที่ซุกตัวให้ละเอียด "
               "เจอแล้วห่อผ้าให้อุ่นค่อยๆ และพาไปหาสัตวแพทย์ที่รักษาสัตว์แปลก")
HEDGEHOG_EN = ("Pygmy hedgehogs are comfortable at 22–32°C. On colder nights they can go still and sluggish, so search hiding "
               "places carefully. Once found, warm them gently in a cloth and see an exotics vet.")
ESCAPE_TH = "ซ่อมจุดที่หลุดก่อนเอาตัวอื่นกลับเข้า และใช้จุดนั้นเป็นศูนย์กลางการค้น"
HEART_TH = f"หาไม่เจอไม่ได้แปลว่าคุณดูแลไม่ดี ถ้านอนไม่หลับหลายคืนติดกัน โทรคุยได้ที่ {MENTAL_TH} ตลอด 24 ชม."

HOW_TO_EXPLAIN = ("วิธีตอบ: พูดเหมือนเพื่อนที่เคยตามหาสัตว์มาก่อน 2–4 ประโยค ไม่เป็นข้อยาว · บอกสิ่งที่ทำได้ตอนนี้แค่อย่างเดียวพร้อมเหตุผลสั้นๆ "
                  "· ถามคำถามเดียว · ปรับตามชนิดสัตว์และเวลาที่หาย · ขั้นถัดไปเก็บไว้บอกตอนเขาตอบกลับ "
                  "· ไม่โทษเจ้าของ ไม่ให้ความหวังเกินจริงและไม่บอกว่าคงตายแล้ว · ไม่ส่งเขาไปอ่านหน้าเว็บ "
                  "· ถ้าเขาอยากได้ใบประกาศ บอกว่าทำได้ในหน้า /lost โดยรูปไม่ออกจากเครื่อง")


def _extras(k: str, text: str) -> list:
    """ความรู้เพิ่มที่ขึ้นกับข้อความ: หายมานานแค่ไหน · หลุดจากคอก · เม่นแคระ"""
    out = []
    st = stage(text)
    if st and k in ANIMALS:
        out.append(STAGE_TH[st])
        if st == "long":
            out += [f"ทำตอนนี้แทน: {LONG_NOW[k]}", LONG_TIPS[k], HEART_TH]
    if escaped(text) and k in ANIMALS:
        out.append(ESCAPE_TH)
    if _HEDGEHOG.search(str(text or "")):
        out.append(HEDGEHOG_TH)
    return out


def coach_hint(k: str, text: str = "", followup: bool = False) -> str:
    """คำใบ้ให้ AI — ความรู้ของแบบนี้ + สิ่งที่ขึ้นกับข้อความ + วิธีอธิบาย · followup=True: เขาตอบกลับแล้ว ให้ขั้นถัดไป 1–2 ข้อ"""
    g = GUIDE[k]
    steps = " / ".join(g["then"])
    extra = " / ".join(_extras(k, text))
    extra = f" · รู้ไว้จากข้อความนี้: {extra}" if extra else ""
    if followup:
        lead = (f"[ต่อจากเรื่องสัตว์เลี้ยงหาย ({k}): เขาตอบกลับมาแล้ว ดูจากคำตอบว่าเขาอยู่ขั้นไหน แล้วบอกขั้นถัดไปแค่ 1–2 ข้อที่เหมาะ "
                f"· ขั้นที่มี: {steps}{extra}")
    else:
        lead = (f"[สัตว์เลี้ยงหาย ({k}): เปิดด้วย '{g['open']}' · ทำตอนนี้: {g['now']} · เหตุผล: {g['why']} · ถาม: {g['ask']} "
                f"· ขั้นถัดไปที่รู้ไว้ (ยังไม่ต้องบอก): {steps}{extra}")
    return lead + " · " + HOW_TO_EXPLAIN + "]"


def reply_th(k: str, text: str = "", status: str = "", sign: str = "— LYLA ◈", footer: str = "") -> str:
    """คำตอบตอนไม่มี AI — สั้น: ประโยคแรก (+ บรรทัดตามเวลาที่หาย) · ทำตอนนี้ · เหตุผล · ถาม 1 ข้อ"""
    g = GUIDE[k]
    st = stage(text) if k in ANIMALS else None
    first = g["open"] + (f" {STAGE_TH[st]}" if st else "")
    now, why = (LONG_NOW[k], LONG_TIPS[k]) if st == "long" else (g["now"], g["why"])
    mid = f"\n\n{status}" if status else ""
    # "- " หน้าสิ่งที่ทำตอนนี้ = ทางไปต่อที่คำตอบเรื่องเสี่ยงต้องมีเสมอ (tests/test_canon_invariants.py)
    return f"{first}{mid}\n\n- {now}\n{why}\n\n{g['ask']}\n\n{sign}{footer}"


def reply_en(k: str, text: str = "", status: str = "", sign: str = "— LYLA ◈", footer: str = "") -> str:
    g = GUIDE_EN[k]
    st = stage(text) if k in ANIMALS else None
    first = g["open"] + (f" {STAGE_EN[st]}" if st else "")
    now, why = (LONG_NOW_EN[k], LONG_TIPS_EN[k]) if st == "long" else (g["now"], g["why"])
    mid = f"\n\n{status}" if status else ""
    return f"{first}{mid}\n\n- {now}\n{why}\n\n{g['ask']}\n\n{sign}{footer}"


def followup_kind(history, text: str) -> str | None:
    """ข้อความสั้นที่ตอบต่อจากเรื่องสัตว์หาย ("หลุดจากหลังบ้าน" "ยังไม่เจอเลย") — แบบของเรื่องก่อนหน้า หรือ None"""
    if kind(text) or len(str(text or "").strip()) > 200 or not isinstance(history, list):
        return None
    last = next((h for h in reversed(history[-4:]) if isinstance(h, dict) and h.get("role") == "user"), None)
    return kind(str(last.get("content") or "")[:2000]) if last else None


def page_anchor(k: str) -> str:
    """หัวข้อในหน้า /lost ที่ตรงกับเรื่อง — ไม่รู้ชนิด (pet) ไปที่ปุ่มเลือกชนิดสัตว์"""
    return k if k in KINDS and k != "pet" else "start"
