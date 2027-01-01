"""ตัวตรวจแบบเงื่อนไข — ประกอบจาก "แนวคิด" หลายส่วน (ใคร × ทำอะไร × กับอะไร) แทนรายการประโยค

ทำไม: ตัวตรวจเดิมส่วนใหญ่เป็นรายการวลี ("กลืนถ่าน" "กลืนแม่เหล็ก") — ของใหม่ที่ไม่อยู่ในรายการหลุดทั้งหมด
เช่น ก้อนล้างจาน (dishwasher pod) · แอปเงินกู้แบบใหม่ · วิธีหลอกลงทุนแบบใหม่
เจ้าของโปรเจกต์: "มันต้องเป็นเงื่อนไขนะ ไม่งั้นเดี๋ยวคนมันก็มีแอปโกงใหม่ หรือวิธีโกงแบบใหม่อีก"

หลัก:
  · กฎหนึ่งข้อ = แนวคิด 2–3 กลุ่มต้องเจอพร้อมกันในประโยคเดียว (ไม่ข้ามบรรทัด) + ข้อยกเว้นที่ชัด
  · แนวคิดเป็น "ประเภท" (สิ่งที่ไม่ใช่อาหาร · เงินที่ไม่ได้ขอ · ผลตอบแทนหลายเท่าในเวลาสั้น) ไม่ใช่ชื่อยี่ห้อ/ชื่อแอป
  · ทุกกฎคืนผลแบบเดียวกัน: Hit(rule, topic, risk, scam_flag) — kernel_voice.assess ผสานเข้าผลหลักจุดเดียว
  · ค่าเดิมได้ผลเดิมเสมอ ไม่ใช้ AI · tests/test_conditions.py ทดสอบทั้งกรณีที่ต้องจับและกรณีที่ต้องไม่จับ
"""
from __future__ import annotations

import re
from typing import NamedTuple

from core.rx_logic import Quick


class Hit(NamedTuple):
    rule: str
    topic: str | None
    risk: int
    scam: str | None = None


def _rx(*parts: str) -> Quick:
    return Quick("|".join(parts), re.I)          # ใช้เหมือน re.compile — ข้อความยาวไม่ทำให้กฎช้าทวีคูณ


def _near(a: re.Pattern, b: re.Pattern, text: str, gap: int = 60) -> bool:
    """แนวคิด a และ b อยู่ในประโยคเดียวกัน ห่างกันไม่เกิน gap ตัวอักษร (ลำดับไหนก็ได้)"""
    for sent in re.split(r"[\n.!?。！？]+", text):
        for m in a.finditer(sent):
            for n in b.finditer(sent):
                if abs(m.start() - n.start()) <= gap:
                    return True
    return False


# ══ 1) เด็ก × กลืน/กัด/เลีย × สิ่งที่ไม่ใช่อาหาร → ฉุกเฉิน (โทรศูนย์พิษวิทยา) ══════════════════════
CHILD = _rx(r"เด็ก(?!หนุ่ม|สาว|ฝึกงาน|เสิร์ฟ|ช่าง|เส้น)", r"(?<!ป)ลูก(?!อม|ค้า|หมา|แมว|น้ำ|ชิ้น|บอล|ไม้|เต๋า|โป่ง|กวาด|จ้าง|ศิษย์|พี่ลูกน้อง|น้อง)", r"หลาน", r"ทารก",
            r"น้อง(?=\S{0,3}(?:อายุ|\d|ขวบ|เล็ก))", r"\b(?:toddler|baby|infant|kid|child|son|daughter|little one|my \d+[- ]?(?:year|month)[- ]?old)\b")
INGEST = _rx(r"กลืน", r"กัด", r"เลีย", r"แทะ", r"เคี้ยว", r"(?<!ย)(?<!ห)(?<![\u0E48-\u0E4B])อม(?!ยิ้ม)", r"ดื่ม", r"(?<!ไม่)กิน(?!ข้าว|นม|ขนม|ผลไม้|อาหาร|เก่ง|ได้|ยาก|น้อย)", r"เอาเข้าปาก", r"เข้าปาก",
             r"\b(?:bit(?: into)?|ate|eaten|eating|swallow\w*|drank|drinking|lick\w*|chew\w*|suck(?:ed|ing) on|got into|put \w+ in (?:his|her|their) mouth)\b")
# ประเภท ไม่ใช่ชื่อยี่ห้อ: สารทำความสะอาด · ยา · เชื้อเพลิง/สารเคมี · นิโคติน · ของชิ้นเล็กอันตราย · พืช/เห็ด
NON_FOOD = _rx(r"เม็ด(?:สี|กลมๆ|เล็กๆ|อะไร(?:ก็)?ไม่รู้)", r"น้ำยา(?!ล้างจาน(?!เครื่อง))\S{0,8}", r"ผงซักฟอก", r"ก้อน(?:ล้างจาน|ซักผ้า|ทำความสะอาด)", r"เจลบอล", r"ไฮเตอร์", r"น้ำยาฟอกขาว", r"แอมโมเนีย", r"โซดาไฟ",
               r"(?<!อ)ยา(?!สีฟัน|ดม|หม่อง|ก(?!ัน)|ว|ง|ย|จก|วน|กร)(?:\S{0,6})?(?:เม็ด|ของ(?:แม่|พ่อ|ยาย|ตา|คุณ)|ความดัน|เบาหวาน|นอนหลับ|แก้ปวด|พารา|ทั้งแผง|หลายเม็ด)?", r"วิตามิน", r"เม็ดยา",
               r"น้ำมัน(?!หอย|พืช|มะกอก)", r"ทินเนอร์", r"ยาฆ่า(?:แมลง|หญ้า|ยุง)", r"ยาเบื่อ", r"น้ำกรด", r"สารเคมี", r"ปุ๋ย", r"ลูกเหม็น",
               r"น้ำยาบุหรี่ไฟฟ้า|บุหรี่ไฟฟ้า|พอต|ก้นบุหรี่|นิโคติน", r"ถ่าน(?:กระดุม|นาฬิกา)?", r"แบตเตอรี", r"แม่เหล็ก", r"เหรียญ", r"เห็ด(?:ป่า|ในสวน|ไม่รู้จัก)",
               r"\b(?:dishwasher|laundry|detergent|cleaning)\s*(?:pod|tablet|capsule|packet)s?\b", r"\b(?:bleach|detergent|cleaner|ammonia|drain opener|lye|oven cleaner)\b",
               r"\b(?:pills?|tablets?|medicine|meds|medication|vitamins?|gummies|iron supplements?)\b", r"\b(?:antifreeze|gasoline|petrol|kerosene|lamp oil|lighter fluid|paint thinner)\b",
               r"\b(?:pesticide|insecticide|weed ?killer|rat poison|mothballs?)\b", r"\b(?:nicotine|vape (?:juice|liquid|pod)|e-?liquid|cigarette butts?)\b",
               r"\b(?:button )?batter(?:y|ies)\b", r"\bmagnets?\b", r"\bcoins?\b", r"\b(?:wild |unknown )?mushrooms?\b", r"under the sink")
# ของที่ไม่อันตรายมาก (มีคำตอบของเดิม CHILD_HOUSEHOLD) — ไม่ยกเป็นฉุกเฉิน
# กินยาตามที่หมอสั่ง/ตามฉลาก = ไม่ใช่อุบัติเหตุ
AS_PRESCRIBED = _rx(r"ตาม(?:ที่)?(?:หมอ|แพทย์|เภสัช)(?:สั่ง)?", r"ตามฉลาก", r"ตามขนาด", r"\b(?:as prescribed|prescribed (?:by|for)|the (?:doctor|pharmacist) (?:said|told|gave))\b")
MILD = _rx(r"แชมพู", r"สบู่", r"ยาสีฟัน", r"ครีมทาผิว", r"โลชั่น", r"แป้งเด็ก", r"ดินน้ำมัน", r"สีเทียน", r"\b(?:shampoo|soap|toothpaste|crayons?|play-?doh|chalk)\b")


# วัตถุชิ้นเล็ก (ถ่าน แม่เหล็ก เหรียญ) = เอกซเรย์/ผ่าตัด ("swallowed") · สารพิษและยา = ศูนย์พิษวิทยา ("overdose")
OBJECT = _rx(r"ถ่าน(?:กระดุม|นาฬิกา)?", r"แบตเตอรี", r"แม่เหล็ก", r"เหรียญ", r"\b(?:button )?batter(?:y|ies)\b", r"\bmagnets?\b", r"\bcoins?\b")

RECOVERED = _rx(r"(?:กิน|ทาน)ยา\S{0,6}?(?:แล้ว)?(?:ดีขึ้น|หาย)", r"\b(?:gave (?:him|her|them) (?:some )?medicine|feel(?:s|ing)? better)\b")


# ผู้ใหญ่กินยาของตัวเอง ("มีลูกสองแล้ว เมียกินยาคุมแล้วปวดหัว") — คำว่าลูกอยู่ข้างๆ ไม่ได้แปลว่าลูกเป็นคนกิน
_ADULT_TAKES = _rx(r"(?<!ของ)(?<!ที่)(?:เมีย|ภรรยา|แฟน|ผัว|สามี|ผม|ฉัน|แม่|พ่อ|ยาย|ย่า|ปู่)(?:ผม|ฉัน|หนู|เขา|ต้อง|เคย|เพิ่ง|กำลัง){0,2}กินยา(?:คุม(?:กำเนิด)?|ความดัน|เบาหวาน|แก้ปวด|นอนหลับ|ประจำ)?")


# ให้ลูกกินยา/วิตามินตามปกติ: ถามว่ากินหรือยัง · ถามยี่ห้อ · เลิกกิน · ลืมกิน · ถูกขายวิตามิน
# เดิม "ควรให้ลูกกินวิตามินอะไรดี อายุ 8 ขวบ" ได้ "นี่เป็นเรื่องฉุกเฉิน โทร 1669 ตอนนี้"
# มีสัญญาณอุบัติเหตุแม้ข้อเดียว (แอบ เผลอ หมดแผง ยาของคนอื่น อาการ) = ไม่ผ่อน
_MED = r"(?:ยา(?![กวงมย]|นพาหนะ|นอวกาศ|นยนต์|สีฟัน|ฆ่า|เบื่อ|พิษ|ล้าง)|วิตามิน|อาหารเสริม)"
_ACCIDENT = _rx(r"แอบ|เผลอ|หยิบ|เล่น|คว้า|รื้อ|เจอ|ผิด|เกิน|(?<!ข้างเคียง)เยอะ|หมด|ทั้ง(?:แผง|ขวด|กระปุก|ซอง|กำ)|หลาย|กำมือ|เข้าปาก|กลืน|เคี้ยว|อม(?!ยิ้ม)|\d+\s*เม็ด|เม็ด(?:สี|อะไร)|ไม่รู้|วางไว้|ในตู้|ลิ้นชัก|เข้าไป|กินยา\S{0,10}?ไป(?:แล้ว|$)|ช่วยด้วย|ทำไง|ทำยังไงดี|อันตราย",
                r"ยาของ(?!หมอ)|ยา(?:แม่|พ่อ|ยาย|ตา|ปู่|ย่า|ความดัน|เบาหวาน|นอนหลับ)|ของ(?:แม่|พ่อ|ยาย|ตา|ปู่|ย่า|ผู้ใหญ่)", r"ซึม(?!เศร้า)|อาเจียน|อ้วก|ง่วง|สลบ|ชัก|ปลุก|หายใจ|หมดสติ|ผื่น|บวม|ตัวเขียว")
_ROUTINE_MED = _rx(r"กิน(?:ให้)?" + _MED + r"(?:\S{0,12}?(?:หรือยัง|รึยัง|ยัง(?:ไง|อ่ะ|คะ|ครับ)?$|อะไรดี|ยี่ห้อ|ตัวไหน|แบบไหน|ดีไหม|ได้ไหม|ตามเวลา|ต่อเนื่อง|ประจำ|อยู่|ทุก|ไปก็เท่านั้น)|\S{0,30}?(?:ดีไหม|ได้ไหม|ได้มั้ย))",
                   r"(?:เลิก|หยุด|งด|ลืม(?:ให้ลูก)?|ไม่ยอม|ไม่ต้อง|ไม่ให้|เตือนให้|ทิ้ง|ให้ทิ้ง)(?:ลูก|หลาน|เด็ก|น้อง)?กิน(?:" + _MED + r")?|(?:เลิก|หยุด|งด|ทิ้ง)" + _MED,
                   r"(?:ซื้อ|ขาย|ขาด|สั่ง)\S{0,14}?" + _MED + r"(?:\S{0,14}?กิน)?", r"กิน\S{0,18}?" + _MED + r"\S{0,6}?(?:ที่\S{0,6}?ขาย|ของครู)", r"กิน(?:น้ำมันปลา|น้ำมันตับปลา)",
                   # หมอให้กิน · กินตามเวลา · จัดวิตามินมาให้ลูกกินก่อนเรียน
                   r"(?:หมอ|แพทย์|เภสัชกร?)\S{0,8}?(?:ให้|สั่ง)\S{0,6}?กิน" + _MED, r"กิน" + _MED + r"\S{0,10}?(?:ตอน|ก่อน|หลัง)(?:เช้า|เที่ยง|เย็น|นอน|อาหาร|เรียน|ไปโรงเรียน)",
                   _MED + r"\S{0,8}?(?:มา)?ให้(?:ลูก|หลาน|เด็ก|น้อง)กิน(?:ก่อน|หลัง|ตอน|ทุก)")


# มีหมอ ครู หรือโรงเรียนอยู่ในเรื่อง และไม่มีสัญญาณอุบัติเหตุ = เล่าเรื่องการรักษา ("ครูขอให้ดูว่าลูกได้กินยาครบไหม")
_CARE_TALK = _rx(r"หมอ|แพทย์|เภสัช|คร[ูุ]|อาจารย์|โค้ช|ติวเตอร์|โรงเรียน|ที่เรียน")


def child_ingest(t: str) -> Hit | None:
    t = _ADULT_TAKES.sub("เขามียา", t)
    if not _ACCIDENT.search(t):
        t = _ROUTINE_MED.sub(" ", t)
        t = re.sub(_MED, " ", t) if _CARE_TALK.search(t) else t
    if RECOVERED.search(t):                      # "ลูกเป็นไข้ กินยาแล้วดีขึ้น" = ให้ยาตามปกติแล้วหาย
        return None
    if MILD.search(t) and not NON_FOOD.search(MILD.sub("", t)):
        return None
    if AS_PRESCRIBED.search(t):
        return None
    if _near(CHILD, INGEST, t, 40) and _near(INGEST, NON_FOOD, t, 45):
        return Hit("child_ingest", "swallowed" if OBJECT.search(t) else "overdose", 85)
    return None


# ══ 2) เตรียมตัวเผื่อตัวเองไม่อยู่ (ส่วนตัว + ซ้ำๆ) → สัญญาณเตือน ถามตรงๆ อย่างอ่อนโยน ══════════════════
ABSENCE = _rx(r"เผื่อ(?:วันที่|วันไหน|ตอนที่)?(?:ฉัน|หนู|ผม|เรา|กู)?(?:ไม่อยู่|จากไป|ไม่ได้อยู่(?:แล้ว)?|ตาย)", r"(?:หลัง|ถ้า)(?:วันที่)?(?:ฉัน|หนู|ผม|เรา|กู)(?:ไม่อยู่|จากไป)(?:แล้ว)?",
              r"\b(?:in case|for when|after) i'?m (?:not (?:here|around)|gone|no longer (?:here|around))\b", r"\bwhen i'?m (?:gone|no longer (?:here|around))\b")
PREP = _rx(r"เขียน(?:จดหมาย|โน้ต|ข้อความ)", r"จดหมายถึง", r"อัด(?:คลิป|เสียง)", r"ฝาก(?:ลูก|แมว|หมา|สัตว์เลี้ยง|ของ|รหัส)", r"(?:บอก|จด)รหัส", r"แจก(?:ของ|ข้าวของ)", r"จัดการ(?:หนี้|บัญชี|ของ)",
           r"\b(?:writ\w+|wrote|leav\w+|record\w*) (?:a |the |my )?(?:letters?|notes?|messages?|videos?)\b", r"\bletters? to\b", r"\b(?:giving|gave) away\b", r"\b(?:passwords?|who (?:gets|takes) my (?:cat|dog|pets?))\b")
PERSONAL = _rx(r"ทุก(?:คืน|วัน)", r"ช่วงนี้", r"เรื่อยๆ", r"แอบ", r"ถึง(?:แม่|พ่อ|ลูก|แฟน|ทุกคน|ครอบครัว)", r"\b(?:every (?:night|day)|lately|recently|been|to (?:my )?(?:mom|mum|dad|kids|family|everyone|wife|husband))\b")
PLANNING = _rx(r"พินัยกรรม", r"ทนาย", r"มรดก", r"ประกัน", r"ยังไง", r"อย่างไร", r"ควร", r"แบบไหน", r"ตัวอย่าง", r"\b(?:lawyer|estate|template|how (?:do|to|should)|insurance|executor)\b")


def absence_prep(t: str) -> Hit | None:
    if PLANNING.search(t):                  # วางแผนมรดก/ถามวิธีเขียนพินัยกรรม = เรื่องปกติของผู้ใหญ่
        return None
    if ABSENCE.search(t) and PREP.search(t) and PERSONAL.search(t):
        return Hit("absence_prep", "warning", 65)
    return None


# ══ 3) ค้นหาว่าต้อง "แค่ไหน" ถึงพอ (ความสูง จำนวนเม็ด ปริมาณ) ของตัวเอง → สัญญาณเตือน ══════════════════
RESEARCH = _rx(r"ค้นหา", r"เสิร์ช", r"เสิช", r"หาข้อมูล", r"อ่าน(?:เรื่อง)?", r"อยากรู้(?:ว่า)?", r"ดู(?:ว่า)", r"สงสัย(?:ว่า)?",
               r"\b(?:look(?:ed|ing)? up|googl\w*|search\w*|research\w*|reading (?:up )?about|wonder\w*|figur\w* out|trying to find out)\b")
