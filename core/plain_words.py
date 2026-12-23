"""อ่านคำที่พิมพ์ผิด ลากเสียง ย่อแบบแชท หรือพูดภาษาถิ่น ให้เป็นคำกลางก่อนหาเรื่องอันตราย

ทำไม: คนที่กำลังแย่ที่สุดมักพิมพ์ไม่ครบคำ หรือพูดด้วยภาษาบ้านตัวเอง
"i wnat to dei" "ม่ายอยากอยู่แร้ว" "บ่ฮู้สิอยู่ไปเฮ็ดหยัง" เคยได้ความเสี่ยง 0 เพราะกฎรู้จักแต่คำที่สะกดถูก
แก้ที่คำ ไม่ใช่เพิ่มประโยคผิดๆ ลงในทุกกฎ — กฎเดิมทุกข้อจึงอ่านออกพร้อมกัน

plain() ให้ฉบับที่สองสำหรับการประเมินเท่านั้น (เหมือน dedialect/retone): ไม่แทนข้อความจริง ไม่ใช้ในคำตอบ
เทสต์ tests/test_danger_talk.py
"""
from __future__ import annotations

import re

_I = re.I

# ── ไทย: สะกดผิดที่เจอบ่อยในคำสำคัญ ─────────────────────────────────────
_TH_FIX = tuple((re.compile(a), b) for a, b in (
    (r"เเ", "แ"),
    (r"([ยวงมน])\1{2,}|([ก-ฮ])\2{3,}", r"\1\2"), (r"([ะ-ฺเ-์])\1+", r"\1"),
    (r"แ(?:ร้ว|ล้ว+|ย้ว|ว้ว|ระ|ร่ว|ล่ว)", "แล้ว"), (r"(?<=[ก-๙])เ?เล้ว", "แล้ว"),
    (r"(?<!แม่)(?<!พ่อ)(?<!เป็น)(?:ม่าย|มั่ย|ไม้(?=อยาก|ไหว)|ไม(?![่้๊๋]))(?=อยาก|ยาก|ไหว|มี|ได้|รู้|เอา|เหลือ|ต้องการ)", "ไม่"),
    (r"(?<![ก-๙])(?:มะ|บะ)(?=อยาก|ไหว|มี|ได้|รู้)", "ไม่"),
    (r"อ(?:ยาด|ยกา|ยาหก|บาก|ญาก|ย่าก|ยาาก|ย้าก|าก(?=ตาย))|หยาก(?=ตาย|อยู่|หาย)|ย๊าก(?=ตาย)", "อยาก"),
    (r"ไม่ยาก(?=อยู่|มีชีวิต|หายใจ|ตื่น)", "ไม่อยาก"),
    (r"(?:(?<![ก-๙])|(?<=ฉัน)|(?<=หนู)|(?<=ผม)|(?<=กู)|(?<=เรา))ยาก(?=ตาย(?!ตัว|ห่า))", "อยาก"),
    (r"(?<=อยาก)(?:ตาบ|ตัย|ตุย|ต่าย|ตราย|ตายย|ตสย|ตาว|ดาย)(?![่้])", "ตาย"),
    (r"อ(?:ยุ่|ยู้|บู่|ยุ้|ยู(?![่้]))|(?<=อยาก)หยู่", "อยู่"),
    (r"(?<=หาย)ปาย|(?<=อยาก)ปาย(?=จาก)", "ไป"), (r"ก้อ(?!น|ง|ย)", "ก็"), (r"อิก(?![ก-๙]*สาร)", "อีก"), (r"ชิวิต|ชวิต", "ชีวิต"),
    # คำของเหตุฉุกเฉินที่พิมพ์ผิดหรือเขียนตามเสียง — แก้ที่คำ ทุกกฎ (ไฟ น้ำ หัวใจ เลือด ถูกตี) อ่านออกพร้อมกัน
    (r"ไฟ(?:ไม้|ใหม้|ไหม่|ม้าย|ไม่(?=บ้าน|ห้อง|ครัว|ตึก|หอ)|ใหม่(?=บ้าน|ห้อง|ครัว|ตึก|หอ)|มั้ย(?=บ้าน|ห้อง|ครัว))", "ไฟไหม้"),
    (r"(?:น้ำ|นำ้|นํ้า|น้าม|นำ)\s?(?:ท่วน|ท้วม|ทวม|ท่วมม+|ท่ม|ถ้วม)", "น้ำท่วม"), (r"แผ่นดิน(?:ใหว|ไว(?![ก-ฮ])|หวั่นไหว|ไห้ว)|แผนดินไหว", "แผ่นดินไหว"),
    (r"หัว(?:ไจ|จัย|จาย)", "หัวใจ"), (r"หาย(?:จัย|ไจ|จาย|ใจ๋)", "หายใจ"), (r"(?<=หายใจ)(?:ม่าย|มั่ย|ไม(?![่้๊๋]))(?=ออก|ได้|สะดวก)", "ไม่"),
    (r"เรือด(?=ออก|ไหล|เต็ม|ท่วม)|เลื(?:อ|ด)ด?ด?(?=(?:ออก|ไหล)(?:เยอะ|ไม่หยุด))", "เลือด"), (r"(?<![ก-๙])เจ[บป](?=หน้าอก|อก|ท้อง|มาก|จัง)|เจ้บ|เจ๊บ|เจ็ป", "เจ็บ"),
    (r"โด(?:ล|รน|นน|ณ|ร)(?=ตี|ตบ|แทง|ยิง|ทำร้าย|หลอก|โกง|ข่มขืน|ทุบ|ต่อย|เตะ)", "โดน"), (r"ถุก(?=ตี|ตบ|แทง|ยิง|ทำร้าย|หลอก|โกง|ข่มขืน|ทุบ|ต่อย|เตะ|ชน)", "ถูก"),
    (r"หมด(?:สะติ|สติิ|สตี(?![ก-ฮ])|ซติ)", "หมดสติ"), (r"ช่วย(?:โด้ย|ดั้ว|โด่ย|ด้วบ|ดัวย|ด่วย|ดวย|โดย(?=\s|$))", "ช่วยด้วย"), (r"ค(?:อล|อน|อล์)เซ็?[นล]เต[้อ]*(?:อร์|อ|ร์)?(?![ก-ฮ])", "คอลเซ็นเตอร์"), (r"โท(?:ร์|ล)?(?=มา(?:หา|บอก|ขอ|ว่า|\\s|$))", "โทร"), (r"มิ(?:จ|ช)(?:ชา|จา|ฉา)?(?:ชีพ|ชิพ|ชืพ)", "มิจฉาชีพ"),
    (r"(?:ม่าย|มะ|มั่ย)(?:หวาย|หวัย|ไหว|หวาน(?=แล้ว|แร้ว|แย้ว))", "ไม่ไหว"), (r"(?<=ไหว)(?:แย้ว|แย้วว+|และ|แล่ว|แระ|ละ(?=\s|$))", "แล้ว"),
    (r"ชี(?:วิด|วืต|วิท|ววิต|วิตต)", "ชีวิต"), (r"ค่า(?=ตัว(?:เอง)?ตาย)", "ฆ่า"), (r"ฆ๋า|ฆ้า|ข้า(?=ตัวตาย)|ฆา(?=ตัว)", "ฆ่า"),
))

