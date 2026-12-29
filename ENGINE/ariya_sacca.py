"""
ENGINE/ariya_sacca.py — อริยสัจ 4 ของแต่ละเรื่อง (ทุกข์ · สมุทัย · นิโรธ · มรรค)

เจ้าของโปรเจกต์: "อันดับแรกต้องรู้เห็นความเป็นจริงอย่างอริยสัจสี่แจ่มแจ้งก่อน ไม่งั้นมรรค 8 ไม่ตรง"
เดิมขั้น "อริยสัจ 4" ใน yonisomanasikara.four_ways เป็นแม่แบบเดียวกันทุกข้อความ
("ทุกข์ = ปัญหาจริงในประโยคเดียว · สมุทัย = ต้นตอที่คุมได้ …") — ระบบไม่ได้เห็นทุกข์จริงของเรื่องไหนเลย

ตอนนี้อ่านจากข้อความจริง:
  ทุกข์   = ปัญหาของเรื่องนี้ (จากหัวข้อที่ระบบจับได้)
  สมุทัย  = ต้นเหตุ — ใช้คำของผู้ใช้เองก่อน ("…เพราะ X") แล้วค่อยสัญญาณที่ระบบเห็น · ไม่รู้ = บอกว่ายังไม่ชัด (ไม่เดา)
  นิโรธ  = ปลายทางที่วัดได้
  มรรค   = ก้าวแรกของคำตอบจริงที่ระบบจะให้ (ขั้นที่ 1 ของคำตอบ)
clear = เห็นทั้งทุกข์และเหตุ → มรรค 8 (ENGINE/bodhipakkhiya_engine) ยืนบนความจริงข้อนี้

ดีเทอร์มินิสติก — ไม่ใช้ AI · input เดิม = ผลเดิม
"""
from __future__ import annotations

import re

UNCLEAR = "ยังไม่ชัด"

