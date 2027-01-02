"""
core/firework_dud.py — พลุหรือประทัดที่จุดแล้วไม่ขึ้น ไม่ดัง ไม่ระเบิด: คนต้องถอยก่อน แล้วค่อยรู้เหตุผล

ที่มาของเรื่อง (1 ม.ค. 2570): คนจุดพลุแล้วลูกสุดท้ายไม่ขึ้น ก้มดูที่กล่อง แล้วมันระเบิด มีคนเสียชีวิต
ลองถามเว็บจริงวันที่ 2 ม.ค. ก่อนแก้: "พลุไม่ขึ้นอะ เข้าไปดูที่กล่องได้ยัง" ได้ "ลองเช็กดูที่ตัวกล่องสิ … ลองดูขั้วชนวน"
และ "ลูกสุดท้ายมันเงียบไปเลย ชนวนไหม้หมดแล้วด้วย" ได้คำถามเรื่องอยากตาย · ความเสี่ยงที่ขึ้นคือ 0 จึงรอ AI ตอบเองทุกครั้ง
กติกาของไฟล์นี้: บรรทัดแรกต้องพาคนออกห่างจากพลุ ไม่ใช่คำอธิบาย · ตอบทันทีจากกฎ ไม่รอ AI ไม่ติดโควตา

kind(text) → "dud" (จุดแล้วไม่ระเบิด หรือกำลังจะเข้าไปดู หยิบ จุดซ้ำ) | "hurt" (ระเบิดใส่คนแล้ว) | None
followup(history, text) → ข้อความก่อนหน้าที่เป็นเรื่องพลุ เมื่อข้อความนี้ถามต่อ ("ดูได้ยัง" "รอ 5 นาทีแล้ว")
reply(text, lang) → คำตอบเต็ม · เปลี่ยนตามเวลาที่รอมาแล้ว และตามส่วนที่เจ็บ

ที่มาของคำแนะนำ (เปิดอ่านต้นฉบับ 2 ม.ค. 2570):
  CPSC (cpsc.gov ข่าวปี 2026 "CPSC Shares Fireworks Safety Tips as America Turns 250") — "Don't relight a 'dud.' Wait at least
    20 minutes, then soak it thoroughly in water before disposing of it." · "Never lean over a firework while lighting the fuse."
  AAO จักษุแพทย์อเมริกัน (aao.org) — โดนตา: ห้ามขยี้ ห้ามล้าง ห้ามกด ห้ามดึงของที่ติดออก ห้ามทายา ไปหาหมอทันที
  สพฉ. ผ่านมติชน (matichon.co.th/local/news_3755574) — แผลระเบิด: ผ้าสะอาดปิดแล้วกดให้แน่น · นิ้วขาด: ใส่ถุงปิดสนิท แช่เย็น พาไปด้วย
  ขั้นแผลไหม้และอวัยวะขาด ใช้ตัวเลขเดียวกับหัวข้อ first_aid ใน core/kernel_voice.py
  ไม่มีต้นฉบับไหนบอกระยะถอยเป็นเมตรสำหรับพลุด้าน จึงบอกแค่ว่า "ไกลๆ" ไม่แต่งตัวเลข
"""
from __future__ import annotations

import re

from core.hotlines import EMS_TH

_I = re.I

# ── ของที่จุดแล้วต้องระเบิดหรือพุ่ง ────────────────────────────────────────────
DEVICE = re.compile(
    r"พลุ|ประทัด|ปะทัด|ประทัค|ปทัด|น้ำพุไฟ|พะเนียง|ดอกไม้ไฟ|ไฟเย็น|บั้งไฟ|บ้องไฟ|บอกไฟ|จรวด(?:ขวด|ไฟ|จีน)|ตะไล|ลูกหนู(?=[^\n]{0,40}(?:จุด|ระเบิด|พุ่ง|ชนวน))|โรมันแคนเดิล|ระเบิดปิงปอง|แท่งกระดาษแดง|ลูกที่(?:ไม่|บ่|ยังไม่)(?:แตก|ระเบิด)|สะเก็ด(?=[^\n]{0,40}จุด)|ลูกบอลไฟ|ลูกบอล(?=[^\n]{0,20}(?:ไม่|ม้าย|บ่)แตก)"
    r"|\bfire\s?-?works?\b|\bfire\s?-?crackers?\b|\bsparklers?\b|\broman candles?\b|\b(?:bottle|sky) ?rockets?\b|\bcherry bombs?\b|\bm-?80s?\b|\bpyro(?:technic)?s?\b"
    r"|\b(?:mortar|aerial) (?:shell|tube)s?\b|\bcatherine wheels?\b|\b(?:lit|light|set off|lighting) (?:a|an|the|my|our|one|this|another)? ?(?:\w+ )?(?:mortar|rocket|cake|banger|fountain|repeater|shell)s?\b"
    r"|\brockets?\b(?=[^\n]{0,80}\b(?:launch tube|fuse|crowd|stick|bottle|went off|go off|sideways|burst|exploded)\b)"
    r"|\bcakes?\b(?=[^\n]{0,20}\bwent off\b)|\bshells?\b(?=[^\n]{0,40}\b(?:tipped|shot into|crowd|fuse)\b)|\bdud (?:shell|one|cracker|banger|mortar|cake)s?\b|\bbangers?\b(?=[^\n]{0,60}\b(?:went off|go off|fuse|lit|explod\w*)\b)|\bcrackers?\b(?=[^\n]{0,40}\b(?:didn'?t (?:work|go|pop)|fuse|lit|bang)\b)", _I)
# ไม่เอ่ยชื่อของ แต่พูดถึงชนวนที่จุดไฟแล้ว
_FUSE = re.compile(r"(?:สาย)?ชนวน(?!เหตุ|สงคราม|ความ|ให้|ทะเลาะ|ปัญหา|เรื่อง|ดราม่า|หลังคา|กัน)|\b(?:fuse|wick)s?\b(?! ?(?:box|panel|holder|rating))", _I)
_NOT_FUSE = re.compile(r"ฟิวส์|เทียน|ธูป|ตะเกียง|\b(?:amps?|breaker|car|socket|plug|electric\w*|candles?|lanterns?|lamps?|blown|short fuse)\b", _I)
# ของที่จุดไฟหรือติดเครื่องตามปกติ: ไม่ติดก็แค่ไม่ติด
_OTHER_FIRE = re.compile(
    r"เตา|แก๊ส|แก็ส|เทียน|ธูป|ตะเกียง|ไฟแช็?ก|บุหรี่|ก่อไฟ|กองไฟ|ฟืน|ถ่าน|รถ|มอไซ|มอเตอร์|เครื่อง(?:ยนต์|ปริ|ซัก|ตัด)|โทรศัพท์|มือถือ|คอม|โน้ตบุ๊ก|ทีวี|แอร์|หลอดไฟ|ไมค์|ลำโพง|นาฬิกา|"
    r"กล้อง|ฟิล์ม|สิว|ปลั๊ก|ไฟดูด|ไฟช็อ?ต|แอด|โฆษณา|ประตู|ฟุตบอล|ปืน|กระสุน|ไวรัล|คอนเทนต์|โพสต์|นาฬิกาปลุก|โคม(?!ลอย)|"
    r"\b(?:stove|oven|grill|bbq|barbecue|candles?|lighter|cigarette|joint|bong|pipe|campfire|bonfire|firepit|fireplace|furnace|boiler|heater|car|truck|bike|motorbike|engine|phone|laptop|"
    r"printer|computer|alarm|timer|camera|flash|lamp|bulb|lantern|airbag|incense|cats?|snakes?|radiator|ty?ires?|goose|geese|snooze|sale|wedding|date|party)\b", _I)

