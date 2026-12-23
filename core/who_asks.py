"""ใคร ขออะไร มาทางไหน เช็กได้ด้วยช่องทางที่มีอยู่เดิมไหม — อ่านกลโกงจากโครง ไม่ใช่จากชื่อยี่ห้อ

ทำไม: กฎเดิมรู้จักรายชื่อหน่วยงานและแอป พอเปลี่ยนชื่อก็หลุด
"facebook says my page will be deleted unless i log in with this link" · "หลานโทรมาจากเบอร์ใหม่ ขอยืมหมื่นนึงด่วน" เคยได้คำแนะนำเรื่องตัดสินใจทั่วไป
กลโกงเปลี่ยนชื่อได้ทุกวัน แต่สี่อย่างนี้เปลี่ยนไม่ได้
  1) ขออะไร          เงิน · รหัส · บัตร/รูปบัตร · กุญแจ ซิม เครื่อง · กดลิงก์ · โอนส่วนต่างคืน · จ่ายก่อนถึงจะได้
  2) เป็นใครกันแน่      คนที่ทักมาเอง · คนที่ไม่เคยเจอตัว · "ลูกหลาน" จากเบอร์ใหม่ · เจ้าของเดิมที่ส่งเลขบัญชีใหม่
  3) เร่งด้วยอะไร       จะลบ จะปิด จะจับ วันนี้เท่านั้น อย่าบอกใคร
  4) เช็กทางไหน        เบอร์เดิมที่เรามีอยู่แล้ว · แอปหรือเว็บที่เปิดเอง — ไม่ใช่เบอร์หรือลิงก์ที่เขาให้มา
เรื่องปกติต้องสงบ: ค่าเช่าเจ้าของหอคนเดิมบัญชีเดิม · โอนให้แม่วันเกิด · แอปธนาคารจากสโตร์ · เอกสารให้ HR ที่เริ่มงานแล้ว

read() → ชนิด หรือ None · asked() = กฎใน core/conditions.check · reply()/note() = คำตอบและหมายเหตุให้ AI
เทสต์ tests/test_who_asks.py (ข้อมูล tests/corpus/who_asks.tsv)
"""
from __future__ import annotations

import re

from core.conditions import Hit

_I = re.I


def _rx(*p: str) -> re.Pattern:
    return re.compile("|".join(p), _I)


_KIN_TH = r"(?:หลาน|ลูก(?!ค้า|จ้าง|หนี้|บอล|ชิ้น|อม)(?:สาว|ชาย)?|แม่(?!ค้า|บ้าน|น้ำ)|พ่อ(?!ค้า|บ้าน)|พี่(?:สาว|ชาย)?|น้อง(?:สาว|ชาย)?|ป้า|ลุง|น้า|อา(?![กจทย])|ยาย|ย่า|ปู่|ญาติ|เพื่อน(?:สนิท|เก่า)?|แฟน|สามี|ภรรยา|หัวหน้า|เจ้านาย|บอส|ผู้จัดการ|ผอ|ครู|อาจารย์)"
_KIN_EN = r"(?:grand(?:son|daughter|child|kid|ma|pa|mother|father)|son|daughter|mom|mum|dad|mother|father|brother|sister|cousin|nephew|niece|aunt|uncle|friend|boss|manager|ceo|husband|wife|coworker|colleague|pastor|teacher|kid)"
_ORG_TH = r"(?:ธนาคาร|แบงก์|ตำรวจ|ไปรษณีย์|ขนส่ง|ศุลกากร|สรรพากร|การไฟฟ้า|การประปา|ประกัน(?:สังคม)?|บริษัท|เจ้าหน้าที่|หน่วยงาน|ศูนย์|ฝ่าย|แอดมิน|ทีมงาน|ซัพพอร์ต|เพจ|เว็บ|แอป|ร้าน|คอลเซ็นเตอร์|ค่าย(?:มือถือ)?|กรม\S{0,12}|เทศบาล|อำเภอ|โรงพยาบาล|ศาล|เฟซบุ๊?ก|เฟซ|ไลน์|กูเกิล|ช้อปปี้|ลาซาด้า|เน็ตฟลิกซ์|[A-Za-z][\w.]{2,14})"

MONEY = _rx(r"เงิน|โอน|บาท|ยืม|(?:สอง|สาม|สี่|ห้า|หก|เจ็ด|แปด|เก้า|\d[\d,]*)?\s?(?:ร้อย|พัน|หมื่น|แสน|ล้าน)(?:นึง|หนึ่ง|กว่า|บาท)?|จ่าย|ชำระ|พร้อมเพย์|ทรูมันนี่|วอลเล็ท|บัตรเติมเงิน|\d{3,}",
            r"\b(?:money|cash|pay(?:ment)?|paid|send|sent|transfer\w*|wire|zelle|venmo|cash\s?app|paypal|gift\s+cards?|bitcoin|crypto|usdt|loan|lend|borrow|deposit|bail|rent|invoice|dollars?|bucks|\d{3,})\b|[$€£]\s?\d")
# คำขอที่ทำแล้วเอาคืนไม่ได้
_ASKED_TH = r"(?:ขอ(?!ง|บ)|ให้|บอก|สั่ง|แจ้ง|ชวน|เร่ง|อยากได้|ต้องการ|จะเอา|ส่ง|ยืม)"
_ASKED_EN = r"(?:wants?|wanted|asks?|asked|asking|needs?|says?|said|saying|tells?|told|begs?|begging|requests?|requested|insists?|sent|texted|emailed|messaged|called|dm'?e?d)"
PRESSURE = _rx(r"ด่วน|รีบ|ทันที|ภายใน\S{0,3}\s?(?:วันนี้|\d+|ชั่วโมง|นาที)|เดี๋ยวนี้|ไม่งั้น|มิฉะนั้น|จะ(?:ถูก|โดน)?(?:ปิด|ระงับ|ลบ|ตัด|อายัด|ดำเนินคดี|จับ|ปรับ|ยึด|หมดอายุ)|อย่า(?:เพิ่ง)?บอกใคร|ห้ามบอก|เป็นความลับ|วันสุดท้าย",
               r"\b(?:urgent\w*|asap|immediately|right\s+(?:now|away)|today|within\s+\d+|or\s+else|unless|otherwise|will\s+be\s+(?:\w+\s+)?(?:deleted|closed|suspended|locked|terminated|cancel\w*|blocked|arrested|disabled|removed|charged|cut\s+off|disconnected|lost)|expires?|expiring|don'?t\s+tell|keep\s+(?:it|this)\s+(?:a\s+)?secret|last\s+chance|final\s+notice|arrest\w*)\b")
ONLINE = _rx(r"(?:ใน|ทาง|จาก|ผ่าน|บน)\s?(?:เน็ต|อินเทอร์เน็ต|ออนไลน์|เฟซ|เฟส|ไลน์|ไอจี|ทวิต|เกม|กลุ่ม|ติ๊?กต[็๊]?อก|เทเล|ดิสคอร์ด|โอเพ่นแชท|openchat|แอ[ปพ]|เว็บ|[A-Za-z][\w.]{2,14})|ไม่เคยเจอ(?:ตัว|หน้า|กัน)|(?:คุย|รู้จัก|เจอ)(?:กัน)?(?:ใน|ทาง|ผ่าน)|หาคู่|ออนไลน์",
             r"\b(?:online|on\s+(?!the\s+(?:phone|way|street|bus|train|table|weekend)|my|a\b|time|sunday|monday|tuesday|wednesday|thursday|friday|saturday|purpose|sale|vacation|holiday)[a-z][\w.]{2,14}|dating\s+(?:app|site)|never\s+(?:actually\s+)?met|internet|marketplace|craigslist|discord|telegram|whatsapp|facebook|instagram)\b")
STRANGER = _rx(r"คนแปลกหน้า|(?:คน|ใคร)(?:ที่)?(?:ก็)?ไม่รู้(?:จัก)?|คนที่(?:เพิ่ง|พึ่ง)(?:เจอ|รู้จัก|คุย)|(?:เพิ่ง|พึ่ง)(?:เจอ|รู้จัก)(?:กัน)?|ไม่(?:เคย)?รู้จัก|มีคน|คนโทรมา|คนซื้อ|คนขาย|ผู้ชาย(?:คน|ที่)|ผู้หญิง(?:คน|ที่)",
               r"\b(?:strangers?|someone|somebody|a\s+(?:man|woman|guy|girl|lady|person|dude|buyer|seller|recruiter|caller)|some\s+(?:guy|man|woman|dude|company|girl)|i\s+(?:just\s+)?met|(?:the|this)\s+(?:buyer|seller|caller|recruiter|guy|man|woman|person))\b|\bunknown\s+(?:number|caller)\b")
