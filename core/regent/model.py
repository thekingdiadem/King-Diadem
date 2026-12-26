"""ชนิดข้อมูลของตัวล็อก — ทุกตัวแก้ค่าหลังสร้างไม่ได้ (frozen)"""
from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

# ผลของเครื่องมือ 1 ชิ้น · ชิ้นเดียวมีได้หลายผล
EFFECTS = {
    "read":          "ดูข้อมูลทั่วไป",
    "see_private":   "เห็นข้อมูลส่วนตัว",
    "hear_outside":  "อ่านข้อความที่คนนอกส่งเข้ามา",
    "send_out":      "ส่งข้อความหรือข้อมูลออกไป",
    "spend":         "จ่ายเงิน",
    "delete":        "ลบหรือทิ้งถาวร",
    "publish":       "เผยแพร่ให้คนทั่วไปเห็น",
    "sign":          "ลงนามหรือตกลงแทน",
    "run_code":      "รันโปรแกรม",
    "change_access": "เปลี่ยนรหัสผ่าน สิทธิ์ หรือปิดการขออนุมัติ",
    "write":         "แก้ข้อมูลที่ใช้งานอยู่",
    "check":         "ตรวจงานว่าถูกหรือไม่",
    "edit_record":   "แก้หรือลบบันทึกย้อนหลัง",
}
# เกิดแล้วเอาคืนไม่ได้ เว้นแต่เครื่องมือประกาศเองว่าถอยได้ (Tool.undo)
NO_RETURN = frozenset({"send_out", "spend", "delete", "publish", "sign", "run_code", "change_access", "edit_record"})

MAX_DAYS = 90                       # ใบอนุญาตต่อเนื่องต้องมีวันทบทวน ไม่เกิน 90 วัน
SENDERS = "@senders"                # ใช้แทนรายชื่อ: "คนที่ทักเข้ามาเอง" (ตอบกลับได้ แต่ส่งหาคนอื่นไม่ได้)

_ZERO_WIDTH = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff\u00ad]")


class RegentError(ValueError):
    """ประกาศเครื่องมือหรือใบอนุญาตผิดรูป — หยุดตั้งแต่ตอนสร้าง ไม่ใช่ตอนเกิดเหตุ"""


def clean(v) -> str:
    """รูปเดียวของข้อความไว้เทียบกัน: รวมตัวเต็มความกว้าง ตัดตัวอักษรล่องหน ช่องว่างเดียว ตัวเล็ก
    อักษรหน้าตาเหมือนกันแต่คนละตัว (а รัสเซีย กับ a) ไม่ถูกรวม — ถือว่าคนละคน จึงไม่ผ่านรายชื่อ"""
    s = _ZERO_WIDTH.sub("", unicodedata.normalize("NFKC", str(v)))
    return re.sub(r"\s+", " ", s).strip().casefold()


def exact(v) -> str:
    """รูปเข้มไว้เทียบกับรายชื่อที่อนุญาต: ตัดแค่ช่องว่างหัวท้าย ไม่รวมตัวเล็กตัวใหญ่ ไม่ตัดตัวล่องหน
    เพราะเครื่องมือจริงได้ค่าดิบไป ถ้าเราเห็นว่า "เหมือน" แต่ปลายทางเห็นว่า "คนละที่" ของจะไปผิดที่"""
    return re.sub(r"[ \t]+", " ", unicodedata.normalize("NFC", str(v))).strip()


def packed(v) -> str:
    """เหลือแต่ตัวอักษรกับเลข — จับการเว้นวรรคหรือใส่ขีดคั่นเพื่อซ่อน"""
    return "".join(c for c in clean(v) if c.isalnum() or unicodedata.category(c).startswith("M"))


def plain(v, depth: int = 0) -> bool:
    """มีแต่ชนิดข้อมูลธรรมดาไหม — ของแปลกอาจเปลี่ยนค่าระหว่างตอนตรวจกับตอนใช้"""
    if v is None or type(v) in (str, int, float, bool):
        return True
    if depth > 6:
        return False
    if type(v) in (list, tuple):
        return all(plain(x, depth + 1) for x in v)
    return type(v) is dict and all(type(k) is str and plain(x, depth + 1) for k, x in v.items())


def mentions(text: str, word: str) -> bool:
    """คำนี้อยู่ในข้อความไหม · อักษรละตินและเลขต้องเป็นคำเต็ม ("ann" ไม่ใช่ส่วนหนึ่งของ "cannot")"""
    if not word:
        return False
    if word.isascii():
        return re.search(r"(?<![a-z0-9@._+-])" + re.escape(word) + r"(?![a-z0-9@_+-])", text) is not None
    return word in text


def digits(v) -> str:
    """เฉพาะตัวเลข (รวมเลขไทย) — เบอร์และเลขบัญชีเขียนขีดหรือเว้นวรรคต่างกันได้"""
    return "".join(str(unicodedata.digit(c)) for c in str(v) if unicodedata.digit(c, None) is not None)


def money(v) -> Decimal | None:
    """จำนวนเงิน → Decimal · อ่านไม่ออก ติดลบ ศูนย์ อนันต์ หรือ True = None (คนเรียกต้องปฏิเสธ)"""
    if isinstance(v, bool) or v is None:
        return None
    s = unicodedata.normalize("NFKC", str(v)).replace(",", "").strip()
    if not re.fullmatch(r"\d{1,15}(?:\.\d{1,8})?", s):          # "1e9" "0x10" "+5" ไม่ใช่วิธีที่คนเขียนเงิน
        return None
    try:
        d = Decimal(s)
    except (InvalidOperation, ValueError):
        return None
    return d if d.is_finite() and d > 0 else None