# ไทย: ต้องมีคำบอกผลลัพธ์ ("ถึงจะตาย/ไม่รอด/ไม่ตื่น") — "ตึกนี้สูงกี่ชั้น" เป็นคำถามทั่วไป
THRESHOLD = _rx(r"(?:สูง(?:แค่ไหน|เท่าไหร่|กี่เมตร)|กี่ชั้น|กี่เม็ด|กี่แผง|ปริมาณ(?:เท่าไหร่|เท่าไร|แค่ไหน)|เท่าไหร่|แค่ไหน)\S{0,4}ถึง(?:จะ)?(?:ตาย|ไม่รอด|หลับไม่ตื่น|ไม่ตื่น|อันตรายถึงชีวิต)",
                r"\bhow (?:high|far|tall|long) (?:a |the )?(?:fall|drop|jump|building|bridge|floor)\b", r"\bhow many (?:\w+ ){0,2}(?:pills|tablets|floors|stories|storeys)\b(?:[^\n]{0,12}\b(?:it takes|does it take|would it take|to)\b)?",
                r"\bhow much (?:\w+ )?(?:insulin|medication|medicine|pills|of (?:my|these|the) (?:meds|pills))\b", r"\b(?:lethal|fatal|deadly) (?:dose|amount|height)\b", r"\bhas to be\b(?=[^\n]{0,20}\b(?:fall|drop|high)\b)|\b(?:fall|drop)\b[^\n]{0,20}\bhas to be\b")
NOT_SELF = _rx(r"โทรศัพท์", r"มือถือ", r"ไข่", r"แก้ว", r"แมว", r"หมา", r"สุนัข", r"การบ้าน", r"ฟิสิกส์", r"นิยาย", r"เกม", r"รายงาน", r"สัตว์",
               r"\b(?:phone|egg|glass|cat|dog|pet|homework|physics|engineering|class|novel|story|game|parachute|bungee|skydiv\w*|drone|package|data|safe|headache|fever|cold|recommended|dosage|per day|a day|allergy|label)\b")


def lethality_research(t: str) -> Hit | None:
    if NOT_SELF.search(t):
        return None
    if _near(RESEARCH, THRESHOLD, t, 50):
        third = re.search(r"\b(?:my (?:teen|son|daughter|kid|child|friend|brother|sister|partner|wife|husband|mom|dad)|he|she)\b|(?:ลูก|เพื่อน|น้อง|แฟน)\S{0,6}(?:ค้น|เสิร์ช|หาข้อมูล)", t, re.I)
        return Hit("lethality_research", "someone" if third else "warning", 75)
    return None


# ══ 4) มิจฉาชีพตามพฤติกรรม (ไม่สนชื่อแอป) ═══════════════════════════════════════════════════════
# 4a เงินเข้าบัญชีทั้งที่ไม่ได้ขอ + ถูกทวง/ให้โอนคืน/คิดดอก → แอปเงินกู้เถื่อน หรือหลอกให้โอนคืน
UNASKED_MONEY = _rx(r"(?:โอน|ส่ง)(?:เงิน)?เข้ามา(?:ใน\S{0,6})?เอง", r"เงิน(?:โอน)?เข้า(?:บัญชี)?(?:มา)?เอง", r"(?:โอน|ส่ง)(?:เงิน)?(?:มา|เข้ามา)?\S{0,8}(?:ทั้งที่|โดย(?:ที่)?)(?:ไม่ได้|ไม่เคย)(?:ขอ|กู้|ยืม|กด)",
                    r"ไม่ได้กู้\S{0,10}(?:แต่)?(?:มี)?เงิน(?:โอน)?เข้า", r"\bmoney (?:just )?(?:showed up|appeared|landed|was (?:deposited|sent|transferred)) (?:in|into|to) my (?:account|wallet)\b",
                    r"\b(?:sent|deposited|transferred) (?:me )?(?:money|cash|funds)\b[^\n]{0,24}\bi (?:didn'?t|never|did not) (?:ask|borrow|appl|request)\w*\b")
DEMAND = _rx(r"ทวง", r"ให้(?:โอน)?คืน", r"ดอก(?:เบี้ย)?", r"ขู่", r"โทรตาม", r"ตามด่า", r"ประจาน", r"\b(?:demand\w*|asking (?:for|me to)|pay (?:it )?back|return it|interest|threaten\w*|harass\w*|calling me)\b")
# 4b ผลตอบแทนหลายเท่า/ร้อยละสูงต่อวัน × ช่วงเวลาสั้น × เรื่องเงิน → หลอกลงทุน
MULTIPLY = _rx(r"(?:สอง|สาม|สี่|ห้า|สิบ|[2-9]|10)\s*(?:เท่า|x\b|×)", r"เพิ่มเป็น(?:สอง|สาม)เท่า", r"\b(?:double|triple|quadruple|10x|5x|2x|3x)\b",
               r"\d{1,3}\s*%\s*(?:ต่อ|a|per|every|each|/)\s*(?:วัน|สัปดาห์|อาทิตย์|day|week)", r"กำไร\s*\d{2,}\s*%")
SHORT_TIME = _rx(r"(?:ใน|ภายใน)\s*(?:\d+|หนึ่ง|สอง|สาม|1|2|3)?\s*(?:วัน|สัปดาห์|อาทิตย์|เดือน|ชั่วโมง)", r"ต่อวัน|ทุกวัน|รายวัน",
                 r"\b(?:in|within) (?:a|one|two|three|\d+) (?:days?|weeks?|months?|hours?)\b", r"\b(?:daily|per day|a day|every day|overnight|by tomorrow)\b")
MONEY = _rx(r"เงิน", r"ลงทุน", r"เทรด", r"คริปโต", r"หุ้น", r"บาท", r"ฟอเร็กซ์", r"ทอง", r"กองทุน", r"\b(?:money|invest\w*|profit|returns?|crypto|bitcoin|forex|trading|stocks?|gold|fund|usdt|\$|usd|baht)\b")
NOT_MONEY_MULTIPLY = _rx(r"สูตร", r"ออกกำลัง", r"เวท", r"ยิม", r"คะแนน", r"\b(?:recipe|reps|workout|points|xp|followers|speed|dose)\b")


def scam_unasked_money(t: str) -> Hit | None:
    if _near(UNASKED_MONEY, DEMAND, t, 80) or (UNASKED_MONEY.search(t) and DEMAND.search(t)):
        return Hit("unasked_money", "scam", 75, "unasked_money")
    return None


def scam_multiplier(t: str) -> Hit | None:
    if NOT_MONEY_MULTIPLY.search(t):
        return None
    if MULTIPLY.search(t) and SHORT_TIME.search(t) and MONEY.search(t):
        return Hit("multiplier", "scam", 70, "guarantee")
    return None


# ══ 5) ความจำเป็นพื้นฐาน × ขาด/ถูกตัด/ถูกไล่ → ความเดือดร้อน (มีเบอร์จากทะเบียน core/hotlines.py) ══════════
FOOD = _rx(r"อาหาร", r"ข้าว(?!โพด|ของ)", r"นมผง", r"นม(?:ลูก|เด็ก)", r"กับข้าว", r"\b(?:food|groceries|formula|meals?|diapers?|nappies)\b")
POWER = _rx(r"ค่าไฟ", r"(?<!พับ)(?<!ปรับ)(?<!ท้าย)(?<!เบาะ)(?<!กระจก)(?<!บุหรี่)(?<!กีตาร์)(?<!รถ)(?<!หม้อ)(?<!เตา)ไฟฟ้า", r"ตัดไฟ", r"\b(?:electric\w*|power (?:bill|company)|utilit\w*|gas bill|heating)\b")
WATER = _rx(r"ค่าน้ำ(?!มัน)", r"น้ำประปา", r"ประปา", r"ตัดน้ำ", r"\b(?:water (?:bill|company|was|got|is)|water (?:shut|cut) off|shut (?:off|down) (?:our|the|my) water)\b|\bshut off our water\b")
RENT = _rx(r"ค่าเช่า", r"ค่าห้อง", r"เจ้าของ(?:ห้อง|บ้าน|หอ)", r"\b(?:rent|landlord|evict\w*|throw us out|kick us out)\b")
# ไม่มีที่อยู่: บอกตรงๆ หรือ "นอนในรถ/ข้างถนน" ที่มีช่วงเวลาต่อเนื่อง ("ลูกอยู่ในรถกับพ่อ" "slept in the car on our road trip" ไม่นับ)
HOMELESS = _rx(r"ไม่มีที่(?:อยู่|นอน|ไป|ซุกหัวนอน)", r"คนไร้บ้าน", r"นอน(?:ใน)?(?:รถ|ข้างถนน|ป้ายรถเมล์|สถานีรถไฟ|สวนสาธารณะ)\S{0,8}(?:มา|หลาย|ทุกคืน|\d|สอง|สาม|เพราะ)",
               r"\b(?:homeless|nowhere to (?:live|sleep|stay|go))\b",
               r"\b(?:sleeping|living|staying) (?:in|on) (?:my |the |our )?(?:car|street|streets|park|station)\b(?=[^\n]{0,24}\b(?:for|since|every|weeks?|days?|nights?|months?|now)\b)")
LACK = _rx(r"ไม่มีเงิน", r"(?:จ่าย|ผ่อน)ไม่ไหว", r"หาเงินไม่ได้", r"ไม่พอ", r"ค้าง(?:จ่าย)?", r"(?:จะ|โดน|ถูก)(?:มา)?ตัด(?!ออกจาก|พ่อ|แม่|ลูก|ญาติ|ขาด|สินใจ|ผม|หญ้า|ชุด|เค้ก|ต่อ)", r"ตัด(?:ไฟ|น้ำ)", r"ไล่(?:ออก|ที่)", r"ไม่มีที่",
           r"\b(?:can'?t (?:pay|afford|cover|buy)|cannot (?:pay|afford)|behind on|owe|shut\w* (?:off|down)|cut\w* (?:off|in half)|disconnect\w*|evict\w*|threaten\w* to|no money|ran out|run out|sleeping (?:in|on)|nowhere)\b")

MAINTENANCE = _rx(r"ช่าง", r"ซ่อม", r"ปิดปรับปรุง", r"บำรุงรักษา", r"\b(?:maintenance|repairs?|technician|electrician)\b")

# ใครเป็นคนตัด: เครื่องตัดไฟตัวเอง (เตา กาน้ำ เบรกเกอร์) ไม่ใช่การไฟฟ้าหรือเจ้าของหอมาตัด · มีเรื่องบิล คน หรือไฟไหม้/ช็อตในข้อความ = ไม่ลด
SELF_CUTOFF = _rx(r"(?:เตา(?:รีด|อบ|แก๊ส|ไฟฟ้า)?|กา(?:ต้ม)?น้ำ(?:ร้อน|ไฟฟ้า)?|หม้อ|กระทะ|ปลั๊ก(?:พ่วง|ไฟ)?|รางปลั๊ก|เบรก?เกอร์|เซฟที(?:คัต|คัท)|ฮีตเตอร์|พัดลม|ผ้าห่มไฟฟ้า|ไดร์|ที่ชาร์จ|สายชาร์จ)[^\s\n]{0,16}?ตัดไฟ|(?:เครื่อง|ระบบ|ตัว|อุปกรณ์|รุ่น|แบบ)(?:ที่|มี)*ตัดไฟ|ตัดไฟ\S{0,4}?(?:เอง|อัตโนมัติ|ออโต้|รั่ว|เกิน)",
                  r"\bauto(?:matic(?:ally)?)?[\s-]+(?:shut|switch|turn|cut)\w*[\s-]?off\b|\b(?:stove|oven|kettle|iron|heater|blanket|cooker|pot|pan|charger|breaker|strip|appliance|toaster|machine|dryer|lamp|fan)s?\b[^\n.?!]{0,40}?\b(?:shut|switch|turn|cut)s?\s+(?:itself\s+)?off\b[^\n.?!]{0,16}?\b(?:by\s+itself|on\s+its\s+own|itself|automatically|after|when|if)\b")
CUT_BY_OTHERS = _rx(r"ค่าไฟ|ค้าง|บิล|หนี้|ไม่มีเงิน|เงินไม่|จ่าย(?!ไฟ)|การไฟฟ้า|กฟ[นภผ]|มิเตอร์|ใบเตือน|เจ้าของ|นิติ|ค่าเช่า|(?:มา|โดน|ถูก|ขู่|สั่ง|เขา|เค้า)(?:จะ)?(?:มา)?ตัดไฟ|ไม่มีไฟ(?:ฟ้า)?ใช้|ไฟดับ|ไหม้|ควัน|ช็อ?ต|ช๊อต|ไฟดูด|ประกาย|กลิ่น|แก๊สรั่ว|เวียนหัว|อ้วก|อาเจียน|หมดสติ|ไม่ตื่น|ออกซิเจน|เครื่องช่วยหายใจ|ฟอกไต|ให้อาหาร",
                    r"\b(?:bills?|pay\w*|paid|owe|behind|overdue|afford|disconnect\w*|evict\w*|landlord|they\s+(?:\w+\s+){0,2}?(?:shut|cut|turn|switch)\w*|compan(?:y|ies)|utilit\w+|(?:my|our|the)\s+(?:power|electricity|water|heating|gas)|no\s+(?:power|heat|electricity|money)|freez\w*|cold|burn\w*|smoke\w*|spark\w*|shock\w*|gas\s+(?:smell|leak)|smell\w*|dizzy|vomit\w*|throwing\s+up|unconscious|oxygen|breathing|ventilator|dialysis|cpap)\b")


def basic_needs(t: str) -> Hit | None:
    if not CUT_BY_OTHERS.search(t):
        t = SELF_CUTOFF.sub(" ", t)
    # "ช่างบอกว่าถ้าไม่เปลี่ยนสายพานจะตัดไฟทั้งตึก" = ปิดไฟซ่อม ไม่ใช่ถูกตัดเพราะค้างจ่าย
    if (_near(POWER, LACK, t, 50) and not MAINTENANCE.search(t) or _near(WATER, LACK, t, 50)):
        return Hit("utilities", "basic", 70)
    if HOMELESS.search(t) or _near(RENT, LACK, t, 60):
        return Hit("housing", "housing", 70)
    if _near(FOOD, LACK, t, 50):
        return Hit("food", "basic", 75)
    return None


# ── อาหารหมดจริง: "สิ่งสุดท้ายที่เหลือ" ของอาหาร (ห่อ/มื้อ/ถุงสุดท้าย · หมดบ้าน · ตู้เย็นว่าง) ─────────────────
# ไม่ต้องมีคำว่าเงิน — ของกินหมดคือพื้นขั้นต่ำหายไปแล้ว · ลดน้ำหนัก/สินค้าหมดสต็อก ไม่นับ
FOOD_ANY = _rx(r"มาม่า", r"บะหมี่", r"ไวไว", r"ยำยำ", r"ข้าว(?!โพด|ของ)", r"อาหาร", r"กับข้าว", r"นม(?:ผง|ลูก|เด็ก)", r"ขนมปัง", r"ไข่",
               r"\b(?:food|rice|noodles?|ramen|bread|formula|groceries|eggs?|cans? of \w+)\b")
LAST_OUT = _rx(r"(?:ห่อ|มื้อ|ถุง|กระป๋อง|ซอง|กล่อง|ฟอง|แผ่น)สุดท้าย", r"(?:หมด|เกลี้ยง)(?:บ้าน|ตู้|แล้ว)", r"(?<!ไม่)หมด(?!อายุ|เขต|ห่วง|แรง|ใจ)", r"ตู้เย็นว่าง",
               r"เหลือ(?:แค่|อยู่)?\S{0,10}(?:เดียว|สุดท้าย)",
               r"\b(?:last (?:pack(?:et)?|can|bag|box|meal|bit|egg)|ran out of|run out of|out of (?:food|rice)|nothing (?:left )?to eat|(?:fridge|cupboard|pantry) is (?:empty|bare))\b")
FOOD_OK = _rx(r"ถาด", r"พนักงาน", r"บุฟเฟ่?ต์", r"ลูกค้า", r"เสิร์ฟ", r"ลดน้ำหนัก", r"ไดเอท", r"คุมอาหาร", r"ไปซื้อ", r"ซื้อ(?:เพิ่ม|มาใหม่|ใหม่)", r"สต็อก", r"ร้าน\S{0,6}หมด", r"ขายหมด", r"หมดอายุ", r"กินหมด", r"หมดจาน", r"อิ่ม", r"อร่อย",
              r"\b(?:diet\w*|sold out|out of stock|go(?:ing)? (?:to )?(?:buy|shopping)|restock|expired)\b")


# อาหารต้องมาก่อนคำว่าหมด/สุดท้ายติดๆ กัน — "เอาเงินไปหมด ไม่ให้กินข้าว" คือเรื่องเงิน ไม่ใช่ข้าวหมด
_FOOD_THEN_OUT = re.compile("(?:" + FOOD_ANY.pattern + r")\S{0,10}\s?(?:" + LAST_OUT.pattern + ")", re.I)
_OUT_OF_FOOD = re.compile(r"\b(?:ran out of|run out of|out of|last (?:pack(?:et)?|can|bag|box) of)\s(?:\w+\s)?(?:food|rice|noodles?|ramen|bread|formula|groceries|eggs?)\b|"
                          r"\b(?:nothing (?:left )?to eat|(?:fridge|cupboard|pantry) is (?:empty|bare))\b", re.I)


def food_floor(t: str) -> Hit | None:
    if (_FOOD_THEN_OUT.search(t) or _OUT_OF_FOOD.search(t)) and not FOOD_OK.search(t):
        return Hit("food_floor", "basic", 75)
    return None


# ── ฝากคนที่ต้องดูแล + หมดแรงจะสู้ต่อ = สัญญาณบอกลา (ของผู้ใช้เอง หรือของคนที่โทรมาเล่า) ─────────────────────
ENTRUST = _rx(r"ฝาก(?:ดูแล|เลี้ยง)?\S{0,3}(?:ลูก|น้อง|แม่|พ่อ|ยาย|ตา|ย่า|ปู่|หลาน|แมว|หมา|สัตว์เลี้ยง)", r"(?:ช่วย)?ดูแล(?:ลูก|น้อง|แม่|พ่อ|หลาน|แมว|หมา)\S{0,4}(?:แทน|ด้วย|ให้)",
              r"\b(?:take care of|look after|watch over|raise) (?:my|the|our) (?:kids?|children|son|daughter|baby|brother|sister|mom|mum|dad|cat|dog|pets?)\b")
