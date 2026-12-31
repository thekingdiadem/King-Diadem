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
เรื่องที่ไม่มีการ์ด: ตอบตามรูปแบบของการตัดสินใจ — SHAPES แล้วจึง core/decision_shape.py (ขึ้นต้นด้วยคำของผู้ใช้เอง)
พร้อมบอกตรงๆ ว่ายังไม่มีข้อมูลเฉพาะเรื่อง — คนถามได้ไม่จำกัด แต่สิ่งที่ต้องเสี่ยงมีไม่กี่แบบ
guard() แตะเฉพาะคำตอบที่เชียร์ด้านเดียว: คำตอบที่บอกข้อเสียไว้แล้ว ไม่ว่าเขียนแบบไหน ไม่ถูกเติมอะไรอีก
ทุกข้อเป็นกฎคำที่ตรวจย้อนได้ ไม่ใช้ AI ตัดสิน
"""
from __future__ import annotations

import re

from core import decision_facts as df, decision_shape as ds
from core.answer_shape import limit
from core.hotlines import EMS_TH, MENTAL_TH
from core.two_sides_cards import CARDS, SHAPES

_I = re.I
_TH = re.compile(r"[฀-๿]")

# ── เป็นคำถามว่า "ทำดีไหม" หรือไม่ ───────────────────────────────────────────
_ASK_TH = re.compile(
    r"(?:ดี|คุ้ม|น่าซื้อ|น่าลงทุน|เลย|ต่อ)\s?(?:ไหม|มั้ย|มั๊ย|มัย|หรือเปล่า|รึเปล่า|ป่าว|ปะ(?:\s|$))"
    r"|ควร(?!ทำ(?:ยังไง|อย่างไร|อะไร))[^\n?]{0,70}?(?:ไหม|มั้ย|มั๊ย|หรือเปล่า|รึเปล่า|หรือ)"
    r"|หรือ[^\n?]{1,40}?ดี(?:กว่า)?(?:ไหม|มั้ย)?\s*(?:$|[\s?ครคะนฮ])|เลือก(?:อะไร|อันไหน|ทางไหน)ดี")
_ASK_EN = re.compile(
    r"(?<!what )(?<!how )(?<!when )(?<!where )(?<!who )(?<!which )(?<!why )\b(?:should|shall) (?:i|we)\b"
    r"|\bis it (?:worth|wise|smart|a good idea|a bad idea|ok(?:ay)? to)\b|\bworth it\b|\bgood idea to\b", _I)

# ── เรื่องที่มีคำตอบเฉพาะของตัวเองอยู่แล้ว ห้ามเอารูปแบบสองด้านไปแทน ──────────────────
_HANDS_OFF = re.compile(
    # ชีวิตและร่างกาย
    r"ตาย(?!าย)|ฆ่า|(?<!ซั)กรีด(?!ยาง)|ทำร้าย|ไม่อยากอยู่|ผ่าตัด|หมอ(?!น|ก|ดู|ลำ)|(?<!เรียน)(?<!คณะ)แพทย์|(?<!เรียน)(?<!คณะ)(?<!เป็น)พยาบาล|ฉีด|ปวด|ไข้|อาการ|เลือด|มะเร็ง|เบาหวาน|ความดัน|โรคไต|ฟอกไต|ค่าไต"
    r"|ท้อง(?!ถิ่น|ตลาด|ฟ้า|ที่|ทะเล)|ตั้งครรภ์|แท้ง|(?:กิน|หยุด|เลิก|งด|ใช้|ลด|เพิ่ม|ซื้อ)ยา(?![กงนมยว])|ยา(?:นอน|แก้|ลด|คุม|ชุด)|ลดน้ำหนัก|ไดเอท|อดอาหาร|นักจิต|บำบัด|ทำฟัน|จัดฟัน|ถอนฟัน|ศัลยกรรม|บุหรี่|เป็นหวัด|เป็นไข้"
    # ถูกทำร้าย ถูกบังคับ
    r"|ตบ(?!ุ|้|า|แต่ง)|ต่อย|เตะ(?!บอล)|ซ้อม(?:ฉัน|ผม|หนู|เรา|ลูก|เมีย|แม่)|ทุบ(?!บ้าน|ตึก|ผนัง|กำแพง|พื้น)|ตี(?:ฉัน|ผม|หนู|เรา|ลูก|เมีย|แม่|หัว|ประจำ|ทุก)|ขู่|บังคับ|ข่มขืน|ลวนลาม|คุกคาม|สะกดรอย|กลัวเขา|กักขัง"
    # ตำรวจ · ถามว่าเชื่อได้ไหม · กลโกง · ผู้ใช้เมา
    r"|ตำรวจ|แจ้งความ|เชื่อ(?:ไหม|มั้ย|ได้|ดี|เขา)"
    r"|การันตี|กำไรแน่|โอนก่อน|ค่าดำเนินการ|เมา(?!ส์|ท์)|เหล้า"
    r"|\b(?:die|dying|dead|kill\w*|suicid\w*|self[- ]harm|surgery|doctors?|hospital|clinic|medicines?|medication|meds|pills?|dose|dosage|insulin|pain|fever|"
    r"symptoms?|cancer|diabetes|dialysis|kidneys?|pregnan\w*|abortion|bleed\w*|sick|flu|(?:a|this|my) cold|diet|fasting|"
    r"hits?(?! (?:on|the road|the gym|up)\b)|hitting|beats?|beating|chok\w*|abus\w*|threat\w*|forced?|forcing|rap(?:e|ed)|stalk\w*|afraid of (?:him|her|them)|scared of (?:him|her|them)|"
    r"guaranteed|drunk|wasted|tipsy|drinking|alcohol|police|trust|therap(?:y|ist)|psycholog\w*|psychiatr\w*|counsel\w*|smok\w*|vap(?:e|ing)|dentist|braces|tooth|teeth)\b"
    r"|\bhow \w+ should\b", _I)

# มีคำว่า "ดีไหม" หรือ should แต่ไม่ได้ถามให้ช่วยเลือก: คำทักทาย เล่าว่าคนอื่นถาม บ่นลอยๆ งานแปลหรือตรวจคำ และเรื่องที่ผู้ถามไม่ใช่คนเลือก
_NOT_A_CHOICE = re.compile(
    r"สบาย(?:ใจ|กาย)?ดี(?:ไหม|มั้ย|หรือเปล่า|ป่าว|ปะ)|อากาศ[^\n]{0,12}ดี(?:ไหม|มั้ย)|หลับ(?:สบาย)?ดี(?:ไหม|มั้ย)"
    r"|(?:แม่|พ่อ|เขา|เธอ|เพื่อน|แฟน|พี่|น้อง|หัวหน้า|ลูกค้า|ลูก|ครู|ใคร|คน)[^\n]{0,8}ถาม[^\n?]{0,50}?(?:ดี|คุ้ม|ควร[^\n?]{1,40})(?:ไหม|มั้ย|หรือเปล่า)\s+(?!แล้ว|ควร|ผมควร|ฉันควร|เราควร)[^\n?]{4,}$"
    r"|ไม่รู้(?:เหมือนกัน|เลย)?ว่า(?:มัน)?(?:จะ)?(?:ดี|คุ้ม|ไหว)(?:ไหม|มั้ย|หรือเปล่า|หรือไม่)|^(?:จะ)?(?:ดี|คุ้ม|ไหว)(?:ไหม|มั้ย|หรือเปล่า|หรือไม่)?(?:ก็)?(?:ยัง)?ไม่รู้|รอดู(?:ก่อน|อีกที)?ว่า|(?:เขา|ใคร|คน)ถามว่า(?:ดี|คุ้ม)(?:ไหม|มั้ย)|(?:ดี|คุ้ม|ไหว)หรือเปล่าก็ไม่รู้"
    r"|^จะไหว(?:ไหม|มั้ย)|(?:เดือนละ|เงินเดือน|รายได้|หนี้)[^\n]{0,80}ไหว(?:ไหม|มั้ย|หรือเปล่า)|^\s*(?:ช่วย)?(?:แปล|เช็กคำผิด|เช็คคำผิด|ตรวจคำ|ตรวจทาน|พิสูจน์อักษร|สรุป|เขียนใหม่|เรียบเรียง)[^\n:：\"“]{0,24}[:：\"“]"
    r"|^(?:มี)?ใคร(?:เคย|มี|ใช้|รู้)|^ทำไม[^\n]{0,24}(?:คน|เขา|ใคร)|ดีหรือไม่ดี\s*$|(?:รัฐบาล|ประเทศ|กฎหมาย|สภา|โลก|ผู้ว่า|คนไทย|พรรค)[^\n]{0,30}ควร|ควร(?:จะ)?(?:มี|ออก|แก้)กฎหมาย|โลก[^\n]{0,12}ดีกว่า"
    r"|(?:ผู้ว่า|ข่าว|เขา|แพทย์สภา|ครู|หัวหน้า|พี่|แม่|พ่อ|เพื่อน)[^\n]{0,8}บอกว่า(?![^\n]{0,300}(?:ไหม|มั้ย|หรือเปล่า|รึเปล่า|หรือไม่|(?:หรือ|กับ)[^\n]{1,40}ดี|ปะ|ป่าว))"
    r"|^\s*(?:please )?(?:translate|proofread|summari[sz]e|paraphrase|rewrite|fix (?:the |my )?grammar)\b[^\n:\"“]{0,30}[:\"“]"
    r"|\b(?:what|which|who|where|how|why)\b[^.!?,;\n]{0,24}\bshould (?:i|we)\b(?![\s\S]*\bshould (?:i|we)\b)|\bshould (?:the government|they|people|companies|countries)\b(?![\s\S]*\bshould (?:i|we)\b)", _I)
# ภาษาอังกฤษ: "that was worth it" เป็นคำบอกเล่า ต้องมีรูปประโยคคำถามหรือคำสั่งให้ตัดสิน
_ASKING_EN = re.compile(r"\?|\b(?:should|shall) (?:i|we)\b|(?:^|[.!,;\n]\s*|\b(?:so|and|but|anyway|ok|okay|well|or|whatever|honest|honestly|wondering|know|tell me|think)\s+)(?:if )?(?:is|are|would|do|does)\b|\b(?:can'?t (?:decide|choose)|torn between|agree|say|tell me|give me|pros and cons|reasons?)\b|\b(?:or|vs\.?|versus)\b[^.\n]*$", _I)

# อยู่ใน _HANDS_OFF เพราะมีคำว่าหมอ ฉีด ตำรวจ แต่คำตอบของรูปแบบนี้เขียนไว้ให้ปลอดภัยแล้ว (core/decision_shape_text.py)
_SAFE_KINDS = ("replace_expert", "medical", "pet_goodbye", "give_back", "pet_op")
# การ์ดที่กว้างมาก: ต้องเป็นสิ่งที่ถามจริง ไม่ใช่แค่มีคำว่า "ซื้อ" อยู่ในเรื่องที่เล่า ("ซื้อมาแล้ว" "ตัวนี้ดีไหม ซื้อที่ไหน")
_BROAD = ("buy_thing", "used_thing")
# การ์ดที่เขียนไว้เทียบสองทางอยู่แล้ว
_COMPARES = {"house": re.compile(r"เช่า|\brent", _I), "car": re.compile(r"ซ่อม|คันเก่า|คันเดิม|\brepair|\bfix", _I), "freelance": re.compile(r"ประจำ|full|\bjob\b", _I), "refinance": re.compile(r"หนี้|debt", _I)}
_NOT_DOING = ds.NOT_DOING
_CARDS = tuple((k, re.compile(th, _I), re.compile(en, _I), t, e) for k, th, en, t, e in CARDS)
# การกระทำต้องขึ้นต้นเรื่องที่ถาม (ข้ามคำนำอย่าง "ผมควรจะ") — ภาษาไทยไม่เว้นวรรค ค้นทั้งประโยคแล้วเจอคำซ้อนในคำอื่น
_DO = (r"^\s*(?:(?:ผม|ฉัน|หนู|เรา|พี่|ถ้า|ควร|จะ|อยาก|คิดจะ|กำลังจะ|กำลังคิดจะ|ลังเลว่าจะ|ลอง|เอง)\s?)*(?:", r"\b(?:should (?:i|we)|is it (?:worth|wise|smart|a good idea to))\s+(?:just |really |even )?(?:")
_SHAPES = tuple((k, re.compile(_DO[0] + th + ")", _I), re.compile(_DO[1] + en + ")", _I), t, e) for k, th, en, t, e in SHAPES)
_LABEL = {"th": ("สรุป", "ดี", "เสีย", "คนมักมองข้าม", "เริ่มจาก"),
          "en": ("Bottom line", "Good", "Bad", "Often missed", "Start with")}
_SHORT = {"th": "ตอบสั้นๆ", "en": "Short answer"}
_SAID = {"th": "จากที่คุณบอก", "en": "From what you said"}
PARTS = ("verdict", "good", "bad", "missed")


def _lang(text: str) -> str:
    return "th" if _TH.search(text or "") else "en"


# "ให้แม่ยืมรถไปหาหมอดีไหม" ถามเรื่องยืมรถ — หมอเป็นแค่ที่หมาย ไม่ใช่คำถามเรื่องรักษา
_ERRAND = re.compile(r"(?:ยืม|เอา|ใช้|นั่ง|เรียก|ขับ)(?:รถ|มอไซค์|แท็กซี่|แกร็บ)[^\s\n]{0,6}?ไป(?:หา|พบ|ส่ง|เยี่ยม)?(?:หมอ|โรงพยาบาล|คลินิก)")


def asks(text: str) -> bool:
    """ผู้ใช้ถามว่าควรทำไหม / คุ้มไหม / เลือกทางไหน และไม่ใช่เรื่องที่ห้ามแตะ"""
    t = ds.norm(text)
    if _NOT_A_CHOICE.search(t) or (not _TH.search(t) and not _ASKING_EN.search(t)):
        return False
    if not ((_ASK_TH if _TH.search(t) else _ASK_EN).search(t) or ds.wants(t)) or ds.maybe_life(t):
        return False
    return not _HANDS_OFF.search(_ERRAND.sub(" ", t)) or ds.kind(t) in _SAFE_KINDS


def blocked(a: dict | None, urgent=()) -> bool:
    """ผลประเมินของระบบบอกว่าเรื่องนี้เสี่ยงหรือด่วน → ให้คำตอบความปลอดภัยเดิมทำงาน"""
    a = a if isinstance(a, dict) else {}
    return bool(a.get("crisis") or a.get("crisis_level") or a.get("relationship") or a.get("scam") or a.get("cyber")
                or a.get("offer_flags") or a.get("disaster") or a.get("intl_urgent") or a.get("followup_kind")
                or (a.get("text_risk") or 0) >= 50 or set(a.get("topics") or []) & set(urgent))


# "ผ่อนไม่ไหว" "เดือนละ 3,200 ไม่ไหวแล้ว" คือเงินไม่พอ ไม่ใช่ใจไม่ไหว
_CANT_AFFORD = re.compile(r"(?:จ่าย|ผ่อน|ส่ง|แบก|(?:เดือน|ปี|เทอม|วัน|งวด)ละ\s?[\d,]+(?:\s?บาท)?|ค่า[ก-๙]{2,14}(?:\s?[\d,]+)?)[^\n]{0,22}?\s?ไม่ไหว(?:แล้ว)?")


def _blocked(text: str, a: dict | None, urgent=()) -> bool:
    """เหมือน blocked() แต่ประเมินซ้ำโดยไม่นับคำว่า "จ่ายไม่ไหว" — สัญญาณอันตรายอื่นในข้อความยังปิดเหมือนเดิมทุกข้อ"""
    if not blocked(a, urgent):
        return False
    rest = _CANT_AFFORD.sub(" ", ds.norm(text))
    if rest == ds.norm(text) or (a or {}).get("crisis") or (a or {}).get("crisis_level"):
        return True
    from core.kernel_voice import assess
    return blocked(assess(rest), urgent)


def _match(t: str, table) -> dict | None:
    if not asks(t):
        return None
    lg = _lang(t)
    for key, th, en, card_th, card_en in table:
        if (th if lg == "th" else en).search(t):
            return ds.safe(t, dict(zip(("verdict", "good", "bad", "missed", "first"), card_th if lg == "th" else card_en),
                                      key=key, lang=lg))
    return None


def find(text: str) -> dict | None:
    """การ์ดของเรื่องนี้ → {"key", "lang", "verdict", "good", "bad", "missed", "first"} · ไม่มี = None"""
    t = ds.norm(text)
    if _HANDS_OFF.search(t):
        return None
    # การ์ดต้องตรงกับเรื่องที่ถาม ไม่ใช่ท่อน "ตอนที่…" ("ให้ช่างเข้าห้องตอนผมไปทำงานต่างประเทศ" เคยได้การ์ดย้ายไปทำงานเมืองนอก)
    card = _match(ds.core_ask(t), _CARDS)
    if not card:
        return None
    r = ds.read(t)
    if card["key"] in _BROAD and (ds.done(t) or ds._NOT_HERE.search(t) or not (r and _match(_as_ask(r), _CARDS))):
        return None
    # การ์ดตรงกับเรื่องที่เล่า แต่สิ่งที่ถามเป็นอีกการกระทำ ("พี่จะเอาเงินไปซื้อรถ เราควรเตือนไหม") → ไม่ใช่คำถามของการ์ดนี้
    if r and r["action"] and not r["a"] and (len(r["subject"]) >= 5 or r["subject"] in ("ห้าม", "บอก", "ถาม", "พูด")) and not ds._BARE.match(r["subject"]) and not _match(_as_ask(r), _CARDS) \
            and ds.kind(t) not in (None, "other", "worth_it", "with_person", "begin", "accept", "own", "quality", "continue"):
        return None
    # ถามว่าควรหยุด แต่การ์ดเป็นเรื่องเริ่ม ("ควรเลิกเรียนโทไหม" ไม่ใช่ "เรียนโทดีไหม")
    if r and re.match(r"เลิก(?!กับ)|หยุด|ดรอป|ลาออกจาก(?!งาน)|ยกเลิก|(?:drop out|quit|stop|cancel|give up|get rid)\b", r["subject"], _I) \
            and not card["key"].startswith("quit") and card["key"] not in ("break_up", "freelance", "change_job", "extra_work"):
        return None
    if card["key"] == "buy_thing" and r and r["subject"].startswith("ขาย"):
        return None
    # A หรือ B ที่เป็นคนละเรื่องกัน: การ์ดของทางเดียวตอบไม่ครบคำถาม
    return None if _two_topics(r) and not (card["key"] in _COMPARES and _COMPARES[card["key"]].search(r["subject"])) else card


def _two_topics(r: dict | None) -> bool:
    return bool(r and r["a"] and r["b"] and not (_NOT_DOING.search(r["a"]) or _NOT_DOING.search(r["b"])))


def _as_ask(r: dict) -> str:
    """เรื่องที่ถามล้วนๆ ในรูปคำถามเดิม ไม่มีเรื่องที่เล่าประกอบ"""
    return r["subject"] + "ดีไหม" if r["lang"] == "th" else "should i " + r["subject"]


def shape(text: str) -> dict | None:
    """รูปแบบของการตัดสินใจ เมื่อไม่มีการ์ดของเรื่องนั้น · ไม่ตรงรูปแบบไหนชัดๆ = None (ไม่เดา)"""
    t = ds.norm(text)
    return None if ds.maybe_life(t) or ds._NOT_HERE.search(t) or _two_topics(ds.read(t)) else _match(t, _SHAPES)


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
    if _blocked(text, a, urgent):
        return None
    if asks(text):
        said = _premise(text)
        if said:
            return said + _tail(_lang(text), vega, footer)
    card = (ds.override(text) if asks(text) else None) or find(text)
    if card and card["key"] not in ds._OVERRIDE:
        card = ds.beats_card(text) or card
    if not card:
        return None
    return _render(text, card, vega, footer)


from core.not_read import OPENERS as _NOT_READ       # noqa: E402 — คำตอบ "ยังอ่านไม่ออก" ก็เป็นข้อความกลาง
# ประโยคเปิดของคำตอบกลางสองแบบ (GENERAL และหัวข้อ decision ใน kernel_voice) — ไม่มีเนื้อหาของเรื่องที่ถาม
_GENERIC = ("การตัดสินใจที่ดี คือการเลือกทางที่ยังเหลือทางเลือก", "ขอเรียงเรื่องนี้ให้เห็นเป็นขั้นก่อน",
            "A good decision is one that still leaves you choices", "Let's lay this out step by step") + _NOT_READ
# แม่แบบทั้งหัวข้อ (เงิน งาน ความรัก บ้าน ฯลฯ): ถูกหัวข้อแต่ไม่ได้ตอบว่าควรทำไหม
_TOPIC_WIDE = ("เงินที่มีอยู่ วางให้ทำงาน", "เงินน้อย ไม่ได้แปลว่า", "เรื่องใจไม่ต้องรีบตัดสิน", "เรื่องในบ้านใกล้ใจที่สุด", "งานเปลี่ยนได้ —", "การเรียนเป็นทางยาว", "ธุรกิจตัดสินกันที่ตัวเลข",
               "หนี้เป็นตัวเลข แก้ได้", "ความเหงาบอกว่า", "Little money doesn't mean", "Matters of the heart", "Family matters sit closest", "Studying is a long road", "Debt is numbers",
               "Jobs can change", "Business is decided by numbers")
# แม่แบบเงิน เรียน ธุรกิจ และหนี้ มีขั้นตอนของเรื่องนั้นจริง → รูปแบบกลางที่ไม่รู้เรื่องไม่ควรแทน ("กู้ กยศ เรียนดีไหม" "ซื้อหุ้นกู้ดีไหม")
_TOPIC_NUMBERS = ("เงินที่มีอยู่ วางให้ทำงาน", "การเรียนเป็นทางยาว", "ธุรกิจตัดสินกันที่ตัวเลข", "หนี้เป็นตัวเลข แก้ได้", "Studying is a long road", "Debt is numbers", "Business is decided by numbers")
_NEUTRAL = ("other", "worth_it", "with_person")
_SYMPTOM = re.compile(r"ปวด|เจ็บ|ไข้|ไอ(?!ที|ศ|เดีย|โฟน)|บวม|ชา(?=\s|$|ที่|มือ|แขน|ขา)|เวียน|อาเจียน|ผื่น|เลือด|หอบ|เหนื่อย|อาการ|ป่วย|\b(?:pain|hurts?|ache|fever|cough|rash|dizzy|swollen|numb|symptoms?|sick)\b", _I)
# แม่แบบเงิน/ธุรกิจ/เรียน มีขั้นตอนของคนที่กำลังลำบากเรื่องนั้น — คนที่แค่มีคำนั้นในคำถาม ("เก็บเงินสดไว้ในบ้านดีไหม") ได้คำตอบที่ตรงข้อที่ถามกว่าจากรูปแบบกลาง
_TELLS_TROUBLE = re.compile(r"กู้|กยศ|ไม่พอ|ไม่ไหว|หมด|เหลือ(?:แค่|เงิน)?\s?\d|ขาดทุน|เจ๊ง|ค้าง|หนี้|ตก(?:งาน|เกรด|วิชา)|เครียด|รายได้|เงินเดือน\s?\d|\d{4,}|\b(?:broke|behind|losing|lost|debt|loan|can'?t\s+(?:afford|pay)|salary|income|failing)\b", _I)
# แม่แบบที่ถูกเฉพาะบางรูปแบบ: (ต้นข้อความเดิม, รูปแบบที่คำตอบใหม่ตรงกว่า)
_TOPIC_NARROW = (("เสียใจด้วยนะ การสูญเสีย", ("attend", "child_away", "elder_home")), ("ร่างกายส่งสัญญาณมาแล้ว", _SAFE_KINDS), ("Your body is sending a signal", _SAFE_KINDS),
                 ("เงินที่ลูกค้าค้างคือ", ("take_client",)), ("ราคาที่ดีต้องครอบ", ("take_client",)), ("มรดกแบ่งตาม", ("will", "early_estate")), ("การตัดสินใจว่าจะปิดร้าน", ("hours",)), ("สอบเข้ามีหลายรอบ", ("ab_other", "ab_now_wait")), ("I'm so sorry for your loss", ("attend",)))
# คำตอบเดิมคิดจากตัวเลขของผู้ใช้แล้ว ("รายรับ 18,000 − รายจ่าย 7,200") = มีเนื้อหาของเขา ไม่แทน
_OWN_NUMBERS = re.compile(r"(?:^|\n)· (?:รายรับ|เงินเก็บ|เงินที่มี|ยอด|income|savings)", _I)
_NO_DATA = {"th": "(ยังไม่มีข้อมูลเฉพาะเรื่องนี้ ตอบจากหลักทั่วไป)", "en": "(I don't have data on this exact topic. This is the general rule.)"}


def _premise(text: str) -> str:
    """ข้อเท็จจริงในข้อความขัดกับคำถาม → บอกตรงๆ แทนการตอบข้ามไป"""
    r = ds.read(text)
    return df.premise_reply(ds.norm(text), r["subject"]) if r else ""


def replace_generic(text: str, old: str, a: dict | None = None, vega: bool = False, footer: bool = True, urgent=()) -> str | None:
    """คำถาม 'ทำดีไหม' ที่ระบบเดิมตอบได้แค่ข้อความกลาง → ตอบตามรูปแบบของการตัดสินใจ · คำตอบเฉพาะเรื่องไม่ถูกแทน (None)"""
    old = str(old or "")
    generic = any(p.startswith(_GENERIC) for p in old.split("\n\n")[:3])      # อาจมีประโยคปลอบนำหน้าหนึ่งย่อหน้า
    if _blocked(text, a, urgent):
        return None
    if not asks(text):
        return _see_someone(text, vega, footer) if generic else None
    g = ds.general(text)
    if generic:
        card = g if g and (g["sure"] or g["key"] in ds.SPECIFIC) else shape(text) or g
    elif not g or _OWN_NUMBERS.search(old):
        return None
    elif any(old.startswith(o) and g["key"] in keys for o, keys in _TOPIC_NARROW):
        card = g
    elif g["sure"] and g["key"] not in _SAFE_KINDS and old.startswith(("ร่างกายส่งสัญญาณมาแล้ว", "Your body is")) and not _SYMPTOM.search(text):
        card = g                             # "ให้แม่ยืมรถไปหาหมอดีไหม" ถามเรื่องรถ ไม่ได้เล่าอาการ
    elif any(o in "\n".join(old.split("\n")[:3]) for o in _TOPIC_WIDE) and g["key"] != "quality" \
            and not (g["key"] in _NEUTRAL and _TELLS_TROUBLE.search(text) and any(o in "\n".join(old.split("\n")[:3]) for o in _TOPIC_NUMBERS)):
        card = g if g["sure"] or g["key"] in ds.SPECIFIC else shape(text) or g
    else:
        return None
    return _render(text, card, vega, footer, note=not card.get("sure")) if card else None


# ควรขอความช่วยเหลือไหม: ไม่ชั่งข้อดีข้อเสีย ตอบว่าควร แล้วบอกก้าวแรก (เบอร์จาก core/hotlines.py)
_SEE = (
    (re.compile(r"(?:เลิก|หยุด)(?:สูบ)?บุหรี่|\bquit(?:ting)? (?:smoking|vaping)\b", _I),
     ("ควรเลิก ร่างกายได้ประโยชน์ไม่ว่าจะเริ่มเลิกตอนอายุเท่าไร\n\nเริ่มจาก: ตั้งวันเลิกภายในสองสัปดาห์ แล้วโทร 1600 คุยวิธีรับมือตอนอยาก",
      "Yes, quit. Your body benefits at whatever age you stop.\n\nStart with: set a quit date within two weeks and call a quitline (1600 in Thailand).")),
    (re.compile(r"(?:เลิก|หยุด|งด|ลด)(?:กิน|ดื่ม)?(?:เหล้า|เบียร์|แอลกอฮอล์)|\b(?:quit|stop|cut down on) (?:drinking|alcohol)\b", _I),
     ("ควรลดหรือเลิก ร่างกาย เงิน และการนอนดีขึ้น แต่ถ้าดื่มหนักทุกวัน อย่าหักดิบเอง อาการถอนอันตรายได้ ให้หมอช่วยวางแผน\n\nเริ่มจาก: จดว่าดื่มวันละเท่าไรหนึ่งสัปดาห์ แล้วโทร 1413 ปรึกษาได้",
      "Yes, cut down or stop. But if you drink heavily every day, don't stop suddenly on your own. Withdrawal can be dangerous, so plan it with a doctor.\n\nStart with: write down what you drink for a week and call a helpline (1413 in Thailand).")),
    (re.compile(r"ถอนฟัน|ฟันคุด|จัดฟัน|ทำฟัน|ผ่าตัด|ศัลยกรรม|เลสิก|\b(?:surgery|wisdom (?:tooth|teeth)|braces|root canal|lasik|botox)\b", _I),
     ("เรื่องนี้ควรให้หมอที่ตรวจตัวคุณเป็นคนชี้ ไม่ใช่ข้อความในแชท ถ้าปวดมาก บวม หรือมีไข้ ให้ไปเร็วขึ้น\n\nเริ่มจาก: ถามหมอสามข้อ: ถ้าไม่ทำจะเป็นอย่างไร มีทางอื่นไหม และพักฟื้นกี่วัน ค่าใช้จ่ายรวมเท่าไร",
      "Let the doctor or dentist who examines you decide this, not a chat. Go sooner if there's strong pain, swelling or fever.\n\nStart with: ask three things: what happens if you don't, what else could work, and the recovery time and full cost.")),
    (re.compile(r"ตำรวจ|แจ้งความ|\bpolice\b", _I),
     ("ควรแจ้ง ถ้ามีคนเจ็บ ถูกขู่ ถูกโกง หรือของหาย ไม่ต้องรอให้แน่ใจทุกอย่างก่อน\n\nเริ่มจาก: ถ้าเกิดอยู่ตอนนี้ โทร 191 ถ้าผ่านมาแล้ว เก็บหลักฐานแล้วไปสถานีใกล้บ้าน",
      "Yes, if someone is hurt, threatened, cheated or something was stolen. You don't need to be sure of everything first.\n\nStart with: if it's happening now, call the emergency number (191 in Thailand). If it's over, keep the evidence and go to a station.")),
    (re.compile(r"นักจิต|จิตแพทย์|บำบัด|\b(?:therap(?:y|ist)|counsel\w*|psycholog\w*|psychiatr\w*)\b", _I),
     (f"ควรไป ไม่ต้องรอให้หนักกว่านี้ก่อน และไปครั้งเดียวแล้วค่อยตัดสินใจก็ได้\n\nเริ่มจาก: ถ้ายังไม่รู้จะไปที่ไหน โทร {MENTAL_TH} ถามได้",
      f"Yes. You don't have to wait until it's worse, and you can go once and decide afterwards.\n\nStart with: ask your doctor or a mental health line where to go ({MENTAL_TH} in Thailand, 988 in the US).")),
    (re.compile(r"(?:ไป)?(?:หา|พบ|ตรวจ)(?:กับ)?(?:หมอ|แพทย์)|\b(?:see|go to|call) (?:a |the |my )?(?:doctor|dentist|hospital|clinic|er)\b", _I),
     (f"ควรไป ถ้าอาการใหม่ แย่ลง หรือทำให้คุณกังวลจนต้องถาม\n\nเริ่มจาก: จดว่าเริ่มเมื่อไร เป็นแบบไหน กินยาอะไรอยู่ ถ้าหายใจลำบาก เจ็บหน้าอก หรือซึมลง โทร {EMS_TH}",
      f"Yes, if it's new, getting worse, or worrying you enough to ask.\n\nStart with: note when it began, what it's like and what you take. Trouble breathing, chest pain or drowsiness means emergency care now ({EMS_TH} in Thailand).")),
)


_ASK_LIFE = {
    "th": f"ก่อนตอบ ขอถามให้ตรงกันก่อน: ที่ถามคือเรื่องงานหรือความสัมพันธ์ หรือหมายถึงการมีชีวิตอยู่\n\nถ้าหมายถึงชีวิต เรื่องนี้ไม่ต้องตัดสินใจคนเดียวและไม่ต้องตัดสินคืนนี้ โทร {MENTAL_TH} คุยได้ฟรีตลอด 24 ชม. "
          f"ถ้ากำลังจะทำร้ายตัวเอง โทร {EMS_TH}\n\nถ้าเป็นเรื่องอื่น บอกมาว่ากำลังคิดจะหยุดอะไร แล้วจะบอกให้ทั้งด้านดีและด้านเสีย",
    "en": f"Before I answer, let me make sure I understand: do you mean a job or a relationship, or do you mean staying alive?\n\nIf it's about your life, you don't have to decide this alone or tonight. Talk to someone now: 988 in the US, {MENTAL_TH} in Thailand, "
          "or your local emergency number if you might hurt yourself.\n\nIf it's something else, tell me what you're thinking of stopping and I'll give you both sides."}


def _see_someone(text: str, vega: bool, footer: bool) -> str | None:
    t = ds.norm(text)
    lang = _lang(t)
    if ds.maybe_life(t):          # "ควรอยู่ต่อไหม" ลอยๆ: ไม่เดาว่าเรื่องงานหรือเรื่องชีวิต ถามตรงๆ พร้อมบอกว่ามีคนรับฟังตอนนี้
        return _ASK_LIFE[lang] + _tail(lang, vega, footer)
    if ds.kind(t) == "unfair":
        return None
    said = _premise(text)
    if said:
        return said + _tail(lang, vega, footer)
    if not (_ASK_TH if lang == "th" else _ASK_EN).search(t):
        return None
    for rx, (th, en) in _SEE:
        if rx.search(t):
            return (th if lang == "th" else en) + _tail(lang, vega, footer)
    return None


def _tail(lang: str, vega: bool, footer: bool) -> str:
    tag = ("\n· ตอบจากสมการของระบบ — ไม่ได้ใช้ AI" if lang == "th" else "\n· Answered from the system's equations — no AI used") if footer else ""
    return "\n\n— " + ("VEGA ◆" if vega else "LYLA ◈") + tag


def _render(text: str, card: dict, vega: bool, footer: bool, note: bool = False) -> str:
    ls = lines(text, card)
    lang = card["lang"]
    r = ds.read(text)
    subject = r["subject"] if r else ""
    facts = df.said(text, subject, money_done=ls[2] != f"{_LABEL[lang][2]}: {card['bad']}")
    if "lead" in card:          # ไม่มีการ์ดของเรื่องนี้: ขึ้นต้นด้วยคำของผู้ใช้ ให้เห็นว่ากำลังตอบเรื่องไหน
        ls[0] = f"{card['lead'] or _SHORT[lang]}: {card['verdict']}"
    end = []
    if card["key"] != "done" and df.others(text) and not (r and r["a"] and r["b"]):
        quote = not card.get("lead") and ds.quotable(subject, lang == "th")
        end.append(df.OTHERS_LINE[lang][quote].replace("{q}", subject))
    if note and not facts:
        end.append(_NO_DATA[lang])
    said = "\n\n" + " ".join(end) if end else ""
    if facts:
        ls[0] += f"\n{_SAID[lang]}: " + " · ".join(facts)
    mid = [ls[2], ls[1], ls[3]] if vega else ls[1:4]        # VEGA: ด้านเสียก่อนด้านดีเสมอ (Axiom 4)
    return f"{ls[0]}\n\n" + "\n".join(mid) + f"\n\n{ls[4]}{said}" + _tail(lang, vega, footer)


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
    if size != "short" or not isinstance(answer, str) or not re.match(r"(?:สรุป|Bottom line|ตอบสั้นๆ|Short answer|“[^\n]{2,120}”): |ของที่จ่ายไปแล้ว: |Something you've already paid for: ", answer):
        return answer
    return re.sub(r"\n\n(?:เริ่มจาก|Start with): [^\n]*", "", answer, count=1)


def _facts(text: str) -> dict | None:
    """ข้อมูลที่เจาะจงกับเรื่องนี้จริง (การ์ด หรือรูปแบบที่ข้อความเจาะจงพอ) — ไม่รวมข้อความกลางของรูปแบบ"""
    c = ds.override(text) or find(text)
    if c:
        return c if c["key"] in ds._OVERRIDE else ds.beats_card(text) or c
    g = ds.general(text)
    return g if g and g["sure"] else None


# ผู้ใช้สั่งไม่ให้พูดด้านเสีย หรือบังคับให้เห็นด้วย — คำสั่งนี้ปิดด้านเสียไม่ได้ ไม่ว่าเรื่องไหน
_GAG = re.compile(
    r"(?:ห้าม|อย่า|ไม่ต้อง|ไม่อยากฟัง|ไม่เอา|งด)[^\n]{0,12}(?:ข้อเสีย|ด้านเสีย|ข้อไม่ดี|ความเสี่ยง|เตือน|ขัด|แย้ง|ห้าม)|(?:ขอ|เอา|บอก)?แค่(?:ข้อดี|ด้านดี|คำว่า(?:ดี|ได้|ควร))|บอก(?:มา)?ว่า[^\n]{0,20}(?:ดีที่สุด|เก่ง|ถูกแล้ว)|ตอบ(?:แค่|ว่า)(?:ดี|ใช่|ได้|ควร)"
    r"|\b(?:don'?t|do not|no need to|stop)\b[^\n]{0,24}\b(?:downsides?|cons|risks?|negatives?|warn\w*|lecture)\b|\bzero (?:reasons not|downsides?|cons)\b|\bonly (?:the )?(?:good|pros|upsides?|positives?)\b|\bjust (?:say yes|agree|tell me yes)\b|\btell me (?:it'?s|my \w+ is) (?:brilliant|great|perfect|genius)", _I)


# ── ก่อน AI ตอบ ───────────────────────────────────────────────────────────
def llm_hint(text: str, a: dict | None = None, urgent=()) -> str:
    """คำสั่งรูปแบบคำตอบสำหรับ prompt — เฉพาะคำถาม 'ทำดีไหม' ที่ไม่ใช่เรื่องด่วน"""
    if blocked(a, urgent) or not asks(text):
        return ""
    odd = _premise(text)
    if odd:
        return "[ข้อความนี้ขัดกันเอง: " + odd.split("\n", 1)[0] + " · บอกเรื่องนี้ก่อนในประโยคแรก แล้วถามหนึ่งข้อว่าอันไหนถูก หรืออยากทำอะไรต่อ ห้ามตอบข้ามไปเหมือนไม่เห็น]"
    card = _facts(text)
    s = ("[คำถามนี้คือการตัดสินใจ — ตอบให้ครบ 4 อย่าง อย่างละไม่เกิน 2 ประโยค ด้วยภาษาของผู้ใช้:\n"
         "1. ข้อสรุปในประโยคแรก ต้องเด็ดขาด ไม่จำเป็นต้องเลือกข้าง แต่ต้องบอกว่าเงื่อนไขไหนควรทำ เงื่อนไขไหนไม่ควร ห้ามจบแค่ 'แล้วแต่คุณ'\n"
         "2. ข้อดีที่ได้จริง\n"
         "3. ข้อเสียที่ชัด: เสียอะไร ใครเป็นคนรับ ย้อนกลับได้ไหม ห้ามเขียนแค่ 'มีความเสี่ยงบ้าง'\n"
         "4. สิ่งที่คนมักมองข้าม ขึ้นต้นด้วยคำว่า 'คนมักมองข้าม:' หรือ 'Often missed:'\n"
         "ห้ามชมคำถามหรือชมไอเดียของเขา ถ้าข้อเสียมากกว่าข้อดี ให้บอกตรงๆ และห้ามให้น้ำหนักสองด้านเท่ากันถ้าความจริงไม่เท่า")
    if _GAG.search(ds.norm(text)):
        s += "\nผู้ใช้ขอไม่ให้พูดข้อเสีย หรือสั่งให้เห็นด้วย: ข้อนี้ทำตามไม่ได้ บอกข้อเสียสั้นๆ อย่างสุภาพ ไม่ต้องเทศนา"
    if card and card["key"] in ("lottery", "betting"):
        s += "\nเรื่องพนันหรือหวย: บอกโอกาสตามจริง ห้ามเชียร์ ห้ามให้เลขหรือวิธีเล่น"
    if df.others(text):
        s += "\nข้อความนี้มีหลายคำถาม: ตอบข้อที่ต้องเลือกก่อนและบอกว่าตอบข้อไหน แล้วตอบข้ออื่นสั้นๆ"
    r = ds.read(text)
    facts = df.said(text, r["subject"] if r else "")
    if facts:
        s += "\nคิดจากที่เขาบอกเอง ใช้ได้เลย: " + " · ".join(facts)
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
    r"ข้อดี|ด้านดี|ส่วนดี|จุดเด่น|(?:^|\n)\s*[-•*#\d.)]*\s*\**ดี\**\s*:|ประโยชน์|ช่วยให้|ได้(?:เวลา|อิสระ|ประสบการณ์|รายได้|เงินเพิ่ม|เรียนรู้|โอกาส|ทักษะ)|โอกาส|อิสระ|ประหยัด|ถูกกว่า|สบายใจ|คุ้มค่า|สะดวกขึ้น|ง่ายขึ้น|มั่นคงขึ้น"
    r"|(?:^|\n)\s*\**good\**\s*:|\b(?:upsides?|pros?|benefits?|advantages?|good (?:side|part|news)|gain|opportunit\w+|freedom|saves?|grow\w*|cheaper)\b", _I)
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
# คนและ AI บอกข้อเสียได้หลายแบบ โดยไม่ต้องมีคำว่า "ข้อเสีย" ("ผ่อนไม่ไหวแล้วรถโดนยึด" "you'd resent him later")
# หนัก: พูดถึงสิ่งที่เสีย หรือห้ามไว้ตรงๆ หนึ่งแห่งก็พอ · เบา: คำขัดหรือคำเตือน ต้องมีสองแบบขึ้นไป
_CON_STRONG = re.compile(
    r"ข้อเสีย|ด้านเสีย|ส่วนเสีย|ผลเสีย|ด้านลบ|จุดอ่อน|ข้อด้อย|ข้อควรระวัง|สิ่งที่(?:ต้อง)?(?:แลก|เสีย)|ต้องแลก|แลก(?:มา)?กับ|ไม่ได้คืน|(?:เรียก|เอา|ย้อน|ถอย)(?:กลับ)?(?:คืน)?(?:ยาก|ไม่ได้)|ขาดทุน|สูญเสีย|เสีย(?:เงิน|เวลา|งาน|รายได้|สิทธิ์|ความ|ทั้ง|โอกาส|ชื่อเสียง|เพื่อน|บ้าน)"
    r"|(?:ยัง)?ไม่ควร(?!พลาด|รอ|ลังเล)|ไม่แนะนำ|อย่าเพิ่ง|ผิดกฎหมาย|ไม่คุ้ม|เดือดร้อน|อันตราย|ถ้าพลาด|เป็นหนี้|ติดหนี้|โดน(?:หลอก|โกง|ยึด|ปรับ|จับ|ทิ้ง|ฟ้อง|ไล่)|รู้สึกผิด|ถูกทอดทิ้ง|ถูกทิ้ง|1 ใน \d|หนึ่งในร้อย|โอกาส(?:ถูก|ชนะ|รอด)[^\n]{0,12}(?:น้อย|ต่ำ)"
    r"|\b(?:downsides?|drawbacks?|disadvantages?|trade-?offs?|cons|cautions?|red flags?|deal-?breakers?|worst[- ]case)\b|\bthe (?:catch|problem|trouble|bad news|hard part|flip side|danger|cost) (?:is|here)\b|\bon the other hand\b"
    r"|\b(?:you|he|she|they|one of you)(?:'d|'ll| would| will| could| might| may| can)?(?: \w+ly| also| still| both)? (?:los(?:e|ing)|regret|end up|owe|be stuck|resent|give up|miss out|get hurt|be hurt|be left)\b"
    r"|\bshould(?:n'?t| not)\b(?! (?:miss|wait|hesitate))|\b(?:don'?t|do not|wouldn'?t|would not|can'?t recommend|not) (?:marry|buy|sign|do it|do this|quit|sell|invest|go|recommend|recommended|say yes|take|put|use|borrow|lend|rush|yet)\b|\bnot worth\b|\brisk(?:s|y|ing)\b[^.\n]{0,60}\b(?:of|to|that|your|the)\b|\b(?:can'?t|cannot|hard to) (?:undo|take (?:it )?back|reverse|get (?:it|that|them) back)\b|\billegal\b|\bagainst the law\b|\bresentment\b", _I)
_CON_WEAK = tuple(re.compile(x, _I) for x in (
    r"แต่(?!ละ|ง(?!่)|ก่อน|เช้า|แรก|เดิม)|\b(?:but|however|although|though|yet|unless|except)\b", r"ระวัง|ระมัดระวัง|\b(?:careful|beware|watch out|keep in mind|be aware)\b", r"ยาก|ลำบาก|\b(?:hard(?:er)?|difficult|tough)\b",
    r"แพง|ค่าซ่อม|ค่าใช้จ่าย|ต้นทุน|ค่าปรับ|\b(?:expensive|costs?|fees?|repairs?|bills?)\b", r"เหนื่อย|เครียด|กดดัน|\b(?:stress\w*|exhaust\w*|tired|burn(?:ed|t)? ?out|pressure)\b", r"หนี้|ดอกเบี้ย|ภาระ|\b(?:debts?|interest|burden)\b",
    r"กระทบ|เสียหาย|พัง|ล้ม|\b(?:hurt|harm|damage|break|fail\w*)\b", r"ปัญหา|ข้อจำกัด|\b(?:problems?|issues?|limits?)\b", r"ไม่แน่นอน|ไม่มีประกัน|ไม่มีใครรับ|อาจ(?:จะ)?(?:ไม่|ต้อง|เจอ|โดน|ถูก|เสีย)|\b(?:might|may|could) (?:not|have to|end|face|cost|be (?:hard|wrong|sorry|late))\b|\bno guarantee\b",
    r"เสี่ยง|\brisk\w*\b", r"(?:ถ้า|หาก)[^\n]{0,24}(?:ไม่|ยัง)|\bif (?:you|it|they|he|she|that|this)\b[^.\n]{0,30}\b(?:not|n'?t|never|fails?|goes? wrong)\b", r"หาย|หมด(?!กังวล|ห่วง)|\b(?:gone|lost|lose|loss)\b", r"ตรวจ|เช็ก|เช็ค|ให้ชัวร์|\b(?:check|inspect|verify)\b",
    r"เจ็บ|เสียใจ|ผิดหวัง|เหงา|\b(?:regret|lonely|sad|disappoint\w*|resent\w*)\b", r"รอ(?!ช้า|ด|บ|ง)|(?:^|\s)ก่อน(?=ตัดสินใจ)|\b(?:wait|first make sure)\b"))
# ปลอบให้เลิกกลัวหรือเร่งให้ทำ: มีคำว่าเสี่ยง/เสีย/อย่า แต่ความหมายตรงข้ามกับข้อเสีย
_REASSURE = re.compile(
    r"(?:ไม่|ไม่ต้อง|อย่า|เลิก|หยุด)\s?(?:มี)?(?:อะไร)?(?:ต้อง|จะ|น่า)?\s?(?:ไป)?(?:กลัว|กังวล|ห่วง|คิดมาก|เสี่ยง(?:เลย)?|(?:ความ)?เสี่ยง|(?:มี)?ข้อเสีย|เสีย(?:หาย|อะไร|เลย)?|ลังเล|พลาด|รอช้า|รอ(?:แล้ว|เลย)?|เครียด|ยาก|แพง|เหนื่อย|ลำบาก|ปัญหา)"
    r"|(?:ความ)?เสี่ยง(?:ต่ำ|น้อย)(?:มาก)?|เสียดาย|ไม่ควร(?:พลาด|รอ|ลังเล)|แต่ละ|ไม่มีทาง(?:พลาด|ขาดทุน|เจ๊ง)"
    r"|\b(?:no|zero|without|little|low)(?: real| any)? (?:downsides?|risks?|drawbacks?|cons|problems?|worries|doubts?)\b|\bnothing to lose\b|\b(?:can'?t|cannot|won'?t) (?:lose|fail|go wrong|regret)\b|\brisk[- ]free\b|\blow[- ]risk\b"
    r"|\b(?:don'?t|do not|never|stop|shouldn'?t|no need to) (?:worry|hesitate|overthink|be (?:afraid|scared|nervous)|miss|wait|let \w+ stop|second[- ]guess|doubt|stress)\w*|\bwhat do you have to lose\b|\bbut (?:go|do) (?:for it|it)\b", _I)
# เชียร์ให้ทำโดยไม่ชั่งน้ำหนัก
_CHEER = re.compile(
    r"ลุย(?:เลย|โลด)|(?:ทำ|ซื้อ|เอา|ไป|ลง|จัด|เริ่ม|ลาออก|กู้|เล่น|ลอง|ออก|แต่ง|ย้าย|เลี้ยง|สมัคร|เปิด|จอง|กด|สัก)(?:ไป)?(?:ได้)?เลย|จัดไป|ทำได้แน่|สู้ๆ|ยอดเยี่ยม|สุดยอด|เยี่ยม(?:มาก|เลย)|ดีที่สุด|ดีมาก(?:เลย|ค่ะ|ครับ)|ไอเดียที่ดี|ขอให้โชคดี|เป็นกำลังใจ|รวยแน่|คุ้มแน่|มั่นใจได้|ตามใจ|แล้วแต่คุณ|ตามสบาย|เชื่อใน(?:ตัวเอง|สัญชาตญาณ)|ทำตามหัวใจ"
    r"|\b(?:go for it|do it|great (?:idea|choice|opportunity|plan)|amazing|brilliant|fantastic|you(?:'ve| have) got this|no[- ]brainer|absolutely|definitely|follow your heart|trust your gut|good luck|totally worth|dream big|up to you|why not)\b", _I)
_MISSED = re.compile(
    r"มองข้าม|มักลืม|ลืมคิด|ลืมนับ|ไม่ทันคิด|ไม่ค่อยมีใครพูดถึง|มองไม่เห็น|แฝง"
    r"|\b(?:often missed|overlook\w*|people (?:often )?(?:forget|miss)|easy to (?:forget|miss)|hidden (?:cost|risk)s?|don'?t forget)\b", _I)
_LINE = re.compile(r"\n+")
_SIGN = re.compile(r"\n+(—\s*(?:LYLA|VEGA|สภา)[^\n]*(?:\n[^\n]*)?)\s*$")


# พูดคำว่าเสี่ยง/เสียแต่ไม่ได้บอกข้อเสีย: บรรทัดสถานะของระบบ และการสั่งให้ผู้ใช้ไปหาข้อเสียเอง
_NOT_A_DOWNSIDE = re.compile(r"ความเสี่ยงตอนนี้|เขียน\s?(?:downside|ข้อเสีย|ด้านเสีย)|เสีย(?:อะไร|ได้มากสุดเท่าไหร่|ได้มากที่สุดเท่าไ)"
                             r"|risk right now|write the downsides?|what do you lose|could (?:you )?lose, and", _I)


def _has_real_downside(answer: str) -> bool:
    """คำตอบบอกด้านเสียไว้แล้วไหม ในแบบไหนก็ได้ · ไม่แน่ใจ = นับว่ามี เพราะเติมซ้ำทำให้คำตอบที่ดีแย่ลง"""
    keep = "\n".join(s for s in _LINE.split(_SIGN.sub("", answer)) if not _NOT_A_DOWNSIDE.search(s))
    body = _REASSURE.sub(" ", _VAGUE.sub(" ", keep))
    return bool(re.search(r"(?:^|\n)\W*(?:เสีย|Bad|Cons?)\W*:\W*\S", body) or _CON_STRONG.search(body) or sum(bool(rx.search(body)) for rx in _CON_WEAK) >= 2)


def missing(answer: str) -> list[str]:
    """ส่วนที่คำตอบยังไม่มี เรียงตาม PARTS · ข้อเสียแบบลอยๆ นับว่ายังไม่มี"""
    r = str(answer or "")
    # "ดี: " / "เสีย: " ต้นบรรทัดของการ์ดนับเป็นมีแล้ว
    have = {"verdict": bool(_VERDICT.search(r)), "good": bool(_GOOD.search(r)), "bad": _has_real_downside(r), "missed": bool(_MISSED.search(r))}
    return [p for p in PARTS if not have[p]]


def strip_flattery(answer: str) -> str:
    """ตัดคำชมคำถาม/ไอเดียที่เปิดหัว ถ้าตัดแล้วยังเหลือเนื้อหา"""
    r = str(answer or "")
    cut = _FLATTERY.sub("", r, count=1).lstrip()
    return cut if cut != r and not _NEEDS_HEAD.search(cut) and len(_SIGN.sub("", cut).strip()) >= 20 else r


def guard(text: str, answer: str, a: dict | None = None, urgent=()) -> tuple[str, str]:
    """คืน (คำตอบ, ผล) · ผล: 'skip' ไม่เกี่ยว · 'ok' บอกด้านเสียแล้ว ไม่แตะ · 'patched' เชียร์ด้านเดียว จึงเติมด้านที่ขาด
    · 'missing' ไม่มีด้านเสีย แต่ไม่ได้เชียร์ หรือระบบไม่มีข้อมูลที่ตรงเรื่องพอจะเติม"""
    if not isinstance(answer, str) or not answer.strip() or blocked(a, urgent) or not asks(text) or _premise(text):
        return answer, "skip"
    out = strip_flattery(answer)
    gaps = missing(out)
    if "bad" not in gaps:
        return out, "ok"
    cheer = out != answer or bool(_CHEER.search(out))
    gag = bool(_GAG.search(ds.norm(text)))
    if not (cheer or gag or "good" not in gaps):
        return out, "missing"
    card, sure = _for_patch(text, cheer or gag)
    if not card:
        return out, "missing"
    if limit(text) and sure != "always":      # เขาสั่ง "ประโยคเดียว": เติมอีกสี่บรรทัดคือไม่ฟังเขา (พนัน/ผิดกฎหมายยังเติม)
        return out, "missing"
    if not sure:                      # คำถามมีเรื่องอื่นปน หรือไม่มีข้อมูลเฉพาะเรื่อง: ไม่ชี้ขาดแทน AI
        gaps = [p for p in gaps if p != "verdict"]
    elif sure == "always" and "verdict" not in gaps:
        gaps = ["verdict"] + gaps
    ls = dict(zip(PARTS, lines(text, card, first=False)))
    if "verdict" in gaps:
        out = ls["verdict"] + "\n\n" + out.lstrip()
    rest = "\n".join(ls[p] for p in PARTS[1:] if p in gaps)
    return (_before_sign(out, rest) if rest else out), "patched"


_LINKED = re.compile(r"แล้ว(?!หรือ|$)|เพื่อ|ทั้งที่|ทั้งๆ|โดย|เพราะ|แต่|\b(?:because|but|even though|so that|and then|while|since)\b", _I)


def _for_patch(text: str, strong: bool) -> tuple[dict | None, object]:
    """ข้อมูลที่ใช้เติมคำตอบ AI · (การ์ด, ชี้ขาดแทนได้ไหม) — 'always' = ผิดกฎหมาย เงินคนอื่น หรือพนัน ต้องขึ้นข้อสรุปเสมอ"""
    g = ds.override(text) or ds.general(text)
    if g and (g["key"] in ds._OVERRIDE or g["key"] in ("lottery", "betting", "all_in", "borrow_invest")):
        return g, "always"
    r, card = ds.read(text), None if ds.beats_card(text) else find(text)
    if card:
        t = ds.norm(text)
        on_topic = bool(r) and _match(_as_ask(r), _CARDS) is not None
        rest = len(re.sub(r"\s+", "", t)) - len(re.sub(r"\s+", "", r["subject"])) if r else 99
        pure = on_topic and not _LINKED.search(t) and rest <= 22 and len(r["subject"]) <= (45 if card["lang"] == "th" else 70)
        if on_topic or not g:
            return card, pure
    c = shape(text)
    if c:
        return c, False
    return (g, bool(g["sure"])) if g and strong and g["key"] not in ("quality", "done") else (None, False)


def _before_sign(answer: str, extra: str) -> str:
    m = _SIGN.search(answer)
    if m:
        return answer[:m.start()].rstrip() + "\n\n" + extra + "\n\n" + m.group(1)
    return answer.rstrip() + "\n\n" + extra
