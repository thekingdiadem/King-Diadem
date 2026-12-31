"""
core/decision_facts.py — สิ่งที่ผู้ใช้พูดไว้เองในคำถาม "ทำดีไหม" ใช้ให้คำตอบเป็นเรื่องของเขา ไม่ใช่แม่แบบ (ใช้โดย core/two_sides.py)

  premise()   ข้อเท็จจริงในข้อความขัดกับคำถาม ("ลาออกมาแล้ว ควรลาออกไหม") → บอกตรงๆ แทนที่จะตอบข้ามไป
  said()      ตัวเลข กำหนดเวลา และคนที่เกี่ยวข้อง คิดต่อหนึ่งขั้น ("เดือนละ 3,200 คือปีละ 38,400")
  others()    ข้อความเดียวมีหลายคำถามไหม → ตอบข้อที่ต้องเลือก แล้วบอกว่าตอบข้อไหน
  area()      เรื่องนี้เกี่ยวกับอะไร (สัตว์ เด็ก บ้าน ร้าน งาน ฯลฯ) → จุดที่มองข้ามและก้าวแรกของเรื่องนั้น

ทุกตัวเลขมาจากข้อความของผู้ใช้ คูณ ลบ หรือบวกเท่านั้น ไม่เติมตัวเลขจากที่อื่น · อ่านไม่ออก = ไม่พูดถึง
"""
from __future__ import annotations

import re

_I = re.I
_TH = re.compile(r"[฀-๿]")


def _lang(t: str) -> str:
    return "th" if _TH.search(t or "") else "en"


# ── จำนวนเงิน ─────────────────────────────────────────────────────────────
_D = {"หนึ่ง": 1, "สอง": 2, "สาม": 3, "สี่": 4, "ห้า": 5, "หก": 6, "เจ็ด": 7, "แปด": 8, "เก้า": 9}
_U = {"ร้อย": 100, "พัน": 1_000, "หมื่น": 10_000, "แสน": 100_000, "ล้าน": 1_000_000}
_DIG = "|".join(_D)
_WORD = re.compile(rf"(?:(?P<a>{_DIG})|(?P<n>\d+(?:\.\d+)?))?\s?(?P<u>ร้อย|พัน|หมื่น|แสน|ล้าน)(?:(?P<b>{_DIG})(?P<v>ร้อย|พัน|หมื่น|แสน)?)?(?!ธุ์)")
_K = re.compile(r"(?<![\w.])\$?(\d+(?:\.\d+)?)\s?(k|m)\b", _I)
# (?![,.]?\d): ห้ามหยิบเลขครึ่งตัว — "วันละ 50 แก้ว" เคยถูกอ่านเป็น "วันละ 5"
_N = r"[$฿£€]?\s?(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?![,.]?\d)"


def _plain(t: str) -> str:
    """ "แสนห้า" → "150000" · "4k" → "4000" """
    def word(m):
        if not (m["a"] or m["n"] or m["b"]):
            return m.group(0)
        u = _U[m["u"]]
        n = (_D.get(m["a"]) or float(m["n"] or 1)) * u
        if m["b"]:
            n += _D[m["b"]] * (_U[m["v"]] if m["v"] else u / 10)
        return f"{n:.0f}"
    from core.amounts import ready
    t = ready(t)                                                               # "1 แสน 2 หมื่น" เคยถูกอ่านแค่ 1 แสน
    t = re.sub(r"(?<=ละ)\s?(ร้อย|พัน|หมื่น|แสน|ล้าน)(?!ธุ์)", r"1\1", t)      # "งวดละพัน"
    t = _WORD.sub(word, t)
    return _K.sub(lambda m: f"{float(m[1]) * (1_000 if m[2].lower() == 'k' else 1_000_000):.0f}", t)


def _f(s: str) -> float:
    return float(s.replace(",", ""))


def _c(n: float) -> str:
    return f"{n:,.0f}"