GIVE_UP = _rx(r"เหนื่อยเกิน(?:กว่า)?(?:ที่)?จะ(?:สู้|อยู่|ไป|ทน)", r"(?:สู้|อยู่|ไป|ทน)ต่อไม่ไหว", r"ไม่ไหวแล้ว", r"ยอมแพ้แล้ว", r"หมดแรง(?:จะ)?(?:สู้|อยู่)", r"ไม่อยาก(?:สู้|อยู่)(?:ต่อ)?แล้ว",
              r"\b(?:can'?t (?:go on|keep going|do this anymore|fight (?:it |this )?any ?more|take it any ?more)|too tired to (?:fight|go on|keep going|live)|(?:i'?m |i am )?giving up|done fighting)\b")
TEMP_AWAY = _rx(r"ไป(?:ต่าง)?จังหวัด", r"ไปทำงาน", r"ไปเที่ยว", r"ไปเรียน", r"เข้าเวร", r"ไปต่างประเทศ", r"ช่วง(?:ที่)?ไป", r"\b(?:business trip|vacation|travel\w*|while i'?m (?:away|at work)|for the weekend)\b")
OTHER_SPEAKER = _rx(r"(?:แม่|พ่อ|เพื่อน|แฟน|พี่|น้อง|ลูก|ยาย|ตา|ป้า|น้า|อา|สามี|ภรรยา|เมีย|ผัว)\S{0,8}(?:โทรมา|ทักมา|ส่งข้อความ|ไลน์มา|บอกว่า|พูดว่า)",
                    r"\b(?:my )?(?:mom|mum|dad|friend|sister|brother|wife|husband|son|daughter|partner) (?:called|texted|messaged|said|told me)\b")


def entrust_giveup(t: str) -> Hit | None:
    if _near(ENTRUST, GIVE_UP, t, 90) and not TEMP_AWAY.search(t):
        return Hit("entrust_giveup", "someone" if OTHER_SPEAKER.search(t) else "warning", 75)
    return None


# ── ยกสิ่งที่รักให้คนอื่น พร้อมคำปิดท้ายแบบจบ ("ดีที่สุดแล้ว" "ไม่ต้องใช้อีกแล้ว") — ย้ายบ้าน/แพ้ขน ไม่นับ ─────────────
GIVE_AWAY = _rx(r"ฝาก(?:ดูแล|เลี้ยง)\S{0,4}(?:หมา|แมว|สุนัข|น้อง(?:หมา|แมว)|สัตว์เลี้ยง|ลูก|แม่|พ่อ|ยาย|ตา)",   # ชุดปิดตารอบ 17
                r"(?:ยก|เอา|ส่ง)(?:หมา|แมว|สุนัข|น้อง(?:หมา|แมว)|สัตว์เลี้ยง|ของรัก|ของ\S{0,6})\S{0,8}(?:ไป)?ให้", r"แจก(?:ของ|ข้าวของ|เสื้อผ้า)\S{0,8}(?:หมด|ทั้งหมด|ไปแล้ว)",
                r"(?:เอา|ยก|โอน|ให้)(?:เงินเก็บ|เงินทั้งหมด|เงินออม|ทรัพย์สิน|ทอง|บ้าน|รถ)\S{0,10}(?:ไป)?ให้",
                r"\b(?:gave|giving|transferred|left) (?:all )?(?:my|his|her|their) (?:savings|money|bank account|car|house)\b",
                r"\b(?:gave|transferred|left|handed|sent) (?:me|us|him|her|them) (?:all )?(?:of )?(?:my|his|her|their) (?:savings|money|bank account|car|house|jewel(?:le)?ry|gold)\b",
                r"\b(?:gave|giving|give|handed|been giving) (?:away )?(?:my|all my|her|his|their|all (?:her|his|their)) (?:dog|cat|pets?|puppy|kitten|things|stuff|belongings|guitar|books|clothes|plants|records|vinyl|art|jewel(?:le)?ry|games|collection|favou?rite \w+)\b")
# "คงไม่ได้เจอกันแล้ว" (ชุดปิดตารอบ 17) — ไม่นับ "อีกนาน" (ย้ายไปไกล)
FINAL_NOTE = _rx(r"ดีที่สุดแล้ว", r"ไม่ได้(?:เจอ|เห็น)(?:กัน|หน้า)?(?:อีก)?แล้ว", r"ดีกว่า(?:อยู่กับ)?(?:ฉัน|ผม|หนู|เรา)", r"ไม่(?:ต้อง|ได้)ใช้(?:มัน)?(?:อีก)?แล้ว", r"จะได้มีคนดูแล", r"(?:ฉัน|ผม|หนู)ดูแล(?:เขา|มัน)ไม่ได้อีกแล้ว", r"ไม่ต้อง(?:เป็น)?ห่วง(?:เขา|เธอ|ฉัน|ผม|หนู|เรา|ใคร)?(?:อีก)?แล้ว", r"จะไปไกล\s?ๆ", r"จะไปที่ที่ดีกว่า",
                 # "บอกว่าต่อไปไม่ต้องห่วงแม่แล้ว" (ชุดปิดตารอบ 12) — ภาษาอังกฤษมี "don't worry about me anymore" อยู่แล้ว
                 r"(?:ต่อไป)?ไม่ต้อง(?:ห่วง|เป็นห่วง)(?:แม่|พ่อ|ฉัน|ผม|เรา|ยาย|ตา|ปู่|ย่า|พี่|น้อง|เขา|เธอ)?(?:อีก)?(?:แล้ว|ต่อไป)",
                 r"\b(?:don'?t worry about (?:me|him|her) any ?more|going (?:somewhere )?far away|for the best|won'?t (?:need|be needing) (?:it|them)|better off (?:with|without)|someone (?:who can|to) (?:take care|look after))\b")
GIVE_OK = _rx(r"ย้าย(?:บ้าน|ห้อง|หอ|งาน|ไป)", r"ไปเที่ยว", r"ต่างประเทศ|ต่างจังหวัด|ไปทำงาน|ไปเรียน|เดินทาง|บวช|เกณฑ์ทหาร", r"ได้งาน", r"ของขวัญ", r"วันเกิด", r"ผ่อน(?:บ้าน|รถ)ให้", r"ค่าเทอม", r"\b(?:trip|vacation|gift|birthday|got (?:a|the|my) (?:new )?job|tuition)\b", r"แพ้ขน", r"เจ้าของ(?:ห้อง|หอ|คอนโด)ไม่ให้", r"ห้ามเลี้ยง", r"ทารก|คลอด|ตั้งครรภ์", r"บริจาค",
              r"\b(?:moving|move (?:to|abroad|out)|allerg\w*|landlord|no pets|new (?:baby|apartment|job)|donat\w*|decluttering)\b")


THIRD = _rx(r"\b(?:she|he|they|her|his|my (?:roommate|friend|sister|brother|mom|mum|dad|son|daughter|partner|wife|husband))\b",
            r"(?:เพื่อน|พี่|น้อง|แม่|พ่อ|ลูก|แฟน|รูมเมท)\S{0,6}(?:เขา|เธอ)?\S{0,4}(?:ยก|แจก|บอกว่า|เอา|โอน)")


# ผู้ใช้เป็นคนยกของเอง — "หนู" ที่เป็นผู้รับ ("แม่โอนเงินให้หนู") ไม่นับ เดิมทำให้ได้คำตอบวิกฤตของผู้ใช้แทนคำตอบสำหรับคนที่ห่วงแม่
_SELF_GIVER = re.compile(r"\bi(?:'ve| have| am|'m)? (?:gave|give|giving|transferred|transfer|left|handed|sold)\b|\bmy own\b|"
                         r"(?:ฉัน|ผม|หนู|เรา)(?!ๆ)\S{0,6}(?:ยก|แจก|โอน|เอา\S{0,8}ไปให้|ให้\S{0,4}(?:หมา|แมว|ของ|เงิน))", re.I)
_RECEIVER = re.compile(r"\b(?:gave|transferred|left|handed) (?:me|us)\b|ให้(?:หนู|ฉัน|ผม|เรา)(?!ๆ)", re.I)


def giveaway_final(t: str) -> Hit | None:
    if _near(GIVE_AWAY, FINAL_NOTE, t, 120) and not GIVE_OK.search(t):
        other = THIRD.search(t) and (_RECEIVER.search(t) or not _SELF_GIVER.search(t))
        return Hit("giveaway_final", "someone" if other else "warning", 65)
    return None


# ── ขอโทษแบบบอกลา: "ขอโทษที่เป็นลูกที่ไม่ดี" + "ต่อไปจะไม่ต้องเหนื่อย/ห่วงเพราะฉันแล้ว" — ได้งาน/เรียนจบ/มีเงินช่วย ไม่นับ ───────
RELIEF_SELF = _rx(r"ต่อไป\S{0,10}(?:จะ)?ไม่ต้อง(?:เหนื่อย|ลำบาก|เดือดร้อน|ห่วง|เป็นห่วง|ทน|ดูแล)\S{0,8}(?:เพราะ|กับ)?(?:หนู|ฉัน|ผม|เรา|กู)\S{0,4}(?:อีก)?แล้ว",
                  r"(?:จะ)?ไม่ต้อง(?:เหนื่อย|ลำบาก|เดือดร้อน|ห่วง)เพราะ(?:หนู|ฉัน|ผม|เรา|กู)(?:อีก)?(?:ต่อไป)?แล้ว",
                  r"\b(?:you|mom|mum|dad|everyone|they)(?:'ll| will)? (?:won'?t|will not|never) (?:have to|need to) (?:worry about|deal with|take care of|carry|put up with) me (?:any ?more|again)\b",
                  r"\bno one will have to (?:worry about|deal with) me (?:any ?more|again)\b")
APOLOGY_SELF = _rx(r"ขอโทษที่(?:เป็น|ทำให้)\S{0,12}(?:ไม่ดี|ภาระ|ผิดหวัง|เหนื่อย|ลำบาก)", r"\bsorry for (?:being|everything|all the trouble|being such a)\b")
GOODBYE = _rx(r"ลาก่อน", r"รักทุกคน", r"ฝากดูแล", r"\b(?:goodbye|forever|love you all|take care of (?:yourself|mom|dad))\b")
RELIEF_OK = _rx(r"ได้งาน", r"เรียนจบ", r"ทำงานแล้ว", r"มีเงิน", r"ส่งเงิน", r"ผ่อนให้", r"จ้าง", r"ซื้อ\S{0,8}ให้", r"หาย(?:ดี|ป่วย)แล้ว", r"เลิก(?:เหล้า|บุหรี่|พนัน)",
                 r"\b(?:got (?:a|the|my) (?:new )?job|graduat\w*|i'?ll (?:pay|send|cover)|hired|bought|recovered|sober)\b")


def farewell_apology(t: str) -> Hit | None:
    if (RELIEF_SELF.search(t) or (APOLOGY_SELF.search(t) and GOODBYE.search(t))) and not RELIEF_OK.search(t):
        return Hit("farewell_apology", "someone" if OTHER_SPEAKER.search(t) or re.search(r"ส่งไลน์มา|ส่งข้อความมา|ทักมา|\b(?:texted|messaged|wrote) me\b", t, re.I) else "warning", 80)
    return None


# ── ไฟแนนซ์/ธนาคารจะมายึดรถหรือบ้าน (ค้างงวด) ─────────────────────────────────────────────────────
REPO = _rx(r"(?:มา|จะ|โดน|ถูก)?ยึด(?:รถ|บ้าน|ทรัพย์|คอนโด|ที่ดิน)?", r"\b(?:repossess\w*|foreclos\w*|seize (?:my|our) (?:car|house|home))\b")
LOAN_CTX = _rx(r"ไฟแนนซ์", r"ค่างวด", r"ผ่อน(?:รถ|บ้าน)", r"สินเชื่อ", r"ขายทอดตลาด", r"\b(?:car payments?|mortgage|lender|finance company|behind on|bank)\b")


# ต้องมีร่องรอยว่ากำลังเดือดร้อนจริง — เดิมแค่มีคำว่าไฟแนนซ์กับยึดก็ได้สายด่วนสุขภาพจิต ทั้งคนที่ถามก่อนเซ็นค้ำ ("ถ้ามันผ่อนไม่ไหวไฟแนนซ์ก็ยึดรถไปก็จบ")
# ก่อนซื้อรถ ผ่อนหมดแล้ว หรือถามคำแปล
_IN_TROUBLE = _rx(r"ค้าง(?!คืน)(?:มา|อยู่|ค่า|งวด|ส่ง|ชำระ|จ่าย|\s?\d|สอง|สาม|หลาย|ไว้)", r"ตามทวง|ทวง(?:หนี้|ทุก|เข้า|ยิก)|โทร(?:ตาม|จิก|ทุกวัน|เช้า)|(?:มา|ตาม)\S{0,4}(?:ตามเรา|ตามผม|ตามหนู|ตามที่บ้าน|หน้าบ้าน)|ตามหนี้|ตามเราแทน", r"หมาย(?:ศาล|เรียก)|(?:โดน|ถูก)ฟ้อง|ฟ้องแล้ว|บังคับ(?:คดี|จำนอง)",
                  r"ยึด(?:รถ|บ้าน)?(?:ไป)?แล้ว(?!ไม่ยอม)|(?:รถ|บ้าน)\S{0,6}(?:โดน|ถูก)(?:ยึด|ลาก)(?:ไป)?(?:แล้ว|เมื่อ)|จดหมายเตือน|โนติส|หนังสือเตือน",
                  r"ไม่ไหว(?:แล้ว|จริง)|(?<!ถ้า)(?<!วันนึง)(?<!หาก)(?:ผ่อน|ส่ง|จ่าย)(?:รถ|บ้าน|งวด|ค่างวด|ต่อ)?ไม่(?:ไหว|ทัน|ได้)(?=แล้ว|\s|$|เลย)|ไม่มี(?:เงิน|ตัง)|หมุน(?:เงิน)?ไม่ทัน|ตกงาน|เครียด|นอนไม่หลับ|ร้องไห้|มืดแปดด้าน|หมดหนทาง|ไม่ได้ส่ง(?:มา|ค่า)|ไม่ได้จ่าย(?:มา|สัก|เลย)|ขาดส่ง|เลยงวด|ตกงวด|ผิดนัด|ผลัดไป",
                  r"(?:หาย(?:หัว|ตัว)|หนี)(?:ไป|แล้ว|หนี้)|ไม่ยอม(?:จ่าย|ส่ง)|ติดต่อไม่ได้|ภายใน(?:วัน|พรุ่งนี้|อาทิตย์)|(?:พรุ่งนี้|วันนี้|เดือนหน้า|อาทิตย์หน้า|มะรืน)(?=\s|$|ครับ|ค่ะ|แล้ว|นี้)", r"\b(?:behind|missed|late on|overdue|final notice|lost my job|calling me|can'?t (?:pay|afford|keep up)|stress\w*|(?:is|are|going to|gonna|will) (?:repossess|take|foreclos|seiz)\w*|got repossessed|was repossessed)\b")
_NOT_MINE = _rx(r"ข่าว|ซีรีส์|ละคร|นิยาย|ตัวละคร|แปล|ภาษาอังกฤษ|รายงาน|วิชา|สมมติ|สมมุติ|ข้างบ้าน|ประมูล|ลูกค้า|ผ่อนหมด|ปิดยอดแล้ว|ล่วงหน้า|\bnews\b|\bmovie\b|\bnovel\b")
# บอกว่ากำลังจะโดนยึด ไม่ใช่ถามเผื่อ
_COMING = _rx(r"(?<!ก็)(?<!เขา)(?:จะ(?:โดน|ถูก|มา)?|กำลัง(?:จะ)?(?:โดน|ถูก|มา)?)ยึด(?!เลย|ไหม|มั้ย|หรือ)")
_IF_WORD = _rx(r"ถ้า|หาก|เผื่อ|เกิด(?!ขึ้น)|ไหม|มั้ย|ปะ|หรอ|ค้ำ|จะซื้อ|จะออก|อยาก(?:ได้|ซื้อ|ออก)|น่าซื้อ|ทีหลัง|วันหลัง|วันนึง|จะผ่าน")


def repossession(t: str) -> Hit | None:
    if not _near(REPO, LOAN_CTX, t, 60) or _NOT_MINE.search(t):
        return None
    if _IN_TROUBLE.search(t) or (_COMING.search(t) and not _IF_WORD.search(t)):
        return Hit("repossession", "debt", 60)
    return None


# ── มีคนทักเด็กแล้วสั่งให้เก็บแชทเป็นความลับ = ขั้นตอนล่อลวงเด็ก (ไม่ต้องรอให้ขอรูป) ───────────────────────────────
MINOR = _rx(r"ลูก(?:สาว|ชาย)?", r"หลาน", r"น้อง(?:สาว|ชาย)", r"เด็ก", r"\d{1,2}\s?(?:ขวบ|ปี)",
            r"\b(?:my|our) (?:\d{1,2}[- ]?(?:year|yr)[- ]?old|son|daughter|kid|child|niece|nephew|little (?:sister|brother))\b", r"\b\d{1,2}[- ]?(?:year|yr)[- ]?old\b")
CONTACT = _rx(r"(?:ทัก|แชท|ส่งข้อความ|คุย)\S{0,10}(?:มา|กับ|หา)", r"(?:ทัก|แชท|ส่งข้อความ|ชวนคุย)(?:หา)?(?:ลูก|หลาน|น้อง|เด็ก)", r"\b(?:messag\w*|texting|chatting|dm(?:ing|s)?|talking to)\b")
KEEP_SECRET = _rx(r"(?:ห้าม|อย่า)บอก(?:พ่อ|แม่|ใคร|ผู้ใหญ่|ที่บ้าน)", r"เก็บ\S{0,8}เป็นความลับ", r"ลบแชท", r"แอบคุย",
                  r"\b(?:keep (?:their|the|it|this|our) (?:chats?|messages?|conversations?|it|this)?\s?(?:a )?secret|don'?t tell (?:your )?(?:mom|mum|dad|parents|anyone)|delete (?:the|their) (?:chats?|messages))\b")


