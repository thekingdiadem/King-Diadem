"""
core/sums_first.py — คิดเลขให้เสร็จก่อน แล้วค่อยให้ AI ตอบ

ที่มา (1 ม.ค. 2570): ถาม LYLA กับ VEGA จริง 19 ข้อ ผิด 9 ข้อ และ 6 ข้อพลาดตรงคิดเลขหรือจัดเวลา
  · แอพหัก 30% คูปอง 5 ทุน 18 ขาย 45 → ตอบว่าเหลือแก้วละ 26.50 (จริง 8.50) แล้วสรุปว่ารายได้พอๆ เดิม ทั้งที่น้อยลง
  · งาน ก ส่งสิ้นวันที่ 4 → จัดให้เสร็จวันที่ 5 แล้วบอกว่าทันหมด
  · ขึ้นเงินเดือน 3,000 ต่อเดือน → เอาไปบวกเงินได้ต่อปีแค่ 3,000
  · ประโยคแรกบอก 1,220 บาท แล้วกลางคำตอบแก้เป็น 610
โมเดลตอบทันทีโดยไม่ได้ทด โค้ดจึงทดให้ และส่งยอดที่คิดแล้วไปพร้อมคำถาม

สองชั้น
  1) work()   โจทย์รูปที่พบบ่อย: โค้ดอ่านตัวเลขและคิดให้หมด · อ่านไม่ชัดหรือเหลือเลขที่ไม่รู้ว่าเป็นอะไร = เงียบ
              (โจทย์ใหม่ 110 ข้อที่คนอื่นเขียน ชั้นนี้อ่านได้แค่ส่วนน้อย เพราะคนพิมพ์ได้ร้อยแบบ จึงต้องมีชั้นที่ 2)
  2) ASK_CALC AI เขียนสมการสั้นๆ ในแท็ก <calc> ก่อนตอบ · settle() คิดสมการนั้นซ้ำด้วยโค้ด ผิดก็แก้ทั้งสายและในคำตอบ
              แล้วตัดแท็กทิ้งก่อนถึงคนอ่าน
ไม่เพิ่มจำนวนครั้งที่เรียก AI (ชั้นที่ 2 ทำให้คำตอบของข้อที่มีเลขยาวขึ้นไม่กี่บรรทัดที่คนไม่เห็น)
ทุกบรรทัดแสดงวิธีคิด เพื่อให้ตรวจย้อนได้
"""
from __future__ import annotations

import math
import re
from itertools import permutations

_I = re.I
_MULT = {"ร้อย": 100, "พัน": 1_000, "หมื่น": 10_000, "แสน": 100_000, "ล้าน": 1_000_000}
_DIGIT = {"หนึ่ง": 1, "สอง": 2, "สาม": 3, "สี่": 4, "ห้า": 5, "หก": 6, "เจ็ด": 7, "แปด": 8, "เก้า": 9}
_D = "|".join(_DIGIT)
_M = "|".join(_MULT)

# ของที่ขายเป็นหน่วย
_UNIT = r"แก้ว|จาน|ชิ้น|กล่อง|ถุง|อัน|ตัว|ชุด|ขวด|ห่อ|ลูก|คู่|ผืน|ไม้|ซอง|กระปุก|ใบ|เล่ม|ช่อ|กิโล|โล|ชาม|ก้อน|แพ็ค|แพค"
_N = r"(\d+(?:\.\d+)?)(?![\d.]*\d)"
_G = r"[^\d\n]"
_APP = r"แอ[พป]|เดลิเวอรี่|เดลิเวอรี|ออนไลน์|แพลตฟอร์ม|grab|line\s?man|shopee|lazada|tiktok|foodpanda|robinhood"


def _plain(text: str) -> str:
    """เลขไทย ลูกน้ำ และคำบอกจำนวน → ตัวเลขล้วน · "1.6 ล้าน" → 1600000 · "วันละพัน" → วันละ 1000"""
    from core.amounts import digits as _digits
    t = _digits(text)                                  # สายยาวแบบ "แสนสองหมื่นห้า" อ่านที่เดียวกันทั้งระบบ
    t = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", t)
    num = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")

    def digits(m):
        total = sum(float(n) * _MULT[u] for n, u in re.findall(rf"(\d+(?:\.\d+)?)\s?({_M})", m[0]))
        return num(total)
    t = re.sub(rf"\d+(?:\.\d+)?\s?(?:{_M})(?!ธ)(?:\s?\d+(?:\.\d+)?\s?(?:{_M})(?!ธ))*", digits, t)
    t = re.sub(r"(\d+(?:\.\d+)?)\s?k\b", lambda m: num(float(m[1]) * 1000), t, flags=_I)
    t = re.sub(rf"({_D})({_M})({_D})?(?![ก-๙]*(?:{_M}))",
               lambda m: num(_DIGIT[m[1]] * _MULT[m[2]] + (_DIGIT[m[3]] * _MULT[m[2]] / 10 if m[3] else 0)), t)
    return re.sub(rf"(?<=ละ)\s?({_M})(?:นึง|หนึ่ง)?(?![ก-๙]*\d)", lambda m: " " + num(_MULT[m[1]]), t)


def _b(v: float) -> str:
    v = round(v + 0.0, 2)
    return f"{v:,.0f}" if v == int(v) else f"{v:,.2f}"


def _one(rx: str, t: str):
    """ตัวเลขเดียวที่ตรงแบบ · เจอหลายค่าที่ไม่เท่ากัน = ไม่แน่ใจ → None"""
    got = {float(m[1]) for m in re.finditer(rx, t, _I)}
    return got.pop() if len(got) == 1 else None


# ── 1) ขายของเป็นชิ้น: ต่อหน่วย → ต่อวัน → จุดคุ้ม ─────────────────────────────
_NOT_PRICE = rf"(?!\s?(?:%|เปอร์|(?:{_UNIT}|คน|วัน|เดือน|ปี|โมง|นาที|ชม|ชั่วโมง|ครั้ง|สาขา|งวด)(?![ก-๙])))"


