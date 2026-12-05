"""core/thai_typo.py — แก้คำพิมพ์ผิดตอนตกใจ จากผังแป้นพิมพ์ไทย (เกษมณี)

คนที่กำลังตกใจมือสั่น มักกดโดนปุ่มข้างกัน ("ช่วยด้วบ" ย→บ) หรือพิมพ์สลับตัวอักษรที่อยู่ติดกัน ("จม้นำ")
เดิมต้องเขียนคำผิดทีละคำใน core/thai_signals.py (_PANIC_TYPO) ไฟล์นี้สร้างคำผิดที่เป็นไปได้ให้เอง
จากรายการ "วลีอันตราย" แล้วแปลงกลับเป็นคำที่ถูก — ผลเหมือนเดิมทุกครั้ง ไม่ใช้ AI

ความปลอดภัยของการแก้:
- แก้เฉพาะวลีอันตรายที่ยาวพอ (อย่างน้อย 4 ตัวอักษร) — โอกาสที่คำผิดจะไปตรงกับคำปกติมีน้อย
- ผิดได้แค่ 1 ตำแหน่งต่อวลี (กดปุ่มข้างกัน / กด shift ผิด / สลับตัวอักษรติดกัน)
- คำผิดที่บังเอิญเป็นคำปกติ (_REAL_WORDS) หรือซ้ำกับวลีอันตรายอีกวลี จะไม่ถูกใช้
"""
import re

# ผังเกษมณี — แถวปกติ และแถวที่กด shift (ตำแหน่งตรงกัน)
_ROWS = ["ๅ/-ภถุึคตจขช", "ๆไำพะัีรนยบลฃ", "ฟหกดเ้่าสวง", "ผปแอิืทมใฝ"]
_SHIFT = ["+๑๒๓๔ู฿๕๖๗๘๙", "๐\"ฎฑธํ๊ณฯญฐ,ฅ", "ฤฆฏโฌ็๋ษศซ.", "()ฉฮฺ์?ฒฬฦ"]

# วลีที่ถ้าอ่านไม่ออกเพราะพิมพ์ผิด คนตรงหน้าอาจไม่ได้ความช่วยเหลือ
DANGER_PHRASES = (
    "ช่วยด้วย", "หายใจไม่ออก", "หายใจไม่ทัน", "ไม่หายใจ", "หมดสติ", "ไม่รู้สึกตัว", "ปลุกไม่ตื่น", "เรียกไม่ตื่น",
    "เรียกไม่ตอบ", "ชักเกร็ง", "เจ็บหน้าอก", "แน่นหน้าอก", "เลือดออก", "เลือดไหล", "ไม่หยุด", "ไฟไหม้", "จมน้ำ", "งูกัด",
    "หมากัด", "รถพยาบาล", "รถชน", "ปากเบี้ยว", "พูดไม่ชัด", "แขนอ่อนแรง", "ตัวเย็น", "ตัวเขียว", "หน้าเขียว",
    "กินยาเกิน", "ยาเกินขนาด", "ยาฆ่าแมลง", "ยาฆ่าหญ้า", "น้ำยาล้างห้องน้ำ", "แก๊สรั่ว", "ล้มหัวฟาด",
    "อยากตาย", "ฆ่าตัวตาย", "ไม่อยากอยู่", "ไม่อยากมีชีวิต", "จบชีวิต", "ทำร้ายตัวเอง", "กรีดข้อมือ", "กระโดดตึก",
    "ถูกทำร้าย", "โดนทำร้าย", "ถูกข่มขืน", "มีคนตาม", "ขู่จะฆ่า",
)

# คำปกติที่บังเอิญอยู่ห่างจากวลีอันตรายแค่ปุ่มเดียว — ห้ามแปลงเด็ดขาด
_REAL_WORDS = {"ไม่หยุก", "เลือกออก", "เลือกไหล"}


def _keymap():
    pos = {}
    for layer in (_ROWS, _SHIFT):
        for r, row in enumerate(layer):
            for c, ch in enumerate(row):
                pos.setdefault(ch, []).append((r, c))
    grid = {}
    for layer in (_ROWS, _SHIFT):
        for r, row in enumerate(layer):
            for c, ch in enumerate(row):
                grid.setdefault((r, c), set()).add(ch)
    near = {}
    for ch, places in pos.items():
        out = set()
        for r, c in places:
            for dr, dc in ((0, -1), (0, 1), (-1, 0), (-1, 1), (1, 0), (1, -1), (0, 0)):
                out |= grid.get((r + dr, c + dc), set())
        out.discard(ch)
        near[ch] = {x for x in out if "ก" <= x <= "๎"}      # เฉพาะอักษรไทย ไม่เอาตัวเลข/เครื่องหมาย
    return near


_NEAR = _keymap()


def _variants(word: str) -> set:
    out = set()
    for i, ch in enumerate(word):
        for alt in _NEAR.get(ch, ()):
            out.add(word[:i] + alt + word[i + 1:])
    for i in range(len(word) - 1):
        if word[i] != word[i + 1]:
            out.add(word[:i] + word[i + 1] + word[i] + word[i + 2:])
    out.discard(word)
    return out


def _build():
    table = {}
    for w in DANGER_PHRASES:
        if len(w) < 4:
            continue
        for v in _variants(w):
            if v in _REAL_WORDS or v in DANGER_PHRASES:
                continue
            if v in table and table[v] != w:
                table[v] = None                    # ผิดแบบเดียวกันแต่มาจากสองวลี — ไม่แน่ใจ อย่าเดา
            else:
                table.setdefault(v, w)
    table = {k: v for k, v in table.items() if v}
    rx = re.compile("|".join(re.escape(k) for k in sorted(table, key=len, reverse=True)))
    return table, rx


TYPO_TABLE, _RX = _build()


def fix(text):
    """แปลงวลีอันตรายที่พิมพ์ผิด 1 ตำแหน่งกลับเป็นคำที่ถูก — ข้อความที่ไม่มีอักษรไทยคืนเดิม"""
    if not isinstance(text, str) or not re.search(r"[ก-ฮ]", text):
        return text
    return _RX.sub(lambda m: TYPO_TABLE[m.group(0)], text)