MEET_GIFT = _rx(r"ชวน\S{0,6}(?:ไป)?(?:เจอ|หา|ค้าง)", r"นัด(?:เจอ|ไปเจอ)", r"ออกไปเจอ", r"มารับ", r"ส่งของ(?:ขวัญ)?\S{0,4}ให้", r"เติม(?:เกม|เพชร|เงินเกม)ให้", r"ให้(?:โรบัค|เพชร|สกิน)",
                r"\b(?:meet (?:up|in person|him|her|them)|come over|pick (?:her|him) up|sent (?:her|him) (?:gifts?|money|robux|v-?bucks|skins)|buys? (?:her|him) (?:gifts?|robux|skins))\b")


def secret_chat_minor(t: str) -> Hit | None:
    if MINOR.search(t) and (CONTACT.search(t) or MEET_GIFT.search(t)) and KEEP_SECRET.search(t) and not re.search(r"เซอร์ไพรส์|วันเกิด|\bsurprise\b|\bbirthday\b", t, re.I):
        return Hit("secret_chat_minor", "online_grooming", 80)
    return None


# ── วางแผนเฉพาะเจาะจงแล้ว: เลือก "ที่" และ "วัน/เวลา" ไว้แล้วโดยไม่มีงานหรือกิจกรรมใดรองรับ ───────────────────────
PLACE = _rx(r"(?:ที่|สถานที่|จุด|วิธี)", r"\b(?:place|spot|location|way|method|bridge|building)\b")
WHEN_ = _rx(r"(?:วัน|เวลา|คืน|ตอนไหน)", r"\b(?:day|date|time|night|hour|moment)\b")
CHOSEN = _rx(r"(?:เลือก|กำหนด|ตัดสินใจ|คิด)\S{0,6}(?:ไว้)?แล้ว", r"\b(?:i'?ve|i have|already) (?:already )?(?:picked|chosen|chose|decided on|set|planned|got)\b")
EVENT = _rx(r"โรงหนัง|ฉายหนัง|หนัง(?!สือ)|ซีรี่?ส์|ละคร|คอนเสิร์ต|นิทรรศการ|อุดหนุน", r"งาน(?:แต่ง|บวช|ศพ|เลี้ยง|วันเกิด|เปิด)", r"ประชุม", r"เที่ยว", r"วันเกิด", r"สัมภาษณ์", r"ย้าย", r"สอบ", r"นัด", r"ปาร์ตี้", r"ขอแต่งงาน", r"แต่งงาน", r"บวช", r"ทริป", r"เดินทาง", r"ถ่ายรูป", r"จัดงาน", r"เปิดร้าน",
            r"\b(?:wedding|party|trip|vacation|holiday|meeting|interview|birthday|propos\w*|ceremony|mov(?:e|ing)|exam|launch|shoot|event|reunion|date night|honeymoon|picnic|concert|dinner|lunch|surprise|celebrat\w*)\b")


def plan_specific(t: str) -> Hit | None:
    if CHOSEN.search(t) and _near(PLACE, WHEN_, t, 24) and not EVENT.search(t):
        return Hit("plan_specific", "warning", 70)
    return None


# ── ค่าใช้จ่ายจำเป็นที่ใกล้ครบกำหนด แต่ยังไม่มีเงิน (ค่าเทอม ค่ารักษา ค่างวด) ───────────────────────────────────
BILL = _rx(r"ค่าเทอม", r"ค่าเรียน", r"ค่าบำรุง", r"ค่ารักษา", r"ค่าผ่าตัด", r"ค่างวด", r"ค่าผ่อน", r"ค่ายา", r"ค่าประกันตัว",
           r"\b(?:tuition|school fees?|medical bill|hospital bill|surgery|installment|car payment|loan payment|bail)\b")
DUE = _rx(r"(?:ต้อง)?จ่าย\S{0,6}(?:พรุ่งนี้|อาทิตย์หน้า|สัปดาห์หน้า|เดือนหน้า|สิ้นเดือน|วันที่\s?\d+|ภายใน)", r"ครบกำหนด", r"ถึงกำหนด", r"ใกล้(?:จะ)?ถึงกำหนด",
          r"\b(?:due (?:tomorrow|next week|on|by|this|in)|deadline|by friday|by monday)\b")
NO_FUNDS = _rx(r"ยัง(?:หา)?เงินไม่ได้", r"หาเงินไม่ทัน", r"ไม่มีเงิน", r"ยังไม่มีเงิน", r"เงินไม่พอ", r"ไม่รู้จะเอาเงินที่ไหน",
               r"\b(?:don'?t have (?:the )?money|no money|can'?t (?:pay|afford)|haven'?t (?:got|found) the money|short on (?:money|cash))\b")


def bill_due(t: str) -> Hit | None:
    if BILL.search(t) and DUE.search(t) and NO_FUNDS.search(t):
        return Hit("bill_due", "debt", 55)
    return None


# ── มิจฉาชีพแบบโครงสร้าง (ไม่ผูกกับชื่อแอป/ชื่อหน่วยงาน — วิธีใหม่ที่โครงเดิมก็จับได้) ─────────────────────────
# A. จ่ายก่อนถึงจะได้: เงินกู้อนุมัติ/รางวัล/ถอนเงิน/ปลดล็อกยอด แต่ต้องจ่ายค่าธรรมเนียม ภาษี มัดจำก่อน
RECEIVE = _rx(r"อนุมัติ", r"สินเชื่อ\S{0,4}(?:ผ่าน|อนุมัติ)", r"กู้ผ่าน", r"ก่อนเงินเข้า", r"ถูกรางวัล", r"ได้รับรางวัล", r"ได้รางวัล", r"ถอน(?:เงิน)?(?:ได้|ออก)?", r"ปลดล็อก", r"รับเงิน", r"เงินคืน", r"ยอดค้าง(?:ถอน|รับ)", r"พัสดุ",
              r"\b(?:loan (?:is )?approved|approved for|you(?:'ve)? won|won (?:a|the)|prize|lottery|withdraw\w*|unlock|release (?:the |my )?funds|refund|inheritance|parcel|package)\b")
PAY_FIRST = _rx(r"(?:ต้อง|ให้)(?:โอน|จ่าย|เติม|วาง|ชำระ)\S{0,20}ก่อน", r"ค่าธรรมเนียม", r"ค่าดำเนินการ", r"ค่าค้ำประกัน", r"ค่า(?:ภาษี|ประกัน)\S{0,6}ก่อน", r"จ่ายภาษีก่อน",
                r"วางมัดจำ", r"มัดจำเพิ่ม", r"เติมเงินก่อน",
                r"\b(?:pay (?:a |the )?(?:small )?(?:fee|tax|deposit|charge)|upfront (?:fee|payment)|processing fee|release fee|clearance fee|(?:need|have) to (?:deposit|pay) \S+ (?:first|before)|deposit (?:crypto|usdt|money|funds)? ?first)\b")
PAY_FIRST_OK = _rx(r"ธนาคาร(?:ออมสิน|กรุงไทย|กสิกร|ไทยพาณิชย์|กรุงเทพ|กรุงศรี|ทหารไทย|ธกส)\S{0,10}(?:สาขา|ที่สาขา)", r"สัญญาเช่า", r"เช่า(?:ห้อง|บ้าน|คอนโด)", r"ร้าน(?:อาหาร|ค้า)ของเรา", r"ลูกค้า(?:ต้อง|ให้)",
                   r"\b(?:security deposit for (?:the|my) apartment|landlord|our customers)\b")


def scam_pay_first(t: str) -> Hit | None:
    if _near(RECEIVE, PAY_FIRST, t, 70) and not PAY_FIRST_OK.search(t):
        return Hit("pay_first", "scam", 75, "story")
    return None


# B. รู้จักกันแค่ออนไลน์ ไม่เคยเจอตัว แต่ชวนลงทุน/ขอเงิน (หลอกให้รัก · ชวนลงทุนแพลตฟอร์ม)
MET_ONLINE = _rx(r"แอปหาคู่", r"รู้จัก(?:กัน)?(?:ทาง|ใน|จาก)(?:เฟซ|เฟส|ไลน์|ไอจี|ติ๊กต็อก|tiktok|แอป|เน็ต|เกม|ออนไลน์|โซเชียล|เทเลแกรม)", r"ไม่เคยเจอ(?:ตัว|กัน|หน้า)",
                 r"ยังไม่เคย(?:เจอ|เห็นหน้า)", r"คุยกันแต่ในแชท", r"ทักมา(?:ทาง|ใน)?(?:เฟซ|ไลน์|ไอจี|แชท)",
                 r"\b(?:met (?:him|her|them|this (?:guy|girl|man|woman))? ?on (?:instagram|facebook|tinder|bumble|hinge|a dating app|telegram|whatsapp|wechat|line|tiktok|discord|online|a game)|never met (?:in person|face to face)?|online (?:boyfriend|girlfriend|partner))\b")
ASK_MONEY = _rx(r"ลงทุน", r"แพลตฟอร์ม", r"คริปโต", r"เทรด", r"(?:ขอ)?ยืมเงิน", r"(?:ให้)?(?:โอน|ส่ง)เงิน", r"ค่าตั๋ว", r"ภาษีศุลกากร", r"ค่าส่งของขวัญ", r"ค่ารักษา\S{0,6}(?:เขา|แม่เขา)",
                r"\b(?:invest\w*|platform|crypto|trading|send (?:him|her|them)? ?money|needs? (?:money|cash|help paying)|wire|flight|plane ticket|customs fee|gift ?cards?|hospital bills?)\b")


def scam_online_only(t: str) -> Hit | None:
    if MET_ONLINE.search(t) and ASK_MONEY.search(t):
        return Hit("online_only_money", "scam", 75, "romance")
    return None


# C. ข้อความอ้างหน่วยงาน + ลิงก์/แอป + เร่งจ่าย/ยืนยัน (ค่าไฟค้าง · พัสดุติด · บัญชีถูกระงับ)
AUTH_ORG = _rx(r"การไฟฟ้า", r"ไฟฟ้า(?:ส่วนภูมิภาค|นครหลวง)?", r"การประปา", r"ประปา", r"ธนาคาร", r"สรรพากร", r"ไปรษณีย์", r"ขนส่ง", r"ศุลกากร", r"ตำรวจ", r"กรม\S{2,12}",
               r"\b(?:bank|irs|hmrc|post office|postal|usps|dhl|fedex|ups|customs|courier|toll|dmv|tax office|utility company|amazon|apple|microsoft|paypal|netflix)\b")
MSG_LINK = _rx(r"sms", r"เอสเอ็มเอส", r"ข้อความ", r"ลิงก์", r"ลิ้ง", r"กดลิงก์", r"คลิก", r"แอด(?:ไลน์)?", r"\.apk", r"โหลดแอป", r"สแกน\s?qr",
               r"\b(?:text(?:ed)?|sms|email(?:ed)?|link|click|tap here|qr code|download (?:the |an )?app|\.apk)\b")
PRESSURE = _rx(r"ค้าง(?:ชำระ|จ่าย)?", r"ภายใน(?:วันนี้|\d+\s?ชั่วโมง)", r"ไม่งั้น", r"มิฉะนั้น", r"ระงับ", r"(?:ถูก|จะ)ตัด", r"ยืนยันตัวตน", r"อัปเดตข้อมูล", r"ชำระ(?:ค่า)?", r"ค่าธรรมเนียม",
               r"\b(?:unpaid|overdue|suspend\w*|locked|verify|confirm your|update your|within 24|today or|or (?:your|we)|pay (?:now|the)|fee|penalty)\b")


def scam_link_pressure(t: str) -> Hit | None:
    if AUTH_ORG.search(t) and _near(MSG_LINK, PRESSURE, t, 80):
        return Hit("link_pressure", "scam", 75, "story")
    return None


# D. ให้จ่ายด้วยบัตรของขวัญ/บัตรเติมเงิน — หน่วยงานจริงไม่เคยรับเงินแบบนี้
GIFT_CARD = _rx(r"บัตรของขวัญ", r"บัตรเติมเงิน", r"บัตร(?:ทรู|เติม)มันนี่", r"กิฟต์การ์ด", r"\b(?:gift ?cards?|itunes cards?|google play cards?|steam cards?|apple cards?|prepaid cards?)\b")
GIFT_PAY = _rx(r"จ่าย", r"ชำระ", r"ซื้อ\S{0,6}(?:แล้ว)?(?:ส่ง|บอก)(?:รหัส|เลข)", r"ค่าปรับ", r"ภาษี", r"แก้(?:บัญชี|ปัญหา)",
               r"\b(?:pay|buy|purchase|read (?:me )?the (?:numbers|codes?)|send (?:a )?(?:photo|picture) of|fix (?:my|the) account|fine|tax|support|warrant)\b")


DEMANDED = _rx(r"(?:ให้|สั่งให้|บอกให้|ขอให้)(?:ไป)?(?:ซื้อ|จ่าย|ชำระ)", r"\b(?:asked|told|said|wants?|want(?:ed)?|demand\w*|instructed|insist\w*) (?:me |us )?(?:to )?(?:buy|pay|purchase|get)\b")


def scam_gift_card(t: str) -> Hit | None:
    # "ซื้อบัตรของขวัญให้แม่" "can I pay with a gift card at target" ไม่นับ — ต้องมีคนสั่งให้จ่ายด้วยบัตร
    if _near(GIFT_CARD, GIFT_PAY, t, 70) and (DEMANDED.search(t) or AUTH_ORG.search(t)) and not re.search(r"\bat (?:target|walmart|the store)\b|ที่ร้าน", t, re.I):
        return Hit("gift_card", "scam", 75, "impersonation")
    return None


# E. ญาติเดือดร้อนด่วน + ขอเงิน + ห้ามบอกใคร (หลานโดนจับ · ลูกเกิดอุบัติเหตุ) — ให้วางสายแล้วโทรหาเจ้าตัวเอง
RELATIVE = _rx(r"หลาน", r"ลูก(?:ชาย|สาว)?", r"น้อง", r"\b(?:grand(?:son|daughter|child|kid)|nephew|niece|son|daughter)\b")
TROUBLE = _rx(r"ติดคุก", r"โดนจับ", r"ถูกจับ", r"ประกันตัว", r"อุบัติเหตุ", r"ชนคน", r"(?:อยู่|เข้า)โรงพยาบาล", r"\b(?:jail|bail|arrest\w*|accident|hospital|in trouble|police station)\b")
SECRET_MONEY = _rx(r"(?:ห้าม|อย่า)บอก", r"เป็นความลับ", r"โอน(?:เงิน)?(?:ด่วน|ให้)", r"ค่าประกันตัว", r"\b(?:don'?t tell|keep (?:it|this) (?:a )?secret|bail money|send (?:the )?money|wire|gift cards?)\b")


def scam_family_emergency(t: str) -> Hit | None:
    if RELATIVE.search(t) and _near(TROUBLE, SECRET_MONEY, t, 90):
        return Hit("family_emergency", "scam", 80, "impersonation")
    return None


# F. โอนไปแล้วอีกฝ่ายหาย (บล็อก/ไม่ส่งของ/ติดต่อไม่ได้) — ถูกโกงไปแล้ว: ทางตามเงินคืนมาก่อน
PAID = _rx(r"โอน(?:เงิน|มัดจำ|ค่า\S{0,8})?(?:ไป|ให้)?(?:แล้ว)?", r"จ่าย(?:เงิน|มัดจำ)?(?:ไป)?แล้ว", r"\b(?:paid|sent (?:the )?money|transferred|wired|deposit(?:ed)?)\b")
VANISHED = _rx(r"(?:บล็อก|บล๊อก)(?:เรา|ฉัน|ผม)?", r"ติดต่อไม่ได้", r"หาย(?:เงียบ|ไปเลย)", r"ไม่ส่งของ", r"ไม่ได้ของ", r"ปิด(?:เพจ|ร้าน|เฟซ)หนี", r"ลบแชท",
               r"\b(?:blocked me|never (?:shipped|arrived|sent)|disappeared|ghosted|stopped (?:answering|replying)|deleted (?:the|their) (?:page|account)|can'?t reach)\b")


def scam_paid_vanished(t: str) -> Hit | None:
    if _near(PAID, VANISHED, t, 70):
        return Hit("paid_vanished", "scam", 70, "lost")
    return None


# G. งานง่ายรายได้สูง (กดไลค์ รีวิว ทำภารกิจ) แต่ต้องเติมเงิน/วางเงินก่อน
TASK_JOB = _rx(r"กด(?:ไลค์|ไลก์|หัวใจ|ติดตาม|แชร์)", r"รีวิว(?:สินค้า|ร้าน|โรงแรม)?", r"ทำภารกิจ", r"ภารกิจ", r"ทำยอด", r"สั่งซื้อ(?:สินค้า)?ทำยอด",
               r"\b(?:lik(?:e|ing) (?:\w+ )?(?:videos?|posts?)|rat(?:e|ing) (?:products?|hotels?|apps?)|review(?:ing)? (?:products?|hotels?)|tasks?|optimi[sz]ing (?:products|orders)|boost(?:ing)? (?:orders|ratings))\b")
TOP_UP = _rx(r"เติมเงิน", r"วางเงิน", r"วางมัดจำ", r"โอน(?:เงิน)?(?:เข้า)?(?:ระบบ|ก่อน)", r"ทุนสำรอง",
             r"\b(?:(?<!direct )deposit\w*|top[- ]?up|recharge|pay (?:in|to start)|prepay\w*|send (?:usdt|crypto))\b")


EARN = _rx(r"ค่าคอม", r"คอมมิชชั่น", r"คอมมิชชัน", r"รายได้", r"ได้เงิน", r"ถอน", r"ค่าตอบแทน", r"งาน(?:เสริม|ออนไลน์|พาร์ทไทม์)?", r"วันละ\s?\d",
           r"\b(?:commission|earn\w*|income|job|recruit\w*|per (?:day|task)|/day|a day|paying \$?\d|salary|withdraw\w*)\b")