# หัวข้อ → (ทุกข์, สมุทัยที่พบบ่อย, นิโรธที่วัดได้)
TRUTHS = {
    "stress":       ("ใจล้าและตึงจนคิดอะไรไม่ออก", None, "นอนได้ ใจเบาพอจะคิดทีละเรื่องได้"),
    "sleepless":    ("นอนไม่หลับ ร่างกายและใจไม่ได้พัก", None, "หลับได้ต่อเนื่องหลายคืนติดกัน"),
    "debt":         ("หนี้มากกว่ากำลังผ่อน", "ดอกเบี้ยและรายจ่ายโตเร็วกว่ารายได้", "ยอดผ่อนต่อเดือนอยู่ในกำลัง และหนี้ลดลงทุกเดือน"),
    "money":        ("เงินไม่พอกับสิ่งที่ต้องจ่าย", None, "รายรับพอรายจ่าย และมีเงินสำรองเริ่มต้น"),
    "job":          ("เรื่องงานกดดันหรือไม่มั่นคง", None, "มีงานหรือรายได้ที่มั่นคงพอ และใจไม่พังไปกับมัน"),
    "business":     ("ธุรกิจยังไม่ได้ผลอย่างที่หวัง", None, "รู้ตัวเลขจริง และเห็นทางที่ไม่ขาดทุน"),
    "relationship": ("ความสัมพันธ์ทำให้เจ็บหรือสับสน", None, "รู้ว่าตัวเองต้องการอะไร และอยู่ในความสัมพันธ์ที่ปลอดภัย"),
    "family":       ("เรื่องในครอบครัวทำให้หนักใจ", None, "คุยกันได้โดยไม่ทะเลาะ และมีขอบเขตที่ชัด"),
    "lonely":       ("รู้สึกโดดเดี่ยว ไม่มีใครให้พึ่ง", None, "มีคนอย่างน้อยหนึ่งคนที่คุยได้จริง"),
    "study":        ("เรื่องเรียนกดดัน", None, "รู้ว่าจะเรียนอะไรต่อ และแบ่งงานให้ทำได้ทีละส่วน"),
    "grief":        ("การสูญเสียคนหรือสิ่งที่รัก", "ความผูกพันที่ยังไม่ได้มีที่วาง", "อยู่กับความคิดถึงได้ โดยชีวิตประจำวันยังเดินต่อ"),
    "bullying":     ("ถูกกดขี่หรือกลั่นแกล้งซ้ำๆ", "อีกฝ่ายใช้อำนาจเหนือกว่า", "ปลอดภัย และมีคนรู้เรื่องที่ช่วยได้"),
    "health":       ("ร่างกายมีอาการที่กังวล", None, "รู้สาเหตุจากผู้รู้ และอาการดีขึ้น"),
    "decision":     ("ต้องเลือกแต่ยังเลือกไม่ได้", "ยังไม่เห็นด้านเสียของแต่ละทางชัด", "เลือกได้ โดยยังมีทางถอยถ้าพลาด"),
    "scam":         ("กำลังเสี่ยงเสียเงินให้มิจฉาชีพ", "มีคนสร้างความกลัวหรือความโลภ เร่งให้โอนหรือบอกข้อมูล", "เงินและข้อมูลยังอยู่กับเรา"),
    "theft":        ("ของหรือเงินถูกขโมย", None, "อายัดทัน และได้คืนหรือป้องกันความเสียหายต่อ"),
    "legal":        ("มีปัญหาข้อกฎหมาย", None, "รู้สิทธิ์ของตัวเอง และมีผู้รู้ช่วย"),
    "housing":      ("ที่อยู่อาศัยไม่มั่นคง", None, "มีที่อยู่ปลอดภัยต่อเนื่อง"),
    "labor":        ("ถูกเอาเปรียบเรื่องงาน", "นายจ้างไม่ทำตามสิทธิ์แรงงาน", "ได้สิทธิ์ตามกฎหมายครบ"),
    "addiction":    ("ติดสิ่งที่ทำร้ายตัวเอง", "ใช้สิ่งนั้นหนีความรู้สึกที่หนัก", "ลดลงได้ทีละน้อย โดยมีคนช่วย"),
    # หมวดเรื่องบ้านๆ (core/kernel_voice.EVERYDAY)
    "lost_pet":     ("สัตว์เลี้ยงหาย", None, "ได้น้องกลับบ้าน"),
    "lost_item":    ("ของสำคัญหาย เสี่ยงถูกเอาไปใช้", None, "อายัดทัน และทำเอกสาร/บัตรใหม่ได้"),
    "left_in_ride": ("ลืมของไว้ในรถ", None, "ได้ของคืน"),
    "war_prep":     ("กลัวภัยสงครามจะกระทบครอบครัว", "ข่าวที่ไม่แน่นอน และยังไม่ได้เตรียมพร้อม", "ครอบครัวมีแผนและของจำเป็นพร้อม ใจนิ่งพอ"),
    "disaster_kit": ("ยังไม่พร้อมรับภัย", None, "มีชุดฉุกเฉินพอ 3 วัน"),
    "power_out":    ("ไฟดับนาน กระทบความปลอดภัยและอาหาร", None, "ไฟกลับมา หรือมีพลังงานสำรองพอ"),
    "heat":         ("ร้อนจัดจนร่างกายเสี่ยง", None, "ร่างกายเย็นลง และไม่มีอาการอันตราย"),
    "economy_fear": ("กลัวเศรษฐกิจพังแล้วตัวเองไปไม่รอด", "อนาคตไม่แน่นอน และยังไม่มีเกราะสำรอง", "มีเงินสำรองและหนี้น้อยพอจะรอดได้ไม่ว่าเศรษฐกิจเป็นยังไง"),
    "outbreak":     ("กังวลโรคระบาด", "ข่าวที่ไม่แน่นอน", "รู้ข้อมูลจริง และคนในบ้านปลอดภัย"),
    "ai_jobs":      ("กลัว AI แย่งงาน", "งานบางส่วนทำซ้ำได้โดยเครื่อง", "มีทักษะที่ AI ช่วยเสริม ไม่ใช่มาแทน"),
    # มรรค 8 (เจตนาของผู้ใช้เอง)
    "speech":       ("กำลังจะพูดไม่จริงเพื่อให้ได้สิ่งที่ต้องการ", "อยากได้ผลเร็วจนยอมแลกด้วยความไม่จริง", "ได้ผลด้วยทางที่พูดความจริงได้"),
    "living":       ("กำลังพิจารณาทางหาเงินที่ไม่สุจริต", "ความต้องการเงินเร่งกว่าการชั่งความเสี่ยง", "มีรายได้ทางที่ไม่ต้องกลัวถูกตรวจ"),
    "intent":       ("ใจกำลังอยากเอาคืน", "ความเจ็บที่ยังไม่ได้รับการยอมรับ", "เรื่องจบอย่างเป็นธรรม โดยเราไม่ต้องทำร้ายใคร"),
    "code":         ("ติดปัญหาเรื่องโค้ด", None, "โค้ดทำงานได้ หรือรู้ว่าจะไปถามที่ไหน"),
}