def _unit_costs(t: str, price_end: int, price: float):
    """(ต้นทุนต่อหน่วย, วิธีคิด)"""
    m = re.search(rf"(?<!ลง)(?<!เงิน)(?<!คืน)(?:ต้น)?ทุน(?:รวม)?(?:อยู่(?:ที่)?|ตก|ประมาณ|ราวๆ|แค่|\s)*(?:(?:{_UNIT})ละ|ต่อ(?:{_UNIT}))?\s?(?:ประมาณ|ราวๆ|แค่)?\s?{_N}{_NOT_PRICE}", t)
    if m:
        c = float(m[1])
        return (c, "") if 0 < c < price * 3 else None
    seg = t[price_end:]
    cut = re.search(r"\n|วันละ|เดือนละ|ต่อวัน|ต่อเดือน|ขายได้|วันนึง|วันหนึ่ง|กำไร", seg)
    seg = seg[:cut.start()] if cut else seg
    vals = re.findall(rf"[ก-๙]\s?{_N}{_NOT_PRICE}", seg)
    if len(vals) < 2 or len(vals) != len(re.findall(r"\d+(?:\.\d+)?", seg)):
        return None                                    # มีเลขที่ไม่รู้ว่าเป็นอะไรปนอยู่
    vals = [float(v) for v in vals]
    if max(vals) >= price or sum(vals) >= price * 1.5:
        return None
    return sum(vals), " + ".join(_b(v) for v in vals) + " = "


def _selling(t: str) -> list:
    if re.search(rf"แถม|\d\s?(?:{_UNIT})\s?(?:ราคา)?\s?\d", t):
        return []                                      # "1 แถม 1" "3 ชิ้น 100" ต้นทุนต่อชุดไม่ใช่ต่อชิ้น
    m = re.search(rf"(?:ขาย|ราคา)(?!ได้)(?:(?!ทุน|กำไร|ลด){_G}){{0,30}}?({_UNIT})ละ\s?(?:ประมาณ|แค่)?\s?{_N}", t)
    if m:
        unit, price, end = m[1], float(m[2]), m.end()
    else:
        u = re.search(rf"(?<!ทุน)(?<!กำไร)({_UNIT})ละ\s?{_N}(?=(?:(?!วันละ|กำไร){_G}){{0,12}}ทุน)", t)
        if u:
            m = u
    if m:
        unit, price, end = m[1], float(m[2]), m.end()
    else:
        u = re.search(rf"ทุน{_G}{{0,8}}({_UNIT})ละ", t)
        p = re.search(rf"(?<!ยอด)ขาย(?:ราคา|ที่|ออก)?\s?{_N}{_NOT_PRICE}", t)
        if not u or not p:
            return []
        unit, price, end = u[1], float(p[1]), p.end()
    got = _unit_costs(t, end, price)
    if not got or price <= 0:
        return []
    cost, how = got
    margin = price - cost
    L = [f"ต่อ{unit}: ขาย {_b(price)} − ต้นทุน {how}{_b(cost)} = เหลือ {_b(margin)} บาท" + (f" (กำไร {_b(margin / cost * 100)}% ของต้นทุน)" if re.search(r"กำไร\s?\d+(?:\.\d+)?\s?%", t) else "")]

    # ลดราคา/โปร
    promo = _one(rf"(?:ลดราคา|โปรลด|ลด){_G}{{0,8}}?{_N}\s?(?:%|เปอร์เซ็น)", t)
    if promo and 0 < promo < 100:
        sale = price * (1 - promo / 100)
        left = sale - cost
        L.append(f"ลด {_b(promo)}% เหลือขาย {_b(sale)} − ต้นทุน {_b(cost)} = {'กำไร' if left > 0 else 'ขาดทุน' if left < 0 else 'เท่าทุน'} {_b(abs(left))} บาทต่อ{unit}")
        n = _one(rf"{_N}\s?{unit}(?![ก-๙])", t)
        if n and left:
            L.append(f"ขาย {_b(n)} {unit}ในโปรนี้ = {'กำไร' if left > 0 else 'ขาดทุน'}รวม {_b(abs(left) * n)} บาท")
        if left <= 0:
            L.append(f"ลดได้ไม่เกิน {math.floor((1 - cost / price) * 1000 + 1e-9) / 10:g}% ถึงจะไม่ขาดทุน")
        return L

    # ขายผ่านแอพ
    fee = _one(rf"(?:{_APP}|gp|ค่าธรรมเนียม|หัก){_G}{{0,24}}?{_N}\s?(?:%|เปอร์เซ็น)", t)
    if fee and re.search(r"(?:ไม่|ยังไม่)รวม\s?(?:แวท|แวต|vat|ภาษี)", t, _I):
        fee *= 1.07
    coupon = _one(rf"(?:คูปอง|โค้ดลด|ส่วนลด){_G}{{0,24}}?(?:{_UNIT}|ออเดอร์|บิล)ละ\s?{_N}(?!\s?%)", t) or 0
    app = price * (1 - fee / 100) - coupon - cost if fee else None
    if fee:
        L.append(f"ผ่านแอพต่อ{unit}: {_b(price)} − แอพหัก {_b(fee)}% ({_b(price * fee / 100)})" + (f" − คูปอง {_b(coupon)}" if coupon else "") +
                 f" − ต้นทุน {_b(cost)} = {'เหลือ' if app >= 0 else 'ขาดทุน'} {_b(abs(app))} บาท")

    # จำนวนที่ขายต่อวัน: เมื่อก่อน · หน้าร้าน · แอพ
    before = shop = online = None
    if re.search(r"วันละ|ต่อวัน|วันนึง|วันหนึ่ง|ทุกวัน", t):
        last = 0
        for q in re.finditer(rf"{_N}\s?(?:{unit}|ออเดอร์)(?![ก-๙]*ละ)|หน้าร้าน{_G}{{0,14}}?{_N}", t):
            v, ctx = float(q[1] or q[2]), t[max(last, q.start() - 45):q.end()]
            last = q.end()
            if re.search(r"อยาก|ต้องขาย|เป้า|ถ้า", ctx):
                continue
            if re.search(r"เมื่อก่อน|แต่ก่อน|เดิม(?:ที)?ขาย|ก่อนหน้านี้|ก่อนเข้า", ctx):
                before = v if before is None else -1
            elif fee and re.search(rf"หน้าร้าน{_G}*$|หน้าร้าน{_G}{{0,14}}?\d+", ctx) and not re.search(_APP, ctx.split("หน้าร้าน")[-1], _I):
                shop = v if shop is None else -1
            elif re.search(_APP, ctx, _I):
                online = v if online is None else -1
            else:
                shop = v if shop is None else -1
    if -1 in (before, shop, online):
        return L                                       # มีจำนวนซ้ำที่แยกไม่ออก ให้แค่ยอดต่อหน่วย
    fixed = [float(x) for x in re.findall(rf"(?:ค่า|จ้าง|เช่า|ค่าแรง)(?:(?!ขาย|กำไร){_G}){{0,20}}?วันละ\s?{_N}(?!\s?(?:{_UNIT}))", t)]
    F = sum(fixed)
    gross = None
    if online is not None and app is not None:
        s = shop or 0
        gross = s * margin + online * app
        L.append("ตอนนี้ต่อวัน: " + (f"หน้าร้าน {_b(s)} × {_b(margin)} = {_b(s * margin)} + " if s else "") +
                 f"แอพ {_b(online)} × {_b(app)} = {_b(online * app)}" + (f" → รวม {_b(gross)} บาท" if s else " บาท"))
        if before is not None:
            was = before * margin
            d = gross - was
            L.append(f"เมื่อก่อนต่อวัน: {_b(before)} × {_b(margin)} = {_b(was)} บาท → ตอนนี้{'มากขึ้น' if d > 0 else 'น้อยลง' if d < 0 else 'เท่าเดิม'}" +
                     (f"วันละ {_b(abs(d))} บาท" if d else ""))
            if coupon:
                L.append(f"เลิกออกคูปอง: ได้เพิ่มวันละ {_b(coupon * online)} เป็น {_b(gross + coupon * online)} บาท (ถ้าจำนวนเท่าเดิม)")
            if d < 0:
                need = ((was - s * margin) / online + cost + coupon) / (1 - fee / 100)
                L.append(f"ขึ้นราคาเฉพาะในแอพเป็นอย่างน้อย {_b(math.ceil(need - 1e-9))} บาท ถึงจะเท่าเมื่อก่อน (ถ้าจำนวนเท่าเดิม)")
    elif shop is not None and before is None:
        gross = shop * margin
        L.append(f"วันละ {_b(shop)} {unit}: {_b(shop)} × {_b(margin)} = {_b(gross)} บาท" + (" ก่อนหักค่าใช้จ่ายรายวัน" if F else ""))
    if F and margin > 0:
        parts = " + ".join(_b(x) for x in fixed)
        if gross is not None:
            net = gross - F
            L.append(f"หักค่าใช้จ่ายรายวัน {parts}" + (f" = {_b(F)}" if len(fixed) > 1 else "") + f" → {'เหลือ' if net >= 0 else 'ขาดทุน'}วันละ {_b(abs(net))} บาท")
        if app is None:
            L.append(f"คุ้มทุนต้องขายวันละ {math.ceil(F / margin - 1e-9)} {unit}")
    goal = _one(rf"(?:อยาก|ต้องการ|เป้า)(?:ให้|ได้|เหลือ|มี|กำไร|เงิน|จริงๆ|\s)*วันละ\s?{_N}(?!\s?(?:{_UNIT}))", t)
    if goal and margin > 0 and app is None:
        n = math.ceil((F + goal) / margin - 1e-9)
        L.append(f"อยากเหลือวันละ {_b(goal)}: ({_b(F)} + {_b(goal)}) ÷ {_b(margin)} = ต้องขายวันละ {n} {unit}" if F else
                 f"อยากเหลือวันละ {_b(goal)}: ÷ {_b(margin)} = ต้องขายวันละ {n} {unit}")
    monthly = re.search(rf"(?:ค่า|จ้าง|เช่า)(?:(?!ขาย|กำไร){_G}){{0,20}}?เดือนละ\s?{_N}", t)
    if monthly:
        L.append(f"ยอดข้างบนยังไม่หักรายจ่ายรายเดือน {_b(float(monthly[1]))} บาท")
    return L


