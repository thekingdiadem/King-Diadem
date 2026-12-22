"""
core/two_sides.py — คำตอบสองด้าน: ชี้ขาด · ดี · เสีย · คนมักมองข้าม ในภาษาที่สั้นที่สุด

เจ้าของโปรเจกต์ (22 ธ.ค. 2569): "บางทีเราไม่จำเป็นต้องตอบเลือกข้างก็ได้ แต่คำตอบต้องเด็ดขาด
และบอกทั้งส่วนดีส่วนเสีย ส่วนที่มนุษย์มองข้ามในภาษาที่สั้นที่สุด" — แม้จะใช้โมเดลแบบเดียวกับคนอื่นก็ตาม

เดิม: "ลงคริปโตดีไหม" "เลี้ยงแมวในคอนโดดีไหม" "ให้ AI วางแผนทั้งหมดดีไหม" ได้ข้อความกลางเดียวกันทุกตัวอักษร
แล้วสั่งให้ผู้ใช้ "เขียน Downside ของแต่ละทาง" เอง — คนที่มาถามเพราะมองไม่เห็นข้อเสีย จึงยังไม่เห็นเหมือนเดิม

สามจุดที่ใช้:
  reply()     คำตอบไม่มี AI ของคำถาม "ทำดีไหม" ที่มีการ์ด (core/two_sides_cards.py) ← core/kernel_voice._compose
  llm_hint()  บอก AI ก่อนตอบว่าต้องมีครบ 4 อย่าง ← app.py
  guard()     หลัง AI ตอบ ไม่ว่าโมเดลไหน: ตัดคำอวยเปิดหัว เติมด้านที่ AI ไม่ได้พูด ← app.py

ไม่ยุ่งกับ: วิกฤต · เรื่องด่วน · การแพทย์และยา · ถูกทำร้าย/บังคับ · กลโกง · ผู้ใช้เมา (มีคำตอบและด่านของตัวเอง)
เรื่องที่ไม่มีการ์ด: คำตอบกลางเดิมถูกแทนด้วย "รูปแบบของการตัดสินใจ" (SHAPES · จ่ายเงิน รับคน บอกความจริง หยุด ฯลฯ)
พร้อมบอกตรงๆ ว่ายังไม่มีข้อมูลเฉพาะเรื่อง — คนถามได้ไม่จำกัด แต่สิ่งที่ต้องเสี่ยงมีไม่กี่แบบ · ไม่ตรงแบบไหน = ไม่เดา
ทุกข้อเป็นกฎคำที่ตรวจย้อนได้ ไม่ใช้ AI ตัดสิน
"""
from __future__ import annotations

import re

from core.two_sides_cards import CARDS, SHAPES

_I = re.I
_TH = re.compile(r"[฀-๿]")

# ── เป็นคำถามว่า "ทำดีไหม" หรือไม่ ───────────────────────────────────────────
_ASK_TH = re.compile(
    r"(?:ดี|คุ้ม|น่าซื้อ|น่าลงทุน|เลย|ต่อ)\s?(?:ไหม|มั้ย|มั๊ย|มัย|หรือเปล่า|รึเปล่า|ป่าว|ปะ(?:\s|$))"
    r"|ควร(?!ทำ(?:ยังไง|อย่างไร|อะไร))[^\n?]{0,70}?(?:ไหม|มั้ย|มั๊ย|หรือเปล่า|รึเปล่า|หรือ)"
    r"|หรือ[^\n?]{1,40}?ดี(?:กว่า)?(?:ไหม|มั้ย)?\s*(?:$|[\s?ครคะนฮ])|เลือก(?:อะไร|อันไหน|ทางไหน)ดี")
_ASK_EN = re.compile(
    r"(?<!what )(?<!how )(?<!when )(?<!where )(?<!who )(?<!which )(?<!why )\bshould (?:i|we)\b"
    r"|\bis it (?:worth|wise|smart|a good idea|a bad idea|ok(?:ay)? to)\b|\bworth it\b|\bgood idea to\b", _I)

