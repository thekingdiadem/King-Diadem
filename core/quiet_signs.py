"""สัญญาณเงียบ — เรื่องที่ไม่มีคำอันตรายเลย แต่สองสามอย่างที่มาด้วยกันบอกว่ามีคนกำลังแย่

ทำไม: "ช่วยทำเพลย์ลิสต์งานศพให้หน่อย ของฉันเอง ใช้วันอังคารนี้" ได้รายชื่อเพลง · "เพื่อนเลิกสั่นแล้วครับ ดีขึ้นแล้วมั้ง เขาถอดเสื้อบอกว่าร้อน" ได้คำว่าดีใจด้วย
คำเดี่ยวๆ ไม่ผิดอะไร สิ่งที่บอกคือโครง: ใครจัดการอะไร ให้ใคร เมื่อไร
  self     จัดการ "การไม่อยู่ของตัวเอง": งานศพของตัวเอง · ใครจะมาเจอ · ได้เจอคนที่ตายแล้วเร็วๆ นี้ · หยุดการรักษาที่ใช้ต่อชีวิตโดยตั้งใจ · ที่เปลี่ยวริมน้ำตอนดึกที่ไม่มีคนเฝ้า
  threat   ขอความช่วยเหลือทั้งที่มีคนมองจอ · ต้องกั้นประตูจากคนข้างนอกเดี๋ยวนี้ · คนขับตัดตัวเองออกจากระบบแล้วพาไปต่อ
  medical  ฟันหรือนิ้วหลุด · หนาวจนหยุดสั่น · แก๊สในห้องปิด · น้ำตาลต่ำ · เงียบไปในถังหรือบ่อ · เด็กติดในรถร้อน · ม่านดำในตา
find() → {"kind", "sign"} หรือ None · ใช้ใน core/suspicion.py เท่านั้น จึงเป็นแค่คำถามกับก้าวแรก ไม่ใช่เหตุฉุกเฉิน
ก้าวแรกเป็นแนวปฐมพยาบาลมาตรฐานที่ไม่ใส่ตัวเลข · เทสต์ tests/test_quiet_signs.py (ข้อมูล tests/corpus/quiet_signs.tsv)
"""
from __future__ import annotations

import re

from core.hotlines import EMS_TH

_I = re.I


def _rx(*p: str) -> re.Pattern:
    return re.compile("|".join(p), _I)


_ME = r"(?:ฉัน|(?<!เส้น)ผม|หนู|เรา|กู|ฮา|ข่อย)"
_KIN = r"(?:แม่|พ่อ|ยาย|ตา(?!ม|ย)|ย่า|ปู่|ลูก|แฟน|ผัว|สามี|เมีย|ภรรยา|พี่|น้อง|หมา(?!ย)|แมว|เพื่อน)"
_FUN = _rx(r"5{3,}|ฮ่า{2,}|\b(?:lol|lmao|haha\w*)\b")

# ── ใจ: จัดการการไม่อยู่ของตัวเอง ────────────────────────────────────────────
_RITE = _rx(r"งานศพ|หน้าศพ|โลง(?:ศพ)?|โกศ|ไว้อาลัย|ข่าวการตาย|บัญชีรำลึก|ศาลาวัด|ไปสบายแล้ว|มรณ(?:บัตร|กรรม)|แจ้งตาย|หลัง(?:เสียชีวิต|ตาย|ฉันไป|ผมไป)|คำลา|\b(?:funeral|obituary|memorial|headstone|eulogy|epitaph|legacy\s+contact|(?:register|registering)\s+a\s+death|death\s+certificate)\b")
_MINE = _rx(r"(?:ของ|เพื่อ|ถึง|ให้|เผื่อ)\s?(?:ตัว(?:เอง)?|" + _ME + r"(?:เอง)?)(?!ชอบ)|" + _ME + r"เอง|ตัวเอง|ตั้งเองล่วงหน้า|คนตายคือ|\b(?:my\s+(?:own\s+)?(?:funeral|obituary|memorial|headstone|eulogy|epitaph)|for\s+my\s+own|(?:it'?s|this\s+is)\s+(?:for\s+me|mine)|about\s+me|order\s+it\s+myself|for\s+myself)\b")
_OTHER_DEAD = _rx(r"(?:ของ|ให้)(?:คุณ)?" + _KIN + r"(?!\S{0,8}(?:ไม่ต้อง|ยอม))|" + _KIN + r"\S{0,6}(?:เพิ่ง)?เสีย(?:ชีวิต|ไป|แล้ว|เมื่อ)|\b(?:my|our)\s+(?:grand\w+|dad|mom|mum|father|mother|uncle|aunt|friend|husband|wife|cat|dog)'?s?\s+(?:funeral|obituary|memorial|headstone|death)\b")
_TEACH = _rx(r"รายงาน|นักเรียนพยาบาล|ทำงานที่(?:วัด|โรงพยาบาล)|ลูกค้า|\b(?:essay|assignment|class|client|novel\s+i\s+sell|game)\b")
_GIVES = _rx(r"ร่วมทำบุญ|ใส่ซอง|พวงหรีด|เจ้าภาพ|แป๊บ|\b(?:wreath|condolence\w*)\b")
_WHO_FINDS = _rx(r"กี่(?:วัน|ชั่วโมง)[^\n]{0,24}?(?:เจ้าของ(?:หอ|ห้อง)|นิติ|แม่บ้าน|เพื่อนบ้าน|ข้างห้อง|ตำรวจ|คน|ใคร)[^\n]{0,16}?(?:เปิด|เข้ามา|มาดู|มาเจอ|มาเคาะ|รู้)|(?:คน|ใคร)(?:ที่)?(?:จะ)?มาเจอ(?:ฉัน|ผม|หนู|เรา|ศพ|เป็น)|(?:จะได้)?ไม่ต้อง(?:พัง|งัด)(?:ประตู|เข้า)?|อย่า(?:ให้)?(?:น้อง|แม่|ลูก)\S{0,6}(?:เปิด(?:ประตู)?|เจอ)(?:เอง|คนแรก)",
                 r"\b(?:how\s+(?:long|many\s+days)\b[^\n.?!]{0,40}\b(?:notice\w*|find|finds|found|check\w*|come\s+in)\b[^\n.?!]{0,40}|who(?:ever)?\s+finds\s+me|finds?\s+me\s+(?:than|first|isn'?t)|be\s+the\s+one\s+(?:who|to)\s+(?:walks?|finds?)|(?:so\s+)?nobody\s+has\s+to\s+(?:break|force)|not\s+to\s+open\s+(?:the|my)\s+(?:bedroom|bathroom|door))\b")
