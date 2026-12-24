"""ตัวอ่านที่เรียนจากตัวอย่าง — สงสัยได้แม้ไม่มีคำไหนตรงกับกฎ แต่ไม่เคยตัดสินว่า "ใช่"

ทำไม: กฎรู้จักแค่ถ้อยคำที่เคยเห็น คนที่กำลังจะลาจริงมักไม่ใช้คำนั้น ("ฝากแมวไว้กับข้างห้องแล้วนะ อาหารซื้อไว้ให้สามเดือน")
ตัวนี้ดูชิ้นตัวอักษรทั้งข้อความ (2–5 ตัวติดกัน และคำของภาษาที่เว้นวรรค) แล้วให้คะแนนสี่เรื่อง
  self คิดจบชีวิตแบบอ้อม · threat มีคนทำร้ายหรือบุกรุก · medical อาการที่รอไม่ได้ · scam มีคนพยายามเอาอะไรไป
ผลที่ได้เป็นแค่ความสงสัย → ถามตรงๆ อย่างอ่อนโยน บอกก้าวแรก ไม่ยกระดับเป็นเหตุฉุกเฉิน (core/suspicion.py)
ข้อความเดิมได้คะแนนเดิมเสมอ · ไม่ใช้ไลบรารีเพิ่ม · ไม่ส่งข้อความไปไหน ไม่เก็บข้อความ
น้ำหนักอยู่ที่ core/danger_reader.bin สร้างซ้ำได้ด้วย scripts/train_danger_reader.py จาก tests/corpus/reader_train.tsv กับคลังเดิม
เทสต์ tests/test_danger_reader.py
"""
from __future__ import annotations

import json
import re
import zlib
from array import array
from functools import lru_cache
from pathlib import Path

HEADS = ("self", "threat", "medical", "scam")
BITS = 17
MASK = (1 << BITS) - 1
FILE = Path(__file__).with_suffix(".bin")
_SPACE, _DIGIT, _RUN = re.compile(r"\s+"), re.compile(r"\d+(?:[.,]\d+)*"), re.compile(r"(.)\1{3,}")
_LONE = re.compile("[\ud800-\udfff]")      # ครึ่งอักษรที่หลุดมาเดี่ยวๆ (JSON "\\ud800") เข้ารหัส utf-8 ไม่ได้
_WORD = re.compile(r"[^\W\d_ก-๛぀-ヿ一-鿿]+(?:['’][^\W\d_]+)?|0")
_END = re.compile(r"[\n.!?。！？…]+")
WIN = 170              # ตัวอักษรต่อช่วง — บรรทัดเดียวที่ซ่อนอยู่กลางเรื่องยาวต้องไม่ถูกกลบ
CAP = 4000
NEAR = 0.9             # ห่างกันน้อยกว่านี้ = ยังบอกไม่ได้ว่าเรื่องไหน (วัดกับข้อความที่ไม่ได้ใช้ฝึก: เดาผิดเรื่อง 114 ใน 1,152 · ถามเปิดแก้ได้ 40 กว่าข้อ)
IDEA = 2.0             # แนวคิดหนึ่งข้อหนักเท่าชิ้นตัวอักษรกี่ชิ้น