_HAVE = re.compile(r"(?:เหลือ(?:เงิน|ตัง(?:ค์)?)|เงินเก็บ|มีเก็บ|เก็บ(?:เงิน)?(?:ได้|ไว้)|มีเงิน|มีอยู่)[^\d\n]{0,12}" + _N + r"|\b(?:i have|savings? (?:of|is|are)?|saved(?: up)?|got)\s+" + _N + r"(?!\s*(?:kids?|child|years?|months?|days?|weeks?|cats?|dogs?|%|hours?))", _I)
_PUT = re.compile(r"(?:ลงทุน|ลง(?:คนละ|เงิน)?|จ่าย|ราคา|ดาวน์|ซื้อ[^\d\n]{0,14}|ใส่ซอง|ค่า[^\d\n]{1,12})\s?" + _N + r"(?!\s*(?:เดือน|ปี|วัน|คน|ตัว|ชิ้น|ครั้ง|%))|\b(?:invest|put in|costs?|price is|pay|spend)\s+" + _N + r"(?!\s*(?:%|years?|months?|weeks?|days?|people))", _I)
_MONTH = re.compile(r"(?:เดือนละ|ต่อเดือน|รายเดือน)[^\d\n]{0,8}" + _N + r"|" + _N + r"\s?(?:บาท)?\s?(?:ต่อ|/)\s?เดือน|" + _N + r"\s?(?:dollars|baht|bucks|euros|pounds)?\s?(?:a|per|every|each|/)\s?(?:month|mo)\b", _I)
_DAY = re.compile(r"วันละ\s?" + _N + r"(?!\s*(?:ชั่วโมง|ชม|นาที|ครั้ง|แก้ว|มวน|เม็ด|มื้อ|ตัว|หน้า|กิโล|กม|ลิตร|คน|รอบ|ชิ้น|ก้าว))|" + _N + r"\s?(?:dollars|baht|bucks)?\s?(?:a|per)\s?day\b", _I)
_TERM = re.compile(r"(?:เทอม|ภาคเรียน)ละ\s?" + _N)
_DRAW = re.compile(r"งวดละ\s?" + _N)
_LOTTO = re.compile(r"หวย|ลอตเตอรี่|ล็อตเตอรี่|สลาก")
_RAISE = re.compile(r"(?:เงินเดือน)?(?:เพิ่ม(?:ให้|อีก)?|มากกว่า(?:เดิม)?)\s?" + _N + r"(?!\s*(?:%|เปอร์|คน|ชั่วโมง|วัน|เท่า))|" + _N + r"\s?(?:dollars|baht|bucks)?\s?more (?:a|per) month", _I)
_JOB = re.compile(r"งาน|เงินเดือน|บริษัท|\b(?:job|salary|offer|role|position)\b", _I)
_RENT = re.compile(r"เช่า|ห้อง|หอ|\b(?:rent|apartment|flat|room)\b", _I)
_BIG = re.compile(r"(?<![\d.,/:\-])[$฿£€]?(\d{1,3}(?:,\d{3})+|\d{4,8})(?![\d,]*\s?(?:%|กม|km|ปี|years?|คน|people|ชั่วโมง|hours?))", _I)
_OWES = re.compile(r"(?:ยัง(?:ไม่คืน|ค้าง|ติด)|ค้าง(?:อยู่)?|ของเก่า)[^\d\n]{0,14}" + _N + r"|\b(?:still )?owes? me\s+" + _N, _I)
_LENDS = re.compile(r"(?:ยืม|ขอ)[^\d\n]{0,14}" + _N + r"|\blend(?:ing)?\b[^\d\n]{0,30}?" + _N, _I)
_AT = re.compile(_N + r"[^\d\n]{0,16}(?:ดอก(?:เบี้ย)?|at|@)\s?(?:ปีละ\s?)?(\d+(?:\.\d+)?)\s?(?:%|เปอร์เซ็นต์|percent)", _I)
_PCT = re.compile(r"(?:ค่าเช่า|rent)[^\d\n]{0,20}(\d{1,3}(?:,\d{3})+|\d{3,})(?![\d,]|\s?%)[^\d\n]{0,24}?(\d+(?:\.\d+)?)\s?%", _I)

# ── กำหนดเวลา ────────────────────────────────────────────────────────────
_WD = r"วัน(?:จันทร์|อังคาร|พุธ|พฤหัส(?:บดี)?|ศุกร์|เสาร์|อาทิตย์)(?:นี้|หน้า)?|พรุ่งนี้(?:เช้า|เย็น)?|มะรืน(?:นี้)?|คืนนี้|เย็นนี้|วันนี้|สิ้นเดือน(?:นี้)?|สัปดาห์หน้า|อาทิตย์หน้า|ภายในอาทิตย์นี้|วันที่\s?\d{1,2}"
_DUE_TH = re.compile(rf"(?:ต้อง(?:ตอบ|ตัดสินใจ|ให้คำตอบ|จ่าย|เซ็น|เลือก)|รู้ผล|หมดเขต|ปิดรับ|เส้นตาย|ให้เวลา|deadline|ภายใน|ก่อน)[^\n]{{0,12}}?({_WD})")
_WDE = r"(?:next |this )?(?:mon|tues|wednes|thurs|fri|satur|sun)day|tomorrow|tonight|today|next week|the end of the (?:week|month)|end of (?:week|month)"
_DUE_EN = re.compile(rf"\b(?:by|before|until|deadline (?:is )?|due|answer|decide|know|hear back)\b[^.\n?]{{0,14}}?\b({_WDE})\b", _I)
_SOON = re.compile(r"พรุ่งนี้|คืนนี้|เย็นนี้|วันนี้|tomorrow|tonight|today", _I)

# ── คนที่เกี่ยวข้อง ─────────────────────────────────────────────────────────
_AGAINST_TH = re.compile(r"(แฟน|สามี|ภรรยา|เมีย|พ่อแม่|แม่|พ่อ|ที่บ้าน|ลูกสาว|ลูกชาย|ลูก|หุ้นส่วน|ครอบครัว)(?:ก็|เขา|ยัง)?(?:ไม่(?:เห็นด้วย|ยอม|อยากให้|โอเค|ชอบ|สนับสนุน)|คัดค้าน|ห้าม(?!พูด|เตือน))")
_AGAINST_EN = re.compile(r"\b(?:but |and )?my (wife|husband|partner|mom|mum|dad|parents|boyfriend|girlfriend|kids?|son|daughter|family)\b (?:is |are )?(?:really |strongly )?(?:against|doesn'?t (?:want|like|agree|approve)|don'?t (?:want|like|agree|approve)|disagrees?|hates?)\b"
                         r"|\b(?:everyone|all)[^.\n?]{0,24}\b(?:but|except) my (wife|husband|partner|mom|mum|dad|parents)\b", _I)
_SMALL_TH = re.compile(r"ลูก(?:ยัง|ก็)?(?:เล็ก|อ่อน|แบเบาะ)|(?:ลูก|หลาน)[^\n]{0,6}(?:เพิ่ง|พึ่ง)(?:คลอด|เกิด)")
_SMALL_EN = re.compile(r"\b(?:small|young|little|two|three|\d) (?:kids|children)\b|\b(?:a )?(?:baby|toddler)\b", _I)
_KID_SUBJECT = re.compile(r"ลูก|หลาน|เด็ก|\b(?:kids?|child|children|baby|son|daughter)\b", _I)