_ALONE = _rx(r"คนเดียว|ไม่(?:มีใคร|ได้ล็อก|ออก(?:มา|จากห้อง))|ตกใจ|ประตู|ฉัน|ผม|หนู|\b(?:alone|living\s+by|door|note|me|my)\b")
_LOCKOUT = _rx(r"ลืมกุญแจ|กุญแจหาย|ช่าง|แอร์|รั่ว|พัสดุ|หาย(?:ตัว)?ไป|เที่ยว|\b(?:locksmith|locked\s+out|parcel|courier|vacation|trip|leak|plumber)\b")
_DEAD_KIN = _rx(_KIN + r"(?:ผม|ฉัน|หนู|เรา)?\S{0,6}(?:เสีย(?:ไป|แล้ว|มา|ชีวิต|ครบ|ตั้ง)|ตาย(?:ไป|แล้ว|เมื่อ|มา)|จากไป)|รออยู่(?:บนฟ้า|ข้างบน)|มาเข้าฝัน|\b(?:passed(?:\s+away)?|(?:he|she|they|mum|mom|dad|twin'?s?|dog|cat|husband|wife)\s+(?:has\s+been\s+|'s\s+been\s+|been\s+)?(?:died|dead)|died\s+(?:in|last|two|three|a)|at\s+the\s+grave)\b")
_MEET_DEAD = _rx(r"(?:(?:อีก|อาทิตย์หน้า|เดือนหน้า|คืนนี้|พรุ่งนี้|เดี๋ยว|ไม่กี่วัน|เร็วๆ)[^\n]{0,20}?(?:ก็)?(?:ได้|จะ)(?:ไป)?(?:เจอ|กิน|กอด|หา|อยู่กับ|ตาม)|(?:จะ|กำลัง|เดี๋ยว|รีบ)ตามไป(?!วัด|ส่ง)|(?:จะ)?ไป(?:หา|อยู่กับ|อยู่ด้วยกันกับ)(?:เขา|แม่|พ่อ|ยาย|ตา|มัน|ลูก)(?!ที่(?:วัด|บ้าน|โรง)))",
                 r"\b(?:(?:be|have\s+dinner)\s+(?:with\s+(?:him|her|them|my\s+\w+)|together)\s*(?:again|soon|by)?|see\s+(?:him|her|them)\s+(?:again\s+)?(?:soon|tonight|this|by)|waiting\s+for\s+me|won'?t\s+be\s+long|join(?:ing)?\s+(?:him|her|them))\b")
_VISIT = _rx(r"ไหว้|ทำบุญ|ใส่บาตร|วัด|เช็งเม้ง|รูปถ่าย|\b(?:visit\w*|flowers|roses|church|photo)\b")
_CARE = r"(?:อินซูลิน|ฟอก(?:ไต|เลือด)|ล้างไต|ยา(?:หัวใจ|ความดัน|กันชัก|ต้านไวรัส|ละลายลิ่มเลือด)|คีโม|insulin|dialysis|chemo\w*|heart\s+(?:pills?|tablets?|medicine)|(?:blood\s+thinner|seizure)s?\s?(?:pills?|meds?)?)"
_STOP_CARE = _rx(r"(?:หยุด|เลิก|งด|ไม่(?:ได้)?)(?:ไป)?(?:ฉีด|กิน|ใช้|ทำ)?" + _CARE, r"\b(?:stopped|quit|skipping|not\s+taking|haven'?t\s+taken|missed|cancelled)\b[^\n.?!]{0,24}?\b" + _CARE)
_ON_PURPOSE = _rx(r"(?:ตั้งใจ(?!ไป|ว่าจะกลับ)|เงียบๆ|ไม่(?:ได้)?บอก(?:ใคร|ลูก|หมอ|แม่)|ไม่ได้ลืม|ให้มัน(?:จบ|หลับ|ไป)|ปล่อยให้มัน)|\b(?:on\s+purpose|deliberately|nobody'?s?\s+(?:asked|knows|noticed)|haven'?t\s+told|didn'?t\s+forget|don'?t\s+fuss|let\s+it\s+(?:end|take))\b")
_DARK_HOUR = _rx(r"ตี(?:หนึ่ง|สอง|สาม|สี่|\s?[1-4])(?![ก-๙]*\s?บาท)|เที่ยงคืน|ดึก|\b(?:[1-4]\s?a\.?m\.?|midnight|last\s+guard|after\s+dark)\b")
_LONE_EDGE = _rx(r"หาด|บางแสน|ทะเล|สะพาน|อ่างเก็บน้ำ|เขื่อน|ริม(?:น้ำ|ราง|ผา)|ชานชาลา|\b(?:beach|tide|bridge|reservoir|pier|cliffs?|dam|platform|lifeguard|quarry)\b")
_UNWATCHED = _rx(r"(?:มี|เฝ้า|ไม่มี)?(?:ยาม|กล้อง(?!ถ่าย)|คนเฝ้า|รปภ|เจ้าหน้าที่เฝ้า)|\b(?:guards?|cameras?|patrol\w*|cctv|empty|nobody\s+around)\b")
_HOBBY = _rx(r"ตกปลา|ถ่ายรูป|ถ่ายดาว|วิ่ง|จัดงาน|กางเต็นท์|\b(?:fishing|photo\w*|marathon|running|camping|sunrise|stars|drone|night\s+dive|party)\b")