# ── 2) ซื้อสดหรือผ่อน ────────────────────────────────────────────────────
def _cash_or_pay(t: str) -> list:
    if not re.search(r"ผ่อน|งวด|ดาวน์", t):
        return []
    m = re.search(rf"(?:เดือนละ|งวดละ)\s?{_N}(?:\s?บาท)?{_G}{{0,14}}?{_N}\s?(งวด|เดือน(?!ละ)|ปี)", t) or \
        re.search(rf"ผ่อน\s?{_N}\s?(งวด|เดือน(?!ละ)|ปี){_G}{{0,12}}?(?:เดือนละ|งวดละ)?\s?{_N}(?=\s?บาท|\s|$)", t)
    if not m:
        return []
    if m.re.pattern.startswith("ผ่อน"):
        n, span, pay = float(m[1]), m[2], float(m[3])
    else:
        pay, n, span = float(m[1]), float(m[2]), m[3]
    n = n * 12 if span == "ปี" else n
    rest = t[:m.start()] + " | " + t[m.end():]
    cash = _one(rf"(?:เงินสด|ราคาสด|ซื้อสด|จ่ายสด|(?<!เงิน)สด|ราคา(?:เต็ม|รถ|เครื่อง)?)\s?(?:อยู่(?:ที่)?|ประมาณ)?\s?{_N}(?!\s?(?:%|เดือน|วัน|งวด|ปี))", rest)
    pct = _one(rf"ดาวน์\s?{_N}\s?(?:%|เปอร์เซ็น)", rest)
    down = _one(rf"ดาวน์\s?(?:ไป|แค่|ประมาณ)?\s?{_N}(?!\s?(?:%|เปอร์|เดือน|งวด|ปี))", rest)
    if down is None:
        down = cash * pct / 100 if pct and cash else 0
        if re.search("ดาวน์", rest) and not down and not re.search(r"(?:ไม่(?:ต้อง|มี)?|ฟรี)ดาวน์|ดาวน์\s?0(?!\d)", rest):
            return []                                  # พูดถึงดาวน์แต่ไม่รู้ยอด
    if not (100 <= pay and 2 <= n <= 600):
        return []
    if not cash and re.search(r"ค้าง|ไม่ไหว|ทวง|ยึด", t):
        return []                                      # เรื่องค้างงวด ไม่ใช่เทียบสดกับผ่อน
    total = down + pay * n
    L = [f"ผ่อนรวม: " + (f"ดาวน์ {_b(down)} + " if down else "") + f"{_b(pay)} × {_b(n)} งวด ({_b(pay * n)}) = {_b(total)} บาท"]
    if cash and cash > down:
        d = total - cash
        L.append(f"ซื้อสด {_b(cash)} บาท → ผ่อน{'แพงกว่าสด' if d > 0 else 'ถูกกว่าสด' if d < 0 else 'เท่ากับสด'}" + (f" {_b(abs(d))} บาท" if d else ""))
        have = _one(rf"(?:เงินเก็บ|เงินออม|มีเงิน|มีตัง){_G}{{0,14}}?{_N}", rest)
        if have:
            L.append(f"เงินเก็บ {_b(have)}: " + (f"จ่ายสดเหลือ {_b(have - cash)}" if have >= cash else f"ไม่พอจ่ายสด ขาด {_b(cash - have)}") +
                     f" · ผ่อนเหลือวันแรก {_b(have - down)} แต่ต้องส่งเดือนละ {_b(pay)} อีก {_b(n)} งวด")
    return L


