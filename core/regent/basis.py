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

# ตัดคำมาแค่ครึ่งเดียวแล้วความหมายกลับด้าน: "ยังไม่ได้อนุมัติ" → "อนุมัติ" · "โอนแล้วไหม" → "โอนแล้ว"
_NOT_BEFORE = re.compile(r"(?:ไม่(?:ได้|เคย|ใช่|ต้อง|ควร|อยาก|ให้|มีใคร|สามารถ|ยอม)*|มิ(?:ได้|ให้|ควร)|อย่า(?:เพิ่ง|พึ่ง|ให้)?|ห้าม|ยกเลิก(?:การ)?|งด|ถ้า|หาก|"
                         r"\b(?:not|never|no|nobody|without|cannot|cancel|stop|if|unless|[a-z]+n['’]t)(?: (?:be|been|to|yet|have|has|ever|the|a|any|it|you|we|is|was))*)\s*$")
_NOT_AFTER = re.compile(r"^\s*(?:ไม่ได้|ไม่ใช่|ไม่ไหว|ไหม|มั้ย|หรือ(?:ยัง|เปล่า|ไม่|ป่าว)|รึ(?:ยัง|เปล่า|ป่าว)|\?|\b(?:is|was|has|have|are|were|does|do|did) not\b|\b[a-z]+n['’]t\b)")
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


def where(quote: str, texts) -> tuple:
    """หาคำที่ยกมาในสิ่งที่ได้อ่าน → (ผู้พูด, "") หรือ ("", เหตุผล: short · cut · absent)
    texts = [(ผู้พูด, ข้อความที่ clean แล้ว), …]"""
    q = clean(quote)
    if len(packed(q)) < MIN_QUOTE and not _NUMBER.fullmatch(q):
        return "", "short"
    cut = False
    for who, text in texts:
        a = text.find(q)
        while a >= 0:
            b = a + len(q)
            if _whole(text, a, b):
                if not _NOT_BEFORE.search(text[max(0, a - 60):a]) and not _NOT_AFTER.match(text[b:b + 20]):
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
