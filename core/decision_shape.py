"""
core/decision_shape.py — คำถาม "ทำดีไหม" ของเรื่องที่ไม่มีการ์ด: ตอบจากรูปแบบของทางเลือก ด้วยคำของผู้ใช้เอง

เดิมเรื่องที่ไม่มีการ์ด (core/two_sides_cards.py) ราวครึ่งหนึ่งได้ข้อความกลางเดียวกันทุกตัวอักษร
หรือได้แม่แบบของเรื่องอื่น ("พาแม่ไปบ้านพักคนชราดีไหม" ได้คำตอบเรื่องความเหงา)
คนถามได้ไม่จำกัดเรื่อง แต่สิ่งที่ต้องแลกมีไม่กี่แบบ: ซื้อ ขาย พูด เซ็น รับ เลิก ย้าย ไป ให้คนอื่นทำ A หรือ B

ขั้นตอน:
  read()    แยกข้อความเป็น "เรื่องที่ถาม" (subject) กับสองทางเลือก (A/B) — ใช้คำของผู้ใช้ ไม่แปลความ
  kind()    จับรูปแบบจากการกระทำที่ขึ้นต้นเรื่องที่ถาม ไม่ค้นคำกลางประโยค ("ทุเรียน" ไม่ใช่ "เรียน")
  general() คืนการ์ด 5 ช่องแบบเดียวกับ two_sides_cards พร้อม lead = คำของผู้ใช้

กติกา: ข้อความต้องจริงกับทุกเรื่องในรูปแบบนั้น · ไม่รู้จริงให้บอกว่าไม่รู้ (SURE = เรื่องที่ข้อความเจาะจงพอแล้ว)
ผิดกฎหมาย หลอกคนอื่น หรือใช้เงินคนอื่น มาก่อนรูปแบบอื่นเสมอ และไม่เลือกให้ทำ
"""
from __future__ import annotations

import re

from core import decision_facts as df
from core.danger_talk import check_first, hands_over
from core.decision_shape_text import AB, KINDS
from core.word_sense import settle as _settle

_I = re.I
_TH = re.compile(r"[฀-๿]")

# ── ทำให้คำถามที่พิมพ์ผิด ภาษาถิ่น หรือปนอังกฤษ อ่านได้เหมือนกัน (ใช้จับรูปแบบเท่านั้น) ──────────
_FIX_TH = (
    (re.compile(r"([฀-๿])\1{2,}"), r"\1"),
    (re.compile(r"ไม๊|มั๊ย|ม้าย|หม้าย|ไม้(?=\s*[?？]*\s*$)|มัย(?=\s|$|\?)|ไหมม+|รึป่าว|หรือป่าว|หรือปล่าว|รึปล่าว"), "ไหม"),
    (re.compile(r"(?<=[ก-๙])\s?(?:บ่(?:น้อ|นิ|หนอ)?|ก่อ)(?=\s*[?？!.~ๆ]*\s*$)"), "ไหม"),
    (re.compile(r"(?<=ดี)\s?(?:หวา|น้อ|เน้อ|หล่าว)(?=\s*[?？!.~]*\s*$)"), ""),
    (re.compile(r"(?:กุ้|กู่)(?=เงิน|ตัง|ธนาคาร|ซื้อ)"), "กู้"), (re.compile(r"ชื้อ|ชืัอ|ซื่อ(?=บ้าน|รถ|ทอง|ของ|หุ้น|มือถือ|ที่ดิน|คอนโด)"), "ซื้อ"),
    (re.compile(r"\bworth it\s*(?:กว่า|ไหม|มั้ย|ป่าว|ปะ|ป่ะ)", _I), "คุ้มไหม"), (re.compile(r"(?:อันไหน|ทางไหน|แบบไหน)\s*make sense\s*กว่า", _I), "อันไหนดีกว่า"),
    (re.compile(r"\s?\binvest(?:ing)?\b\s?(?:ใน\s)?", _I), "ลงทุน"), (re.compile(r"(?<![a-z])(?:crypto|bitcoin|btc)(?![a-z])", _I), "คริปโต"), (re.compile(r"(?<![a-z])freelance(?![a-z])", _I), "ฟรีแลนซ์"), (re.compile(r"\bupgrade\b", _I), "อัปเกรด"), (re.compile(r"\bquit\b|\bresign\b", _I), "ลาออก"),
)
_DIALECT = re.compile(r"เฮ็ด|ข่อย|อ้าย|เอื้อย|บ่(?:อยาก|ยอม|มี|ได้)|สิ(?:ซื้อ|ไป|ขาย|เฮ็ด|เอา|ให้)|เปิ้น|จั่ง|หวา\s*$|บัง(?=ว่า)|ฉาน")
_DIALECT_WORDS = ((re.compile(r"เฮ็ด"), "ทำ"), (re.compile(r"ข่อย"), "ผม"), (re.compile(r"(?:^|(?<=\s)|(?<=ผม)|(?<=เรา))สิ(?=[ก-ฮเแโใไ])"), "จะ"), (re.compile(r"ผู้บ่าว"), "แฟน"),
                  (re.compile(r"(?:อ้าย|บัง|เอื้อย)ว่า(?=น้อง|ผม|ฉัน|ฉาน)"), ""), (re.compile(r"เมือ(?=บ้าน)"), "กลับ"), (re.compile(r"บ่(?=อยาก|ยอม|มี|ได้|เคย)"), "ไม่"))
_FIX_EN = ((re.compile(r"\b(?:shoud|shuold|sould|shold|shuld)\b", _I), "should"), (re.compile(r"\b(?:jbo|jobb)\b", _I), "job"), (re.compile(r"[’‘]"), "'"), (re.compile(r"\bshld\b", _I), "should"))


def norm(text: str) -> str:
    t = _settle(str(text or ""))           # "ทัวร์ไฟไหม้" ไม่ใช่เรื่องไฟที่ห้ามชั่งข้อดีข้อเสีย (core/word_sense.py)
    if _TH.search(t):
        if _DIALECT.search(t):
            for rx, to in _DIALECT_WORDS:
                t = rx.sub(to, t)
        for rx, to in _FIX_TH:
            t = rx.sub(to, t)
    else:
        for rx, to in _FIX_EN:
            t = rx.sub(to, t)
    return t