# ── เรื่องที่มีคำตอบเฉพาะของตัวเองอยู่แล้ว ห้ามเอารูปแบบสองด้านไปแทน ──────────────────
_HANDS_OFF = re.compile(
    # ชีวิตและร่างกาย
    r"ตาย|ฆ่า|กรีด|ทำร้าย|ไม่อยากอยู่|ผ่าตัด|หมอ(?!น|ก|ดู|ลำ)|แพทย์|พยาบาล|ฉีด|ปวด|ไข้|อาการ|เลือด|มะเร็ง|เบาหวาน|ความดัน|โรคไต|ฟอกไต|ค่าไต"
    r"|ท้อง(?!ถิ่น|ตลาด|ฟ้า|ที่|ทะเล)|ตั้งครรภ์|แท้ง|(?:กิน|หยุด|เลิก|งด|ใช้|ลด|เพิ่ม|ซื้อ)ยา(?![กงนมยว])|ยา(?:นอน|แก้|ลด|คุม|ชุด)|ลดน้ำหนัก|ไดเอท|อดอาหาร|นักจิต|บำบัด|ทำฟัน|จัดฟัน|ถอนฟัน|ศัลยกรรม|บุหรี่|พนัน|หวย"
    # ถูกทำร้าย ถูกบังคับ
    r"|ตบ(?!ุ|แต่ง)|ต่อย|เตะ(?!บอล)|ซ้อม(?:ฉัน|ผม|หนู|เรา|ลูก|เมีย|แม่)|ทุบ(?!บ้าน|ตึก|ผนัง|กำแพง|พื้น)|ตี(?:ฉัน|ผม|หนู|เรา|ลูก|เมีย|แม่|หัว|ประจำ|ทุก)|ขู่|บังคับ|ข่มขืน|ลวนลาม|คุกคาม|สะกดรอย|กลัวเขา|กักขัง"
    # ตำรวจ · ถามว่าเชื่อได้ไหม · กลโกง · ผู้ใช้เมา
    r"|ตำรวจ|แจ้งความ|เชื่อ(?:ไหม|มั้ย|ได้|ดี|เขา)"
    r"|การันตี|กำไรแน่|โอนก่อน|ค่าดำเนินการ|เมา(?!ส์|ท์)|เหล้า"
    r"|\b(?:die|dying|dead|kill\w*|suicid\w*|self[- ]harm|surgery|doctors?|hospital|clinic|medicines?|medication|meds|pills?|dose|dosage|insulin|pain|fever|"
    r"symptoms?|cancer|diabetes|dialysis|kidneys?|pregnan\w*|abortion|bleed\w*|sick|diet|fasting|"
    r"hits?|hitting|beats?|beating|chok\w*|abus\w*|threat\w*|forced?|forcing|rap(?:e|ed)|stalk\w*|afraid of (?:him|her|them)|scared of (?:him|her|them)|"
    r"guaranteed|drunk|wasted|tipsy|police|trust|therap(?:y|ist)|psycholog\w*|psychiatr\w*|counsel\w*|smok\w*|vap(?:e|ing)|gambl\w*|dentist|braces)\b"
    r"|\bhow \w+ should\b", _I)

_CARDS = tuple((k, re.compile(th, _I), re.compile(en, _I), t, e) for k, th, en, t, e in CARDS)
# การกระทำต้องขึ้นต้นเรื่องที่ถาม (ข้ามคำนำอย่าง "ผมควรจะ") — ภาษาไทยไม่เว้นวรรค ค้นทั้งประโยคแล้วเจอคำซ้อนในคำอื่น
_DO = (r"^\s*(?:(?:ผม|ฉัน|หนู|เรา|พี่|ถ้า|ควร|จะ|อยาก|คิดจะ|กำลังจะ|กำลังคิดจะ|ลังเลว่าจะ|ลอง|เอง)\s?)*(?:", r"\b(?:should (?:i|we)|is it (?:worth|wise|smart|a good idea to))\s+(?:just |really |even )?(?:")
_SHAPES = tuple((k, re.compile(_DO[0] + th + ")", _I), re.compile(_DO[1] + en + ")", _I), t, e) for k, th, en, t, e in SHAPES)
_LABEL = {"th": ("สรุป", "ดี", "เสีย", "คนมักมองข้าม", "เริ่มจาก"),
          "en": ("Bottom line", "Good", "Bad", "Often missed", "Start with")}