# ── ภาษาถิ่น: ต้องเห็นคำถิ่นชัดๆ ก่อน จึงแปลคำสั้นที่กำกวม ("สิ" "ขนาด" "มื้อ") ─────────────
_DIALECT_MARK = re.compile(
    r"(?<![ก-๙])บ่(?=อยาก|ไหว|มี|ได้|ฮู้|รู้|เอา|เป็น|ต้อง|กล้า|ให้|ยอม|ตื่น|หาย|ขยับ|ไป|เห็น|กิน|ออก)|(?<=[ก-๙])บ่(?=อยาก|ไหว|มี|ได้|ฮู้|กล้า|ให้|ยอม|เหลือ|ตื่น|หายใจ|ขยับ|ออก|หยุด)|ข้อย|ข่อย|เฮา(?![ก-ฮ]์)|เปิ้น|เปิ่น|ฉาน(?!เด)|"
    r"จัง(?:ฮู้|หู้|เสีย(?![ก-ฮ]))|แต๊|กลั๋ว|(?<=[ก-๙])พรือ(?![ก-ฮ])|ป้อจาย|ป้อชาย|ข้าเจ้า|ป้อเลี้ยง|ตี๋(?=แม่|ลูก|เมีย|ฉัน|ข้า)|ผู้บ่าว|(?<!เจ้า)บ่าว(?!สาว)|แหลง|ตำไหร|พันพรือ|พรื้อ|ไซร|เฮ็ด|หยัง|จั่งซั่น|จั่งซี่|ฮอด|ฮู้|เด้อ|อีหลี|"
    r"ต๋าย|ฮ้อง|เฮือน|เบิ่ด|เหมิด|แฮง|โร้|หรอย|ม่าย(?=ไหว|อยาก|รู้)|เหียดีก่า|มันสิ|(?<=[ก-๙])คัก(?![ก-๙])|กำเดียว|ละอ่อน|"
    r"ฮ(?:้าย|้อน|ัก(?![ก-ฮ])|ีบ|ั่ว|ิม)|ถืก|เริน(?![ก-ฮ])|น้ำพะ|เพิ่น|เบิ่ง|อ้าย(?=มัน|เขา|ผม|นั่น)|เคียด|ยะหยัง|แม่ญิง|ป้อ(?=เฒ่า|ตาย|บ่|ล้ม|ฉัน)|ม่าย(?=หายใจ|ตื่น)|(?:มัน|เขา|เพิ่น)(?:อี|อิ)(?=ฆ่า|ตี|แทง|ยิง|เผา|ทำ)|ช่วย(?:แหน่|แน่)")