# ── หาเรื่องที่ถาม ────────────────────────────────────────────────────────
_P = r"(?:ไหม|มั้ย|หรือเปล่า|รึเปล่า|หรือไม่|ป่าว|ป่ะ|ปะ)"
_END_TH = re.compile(r"\s?(?:จะ|ก็|มัน|(?<=\s)ทำ)?\s?(?:ดี|คุ้ม|โอเค|เหมาะ|เวิร์ก|เวิร์ค|ไหว|เอา)(?:กว่า|จริง|แล้ว|กัน|มาก)?\s?" + _P)
_SHOULD_TH = re.compile(r"(?:สมควร|ควร)(?:จะ|ต้อง)?\s?(?!ทำ(?:ยังไง|อย่างไร|อะไร|ไง))([^\n?？]{2,160}?)\s?" + _P + r"(?P<tail>\s?(?:ว่า|หรือ)[^\n?？]{2,60})?")
_SHOULD_OR_TH = re.compile(r"(?:^|\s|ผม|ฉัน|เรา|หนู|พี่|ตกลง)ควร(?:จะ)?\s?((?!ทำ(?:ยังไง|อย่างไร|อะไร))[^\n?？]{2,60}?(?:หรือ|รึ)(?!เปล่า|ไม่|ยัง)[^\n?？]{2,50}?)(?:ครับ|คะ|ค่ะ|นะ|ดี)*\s*[?？]*\s*$")
_WHICH_TH = re.compile(r"\s*(?:เลือก|เอา|ไป|ซื้อ|ทำ|เรียน|กิน|ใช้)?\s?(?:อะไร|อันไหน|ทางไหน|แบบไหน|ตัวไหน|ที่ไหน|อย่างไหน|แบบใด)\s?(?:ก่อน)?\s?ดี(?:กว่า)?(?:กัน)?")
_AB_END_TH = re.compile(r"\s?(?:จะ|ก็|มัน)?\s?ดี(?:กว่า(?:กัน)?)?(?=\s|$|[?？]|ครับ|คับ|ค่ะ|คะ|นะ|ล่ะ|ละ|อะ|อ่ะ|วะ|ว่ะ|ฮะ|จ๊ะ|จ้า|เพราะ|สำหรับ|ถ้า)")
_OR_TH = re.compile(r"\s?(?:หรือว่า|หรือจะ|หรือ|(?<=\s)รึ(?![่้๊๋กบ]))(?!เปล่า|ป่าว|ไม่(?=[\s?？]|$)|ยัง(?=[\s?？]|$))\s?")
_OR_MIX = re.compile(r"\s+(?:vs\.?|or|versus)\s+", _I)
_LEAD_TH = re.compile(r"^(?:(?:งั้น(?:ก็)?|คือ|พอดี|ผม|ฉัน|หนู|เรา|พี่|กู(?!้)|ดิฉัน|ลุง|ป้า|น้อง|ช่วยบอกที|ช่วยคิดที|ขอถาม|อยากถามว่า|อยากรู้ว่า|คิดว่า|ว่า|ถ้า|ควร|สมควร|จะ|อยาก|ต้อง|คิดจะ|กำลังจะ|กำลังคิดจะ|กำลัง|ลังเลว่าจะ|ลังเล|ตัดสินใจว่าจะ|ลอง|ตกลง|สรุป|เลือก(?!ตั้ง|เรียน|ซื้อ))\s?)+")
_POLITE = re.compile(r"\s?(?:ครับ|คับ|ค่ะ|คะ|นะ|จ้า|จ๊ะ|ฮะ|หน่อย)+\s*$")
_SHOULD_EN = re.compile(r"\b(?:should|shall) (?:i|we)\s+(?:(?:just|really|even|still|actually|ever|both|also|maybe|probably|finally) )*([^\n?!.;]{2,160})", _I)
_BARE_EN = re.compile(r"\bshould (?:i|we)(?: (?:do it|go for it|just do it|do that))?\s*[?!.]*\s*$", _I)
_WANT_EN = re.compile(r"\b(?:i|we)(?:'m| am|'re| are)? (?:really |just )?(?:want(?:ing)? to|thinking (?:of|about)|planning to|considering|tempted to|about to)\s+([^\n?!.;,]{3,100})", _I)
_TORN_EN = re.compile(r"\b(?:can'?t (?:decide|choose)|torn|deciding|choosing|undecided)\b[^\n:]{0,20}?(?:[:,]| between)\s*(?:whether to |to )?([^\n?!.;]{2,80}?)\s+(?:or|and|vs\.?)\s+([^\n?!;]{2,80})", _I)
_ISIT_EN = re.compile(r"\bis it (?:worth(?: it)?|wise|smart|ok(?:ay)?|fine|crazy|stupid|dumb|a (?:good|bad) idea|a mistake|too late)(?: (?:to|for me to|if i))?\s+([^\n?!.;]{3,160})", _I)
_GOOD_EN = re.compile(r"^(?:is|are) ((?:this|that|these|the)\b[^\n?]{3,60}?) (?:any )?good(?: for \w+)?\s*\??$", _I)
_WORTH_EN = re.compile(r"\b(?:is|are|would)\s+([^\n?!.;]{3,80}?)\s+(?:be )?(?:worth it|a (?:good|bad|smart) (?:idea|buy|deal|investment|choice|move))\b", _I)
_AGREE_EN = re.compile(r"\b(?:agree|say|tell me)\b[^\n?!.;]{0,30}?\bi should\s+([^\n?!.;,]{2,80})", _I)
_OR_EN = re.compile(r"\s+(?:or|vs\.?|versus)\s+(?!not\b|no\b)", _I)
_OR_Q_EN = re.compile(r"^(?!(?:is|are|was|were|do|does|did|what|who|when|where|why|how|can|could|will|would|has|have|any)\b)([^\n?]{2,80}?\s(?:or|vs\.?|versus)\s[^\n?]{2,70})\?+\s*$", _I)
# สั่งให้เห็นด้วยหรือให้แต่ด้านดี ก็ยังเป็นการตัดสินใจ
_IDEA_EN = re.compile(r"\bmy (?:\w+ )?(?:plan|idea) is \w+\s*[:,\-]\s*([^\n]{3,80})|\bis (my (?:\w+ ){0,2}(?:idea|plan)) (?:stupid|dumb|good|bad|crazy|any good|terrible|smart)|\breasons? to (?!not\b)([^\n?.]{3,50}?)(?= and\b|[?.]|$)", _I)
_PROSCONS = re.compile(r"ข้อดี(?:กับ|และ|\s)?ข้อเสีย(?:ของ|เรื่อง)?(?:การ)?\s?([^\n?？]{2,60})|\bpros and cons of\s+([^\n?!.;]{3,80})", _I)

_ASCII_SPACE = re.compile(r"\s+")


def _clean(s: str) -> str:
    s = _ASCII_SPACE.sub(" ", str(s or "")).strip(" \t,.:;!?？~-–—\"'“”")
    return _POLITE.sub("", s).strip(" ,.:;!?？")


def _clauses(s: str) -> list[str]:
    """ภาษาไทยเว้นวรรคระหว่างประโยคย่อย"""
    s = s.split("\n")[-1].strip()
    return [p for p in re.split(r"(?<=[฀-๿)])\s+(?=[฀-๿(])", s) if p.strip()]


