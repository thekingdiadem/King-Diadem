"""
core/now.py — ตอนนี้วันอะไร กี่โมง ตามเครื่องของผู้ใช้

เจ้าของโปรเจกต์ (22 ธ.ค. 2569): ถาม ChatGPT ตอนบ่ายสองว่ากี่โมง มันตอบ 7 โมง และ AI อีกตัวเห็นวันรีเซ็ตในรูป
แต่ไม่เทียบกับวันนี้ — ตรวจแล้ว KING DIADEM ก็เป็นเหมือนกัน: ไม่มีจุดไหนบอก AI ว่าวันนี้วันที่เท่าไหร่
และตอนไม่มี AI "ตอนนี้กี่โมง" ได้คำตอบว่า "เขียนสิ่งที่เกิดขึ้นเป็นประโยคเดียว"

เวลาจริงมาจากนาฬิกาเซิร์ฟเวอร์ (UTC) + เขตเวลาที่หน้าเว็บส่งมา (นาทีจาก UTC เท่านั้น ไม่ใช่ตำแหน่ง)
ใช้แล้วทิ้ง ไม่บันทึก · ไม่ได้ส่งมา = เวลาไทย และบอกผู้ใช้ว่าเป็นเวลาไทย

  set_offset()  app.py เรียกตอนเริ่มทุกคำขอ
  reply()       ถามเวลา/วันที่/อีกกี่วัน ล้วนๆ → ตอบจากนาฬิกา ไม่ต้องใช้ AI
  llm_note()    บอก AI ทุกครั้งว่าตอนนี้วันเวลาอะไร และให้เทียบกำหนดเวลากับวันนี้
"""
from __future__ import annotations

import re
from contextvars import ContextVar
from datetime import datetime, timedelta, timezone

_I = re.I
TH_OFFSET = 420                                   # นาที (UTC+7)
_offset: ContextVar[int | None] = ContextVar("kd_tz_offset", default=None)

_DAY_TH = ("จันทร์", "อังคาร", "พุธ", "พฤหัสบดี", "ศุกร์", "เสาร์", "อาทิตย์")
_DAY_EN = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
_MON_TH = ("มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน", "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม")
_MON_EN = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")


def clean_offset(v) -> int | None:
    """นาทีจาก UTC ที่เป็นไปได้จริง (−12 ถึง +14 ชั่วโมง ลงตัวทุก 15 นาที) — นอกนั้นไม่เชื่อ"""
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not -720 <= v <= 840 or v % 15:
        return None
    return int(v)


def set_offset(v) -> None:
    _offset.set(clean_offset(v))


def now(utc: datetime | None = None) -> datetime:
    """เวลาปัจจุบันของผู้ใช้"""
    off = _offset.get()
    return (utc or datetime.now(timezone.utc)).astimezone(timezone(timedelta(minutes=TH_OFFSET if off is None else off)))


def _date(d, th: bool) -> str:
    return (f"วัน{_DAY_TH[d.weekday()]}ที่ {d.day} {_MON_TH[d.month - 1]} {d.year + 543}" if th
            else f"{_DAY_EN[d.weekday()]}, {d.day} {_MON_EN[d.month - 1]} {d.year}")


# ── ถามเวลา/วันที่ล้วนๆ ─────────────────────────────────────────────────────
_LEAD = r"^\s*(?:(?:แล้ว|เอ้อ|เฮ้|ไลล่า|เวก้า|lyla|vega|hey|ok(?:ay)?|so)[\s,]*)?"
_END_TH = r"\s*(?:แล้ว|อะ|อ่ะ|เนี่ย|หรอ|เหรอ|นะ|ครับ|คับ|ค่ะ|คะ|จ๊ะ|ล่ะ|\?|\s)*$"
_END_EN = r"(?:\s+(?:is it|now|right now|today|please|it is))*\s*\??\s*$"
_TIME = re.compile(_LEAD + r"(?:(?:ตอนนี้|เดี๋ยวนี้|ขณะนี้|นี่)?(?:มัน)?(?:กี่โมง|เวลาเท่าไหร่|เวลาเท่าไร|เวลาอะไร)(?:แล้ว)?(?:ตอนนี้)?" + _END_TH
                   + r"|(?:what(?:'?s| is) the time|what time(?: is it)?|do you know what time it is)" + _END_EN + ")", _I)
