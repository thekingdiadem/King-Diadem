"""สะท้อนความจริงให้ผู้ใช้เห็นเอง — ไม่บอกให้ "ตั้งสติ"

เจ้าของโปรเจกต์: คำว่า "ตั้งสติดีๆ" ไม่ใช่ตัวแปรที่ทำให้คนตื่น ไม่ว่าจะพูดแรงหรือเบา
แต่ถ้าแยกให้เขาเห็นความจริง เขาจะมีสติเองโดยไม่ต้องบอก

ที่นี่เอาประโยคของผู้ใช้เองมาแยกเป็นกอง (กฎล้วน ไม่ใช้ AI):
  · เกิดขึ้นแล้ว — สิ่งที่เป็นจริงตอนนี้ แก้ได้หรือรับมือได้
  · ยังไม่เกิด — สิ่งที่กลัวว่าจะเกิด (ความคิด ไม่ใช่เหตุการณ์)
  · อยากมี อยากเป็น (ภวตัณหา) · ไม่อยากมี ไม่อยากเป็น (วิภวตัณหา)
ประโยคปิดตามธัมมจักกัปปวัตตนสูตร (เจ้าของโปรเจกต์ส่งตัวบทมาให้ตรวจ):
  · ทุกข์ควรกำหนดรู้ — ให้เห็นกองที่เกิดขึ้นแล้ว ไม่ใช่หนี
  · ความอยากมีอยากเป็น (ภวตัณหา) กับความไม่อยากมีไม่อยากเป็น (วิภวตัณหา) เป็นแรงดึงชนิดเดียวกัน
    "ไม่อยาก" ไม่ใช่การปล่อยวาง — มันคือความอยากอีกทาง
  · ทางสายกลางไม่เข้าใกล้ที่สุดสองข้าง: ไม่ตามความอยากไป และไม่ทรมานตัวเอง (ไม่สู้ ไม่โทษตัวเองที่รู้สึก)
  · มรรคควรเจริญ — ปิดด้วยสิ่งที่ทำได้จริงวันนี้
ไม่ใช้คำว่า "ตัณหา" ในคำตอบ: คนที่กำลังทุกข์อาจรู้สึกว่าถูกสั่งสอน หรือได้ยินว่าทุกข์ของเขา "เป็นแค่ความอยาก"

ใช้เฉพาะเมื่อข้อความมีอย่างน้อยสองกอง และหนึ่งในนั้นเป็น "กลัว" หรือ "อยาก/ไม่อยาก"
ไม่ใช้กับเรื่องวิกฤตหรือเรื่องด่วน — ตอนนั้นขั้นตอนความปลอดภัยต้องมาก่อน
"""
from __future__ import annotations

import re

_SPLIT = re.compile(r"(?:(?<!\s)\s+)?(?:[,.!?;\n]+|\s(?:แต่|แล้วก็|และ|เลย|ส่วน)\s|\b(?:but|and|so)\b)\s*", re.I)

# ลำดับสำคัญ: ไม่อยาก ก่อน อยาก · กลัว ก่อน เกิดแล้ว
_WANT_NOT = re.compile(r"ไม่อยาก(?:เป็น|มี|ให้|ไป|ทำ|กลับ|เจอ|อยู่ใน|ทน|รับ)|อยาก(?:หนี|เลิก|ออกจาก|ลาออก|ทิ้ง|หยุด)|"
                       r"\bdon'?t\s+want\s+to\s+(?:be|have|go|do|see|stay|deal)|\bwant\s+to\s+(?:quit|escape|leave|run\s+away|stop)\b", re.I)
_WANT_BE = re.compile(r"อยาก(?:มี|ได้|เป็น|ให้|กลับไป|ทำ|รวย|สำเร็จ)|หวังว่า|ฝันว่าจะ|"
                      r"\bi\s+(?:want|wish|hope)\s+(?:to\s+(?:be|have|get|become|make)|i\s+(?:had|could|was|were))\b|\bi\s+just\s+want\b", re.I)
_FEAR = re.compile(r"กลัว|กังวล|ห่วงว่า|ถ้า\S*\s?\S*จะ|คง(?:จะ)?ต้อง|คงไม่|อาจ(?:จะ)?|เดี๋ยว\S*จะ|ไม่รู้จะ|จะ(?:โดน|ถูก|ไม่มี|ต้อง|เสีย|พัง|ไม่ได้)|"
                   r"\b(?:afraid|scared|worried|worry|what\s+if|might|going\s+to\s+lose|will\s+(?:lose|fail|never)|probably\s+(?:will|won'?t))\b", re.I)
_FACT = re.compile(r"แล้ว|ค้าง|โดน|ถูก|เมื่อวาน|ตอนนี้|เพิ่ง|เมื่อ|ทุกวัน|\d|ไม่ได้\S*มา|หมด|เสีย(?:ไป)?|"
                   r"\b(?:got|was|were|lost|fired|owe|haven'?t|didn'?t|have\s+been|already|today|yesterday|now)\b", re.I)

_TH = re.compile(r"[฀-๿]")
_MIN_LEN = 25


def _clean(s: str) -> str:
    s = re.sub(r"\s+", " ", s).strip(" ·-—\"'“”")
    return s[:70] + ("…" if len(s) > 70 else "")