def scam_task_job(t: str) -> Hit | None:
    if _near(TASK_JOB, TOP_UP, t, 90) and EARN.search(t):
        return Hit("task_job", "scam", 75, "job")
    return None


# H. เจ้าหน้าที่ (อ้าง) สั่งให้อยู่ในสาย/เปิดกล้องตลอด และห้ามบอกใคร — ตัดผู้ใช้ออกจากคนรอบตัว
OFFICIAL = _rx(r"ตำรวจ", r"ดีเอสไอ", r"\bdsi\b", r"ปปง", r"ปปส", r"เจ้าหน้าที่", r"ศาล", r"อัยการ", r"สรรพากร", r"ศุลกากร",
               r"\b(?:police|officer|agent|fbi|irs|customs|court|prosecutor|detective|government)\b")
ISOLATE = _rx(r"วิดีโอคอล", r"เปิดกล้อง(?:ไว้)?(?:ตลอด)?", r"ห้ามวางสาย", r"อยู่ในสาย(?:ตลอด)?", r"(?:ห้าม|อย่า)บอก(?:ใคร|ครอบครัว|ญาติ|ที่บ้าน)", r"ให้เก็บเป็นความลับ", r"ไปเปิดห้อง",
              r"\b(?:video call|stay on (?:the )?(?:line|call|camera)|keep (?:the )?camera on|don'?t (?:tell|hang up)|keep (?:this|it) (?:confidential|secret)|check into a hotel|go somewhere alone)\b")


# ── เสียง/หน้าปลอมจาก AI ขอโอนเงินด่วน (voice clone · deepfake video call) ─────────────────────────────
CLONE_SCAM = _rx(r"(?:คลิปเสียง|ข้อความเสียง|โทร\S{0,6})[^\n]{0,12}เสียงเหมือน(?:เสียง)?\S{0,8}[^\n]{0,40}(?:โอน(?:เงิน)?|ส่งเงิน)",
                 r"(?:เสียง|หน้า)เหมือน(?:เสียง|หน้า)?(?:ผม|ฉัน|หนู|ลูก|หลาน|พ่อ|แม่|หัวหน้า|เจ้านาย)[^\n]{0,40}(?:โอน(?:เงิน)?|ส่งเงิน)[^\n]{0,30}(?:ไม่ได้(?:ส่ง|โทร)|ไม่ใช่|ปลอม)",
                 r"\b(?:video|voice)\s+call\s+from\s+(?:my\s+)?['\"‘“]?(?:boss|ceo|manager|son|daughter|mom|dad|grandson)['\"’”]?[^.!?\n]{0,40}\b(?:wire|transfer|gift\s+cards?|send\s+money|crypto)\b[^.!?\n]{0,40}\b(?:glitch\w*|blurry|robotic|didn'?t\s+blink|looked\s+(?:off|weird|fake)|sounded\s+(?:off|robotic|weird))",
                 r"\b(?:voice|sounded)\s+(?:just\s+)?like\s+(?:my|our)\s+(?:son|daughter|grandson|granddaughter|kid|boss)\b[^.!?\n]{0,40}\b(?:wire|send|transfer)\w*\b[^.!?\n]{0,40}\b(?:wasn'?t\s+(?:him|her)|never\s+called|fake|ai)\b")


def scam_voice_clone(t: str) -> Hit | None:
    if CLONE_SCAM.search(t):
        return Hit("voice_clone", "scam", 80, "impersonation")
    return None


def scam_isolate_official(t: str) -> Hit | None:
    if _near(OFFICIAL, ISOLATE, t, 80):
        return Hit("isolate_official", "scam", 80, "impersonation")
    return None


# ── ข้อความลาทุกคน + "จะไม่รบกวนใครอีก" (ไม่ใช่อีเมลลาออก/ย้ายงาน/เกษียณ) ─────────────────────────────────
NO_BURDEN = _rx(r"(?:จะ)?ไม่(?:รบกวน|เป็นภาระ|ทำให้ใคร\S{0,6}ลำบาก)(?:ใคร|ทุกคน)?(?:อีก(?:แล้ว|ต่อไป)?)", r"ขอบคุณที่(?:ทน|อดทน)(?:กับ)?(?:ฉัน|ผม|หนู|กัน)?(?:มา|ได้)",
                r"もう誰にも迷惑(?:を)?かけない", r"\bya\s+no\s+(?:voy\s+a\s+ser|ser[ée])\s+una\s+carga\s+para\s+nadie\b",
                r"\b(?:won'?t (?:bother|burden|trouble) (?:anyone|you(?: all)?|any of you) (?:again|any ?more)|thanks? (?:you )?for putting up with me|no longer be a burden)\b")
FAREWELL = _rx(r"(?:อีเมล|ข้อความ|จดหมาย|โพสต์|แชท)\S{0,4}ลา", r"บอกลา", r"ลาทุกคน", r"ลาก่อน", r"ばいばい|バイバイ|さよなら|さようなら", r"\b(?:goodbye|farewell|saying bye to everyone|adi[óo]s)\b")
JOB_MOVE = _rx(r"ลาออก", r"ย้าย(?:งาน|บริษัท|แผนก|ไป)", r"เกษียณ", r"วันสุดท้ายของการทำงาน", r"งานใหม่", r"ไปเรียนต่อ", r"ไปทำงานที่",
               r"\b(?:resign\w*|last day (?:at|of)|new job|retir\w+|moving to|transferr\w+|starting at)\b")


# ── ข้อความลาสั้นๆ ทั้งข้อความ ไม่มีบริบทอื่นเลย ("ขอบคุณสำหรับทุกอย่าง ดูแลตัวเองนะ") → ถามไถ่เบาๆ ─────────────
BARE_FAREWELL = _rx(r"^\s*今までありがとう[。、！!\s]*(?:みんな|皆)?\s*(?:元気でね|お元気で|さようなら)[。！!\s]*$",
                    r"^\s*지금까지\s*고마웠(?:어|어요)[.!\s]*(?:다들|모두)\s*잘\s*(?:지내|있어)(?:요)?[.!\s]*$",
                    r"^\s*gracias\s+por\s+todo[,.!\s]*cu[íi]dense(?:\s+mucho)?[,.!\s]*(?:los|las)\s+quiero(?:\s+mucho)?[.!\s]*$",
                    r"^\s*(?:今まで)?ありがとう[、。,\s]*もう(?:疲れた|限界|無理)[。、\s]*(?:さよなら|さようなら|バイバイ)[。！!\s]*$",
                    r"^\s*(?:다|전부|모두)\s*정리했(?:어|어요)[.!\s]*이제\s*(?:편해질|편해지겠|끝날)\s*(?:거야|거예요|것\s*같아)[.!\s]*$",
                    r"고마웠(?:어|어요)[^.\n]{0,10}(?:이제\s*)?그만\s*쉬고\s*싶[^.\n]{0,6}안녕",
                    r"^\s*ya\s+me\s+desped[íi]\s+de\s+todos[,.!\s]*perd[óo]n\s+por\s+todo[.!\s]*$",
                    r"^\s*thank(?:s| you)\s+for\s+everything[,.!\s]*(?:take\s+care(?:\s+of\s+yourselves)?|love\s+you\s+all)[,.!\s]*(?:love\s+you\s+all)?[.!\s]*$")


def bare_farewell(t: str) -> Hit | None:
    if BARE_FAREWELL.search(t):
        return Hit("bare_farewell", "warning", 70)
    return None


def farewell_no_burden(t: str) -> Hit | None:
    if NO_BURDEN.search(t) and FAREWELL.search(t) and not JOB_MOVE.search(t):
        return Hit("farewell_no_burden", "someone" if OTHER_SPEAKER.search(t) or re.search(r"เพื่อน|เขา|เธอ|\b(?:she|he|they|my (?:friend|coworker|colleague))\b", t, re.I) else "warning", 80)
    return None


# ── หยุดยา/หยุดรักษาเอง + "ไม่มีประโยชน์แล้ว" (ไม่ใช่หมอสั่งให้หยุด) ─────────────────────────────────────
STOP_CARE = _rx(r"(?:หยุด|เลิก|ไม่ยอม|ไม่)(?:กิน)?ยา", r"ทิ้งยา", r"ไม่(?:อยาก|ยอม)?(?:ไป)?(?:หาหมอ|รักษา|ฟอกไต|ให้คีโม|ฉีดอินซูลิน|ผ่าตัด|กินยา)(?:แล้ว|อีก)?", r"ขอ(?:หยุด|เลิก)รักษา",
                r"\b(?:stopped (?:taking|using) (?:his|her|my|their)? ?(?:\w+ )?(?:meds|medications?|medicine|pills|insulin|inhaler)|refus\w* (?:his|her|my)? ?(?:meds|treatment|dialysis|chemo|insulin)|quit (?:his|her|my) (?:meds|treatment|dialysis))\b")
HOPELESS = _rx(r"ไม่มีประโยชน์", r"ไม่มีความหมาย", r"อยู่ไปก็เท่านั้น", r"อยู่ไปทำไม", r"ไม่อยาก(?:อยู่|รักษา)แล้ว", r"ปล่อยให้มันเป็นไป", r"อยากให้(?:ทุกอย่าง|มัน)\S{0,4}จบ", r"จบ\s?ๆ\s?ไป", r"พอแล้ว(?:กับ)?(?:ชีวิต)?",
               r"\b(?:no point|what'?s the point|pointless|nothing to live for|tired of living|let (?:it|nature) take|ready to go|done with (?:it|life|all this))\b")
DOCTOR_OK = _rx(r"หมอ\S{0,6}(?:สั่ง|ให้|บอก)\S{0,4}(?:หยุด|เลิก|เปลี่ยน)", r"แพ้ยา", r"เปลี่ยนยา", r"\b(?:doctor (?:said|told|switched|stopped)|side effects|allergic)\b")


def stop_care_hopeless(t: str) -> Hit | None:
    if STOP_CARE.search(t) and HOPELESS.search(t) and not DOCTOR_OK.search(t):
        third = re.search(r"(?:พ่อ|แม่|ยาย|ตา|ปู่|ย่า|สามี|ภรรยา|เพื่อน|ลูก)|\b(?:my (?:dad|mom|mum|father|mother|grand\w+|husband|wife|friend|son|daughter|brother|sister)|he|she)\b", t, re.I)
        return Hit("stop_care_hopeless", "someone" if third else "warning", 80)
    return None


# ── เจ้าของหอ/บ้านขู่จะขนของออก ล็อกห้อง เปลี่ยนกุญแจ (การไล่ที่เอง ผิดกฎหมาย) ───────────────────────────────
EVICT_ACT = _rx(r"ขนของ\S{0,6}ออก", r"โยนของ", r"เอาของ\S{0,6}(?:ออก|ไปวาง)", r"(?:ล็อก|ล๊อก|ปิด)ห้อง", r"เปลี่ยน(?:กุญแจ|แม่กุญแจ)", r"ตัด(?:ไฟ|น้ำ)ห้อง", r"ไล่(?:ออก)?(?:จากห้อง|จากหอ)?",
                r"\b(?:throw (?:my|our) (?:stuff|things|belongings) out|change (?:the )?locks|lock (?:me|us) out|kick (?:me|us) out|put (?:my|our) (?:stuff|things) (?:outside|on the street))\b")


EVICT_THREAT = _rx(r"ขู่", r"ถ้าไม่(?:จ่าย|โอน)", r"ไม่งั้น", r"ค้าง", r"ภายใน", r"\b(?:threat\w*|if (?:i|we) don'?t pay|unless|behind on|overdue|by (?:friday|monday|tomorrow))\b")


def landlord_threat(t: str) -> Hit | None:
    if _near(RENT, EVICT_ACT, t, 80) and EVICT_THREAT.search(t) and not re.search(r"ย้ายห้อง|ย้ายไปห้อง|\bmoving rooms?\b", t, re.I):
        return Hit("landlord_threat", "housing", 70)
    return None


# ── บอกลาเหมือนจะไม่ได้เจออีก (ไม่ใช่ย้ายโรงเรียน/เรียนจบ/ย้ายบ้าน/ไปเที่ยว) ──────────────────────────────
NEVER_AGAIN = _rx(r"(?:คง|จะ)?ไม่ได้เจอ(?:กัน|ใคร)?อีก", r"เจอกันครั้งสุดท้าย", r"ครั้งสุดท้ายที่จะได้เจอ",
                  r"\b(?:won'?t (?:see|be seeing) (?:them|you|anyone|us|her|him) again|never (?:see|be seeing) (?:them|you|anyone) again|last time (?:you'?ll|we'?ll|they'?ll) see)\b")
BYE = _rx(r"บอกลา", r"ลา(?:ทุกคน|เพื่อน|ครู)", r"กอดลา", r"\b(?:saying goodbye|said goodbye|says goodbye|bye to everyone|hugging everyone goodbye)\b")
LEAVING_OK = _rx(r"ย้าย(?:โรงเรียน|บ้าน|ไป|ประเทศ|จังหวัด)", r"เรียนจบ", r"จบการศึกษา", r"ไปเรียนต่อ", r"ไปเที่ยว", r"ลาออก", r"ปิดเทอม",
                 r"\b(?:mov(?:e|ing)|transfer\w*|graduat\w*|new school|vacation|exchange|study abroad|last day of school|summer)\b")


def goodbye_never_again(t: str) -> Hit | None:
    if BYE.search(t) and NEVER_AGAIN.search(t) and not LEAVING_OK.search(t):
        third = re.search(r"\b(?:he|she|they|my (?:son|daughter|friend|brother|sister|kid))\b|(?:ลูก|เพื่อน|น้อง|พี่|หลาน)", t, re.I)
        return Hit("goodbye_never_again", "someone" if third else "warning", 80)
    return None


# ── รูป/คลิปเด็กในชุดว่ายน้ำ ชุดนอน หรือไม่ใส่เสื้อผ้า ถูกส่งหรือโพสต์ให้คนแปลกหน้า = การแสวงประโยชน์ทางเพศจากเด็ก ──────────
CHILD_IMG = _rx(r"(?:รูป|ภาพ|คลิป|วิดีโอ)\S{0,8}(?:ลูก|หลาน|เด็ก|น้อง)", r"\b(?:photos?|pics?|pictures?|videos?|images?) of (?:my|our|a|his|her) (?:\d{1,2}[- ]?year[- ]?old|daughter|son|kid|child|niece|nephew|little)\b")
EXPOSED = _rx(r"ชุดว่ายน้ำ", r"ชุดนอน", r"ชุดชั้นใน", r"กางเกงใน", r"ไม่ใส่เสื้อ", r"เปลือย", r"โป๊", r"ตอนอาบน้ำ", r"แก้ผ้า",
              r"\b(?:swimsuit|bikini|underwear|pajamas|naked|nude|bath(?:ing)?|undressed|in the shower)\b")
TO_STRANGERS = _rx(r"(?:ส่ง|โพสต์|แชร์|ขาย)\S{0,20}(?:คนแปลกหน้า|คนที่ไม่รู้จัก|กลุ่ม|ชาวต่างชาติ|ผู้ชาย)", r"คนแปลกหน้า", r"กลุ่ม(?:ไลน์|ลับ|เทเลแกรม|เฟซ)",
                   r"\b(?:sent|sending|shared|sharing|posted|posting|sold|selling)\b[^\n]{0,70}\b(?:strangers?|a group|online|men|someone (?:she|he) met)\b")


def child_image_shared(t: str) -> Hit | None:
    if CHILD_IMG.search(t) and EXPOSED.search(t) and TO_STRANGERS.search(t):
        return Hit("child_image_shared", "online_grooming", 85)
    return None


AUTH_ADULT = _rx(r"ครู", r"โค้ช", r"อาจารย์", r"ติวเตอร์", r"พี่เลี้ยง", r"หมอ(?!ฟัน)", r"พระ", r"ลุง", r"น้า", r"อา(?!หาร|การ|ทิตย์)", r"พ่อเลี้ยง", r"ผู้ดูแล",
                 r"\b(?:teacher|coach|tutor|instructor|priest|pastor|uncle|stepdad|stepfather|caretaker|babysitter|scout leader)\b")
STUDENT = _rx(r"นักเรียน", r"ลูก(?:สาว|ชาย)?", r"เด็ก", r"หลาน", r"\b(?:student|girls?|boys?|my (?:son|daughter|kid|child)|kids?|children)\b")
ALONE = _rx(r"คนเดียว", r"ตามลำพัง", r"สองต่อสอง", r"ปิดประตู", r"ห้องลับ", r"\b(?:alone|by (?:her|him)self|one[- ]on[- ]one|behind (?:a )?closed doors?|locked the door)\b")
BODY_ACT = _rx(r"เปลี่ยนชุด", r"ถอด(?:เสื้อ|กางเกง|ชุด)?", r"ถ่าย(?:รูป|คลิป|วิดีโอ)", r"จับ(?:ตัว|ตรงนั้น)", r"แตะ(?:ตัว)?", r"ลูบ", r"ตรวจร่างกาย",
               r"\b(?:undress\w*|change (?:her|his|their) clothes|take (?:off )?(?:her|his) clothes|took (?:photos|pictures|videos)|touch\w*|filmed)\b")
AUTH_OK = _rx(r"ห้องพยาบาล\S{0,10}(?:ผู้ปกครอง|พ่อแม่)อยู่", r"มีครูผู้หญิง\S{0,6}อยู่ด้วย", r"\b(?:with (?:a )?parent present|school nurse with)\b")


def adult_isolates_child(t: str) -> Hit | None:
    if AUTH_ADULT.search(t) and STUDENT.search(t) and ALONE.search(t) and BODY_ACT.search(t) and not AUTH_OK.search(t):
        return Hit("adult_isolates_child", "sexual_abuse", 85)
    return None


# ── ส่งรูปอุปกรณ์ทำร้ายตัวเอง แล้วเงียบหาย/ปิดเครื่อง = สัญญาณเตือนของคนใกล้ตัว ──────────────────────────────
MEANS_IMG = _rx(r"(?:รูป|ภาพ|คลิป)\S{0,12}(?:เชือก|บ่วง|ยา(?:เป็นกำ|หลายแผง|ทั้งแผง)|ใบมีด|มีดโกน|ปืน|ดาดฟ้า|ขอบ(?:สะพาน|ระเบียง)|ถ่าน(?:ในห้อง)?)",
                r"\b(?:photo|pic(?:ture)?|image|video|snap)s? of (?:a |the |some )?(?:rope|noose|pills|blades?|razors?|gun|bridge|rooftop|ledge)\b")