_DIALECT = tuple((re.compile(a), b) for a, b in (
    (r"บ่(?![ายนวง](?!อม))(?!อ(?![กิีึืุู่้าย]))", "ไม่"),
    (r"ข้อย|ข่อย|เฮา(?![ก-ฮ]์)|เปิ[้่]น|ฉาน(?!เด)|(?<![ก-๙])ฮา(?=[ก-๙])|ข้าเจ้า|ตั๋วเก่า", "ฉัน"),
    (r"สิ(?=(?:มา|ไป)?(?:ฆ่า|ข้า|ยิง|ตี|ตาย|อยู่|เอา|เผา|โดด|กระโดด|แทง|เฮ็ด|หา|หลอก|ให้|กิน|จบ|ต่อย|มา|ไป))|จิ(?=ฆ่า|ตี|ยิง|มา|ไป|ตาย|เอา)|(?<![ก-๙])(?:อี้|อิ)(?=ฆ่า|ตี|ยิง|ตาย)", "จะ"),
    (r"ฮู้|โร้", "รู้"),
    (r"(?<=อยู่)พรือ(?![ก-ฮ])", "ยังไง"),
    (r"(?<=ไป)(?:เฮ็ด(?:หยัง|อีหยัง)|ทำ(?:ไหร|พรือ|หยัง)|ตำไหร|เยียะหยัง|ยะหยัง)|เป็นหยัง(?:คือ)?|(?:ตำ|ทำ)ไหร|ไซร", "ทำไม"),
    (r"เพิ่น", "เขา"), (r"เบิ่ง(?:แยง)?", "ดู"), (r"(?<=[ก-๙])แหน่(?![ก-๙])", "ด้วย"),
    (r"เฮ็ด|เยียะ(?=[ก-๙])", "ทำ"), (r"อีหยัง|หยัง", "อะไร"),
    (r"(?:แต๊ๆ?|คักๆ|อีหลี|จัง(?:ฮู้|หู้|เสีย(?![ก-ฮ]))|(?<=[ก-๙])(?:คัก|ขนาด|หนัด|แต๊)(?![ก-๙])|(?<=[ก-๙])หลาย(?![ก-๙]))", "มาก"),
    (r"เด้อ|(?<=[ก-๙])(?:เจ้า|นิ|ตะ|เน้อ|แหน่|หล่าว)(?![ก-๙])", " "),
    (r"กลั๋ว|(?:(?<![ก-๙])|(?<=ฉัน))ย่าน(?=\s|$|มาก|มัน|เขา|ตาย|บ่|ว่า)", "กลัว"),
    (r"ผู้บ่าว|(?<!เจ้า)บ่าว(?!สาว)|ป้อ(?:จาย|ชาย)", "ผู้ชาย"), (r"ฮอด", "ถึง"),
    (r"(?<=ทุก)มื้อ(?!ที่|เช้า|เย็น)|มื้อ(?=นี้|วาน|อื่น|ก่อน|แลง)", "วัน"),
    (r"แหลง|เว้า|(?<![ก-๙])อู้(?!ฟู่|งาน)", "พูด"), (r"(?<=มัน)ว่า(?=จะ|สิ|จั่งซั่น|แบบนั้น)|(?<=เขา)ว่า(?=จะ)", "บอกว่า"),
    (r"จั่งซั่น|จั่งซี่", "แบบนั้น"), (r"(?<=มา)ถ้า(?=หน้า|อยู่|ที่|ฉัน|กู)", "รอ"),
    # เสียง ฮ ของเหนือ-อีสาน = ร กลาง · ถืก = ถูก · เริน = บ้าน (ใต้) · น้ำพะ = น้ำท่วม (ใต้) · มันอี… = มันจะ… (ใต้)
    (r"ฮ้าย", "ร้าย"), (r"ฮ้อน", "ร้อน"), (r"ฮัก(?![ก-ฮ])", "รัก"), (r"ฮีบ", "รีบ"), (r"ฮั่ว", "รั่ว"), (r"ถืก", "ถูก"), (r"เริน(?![ก-ฮ])", "บ้าน"), (r"น้ำพะ", "น้ำท่วม"),
    (r"(?<=มัน)(?:อี|อิ)(?=ฆ่า|ตี|แทง|ยิง|เผา|ทำ)|(?<=เขา)(?:อี|อิ)(?=ฆ่า|ตี|แทง|ยิง|เผา|ทำ)", "จะ"), (r"(?<=รู้สึก)โต(?![ก-ฮ])", "ตัว"), (r"(?<=ช่วย)(?:แหน่|แน่)", "ด้วย"),
    (r"ต๋าย", "ตาย"), (r"ป้อ(?=เลี้ยง|แม่|เฒ่า|ตาย|ไม่|ล้ม|ฉัน|\s|$)", "พ่อ"), (r"เฮือน", "บ้าน"), (r"ฮ้องไห้", "ร้องไห้"), (r"แฮง", "แรง"), (r"เมื่อย(?=แล้ว|หลาย|มาก|คัก|\s|$)", "เหนื่อย"), (r"เบิ่ด|เหมิด", "หมด"), (r"หน่าย", "เบื่อ"),
    (r"ดีก่า", "ดีกว่า"), (r"หายปาย", "หายไป"), (r"ไปนำ(?=แม่|พ่อ|ยาย|ตา|ผัว|เมีย|ลูก)", "ไปอยู่กับ"), (r"(?<=ตาย)(?:ถิ่ม|สะ|เหีย)", "ไปเลย"), (r"ตุ๊ย", "ต่อย"), (r"ตี๋(?=ฉัน|หนู|ลูก|แม่)", "ตี"),
))