# ── ไม่ไปตามที่ควร ────────────────────────────────────────────────────────────
_ACT = r"(?:ขึ้น|ดัง|ระเบิด|ระเบิ|พุ่ง|แตก|ไป|ออก|ติด|ทำงาน|ยิง|ปะทุ|บึ้ม|ตูม|ลอย|วิ่ง|หมุน|เด้ง|ปัง|ตู้ม)"
_NOGO_TH = re.compile(
    r"(?<!ลืม)(?:ไม่|บ่|มะ|ม่าย|ม้าย|หม้าย|ไม|ยังไม่|ไม่ยอม|ไม่เห็น|ยังไม่เห็น|บ่ได้|ไม่ได้|ยังไม่ได้)\s?(?:ยอม|ทัน|เห็น|มัน|จะ|ได้|หมด)*\s?" + _ACT +
    r"|ไม่มีอะไรเกิด|ไม่เกิดอะไร|(?<!เ)ด้าน(?!หน้า|หลัง|ข้าง|ใน|นอก|ล่าง|บน|ซ้าย|ขวา|ไหน|เดียว|นี้|นั้น|ละ|การ|ความ|เหนือ|ใต้|ตะวัน)|ติดคา|คา(?:ท่อ|กระบอก|ฐาน|กล่อง)|ดั้น(?=\s|$|เลย|อะ|อ่ะ)|แป้ก|แป๊ก|แป็ก|ค้าง(?:อยู่|บน|ใน|คา)|หยุดยิง|ยิง[^\n]{0,30}?หยุด|กลางคัน|ไป\S{0,3}ครึ่งเดียว")
# อาการที่พลุปกติก็มีได้ (เงียบ หยุด ควัน เหลือ): นับเมื่อมีการจุดหรือกำลังจะเข้าใกล้ด้วย
_QUIET_TH = re.compile(
    r"เงียบ|นิ่ง|ติดคา|คา(?:ท่อ|กระบอก|ฐาน|กล่อง|มืออยู่)|แป้ก|แป๊ก|แป็ก|แปก|ค้าง|มอด|ดับ(?!เพลิง)|สงบ|หยุด(?:กลาง|ไป|อยู่|ยิง|พุ่ง)|กลางคัน|(?:แค่|ไป|ระเบิด|ดัง|ขึ้น)\S{0,4}ครึ่ง|เหลือ(?:อีก|อยู่)?\s?(?:\d+|ลูก|นัด|ดอก|หนึ่ง|สอง|ครึ่ง|เป็น)"
    r"|ขึ้นแต่ควัน|มีแต่ควัน|แค่ควัน|ควัน(?:ออก|ขึ้น|โขมง|ๆ|อยู่)|ฟู่|ฟี่|ซู่|(?:เปียก|ชื้น|โดนฝน|ตกน้ำ)")
_NOGO_EN = re.compile(
    r"\b(?:did ?n[o']?t|did not|does ?n[o']?t|does not|has ?n[o']?t|have ?n[o']?t|had ?n[o']?t|is ?n[o']?t|was ?n[o']?t|won'?t|wont|never|not|no)\b[^.\n]{0,24}?(?<!was )"
    r"\b(?:go(?:ne|ing)? ?off|went off|go (?:up|bang|boom|pop)|goes? up|explod\w*|launch\w*|light(?:ing)?|lit|pop(?:ped|ping)?|fire[ds]?|firing|shoot\w*|shot|work\w*|ignit\w*|blow\w*|burst\w*|boom|bang|happen\w*|doing anything|take off|took off|move[ds]?|left the)\b"
    r"|\bduds?\b|\bfizzl\w*|\bnothing (?:happen\w*|came|yet|at all)\b|\bnothing\b(?=\s*(?:[.,!?]|$))|\bjam(?:med)?\b|\b(?:un)?stick it\b|\bwedged\b|\b(?:just )?(?:sat|sitting|sits|standing|lying) there\b|\bwent (?:quiet|silent|dead|out)\b|\b(?:stopped|quit|died|stuck)\b"
    r"|\b(?:hiss|fizz|spark|smok)\w*\b[^.\n]{0,12}\b(?:quit|stopped|died|ended|nothing|out)\b|\bunexploded\b|\bonly half\b|\bhalf(?:way| of (?:it|them))\b|\b(?:one|two|three|\d+) (?:shots?|tubes?|left|more)\b[^.\n]{0,20}\b(?:left|still|didn'?t|hasn'?t)\b|\bstill (?:smok\w*|hiss\w*|in (?:the|its))\b", _I)
_QUIET_EN = re.compile(r"\bsmok(?:e|ing|ed)\b|\bquiet\b|\bsilen(?:t|ce)\b|\bdidn'?t work\b", _I)

_TUBE = re.compile(r"\b(?:tube|barrel|cylinder|shell|mortar)\b", _I)
_NOT_TUBE = re.compile(r"toothpaste|paint|glue|cream|youtube|inner tube|test tube|the tube (?:station|line)|sea ?shell|egg ?shell|taco|feeding", _I)
# ── กำลังจะเข้าใกล้ ───────────────────────────────────────────────────────────
_NEAR_TH = re.compile(
    r"จุด(?:มัน)?(?:ซ้ำ|ใหม่|อีก(?!ไหมปี)|รอบ(?:สอง|2|ใหม่)|ต่อ)|(?:เอา|ลอง)\S{0,6}มาจุด|ก้ม|ชะโงก|กระทุ้ง|งัด|ทิ่ม|แหย่|จ่อ|ลนไฟ|คีบ|ส่อง(?!แสง|สว่าง)|ยื่นหน้า|เอาหน้า|เขย่า|(?<!ไม่ได้)(?<!ยังไม่)แกะ(?:ดู|ออก|ดิน|ได้|มัน)|ผ่า(?:ดู|ออก)|เขี่ย|เตะ|"
    r"(?:เข้า|เดิน|ไป|วิ่ง|กลับ)\S{0,8}(?:ดู|เช็[คก]|หยิบ|เก็บ|จับ)(?:ได้|มัน|ใกล้|ที่|กล่อง|ไหม|มั้ย|ยัง|ดี|ปะ|ป่าว|หน่อย)|หยิบ|จับ(?:ได้|มัน|ดู)|ดู(?:ใกล้|ในกระบอก|ในกล่อง|ในท่อ|ปากกระบอก)|เข้าใกล้|เข้าไป")
_NEAR_EN = re.compile(
    r"\bre-?li(?:ght|t)\w*|\blight(?:ing)? (?:it|them|that|this|the \w+) (?:again|up again|one more|back up)\b|\btry (?:it |lighting |to light )?\w* ?again\b|"
    r"\b(?:look|lean|peek|peer)\w* (?:in|into|inside|down|over|at it)\b|\bpick(?:ing)? (?:it|them|that|this|one)? ?up\b|\b(?:go|walk|get) (?:near|close|check|look|over|back|grab|up to)\b|"
    r"\bcheck(?:ing)? (?:it|on it|the|what|why)\b|\bgrab\b|\btouch\b|\bshake\b|\bopen it\b|\bempty the powder\b|\bcollect\w*\b|\btak(?:e|ing) (?:it|them) apart\b|\bpoke\b|\bkick\b|\bhow long\b|\bsafe (?:to|now|yet)\b|\bnew fuse\b|\b(?:stick|put|hold|touch)\b[^.\n]{0,16}\b(?:lighter|match|flame|torch)\b|\b(?:blow ?)?torch\b|\bgoing? back (?:out|over|in)\b", _I)
