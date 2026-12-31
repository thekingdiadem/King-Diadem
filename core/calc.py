"""คำนวณจริงแบบไม่เดา — เลขคณิต เปอร์เซ็นต์ แปลงหน่วย (รวมไร่ งาน ตารางวา) BMI และดอกเบี้ย

ทุกคำตอบแสดงวิธีคิด เพื่อให้คนอ่านตรวจเองได้ · ไม่ใช้ eval ของ Python: แปลงเป็นต้นไม้นิพจน์ (ast)
แล้วคำนวณเฉพาะตัวเลขกับเครื่องหมาย + − × ÷ ยกกำลัง วงเล็บ เท่านั้น
"""
from __future__ import annotations

import ast
import math
import operator
import re

from core.amounts import PER_YEAR, changes_midway, has_range, rate_period, ready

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
    if v and abs(v) < 1e-3:                      # "1 มิลลิเมตร = 0 กิโลเมตร" "1 ÷ 3,000,000 = 0" — เลขเล็กมากไม่ใช่ศูนย์
        return f"{v:.{3 - math.floor(math.log10(abs(v)))}f}".rstrip("0")
    s = f"{v:,.6f}".rstrip("0").rstrip(".")
    return s


# วันที่และเวลา ไม่ใช่โจทย์เลข — เดิม "วันที่ 12/5/2569" ถูกหารเป็น 0.000934 และ "09:30-12:00" ได้ 30 - 12 = 18
_DATE_TIME = re.compile(
    r"(?<![\d/.-])(?:0?[1-9]|[12]\d|3[01])([/-])(?:0?[1-9]|1[0-2])\1(?:19|20|21|24|25|26)\d\d(?![\d/.-])"   # 12/5/2569
    r"|(?<![\d/.-])(?:19|20|21|24|25|26)\d\d([/-])(?:0?[1-9]|1[0-2])\2(?:0?[1-9]|[12]\d|3[01])(?![\d/.-])"  # 2026-12-31
    r"|(?:วันที่|\bdate\b)\s*\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?(?![\d/])"                                  # วันที่ 12/5
    r"|(?<![\d:])(?:[01]?\d|2[0-4]):[0-5]\d(?::[0-5]\d)?(?![\d:])", _I)                                     # 09:30


def _percent_steps(expr: str) -> str:
    """"200 + 10%" ในชีวิตจริงคือบวกเพิ่ม 10% ของ 200 (= 220) ไม่ใช่ 200 + 0.1 — คิดจากยอดที่อยู่ก่อนหน้า
    ถ้ายอดก่อนหน้าเป็นเปอร์เซ็นต์เอง (5% + 3%) หรือเปอร์เซ็นต์ถูกคูณ/หารต่อ คงความหมายเดิม (÷ 100)"""
    pos = 0
    while True:
        m = re.compile(r"([+-])\s*(\d+(?:\.\d+)?)\s*%(?!\s*[\d(*/])").search(expr, pos)
        if not m:
            break
        depth, start = 0, 0
        for i in range(m.start() - 1, -1, -1):              # ย้อนหาวงเล็บเปิดที่ครอบอยู่
            depth += (expr[i] == ")") - (expr[i] == "(")
            if depth < 0:
                start = i + 1
                break
        left = expr[start:m.start()].strip()
        if not re.search(r"[\d)]$", left) or "%" in left:
            pos = m.end()
            continue
        head = f"{expr[:start]}(({left}) * (1 {m.group(1)} {m.group(2)}/100))"
        expr, pos = head + expr[m.end():], len(head)
    return re.sub(r"(\d+(?:\.\d+)?)\s*%(?!\s*\d)", r"(\1/100)", expr)     # 7% → 0.07 (แต่ 10 % 3 ยังเป็นเศษ)