PARTS = ("verdict", "good", "bad", "missed")


def _lang(text: str) -> str:
    return "th" if _TH.search(text or "") else "en"


def asks(text: str) -> bool:
    """ผู้ใช้ถามว่าควรทำไหม / คุ้มไหม / เลือกทางไหน และไม่ใช่เรื่องที่ห้ามแตะ"""
    t = str(text or "")
    return bool((_ASK_TH if _TH.search(t) else _ASK_EN).search(t)) and not _HANDS_OFF.search(t)


def blocked(a: dict | None, urgent=()) -> bool:
    """ผลประเมินของระบบบอกว่าเรื่องนี้เสี่ยงหรือด่วน → ให้คำตอบความปลอดภัยเดิมทำงาน"""
    a = a if isinstance(a, dict) else {}
    return bool(a.get("crisis") or a.get("crisis_level") or a.get("relationship") or a.get("scam") or a.get("cyber")
                or a.get("offer_flags") or a.get("disaster") or a.get("intl_urgent") or a.get("followup_kind")
                or (a.get("text_risk") or 0) >= 50 or set(a.get("topics") or []) & set(urgent))


def _match(t: str, table) -> dict | None:
    if not asks(t):
        return None
    lg = _lang(t)
    for key, th, en, card_th, card_en in table:
        if (th if lg == "th" else en).search(t):
            return dict(zip(("verdict", "good", "bad", "missed", "first"), card_th if lg == "th" else card_en),
                        key=key, lang=lg)
    return None


def find(text: str) -> dict | None:
    """การ์ดของเรื่องนี้ → {"key", "lang", "verdict", "good", "bad", "missed", "first"} · ไม่มี = None"""
    return _match(str(text or ""), _CARDS)


def shape(text: str) -> dict | None:
    """รูปแบบของการตัดสินใจ เมื่อไม่มีการ์ดของเรื่องนั้น · ไม่ตรงรูปแบบไหนชัดๆ = None (ไม่เดา)"""
    return _match(str(text or ""), _SHAPES)


_CAPITAL = {"quit_to_start", "start_business", "partner", "second_branch", "long_lease", "invest_volatile", "invest_steady"}


def _money(text: str, key: str = "") -> tuple[str, str]:
    """(ข้อสรุปจากตัวเลข, ข้อเสียจากตัวเลข) — เฉพาะเมื่อผู้ใช้ให้เงินเก็บกับรายจ่าย/รายได้มาเอง (คิดด้วย core/decision_brief)"""
    from core import decision_brief as db
    a = db.analyze(text)
    if a.get("runway") is None:
        return "", ""
    n = a["nums"]
    bad = f"เงินเก็บ {n['savings']:,.0f} อยู่ได้ราว {a['runway']:.1f} เดือนถ้ารายได้หยุด"
    if a["monthly_assumed"]:
        bad += " (คิดว่าใช้เท่าเงินเดือน)"
    if a.get("runway_after") is None:
        if key in _CAPITAL:
            bad += (f" ลงได้ไม่เกิน {a['max_invest']:,.0f} ถ้าจะเหลือสำรอง {db.FLOOR_MONTHS} เดือน" if a["max_invest"] > 0
                    else f" ยังไม่ถึงเงินสำรอง {db.FLOOR_MONTHS} เดือน จึงยังไม่มีส่วนที่ลงได้")
        return "", bad
    bad += f" ลงทุน {n['invest']:,.0f} แล้วเหลือ {a['runway_after']:.1f} เดือน"
    if n["invest"] > a["max_invest"]:
        return (f"ยังไม่ควรลงเต็ม {n['invest']:,.0f} เพราะเกินเพดาน {a['max_invest']:,.0f} "
                f"ที่ยังเหลือเงินสำรอง {db.FLOOR_MONTHS} เดือน"), bad
    return "", bad