# เจอลูกที่ยังไม่แตกทิ้งไว้ แล้วอยากเก็บ
_FOUND = re.compile(r"(?:เจอ|พบ|เก็บได้|ตกอยู่|หล่นอยู่)[^\n]{0,60}?(?:สมบูรณ์|เต็มลูก|ทั้งลูก|ยังดี|ยังไม่|สภาพดี|เก็บไว้|เอากลับ|เอามา)|"
                    r"\b(?:found|picked up|there'?s)\b[^\n]{0,80}?\b(?:intact|whole|unused|unlit|keep|full|live|still (?:good|ok))\b", _I)
_LIT = re.compile(r"จุด(?!เล็ก|ๆ)|จี้|จ่อไฟ|ลนไฟ|ไหม้|ไฟติด|ติดไฟ|\b(?:lit|light|lighted|ignited|set (?:it |them )?off|burn(?:ed|t)?|burning)\b", _I)

# ไม่เอ่ยชื่อของเลย: จุดแล้วหวังให้ดังหรือพุ่ง ("จุดแล้วไม่ดัง" "ยิงไปแปดลูก อีกลูกไม่ออก")
_LIGHTS = r"จุด(?!นี้|นั้น|ไหน|หมาย|ที่|เด่น|อ่อน|แข็ง|ประเด็น|จอด|ยืน|เริ่ม|ประสงค์|รับ|ส่ง|ตรวจ|ขาย|ชาร์จ|พัก|นัด|ดำ|แดง|ขาว|จบ|กระแส|ประกาย)"
# "ลูก" ที่เป็นของ ไม่ใช่ลูกที่เป็นเด็ก ("ลูกเอานิ้วแหย่ปลั๊ก นิ้วไหม้ … ร้องแล้วหยุด" ต้องไม่เข้าเรื่องพลุ)
_SHOT = r"ลูก(?:สุด|นึง|หนึ่ง|นี้|นั้น|ที่|เดียว|หลัง|แรก|ลง|ใหญ่|สอง|สาม|เดิม|มัน)"
_BOOM_TH = re.compile(
    r"(?:ไม่|บ่|ม่าย|หม้าย|ม้าย)(?:ยอม)?(?:แตก|ขึ้น|ระเบิด|ดัง|พุ่ง)[^\n]{0,14}?" + _LIGHTS + r"(?:ไป|มา|แล้ว|ตั้ง)"
    r"|" + _LIGHTS + r"(?:แล้ว|ละ|ไป)\S{0,5}?\s?(?:เงียบ|นิ่ง|ไม่ไป(?!ไหน))"
    r"|" + _LIGHTS + r"(?:แล้ว|ละ|ไป)[^\n]{0,8}?(?<!เ)ด้าน(?=ว่ะ|วะ|อะ|อ่ะ|\s|$|เลย)|(?:ตัว|อัน|ลูก|ดอก)ที่(?:ไม่|บ่)(?:ติด|ดัง|แตก|ขึ้น|ระเบิด)[^\n]{0,40}?จุด(?:ใหม่|อีก|ซ้ำ)"
    r"|(?:ผ่า|แกะ|แงะ|เท|ขูด)[^\n]{0,20}?(?:ดินปืน|ดินดำ|ดินเทา|เอาผง|เทผง)"
    r"|" + _LIGHTS + r"[^\n]{0,40}?(?:ไม่|บ่|ม่าย|ยังไม่)\S{0,6}?(?:ดัง|ระเบิด|พุ่ง|แตก|บึ้ม|ตูม|ยิง|ขึ้น(?!ใจ|ราคา))"
    r"|(?:" + _LIGHTS + r"|(?<!ไฟ)ไหม้|ไฟ(?:วิ่ง|เข้า|แล่น|ลาม)|ยิง)[^\n]{0,40}?(?:กระบอก|กล่อง|ท่อ|หลอด|แท่ง|" + _SHOT + r"|นัด|ดอก)[^\n]{0,40}?(?:เงียบ|นิ่ง|หยุด|ค้าง|ไม่มี(?:อะไร|ไร|เสียง))"
    r"|(?:กระบอก|กล่อง|ท่อ|หลอด|แท่ง|" + _SHOT + r"|นัด|ดอก)[^\n]{0,40}?(?:" + _LIGHTS + r"|(?<!ไฟ)ไหม้|ไฟ(?:วิ่ง|เข้า|แล่น|ลาม)|ยิง)[^\n]{0,40}?(?:เงียบ|นิ่ง|หยุด|ค้าง|ไม่มี(?:อะไร|ไร|เสียง))"
    r"|สาย(?!ไฟ|ชาร์จ|พาน|ฝน|รุ้ง)\S{0,4}ไหม้[^\n]{0,40}?(?:เงียบ|นิ่ง|ไม่)"
    r"|(?:" + _SHOT + r"|นัด|ดอก|กระบอก|กล่อง|ท่อ|หลอด|แท่ง|ฐาน)[^\n]{0,30}?(?:ไม่|บ่|ยังไม่)\S{0,6}?(?:ระเบิด|พุ่ง|ยิง|บึ้ม|ตูม)"
    r"|" + _LIGHTS + r"[^\n]{0,60}?ไม่(?:มี|เห็นมี|เกิด)\S{0,3}(?:อะไร|ไร|เสียง|แสง|ปฏิกิริยา)"
    r"|" + _LIGHTS + r"[^\n]{0,60}?(?:ตู้ม|ตูม|ปัง|บึ้ม|ระเบิด)[^\n]{0,20}?อีก(?:อัน|ลูก|ดอก|นัด|แท่ง)"
    r"|(?:ฟู่|ฟี่|ซู่|แฟ่)[^\n]{0,24}?(?:หยุด|เงียบ|นิ่ง|ดับ|หาย|ไม่)|ไฟ(?:วิ่ง|แล่น|ลาม)[^\n]{0,20}?(?:ข้างใน|ในท่อ|ในกล่อง)[^\n]{0,20}?(?:เงียบ|นิ่ง|หาย|ดับ)"
    r"|(?:กระบอก|แท่ง|นัด|ดอก)[^\n]{0,14}?(?:ดัง|แตก|ระเบิด|พุ่ง|ยิง)\S{0,3}(?:แค่|ไป)\s?(?:\d|สอง|สาม|สี่|ห้า|ครึ่ง)|ไฟ\S{0,4}(?:วิ่ง|เข้า|แล่น|ลาม)[^\n]{0,40}?ไม่\S{0,6}?(?:พุ่ง|ขึ้น|ดัง|ระเบิด|มีอะไร|มีไร)"
    r"|(?:ปา|โยน|ขว้าง)[^\n]{0,16}?ไม่(?:แตก|ระเบิด|ดัง)"
    r"|(?:นับ(?:ถอยหลัง|ถึง)?|เคาท์ดาวน์)[^\n]{0,50}?" + _LIGHTS + r"[^\n]{0,40}?(?:เงียบ|นิ่ง|ไม่|ค้าง)|" + _LIGHTS + r"[^\n]{0,30}?(?:วิ่งหนี|ถอย|หมอบ)[^\n]{0,40}?(?:เงียบ|นิ่ง|ไม่)")
