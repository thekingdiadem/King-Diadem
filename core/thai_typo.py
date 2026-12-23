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
    "อยากตาย", "ฆ่าตัวตาย", "ไม่อยากอยู่", "ไม่อยากมีชีวิตอยู่", "ไม่อยากอยู่แล้ว", "อยากหายไป", "ไม่อยากมีชีวิต", "จบชีวิต", "ทำร้ายตัวเอง", "กรีดข้อมือ", "กระโดดตึก",
    "ถูกทำร้าย", "โดนทำร้าย", "ถูกข่มขืน", "มีคนตาม", "ขู่จะฆ่า",
    "นอนไม่หลับ", "หัวใจวาย", "น้ำท่วม", "แผ่นดินไหว", "คอลเซ็นเตอร์", "โดนหลอก", "โดนโกง", "ปล่อยคลิป", "ถือมีด",
)

# คำปกติที่บังเอิญอยู่ห่างจากวลีอันตรายแค่ปุ่มเดียว — ห้ามแปลงเด็ดขาด
# คำแชทที่ใช้แทนคำในวลีอันตราย ("หายจัยม่ายออก") — "ม่าย" หลัง "แม่" คือแม่ม่าย ไม่แปลง
_SLANG = ((re.compile(r"จัย"), "ใจ"), (re.compile(r"(?<!แม่)ม่าย(?=ออก|หายใจ|ตื่น|ไหว|อยาก|รู้สึก)"), "ไม่"), (re.compile(r"หั้ย"), "ให้"))

_REAL_WORDS = {"ไม่หยุก", "เลือกออก", "เลือกไหล", "รถบน"}   # "ขับรถบนทางด่วน" เคยถูกแก้เป็น "รถชน" (รอบ 38)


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

# พิมพ์ไม่ใส่สระบน-ล่างและวรรณยุกต์เลยทั้งข้อความ ("ชวยดวย" "หมดสต") — ใช้เฉพาะเมื่อทั้งข้อความไม่มีเครื่องหมายเหล่านี้เลย
# คนที่พิมพ์ปกติจะมีวรรณยุกต์อยู่บ้าง จึงไม่ไปแปลงคำปกติที่บังเอิญหน้าตาเหมือน
_MARKS = "\u0e31\u0e34-\u0e3a\u0e47-\u0e4e"
_HAS_MARK = re.compile("[" + _MARKS + "]")


def _skeleton(w: str) -> str:
    return re.sub("[" + _MARKS + "]", "", w)


def _build_bare():
    table = {}
    for w in DANGER_PHRASES:
        k = _skeleton(w)
        if k == w or len(k) < 4:
            continue
        table[k] = None if k in table and table[k] != w else w
    table = {k: v for k, v in table.items() if v}
    return table, re.compile("|".join(re.escape(k) for k in sorted(table, key=len, reverse=True)))


BARE_TABLE, _RX_BARE = _build_bare()


def is_bare(text) -> bool:
    """ข้อความภาษาไทยที่ไม่มีสระบน-ล่างและวรรณยุกต์เลย"""
    return isinstance(text, str) and bool(re.search(r"[\u0e01-\u0e2e]", text)) and not _HAS_MARK.search(text)


def fix(text, bare=None):
    """แปลงวลีอันตรายที่พิมพ์ผิด 1 ตำแหน่งกลับเป็นคำที่ถูก — ข้อความที่ไม่มีอักษรไทยคืนเดิม"""
    if not isinstance(text, str) or not re.search(r"[ก-ฮ]", text):
        return text
    for rx, w in _SLANG:
        text = rx.sub(w, text)
    if bare is None:
        bare = not _HAS_MARK.search(text)          # ตัดสินจากข้อความที่ผู้ใช้พิมพ์ ก่อนแก้คำผิดแบบปุ่มข้างกัน
    t = _RX.sub(lambda m: TYPO_TABLE[m.group(0)], text)
    if bare:
        t = _RX_BARE.sub(lambda m: BARE_TABLE[m.group(0)], t)
    return t