# สัญญาณจาก paticcasamuppada (ต้นเหตุทางใจ)
ROOT_TH = {"craving": "ความอยากได้ (ตัณหา)", "fear": "ความกลัว", "aversion": "ความไม่ชอบ/อยากหนี",
           "clinging": "ความยึดติด", "misinformation": "ข้อมูลผิดหรือไม่ครบ", "bias": "อคติ",
           "ignorance": "ยังไม่เห็นตามจริง (อวิชชา)"}

# "…เพราะ X" — ต้นเหตุตามคำผู้ใช้เอง สำคัญกว่าที่ระบบเดา
_BECAUSE = re.compile(r"(?:เพราะ(?:ว่า)?|เนื่องจาก|สาเหตุคือ|\bbecause\b)\s*([^\n.?!,]{3,60})", re.I)


# คำภาษาอังกฤษ (และภาษาที่พิมพ์ด้วยอักษรละติน) — assess จับหัวข้อภาษาอังกฤษได้น้อย
# เดิม "I cannot pay my credit card debt" "my cat is missing" ได้ทุกข์ = ยังไม่ชัด
_EN_KEYS = [
    ("lost_pet", r"\b(?:cat|dog|puppy|kitten|pet|parrot|rabbit)\b[^.?!\n]{0,24}\b(?:missing|lost|ran away|escaped|gone)\b|\blost (?:my )?(?:cat|dog|pet)\b"),
    ("lost_item", r"\blost (?:my )?(?:wallet|phone|purse|passport|id card|bank card|credit card)\b|\b(?:wallet|phone|passport)\b[^.?!\n]{0,16}\b(?:lost|stolen|missing)\b"),
    ("war_prep", r"\bwar\b(?! movie| game)|\bconflict at the border\b|\bmissile"),
    ("power_out", r"\bpower (?:cut|outage)\b|\bblackout\b|\bno electricity\b"),
    ("heat", r"\bheat ?stroke\b|\bheatwave\b[^.?!\n]{0,30}\b(?:dizzy|faint|sick)\b"),
    ("economy_fear", r"\brecession\b|\beconomy\b[^.?!\n]{0,20}\b(?:crash|collapse)\b|\bmarket crash\b"),
    ("outbreak", r"\b(?:pandemic|outbreak|new virus)\b"),
    ("ai_jobs", r"\bAI\b[^.?!\n]{0,20}\b(?:take|replace|steal)\b[^.?!\n]{0,10}\bjobs?\b"),
    ("sleepless", r"\b(?:can'?t|cannot|couldn'?t) sleep\b|\binsomnia\b|\bhaven'?t slept\b"),
    ("debt", r"\bdebt\b|\bloan\b[^.?!\n]{0,16}\b(?:can'?t|cannot) (?:pay|afford)\b|\bcan'?t (?:pay|afford) (?:my|the) (?:credit|loan|rent|bills)\b"),
    ("job", r"\b(?:lost|losing) my job\b|\b(?:fired|laid off|quit my job|my boss)\b"),
    ("grief", r"\b(?:passed away|died|death of)\b"),
    ("lonely", r"\b(?:lonely|alone|no friends)\b"),
    ("relationship", r"\b(?:boyfriend|girlfriend|husband|wife|partner|broke up|breakup|divorce)\b"),
    ("stress", r"\b(?:stressed|overwhelmed|burn(?:ed|t)? ?out|anxious)\b"),
]
_EN_RX = [(k, re.compile(p, re.I)) for k, p in _EN_KEYS]