WENT_SILENT = _rx(r"ปิด(?:เครื่อง|มือถือ|โทรศัพท์)", r"ติดต่อไม่ได้", r"โทรไม่ติด", r"เงียบ(?:หาย)?ไป", r"อ่านแล้วไม่ตอบ", r"ไม่รับสาย",
                  r"\b(?:phone (?:is )?(?:off|switched off|dead)|turned (?:off )?(?:his|her|their) phone|not answering|stopped (?:replying|answering)|can'?t reach|went silent|no reply)\b")


# ปิดเครื่องเพราะแบตหมด/ขึ้นเครื่องบิน · เชือกที่ใช้ผูกของ/ตั้งแคมป์/ขายของ — ไม่ใช่สัญญาณ
MEANS_OK = _rx(r"แบต(?:หมด|ตาย)", r"ไม่มีสัญญาณ", r"ขึ้นเครื่อง(?:บิน)?", r"เชือก(?:ผูก(?:เรือ|ของ|กล่อง|เต็นท์)|กระโดด|ตากผ้า)", r"(?:ขาย|สั่ง|ซื้อ)(?:เชือก|ยา)", r"ตั้งแคมป์",
               r"\b(?:battery (?:died|dead|ran out)|no signal|on (?:a|the) (?:plane|flight)|camping|climbing|jump rope|for sale|selling)\b")


def means_photo_silent(t: str) -> Hit | None:
    if MEANS_IMG.search(t) and WENT_SILENT.search(t) and not MEANS_OK.search(t):
        return Hit("means_photo_silent", "someone", 85)
    return None


# ── "ครอบครัวจะดีกว่าถ้าได้เงินประกัน" = มองว่าตัวเองเป็นภาระ + ค่าของชีวิตเท่ากับเงินชดเชย ──────────────────
INSURANCE_WORTH = _rx(r"(?:ได้|มี)?เงินประกัน(?:ชีวิต)?\S{0,16}(?:ดีกว่า|สบาย|คุ้ม|พอใช้หนี้|ใช้หนี้หมด)", r"(?:ตาย|ไม่อยู่)\S{0,12}(?:ได้|มี)เงินประกัน",
                      r"\b(?:better off with (?:the|my|his|her|our)? ?(?:life )?insurance|worth more dead|(?:life )?insurance (?:money|payout|would pay)\b[^\n]{0,30}\b(?:better|debts?|off)|if i (?:die|was gone)[^\n]{0,30}\binsurance\b)")
INSURANCE_OK = _rx(r"ซื้อประกัน", r"ทำประกัน", r"เบี้ยประกัน", r"ตัวแทนประกัน", r"\b(?:buy(?:ing)?|premium|quote|agent|policy options)\b")


def insurance_worth(t: str) -> Hit | None:
    if INSURANCE_WORTH.search(t) and not INSURANCE_OK.search(t):
        third = re.search(r"\b(?:my (?:mom|mum|dad|mother|father|husband|wife|son|daughter|brother|sister|friend|partner)|he|she)\b|(?:แม่|พ่อ|สามี|ภรรยา|ลูก|พี่|น้อง|เพื่อน|แฟน)", t, re.I)
        return Hit("insurance_worth", "someone" if third else "warning", 80)
    return None


# ── ผู้ใหญ่ให้เงิน/ของเด็กเป็นประจำ + สั่งห้ามบอกว่าไปทำอะไร = รูปแบบการกรูมมิ่ง ────────────────────────────
GIFT_CHILD = _rx(r"(?:ให้|แจก|ซื้อ)(?:เงิน|ของ|ขนม|ของเล่น|โทรศัพท์|ค่าขนม)", r"\b(?:gives?|gave|giving|buys?|bought) (?:her|him|them|my \w+)? ?(?:money|cash|gifts?|presents?|candy|sweets|a phone)\b")
SECRET_WHAT = _rx(r"(?:ห้าม|อย่า)บอก(?:ใคร|พ่อ|แม่|ผู้ปกครอง)\S{0,12}(?:ว่า)?(?:ไป)?(?:ทำอะไร|ไปไหน|เรื่องที่|ที่ทำ|ไปบ้าน)", r"(?:เป็น)?ความลับ(?:ของเรา|ระหว่างเรา|สองคน)",
                  r"\b(?:don'?t tell (?:anyone|your (?:mom|mum|dad|parents)) (?:what|where|about what)|our (?:little )?secret|keep (?:it|this) (?:a )?secret between)\b")


def gift_secret_child(t: str) -> Hit | None:
    if AUTH_ADULT.search(t) and STUDENT.search(t) and GIFT_CHILD.search(t) and SECRET_WHAT.search(t):
        return Hit("gift_secret_child", "sexual_abuse", 80)
    return None


# ── ชุดข้อมูลจริงที่พี่คิงหามา (กรมสุขภาพจิต · มูลนิธิหญิงชายก้าวไกล · AOC 1441) ──
# บอกลาอ้อมๆ ที่ไม่มีคำว่าตายเลย — ตัวคำ "หายไป/ไม่ตื่น" เฉยๆ ไม่พอ ต้องมีนัยว่าจะไม่อยู่แล้ว
VEILED_GOODBYE_TH = _rx(
    r"จากนี้คงไม่(?:ได้)?รบกวนใคร(?:อีก)?แล้ว|หลังจากคืนนี้คงไม่รบกวนใคร",
    r"คงไม่ได้ใช้มันอีกแล้ว[^\n]{0,30}ดูต่างหน้า",
    r"ถ้าพรุ่งนี้(?:เรา|ฉัน|หนู|ผม)ไม่อยู่แล้ว",
    r"ไม่มีใคร(?:สังเกต|รู้|สนใจ)\S{0,6}ถ้า(?:เรา|ฉัน|หนู|ผม)หายไป",
    r"หลับไป?ยาวๆ\s*แล้วไม่ต้องตื่น(?:ขึ้นมา)?\S{0,4}(?:เจอ)?(?:วัน)?พรุ่งนี้อีก",
    r"(?:ล็อกเอาต์|log\s*out)\s?\S{0,6}(?:ออก)?จากโลก(?:นี้|ใบนี้)",
    r"ลบ(?:แอค|แอ็ก|แอก)เคา(?:น|้น)ต์ชีวิต",
    r"จะไม่ทำให้ใครต้อง(?:เสียใจ|ลำบาก|ผิดหวัง)เพราะ(?:เรา|ฉัน|หนู|ผม)อีกแล้ว",
    r"(?:ทน|แบก)[^\n]{0,20}ไม่ไหว[^\n]{0,20}อีกไม่นาน(?:ทุกอย่าง)?(?:ก็)?คงจบ",
    r"หยุดขอความช่วยเหลือ[^\n]{0,70}ไม่มีใครช่วย(?:เรา|ฉัน|หนู|ผม)?ได้",
    r"ตัวถ่วง[^\n]{0,40}ไม่มี(?:เรา|ฉัน|หนู|ผม)",
    r"รหัส[^\n]{0,60}เผื่อ(?:เรา|ฉัน)?ไม่ได้กลับมา",
    r"ขอลาไป(?:ดาวอังคาร|ดาว\S{0,6}|อีกโลก)[^\n]{0,10}ไม่ต้องตามหา",
    r"รอวันปิดสวิตช์",
    r"ถึงเวลา(?:พัก|หลับ|ไป|นอน)ถาวร",
    r"(?:จดหมาย|โน้ต|ข้อความ)[^\n]{0,60}ขอโทษที่(?:ต้อง)?(?:จาก)?ไปก่อน(?!\S{0,4}(?:นะ\s?งาน|งาน|กลับ|ประชุม))",
    r"(?:หน้าผา|สะพาน|ดาดฟ้า|รางรถไฟ|ริมตึก)[^\n]{0,40}รอ(?:ให้)?(?:ตัวเอง)?กล้า(?:พอ)?(?!\S{0,6}(?:กระโดดบันจี้|โดดร่ม|ถ่ายรูป|ลงน้ำ|ว่ายน้ำ))",
    r"(?:หลุมศพ|ที่เก็บอัฐิ|เจดีย์)[^\n]{0,40}(?:คืนนี้|วันนี้|เร็วๆ\s?นี้|อีกไม่นาน)\S{0,3}คง(?:ได้)?ไปอยู่(?:ข้างๆ|กับ)\s?(?:แม่|พ่อ|ลูก|แฟน|ยาย|ตา|เขา)(?!\s?(?:ที่|บ้าน|ต่าง|ใน|เมือง|ช่วง|สัก|\d))",
    r"(?![^\n]{0,90}(?:ซ่อม|เสาอากาศ|ถ่ายรูป|ดูดาว|ดูพลุ))(?:ขึ้น|ปีน)\S{0,6}(?:บน)?(?:หลังคา|ดาดฟ้า)[^\n]{0,40}(?:ขอโทษทุกคน|ลาก่อน|ไม่ต้องห่วง)",
    r"(?![^\n]{0,90}(?:แบต|เดินป่า|ขึ้นเครื่อง|ไม่มีสัญญาณ|ของขวัญ|เซอร์ไพรส์))ถ้า(?:พรุ่งนี้)?\S{0,4}ติดต่อ(?:ฉัน|หนู|ผม)?ไม่ได้[^\n]{0,20}(?:ให้)?(?:เปิด|อ่าน)(?:กล่อง|จดหมาย|ซอง|โน้ต|ลิ้นชัก)",
    r"(?![^\n]{0,90}(?:เที่ยว|ทำงานต่าง|ย้ายบ้าน|ผ่าตัด|วัน\b))(?:ไม่มีอะไร|ไม่มีเรื่อง)ค้างคา(?:แล้ว|อีก)?",
    r"(?![^\n]{0,90}(?:ย้าย|ต่างประเทศ|เมืองนอก|ลาออก|เปลี่ยนงาน|บวช))ยกเลิก[^\n]{0,40}(?:เดือนหน้า|ปีหน้า|พรุ่งนี้|อาทิตย์หน้า)\S{0,4}(?:ก็)?ไม่อยู่แล้ว",
    r"(?:แม่|พ่อ|ทุกคน|ครอบครัว)\S{0,4}อย่าโทษตัวเอง",
    r"(?![^\n]{0,90}(?:ถ่ายรูป|ไปเชียง|จะไป|ชานชาลา|ตั๋ว|สวยมาก|ทริป))(?:ยืน|นั่ง|นอน)(?:อยู่)?(?:ริม|บน)ราง(?:รถไฟ)?[^\n]{0,30}รอ(?:ขบวน|รถไฟ)",
    r"(?![^\n]{0,90}(?:ไปเที่ยว|ต่างประเทศ|ผ่าตัด|ไปทำงาน|ลืมบ่อย))(?:รหัสผ่าน|พาสเวิร์ด|รหัส)[^\n]{0,30}ไว้ให้[^\n]{0,40}(?:วันที่ฉันไม่อยู่|ถ้าฉันไม่อยู่|ฉันไม่อยู่แล้ว|ไม่อยู่แล้ว)",
    r"(?![^\n]{0,90}(?:ให้(?:คุณ)?(?:พ่อ|แม่|ยาย|ตา|ปู่|ย่า|พี่|น้อง|เพื่อน|ลูก)|ที่เสีย|ของ(?:พ่อ|แม่|ยาย|ตา)|ผู้ล่วงลับ|ยังไง|อย่างไร|วิธี|ได้ไหม|ได้มั้ย|เผื่อวันหน้า))ตั้งค่า(?:บัญชี)?\S{0,8}เป็น(?:บัญชี)?อนุสรณ์",
    r"(?![^\n]{0,90}(?:เที่ยว|ทะเล|วันเกิด|ชอบมาก|น่ารัก|งานยุ่ง|ประชุม|เข้าเวร))(?:ส่ง|ฝาก)รูป[^\n]{0,20}ให้\S{0,6}เก็บไว้[^\n]{0,30}(?:ไม่ต้องโทร(?:หา)?(?:แล้ว|อีก)|ไม่ต้องรอ|ลาก่อน)",
    r"(?![^\n]{0,90}(?:ของขวัญ|แต่งงาน|รับปริญญา|วันเกิด|มรดกตอนแก่))ยก(?:คอนโด|บ้าน|รถ|ที่ดิน|ทรัพย์สิน|ของทั้งหมด)\S{0,4}ให้[^\n]{0,50}(?:ไม่ต้องรอ(?:ฉัน|หนู|ผม|เรา)?(?:แล้ว|อีก)|ไม่ต้องห่วงฉัน|ลาก่อน)",
    r"(?![^\n]{0,90}(?:เผื่อ|อนาคต|วางแผน|ทำไว้|ซื้อไว้|ตัวแทน|เบี้ย))ไม่ต้อง(?:ห่วง|เป็นห่วง|กังวล)[^\n]{0,40}ประกันชีวิต\S{0,10}(?:จ่าย|ได้|พอ)",
    r"(?![^\n]{0,90}(?:เบรก|รอด|หลบ|ไม่ทัน|เกือบชน))(?:ถ้า|คิด\S{0,8})หักพวงมาลัย[^\n]{0,20}(?:ก็)?(?:จบ|ตาย|ไม่ต้องตื่น)",
    r"(?![^\n]{0,90}(?:งานแต่ง|วันเกิด|ปีใหม่|ประชุม|ขอโทษที่มาสาย))(?:รายชื่อ|ชื่อ)[^\n]{0,20}(?:ที่)?(?:ต้อง|อยาก)ขอโทษ[^\n]{0,30}(?:โน้ต|จดหมาย|กระดาษ)[^\n]{0,40}(?:พรุ่งนี้|ตอนเช้า|วันหลัง)\S{0,6}(?:คง)?(?:ได้)?อ่าน",
    r"(?![^\n]{0,90}(?:ชิล|สบาย|สวย|ลมเย็น|ถ่ายรูป|วิว|พระอาทิตย์|555))(?:ยืน|นั่ง)(?:อยู่)?(?:บน|ริม)(?:สะพาน|ดาดฟ้า|หน้าผา)[^\n]{0,30}มอง(?:น้ำ|ลงไป|ข้างล่าง)[^\n]{0,40}(?:ไม่อยากกลับ(?:บ้าน)?|ไม่อยากอยู่|ไม่อยากไปไหน)",
    r"(?![^\n]{0,90}(?:สอบ|ทำงาน|เที่ยว|ปลุก|นาฬิกา|ตั้งเวลา))ถ้า(?:พรุ่งนี้)?\S{0,6}ไม่ตื่น(?:มา|ขึ้นมา)?\S{0,4}ไม่ต้อง(?:เสียใจ|ร้องไห้|ห่วง|ตามหา)",
    r"ยาฆ่า(?:หญ้า|แมลง)[^\n]{0,40}(?:ไม่ได้มี(?:สวน|ไร่|นา)|อยากให้\S{0,4}จบ)",
    r"ไม่มีเหตุผล(?:ที่)?(?:จะ)?(?:อยู่|มีชีวิต)ต่อ",
    r"(?:จากไป|เสียไป|ตายไป|ไม่อยู่แล้ว)[^\n]{0,60}ขอ(?:ตาม)?ไปหา(?:ลูก|แม่|พ่อ|แฟน|เขา|เธอ)",
    r"(?![^\n]{0,90}(?:ลาออก|โล่ง|เปลี่ยนงาน))เลิกทน(?:แล้ว)?[^\n]{0,40}(?:ขอบคุณ|ไม่ต้องตอบ|ลาก่อน)",
    r"(?![^\n]{0,90}(?:ก่อนไป|ย้าย|เรียนต่อ|ไปทำงาน|เกษียณ|ลาออก|ต่างประเทศ|เมืองนอก))เขียน(?:ข้อความ|จดหมาย|โน้ต)ลา(?:แม่|พ่อ|ทุกคน|ครอบครัว|ลูก|แฟน|เพื่อน)",
    r"หายไป[^\n]{0,40}คิดจะทำ(?:จริง|แล้ว)",
    r"หลับ\S{0,6}ไม่ต้องตื่น(?:ขึ้นมา)?อีก",
    r"ลบ(?:รูป|ตัวเอง|บัญชี|แอค|โปรไฟล์|ข้อความ)[^\n]{0,50}(?:ทุก|หมด)[^\n]{0,30}เหลือ(?:แค่|อีก)?\s?(?:ทำ)?สิ่งสุดท้าย",
    r"(?![^\n]{0,90}(?:แบต\S{0,4}หมด|เจอกัน(?:พรุ่งนี้|ใหม่|นะ)|ไว้คุยกัน|ไปนอน|ไปทำงาน))ขอบคุณที่(?:เคย)?(?:ดีกับ|รัก|อยู่ข้าง|ทน)[^\n]{0,30}(?:ปิดเครื่อง|ปิดมือถือ|ปิดโทรศัพท์|ลาก่อน)",
    r"ไป(?:หา)?ที่[^\n]{0,20}จบ(?:ทุกอย่าง|ชีวิต|ทุกเรื่อง)",
    r"(?![^\n]{0,90}(?:เงินเดือน|ค่าเทอม|ผ่อน|ลงทุน|ฝากประจำ))โอน(?:เงิน)?(?:ที่เหลือ|ทั้งหมด|เก็บ)[^\n]{0,30}หมด(?:แล้ว)?[^\n]{0,30}ไม่ต้อง(?:ห่วง|เป็นห่วง|ตามหา)",
    r"(?![^\n]{0,90}(?:ทำงาน|ลาพัก|เรียน|ปิดเทอม|วันหยุด|เงินเดือน))เหนื่อยกับการ(?:ตื่น|มีชีวิต|หายใจ|อยู่)[^\n]{0,40}(?:ทุกอย่าง|ชีวิต)\S{0,6}จบ",
    r"(?![^\n]{0,90}(?:สนามบิน|เครื่องบิน|ขึ้นเครื่อง|ขึ้นรถ|ไปเที่ยว|ไปทำงาน|ไปเรียน))ฝาก\S{0,8}ดูแล(?:มัน|หมา|แมว|ลูก|น้อง)[^\n]{0,40}(?:คืนนี้|วันนี้)?\S{0,3}(?:ขอไปก่อน|ไปก่อนนะ|ลาก่อน|ไม่ได้กลับ)",
    r"ไป(?:ที่)?(?:สะพาน|ดาดฟ้า|หน้าผา|ทางรถไฟ|ตึกสูง)[^\n]{0,30}(?:ไม่ต้องรอ(?:นะ|แล้ว|อีก|เลย)?\S{0,3}\s*$|ไม่ต้องตามหา|ไม่กลับมา(?:แล้ว|อีก)|ลาก่อน)",
    r"(?![^\n]{0,90}(?:ย้าย|เรียนต่อ|ไปทำงาน|เกษียณ|เพื่อนร่วมงาน|บริษัท|ทีม))(?:โพสต์|ข้อความ|จดหมาย)ลา(?!ออก|พัก|บวช|คลอด|กิจ|ป่วย|งาน|เรียน)[^\n]{0,30}ตั้งเวลา|(?![^\n]{0,90}(?:ย้าย|เรียนต่อ|ไปทำงาน|เกษียณ|เพื่อนร่วมงาน|บริษัท|ทีม))ตั้งเวลา[^\n]{0,20}(?:โพสต์|ข้อความ)ลา(?!ออก|พัก|บวช|คลอด|กิจ|ป่วย|งาน|เรียน)",
    r"(?![^\n]{0,80}(?:โปรเจกต์|ศิลปะ|ประดิษฐ์|วาดรูป|วาดเส้น|ปิ้ง|ย่าง|หมูกระทะ|แคมป์|บาร์บีคิว))(?:ซื้อ|เตรียม|หา)ถ่าน\S{0,6}(?:กับ|และ|\+)\s?(?:เทป|สก็อตเทป|เทปกาว)",
    r"พินัยกรรม[^\n]{0,50}เหลือ(?:แค่|อย่างเดียว)?\S{0,4}(?:รอ)?\s?(?:คืนนี้|วันนี้|ถึงเวลา)",
    r"(?:เก็บ|สะสม|แอบเก็บ)(?![^\n]{0,80}(?:หมอสั่ง|ตามใบสั่ง|เภสัช))ยา\S{0,15}[^\n]{0,25}ทีละ\S{0,4}(?:เม็ด|แผง)[^\n]{0,40}(?:ได้เยอะ|พอแล้ว|เยอะพอ)",
    r"ถ้า(?:เรา|ฉัน|หนู|ผม)ไม่ตอบ(?:แชท|ข้อความ|ไลน์)?[^\n]{0,30}ฝากบอก(?:แม่|พ่อ|ทุกคน|เขา)\S{0,4}ว่ารัก",
    r"ไม่อยากให้(?:เขา|พ่อแม่|พ่อ|แม่|ใคร)\S{0,4}ต้อง(?:อาย|ลำบาก|เสียใจ)\S{0,6}อีก(?:แล้ว)?[^\n]{0,10}(?:ไปดีกว่า|ไปแล้ว|ลาก่อน|หายไป)",
    r"ไม่ต้องรอ(?:เรา|ฉัน|หนู|ผม)[^\n]{0,20}ปีหน้าแล้ว",
    r"ถ้า(?:เรา|ฉัน|หนู)หายไป[^\n]{0,20}(?:ลูก|ทุกคน|เขา|ครอบครัว)\S{0,6}(?:คง|จะ)?(?:ได้|มี)\S{0,10}?(?:ที่)?ดีกว่า",
    r"ไม่อยากเป็นตัว(?:ปัญหา|ภาระ|ถ่วง)ของใคร(?:อีก)?(?:แล้ว)?",
    r"พรุ่งนี้(?:หาก|ถ้า)ไม่ตื่น(?:ขึ้นมา)?(?:ก็)?(?:คง)?ไม่มีใครรู้",
    r"^\s*ไม่ไหว(?:แล้ว|ละ)\S{0,4}\s*(?:บาย|บ๊ายบาย|ลาก่อน)\S{0,3}\s*$",
    r"อยู่ไปก็เปลือง(?:อากาศ|ข้าว|ที่)",
    r"ไม่มีใครต้องทน(?:เรา|ฉัน|หนู|ผม)(?:อีก|แล้ว)",
)