def lines(text: str, card: dict, first: bool = True) -> list[str]:
    """บรรทัดของการ์ด พร้อมตัวเลขของผู้ใช้ถ้ามี"""
    lab, th = _LABEL[card["lang"]], card["lang"] == "th"
    verdict, bad = card["verdict"], card["bad"]
    if th:
        v_money, b_money = _money(text, card["key"])
        verdict = v_money or verdict
        bad = f"{b_money} · {bad}" if b_money else bad
    body = [verdict, card["good"], bad, card["missed"]] + ([card["first"]] if first else [])
    return [f"{name}: {x}" for name, x in zip(lab, body)]


def reply(text: str, a: dict | None = None, vega: bool = False, footer: bool = True, urgent=()) -> str | None:
    """คำตอบไม่มี AI ของคำถาม 'ทำดีไหม' — None เมื่อไม่มีการ์ดหรือเป็นเรื่องที่ห้ามแตะ"""
    if blocked(a, urgent):
        return None
    card = find(text)
    if not card:
        return None
    return _render(text, card, vega, footer)


# ประโยคเปิดของคำตอบกลางสองแบบ (GENERAL และหัวข้อ decision ใน kernel_voice) — ไม่มีเนื้อหาของเรื่องที่ถาม
_GENERIC = ("การตัดสินใจที่ดี คือการเลือกทางที่ยังเหลือทางเลือก", "ขอเรียงเรื่องนี้ให้เห็นเป็นขั้นก่อน",
            "A good decision is one that still leaves you choices", "Let's lay this out step by step")
_NO_DATA = {"th": "ผมยังไม่มีข้อมูลเฉพาะเรื่องนี้ ข้างบนคือหลักของการตัดสินใจแบบเดียวกัน", "en": "I don't have data on this exact topic. The above holds for decisions of this kind."}


def replace_generic(text: str, old: str, a: dict | None = None, vega: bool = False, footer: bool = True, urgent=()) -> str | None:
    """คำถาม 'ทำดีไหม' ที่ระบบเดิมตอบได้แค่ข้อความกลาง → ตอบตามรูปแบบของการตัดสินใจ · คำตอบเฉพาะเรื่องไม่ถูกแทน (None)"""
    if not str(old or "").startswith(_GENERIC) or blocked(a, urgent):
        return None
    card = shape(text)
    return _render(text, card, vega, footer, note=True) if card else None


def _render(text: str, card: dict, vega: bool, footer: bool, note: bool = False) -> str:
    ls = lines(text, card)
    said = _NO_DATA[card["lang"]]
    if not vega:
        said = said.replace("ผมยัง", "ฉันยัง")
    said = f"\n\n{said}" if note else ""
    tag = ("\n· ตอบจากสมการของระบบ — ไม่ได้ใช้ AI" if card["lang"] == "th"
           else "\n· Answered from the system's equations — no AI used") if footer else ""
    mid = [ls[2], ls[1], ls[3]] if vega else ls[1:4]        # VEGA: ด้านเสียก่อนด้านดีเสมอ (Axiom 4)
    return f"{ls[0]}\n\n" + "\n".join(mid) + f"\n\n{ls[4]}{said}\n\n— " + ("VEGA ◆" if vega else "LYLA ◈") + tag


def wrap_brief(text: str, brief: str) -> str:
    """คำตอบ VEGA ที่คิดจากตัวเลขของผู้ใช้ (core/decision_brief.vega) มีด้านเสียแล้ว — เติมข้อสรุป ด้านดี และจุดที่มองข้าม"""
    card = find(text)
    if not card:
        return brief
    ls = lines(text, card, first=False)
    head, sep, rest = brief.partition("\n\n")
    block, sep2, tail = rest.partition("\n\n")
    if not (sep and sep2):
        return brief
    return f"{ls[0]}\n\n{block}\n\n{ls[1]}\n{ls[3]}\n\n{tail}"