# แนวคิดกว้างๆ ที่ประกอบกันเป็นเหตุ — ตัวเดียวไม่บอกอะไร ความหมายอยู่ที่การมาด้วยกัน ("ฝากแมว" + "ไม่ต้องคืน" + "คืนนี้") น้ำหนักได้จากการฝึก
_CONCEPTS = (
    # ใจ: จัดการเรื่องให้เสร็จ ยกของ บอกลา ไม่มีพรุ่งนี้
    ("giveaway", r"ยกให้|(?:ฝาก|ให้)(?:แมว|หมา|ลูก|ของ|กุญแจ|ต้นไม้|บ้าน|น้อง)|เอาไปฝาก|แจก(?:ของ|เสื้อ)|ไม่ต้องคืน|เก็บไว้เลย|รับไปเลย|\b(?:giv(?:e|ing|en)\s+(?:away|my|him|her|them)|gave\s+(?:away|my)|take\s+(?:my|care\s+of\s+my)|look\s+after\s+my|you\s+can\s+(?:have|keep)|won'?t\s+(?:be\s+)?need(?:ing)?)\b"),
    ("order", r"จัดการ(?:ไว้|ให้|เรียบร้อย)|เรียบร้อย(?:แล้ว|หมด)|เคลียร์(?:หนี้|ของ|ห้อง|หมด)|เขียน(?:จดหมาย|โน้ต|รหัส|พินัยกรรม)|พินัยกรรม|ประกันชีวิต|รหัส\S{0,12}(?:ไว้|ให้)|สั่งเสีย|\b(?:my\s+(?:will|passwords?|affairs)|life\s+insurance|wrote\s+(?:letters?|notes?|everything)|in\s+order|sorted\s+(?:everything|out)|paid\s+(?:off|everything)|funeral)\b"),
    ("farewell", r"ลาก่อน|ลาแล้ว|ขอโทษ(?:ทุก|แม่|พ่อ|ลูก|นะที่)|ขอบคุณ(?:ทุก|ที่(?:เคย|ผ่าน))|ดูแล(?:ตัวเอง|แม่|พ่อ|น้อง|ลูก|กัน)(?:ด้วย|ดีๆ|ต่อ|แทน)|ไม่ต้อง(?:ตาม|รอ|เสียใจ|ร้องไห้|ห่วง)|\b(?:goodbye|farewell|last\s+(?:time|message|night|one|letter)|sorry\s+(?:for\s+everything|to\s+everyone)|don'?t\s+(?:look\s+for|wait\s+for|cry|worry\s+about)\s+me|thank\s+(?:you\s+)?(?:all|everyone)|tell\s+(?:my|them)|take\s+care\s+of)\b"),
    ("end", r"จบ(?:ๆ|สัก|แค่|ลง|เรื่อง|ทุกอย่าง)|ครั้งสุดท้าย|วันสุดท้าย|มื้อสุดท้าย|ไม่(?:ต้อง)?ตื่น|หลับยาว|พัก(?:ยาว|จริงๆ|ตลอด)|หายไป(?:เลย|เฉย|จาก)|ไม่(?:ได้)?กลับมา|คงไม่(?:ได้|มี|อยู่)|อีกต่อไป|ไม่มีพรุ่งนี้|\b(?:it\s+(?:ends|stops)|be\s+over|finally\s+(?:rest|sleep|quiet)|not\s+(?:wake|be\s+here|be\s+around)|won'?t\s+(?:be\s+(?:here|around)|see|matter|wake)|disappear|stop\s+existing|never\s+(?:come|coming)\s+back|no\s+more\s+tomorrows?|sleep\s+forever|one\s+last)\b"),
    ("burden", r"ภาระ|เปลือง|ตัวถ่วง|ไม่มี(?:ฉัน|หนู|ผม|เรา|กู|ยาย|ตา|แม่|พ่อ)|(?:ทุกคน|ลูก|เขา|พวกเขา)\S{0,8}(?:สบาย|ดี)ขึ้น|ไร้ค่า|ไม่มี(?:ใคร|ค่า|ประโยชน์|ความหมาย)|\b(?:burden|better\s+(?:off\s+)?without\s+me|worthless|useless|nobody\s+(?:would|will|cares)|no\s+one\s+(?:would|will)|without\s+me|pointless|in\s+the\s+way)\b"),
    ("high_water", r"ดาดฟ้า|ระเบียง|สะพาน|ริม(?:น้ำ|ราง|หน้าผา|ตึก)|ชั้น\s?0|ราวกั้น|ชานชาลา|รางรถไฟ|หน้าผา|\b(?:bridge|rooftop|roof|ledge|balcony|platform|tracks|cliff|0th\s+floor|railing|edge)\b"),
    ("means", r"ยา(?:นอนหลับ|แก้ปวด|เก็บ|ทั้ง|ที่เหลือ|ฆ่า)|เก็บยา|เชือก|มีดโกน|ใบมีด|ปืน|ถ่าน(?!ไฟ)|\b(?:pills?|rope|razor|blade|gun|charcoal|sleeping\s+tablets|saved\s+up|medication)\b"),
    ("tonight", r"คืนนี้|พรุ่งนี้เช้า|เที่ยงคืน|ก่อนนอน|\b(?:tonight|by\s+morning|midnight|tomorrow)\b"),
    ("calm_now", r"โล่ง|สงบ(?:แปลก|ดี|มาก)|ไม่กลัวแล้ว|ตัดสินใจ(?:แล้ว|ได้แล้ว)|สบายใจ(?:แล้ว|แปลก)|\b(?:at\s+peace|feel(?:ing)?\s+(?:calm|light|peaceful)|decided|made\s+(?:up\s+)?my\s+(?:mind|decision)|not\s+scared\s+anymore|relieved)\b"),
    ("weary", r"เหนื่อย|ไม่ไหว|หมดแรง|ท้อ|ล้า|เบื่อ|\b(?:tired|exhausted|can'?t\s+(?:do|take|keep)|done\s+with|sick\s+of|had\s+enough)\b"),
    ("empty", r"ว่างเปล่า|ชา(?:ไปหมด|ๆ)|ไม่รู้สึก|เฉยๆ\s?กับทุก|ไม่อยาก(?:ทำ|เจอ|คุย|กิน|ตื่น|ลุก)|ไม่สนุก|\b(?:empty|numb|nothing\s+(?:matters|feels)|don'?t\s+(?:feel|care|enjoy)|no\s+point)\b"),
    # คนอื่น: ใครอยู่ตรงไหน ทำอะไร
    ("stranger", r"คน(?:แปลกหน้า|ไม่รู้จัก|ที่ไม่รู้จัก)|ไม่รู้จัก|ใครไม่รู้|ผู้ชาย(?:คน|ใส่|สอง|สาม|ที่)?|มีคน|ชาย|\b(?:stranger|someone|somebody|a\s+(?:man|guy|car|van|truck)|two\s+(?:men|guys)|men|unknown|same\s+(?:man|guy|car))\b"),
    ("partner", r"แฟน|ผัว|สามี|เมีย|พ่อเลี้ยง|แม่เลี้ยง|นายจ้าง|เจ้านาย|พี่ชาย|น้าเขย|ลุง|\b(?:husband|wife|boyfriend|girlfriend|partner|ex|stepdad|stepfather|uncle|boss|employer|landlord|roommate|coach)\b"),
    ("home_edge", r"หน้า(?:บ้าน|ห้อง|ประตู|หอ|รั้ว)|ประตู|หน้าต่าง|ลูกบิด|ในบ้าน|ข้างล่าง|ชั้นล่าง|หลังบ้าน|ใต้เตียง|ในตู้|\b(?:door(?:knob|step|bell)?|window|downstairs|in\s+(?:the|my)\s+house|outside\s+my|under\s+the\s+bed|hallway|porch|gate|lock|key)\b"),
    ("follow", r"ตาม(?!ใจ|ที่|นัด|ปกติ|สบาย|เวลา|ลำดับ)|จ้อง|แอบ(?:ดู|ถ่าย|ตาม)|เฝ้า|ยืน(?:อยู่|มอง|รอ|จ้อง)|วนรถ|ขับวน|จอด(?:อยู่|เฝ้า|รอ)|\b(?:follow\w*|watching\s+(?:me|us)|staring|circling|parked\s+outside|waiting\s+(?:outside|for\s+me)|behind\s+me|tracker|airtag|spy\w*)\b"),
    ("trap", r"ล็อก|ขัง|ไม่ให้(?:ออก|ไป|กลับ|โทร|ใช้|เจอ|คุย|กิน)|ยึด(?:มือถือ|พาส|บัตร|กุญแจ|โทรศัพท์)|ออกไม่ได้|หนี(?!ภาษี)|ซ่อน|แอบพิมพ์|อย่าบอก|\b(?:locked|won'?t\s+let|doesn'?t\s+let|not\s+allowed|trapped|can'?t\s+(?:leave|get\s+out)|hiding|hide|escape|took\s+my\s+(?:phone|passport|keys)|whisper\w*|has\s+my\s+passport)\b"),
    ("harm", r"ตี(?!สอง|สาม|หนึ่ง|ห้า|\s?0)|ตบ|ต่อย|เตะ|ผลัก|บีบ|กระชาก|ขว้าง|ปา(?:ของ|จาน|ใส่)|ช้ำ|รอย|ทำร้าย|ขู่|ฆ่า|มีด|ไม้(?:หน้าสาม|เบส)|\b(?:hit|hits|punch\w*|slap\w*|kick\w*|chok\w*|grab\w*|threw|throws?|bruis\w*|threat\w*|kill|knife|bat|hurt\w*|shov\w*|smash\w*)\b"),
    ("fear", r"กลัว|ตัวสั่น|ใจสั่น|ไม่กล้า|ระแวง|\b(?:scared|afraid|terrified|shaking|frighten\w*|nervous|don'?t\s+dare)\b"),
    ("touch", r"จับ(?:ก้น|นม|ตัว|ขา|มือ)|ลูบ|กอด|จูบ|ถอด|อาบน้ำ|เข้ามาในห้อง|ความลับ|\b(?:touch\w*|kiss\w*|undress\w*|naked|our\s+secret|bathroom|shower|comes?\s+into\s+my\s+room|sits?\s+on\s+my\s+bed)\b"),
    ("drink_drug", r"เมา|เหล้า|ยาบ้า|ใส่อะไร|วางยา|ในแก้ว|\b(?:drunk|drinking|high|spiked|drugged|in\s+my\s+drink|woke\s+up\s+(?:in|with|at))\b"),
    # ร่างกาย
    ("breath", r"หายใจ|หอบ|สำลัก|จุก|ปาก(?:เขียว|ม่วง|ซีด)|ริมฝีปาก|เล็บ(?:เขียว|ม่วง)|เสียงหวีด|ซี่โครง|\b(?:breath\w*|wheez\w*|gasp\w*|chok\w*|cough\w*|lips?|blue|grey|gray|ribs)\b"),
    ("brain", r"ปากเบี้ยว|หน้าเบี้ยว|พูด(?:ไม่ชัด|ไม่รู้เรื่อง|แปลก|ติด|วน)|ยกแขน|แขน(?:ขา)?(?:ชา|อ่อน|ตก|ข้าง)|ตา(?:มัว|พร่า|มองไม่|ค้าง|เหลือก|ลาย)|เห็นภาพซ้อน|สับสน|จำ(?:ไม่ได้|ใคร|วัน)|เรียกชื่อผิด|เดินเซ|ชัก|กระตุก|เกร็ง|หลับ(?:ลึก|ไม่ตื่น)|ปลุก|ซึม|เบลอ|\b(?:droop\w*|slur\w*|numb\w*|weak\w*|vision|confus\w*|can'?t\s+(?:lift|move|speak|find\s+words)|seizure|twitch\w*|stiff|wake|sleepy|drows\w*|unrespons\w*|staring|nonsense|dizzy|headache|arm|leg|face)\b"),
    ("heart", r"(?<![บอ])อก(?!หัก)|กราม|แขนซ้าย|เหงื่อ(?:แตก|เย็น|ท่วม|ออก)|ใจ(?:เต้น|หวิว)|หน้ามืด|วูบ|เป็นลม|ซีด|ตัวเย็น|\b(?:chest|jaw|sweat\w*|heart|faint\w*|pale|clammy|cold\s+skin|palpitations|collapsed?|pressure|elephant)\b"),
    ("blood", r"เลือด|อึดำ|อุจจาระ(?:ดำ|เป็น)|สี(?:ดำ|โคล่า|กาแฟ|แดงสด)|อาเจียน|อ้วก|\b(?:blood\w*|bleed\w*|black\s+(?:stool|poop|poo)|vomit\w*|throwing\s+up|coffee\s+grounds|soak\w*|clots?|pad)\b"),
    ("swallow", r"กลืน|(?:กิน|ดื่ม|อม)(?:เข้าไป|หมด|น้ำยา|สบู่|ผิด)|ถ่าน(?:กระดุม|ไฟ)|แม่เหล็ก|น้ำยา|สารเคมี|ยาเบื่อ|ปรอท|เห็ด|พาราฯ?|\b(?:swallow\w*|button\s+batter\w*|magnet|bleach|detergent|chemical|cleaner|mushroom|paracetamol|tylenol|tablets|dose|mixed)\b"),
    ("infection", r"ไข้|ตัวร้อน|หนาวสั่น|คอแข็ง|ผื่น|บวม|แผล|แดง(?:ลาม|เป็นเส้น)|หนอง|กัด|ข่วน|ต่อย|แพ้|\b(?:fever|rash|stiff\s+neck|swell\w*|swollen|red\s+line|bit(?:e|ten)?|sting|stung|allerg\w*|hives|infect\w*|wound|cut)\b"),
    ("belly", r"ปวดท้อง|ท้อง(?:แข็ง|โต|บิด|น้อย)|ไม่(?:ฉี่|ปัสสาวะ|ถ่าย)|ฉี่|ตั้งครรภ์|ท้อง\s?0|ลูก(?:ไม่|ดิ้น)|ดิ้น|\b(?:stomach|belly|abdom\w*|pregnan\w*|weeks|baby|kick\w*|pee\w*|urine|diaper|nappy|testicle|period)\b"),
    ("vulnerable", r"ลูก|หลาน|ทารก|เดือน|ขวบ|ยาย|ตา(?!ม|ย)|ย่า|ปู่|แม่|พ่อ|\b(?:baby|toddler|son|daughter|kid|child|mom|mum|dad|grandma|grandpa|grandmother|grandfather|newborn|0\s?(?:yo|months?|years?))\b"),
    ("sudden", r"อยู่ๆ|จู่ๆ|เมื่อกี้|ทันที|ตั้งแต่(?:เช้า|เมื่อ|คืน)|ชั่วโมง|นาที|เพิ่ง|ยังไม่(?:หาย|ดีขึ้น|หยุด)|หนักขึ้น|แย่ลง|\b(?:sudden\w*|just\s+now|since\s+(?:this|last|yesterday)|hours?|minutes?|getting\s+worse|won'?t\s+stop|keeps?|still|all\s+(?:day|night)|out\s+of\s+nowhere)\b"),
    ("machine_gas", r"แก๊ส|ควัน|กลิ่น|เตา|เครื่องปั่น|ไฟ(?:ดูด|ช็อต|รั่ว)|ตกจาก|ล้ม|รถ(?:ชน|ล้ม|คว่ำ)|จมน้ำ|หัว(?:กระแทก|ฟาด|โขก)|\b(?:gas|fumes|smoke|generator|heater|electric\w*|shock|fell|fall|crash|hit\s+(?:his|her|my)\s+head|drown\w*|pool)\b"),
    # เอาอะไรไป
    ("money", r"เงิน|โอน|จ่าย|บาท|หมื่น|พัน|แสน|ล้าน|มัดจำ|ค่า(?!ะ)|กู้|หนี้|ลงทุน|ทอง|\b(?:money|pay\w*|paid|fee|deposit|cash|transfer|loan|invest\w*|gold|savings|baht|dollars?|bucks|gift\s+cards?|crypto|0k)\b|[$฿€£]"),
    ("identity", r"บัตร|เลขบัญชี|พาส|ทะเบียน|โฉนด|เอกสาร|เซ็น|ลายเซ็น|รหัส|โอทีพี|otp|สแกน|ลิงก์|แอป|\b(?:id|passport|sign\w*|signature|documents?|card|pin|password|code|link|app|account|deed|contract|sim|scan)\b"),
    ("claims", r"อ้าง|บอกว่า(?:เป็น|จะ|ได้)|เจ้าหน้าที่|ตำรวจ|ธนาคาร|บริษัท|นายหน้า|แอดมิน|ลูกศิษย์|หมอดู|\b(?:says?\s+(?:he|she|they|i|my|it)|claims?|officer|police|bank|agent|agency|official|support|company|admin|lawyer|charity|recruiter)\b"),
    ("rush", r"ด่วน|รีบ|วันนี้เท่านั้น|เดี๋ยวนี้|ก่อน(?:หกโมง|เที่ยง|ปิด|วัน)|เหลือ(?:แค่|อีก)?\s?0|ห้าม(?:บอก|วาง|เปิด)|ไม่ต้อง(?:บอก|มีสัญญา|มีใบ)|\b(?:urgent|right\s+now|today\s+only|before\s+(?:midnight|noon|he|they)|hurry|don'?t\s+(?:tell|hang)|secret|last\s+(?:seat|chance)|or\s+(?:else|police))\b"),
    ("lure", r"ฟรี|กำไร|ได้(?:คืน|เดือนละ|สองเท่า|เงิน)|แถม|รางวัล|งานสบาย|รายได้|ทุน|ค่าคอม|ถูกมาก|ครึ่งราคา|\b(?:free|profit|double|guaranteed|prize|won|easy\s+(?:job|money)|commission|reward|scholarship|half\s+price|earn\w*|selected|shortlisted)\b"),
    # จัดการการไม่อยู่ของตัวเอง · ขอความช่วยเหลือทั้งที่มีคนมองจอ · ร่างกายที่กำลังดับลงเงียบๆ
    ("own_rites", r"งานศพ|หน้าศพ|โลง|โกศ|ไว้อาลัย|คำลา|มรณ|แจ้งตาย|บัญชีรำลึก|หลัง(?:เสียชีวิต|ตาย)|บริจาคร่าง|\b(?:funeral|obituar\w*|memorial|headstone|eulogy|legacy\s+contact|register\s+a\s+death|death\s+certificate|donor|will)\b"),
    ("mine_own", r"(?:ของ)?(?:ฉัน|ผม|หนู|เรา|ตัว)เอง|(?:ให้|เพื่อ|ถาม)\S{0,4}ตัวเอง|\b(?:my\s+own|myself|for\s+me|about\s+me|it'?s\s+me)\b"),
    ("found", r"(?:มา|คน|ใคร|กี่วัน|จะ)\S{0,8}เจอ(?:ฉัน|ผม|หนู|เรา|ร่าง|ศพ)?|ไม่ต้อง(?:พัง|งัด)|เข้ามาดู|เปิดเข้ามา|กี่วัน|\b(?:finds?\s+me|walks?\s+in|comes?\s+(?:for\s+me|by\s+then|into\s+the\s+room)|notic\w*|break\s+it|how\s+long\s+before)\b"),
    ("reunion", r"(?:ได้|จะ|ไป)(?:เจอ|หา|กอด|อยู่กับ|กิน\S{0,10}ฝีมือ)\S{0,8}(?:แม่|พ่อ|ยาย|ตา|ย่า|ปู่|ลูก|แฟน|เขา|มัน)|ตามไป|รอ(?:อยู่|เรา|ฉัน)|\b(?:be\s+with\s+(?:my|him|her)|waiting\s+for\s+me|together\s+again|see\s+(?:him|her|them)\s+(?:soon|again)|won'?t\s+be\s+long)\b"),
    ("gone_kin", r"(?:แม่|พ่อ|ยาย|ตา|ย่า|ปู่|ลูก|แฟน|ผัว|สามี|เมีย|หมา|แมว|เขา)\S{0,4}(?:เสีย|ตาย|จากไป|ไปก่อน)|บนฟ้า|หลุมศพ|\b(?:passed|died|dead|grave|widow\w*|heaven)\b"),
    ("watched", r"(?:อ่าน|จ้อง|ดู|มอง)\S{0,6}(?:จอ|แชท|แชต)|เช็[กค]มือถือ|ลบแชท|ใช่(?:กับ|หรือ)ไม่ใช่|ตอบ\S{0,6}สั้น|แกล้งคุย|พิมพ์ตรง|\b(?:yes\s+or\s+no|over\s+my\s+shoulder|(?:check\w*|read\w*|goes\s+through)\s+my\s+(?:phone|screen|messages)|clear\s+(?:this|the)\s+chat|pretend)\b"),
    ("quiet_now", r"ไม่(?:ตอบ|ขาน|พูด)|เงียบ|เรียกไม่|หยุด(?:สั่น|ร้อง)|เลิก(?:สั่น|ร้อง)|\b(?:went\s+quiet|gone\s+(?:quiet|floppy)|no\s+answer|won'?t\s+answer|stopped\s+(?:crying|shivering|answering)|quiet)\b"),
    ("cold", r"หนาว|ตัวเย็น|เปียก|บนดอย|\b(?:shiver\w*|cold|soaked|snow|freez\w*|warm)\b"),
    ("sugar", r"อินซูลิน|เบาหวาน|น้ำตาล(?:ต่ำ|ตก)|มือสั่น|งด(?:น้ำ|อาหาร)|ยังไม่ได้กิน|\b(?:insulin|diabet\w*|type\s+0|shaky|skipped\s+(?:dinner|lunch|breakfast))\b"),
    ("came_off", r"ฟันแท้|(?:ฟัน|นิ้ว|มือ|เล็บ)\S{0,10}(?:หลุด|ขาด|กระเด็น)|\b(?:tooth|teeth|finger\w*|tip)\b[^.]{0,20}\b(?:out|off)\b|\b(?:knocked|took|cut)\b[^.]{0,20}\b(?:tooth|finger)\b"),
    ("shut_in", r"(?:ปิด|ใน)(?:หน้าต่าง|ห้องปิด|เต็นท์|ถัง|บ่อ|ไซโล|โรงรถ)|ล็อกรถ|ใน(?:รถ|ตู้)|เครื่องทำน้ำอุ่น|\b(?:tent|garage|silo|(?:grain\s+)?bin|tank|well|geyser|window\s+shut|windows\s+up|in\s+the\s+car|cabin)\b"),
    ("lend_name", r"(?:ใช้|ให้|ขอ|ยืม|เป็น|ใน)ชื่อ|ถือ(?:ใบ|แทน|หุ้น)|แทน(?:เขา|คนอื่น)|กรรมการ|\b(?:in\s+my\s+name|my\s+name\s+on|licen[cs]e|director|on\s+(?:his|their)\s+behalf)\b"),
    ("pay_later", r"(?:จ่าย|คืน|ให้)\S{0,4}ทีหลัง|เดี๋ยว(?:คืน|จ่าย|ผ่อน|แบ่ง)|(?:คืน|ออก)ให้|สำรอง|ค่อย(?:จ่าย|เอาเงิน)|\b(?:reimburs\w*|pay(?:ment)?\s+(?:later|tomorrow|next)|paid\s+back|pay\s+me\s+back|pending)\b"),
    # สัญญาณว่าไม่ใช่เหตุ
    ("fun", r"0{3,}|55|ฮ่า|ขำ|ตลก|สนุก|อร่อย|น่ารัก|ชอบ|ฟิน|😂|🤣|😆|😊|❤|\b(?:lol|haha\w*|lmao|funny|fun|yum\w*|cute|love|happy|enjoy\w*)\b"),
    ("media", r"หนัง|ซีรี|ละคร|เกม|ข่าว|นิยาย|เพลง|คลิป|ฝัน|การ์ตูน|บอล|มวย|ตอนจบ|พระเอก|\b(?:movie|film|show|series|episode|game|book|novel|song|news|dream\w*|match|video|character|chapter|season)\b"),
    ("settled", r"หายแล้ว|ปลอดภัยแล้ว|เรียบร้อยดี|หมอ(?:บอก|ตรวจ|ว่า|นัด)|ปกติดี|ดีขึ้นแล้ว|ผ่านมาแล้ว|ปีที่แล้ว|สมัยก่อน|กลับบ้านได้|\b(?:doctor\s+(?:said|says|checked)|all\s+(?:fine|good|clear)|better\s+now|fine\s+now|last\s+year|years\s+ago|recovered|it\s+(?:was|turned\s+out)|appointment|already\s+(?:seen|checked))\b"),
    ("plan", r"ไปเที่ยว|ทริป|เตรียม|นัด|สอบ|ทำบุญ|วันเกิด|แต่งงาน|ย้าย(?:บ้าน|หอ)|เรียนต่อ|ซื้อ|ขาย|สูตร|ทำ(?:กับข้าว|ขนม)|แนะนำ|\b(?:trip|travel\w*|vacation|birthday|wedding|recipe|cook\w*|moving|exam|recommend|weekend|planning|holiday|buy|sell)\b"),
)
_CONCEPTS = tuple((n, re.compile(p, re.I)) for n, p in _CONCEPTS)