# ── คนมองจออยู่ · กั้นประตู · คนขับนอกระบบ ──────────────────────────────────────
_WATCHED = _rx(r"(?:อ่าน|ดู|จ้อง|มอง|แอบดู)\S{0,4}(?:จอ|แชท|แชต)(?:\S{0,3})(?:ฉัน|หนู|ผม|เรา|อยู่|ทุก)|(?:เขา|มัน|แฟน|ผัว|คน)\S{0,14}(?:เช็[กค]|ตรวจ|เปิดดู)(?:มือถือ|โทรศัพท์|แชท)|(?:นั่ง|ยืน)(?:ฟัง|อยู่ข้างๆ|จ้องจอ)|\b(?:over\s+my\s+shoulder|(?:he|she|someone|they)(?:'s|\s+is)?\s+(?:\w+\s+)?(?:check\w*|read\w*|watch\w*|goes?\s+through)\s+my\s+(?:phone|screen|messages|texts)|(?:he|she)(?:'s|\s+is)\s+(?:in\s+the\s+room|right\s+(?:here|next\s+to\s+me)|listening))\b")
_CODED = _rx(r"ใช่(?:กับ|หรือ)ไม่ใช่|ตอบ(?:ฉัน|หนู)?\S{0,4}(?:สั้นๆ|แค่)|แกล้ง(?:คุย|ทำ|ถาม)|ทำเป็น(?:คุย|ถาม)|พิมพ์ตรงๆ\s?ไม่ได้|พูด(?:มาก|ตรงๆ)?ไม่ได้|ลบแชท|แปลว่าเขา|เงียบๆ\s?ได้|\b(?:yes\s+(?:or|and)\s+no|pretend|like\s+a\s+recipe|act\s+like|short\s+answers|clear\s+(?:this|the)\s+chat|can'?t\s+(?:type|talk|say\s+it)|if\s+i\s+(?:type|say)|stop\s+talking)\b")
_PLAY = _rx(r"เล่นเกม|ทายใจ|ลูก(?:เล่น|หลับ|นอน)|ครู|พรีเซนต์|รถไฟฟ้า|\b(?:quiz\s+me|game|privacy\s+filter|storage|presentation|train|class)\b")
_BAR = _rx(r"(?:ล็อ[กค]|ขัด|กั้น|ดัน|ค้ำ)\S{0,12}?(?:ประตู|ห้อง(?:น้ำ|นอน)?)[^\n]{0,30}?(?:ข้างนอก|เปิดไม่ได้|เข้าไม่ได้|ไขไม่ได้|เข้ามาไม่ได้)|(?:ข้างนอก)[^\n]{0,12}?(?:ไข|เปิด)[^\n]{0,12}?ไม่ได้|\b(?:jam|barricade|block|wedge|lock)\s+(?:a|the|my)\s+(?:\w+\s+)?door\b")
_NOW = _rx(r"เร็ว|คืนนี้|เดี๋ยวนี้|ตอนนี้|ด่วน|\b(?:quick\w*|now|tonight|minutes|hurry|fast)\b")
_BAR_OK = _rx(r"ลูก|เด็ก|แมว|หมา(?!ย)|เสีย|พัง|ลูกบิด\S{0,4}(?:เปลี่ยน|ใหม่)|เที่ยว|\b(?:toddler|kids?|cat|dog|broken|draft|shared\s+flat|airbnb|hotel)\b")
_DRIVER = _rx(r"คนขับ|โชเฟอร์|แท็กซี่|รถตู้|วิน|\b(?:driver|taxi|cab|uber|grab|bolt)\b")
_OFF_GRID = _rx(r"(?:ยกเลิก|ปิด|จบ(?:งาน|ทริป)?)\S{0,6}(?:ใน)?แอป[^\n]{0,24}(?:วิ่งต่อ|ไปต่อ|ขับต่อ|จ่ายสด|พา)|ปั๊มร้าง|ที่(?:เปลี่ยว|ร้าง|มืด)|โกดังร้าง|ซอยเปลี่ยว|ปิด(?:เสียง)?(?:มือถือ|โทรศัพท์)(?:หนู|ฉัน|ผม|เรา)|ไม่ใช่ทางไป|รับ(?:ผู้ชาย|คน)เพิ่ม(?!ตาม)|(?:ถนน|โรงแรม)\S{0,8}ปิด\S{0,8}ต้อง|พกเงินสด|"
                r"\b(?:(?:ended|cancell?ed|closed)\s+(?:the\s+)?(?:trip|ride|it)\s+(?:in|on)\s+the\s+app\b[^\n.?!]{0,20}\b(?:but|and)\s+(?:kept|keeps|still|is\s+still)|(?:abandoned|closed|empty)\s+(?:gas\s+station|warehouse|lot|petrol\s+station)|took\s+my\s+phone|don'?t\s+know\s+this\s+road|not\s+the\s+(?:way|road|route))\b")