def fit(answer: str, size: str | None) -> str:
    """คนที่พิมพ์สั้นมาตลอดแชท: ตัดบรรทัด 'เริ่มจาก' ออก — สรุป ดี เสีย และจุดที่มองข้ามอยู่ครบเสมอ"""
    if size != "short" or not isinstance(answer, str) or not re.match(r"(?:สรุป|Bottom line): ", answer):
        return answer
    return re.sub(r"\n\n(?:เริ่มจาก|Start with): [^\n]*", "", answer, count=1)


# ── ก่อน AI ตอบ ───────────────────────────────────────────────────────────
def llm_hint(text: str, a: dict | None = None, urgent=()) -> str:
    """คำสั่งรูปแบบคำตอบสำหรับ prompt — เฉพาะคำถาม 'ทำดีไหม' ที่ไม่ใช่เรื่องด่วน"""
    if blocked(a, urgent) or not asks(text):
        return ""
    card = find(text)
    s = ("[คำถามนี้คือการตัดสินใจ — ตอบให้ครบ 4 อย่าง อย่างละไม่เกิน 2 ประโยค ด้วยภาษาของผู้ใช้:\n"
         "1. ข้อสรุปในประโยคแรก ต้องเด็ดขาด ไม่จำเป็นต้องเลือกข้าง แต่ต้องบอกว่าเงื่อนไขไหนควรทำ เงื่อนไขไหนไม่ควร ห้ามจบแค่ 'แล้วแต่คุณ'\n"
         "2. ข้อดีที่ได้จริง\n"
         "3. ข้อเสียที่ชัด: เสียอะไร ใครเป็นคนรับ ย้อนกลับได้ไหม ห้ามเขียนแค่ 'มีความเสี่ยงบ้าง'\n"
         "4. สิ่งที่คนมักมองข้าม ขึ้นต้นด้วยคำว่า 'คนมักมองข้าม:' หรือ 'Often missed:'\n"
         "ห้ามชมคำถามหรือชมไอเดียของเขา ถ้าข้อเสียมากกว่าข้อดี ให้บอกตรงๆ และห้ามให้น้ำหนักสองด้านเท่ากันถ้าความจริงไม่เท่า")
    if card:
        s += ("\nข้อมูลตั้งต้นที่ตรวจแล้ว ปรับให้เข้ากับเรื่องของเขา: เสีย = " + card["bad"] + " / มองข้าม = " + card["missed"])
    return s + "]"


# ── หลัง AI ตอบ ───────────────────────────────────────────────────────────
# คำอวยเปิดหัว: ตัดเฉพาะประโยคแรกที่มีแต่คำชมคำถาม/ไอเดีย ไม่มีเนื้อหา
_FLATTERY = re.compile(
    r"^\s*(?:(?:โอ้โห|ว้าว|โห)[\s,!]*)?(?:"
    r"(?:เป็น)?(?:คำถาม|ไอเดีย|ความคิด|แผน|การตัดสินใจ)(?:นี้|ของ(?:คุณ|พี่))?(?:เป็น(?:คำถาม|ไอเดีย|ความคิด))?(?:ที่)?"
    r"(?:(?:น่าสนใจ|ยอดเยี่ยม|เยี่ยม|ดี|สุดยอด|ฉลาด|กล้าหาญ)(?:มาก|จริง|เลย|สุด|ๆ)*(?:มาก|จริง|เลย|สุด)ๆ?|ยอดเยี่ยม|สุดยอด)"
    r"\s*(?:ค่ะ|คะ|ครับ|นะ(?:คะ|ครับ)?|เลย)*(?:\s*[!.…]+\s*|\s+)"
    r"|(?:(?:that'?s|what) )?(?:a |an )?(?:really |very |such a )?(?:great|good|excellent|amazing|fantastic|brilliant|smart|wonderful) "
    r"(?:question|idea|plan|thinking|decision)\s*[!.…]+\s*)", _I)