# ── 3) งานหลายชิ้น ทำทีละงาน มีกำหนดส่ง ─────────────────────────────────────
_JOB = re.compile(rf"(?:งาน|เจ้า|ชิ้น|ออเดอร์|โปรเจค|โปรเจกต์)\s?(?:ที่\s?)?([ก-ฮA-Za-z]|\d|[ก-๙A-Za-z]{{2,14}}?)\s?(?:ใช้|ทำ)(?:เวลา)?\s?{_N}\s?วัน"
                  rf"{_G}{{0,18}}?(?:ส่ง|กำหนด|เสร็จ|ภายใน|เดดไลน์|เอา){_G}{{0,14}}?(วันที่|อีก|ใน|ภายใน)\s?{_N}(\s?วัน)?"
                  rf"(?:(?:(?!งาน|เจ้า){_G}){{0,12}}?(?:ได้|ค่าจ้าง|ราคา|จ่าย)(?:เงิน)?\s?{_N})?", _I)


def _jobs(t: str) -> list:
    today = re.search(rf"วันนี้{_G}{{0,14}}?วันที่\s?{_N}", t)
    jobs = []
    for m in _JOB.finditer(t):
        name, need, kind, due, pay = m[1], float(m[2]), m[3], float(m[4]), float(m[6]) if m[6] else 0
        if kind == "วันที่":
            if not today:
                return []                              # ไม่รู้ว่าวันนี้วันที่เท่าไร
            due = due - float(today[1]) + 1
        jobs.append((name, need, due, pay))
    if not 2 <= len(jobs) <= 6 or len({j[0] for j in jobs}) != len(jobs) or \
            len(re.findall(r"\d+(?:\.\d+)?\s?วัน(?!ที่)|วันเดียว|ครึ่งวัน", t)) != sum(1 + bool(m[5]) for m in _JOB.finditer(t)):
        return []
    base = float(today[1]) - 1 if today else 0
    day = lambda d: f"วันที่ {_b(d + base)}" if today else f"วันที่ {_b(d)} นับจากวันนี้"

    def run(order):
        at, out = 0, []
        for j in order:
            at += j[1]
            out.append((j, at, max(0, at - j[2])))
        return out
    show = lambda r: " → ".join(f"{j[0]} (เสร็จ{day(at)})" for j, at, _ in r)
    head = "งานที่มี: " + " · ".join(f"{j[0]} ใช้ {_b(j[1])} วัน ส่ง{day(j[2])}" + (f" ได้ {_b(j[3])}" if j[3] else "") for j in jobs) + " · ทำทีละงานต่อกันทุกวัน "
    best = run(sorted(jobs, key=lambda j: j[2]))       # กำหนดก่อนทำก่อน: ถ้าวิธีนี้ไม่ทัน ไม่มีลำดับไหนทัน
    if not any(late for *_, late in best):
        slack = min(j[2] - at for j, at, _ in best)
        return [head + f"ทันครบทุกงาน เรียง {show(best)}", f"เหลือเผื่อน้อยสุด {_b(slack)} วัน"]
    L = [head + "ไม่มีลำดับไหนที่ส่งทันครบทุกงาน"]
    keep = []
    for k in range(len(jobs) - 1, 0, -1):
        for order in permutations(jobs, k):
            r = run(order)
            if not any(late for *_, late in r):
                keep.append((sum(j[3] for j in order), k, r))
        if keep and not all(j[3] for j in jobs):
            break
    if keep:
        pay, _, r = max(keep, key=lambda x: (x[0], x[1], -sum(at for _, at, _ in x[2])))
        drop = [j[0] for j in jobs if j[0] not in {x[0][0] for x in r}]
        L.append(f"ถ้าเลื่อนใครไม่ได้: ทำ {show(r)}" + (f" ได้ {_b(pay)} บาท" if pay else "") + f" แล้วไม่รับ {' กับ '.join(drop)}")
    moves = {}
    for order in permutations(jobs):
        late = [(j, at, d) for j, at, d in run(order) if d]
        if len(late) == 1:                             # เลื่อนเจ้าเดียวแล้วครบ
            j, at, d = late[0]
            if j[0] not in moves or d < moves[j[0]][0]:
                moves[j[0]] = (d, at, order)
    total = sum(j[3] for j in jobs)
    for name, (d, at, order) in sorted(moves.items(), key=lambda x: x[1][0])[:2]:
        L.append(f"ถ้า {name} ยอมเลื่อน {_b(d)} วัน (เป็น{day(at)}): ทำ {' → '.join(j[0] for j in order)} ครบทุกงาน" + (f" ได้ {_b(total)} บาท" if all(j[3] for j in jobs) else ""))
    return L


# ── 4) ขึ้นเงินเดือนแล้วกลัวภาษีขั้นใหม่ ────────────────────────────────────────
# อัตราภาษีเงินได้บุคคลธรรมดา: คู่มือภาษีเงินได้บุคคลธรรมดา กรมสรรพากร
# https://www.rd.go.th/fileadmin/user_upload/SMEs/infographic/guideline50_50.pdf (อ่านเมื่อ 1 ม.ค. 2570)
_TAX = ((150_000, 0), (300_000, .05), (500_000, .10), (750_000, .15), (1_000_000, .20), (2_000_000, .25), (5_000_000, .30), (math.inf, .35))


def tax(net: float) -> float:
    due, low = 0.0, 0
    for top, rate in _TAX:
        due += max(0, min(net, top) - low) * rate
        low = top
    return due


def _raise_tax(t: str) -> list:
    if "ภาษี" not in t and not re.search(r"ขั้น\s?\d+\s?%|หักลดหย่อน", t):
        return []
    net = _one(rf"(?:เงินได้|รายได้)สุทธิ{_G}{{0,45}}?{_N}(?!\s?%)", t)
    up = _one(rf"(?:เงินเดือน{_G}{{0,14}}(?:\+|เพิ่ม|ขึ้น|อีก)|(?:ขึ้น|เพิ่ม|ปรับ)เงินเดือน{_G}{{0,10}}?)\s?\+?\s?{_N}(?!\s?(?:%|เปอร์|เป็น))", t)
    if not net or not up or not 50_000 <= net or not 100 <= up <= net / 4:
        return []
    more = up * 12
    a, b = tax(net), tax(net + more)
    return [f"ขึ้นเดือนละ {_b(up)} = ปีละ {_b(more)} บาท → เงินได้สุทธิ {_b(net)} เป็น {_b(net + more)}",
            f"ภาษีคิดทีละขั้น เฉพาะส่วนที่เกินเท่านั้นที่โดนอัตราใหม่: ภาษีเดิม {_b(a)} ใหม่ {_b(b)} เพิ่ม {_b(b - a)} บาทต่อปี",
            f"ได้เงินเพิ่มจริงหลังภาษี {_b(more - (b - a))} บาทต่อปี (เดือนละราว {_b(round((more - (b - a)) / 12))}) ถ้าลดหย่อนเท่าเดิม"]