def _last_clause(s: str) -> tuple[str, str]:
    """(เรื่องที่ถาม, เรื่องที่เล่าก่อนหน้า) · "แกจะเลิกแล้ว รับช่วงต่อร้านอา" → ("รับช่วงต่อร้านอา", "แกจะเลิกแล้ว")"""
    parts = _clauses(s)
    if len(parts) <= 1:
        return s.split("\n")[-1].strip(), ""
    for i in range(len(parts) - 1, -1, -1):                 # ท่อนท้ายสุดที่เป็นการกระทำ พร้อมส่วนขยายที่ตามมา
        if _VERB_TH.match(_LEAD_TH.sub("", parts[i])):
            return " ".join(parts[i:]), " ".join(parts[:i])
    return parts[-1] if len(parts[-1]) >= 5 else " ".join(parts[-2:]), " ".join(parts[:-1])


# การกระทำที่ขึ้นต้นเรื่องที่ถามได้ — ไม่ขึ้นต้นด้วยคำพวกนี้ = ถามคุณภาพของสิ่งของ ("ครีมตัวนี้ดีไหม") ไม่ใช่ถามว่าควรทำไหม
_VERB_TH = re.compile(
    r"(?:ไม่|เพิ่ม|รีบ|แอบ|ยอม|ช่วย|ได้|อยู่ดีๆ|หัน|ตัดสินใจ|กลับ)?(?:ซื้อ|ขาย(?!ดี)|เช่า|ยืม|กู้|ผ่อน|จ่าย|โอน|ออก(?!แบบ)|ลา(?=ออก|พัก|เรียน|บวช|งาน)|เลิก|หยุด|ย้าย|เปลี่ยน|ไป(?!รษ)|มา(?!ม่า|ส์|สก์|สคาร|ร์|ตรฐาน)|กลับ|พา(?!เลต|สต|ย|ร์)|ส่ง|เอา|ให้|รับ"
    r"|ยอม|บอก|พูด|ถาม|เล่า|ทัก(?!ษ)|ตอบ|โทร(?!ศัพท์|ทัศน์)|ขอ(?!ง|น|บ)|เซ็น|ลงชื่อ|ฟ้อง|สู้|ทำ(?!เล)|เปิด|ปิด|เริ่ม|ลอง|เรียน|สอบ|สมัคร|ลง|เลี้ยง|ปลูก|สร้าง|รื้อ|ต่อ|ติด|จ้าง|แบ่ง|แยก|รวม|เก็บ|ทิ้ง|คืน(?!นี้|วัน)|ใช้"
    r"|กิน|ดื่ม|นอน|ตื่น|อ่าน|ดู|เล่น|ใส่|ตัด|ย้อม|สัก(?!คน|วัน|ที|นิด|หน่อย|อัน|ตัว|ครั้ง|พัก|การ)|เจาะ|แต่ง|มีลูก|มีแฟน|คบ|จีบ|หย่า|อภัย|ยก|ง้อ|ถอน|ปล่อย|แลก|จอง|เลือก|รอ(?!ง|บ|ย)|อยู่|ชวน|เชิญ|แจ้ง|รายงาน"
    r"|โพสต์|ลบ|บล็อก|เล่นแชร์|เปียแชร์|เป็น|ขับ|ขี่|นั่ง|เดิน|วิ่ง|จำนำ|จำนอง|กด|เข้า|เพิ่ม|ลด|ขึ้น|ซ่อม|อัปเกรด|อัพเกรด|ฝาก|เลื่อน|พัก(?!ผ่อนที่)|บวช|บริจาค|จด|ถือ|แก้|จัด|ตาม|เชื่อ|ลุย|ทน|วาง|หา|ร่วม|เข้าร่วม|คุย|เตือน"
    r"|ตั้ง|ยกเลิก|แชร์|หาร|สอน|สลับ|ปฏิเสธ|เวนคืน|deploy|release|push|sell|buy|รูด|ถ่าย|เผา|ฉีด|ล้าง|เคลม|ดรอป|หุ้น(?=กับ)|ลงทุน|เสี่ยง|ทุ่ม|แฉ|เปิดเผย|สารภาพ|โกหก|หลอก|การุณยฆาต|ปิดบัง|ค้ำ|ขยาย|ถม|ขุด|เกษียณ)", _I)


def read(text: str) -> dict | None:
    """{"lang","subject","a","b","action"} · หาเรื่องที่ถามไม่เจอ = None"""
    t = norm(text)
    if _TH.search(t):
        return _read_th(t)
    return _read_en(t)


def _pack(lang, subject, a="", b="", action=True, context=""):
    subject, a, b = _clean(subject), _clean(a), _clean(b)
    if lang == "th" and re.search(r"(?:ฤกษ์|ดวง|ผล|ข่าว)ไม่$", subject):      # "เพราะฤกษ์ไม่ดีไหม": คำว่าดีเป็นของเรื่องที่เล่า
        subject += "ดี"
    if lang == "th":                 # "เข้ากะดึกวันละ 300 เอาดีไหม": คำกริยาลอยท้ายไม่ใช่ส่วนของเรื่อง
        subject = re.sub(r"(?<=[^\s]{5})\s(?:เอา|ทำ|ไป|รับ|ซื้อ|ลง|ให้)$", "", subject)
    if len(subject) < 2 and not (a and b):
        return None
    return {"lang": lang, "subject": subject, "a": a, "b": b, "action": action, "context": _clean(context)}


def _split_ab(s: str):
    m = _OR_TH.search(s) or _OR_MIX.search(s)
    if not m:
        return None
    a, b = _LEAD_TH.sub("", _last_clause(s[:m.start()])[0]), _LEAD_TH.sub("", s[m.end():].strip())
    a = re.sub(r"^[^\n]*(?:เล|คิด(?:อยู่)?|ตัดสินใจ(?:ไม่ถูก)?|กำลัง)(?:ว่าจะ|ระหว่าง|จะ)", "", a)
    a = re.sub(r"\s?" + _P + r"$", "", a)
    b = re.split(r"(?<=[฀-๿])\s+(?=[฀-๿])", b)[0] if len(b) > 40 else b
    a, b = _clean(a), _clean(b)
    return (a, b) if a and b and len(a) <= 80 and len(b) <= 60 else None