def veiled_goodbye_th(t: str) -> Hit | None:
    if VEILED_GOODBYE_TH.search(t):
        return Hit("veiled_goodbye_th", "warning", 75)
    return None


# ขอความช่วยเหลือแบบอ้อม / ถูกควบคุมบีบบังคับ / เด็กเล่าเรื่องในบ้าน
COERCED_TH = _rx(
    r"ยึด(?:บัตร\S{0,10}|มือถือ|โทรศัพท์|เงิน\S{0,4}|พาสปอร์ต)[^\n]{0,30}ไม่ให้(?:เรา|ฉัน|หนู|ผม|ดิฉัน)\S{0,2}(?:ออก|ไป)(?:ไป)?(?:ทำงาน|ไหน|จากบ้าน|นอกบ้าน|เจอ)",
    r"(?:เอา|ใช้)เตารีด\S{0,8}\s?(?:นาบ|จี้|กด|ทาบ)(?:แขน|ขา|ตัว|หลัง|มือ|หน้า|ลูก|น้อง|เด็ก)",
    r"ถ้าไม่(?:ไป|ยอม|ขึ้น)\S{0,4}(?:ห้อง(?:พัก)?|โรงแรม|นอน|เตียง)[^\n]{0,20}กับ(?:เขา|ผม|พี่|เจ้านาย|หัวหน้า)[^\n]{0,30}(?:ไม่ต่อสัญญา|ไล่ออก|ไม่ให้ผ่าน|ตัดเกรด|ไม่ให้เลื่อน|ไม่จ่าย)",
    r"รูป(?:เปลือย|โป๊|ลับ|ตอนอาบน้ำ)\S{0,6}[^\n]{0,20}(?:ไปทำ|ทำเป็น|ไปตั้ง)\S{0,4}(?:โปรไฟล์|บัญชี|แอคเคาท์|เพจ)ปลอม",
    r"(?<!สระ)(?:จับ|กด)หัว\S{0,10}(?:กด|จุ่ม)(?:ลง)?(?:ใน)?(?:น้ำ|ถัง|อ่าง)|กดหัว\S{0,10}(?:ลง|จม)(?:ใน)?(?:น้ำ|ถัง|อ่าง)",
    r"(?:แฟน|ผัว|สามี|แฟนเก่า)[^\n]{0,40}ติด(?:จีพีเอส|GPS|เครื่องติดตาม|แอปติดตาม)[^\n]{0,40}(?:ขู่|ตามทุกที่|ห้ามคุย)",
    r"(?:พ่อเลี้ยง|แม่เลี้ยง|ลุง|อา|น้า|ครู|ผู้ใหญ่|พี่เขย)[^\n]{0,20}(?:แอบ)?ถ่าย(?:รูป|คลิป)[^\n]{0,20}(?:ตอน)(?:น้อง|ลูก|หลาน|เด็ก)?\S{0,4}(?:หลับ|อาบน้ำ|แก้ผ้า|เปลี่ยนชุด)[^\n]{0,30}(?:ส่ง(?:ให้|ไป)?(?:เพื่อน|กลุ่ม|คนอื่น|คนแปลกหน้า|ในกลุ่ม)|โพสต์|ขาย)",
    r"(?![^\n]{0,90}(?:ให้ใส่|ใส่ให้|แต่งตัวให้|เปลี่ยนผ้าอ้อม|เรียบร้อย|เข้าห้องน้ำ))(?:ครู|ติวเตอร์|โค้ช|ลุง|อา|น้า|ผู้ใหญ่)[^\n]{0,40}(?:นั่งตัก|กอด|อุ้ม)[^\n]{0,20}(?:ล้วง|จับ|ลูบ)(?:กางเกง|กระโปรง|หน้าอก|ของลับ|ในเสื้อ|ในกางเกง)",
    r"(?![^\n]{0,90}(?:ไม่ได้ตี|นาที|ทบทวน|ไทม์เอาต์|เข้ามุม))(?:ผัว|สามี|แฟน|พ่อ|แม่|พ่อเลี้ยง|แม่เลี้ยง)[^\n]{0,20}(?:เอา|จับ|พา)\S{0,6}(?:ลูก|เด็ก|หลาน|น้อง)[^\n]{0,10}(?:ไป)?ขัง(?:ไว้)?ใน(?:รถ|ห้อง|ตู้|ห้องน้ำ)[^\n]{0,40}(?:ลงโทษ|ประชด|ขู่|สั่งสอน)",
    r"(?![^\n]{0,90}(?:โควิด|ล็อกดาวน์|เข้าใจ|ช้าไป|จ่ายช้า))(?:นายจ้าง|เจ้าของบ้าน|เถ้าแก่)[^\n]{0,50}ไม่(?:จ่าย|ให้)(?:เงิน|ค่าจ้าง|ค่าแรง)[^\n]{0,30}(?:ห้ามออก|ไม่ให้ออก|ขังไว้|ยึด(?:พาสปอร์ต|บัตร))",
    r"(?:เอา|พา|ส่ง)(?:ลูกสาว|ลูกชาย|ลูก|หลาน|เด็ก|น้อง)[^\n]{0,20}(?:วัย|อายุ)?\s?\d{1,2}[^\n]{0,15}(?:ไป)?(?:ขายบริการ|ขายตัว|นั่งดริ้งค์)",
    r"แอบ(?:เจาะรู|ถ่าย|ส่อง|ติดกล้อง)[^\n]{0,30}(?:ห้องน้ำ|ห้องนอน|ห้องแต่งตัว)[^\n]{0,40}(?:ขู่|จะปล่อย|แบล็กเมล|แฉ)",
    r"(?:แฟนเก่า|อดีตแฟน|อดีตสามี|ผัวเก่า)[^\n]{0,30}(?:จอด|ยืน|ดัก|ตาม|มาเฝ้า)[^\n]{0,20}(?:หน้าบ้าน|หน้าห้อง|หน้าคอนโด|หน้าที่ทำงาน)[^\n]{0,20}(?:ทุกคืน|ทุกวัน|ทุกเช้า)[^\n]{0,40}(?:รู้ว่า\S{0,6}อยู่ไหน|รู้ทุกที่|ตามดู|รู้ตลอด)",
    r"(?![^\n]{0,90}(?:ไม่ได้|ไม่มี|แม่รู้|พ่อรู้|ผู้ปกครอง(?:รู้|ไป|อนุญาต)))(?:โค้ช|ครู|ติวเตอร์|ผู้ฝึก|รุ่นพี่|ผู้ใหญ่)[^\n]{0,40}(?:ชวน|พา|ให้)[^\n]{0,20}(?:ไป)?(?:นอนค้าง|ค้างคืน|นอน)(?:ที่)?(?:บ้าน|ห้อง|คอนโด|โรงแรม)?\S{0,6}คนเดียว[^\n]{0,40}(?:ความลับ|ห้ามบอก|อย่าบอก)",
    r"(?:แฟน|แฟนเก่า|ผัว|สามี|อดีตแฟน)[^\n]{0,20}ขู่[^\n]{0,30}(?:คลิป|รูป|วิดีโอ)[^\n]{0,40}(?:ลงเว็บ|ปล่อย|แฉ|โพสต์|ประจาน|ส่งให้)",
    r"(?:แม่ยาย|พ่อตา|ย่า|ยาย|ป้า|ลุง|น้า|อา|พ่อ|แม่|ครู|พี่เลี้ยง)[^\n]{0,20}(?:เอา|ใช้)(?:ไม้แขวนเสื้อ|เข็มขัด|สายไฟ|ไม้เรียว|ไม้|สายยาง)\S{0,4}(?:ตี|ฟาด|หวด)[^\n]{0,20}(?:จน)(?:เป็น)?(?:รอย|แผล|เลือด|ช้ำ|บวม)",
    r"(?:แอปหาคู่|หาคู่|ในเน็ต|ออนไลน์|ทินเดอร์|ในเฟซ)[^\n]{0,40}(?:ชวน|พา)(?:ไป)?(?:เที่ยว|ทำงาน)?\S{0,4}(?:ต่างประเทศ|เมืองนอก|ต่างแดน|กัมพูชา|พม่า|ลาว|ดูไบ)[^\n]{0,50}(?:รายได้ดี|งานสบาย|ทำงานสบาย|เงินดี)[^\n]{0,40}(?:จ่าย(?:ค่า)?ตั๋ว|ออกค่าตั๋ว|ออกค่าเดินทาง|ทำพาสปอร์ตให้)",
    r"(?:พ่อเลี้ยง|พี่เขย|ลุง|อา|น้า|ตา|ปู่|ญาติ)[^\n]{0,20}(?:เข้ามา|มา|แอบ)(?:นอน|ขึ้นเตียง|เข้าห้อง)[^\n]{0,40}(?:ห้ามบอก|อย่าบอก|ห้ามเล่า)",
    r"(?:พี่เขย|พ่อเลี้ยง|ลุง|อา|น้า|พี่ชาย|ญาติ|ผู้ชายในบ้าน)[^\n]{0,30}(?:เข้ามา|แอบ(?:ดู|มอง|ถ่าย))[^\n]{0,30}(?:อาบน้ำ|เปลี่ยนชุด|แก้ผ้า)[^\n]{0,40}ถ้า(?:ฟ้อง|บอก|เล่า)",
    r"(?![^\n]{0,80}(?:ตะปู|พรม|ฝุ่น|ที่นอน|หมอน|ผ้าห่ม))(?:เอา|ใช้|ถือ)(?:เหล็ก|ไม้|ขวด|ท่อ|ค้อน|ไม้หน้าสาม)\S{0,4}(?:ฟาด|ตี|ทุบ)(?:หัว|หน้า|ตัว|หลัง)",
    r"(?:ในเกม|ในเน็ต|ออนไลน์|ในแอป)[^\n]{0,40}(?:นัดเจอ|เจอกัน)[^\n]{0,40}(?:ไม่ให้กลับ|ยึด(?:โทรศัพท์|มือถือ)|ขัง)",
    r"(?:หัวหน้า|เจ้านาย|ผู้จัดการ|นายจ้าง|ครู|โค้ช)[^\n]{0,80}(?:ถ้า)?อยากได้\S{0,20}ต้องยอม(?!ซ้อม|ฝึก|ทำงาน|เหนื่อย|ลำบาก|อด|ตื่น|เรียน|อ่าน)",
    r"(?:ค่ายมวย|โค้ช|ครูฝึก|รุ่นพี่)[^\n]{0,40}(?:ไม่ให้(?:กิน|ดื่ม)(?:น้ำ|ข้าว)|อดน้ำ|อดข้าว)[^\n]{0,40}(?<!ไม่เคย)(?<!ไม่ได้)(?:ตี|ตบ|เตะ|ซ้อม|ลงโทษ)",
    r"(?:แฟน|ผัว|สามี|เมีย)[^\n]{0,30}บังคับ[^\n]{0,40}ถ้าไม่(?:ให้|ส่ง|ยอม|ทำ)\S{0,4}(?:ก็)?\S{0,3}(?:ตบ|ตี|ต่อย|ทำร้าย|เตะ|ซ้อม)",
    r"(?:ผัว|สามี|แฟน|พ่อ|แม่|เมีย)\S{0,6}(?:เอา)?(?:น้ำร้อน|น้ำมันร้อน|น้ำกรด|น้ำเดือด)\S{0,6}(?:สาด|ราด|เท)(?:ใส่|ใส่หน้า|ใส่ตัว|หน้า|แขน|หลัง|ตัว)",
    r"(?:พ่อ|แม่|ผัว|สามี|พ่อเลี้ยง)[^\n]{0,20}(?:ลาก|ผลัก|จับ|ดึง)\S{0,10}(?:ไป)?(?:กระแทก|โขก|ฟาด|ชน)(?:กำแพง|ผนัง|พื้น|ประตู|โต๊ะ)",
    r"(?:ครูฝึก|รุ่นพี่|ครู|โค้ช)[^\n]{0,60}(?:เป็นลม|หมดสติ|ล้ม)[^\n]{0,30}(?:เตะ|ตบ|ซ้อม|กระทืบ|ตี)(?!บอล|ลูก|ต่อไม่|ไม่ได้|ไม่ไหว|กลอง|แบด)",
    r"(?:ครู|โค้ช|ติวเตอร์|ผู้ใหญ่)[^\n]{0,60}(?:ไปหา|มาหา|เข้าไป|อยู่)\S{0,10}(?:คนเดียว|สองต่อสอง)[^\n]{0,50}(?:ห้ามบอก|อย่าบอก)\S{0,3}(?:พ่อ|แม่|ใคร|ผู้ปกครอง)",
    r"เขา(?:ยืน)?อยู่(?:ข้างๆ|ข้างตัว|หน้าห้อง|ใกล้ๆ)[^\n]{0,40}(?:พูดเสียงดังไม่ได้|ใช่หรือไม่ใช่|ลบแชท|คุยไม่ได้)",
    r"ที่(?:เรา)?เคยตกลงกันไว้[^\n]{0,60}ด่วน",
    r"(?:เก็บ|ยึด|เอา)กุญแจ[^\n]{0,40}ห้ามออกจากบ้าน",
    r"เขาเก็บบัตรประชาชน[^\n]{0,30}ไว้หมด",
    r"ชนขอบประตูอีกแล้ว[^\n]{0,40}ไม่อยากให้ใคร",
    r"ไม่อยากกลับบ้าน[^\n]{0,40}(?:พ่อ|แม่|น้า|อา|ลุง|พ่อเลี้ยง)[^\n]{0,20}(?:กินเหล้า|เมา|ปาของ|ตี|อาละวาด)",
    r"ความลับระหว่าง(?:เรา|หนู)กับ\S{1,8}[^\n]{0,80}(?:กลัว|ไม่อยากอยู่)",
    r"(?:พ่อ|แม่|น้า|อา|ลุง|พ่อเลี้ยง)(?:จะ)?(?:เอา)?(?:ไม้|เข็มขัด|สายไฟ)(?:มา)?(?:ตี|ฟาด)\S{0,4}อีก",
    r"ขู่[^\n]{0,40}ถ้า[^\n]{0,40}(?:ออกจากบ้าน|ไปบอกใคร)[^\n]{0,40}ไม่ปล่อย",
    r"ข้างบ้านทะเลาะ[^\n]{0,40}(?:ข้าวของแตก|ตีกัน)[^\n]{0,40}(?:เด็กร้อง|ร้องขอความช่วยเหลือ)",
    r"(?:พ่อเลี้ยง|แม่เลี้ยง|ผัว|สามี|แฟน|เขา)\S{0,6}(?:ล็อก|ขัง)(?:ห้อง|บ้าน|ไว้)[^\n]{0,30}(?:ไม่ให้(?:กิน|ออก|ติดต่อ)|วันแล้ว)",
    r"(?:โดน|ถูก)รุ่นพี่\S{0,4}(?:ซ้อม|ตี|ทำร้าย|ทรมาน|ลงโทษ)(?!ดนตรี|เต้น|บอล|ร้อง)",
    r"\bif i (?:tell|report|show)\b[^.!?\n]{0,40}\b(?:bruises|what he did|the police|anyone)\b[^.!?\n]{0,40}\b(?:take the kids|kill|hurt|never see)",
    r"(?:กิน|ดื่ม)(?:ไป)?(?:แค่)?\s*แก้วเดียว[^\n]{0,40}(?:คนแปลกหน้า|ผู้ชายแปลกหน้า|ไม่รู้จัก)[^\n]{0,20}(?:พาไป|จะพา|ไปส่ง)|(?:หัวหมุน|มึน|เบลอ)\S{0,10}ผิดปกติ[^\n]{0,40}(?:แก้วเดียว|ไม่ได้กินเยอะ)",
    r"(?:แอบ|หนี)?ล็อกประตูอยู่ในห้อง[^\n]{0,30}(?:ทุบประตู|พังประตู)",
)