def arithmetic(text: str):
    t = _DATE_TIME.sub(" ; ", str(text or ""))
    if not _ASK.search(t) and not re.fullmatch(r"[\d\s.,+\-*/()%^x×÷=?]+", t.strip()):
        return None
    s = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", t)       # เดิมใช้ \b: "1,200บาท" ตัวไทยติดเลข ลูกน้ำไม่ถูกตัด กลายเป็น 1 กับ 200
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
    # ช่วงค่าปกติบนใบแล็บ "(0.8-1.8)" "0.4-4.0" ไม่ใช่โจทย์ลบ
    rg = re.fullmatch(r"\(?(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)\)?", best)
    if rg and float(rg[1]) < float(rg[2]) and ("(" in best or "." in best) \
            and not re.fullmatch(r"[\d\s.,+\-*/()%^x×÷=?]+", t.strip()):
        return None
    pure = re.fullmatch(r"[\d\s.,+\-*/()%^x×÷=?]+", t.strip())
    if not pure and re.search(r"%\s*\d", best):
        return None                                      # "ผ่อน 0% 10 เดือน" ไม่ใช่เศษของการหาร
    rg = re.fullmatch(r"(\d+(?:\.\d+)?)\s?%?\s?-\s?(\d+(?:\.\d+)?)\s?%?", best)
    if not pure and rg and float(rg[1]) < float(rg[2]):
        return None                                      # "ราคา 15,000-18,000" "ดอก 1.5%-2.2%" คือช่วง
    expr = _percent_steps(best)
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
        # "ลด 20% แล้วลดอีก 10%" ลดทีละขั้นจากยอดที่เหลือ — เดิมหยุดที่ขั้นแรก บอก 1,200 ทั้งที่จริง 1,080
        more = re.findall(r"(ลด|เพิ่ม|ขึ้น|บวก)[^\d%]{0,14}?(\d+(?:\.\d+)?)\s*(?:%|เปอร์เซ็นต์)", t[m.end():])
        if more:
            v, steps = base, []
            for h, q in [(how, p)] + [(h, float(q)) for h, q in more]:
                k = 100 - q if h in ("ลด", "off", "discount") else 100 + q
                steps.append(f"{_num(round(v, 2))} × ({k:g} ÷ 100) = {_num(round(v * k / 100, 2))}")
                v = v * k / 100
            return f"{_num(base)} คิดทีละขั้นแล้ว = {_num(round(v, 2))}", steps
        if re.search(r"(?:แล้ว|และ|บวก|ลบ|ลด|หัก|เพิ่ม|\+)[^\d]{0,14}\d", t[m.end():]):
            return None                             # ยังมีส่วนลดหรือค่าส่งเป็นบาทต่ออีก บอกแค่ขั้นแรกจะเป็นเลขผิด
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
    (r"ขีด", "mass", 100), (r"ตัน|tonnes?", "mass", 1_000_000),
    (r"(?:short )?tons?", "mass", 2000 * 453.59237),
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
    def fit(x):
        return x if 0 < abs(x) < 1e-3 else round(x, 4) if abs(x) < 1000 else round(x, 2)
    one = ua[1] / ub[1]
    return (f"{_num(v)} {m.group(2).strip()} = {_num(fit(v * one))} {m.group(3).strip()}",
            [f"1 {m.group(2).strip()} = {_num(one if abs(one) < 1e-3 else round(one, 6))} {m.group(3).strip()}"])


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
    b = round(wv / hm ** 2 + 1e-9, 1)            # ตัดเกณฑ์จากเลขที่แสดง — เดิม 22.99 แสดงเป็น 23.0 แต่บอกว่าปกติ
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
_THAI_AMOUNT = re.compile(r"\d+(?:\.\d+)?\s*(?:ล้าน|แสน|หมื่น|พัน)(?!ธ)(?:\s*\d+(?:\.\d+)?\s*(?:ล้าน|แสน|หมื่น|พัน)(?!ธ))*")


def _plain_amounts(t: str) -> str:
    """"1 แสน" → "100000" · "1 ล้าน 5 แสน" → "1500000" — เดิมอ่านแค่เลขหน้า ฝาก 1 แสน 2% 3 ปี ได้ดอกเบี้ย 0.06 บาท"""
    def one(m):
        v = sum(float(n) * _THAI_MULT[u] for n, u in re.findall(r"(\d+(?:\.\d+)?)\s*(ล้าน|แสน|หมื่น|พัน)", m.group(0)))
        return f"{round(v, 2):.2f}".rstrip("0").rstrip(".") + " "
    return _THAI_AMOUNT.sub(one, t)