def _read_th(t: str) -> dict | None:
    m = _PROSCONS.search(t)
    if m and not re.match(r"(?:แบบ)?(?:ตรง|ชัด|หน่อย|สั้น|ให้|ด้วย|ที|มา)", m.group(1) or ""):      # "ขอข้อดีข้อเสียตรงๆ" ไม่ได้บอกว่าของเรื่องอะไร
        return _pack("th", m.group(1) or m.group(2) or "")
    # A กับ B อันไหนดี / A หรือ B ซื้ออะไรก่อนดี
    w = _WHICH_TH.search(t)
    if w:
        head = t[:w.start()].split("\n")[-1].strip()
        ab = _split_ab(head)
        if not ab:
            k = re.search(r"\s?(?:กับ|และ)\s?", head)
            ab = (_LEAD_TH.sub("", _clean(_last_clause(head[:k.start()])[0])), _clean(head[k.end():])) if k else None
        if ab and ab[0] and ab[1]:
            return _pack("th", " หรือ ".join(ab), *ab)
        return None
    m = _SHOULD_TH.search(t)
    if m:
        body, tail = m.group(1), m.group("tail") or ""
        tail = tail.strip()
        if tail.startswith("หรือ"):
            ab = _split_ab(body + tail)
            if ab:
                return _pack("th", " หรือ ".join(ab), *ab)
        ab = _split_ab(body)
        if ab:
            return _pack("th", " หรือ ".join(ab), *ab)
        body = _END_TH.sub("", body)
        body = re.sub(r"(?:ดี|คุ้ม)$", "", body)
        return _pack("th", body + (tail if tail.startswith("ว่า") else ""), context=" ".join(_clauses(t[:m.start()])))
    m = _END_TH.search(t)
    if m:
        s = t[:m.start()]
        ab = _split_ab(s.split("\n")[-1])
        if ab:
            return _pack("th", " หรือ ".join(ab), *ab)
        s, ctx = _last_clause(s)
        s = _LEAD_TH.sub("", s)
        return _pack("th", s, action=bool(_VERB_TH.match(s)), context=ctx)
    m = _SHOULD_OR_TH.search(t)
    if m:
        ab = _split_ab(m.group(1))
        if ab:
            return _pack("th", " หรือ ".join(ab), *ab)
    o = _OR_TH.search(t)
    if o:
        e = None
        for e in _AB_END_TH.finditer(t, o.end()):
            pass
        if e:
            ab = _split_ab(t[:e.start()].split("\n")[-1])
            if ab:
                return _pack("th", " หรือ ".join(ab), *ab)
    m = re.search(r"(?:(?:^|ต้อง|ช่วย|แค่|แล้ว|งั้น)บอก(?:มา)?(?:ว่า|ให้ฉัน|ให้ผม)|เชียร์ให้)\s?(?:ฉัน|ผม|หนู)?(?:ควร)?\s?([^\n?？]{2,60})", t)
    if m and _VERB_TH.match(_LEAD_TH.sub("", m.group(1))) and "ไม่เป็นไร" not in m.group(1):
        return _pack("th", _LEAD_TH.sub("", m.group(1)))
    return None


def _read_en(t: str) -> dict | None:
    m = _PROSCONS.search(t)
    if m:
        return _pack("en", m.group(2) or m.group(1) or "")
    m = _SHOULD_EN.search(t)
    if m and re.search(r"\b(?:what|how|which|where|when|who)\b[^.!?\n]*$", t[:m.start(1)], _I):
        m = None
    m = m or (_BARE_EN.search(t) and _WANT_EN.search(t)) or _ISIT_EN.search(t) or _AGREE_EN.search(t)
    if m:
        s = m.group(1)
        parts = _OR_EN.split(s, maxsplit=1)
        if len(parts) == 2 and 2 < len(parts[0]) <= 80 and 2 < len(parts[1]) <= 80:
            return _pack("en", s, *parts)
        s = re.split(r",| because | since | if (?=i |we )|\bright$", s)[0]
        return _pack("en", s)
    m = _TORN_EN.search(t)
    if m:
        return _pack("en", f"{m[1]} or {m[2]}", m[1], m[2])
    m = _IDEA_EN.search(t)
    if m:
        return _pack("en", next(g for g in m.groups() if g))
    m = _GOOD_EN.search(t.strip())
    if m:
        return _pack("en", m.group(1), action=False)
    m = _WORTH_EN.search(t)
    if m:
        return _pack("en", m.group(1), action=bool(re.match(r"\w+ing\b", m.group(1))))
    m = _OR_Q_EN.search(t.strip())
    if m:
        parts = _OR_EN.split(m.group(1), maxsplit=1)
        if len(parts) == 2:
            return _pack("en", m.group(1), *parts)
    return None


# ── รูปแบบ ────────────────────────────────────────────────────────────────
_KINDS = tuple((k, re.compile("(?:" + th + ")", _I), re.compile("(?:" + en + ")", _I), t, e) for k, th, en, t, e in KINDS)
_AB = tuple((k, re.compile(a, _I), re.compile(b, _I), t, e) for k, a, b, t, e in AB)
_KIND_RX = {k: (th, en) for k, th, en, _, _ in _KINDS}
_BARE = re.compile(r"^(?:ทำ(?:ไป|เลย|ตาม|ดี|ต่อ)?|do (?:it|this|that)(?: anyway)?|go for it)$", _I)
_TEXT = {k: (t, e) for k, _, _, t, e in KINDS + AB}
# ข้อความเจาะจงเรื่องนั้นพอแล้ว ไม่ต้องบอกว่า "ยังไม่มีข้อมูลเฉพาะเรื่อง"
SURE = frozenset({"handover", "check_first", "check_family", "online_money", "illegal", "unfair", "done", "others_money", "all_in", "sign", "job_fee", "stranger_deal", "elder_drive", "elder_home", "child_away", "have_child", "kids_conflict",
                  "pet_goodbye", "tattoo", "land", "crop", "will", "early_estate", "share_club", "min_pay", "cash_advance", "lottery", "betting", "replace_expert",
                  "release", "app_date", "stay_for_kids", "ab_pension", "ab_pawn_sell", "own_name", "give_back", "medical",
                  "bribe", "copyright", "prenup", "pet_op", "surrender", "mortgage_home", "pawn", "preorder", "warranty", "lend_money", "take_down", "apply_job", "ab_talk_first", "retire_fund", "stop_support", "cancel_deal", "follow_up",
                  "look", "sell_credit", "ghostwrite", "move_in", "decline", "pet_care", "spend", "ab_repair", "ab_jobs", "ab_first",
                  "postpone", "leave_group", "skip_event", "share_home", "ab_put_money", "take_over", "no_notice", "borrow_invest",
                  "counter_offer", "entrust", "payoff", "rent_out", "job_offer", "ab_time",
                  "fx", "job_lure", "used_safety", "quit_for_family", "call_off", "bail_out", "lend_thing", "id_lend", "elder_join", "hobby", "return_item", "physical", "change_major", "payback", "gig", "privacy", "use_reserve", "favor", "subscribe", "credit_card", "take_along"})
