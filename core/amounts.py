"""
core/amounts.py — อ่านจำนวนเงินแบบที่คนพิมพ์จริง ให้เป็นตัวเลขก่อนเข้าสูตร (ที่เดียว ทุกตัวคำนวณใช้ร่วมกัน)

ที่มา (1 ม.ค. 2570): ตรวจสูตรทั้งระบบโดยคิดซ้ำอีกวิธี สูตรถูก แต่ตัวเลขที่ป้อนเข้าสูตรผิด
  · "กู้บ้าน 2 ล้าน 5 แสน" ถูกคิดเป็นเงินกู้ 2,000,000
  · "หนี้ 1 แสน 5 หมื่น" ถูกคิดเป็น 100,000 แล้วบอกว่าหมดเร็วกว่าจริง
  · "10% ของ 2 แสน" ได้ 0.2 · "1,000,000 - 5 แสน" ได้ 999,995
  · "ดอกเบี้ยเดือนละ 5%" ถูกนับเป็นปีละ 5%
แต่ละไฟล์เคยอ่านเองคนละแบบ จึงพลาดคนละจุด

  digits(t)  "2 ล้าน 5 แสน" → "2,500,000" · "แสนสองหมื่นห้า" → "125,000" · "2-3 หมื่น" → "20,000 ถึง 30,000"
  rates(t)   "ร้อยละ 5" "เดือนละ 5%" → "5% ต่อเดือน"
อ่านไม่แน่ใจ = ไม่แตะข้อความเดิม
"""
from __future__ import annotations

import re

_DIGIT = {"หนึ่ง": 1, "นึง": 1, "เอ็ด": 1, "สอง": 2, "ยี่": 2, "สาม": 3, "สี่": 4, "ห้า": 5, "หก": 6, "เจ็ด": 7, "แปด": 8, "เก้า": 9}
_UNIT = {"สิบ": 10, "ร้อย": 100, "พัน": 1_000, "หมื่น": 10_000, "แสน": 100_000, "ล้าน": 1_000_000}
_D = "|".join(_DIGIT)
_BIG = r"(?:ร้อย(?!ละ|เอ็ด)|พัน(?!ธ|ผ้า|แผล|กัน)|หมื่น|แสน(?!สิริ|ดี|สาหัส)|ล้าน(?!นา|ช้าง))"
_U = rf"(?:สิบ|{_BIG})"
_NUM = r"\d[\d,]*(?:\.\d+)?"
# ตัวเลขที่ตามมาเป็นจำนวนคน วัน ชิ้น ไม่ใช่เศษของเงิน ("สองพัน 5 คน")
_COUNT = (r"\s?(?:คน|วัน|เดือน|ปี|ชิ้น|ครั้ง|ตัว|งวด|อัน|ใบ|มื้อ|ชั่วโมง|ชม|นาที|สัปดาห์|อาทิตย์|เปอร์|%|เท่า|ก้อน|แก้ว|จาน|กล่อง|ขวด|ห้อง|คัน|"
          r"หลัง|เครื่อง|ที่|แห่ง|สาขา|เจ้า|รอบ|แผ่น|ไร่|งาน|กิโล|ลิตร|ทุ่ม|โมง|แยก|ล้ม|ลา|x|×|[-+*/÷])")
_CHAIN = re.compile(
    rf"(?<![\d.,])(?:(?P<lo>\d{{1,3}}(?:\.\d+)?)\s?(?:-|–|ถึง)\s?)?"
    rf"(?P<head>{_NUM}|{_D})\s?(?P<u0>{_U})"
    rf"(?P<rest>(?:(?:\s?(?:{_NUM}|{_D})\s?{_U})|(?:ล้าน(?!นา|ช้าง)))*)"
    rf"(?P<tail>ครึ่ง|(?:{_D})(?!{_U})(?!{_COUNT})|\s\d(?![\d.,])(?=\s?บาท)|\d(?![\d.,])(?!{_COUNT}))?")
# ไม่มีเลขนำ: "แสนห้า" "แสนสองหมื่นห้า" "เดือนละหมื่น"
_BARE = re.compile(
    rf"(?P<per>ละ\s?)?(?P<u0>{_BIG})"
    rf"(?P<rest>(?:(?:{_D})\s?{_U})*)(?P<tail>ครึ่ง|(?:{_D})(?!{_U})(?!{_COUNT}))?")