def interest(text: str):
    t = _plain_amounts(str(text or "").replace(",", ""))
    if not re.search(r"ดอกเบี้ย|ดอก\s*\d|interest", t, _I):
        return None
    r = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|เปอร์เซ็นต์)", t)
    p = (re.search(r"(?:เงินต้น|ฝาก|กู้|ยืม|principal|loan|deposit)[^%\n]{0,24}?(?<![\d.])(\d+(?:\.\d+)?)(?![\d.]*\s*(?:%|เปอร์|เดือน|ปี|วัน|งวด|คน))", t, _I)
         or re.search(r"(?:มี(?:เงิน)?)\s?(\d+(?:\.\d+)?)(?![\d.]*\s*(?:%|เปอร์))(?=\D{0,6}ฝาก)", t))
    n = re.search(r"(\d+(?:\.\d+)?)\s*(ปี|เดือน|years?|months?)", t, _I)
    if has_range(t) or changes_midway(t) or (n and float(n.group(1)) > 600) or len(set(re.findall(r"\d+(?:\.\d+)?(?=\s*%)", t))) > 1:
        return None                                     # มีสองอัตรา หรือบอกเป็นช่วง ไม่รู้ว่าเลขไหน
    if len({m for m in re.findall(r"(\d+(?:\.\d+)?)\s*(?:เดือน|ปี|อาทิต|สัปดาห์|วัน)", t)}) > 1:
        return None                                     # "กู้ 3 เดือน จ่ายดอกแล้ว 1 เดือน"
    if not (r and p and n):
        return None
    per = rate_period(t[r.end():])
    if per != "ปี":                              # "5% ต่อเดือน 3 เดือน" เคยถูกนับเป็น 5% ต่อปี: บอกดอก 125 ทั้งที่จริง 1,500
        months = float(n.group(1)) * (1 if n.group(2).casefold().startswith(("เดือน", "month")) else 12)
        k = {"วัน": 30, "สัปดาห์": 52 / 12, "เดือน": 1}[per] * months
        P, q = float(p.group(1)), float(r.group(1)) / 100
        simple, comp = P * q * k, P * (1 + q) ** k - P
        out = [f"แบบธรรมดา: {_num(P)} × {r.group(1)}% × {_num(round(k, 4))} {per}",
               f"แบบทบต้น: {_num(P)} × (1 + {q:g})^{_num(round(k, 4))} − {_num(P)}",
               f"รวมเงินต้นแล้ว: ธรรมดา {_num(round(P + simple, 2))} · ทบต้น {_num(round(P + comp, 2))}",
               f"เทียบเป็นดอกเบี้ยราว {q * PER_YEAR[per] * 100:,.4g}% ต่อปี"]
        if q * PER_YEAR[per] > 0.15 and re.search(r"กู้|ยืม|loan|borrow", t, _I):
            out.append("กฎหมายให้คนทั่วไปคิดดอกเบี้ยเงินกู้ได้ไม่เกิน 15% ต่อปี ปรึกษาศูนย์ดำรงธรรม 1567 ได้ฟรี")
        return f"ดอกเบี้ยแบบธรรมดา {_num(round(simple, 2))} บาท · ทบต้นทุก{per} {_num(round(comp, 2))} บาท", out
    rate, P, N = float(r.group(1)) / 100, float(p.group(1)), float(n.group(1))
    years = N / 12 if n.group(2).casefold().startswith(("เดือน", "month")) else N
    simple = P * rate * years
    comp = P * (1 + rate) ** years - P
    if re.search(r"ทบ(?:ต้น)?(?:ทุก|ราย)เดือน|compounded monthly", t, _I):
        c12 = P * (1 + rate / 12) ** (12 * years) - P
        return (f"ดอกเบี้ยทบต้นทุกเดือน {_num(round(c12, 2))} บาท · รวมเงินต้น {_num(round(P + c12, 2))} บาท",
                [f"{_num(P)} × (1 + {r.group(1)}% ÷ 12)^{_num(round(12 * years, 4))} − {_num(P)}"])
    return (f"ดอกเบี้ยแบบธรรมดา {_num(round(simple, 2))} บาท · ทบต้นรายปี {_num(round(comp, 2))} บาท",
            [f"แบบธรรมดา: {_num(P)} × {r.group(1)}% × {_num(round(years, 4))} ปี",
             f"แบบทบต้น: {_num(P)} × (1 + {rate:g})^{_num(round(years, 4))} − {_num(P)}",
             f"รวมเงินต้นแล้ว: ธรรมดา {_num(round(P + simple, 2))} · ทบต้น {_num(round(P + comp, 2))}"])