def split_truth(text: str) -> dict:
    """{กอง: [ท่อนประโยคของผู้ใช้]} — ท่อนหนึ่งอยู่กองเดียว"""
    piles = {"fact": [], "fear": [], "want_be": [], "want_not": []}
    t = str(text or "")
    parts = _SPLIT.split(t)
    if _TH.search(t):        # ภาษาไทยเว้นวรรคระหว่างวลี ไม่ใช่ระหว่างคำ — ช่องว่างคือรอยต่อของท่อน
        parts = [q for p in parts for q in re.split(r"\s+", p)]
    for part in parts:
        p = _clean(part)
        if len(p) < 4:
            continue
        if _WANT_NOT.search(p):
            piles["want_not"].append(p)
        elif _WANT_BE.search(p):
            piles["want_be"].append(p)
        elif _FEAR.search(p):
            piles["fear"].append(p)
        elif _FACT.search(p):
            piles["fact"].append(p)
    return piles


def applies(text: str, piles: dict | None = None) -> bool:
    if len(str(text or "")) < _MIN_LEN:
        return False
    piles = piles or split_truth(text)
    filled = [k for k, v in piles.items() if v]
    return len(filled) >= 2 and any(k in filled for k in ("fear", "want_be", "want_not"))


# เจ้าของโปรเจกต์: "อยากให้ระบบพูดคำธรรมดา แต่คนฟังรู้สึกเหมือนมีคนพูดธรรมะให้ฟัง โดยไม่มีศัพท์ธรรมะเลย"
# และสิ่งที่ทำให้คนเปิดใจไม่ใช่การจัดเรื่องให้เป็นระเบียบ แต่คือได้ยินเรื่องของตัวเองกลับมาโดยไม่ถูกตัดสิน
# เดิมเป็นหัวข้อ "เกิดขึ้นแล้ว: “…”" แบบแบบฟอร์ม — อ่านแล้วเหมือนถูกวิเคราะห์ ตอนนี้เป็นประโยคที่สะท้อนกลับ แล้วปิดด้วยการเปิดให้เล่าต่อ
_HEAD = {"th": "ฟังที่เล่ามาแล้วนะ", "en": "I hear you."}
_LEAD = re.compile(r"^(?:แต่|และ|แล้วก็|ส่วน|ก็|but|and|so)\s*", re.I)

_SAY = {
    "th": {"fact": "มีเรื่องที่เกิดขึ้นแล้วจริงๆ คือ{p}",
           "fear": "กับอีกเรื่องที่ยังไม่เกิด แต่ใจไปถึงก่อนแล้ว — {p}",
           "fear_first": "มีเรื่องที่ยังไม่เกิด แต่ใจไปถึงก่อนแล้ว — {p}",
           "want_be": "ใจหนึ่ง{p}", "want_not": "อีกใจหนึ่ง{p}",
           "both": "สองใจนี้ดูเหมือนดึงไปคนละทาง แต่จริงๆ เป็นแรงเดียวกันที่ดึงใจอยู่ — ไม่ต้องรีบเลือกข้าง และไม่ผิดเลยที่รู้สึกแบบนี้",
           "want": "รู้สึกแบบนี้ไม่ผิดเลย ไม่ต้องรีบทำตามมัน และไม่ต้องไปสู้กับมันด้วย",
           "fear_only": "เรื่องที่ยังไม่เกิด ยังเป็นแค่ความคิดอยู่ — วันนี้ไม่ต้องแบกมันไว้ก็ได้",
           "ask_fact": "ถ้าวางเรื่องที่ยังไม่เกิดไว้ข้างๆ สักครู่ กับเรื่องที่เกิดขึ้นแล้ว วันนี้มีอะไรเล็กๆ ที่ทำได้ไหม — หรือจะเล่าต่อก็ได้นะ",
           "ask": "อยากเล่าต่อก็เล่าได้นะ ไม่มีอะไรต้องรีบ"},
    "en": {"fact": "Something has really happened: {p}",
           "fear": "And something that hasn't happened yet, but your mind has already gone there: {p}",
           "fear_first": "Something hasn't happened yet, but your mind has already gone there: {p}",
           "want_be": "There's a wish in there too: “{p}”", "want_not": "And something you don't want anymore: “{p}”",
           "both": "These two seem to pull in opposite directions, but it's the same pull on the heart — you don't have to pick a side yet, and there's nothing wrong with feeling this.",
           "want": "There's nothing wrong with feeling this. You don't have to act on it, and you don't have to fight it either.",
           "fear_only": "What hasn't happened is still only a thought — you don't have to carry it today.",
           "ask_fact": "If you set the not-yet aside for a moment — with what has actually happened, is there one small thing you could do today? Or just keep talking, if you'd like.",
           "ask": "Keep talking if you'd like. There's no rush."},
}


def block(text: str) -> str | None:
    """ข้อความที่จะแทรกในคำตอบ — ไม่เข้าเงื่อนไขคืน None"""
    piles = split_truth(text)
    if not applies(text, piles):
        return None
    lg = "th" if _TH.search(text) else "en"
    S = _SAY[lg]
    lines = [_HEAD[lg]]
    for k in ("fact", "fear", "want_be", "want_not"):
        for p in piles[k][:1]:
            key = "fear_first" if k == "fear" and not piles["fact"] else k      # ไม่ขึ้นต้นด้วย "กับอีกเรื่อง" ลอยๆ
            lines.append(S[key].format(p=_LEAD.sub("", p)))
    if piles["want_be"] and piles["want_not"]:
        lines.append(S["both"])
    elif piles["want_be"] or piles["want_not"]:
        lines.append(S["want"])
    elif piles["fear"]:
        lines.append(S["fear_only"])
    lines.append(S["ask_fact"] if piles["fact"] else S["ask"])
    return "\n".join(lines)
