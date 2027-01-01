"""คำตอบระดับ 1 (distress) — คุยแบบคนข้างๆ ฟังก่อน แล้วปิดท้ายด้วยเบอร์หนึ่งบรรทัด

หลัก (เจ้าของโปรเจกต์อนุมัติร่างแล้ว):
- สะท้อนคำของเขากลับไป ให้ได้ยินเสียงตัวเองโดยไม่ถูกตัดสิน ไม่ใส่ป้าย
- ถามว่าตอนนี้ขาดอะไรมากที่สุด ช่วยเรื่องที่แก้ได้วันนี้ก่อน
- ประตู "คุยกับคนจริง" เปิดไว้ (เมนูอยู่ข้างจอตลอด) แล้วบอกเบอร์หนึ่งบรรทัดเป็นบรรทัดสุดท้าย
  เดิมไม่มีเบอร์ เพราะบางคนเห็นเบอร์แล้วเลิกเล่า · พี่คิงเลือกใส่ 1 ม.ค. 2570 ("ใส่เบอร์ 1323") คนที่อยากโทรจะได้เห็นทันที
  ยังไม่มีกรอบแดงและแถบ SOS เหมือนเดิม
- ข้อความถัดไปบอกแผน อุปกรณ์ หรือเวลา → core/crisis_level ให้ระดับ 2 (มีเบอร์) เอง
"""
import re
from core.hotlines import EMS_TH, MENTAL_TH  # เบอร์ช่วยเหลือ: แก้ที่ core/hotlines.py ที่เดียว

# หิว/ไม่มีข้าวกิน = คำตอบเรื่องให้ได้กินวันนี้ · เรื่องเงินอย่างเดียว (หนี้ ตกงาน ค่าเช่า) = คำตอบเรื่องเงิน
# เดิมรวมเป็นกลุ่มเดียว คน "หนี้ล้นจนอยากตาย" เลยได้คำตอบว่า "ไม่ได้กินข้าว…ร่างกายที่หิว" ทั้งที่ไม่ได้พูดเรื่องกิน
_HUNGRY = re.compile(r"ไม่มีข้าว|ไม่มีอะไรกิน|ไม่ได้กิน|หิว|หาข้าวกิน|ไม่มีจะกิน|อดข้าว")
_MONEY = re.compile(r"ไม่มีเงิน|ตกงาน|หนี้|ค่าเช่า|ไม่มีตังค์|ไม่มีตัง")
_ANGER = re.compile(r"โกรธ|โมโห|แค้น|เกลียด|หงุดหงิด|พังหมด|พังไปหมด|เดือด|ฉุน")
_BURDEN = re.compile(r"ภาระ|ตัวถ่วง|ไม่มีใครต้องการ|ไม่มีค่า|ไร้ค่า|ไม่มีใครรัก|อยู่ไปก็เป็นภาระ|ทำให้ทุกคนลำบาก")

DOOR_TH = "- ถ้าอยากคุยกับคนจริงด้วยเสียง บอกฉันได้นะ หรือกดเมนู \"คุยกับคนจริง\" ข้างจอก็ได้"

REPLIES_TH = {
    "hungry": (
        "ไม่ได้กินข้าว ไม่มีเงิน ใครเจอแบบนี้ก็คิดแบบนี้ได้ทั้งนั้น ร่างกายที่หิวทำให้ทุกอย่างดูมืดกว่าความจริง\n\n"
        "เรื่องแรกคือให้ได้กินวันนี้ก่อน\n"
        "- ตอนนี้อยู่จังหวัดไหน เดี๋ยวช่วยหาที่ที่แจกอาหาร หรือหน่วยงานที่ช่วยเงินฉุกเฉินใกล้ๆ ให้\n"
        "- มีใครสักคนไหม ที่ขอยืมแค่ค่าข้าวมื้อนี้ได้ ไม่ต้องเป็นก้อนใหญ่\n\n"
        "พอได้กินแล้ว ค่อยมาดูเรื่องเงินด้วยกันทีละเรื่องนะคะ"
    ),
    "money": (
        "เรื่องเงินบีบมาจนถึงจุดนี้… ใครแบกแบบนี้ก็คิดแบบนี้ได้ทั้งนั้น มันหนักจริงๆ นะ\n\n"
        "ไม่ต้องคิดทั้งก้อนตอนนี้ก็ได้ ดูแค่เรื่องที่ต้องผ่านวันนี้ไปก่อน\n"
        "- วันนี้ยังมีข้าวกิน มีที่นอนไหม ถ้าไม่มี บอกจังหวัดมา เดี๋ยวช่วยหาที่ช่วยเหลือใกล้ๆ ให้\n"
        "- ตอนนี้อะไรบีบที่สุด เจ้าหนี้ทวง ค่าเช่า หรือรายได้หาย เล่ามาทีละเรื่องได้เลย\n\n"
        "เรื่องเงินค่อยๆ ดูไปด้วยกันทีละก้อนนะคะ"
    ),
    "anger": (
        "โกรธจนอยากให้ทุกอย่างจบไปเลย… มันพังมาทีละนิดจนถึงจุดที่ทนไม่ไหวแล้วใช่ไหม\n\n"
        "ระบายมาได้เต็มที่ ที่นี่ไม่มีใครว่า\n"
        "อะไรเป็นฟางเส้นสุดท้ายของวันนี้\n\n"
        "ไม่ต้องรีบหาทางออกตอนนี้ก็ได้ ค่อยๆ ดูไปด้วยกัน"
    ),
    "burden": (
        "รู้สึกว่าตัวเองเป็นภาระ… คนที่คิดแบบนี้มักเป็นคนที่ห่วงคนอื่นมากกว่าตัวเองนะ\n\n"
        "เกิดอะไรขึ้นถึงรู้สึกแบบนี้ ที่บ้านพูดอะไร หรือเราคิดเอง"
    ),
    "tired": (
        "เหนื่อยจนไม่อยากอยู่แล้ว… แปลว่าแบกอะไรมานานมากเลยนะ\n\n"
        "ไม่ต้องเล่าให้เป็นเรื่องเป็นราวก็ได้ อยากเล่าตรงไหนก่อนก็เล่าตรงนั้นเลย\n"
        "ตอนนี้อะไรหนักที่สุด ร่างกาย เงิน คน หรือทุกอย่างรวมกัน\n\n"
        "ฉันอยู่ตรงนี้ ไม่รีบไปไหนค่ะ"
    ),
}

