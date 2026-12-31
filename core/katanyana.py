"""กตญาณ — รอบที่สามของญาณในอริยสัจ: รู้ว่าสิ่งที่ควรทำ ได้ทำแล้ว

ธัมมจักกัปปวัตตนสูตร: สัจจญาณ (รู้ว่าเป็นอะไร) → กิจจญาณ (รู้ว่าต้องทำอะไร) → กตญาณ (รู้ว่าทำแล้ว)
core/reflect.py ทำสองรอบแรก — แยกให้เห็นว่าอะไรเกิดแล้ว อะไรเป็นแค่ความกลัว แล้วชวนทำหนึ่งอย่างที่ทำได้วันนี้
ที่นี่คือรอบที่สาม: กลับมาถามว่าก้าวนั้นเป็นอย่างไร (เจ้าของโปรเจกต์อนุมัติกรอบนี้แล้ว)

กรอบที่ตกลงกัน:
  · เก็บแค่ "เรื่องที่เกิดขึ้นแล้ว" ท่อนเดียวกับวันที่ — ไม่เก็บเรื่องราวทั้งหมด
  · ถามครั้งเดียว ในวันถัดไปขึ้นไป เฉพาะตอนผู้ใช้แค่ทักทาย (ไม่แทรกเรื่องใหม่ที่เขากำลังจะเล่า)
  · ไม่ทวนเรื่องเดิม · บอกว่าไม่ต้องตอบก็ได้ · ไม่ถามซ้ำ
  · เฉพาะคนที่เปิดความจำ · ไม่ทำกับเรื่องเปราะบาง (ทำร้ายตัวเอง ถูกทำร้าย วิกฤต) เลย
  · เขาบอกว่าทำแล้ว → รับรู้ว่าก้าวนั้นเสร็จแล้วจริงๆ แล้วลืมเรื่องนั้น
  · เขาบอกว่าลองแล้วแต่ไม่ดีขึ้น → รับรู้ว่าได้ลอง แล้วฟังว่าตรงไหนยังหนัก · ไม่ชม ไม่สอน ไม่ลืมเรื่องของเขา
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

KEY_STEP = "next_step"            # "YYYY-MM-DD|ท่อนที่เกิดขึ้นแล้ว"
KEY_ASKED = "next_step_asked"     # "YYYY-MM-DD" วันที่ถามไปแล้ว
KEY_HEARD = "next_step_heard"     # "YYYY-MM-DD" วันที่รับฟังว่า "ลองแล้วไม่ดีขึ้น" ไปแล้ว — วันเดียวไม่พูดซ้ำ

_DONE = re.compile(r"ทำแล้ว|ได้ทำ|ลองแล้ว|ลองทำแล้ว|เรียบร้อย|เสร็จแล้ว|โอเคขึ้น|ดีขึ้นแล้ว|"
                   r"\b(?:did\s+it|done|i\s+tried|i\s+did|went\s+(?:well|ok)|better\s+now)\b", re.I)
# "ยังไม่ได้ทำเลย" มีคำว่า "ได้ทำ" อยู่ข้างใน — เคยถูกนับว่าทำแล้ว แล้วได้คำว่า "ก้าวนั้นทำเสร็จแล้วจริงๆ" (เจอจากตัวนับหลักฐาน)
_NOT_DONE = re.compile(r"ยังไม่|ไม่ได้|ไม่ทัน|ไม่ไหว|\b(?:not\s+yet|didn'?t|haven'?t|did\s+not|have\s+not|couldn'?t)\b", re.I)
_TH = re.compile(r"[฀-๿]")

# ── "ลองแล้ว ไม่ดีขึ้นเลย" ─────────────────────────────────────────────────
# เดิมมีคำว่า "ลองแล้ว" จึงได้ "ก้าวนั้นทำเสร็จแล้วจริงๆ … เห็นไหมว่ามันทำได้" แล้วระบบก็ลืมเรื่องของเขา
# อ่านจากซ้ายไปขวา ท่อนท้ายสุดคือสิ่งที่เป็นอยู่ตอนนี้: "ตอนแรกไม่ดีขึ้น แต่ตอนนี้ดีขึ้นแล้ว" = ดีขึ้น · "ดีขึ้นแล้ว แต่ยังหนักอยู่" = ยังหนัก
_LOAD = r"(?:หนัก|เครียด|ทุกข์|เศร้า|แย่|เหนื่อย|กลัว|กังวล|เจ็บ|ท้อ|อึดอัด)"
_STATE = re.compile(
    r"(?P<up>ไม่(?:ได้|ค่อย)?\s?" + _LOAD + r"(?:ใจ)?(?:เท่าเดิม|เท่าไหร่|เหมือนเดิม|ลง|ขึ้น|มาก|แล้ว)|"
    r"(?<!ไม่)(?<!ไม่ค่อย)(?<!ไม่ได้)(?<!ไม่เห็น)(?:ดีขึ้น|โอเคขึ้น|เบาลง|สบายขึ้น|โล่ง)|"
    r"\bnot\s+(?:as|so|that)\s+(?:bad|hard|heavy)\b|\b(?:went\s+(?:well|ok)|it\s+(?:worked|helped)|better)\b)|"
    r"(?P<down>ไม่(?:เห็น|ค่อย|ได้|มีอะไร|รู้สึก|จะ)*\s?(?:ดีขึ้น|ดีเลย|ช่วย|ผล|เวิร์[คก]|โอเค|เบาลง|โล่ง|สำเร็จ|หาย(?!ใจ)|เปลี่ยน|ต่าง|ไหว|ยอม|ฟัง|สนใจ)|"
    r"แย่(?:ลง|ขึ้น|กว่าเดิม)|หนัก(?:ขึ้น|กว่าเดิม)|เหมือนเดิม|เท่าเดิม|ล้มเหลว|เสียเปล่า|"
    r"ยัง(?:คง|รู้สึก|ก็)*\s?" + _LOAD + r"|"
    r"(?:\b(?:no|not|never)|n't)\s+(?:(?:any|getting|feeling|really|even|much|get|got|gotten|feel)\s+)*(?:better|help\w*|work\w*|chang\w*)\b|"
    r"\bworse\b|\bnothing\s+(?:changed|helped|worked)\b|\bno\s+(?:use|change|luck)\b|\bsame\s+as\s+before\b|\bfailed\b|"
    r"\bstill\s+(?:\w+\s+){0,2}?(?:hurts?|hard|heavy|bad|sad|stressed|anxious|struggling|scared|awful|the\s+same)\b)", re.I)
_TRIED = re.compile(r"ทำ(?:ไป|ดู|มา)?แล้ว|ได้ทำ|ได้ลอง|(?<!ฉ)(?<!จำ)ลอง[^\n?]{0,30}?แล้ว|"
                    r"\b(?:i(?:'ve|\s+have)?\s+tried|tried\s+(?:it|that)|did\s+(?:it|that)|i\s+did|gave\s+it\s+a\s+(?:try|go))\b", re.I)
_NOT_TRIED = re.compile(r"(?:ยัง)?ไม่(?:ได้|ทัน|กล้า|มีเวลา|มีแรง)+\s?(?:ทำ|ลอง|เริ่ม)|ยังไม่\s?(?:ทำ|ลอง|เริ่ม)|"
                        r"\bnot\s+yet\b|(?:n't|\bnot|\bnever)\s+(?:\w+\s+)?(?:do|done|try|tried|did|start|started)\b", re.I)
# ขอทางออกมาด้วย → รับรู้แล้วให้คำตอบที่ตามมาช่วยเลย ไม่บอกว่า "ยังไม่ต้องรีบหาทางออก"
_WANTS_HELP = re.compile(r"ทำ(?:ยัง)?ไง|ยังไงดี|อย่างไรดี|ควร|ช่วย(?:แนะ|บอก|คิด|ด้วย|หน่อย|ที)|มีวิธี|\b(?:what\s+(?:should|can|do|now|else)|how\s+(?:do|can|should)|any\s+(?:ideas|advice)|help\s+me)\b", re.I)
# ตอบสั้นๆ ทั้งข้อความมีแค่นี้ ("ไม่ดีขึ้นเลย") = ตอบคำถามของเรา แต่ไม่ได้บอกว่าลองแล้ว — อย่าพูดแทนเขา
_FILLER = re.compile(r"ก็|ยัง|มัน|เลย|นะ|ครับ|ค่ะ|คะ|คับ|อ่ะ|อะ|อยู่|จ้า|สักนิด|ซักนิด|\b(?:it|it's|its|is|did|does|at\s+all|really|just|i|i'm|feel|feels|feeling|got|getting)\b|[\s.,…!~]+", re.I)


def _today() -> str:
    # วันตามเวลาไทย ให้ตรงกับ app._today() — เดิมใช้เวลาเครื่อง (UTC) ช่วงเที่ยงคืนถึงตีเจ็ดวันจึงไม่ตรงกัน
    return datetime.now(timezone(timedelta(hours=7))).strftime("%Y-%m-%d")


def remember(user_email: str, user_input: str, save, sensitive: bool = False) -> bool:
    """หลังตอบ: ถ้าข้อความนี้ได้บล็อกแยกกอง และไม่ใช่เรื่องเปราะบาง → จำท่อน "เกิดขึ้นแล้ว" ไว้ถามวันหลัง"""
    if sensitive:
        return False
    from core.reflect import split_truth, applies
    piles = split_truth(user_input)
    if not applies(user_input, piles) or not piles["fact"]:
        return False
    save(user_email, KEY_STEP, f"{_today()}|{piles['fact'][0]}", "general", importance=3)
    save(user_email, KEY_ASKED, "", "general", importance=1)          # เรื่องใหม่ = ยังไม่ได้ถาม
    return True


def _parse(step: str | None):
    if not step or "|" not in step:
        return None, None
    d, fact = step.split("|", 1)
    return d, fact


def checkin(user_email: str, user_input: str, get, save, enabled: bool, is_greeting: bool) -> str | None:
    """ตอนผู้ใช้ทักทายในวันถัดไป: ถามหนึ่งครั้งว่าก้าวที่ตั้งใจไว้เป็นอย่างไร — ไม่เข้าเงื่อนไขคืน None"""
    if not (enabled and is_greeting):
        return None
    d, fact = _parse(get(user_email, KEY_STEP))
    if not d or d >= _today() or (get(user_email, KEY_ASKED) or ""):
        return None
    save(user_email, KEY_ASKED, _today(), "general", importance=1)
    if _TH.search(user_input or ""):
        return ("ครั้งก่อนเราคุยกันเรื่องที่หนักใจอยู่ แล้วนึกถึงสิ่งเล็กๆ ที่พอทำได้ — "
                "ตอนนี้เป็นยังไงบ้าง ได้ลองไหม ไม่ต้องเล่าก็ได้นะ")
    return ("Last time we talked about what was weighing on you, and a small thing you might do — "
            "how did it go? You don't have to say.")


def _reads_as(text: str) -> str | None:
    """คำตอบของเขาบอกอะไร: "tried" ลองแล้วแต่ยังหนัก · "heavy" ยังหนัก ไม่ได้บอกว่าลอง · "done" ทำแล้ว · None ไม่รู้"""
    t = str(text or "").replace("’", "'")
    found = [m for m in _STATE.finditer(t)]
    if found and found[-1].lastgroup == "down":
        if _NOT_TRIED.search(t):
            return None
        if _TRIED.search(t):
            return "tried"
        return "heavy" if not _FILLER.sub("", _STATE.sub("", t)) else None
    return "done" if _DONE.search(t) and not _NOT_DONE.search(t) else None


def listen(user_email: str, user_input: str, get, save, safety_question: bool = False) -> str | None:
    """วันเดียวกับที่ถามไป ผู้ใช้บอกว่าลองแล้วไม่ดีขึ้น → รับรู้ว่าได้ลอง แล้วฟังต่อ (วันละครั้ง) · ไม่ลบเรื่องของเขา

    safety_question: คำตอบที่ตามมาเปิดด้วยคำถามเรื่องความปลอดภัยอยู่แล้ว → รับรู้อย่างเดียว ไม่ถามซ้อนให้คำถามนั้นจมหาย"""
    if (get(user_email, KEY_ASKED) or "") != _today() or (get(user_email, KEY_HEARD) or "") == _today():
        return None
    said = _reads_as(user_input)
    if said not in ("tried", "heavy") or not _parse(get(user_email, KEY_STEP))[0]:
        return None
    save(user_email, KEY_HEARD, _today(), "general", importance=1)
    short = safety_question or bool(_WANTS_HELP.search(user_input or ""))
    if _TH.search(user_input or ""):
        first = ("ได้ลองแล้ว แต่มันยังหนักอยู่ — ไม่ได้แปลว่าพยายามไม่พอนะ" if said == "tried" else
                 "ขอบคุณที่บอกกันตรงๆ นะ มันยังหนักอยู่")
        return first if short else first + "\nตอนนี้ตรงไหนหนักที่สุด เล่าให้ฟังได้เลย ยังไม่ต้องรีบหาทางออกก็ได้"
    first = ("You tried, and it's still heavy. That doesn't mean you didn't try hard enough." if said == "tried" else
             "Thank you for telling me honestly. It's still heavy.")
    return first if short else first + "\nWhat feels heaviest right now? I'm listening, and there's no rush to fix it."


def acknowledge(user_email: str, user_input: str, get, save) -> str | None:
    """วันเดียวกับที่ถามไป ผู้ใช้บอกว่าทำแล้ว → รับรู้ว่าก้าวนั้นเสร็จแล้ว (กตญาณ) แล้วลืมเรื่องนั้น"""
    if (get(user_email, KEY_ASKED) or "") != _today() or _reads_as(user_input) != "done":
        return None
    if not _parse(get(user_email, KEY_STEP))[0]:
        return None
    save(user_email, KEY_STEP, "", "general", importance=1)
    save(user_email, KEY_ASKED, "", "general", importance=1)
    if _TH.search(user_input or ""):
        return "ก้าวนั้นทำเสร็จแล้วจริงๆ — ไม่ใช่แค่คิดไว้ เห็นไหมว่ามันทำได้"
    return "That step is actually done — not just planned. You did it."