_ITEM = re.compile(rf"\s?({_NUM}|{_D})\s?({_U})|(ล้าน)")


def _n(s: str) -> float:
    return float(_DIGIT[s]) if s in _DIGIT else float(s.replace(",", ""))


def _show(v: float) -> str:
    s = f"{round(v, 2):,.2f}"
    return s.rstrip("0").rstrip(".")


def _total(head: float, u0: str, rest: str, tail: str | None):
    """รวมทั้งสาย · หน่วยไม่เรียงจากใหญ่ไปเล็ก = คนละจำนวนกัน → None"""
    total, last = head * _UNIT[u0], _UNIT[u0]
    for m in _ITEM.finditer(rest or ""):
        if m[3]:                                   # "สองร้อยล้าน" "1.2 พันล้าน"
            total, last = total * 1_000_000, last * 1_000_000
            continue
        u = _UNIT[m[2]]
        if u >= last:
            return None
        total, last = total + _n(m[1]) * u, u
    t = (tail or "").strip()                       # "2หมื่น5" = 25,000
    if t == "ครึ่ง":
        total += last / 2
    elif t:
        total += _n(t) * (last / 10 if last >= 100 else 1)
    return total


def digits(text: str) -> str:
    t = str(text or "").translate(str.maketrans("๐๑๒๓๔๕๖๗๘๙", "0123456789"))
    t = re.sub(r"(?<![\w.,])(\d+(?:\.\d+)?)\s?[kK](?![A-Za-z])|(?<=[ก-๙])(\d+(?:\.\d+)?)[kK](?![A-Za-z])",
               lambda m: _show(float(m[1] or m[2]) * 1000), t)

    def full(m):
        before = t[max(0, m.start() - 5):m.start()]
        lead = re.search(rf"({_BIG})\s?$", before)
        if m["head"] in _DIGIT and lead and _UNIT[lead[1]] > _UNIT[m["u0"]]:
            return m[0]                                                       # "แสน|สองหมื่นห้า" ให้ bare() อ่านทั้งสาย
        if m["head"] in _DIGIT and re.search(rf"(?:{_D}|\d)$", before):      # "สองสามพัน" คือราวๆ ไม่ใช่ 3,000
            return m[0]
        if m["u0"] == "สิบ" and not m["rest"] and not re.match(r"\s?บาท", t[m.end():]):
            return m[0]                                                       # "ห้าสิบ" เฉยๆ อาจเป็นอายุหรือจำนวนคน
        v = _total(_n(m["head"]), m["u0"], m["rest"], m["tail"])
        if v is None:
            return m[0] if m["head"] in _DIGIT else re.sub(
                rf"({_NUM}|{_D})\s?({_U})", lambda x: _show(_n(x[1]) * _UNIT[x[2]]), m[0])
        lo = ""
        if m["lo"]:
            lo = _show(float(m["lo"]) * (_UNIT[m["u0"]] if float(m["lo"]) < 1000 else 1)) + " ถึง "
        return lo + _show(v) + (" " if t[m.end():m.end() + 1].isdigit() else "")      # "2พัน 5คน" ห้ามติดกันเป็น 2,0005
    out = _CHAIN.sub(full, t)

    def bare(m):
        if not (m["per"] or m["rest"] or m["tail"]):
            return m[0]
        if re.search(rf"(?:\d|{_D}|หลาย|เป็น|กี่|สัม)\s?$", out[max(0, m.start() - 6):m.start()]):
            return m[0]
        tail = None if (m["tail"] in ("นึง", "หนึ่ง") and not m["rest"]) else m["tail"]      # "แสนนึง" = 100,000
        v = _total(1.0, m["u0"], m["rest"], tail)
        return m[0] if v is None else ("ละ " if m["per"] else "") + _show(v)
    return _BARE.sub(bare, out)


RANGE = re.compile(r"(?<![\d.,])(\d[\d,]*(?:\.\d+)?)\s?%?\s?(?:-|–|ถึง)\s?(\d[\d,]*(?:\.\d+)?)(?![\d.,]*\s?[-–/]\s?\d)")