def _g(m) -> float:
    return _f(next(x for x in m.groups() if x))


def said(text: str, subject: str = "", money_done: bool = False) -> list[str]:
    """สิ่งที่ผู้ใช้บอกเอง คิดต่อหนึ่งขั้น ไม่เกินสองข้อ · ไม่มีอะไรให้ใช้ = []"""
    t = _plain(str(text or ""))
    th = _lang(t) == "th"
    out: list[str] = []
    if not money_done:
        out += _money_facts(t, th)
    m = (_DUE_TH if th else _DUE_EN).search(t)
    if m:
        d = m.group(1)
        if _SOON.search(d):
            out.append(f"กำหนดคือ{d} ถ้ายังไม่พร้อม ขอเลื่อนก่อนตอบ" if th else f"The deadline is {d}. If you're not ready, ask for more time before you answer")
        else:
            out.append(f"ยังมีเวลาถึง{d} ใช้เวลานี้หาข้อมูลที่ขาด" if th else f"You have until {d}, so use it to get the fact you're missing")
    m = (_AGAINST_TH if th else _AGAINST_EN).search(t)
    if m:
        who = next(x for x in m.groups() if x)
        out.append(f"{who}ไม่เห็นด้วย คุยให้รู้เหตุผลก่อน ไม่งั้นต้องแก้สองเรื่องพร้อมกัน" if th else f"Your {who} disagrees. Hear the reason first, or you'll have two problems to fix")
    elif (_SMALL_TH if th else _SMALL_EN).search(t) and not _KID_SUBJECT.search(re.sub(r"\bwith (?:my )?(?:a |two |three |\d )?(?:small |young |little )?(?:kids|children|baby|toddler)\b.*", "", subject or "", flags=_I)) and re.search(r"งาน|กะ|ร้าน|เรียน|ย้าย|ไป|\b(?:job|work|shift|school|move|business)\b", t, _I):
        out.append("ลูกยังเล็ก ตอบให้ได้ก่อนว่าช่วงนั้นใครอยู่กับเขา" if th else "You have children at home, so settle who looks after them in those hours first")
    return out[:2]


def _many_amounts(t: str) -> bool:
    """มียอดเงินตั้งแต่ 5 ยอดขึ้นไป: หยิบมาคิดคู่เดียวให้ตัวเลขที่ไม่ใช่ภาพจริง
    (ห้อง 6,000 มัดจำ 2 เดือน ค่าขนของ 2,500 มี 15,000 → เคยบอก AI ว่า "ใช้ 2,500 เหลือ 12,500" ทั้งที่ต้องใช้ 20,500)"""
    return len({_f(x) for x in _BIG.findall(t)}) >= 5


_LIST_NO = re.compile(r"(?:^|(?<=[\s(]))\d\s?[).](?=\s?\D)")         # "ขอ 1) ข้อความทวง" เลขข้อ ไม่ใช่เงิน 1 บาท
_NOT_PAY_VS_PAY = re.compile(r"ค้าง|หนี้|ยืม|ทุน|กำไร|มัดจำ|เงินเก็บ|มีเงิน|เหลือ(?:เงิน|ตัง)|ออม")      # สองยอดนี้คนละเรื่อง ไม่ใช่เงินเดือนหรือค่าเช่าสองที่
_DAYS_SAID = re.compile(r"(?:เดือนละ|ทำงาน|ทำ)\s?(\d{1,2})\s?วัน|(\d{1,2})\s?วัน(?:ต่อ|/)\s?เดือน|\b(\d{1,2}) days (?:a|per) month\b", _I)