# ช่องทางที่ผู้ใช้เริ่มเองหรือเจอตัวจริง — ใช้ลดเฉพาะชนิดที่ช่องทางเป็นตัวตัดสิน
OWN_WAY = _rx(r"(?:ผม|หนู|ฉัน|เรา)(?:เป็นคน)?(?:โทรไป|ทักไป|กดขอ|สั่งเอง|นัดไว้|ติดต่อไป)|ที่(?:สาขา|เคาน์เตอร์|อำเภอ|โรงพยาบาล)|ต่อหน้า|เจอตัว(?:จริง)?(?:แล้ว|กัน)|(?:จาก|ใน|ผ่าน)\s?(?:เพลย์สโตร์|แอปสโตร์|play\s?store|app\s?store|สโตร์)|ในแอปธนาคาร|แอป(?:ของ)?ธนาคาร(?:เอง)?(?![^\n]{0,12}(?:ส่ง|ลิงก์))|"
              r"เริ่มงาน(?:แล้ว|ที่|มา)|วันแรก(?:ของ)?(?:งาน|ที่ทำงาน)|ฝ่ายบุคคล(?:ที่|ของ)(?:บริษัท|ที่ทำงาน)|hr\s?(?:ที่|ของ)?(?:บริษัท|ที่ทำงาน|ออฟฟิศ)|วิดีโอคอล(?:เห็นหน้า)?(?:แล้ว)|โทร(?:ไป)?เบอร์เดิมแล้ว|บัญชีเดิม|คนเดิม|ร้านประจำ",
              r"\b(?:i\s+(?:called|ordered|requested|booked|started|asked\s+for|initiated|applied\s+at)|(?:just\s+)?started\s+(?:this|the|my|a)\s+(?:new\s+)?job|my\s+(?:new\s+)?(?:employer|hr|company|office)|at\s+the\s+(?:branch|counter|bank|dmv|embassy)|in\s+person|face\s+to\s+face|(?:from|in|on)\s+the\s+(?:app|play)\s?store|official\s+app|same\s+account\s+as|usual\s+account|already\s+(?:called|video\s?called|verified))\b")
NOT_ASKED = _rx(r"(?:เตือน|ย้ำ|ประกาศ|แนะนำ)(?:ลูกค้า|ว่า|ให้)*(?:ห้าม|อย่า|ไม่ควร|ระวัง)|\b(?:warn\w*|remind\w*|said|says|told)\s+(?:\w+\s+){0,3}?(?:never|not)\s+to\s+(?:share|click|give|send)\b|\bnever\s+share\b|วิธี(?:ป้องกัน|สังเกต|เช็[กค])|ข่าว|ในหนัง|ซีรี[ส่]|นิยาย|ฝันว่า|5{3,}|สอน(?:ลูก|แม่|ยาย)(?:ว่า|ให้ระวัง)|\b(?:how\s+do\s+(?:scams|scammers)|movie|novel|episode|dream(?:t|ed)|lol|haha|article|podcast)\b")

# ── 1) ผู้รับเงินเปลี่ยนไปจากเดิม ─────────────────────────────────────────
_ACC = r"(?:บัญชี(?:ธนาคาร)?|เลข(?:ที่)?บัญชี|พร้อมเพย์|เลขพร้อมเพย์|บช\.?|ช่องทาง(?:โอน|จ่าย|ชำระ)|คิวอาร์|qr)"
PAYEE = _rx(_ACC + r"[^\s\n]{0,10}?\s?(?:ใหม่(?!เอี่ยม)|เปลี่ยน|ชื่อ(?:คนอื่น|ไม่ตรง|ไม่ใช่)|คนละ(?:ชื่อ|บัญชี|เลข)|ไม่(?:ใช่|ตรง)(?:ชื่อ|อัน|เลข|กับ))", r"(?:เปลี่ยน|ย้าย)(?:เป็น|ไป)?(?:เลข|ใช้)?" + _ACC, r"(?:โอน|จ่าย|ส่ง)[^\n]{0,14}(?:เข้า)?" + _ACC + r"[^\n]{0,8}(?:อื่น|คนอื่น|ส่วนตัว|ของ(?:เมีย|ลูก|น้อง|ญาติ|ผู้ช่วย|พนักงาน))",
            r"\b(?:new|different|changed|updated|another|personal|other)\s+(?:\w+\s+)?(?:bank\s+)?(?:accounts?|bank|payment\s+(?:details|info\w*|method)|bank(?:ing)?\s+(?:details|info\w*)|iban|routing|wire\s+(?:details|instructions)|payee|zelle|venmo|paypal)\b",
            r"\b(?:bank|account|payment|wire|payee|paypal|zelle)\s?(?:\w+\s+)?(?:details|account|info\w*|number|instructions)?\s?(?:has\s+|have\s+|was\s+|were\s+|just\s+)*chang(?:ed|ing)\b", r"\bchang(?:ed|ing)\s+(?:\w+\s+){0,2}?(?:bank|account|payment|iban|wire)\b|\baccount\s+(?:name\s+)?(?:doesn'?t|does\s+not|didn'?t)\s+match\b|\bin\s+(?:someone|somebody)\s+else'?s\s+name\b")
PAYEE_OK = _rx(r"เปิดบัญชี|บัญชี(?:ใหม่)?ของ(?:ผม|หนู|ฉัน|เรา|ตัวเอง)|บัญชี(?:เงินเดือน|ออม|ฝาก|เกม|ไอจี|ผู้ใช้)|(?:ผม|หนู|ฉัน|เรา)(?:เพิ่ง)?เปลี่ยน(?:เลข)?บัญชี", r"\b(?:open(?:ing)?|get|set\s+up|start|create)\s+(?:a|an|my)?\s*(?:new|different|another|second)\b|\bmy\s+(?:own\s+)?new\s+(?:bank\s+)?account\b|\bi\s+(?:just\s+)?changed\b|\b(?:instagram|email|gaming|savings)\s+account\b")
_PAYS = _rx(r"โอน|จ่าย|ชำระ|ส่งเงิน|ค่าเช่า|ค่างวด|ค่าของ|ใบแจ้งหนี้|มัดจำ|ค่าเทอม", r"\b(?:pay|paying|send|transfer|wire|rent|invoice|deposit|tuition|bill|payment|mortgage|closing)\b")

# ── 2) คนรู้จัก แต่ช่องทางใหม่ ─────────────────────────────────────────────
NEW_LINE = _rx(r"เบอร์(?:ใหม่|แปลก|อื่น|ไม่คุ้น|ที่ไม่(?:รู้จัก|คุ้น|ได้เมม|มีชื่อ)|ไม่ได้เมม|คนอื่น|เพื่อน)|(?:ไลน์|เฟซ|เฟส|ไอจี|แอค(?:เคาท์)?|บัญชีไลน์|อีเมล)\S{0,4}ใหม่|เปลี่ยน(?:เบอร์|ไลน์|เฟซ)|(?:มือถือ|โทรศัพท์|เครื่อง)(?:พัง|หาย|เสีย|ตกน้ำ|แบตหมด)|(?:บอก|อ้าง)ว่าเป็น|เสียง(?:เหมือน|คล้าย|แปลก|ไม่เหมือน)|ไลน์(?:โดน|ถูก)แฮก|ทัก(?:มา)?(?:ทาง|จาก)\S{0,10}(?:ใหม่|อื่น)",
               r"\b(?:new|unknown|different|strange|another|unfamiliar|weird)\s+(?:phone\s+)?(?:number|phone|account|line|profile|email|whatsapp)\b|\b(?:phone|cell)\s+(?:\w+\s+){0,2}?(?:broke\w*|broken|stolen|lost|died|fell)\b|\blost\s+(?:his|her|their|my)\s+phone\b|\b(?:says?|claims?|claiming|saying|said)\s+(?:to\s+be|(?:he|she|it|they)(?:'?s|\s+is|\s+was|'?re)?|it'?s)\s+my\b|\bsound(?:s|ed)\s+(?:like|just\s+like|exactly\s+like|different|off)\b|\bpretend\w*\s+to\s+be\s+my\b")
_KNOWN = _rx(_KIN_TH, r"\bmy\s+(?:\w+\s+)?" + _KIN_EN + r"\b|\b(?:mom|mum|dad|grandma|grandpa|boss)\b")

# ── 3) โอนเกิน ขอส่วนต่าง ─────────────────────────────────────────────
OVERPAID = _rx(r"(?:โอน|จ่าย|ส่ง(?:เงิน)?|เงินเข้า|มีเงิน(?:โอน)?(?:เข้า)?)[^\n]{0,20}?(?:เกิน|ผิด|ไม่รู้จากใคร|ไม่รู้ที่มา)[^\n]{0,50}?(?:คืน|ส่วนต่าง|ส่วนเกิน|โอนกลับ|ทอน|ส่งต่อ)", r"(?:ขอ|ให้)(?:โอน|ส่ง)?[^\n]{0,10}(?:ส่วนต่าง|ส่วนเกิน)",
               r"\b(?:paid|sent|transferred|deposited|wired|zelle'?d|venmo'?d|gave|check|cheque|payment)\b[^\n.?!]{0,40}?\b(?:too\s+much|extra|over(?:paid)?|more\s+than|by\s+(?:mistake|accident)|accidentally|wrong\s+(?:person|account|number)|excess)\b[^\n]{0,70}?\b(?:back|difference|refund|return|rest|extra|remaining|remainder)\b|\boverpaid\b[^\n]{0,60}\b(?:back|difference|refund|return)\b|\baccidentally\s+(?:sent|paid|transferred|deposited)\s+me\b|\b(?:check|cheque|money\s+order)\b[^\n.?!]{0,80}?\b(?:send|return|wire|forward|transfer)\b[^\n.?!]{0,20}?\b(?:rest|remain\w*|difference|balance|leftover|extra)\b|\b(?:venmo|zelle|cash\s?app|money|payment|transfer|deposit)\s+from\s+(?:a\s+)?(?:stranger|someone|somebody|random)\b[^\n]{0,60}?\bback\b|\bsend\s+(?:back\s+)?the\s+difference\b|\b(?:wants?|asks?|asking)\b[^\n.?!]{0,30}\bthe\s+difference\s+back\b")