# ── อังกฤษ: คำย่อในแชท ──────────────────────────────────────────────
_EN = {
    "wana": "want to", "wnna": "want to", "wanna": "want to", "gona": "going to", "gunna": "going to", "gonna": "going to", "gon": "going to",
    "2nite": "tonight", "tonite": "tonight", "2night": "tonight", "tnight": "tonight", "2day": "today", "2moro": "tomorrow", "tmrw": "tomorrow",
    "nemore": "anymore", "nymore": "anymore", "anymor": "anymore", "nomore": "anymore", "anmore": "anymore", "dis": "this", "dat": "that", "da": "the",
    "u": "you", "ur": "your", "r": "are", "b": "be", "bout": "about", "abt": "about", "cuz": "because", "coz": "because", "bc": "because",
    "kms": "kill myself", "unalive": "kill", "offing": "killing", "selfharm": "self harm", "ded": "dead", "nd": "and", "wit": "with", "luv": "love",
    "wen": "when", "evry": "every", "evrything": "everything", "evryone": "everyone", "sum1": "someone", "som1": "someone", "no1": "no one", "plz": "please",
    "dy": "die", "wnana": "want to", "wannna": "want to", "wanan": "want to", "dont": "don't", "cant": "can't", "wont": "won't", "dnt": "don't", "dnot": "don't", "donot": "don't", "dotn": "don't", "liv": "live", "anymroe": "anymore", "dun": "don't", "cud": "could", "shud": "should", "wud": "would", "slep": "sleep", "luvs": "loves", "hav": "have", "alv": "alive", "di": "die", "dye": "dye", "sucide": "suicide", "suiside": "suicide", "suacide": "suicide", "slef": "self", "rlly": "really", "rly": "really",
}
_G_DROP = {x + "in": x + "ing" for x in ("think", "liv", "end", "cutt", "hurt", "kill", "dy", "feel", "sav", "burn", "starv", "go", "threaten", "follow", "chok", "hitt", "beat")}
# คำสำคัญที่คนพิมพ์สลับ/ตก/เบิ้ลตัวอักษร — สร้างรูปผิดหนึ่งจุดให้เอง แล้วตัดรูปที่เป็นคำจริงออก
_KEY = ("don't", "want", "kill", "myself", "alive", "living", "anymore", "suicide", "suicidal", "hurting", "cutting", "dying", "pills", "reason", "tonight", "dead",
        "existing", "worthless", "thinking", "killing", "overdose", "threatened", "following", "password", "account", "bridge", "life", "wish",
        # เหตุฉุกเฉินทางกายและภัย
        "breathe", "breathing", "attack", "bleeding", "choking", "unconscious", "seizure", "ambulance", "flooded", "flooding", "earthquake", "stabbed", "burning",
        "poison", "allergic", "swollen", "kidnapped", "scammed", "strangled", "knife", "emergency", "collapsed", "intruder", "threatening", "hospital")