def _money_facts(t: str, th: bool) -> list[str]:
    t = _LIST_NO.sub(" ", t)
    if _many_amounts(t):
        return []
    have, put = _HAVE.search(t), _PUT.search(t)
    if have and put:
        h, p = _g(have), _g(put)
        if h >= 1000 and p >= 500 and h != p:
            if p > h:
                return [f"ต้องใช้ {_c(p)} แต่มี {_c(h)} ยังขาด {_c(p - h)}" if th else f"It takes {_c(p)} and you have {_c(h)}, so you're {_c(p - h)} short"]
            return [f"ใช้ {_c(p)} จากที่มี {_c(h)} คือ {p / h:.0%} ของเงินเก็บ เหลือ {_c(h - p)}" if th else f"{_c(p)} out of {_c(h)} is {p / h:.0%} of your savings and leaves {_c(h - p)}"]
    owes, lends = _OWES.search(t), _LENDS.search(t)
    if owes and lends and owes.start() != lends.start() and _g(owes) != _g(lends):
        o, n = _g(owes), _g(lends)
        return [f"รวมของเก่าที่ยังไม่คืน {_c(o)} จะเป็น {_c(o + n)}" if th else f"With the {_c(o)} still unpaid, you'd be owed {_c(o + n)}"]
    m = _PCT.search(t)
    if m:
        up = _f(m[1]) * float(m[2]) / 100
        return [f"ขึ้น {m[2]}% คือเพิ่มเดือนละ {_c(up)} หรือปีละ {_c(up * 12)}" if th else f"{m[2]}% more is {_c(up)} a month, or {_c(up * 12)} a year"]
    m = _AT.search(t)
    if m and 0 < float(m[2]) <= 40 and _f(m[1]) >= 500:
        from core.amounts import PER_YEAR, rate_period
        per = rate_period(t[m.end():])                  # "1.5% ต่อเดือน" เคยบอกว่าดอกปีละ 1.5%
        i = _f(m[1]) * float(m[2]) / 100 * PER_YEAR[per]
        if per != "ปี" and th:
            return [f"ยอด {_c(_f(m[1]))} ดอก {m[2]}% ต่อ{per} คือดอกราวปีละ {_c(i)} ถ้ายังไม่คืนต้น"]
        return [f"ยอด {_c(_f(m[1]))} ดอก {m[2]}% คือดอกราวปีละ {_c(i)}" if th else f"{_c(_f(m[1]))} at {m[2]}% costs about {_c(i)} a year in interest"]
    m = _RAISE.search(t)
    if m and _JOB.search(t) and _g(m) >= 100:
        return [f"เพิ่มเดือนละ {_c(_g(m))} คือปีละ {_c(_g(m) * 12)} ก่อนหักภาษีและค่าใช้จ่ายที่เพิ่มตาม" if th else f"{_c(_g(m))} more a month is {_c(_g(m) * 12)} a year before tax and extra costs"]
    big = [_f(x) for x in _BIG.findall(t)]
    if len(big) == 2 and big[0] != big[1] and not th and _JOB.search(t) and max(big) <= 2 * min(big) and re.search(r"\b(?:or|vs)\b", t):
        return [f"The pay differs by {_c(abs(big[0] - big[1]))}"]
    if len(big) == 2 and big[0] != big[1] and max(big) <= 4 * min(big) and not _NOT_PAY_VS_PAY.search(t) and (_JOB.search(t) or _RENT.search(t)) and not _MONTH.search(t.replace("เงินเดือน", "")) and max(big) < 400_000:
        d = abs(big[0] - big[1])
        return [f"ต่างกันเดือนละ {_c(d)} หรือปีละ {_c(d * 12)}"] if th else []      # ภาษาอังกฤษมักบอกเงินเดือนเป็นรายปี จึงไม่เดา
    if _LOTTO.search(t) and _DRAW.search(t):
        n = _g(_DRAW.search(t))
        return [f"งวดละ {_c(n)} ออกเดือนละสองงวด คือปีละ {_c(n * 24)}"]
    m = _TERM.search(t)
    if m and _g(m) >= 1000:
        return [f"เทอมละ {_c(_g(m))} คือปีละ {_c(_g(m) * 2)} ถ้ามีสองเทอม"]
    m = _MONTH.search(t.replace("เงินเดือน", "เงินด"))
    if m and _g(m) >= 50 and len(_MONTH.findall(t.replace("เงินเดือน", "เงินด"))) == 1:   # มีสองยอดต่อเดือน: คูณให้ด้านเดียวคือเทียบเอียง
        return [f"เดือนละ {_c(_g(m))} คือปีละ {_c(_g(m) * 12)}" if th else f"{_c(_g(m))} a month is {_c(_g(m) * 12)} a year"]
    m = _DAY.search(t)
    if m and _g(m) >= 5:
        n = _g(m)
        said_days = _DAYS_SAID.search(t)
        if said_days and 1 <= _g(said_days) <= 31:          # เขาบอกจำนวนวันเองแล้ว ห้ามแทนด้วย 22
            d = _g(said_days)
            return [f"วันละ {_c(n)} ทำ {_c(d)} วัน คือเดือนละ {_c(n * d)}" if th else f"{_c(n)} a day over {_c(d)} days is {_c(n * d)} a month"]
        if _JOB.search(t) or "กะ" in t:
            return [f"วันละ {_c(n)} ถ้าทำ 22 วัน คือเดือนละ {_c(n * 22)}" if th else f"{_c(n)} a day over 22 working days is {_c(n * 22)} a month"]
        return [f"วันละ {_c(n)} คือเดือนละราว {_c(n * 30)}" if th else f"{_c(n)} a day is about {_c(n * 30)} a month"]
    return []


# ── ข้อเท็จจริงขัดกับคำถาม ────────────────────────────────────────────────────
# การกระทำที่ทำแล้วจบ: บอกว่าทำแล้ว แต่ยังถามว่าควรทำไหม
_ACT_TH = r"ลาออก|เลิกกับ(?:แฟน|เขา|เธอ)|เลิกกัน|หย่า|ขาย(?:รถ|บ้าน|ที่|ทอง|ของ|มัน|คอนโด|มอไซค์|หุ้น)?|เซ็น|แต่งงาน|ย้าย(?:ออก|บ้าน|งาน)?|จดทะเบียน|โอน|กู้|สมัคร|ยกเลิก|ลบ|ตัดผม|สัก|บอกเลิก|บอกเขา|เปิดร้าน|ปิดร้าน|คืนเงิน"
_DID_TH = re.compile(rf"(?<!ยังไม่ได้)(?<!จะ)(?<!เคย)(?<!อยาก)(?<!คิด)(?P<v>{_ACT_TH})(?:กับ\S{{1,8}}|กัน|ไป|มา|เรียบร้อย|เอกสาร){{0,3}}(?:แล้ว)(?!\s?(?:จะ|ค่อย|ไป|มา|ก็จะ|หรือยัง|รึยัง|ดี|เอา|ได้))")
_AGAIN = re.compile(r"อีก|ใหม่|ต่อ|กลับ|เพิ่ม|คืน|แทน|\b(?:again|another|more|back|new|other|next)\b", _I)
_ACT_EN = {"quit": r"quit|resigned|left my job", "sell": r"sold", "break up": r"broke up|broken up", "divorce": r"divorced", "sign": r"signed", "move": r"moved", "marry": r"married",
           "delete": r"deleted", "cancel": r"cancel?led", "resign": r"quit|resigned", "leave": r"left", "tell": r"told", "send": r"sent", "accept": r"accepted"}
