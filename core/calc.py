"""คำนวณจริงแบบไม่เดา — เลขคณิต เปอร์เซ็นต์ แปลงหน่วย (รวมไร่ งาน ตารางวา) BMI และดอกเบี้ย

ทุกคำตอบแสดงวิธีคิด เพื่อให้คนอ่านตรวจเองได้ · ไม่ใช้ eval ของ Python: แปลงเป็นต้นไม้นิพจน์ (ast)
แล้วคำนวณเฉพาะตัวเลขกับเครื่องหมาย + − × ÷ ยกกำลัง วงเล็บ เท่านั้น
"""
from __future__ import annotations

import ast
import math
import operator
import re

_I = re.I
_ASK = re.compile(r"เท่า(?:ไร|ไหร่|ไหร|ใด)|ได้กี่|คิดเลข|คำนวณ|=\s*\??\s*$|\?\s*$|how much|what(?:'s| is)|calculate|convert", _I)

# ── 1) เลขคณิต ──────────────────────────────────────────────
_WORD_OPS = [
    (r"ยกกำลัง|\*\*|\^", "**"), (r"บวก|plus", "+"), (r"ลบ|minus", "-"),
    (r"คูณ|times|[x×✕]", "*"), (r"หาร(?:ด้วย)?|divided by|÷", "/"),
]
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Mod: operator.mod, ast.Pow: operator.pow}


def _ev(n):
    if isinstance(n, ast.Expression):
        return _ev(n.body)
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
        return n.value
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
        v = _ev(n.operand)
        return -v if isinstance(n.op, ast.USub) else v
    if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
        a, b = _ev(n.left), _ev(n.right)
        if isinstance(n.op, ast.Pow) and (abs(b) > 64 or abs(a) > 1e6):
            raise ValueError("เลขใหญ่เกินไป")
        return _OPS[type(n.op)](a, b)
    raise ValueError("ไม่ใช่นิพจน์ตัวเลข")


def _num(v: float) -> str:
    if isinstance(v, float) and v.is_integer() and abs(v) < 1e15:
        v = int(v)
    if isinstance(v, int):
        return f"{v:,}"
    s = f"{v:,.6f}".rstrip("0").rstrip(".")
    return s


def arithmetic(text: str):
    t = str(text or "")
    if not _ASK.search(t) and not re.fullmatch(r"[\d\s.,+\-*/()%^x×÷=?]+", t.strip()):
        return None
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)
    for rx, op in _WORD_OPS:
        s = re.sub(rf"(?<=[\d)\s]){rx}(?=[\s\d(.-])" if op == "*" else rx, f" {op} ", s, flags=_I)
    best = None
    for m in re.finditer(r"[\d.\s+\-*/()%]+", s):
        seg = m.group(0).strip()
        if len(re.findall(r"\d+(?:\.\d+)?", seg)) >= 2 and re.search(r"\d\s*(?:\*\*|[+\-*/%])\s*[\d(.-]", seg):
            if best is None or len(seg) > len(best):
                best = seg
    if not best:
        return None
    expr = re.sub(r"(\d+(?:\.\d+)?)\s*%(?!\s*\d)", r"(\1/100)", best)     # 7% → 0.07 (แต่ 10 % 3 ยังเป็นเศษ)
    shown = re.sub(r"\s*(\*\*|[+\-*/%])\s*", r" \1 ", best)
    shown = re.sub(r"\s+", " ", shown).replace("( ", "(").replace(" )", ")").strip()
    shown = re.sub(r"(^|\() ?- ", r"\1-", shown)
    shown = shown.replace("**", "^").replace("*", "×").replace("/", "÷")
    try:
        v = _ev(ast.parse(expr, mode="eval"))
    except ZeroDivisionError:
        return f"{shown} — หารด้วยศูนย์ไม่ได้ (ไม่มีคำตอบที่เป็นตัวเลข)", []
    except (SyntaxError, ValueError, OverflowError, TypeError):
        return None
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return None
    return f"{shown} = {_num(v)}", []


# ── 2) เปอร์เซ็นต์ ──────────────────────────────────────────
def percent(text: str):
    t = str(text or "").replace(",", "")
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|เปอร์เซ็นต์|เปอร์เซนต์)\s*(?:ของ|of)\s*(\d+(?:\.\d+)?)", t, _I)
    if m:
        p, base = float(m.group(1)), float(m.group(2))
        return f"{_num(p)}% ของ {_num(base)} = {_num(base * p / 100)}", [f"{_num(base)} × {_num(p)} ÷ 100"]
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:บาท)?\s*(ลด|เพิ่ม|ขึ้น|off|discount)\s*(\d+(?:\.\d+)?)\s*(?:%|เปอร์เซ็นต์)", t, _I)
    if m:
        base, how, p = float(m.group(1)), m.group(2), float(m.group(3))
        down = how in ("ลด", "off", "discount")
        v = base * (1 - p / 100) if down else base * (1 + p / 100)
        return (f"{_num(base)} {'ลด' if down else 'เพิ่ม'} {_num(p)}% = {_num(round(v, 2))}",
                [f"{_num(base)} × ({100 - p if down else 100 + p:g} ÷ 100)", f"ต่างกัน {_num(round(abs(v - base), 2))}"])
    return None