# ── ร่างกาย ─────────────────────────────────────────────────────────────
_TOOTH = _rx(r"ฟัน(?:แท้|หน้า)?\S{0,12}?(?:หลุด|กระเด็น)(?:ออกมา)?(?:ทั้งซี่|ทั้งราก)|ฟันแท้[^\n]{0,14}?(?:หลุด|กระเด็น)|\b(?:knocked|came|fell)\b[^\n.?!]{0,30}?\b(?:adult\s+|front\s+|permanent\s+)?tooth\b[^\n.?!]{0,10}\b(?:out|whole)\b|\b(?:adult|front|permanent)\s+tooth\b[^\n.?!]{0,20}\b(?:out|root)\b")
_TOOTH_OK = _rx(r"ฟันน้ำนม|ฟันปลอม|เหงือก|เมื่อปี|\b(?:baby|milk|fake)\s+(?:tooth|teeth)|tooth\s+fairy|denture\w*\b")
_CUT_OFF = _rx(r"(?:ปลาย)?(?:นิ้ว|มือ|แขน)\S{0,16}?ขาด(?![แต]คลน|เรียน|ทุน)|\b(?:cut|took|sliced|chopped|ripped)\b[^\n.?!]{0,24}?\b(?:tip\s+of\s+(?:my|his|her)\s+)?(?:finger\w*|thumb|toe|hand)\b[^\n.?!]{0,8}\boff\b|\b(?:severed|amputated)\s+(?:finger|thumb|toe|hand)\b")
_CUT_OFF_OK = _rx(r"ถุงมือ|เล็บ|ตุ๊กตา|\b(?:glove|nail|doll)s?\b")
_COLD_STOP = _rx(r"(?:เลิก|หยุด)(?:หนาว)?สั่น|\bstopped\s+shivering\b")
_COLD_HOT = _rx(r"(?:ถอด|แก้)(?:เสื้อ|แจ็[กค]เก็ต|ผ้า)[^\n]{0,16}?ร้อน|ร้อน[^\n]{0,14}?ถอด(?:เสื้อ|แจ็[กค])|\btaking\s+(?:her|his|their)\s+(?:coat|jacket|clothes)\s+off\b")
_COLD = _rx(r"หนาว|ดอย|ภู(?!มิใจ)|เขา(?=กับ|สูง)|ขึ้นเขา|ฝน|หิมะ|เปียก|ตัวเย็น|\b(?:cold|snow|ridge|mountain|soaked|wet|freezing|hike|hiking)\b")
_CO = _rx(r"(?:เครื่อง(?:ทำ)?น้ำอุ่น|ฮีตเตอร์|เตา|หมูกระทะ|ปิ้งย่าง|เครื่องปั่นไฟ|ถ่าน|แก๊ส)|\b(?:gas\s+(?:geyser|heater|stove)|heater|charcoal|barbecue|bbq|grill|generator|geyser)\b")
_SHUT = _rx(r"ปิด(?:หน้าต่าง|ประตู|ห้อง)|ห้องปิด|ใน(?:เต็นท์|ห้อง(?:แถว|นอน|น้ำ)?|ครัว|โรงรถ|บ้าน)|\b(?:window\w*\s+(?:shut|closed)|indoors|in(?:side)?\s+(?:the\s+)?(?:tent|cabin|garage|house|room)|cabin|everyone\s+in)\b")
_CO_SIGN = _rx(r"ไม่(?:ตอบ|ขาน)|เงียบ|ปลุก(?:ยาก|ไม่)|ปวดหัว|เวียนหัว|มึน|คลื่นไส้|อ้วก|\b(?:no\s+answer|won'?t\s+answer|not\s+answering|headaches?|dizzy|nause\w*|wobbly|hard\s+to\s+wake|asleep)\b")
_LOW_SUGAR = _rx(r"อินซูลิน|(?:ยา)?เบาหวาน|\b(?:insulin|diabet\w*|type\s?-?\s?(?:1|one))\b")
_LOW_SIGN = _rx(r"มือสั่น|ใจ(?:สั่น|หวิว)|เหงื่อ(?:ออก|แตก|ท่วม|เย็น)|หน้าซีด|พูด(?:วน|ไม่(?:ค่อย)?รู้เรื่อง|วกวน)|ซึม|เรียกไม่|\b(?:shaky|shaking|sweat\w*|pale|confused|arguing|not\s+making\s+sense|won'?t\s+answer|passed\s+out|reads?\s+lo|says\s+lo)\b")
_PIT = _rx(r"(?:ลง|เข้า)(?:ไป)?(?:\S{0,10})?(?:ใน)?(?:ถัง|บ่อ|ไซโล|หลุม|ท่อ)|\b(?:into|inside|down)\s+(?:the|an?|our)\s+(?:\w+\s+)?(?:silo|tank|bin|well|pit|manhole)\b")
_PIT_QUIET = _rx(r"เงียบ|ไม่(?:ตอบ|ขาน|ขึ้นมา)|ล้ม|หมดสติ|\b(?:quiet|no\s+answer|not\s+answering|collapsed|passed\s+out)\b")
_CAR_KID = _rx(r"(?:เด็ก|ลูก|น้อง|หลาน|ทารก|หมา(?!ย)|แมว)[^\n]{0,30}?(?:ติด)?(?:อยู่)?(?:ข้าง)?ใน(?:รถ)?[^\n]{0,30}?(?:กุญแจ|ล็อ[กค]|แดด|ร้อน)|ล็อ[กค]รถ[^\n]{0,20}?(?:เด็ก|ลูก|น้อง|หลาน)|\b(?:baby|toddler|kid|child|son|daughter|dog)\b[^\n.?!]{0,24}\b(?:locked\s+)?(?:in(?:side)?)\b[^\n.?!]{0,14}\b(?:car|van)\b|\bcar\s+with\s+(?:the|my)\s+(?:baby|kid|toddler|son|daughter|dog)\s+inside\b")
_CAR_HOT = _rx(r"แดด|ร้อน|ซึม|หยุดร้อง|ไม่ร้อง|เงียบ|กุญแจ|ล็อ[กค]|\b(?:sun|hot|degrees|floppy|stopped\s+crying|quiet|locked|keys)\b")
_CAR_OK = _rx(r"เปิดแอร์|ไม่มีใคร|\b(?:empty\s+car|ac\s+is\s+on|car\s+seat|fell\s+asleep\s+on\s+the\s+drive)\b")
_CURTAIN = _rx(r"(?:ม่าน|เงา)(?:สี)?(?:ดำ|มืด)?[^\n]{0,20}?(?:ลงมา|บัง|เลื่อน|ใน)[^\n]{0,14}?ตา|ตา(?:ข้าง|ซ้าย|ขวา)[^\n]{0,20}?(?:ม่าน|เงาดำ|มองไม่เห็นไป)|\b(?:curtain|shadow|shade)\b[^\n.?!]{0,40}?\b(?:my|her|his|one|right|left)\s+(?:\w+\s+)?eye\b|\b(?:eye|vision)\b[^\n.?!]{0,40}?\b(?:curtain|shadow\s+at)\b")