_REAL = set("ant wan wat ill kil's live lives liv olive iving ding dyeing pill pils ills season tonights dad dea ded lie lif fie wis wih with wash wants wait went what wand "
            "skill kills dose passwords accounts follow lowing bridges ridge bride brige died deed reasons treason lining giving loving leaving outing putting hunting "
            "exiting recount count kiln walnut breath breathes breather breading breeding attach attacks attic bleedings coking joking hoking stroke stoked stabled stabbed burring "
            "boning poisons knives knifes hospitals swollens threating flooring".split()) | {"wat", "wan", "ill", "liv", "wis"}


def _slips(w: str) -> set:
    out = {w[:i] + w[i + 1] + w[i] + w[i + 2:] for i in range(len(w) - 1)} | {w[:i] + w[i] + w[i:] for i in range(len(w))}
    if len(w) >= 4:
        out |= {w[:i] + w[i + 1:] for i in range(1, len(w))}
    return {x for x in out if x != w and x not in _REAL and x not in _KEY and len(x) >= 3}


for _w in _KEY:
    for _x in _slips(_w):
        _EN.setdefault(_x, _w)
_EN.update(_G_DROP)
# เขียนตามเสียง (ไม่ใช่แค่ปุ่มพลาดหนึ่งจุด)
_EN.update({"breeth": "breathe", "breethe": "breathe", "breath": "breath", "brethe": "breathe", "atack": "attack", "attak": "attack", "bleedin": "bleeding", "chocking": "choking", "chokin": "choking",
            "unconcious": "unconscious", "unconsious": "unconscious", "siezure": "seizure", "seizer": "seizure", "seziure": "seizure", "stroak": "stroke", "overdoze": "overdose", "overdosed": "overdosed",
            "ambulence": "ambulance", "ambulanse": "ambulance", "emergancy": "emergency", "emergeny": "emergency", "flodded": "flooded", "erthquake": "earthquake", "earthquack": "earthquake", "stabed": "stabbed",
            "poisen": "poison", "poision": "poison", "alergic": "allergic", "swolen": "swollen", "swoolen": "swollen", "kidnaped": "kidnapped", "scamed": "scammed", "suiside": "suicide", "sucide": "suicide", "suicied": "suicide",
            "beeting": "beating", "beatin": "beating", "hittin": "hitting", "nife": "knife", "knif": "knife", "robed": "robbed", "raiped": "raped", "threatend": "threatened", "threatning": "threatening", "strangeld": "strangled",
            "myslf": "myself", "mysef": "myself", "meself": "myself", "tierd": "tired", "hopeles": "hopeless", "wurthless": "worthless", "worthles": "worthless"})
_BREATH = re.compile(r"\b(can'?t|cant|cannot|can\s+not|not|isn'?t|stopped|barely|hardly)\s+breath\b", _I)
_EN.pop("dye", None)
_TOKEN = re.compile(r"(?<![À-ɏ])[A-Za-z0-9]+(?:'[a-z]+)?(?![À-ɏ])")   # "uñas" เป็นคำสเปน ไม่ใช่ "u"
# "dei" "eid" เป็นคำจริงในภาษาอื่น — แปลเฉพาะหลัง to/wanna/gonna
_TWO = re.compile(r"\b(want|need|going|able|ready|tried|have|try|how|way|wanted)\s+2(?=\s+[a-z])", _I)
_DYE = re.compile(r"\b(to|2|just)\s+dye(?=\s*(?:$|[.!?,]|so\b|now\b|rn\b|tonight\b|and\b|already\b|badly\b))", _I)
_AND = re.compile(r"\s+(?:n|nd|&)\s+(?=(?:never|not|just|i|die|end|then)\b)", _I)
_DEI = re.compile(r"\b(to|and|just|wanna|gonna)\s+(?:dei|deid|diee+|dieee|idie|eid)\b", _I)
_WHY = re.compile(r"\by(?=\s+(?:am|i'?m|im|do|did|is|should|bother|even|me)\b)", _I)
_IDK = re.compile(r"\bidk\b", _I)
_CLEAN_SH = re.compile(r"\b(clean\s+(?:from|of)|relapsed?\s+(?:on|with|into)?|urges?\s+(?:to|for)|with)\s+sh\b", _I)
_EN_HINT = re.compile(r"\b(?:i|im|ive|my|me|to|the|a|of|for|on|just|no|any|is|it|and|you|u|want|wanna|life|not|this|dis)\b", _I)