# ── 3) แปลงหน่วย ───────────────────────────────────────────
# ชื่อหน่วย → (กลุ่ม, ค่าในหน่วยฐาน)  ฐาน: กรัม · เมตร · มิลลิลิตร · ตารางเมตร
_UNITS = [
    (r"กิโลกรัม|กิโล(?!เมตร)|kg|kilograms?|กก\.?", "mass", 1000), (r"กรัม|g\b|grams?", "mass", 1),
    (r"ปอนด์|lbs?|pounds?", "mass", 453.59237), (r"ออนซ์|oz|ounces?", "mass", 28.349523125),
    (r"ขีด", "mass", 100), (r"ตัน|tonnes?|tons?", "mass", 1_000_000),
    (r"กิโลเมตร|กม\.?|km|kilometers?|kilometres?", "len", 1000),
    (r"เซนติเมตร|เซน(?:ต์)?|ซม\.?|cm|centimeters?", "len", 0.01),
    (r"มิลลิเมตร|มม\.?|mm|millimeters?", "len", 0.001), (r"เมตร|ม\.|m\b|meters?|metres?", "len", 1),
    (r"ไมล์|miles?", "len", 1609.344), (r"ฟุต|ft|feet|foot", "len", 0.3048),
    (r"นิ้ว|inch(?:es)?|in\b", "len", 0.0254), (r"หลา|yards?", "len", 0.9144), (r"วา(?!ง)", "len", 2),
    (r"ลิตร|liters?|litres?|l\b", "vol", 1000), (r"มิลลิลิตร|มล\.?|ซีซี|cc|ml", "vol", 1),
    (r"แกลลอน|gallons?", "vol", 3785.411784), (r"ช้อนโต๊ะ|tbsp", "vol", 15), (r"ช้อนชา|tsp", "vol", 5),
    (r"ไร่", "area", 1600), (r"งาน", "area", 400), (r"ตาราง(?:วา)|ตร\.?\s?วา", "area", 4),
    (r"ตาราง(?:เมตร)|ตร\.?\s?ม\.?|sq\.?\s?m|m2|m²", "area", 1), (r"เอเคอร์|acres?", "area", 4046.8564224),
    (r"เฮกตาร์|hectares?|ha\b", "area", 10000),
]
_U_ALT = "|".join(f"(?:{u[0]})" for u in _UNITS)


def _unit(name: str):
    for rx, grp, f in _UNITS:
        if re.fullmatch(rf"(?:{rx})", name.strip(), _I):
            return grp, f
    return None


def convert(text: str):
    t = str(text or "").replace(",", "")
    # อุณหภูมิ
    m = re.search(r"(-?\d+(?:\.\d+)?)\s*(?:องศา\s*)?(เซลเซียส|ฟาเรนไฮต์|°?\s?[cf]\b)\s*(?:เป็น|=|to|in|คือ)\s*(?:กี่\s*)?(?:องศา\s*)?(เซลเซียส|ฟาเรนไฮต์|°?\s?[cf]\b)", t, _I)
    if m:
        v, a, b = float(m.group(1)), m.group(2).lower(), m.group(3).lower()
        fa, fb = ("ฟาเรน" in a or a.endswith("f")), ("ฟาเรน" in b or b.endswith("f"))
        if fa == fb:
            return None
        if fa:
            r = (v - 32) * 5 / 9
            return f"{_num(v)} °F = {_num(round(r, 1))} °C", [f"({_num(v)} − 32) × 5 ÷ 9"]
        r = v * 9 / 5 + 32
        return f"{_num(v)} °C = {_num(round(r, 1))} °F", [f"{_num(v)} × 9 ÷ 5 + 32"]
    m = re.search(rf"(\d+(?:\.\d+)?)\s*({_U_ALT})\s*(?:เท่ากับ|เป็น|=|to|in|คือ|ได้)\s*(?:กี่|how many)?\s*({_U_ALT})", t, _I)
    if not m:
        return None
    v, ua, ub = float(m.group(1)), _unit(m.group(2)), _unit(m.group(3))
    if not ua or not ub or ua[0] != ub[0]:
        return None
    r = v * ua[1] / ub[1]
    r = round(r, 4) if abs(r) < 1000 else round(r, 2)
    return (f"{_num(v)} {m.group(2).strip()} = {_num(r)} {m.group(3).strip()}",
            [f"1 {m.group(2).strip()} = {_num(round(ua[1] / ub[1], 6))} {m.group(3).strip()}"])