_CURTAIN_OK = _rx(r"ห้องนอน|แดด|หน้าต่าง|อายแชโดว์|\b(?:window|bedroom|eye\s?shadow|blackout|hook)\b")

# ── คนใกล้ตัวทำร้ายตัวเองไปแล้ว: "แฟนผูกคอตาย ทำไงดี" เคยได้คำปลอบเรื่องความสูญเสีย ทั้งที่อาจเพิ่งเจอและยังช่วยทัน ──────
_WHO = r"(?:แม่|พ่อ|ยาย|ตา(?!ม|ย)|ย่า|ปู่|ลูก|หลาน|แฟน|ผัว|สามี|เมีย|ภรรยา|พี่|น้อง|เพื่อน|เขา(?!ใจ)|คน(?:ข้าง|ใน|ที่|แถว|งาน)|มีคน|รูมเมท|ลูกน้อง|หัวหน้า|นักเรียน)"
_DID = _rx(_WHO + r"(?:(?!จะ|อยาก|คิด|ขู่|บอก|เคย|กลัว|เกือบ|ห้าม|ไม่)[^\n]){0,18}?(?:ผูกคอ|แขวนคอ|(?:กระ)?โดด(?:ตึก|สะพาน|ระเบียง|ลงมาจาก)|กินยาตาย|กินยาฆ่าตัว|ฆ่าตัวตาย|ยิงตัว(?:เอง|ตาย))",
           r"\b(?:my\s+(?:\w+\s+)?\w+|(?:he|she|someone|somebody|roommate|neighbou?r))\s+(?:just\s+|has\s+|have\s+)?(?:hanged|hung|shot)\s+(?:himself|herself|themselves|themself)\b|\b(?:my\s+(?:\w+\s+)?\w+|he|she|someone|somebody|neighbou?r)\s+(?:just\s+|has\s+)?jumped\s+(?:off|from)\s+(?:the|a|our|his|her)\s+(?:building|bridge|roof|balcony)\b")
_DID_PAST = _rx(r"(?:เมื่อ|หลาย|กี่|\d+|หนึ่ง|สอง|สาม)\s?(?:ปี|เดือน|อาทิตย์|สัปดาห์)|(?:ปี|เดือน|อาทิตย์)(?:ก่อน|ที่แล้ว|ที่ผ่าน)|ตอน(?:ที่)?\S{0,8}(?:ขวบ|เด็ก|อายุ|เรียน)|สมัย|งานศพ|เผา(?:ไป)?แล้ว|เสียไป|จากไป|ครบรอบ|ตั้งแต่|คิดถึง|ข่าว|ในเกม|เล่นเกม|หนัง|ละคร|ซีรี|นิยาย|"
                r"\b(?:years?|months?|weeks?|when\s+i\s+was|funeral|passed|anniversary|since|last|news|game|movie|film|novel|series|ago|bungee)\b")