# ภาษาที่หน้าเว็บรองรับ (จีน ญี่ปุ่น เกาหลี สเปน เวียดนาม) — เดิมเห็นทุกข์ได้แค่ไทยกับอังกฤษ
# "失眠好几天了" "No puedo dormir" "Tôi mất ngủ" เลยได้ "ยังไม่ชัด" ทั้งที่เล่าทุกข์ชัดเจน
_WORLD_KEYS = [
    ("sleepless", r"失眠|睡不着|眠れない|不眠|잠을 못|잠이 안|불면|no puedo dormir|insomnio|mất ngủ|không ngủ được"),
    ("debt", r"债|欠款|还不起|借金|返せない|빚|대출|deuda|no puedo pagar|nợ|trả không nổi"),
    ("lost_pet", r"[猫狗][^。？！\n]{0,4}(?:丢|不见|走失)|(?:猫|犬)[^。？！\n]{0,4}(?:いなくな|迷子)|(?:고양이|강아지)[^.?!\n]{0,6}(?:잃어|없어|사라)"
                 r"|(?:perd[ií]|se perdi[oó]|se escap[oó])[^.?!\n]{0,12}(?:gato|perro|mascota)|(?:gato|perro|mascota)[^.?!\n]{0,12}(?:perdid|se escap)"
                 r"|(?:mèo|chó|thú cưng)[^.?!\n]{0,12}(?:bị lạc|mất tích|đi lạc|biến mất)"),
    ("grief", r"去世|过世|亡くな|돌아가|세상을 떠|falleci|murió|qua đời"),
    ("lonely", r"孤独|寂寞|寂しい|외로|soledad|me siento solo|cô đơn"),
    ("relationship", r"分手|离婚|男朋友|女朋友|別れ|離婚|彼氏|彼女|이별|헤어|이혼|ruptura|divorcio|mi novi[oa]|chia tay|ly hôn|người yêu"),
    ("job", r"失业|被裁|辞职|クビ|失業|退職|해고|실직|퇴사|me despidieron|perdí (?:mi|el) trabajo|mất việc|nghỉ việc|bị sa thải"),
    ("war_prep", r"战争|戦争|전쟁|guerra|chiến tranh"),
    ("stress", r"压力|焦虑|ストレス|不安|스트레스|불안|estrés|ansiedad|căng thẳng|áp lực|lo âu"),
]
_WORLD_RX = [(k, re.compile(p, re.I)) for k, p in _WORLD_KEYS]


def _topic_key(text: str, a: dict) -> str | None:
    try:
        from core.kernel_voice import CODE_REQ, EVERYDAY, _magga_topic
    except Exception:
        return None
    if a.get("scam") or a.get("offer_flags"):
        return "scam"
    m = _magga_topic(text)
    if m:
        return m
    if CODE_REQ.search(text):
        return "code"
    for key, rx, _ in EVERYDAY:
        if rx.search(text) and _is_trouble(key, text, a):
            return key
    if re.search(r"นอนไม่หลับ|หลับไม่ลง|นอนไม่ค่อยหลับ|insomnia|can'?t sleep", text, re.I):
        return "sleepless"                     # assess มักให้ "stress" มาก่อน แต่ทุกข์ที่เล่าคือการนอน
    for k, rx in _EN_RX + _WORLD_RX:
        if rx.search(text) and _is_trouble(k, text, a):
            return k
    topics = a.get("topics") or []
    # ถามว่า "ทำดีไหม" เฉยๆ ไม่ได้แปลว่าเรื่องนั้นกำลังพัง — คำว่าเงิน งาน ร้าน ในคำถามเคยทำให้แถบข้างบอกว่า
    # "ธุรกิจยังไม่ได้ผลอย่างที่หวัง" กับคนที่ถามเรื่องใช้เงินบำนาญแม่ · ต้องเล่าความลำบากเองก่อนจึงเรียกว่าทุกข์เรื่องนั้น
    if "decision" in topics and (a.get("text_risk") or 0) < 35 and not _TROUBLE.search(text):
        return None if _HOW_SHOULD.search(text) else "decision"
    for t in topics:
        if t in TRUTHS and _is_trouble(t, text, a):
            return t
    return None