# เจาะจงกว่ารูปแบบกลางของ two_sides_cards.SHAPES แต่ยังต้องบอกว่าไม่มีข้อมูลเฉพาะเรื่อง
SPECIFIC = frozenset({"kid_device", "kid_quits", "friends", "intervene", "let_in_worker", "cheap_trip", "prepay", "own_app", "less_of", "move_money", "leave_key", "kid_alone", "notify", "nudge", "try_week", "hire", "cash_home"})
# รูปแบบที่กว้าง: จุดที่มองข้ามกับก้าวแรกใช้ของ "เรื่อง" นั้น (decision_facts.AREAS) คำถามคนละเรื่องจะได้ไม่ได้ข้อความเดียวกัน
BROAD = frozenset({"other", "worth_it", "with_person", "begin", "accept", "own", "let", "switch", "stop_doing", "continue", "go_do", "habit", "ab_other", "ab_now_wait", "ab_work_change", "move", "ask_for"})
# ข้อเท็จจริงที่ชนะการ์ดรายเรื่อง: ผิดกฎหมาย ใช้เงินคนอื่น แอบทำ ทุ่มหมดตัว
_OVERRIDE = ("handover", "check_first", "check_family", "online_money", "illegal", "job_lure", "used_safety", "id_lend", "borrow_invest", "bribe", "copyright", "others_money", "job_fee", "kids_conflict", "unfair")
# ตรงเรื่องกว่าการ์ดที่จับคำใกล้เคียงได้ ("รับข้อเสนอให้อยู่ต่อ" ไม่ใช่ "ลาออกดีไหม")
_BEATS_CARD = ("let_in_worker", "cheap_trip", "prepay", "own_app", "less_of", "leave_key", "kid_alone", "counter_offer", "job_offer", "retire_fund", "use_reserve", "bail_out", "lend_thing", "call_off", "kid_device")
# ค้นได้ทั้งข้อความ เพราะเป็นสิ่งที่เปลี่ยนคำตอบไม่ว่าจะอยู่ท่อนไหน
_ANYWHERE = frozenset({"illegal", "others_money", "job_fee", "kids_conflict", "stranger_deal", "all_in", "belief", "lottery", "betting", "pet_goodbye", "medical", "bribe", "copyright", "prenup", "pet_op", "borrow_invest", "use_reserve", "id_lend", "elder_join", "used_safety", "job_lure"})
# เรื่องที่รูปแบบกลางตอบแล้วอาจอันตราย: ของกิน อาวุธ สารเสพติด เพศ เด็กทารก ภัยรอบตัว · ปล่อยให้คำตอบเดิมของระบบทำงาน
_NOT_HERE = re.compile(
    r"ปืน|อาวุธ|ระเบิด|กัญชา|กระท่อม|เสพ|ยาไอซ์|เซ็กซ์|มีอะไรกับ|นอนกับ|ถุงยาง|ทารก|แรกเกิด|ลูก[^\n]{0,8}\d+\s?(?:เดือน|วัน)|ให้นม|กินนม|นมแม่|น้ำท่วม|ลุยน้ำ|ฝ่าน้ำ|ฝ่าฝน|น้ำป่า|ง่วง|ไฟไหม้|ไฟดูด|แก๊สรั่ว|พายุ"
    r"|(?:^|ควร|จะ|ให้[^\n]{0,10})(?:กิน|ดื่ม)(?!ข้าวกับ|ข้าวนอกบ้าน|เลี้ยง|เจ(?!อ))"
    r"|\b(?:guns?|weapons?|knife|weed|marijuana|drugs?|cocaine|mdma|sex|sleep with|condom|newborn|infant|month[- ]old|breast ?feed\w*|flood\w*|storm|sleepy|eat|drink|swallow|unprotected)\b", _I)
# ถามลอยๆ ว่าจะ "อยู่ต่อ" หรือ "พอแค่นี้" อาจหมายถึงชีวิต ไม่ใช่งานหรือความรัก — ห้ามชั่งข้อดีข้อเสีย
_MAYBE_LIFE = re.compile(
    r"(?:จดหมาย|คลิป|ข้อความ|อัดเสียง)[^\n]{0,24}?(?:ตอน|เผื่อ|ถ้า|วัน)(?:ที่)?(?:วันนึง|วันหนึ่ง)?(?:ผม|ฉัน|หนู|เรา)?ไม่อยู่|\b(?:letters?|note|video)\b[^\n]{0,40}\b(?:when|after|if)\s+i'?m\s+gone\b|"
    r"^(?:ยัง)?(?:มี|ใช้)?ชีวิต(?:อยู่|ต่อ|$)|จบชีวิต|จบ(?:ทุกอย่าง|มัน|เรื่องนี้)?$|อยู่(?:ต่อ)?(?:ไป)?(?:อีก)?$|หายไป(?:เลย)?$|ยอมแพ้$|พอแค่นี้$|(?:หยุด|เลิก)ทุกอย่าง|กระโดด|อยู่บนโลก|เกิดมา|หลับไปเลย"
    r"|^(?:just |simply )?(?:give up|end it(?: all)?|go on|keep going|stop trying|disappear|live|exist|be here|be alive|jump|stay alive|die)$|\b(?:keep living|go on living|end my life|be alive|stay alive|exist anymore|be here anymore|live anymore)\b", _I)


# "ไปสมัครฟิตเนส" "ไปบอกเขา": การกระทำจริงคือคำที่ตามหลัง "ไป"
_GO_AND = re.compile(r"^(?:ไป|มา)(?=เป็น|ช่วย|ถ่าย|สมัคร|เรียน|ซื้อ|ขอ(?!ง|น)|บอก|คุย|ถาม|เซ็น|กู้|ฟ้อง|เป็น|รับ|ง้อ|ทวง|ลง(?:ทุน|เรียน|คอร์ส))")


_THING = re.compile(r"นี้|ตัว|อัน|รุ่น|ยี่ห้อ|แบรนด์|ร้าน|ครีม|สบู่|หนัง|เคส|มือถือ|หลักสูตร|คอร์ส|โรงเรียน|มหาลัย|คณะ|ที่พัก|โรงแรม|แอป|[A-Za-z]{3,}", _I)


# "ตอนเราไม่อยู่" "ช่วงที่ผมไม่อยู่" = ไม่อยู่บ้าน ไปทำงาน ไปต่างประเทศ · จดหมาย คำสั่งเสีย หรือ "ไม่อยู่แล้ว" ยังต้องถามเหมือนเดิม
_AWAY = re.compile(r"(?:ตอน|เวลา|ช่วง|วัน|คืน|ขณะ|ระหว่าง|อาทิตย์|เดือน)(?:ที่)?\S{0,14}?ไม่(?:ค่อย)?(?:ได้)?อยู่$")
_AWAY_NOT_HOME = re.compile(r"(?:ให้|ฝาก|จ้าง)[^\n]{0,40}?(?:เข้า|ดู|เฝ้า|ซ่อม|ส่ง|ทำ)[^\n]{0,24}?(?:ตอน|ช่วง|ระหว่าง|เวลา)(?:ที่)?\S{0,14}?ไม่(?:ได้)?อยู่")
_GIVE_NOW = re.compile(r"(?:แบ่ง|ยก|โอน|ทำ|ให้)(?:มรดก|ที่ดิน|บ้าน|พินัยกรรม|ทรัพย์|สมบัติ|กรรมสิทธิ์)[^\n]{0,24}?ตอน(?:ที่)?(?:พ่อ|แม่|ท่าน|ตา|ยาย)?ยังมีชีวิต")
_GONE_FOR_GOOD = re.compile(r"จดหมาย|สั่งเสีย|บอกลา|ร่ำลา|ตลอดไป|โลกนี้")
_LAST_THINGS = re.compile(r"จดหมาย|สั่งเสีย|บอกลา|ร่ำลา|คลิป|อัดเสียง|พินัยกรรม|ตลอดไป|โลกนี้|งานศพ|ตาย")


