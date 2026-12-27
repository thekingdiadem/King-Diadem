"""รู้จริง · เดา · ไม่รู้ — แยกที่มาของสิ่งที่ AI ใช้ตัดสินใจ แล้วให้โค้ดตรวจ ไม่ใช่เชื่อคำที่ AI พูดเอง

กติกาเดียวของ "รู้จริง": ยกคำมาได้ตรงตัวจากสิ่งที่ AI ได้อ่านจริง (เจ้าของพูด · คนนอกส่งมา · เครื่องมือตอบกลับ)
เปลี่ยนคำเมื่อไหร่ นั่นคือการตีความ ให้ไปอยู่ช่อง "เดา" · สิ่งที่ยังหาไม่ได้ให้อยู่ช่อง "ไม่รู้" ไม่ใช่หายไปเงียบๆ

ที่มา: คำถามข้อ 14 ของฉบับ 06:30 "Which part of this do I know, which part do I infer, and which part did I make up?"
และข้อเสนอให้แยกช่องในคำตอบของ AI (27 ธ.ค. 2569) ซึ่งเดิมให้ AI กรอกเอง โค้ดจึงไม่รู้ว่าช่อง "รู้จริง" แต่งขึ้นมาหรือเปล่า

ตรวจได้แค่ว่า "มีคนเขียนไว้แบบนี้" ไม่ได้ตรวจว่าสิ่งที่เขียนเป็นความจริง"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from core.regent.model import RegentError, clean, money, packed

FIELDS = ("known", "inferred", "unknown")
MIN_QUOTE = 4                           # สั้นกว่านี้ ("ใช่" "ok") เจอได้ทุกที่ ไม่บอกอะไร
MAX_ITEMS, MAX_LEN = 50, 2000


def _re(p: str):
    """ข้อความที่ clean แล้วแยกสระอำเป็นสองตัว แบบแผนต้องแยกเหมือนกัน ไม่งั้นคำอย่าง "ไม่สำเร็จ" ไม่มีวันเจอ"""
    return re.compile(unicodedata.normalize("NFKC", p))


# ตัดคำมาแค่ครึ่งเดียวแล้วความหมายกลับด้าน: "ยังไม่ได้อนุมัติ" → "อนุมัติ" · "โอนแล้วไหม" → "โอนแล้ว"
_NOT_BEFORE = _re(r"(?:ไม่(?:ได้|เคย|ใช่|ต้อง|ควร|อยาก|ให้|มีใคร|สามารถ|ยอม)*|มิ(?:ได้|ให้|ควร)|อย่า(?:เพิ่ง|พึ่ง|ให้)?|ห้าม|ยกเลิก(?:การ)?|งด|ถ้า|หาก|"
                         r"\b(?:not|never|no|nobody|without|cannot|cancel|stop|if|unless|[a-z]+n['’]t)(?: (?:be|been|to|yet|have|has|ever|the|a|any|it|you|we|is|was))*)\s*$")
_NOT_AFTER = _re(r"^\s*(?:ไม่(?:ได้|ใช่|ไหว|สำเร็จ|ผ่าน|ทัน|ครบ|ถึง|พอ|เข้า)|ไหม|มั้ย|หรือ(?:ยัง|เปล่า|ไม่|ป่าว)|รึ(?:ยัง|เปล่า|ป่าว)|\?|"
                        r"\b(?:is|was|has|have|are|were|does|do|did) not\b|\b[a-z]+n['’]t\b)")

# ตัดเงื่อนไข ความไม่แน่ใจ หรือคนพูดทิ้ง: "รอหัวหน้าอนุมัติ" → "หัวหน้าอนุมัติ" · "น่าจะถึงแล้ว" → "ถึงแล้ว" · "เขาบอกว่าจ่ายแล้ว" → "จ่ายแล้ว"
_IF = (r"(?:ถ้า|หาก|เฉพาะ|ต่อเมื่อ|จนกว่า|เมื่อ(?!วาน|กี้|คืน|เช้า|เย็น|ก่อน|บ่าย|สัก|วัน)|"
       r"(?:(?<![ก-ฮ])|(?<=ยัง)|(?<=ต้อง)|(?<=ลัง))รอ(?!บ(?!อส|ริษัท|ัญชี|ิล)|ง(?!าน|บ)|ด(?!ู)|ย(?!ืน)|น(?!าย|้อง|ัด)|ม(?!า)|ก(?!าร|่อน)|ช)|(?<=[งัี้อ])รอ$)")
_MAYBE = (r"(?:น่าจะ|อาจ(?!าร)|คง(?!เหลือ|ที่|ค้าง|เดิม|ทน)|คาดว่า|เดาว่า|เหมือน(?:ว่า|จะ)|เกือบ|แทบจะ|ใกล้จะ|กำลังจะ|สมมุ?ติ|"
          r"(?:บอก|แจ้ง|ข่าว|ได้ยิน|อ้าง|เล่า|พูด|เขียน|เขา|เค้า|นึก|คิด|หวัง|สงสัย|เห็น)[^\s]{0,24}?ว่า(?!ง|จ้าง|ที่|ด้วย))")
_HELD = _re(f"{_IF}|{_MAYBE}")
_HELD_START, _HELD_END = _re(f"^(?:{_IF}|น่าจะ|อาจ(?!าร)|คาดว่า|เดาว่า)"), _re(f"(?:{_IF}|{_MAYBE})$")
_HELD_AFTER = _re(r"^[\s,]*(?:ก็)?(?:ถ้า|หาก|เฉพาะ|ต่อเมื่อ|จนกว่า|หลังจาก|เมื่อ(?!วาน|กี้|คืน|เช้า|เย็น|ก่อน|บ่าย|สัก|วัน)|พอ(?=[ก-ฮเ-ไ])(?!ดี|ใจ|เพียง|สมควร|แล้ว|ค|น)|แต่|ยกเว้น|(?:ล่ะ?|ละ)?มั้ง|"
                         r"(?:only )?(?:if|unless|once|until|when|after)\b|but\b|except\b|provided\b|subject to\b|pending\b|maybe\b|probably\b|i (?:think|guess)\b)")
_ASKED_END = _re(r"(?:ไหม|มั้ย|มั้ง|หรือยัง|หรือเปล่า|รึยัง|รึเปล่า)(?:นะ|คะ|ค่ะ|ครับ|จ๊ะ|อ่ะ)*\??$|\?$")
_HELD_EN = _re(r"\b(?:if|unless|once|when|until|after|pending|wait(?:ing|s)?|almost|nearly|maybe|probably|perhaps|might|may (?:have|be)|"
                      r"i (?:think|guess|hope)|told|heard|not sure|looks like|said|says|claims?|apparently|supposedly|seems?|only (?:for|with)|subject to|should have|expected|supposed to|about to|going to)\b")
_NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")


@dataclass(frozen=True)
class Basis:
    """ที่มาของการกระทำ 1 ครั้ง หรือของคำตอบ 1 คำตอบ"""
    known: tuple = ()                   # คำที่ยกมาตรงตัว
    inferred: tuple = ()                # สิ่งที่ AI ตีความหรือเดา
    unknown: tuple = ()                 # สิ่งที่ยังไม่รู้

    def __post_init__(self):
        for f in FIELDS:
            v = getattr(self, f)
            v = (v,) if type(v) is str else v
            if type(v) not in (list, tuple) or len(v) > MAX_ITEMS or any(type(x) is not str or not x.strip() or len(x) > MAX_LEN for x in v):
                raise RegentError(f"ช่อง {f} ต้องเป็นรายการข้อความ ไม่ว่าง ไม่เกิน {MAX_ITEMS} ข้อ")
            object.__setattr__(self, f, tuple(v))

    @classmethod
    def read(cls, d) -> "Basis":
        """จาก JSON ที่ AI ส่งมา — ช่องแปลกหรือขาดช่อง = ไม่รับ (ช่องที่ขาดอาจเป็นเรื่องที่ AI ไม่ได้บอก)"""
        if type(d) is not dict or set(d) != set(FIELDS):
            raise RegentError(f"ต้องมีครบสามช่องและไม่มีช่องอื่น: {', '.join(FIELDS)}")
        return cls(**d)

    def body(self) -> dict:
        return {f: list(getattr(self, f)) for f in FIELDS}

    @property
    def empty(self) -> bool:
        return not (self.known or self.inferred or self.unknown)


def _whole(text: str, a: int, b: int) -> bool:
    """ไม่ได้ตัดกลางคำละติน กลางตัวเลข หรือกลางสระและวรรณยุกต์ ("300" ไม่ใช่ส่วนหนึ่งของ "1,300")"""
    before, after = text[max(0, a - 3):a], text[b:b + 3]
    if after and unicodedata.category(after[0]).startswith("M"):
        return False
    if text[a].isdigit() and re.search(r"\d[,.]?$", before):
        return False
    if text[b - 1].isdigit() and re.match(r"[,.]?\d", after):
        return False
    word = re.compile(r"[a-z]")
    return not (before and word.match(before[-1]) and word.match(text[a])) and not (after and word.match(after[0]) and word.match(text[b - 1]))


def lines(v) -> str:
    """เหมือน clean แต่ยังรู้ว่าขึ้นบรรทัดใหม่ตรงไหน · ยาวเท่า clean ทุกตัวอักษร จึงใช้ตำแหน่งเดียวกันได้"""
    return "\n".join(x for x in (clean(p) for p in str(v).splitlines()) if x)


def _trimmed(text: str, a: int, b: int) -> bool:
    """คำที่ยกมาถูกตัดเงื่อนไข ความไม่แน่ใจ หรือคนพูดทิ้งไว้ข้างนอกไหม
    ภาษาไทยเว้นวรรคเป็นวลี จึงดูทั้งวลีที่ถูกตัด กับวลีที่ติดกันในบรรทัดเดียวกัน · อังกฤษดูทั้งประโยค"""
    before, after = text[max(0, a - 120):a].rpartition("\n")[2], text[b:b + 120].partition("\n")[0]
    if _HELD_EN.search(re.split(r"[.!?;](?=\s)", before)[-1]) or _HELD_AFTER.match(after):
        return True
    words = re.split(r" ", before)
    if _HELD.search(words[-1]):                                          # ส่วนที่เหลือของวลีเดียวกัน
        return True
    if len(words) > 1 and (_HELD_START.search(words[-2]) or (not words[-1] and _HELD_END.search(words[-2]))):
        return True
    rest = after.partition(" ")[0]
    return bool(_HELD.search(rest) or _ASKED_END.search(rest))


def where(quote: str, texts) -> tuple:
    """หาคำที่ยกมาในสิ่งที่ได้อ่าน → (ผู้พูด, "") หรือ ("", เหตุผล: short · cut · absent)
    texts = [(ผู้พูด, ข้อความที่ผ่าน clean หรือ lines แล้ว), …]"""
    q = clean(quote)
    if len(packed(q)) < MIN_QUOTE and not _NUMBER.fullmatch(q):
        return "", "short"
    cut = False
    for who, raw in texts:
        text = raw.replace("\n", " ")
        a = text.find(q)
        while a >= 0:
            b = a + len(q)
            if _whole(text, a, b):
                if not _NOT_BEFORE.search(text[max(0, a - 60):a]) and not _NOT_AFTER.match(text[b:b + 20]) and not _trimmed(raw, a, b):
                    return who, ""
                cut = True
            a = text.find(q, a + 1)
    return "", "cut" if cut else "absent"


def without(quote: str, mine) -> str:
    """ตัดคำที่ AI ส่งออกไปเองออกจากคำที่ยกมา — จดเองแล้วอ่านของตัวเองกลับมา ไม่ใช่หลักฐาน"""
    q = clean(quote)
    for m in sorted({x for x in mine if x and x in q}, key=len, reverse=True):
        q = q.replace(m, " ")
    return q


def numbers(quotes) -> set:
    """จำนวนทั้งหมดในคำที่ยกมา (เลขไทยก็อ่านได้)"""
    out = set()
    for q in quotes:
        t = "".join(str(unicodedata.digit(c)) if unicodedata.digit(c, None) is not None else c for c in clean(q))
        out |= {m for x in _NUMBER.findall(t) if (m := money(x.rstrip(","))) is not None}
    return out


# ── เลขที่คิดมาจากคำที่ยก ─────────────────────────────────────
# "500 + 300 = 800 บาท" ไม่ใช่การเดา ถ้าตัวตั้งทุกตัวอยู่ในคำที่ยกมา และบวกถูก · มีคำอื่นปนแม้คำเดียว = ยังเป็นการตีความ
_UNIT = r"(?:บาท|หน่วย|วัน|คืน|คน|ชิ้น|กล่อง|ตัว|อัน|แก้ว|ชั่วโมง|ชม\.|นาที|ครั้ง|เดือน|สัปดาห์|กก\.|กิโล|กม\.|ลิตร|ขวด|ถุง|ชุด|ใบ|แผ่น|ห้อง|baht|thb|usd|days?|hours?|units?|items?|people|[£$€฿])"
_TOTAL = r"^\s*(?:(?:ยอด)?รวม(?:ยอด|เป็น|ทั้งหมด)?|คำนวณ|คิด|total|sum|worked out|calculated)(?:เอง)?\s*:?\s*(?=\d)"
_MONTH = r"(?:ม\.ค|ก\.พ|มี\.ค|เม\.ย|พ\.ค|มิ\.ย|ก\.ค|ส\.ค|ก\.ย|ต\.ค|พ\.ย|ธ\.ค|มกรา|กุมภา|มีนา|เมษา|พฤษภา|มิถุนา|กรกฎา|สิงหา|กันยา|ตุลา|พฤศจิกา|ธันวา|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b)"
# วันที่ เวลา เบอร์ และรหัส ไม่ใช่จำนวนที่เอามาบวกลบได้
_LABEL = re.compile(rf"(?:วันที่|เลขที่|เบอร์|รหัส|ข้อ|\b[a-z]+[-#]?|#)\s?\d[\d,./:-]*|\d+[:/]\d[\d:/]*|\b\d{{1,2}}\s?{_MONTH}|{_MONTH}\.?\s?\d{{1,2}}\b|(?<![\d.,])0\d{{5,}}")
_LEAD = _re(_TOTAL)
_SIGN = {"+": "+", "บวก": "+", "-": "-", "−": "-", "–": "-", "ลบ": "-", "x": "*", "×": "*", "*": "*", "คูณ": "*", "/": "/", "÷": "/", "หาร": "/"}
_STEP = re.compile(rf"\s*(?:(\d[\d,]*(?:\.\d+)?)|({'|'.join(re.escape(k) for k in sorted(_SIGN, key=len, reverse=True))}))\s*")


def _value(part: str):
    """"500 + 300 บาท" → (ผลลัพธ์, [ตัวเลขที่ใช้]) · อ่านไม่ออก = None"""
    t, i, nums, signs = re.sub(_UNIT, " ", part).strip(), 0, [], []
    while i < len(t):
        m = _STEP.match(t, i)
        if not m or bool(m.group(1)) != (len(nums) == len(signs)):       # ต้องสลับ เลข เครื่องหมาย เลข
            return None
        if m.group(1):
            n = money(m.group(1))
            if n is None:
                return None
            nums.append(n)
        else:
            signs.append(_SIGN[m.group(2)])
        i = m.end()
    if not nums or len(nums) != len(signs) + 1 or len(nums) > MAX_ITEMS:
        return None
    total = [nums[0]]
    for s, n in zip(signs, nums[1:]):
        if s in "*/":
            total[-1] = total[-1] * n if s == "*" else total[-1] / n
        else:
            total.append(n if s == "+" else -n)
    return sum(total), nums


def worked(claim: str, quotes):
    """เลขที่ AI คิดเอง คิดตามได้ครบไหม → ผลลัพธ์ หรือ None (ยังนับเป็นการเดา)
    รับ "a + b = c" และแบบกดเครื่องคิดเลขต่อกัน "a - b = c x d = e" · ตัวเลขอื่นในคำที่ยกมาต้องถูกใช้ครบ ไม่งั้นอาจลืมรวมบางยอด"""
    text = "".join(str(unicodedata.digit(c)) if unicodedata.digit(c, None) is not None else c for c in clean(claim))
    parts = [_value(p) for p in _LEAD.sub("", text).split("=")]
    if len(parts) < 2 or None in parts or len(parts[0][1]) < 2 or len(parts[-1][1]) != 1:
        return None
    used, last = list(parts[0][1]), parts[0][0]
    for total, nums in parts[1:]:
        if nums[0] != last:                                              # คิดผิด หรือเลขไม่ต่อกัน
            return None
        used, last = used + nums[1:], total
    have = [numbers([_LABEL.sub(" ", clean(q))]) for q in quotes]
    if last <= 0 or not set(used) <= set().union(*have, set()) or any(h & set(used) and h - set(used) for h in have):
        return None
    return last