IMMINENT_TH = (
    "ขอบคุณที่บอกฉันก่อนนะ\n"
    "- ตอนนี้ขอให้เอาสิ่งที่อาจทำร้ายตัวเองไว้ห่างตัวก่อนได้ไหม แค่วางไว้อีกห้องก็พอ\n"
    "- แล้วโทร {mental} หรือ {ems} ตอนนี้เลย ให้มีคนจริงอยู่กับคุณในนาทีนี้\n"
    "- ถ้าทำไปแล้ว โทร {ems} ทันที\n"
    "ฉันยังอยู่ตรงนี้ ระหว่างรอสาย พิมพ์มาได้เรื่อยๆ ค่ะ"
)


# ระดับ 1 ทุกคำตอบ: คำเปิดนุ่มเหมือนเดิม ปิดท้ายด้วยเบอร์หนึ่งบรรทัด
SOFT_NUMBER_TH = f"- ถ้าความคิดนี้แรงขึ้น โทร {MENTAL_TH} ได้ตลอด 24 ชม. ฟรี มีคนรับฟังอยู่จริงๆ นะ"


def situation(text: str) -> str:
    """เขากำลังเจออะไร: hungry · money · anger · burden · tired"""
    t = text if isinstance(text, str) else ""
    if _HUNGRY.search(t):
        return "hungry"
    if _MONEY.search(t):
        return "money"
    if _ANGER.search(t):
        return "anger"
    if _BURDEN.search(t):
        return "burden"
    return "tired"


_TIRED = re.compile(r"เหนื่อย|ล้า|หมดแรง|ไม่ไหว|ไม่อยากอยู่")
_OPEN_PLAIN = "ความรู้สึกแบบนี้ไม่ได้มาจากเรื่องเล็กๆ แน่เลย แปลว่าแบกอะไรมานานมากนะ"


def distress_th(text: str) -> str:
    kind = situation(text)
    body = REPLIES_TH[kind]
    if kind == "tired" and not _TIRED.search(text or ""):
        body = _OPEN_PLAIN + body[body.index("\n\n"):]   # ไม่ใส่คำว่า "เหนื่อย" ในปากเขา ถ้าเขาไม่ได้พูด
    return body + "\n\n" + DOOR_TH + "\n\n" + SOFT_NUMBER_TH


def imminent_th(mental: str = MENTAL_TH, ems: str = EMS_TH) -> str:
    return IMMINENT_TH.format(mental=mental, ems=ems)


# ขอบเขต 1300 ตามเว็บ พม.: eservice1300.m-society.go.th · hotline1300.m-society.go.th/blog/2/113
# เขาเปิดประตูเอง: "อยากคุยกับคนจริง" "ขอเบอร์คนที่คุยด้วยได้" → ตอนนี้ถึงเวลาบอกเบอร์ พร้อมบอกว่าแต่ละที่ช่วยอะไร
_ASK_HUMAN = re.compile(r"(?:อยาก|ขอ)(?:คุย|โทร|ปรึกษา)(?:กับ)?(?:คน(?:จริง|จริงๆ)?|ใครสักคน|เจ้าหน้าที่)|ขอเบอร์(?:คน|สายด่วน|ที่)|อยากได้ยินเสียงคน")
REALTALK_TH = (
    "ได้เลย ฟรีทุกสาย ไม่ต้องบอกชื่อก็ได้\n"
    f"- {MENTAL_TH} สายด่วนสุขภาพจิต · มีคนคุยด้วยตลอด 24 ชม. แม้กลางดึก\n"
    "- 1300 ศูนย์ช่วยเหลือสังคม พม. · แจ้งเหตุด่วน ความรุนแรง ปัญหาสังคม · ช่วยเรื่องเดือดร้อนเฉพาะหน้า ที่พักชั่วคราว อาหารและของจำเป็น 24 ชม.\n"
    f"- {EMS_TH} เจ็บป่วยฉุกเฉิน · ถ้ามีใครบาดเจ็บหรืออันตรายตอนนี้\n\n"
    "ระหว่างรอสาย หรือหลังวางสาย กลับมาเล่าต่อที่นี่ได้เสมอนะคะ"
)