_DID_EN = re.compile(r"\b(?:i|we|i'?ve|we'?ve)?\s*(?:have )?already (?P<v>" + "|".join(sorted({x for v in _ACT_EN.values() for x in v.split("|")}, key=len, reverse=True)) + r")\b(?: (?:my|the|our|it|with|up|to|him|her|them|\w+)){0,3}", _I)
# บอกว่าไม่มี แต่ถามเหมือนมี: (คำไทย, สิ่งที่คำถามพูดถึง, คำที่แปลว่ากำลังจะหามา)
_LACK_TH = (("ลูก", r"ลูก(?!ค้า|น้อง|จ้าง|หนี้|หมา|แมว|บ้าน|โป่ง|บอล|เล่น|เพจ|หลาน)"), ("แฟน", r"แฟน(?!เก่า|เพจ|คลับ)"), ("รถ", r"รถ(?!ไฟ|เมล์|ทัวร์|เข็น|ตู้|บัส)"), ("แมว", r"แมว"), ("หมา", r"หมา(?!ย)"), ("บ้าน", r"(?:ขาย|ปล่อยเช่า|รีโนเวท|ต่อเติม)บ้าน"), ("หนี้", r"(?:ปิด|โปะ|จ่าย|รวม)หนี้"))
_GET_TH = re.compile(r"(?:มี|หา|ซื้อ|อยากได้|เลี้ยง|รับ|ออก|ดาวน์|เช่า|สร้าง|จีบ|เปิด|ขอ|ยืม|ผ่อน|กู้|ลองมี|ได้)")
_LACK_EN = (("kids", r"kids?|child(?:ren)?", r"kids?\b|child(?:ren)?\b"), ("car", r"cars?", r"car\b"), ("job", r"jobs?", r"(?:quit|leave|resign from) (?:my|the) job\b|my boss\b"), ("dog", r"dogs?", r"dog\b"), ("cat", r"cats?", r"cat\b"),
            ("partner", r"(?:boyfriend|girlfriend|husband|wife|partner)", r"(?:my|the) (?:boyfriend|girlfriend|husband|wife|partner)\b"))
_GET_EN = re.compile(r"\b(?:have|having|get|getting|buy|adopt|find|want|try|start|look for|apply)\b", _I)


def premise(text: str, subject: str) -> str:
    """ประโยคที่บอกว่าขัดกันตรงไหน · ไม่ขัด = "" """
    t, s = str(text or ""), str(subject or "")
    if not s:
        return ""
    if _lang(t) == "th":
        m = _DID_TH.search(t)
        if m and not _AGAIN.search(s):
            v = m["v"]
            core = re.sub(r"(?:กับ\S+|กัน)$", "", v)
            if s.startswith(core) and not re.search(r"ถ้า[^\n]{0,30}$", t[:m.start()]) and len(s) <= len(core) + 14:
                return f"คุณบอกว่า{v}ไปแล้ว เรื่องนี้จึงไม่ต้องตัดสินซ้ำ"
        for name, rx in _LACK_TH:
            if re.search(rf"(?<!เขา)(?<!แฟน)(?<!เพื่อน)(?<!พี่)(?<!น้อง)(?<!เธอ)(?<!ถ้า)(?<!แม่)ไม่(?:เคย|ได้)?มี{name}(?!ค้า|น้อง|จ้าง|คน(?:อื่น|ใหม่|ที่)|ใหม่|เก่า|ด้วยกัน|กับ)", t) \
                    and re.search(rx, s) and not re.match(rf"(?:\S{{0,6}})?{_GET_TH.pattern}\S{{0,8}}{name}", s) and not re.search(rf"(?:มี|เลี้ยง|รับ|หา){name}", s):
                return f"คุณบอกว่าไม่มี{name} แต่คำถามพูดถึง{name} สองอย่างนี้ไปด้วยกันไม่ได้"
        return ""
    m = _DID_EN.search(t)
    if m and not _AGAIN.search(s):
        for base, rx in _ACT_EN.items():
            if re.fullmatch(rx, m["v"], _I) and re.match(rf"{base}\b", s, _I) and len(s) <= len(base) + 40:
                return f"By your own words that's already done ({m['v'].lower()}), so there's nothing left to decide there."
    for name, had, rx in _LACK_EN:
        if re.search(rf"\b(?:i|we)(?:'ve| have)? (?:never had|don'?t have|do not have|have no|never have had|had no)(?: any| a| an)? (?:{had})\b|\bno {had}\b", t, _I) and re.search(rx, s, _I) and not _GET_EN.search(s):
            return f"You said you have no {name}, but the question is about yours. Both can't be true."
    return ""


_NEXT = {"th": ("ถ้าอยากเลือกก้าวต่อไป เช่น กลับไปแก้ หรือเดินต่อจากตรงนี้ บอกมาหนึ่งบรรทัด แล้วจะบอกทั้งด้านดีและด้านเสีย", "อันไหนถูก บอกมาบรรทัดเดียว แล้วจะตอบทั้งด้านดีและด้านเสีย"),
         "en": ("Tell me in one line whether you want to undo it or go on from here, and I'll give you both sides.", "Tell me which one is right and I'll give you both sides.")}