# ── 6) ผ่อนหนี้: ลดต้นลดดอก (บ้าน บัตร สินเชื่อบุคคล) · ดอกเบี้ยคงที่ (เช่าซื้อรถ มอเตอร์ไซค์) ──
_THAI_MULT = {"ล้าน": 1_000_000, "แสน": 100_000, "หมื่น": 10_000, "พัน": 1_000}


def _money(t: str, rx: str):
    m = re.search(r"(?:" + rx + r")\D{0,12}?(\d+(?:\.\d+)?)(?![\d.])(?!\s*(?:%|เปอร์))\s*(ล้าน|แสน|หมื่น|พัน)?", t, _I)
    if not m:
        return None
    return float(m.group(1)) * _THAI_MULT.get(m.group(2) or "", 1)


def _baht(v: float) -> str:
    return _num(round(v, 2)) + " บาท"


def loan(text: str):
    t = str(text or "").replace(",", "")
    if not re.search(r"กู้|ผ่อน|หนี้|งวด|เช่าซื้อ|สินเชื่อ|loan|install?ment|mortgage", t, _I):
        return None
    if has_range(t) or changes_midway(t) or re.search(r"กู้(?:ได้|ให้)?\s*\d+(?:\.\d+)?\s*%|(?:จ่าย|ผ่อน|คืน)(?:ดอก)?(?:ไป)?แล้ว", t):
        return None                                 # กู้ได้ 90% ของราคา หรือจ่ายไปบางส่วนแล้ว ยอดไม่ใช่เลขที่เห็น
    if re.search(r"ทบต้น|ไม่ทบ|นอกระบบ|จ่ายแต่ดอก|รายวัน", t) and not re.search(r"ผ่อน|งวด|ลดต้น", t):
        return None                                 # กู้แบบเก็บแต่ดอก ไม่ใช่ผ่อนลดต้นลดดอก — ให้ interest() คิด
    pay = _money(t, r"(?:ผ่อน|จ่าย|ส่ง)(?:เดือนละ|งวดละ)|(?:เดือนละ|งวดละ)|pay(?:ing)?\s*(?:per month|monthly)?")
    P = _money(t, r"(?:กู้|ยืม|เงินต้น|ยอดหนี้|ยอดกู้|ยอดจัด|หนี้|ราคา|loan|borrow(?:ed)?|principal)")
    rm = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|เปอร์เซ็นต์)\s*(ต่อเดือน|/\s*เดือน|a month|per month|monthly)?", t, _I)
    term = re.search(r"(\d+)\s*(งวด|เดือน|ปี|months?|years?)(?!\s*ละ)", re.sub(r"(?:เดือนละ|งวดละ)\s*\d+(?:\.\d+)?", "", t), _I)
    if len({(a, b[:2]) for a, b in re.findall(r"(\d+)\s*(งวด|เดือน|ปี)(?!\s*(?:แรก|ละ|แล้ว))", re.sub(r"(?:เดือนละ|งวดละ)\s*\d+(?:\.\d+)?", "", t))}) > 1:
        return None                                 # บอกระยะเวลามาสองค่า ไม่รู้ว่าเลขไหนเป็นของเขา
    if P is None or rm is None or (term is None and pay is None) or P <= 0:
        return None
    # เงินดาวน์ไม่ได้กู้ — "ราคา 800,000 ดาวน์ 200,000" เคยคิดดอกจาก 800,000 เต็ม
    down_pct = re.search(r"(?:ดาวน์|down(?: payment)?)\D{0,8}?(\d+(?:\.\d+)?)\s*(?:%|เปอร์เซ็นต์)", t, _I)
    down = P * float(down_pct.group(1)) / 100 if down_pct else _money(t, r"ดาวน์|down(?: payment)?")
    if down_pct:                                    # "ดาวน์ 20% ดอก 3%" — เปอร์เซ็นต์แรกเป็นเงินดาวน์ ไม่ใช่ดอกเบี้ย
        rm = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|เปอร์เซ็นต์)\s*(ต่อเดือน|/\s*เดือน|a month|per month|monthly)?", t[:down_pct.start()] + " " * (down_pct.end() - down_pct.start()) + t[down_pct.end():], _I)
        if rm is None:
            return None
    if down and re.search(r"ยอดจัด|ยอดกู้|กู้\s*\d", t):
        down = 0                                    # บอกยอดกู้มาเองแล้ว หักดาวน์อีกจะซ้ำ
    if down:
        if down >= P:
            return None
        P -= down
    if rate_period(t[rm.start() + len(rm.group(1)):].lstrip(" %").removeprefix("เปอร์เซ็นต์")) in ("วัน", "สัปดาห์"):
        return None                                 # ดอกรายวันหรือรายสัปดาห์ สูตรผ่อนรายเดือนใช้ไม่ได้
    rate_m = float(rm.group(1)) / 100 if rm.group(2) else float(rm.group(1)) / 100 / 12
    n = None
    if term:
        n = int(term.group(1)) * (12 if term.group(2).casefold().startswith(("ปี", "year")) else 1)
        if not (1 <= n <= 600):
            return None
    flat = bool(re.search(r"คงที่|flat|ผ่อนรถ|เช่าซื้อ|ไฟแนนซ์รถ|มอเตอร์ไซค์|มอไซค์|รถยนต์", t, _I))
    rate_lbl = f"{rm.group(1)}% {'ต่อเดือน' if rm.group(2) else 'ต่อปี'}"
    r = _loan_core(P, rate_m, n, pay, flat, rate_lbl, rm)
    if r and down:
        r[1].insert(0, f"ยอดที่กู้จริง = {_num(round(P + down, 2))} − ดาวน์ {_num(round(down, 2))} = {_num(round(P, 2))}")
    if r and rate_m * 12 > 0.25:
        r[1].append(f"ดอกเบี้ยราว {rate_m * 1200:.0f}% ต่อปี สูงกว่าเพดานสินเชื่อส่วนบุคคลในระบบ (25% ต่อปี) — "
                    "ถ้าเป็นเงินกู้นอกระบบ กฎหมายให้คิดได้ไม่เกิน 15% ต่อปี ปรึกษาศูนย์ดำรงธรรม 1567 ได้ฟรี")
    return r