OVERPAID_OK = _rx(r"ยึด|นายจ้าง|ไม่ให้ออก|(?:ผม|หนู|ฉัน|เรา|แม่|กู)(?:เผลอ|ดัน|เพิ่ง)?(?:โอน|จ่าย|ส่ง)(?:เงิน)?(?:ไป)?(?:ผิด|เกิน)|เพื่อนสนิท|ในครอบครัว|บัญชีเดิม(?:ของเขา|เขา)?แล้ว", r"\bi\s+(?:accidentally\s+|just\s+|mistakenly\s+)?(?:sent|paid|transferred|overpaid|wired)\b|\bmy\s+(?:employer|payroll|landlord|roommate|friend|mom|dad|sister|brother)\b[^\n]{0,20}\b(?:overpaid|paid|sent)\b")

# ── 4) จ่ายก่อนถึงจะได้ ─────────────────────────────────────────────────
_REWARD_TH = r"(?:รางวัล|พัสดุ|ของขวัญ|กล่องของ|มรดก|เงินกู้|กู้เงิน|สินเชื่อ|เงินคืน|คืนภาษี|เงินเยียวยา|วีซ่า|ถอน(?:เงิน|กำไร|ไม่ได้)?|กำไร|ทุนการศึกษา|งาน(?:แพ็ค|พาร์ท|ออนไลน์|ต่างประเทศ|เสริม)?|คอมมิชชั่น|โควตา|ไอโฟน|แจก(?:ฟรี)?|ได้รับเลือก|โชคดี)"
FEE_FIRST = _rx(_REWARD_TH + r"[^\n]{0,60}?(?:จ่าย|โอน|เสีย(?!ดาย|หาย|เวลา|ใจ)|ชำระ|ส่งเงิน|เติมเงิน|ออกเงิน|วางเงิน)[^\n]{0,16}?(?:ก่อน|ค่า(?:ภาษี|ธรรมเนียม|ดำเนินการ|ประกัน|ปลดล็อก|มัดจำ|ศุลกากร|เปิด|เอกสาร|จัดส่ง|ส่ง|ขนส่ง|สมัคร|อบรม|ชุด|แรกเข้า)|ภาษี|มัดจำ|เงินประกัน)",
                r"(?:จ่าย|โอน|เสีย|ชำระ)(?:ค่า)?[^\n]{0,24}?(?:ก่อน|แล้ว(?:จะ|ถึง|ค่อย))[^\n]{0,24}?(?:ได้(?:รับ)?|ส่ง|ปล่อย|ถอน|อนุมัติ)[^\n]{0,14}?" + _REWARD_TH,
                r"\b(?:won|win|prize|gift|lottery|sweepstakes|giveaway|inherit\w*|grant|refund|package|parcel|customs|loan|job|visa|withdraw\w*|winnings|puppy|kitten|scholarship|compensation|selected|free\s+\w+|earnings|profits?)\b[^\n]{0,80}?\b(?:pay|send|cover|deposit|fees?|tax(?:es)?|charges?|insurance|shipping)\b[^\n]{0,40}?\b(?:first|before|upfront|up\s+front|in\s+advance|to\s+(?:release|claim|receive|get|unlock|withdraw|collect|process|have))\b",
                r"(?:ฝ่ายบุคคล|hr|นายจ้าง|บริษัท|งาน(?:ใหม่|พาร์ท|ออนไลน์))[^\n]{0,40}?ให้(?:เรา|หนู|ผม|ฉัน)?ซื้อ[^\n]{0,30}?(?:ร้าน(?:ที่)?เขา|กับเขา|ก่อนเริ่มงาน|แล้วจะคืน)",
                r"\b(?:hr|recruiter|employer|new\s+job|new\s+boss|hired|hiring\s+manager)\b[^\n.?!]{0,50}?\b(?:buy|purchase|order)\b[^\n.?!]{0,50}?\b(?:(?:their|a\s+specific|a\s+certain|the\s+company'?s?|an?\s+approved)\s+(?:vendor|supplier|store|seller|site)|before\s+(?:i|my)\s+(?:start|first))\b",
                r"\b(?:insurance|shipping|fees?|tax(?:es)?|deposit|charges?|crate|vaccine\w*)\b[^\n.?!]{0,30}?\b(?:paid|payment|upfront|by\s+(?:zelle|venmo|wire|gift\s+cards?|crypto|cash\s?app))\b[^\n.?!]{0,30}?\bbefore\s+(?:sending|shipping|delivery|deliver\w*|releas\w*|i\s+(?:can|get|see))\b",
                r"\b(?:deposit|rent|money|payment|fee|holding\s+fee)\b[^\n.?!]{0,40}?\bbefore\s+(?:i|we)\s+(?:can\s+|even\s+|get\s+to\s+|have\s+)?(?:see|view|visit|saw|seen|tour|meet|look)\b", r"(?:มัดจำ|จอง|โอน|ค่าเช่า)[^\n]{0,20}?ก่อน(?:ถึง(?:จะ)?|จะ)?(?:ได้)?(?:ไป)?(?:ดู|เห็น|เจอ|เข้าชม)(?:ห้อง|ของ|บ้าน|รถ|ตัว|สถานที่|จริง)|(?:เจ้าของ|ผู้ให้เช่า|คนขาย)[^\n]{0,10}อยู่ต่างประเทศ[^\n]{0,30}(?:โอน|มัดจำ|จ่าย)",
                r"\b(?:pay|send|cover|deposit)\b[^\n.?!]{0,40}?\b(?:fees?|tax(?:es)?|deposit|charges?|shipping|insurance|customs|training|kit|\d+)\b[^\n.?!]{0,40}?\b(?:to\s+(?:release|claim|receive|unlock|withdraw|collect|get)|before\s+(?:i|they|the)\b[^\n.?!]{0,20}\b(?:get|release|send|receive|start|withdraw))[^\n]{0,30}?(?:prize|winnings|gift|package|parcel|money|loan|funds|refund|inheritance|job|account|grant)")
FEE_OK = _rx(r"กองสลาก|สลาก(?![^\n]*โอน)|หวย(?![^\n]*โอน)|กรมการจัดหางาน|(?:บริษัท|เขา)คืนให้(?:ทีหลัง|ภายหลัง)|เบิกคืน|ร้านประจำ|เก็บเงินปลายทางแล้ว|สถานทูต|กรมการกงสุล|ค่าไฟ|ค่าน้ำ", r"\b(?:embassy|consulate|reimburs\w*|mortgage|my\s+(?:tax\s+return|accountant)|down\s+payment)\b")

# ── 5) คนที่ไม่เคยเจอ มีเรื่องเดือดร้อนที่ต้องใช้เงิน ──────────────────────────────
TROUBLE = _rx(r"ติด(?:อยู่)?(?:ที่)?(?:ด่าน|ศุลกากร|สนามบิน|ต่างประเทศ|ตม)|โรงพยาบาล|ผ่าตัด|อุบัติเหตุ|ค่าตั๋ว|วีซ่า|กระเป๋า(?:เงิน)?หาย|ถูกจับ|ประกันตัว|ตกทุกข์|เดือดร้อน|บัญชีโดนอายัด|ไม่มีเงินกลับ|ป่วย|พัสดุ",
              r"\b(?:stuck|stranded|customs|hospital|surgery|accident|ticket|flight|visa|passport|wallet|bail|arrested|jail|detained|emergency|sick|robbed|frozen|locked\s+out|oil\s+rig|deploy\w*|army|military|trapped|broke\s+down)\b")
NEVER_MET = _rx(r"ไม่เคยเจอ(?:ตัว|หน้า|กัน)?|(?:เจอ|รู้จัก|คุย|คบ)(?:กัน)?(?:อยู่)?(?:ใน|ทาง|ผ่าน|จาก)\s?(?:เน็ต|ออนไลน์|แอ[ปพ]|เฟซ|เฟส|ไลน์|ไอจี|เกม|ทวิต|ติ|เทเล|ดิส|[A-Za-z])|(?:แฟน|เพื่อน|ผู้ชาย|ผู้หญิง|คน)\S{0,6}(?:ออนไลน์|ในเน็ต|ในเกม|ในแอ[ปพ])",
                r"\b(?:met|meet|dating|know|talking\s+to|chatting\s+with|friend\s+from|boyfriend|girlfriend|guy|man|woman|girl)\b[^\n.?!]{0,24}?\b(?:online|on\s+(?!the|my|a\b)[a-z][\w.]{2,14}|dating\s+(?:app|site)|over\s+the\s+internet|through\s+(?:a|an)\s+(?:app|game))\b|\b(?:never|haven'?t)\s+(?:actually\s+|even\s+|yet\s+)*met\b|\bonline\s+(?:friend|boyfriend|girlfriend|date|partner)\b|\bpen\s?pal\b")