_JOBLESS = {"th": "ถ้าเคยส่งประกันสังคม อย่าลืมขึ้นทะเบียนว่างงานภายใน 30 วันหลังออกจากงาน", "en": ""}


# "เลิกบุหรี่มาสิบปีแล้ว ควรเลิกบุหรี่ไหม" — บอกเองว่าทำมานานแล้ว แล้วถามว่าควรทำไหม (เคยได้ "ควรเลิก ตั้งวันเลิกภายในสองสัปดาห์")
_SPAN_TH = r"(?:มา)?(?:ได้|เป็น|เกือบ|กว่า|ตั้ง|ครบ)*\s?(?:[\d,]+|[ก-๙]{1,10}?)?\s?(?:ปี|เดือน|อาทิตย์|สัปดาห์|วัน|ปีที่|รอบ)\S{0,6}?แล้ว"
_PAST_EN = {"quit": "quit", "stop": "stopped", "leave": "left", "sell": "sold", "move": "moved", "buy": "bought", "marry": "(?:got\\s+)?married", "divorce": "divorced", "break": "broke", "start": "started", "join": "joined",
            "delete": "deleted", "cancel": "cancell?ed", "pay": "paid", "tell": "told", "learn": "learn(?:ed|t)", "switch": "switched", "get": "got", "retire": "retired", "give": "gave"}


def already(text: str, subject: str) -> str:
    """เรื่องที่ถามว่าควรทำไหม เป็นเรื่องที่เขาบอกเองว่าทำมานานแล้ว → ประโยคที่บอกตรงๆ · ไม่ใช่ = "" """
    t, s = str(text or ""), re.sub(r"\s+", " ", str(subject or "")).strip()
    if len(s) < 4 or _AGAIN.search(s):
        return ""
    if _lang(t) == "th":
        m = re.search(r"(?<!ไม่ได้)(?<!ยังไม่)(?<!จะ)(?<!อยาก)" + re.escape(s) + _SPAN_TH, t)
        return f"คุณบอกว่า{m.group(0).strip()} เรื่องนี้จึงทำไปแล้ว ไม่ต้องตัดสินซ้ำ" if m else ""
    w = s.lower().split()
    past = _PAST_EN.get(w[0])
    if not past or len(w) < 2:
        return ""
    m = re.search(r"\bi(?:'ve|\s+have)?\s+(?:already\s+)?" + past + r"\s+" + re.escape(" ".join(w[1:3])) + r"\b[^\n.?!]{0,40}?\b(?:ago|already|years?|months?|last\s+\w+|since)\b(?:\s+ago)?", t, _I)
    return f"You said {m.group(0).strip().replace('i ', 'you ', 1).lower()}, so by your own words that's already done." if m else ""


def premise_reply(text: str, subject: str) -> str:
    done = already(text, subject)
    if done:
        ask = ("ถ้าหมายถึงอย่างอื่น เช่น กลัวจะกลับไปทำอีก หรืออยากกลับไปทำแบบเดิม บอกมาหนึ่งบรรทัด แล้วจะชั่งให้ทั้งสองด้าน" if _lang(text) == "th"
               else "If you mean something else, like a pull to go back to it, tell me in one line and I'll give you both sides.")
        return f"{done}\n\n{ask}"
    p = premise(text, subject)
    if not p:
        return ""
    lang = _lang(text)
    did = "ไปแล้ว" in p or "already done" in p
    extra = _JOBLESS[lang] if did and "ลาออก" in p else ""
    return p + "\n\n" + (extra + "\n\n" if extra else "") + _NEXT[lang][0 if did else 1]


# ── หลายคำถามในข้อความเดียว ─────────────────────────────────────────────────
_Q_TH = re.compile(r"เท่าไหร่|เท่าไร|ยังไง|อย่างไร|ที่ไหน|เมื่อไหร่|เมื่อไร|กี่(?=\S)|(?:ยี่ห้อ|ตัว|แบบ|รุ่น|เจ้า)ไหน|ได้(?:ไหม|มั้ย|เปล่า|ป่าว)|(?<!ใช่)(?<!ได้)(?:ไหม|มั้ย|หรือเปล่า|รึเปล่า)")
_Q_EN = re.compile(r"\b(?:how (?:much|many|do|long|can)|what (?:about|do|is|are|if|should)|which|where|when (?:do|should|is))\b|\bshould (?:i|we)\b|\bis it\b", _I)
_IDIOM = re.compile(r"จะรู้อะไร|รู้จักไหม|ใช่ไหม|ไม่รู้(?:จะ)?(?:ทำ)?(?:ยังไง|อย่างไร)|ยังไงก็|เท่าไหร่ก็|รู้ไหม")


def others(text: str) -> bool:
    """มีคำถามอื่นนอกจากข้อที่ต้องเลือก"""
    t = _IDIOM.sub(" ", str(text or ""))
    if _lang(t) == "th":
        return len(_Q_TH.findall(t)) >= 2
    return len(re.findall(r"\?", t)) >= 2 or len(_Q_EN.findall(t)) >= 2


OTHERS_LINE = {"th": ("ตอบเรื่องที่ต้องเลือกก่อน ข้ออื่นถามต่อได้เลย", "ตอบข้อ “{q}” ก่อน ข้ออื่นถามต่อได้เลย"),
               "en": ("I took the choice first. Ask me the rest next.", "I took “{q}” first. Ask me the rest next.")}