# ── 5) เงินที่เหลือจะพอถึงวันเงินออกไหม ─────────────────────────────────────────
_PAYDAY = r"เงิน(?:เดือน)?(?:จะ|ถึงจะ|กว่าจะ)?ออก|สิ้นเดือน|วันเงินเดือน|เงินเข้า"


def _till_payday(t: str) -> list:
    if not re.search(_PAYDAY, t):
        return []
    have = _one(rf"(?:เหลือ|มี)(?:เงิน|ตัง(?:ค์)?)?(?:อยู่|แค่|ติดตัว|\s)*{_N}(?!\s?(?:%|วัน|เดือน|ปี|คน|ชิ้น|มื้อ|งวด))", t)
    if not have or have < 100:
        return []
    due, names = 0.0, []
    bill = rf"(?:ค่า|ผ่อน|หนี้|บัตร)[ก-๙]{{0,12}}?\s?\d+(?:\.\d+)?(?:\s?บาท)?"
    for m in re.finditer(rf"((?:{bill}(?:\s|กับ|และ|,)*)+){_G}{{0,6}}?(?:ยังไม่(?:ได้)?จ่าย|ค้าง|ต้องจ่าย)", t):
        for b in re.finditer(r"((?:ค่า|ผ่อน|หนี้|บัตร)[ก-๙]{0,12}?)\s?(\d+(?:\.\d+)?)", m[1]):
            due += float(b[2])
            names.append(f"{b[1]} {_b(float(b[2]))}")
    lend = _one(rf"ยืม(?:เงิน|ตัง(?:ค์)?)?(?:อีก)?\s?{_N}", t) if re.search(r"(?:เพื่อน|แฟน|ญาติ|เขา|เค้า|มัน|น้อง|พี่)[ก-๙]{0,6}ยืม", t) else None
    day = _one(rf"(?:กิน|ใช้|กินใช้|ค่ากิน|ค่าข้าว|ค่าใช้จ่าย)(?:(?!เดือนละ){_G}){{0,10}}?วันละ\s?(?:ประมาณ|ราวๆ|แค่|ไม่เกิน)?\s?{_N}", t)
    days = _one(rf"อีก(?:ตั้ง|ประมาณ|ราวๆ)?\s?{_N}\s?วัน", t)
    left = have - due
    L = []
    if due:
        L.append(f"เงิน {_b(have)} − ที่ยังไม่จ่าย {' + '.join(names)} = ใช้ได้จริง {_b(left)} บาท")
    if left <= 0:
        return L + [f"ขาดอยู่ {_b(-left)} บาทตั้งแต่ยังไม่กินใช้"] if due else []
    if day:
        n = left / day
        if days:
            d = left - day * days
            L.append(f"อีก {_b(days)} วัน × {_b(day)} = ต้องใช้ {_b(day * days)} → {'พอ เหลือ' if d >= 0 else 'ไม่พอ ขาด'} {_b(abs(d))} บาท")
        else:
            L.append(f"วันละ {_b(day)}: {_b(left)} ÷ {_b(day)} = อยู่ได้ {_b(math.floor(n + 1e-9))} วัน")
            L.append(f"เขาไม่ได้บอกว่าเงินเดือนออกอีกกี่วัน ห้ามเดา: ไม่เกิน {_b(math.floor(n + 1e-9))} วันพอ เกินนั้นไม่พอ แล้วถามว่าอีกกี่วัน")
    elif days:
        L.append(f"{_b(left)} ÷ อีก {_b(days)} วัน = ใช้ได้วันละ {_b(math.floor(left / days))} บาท")
    if lend and days and lend < left:
        L.append(f"ถ้าให้ยืม {_b(lend)}: เหลือ {_b(left - lend)} = วันละ {_b(math.floor((left - lend) / days))} บาท")
    elif lend and lend >= left:
        L.append(f"ให้ยืม {_b(lend)} ไม่ได้ เพราะใช้ได้จริงแค่ {_b(left)}")
    return L


# ── 6) ย้ายห้อง: จ่ายจริงต่อเดือน กับเงินที่ต้องมีวันย้าย ─────────────────────────────
def _moving(t: str) -> list:
    if not re.search(r"ห้อง|หอ|บ้านเช่า|คอนโด", t) or not re.search(r"ใหม่|ย้าย", t):
        return []
    new = re.search(rf"(?:ห้อง|หอ|บ้าน|คอนโด|ที่)(?:เช่า)?ใหม่(?:(?!มัดจำ|เก่า){_G}){{0,16}}?{_N}(?!\s?(?:%|เดือน|วัน|ตร|ชั้น|นาที))", t)
    old = re.search(rf"(?:ตอนนี้|ปัจจุบัน|เดิม|เก่า|อยู่)(?:(?!มัดจำ|ใหม่|เงิน){_G}){{0,24}}?(?:เช่า|ห้อง|หอ|เดือนละ)(?:(?!มัดจำ|ใหม่|เงิน){_G}){{0,10}}?{_N}(?!\s?(?:%|เดือน|วัน|ตร|ชั้น|นาที))", t)
    if not new or float(new[1]) < 500:
        return []
    rent = float(new[1])
    L = []
    trip = _one(rf"(?:วิน|รถ|เดินทาง|bts|mrt|แท็กซี่|น้ำมัน|มอไซ|มอเตอร์ไซค์)(?:(?!ห้อง){_G}){{0,24}}?วันละ\s?{_N}", t)
    days = _one(rf"เดือนละ\s?{_N}\s?วัน", t)
    if old and float(old[1]) >= 500 and old.start() != new.start():
        o = float(old[1])
        ride = trip * days if trip and days else 0
        if not trip:
            d = rent - o
            L.append(f"ค่าห้องต่อเดือน: ใหม่ {_b(rent)} เทียบเดิม {_b(o)} = {'แพงขึ้น' if d > 0 else 'ถูกลง'} {_b(abs(d))} บาท ยังไม่นับค่าเดินทางที่เปลี่ยน")
        elif ride and re.search(r"เดิน(?:ไป|ถึง|แค่|ได้)|ไม่ต้อง(?:นั่ง|เสียค่า|ต่อ)รถ", t[new.start():]):
            now, d = o + ride, o + ride - rent
            L.append(f"จ่ายจริงต่อเดือน: ที่เดิม {_b(o)} + ค่ารถ {_b(trip)} × {_b(days)} วัน ({_b(ride)}) = {_b(now)} · ที่ใหม่ {_b(rent)} ไม่มีค่ารถ → ที่ใหม่{'ถูกกว่า' if d > 0 else 'แพงกว่า'}เดือนละ {_b(abs(d))} บาท")
    dep = _one(rf"มัดจำ(?:(?!เก่า|เดิม){_G}){{0,6}}?{_N}\s?เดือน", t)
    adv = _one(rf"ล่วงหน้า\s?(?:อีก)?\s?{_N}\s?เดือน", t)
    if dep is not None or adv is not None:
        dep, adv = dep or 0, adv or 0
        haul = _one(rf"(?:ค่า)?(?:ขนของ|ขนย้าย|รถขน){_G}{{0,8}}?{_N}(?!\s?(?:เดือน|วัน|คน|เที่ยว))", t) or 0
        need = rent * (dep + adv) + haul
        L.append(f"วันย้ายต้องมีเงิน: {_b(rent)} × {_b(dep + adv)} เดือน (มัดจำ {_b(dep)} + ล่วงหน้า {_b(adv)}) = {_b(rent * (dep + adv))}" + (f" + ค่าขนของ {_b(haul)} = {_b(need)}" if haul else "") + " บาท")
        have = _one(rf"(?:มีเงิน|เงินเก็บ|เงินสด|มีตัง){_G}{{0,12}}?{_N}(?!\s?(?:%|เดือน|วัน))", t)
        if have:
            d = have - need
            L.append(f"มี {_b(have)} → {'พอ เหลือ' if d >= 0 else 'ไม่พอ ขาด'} {_b(abs(d))} บาท")
        back = re.search(rf"มัดจำ(?:ห้อง|หอ|บ้าน|ที่)?(?:เก่า|เดิม){_G}{{0,8}}?{_N}{_G}{{0,24}}?คืน{_G}{{0,20}}?(หลัง|{_N}\s?วัน)", t)
        if back:
            L.append(f"มัดจำที่เดิม {_b(float(back[1]))} ได้คืนหลังย้ายออก ใช้จ่ายวันย้ายไม่ได้")
    return L