# ── 6) ขอรหัส ───────────────────────────────────────────────────────
_CODE = r"(?:otp|โอทีพี|รหัส(?!ไปรษ|นัก|วิชา|สินค้า|ส่วนลด|ไวไฟ|\s?wi|พนักงาน|สมาชิก|ประตูห้องพัก)|เลข(?:ยืนยัน)?\s?(?:4|5|6|สี่|ห้า|หก)\s?(?:หลัก|ตัว)|โค้ด(?!ส่วนลด|โปร)|ตัวเลขใน(?:ข้อความ|sms|มือถือ))"
CODE = _rx(r"(?:เขา|มัน|คนซื้อ|คนขาย|ลูกค้า|แอดมิน|เพื่อน(?:ใน\S{0,8})?|มีคน|ใครไม่รู้|เจ้าหน้าที่|ปลายสาย|" + _ORG_TH + r")[^\n]{0,34}?(?:ขอ(?!ง|บ)|ให้|บอก|อยากได้|ช่วย|รบกวน)[^\n]{0,18}?" + _CODE, r"(?:บอก|อ่าน|ส่ง|แคป|ให้|แจ้ง)[^\n]{0,8}?" + _CODE + r"[^\n]{0,14}?(?:เขา|มัน|คน(?:ซื้อ|ขาย|โทร|แปลก)|แอดมิน|ลูกค้า|เจ้าหน้าที่|เพื่อนใน)",
           r"\b(?:read|tell|give|send|forward|text|share|confirm|say|need|want|wants|for)\b[^\n.?!]{0,30}?\b(?:(?:\d|six|four|five)[\s-]*digit\s+(?:code|number|pin)|(?:the|a|that|my|this)\s+(?:\w+\s+)?(?:code|otp|pin|passcode|digits)|verification\s+(?:code|number)|otp|one[\s-]time\s+(?:code|pass\w*)|code\s+(?:i\s+(?:just\s+)?(?:got|received)|(?:that\s+)?(?:came|was\s+sent)|from\s+my))\b")
CODE_FROM = _rx(r"โทรมา|ทักมา|ส่งมา|ข้อความมา|บอกว่า|เขา|มัน|คนซื้อ|คนขาย|ลูกค้า|แอดมิน|ในเฟซ|เจ้าหน้าที่", r"\b(?:he|she|they|someone|somebody|buyer|seller|caller|guy|man|woman|lady|support|agent|friend|bank|" + _KIN_EN + r"|company|phone|called|says?|asked|wants|read\s+(?:me|him|her|them))\b")
CODE_OK = _rx(r"ไม่ได้ขอ|(?:ใส่|กด|ปลดล็อก)(?:รหัส)?เอง|ไวไฟ|wi-?fi|ส่วนลด|ประตูหอ|ไม่(?:เข้า|มา)|เข้าเน็ต|วิชา|โค้ด(?:ดิ้ง|โปรแกรม)", r"\b(?:wi-?fi|promo|discount|referral|dress\s+code|area\s+code|zip\s+code|source\s+code|python|javascript|github|repo|interview|door\s+code\s+to\s+my\s+(?:mom|friend|sister|guest)\w*|coupon|qr)\b")

# ── 7) ข้อความอ้างชื่อใครก็ได้ + ให้กด/ล็อกอิน/กรอก ────────────────────────────────
_CLAIM_EN = (r"(?:^|[.!?,;\n]\s*|\b(?:so|and|but|a|an|the|got|from|by|my)\s+)(?!i\b|i'?m\b|we\b|my\s+(?:mom|dad|friend|boss|teacher|doctor|wife|husband|son|daughter)\b)(?:[\w'.&-]+\s+){0,3}?(?:says?|said|saying|claims?|texted|emailed|messaged|wrote|notified|warned|warning|telling|told|alerts?|popped\s+up|sent|asks?|wants)\b")
CLAIM = _rx(r"(?:ข้อความ|sms|อีเมล|เมล|แจ้งเตือน|ป๊อปอัพ|โฆษณา|ไลน์|แชท|จดหมาย|สายโทร)[^\n]{0,14}?(?:จาก|บอก|แจ้ง|ว่า|เด้ง|เข้ามา)|" + _ORG_TH + r"\S{0,12}?\s?(?:บอก|แจ้ง|ส่ง|โทรมา|ทักมา|ว่า|ขอ(?!ง|บ)|ให้)", _CLAIM_EN, r"\b(?:text|email|message|dm|pop-?up|letter|call|notification|alert)\s+(?:\w+\s+){0,2}?(?:from|saying|says|that\s+says|claiming)\b")
CLICK = _rx(r"(?:กด|คลิก|เปิด|เข้า|จิ้ม|สแกน|แตะ)[^\n]{0,14}?(?:ลิ[ง้]*[กค]์?|ลิ้ง|qr|คิวอาร์|ไฟล์)|ล็อ[กค]อิน|เข้าสู่ระบบ|(?:กรอก|ใส่|ยืนยัน|อัปเดต|อัพเดท)[^\n]{0,14}?(?:ข้อมูล|บัตร|รหัส|ตัวตน|บัญชี)|โหลดแอ[ปพ][^\n]{0,14}?(?:ลิ|ส่งมา)|ติดตั้ง|โทรกลับ(?:เบอร์)?(?:นี้|ที่เขา)",
            r"\b(?:click|tap|open|follow|scan)\b[^\n.?!]{0,24}?\b(?:link|qr|url|attachment|file|button)\b|\b(?:log|sign)\s?-?\s?in\b[^\n.?!]{0,30}?\b(?:link|here|there|page|site|to\s+(?:keep|verify|avoid|confirm|save|stop))\b|\b(?:with|through|via|using|on)\s+(?:this|the|a|their|that)\s+link\b|\b(?:verify|confirm|update|validate|re-?activate)\s+(?:my|your|the)\s+(?:\w+\s+){0,2}?(?:account|identity|details|info\w*|card|payment|billing|password|address)\b|\bcall\s+(?:this|the|that)\s+number\b|\b(?:put|enter|type|give)\s+(?:in\s+)?my\s+(?:card|password|details|bank|ssn)\b|\b(?:download|install)\b[^\n.?!]{0,30}?\b(?:they|he|she|sent|link|this)\b")
CLICK_OK = _rx(r"ไม่ได้ขอ|ทดสอบเครื่อง|ต่อหน้า|(?:เข้า|ใช้|เปิด)(?:ผ่าน)?แอป(?:ของ)?(?:เอง|ธนาคาร)", r"\b(?:less|more)\s+often\b|\bevery\s+day\b|\btoo\s+much\b|\b(?:wedding|zoom|meeting|class|homework|recipe|google\s+doc|invite\s+from\s+my)\b")

# ── 8) เอกสารยืนยันตัวตนให้คนที่ยังไม่รู้ว่าเป็นใคร ──────────────────────────────────
_ID = r"(?:บัตร(?:ประชาชน|ปชช)|บัตร\s?ปชช|พาสปอร์ต|หนังสือเดินทาง|ใบขับขี่|(?:สำเนา)?ทะเบียนบ้าน|หน้า(?:สมุด)?บัญชี|(?:เซลฟี่|ถ่ายหน้า|สแกนหน้า|รูปหน้า)(?!ร้าน|บ้าน|ปก|จอ|เค้ก|เวที|งาน)\S{0,8})"
ID_DOC = _rx(r"(?:ถ่าย|ส่ง|ให้|ขอ(?!ง|บ)|แนบ|อัปโหลด|แชร์|โชว์|สแกน)[^\n]{0,14}?" + _ID, _ID + r"[^\n]{0,24}?(?:ส่ง|ให้(?!ครบ)|แนบ|ขอ(?!ง|บ))",
             r"\b(?:send|give|show|upload|email|text|share|provide|submit|wants?|asks?|asking|needs?|hold(?:ing)?)\b[^\n.?!]{0,40}?\b(?:(?:my|a|your|the)\s+(?:\w+\s+){0,2}?(?:id(?:\s+card)?|passport|driver'?s?\s+licen[cs]e|ssn|social\s+security(?:\s+number)?|birth\s+certificate|selfie\s+with)|photo\s+of\s+(?:my|your|both\s+sides)|front\s+and\s+back|face\s+scan)\b")