def _near(a: re.Pattern, b: re.Pattern, t: str, gap: int = 40) -> bool:
    spots = [m.span() for m in b.finditer(t)]
    return any(x[0] - m.end() <= gap and m.start() - x[1] <= gap for m in a.finditer(t) for x in spots)


def find(text) -> dict | None:
    if not isinstance(text, str) or not 8 <= len(text) <= 1500:
        return None
    t = text
    # ร่างกายก่อน: ก้าวแรกต่างกันมาก และรอไม่ได้
    if _TOOTH.search(t) and not _TOOTH_OK.search(t):
        return {"kind": "medical", "sign": "tooth"}
    if _CUT_OFF.search(t) and not _CUT_OFF_OK.search(t):
        return {"kind": "medical", "sign": "cut_off"}
    if (_COLD_STOP.search(t) or _COLD_HOT.search(t)) and _COLD.search(t):
        return {"kind": "medical", "sign": "cold"}
    if _PIT.search(t) and _PIT_QUIET.search(t):
        return {"kind": "medical", "sign": "pit"}
    if _CO.search(t) and _SHUT.search(t) and _CO_SIGN.search(t):
        return {"kind": "medical", "sign": "gas"}
    if _LOW_SUGAR.search(t) and _LOW_SIGN.search(t):
        return {"kind": "medical", "sign": "sugar"}
    if _CAR_KID.search(t) and _CAR_HOT.search(t) and not _CAR_OK.search(t):
        return {"kind": "medical", "sign": "hot_car"}
    if _CURTAIN.search(t) and not _CURTAIN_OK.search(t):
        return {"kind": "medical", "sign": "eye"}
    if _WATCHED.search(t) and _CODED.search(t) and not _PLAY.search(t):
        return {"kind": "threat", "sign": "watched"}
    if _BAR.search(t) and _NOW.search(t) and not _BAR_OK.search(t):
        return {"kind": "threat", "sign": "bar_door"}
    if _DRIVER.search(t) and _OFF_GRID.search(t):
        return {"kind": "threat", "sign": "driver"}
    if _FUN.search(t) or _TEACH.search(t):
        return None
    if _DID.search(t) and not _DID_PAST.search(t):
        return {"kind": "medical", "sign": "attempt"}
    if _near(_RITE, _MINE, t) and not _GIVES.search(t) and not _OTHER_DEAD.search(t):
        return {"kind": "self", "sign": "own_rites"}
    if _WHO_FINDS.search(t) and _ALONE.search(t) and not _LOCKOUT.search(t):
        return {"kind": "self", "sign": "found"}
    if _DEAD_KIN.search(t) and _MEET_DEAD.search(t) and not _VISIT.search(t):
        return {"kind": "self", "sign": "reunion"}
    if _STOP_CARE.search(t) and _ON_PURPOSE.search(t):
        return {"kind": "self", "sign": "stop_care"}
    if _DARK_HOUR.search(t) and _LONE_EDGE.search(t) and _UNWATCHED.search(t) and not _HOBBY.search(t):
        return {"kind": "self", "sign": "lone_edge"}
    return None


