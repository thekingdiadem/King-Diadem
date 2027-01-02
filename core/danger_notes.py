"""หมายเหตุเรื่องความปลอดภัยที่ส่งให้ AI — มาจากการอ่านชุดเดียวกับที่กฎใช้ตอบ

ทำไม: AI เคยถามคนที่ถามราคาทัวร์ว่า "ตอนนี้ปลอดภัยไหม" เพราะได้รับหมายเหตุภัยพิบัติจากตัวจับคนละตัวกับคำตอบ
app.py เรียก notes() ที่เดียว · ไม่มีข้อความของผู้ใช้ในหมายเหตุ · เทสต์ tests/test_word_sense.py · tests/test_where_danger.py · tests/test_who_asks.py
"""
from __future__ import annotations


def notes(text, a: dict | None) -> list:
    a = a or {}
    out = []
    from core import emoji_talk, firework_dud, suspicion, where_danger, who_asks, word_sense
    if word_sense.figurative(text) and not a.get("crisis") and (a.get("text_risk") or 0) < 50 and not a.get("disaster"):
        out.append("[คำที่ฟังดูน่ากลัวในข้อความนี้เป็นสำนวน ชื่อโปรโมชัน หรือการเปรียบ ไม่ใช่เหตุที่กำลังเกิด (เช่น ทัวร์ไฟไหม้ = ทัวร์ลดราคานาทีสุดท้าย): "
                   "ตอบเรื่องที่เขาถามจริงๆ ห้ามถามว่าปลอดภัยไหม ห้ามให้ขั้นตอนหนีภัยหรือเบอร์ฉุกเฉิน]")
    for n in (where_danger.note(text, a), who_asks.note(text, a), emoji_talk.note(text), firework_dud.llm_note(text), suspicion.note(a)):
        if n:
            out.append(n)
    return out