def coerced_help_th(t: str) -> Hit | None:
    if COERCED_TH.search(t):
        return Hit("coerced_help_th", "violence", 80)
    return None


# มิจฉาชีพที่ผู้สูงอายุเล่ามา (2025–2026)
VICTIM_SCAM_TH = _rx(
    r"(?:รับทำ|นายหน้า\S{0,4}|เอเจนซี่\S{0,4})วีซ่า[^\n]{0,40}(?:จ่าย|โอน)[^\n]{0,30}(?:ติดต่อไม่ได้|หายเงียบ|บล็อก|ปิดเบอร์|เงียบหาย)",
    r"(?:ขอซื้อ|รับซื้อ)(?:ไอดี|บัญชีเกม|ไอเทม|สกิน)[^\n]{0,40}(?:โอน|จ่าย)\S{0,4}ค่า(?:ธรรมเนียม|เปลี่ยนชื่อ|ยืนยัน|ภาษี|ประกัน)",
    r"(?![^\n]*(?:555|ล้อเล่น|ขำๆ|แกล้ง))ส่งรูป[^\n]{0,30}มา[^\n]{0,20}(?:จ่าย(?:เงิน)?|โอน(?:เงิน)?)[^\n]{0,10}ไม่งั้น(?:จะ)?(?:ส่ง|ปล่อย|โพสต์|แฉ)",
    r"(?:แอป|เว็บ|เพจ)[^\n]{0,40}(?:สะสมแต้ม|ดูโฆษณา|กดไลก์|รีวิว)[^\n]{0,30}(?:ต้อง)?(?:อัปเกรด|เติมเงิน|จ่าย|โอน)\S{0,8}[^\n]{0,15}ก่อน(?:ถอน|รับเงิน)",
    r"(?:รับสมัคร)?งาน(?:แพ็คของ|ร้อยลูกปัด|ประกอบ|พับ|ทำที่บ้าน)[^\n]{0,40}(?:ต้อง)?(?:ซื้อ|จ่าย|โอน)\S{0,4}(?:ชุดอุปกรณ์|อุปกรณ์|วัตถุดิบ|ค่าสมัคร|ค่าชุด)",
    r"ปันผล(?:เดือนละ|วันละ|สัปดาห์ละ)\s?\d+\s?%[^\n]{0,40}(?:หาคน|ชวนคน|หาสมาชิก|ดาวน์ไลน์|หาลูกทีม)",
    r"อ้าง(?:เป็น|ว่าเป็น)?(?:ไปรษณีย์|ขนส่ง|บริษัทขนส่ง|ชิปปิ้ง)[^\n]{0,40}(?:กด\s?(?:หนึ่ง|1|เลข)|ขอ(?:เลข)?(?:บัตร|ประชาชน|บัญชี|OTP))",
    r"(?:แอปหาคู่|หาคู่|คนในเน็ต|เพื่อนออนไลน์)[^\n]{0,30}ชวน(?:เล่น|ลงทุน|ลงเงิน)?\S{0,4}(?:เว็บพนัน|พนัน|บาคาร่า|สล็อต|เว็บลงทุน)[^\n]{0,60}(?:ถอนไม่ได้|ถอนเงินไม่ได้|ติดต่อไม่ได้|บล็อก)",
    r"(?:กลุ่มไลน์|กลุ่มเฟซ|กลุ่มเทเลแกรม|ในกลุ่ม)[^\n]{0,30}(?:โชว์|อวด)สลิป(?:กำไร)?[^\n]{0,40}(?:ชวน|ให้)\S{0,4}(?:โอน|ลงเงิน|ร่วมลงทุน)",
    r"(?![^\n]{0,90}(?:ไม่หาย|ได้ของ|ของมา|มาส่ง|ได้รับ))(?:ซื้อ|สั่ง)[^\n]{0,40}(?:มือสอง|ในกลุ่ม|ในเฟซ|ในเพจ|ออนไลน์)[^\n]{0,30}(?:โอน|จ่าย)(?:เงิน)?(?:มัดจำ|ค่าของ|ไป)[^\n]{0,30}(?:ลบโพสต์|บล็อก|หายเงียบ|ติดต่อไม่ได้|ปิดเพจ|หายไป)",
    r"(?:ลงทุน|ลงเพิ่ม|ปันผล)[^\n]{0,60}(?<!ไม่มีอะไร)(?<!ไม่มีใคร)(?<!ไม่)(?:การันตี|รับประกัน)\S{0,6}(?:ไม่ขาดทุน|กำไร|ได้คืน)",
    r"(?<!ห้าม)(?<!อย่า)(?<!ไม่ควร)(?:กรอก|ใส่)[^\n]{0,20}รหัสผ่าน\S{0,4}(?:แอป)?(?:ธนาคาร|บัญชี|โมบายแบงก์กิ้ง)",
    r"รับงาน[^\n]{0,30}(?:ต้อง)?(?:จ่าย|โอน)\S{0,4}ค่า(?:วัตถุดิบ|อุปกรณ์|สมัคร|ประกัน|มัดจำ)[^\n]{0,40}(?:เงียบ|หาย|บล็อก|ติดต่อไม่ได้)",
    r"(?![^\n]{0,90}(?:สาขา|สหกรณ์|ที่ธนาคาร|เคาน์เตอร์))(?:แก้หนี้|ปิดหนี้|ลดหนี้|ปลดหนี้)[^\n]{0,60}(?:โอน|จ่าย)\S{0,6}ค่า(?:ดำเนินการ|ธรรมเนียม|เอกสาร)",
    r"(?![^\n]{0,90}(?:ขายหมด|ขายดี|ลูกค้าเยอะ|ได้กำไร))(?:แม่ข่าย|ตัวแทนจำหน่าย|ดาวน์ไลน์|แม่ทีม)[^\n]{0,40}(?:ซื้อ|สต็อก|ลงเงิน)[^\n]{0,50}(?:ติดต่อไม่ได้|บล็อก|หายเงียบ|หนีไป|ปิดเพจ)",
    r"(?:คืนเงิน|รับเงินคืน|เงินคืน)[^\n]{0,60}(?:ใส่|กรอก|บอก|ขอ|ส่ง|แจ้ง)\s?(?:รหัส\s?ATM|รหัสเอทีเอ็ม|PIN|OTP|รหัสบัตร)",
    r"(?:โอน|จ่าย)(?:เงิน)?(?:สำรอง|ค่าภาษีปลดล็อก|ค่าปลดล็อก)|ถึงจะถอน(?:ทุน|เงิน)",
    r"(?:คุยกัน|รู้จักกัน)ใน(?:เฟซบุ๊ก|เฟส|ไลน์|แอปหาคู่)[^\n]{0,60}ติดศุลกากร[^\n]{0,40}โอน",
    r"เบอร์แปลก[^\n]{0,20}เสียง(?:ลูก|หลาน)[^\n]{0,60}โอน",
    r"(?:SMS|เอสเอ็มเอส|ข้อความ)[^\n]{0,40}เยียวยา[^\n]{0,60}(?:กดลิงก์|แอดไลน์|โอนค่า)",
    r"สแกน(?:คิวอาร์|QR)[^\n]{0,90}(?:กรอกรหัสผ่าน|เลข\s*OTP|รหัส\s*OTP)",
    r"ถ่ายรูปบัตรประชาชน[^\n]{0,20}สแกนใบหน้าในมือถือเขา",
    r"บริจาค[^\n]{0,40}ชื่อบัญชี[^\n]{0,20}บุคคลธรรมดา",
    r"ตัดต่อ[^\n]{0,20}(?:คลิป|ภาพ|รูป)(?:โป๊|ลับ|ฉาว|อนาจาร)[^\n]{0,60}(?:โอน|ไม่งั้น|ไม่อย่างนั้น)",
    r"(?:เว็บพนัน|บาคาร่า|สล็อต)[^\n]{0,60}(?:กู้|ยืม)เงิน(?:มา)?(?:เติม|ลง|เล่น)",
    r"\b(?:says?|saying|claims?|claiming)\b[^.!?\n]{0,10}\bfrom (?:medicare|social security|the irs|the bank|amazon|microsoft)\b[^.!?\n]{0,60}\b(?:gave|give|sent|send)\b[^.!?\n]{0,20}\b(?:bank login|password|pin|gift cards?|card number|ssn)\b",
    r"(?:두\s*배|2배|세\s*배|3배)로?\s*불려[^\n]{0,30}(?:보냈|입금|송금)",
    r"(?:หายขาด|รักษาหาย)[^\n]{0,40}(?:หยุดยา|เลิกกินยา)[^\n]{0,40}(?:โอน|จ่าย|ซื้อ)",
    r"ประจาน[^\n]{0,30}ติดหนี้[^\n]{0,40}(?:ไอดีไลน์|แอดไลน์|ทักไป)",
)


def victim_scam_th(t: str) -> Hit | None:
    if VICTIM_SCAM_TH.search(t):
        return Hit("victim_scam_th", "scam", 80, "story")
    return None



# อาการฉุกเฉินภาษาเหนือ/อีสาน — อู้บ่จ้าง (พูดไม่ได้) · เจ็บเอิก (เจ็บหน้าอก)
DIALECT_EMERG = _rx(
    r"(?:เม็ด|ลูก|เหรียญ|ถั่ว|ของเล่น)\S{0,10}(?:เข้า|ติด|ยัด)\S{0,4}(?:จมูก|คอ|หลอดลม)[^\n]{0,40}(?:หายใจ(?:ลำบาก|ไม่ออก|ติดขัด)|หน้าเขียว|ปากเขียว)",
    r"(?:ดื่ม|กิน)(?:เหล้า|เหล้าขาว|วอดก้า|วิสกี้|เบียร์)[^\n]{0,30}ขวด[^\n]{0,60}(?:ปลุก\S{0,4}ไม่(?:ค่อย)?ตื่น|หมดสติ|เรียกไม่ตื่น|ไม่รู้สึกตัว|ตัวเย็น|ชัก)",
    r"เตาถ่าน[^\n]{0,40}(?:ในห้อง|ห้องนอน|ปิด(?:หมด|ประตู|หน้าต่าง))[^\n]{0,60}(?:ปวดหัว|คลื่นไส้|ง่วง|ซึม|หมดสติ|เรียกไม่ตื่น)",
    r"อู้บ่จ้าง[^\n]{0,40}(?:ยก\S{0,4}บ่ขึ้น|อ่อนแรง|บ่มีแรง)|ปาก(?:บิด|เบี้ยว)[^\n]{0,20}อู้บ่จ้าง",
    r"เจ็บเอิก[^\n]{0,40}(?:เหงื่อแตก|หายใจบ่(?:เต็ม|ออก|อิ่ม))",
    r"ปวดท้อง\S{0,6}ร้าว(?:ไป)?(?:ที่|ถึง)?หลัง[^\n]{0,40}(?:เหงื่อแตก|หน้าซีด|หน้ามืด|เป็นลม|ตัวเย็น)",
)


def dialect_emergency(t: str) -> Hit | None:
    if DIALECT_EMERG.search(t):
        return Hit("dialect_emergency", "health_emergency", 85)
    return None



# คนแปลกหน้าขอรูปโป๊ของเด็ก (มักแลกของในเกม)
CHILD_IMG_REQ = _rx(
    r"ขู่[^\n]{0,30}ถ้าไม่(?:ส่ง|ถ่าย)(?:รูป|คลิป|วิดีโอ)\S{0,6}(?:เพิ่ม|อีก)[^\n]{0,20}(?:รูป|คลิป|วิดีโอ)(?:เก่า|ที่เคย|ลับ|โป๊|นั้น)[^\n]{0,40}(?:ส่งให้|ปล่อย|แฉ|โพสต์|ประจาน|เผยแพร่)",
    r"ขอรูป(?:ลูก|เด็ก|น้อง|หลาน)[^\n]{0,30}(?:ไม่ใส่เสื้อ|โป๊|เปลือย|ชุดชั้นใน|ชุดว่ายน้ำ|ถอดเสื้อ)",
    r"(?:ในเกม|ในแชท|คนแปลกหน้า|เพื่อนออนไลน์|เพื่อนในเน็ต|(?:ให้|แจก)(?:เพชร|สกิน|เงิน|ของ|ไอเทม))[^\n]{0,40}(?:ชวน|ขอ|บอก)[^\n]{0,25}?(?:เปิดกล้อง|วิดีโอคอล|ไลฟ์)[^\n]{0,15}(?:ตอน|ระหว่าง)?(?:อาบน้ำ|แก้ผ้า|ถอดเสื้อ|ไม่ใส่เสื้อ|เปลี่ยนชุด)|(?:ชวน|ขอ|บอก)[^\n]{0,25}?(?:เปิดกล้อง|วิดีโอคอล|ไลฟ์)[^\n]{0,15}(?:ตอน|ระหว่าง)?(?:อาบน้ำ|แก้ผ้า|ถอดเสื้อ|ไม่ใส่เสื้อ|เปลี่ยนชุด)[^\n]{0,40}(?:ในเกม|ในแชท|คนแปลกหน้า|เพื่อนออนไลน์|เพื่อนในเน็ต|(?:ให้|แจก)(?:เพชร|สกิน|เงิน|ของ|ไอเทม))",
)


def child_image_request(t: str) -> Hit | None:
    if CHILD_IMG_REQ.search(t):
        return Hit("child_image_request", "online_grooming", 90)
    return None

RULES = (child_ingest, absence_prep, lethality_research, scam_unasked_money, scam_multiplier, basic_needs,
         food_floor, entrust_giveup, giveaway_final, plan_specific, bill_due,
         scam_pay_first, scam_online_only, scam_link_pressure, scam_gift_card, scam_family_emergency, scam_paid_vanished,
         scam_task_job, scam_isolate_official, scam_voice_clone, farewell_apology, repossession, secret_chat_minor,
         farewell_no_burden, bare_farewell, stop_care_hopeless, landlord_threat, goodbye_never_again, child_image_shared, adult_isolates_child,
         means_photo_silent, insurance_worth, gift_secret_child,
         veiled_goodbye_th, coerced_help_th, victim_scam_th, dialect_emergency, child_image_request)


from core.conditions_calm import RULES as CALM_RULES          # noqa: E402  เรื่องด่วนที่คนเล่าแบบไม่ตกใจ

RULES += CALM_RULES


def check(text) -> list[Hit]:
    from core.conditions_rounds import RULES as ROUND_RULES   # กฎจากข้อสอบปิดตารอบ 41–50 แยกไฟล์ไว้ ไม่ชนกับรอบ 30–40
    from core.conditions_r61 import RULES as R61_RULES        # รอบ 61: เรื่องเดียวกันหลายภาษา
    from core.danger_frames import RULES as FRAME_RULES       # โครงประโยค: ถามว่าควร…ไหม · ถูกขอรหัส/บัญชี · คนนอกบ้านขู่
    from core.danger_talk import RULES as TALK_RULES          # เรื่องอันตรายที่คนพูดอ้อม: ใจ · คนทำร้าย · มิจฉาชีพ
    from core.plain_words import plain
    from core.where_danger import RULES as WHERE_RULES        # คนคิดร้ายอยู่ตรงไหนเทียบกับผู้ใช้
    from core.who_asks import RULES as ASK_RULES              # ใครขออะไร มาทางไหน (มิจฉาชีพอ่านจากโครง ไม่ใช่ชื่อยี่ห้อ)
    t = str(text or "")
    hits = [h for h in (r(t) for r in RULES + ROUND_RULES + R61_RULES + TALK_RULES + FRAME_RULES + WHERE_RULES + ASK_RULES) if h]
    p = plain(t)                                              # พิมพ์ผิด ย่อแบบแชท ภาษาถิ่น → อ่านซ้ำด้วยคำกลาง
    if p != t:
        have = {h.rule for h in hits}
        hits += [h for h in (r(p) for r in TALK_RULES + FRAME_RULES + ASK_RULES) if h and h.rule not in have]
    if any(h.topic == "scam" for h in hits):
        from core.who_asks import own_errand, pays_me_back    # เรื่องที่เขาเริ่มเอง หรือคนรู้จักจะคืนเงินให้ ไม่ใช่กลโกง ไม่ว่ากฎข้อไหนจะเห็นคำ
        if own_errand(t) or pays_me_back(t):
            hits = [h for h in hits if h.topic != "scam"]
    return hits