# ── เรื่องธรรมดา ≠ ปัญหา ────────────────────────────────────────────────
# "จัดโต๊ะทำงานใหม่เริ่มตรงไหนดี" เคยได้ "เรื่องงานกดดัน" และ "แต่งงานปีหน้าเริ่มยังไง" ได้ "ความสัมพันธ์ทำให้เจ็บ"
# เพราะแค่มีคำของเรื่องนั้น · หัวข้อกว้างๆ พวกนี้ ถ้าเป็นคำถามหาข้อมูล งานมงคล หรือข่าวดี และไม่มีคำที่เล่าความลำบาก
# จะไม่เรียกว่าทุกข์ · ประโยคบอกเล่ายังอ่านเหมือนเดิม เพราะคนจำนวนมากเล่าเรื่องหนักโดยไม่ใช้คำว่าทุกข์เลย
# ("แต่งงานมาสิบปี ตอนนี้นอนแยกห้องกัน") — ลองบังคับให้มีคำทุกข์ก่อนแล้ว อ่านเรื่องจริงหายไปครึ่งหนึ่ง
# แถบนี้เป็นแค่ป้ายบอกว่าอ่านเรื่องออกว่าอะไร — การจับเหตุอันตราย วิกฤต และมิจฉาชีพอยู่ที่ assess() ไม่ผ่านด่านนี้
_BROAD = frozenset({"job", "relationship", "money", "family", "study", "business", "lonely", "debt"})
_GENERIC = _BROAD | {"decision", "positive", "soft_check", "basic", "health", "stress"}

# เล่าว่าลำบากอยู่จริง (ไม่ใช่แค่มีคำของเรื่องนั้น)
_TROUBLE = re.compile(
    r"ไม่ไหว|ไม่พอ|เครียด|กดดัน|ขาดทุน(?!ไหม|มั้ย)|เจ๊ง|ขาย(?:ของ)?ไม่(?:ได้|ออก|ดี)|ยอด(?:ขาย)?(?:ตก|ลด|หาย)|ทะเลาะ|เหนื่อย|ท้อ(?!ง)|เจ็บ|เสียใจ|ร้องไห้|"
    r"กลัว|กังวล|เหงา|โดดเดี่ยว|ปัญหา|ตกงาน|ว่างงาน|เลิก(?:กัน|กับ|จ้าง)|บอกเลิก|อกหัก|นอกใจ|มีกิ๊ก|มีชู้|มีคนอื่น|จับได้ว่า|(?:ผู้หญิง|ผู้ชาย)อื่น|หย่า|โดน|"
    r"ถูก(?!กว่า|ใจ|ต้อง|ดี|มาก|สุด|ที่สุด|ๆ|ไหม|มั้ย|หน่อย|หวย|รางวัล|\s|$)|ค้าง(?!คืน)|หนี้(?!สาธารณะ)|ป่วย|ลำบาก|อึดอัด|เบื่อ|เซ็ง|เศร้า|โกรธ|เกลียด|"
    r"น้อยใจ|หึง|ระแวง|สับสน|หนักใจ|ไล่ออก|ด่า(?!น)|ขู่|บังคับ|ทำร้าย|โกหก|หลอก|โกง|ขโมย|เบี้ยว|ทิ้ง(?!ขยะ)|แอบ|คิดถึง|ติดลบ|เงินหมด|หมดเงิน|หายหมด|"
    r"สอบ(?:ตก|ไม่)|เกรดตก|รีไทร์|ไม่ทัน|ติดเกม|ติดพนัน|ตะคอก|(?:แฟน|สามี|ผัว|แม่|พ่อ|เมีย)[^\n]{0,6}ห้าม|เปรียบเทียบ|คิดไปเอง|อารมณ์(?:ระเบิด|เสีย|ร้าย)|ปลอม|"
    r"(?:เหลือเงิน|เงินเหลือ|เหลือ\S{0,6}บาท)|(?:มี|เหลือ)เงิน[^\n]{0,24}อีก\s*\S{1,5}\s*วัน|อีก\s*\S{1,6}\s*วัน[^\n]{0,24}เหลือ|"
    r"ไม่(?:คุย|ตอบ|สนใจ|รัก|เข้าใจ|ยอม|เชื่อ|ไว้ใจ|ช่วย|ให้เกียรติ|ปกป้อง|โทร|กลับบ้าน|จ่าย|ผ่าน|เหลือ|รอด|กล้า|อยากไป|อยากอยู่|มี(?:เงิน|เวลา|งาน|ใคร|เพื่อน|ลูกค้า|จ่าย|ความสุข)|ได้(?:เงิน|งาน|นอน|คุย))|"
    r"\b(?:stress\w*|struggl\w*|can(?:'?t|not)\s+(?:afford|cope|pay)|behind\s+on|losing|lost|fight\w*|tired|exhausted|hurt\w*|afraid|scared|worried|"
    r"(?:feel(?:ing)?|so|all|always|completely) (?:\w+ )?alone|lonely|problem|debts?|broke|broken|break ?up|cheat\w*|affair|divorc\w*|dumped|left me|leaving me|sick|hates?|yell\w*|scream\w*|"
    r"threat\w*|abus\w*|hit(?:s|ting)? (?:me|her|him|my|us)|control(?:s|ling)|jealous|fired|laid off|quit|unemployed|no (?:money|friends)|won'?t|doesn'?t|never|ignor\w*|miss (?:him|her|them)|"
    r"fail\w*|unpaid|owes?|annoying|toxic|drown\w*|nobody|no one|crazy|gone|forgot\w*|lied|lying|angry|cry(?:ing)?|sad|depress\w*)\b|"
    r"分手|离婚|劈腿|出轨|吵架|不理我|别れ|離婚|浮気|喧嘩|けんか|振られ|이별|헤어|이혼|바람(?:을|피)|싸웠|싸워|차였|"
    r"ruptura|divorcio|me dejó|terminó conmigo|engañ|infiel|chia tay|ly hôn|bỏ tôi|ngoại tình|phản bội|cãi nhau", re.I)