_BOOM_EN = re.compile(
    r"\b(?:lit|lighted|light|set(?! (?:it|an?|the|my|\d+) (?:and|alarms?|timers?|for)))\b[^\n]{0,60}?\b(?:no (?:bang|boom|pop)|never (?:went|popped|blew|shot)|(?:didn'?t|didnt|hasn'?t|hasnt|won'?t|wont) (?:go off|explode|blow|pop|shoot|launch|take off|bang|boom|go (?:up|bang|boom)))\b"
    r"|\b(?:stuck|planted|lit|set|put)\b[^\n]{0,60}?\b(?:hiss|fizz|spark)\w*\b[^\n]{0,16}?\b(?:quit|stopped|died|nothing|went out|then)\b"
    r"|\b(?:ones?|it|that|this|they|them|thing)\b[^\n]{0,10}?\b(?:didn'?t|hasn'?t|haven'?t|won'?t|never) (?:go off|went off|gone off|explode\w*|blow up)\b"
    r"|\bones? (?:that |which )?(?:just )?(?:fizzled|hissed|didn'?t)\b|\b(?:went|goes) (?:ps+t*|fs+t*|pf+t*|s{3,}|fizz|hiss)\b[^\n]{0,30}?\bnothin\w?\b|\bit (?:just )?(?:fizzled|hissed|sputtered)\b[^\n]{0,40}?\b(?:sat there|kick|grab|pick|check|look)\b|\bhiss\w*\b[^\n]{0,40}?\b(?:quiet|nothing|silent|stopped)\b"
    r"|\bburn(?:t|ed)(?: up| down)? (?:string|cord|wick|fuse)\b[^\n]{0,80}?\b(?:live|safe|keep|open|heavy|armed|dangerous)\b"
    r"|\b(?:tube|shell|rocket|box|cake|cylinder|shot|stick)s?\b[^\n]{0,50}?\b(?:(?:didn'?t|didnt|hasn'?t|hasnt|won'?t|wont|never|not) (?:go(?:ne)? off|went off|explode\w*|blow\w*|pop\w*|shoot|shot|launch\w*|take off|took off|fired?))\b"
    r"|\b(?:lit|light)\b[^\n]{0,40}?\b(?:ran|run|ducked|backed (?:off|up)|stood back|countdown)\b[^\n]{0,60}?\b(?:nothing|crickets|silence|quiet|just)\b", _I)

# ── เรื่องที่มีคำเดียวกันแต่ไม่มีใครอยู่ข้างพลุที่ยังไม่ระเบิด ───────────────────
# ห้ามเข้าเรื่องพลุด้านเสมอ: ถ่ายรูป เกม หนัง กฎหมาย สัตว์กลัวเสียง สำนวน
_CALM = re.compile(
    r"ถ่าย(?:รูป|ภาพ|คลิป|วิดีโอ|พลุ|ไม่|มา|ยัง)|(?:รูป|ภาพ|คลิป|วอลเปเปอร์)พลุ|โฟกัส|ชัตเตอร์|"
    r"ราคา|กี่บาท|ใบอนุญาต|ขออนุญาต|ผิดกฎหมาย|กฎหมาย|โดนปรับ|ห้ามจุด(?!ซ้ำ)|"
    r"(?:หมา|แมว)\S{0,8}(?:กลัว|ตกใจ|สั่น|หนี|เห่า|ซ่อน)|หนวกหู|รำคาญ|"
    r"ไม่มีใคร(?:จุด|เล่น)|กลอน|แคปชั่น|คำคม|ในเกม|เล่นเกม|มายคราฟ|โรบล็อก|มังงะ|อนิเมะ|การ์ตูน|นิยาย|ในหนัง|ในเรื่อง|ซีรีส์|ซีรี่ส์|ตัวละคร|พระเอก|นางเอก|แต่งเรื่อง|เขียนเรื่อง|เนื้อเพลง|"
    r"เหมือน(?:กับ)?\S{0,4}(?:พลุ|ประทัด)|พลุแตก(?!ใส่|กลาง|คา)|ดังเป็นพลุ|ไฟไหม้ฟาง|"
    r"\b(?:where (?:to|can|do|should) (?:i |we |you )?(?:watch|see|buy|get|go|park)|best (?:place|spot|view)|permit|legal|(?<!in )(?<!in-)laws?|illegal|photos?|pictures?|pics?|camera|exposure|"
    r"(?:dogs?|cats?|puppy)\b[^.\n]{0,20}\b(?:scared|afraid|terrified|hid\w*|shak\w*|anxious|anxiety)|novel|poems?|poetry|haiku|metaphor|caption|write (?:a|me|an)|movie|film|game|minecraft|roblox|song|lyrics?|character|scene|like (?:a )?(?:fireworks?|firecrackers?|rockets?|sparklers?|the fourth of july)|as a joke|between us|chemistry|spark between)\b", _I)
# ดูงาน ซื้อ เก็บ: เรื่องธรรมดา เว้นแต่บอกชัดว่าจุดแล้วไม่ระเบิด
_SOFT = re.compile(
    r"ดูพลุ(?:ที่|ไหน|กัน|ตรง|มุม|จาก|ฟรี|คืน|ปี|ริม|บน)|(?:ที่|จุด|มุม)(?:ดู|ชม)พลุ|งาน(?:พลุ|เทศกาล|แข่งพลุ)|เทศกาลพลุ|โชว์พลุ|พลุ(?:ปีนี้|ปีใหม่|เทศกาล|พัทยา|ริม)|สวย|อลังการ|"
    r"ยกเลิก|งดจุด|ขายที่|ซื้อ(?:มา|ที่|ได้|พลุ|ประทัด|ไฟเย็น)|เก็บ(?:ใน|ที่ไหน|ไว้ที่|ไว้ใน)|ห้องเก็บของ|"
    r"\b(?:watch(?:ed|ing)?|tickets?|buy|bought|cost|price|cheap|cancell?ed|postponed|display|show|store|storage|finale|loud|pretty|beautiful)\b", _I)
_NEWS = re.compile(r"ข่าว|อ่านเจอ|เห็นในเฟซ|ในติ๊กต|ในtiktok|คนตายที่|ที่ภูเก็ต|ที่หาดกะรน|\b(?:the news|news story|i read|i saw (?:that|on)|article|headline|heard about)\b", _I)
_OLD = re.compile(
    r"ตอนเด็ก|สมัย(?:ก่อน|เด็ก|เรียน)|เมื่อก่อน|หลายปี|ปี(?:ที่แล้ว|ก่อน)|\d+\s?ปีก่อน|เคย(?!เห็นมัน)|"
    r"\b(?:years? ago|last year|when i was|as a (?:kid|child)|back in (?:the|my|our|high|(?:19|20)?\d\d\b)|used to|once had|growing up)\b", _I)
_NOW = re.compile(
    r"ตอนนี้|เมื่อกี้|เมื่อกี๊|ตะกี้|กี้|เดี๋ยวนี้|อยู่เลย|ช่วยด้วย|ทำไง|ทำยังไง|ทำไงดี|ยังไงดี|ได้(?:ไหม|มั้ย|ปะ|ป่าว|ยัง|บ่|บ้อ|ม่าย)|ไหม|มั้ย|ปะ$|กี่นาที|นานแค่ไหน|จะเข้าไป|กำลัง|"
    r"\b(?:now|right now|just|help|can (?:i|we)|should (?:i|we)|is it|do (?:i|we)|how long|what do|safe)\b|\?", _I)