_DATE = re.compile(_LEAD + r"(?:(?:วันนี้|ตอนนี้)(?:เป็น)?(?:วัน)?(?:วันอะไร|วันที่เท่าไหร่|วันที่เท่าไร|วันที่อะไร|ที่เท่าไหร่|ที่เท่าไร|อะไร)" + _END_TH
                   + r"|(?:what(?:'?s| is) (?:the date|today'?s date)|what (?:day|date)(?: is it| is today)?)" + _END_EN + ")", _I)
_LEFT = re.compile(_LEAD + r"(?:(?:เหลือ)?อีกกี่วัน(?:จะ|ถึงจะ|ถึง)*\s*(?P<th>.{2,30}?)" + _END_TH
                   + r"|how many days (?:until|till|to|before)\s+(?P<en>.{3,30}?)\s*\??\s*$)", _I)
_FIXED = ((re.compile(r"^(?:วัน)?(?:ขึ้น)?ปีใหม่$|^new year'?s?(?: day)?$", _I), 1, 1),
          (re.compile(r"^(?:วัน)?สงกรานต์$|^songkran$", _I), 4, 13),
          (re.compile(r"^(?:วัน)?คริสต์?มาส$|^christmas(?: day)?$", _I), 12, 25),
          (re.compile(r"^(?:วัน)?(?:วาเลนไทน์|แห่งความรัก)$|^valentine'?s?(?: day)?$", _I), 2, 14),
          (re.compile(r"^วันแม่$", _I), 8, 12), (re.compile(r"^วันพ่อ$", _I), 12, 5))
_M_TH = re.compile(r"^(?:วันที่\s*)?(\d{1,2})(?:\s*(" + "|".join(m[:3] + r"\S*" for m in _MON_TH) + r"|[ก-ฮ]\.?[ก-ฮ]\.?))?$")
_ABBR = {"มค": 1, "กพ": 2, "มีค": 3, "เมย": 4, "พค": 5, "มิย": 6, "กค": 7, "สค": 8, "กย": 9, "ตค": 10, "พย": 11, "ธค": 12}


def _month(s: str) -> int | None:
    k = s.replace(".", "")
    if k in _ABBR:
        return _ABBR[k]
    hit = [i + 1 for i, m in enumerate(_MON_TH) if m == s or m.replace("คม", "").replace("ยน", "") == s]
    return hit[0] if len(hit) == 1 else None


def target(what: str, today) -> object | None:
    """วันที่ผู้ใช้พูดถึง ครั้งถัดไปนับจากวันนี้ (รวมวันนี้) · ไม่แน่ใจ = None"""
    w = str(what or "").strip()
    for rx, m, d in _FIXED:
        if rx.search(w):
            t = today.replace(month=m, day=d)
            return t if t >= today else t.replace(year=t.year + 1)
    if re.search(r"^(?:วัน)?สิ้น(?:เดือน|ปี)(?:นี้)?$|^(?:the )?end of (?:the |this )?(?:month|year)$", w, _I):
        first = today.replace(day=1) if not re.search(r"ปี|year", w, _I) else today.replace(month=12, day=1)
        return (first + timedelta(days=32)).replace(day=1) - timedelta(days=1)
    for names in (_DAY_TH, _DAY_EN):
        for i, n in enumerate(names):
            if w.lower() in (n.lower(), "วัน" + n) or (n == "พฤหัสบดี" and w in ("พฤหัส", "วันพฤหัส")):
                return today + timedelta(days=(i - today.weekday()) % 7)
    m = _M_TH.search(w)
    if not m:
        return None
    day, mon = int(m.group(1)), _month(m.group(2)) if m.group(2) else None
    if m.group(2) and not mon:
        return None
    y, mo = today.year, mon or today.month
    for _ in range(13):                            # เดือนที่ไม่มีวันนั้น (31 ก.พ.) ข้ามไปเดือนถัดไปที่มี
        try:
            t = today.replace(year=y, month=mo, day=day)
            if t >= today:
                return t
        except ValueError:
            pass
        if mon:
            y += 1
        else:
            y, mo = (y + 1, 1) if mo == 12 else (y, mo + 1)
    return None