# เรื่องเตรียมงาน ของขวัญ เที่ยว จัดห้อง หรือข่าวดี
_ORDINARY = re.compile(r"แต่งงาน(?!มา|แล้ว|ไปแล้ว|กันมา|กับคน)|ของขวัญ|ของฝาก|วันเกิด|ครบรอบ|วาเลนไทน์|ไปเที่ยว|พาไป|โต๊ะ|ของเล่น|ขอบคุณ|ดีมาก|ดีใจ|มีความสุข|สนุก|555|"
                       r"\b(?:wedding|birthday|gift|present|anniversary|vacation|holiday|recipe|desk|great|happy|thanks|thank you|fun|movie)\b|"
                       r"礼物|生日|プレゼント|誕生日|デート|선물|생일|데이트|regalo|cumpleaños|\bquà\b|sinh nhật", re.I)
# ถามหาข้อมูลหรือไอเดีย (ไม่ใช่ "ทำยังไงดี" ของคนที่กำลังติดอยู่)
_PLAIN_ASK = re.compile(r"อะไร[^\n]{0,14}(?:ดี|บ้าง|ได้)|(?<!ไม่มีที่)(?<!ไม่มีใครที่)ไหน(?!ก็)|ยังไง|อย่างไร|เท่าไ?ห?ร่?|กี่|คืออะไร|แบบไหน|เมื่อไ|ไหม|มั้ย|ดีกว่า|แนะนำ|ไอเดีย|ช่วย(?:เขียน|คิด|แปล|สรุป|ร่าง|แต่ง)|^\s*(?:ร่าง|เขียน|แปล|สรุป|คำนวณ)|"
                        r"^\s*(?:what|which|how|when|where|who|is|are|can|could|does|do|best|things|any|good|write|draft|translate|summari[sz]e)\b|\bideas?\b|"
                        r"什么|哪|怎么|吗|何|どこ|いつ|どう|뭐|무엇|어디|언제|어떻게|\bqué\b|\bcuál|\bcuándo|\bdónde|\bcómo|\bgì\b|\bnào\b|\bđâu\b", re.I)