# ── 7) งานสองที่: เงินเดือนหลังหักค่ารถ กับชั่วโมงบนถนน ────────────────────────────
def _two_jobs(t: str) -> list:
    marks = list(re.finditer(r"(?:งาน|ที่|บริษัท|บ\.)\s?([A-Z]|[ก-ค])(?![A-Za-zก-๙])", t))
    if len({m[1] for m in marks[:2]}) != 2 or not re.search(r"เงินเดือน|เดือนละ|ค่ารถ|เดินทาง|งาน", t):
        return []
    days = _one(rf"เดือนละ\s?{_N}\s?วัน", t)
    out, travel = [], False
    for i, m in enumerate(marks[:2]):
        seg = t[m.start():marks[i + 1].start() if i + 1 < len(marks) else len(t)]
        pay = re.search(rf"^{_G}{{0,24}}?{_N}(?!\s?(?:%|วัน|ชม|นาที|กม|กิโล))", seg)
        if not pay or float(pay[1]) < 3000:
            return []
        ride = _one(rf"(?:ค่ารถ|ค่าเดินทาง|ค่าน้ำมัน|เดินทาง){_G}{{0,10}}?วันละ\s?{_N}(?!\s?(?:ชม|ชั่วโมง|นาที))", seg) or 0
        hrs = _one(rf"(?:ไปกลับ|เดินทาง)(?:รวม)?{_G}{{0,8}}?{_N}\s?(?:ชม|ชั่วโมง)", seg) or 0
        travel = travel or bool(ride or hrs)
        out.append((m[1], float(pay[1]), ride, hrs))
    if not travel or (not days and any(r or h for *_, r, h in out)):
        return []
    L, nets = [], []
    for name, pay, ride, hrs in out:
        net = pay - ride * (days or 0)
        nets.append((name, net))
        L.append(f"{name}: {_b(pay)}" + (f" − ค่ารถ {_b(ride)} × {_b(days)} วัน ({_b(ride * days)}) = เหลือ {_b(net)}" if ride else "") + " บาทต่อเดือน" +
                 (f" แต่เสียเวลาเดินทางเดือนละ {_b(hrs * days)} ชม." if hrs else ""))
    a, b = nets
    if a[1] != b[1]:
        hi, lo = (a, b) if a[1] > b[1] else (b, a)
        L.append(f"หลังหักค่ารถ {hi[0]} ได้มากกว่า {lo[0]} เดือนละ {_b(hi[1] - lo[1])} บาท")
    return L


# ── 8) รายได้ขึ้นๆ ลงๆ เทียบรายจ่าย · เงินเก็บอยู่ได้กี่เดือน ───────────────────────────
def _living(t: str) -> list:
    spend = _one(rf"(?:ค่าใช้จ่าย|รายจ่าย|ใช้จ่าย|กินใช้|ใช้เงิน|(?<!ให้)ใช้)(?:(?!วันละ|กำไร|รายได้){_G}){{0,14}}?เดือนละ\s?(?:ประมาณ|ราวๆ)?\s?{_N}", t)
    m = re.search(rf"(กำไร|รายได้|ยอด|ได้){_G}{{0,24}}?(?:\d+\s?เดือน{_G}{{0,10}}?)?((?:\d{{3,}}(?:\.\d+)?\s?(?:/|,|กับ|และ|แล้วก็|\s)\s?){{2,5}}\d{{3,}})(?!\s?%)", t)
    L = []
    if m and not re.search(r"อาทิตย์|สัปดาห์|วันละ|ต่อวัน|ไตรมาส", t):
        vals = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", m[2])]
        avg = sum(vals) / len(vals)
        if max(vals) > 20 * min(vals):                 # เบอร์โทรหรือรหัส ไม่ใช่รายได้
            return []
        told = re.search(r"(?<![\d.])([2-9])\s?เดือน", t)
        if told and int(told[1]) != len(vals):         # "4 เดือนล่าสุด" แต่บอกมา 3 ยอด
            return []
        L.append(f"{m[1]}เฉลี่ย {len(vals)} เดือน: ({' + '.join(_b(v) for v in vals)}) ÷ {len(vals)} = {_b(round(avg))} บาท ต่ำสุด {_b(min(vals))}")
        if spend:
            d = avg - spend
            L.append(f"เทียบรายจ่ายเดือนละ {_b(spend)} → {'เหลือ' if d >= 0 else 'ขาด'}เดือนละ {_b(abs(round(d)))} บาท" +
                     (f" และเดือนต่ำสุดขาด {_b(spend - min(vals))}" if min(vals) < spend else ""))
    save = _one(rf"(?:เงินเก็บ|เงินออม|เงินสำรอง){_G}{{0,14}}?{_N}(?!\s?(?:%|เดือน|วัน))", t)
    if spend and save and re.search(r"ลาออก|ตกงาน|ออกจากงาน|ว่างงาน|เต็มตัว|ไม่มีรายได้|พักงาน|หยุดงาน", t):
        L.append(f"เงินเก็บ {_b(save)} ÷ {_b(spend)} = อยู่ได้ {math.floor(save / spend * 10 + 1e-9) / 10:g} เดือนถ้าไม่มีรายได้เลย")
    return L