def has_range(text: str) -> bool:
    """ "ราคา 15,000-18,000" "ดอก 1.5%-2.2%" คือช่วง ไม่ใช่โจทย์ลบ และไม่รู้ว่าเขาหมายถึงเลขไหน"""
    return any(float(a.replace(",", "")) < float(b.replace(",", "")) for a, b in
               (m.groups() for m in RANGE.finditer(str(text or ""))) if a.strip(",") and b.strip(","))


_WORD100 = re.compile(rf"(?:({_D})?(สิบ)({_D})?|({_D}))(?=\s?(?:%|เปอร์|บาท|\s|$|ต่อ))")


def _word100(m) -> str:
    return str(int((_DIGIT[m[1]] if m[1] else 1) * 10 + (_DIGIT[m[3]] if m[3] else 0)) if m[2] else _DIGIT[m[4]])


_PER = {"วัน": "วัน", "อาทิต": "สัปดาห์", "อาทิด": "สัปดาห์", "อาทิตย์": "สัปดาห์", "สัปดาห์": "สัปดาห์", "เดือน": "เดือน", "ปี": "ปี"}
_RATE_PRE = re.compile(r"(วัน|อาทิตย์|อาทิ[ตด]|สัปดาห์|เดือน|ปี)ละ\s*(\d+(?:\.\d+)?)\s*(?:%|เปอร์เซ็นต์|เปอร์เซนต์)")
PER_YEAR = {"วัน": 365, "สัปดาห์": 52, "เดือน": 12, "ปี": 1}


def rates(text: str) -> str:
    """ทุกแบบของ "ดอกกี่เปอร์เซ็นต์ต่ออะไร" → "5% ต่อเดือน" """
    t = str(text or "")
    t = re.sub(r"(?<=ร้อยละ)\s?([ก-๙]{3,16})", lambda m: _WORD100.sub(_word100, m[0], count=1) if _WORD100.match(m[1]) or
               _WORD100.match(m[1], 0) else m[0], t)
    t = re.sub(r"ร้อยละ\s*(\d+(?:\.\d+)?)", r"\1%", t)
    t = re.sub(r"(?<=\d)\s*(?:เปอร์เซ็นต์|เปอร์เซนต์)", "%", t)
    return _RATE_PRE.sub(lambda m: f"{m[2]}% ต่อ{_PER[m[1]]} ", t)


def rate_period(after: str) -> str:
    """ข้อความหลัง % → "วัน" "สัปดาห์" "เดือน" หรือ "ปี" (ไม่บอก = ปี)"""
    m = re.match(r"\s*(?:ต่อ|/)\s*(วัน|อาทิตย์|อาทิ[ตด]|สัปดาห์|เดือน|ปี)|\s*(วัน|อาทิตย์|อาทิ[ตด]|สัปดาห์|เดือน)ละ(?!\s*\d)|\s*(?:a|per)\s+(day|week|month)\b|\s*(monthly|weekly|daily)\b",
                 str(after or ""), re.I)
    if not m:
        return "ปี"
    g = next(x for x in m.groups() if x).lower()
    return _PER.get(g) or {"day": "วัน", "daily": "วัน", "week": "สัปดาห์", "weekly": "สัปดาห์", "month": "เดือน", "monthly": "เดือน"}[g]


def ready(text: str) -> str:
    return rates(digits(text))


# เรื่องที่ยอดเปลี่ยนกลางทาง (คืนไปบางส่วน ยืมเพิ่ม ดอกเปลี่ยนเรท หักดอกไว้ก่อน) — หยิบเลขตัวแรกไปคิดคือเลขผิด
MOVING = re.compile(r"คืน(?:มา|ไป|แล้ว|ต้น)|โปะ[^\d\n]{0,10}ไป|ใช้คืน|ทยอย|ยืม(?:เพิ่ม|อีก)|กู้(?:เพิ่ม|อีก)|มายืมอีก|ยกให้|เคลีย|ครั้งละ|รอบละ|ต้นที่เหลือ|เดือนแรก|ปีแรก|(?:เดือน|ปี)ถัด|ลดเหลือ|"
                    r"ได้เงินจริง|เข้ามือ|หักดอก|ส่งดอก|(?:จ่าย|เสีย)(?:แต่)?ดอก(?:ไป|มา)|(?:จ่าย|ผ่อน|ส่ง)(?:ไป|มา)แล้ว|แล้ว\s?\d+\s?งวด")


def changes_midway(text: str) -> bool:
    return bool(MOVING.search(str(text or "")))