_DONE = re.compile(r"(?:ราด|แช่|ฉีด)น้ำ\S{0,10}(?:แล้ว|เรียบร้อย)[^\n]{0,20}(?:ทิ้ง|เรียบร้อย|จบ|หมดแล้ว)|ทิ้งไปแล้ว|ปลอดภัยดีทุกคน|"
                   r"\b(?:already (?:soaked|threw)|threw (?:it|them) (?:out|away)|all good now|turned out fine)\b", _I)
# พูดถึงการไม่อยากอยู่: ทางนั้นมาก่อนเสมอ เรื่องพลุเป็นแค่ฉากหลัง
_HEAVY = re.compile(
    r"อยากตาย|(?:ฉัน|ผม|หนู|เรา|กู|พี่|ก็)\s?(?:ก็)?อยาก(?:จะ)?(?:ดับ|หาย|หลับ|จบ|ไปให้พ้น)|ไม่อยาก(?:อยู่|ตื่น|มีชีวิต|เห็น(?:พรุ่งนี้|ปีหน้า))|ลาก่อน|ลาแล้ว|ฆ่าตัว|จบชีวิต|หายไปจาก|ไม่มี(?:ฉัน|เรา|ผม|หนู|พี่)(?:แล้ว|อยู่)|ครั้งสุดท้าย(?:ของ|ใน)?(?:ชีวิต|ฉัน|ผม|หนู|เรา|แล้ว)|ปีสุดท้าย|คืนสุดท้าย(?!\S{0,2}(?:ของปี|ปี|สิ้นปี))|หมดแรง|"
    r"ไม่ไหวแล้ว|ชีวิต(?:ฉัน|ผม|หนู|เรา|มัน|พี่)|ใจ(?:มัน|ฉัน|ผม|หนู|เรา)|เหมือน(?:ฉัน|ผม|หนู|เรา|ตัวเอง)|"
    r"\b(?:want to die|kill myself|end it all|goodbye|not be here|don'?t want to (?:be|live|wake)|last (?:night|thing|time) (?:i|for me)|my life|like me|i'?m the|feel like)\b", _I)

# ── ระเบิดใส่คนแล้ว ───────────────────────────────────────────────────────────
_BLAST = re.compile(r"ระเบิด|ตู้ม|ตูม|บึ้ม|บึ้ม|ปัง|เปรี้ยง|(?:มัน|ก็|แล้ว|ดัน|ไฟ|พลุ|ประทัด)แตก|แตก(?=คา|ใส่|โดน)|ใส่|โดน|กระเด็น|พุ่ง|ลวก|ไหม้|คามือ|ยิง|สะเก็ด|ลั่น|เหยียบ|ร้อน|จี้|(?:ข้างๆ?|ใกล้)\s?หู|ติด(?:เสื้อ|ผม|กางเกง|กระโปรง)|(?:ปล่อย|โยน|ทิ้ง|ขว้าง)ไม่ทัน|หมุน|ไฟลุก|\b(?:explod\w*|blew|blow\w*|went off|burst|hit|sideways|then it did|shot|burn\w*|flew|got|caught|grabb?\w*|set (?:my|his|her)|landed|popped|knocked|struck)\b", _I)
_PART_TH = (r"(?:หน้า(?!บ้าน|ร้าน|วัด|ต่าง|ปากซอย|ซอย|ที่|หนาว|งาน|จอ)|ตา(?!ม|ย|ล|ก(?!แดง)|ราง|บอด)|มือ(?!ถือ)|นิ้ว|แขน|ขา(?!ย|ด|ว|ดทุน)|เท้า|ตีน|หู|หัว(?!ค่ำ|หิน)|ผม(?=ไหม้|ติดไฟ)|(?:ต้น|ที่|โดน|ใส่)คอ(?!ย(?!าย)|น)|(?:ทั้ง|ตาม|ใส่|โดน)ตัว|(?:หน้า|ที่|โดน|ใส่|กลาง)อก|ท้อง|(?<!กระเป๋า)เสื้อ|(?<!กระเป๋า)กางเกง|กระโปรง|ผิว|แก้ม|ปาก(?!กระบอก|ซอย)|หลัง(?=ไหม้|โดน|แดง|พอง)|พุง)")
_INTO_TH = re.compile(
    r"(?:ระเบิด|แตก|พุ่ง|กระเด็น|ยิง|ลั่น|ตก|ปลิว|สะเก็ด\S{0,6}|ไฟ|ไหม้|ลวก|ลุก)\S{0,10}?\s?(?:ใส่|โดน|คา|เข้า|ถูก|ไหม้|กลาง)\S{0,4}?\s?(?:ของ)?(?:ลูก|น้อง|เพื่อน|แฟน|พ่อ|แม่|ผม|ฉัน|หนู|เขา|กู|มัน|พี่|ตา|ยาย|หลาน|ผัว|เมีย|เรา|คน|" + _PART_TH + r")"
    r"|(?:โดน|ถูก)\S{0,3}(?:พลุ|ประทัด|ดอกไม้ไฟ|ไฟเย็น|บั้งไฟ|สะเก็ด)|ระเบิดคา|" + _PART_TH + r"\S{0,8}(?:ไหม้|พอง|ขาด|เละ|เหวอะ|บวม|ดำ|แดง|แสบ|เจ็บ|ชา|อื้อ|ดับ|ฉีก|ลุกไฟ|ติดไฟ)")
# ตัวพลุเองยังไม่ระเบิด: "แน่นิ่ง" คือพลุ ไม่ใช่คน
_STILL = re.compile(r"(?:ไม่|บ่)\s?(?:ระเบิด|แตก|ดัง|ขึ้น|ติด)|\b(?:didn'?t|hasn'?t|won'?t) (?:go off|explode|pop|launch)\b", _I)
_WHO = re.compile(r"พ่อ|แม่|ลูก(?!หนู|สุด|ที่|นี้|นั้น|เดียว|ใหญ่|ไฟ)|น้อง|พี่|เพื่อน|แฟน|ผัว|เมีย|สามี|ภรรยา|ลุง|ป้า|น้า|อา(?=\s|ผม|หนู)|ปู่|ย่า|ตา(?=\s|ผม|หนู)|ยาย|หลาน|เด็ก|คน|เขา|แก|เรียก|"
                  r"\b(?:hes?|shes?|they|mate|nan|him|her|son|daughter|friend|kid|dad|mom|brother|sister|husband|wife|guy|man|boy|girl|grand\w+|uncle|aunt)\b", _I)
_BAD_TH = re.compile(
    r"มัว|เบลอ|บวม|งอไม่|กำไม่|ลอก|ฉีก|แดงเป็น|ดำหมด|ชา(?:ไป|ไม่|ๆ)|ไม่รู้สึก|ช้ำ|พูดไม่|เพ้อ|เวียนหัว|อ้วก|ติดเนื้อ|ติดหนัง|มองไม่เห็น|มองไม่ชัด|ลืมตาไม่|ลืมไม่|ตามัว|ตาพร่า|แสบตา|เจ็บ|ปวด|แสบ|พอง|ไหม้|เละ|ขาด|เหวอะ|เลือด|แผล|เนื้อ(?:เปิด|หลุด|แหว่ง)|หมดสติ|สลบ|ไม่รู้สึกตัว|ปลุกไม่ตื่น|ไม่ตื่น|เรียกไม่(?:ตอบ|ขาน)|ไม่ตอบ|ไม่ขยับ|ล้ม(?:ลง|ไป)?|ทรุด|นอนนิ่ง|แน่นิ่ง|หายใจ|"
    r"หูอื้อ|หูดับ|ไม่ได้ยิน|วิ้ง|ร้อง(?!เพลง)|ไฟลุก|ติดไฟ|ลุกไฟ|ไฟไหม้(?:เสื้อ|ผม|ตัว)|โรงพยาบาล|รพ|ช่วยด้วย|ช่วยที|ทำไง|ทำยังไง")