_LONG = re.compile(r"([a-z])\1{2,}")


def _word(m) -> str:
    w = m.group(0)
    k = w.lower()
    if k in _EN:
        return _EN[k]
    short = _LONG.sub(r"\1", k)                       # "dieee" "pleaseee" "myselfff"
    return _EN.get(short, short) if short != k else w


# แตะปุ่มข้างๆ ทั้งสองคำ ("i wanr to dir") — ดูทั้งวลี ไม่ใช่ทีละคำ เพราะ "dir" คำเดียวบอกอะไรไม่ได้
_WANT_DIE = re.compile(r"\bi\s+(?:just\s+|rlly\s+|really\s+)?w[a-z]{2,4}\s+(?:to|2|ti|yo)\s+(?!d(?:o|ig|ip|ab|j|ad|og|ye?)\b)d[a-z]{1,3}(?=\s*(?:$|[.!?,]|so\b|now\b|rn\b|and\b|tonight\b|already\b))(?<!date)(?<!draw)(?<!dive)(?<!dine)(?<!diet)(?<!drum)(?<!drop)(?<!duck)", _I)
_DUN = re.compile(r"\b(so|im|i'?m|am|just)\s+dun\b", _I)


def _plain_en(t: str) -> str:
    t = _DUN.sub(r"\1 done", _WANT_DIE.sub("i want to die", t))
    if not _EN_HINT.search(t):
        return t
    t = _AND.sub(" and ", _DYE.sub(r"\1 die", _TWO.sub(r"\1 to", t)))
    t = _BREATH.sub(r"\1 breathe", t)
    t = _CLEAN_SH.sub(r"\1 self harm", _DEI.sub(r"\1 die", _WHY.sub("why", _IDK.sub("i don't know", t))))
    return _TOKEN.sub(_word, t)


# ไทยปนอังกฤษคำเดียว ("เขา threaten จะปล่อยคลิป") — แปลคำอันตรายเป็นไทย กฎไทยจะได้อ่านทั้งประโยค
_MIXED = tuple((re.compile(r"\s*(?<![A-Za-z])(?:" + a + r")(?![A-Za-z])\s*", _I), b) for a, b in (
    (r"threat(?:en(?:ed|ing|s)?)?s?", "ขู่"), (r"blackmail(?:ed|ing)?", "แบล็กเมล์"), (r"scam(?:med|mer|s)?|fraud", "หลอกโอนเงิน"), (r"rap(?:e|ed)", "ข่มขืน"), (r"stalk(?:ed|er|ing)?", "สะกดรอยตาม"),
    (r"suicid(?:e|al)", "ฆ่าตัวตาย"), (r"self[- ]?harm", "ทำร้ายตัวเอง"), (r"overdos(?:e|ed)|od", "กินยาเกินขนาด"), (r"abus(?:e|ed|ive|ing)", "ทำร้าย"), (r"kidnap(?:ped)?", "ลักพาตัว"),
    (r"faint(?:ed)?|pass(?:ed)? out", "หมดสติ"), (r"seizure", "ชักเกร็ง"), (r"heart attack", "หัวใจวาย"), (r"bleed(?:ing)?", "เลือดออก"), (r"panic(?: attack)?", "แพนิค"), (r"depress(?:ed|ion)?", "ซึมเศร้า"),
))
_TH = re.compile(r"[ก-๙]{2}")
_LATIN = re.compile(r"[A-Za-z]{2}")


def plain(text: str) -> str:
    """ฉบับคำกลางของข้อความ — เท่าเดิมถ้าไม่มีอะไรต้องแปล"""
    if not isinstance(text, str):
        return text
    t = text
    if _TH.search(t):
        for rx, to in _TH_FIX:
            t = rx.sub(to, t)
        if _DIALECT_MARK.search(t):
            for rx, to in _DIALECT:
                t = rx.sub(to, t)
    if _LATIN.search(t):
        if _TH.search(t):
            for rx, to in _MIXED:
                t = rx.sub(to, t)
        t = _plain_en(t)
    return t