def asks_human(text: str) -> bool:
    return isinstance(text, str) and bool(_ASK_HUMAN.search(text))


# ── ภาษาอังกฤษ (ระดับ 1 ภาษาที่สอง · หลักเดียวกับภาษาไทย) ──
_HUNGRY_EN = re.compile(r"\b(?:haven'?t eaten|no food|hungry|starving)\b", re.I)
_MONEY_EN = re.compile(r"\b(?:no money|broke|can'?t afford|lost my job|evicted|rent|debts?)\b", re.I)
_ANGER_EN = re.compile(r"\b(?:angry|furious|pissed|hate|rage|sick of|fed up|ruined)\b", re.I)
_BURDEN_EN = re.compile(r"\b(?:burden|better off without me|nobody (?:needs|wants|cares)|worthless|useless)\b", re.I)
_TIRED_EN = re.compile(r"\b(?:tired|exhausted|done|can'?t (?:do this|go on|anymore)|don'?t want to be here)\b", re.I)

DOOR_EN = "- If you'd like to talk to a real person by voice, just tell me, or tap \"Talk to a real person\" in the side menu."
SOFT_NUMBER_EN = (f"- If the thought gets stronger, someone will pick up any time: {MENTAL_TH} in Thailand, 988 in the US (call or text), "
                  "or findahelpline.com for a free line near you.")
REPLIES_EN = {
    "hungry": ("No food, no money... anyone in that spot could end up thinking this way. A hungry body makes everything look darker than it is.\n\n"
              "First thing is getting you fed today.\n"
              "- Where are you right now? I can help look for food help or emergency support nearby.\n"
              "- Is there one person you could ask for just enough for this meal? Not a big amount.\n\n"
              "Once you've eaten, we can look at the money side together, one thing at a time."),
    "money": ("Money pressing in until it gets to this point... anyone carrying that could end up thinking this way. It's really heavy.\n\n"
              "You don't have to solve all of it right now. Just get through today first.\n"
              "- Do you have food and a place to sleep today? If not, tell me where you are and I can help look for support nearby.\n"
              "- What's pressing hardest right now: debt collectors, rent, or lost income? Tell me one thing at a time.\n\n"
              "We can work through the money side together, one piece at a time."),
    "anger": ("Angry enough to want it all to end... it's been breaking bit by bit until you just can't hold it anymore, hasn't it?\n\n"
              "Let it all out here. No one's judging you.\n"
              "What was the last straw today?\n\n"
              "You don't need a way out right this minute. We can look at it together."),
    "burden": ("Feeling like you're a burden... people who think this way usually care about others more than themselves.\n\n"
               "What happened that made you feel this way? Did someone say something, or is it something you've been carrying on your own?"),
    "tired": ("Tired enough to not want to be here anymore... that means you've been carrying something for a long time.\n\n"
              "You don't have to tell it neatly. Start wherever you want.\n"
              "What's heaviest right now: your body, money, people, or all of it at once?\n\n"
              "I'm right here. No rush."),
}
_OPEN_PLAIN_EN = "Feeling like this doesn't come from small things. You've been carrying a lot for a long time."
_ASK_HUMAN_EN = re.compile(r"\b(?:talk|speak) (?:to|with) (?:a )?(?:real )?(?:person|human|someone)\b|\bhelpline number\b", re.I)
REALTALK_EN = ("Of course. These are free and you don't have to give your name:\n"
               f"- In Thailand: {MENTAL_TH} mental health line, someone to talk to 24h, even late at night · {EMS_TH} medical emergency\n"
               "- In the US: 988 (call or text)\n"
               "- Anywhere else: findahelpline.com lists free lines in your country\n\n"
               "While you wait or after the call, you can always come back and keep talking here.")


def situation_en(text: str) -> str:
    t = text if isinstance(text, str) else ""
    for kind, rx in (("hungry", _HUNGRY_EN), ("money", _MONEY_EN), ("anger", _ANGER_EN), ("burden", _BURDEN_EN)):
        if rx.search(t):
            return kind
    return "tired"


def distress_en(text: str) -> str:
    kind = situation_en(text)
    body = REPLIES_EN[kind]
    if kind == "tired" and not _TIRED_EN.search(text or ""):
        body = _OPEN_PLAIN_EN + body[body.index("\n\n"):]
    return body + "\n\n" + DOOR_EN + "\n\n" + SOFT_NUMBER_EN


def asks_human_en(text: str) -> bool:
    return isinstance(text, str) and bool(_ASK_HUMAN_EN.search(text))