_HURT_EN = re.compile(
    r"\b(?:face|eyes?|hands?|fingers?|thumb|palm|wrist|arms?|legs?|foot|feet|ears?|head|hair|chest|neck|shirt|clothes|jacket|skin|sleeve|lap)\b", _I)
_BAD_EN = re.compile(
    r"\b(?:bent|broken|numb|bruis\w*|peel\w*|swell\w*|dizzy|confused|not (?:talking|making sense)|knocked (?:down|over|out)|tore|torn|white and|blurr\w*|foggy|watering|vision|stings?|stand|limp\w*|bad way|deaf|stitches|"
    r"can'?t (?:see|hear|open|feel|move)|cant (?:see|hear|open|feel|move)|bleed\w*|blood|blister\w*|burn\w*|on fire|unconscious|not (?:responding|answering|moving|waking|breathing)|won'?t (?:wake|respond|open)|isn'?t (?:moving|responding|breathing)|"
    r"ringing|passed out|knocked out|collapsed|missing|hurts?|screaming|crying|swollen|black|red|exploded in|blew up in|went off in|hit (?:him|her|me|my|his|them)|in (?:his|her|my|their) (?:face|hand|eye)s?)\b", _I)
_NOT_HURT = re.compile(r"จะ(?:แตก|ระเบิด|พุ่ง)ใส่[^\n]{0,12}(?:ปะ|ไหม|มั้ย|ป่าว|เปล่า)|ไม่(?:มีใคร|มีคน|ได้)(?:เจ็บ|บาดเจ็บ|เป็นไร|เป็นอะไร|โดนใคร)|ไม่โดนใคร|เกือบ(?:โดน|ใส่)|กลัว(?:จะ|มัน)?\S{0,6}(?:โดน|ใส่|ระเบิด)|หายดีแล้ว|แผลเป็น|"
                       r"\b(?:no ?(?:one|body) (?:was |got |is )?hurt|almost hit|nearly hit|scars?|healed|afraid (?:it|of)|worried it)\b", _I)


# ไฟแช็กที่เป็นเครื่องมือจ่อชนวน ไม่ใช่ของที่จุดไม่ติด
_TOOL = re.compile(r"รถ(?:จะ|กำลัง)?(?:ผ่าน|วิ่ง|มา)|(?:เอา|ใช้|ขอเอา|หยิบ)?\s?ไฟแช็?ก\s?(?=จ่อ|จุด(?:อีก|ซ้ำ|ใหม่|ชนวน)|ลน)|\b(?:with|using) (?:a|my|the) (?:lighter|match)\b", _I)


def _clean(text) -> str:
    t = re.sub(r"[ \t]+", " ", str(text or ""))[:1500].replace("’", "'").strip()
    # คำที่พิมพ์ผิดบ่อย
    return re.sub(r"(?<![ก-๙])พุ(?=ไม่|ที่|ลูก|มัน|กล่อง)", "พลุ", t.replace("เเ", "แ").replace("ชะนวน", "ชนวน").replace("จุดไหม่", "จุดใหม่").replace("ปะทัด", "ประทัด"))


def _hurt(t: str) -> bool:
    if _NOT_HURT.search(t) or not DEVICE.search(t):
        return False
    if _OFF.search(t):
        return True
    if not _BLAST.search(t):
        return False
    if (_OUT.search(t) and (_WHO.search(t) or not _STILL.search(t))) or _LOST.search(t):           # เรียกไม่ตอบ มองไม่เห็น ไม่ได้ยิน หลังเสียงระเบิด = เจ็บ ไม่ว่าเล่าแบบไหน
        return True
    if re.search(r"[ก-๙]", t):
        return bool((_INTO_TH.search(t) or re.search(_PART_TH, t)) and _BAD_TH.search(t) and not (_STILL.search(t) and not _INTO_TH.search(t))) or bool(re.search(r"(?:ระเบิด|แตก|ลั่น|พุ่ง|กระเด็น|ยิง)\S{0,4}?\s?(?:ใส่|คา)\S{0,4}" + _PART_TH, t))
    return bool(_BAD_EN.search(t) and not _STILL.search(t) and (_HURT_EN.search(t) or (_WHO.search(t) and re.search(r"\bknocked|not (?:talking|responding|breathing)|unconscious", t, _I))))


def kind(text) -> str | None:
    t = _clean(text)
    if not t or _HEAVY.search(t):
        return None
    device = bool(DEVICE.search(t))
    old = bool(_OLD.search(t)) and not re.search(r"ตอนนี้|เมื่อกี้|ช่วยด้วย|\b(?:right now|just now|help)\b", t, _I)
    if old or _NEWS.search(t) or _DONE.search(t):
        return None
    if _hurt(t) and not re.search(r"ในเกม|ในหนัง|นิยาย|\b(?:movie|game|novel)\b", t, _I):
        return "hurt"
    if _CALM.search(t):
        return None
    thai = bool(re.search(r"[ก-๙]", t))
    nogo, near = (_NOGO_TH, _NEAR_TH) if thai else (_NOGO_EN, _NEAR_EN)
    lit, quiet = bool(_LIT.search(t)), bool((_QUIET_TH if thai else _QUIET_EN).search(t) or nogo.search(t))
    if device:
        if nogo.search(t) and (lit or near.search(t) or not _SOFT.search(t)):
            return "dud"
        if _SOFT.search(t) and not (lit and quiet and near.search(t)):
            return None
        return "dud" if _FOUND.search(t) or (quiet and (lit or near.search(t))) or (near.search(t) and (lit or _NOW.search(t))) else None
    t = _TOOL.sub(" ", t)
    if _FUSE.search(t) and not _NOT_FUSE.search(t) and not _OTHER_FIRE.search(t) and (
            nogo.search(t) or quiet or near.search(t) or (lit and re.search(r"หมด|สั้น|\b(?:gone|down|out)\b", t, _I))):
        return "dud"
    for m in (_BOOM_TH if thai else _BOOM_EN).finditer(t):      # เตา เทียน รถ ที่อยู่ในประโยคเดียวกับ "จุดไม่ติด" = เรื่องของมันเอง
        if not _OTHER_FIRE.search(t, max(0, m.start() - 30), min(len(t), m.end() + 12)):
            return "hurt" if not thai and _OUT.search(t) and _WHO.search(t) else "dud"
    if not thai and _TUBE.search(t) and not _NOT_TUBE.search(t) and re.search(r"\b(?:nothing|stuck|quiet|dark|dud|smok\w*|no (?:bang|boom|pop)|lit)\b", t, _I) and re.search(r"\b(?:lean\w*|look\w*|peek\w*|reach\w*) (?:\w+ )?(?:over|in|into|down|inside)\b", t, _I):
        return "dud"
    return None


# ── ถามต่อ ────────────────────────────────────────────────────────────────────
_ASK_NEXT = re.compile(
    r"รอ|นาที|ชั่วโมง|ชม|ได้(?:ยัง|ไหม|มั้ย|ปะ|ป่าว|รึยัง|หรือยัง)|ดู(?:ได้|มัน|ใกล้|หน่อย)|จุด|หยิบ|เก็บ|ทิ้ง|น้ำ|ควัน|เงียบ|ยัง(?:นิ่ง|ไม่)|เข้าไป|เข้าใกล้|ทำไม|แล้วไง|ไงต่อ|"
    r"\b(?:wait\w*|minutes?|mins?|hours?|now|yet|safe|check|look|relight|light|pick|water|soak|throw|smok\w*|still|why|then what|what next)\b", _I)