def asks(text) -> bool:
    """ถามเวลาหรือวันที่ล้วนๆ ไม่มีเรื่องอื่นปน — นาฬิกาตอบได้ครบ ไม่มีอะไรให้สงสัยต่อ (core/suspicion.py)"""
    return reply(text, footer=False) is not None


def reply(text: str, vega: bool = False, footer: bool = True, utc: datetime | None = None) -> str | None:
    """คำตอบจากนาฬิกา — None ถ้าไม่ได้ถามเวลา/วันที่ล้วนๆ"""
    t = str(text or "")
    if len(t) > 80:
        return None
    n, th = now(utc), bool(re.search(r"[฀-๿]", t))
    zone = ("" if _offset.get() is not None else (" (เวลาไทย)" if th else " (Thailand time)"))
    end = " ครับ" if vega else " ค่ะ"
    left = _LEFT.search(t)
    if _TIME.search(t):
        say = f"ตอนนี้ {n:%H:%M} น. {_date(n, True)}{zone}{end}" if th else f"It's {n:%H:%M}, {_date(n, False)}{zone}."
    elif _DATE.search(t):
        say = f"วันนี้{_date(n, True)}{zone}{end}" if th else f"Today is {_date(n, False)}{zone}."
    elif left:
        d = target(left.group("th") or left.group("en"), n.date())
        if not d:
            return None
        k = (d - n.date()).days
        if th:
            say = f"วันนี้พอดี{end}" if k == 0 else f"อีก {k} วัน คือ{_date(d, True)}{end} วันนี้คือ{_date(n, True)}{zone}"
        else:
            say = "It's today." if k == 0 else f"{k} day{'s' if k != 1 else ''}, on {_date(d, False)}. Today is {_date(n, False)}{zone}."
    else:
        return None
    tag = ("\n· ตอบจากนาฬิกาของระบบ — ไม่ได้ใช้ AI" if th else "\n· Answered from the system clock — no AI used") if footer else ""
    return f"{say}\n\n— " + ("VEGA ◆" if vega else "LYLA ◈") + tag


# ── ให้ AI รู้วันเวลา ────────────────────────────────────────────────────────
def office_open(n: datetime) -> bool:
    """เวลาราชการไทยปกติ: จันทร์–ศุกร์ 08:30–16:30 (ไม่รู้วันหยุดนักขัตฤกษ์)"""
    t = n.astimezone(timezone(timedelta(minutes=TH_OFFSET)))
    return t.weekday() < 5 and (8, 30) <= (t.hour, t.minute) < (16, 30)


def llm_note(utc: datetime | None = None) -> str:
    """บริบทวันเวลาสำหรับ prompt — ห้ามมีวงเล็บเหลี่ยมซ้อนข้างใน (ตัวลบโน้ตใน llm_gemini อ่านทีละคู่)"""
    n, known = now(utc), _offset.get() is not None
    off = int(n.utcoffset().total_seconds() // 60)
    z = f"UTC{'+' if off >= 0 else '-'}{abs(off) // 60:02d}:{abs(off) % 60:02d}"
    office = "อยู่ในเวลาราชการไทย ยกเว้นเป็นวันหยุดนักขัตฤกษ์" if office_open(n) else "นอกเวลาราชการไทย หน่วยราชการที่ไม่ได้เปิด 24 ชม. มักปิดอยู่"
    return (f"[เวลาของผู้ใช้ตอนนี้: {_date(n, True)} (ค.ศ. {n.year}) {n:%H:%M} น. {z}{'' if known else ' เดาว่าอยู่ไทย เพราะเครื่องไม่ได้บอกเขตเวลา'} · {office} · "
            "ถ้ามีกำหนดวัน เส้นตาย หรือวันรีเซ็ต ให้เทียบกับวันนี้ก่อนตอบ และบอกว่าเหลือกี่วันหรือเลยมาแล้ว · "
            "ห้ามแนะนำให้โทรหรือไปที่ที่น่าจะปิดอยู่ตอนนี้โดยไม่บอก ถ้าไม่รู้เวลาเปิดให้บอกว่าไม่รู้ อย่าเดา · เรื่องที่ไม่เกี่ยวกับเวลา ไม่ต้องพูดถึงเวลา]")