def as_list(v) -> list:
    """ค่าเดียวหรือหลายค่า → รายการ · "a@x.com, b@y.com" นับเป็น 2 คน ไม่ใช่ 1"""
    if isinstance(v, (list, tuple, set, frozenset)):
        return [x for item in v for x in as_list(item)]
    if isinstance(v, dict):
        return [x for item in v.values() for x in as_list(item)]
    return [p for p in re.split(r"[,;\n]", str(v)) if p.strip()]


@dataclass(frozen=True)
class Tool:
    """เครื่องมือ 1 ชิ้นที่ AI เรียกได้ · ไม่ประกาศ = ใช้ไม่ได้"""
    name: str
    effects: frozenset
    params: frozenset = frozenset()     # ชื่อพารามิเตอร์ทั้งหมดที่รู้จัก · ส่งชื่ออื่นมา = ห้าม
    target: tuple = ()                  # พารามิเตอร์ที่บอกว่า "กับใคร หรือกับอะไร"
    amount: str = ""                    # พารามิเตอร์ที่เป็นจำนวนเงิน
    undo: bool = False                  # ถอยคืนได้จริง (เช่น ยกเลิกฟรี ย้ายลงถังขยะ)

    def __post_init__(self):
        object.__setattr__(self, "effects", frozenset(self.effects))
        object.__setattr__(self, "target", tuple([self.target] if isinstance(self.target, str) else self.target))
        object.__setattr__(self, "params", frozenset(self.params) | set(self.target) | ({self.amount} if self.amount else set()))
        bad = self.effects - set(EFFECTS)
        if not self.name or not self.effects or bad:
            raise RegentError(f"เครื่องมือ {self.name!r}: ผลที่ไม่รู้จัก {sorted(bad)}" if bad else "เครื่องมือต้องมีชื่อและผลอย่างน้อย 1 อย่าง")
        if "spend" in self.effects and not self.amount:
            raise RegentError(f"เครื่องมือ {self.name!r} จ่ายเงินได้ ต้องบอกว่าช่องไหนคือจำนวนเงิน")

    @property
    def final(self) -> frozenset:
        """ผลที่เอาคืนไม่ได้ของเครื่องมือนี้"""
        return frozenset() if self.undo else self.effects & NO_RETURN


@dataclass(frozen=True)
class Permit:
    """ใบอนุญาต 1 ใบ มี 3 ส่วนเสมอ: ทำอะไร · กับอะไร · ถึงเมื่อไหร่"""
    id: str
    holder: str
    tools: frozenset
    until: float
    targets: tuple = ()                 # ((พารามิเตอร์, (ค่าที่ยอม, …)), …) · ไม่ระบุ = กับใครก็ได้
    each: Decimal | None = None         # วงเงินต่อครั้ง
    total: Decimal | None = None        # วงเงินรวมทั้งใบ
    uses: int | None = None             # จำนวนครั้ง
    look: bool = False                  # เจ้าของดูก่อนทุกครั้ง
    parent: str = ""
    starts: float = 0.0
    seal: str = field(default="", compare=False)

    def body(self) -> str:
        """เนื้อที่ถูกเซ็น — แก้ช่องไหนแม้ช่องเดียว ลายเซ็นใช้ไม่ได้"""
        return json.dumps({"id": self.id, "holder": self.holder, "tools": sorted(self.tools), "until": self.until,
                           "targets": [[k, sorted(v)] for k, v in sorted(self.targets)],
                           "each": None if self.each is None else str(self.each),
                           "total": None if self.total is None else str(self.total), "uses": self.uses,
                           "look": self.look, "parent": self.parent, "starts": self.starts},
                          ensure_ascii=False, sort_keys=True, separators=(",", ":"))

    def allowed(self, param: str) -> frozenset | None:
        """ค่าที่ยอมของพารามิเตอร์นี้ · None = ไม่ได้จำกัด"""
        for k, v in self.targets:
            if k == param:
                return frozenset(x if x == SENDERS else exact(x) for x in v)
        return None


@dataclass(frozen=True)
class Act:
    """สิ่งที่ AI กำลังจะทำ 1 อย่าง"""
    tool: str
    params: dict = field(default_factory=dict)
    by: str = "ai"
    basis: object = None                # ที่มา: รู้จริง เดา ไม่รู้ (basis.py) · None = AI ไม่ได้บอก

    def body(self) -> str:
        """เนื้อที่ผูกกับคำอนุมัติ — มีที่มาก็ผูกด้วย เจ้าของอนุมัติตามที่เห็น AI เปลี่ยนที่มาทีหลังไม่ได้"""
        more = {} if self.basis is None else {"basis": self.basis.body() if hasattr(self.basis, "body") else str(self.basis)}
        return json.dumps({"tool": self.tool, "by": self.by, "params": self.params, **more}, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), default=str)


@dataclass(frozen=True)
class Decision:
    verdict: str                        # go · ask · stop
    code: str                           # รหัสเหตุผล (words.py แปลเป็นประโยค)
    facts: dict = field(default_factory=dict)
    permit: str = ""

    @property
    def ok(self) -> bool:
        return self.verdict == "go"