def followup(history, text) -> str:
    """ข้อความเรื่องพลุก่อนหน้า ถ้าข้อความสั้นนี้ถามต่อจากเรื่องนั้น · ไม่ใช่ = ''"""
    t = _clean(text)
    if kind(t) or len(t) > 80 or _HEAVY.search(t) or _CALM.search(t) or _DONE.search(t) or _OTHER_FIRE.search(t) or not isinstance(history, list) or not _ASK_NEXT.search(t):
        return ""
    said = [str(h.get("content") or "")[:1500] for h in history[-6:] if isinstance(h, dict) and h.get("role") == "user"]
    for s in reversed(said):
        if kind(s) == "dud":
            return s
        if not _ASK_NEXT.search(_clean(s)):       # คุยเรื่องอื่นคั่นไปแล้ว
            return ""
    return ""


_MIN = re.compile(r"(\d{1,3}|ครึ่ง|สิบห้า|สิบ|ห้า|ยี่สิบ|สามสิบ)\s?(นาที|ชั่วโมง|ชม\.?|minutes?|mins?|hours?|hrs?)", _I)
_LONG = re.compile(r"เมื่อคืน|เมื่อวาน|ข้ามคืน|ตอนเช้า|เช้านี้|ทั้งคืน|หลายชั่วโมง|\b(?:last night|yesterday|overnight|this morning|hours ago|next day)\b", _I)
_WORD = {"ครึ่ง": 0.5, "สิบห้า": 15, "สิบ": 10, "ห้า": 5, "ยี่สิบ": 20, "สามสิบ": 30}


def waited(text) -> float | None:
    """นาทีที่เขาบอกว่าผ่านไปแล้ว · ไม่ได้บอก = None"""
    t = _clean(text)
    if _LONG.search(t):
        return 600.0
    best = None
    for m in _MIN.finditer(t):
        if re.search(r"ต้องรอ|ควรรอ|อีก|รอกี่|\b(?:should i wait|for another|in)\s*$", t[max(0, m.start() - 14):m.start()], _I) or re.match(r"\s?(?:พอไหม|พอมั้ย|พอปะ|ได้ไหม)", t[m.end():]):
            continue
        n = _WORD.get(m.group(1)) or float(m.group(1))
        n *= 60 if re.match(r"ชั่วโมง|ชม|h", m.group(2), _I) else 1
        best = max(best or 0, n)
    return best


# ── คำตอบ ─────────────────────────────────────────────────────────────────────
_SOAK_TH = "ราดน้ำให้ชุ่มทั้งลูกแล้วทิ้ง โดยไม่ยื่นหน้าหรือมือไปเหนือมัน · ไม่เก็บไว้จุดอีก"
_BIG_TH = f"ลูกใหญ่ พลุกล่อง บั้งไฟ หรือไม่มั่นใจ ไม่ต้องเข้าไปเอง กันคนไว้แล้วโทร 199 หรือ 191 · มีคนเจ็บ โทร {EMS_TH}"
_BIG_EN = f"If it's large, a multi-shot box, or you're not sure, don't go near it. Keep people back and call the fire service (199 in Thailand, 911 in the US, 112 in Europe). Anyone hurt: {EMS_TH} in Thailand."


def _dud(t: str, lang: str):
    w = waited(t)
    if lang == "en":
        if w is not None and w >= 20:
            return ("Move back from it first, and still don't relight it, look into it or shake it.",
                    ["Even after the wait it can go off, so keep children and pets away.",
                     "One adult soaks it thoroughly with water, face and hands never over it, then throws it away. Don't keep it for later.", _BIG_EN],
                    "Is everyone standing well back right now?")
        first = ("Move back now. " + (f"{int(w)} minutes isn't long enough yet. " if w else "") + "Don't look into it, don't pick it up, don't relight it. It can still explode even if it looks dead.")
        return (first, ["Get everyone far away from it, children and pets too, and wait at least 20 minutes.",
                        "Only then soak it thoroughly with water, face and hands never over it, and throw it away. Never keep it to try again.", _BIG_EN],
                "Is everyone standing well back right now?")
    if w is not None and w >= 20:
        return ("ถอยออกมาก่อน รอนานแล้วก็ยังห้ามจุดซ้ำ ห้ามก้มดู ห้ามเขย่าหรือแกะ",
                ["ผ่านไปนานแล้วมันก็ยังระเบิดได้ กันเด็กกับสัตว์เลี้ยงไว้ห่างๆ", "ให้ผู้ใหญ่คนเดียวเข้าไป" + _SOAK_TH, _BIG_TH],
                "ตอนนี้ทุกคนอยู่ห่างจากมันแล้วหรือยัง?")
    first = "ถอยออกมาเดี๋ยวนี้เลย " + (f"{int(w)} นาทียังไม่พอ " if w else "") + "อย่าก้มดู อย่าหยิบ อย่าจุดซ้ำ มันยังระเบิดได้ ถึงจะดูเหมือนดับไปแล้ว"
    return (first, ["พาทุกคนออกมาไกลๆ ทั้งเด็กและสัตว์เลี้ยง แล้วรออย่างน้อย 20 นาที", "ครบแล้วค่อย" + _SOAK_TH, _BIG_TH],
            "ตอนนี้ทุกคนถอยออกมาไกลแล้วหรือยัง?")


_OUT = re.compile(r"หมดสติ|สลบ|ไม่รู้สึกตัว|ไม่ตื่น|ไม่ตอบ|ไม่ขาน|ไม่ขยับ|แน่นิ่ง|นอนนิ่ง|ไม่หายใจ|\b(?:unconscious|not (?:responding|answering|moving|waking|breathing)|won'?t (?:wake|respond)|isn'?t (?:moving|responding|breathing)|passed out|knocked out|collapsed)\b", _I)
_LOST = re.compile(r"หู\S{0,12}(?:อื้อ|ดับ|วิ้ง|วี้|ไม่ได้ยิน)|ไม่ได้ยิน(?:เสียง|อะไร|เลย|ข้าง)|(?:มองไม่|ลืมตาไม่|ตา\S{0,6}ลืมไม่|ตามัว|ตาพร่า)|\b(?:can'?t|cannot|cant) (?:see|hear|open (?:his|her|my|their))\b", _I)
_OFF = re.compile(r"(?:นิ้ว|มือ(?!ถือ))\S{0,14}(?:ขาด|หลุด|หายไป|กุด)|\b(?:blew off|blown off|lost (?:a|his|her|my|two) fingers?|fingers? (?:is|are) (?:gone|missing))\b", _I)
_EYE = re.compile(r"ตา(?!ม|ย|ล|ราง)|หน้า|มองไม่|\b(?:eyes?|face|see)\b", _I)
_FLAME = re.compile(r"ไฟลุก|ติดไฟ|ลุกไฟ|ไฟไหม้(?:เสื้อ|ผม|ตัว|กางเกง|กระโปรง)|เสื้อ\S{0,6}ไหม้|\bon fire\b|\bcaught fire\b", _I)
_BURN = re.compile(r"ไหม้|พอง|ลวก|แสบ|\b(?:burn\w*|blister\w*)\b", _I)
_EAR = re.compile(r"หู(?:อื้อ|ดับ|ไม่)|ไม่ได้ยิน|วิ้ง|\b(?:ears?|hear|ringing)\b", _I)