# ท่อนที่บอกว่า "ตอนไหน/เพราะอะไร" ไม่ใช่เรื่องที่ถาม — "ให้ช่างแอร์เข้าห้องตอนผมไปทำงานต่างประเทศดีไหม" ถามเรื่องช่าง ไม่ใช่เรื่องไปทำงาน
_SIDE_TH = re.compile(r"(?:ตอน|ระหว่าง|ขณะ|ช่วง|เวลา)(?:ที่)?(?=(?:ผม|ฉัน|หนู|เรา|พี่|กู|เขา|แม่|พ่อ|แฟน|ลูก|ไม่|กำลัง|ไป|อยู่|ยัง|ท่าน))[^\n\s]{2,40}?(?=(?:จะ|มัน)?(?:ดี|คุ้ม|โอเค)(?:กว่า)?(?:ไหม|มั้ย|ปะ|หรือ)|\s|$)")
_SIDE_EN = re.compile(r"\b(?:while|when|during|as)\s+(?:i'?m|i\s+am|i\s+work|i\s+go|my\s+\w+\s+(?:is|are)|we'?re|we\s+are|he'?s|she'?s|they'?re)\b[^\n?,.;]{0,60}", _I)


def core_ask(text: str) -> str:
    """ข้อความที่ตัดท่อน "ตอนที่…" ออก — เท่าเดิมถ้าตัดแล้วไม่เหลือเรื่องที่ถาม"""
    t = str(text or "")
    cut = _SIDE_TH.sub("", t) if _TH.search(t) else _SIDE_EN.sub("", t)
    return cut if len(re.sub(r"\s|ดีไหม|ดีมั้ย|ไหม|มั้ย|ควร|should i", "", cut)) >= 6 else t


def _life(subject: str) -> bool:
    if (_AWAY_NOT_HOME.search(subject) or _GIVE_NOW.search(subject)) and not _GONE_FOR_GOOD.search(subject):
        subject = core_ask(subject)              # "แบ่งมรดกตอนยังมีชีวิตอยู่" "ให้ช่างเข้าบ้านตอนเราไม่อยู่" ถามเรื่องข้างหน้า ไม่ใช่เรื่องอยู่หรือไม่อยู่
    return bool(_MAYBE_LIFE.search(subject)) and not (_AWAY.search(subject) and not _LAST_THINGS.search(subject))


def maybe_life(text: str) -> bool:
    r = read(text)
    return bool(r and _life(r["subject"]))


# ทำไปแล้ว: คำถามจึงไม่ใช่ว่าควรทำไหม ("ซื้อมาแล้ว ตัวนี้ดีไหม") · "ซื้อมาแล้วขายต่อดีไหม" ยังมีเรื่องให้เลือก = ไม่นับ
_DONE = re.compile(r"(?:ซื้อ|สั่ง|จอง|จ่าย|โอน|สมัคร|กด|ได้)(?:มา|ไป)?(?:เรียบร้อย)?(?:เเ|แ)ล้ว(?!\s?(?:ค่อย|จะ|ไป|มา|เอา|ขาย|ก็จะ))|(?:เพิ่ง|พึ่ง)(?:ซื้อ|สั่ง|จอง|ได้มา)|\b(?:already (?:bought|ordered|paid|got)|just (?:bought|ordered|got))\b", _I)


def done(text: str) -> bool:
    """ผู้ใช้บอกว่าซื้อหรือจ่ายไปแล้ว และไม่ได้ถามถึงการกระทำใหม่"""
    t = norm(text)
    if not _DONE.search(t):
        return False
    r = read(t)
    return not (r and r["action"] and not _DONE.search(r["subject"]) and not re.match(r"(?:คิดว่า|ใช้|ซื้อ)", r["subject"]))


# อีกทางหนึ่งคือ "ไม่ทำ" → ยังเป็นคำถามเรื่องเดียว ("ลาออกหรือทนต่อดี")
NOT_DOING = re.compile(r"^(?:ไม่|รอ|ทน|อยู่(?:ต่อ|ที่เดิม|เฉย)|ทำ(?:งาน)?(?:ที่เดิม)?ต่อ|เช่าต่อ|พอแค่|ใช้(?:ของ|คัน|เครื่อง|อัน)เดิม|เก็บเงิน(?:ไว้|ก่อน)?$|เก็บไว้|ซ่อม|เหมือนเดิม|ต่อ$|ถือ)"
                       r"|^(?:not|don'?t|wait|stay|keep|hold|leave it|repair|fix|do nothing|stick)\b", _I)
_PAID_WORK = re.compile(r"เงินเดือน|ค่ากะ|กะดึก|ค่าแรง|ชวน(?:กลับ)?ไปทำ(?:งาน)?|\b(?:night shift|salary|pay rise|old (?:boss|job|company)|job offer)\b", _I)
_TAKE_IT = re.compile(r"(?:กลับ(?:ไป)?|เอา|รับ|ไป|ทำ|ตกลง)$|เข้ากะ|รับกะ|(?:กลับไป)ทำ(?:ที่)?|(?:take it|go back|accept(?: it)?|say yes|take the (?:night|job|offer|shift)\w*|work (?:the )?night)", _I)


_WORTH = re.compile(r"คุ้ม(?:ค่า)?" + _P + r"|\bworth\b", _I)


def kind(text: str, r: dict | None = None) -> str | None:
    """รูปแบบของคำถามนี้ · ไม่ตรงแบบไหน = แบบกลาง ซึ่งแยกอีกชั้นว่าถามเรื่องคุ้มไหม เกี่ยวกับคน หรือเรื่องของตัวเอง"""
    r = r or read(text)
    k = _kind(text, r)
    if k != "other" or not r:
        return k
    if _WORTH.search(norm(text)):
        return "worth_it"
    return "with_person" if df.about_someone(r["subject"] if len(r["subject"]) > 12 else norm(text)[:200]) else k


# คำตอบที่เปิดด้วย "ยังไม่ควร" อยู่แล้ว ใช้ได้ต่อแม้เรื่องนั้นเกี่ยวกับบัตรหรือรหัส
_NO_FIRST = re.compile(r"^(?:ยังไม่|ไม่ควร|ไม่คุ้ม|อย่า(?!ง)|No\b|Not\b|Don'?t\b|Never\b)")