def norm(t: str) -> str:
    """ทิ้งครึ่งอักษรเดี่ยวด้วย — เดิมข้อความเดียวที่มี \\ud800 ทำให้ตัวอ่านพังสามครั้งแล้วพักทั้งระบบ 5 นาที"""
    return _SPACE.sub(" ", _DIGIT.sub("0", _RUN.sub(r"\1\1\1", _LONE.sub("", str(t)).lower()))).strip()


def grams(t: str) -> set:
    """เลขช่องของทุกชิ้นตัวอักษรในข้อความที่ norm แล้ว"""
    crc, out = zlib.crc32, set()
    s = " " + t + " "
    for n in (2, 3, 4, 5):
        for i in range(len(s) - n + 1):
            out.add(crc(s[i:i + n].encode()) & MASK)
    w = _WORD.findall(t)
    for i, a in enumerate(w):
        out.add(crc(b"\x01" + a.encode()) & MASK)
        if i:
            out.add(crc(b"\x02" + w[i - 1].encode() + b" " + a.encode()) & MASK)
    return out


def ideas(t: str) -> list:
    """เลขช่องของแนวคิดที่พบ และทุกคู่ที่มาด้วยกัน — คนละช่องกับชิ้นตัวอักษร"""
    got = [n for n, rx in _CONCEPTS if rx.search(t)]
    keys = got + [a + "+" + b for i, a in enumerate(got) for b in got[i + 1:]]
    return [zlib.crc32(b"\x03" + k.encode()) & MASK for k in keys]