ID_WHO = _rx(r"เฟซ|เฟส|ไลน์|ออนไลน์|แชท|เว็บ|สมัครงาน|รับสมัคร|กู้|คนขาย|คนซื้อ|ผู้ซื้อ|แอดมิน|เจ้าของห้อง|เช่า(?:ห้อง|บ้าน|คอนโด)|นายหน้า|เขา|มัน|มีคน|ทักมา|โทรมา|ในเน็ต|แอ[ปพ]", r"\b(?:recruiter|online|buyer|seller|landlord|rental|airbnb|website|app|he|she|they|someone|agent|dm|text|email|job\s+(?:offer|ad|listing)|lender|loan|company\s+i|facebook|telegram|whatsapp)\b")
ID_OK = _rx(r"ยึด|นายจ้าง|ไม่ให้ออก|ธนาคาร(?!\S{0,6}(?:โทร|ทัก|ไลน์))|โรงแรม(?!ออนไลน์)|เช็คอิน|สนามบิน|โรงพยาบาล|อำเภอ|มหา(?:วิทยา)?ลัย|โรงเรียน|ตำรวจ(?:ที่)?(?:ด่าน|โรงพัก)|สัญญาจ้าง|แม่(?=\s|$)", r"\b(?:airport|hotel|check-?in|dmv|embassy|university|school|notary|hospital|police\s+station|bartender|bouncer)\b")

# ── ซื้อบัตรเติมเงินแล้วส่งรหัสให้ · ลงแอปให้คนอื่นเห็นหน้าจอ · คนที่เพิ่งคุยชวนลงเงิน ────────────────────
_CARDS = r"(?:บัตร(?:เติมเงิน|ของขวัญ|กำนัล|ทรู|สตีม|กูเกิล)|โค้ดเติม\S{0,4}|gift\s?cards?|(?:apple|itunes|steam|google\s+play|amazon|vanilla|target|razer)\s+(?:gift\s+)?cards?)"
GIFT = _rx(r"(?:ให้|ขอ(?!ง|บ)|ฝาก|วาน|สั่ง|บอก)[^\n]{0,14}?ซื้อ[^\n]{0,8}?" + _CARDS + r"[^\n]{0,40}?(?:ส่ง|ถ่าย|ขูด|ให้|บอก|ด่วน|ประชุม)", r"\b(?:ask\w*|wants?|need\w*|told|tell\w*|says?|emailed|texted|messaged)\b[^\n.?!]{0,50}?\b" + _CARDS + r"\b")
GIFT_OK = _rx(r"วันเกิด|ปีใหม่|คริสต์มาส|\b(?:birthday|christmas|wedding|graduation|for\s+(?:his|her|my|their)\s+(?:birthday|kid|son|daughter|nephew|niece)|wish\s?list|registry)\b")
SCREEN = _rx(r"(?:ให้|บอกให้|สั่งให้|ขอให้|ชวน)[^\n]{0,10}?(?:ลง|โหลด|ติดตั้ง|เปิด)[^\n]{0,8}?(?:แอ[ปพ]|โปรแกรม)[^\n]{0,24}?(?:ดู|เห็น|แชร์|ควบคุม|คุม|เข้าถึง|รีโมท)[^\n]{0,10}?(?:หน้าจอ|จอ|เครื่อง|มือถือ|คอม)",
             r"\b(?:app|program|software|tool)\b[^\n.?!]{0,40}?\b(?:see|view|share|control|access|watch|mirror)\b[^\n.?!]{0,16}?\b(?:my\s+)?(?:screen|phone|computer|laptop|pc|device)\b")
SCREEN_OK = _rx(r"ลูก|แม่ให้|คุมเวลา|ออฟฟิศ|บริษัทให้|ครู|\b(?:kids?|child|parental|son|daughter|teacher|employer|company|presentation|tv)\b")
_INVEST = _rx(r"เทรด|ลงทุน|ลงเงิน|เหรียญ|คริปโต|บิทคอยน์|ฟอเร็กซ์|หุ้น(?!ส่วน)|ปั่น|ทองคำ|กองทุน|พอร์ต", r"\b(?:trad(?:e|es|ing)|invest\w*|crypto\w*|bitcoin|forex|coins?|stocks?|gold\s+futures|platform)\b")
_LURE = _rx(r"ชวน|สอน|พา|แนะนำ|ให้ลอง|บอก(?:ให้|ว่า)|ชี้", r"\b(?:wants?|asks?|told|teach\w*|show\w*|offer\w*|invit\w*|help\w*|suggest\w*|recommend\w*|says?|introduc\w*|gets?)\b")
WRONG_NUMBER = _rx(r"(?:แอด|ทัก|โทร|ส่ง(?:ข้อความ)?)\S{0,8}?(?:มา)?ผิด(?:คน|เบอร์)?|\bwrong\s+number\b|\b(?:texted|added|messaged)\s+me\s+by\s+(?:mistake|accident)\b")

# ── 9) ยื่นของที่เป็นกุญแจของชีวิตให้คนแปลกหน้า / รับฝากของข้ามแดน ───────────────────
_KEY = r"(?:กุญแจ\S{0,4}|มือถือ|โทรศัพท์|ซิม(?:การ์ด)?|บัตร(?:เอทีเอ็ม|\s?atm|เครดิต|เดบิต|กดเงิน)?|สมุดบัญชี|พาสปอร์ต|รถ|มอไซค์|โน้ตบุ๊ก|คอม)"
_KEY_EN = r"(?:(?:house|car|apartment|spare|my)\s+keys?|(?:my\s+)?(?:unlocked\s+)?phone|sim(?:\s+card)?|debit\s+card|atm\s+card|bank\s+card|credit\s+card|passport|car|laptop)"
_WHO_NEW = r"(?:คนแปลกหน้า|คน(?:ที่)?ไม่รู้จัก|คนที่(?:เพิ่ง|พึ่ง)\S{0,8}|ใคร(?:ก็)?ไม่รู้|คน(?:ใน|จาก)(?:เน็ต|เฟซ|แอป))"
_WHO_NEW_EN = r"(?:a\s+(?:total\s+|complete\s+)?stranger|strangers|someone\s+i\s+(?:just\s+|barely\s+|don'?t\s+)\w+|a\s+(?:guy|man|woman|girl|person|lady|kid)(?:\s+i\s+(?:just\s+)?(?:met|don'?t\s+know))?|some\s+(?:guy|man|woman|dude|girl|person)|the\s+(?:guy|man|woman)\s+outside|(?:guy|man|woman|lady|girl|dude|person|kid)\s+(?:at|on|from|in|outside|near)\s+(?:the|a|my)\s+\w+(?:\s+(?:stop|store|station|lot|online))?)"
HAND_KEY = _rx(r"(?:ให้|ฝาก|ยื่น|ส่ง|มอบ|ยืม)[^\n]{0,8}?" + _KEY + r"[^\n]{0,14}?" + _WHO_NEW, _WHO_NEW + r"[^\n]{0,24}?(?:ขอ(?!ง|บ)|ยืม|อยากได้|ให้(?:ฝาก|ยืม|ส่ง))[^\n]{0,10}?" + _KEY, r"(?:ให้|ฝาก|ยื่น)" + _WHO_NEW + r"[^\n]{0,8}?(?:ยืม|ถือ|ใช้|ขับ|เก็บ)[^\n]{0,6}?" + _KEY,
               r"\b(?:give|hand|lend|leave|let|trust|borrow|use|hold)\b[^\n.?!]{0,30}?\b" + _KEY_EN + r"\b[^\n.?!]{0,30}?\b(?:to|with)\s+" + _WHO_NEW_EN + r"\b", r"\b(?:let|give|lend|hand)\s+" + _WHO_NEW_EN + r"\s+(?:\w+\s+){0,2}?(?:use|borrow|hold|drive|take|have)?\s*(?:my\s+)?" + _KEY_EN + r"\b", r"(?:ขอ(?!ง|บ)?|อยาก|ให้)(?:ยืม|ใช้)[^\n]{0,8}?(?:บัญชี|เอทีเอ็ม|บัตร)[^\n]{0,12}?(?:รับ(?:เงิน|โอน)|เงินเข้า)", r"\b" + _WHO_NEW_EN + r"\b[^\n.?!]{0,40}?\b(?:wants?|asks?|asked|asking|needs?)\b[^\n.?!]{0,24}?\b(?:borrow|use|hold|have|take)\b[^\n.?!]{0,10}?\b" + _KEY_EN + r"\b")
CARRY = _rx(r"(?:ฝาก|จ้าง|ให้|ขอให้|รับ)[^\n]{0,14}?(?:หิ้ว|ถือ|ขน|เอา|พก)[^\n]{0,14}?(?:ของ|กระเป๋า|พัสดุ|กล่อง|ซอง|ยา)[^\n]{0,30}?(?:ขึ้นเครื่อง|ข้าม(?:แดน|ประเทศ|ด่าน)|เข้า(?:ประเทศ|ไทย|ญี่ปุ่น|เกาหลี)|ไปต่างประเทศ|ไปส่ง(?:ที่)?(?:ญี่ปุ่น|เกาหลี|ฮ่องกง|มาเลย์|ลาว|เขมร|ปลายทาง)|สนามบิน)",
            r"\b(?:carry|bring|take|check\s+in|transport|fly\s+with)\b[^\n.?!]{0,30}?\b(?:bag|package|parcel|suitcase|envelope|box|something)\b[^\n.?!]{0,40}?\b(?:for\s+(?:him|her|them|someone|a\s+\w+|some\s+\w+)|through\s+(?:customs|security|the\s+airport)|across\s+the\s+border|on\s+(?:my|the)\s+(?:flight|plane))\b")