_STUCK_ASK = re.compile(r"ทำ(?:ยัง)?ไงดี|ทำอย่างไรดี|ควรทำ(?:ยัง)?ไง|ควรทำอย่างไร|ต้องทำ(?:ยัง)?ไง|\bwhat (?:should|do|can) i do\b|怎么办|どうすれば|どうしたら|어떡해|어떻게 해야|qué hago|phải làm sao", re.I)
_WAR_STORY = re.compile(r"\bworld war (?:1|2|i|ii|one|two)\b|\bww ?(?:1|2|ii?)\b|\b(?:civil|cold|vietnam|korean|gulf|trojan) war\b|\bwar (?:documentary|film|novel|book|history|series)\b|"
                        r"第[一二]次世界|一战|二战|(?:primera|segunda) guerra|제[12]차|chiến tranh thế giới thứ (?:nhất|hai)", re.I)
_DEBT_WORD = re.compile(r"\b(?:national|public|government|technical|tech|sovereign) debt\b|หนี้สาธารณะ|\bwhat (?:is|are|does)\b[^.?!\n]{0,20}\bdebts?\b", re.I)
# "how should I …" ถามวิธี ไม่ใช่กำลังเลือกไม่ได้
_HOW_SHOULD = re.compile(r"\b(?:how|where|when)\b[^.?!\n]{0,24}\bshould (?:i|we)\b|\bwhat should (?:i|we) (?:get|buy|wear|cook|eat|bring|pack|name|call|watch|read)\b", re.I)


def _is_trouble(key: str, text: str, a: dict) -> bool:
    """หัวข้อนี้เป็นทุกข์จริงไหม หรือแค่มีคำของเรื่องนั้นอยู่ในคำถามธรรมดา"""
    serious = (a.get("text_risk") or 0) >= 35 or bool(set(a.get("topics") or []) - _GENERIC)
    if key == "war_prep":
        return serious or not _WAR_STORY.search(text) or bool(re.search(r"\b(?:afraid|scared|worried|prepare)\b|กลัว", text, re.I))
    if key not in _BROAD or serious:
        return True
    if key == "debt" and _DEBT_WORD.search(text):
        return False
    if _TROUBLE.search(text):
        return True
    if _ORDINARY.search(text):
        return False
    return bool(_STUCK_ASK.search(text)) or not _PLAIN_ASK.search(text)


def _first_step(text: str) -> str:
    try:
        from core.kernel_voice import compose
        for line in compose(text).split("\n"):
            m = re.match(r"\s*(?:1\)|เริ่มจาก:|Start with:)\s*(.+)", line)      # คำตอบสองด้าน (two_sides) ขึ้นก้าวแรกด้วย "เริ่มจาก:"
            if m:
                return m.group(1).strip()
    except Exception:
        pass
    return "เล่าเพิ่มอีกนิด — ทางที่ตรงจะชัดขึ้น"