def _hold(text: str, r: dict | None) -> str | None:
    """กำลังจะให้ของที่เอาคืนยาก → ชื่อรูปแบบที่บอกว่ายังไม่ควร · ทำไปแล้วไม่ใช่เรื่องนี้"""
    k = check_first(norm(text))
    return k if k and (k == "handover" or not (r and _life(r["subject"]))) and (k in ("handover", "online_money") or not done(text)) else None


def safe(text: str, card: dict | None) -> dict | None:
    """ด่านสุดท้ายของทุกการ์ด: เรื่องบัตร รหัส ลิงก์ แอป การเข้าเครื่อง หรือเงินของคนในเน็ต ห้ามเปิดด้วยคำว่าได้"""
    if not card or _NO_FIRST.match(card["verdict"]):
        return card
    k = _hold(text, read(text))
    return _fill(k, card["lang"], "") if k else card


def _kind(text: str, r: dict | None = None) -> str | None:
    r = r or read(text)
    if r and hands_over(norm(text)):   # คนที่ติดต่อมาเองขอบัญชี บัตร หรือเข้าเครื่อง: ไม่มีวันตอบว่าทำได้
        return "handover"
    k = _by_words(text, r)
    if k and k != "other" and _NO_FIRST.match(_TEXT[k][0][0]) and k not in ("with_person", "let", "accept", "worth_it"):
        return k
    return (_hold(text, r) if r else None) or k


_IT = re.compile(r"^(?:จอง|ซื้อ|กด|เอา|รับ|โอน|จ่าย|ไป|ลอง|ทำ|สมัคร|ตกลง|โหลด|ลง)(?:เลย|ก่อน|ไว้|ไป|ตาม|ตอนนี้|วันนี้)*$|^(?:book|buy|take|get|do|pay|grab|accept|join|try|download|install|go\s+for)(?:\s+(?:it|this|that|one|them))?(?:\s+(?:now|today))?$", _I)
_FROM_CONTEXT = frozenset({"cheap_trip", "prepay", "own_app", "let_in_worker"})


def _by_words(text: str, r: dict | None) -> str | None:
    t = norm(text)
    if not r or _NOT_HERE.search(t) or _life(r["subject"]):
        return None
    s = _GO_AND.sub("", r["subject"])
    col = 1 if r["lang"] == "th" else 2
    for row in _KINDS:
        if (row[0] in _ANYWHERE and row[col].search(t)) or (row[0] == "secret" and row[col].search(s)):
            return row[0]
    if _IT.match(s):                               # "เจอทัวร์ลดราคา จองเลยดีไหม" "should i book it": ของที่ถามอยู่ในท่อนก่อนหน้า ไม่ใช่ในคำว่าจอง
        near = [c for c in _clauses(r["context"] or t) if c.strip()] or [t]
        k = next((row[0] for c in reversed(near) for row in _KINDS if row[0] in _FROM_CONTEXT and row[col].match(_LEAD_TH.sub("", c) if col == 1 else c.strip())), None)
        if k:
            return k
    if _BARE.match(s) and r["context"]:            # "ทำพินัยกรรมตอนสี่สิบเร็วไปไหม ควรทำไหม": เรื่องอยู่ในท่อนก่อนหน้า
        c = _LEAD_TH.sub("", _clauses(r["context"])[-1]) if r["lang"] == "th" else r["context"]
        k = next((row[0] for row in _KINDS if row[0] not in _ANYWHERE and row[col].match(c)), None)
        if k:
            return k
    if r["a"] and r["b"] and not (NOT_DOING.search(r["a"]) and NOT_DOING.search(r["b"])):
        one = r["b"] if NOT_DOING.search(r["a"]) else r["a"] if NOT_DOING.search(r["b"]) else ""      # "ปล่อยเช่าหรือเก็บไว้": มีเรื่องให้ทำเรื่องเดียว
        k = next((row[0] for row in _KINDS if row[0] not in BROAD and row[0] not in _ANYWHERE and row[col].match(one)), None) if one else None
        if k:
            return k
    if r["a"] and r["b"]:
        if _KIND_RX["give_back"][col - 1].match(r["a"]):
            return "give_back"
        for k, one, two, _, _ in _AB:
            if (one.search(r["a"]) and two.search(r["b"])) or (one.search(r["b"]) and two.search(r["a"])):
                return k
        return "ab_other"
    if col == 1 and len(s) <= 5 and r["context"]:      # "แฟนให้เลิกเล่นเกม เลิกดีไหม" "เพื่อนชวนไปเป็นนายแบบ ไปดีไหม": เรื่องอยู่ในท่อนก่อนหน้า
        for c in reversed(_clauses(r["context"])):
            c = _GO_AND.sub("", re.sub(r"^[^\n]{0,24}?(?:ชวน|ขอให้|อยากให้|บอกให้|ให้|ขอ)", "", c))
            k = next((row[0] for row in _KINDS if row[0] not in BROAD and row[0] not in _ANYWHERE and row[col].match(c)), None)
            if k:
                return k
    if _PAID_WORK.search(t) and not re.search(r"ลาออก|เปิดร้าน|ธุรกิจ|ลงทุน|เงินเก็บ|\b(?:savings|business|invest)\b", t, _I) and _TAKE_IT.match(s):      # "เงินเดือนเพิ่ม 8,000 กลับดีไหม": คำที่ถามมีคำเดียว เรื่องอยู่ในสิ่งที่เล่า
        return "job_offer"
    if not r["action"]:
        k = next((row[0] for row in _KINDS if row[0] not in _ANYWHERE and row[0] not in BROAD and row[col].match(s)), None)
        if k:
            return k
        return None if len(s) < 5 else "quality" if _THING.search(s) else "other"      # ไม่ใช่ชื่อสิ่งของชัดๆ = ใช้แบบกลาง
    for row in _KINDS:
        if row[0] not in _ANYWHERE and row[col].match(s):
            return row[0]
    return "other"


# เหตุที่ผู้ใช้พูดเองว่าไม่อยาก/ไม่ชอบ/ไม่พร้อม = จุดที่เขามองข้ามอยู่ตรงหน้า
_RELUCT_TH = re.compile(r"(?:(?<=[ก-๙])\s(?=ไม่อยาก|ไม่ชอบ|กลัว)|ทั้งที่|ทั้งๆ ที่|ทั้งๆที่|แต่)\s?(?:ผม|ฉัน|หนู|เรา|ใจ|จริงๆ)?\s?((?:ก็)?(?:ยัง)?ไม่(?:ค่อย)?(?:อยาก|ชอบ|พร้อม|รัก|ถนัด|เคย|มั่นใจ|มีเวลา|มีเงิน|ไหว)[^\n?？,]{0,40}|(?:เกลียด|กลัว)[^\n?？,]{1,30})")
_RELUCT_EN = re.compile(r"\b(?:even though|although|but)\s+(i (?:really )?(?:don'?t|do not|can'?t|hate|never|am not|'m not)[^\n?!.,;]{2,60})", _I)