# ── เรื่องนี้เกี่ยวกับอะไร: (ชื่อ, ไทย, อังกฤษ, (มองข้าม, เริ่มจาก) ไทย, อังกฤษ) — ใช้แทนสองช่องท้ายของรูปแบบที่กว้าง ─────
AREAS = (
    ("pet", r"แมว|หมา(?!ย|ก)|สุนัข|กระต่าย|สัตว์|ปลาทอง|(?:เลี้ยง|กรง|อาหาร)นก|นกแก้ว", r"\b(?:cats?|dogs?|pupp(?:y|ies)|kittens?|rabbit|pets?|bird|hamster)\b",
     ("เขาบอกไม่ได้ว่าเครียดหรือเจ็บ ให้ดูจากการกิน การนอน และการขับถ่าย", "เล่าอายุ โรคเดิม และนิสัยของเขาให้สัตวแพทย์ฟังหนึ่งครั้งก่อน"),
     ("They can't tell you they're stressed or in pain. Watch eating, sleep and toilet habits.", "Tell a vet their age, history and temper before you start.")),
    ("look", r"ผม(?=สั้น|ยาว|สี|หน้าม้า|หยิก|ตรง)|หน้าม้า|ย้อมผม|เล็บ|แต่งหน้า|เสื้อผ้า|ใส่ชุด|หนวด|เครา", r"\b(?:hair|bangs|nails|make ?up|beard|outfit|dress|dye)\b",
     ("รูปในเน็ตจัดแสงและจัดทรงแล้ว วันธรรมดาคุณต้องดูแลเอง", "ลองแบบชั่วคราวหรือใช้แอปดูก่อน และเผื่อเวลาแก้ก่อนวันสำคัญ"),
     ("Photos are styled and lit. On ordinary days the upkeep is yours.", "Try a temporary version first, and leave time to fix it before a big day.")),
    ("child", r"ลูก(?!ค้า|น้อง|จ้าง|หนี้|บอล|เล่น)|หลาน|เด็ก", r"\b(?:kids?|child|children|son|daughter|baby|toddler|teen\w*|year[- ]old)\b(?!'s)",
     ("เด็กมักไม่พูดตรงๆ ว่าไม่ไหว แต่จะเห็นจากการนอน การกิน และอารมณ์", "ถามเขาก่อนว่าคิดอย่างไร แล้วลองช่วงสั้นๆ ที่มีวันจบ"),
     ("Children rarely say they're struggling. It shows in sleep, food and mood.", "Ask what they think, then try a short period with an end date.")),
    ("elder", r"(?:ให้|พา|ชวน|ย้าย|ดูแล|ฝาก|ส่ง|บอก)(?:คุณ)?(?:พ่อ(?!ค้า)|แม่(?!บ้าน|ค้า|น้ำ|เหล็ก|สาย)|ตา(?=ไป|มา|อยู่)|ยาย|ปู่|ย่า(?!ง))|ผู้สูงอายุ|คนแก่", r"\b(?:mom|mum|dad|mother|father|parents?|grand(?:ma|pa|mother|father))\b(?!'s)",
     ("ท่านอาจตอบว่าได้เพราะเกรงใจ ให้ดูจากสีหน้าและสิ่งที่ท่านถามซ้ำ", "ถามท่านตรงๆ ว่ากังวลเรื่องไหนที่สุด แล้วแก้ข้อนั้นก่อน"),
     ("They may say yes to spare you. Notice what they keep asking about.", "Ask what worries them most and fix that first.")),
    ("home", r"รั้ว|หลังคา|ต่อเติม|ทาสี|รีโนเวท|ปูน|กระเบื้อง|ห้องน้ำ|ห้องครัว|ทำครัว|ท่อ|โซล่า|ปูพื้น|ฝ้า|สร้างบ้าน|ซ่อมบ้าน", r"\b(?:roof|fence|kitchen|bathroom|renovat\w*|remodel\w*|extension|solar|tiles?|plumbing|flooring)\b",
     ("งานบ้านมักบานปลายที่ค่าแรงกับของที่เจอตอนรื้อ ไม่ใช่ค่าของ", "ขอราคาจากช่างสองราย ให้เขียนแยกค่าของ ค่าแรง และสิ่งที่ไม่รวม"),
     ("House jobs overrun on labour and what's found underneath, not on materials.", "Get two written quotes that split materials, labour and what's not included.")),
    ("shop", r"ร้าน(?=เรา|ผม|ฉัน|ตัวเอง|กาแฟ|อาหาร|ไป|มา|$)|ลูกค้า|ขายของ|เมนู|แบรนด์|เพจ|สต็อก|ออเดอร์|กิจการ|ธุรกิจ", r"\b(?:my (?:shop|store|business|cafe|café|menu|brand)|customers?|orders)\b",
     ("ลูกค้าประจำรู้สึกก่อนลูกค้าใหม่ และมักเงียบหายไปโดยไม่บอก", "ลองกับสินค้าเดียวหรือวันเดียว แล้วเทียบยอดก่อนกับหลัง"),
     ("Regulars notice first, and they usually leave without saying why.", "Try it on one product or one day and compare sales before and after.")),
    ("work", r"(?:ทำ|รับ|เปลี่ยน|ย้าย|หา|ออกจาก|สมัคร|กลับไปทำ)งาน(?!แต่ง|ศพ|บวช|เลี้ยง|วัด|บ้าน)|ตำแหน่ง|แผนก|กะ(?=ดึก|เช้า|บ่าย)", r"\b(?:job|shift|role|position|counter ?offer|night work|employer)\b",
     ("สิ่งที่ทำให้อยู่หรือไปมักเป็นหัวหน้ากับเวลานอน ไม่ใช่ชื่อตำแหน่ง", "ถามคนที่ทำตรงนั้นอยู่หนึ่งคนว่าวันที่แย่ที่สุดเป็นอย่างไร"),
     ("What makes people stay or go is usually the boss and the hours, not the title.", "Ask one person doing it now what their worst day looks like.")),
    ("study", r"(?<!ทุ)เรียน|สอบ(?!ถาม)|คณะ|มหาลัย|โรงเรียน|คอร์ส|การบ้าน|ม\.\s?\d", r"\b(?:school|class|course|college|degree|exam|study|university|lesson|tutor)\w*\b",
     ("เวลาที่ใช้จริงมากกว่าในตาราง ให้นับการบ้านกับการเดินทางด้วย", "ถามคนที่เรียนอยู่ตอนนี้ว่าอะไรที่เขาไม่รู้ก่อนเข้า"),
     ("It takes more hours than the timetable says. Count homework and travel.", "Ask someone doing it now what they wish they'd known.")),
    ("love", r"แฟน|สามี|ภรรยา|เมีย|เขา(?!ใหญ่|ค้อ)|เธอ|คู่(?!มือ|แข่ง|ค้า)|เพื่อน|พี่(?:สาว|ชาย)|น้อง(?:สาว|ชาย)", r"\b(?:boyfriend|girlfriend|husband|wife|partner|fiance|friends?|sister|brother|cousin|roommate|him|them)\b(?!'s)",
     ("อีกฝ่ายอาจยังไม่รู้เลยว่าคุณคิดเรื่องนี้อยู่", "พูดหนึ่งประโยคว่าคุณกำลังคิดอะไร แล้วฟังให้จบก่อนตอบ"),
     ("The other person may not know you're thinking about this at all.", "Say in one sentence what you're considering, then listen to the end.")),
    ("online", r"โพสต์|เฟส|ไอจี|ติ๊กต็อก|แอป|บัญชี(?=เฟส|ไอจี|โซเชียล)|รหัส|ออนไลน์|เว็บ|ไลน์|รูป", r"\b(?:post|facebook|instagram|tiktok|app|online|website|password|account|photo|email)\b",
     ("ขึ้นเน็ตแล้วคนอื่นเก็บสำเนาไว้ได้ แม้คุณลบ", "ดูก่อนว่าใครเห็นได้บ้าง และสำรองของเดิมไว้"),
     ("Once it's online others can keep a copy, even if you delete it.", "Check who can see it, and back up what you have.")),
    ("vehicle", r"(?<!สามา)รถ|มอไซค์|มอเตอร์ไซค์|ขับ|น้ำมัน", r"\b(?:car|motorbike|bike|scooter|truck|drive|driving)\b",
     ("ค่าใช้รถจริงคือประกัน ยาง และค่าซ่อม ไม่ใช่แค่น้ำมัน", "จดค่าใช้จ่ายของรถย้อนหลังสามเดือนก่อนตัดสินใจ"),
     ("The real cost is insurance, tyres and repairs, not just fuel.", "Add up three months of what it costs you before deciding.")),
    ("trip", r"เที่ยว|ทริป|ตั๋ว|เครื่องบิน|ไฟลท์|โรงแรม|ต่างประเทศ", r"\b(?:trip|travel|flight|plane|hotel|vacation|holiday|abroad)\b",
     ("ค่าที่เปลี่ยนหรือคืนไม่ได้ มักแพงกว่าส่วนต่างราคาที่ประหยัด", "เช็กเงื่อนไขเลื่อนและคืนเงินก่อนกดจ่าย"),
     ("Fares and rooms you can't change often cost more than you saved.", "Read the change and refund terms before you pay.")),
)
_AREAS = tuple((k, re.compile(th, _I), re.compile(en, _I), t, e) for k, th, en, t, e in AREAS)