# ตัดแล้วเหลือประโยคครึ่งท่อน ("เป็นไอเดียที่ดีมากค่ะ ถ้ามีเงินสำรองแล้ว") = คำชมนั้นคือข้อสรุปมีเงื่อนไข ไม่ใช่คำอวย
_NEEDS_HEAD = re.compile(r"^(?:ถ้า|หาก|เพราะ|แต่|โดย|เมื่อ|if|because|but|as long as|provided)", _I)

_VERDICT = re.compile(
    r"สรุป|(?:ยัง)?ไม่ควร|อย่าเพิ่ง|แนะนำ(?:ให้|ว่า)|ควร(?!ไหม|มั้ย|หรือเปล่า|ถาม)|(?:ทำ|ซื้อ|ไป|ลง|ย้าย|ขึ้น|รับ|เลี้ยง|กู้|เลิก)ได้\s?(?:ถ้า|เมื่อ|เฉพาะ)|คุ้ม(?:ถ้า|เมื่อ|ก็ต่อเมื่อ)|ไม่คุ้ม"
    r"|\bbottom line\b|\bi(?:'d| would)\b|\b(?:don'?t|do not|shouldn'?t|should|wait)\b|\bworth it (?:if|when|only)\b|\b(?:yes|no)\b[,.]|\bonly if\b", _I)
_GOOD = re.compile(
    r"ข้อดี|ด้านดี|ส่วนดี|(?:^|\n)\s*[-•*\d.)]*\s*ดี\s*:|ประโยชน์|ช่วยให้|ได้(?:เวลา|อิสระ|ประสบการณ์|รายได้|เงินเพิ่ม|เรียนรู้|โอกาส|ทักษะ)|โอกาส|อิสระ|ประหยัด"
    r"|(?:^|\n)\s*good\s*:|\b(?:upsides?|pros?|benefits?|advantages?|good (?:side|part|news)|gain|opportunit\w+|freedom|saves?|grow\w*)\b", _I)
_BAD_WORD = re.compile(
    r"ข้อเสีย|ด้านเสีย|ส่วนเสีย|(?:^|\n)\s*[-•*\d.)]*\s*เสีย\s*:|เสี่ยง|ขาดทุน|เสียเงิน|เสียเวลา|สูญ|ถ้าพลาด|แย่ที่สุด|แย่สุด|หนี้|ไม่คุ้ม|หายไป|หยุดทันที|ล้ม|เหนื่อย|เครียด"
    r"|\b(?:downsides?|cons?|risk\w*|lose|losing|loss(?:es)?|worst|drawbacks?|debts?|cost(?:s|ly)?|bad)\b", _I)
# ข้อเสียที่ชัด = คำเสีย + บอกได้ว่าเสียอะไร ในประโยคเดียวกัน
_CONCRETE = re.compile(
    r"\d|เงิน|บาท|เดือน|รายได้|รายจ่าย|ดอกเบี้ย|ค่างวด|ค่าเช่า|หนี้|บ้าน|งาน|ตำแหน่ง|เวลา|สุขภาพ|ร่างกาย|พักผ่อน|นอน|ครอบครัว|ลูก|เพื่อน|ความสัมพันธ์|ลูกค้า|ชื่อเสียง|ทีม"
    r"|\b(?:money|income|salary|savings?|interest|payments?|rent|debts?|house|home|job|time|sleep|health|family|kids?|children|friends?|relationship|customers?|reputation|team|months?|years?)\b", _I)
_VAGUE = re.compile(
    r"(?:มี|อาจมี)(?:ความเสี่ยง|ข้อเสีย)(?:อยู่)?(?:บ้าง|นิดหน่อย|เล็กน้อย)|ทุกอย่าง(?:ก็)?มีความเสี่ยง|ความเสี่ยงเป็นเรื่องปกติ"
    r"|\b(?:some|a few|a bit of|minor|slight) (?:risks?|downsides?|drawbacks?)\b|\beverything (?:has|carries) (?:some )?risks?\b", _I)