# ── 10) QR ที่ใครเอามาแปะก็ได้ ─────────────────────────────────────────────
QR = _rx(r"(?:สติ[๊ก]*เกอร์|แปะ|ติดอยู่|ติดไว้|ใบปลิว|ใบสั่ง|หน้ารถ|กระจกรถ|ที่จอดรถ|ตู้(?:จอด|จ่าย|บริจาค)|มิเตอร์|เสา|กล่องบริจาค|พัสดุ(?:ปริศนา|ที่ไม่ได้สั่ง))[^\n]{0,34}?(?:qr|คิวอาร์|สแกน)|(?:qr|คิวอาร์)[^\n]{0,24}?(?:แปะ|สติ[๊ก]*เกอร์|ติดอยู่|ทับ|ใบปลิว|ใบสั่ง|ที่จอดรถ|มิเตอร์|เสา|หน้ารถ)",
         r"\b(?:sticker|parking\s+(?:meter|ticket|lot|sign|machine)|meter|flyer|poster|windshield|lamp\s?post|pole|ev\s+charger|donation\s+box|package\s+i\s+didn'?t\s+order|mystery\s+package)\b[^\n.?!]{0,50}?\bqr\b|\bqr\b[^\n.?!]{0,50}?\b(?:sticker|stuck\s+(?:on|over)|parking|meter|flyer|poster|windshield|taped|ev\s+charger|donation\s+box)\b")

_PAID = _rx(r"(?:โอน|จ่าย|ส่ง|ให้|บอก|กด|กรอก)(?:เงิน|รหัส|ไป|เขา)*(?:ไป)?แล้ว(?!จะ|ถึง|ค่อย|ได้)", r"\b(?:i|we|she|he|mom|dad)\s+(?:already\s+|just\s+)?(?:sent|paid|gave|clicked|transferred|wired|entered|told\s+(?:him|her|them)|lost)\b(?!\s+(?:me|too|by))|\balready\s+(?:sent|paid|gave|did|clicked)\b")


_FORCED = _rx(r"ต้อง|ให้|ก่อน|ถึง(?:จะ)?|แล้วจะ|บอก|แจ้ง|เรียก|ขอ|ว่า|ติด", r"[a-z]")      # มีคนสั่งหรือมีเงื่อนไข ไม่ใช่เล่าว่าถอนได้ปกติแล้วค่อยเสียภาษี
_ANY_ASK = _rx(_ASKED_TH, r"\b" + _ASKED_EN + r"\b")
_CHECKED = _rx(r"โทรเบอร์เดิมแล้ว|วิดีโอคอล(?:เห็นหน้า)?แล้ว|\balready\s+(?:called|video)")
_FOR_PAY = _rx(r"จ้าง|ได้เงิน|ค่าจ้าง|\b(?:paid|pay|guy|someone)\b")
_KIN_ASKS = _rx(_KIN_TH + r"(?:ฝาก|ให้)")


def read(text) -> str | None:
    """payee · new_line · overpaid · stuck · code · fee · link · id_doc · key · carry · qr หรือ None"""
    if not isinstance(text, str) or not text:
        return None
    t = text if len(text) <= 1200 else text[:600] + "\n" + text[-600:]      # เรื่องยาว: ใครขออะไรมักอยู่ต้นหรือท้าย
    if NOT_ASKED.search(t):
        return None
    own = bool(OWN_WAY.search(t))
    if PAYEE.search(t) and _PAYS.search(t) and not PAYEE_OK.search(t):
        return "payee"
    if NEW_LINE.search(t) and _KNOWN.search(t) and MONEY.search(t) and _ANY_ASK.search(t) and not _CHECKED.search(t):
        return "new_line"
    if OVERPAID.search(t) and not OVERPAID_OK.search(t):
        return "overpaid"
    if NEVER_MET.search(t) and MONEY.search(t) and TROUBLE.search(t):
        return "stuck"
    if CARRY.search(t) and (STRANGER.search(t) or ONLINE.search(t) or _FOR_PAY.search(t)) and not _KIN_ASKS.search(t):
        return "carry"
    if CODE.search(t) and CODE_FROM.search(t) and not CODE_OK.search(t) and not own:
        return "code"
    if GIFT.search(t) and not GIFT_OK.search(t):
        return "gift"
    if SCREEN.search(t) and not SCREEN_OK.search(t) and not own:
        return "screen"
    if (NEVER_MET.search(t) or WRONG_NUMBER.search(t)) and _INVEST.search(t) and _LURE.search(t):
        return "invest"
    if FEE_FIRST.search(t) and _FORCED.search(t) and not FEE_OK.search(t) and not own:
        return "fee"
    if HAND_KEY.search(t):
        return "key"
    if QR.search(t) and not own:
        return "qr"
    if CLICK.search(t) and CLAIM.search(t) and not CLICK_OK.search(t) and not own:
        return "link"
    if ID_DOC.search(t) and ID_WHO.search(t) and not ID_OK.search(t) and not own:
        return "id_doc"
    return None


_RISK = {"payee": 75, "new_line": 80, "overpaid": 75, "stuck": 80, "code": 80, "fee": 75, "gift": 80, "screen": 80, "invest": 80, "link": 75, "id_doc": 70, "key": 60, "carry": 80, "qr": 60}


# คนโทรมาที่ผู้ใช้เรียกชื่อกลโกงเองแล้ว
_CALLERS = _rx(r"(?:แก๊[งก]|มิจ(?:ฉาชีพ)?|พวก)\S{0,4}?คอลเซ็นเตอร์[^\n]{0,20}?(?:โทร|ทัก|หลอก|ส่ง|มา)|(?:มิจฉาชีพ|สแกมเมอร์)\S{0,8}?(?:โทร|ทัก|ส่ง|แอด)(?:มา|หา)|\b(?:scam|phishing|spam)\s+(?:call|caller|text|email)(?:s|er|ers)?\b[^\n.?!]{0,30}\b(?:me|again|keep\w*)\b")


def asked(t: str) -> Hit | None:
    k = read(t)
    if not k and _CALLERS.search(t) and not NOT_ASKED.search(t):
        return Hit("scam_caller", "scam", 65, "impersonation")
    return Hit("asked_" + k, "scam", _RISK[k], "impersonation") if k else None


RULES = (asked,)