# A หรือ B: ใช้เฉพาะเรื่องที่ข้อความจริงกับทั้งสองทาง
_PAIR_OK = ("pet", "child", "home", "vehicle", "trip")


def area(subject: str, pair: bool = False) -> tuple[str, str] | None:
    """(คนมักมองข้าม, เริ่มจาก) ของเรื่องที่ถาม · ไม่รู้ว่าเรื่องอะไร = None"""
    lang = _lang(subject)
    for name, th, en, t, e in _AREAS:
        if pair and name not in _PAIR_OK:
            continue
        if (th if lang == "th" else en).search(subject or ""):
            return t if lang == "th" else e
    return None


_PEOPLE = re.compile(r"ครู|อาจารย์|หัวหน้า|เจ้านาย|เพื่อนบ้าน|ข้างบ้าน|แขก|ลูกน้อง|พ่อ(?!ค้า)|แม่(?!ค้า|บ้าน|น้ำ)|ยาย|ปู่|\b(?:my ex|teacher|boss|co-?workers?|neighbou?rs?|guests?|classmates?|mother[- ]in[- ]law|father[- ]in[- ]law)\b", _I)


def about_someone(subject: str) -> bool:
    """เรื่องที่ถามมีคนอื่นอยู่ด้วยไหม (เด็ก ผู้ใหญ่ในบ้าน คู่ เพื่อน)"""
    lang = _lang(subject)
    return bool(_PEOPLE.search(subject or "")) or any(k in ("child", "elder", "love") and (th if lang == "th" else en).search(subject or "") for k, th, en, _, _ in _AREAS)