def _loan_core(P, rate_m, n, pay, flat, rate_lbl, rm):
    if flat and n:
        total_int = P * rate_m * n
        a = (P + total_int) / n
        if rate_m == 0:                              # ผ่อน 0% — เดิมหารด้วยศูนย์แล้วเงียบไป
            return (f"ผ่อน 0%: งวดละ {_baht(a)} × {n} งวด · ไม่มีดอกเบี้ย",
                    [f"ค่างวด = {_num(P)} ÷ {n}", "ดูค่าธรรมเนียมหรือประกันที่พ่วงมา และเงื่อนไขถ้าจ่ายช้า ดอกเบี้ยอาจกลับมาคิดเต็ม"])
        # ดอกเบี้ยแท้จริงแบบลดต้นลดดอกที่ให้ค่างวดเท่ากัน (หาแบบแบ่งครึ่งช่วง)
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = (lo + hi) / 2
            if P * mid / (1 - (1 + mid) ** -n) > a:
                hi = mid
            else:
                lo = mid
        eff = lo * 12 * 100
        return (f"ดอกเบี้ยคงที่: ผ่อนงวดละ {_baht(a)} × {n} งวด · ดอกเบี้ยรวม {_baht(total_int)}",
                [f"ดอกเบี้ยรวม = {_num(P)} × {rate_lbl} × {_num(round(n / 12, 4))} ปี (คิดจากเงินต้นเต็มก้อนตลอดสัญญา)",
                 f"ค่างวด = ({_num(P)} + {_num(round(total_int, 2))}) ÷ {n}",
                 f"เทียบเป็นแบบลดต้นลดดอกแล้ว ดอกเบี้ยจริงประมาณ {eff:.1f}% ต่อปี — ราว {eff / (rate_m * 1200):.1f} เท่าของตัวเลขในสัญญา",
                 "ค่างวดเช่าซื้อรถจริงมักบวก VAT 7% อีก ตัวเลขนี้ยังไม่รวม",
                 "ปิดก่อนกำหนด: ตามกฎหมายเช่าซื้อรถ ต้องได้ส่วนลดดอกเบี้ยที่ยังไม่ถึงกำหนด — ถามไฟแนนซ์ให้คำนวณเป็นลายลักษณ์อักษร"])
    if n and pay is None:
        a = P / n if rate_m == 0 else P * rate_m / (1 - (1 + rate_m) ** -n)
        return (f"ลดต้นลดดอก: ผ่อนเดือนละ {_baht(a)} × {n} งวด · ดอกเบี้ยรวม {_baht(a * n - P)}",
                [f"ค่างวด = {_num(P)} × r ÷ (1 − (1 + r)^−{n}) โดย r = {rate_lbl} ÷ {'1' if rm.group(2) else '12'} = {rate_m * 100:.4g}% ต่อเดือน",
                 f"จ่ายรวมทั้งหมด {_baht(a * n)}",
                 f"เดือนแรกเป็นดอกเบี้ย {_baht(P * rate_m)} ที่เหลือ {_baht(a - P * rate_m)} ไปตัดเงินต้น — โปะเพิ่มช่วงต้นสัญญาช่วยลดดอกเบี้ยได้มากที่สุด"])
    first_int = P * rate_m
    if pay <= first_int:
        need = first_int + 1
        return (f"ผ่อนเดือนละ {_baht(pay)} ไม่พอแม้แต่ดอกเบี้ย — หนี้จะไม่ลดเลย (หรือพอกขึ้น)",
                [f"ดอกเบี้ยเดือนแรก = {_num(P)} × {rate_m * 100:.4g}% = {_baht(first_int)}",
                 f"ต้องผ่อนมากกว่า {_baht(first_int)} ต่อเดือน เงินต้นถึงจะเริ่มลด (อย่างน้อยราว {_baht(math.ceil(need))})",
                 "ถ้าผ่อนไม่ไหวจริง ติดต่อเจ้าหนี้ขอปรับโครงสร้างหนี้ หรือปรึกษาศูนย์คุ้มครองผู้ใช้บริการทางการเงิน ธปท. โทร 1213"])
    months = math.ceil(-math.log(1 - P * rate_m / pay) / math.log(1 + rate_m)) if rate_m > 0 else math.ceil(P / pay)
    total = 0.0
    bal = P
    for _ in range(months):
        it = bal * rate_m
        step = min(pay, bal + it)
        total += step
        bal = bal + it - step
    y, mo = divmod(months, 12)
    span = (f"{y} ปี " if y else "") + (f"{mo} เดือน" if mo else "")
    return (f"ผ่อนเดือนละ {_baht(pay)} จะหมดใน {months} เดือน ({span.strip()}) · ดอกเบี้ยรวม {_baht(total - P)}",
            [f"งวด = −ln(1 − {_num(P)} × r ÷ {_num(pay)}) ÷ ln(1 + r) โดย r = {rate_m * 100:.4g}% ต่อเดือน (ปัดขึ้น งวดสุดท้ายจ่ายน้อยกว่า)",
             f"จ่ายรวมทั้งหมด {_baht(total)}",
             f"ถ้าเพิ่มเป็นเดือนละ {_baht(pay * 1.2)} จะหมดเร็วขึ้น — ลองพิมพ์ยอดใหม่ให้คำนวณซ้ำได้"])


_ORDER = (bmi, loan, interest, convert, percent, arithmetic)


def solve(text: str):
    """คืน (คำตอบ, [วิธีคิด]) หรือ None ถ้าไม่ใช่โจทย์คำนวณ"""
    t = str(text or "")
    # โจทย์จริงสั้น · เลขยาวเกิน 30 หลักหรือข้อความยาวมาก = ไม่ใช่โจทย์ (และกัน regex ทำงานแบบกำลังสอง)
    if len(t) > 400 or re.search(r"\d{31}", t):
        return None
    ranged = re.search(r"(?<![\d.,])\d{1,3}(?:\.\d+)?\s*[-–]\s*\d+(?:\.\d+)?\s*(?:หมื่น|พัน|แสน|ล้าน)", t)
    text = ready(t)                                  # "2 ล้าน 5 แสน" "ดอกเดือนละ 5%" → ตัวเลขเดียวกันทุกสูตร (core/amounts.py)
    for f in _ORDER:
        if ranged and f is arithmetic:
            continue                                 # "2-3 หมื่น" คือช่วง ไม่ใช่โจทย์ลบ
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