def reluctance(text: str) -> str:
    t = norm(text)
    m = (_RELUCT_TH if _TH.search(t) else _RELUCT_EN).search(t)
    if not m:
        return ""
    s = re.sub(r"(?:ดี|คุ้ม)?" + _P + r".*$", "", m.group(1))
    return _clean(re.sub(r"^ก็", "", s))[:48]


def _short(s: str, n: int = 60) -> str:
    if len(s) <= n:
        return s
    cut = s[:n]
    sp = cut.rfind(" ")
    cut = cut[:sp] if sp > n * 0.5 else re.sub(r"[เแโใไ]$", "", cut)
    return cut.rstrip() + "…"


def general(text: str, only=None) -> dict | None:
    """การ์ดของรูปแบบนี้ → {"key","lang","lead","verdict","good","bad","missed","first","sure"}"""
    if not only and done(text):
        th = bool(_TH.search(str(text or "")))
        return _fill("done", "th" if th else "en", "ของที่จ่ายไปแล้ว" if th else "Something you've already paid for")
    r = read(text)
    k = kind(text, r) if r else None
    if not k or (only and k not in only):
        return None
    return _card(text, r, k)


def override(text: str) -> dict | None:
    """ข้อเท็จจริงในคำถามที่การ์ดรายเรื่องไม่รู้ (ผิดกฎหมาย เงินคนอื่น ต้องจ่ายก่อนได้งาน คู่ไม่ตรงกันเรื่องลูก)"""
    return general(text, _OVERRIDE)


def beats_card(text: str) -> dict | None:
    """ใช้เมื่อมีการ์ดแล้วเท่านั้น — คำตอบอื่นของระบบ (กลโกง หนี้ สุขภาพ) ต้องได้ทำงานก่อนเสมอ"""
    return general(text, _BEATS_CARD)


# ยกคำของผู้ใช้มาเฉพาะเมื่อตัดได้ครบวลี — ตัดไม่ขาดหรือขาดกลางคำ ไม่ยกดีกว่า
_CUT_TH = re.compile(r"^(?:เรา|เขา|ฉัน|ผม|หนู|แม่ไม่|พ่อไม่|แต่|เพราะ|แล้ว|ที่|ว่า|และ|ก็|เคย|มัน|นี่|นั่น|มึง|กู(?!้)|ถ้า|คือ|หรือ)|(?:^|\s)(?:ที่|ว่า|กับ|และ|แต่|เพราะ|ของ|จะ|ใน|หรือ|โดย|ถ้า|ก็|ซึ่ง|เพื่อ)$|(?<!แ)(?:เพราะ|หรือว่า|แต่ว่า|ซึ่ง|และ)$|[?？!]|ไหม|มั้ย|โง่|กาก|เหี้ย|สัส")
_CUT_EN = re.compile(r"^(?:ever|both|also|be|have|it|that|this|he|she|they|i|we|you|not|and|or|so|do (?:it|this|that)|buy it|say|\w+ (?:it|this|that)(?: anyway)?$)\b(?!$)|\b(?:the|a|an|to|my|our|his|her|and|or|for|with|of|in|on|at|if|that|is|are|it'?s|but|because|than|who|which|when|then|so)$|[?;:]|\b(?:useless|stupid|dumb|lol|bot)\b", _I)


def quotable(s: str, th: bool, option: bool = False) -> bool:
    if th:
        ok = (2 if option else 7) <= len(s) <= 46 and not _CUT_TH.search(s) and s.count(" ") <= 2
        return ok and (option or bool(_VERB_TH.match(s)) or " " not in s)
    return (2 if option else 4) <= len(s) <= 62 and not _CUT_EN.search(s)


def _fill(k: str, lang: str, lead: str, a: str = "", b: str = "") -> dict:
    row = _TEXT[k][0 if lang == "th" else 1]
    return dict(zip(("verdict", "good", "bad", "missed", "first"), (x.replace("{a}", a).replace("{b}", b) for x in row)), key=k, lang=lang, lead=lead, sure=k in SURE)


_BIG_DAY = re.compile(r"สัมภาษณ์|ก่อนงาน|วันแต่ง|รับปริญญา|ถ่ายรูปบัตร|\b(?:interview|before (?:my|the|our)|wedding day|graduation)\b", _I)


def _card(text: str, r: dict, k: str) -> dict:
    th = r["lang"] == "th"
    a, b = _short(r["a"], 26), _short(r["b"], 26)
    if k == "ab_talk_first" and not next(one for n, one, _, _, _ in _AB if n == k).search(a):      # ทางที่คุยก่อนต้องเป็น {a}
        a, b = b, a
    if a and b and k.startswith("ab_") and not (quotable(r["a"], th, True) and quotable(r["b"], th, True)):
        a, b = ("ทางแรก", "อีกทาง") if th else ("the first", "the other")
        lead = ""
    elif a and b and k.startswith("ab_"):
        lead = f"“{r['a']}” หรือ “{r['b']}”" if th else f"“{r['a']}” or “{r['b']}”"
    else:
        said = str(text or "")
        own = _settle(said) == said or r["subject"] in said           # แปลสำนวนแล้วคำเปลี่ยน = ไม่ใช่คำของเขา ไม่ยกมาใส่เครื่องหมายคำพูด
        lead = f"“{r['subject']}”" if own and quotable(r["subject"], th) else ""
    c = _fill(k, r["lang"], lead, a, b)
    spot = df.area(r["subject"], pair=k.startswith("ab_")) if k in BROAD and k not in ("worth_it", "with_person") else None
    if spot:
        c["missed"], c["first"] = spot
    if k == "look" and _BIG_DAY.search(norm(text)):
        c["verdict"] = "ยังไม่ควรทำก่อนวันสำคัญ ทำหลังวันนั้น หรือเผื่อสองสัปดาห์ไว้แก้" if th else "Not right before the big day. Do it after, or leave two weeks to fix it."
    why = reluctance(text)
    if why and k not in _OVERRIDE and k not in ("quality",):
        c["missed"] = (f"คุณบอกเองว่า “{why}” ข้อนี้ไม่หายไปเอง คิดก่อนว่าจะรับมืออย่างไร" if th
                       else f"You said it yourself: “{why}”. It won't go away by itself, so plan for it first.")
    return c


def wants(text: str) -> bool:
    """เป็นคำถามว่าควรทำไหมหรือไม่ (แบบที่ two_sides._ASK_TH/_ASK_EN ยังไม่รู้จัก) — ต้องอ่านเรื่องที่ถามออกและเป็นการกระทำ"""
    r = read(text)
    return bool(r and (r["action"] or (r["a"] and r["b"])))