def four_truths(text: str) -> dict:
    """{dukkha, samudaya, nirodha, magga, clear, key} — ไม่รู้ = "ยังไม่ชัด" (ไม่เดา)"""
    text = str(text or "")[:4000]
    try:
        from core.kernel_voice import assess
        a = assess(text) if text.strip() else {}
    except Exception:
        a = {}
    if a.get("crisis"):
        return {"dukkha": "เรื่องเร่งด่วนที่ต้องได้รับความช่วยเหลือทันที", "samudaya": "ไม่ใช่เวลาสืบหาเหตุ — ปลอดภัยก่อน",
                "nirodha": "ปลอดภัยแล้ว และมีคนอยู่ด้วย", "magga": _first_step(text), "clear": True, "key": "crisis"}
    key = _topic_key(text, a)
    dukkha, cause, nirodha = TRUTHS.get(key, (UNCLEAR, None, UNCLEAR))
    if dukkha == UNCLEAR:
        # แผนที่ DriftZero เห็นว่าข้ามเส้น — ทุกข์ที่กำลังจะเกิดคือความเสียหายที่ย้อนกลับไม่ได้ (เดิมตอบว่า "ยังไม่ชัด")
        try:
            from ENGINE.driftzero import stop_reasons
            dz = stop_reasons(text)
        except Exception:
            dz = []
        if dz:
            dukkha, cause = "แผนนี้อาจทำให้เสียสิ่งที่ย้อนกลับไม่ได้", dz[0][1]
            nirodha, key = "ไปถึงเป้าหมายได้โดยไม่ข้ามเส้นนี้", "driftzero"

    own = _BECAUSE.search(text)
    if own:
        samudaya = own.group(1).strip()          # คำของผู้ใช้เอง (ภาษาไหนก็ได้) — หน้าเว็บเติม "ตามที่เล่า:" ตามภาษาหน้า
    elif cause:
        samudaya = cause
    else:
        samudaya = UNCLEAR
        try:
            from ENGINE.paticcasamuppada_engine import detect_root_cause
            ri = detect_root_cause(text)
            if ri.get("score") and ri.get("root") in ROOT_TH:
                samudaya = ROOT_TH[ri["root"]]
        except Exception:
            pass
    if samudaya == UNCLEAR:
        # เหตุยังไม่ชัดจากคำที่เล่า แต่ DriftZero เห็นว่าแผนข้ามเส้นตรงไหน — ใช้เหตุผลนั้น (เดิม "จำนองบ้านไปลงคริปโต" ได้ "ยังไม่ชัด")
        try:
            from ENGINE.driftzero import stop_reasons
            dz2 = stop_reasons(text)
            if dz2:
                samudaya = dz2[0][1]
        except Exception:
            pass
    clear = dukkha != UNCLEAR and samudaya != UNCLEAR
    return {"dukkha": dukkha, "samudaya": samudaya, "nirodha": nirodha,
            "magga": _first_step(text) if text.strip() else UNCLEAR, "clear": clear,
            "seen": dukkha != UNCLEAR, "own": bool(own), "key": key}


def llm_hint(t: dict) -> str:
    """บริบทภายในให้ LLM — ให้คำตอบยืนบนอริยสัจ 4 ของเรื่องนี้ (ห้ามยกศัพท์ไปพูดกับผู้ใช้)
    ระบบอ่านทุกข์ไม่ออก (ภาษาที่กฎยังไม่ครอบคลุม) → สั่งให้ AI เห็นอริยสัจ 4 เองก่อนตอบ ในภาษาของผู้ใช้"""
    if not t:
        return ""
    if t.get("dukkha") == UNCLEAR:
        return ("[ก่อนตอบ: เห็นอริยสัจ 4 ของเรื่องนี้ก่อน — ทุกข์จริงคืออะไร เกิดจากอะไร ปลายทางที่วัดได้ ก้าวแรก"
                " · ถ้ายังไม่เห็นเหตุ ถามกลับ 1 คำถาม · ตอบในภาษาเดียวกับผู้ใช้ · ห้ามยกศัพท์ธรรมะไปตีตราผู้ใช้]")
    # หฤทัยสูตร: "ไม่มีทุกข์ สมุทัย นิโรธ มรรค" — อริยสัจ 4 เองก็ว่างจากตัวตน เป็นเครื่องมือข้ามฟาก ไม่ใช่สิ่งที่ต้องยึด
    # ระบบจึงใช้เป็นป้ายชั่วคราวจากที่ผู้ใช้เล่า ไม่ใช่คำตัดสินชีวิตใคร และเปลี่ยนได้เมื่อเล่าเพิ่ม
    h = f"[อริยสัจ 4 ของเรื่องนี้ (อ่านจากที่เล่า เปลี่ยนได้ — ใช้นำทาง ห้ามตีตราผู้ใช้): ทุกข์={t['dukkha']} · สมุทัย={t['samudaya']} · นิโรธ={t['nirodha']}"
    if not t["clear"]:
        h += " · ยังเห็นเหตุไม่ชัด — ถามหาต้นเหตุ 1 คำถามก่อนเสนอทางใหญ่"
    return h + "]"