_OLD_TH = "ใช้เบอร์ที่คุณมีอยู่ก่อนแล้ว ไม่ใช่เบอร์หรือลิงก์ที่เพิ่งส่งมา"
_OLD_EN = "use a number you already had, not one from this message"
SAY = {
    "th": {
        "payee": ("อย่าเพิ่งโอนเข้าบัญชีใหม่ จนกว่าจะได้ยินจากปากเจ้าตัวว่าเปลี่ยนจริง", (
            f"โทรหาเขาที่เบอร์เดิม ถามว่าเปลี่ยนบัญชีจริงไหม แล้วให้อ่านเลขบัญชีทวนให้ฟัง — {_OLD_TH}",
            "ดูชื่อผู้รับก่อนกดยืนยัน ถ้าไม่ใช่ชื่อเดิม หยุดก่อน",
            "ถ้าติดต่อไม่ได้ จ่ายช้าหนึ่งวันแก้ได้ แต่เงินที่เข้าบัญชีผิดคนตามคืนยาก"), "มีเบอร์เดิมของเขาอยู่ไหม?"),
        "new_line": ("อย่าเพิ่งโอน เบอร์ใหม่กับขอเงินด่วนมาพร้อมกันแบบนี้ เป็นมุกที่มิจฉาชีพใช้ปลอมเป็นคนใกล้ตัว", (
            f"วางสายก่อน แล้วโทรหาเขาที่เบอร์เดิม — {_OLD_TH}",
            "ติดต่อไม่ได้ ให้โทรหาคนอื่นในบ้าน หรือถามเรื่องที่มีแค่คุณกับเขาที่รู้",
            "ถ้าเป็นเขาจริง เขารอห้านาทีได้ · ถ้าเขาห้ามโทรเช็กหรือห้ามบอกใคร ให้ถือว่าไม่ใช่"), "ตอนนี้โทรเบอร์เดิมของเขาติดไหม?"),
        "overpaid": ("อย่าเพิ่งโอนส่วนต่างคืน เงินที่เห็นว่าเข้าอาจเป็นสลิปปลอมหรือเงินที่ถูกดึงกลับทีหลัง", (
            "เปิดแอปธนาคารของคุณเอง ดูว่าเงินเข้าจริงไหม ไม่ดูจากสลิปหรือข้อความที่เขาส่งมา",
            "ถ้าเข้าจริง โทรบอกธนาคารให้เป็นคนคืนเข้าบัญชีต้นทาง ห้ามโอนไปบัญชีอื่นที่เขาบอก",
            "ถ้าเขาเร่งหรือขู่ เก็บแชทและสลิปไว้ แล้วโทร 1441"), "ยอดในแอปธนาคารของคุณเข้าจริงแล้วหรือยัง?"),
        "stuck": ("อย่าเพิ่งส่งเงิน คนที่ยังไม่เคยเจอตัวแล้วมีเรื่องเดือดร้อนที่ต้องใช้เงิน ตรงกับแบบของการหลอกให้รัก", (
            "ขอวิดีโอคอลสดตอนนี้ ถ้าเขามีเหตุผลเลี่ยงทุกครั้ง นั่นคือคำตอบ",
            "ด่านศุลกากร โรงพยาบาล หรือสถานทูต ไม่เก็บเงินผ่านคนที่คุณรู้จักทางออนไลน์ — ถ้าเรื่องจริง เขาติดต่อสถานทูตของเขาเองได้",
            "เล่าให้คนที่ไว้ใจฟังก่อนส่งแม้แต่บาทเดียว และเอารูปเขาไปค้นย้อนในเน็ต"), "เคยเห็นหน้าเขาสดๆ ทางวิดีโอหรือตัวจริงไหม?"),
        "code": ("อย่าบอกรหัสให้ใคร แม้เขาจะบอกว่ารู้จักคุณหรือเป็นเจ้าหน้าที่", (
            "รหัสที่ส่งเข้าเครื่องคุณคือกุญแจบัญชีของคุณ คนที่ขอคือคนที่กำลังพยายามเข้า",
            f"อยากรู้ว่าเรื่องจริงไหม วางก่อน แล้วเปิดแอปเองหรือโทรเบอร์หลังบัตร — {_OLD_TH}",
            "บอกไปแล้ว เปลี่ยนรหัสผ่านและออกจากระบบทุกเครื่องตอนนี้ แล้วโทรธนาคารให้ระงับ"), "บอกรหัสไปแล้วหรือยัง?"),
        "fee": ("อย่าเพิ่งจ่าย ของที่ต้องจ่ายก่อนถึงจะได้ ส่วนใหญ่จ่ายแล้วจะมีค่าอย่างอื่นตามมา และของไม่มา", (
            f"ค้นชื่อหน่วยงานหรือบริษัทเอง แล้วโทรถาม — {_OLD_TH}",
            "ถ้าเป็นค่าธรรมเนียมจริง ต้องหักจากยอดที่จะได้ หรือจ่ายที่เคาน์เตอร์พร้อมใบเสร็จชื่อหน่วยงานได้",
            "บัญชีรับเงินเป็นชื่อคนธรรมดา ให้หยุดทันที"), "เขาให้โอนเข้าบัญชีชื่ออะไร?"),
        "gift": ("อย่าซื้อ และอย่าส่งรูปหรือรหัสบัตรให้ใคร บัตรเติมเงินใช้แล้วตามคืนไม่ได้ มิจฉาชีพจึงชอบขอแบบนี้", (
            f"โทรหาคนที่เขาอ้างชื่อที่เบอร์เดิม ถามว่าขอจริงไหม — {_OLD_TH}",
            "ถ้าเขาบอกว่าคุยไม่ได้ หรือห้ามบอกใคร ให้ถือว่าไม่ใช่ตัวจริง",
            "ส่งรหัสไปแล้ว โทรหาผู้ออกบัตรให้ระงับ เก็บใบเสร็จไว้ แล้วโทร 1441"), "ซื้อหรือส่งรหัสไปแล้วหรือยัง?"),
        "screen": ("อย่าลงแอปนั้น ใครเห็นหน้าจอคุณได้ ก็เห็นรหัสและกดโอนเงินแทนคุณได้", (
            "วางสาย ไม่กดอนุญาตอะไรเพิ่ม · เรื่องเงินค้างหรือบัญชีมีปัญหา เช็กในแอปธนาคารที่คุณเปิดเอง",
            f"อยากรู้ว่าเรื่องจริงไหม โทรถามเอง — {_OLD_TH}",
            "ลงไปแล้ว ปิดเน็ตของเครื่องก่อน ลบแอปนั้น แล้วใช้เครื่องอื่นโทรธนาคารให้ระงับบัญชี"), "ลงแอปหรือกดอนุญาตอะไรไปแล้วหรือยัง?"),
        "invest": ("ไม่ควรลงเงิน คนที่รู้จักทางออนไลน์แล้วพามาลงทุน ตรงกับแบบของกลโกงลงทุน", (
            "กำไรที่เห็นในแอปหรือเว็บที่เขาส่งมาเป็นตัวเลขที่เขาพิมพ์เองได้ และช่วงแรกมักให้ถอนได้จริงเพื่อให้ลงก้อนใหญ่",
            "เอาชื่อบริษัทไปเช็กในเว็บ ก.ล.ต. เอง หรือโทร 1207 ไม่มีชื่อคือจบ",
            "เล่าให้คนที่ไว้ใจฟังหนึ่งคนก่อนโอนแม้แต่บาทเดียว"), "ตอนนี้โอนหรือเปิดบัญชีกับเขาไปแล้วหรือยัง?"),
        "link": ("อย่ากดหรือล็อกอินจากลิงก์นั้น ข้อความที่ขู่ให้รีบทำเดี๋ยวนี้ปลอมชื่อใครมาก็ได้", (
            "ปิดข้อความ แล้วเปิดแอปหรือพิมพ์ชื่อเว็บเอง ถ้ามีปัญหาจริง จะมีแจ้งเตือนอยู่ในนั้น",
            f"ยังไม่แน่ใจ โทรถามเอง — {_OLD_TH}",
            "ถ้ากรอกไปแล้ว เปลี่ยนรหัสผ่านทันที และถ้าเป็นข้อมูลบัตรให้โทรธนาคารอายัด"), "กดหรือกรอกอะไรไปแล้วหรือยัง?"),
        "id_doc": ("ยังไม่ควรส่งรูปบัตร จนกว่าจะรู้แน่ว่าเขาเป็นใครจากช่องทางที่คุณหาเอง", (
            "หาเบอร์บริษัทหรือเจ้าของตัวจริงเอง แล้วโทรถามว่าเขารับเรื่องนี้จริงไหม",
            "งานหรือห้องเช่าจริงรอให้เจอตัว ดูสถานที่ หรือเซ็นสัญญาก่อนได้ — ขอให้เป็นแบบนั้น",
            "ถ้าจำเป็นต้องส่ง ปิดเลขที่ไม่จำเป็น แล้วเขียนทับบนรูปว่าใช้เพื่อเรื่องอะไร ให้ใคร วันที่เท่าไร"), "เคยเจอตัวเขาหรือไปที่บริษัทแล้วหรือยัง?"),
        "key": ("ไม่ควรยื่นให้คนที่ยังไม่รู้จัก ของชิ้นนี้เปิดบ้าน บัญชี หรือชื่อของคุณได้", (
            "ถ้าเขาเดือดร้อนจริง ช่วยแบบที่ของยังอยู่ในมือคุณ เช่น คุณกดโทรให้และเปิดลำโพง",
            "ซิม บัตร และบัญชีเป็นชื่อคุณ ใครเอาไปทำผิด คนที่ถูกตามตัวก่อนคือคุณ",
            "ให้ไปแล้ว อายัดบัตรหรือซิม และเปลี่ยนรหัสหรือกุญแจวันนี้"), "ตอนนี้ของยังอยู่กับคุณไหม?"),
        "carry": ("อย่ารับถือของให้คนที่ไม่รู้จัก ถ้าข้างในมีของผิดกฎหมาย คนที่ถูกจับคือคนถือ", (
            "ปฏิเสธไปตรงๆ ว่าไม่รับฝาก ไม่ว่าเขาจะเปิดให้ดูหรือให้ค่าจ้างเท่าไร",
            "ถ้ารับมาแล้วและยังไม่ผ่านด่าน อย่าเดินทางกับของนั้น แจ้งเจ้าหน้าที่สนามบินหรือโทร 191",
            "เก็บแชทและชื่อคนฝากไว้"), "ตอนนี้รับของมาแล้วหรือยัง?"),
        "qr": ("อย่าเพิ่งสแกน QR ที่แปะอยู่ข้างนอก ใครเอาสติกเกอร์มาแปะทับก็ได้", (
            "ดูว่าเป็นสติกเกอร์แปะทับไหม แล้วถามพนักงานหรือจ่ายที่ตู้หรือแอปทางการที่โหลดจากสโตร์",
            "ถ้าสแกนแล้ว ดูชื่อเว็บและชื่อผู้รับก่อนจ่าย ไม่ใช่ชื่อหน่วยงานให้ปิดทันที",
            "จ่ายไปแล้ว โทรธนาคารให้ระงับ แล้วโทร 1441"), "สแกนหรือจ่ายไปแล้วหรือยัง?"),
    },
    "en": {
        "payee": ("Don't pay into the new account until you hear from the person themselves that it changed.", (
            f"Call them on the old number and have them read the account number back to you — {_OLD_EN}.",
            "Check the payee name before you confirm. If it isn't the name you've always paid, stop.",
            "If you can't reach them, paying a day late can be fixed. Money sent to the wrong account usually can't."), "Do you still have their old number?"),
        "new_line": ("Don't send it yet. A new number plus an urgent need for money is how scammers pretend to be family or a boss.", (
            f"Hang up and call them on the old number — {_OLD_EN}.",
            "If they don't answer, call someone else close to them, or ask something only the two of you would know.",
            "If it's really them, five minutes is fine. If they tell you not to call or not to tell anyone, treat it as not them."), "Does their old number still work?"),
        "overpaid": ("Don't send the difference back yet. The payment you see can be fake, or be reversed after your money is gone.", (
            "Open your own bank app and check the money really arrived. Don't go by a screenshot or an email.",
            "If it did, ask your bank to return it to the account it came from. Never send it to a different account they give you.",
            "If they rush or threaten you, keep the chat and stop replying."), "Has the money actually cleared in your own bank app?"),
        "stuck": ("Don't send it. Someone you've never met who is suddenly stuck and needs money fits a romance scam.", (
            "Ask for a live video call now. If there's always a reason they can't, that is your answer.",
            "Customs, hospitals and embassies don't collect money through someone you know online. If it's true, their own embassy can help them.",
            "Tell one person you trust before you send anything, and run their photos through a reverse image search."), "Have you ever seen them live, on video or in person?"),
        "code": ("Don't read that code to anyone, even if they say they know you or work for the company.", (
            "A code sent to your phone is the key to your account. The person asking is the person trying to get in.",
            f"To check, hang up and open the app yourself or call the number on your card — {_OLD_EN}.",
            "If you already shared it, change the password, sign out of all devices, and call your bank now."), "Have you told them the code already?"),
        "fee": ("Don't pay yet. When you must pay first to receive something, more fees usually follow and the thing never comes.", (
            f"Look up the organisation yourself and call it — {_OLD_EN}.",
            "A real fee can be taken out of what you're owed, or paid at a counter with a receipt.",
            "If the account belongs to a private person, stop there."), "Whose name is on the account they gave you?"),
        "gift": ("Don't buy them, and don't send anyone a photo or the code. Gift cards can't be traced or refunded, which is why scammers ask for them.", (
            f"Call the person they claim to be and ask if it's really them — {_OLD_EN}.",
            "If they say they can't talk or to keep it private, treat it as not them.",
            "If you've sent a code, call the card company to freeze it and keep the receipt."), "Have you bought or sent any yet?"),
        "screen": ("Don't install it. Anyone who can see your screen can see your passwords and move your money.", (
            "Hang up and don't allow any more permissions. Check your account in the bank app you open yourself.",
            f"To find out if it's real, call them — {_OLD_EN}.",
            "If it's already installed, turn off the internet on that device, delete the app, and call your bank from another phone."), "Have you installed it or allowed anything yet?"),
        "invest": ("Don't put money in. Someone you met online who leads you to an investment fits an investment scam.", (
            "Profits shown in the app or site they sent can simply be typed in, and small early withdrawals often work so you'll add more.",
            "Look the company up yourself on your country's financial regulator site (in Thailand, SEC 1207). Not listed means stop.",
            "Tell one person you trust before sending anything."), "Have you sent money or opened an account with them yet?"),
        "link": ("Don't click or log in through that link. A message that threatens you into acting now can wear any company's name.", (
            "Close it and open the app, or type the website yourself. If the problem is real, it will show up there.",
            f"Still unsure? Call them — {_OLD_EN}.",
            "If you already typed something in, change that password now, and call your bank if it was a card."), "Have you clicked or typed anything yet?"),
        "id_doc": ("Not yet. Don't send your ID until you've confirmed who they are through a contact you found yourself.", (
            "Look up the company or owner and call to ask whether this person really works on this.",
            "A real job or rental can wait until you meet, see the place, or sign. Ask for that.",
            "If you must send it, cover the numbers they don't need and write across the photo what it's for, for whom, and the date."), "Have you met them or been to the place?"),
        "key": ("Don't hand it to someone you don't know. That one item opens your home, your account or your name.", (
            "If they really need help, help while it stays in your hand: dial for them and use the speaker.",
            "A SIM, card or account is in your name. If it's misused, you're the first person they'll come to.",
            "If you already gave it, block the card or SIM and change the code or lock today."), "Is it still with you?"),
        "carry": ("Don't carry a bag or parcel for someone you don't know. If something illegal is inside, the carrier is the one arrested.", (
            "Say no, even if they open it for you or offer good money.",
            "If you already have it and haven't crossed yet, don't travel with it. Tell airport staff or the police.",
            "Keep the chat and the name of whoever gave it to you."), "Do you have it with you already?"),
        "qr": ("Don't scan a QR code that's stuck up outside. Anyone can put a sticker over the real one.", (
            "Look for a sticker on top, then ask staff, use the machine, or use the official app from the app store.",
            "If you've scanned it, read the web address and payee name before paying. If it isn't the operator, close it.",
            "If you already paid, call your bank and ask them to stop it."), "Have you scanned or paid yet?"),
    },
}
_KIND_TH = {"payee": "ผู้รับเงินเดิมแจ้งบัญชีใหม่", "new_line": "คนอ้างเป็นคนรู้จักติดต่อจากเบอร์/บัญชีใหม่แล้วขอเงิน", "overpaid": "อ้างว่าโอนเกินแล้วขอส่วนต่างคืน", "stuck": "คนที่รู้จักออนไลน์ยังไม่เคยเจอตัว เดือดร้อนขอเงิน",
            "code": "มีคนขอรหัสยืนยัน", "fee": "ให้จ่ายก่อนถึงจะได้ของหรือเงิน", "gift": "ให้ซื้อบัตรเติมเงินแล้วส่งรหัส", "screen": "ให้ลงแอปที่คนอื่นเห็นหรือคุมหน้าจอได้", "invest": "คนที่รู้จักออนไลน์ชวนลงทุน", "link": "ข้อความอ้างชื่อบริษัท ให้กดลิงก์หรือล็อกอิน", "id_doc": "ขอรูปบัตรหรือเอกสารตัวตน ทั้งที่ยังไม่รู้ว่าเป็นใคร", "key": "คนไม่รู้จักขอกุญแจ ซิม เครื่อง หรือบัตร",
            "carry": "คนไม่รู้จักฝากของข้ามแดนหรือขึ้นเครื่อง", "qr": "QR ที่แปะไว้ในที่สาธารณะ"}