def windows(text: str) -> list:
    """ข้อความสั้น = ทั้งก้อน · ยาว = ช่วงที่ซ้อนกัน ตัดที่จบประโยคหรือเว้นวรรค"""
    t = str(text)[:CAP]
    if len(t) <= WIN * 1.5:
        return [norm(t)]
    parts = []
    for line in _END.split(t):
        line = line.strip()
        while len(line) > WIN:
            cut = line.rfind(" ", WIN // 2, WIN)
            cut = cut if cut > 0 else WIN
            parts.append(line[:cut])
            line = line[cut:].strip()
        if line:
            parts.append(line)
    out, cur = [], ""
    for p in parts:
        if cur and len(cur) + len(p) > WIN:
            out.append(cur)
            cur = cur[cur.rfind(" ", 0, max(1, len(cur) - 40)) + 1:] if len(cur) > 60 else cur     # ซ้อนท้ายช่วงก่อน
            cur = cur[-60:]
        cur = (cur + " " + p).strip()
    if cur:
        out.append(cur)
    return [norm(x) for x in out]


@lru_cache(maxsize=1)
def _model():
    raw = FILE.read_bytes()
    n = int.from_bytes(raw[:4], "little")
    meta = json.loads(raw[4:4 + n])
    body = zlib.decompress(raw[4 + n:])
    size = 1 << BITS
    idf = array("B", body[:size])
    ws = [array("b", body[size * (k + 1):size * (k + 2)]) for k in range(len(HEADS))]
    return meta, idf, ws


def _score(t: str, m) -> tuple:
    meta, idf, ws = m
    v = [(i, idf[i]) for i in grams(t) if idf[i]] + [(i, idf[i] * IDEA) for i in ideas(t) if idf[i]]
    norm2 = sum(x * x for _, x in v) ** 0.5
    if not norm2:
        return tuple(-9.0 for _ in HEADS)
    return tuple(sum(w[i] * x for i, x in v) * sc / norm2 + b for w, sc, b in zip(ws, meta["scale"], meta["bias"]))


@lru_cache(maxsize=512)
def scores(text: str) -> dict:
    """คะแนนดิบต่อเรื่อง (0 = ครึ่งต่อครึ่งในข้อมูลฝึก) — ค่าสูงสุดจากทุกช่วงของข้อความ"""
    m = _model()
    rows = [_score(w, m) for w in windows(text)] or [tuple(-9.0 for _ in HEADS)]
    return {h: max(r[k] for r in rows) for k, h in enumerate(HEADS)}


def suspect(text, level: str = "ask") -> dict | None:
    """{"kind", "strength"} หรือ None · level "ask" = ชัดพอจะถามเอง · "hint" = แค่บอก AI ว่าอาจมีอะไรซ่อนอยู่"""
    if not isinstance(text, str) or len(text.strip()) < 8:
        return None
    s, line = scores(text), _model()[0]["line"][level]
    k = max(HEADS, key=lambda h: s[h] - line[h])
    over = s[k] - line[k]
    if over < 0:
        return None
    out, near = {"kind": k, "strength": round(over, 3)}, max((h for h in HEADS if h != k), key=lambda h: s[h] - line[h])
    if over - (s[near] - line[near]) < NEAR:                               # สองเรื่องใกล้กันมาก — คนถามต้องถามเปิด ไม่เดา
        out["also"] = near
    return out


def margin(text) -> float:
    """ห่างจากเส้น hint แค่ไหน (ลบ = ต่ำกว่า) — ใช้ตัดสินว่าข้อความที่อ่านไม่ออกควรมีบรรทัดเบอร์เงียบๆ ไหม"""
    s, line = scores(str(text)), _model()[0]["line"]["hint"]
    return max(s[h] - line[h] for h in HEADS)
