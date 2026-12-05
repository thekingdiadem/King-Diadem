"""ยาชื่อคล้ายกัน (LASA: Look-Alike Sound-Alike) — จับเมื่อขนาดยาที่เขียนไม่ตรงกับชื่อยา แต่ตรงกับยาชื่อคล้าย

ที่มา: รายการคู่ยา LASA ของ ISMP และแนวทาง 2P Safety (สรพ.) · ช่วงขนาดต่อมื้อจากฉลากยามาตรฐาน
ไม่เดาว่าเป็นยาตัวไหน — บอกให้เอาซองยาไปถามเภสัชกรก่อนกินเท่านั้น (สเปก Medical 13)
"""
from __future__ import annotations

import re

_I = re.I

# ชื่อ → (regex, ชื่อแสดง, ขนาดต่อมื้อ mg ต่ำ–สูง, ใช้รักษาอะไร)
_DRUG = {
    "glipizide": (r"glipizide|กลิพิไซด์|ไกลพิไซด์", "Glipizide", (2.5, 20), "ยาเบาหวาน"),
    "gliclazide": (r"gliclazide|กลิคลาไซด์|กลิคาไซด์", "Gliclazide", (30, 320), "ยาเบาหวาน"),
    "glimepiride": (r"glimepiride|กลิเมพิไรด์", "Glimepiride", (1, 8), "ยาเบาหวาน"),
    "losartan": (r"losartan|โลซาร์แทน", "Losartan", (25, 100), "ยาความดัน"),
    "lorazepam": (r"lorazepam|ลอราซีแพม", "Lorazepam", (0.5, 4), "ยานอนหลับ/คลายกังวล"),
    "amlodipine": (r"amlodipine|แอมโลดิปีน", "Amlodipine", (2.5, 10), "ยาความดัน"),
    "amitriptyline": (r"amitriptyline|อะมิทริปไทลีน", "Amitriptyline", (10, 150), "ยาต้านเศร้า/แก้ปวดเส้นประสาท"),
    "metformin": (r"metformin|เมทฟอร์มิน", "Metformin", (250, 1000), "ยาเบาหวาน"),
    "methimazole": (r"methimazole|เมทิมาโซล", "Methimazole", (2.5, 30), "ยาต้านไทรอยด์"),
    "chlorpropamide": (r"chlorpropamide", "Chlorpropamide", (100, 500), "ยาเบาหวาน"),
    "chlorpromazine": (r"chlorpromazine|คลอร์โปรมาซีน", "Chlorpromazine", (10, 100), "ยาจิตเวช"),
}
_RX = {k: re.compile(rf"(?:{v[0]})\s*(?:\d+(?:\.\d+)?\s*(?:x|×|\*)\s*)?(\d*\.?\d+)\s*(?:mg|มก\.?|มิลลิกรัม)", _I) for k, v in _DRUG.items()}
_LASA = [("glipizide", "gliclazide"), ("glipizide", "glimepiride"), ("gliclazide", "glimepiride"),
         ("losartan", "lorazepam"), ("amlodipine", "amitriptyline"), ("metformin", "methimazole"),
         ("chlorpropamide", "chlorpromazine")]
_PARTNER = {}
for a, b in _LASA:
    _PARTNER.setdefault(a, []).append(b)
    _PARTNER.setdefault(b, []).append(a)

# ชื่อเขียนไม่ครบ "Glip..." "Losa~~" — แยกคู่พ้องรูปไม่ได้
_STUB = re.compile(r"\b(glip|glic|glim|losa|lora|amlo|amit|metf|meth|chlorpro)[a-z]{0,3}(?:\.{2,}|…|~+|-{2,})", _I)
# จุดทศนิยมลอยหน้า ".5 mg" — อ่านพลาดเป็น 5 mg ได้ 10 เท่า
_LEAD_DOT = re.compile(r"(?<![\d.])\.(\d+)\s*(?:mg|มก)", _I)
_HS = re.compile(r"\bhs\b|ก่อนนอน", _I)


def check(text: str) -> list[tuple[str, str]]:
    """คืนรายการ (ไทย, อังกฤษ) ที่ต้องเตือน — ว่าง = ไม่พบ"""
    t = str(text or "")
    out = []
    m = _STUB.search(t)
    if m:
        out.append((f"ชื่อยา \"{m.group(0)}\" เขียนไม่ครบ — ยาหลายตัวขึ้นต้นเหมือนกัน (เช่น ยาเบาหวานกับยาตัวอื่น) อย่าเดา ถือซองยาไปถามเภสัชกรหรือแพทย์ก่อนกิน",
                    f"the drug name \"{m.group(0)}\" is incomplete — several drugs start the same way; don't guess, ask a pharmacist before taking it"))
    m = _LEAD_DOT.search(t)
    if m:
        out.append((f"ขนาดยาเขียนว่า \".{m.group(1)}\" — หมายถึง 0.{m.group(1)} มก. ไม่ใช่ {m.group(1)} มก. (ต่างกัน 10 เท่า) ยืนยันกับเภสัชกรก่อนกิน",
                    f"\".{m.group(1)}\" means 0.{m.group(1)} mg, not {m.group(1)} mg (a 10-fold difference) — confirm with a pharmacist"))
    for k, rx in _RX.items():
        m = rx.search(t)
        if not m:
            continue
        try:
            d = float(m.group(1))
        except ValueError:
            continue
        name, (lo, hi), use = _DRUG[k][1], _DRUG[k][2], _DRUG[k][3]
        if lo <= d <= hi:
            if k == "glipizide" and _HS.search(t):
                out.append(("Glipizide ปกติกินก่อนอาหาร 30 นาที — ถ้าซองเขียนก่อนนอน ให้ถามเภสัชกร เพราะกินโดยไม่มีอาหารเสี่ยงน้ำตาลต่ำ",
                            "glipizide is normally taken 30 min before a meal — if the label says bedtime, ask a pharmacist (low-sugar risk)"))
            continue
        for p in _PARTNER.get(k, []):
            plo, phi = _DRUG[p][2]
            if plo <= d <= phi:
                out.append((f"{name} {d:g} มก. ไม่ใช่ขนาดปกติของ {name} ({use} {lo:g}–{hi:g} มก.) แต่ตรงกับ {_DRUG[p][1]} ({_DRUG[p][3]}) ที่ชื่อคล้ายกัน — "
                            "อาจอ่านหรือจ่ายสลับ อย่าเพิ่งกิน ถือซองยาไปถามเภสัชกรวันนี้",
                            f"{d:g} mg is not a usual {name} dose ({lo:g}–{hi:g} mg) but fits look-alike {_DRUG[p][1]} — possible mix-up; don't take it yet, ask a pharmacist today"))
                break
    return out


def reply(text: str, lang: str = "th", footer: bool = True):
    found = check(text)
    if not found:
        return None
    en = lang == "en"
    head = "Check this medicine before taking it:" if en else "ตรวจยานี้ก่อนกินนะคะ:"
    body = "\n".join(f"{i + 1}) {e if en else th}" for i, (th, e) in enumerate(found))
    tag = "\n· ตอบจากกฎของระบบ — ไม่ได้ใช้ AI" if footer else ""
    return f"{head}\n\n{body}\n\n— LYLA ◈{tag}"