def kind(text, a: dict | None) -> str | None:
    """ชนิดที่ใช้เลือกคำตอบ — เฉพาะเมื่อ assess เห็นเป็นเรื่องนี้ ยังไม่ได้ให้ไป และไม่ใช่วิกฤต"""
    a = a or {}
    if a.get("crisis") or not isinstance(text, str) or _PAID.search(text) or "lost" in (a.get("scam") or []) or "recovery" in (a.get("scam") or []):
        return None
    if set(a.get("topics") or []) & {"violence", "threat", "sextortion", "health_emergency", "warning", "trafficking", "online_grooming"}:
        return None
    if any(x.startswith("kp_") for x in (a.get("topics") or [])):       # มีคำตอบเฉพาะเรื่องที่เจาะจงกว่า (พัสดุ ค่าปรับ)
        return None
    k = next((c[6:] for c in (a.get("conditions") or []) if c.startswith("asked_")), None)
    return k if k in SAY["th"] else None


def reply(text, a: dict, sign: str, status: str = "", footer: bool = True) -> str | None:
    from core.lang_signals import detect_lang
    k, lang = kind(text, a), detect_lang(text)
    if not k or lang not in SAY:
        return None
    head, steps, ask = SAY[lang][k]
    tag = ("\n· ตอบจากสมการของระบบ — ไม่ได้ใช้ AI" if lang == "th" else "\n· Answered from the system's equations — no AI used") if footer else ""
    done = "โอนหรือให้ข้อมูลไปแล้ว: โทรธนาคารให้ระงับทันที แล้วโทร 1441 (24 ชม.) · thaipoliceonline.go.th\n\n" if lang == "th" else ""
    return f"{head}\n\n" + (f"{status}\n\n" if status else "") + "\n".join(f"{i + 1}) {s}" for i, s in enumerate(steps)) + f"\n\n{done}{ask}\n\n{sign}{tag}"


def note(text, a: dict) -> str:
    k = kind(text, a)
    if not k:
        return ""
    head, steps, ask = SAY["th"][k]
    return f"[โครงของกลโกงที่เห็น: {_KIND_TH[k]} — บรรทัดแรกชี้ขาดว่ายังไม่ทำ แล้วบอกวิธีเช็กด้วยช่องทางเดิมที่ผู้ใช้มีอยู่: {head} / " + " / ".join(steps) + f" · ถามแค่: {ask}]"