_MISSED = re.compile(
    r"มองข้าม|มักลืม|ลืมคิด|ลืมนับ|ไม่ทันคิด|ไม่ค่อยมีใครพูดถึง|มองไม่เห็น|แฝง"
    r"|\b(?:often missed|overlook\w*|people (?:often )?(?:forget|miss)|easy to (?:forget|miss)|hidden (?:cost|risk)s?|don'?t forget)\b", _I)
_SPLIT = re.compile(r"[\n.!?·•;]+")
_SIGN = re.compile(r"\n+(—\s*(?:LYLA|VEGA|สภา)[^\n]*(?:\n[^\n]*)?)\s*$")


# พูดคำว่าเสี่ยง/เสียแต่ไม่ได้บอกข้อเสีย: บรรทัดสถานะของระบบ และการสั่งให้ผู้ใช้ไปหาข้อเสียเอง
_NOT_A_DOWNSIDE = re.compile(r"ความเสี่ยงตอนนี้|เขียน\s?(?:downside|ข้อเสีย|ด้านเสีย)|เสีย(?:อะไร|ได้มากสุดเท่าไหร่|ได้มากที่สุดเท่าไ)"
                             r"|risk right now|write the downsides?|what do you lose|could (?:you )?lose, and", _I)


def _has_real_downside(answer: str) -> bool:
    return any(_BAD_WORD.search(s) and _CONCRETE.search(s) and not _VAGUE.search(s) and not _NOT_A_DOWNSIDE.search(s)
               for s in _SPLIT.split(answer))


def missing(answer: str) -> list[str]:
    """ส่วนที่คำตอบยังไม่มี เรียงตาม PARTS · ข้อเสียแบบลอยๆ นับว่ายังไม่มี"""
    r = str(answer or "")
    # "ดี: " / "เสีย: " ต้นบรรทัดของการ์ดนับเป็นมีแล้ว
    have = {"verdict": bool(_VERDICT.search(r)), "good": bool(_GOOD.search(r)),
            "bad": bool(re.search(r"(?:^|\n)(?:เสีย|Bad): \S", r)) or _has_real_downside(r), "missed": bool(_MISSED.search(r))}
    return [p for p in PARTS if not have[p]]


def strip_flattery(answer: str) -> str:
    """ตัดคำชมคำถาม/ไอเดียที่เปิดหัว ถ้าตัดแล้วยังเหลือเนื้อหา"""
    r = str(answer or "")
    cut = _FLATTERY.sub("", r, count=1).lstrip()
    return cut if cut != r and not _NEEDS_HEAD.search(cut) and len(_SIGN.sub("", cut).strip()) >= 20 else r


def guard(text: str, answer: str, a: dict | None = None, urgent=()) -> tuple[str, str]:
    """คืน (คำตอบ, ผล) · ผล: 'skip' ไม่เกี่ยว · 'ok' ครบ · 'patched' เติมด้านที่ขาด
    · 'missing' AI ไม่ชี้ขาด และระบบไม่มีข้อมูลเฉพาะเรื่องพอจะชี้ขาดแทน"""
    if not isinstance(answer, str) or not answer.strip() or blocked(a, urgent) or not asks(text):
        return answer, "skip"
    out = strip_flattery(answer)
    gaps = missing(out)
    if not gaps:
        return out, "ok"
    card = find(text)
    if not card:        # ไม่มีข้อมูลเฉพาะเรื่อง: ไม่ชี้ขาดแทน AI แต่ด้านที่หายไปต้องมีให้เห็น
        card, gaps = shape(text), [p for p in gaps if p != "verdict"]
        if not card or not gaps:
            return out, "missing"
    ls = dict(zip(PARTS, lines(text, card, first=False)))
    if "verdict" in gaps:
        out = ls["verdict"] + "\n\n" + out.lstrip()
    rest = "\n".join(ls[p] for p in PARTS[1:] if p in gaps)
    return (_before_sign(out, rest) if rest else out), "patched"


def _before_sign(answer: str, extra: str) -> str:
    m = _SIGN.search(answer)
    if m:
        return answer[:m.start()].rstrip() + "\n\n" + extra + "\n\n" + m.group(1)
    return answer.rstrip() + "\n\n" + extra