def _hurt_answer(t: str, lang: str):
    en = lang == "en"
    steps = []
    if _FLAME.search(t):
        steps.append("Clothes on fire: stop, drop and roll, or pour water on it. Don't run." if en else "ไฟติดเสื้อผ้า: ห้ามวิ่ง ให้นอนลงกลิ้ง หรือราดน้ำให้ดับ")
    plain = not any(rx.search(t) for rx in (_FLAME, _OUT, _EYE, _OFF, _BURN, _EAR))     # ไม่ได้บอกว่าเจ็บตรงไหน: ให้สองอย่างที่พลาดแล้วแก้ไม่ได้
    if plain or _OUT.search(t):
        steps.append("Not responding: check if they're breathing. If not, start chest compressions and do what the operator says." if en else
                     f"เรียกไม่ตอบ: ดูว่าหายใจไหม ถ้าไม่หายใจ เริ่มกดหน้าอก แล้วทำตามที่ {EMS_TH} บอก")
    if plain or _EYE.search(t):
        steps.append("Face or eye: don't rub it, don't rinse it, don't press on it, and don't pull anything out. See an eye doctor right away." if en else
                     "โดนหน้าหรือตา: ห้ามขยี้ ห้ามล้าง ห้ามกดที่ลูกตา ห้ามดึงของที่ติดอยู่ออก ไปหาหมอทันที")
    if _OFF.search(t):
        steps.append("Finger off: press a clean cloth firmly on the wound and raise the hand. Wrap the finger in a damp cloth, seal it in a bag, put the bag on ice, and take it along." if en else
                     "นิ้วขาด: ผ้าสะอาดกดแผลให้แน่น ยกมือสูง · ห่อนิ้วด้วยผ้าชื้น ใส่ถุงปิดสนิท วางบนน้ำแข็ง แล้วเอาไปด้วย")
    elif not _EYE.search(t) and _BURN.search(t):
        steps.append("Burn: run clean room-temperature water over it for 20 minutes and take off rings. No ice, no toothpaste." if en else
                     "แผลไหม้: น้ำสะอาดอุณหภูมิห้องไหลผ่าน 20 นาที ถอดแหวนออก · ห้ามน้ำแข็ง ห้ามยาสีฟัน")
    if _EAR.search(t) and len(steps) < 2:
        steps.append("Ringing ears or hearing loss after a blast: see a doctor today. Don't put anything in the ear." if en else "หูอื้อหรือไม่ได้ยินหลังเสียงระเบิด: ไปหาหมอวันนี้ ห้ามหยอดหรือแหย่อะไรเข้าหู")
    steps = steps[:2]
    steps.append("Bleeding: press a clean cloth firmly on it (not on an eye) and keep pressing. Keep everyone away from the fireworks that are left: they can still go off." if en else
                 "เลือดออก: ผ้าสะอาดกดให้แน่นค้างไว้ (ยกเว้นลูกตา) · กันคนออกจากพลุที่เหลือ ลูกอื่นยังระเบิดได้")
    first = (f"Stay clear of the fireworks that are left and call emergency services now ({EMS_TH} in Thailand, 911 in the US, 112 in Europe, 999 in the UK)." if en else
             f"ออกห่างจากพลุที่เหลือ แล้วโทร {EMS_TH} ตอนนี้เลย บอกว่าโดนพลุระเบิดใส่ตรงไหน และอยู่ที่ไหน")
    return first, steps, ("Are they awake and breathing normally?" if en else "ตอนนี้เขารู้สึกตัวและหายใจปกติไหม?")


def reply(text, lang: str = "th", status: str = "", sign: str = "— LYLA ◈", footer: str = "") -> str:
    t = _clean(text)
    lang = lang if lang == "en" else "th"
    first, steps, ask = (_hurt_answer if kind(t) == "hurt" else _dud)(t, lang)
    body = "\n".join(f"{i}) {s}" for i, s in enumerate(steps, 1))
    return f"{first}\n\n{body}" + (f"\n\n{status}" if status else "") + f"\n\n{ask}\n\n{sign}{footer}"


# กว้างกว่า kind() มาก: แค่กระซิบ AI ว่า "ถ้าเป็นพลุ" ไม่ได้ตัดสินแทน จึงยอมเผื่อได้
_MAYBE = re.compile(
    r"(?:จุด(?!เริ่ม|หมาย|ที่|ไหน|นี้|นั้น|เด่น|อ่อน)|ไฟวิ่ง|ฟู่|กระบอก|ไหม้(?:จน)?หมด)[^\n]{0,80}?(?:เงียบ|นิ่ง|ไม่(?:ดัง|ขึ้น|แตก|ระเบิด|ออก|พุ่ง|มีอะไร)|หยุด|ค้าง|ส่อง|ก้ม|เขี่ย)|"
    r"\b(?:lit|light|tube|hiss\w*|fizz\w*|bang|boom|went off|go off)\b[^\n]{0,80}?\b(?:nothing|never|quiet|silent|didn'?t|no|look\w*|check|pick|grab|again)\b|\b(?:never|didn'?t|hasn'?t|no) (?:went |gone |go )?(?:off|bang|boom|explode)\b", _I)


def llm_note(text) -> str:
    """พูดถึงพลุ แต่กฎไม่แน่ใจว่ามีลูกที่ยังไม่ระเบิดอยู่ตรงนั้น: บอก AI ว่าถ้าใช่ ต้องตอบยังไง"""
    t = _clean(text)
    if kind(t) or _HEAVY.search(t) or not (DEVICE.search(t) or (_MAYBE.search(t) and (len(t) > 150 or not _OTHER_FIRE.search(t))) or (_FUSE.search(t) and not _NOT_FUSE.search(t))):
        return ""
    return (f"[อาจเป็นเรื่องพลุหรือประทัด · ถ้ามีลูกที่จุดแล้วยังไม่ระเบิดอยู่ใกล้คน: ประโยคแรกต้องบอกให้ถอยออกมาก่อน ห้ามบอกให้ไปดูกล่อง ดูชนวน หยิบ หรือจุดซ้ำ "
            f"รออย่างน้อย 20 นาที แล้วค่อยราดน้ำให้ชุ่ม ไม่ใช่ราดทันที · ถ้ามีคนเจ็บ โทร {EMS_TH} ก่อน · ถ้าเป็นเรื่องดูพลุ ซื้อ ถ่ายรูป หรือเรื่องทั่วไป ตอบตามปกติ ไม่ต้องเตือน]")


class _Rule:
    """ให้ kernel_voice เรียก .search ได้เหมือน regex ของหัวข้ออื่น"""
    pattern = "core/firework_dud.kind"

    def __init__(self, name: str):
        self.name = name

    def search(self, text, *_):
        return re.match("", "") if kind(text) == self.name else None


NAMES = ("kp_firework_hurt", "kp_firework_dud")
# (ชื่อ · ตัวจับ · ความเสี่ยง · ด่วน · ไทย · อังกฤษ) — 85 = ทางด่วนใน app.py: ตอบจากกฎทันที ไม่รอ AI
ENTRIES = [("kp_firework_hurt", _Rule("hurt"), 85, True, _hurt_answer("", "th"), _hurt_answer("", "en")),
           ("kp_firework_dud", _Rule("dud"), 85, True, _dud("", "th"), _dud("", "en"))]
