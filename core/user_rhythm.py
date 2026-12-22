"""
core/user_rhythm.py — จังหวะการพิมพ์ของคนตรงหน้า ตลอดทั้งแชท (ไม่ใช่แค่ข้อความเดียว)

เจ้าของโปรเจกต์ (22 ธ.ค. 2569): "โมเดลต้องสังเกตแพทเทิร์นผู้ใช้ด้วย บางคนชอบพิมพ์ยาว พิมพ์สั้น"

เดิม core/human_needs.register ดูแค่ข้อความล่าสุด คนที่เล่ายาวมาตลอดแล้วพิมพ์ "แล้วลาออกดีไหม"
จึงถูกนับเป็นคนพิมพ์สั้นทันที · ไฟล์นี้ดูค่ากลางของข้อความที่เขาพิมพ์ในแชทนี้ แล้วบอกว่าควรตอบสั้นหรือละเอียด

ใช้แค่ความยาวข้อความในประวัติที่หน้าเว็บส่งมาอยู่แล้ว (8 ข้อความล่าสุด) — คำนวณแล้วทิ้ง
ไม่เก็บ ไม่ทำโปรไฟล์ และ **ไม่จับเวลาที่ใช้พิมพ์** (หน้าความเป็นส่วนตัวไม่ได้บอกผู้ใช้ว่าเก็บเรื่องนี้)
ข้อความน้อยเกินไป หรืออยู่กลางๆ = None (ไม่ปรับ) · เรื่องวิกฤตไม่เรียกใช้ (ดูที่ app.py)
"""
from __future__ import annotations

from statistics import median

SHORT, LONG = 40, 160       # ตัวอักษร (ค่ากลางของแชท)
MIN_TURNS = 3               # น้อยกว่านี้ยังไม่เรียกว่าแพทเทิร์น

_HINT = {
    "short": "ทั้งแชทนี้เขาพิมพ์สั้น: ตอบให้จบในไม่กี่บรรทัด ใจความครบ ไม่เกริ่น",
    "long": "ทั้งแชทนี้เขาเล่าละเอียด: ตอบให้ครบทุกประเด็นที่เล่า แม้ข้อความล่าสุดจะสั้น แต่ไม่ยืดเยื้อ",
}


def turns(text: str, history) -> list[int]:
    """ความยาวข้อความของผู้ใช้ในแชทนี้ เก่าไปใหม่ รวมข้อความล่าสุด"""
    out = []
    for h in history if isinstance(history, list) else []:
        if isinstance(h, dict) and h.get("role") == "user":
            n = len(str(h.get("content") or "").strip())
            if n:
                out.append(n)
    n = len(str(text or "").strip())
    return out + ([n] if n else [])


def length(text: str, history=None) -> str | None:
    """'short' · 'long' · None (ยังไม่เห็นแพทเทิร์น)"""
    ns = turns(text, history)
    if len(ns) < MIN_TURNS:
        return None
    m = median(ns)
    return "short" if m <= SHORT else ("long" if m >= LONG else None)


def llm_hint(text: str, history=None) -> str:
    """คำใบ้ภายในสำหรับ prompt — ว่างเมื่อยังไม่เห็นแพทเทิร์น"""
    k = length(text, history)
    return f"[จังหวะการพิมพ์ในแชทนี้ — ห้ามบอกผู้ใช้ว่าสังเกต · ใช้แทนคำใบ้ความยาวข้ออื่น]\n· {_HINT[k]}" if k else ""