# ── 9) เซ้งหรือลงทุน เทียบกำไรกับเวลาที่เหลือในสัญญา ─────────────────────────────
def _payback(t: str) -> list:
    put = _one(rf"(?:เซ้ง|ซื้อกิจการ|ค่าแฟรนไชส์|ลงทุน)(?:(?!กำไร|เดือนละ){_G}){{0,24}}?{_N}(?!\s?(?:%|เดือน|วัน|ปี))", t)
    gain = _one(rf"กำไร(?:(?!วันละ|ปีละ){_G}){{0,10}}?เดือนละ\s?(?:ประมาณ|ราวๆ)?\s?{_N}", t)
    if not put or not gain or put < gain:
        return []
    L = [f"คืนทุน: {_b(put)} ÷ {_b(gain)} = {math.ceil(put / gain * 10 - 1e-9) / 10:g} เดือน ถ้ากำไรจริงเท่าที่บอก"]
    m = re.search(rf"สัญญา{_G}{{0,24}}?{_N}\s?(เดือน|ปี)", t)
    if m:
        k = float(m[1]) * (12 if m[2] == "ปี" else 1)
        d = gain * k - put
        L.append(f"สัญญาเหลือ {_b(k)} เดือน × {_b(gain)} = {_b(gain * k)} บาท → {'เกินทุน' if d >= 0 else 'ยังไม่คืนทุน ขาด'} {_b(abs(d))} บาทตอนหมดสัญญา")
    return L


# ── 10) ราคาที่ดินต่อไร่ ────────────────────────────────────────────────────
def _land(t: str) -> list:
    if not re.search(r"ที่ดิน|ที่(?:ของ|นา|สวน|แปลง)|แปลง", t) or not re.search(r"ซื้อ|ขาย", t):
        return []
    rai = _one(rf"{_N}\s?ไร่", t)
    price = _one(rf"(?:ให้|ราคา|เสนอ|ขาย|ซื้อ)(?:(?!ไร่ละ|ต่อไร่){_G}){{0,14}}?{_N}(?!\s?(?:ไร่|งาน|ตาราง|%|วัน|\d))", t)
    if not rai or not price or price < 10_000 or re.search(r"ไร่ละ|ต่อไร่|\d\s?งาน|ตารางวา", t):
        return []
    return [f"ราคาที่เสนอ: {_b(price)} ÷ {_b(rai)} ไร่ = ไร่ละ {_b(price / rai)} บาท (ตารางวาละ {_b(price / rai / 400)})"]


_ALL = (_selling, _cash_or_pay, _jobs, _raise_tax, _till_payday, _moving, _two_jobs, _living, _payback, _land)
# คำที่ทำให้ยอดเปลี่ยนโดยไม่มีตัวเลขบอก: หารกัน งวดแรกฟรี เงินคืน ค้างงวด ขายแค่บางส่วน หน่วยแปลก → ปล่อยให้ชั้นที่ 2 คิด
# (โจทย์หลอก 60 ข้อที่คนอื่นเขียนไว้ดักชั้นนี้ 1 ม.ค. 2570: ก่อนมีด่านนี้ ให้ยอดที่พาไปผิด 14 ข้อ)
_TWIST = re.compile(r"คนละ|หาร(?!ด้วย)|หุ้น|แบ่ง|ครึ่ง|ฟรี(?!ดาวน์)|เงินคืน|คืนเข้า|แคชแบ็ก|cash\s?back|เฉพาะ|ยกเว้น|บางส่วน|ในนั้น|ในจำนวน|รวมอยู่|จ่ายไปแล้ว|ผ่อนไปแล้ว|ส่งไปแล้ว|ปิดยอด|โปะ|"
                    r"บอลลูน|งวดสุดท้าย|งวดแรก|โหล|ต่อขีด|กรัม|สองแบบ|2\s?แบบ|สองอย่าง|2\s?อย่าง|สองเมนู|2\s?เมนู|(?:เสีย|ทิ้ง|เหลือทิ้ง|แตก)วันละ|แค่\s?\d+\s?(?:"
                    + _UNIT + r"|ออเดอร์)|(?:ปีที่แล้ว|เมื่อก่อน)(?:ราคา|ทุน)|ไม่แน่|แล้วแต่|(?:เดือน|ปี|วัน|งวด)แรก|ปิดปรับปรุง|ไม่ได้ทำงาน|ไม่มีงาน|\d\s?(?:-|–|ถึง)\s?\d", _I)
_NOT_MONEY = re.compile(r"\s?(?:เปอร์|วัน|เดือน|ปี|ขวบ|คน|ชม|ชั่วโมง|นาที|โมง|น\.|กม|กิโล|ครั้ง|รอบ|\)|ข้อ)")