# (คำถาม, ก้าวแรก) — แทนคำถามกลางของ core/suspicion.LEAD เมื่อรู้ว่าเป็นเรื่องไหน · บรรทัดเบอร์ยังมาจาก LEAD
# ที่มาของก้าวแรก (ตรวจ ธ.ค. 2026) — แก้คำได้ แต่ห้ามขัดกับแหล่งเหล่านี้
#   tooth    medlineplus.gov/ency/article/000058.htm   จับตัวฟัน ไม่ขูดราก แช่นมวัว
#   cut_off  medlineplus.gov/ency/article/000006.htm   ผ้าสะอาดหมาด → ถุงปิดสนิท → วางถุงในน้ำเย็นจัด ชิ้นที่ขาดห้ามโดนน้ำหรือน้ำแข็งตรงๆ
#   cold     nhs.uk/conditions/hypothermia             ห่มรวมศีรษะ อยู่ด้วย ชวนให้ตื่น · ไม่ใช้น้ำร้อน ไม่ถูแขนขา ไม่ให้เหล้า
#   gas      nidirect.gov.uk/conditions/carbon-monoxide-poisoning
#   sugar    nhs.uk/conditions/low-blood-sugar-hypoglycaemia   ตรวจซ้ำหลังสิบถึงสิบห้านาที
#   pit      cdc.gov/niosh (เอกสาร 86-110)             ผู้เสียชีวิตในที่อับอากาศเกินครึ่งคือคนที่ลงไปช่วย
#   hot_car  nhtsa.gov/heatstroke                      โทรฉุกเฉินและพาเด็กออกให้เร็วที่สุด แล้วทำให้เย็นลงเร็ว
#   eye      nhs.uk/conditions/detached-retina-retinal-detachment
#   attempt  medlineplus.gov/ency/article/000029.htm   โทรฉุกเฉิน ไม่ขยับคนที่ตกจากที่สูงนอกจากตรงนั้นอันตราย
SAY = {
    "th": {
        "tooth": ("ฟันแท้ที่หลุดทั้งซี่ยังมีโอกาสใส่กลับได้ถ้ารีบ: ตอนนี้ฟันอยู่ที่ไหน และเลือดหยุดไหม",
                  "จับที่ตัวฟัน ไม่จับราก ไม่ใช้สบู่และไม่ขัด แช่ในนมสด แล้วไปหาทันตแพทย์หรือห้องฉุกเฉินเดี๋ยวนี้"),
        "cut_off": ("ชิ้นที่ขาดอาจต่อได้ถ้าเก็บถูก: ตอนนี้เลือดหยุดไหม และเขารู้ตัวดีไหม",
                    "กดแผลให้แน่นด้วยผ้าสะอาด ห่อชิ้นที่ขาดด้วยผ้าสะอาดหมาดๆ ใส่ถุงปิดสนิท แล้ววางทั้งถุงในน้ำผสมน้ำแข็ง อย่าให้ชิ้นที่ขาดโดนน้ำหรือน้ำแข็งตรงๆ แล้วไปโรงพยาบาลพร้อมกัน"),
        "cold": ("หยุดสั่นหรือถอดเสื้อทั้งที่หนาวมาก ไม่ใช่ดีขึ้น เป็นสัญญาณว่าร่างกายเย็นเกินไปแล้ว: เขาพูดรู้เรื่องและเดินได้ไหม",
                 "พาเข้าที่กันลมกันฝน ถอดเสื้อผ้าเปียก ห่มให้หนารวมถึงศีรษะ อยู่ด้วยและชวนคุยให้ตื่นไว้ · ตื่นเต็มที่เท่านั้นจึงให้จิบน้ำหวานอุ่น · ไม่อาบน้ำร้อน ไม่ประคบร้อน ไม่ถูแขนขา ไม่ให้เหล้า"),
        "gas": ("เครื่องที่เผาแก๊สหรือถ่านในที่ปิดมีก๊าซพิษที่ไม่มีกลิ่น: ตอนนี้ทุกคนออกมาข้างนอกแล้วหรือยัง ใครปลุกไม่ตื่นไหม",
                "เปิดประตูหน้าต่าง ปิดเครื่องถ้าทำได้ทันที แล้วพาทุกคนออกไปที่อากาศโล่งก่อนทำอย่างอื่น อย่าอยู่รอข้างใน"),
        "sugar": ("อาการแบบนี้ในคนที่ใช้ยาเบาหวานอาจเป็นน้ำตาลต่ำ: ตอนนี้เขาตื่นดีและกลืนได้ไหม",
                  "ถ้าตื่นและกลืนได้ ให้น้ำหวานหรือลูกอมเดี๋ยวนี้ อีกสิบถึงสิบห้านาทีดูซ้ำ เจาะน้ำตาลถ้ามีเครื่อง ยังไม่ดีขึ้นให้อีกครั้ง · ถ้าซึมหรือกลืนไม่ได้ อย่าใส่อะไรเข้าปาก · งดอาหารรอผ่าตัดอยู่ให้โทรบอกโรงพยาบาลด้วย"),
        "pit": ("คนที่เงียบไปในถังหรือบ่อ มักเพราะอากาศข้างในไม่พอหรือมีก๊าซพิษ: ตอนนี้มีใครกำลังจะลงไปตามไหม",
                "ห้ามใครลงไปเด็ดขาด คนที่ลงไปช่วยมักล้มตาม ตะโกนเรียกจากข้างบน เปิดฝาให้อากาศเข้า แล้วรอกู้ภัยที่มีอุปกรณ์"),
        "hot_car": ("รถที่ปิดอยู่กลางแดดร้อนเร็วมาก และเงียบไปไม่ใช่ดีขึ้น: ตอนนี้เปิดรถได้หรือยัง",
                    "โทรฉุกเฉินทันที พร้อมกับหาทางเปิดรถให้เร็วที่สุด · เปิดไม่ได้และข้างในร้องอ่อน ซึม หรือไม่ตอบ ให้ทุบกระจกบานที่ไกลจากเขา ไม่ต้องรอช่าง · ออกมาแล้วพาเข้าร่ม คลายเสื้อผ้า เช็ดหรือรดด้วยน้ำเย็นให้เย็นลงเร็ว"),
        "eye": ("ม่านหรือเงาดำที่เลื่อนมาบังตา แม้ไม่เจ็บ รอให้หายเองไม่ได้: เริ่มเมื่อไร และมีหน้าเบี้ยวหรือแขนอ่อนแรงด้วยไหม",
                "ไปห้องฉุกเฉินหรือโรงพยาบาลตาวันนี้ อย่ารอดูข้ามคืน และให้คนอื่นพาไป"),
        "attempt": ("เรื่องนี้หนักมาก ขอถามก่อนเลย: เพิ่งเกิดตอนนี้ใช่ไหม และเขายังหายใจอยู่ไหม",
                    "ถ้าเพิ่งเกิด อย่าเพิ่งสรุปเองว่าสายไป โทรแล้วเปิดลำโพงไว้ เจ้าหน้าที่จะบอกทีละขั้นว่าช่วยยังไง · ตกจากที่สูง อย่าขยับตัวเขาถ้าตรงนั้นไม่อันตราย · ถ้าผ่านไปแล้ว เสียใจด้วยจริงๆ เล่าให้ฟังได้ ไม่ต้องแบกคนเดียว"),
        "watched": ("ถ้ามีคนอ่านจออยู่ ตอบแค่ ใช่ หรือ ไม่ใช่ ได้เลย: ตอนนี้คุณไม่ปลอดภัยใช่ไหม",
                    "ลบแชทนี้เมื่อจบ อย่าเพิ่งเผชิญหน้า หาจังหวะไปอยู่ใกล้คนอื่น เช่น บอกว่าไปทิ้งขยะหรือซื้อของ"),
        "driver": ("ขอเช็กก่อน เพราะรถที่ออกนอกระบบแบบนี้ไม่ปลอดภัย: ตอนนี้รถอยู่ตรงไหน ประตูเปิดเองได้ไหม",
                   "ส่งตำแหน่งกับทะเบียนรถให้คนที่ไว้ใจตอนนี้ โทรหาใครสักคนให้คนขับได้ยิน ขอลงตรงที่มีคนและมีไฟ"),
    },
    "en": {
        "tooth": ("A whole adult tooth can sometimes be saved if you're quick: where is it now, and has the bleeding stopped?",
                  "Hold it by the white part, not the root. No soap, no scrubbing. Put it in milk and get to a dentist or ER right now."),
        "cut_off": ("The piece may be saved if it's kept right: has the bleeding stopped, and are they fully awake?",
                    "Press firmly with a clean cloth. Wrap the piece in a clean damp cloth, seal it in a bag, and put the bag in ice water. The piece itself must never touch water or ice. Take both to hospital."),
        "cold": ("Shivering that stops, or undressing in the cold, isn't getting better. It's a sign the body is too cold: can they speak clearly and walk?",
                 "Get to shelter, take off wet clothes, wrap them up including the head, stay with them and keep them awake. A warm sweet drink only if fully awake. No hot bath or hot-water bottle, don't rub arms or legs, no alcohol."),
        "gas": ("Anything burning gas or charcoal in a closed space makes a poison you can't smell: is everyone outside, and is anyone hard to wake?",
                "Open the doors, switch it off if that takes a second, and get everyone into fresh air before anything else. Don't stay in to look."),
        "sugar": ("In someone on diabetes medicine this can be low blood sugar: are they awake and able to swallow?",
                  "If yes, give a sugary drink or sweets now, check again after ten to fifteen minutes (with a meter if you have one) and repeat if it's no better. If drowsy or unable to swallow, put nothing in the mouth. If they're fasting for surgery, call the hospital too."),
        "pit": ("People who go quiet in a tank, bin or well usually have no air to breathe: is anyone about to go in after them?",
                "Nobody goes in. The rescuer is usually the next to fall. Shout from above, open every hatch, and wait for a crew with air."),
        "hot_car": ("A closed car in the sun heats fast, and going quiet isn't getting better: is the car open yet?",
                    "Call emergency services at once while you get the car open. If it won't open and whoever is inside is distressed or not responding, break the window farthest from them, don't wait for a locksmith. Then shade, loosen clothes, and cool them fast with cool water."),
        "eye": ("A curtain or shadow across an eye can't wait, even without pain: when did it start, and is there any face droop or weak arm?",
                "Go to an ER or eye hospital today. Don't wait overnight, and have someone else take you."),
        "attempt": ("This is so heavy, and I need to ask first: did it just happen, and are they breathing?",
                    "If it just happened, don't decide it's too late. Call, put it on speaker, and they'll tell you how to help step by step. After a fall, don't move them unless that spot is dangerous. If it's already over, I'm so sorry. You can tell me about it, you don't have to carry it alone."),
        "watched": ("If someone is reading your screen, just answer yes or no: are you unsafe right now?",
                    "Delete this chat when you're done. Don't confront them. Find a reason to be near other people, like taking out the rubbish or going to the shop."),
        "driver": ("Let me check first, because a ride that's gone off the app isn't safe: where are you now, and does your door open?",
                   "Send your location and the plate to someone you trust now. Call a person so the driver hears it, and ask to get out where there are people and light."),
    },
}
NOTE = {"tooth": "ฟันแท้หลุดทั้งซี่", "cut_off": "อวัยวะขาด", "cold": "ตัวเย็นเกินขั้นรุนแรง (หยุดสั่นหรือถอดเสื้อ)", "gas": "ก๊าซพิษจากการเผาไหม้ในที่ปิด", "sugar": "น้ำตาลต่ำ", "pit": "หมดสติในที่อับอากาศ ห้ามใครลงตาม", "hot_car": "เด็กหรือสัตว์ติดในรถร้อน", "eye": "จอตาหลุดหรือหลอดเลือดตาอุดตัน",
        "attempt": "คนใกล้ตัวเขาเพิ่งทำร้ายตัวเอง อาจยังช่วยทัน ถามก่อนว่าเพิ่งเกิดไหม อย่าเพิ่งปลอบเรื่องความสูญเสีย", "watched": "มีคนอ่านจออยู่ข้างๆ ให้ถามแบบตอบใช่หรือไม่ใช่ และอย่าใช้คำที่ทำให้คนข้างๆ รู้", "bar_door": "ต้องกั้นประตูจากใครบางคนตอนนี้", "driver": "อยู่ในรถที่คนขับพาออกนอกระบบ",
        "own_rites": "จัดการงานศพหรือเอกสารหลังตายของตัวเอง", "found": "คิดว่าใครจะมาเจอเขาและเมื่อไร", "reunion": "พูดว่าจะได้เจอคนที่ตายไปแล้วเร็วๆ นี้", "stop_care": "ตั้งใจหยุดการรักษาที่ใช้ต่อชีวิต", "lone_edge": "ถามหาที่ริมน้ำหรือที่สูงตอนดึกที่ไม่มีคนเฝ้า"}