# ── 4) BMI (เกณฑ์คนเอเชีย) ──────────────────────────────────
def bmi(text: str):
    t = str(text or "")
    if not re.search(r"bmi|บีเอ็มไอ|ดัชนีมวลกาย|อ้วนไหม|น้ำหนักเกิน(?:ไหม|มั้ย)", t, _I):
        return None
    h = re.search(r"(?:สูง|height)\s*(\d{2,3}(?:\.\d+)?)\s*(ซม|cm|เซน|ม\.?|m)?", t, _I)
    w = re.search(r"(?:หนัก|น้ำหนัก|weight)\s*(\d{2,3}(?:\.\d+)?)", t, _I)
    if not h or not w:
        return None
    hv, wv = float(h.group(1)), float(w.group(1))
    hm = hv / 100 if hv > 3 else hv
    if not (1.0 <= hm <= 2.4 and 20 <= wv <= 300):
        return None
    b = wv / hm ** 2
    if b < 18.5:
        lv = "น้อยกว่าเกณฑ์"
    elif b < 23:
        lv = "ปกติ"
    elif b < 25:
        lv = "น้ำหนักเกิน"
    elif b < 30:
        lv = "อ้วนระดับ 1"
    else:
        lv = "อ้วนระดับ 2"
    lo, hi = 18.5 * hm ** 2, 22.9 * hm ** 2
    return (f"BMI = {b:.1f} — {lv} (เกณฑ์คนเอเชีย)",
            [f"{_num(wv)} ÷ ({hm:.2f} × {hm:.2f})",
             f"น้ำหนักที่อยู่ในเกณฑ์ปกติสำหรับความสูงนี้: {lo:.0f}–{hi:.0f} กก.",
             "BMI ไม่แยกกล้ามเนื้อกับไขมัน — ดูรอบเอวคู่กัน (ไม่ควรเกินส่วนสูง ÷ 2)"])


# ── 5) ดอกเบี้ย ────────────────────────────────────────────
def interest(text: str):
    t = str(text or "").replace(",", "")
    if not re.search(r"ดอกเบี้ย|interest", t, _I):
        return None
    r = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|เปอร์เซ็นต์)", t)
    p = re.search(r"(?:เงินต้น|ฝาก|กู้|ยืม|principal|loan|deposit)\D{0,6}(\d+(?:\.\d+)?)", t, _I)
    n = re.search(r"(\d+(?:\.\d+)?)\s*(ปี|เดือน|years?|months?)", t, _I)
    if not (r and p and n):
        return None
    rate, P, N = float(r.group(1)) / 100, float(p.group(1)), float(n.group(1))
    years = N / 12 if n.group(2).startswith(("เดือน", "month")) else N
    simple = P * rate * years
    comp = P * (1 + rate) ** years - P
    return (f"ดอกเบี้ยแบบธรรมดา {_num(round(simple, 2))} บาท · ทบต้นรายปี {_num(round(comp, 2))} บาท",
            [f"แบบธรรมดา: {_num(P)} × {r.group(1)}% × {_num(round(years, 4))} ปี",
             f"แบบทบต้น: {_num(P)} × (1 + {rate:g})^{_num(round(years, 4))} − {_num(P)}",
             f"รวมเงินต้นแล้ว: ธรรมดา {_num(round(P + simple, 2))} · ทบต้น {_num(round(P + comp, 2))}"])


_ORDER = (bmi, interest, convert, percent, arithmetic)


def solve(text: str):
    """คืน (คำตอบ, [วิธีคิด]) หรือ None ถ้าไม่ใช่โจทย์คำนวณ"""
    t = str(text or "")
    # โจทย์จริงสั้น · เลขยาวเกิน 30 หลักหรือข้อความยาวมาก = ไม่ใช่โจทย์ (และกัน regex ทำงานแบบกำลังสอง)
    if len(t) > 400 or re.search(r"\d{31}", t):
        return None
    for f in _ORDER:
        try:
            r = f(text)
        except Exception:
            r = None
        if r:
            return r
    return None


def reply(text: str, footer: bool = True):
    r = solve(text)
    if not r:
        return None
    ans, steps = r
    body = ans + ("\n\n" + "\n".join(f"· {s}" for s in steps) if steps else "")
    tag = "\n· ตอบจากสมการของระบบ — ไม่ได้ใช้ AI" if footer else ""
    return body + "\n\n— LYLA ◈" + tag