def _left_out(t: str, lines: list) -> bool:
    """ยังมีเลขของผู้ใช้ที่ดูเป็นเงินหรือเปอร์เซ็นต์ และไม่ได้อยู่ในบรรทัดที่คิดให้ ("ค่าถ่านอีก50" "ต้องคืนเพื่อน 800")"""
    used = {float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*(?:\.\d+)?", " ".join(lines))}
    return any(float(m[0]) >= 1 and float(m[0]) not in used and not _NOT_MONEY.match(t, m.end())
               and not re.search(r"เงินเดือน(?:ตอนนี้|ประจำ)?\s?$", t[:m.start()])
               for m in re.finditer(r"\d+(?:\.\d+)?", t))


def work(text: str) -> list:
    """บรรทัดผลเลขจากตัวเลขของผู้ใช้ · [] = ไม่มีอะไรให้คิด หรืออ่านไม่ชัดพอ"""
    t = _plain(text)
    if len(t) > 4000 or len(re.findall(r"\d+(?:\.\d+)?", t)) < 2 or _TWIST.search(t):
        return []
    out = []
    for fn in _ALL:
        try:
            got = fn(t)
        except Exception as e:                         # ห้ามทำให้คำตอบล้ม
            print(f"⚠ sums_first.{fn.__name__}: {type(e).__name__}")
            continue
        out += got
    # ภาษีคิดจากเงินได้สุทธิกับยอดที่ขึ้นเท่านั้น เลขขั้นภาษีที่เขาเอ่ยถึง ("เกิน 300,000 โดน 10%") ไม่ต้องนับ
    if out and _left_out(t, out) and out != _raise_tax(t):
        return []
    return out[:11]


def llm_note(lines: list) -> str:
    if not lines:
        return ""
    return ("[ผลเลขที่ระบบคิดให้แล้วจากตัวเลขของเขา — ใช้ยอดเหล่านี้ตรงๆ ไม่ต้องคิดใหม่ ประโยคแรกและข้อสรุปต้องตรงกับยอดนี้ "
            "เลือกใส่เฉพาะยอดที่ทำให้เขาตัดสินใจได้ ถ้าบรรทัดไหนไม่ตรงกับเรื่องที่เขาเล่า ข้ามบรรทัดนั้น ห้ามพูดถึงข้อความนี้:\n- "
            + "\n- ".join(lines) + "]")


# ── ชั้นที่ 2: AI เขียนสมการ โค้ดคิดซ้ำ ────────────────────────────────────────────
ASK_CALC = ("ถ้าเรื่องนี้ต้องคิดเลขหรือจัดเวลา ทดก่อนตอบในแท็ก <calc> ก้อนเดียว ไม่เกิน 6 บรรทัด บรรทัดละหนึ่งสมการ เช่น\n"
            "<calc>\nเหลือต่อแก้ว: 45 - 45*30/100 - 5 - 18 = 8.5\n</calc>\n"
            "ใช้ตัวเลขล้วนกับ + - * / ( ) นับทุกยอดที่เกี่ยว ระวังหน่วย (ต่อวัน ต่อเดือน ต่อปี ต่อชิ้น) เรื่องเวลาไล่ทีละช่วงตามกำหนดของแต่ละอย่าง สิ่งที่รอเฉยๆ ได้วางซ้อนกันได้ "
            "แล้วเขียนคำตอบต่อหลัง </calc> ให้ข้อสรุปตรงกับที่ทด ระบบตัดแท็กนี้ออก เขาไม่เห็น ห้ามพูดถึง")
_CALC_TAG = re.compile(r"[ \t]*<\s*calc\s*>(.*?)<\s*/\s*calc\s*>\s*", re.S | _I)
_CALC_OPEN = re.compile(r"[ \t]*<\s*calc\s*>", _I)
_CALC_ANY = re.compile(r"<\s*/?\s*calc\s*/?\s*>", _I)
_EQUATION = re.compile(r"([\d.,()+\-*/×÷−–%\sx]*\d[\d.,()+\-*/×÷−–%\sx]*)=\s*([−–-]?\s?\d[\d,]*(?:\.\d+)?)")
_NUMBER = re.compile(r"(?<![\d.,])\d[\d,]*(?:\.\d+)?(?![\d]|[.,]\d)")


def _value(s: str) -> float:
    return float(re.sub(r"[,\s]", "", s).translate(str.maketrans("−–", "--")))


def _solve(expr: str):
    import ast
    from core.calc import _ev
    e = expr.replace(",", "").translate(str.maketrans({"×": "*", "x": "*", "÷": "/", "−": "-", "–": "-"}))
    e = re.sub(r"(\d+(?:\.\d+)?)\s*%", r"(\1/100)", e).strip()
    # ขึ้นต้นด้วยเครื่องหมาย = มีคำคั่นกลางสมการ ("30 วัน + 200 - 50") อ่านได้ไม่ครบ ไม่ตัดสิน
    if e[:1] in "+-*/" or not re.search(r"\d\s*\)*\s*[+\-*/]", e):
        return None
    try:
        v = float(_ev(ast.parse(e, mode="eval")))
    except Exception:
        return None
    return v if math.isfinite(v) else None


def _same(a: float, b: float) -> bool:
    """ปัดเศษขึ้นหรือลงเป็นจำนวนเต็มได้ (78.57 จาน = 79) · ทศนิยมคลาดได้ไม่เกิน 1%"""
    return abs(a - b) < 1 and b == int(b) or abs(a - b) <= max(.011, abs(a) * .01) and abs(a - b) < 1


def settle(raw, told: str = ""):
    """ตัดก้อน <calc> ออกจากคำตอบ และแก้ยอดที่ AI คิดผิดทั้งในสายสมการและในคำตอบ · ไม่มีแท็ก = คืนของเดิม
    told = ข้อความที่ส่งให้ AI (เลขที่อยู่ในนั้นเป็นของผู้ใช้ ห้ามแตะ)"""
    if not isinstance(raw, str) or not _CALC_ANY.search(raw):
        return raw
    blocks = _CALC_TAG.findall(raw)
    text = _CALC_TAG.sub("", raw)
    m = _CALC_OPEN.search(text)
    if m:                                              # ไม่ปิดแท็ก: ตัดถึงบรรทัดว่างแรก หรือเฉพาะบรรทัดที่เป็นสมการ
        head, tail = text[:m.start()], text[m.end():].lstrip("\n")
        if "\n\n" in tail:
            work_, tail = tail.split("\n\n", 1)
        else:
            lines = tail.split("\n")
            k = next((i for i, l in enumerate(lines) if l.strip() and "=" not in l), len(lines))
            work_, tail = "\n".join(lines[:k]), "\n".join(lines[k:])
        blocks.append(work_)
        text = head + tail
    text = _CALC_ANY.sub("", text).strip()
    wrong, right = {}, set()
    for line in "\n".join(blocks).split("\n"):
        for eq in _EQUATION.finditer(line.split(":", 1)[-1]):
            expr = _NUMBER.sub(lambda n: repr(wrong[_value(n[0])]) if _value(n[0]) in wrong else n[0], eq[1])
            v = _solve(expr)
            if v is None:
                continue
            said = _value(eq[2])
            if _same(v, said):
                right.add(abs(said))
            elif said:
                wrong[abs(said)] = abs(v)
    mine = {_value(n) for n in _NUMBER.findall(_plain(told))}
    fix = {k: v for k, v in wrong.items() if k not in mine and k not in right and k >= 10}
    if fix:
        print(f"⚠ sums_first: แก้ยอดที่ AI คิดผิด {len(fix)} ยอด")
        text = _NUMBER.sub(lambda n: _b(round(fix[_value(n[0])], 2 if fix[_value(n[0])] < 100 else 0)) if _value(n[0]) in fix else n[0], text)
    return text
