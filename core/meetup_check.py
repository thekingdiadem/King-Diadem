"""
core/meetup_check.py — ตรวจแชทก่อนนัดเจอ หรือก่อนโอนเงินให้คนที่รู้จักทางออนไลน์

คนวางแชทที่ค้างใจลงมา (คนที่กำลังจะนัดเจอ · คนที่ชวนลงทุน · คนที่ขอเงิน)
ระบบชี้ว่าบรรทัดไหนมีสัญญาณที่มักมากับการล่อซื้อ นัดแล้วรุม หลอกให้รัก หรือหลอกโอนเงิน
แล้วคืนทางที่ยังเหลือเสมออย่างน้อย 1 ทาง (Choice(t) ≥ 1)

หลัก:
  · ดูจากรูปประโยค ไม่ตัดสินคน — เราไม่รู้จักอีกฝ่าย จึงพูดว่า "สัญญาณ" ไม่ใช่ "เขาคือมิจฉาชีพ"
  · ไม่บอกให้ใครไปเผชิญหน้าหรือต่อว่าอีกฝ่าย ทางที่ให้คือถอย เช็ก บอกคนที่ไว้ใจ หรือเจอในที่ปลอดภัย
  · เห็นว่าอันตรายตอนนี้ (ถูกกักตัว ยึดมือถือ มีคนไม่ให้ออก) → 191 มาก่อนทุกอย่าง
  · เบอร์ทุกเบอร์มาจาก core/hotlines.py ที่เดียว
  · ไม่เก็บข้อความที่วางมา (ฟังก์ชันนี้ไม่เขียนอะไรลงดิสก์หรือฐานข้อมูล)
  · ผลเหมือนเดิมทุกครั้งสำหรับข้อความเดิม (ไม่ใช้ AI)

ใช้: check(text) → dict  (ดู docstring ของ check)
"""
from __future__ import annotations

import re
from typing import NamedTuple

from core import hotlines

MAX_CHARS = 8000      # แชทยาวกว่านี้ตัดท้ายทิ้ง — กันข้อความใหญ่ผิดปกติ
MAX_LINES = 300
_G = r"[^\n]"
# คำปฏิเสธที่อยู่หน้าคำ ("ไม่ต้องโอน" "ไม่ได้ขอเงิน" "don't send") — ใช้กับสัญญาณที่ปฏิเสธแล้วความหมายกลับ
_NEG_BEFORE = re.compile(r"(?:ไม่ต้อง|ไม่ได้(?:จะ)?(?:มา)?|อย่า(?:เพิ่ง)?|ไม่เคย|ไม่|ไม่มี(?:การ)?|ยังไม่|ไม่ขอ|ไม่ให้|\bdon'?t\b|\bdo not\b|\bnever\b|\bno need to\b|\bnot\b|\bwon'?t\b)\s*$", re.I)


class Signal(NamedTuple):
    kind: str
    weight: int           # 1 = พบได้ในแชทปกติ · 2 = ควรสังเกต · 3 = มักมากับการหลอก
    th: str               # ชื่อสัญญาณ
    th_why: str           # ทำไมถึงเป็นสัญญาณ (ภาษาคนทั่วไป)
    en: str
    en_why: str
    rx: re.Pattern
    neg_flips: bool = True   # True = มีคำปฏิเสธนำหน้าแล้วไม่นับ
    skip: re.Pattern | None = None   # บรรทัดที่เข้ารูปนี้ไม่นับสัญญาณนี้ (เช่น เซอร์ไพรส์วันเกิด · บอกว่าโอนให้แล้ว)


def _rx(*parts: str) -> re.Pattern:
    return re.compile("|".join(parts), re.I)


SIGNALS: tuple[Signal, ...] = (
    Signal("money_before", 3, "ขอเงินก่อนได้เจอตัว",
           "คนที่ตั้งใจจะเจอกันจริง ไม่จำเป็นต้องให้อีกฝ่ายโอนค่ารถ ค่าตั๋ว ค่าห้อง หรือมัดจำก่อน",
           "Asks for money before you meet",
           "Someone who really wants to meet rarely needs you to pay fares, rooms or a deposit first.",
           _rx(r"(?:โอน|ส่ง|จ่าย|ยืม|ขอ|เติม|ฝาก|ช่วย(?:ออก)?)(?:เงิน)?" + _G + r"{0,12}?(?:ค่ารถ|ค่าเดินทาง|ค่าตั๋ว|ค่าน้ำมัน|ค่าแท็กซี่|ค่าวิน|ค่าห้อง|ค่าโรงแรม|ค่าที่พัก|"
               r"(?:ค่า)?มัดจำ|ค่าตัว|ค่าจอง|ค่าประกัน|ค่าดำเนินการ|ค่าธรรมเนียม|ค่าส่ง(?:ของ)?|ค่าวีซ่า|ค่าเอกสาร|ค่ายืนยันตัวตน|"
               r"(?:ค่า)?ภาษี|ค่าศุลกากร|ค่าเคลียร์(?:ของ|พัสดุ)?|ค่าปรับ|ค่าหมอ|ค่ารักษา|ค่ายา|ค่าโรงพยาบาล|ค่าผ่าตัด|ค่าประกันตัว|ค่าสมัคร|ค่านม)",
               r"(?:ค่ารถ|ค่าเดินทาง|ค่าตั๋ว|ค่าน้ำมัน|ค่าแท็กซี่|ค่าห้อง|ค่าโรงแรม|ค่าที่พัก|มัดจำ|ค่าจอง|ค่าสมัคร)" + _G + r"{0,25}?(?:โอน|เติม|ส่ง|จ่าย)(?:ให้|มา)" + _G + r"{0,12}?(?:ก่อน|หน่อย|นะ)",
               r"ขอยืม\s*\d",
               r"(?:โอน|ส่ง)(?:เงิน)?(?:มา)?(?:ให้)?(?:ก่อน|มาก่อน)",
               r"(?:ขอ)?ยืมเงิน(?:หน่อย|ก่อน|ได้ไหม|ได้มั้ย)?",
               r"(?:ขอ|ส่ง)(?:เงิน|ตังค์|ตัง)(?:หน่อย|ก่อน|มา)",
               r"(?:เติม|ซื้อ)บัตร(?:ของขวัญ|เติมเงิน|กิฟต์|ทรู|ไอทูนส์)",
               r"\b(?:send|transfer|wire|lend|pay|venmo|zelle)\b" + _G + r"{0,25}?\b(?:money|cash|a deposit|deposit|the fare|fare|gas money|ticket|fee|for (?:the|my|a) (?:room|hotel|flight|uber|taxi|visa|ticket|gas))\b",
               r"\b(?:buy|get)\b" + _G + r"{0,10}?\bgift ?cards?\b",
               r"\bcan (?:you|u) (?:lend|spot) me\b", r"\bcan (?:you|u) send me\b" + _G + r"{0,8}?\b(?:money|cash|bucks|usd|baht|\$\s?\d[\d,]*|\d[\d,]*\s?(?:usd|baht|bucks|dollars|k))\b",
               r"\bhelp (?:me )?(?:with|pay|cover)\b" + _G + r"{0,25}?\b(?:fee|tax|customs|fare|ticket|bill|deposit)s?\b",
               r"\bneeds?\b" + _G + r"{0,12}?(?:\bmoney\b|\bcash\b|\$\s?\d[\d,]*)" + _G + r"{0,70}?\b(?:(?:come|visit|see|fly to) (?:me|you)|for (?:the|a|my) (?:flight|ticket|fare|trip|visa))\b"),
           # คนบอกว่าตัวเองโอนให้แล้ว (ค่าห้อง ค่าเทอม) คือรายงาน ไม่ใช่การขอ — ถ้าบรรทัดนั้นไม่มีคำขอหรือคำว่า "ก่อน"
           skip=re.compile(r"^(?!.*(?:ก่อน|ขอ|ยืม|ช่วย)).*(?:โอน|จ่าย|ส่ง)" + _G + r"{0,20}?แล้ว(?!ค่อย|จะ|ถึง)"
                           r"|(?:จ่าย|โอน)" + _G + r"{0,16}?(?:ครบ|เรียบร้อย)แล้ว"
                           r"|(?:โอน|จ่าย|ส่ง)(?:เงิน)?คืน" + _G + r"{0,20}?แล้ว(?!ค่อย|จะ|ถึง)"
                           r"|\b(?:already (?:sent|paid|transferred)|(?:sent|paid|transferred) (?:it |you )?already)\b", re.I)),
    Signal("money_ask", 2, "ขอให้โอน ยืม หรือซื้อบัตรเติมเงินให้",
           "ขอเงินคนเดียวอาจเป็นเรื่องปกติระหว่างคนรู้จัก แต่ถ้ามาพร้อมคำหวาน เรื่องฉุกเฉิน การเร่ง หรือความลับ คือแบบที่พบบ่อยที่สุดของการหลอกเงิน",
           "Asks you to send, lend or buy cards",
           "Asking for money can be normal between people who know each other, but with sweet talk, an emergency, hurry or secrecy it is the most common money scam.",
           _rx(r"(?:โอน|ส่ง|เติม|จ่าย)(?:เงิน|ตัง|ตังค์)?(?:มา)?(?:ให้)?(?:พี่|ผม|เค้า|เรา|หน่อย|ก่อน|ซัก|สัก|ด่วน)",
               r"(?:ขอ)?ยืม" + _G + r"{0,12}?(?:\d|ร้อย|พัน|หมื่น|แสน|เงิน|ตัง)",
               r"ช่วย(?:โอน|ส่งเงิน|ออกเงิน|ออกค่า|จ่ายค่า)",
               r"(?:ช่วย|สมทบ)" + _G + r"{0,15}?(?:แค่)?\s*(?:\d[\d,]*|ร้อย|พัน|หมื่น|แสน)\S{0,4}?(?:เดียว|เอง|บาท)",
               r"(?:สำรอง|ฝาก|เติม)เงิน(?:เข้า)?(?:ระบบ|บัญชี|แพลตฟอร์ม|เว็บ)",
               r"(?:โอน|ย้าย)(?:เงิน|ยอด)?" + _G + r"{0,20}?(?:ทั้งหมด|ทุกบัญชี)?(?:มา|ไป|เข้า)" + _G + r"{0,16}?(?:ตรวจสอบ|พิสูจน์|บัญชีกลาง|บัญชีปลอดภัย|บัญชีพัก)",
               r"(?:ซื้อ|เติม)บัตร(?:สตีม|เติมเกม|กูเกิล|แอปเปิ้ล|ไอจูน)",
               r"\b(?:can|could|would|pls|please)\s+(?:u|you|ya)\b" + _G + r"{0,15}?\b(?:wire|lend|loan|spot|cashapp|venmo|zelle|paypal)\b",
               r"\b(?:can|could|would|pls|please)\s+(?:u|you|ya)\b" + _G + r"{0,15}?\b(?:send|transfer|cover|buy)\b" + _G + r"{0,15}?\b(?:money|cash|bucks|usd|baht|\$\s?\d[\d,]*|\d[\d,]*\s?(?:usd|baht|bucks|dollars|k))\b",
               r"\b(?:send|wire|transfer|lend)\s+(?:me|it|the money|money|cash)\b",
               r"\b(?:steam|itunes|apple|google ?play|amazon|razer|ebay)\s*(?:gift\s*)?cards?\b"),
           skip=re.compile(r"จ่ายเอง|(?:พี่|ผม|เรา|ฉัน)เลี้ยง|ไม่ต้องเสีย|\b(?:i'?ll pay|my treat|on me)\b"
                           r"|^(?!.*(?:ก่อน|ขอ|ยืม|ช่วย)).*(?:โอน|จ่าย|ส่ง)" + _G + r"{0,20}?แล้ว(?!ค่อย|จะ|ถึง)"
                           r"|\b(?:already (?:sent|paid|transferred)|(?:sent|paid|transferred) (?:it |you |the \w+ )?already|i sent the)\b", re.I)),
    Signal("pay_to_work", 3, "ต้องจ่ายหรือฝากเงินก่อนถึงจะได้งานหรือได้เงิน",
           "งานจริงจ่ายเงินให้เรา ไม่ใช่ให้เราจ่ายก่อน — ค่าสมัคร ค่าสำรองเงิน หรือเติมเงินเข้าระบบ คือรูปแบบหลักของงานออนไลน์หลอกลวง",
           "You must pay or deposit first to get the job or the money",
           "Real jobs pay you, not the other way round. Sign-up fees and 'deposits into the system' are the core of fake online jobs.",
           _rx(r"(?:งาน|รายได้|ค่าคอม|คอมมิชชั่น|ได้วันละ|ภารกิจ|ออเดอร์|ปั่นยอด|กดไลค์|กดไลก์)" + _G + r"{0,60}?(?:ค่าสมัคร|สำรองเงิน|ค่าลงทะเบียน|ค่าอุปกรณ์|ค่าชุดฟอร์ม|(?:ฝาก|เติม|โอน)(?:เงิน)?(?:เข้า)?(?:ระบบ|ก่อน)|(?:เติม|ซื้อ)(?:เครดิต|พอยต์|แพ็กเกจ))",
               r"(?:ค่าสมัคร|สำรองเงิน|ค่าลงทะเบียน|(?:ฝาก|เติม|โอน)(?:เงิน)?(?:เข้า)?ระบบ)" + _G + r"{0,60}?(?:งาน|รายได้|ค่าคอม|ได้วันละ|ภารกิจ|ออเดอร์)",
               r"\b(?:job|task|work|commission|earn\w*)\b" + _G + r"{0,60}?\b(?:registration fee|sign[- ]?up fee|deposit first|top ?up (?:first|your account)|pay (?:a|the) (?:fee|deposit) first)\b"), neg_flips=False),
    Signal("task_job", 3, "งานกดไลค์ ปั่นยอด หรือทำภารกิจออนไลน์ ได้เงินง่าย",
           "งานกดไลค์ รีวิว หรือปั่นยอดที่ได้ค่าคอมสูง มักเริ่มจากจ่ายจริงเล็กน้อย แล้วให้เติมเงินเพื่อทำภารกิจต่อ",
           "Easy money for liking, reviewing or 'tasks'",
           "Like, review or 'task' jobs with big commissions usually pay a little at first, then ask you to top up to continue.",
           _rx(r"(?:ปั่นยอด|ทำภารกิจ|กด(?:ไลค์|ไลก์|ใจ|ฟอล|ติดตาม)|รีวิวสินค้า|รีวิวโรงแรม|ดูคลิปได้เงิน)" + _G + r"{0,40}?(?:ได้(?:วันละ|ครั้งละ|เดือนละ|ชั่วโมงละ)|ค่าคอม|คอมมิชชั่น|รายได้|\d+\s*%|ค่าตอบแทน)",
               r"(?:ได้(?:วันละ|ครั้งละ)|ค่าคอม|คอมมิชชั่น)" + _G + r"{0,40}?(?:ปั่นยอด|ทำภารกิจ|กด(?:ไลค์|ไลก์|ใจ|ฟอล))",
               r"\b(?:like|rate|review|follow)\w*\b" + _G + r"{0,30}?\b(?:tasks?|videos|products|hotels)\b" + _G + r"{0,30}?\b(?:commission|earn|\$\s?\d+ (?:a|per) (?:day|task))\b")),
    Signal("device_earn", 3, "บอกว่ามือถือหรือคอมของเราหาเงินให้เองได้",
           "ไม่มีแอปไหนจ่ายชั่วโมงละหลายร้อยแค่เพราะเปิดเครื่องทิ้งไว้ — คำว่า \"ขุดเหรียญ\" หรือ \"ประมวลผล AI\" มักพาไปลงแอปหรือเว็บปลอม แล้วให้เติมเงินหรือจ่ายค่าถอน",
           "Says your phone or computer will earn money for you",
           "No app pays tens of dollars an hour for leaving a device on. 'Mining' or 'AI computing' pitches usually lead to a fake app or site that later asks for a top-up or a withdrawal fee.",
           _rx(r"(?:มือถือ|โทรศัพท์|เครื่อง|คอม(?:พิวเตอร์)?|การ์ดจอ|\bgpu\b)" + _G + r"{0,40}?(?:หาเงิน|ทำเงิน|สร้างรายได้|ขุด(?:เหรียญ|คริปโต|บิต)|(?:ได้|มี)เงินเข้า)",
               r"(?:หาเงิน|ทำเงิน|สร้างรายได้|ขุด(?:เหรียญ|คริปโต|บิต)|เงินเข้า|รับเงิน)" + _G + r"{0,30}?(?:ตอน(?:นอน|หลับ)|ทั้งคืน|อัตโนมัติ|ทิ้งไว้|ไม่ต้องทำอะไร)",
               r"(?:เปิด|ปล่อย)(?:แอป|เครื่อง|คอม|มือถือ)?" + _G + r"{0,6}?(?:ทิ้งไว้|ให้เครื่อง)" + _G + r"{0,50}?(?:ได้|รับ|มี)(?:เงิน|วันละ|ชั่วโมงละ|เดือนละ)",
               r"(?:ยอด|เงิน|รายได้)" + _G + r"{0,40}?(?:จาก|ด้วย)(?:เครื่อง|มือถือ|คอม)(?:ของ)?(?:คุณ|เรา)",
               r"\b(?:phone|device|computer|pc|gpu|graphics card)s?\b" + _G + r"{0,40}?\b(?:earns?|makes? you|can make you|mines?|mining)\b",
               r"\b(?:earn\w*|money|income|\$\s?\d[\d,.]*)\b" + _G + r"{0,40}?\b(?:from|with|using) (?:a single|your(?: own)?|ur(?: own)?|my|a spare|ur spare|your spare) (?:device|phone|computer|pc|gpu|graphics card)\b",
               r"\b(?:earns?|makes?) you (?:money|\$\s?\d[\d,.]*)" + _G + r"{0,20}?\bwhile you(?:'re)? (?:sleep|at work)\b",
               r"\b(?:mine|mining) crypto\b" + _G + r"{0,30}?\b(?:overnight|while you sleep|wake up to)\b")),
    Signal("authority", 2, "อ้างเป็นตำรวจ เจ้าหน้าที่ หรือคนที่มียศ",
           "คนที่อ้างตำแหน่งแล้วขอเงิน ขอให้เก็บเป็นความลับ หรือให้มาเจอ คือรูปแบบของแก๊งแอบอ้างเจ้าหน้าที่ — หน่วยงานจริงไม่ให้โอนเงินไป \"ตรวจสอบ\"",
           "Claims to be police, an official or someone with rank",
           "Someone who claims authority and then asks for money, secrecy or a meeting is the classic impersonation scam. Real agencies never ask you to transfer money to be 'checked'.",
           _rx(r"(?:ตำรวจ|DSI|ดีเอสไอ|ป\.?ป\.?ง\.?|ศาล|อัยการ|สรรพากร|ศุลกากร|เจ้าหน้าที่(?:ธนาคาร|รัฐ|ตำรวจ)?)" + _G + r"{0,40}?(?:บัญชี(?:คุณ|ของคุณ)?|คดี|ฟอกเงิน|หมายจับ|อายัด|พัสดุผิดกฎหมาย|ยาเสพติด)",
               r"(?:ผม|พี่|ฉัน|เรา)เป็น(?:ตำรวจ|ทหาร|หมอ|เจ้าหน้าที่|ทนาย)" + _G + r"{0,20}?(?:ไม่ต้องกลัว|ไว้ใจได้|เชื่อใจได้|ปลอดภัย)",
               r"\b(?:police|officer|agent|irs|customs|fbi|interpol)\b" + _G + r"{0,40}?\b(?:your account|case|warrant|money laundering|frozen|suspended|arrest)\b"), neg_flips=False),
    Signal("repay_promise", 2, "สัญญาว่าจะคืนเงินตอนได้เจอ",
           "\"เดี๋ยวเจอกันแล้วคืน\" ทำให้การโอนก่อนดูไม่เสี่ยง แต่ถ้าไม่ได้เจอ เงินก็ไม่กลับมา",
           "Promises to pay you back when you meet",
           "'I'll pay you back when we meet' makes paying first feel safe — but if the meeting never happens, neither does the money.",
           _rx(r"(?:เดี๋ยว|แล้ว|จะ)?(?:คืน|ใช้คืน|โอนคืน|จ่ายคืน)(?:ให้)?" + _G + r"{0,10}?(?:ตอน|วันที่|ทันทีที่|พอ)(?:ได้)?(?:เจอ|มาถึง|ถึง)",
               r"(?:เจอ|ถึง)(?:กัน)?(?:แล้ว|เมื่อไหร่)" + _G + r"{0,8}?(?:คืน|ใช้คืน|จ่ายคืน)",
               r"\b(?:pay|give) (?:you|it) back\b" + _G + r"{0,15}?\b(?:when|once|as soon as)\b" + _G + r"{0,10}?\b(?:i see you|we meet|i arrive|i get there|i land)\b"), neg_flips=False),
    Signal("invest", 3, "ชวนลงทุนหรือเทรด พร้อมพูดถึงกำไร",
           "คนรู้จักทางออนไลน์ที่ชวนลงทุนในแพลตฟอร์มหรือแอปที่เขาแนะนำ คือรูปแบบหลักของหลอกให้รักแล้วหลอกลงทุน",
           "Invites you to invest or trade with talk of profit",
           "An online contact steering you to a platform they recommend is the classic romance-investment scam.",
           _rx(r"(?:ลงทุน|เทรด|กลุ่มเทรด|เว็บเทรด|แอปเทรด|แอพเทรด|คริปโต|บิทคอยน์|บิตคอยน์|USDT|ฟอเร็กซ์|forex|หุ้นต่างประเทศ|ทองออนไลน์|แพลตฟอร์ม|ขุดเหรียญ)" + _G + r"{0,40}?"
               r"(?:กำไร|ผลตอบแทน|การันตี|ปันผล|ได้คืน|โบนัส|รวย|รายได้|เปอร์เซ็นต์|\d+\s*%|เท่าตัว|ทุนคืน|ได้(?:วันละ|เดือนละ|อาทิตย์ละ|สัปดาห์ละ))",
               r"(?:กำไร|ผลตอบแทน|การันตี|ปันผล|รวย|รายได้)" + _G + r"{0,40}?(?:ลงทุน|เทรด|คริปโต|บิทคอยน์|บิตคอยน์|USDT|ฟอเร็กซ์|แพลตฟอร์ม|แอปเทรด|แอพเทรด|เว็บเทรด)",
               r"\b(?:invest\w*|trading|crypto|bitcoin|usdt|forex|platform|mining pool)\b" + _G + r"{0,40}?\b(?:profit\w*|returns?|guarantee\w*|earn\w*|\d+\s*%|double)\b",
               r"\b(?:profit\w*|returns?|guaranteed)\b" + _G + r"{0,40}?\b(?:invest\w*|trading|crypto|bitcoin|usdt|forex|platform)\b")),
    Signal("too_good", 2, "ผลตอบแทนสูงหรือรับประกันไม่ขาดทุน",
           "การลงทุนจริงไม่มีใครรับประกันกำไร และไม่มีใครได้วันละหลายเปอร์เซ็นต์ได้ตลอด",
           "Guaranteed or unrealistically high returns",
           "Real investments never guarantee profit, and nobody earns several percent a day for long.",
           _rx(r"(?:กำไร|ผลตอบแทน|ปันผล)(?:ได้)?\s*(?:วันละ|ทุกวัน|ต่อวัน|สัปดาห์ละ|ทุกสัปดาห์|ต่อสัปดาห์|อาทิตย์ละ|เดือนละ\s*\d{2,})",
               r"\d+\s*%\s*(?:ต่อ|ทุก)?\s*(?:วัน|สัปดาห์|อาทิตย์)", r"(?:รับประกัน|การันตี)(?:ว่า)?(?:ไม่)?(?:ขาดทุน|กำไร|ได้คืน|ทุนคืน)",
               r"ไม่มี(?:ทาง)?ขาดทุน", r"ไม่ขาดทุน(?:แน่|ชัวร์)", r"ลง(?:ทุน)?(?:แค่|เพียง)?\s*\d[\d,]*" + _G + r"{0,30}?ได้(?:คืน)?\s*\d[\d,]*" + _G + r"{0,10}?(?:ชัวร์|แน่นอน|แน่ๆ|100\s*%)", r"ได้(?:วันละ|เดือนละ|อาทิตย์ละ)" + _G + r"{0,20}?ลง(?:ทุน)?(?:แค่|เพียง)", r"ลง(?:ทุน)?(?:แค่|เพียง)" + _G + r"{0,20}?ได้(?:วันละ|เดือนละ|อาทิตย์ละ)", r"(?:ได้|คืน)(?:เงิน)?\s*(?:2|3|สอง|สาม|หลาย)\s*เท่า(?:ตัว)?\s*(?:ใน|ภายใน)",
               r"\bguarantee\w*\b" + _G + r"{0,25}?\b(?:returns?|profit\w*|income|no loss|\d+\s*%)",
               r"\b\d+\s*%\s*(?:a |per |each |every )?(?:day|daily|week|weekly)\b", r"\b(?:risk[- ]free|can'?t lose|no risk)\b")),
    Signal("unlock_fee", 3, "ถอนไม่ได้จนกว่าจะจ่ายค่าธรรมเนียมหรือภาษีก่อน",
           "แพลตฟอร์มจริงหักค่าธรรมเนียมจากยอดที่ถอนได้ ไม่ต้องโอนเพิ่มเพื่อ \"ปลดล็อก\" — โอนเพิ่มคือเสียเพิ่ม",
           "You can't withdraw until you pay a fee or tax first",
           "Real platforms deduct fees from the balance. Paying more to 'unlock' it only loses more.",
           _rx(r"ถอน" + _G + r"{0,14}?ไม่ได้" + _G + r"{0,60}?(?:ต้อง)?(?:จ่าย|โอน|เติม|ฝาก)",
               r"\b(?:parcel|package|gift)\b" + _G + r"{0,60}?\b(?:delivery|customs|clearance) (?:charge|fee)\b",
               r"\b(?:activation|unlock(?:ing)?|verification|processing|clearance|release|delivery|customs) (?:fee|charge|deposit)\b" + _G + r"{0,20}?\b(?:first|to (?:verify|release|unlock|activate))\b",
               r"(?:ฝาก|เติม|โอน|จ่าย)(?:เงิน)?เพิ่ม" + _G + r"{0,40}?(?:ถอน|พิสูจน์|ยืนยัน(?:ตัวตน|บัญชี)|ปลดล็อก)",
               r"\b(?:withdraw\w*|cash out)\b" + _G + r"{0,40}?\b(?:need|must|have) to (?:deposit|pay|top up|add)\b",
               r"(?:ต้อง)?(?:จ่าย|โอน|เติม)(?:เงิน)?" + _G + r"{0,12}?(?:ภาษี|ค่าธรรมเนียม|ค่าปลดล็อก|ค่ายืนยัน|ค่าปลดบัญชี|ค่าความเสี่ยง)" + _G + r"{0,20}?(?:ก่อน)?" + _G + r"{0,10}?(?:ถึงจะ|จึงจะ|ค่อย)?ถอน",
               r"ค่าปลดล็อก(?:บัญชี)?",
               r"(?:จ่าย|โอน|เติม)(?:เงิน)?" + _G + r"{0,40}?(?:ถึงจะ|จึงจะ|แล้วค่อย|ค่อย)ถอน(?:ได้|ออก)?",
               r"บัญชี(?:คุณ|ของคุณ)?(?:ถูก|โดน)(?:ระงับ|อายัด|ล็อก|แช่แข็ง)" + _G + r"{0,40}?(?:จ่าย|โอน|เติม)",
               r"\b(?:pay|deposit|send)\b" + _G + r"{0,20}?\b(?:tax|fee|unlock)\w*\b" + _G + r"{0,25}?\b(?:withdraw\w*|release|unlock)\b",
               r"\bcan'?t withdraw\b" + _G + r"{0,40}?\b(?:pay|fee|tax|deposit)\b"), neg_flips=False),
    Signal("secret", 3, "ขอให้เก็บเป็นความลับ ห้ามบอกใคร",
           "คนที่หวังดีไม่จำเป็นต้องตัดคุณออกจากเพื่อนหรือครอบครัว ความลับทำให้ไม่มีใครช่วยเช็กให้",
           "Asks you to keep it secret",
           "Someone with good intentions has no need to cut you off from friends or family. Secrecy removes the people who could check.",
           _rx(r"(?:อย่า|ห้าม|ไม่ต้อง)(?:ไป)?(?:บอก|เล่า|แจ้ง|พูด)(?:ให้|กับ)?" + _G + r"{0,4}?(?:ใคร|เพื่อน|แฟน|พ่อ|แม่|ที่บ้าน|ครอบครัว|คนอื่น|ผู้ปกครอง)",
               r"บอก(?:พ่อแม่|ใคร|ที่บ้าน|เพื่อน|ครอบครัว)(?:ทำไม|ไปทำไม)", r"ลบ(?:แชท|ข้อความ)(?:ทิ้ง)?(?:ด้วย|นะ|เลย|หลัง)",
               r"\b(?:dont|don'?t|do not|pls dont|please dont|no need to)\s+(?:tell|mention)\b" + _G + r"{0,15}?\b(?:anyone|anybody|ur|your|yr|ppl|people|family|parents|friends)\b",
               r"\bnobody (?:needs|has) to know\b", r"\bdelete (?:our|the|this|these|all|ur|your) (?:chats?|messages|msgs|convos?|texts|dms)\b",
               r"(?:อย่า|ห้าม|ไม่ต้อง)(?:บอก|แจ้ง)(?:พนักงาน|รปภ|ยาม|ข้างล่าง|ล็อบบี้|เจ้าหน้าที่|ฟรอนต์)",
               r"\b(?:don'?t|do not|please don'?t)\b" + _G + r"{0,8}?\b(?:tell|mention)\b" + _G + r"{0,12}?\bto (?:anyone|anybody|your (?:friends?|family|parents))\b",
               r"เก็บ(?:ไว้)?เป็นความลับ", r"ความลับ(?:ของเรา|ระหว่างเรา)", r"รู้กัน(?:แค่)?สองคน",
               r"\bdon'?t tell (?:anyone|anybody|your (?:friends?|family|parents|mom|mum|dad|wife|husband))\b",
               r"\bkeep (?:this|it) (?:a )?secret\b", r"\b(?:our (?:little )?secret|just between (?:us|you and me))\b"), neg_flips=False,
           skip=re.compile(r"เซอร์ไพร(?:ส์|ซ์|ส)|วันเกิด|ประกาศเอง|งานแต่ง|\b(?:surprise|birthday|announce|party)\b", re.I)),
    Signal("hide_location", 3, "ขอให้ไม่บอกหรือไม่แชร์ว่าคุณอยู่ที่ไหน",
           "การแชร์ตำแหน่งให้คนที่ไว้ใจคือสิ่งที่ช่วยคุณได้ คนที่หวังดีไม่ขอให้ปิด",
           "Asks you not to share where you are",
           "Sharing your location with someone you trust is what protects you. Nobody with good intentions asks you to turn it off.",
           _rx(r"(?:อย่า|ห้าม|ไม่ต้อง)(?:เปิด)?(?:แชร์|ส่ง|บอก)?\s?(?:location|โลเคชั่?น|โลเคชัน|ตำแหน่ง|พิกัด|จีพีเอส|GPS)",
               r"ปิด(?:โลเคชั่?น|โลเคชัน|ตำแหน่ง|การแชร์ตำแหน่ง|จีพีเอส|GPS)",
               r"\b(?:don'?t|do not|no need to)\b" + _G + r"{0,10}?\bshare (?:your |the )?location\b", r"\bturn off (?:your )?(?:location|gps)\b"), neg_flips=False),
    Signal("isolate", 2, "บอกว่าครอบครัวหรือเพื่อนจะไม่เข้าใจ",
           "การทำให้คนรอบตัวดูเป็นฝ่ายตรงข้าม ทำให้เราไม่กล้าเล่าให้ใครช่วยดู",
           "Says your family or friends won't understand",
           "Making the people around you seem like the enemy keeps you from asking them to check.",
           _rx(r"(?:พ่อแม่|ครอบครัว|ที่บ้าน|เพื่อน)(?:คุณ|เธอ|น้อง)?" + _G + r"{0,12}?(?:ไม่เข้าใจ(?:เรา|ความรัก|หรอก)|ไม่หวังดี|อิจฉา(?:เรา)?|ไม่อยากให้เรา|ชอบยุ่ง|ขัดขวาง)",
               r"(?:ผู้ใหญ่|พวกนั้น|คนอื่น)(?:เขา|เค้า)?(?:ไม่เข้าใจ(?:เรา|หรอก)|ชอบยุ่ง|อิจฉา)",
               r"\b(?:family|friends|parents|folks|they)\b" + _G + r"{0,12}?\b(?:would|will|'d|wd)\s*(?:judge|not understand|never understand)\b",
               r"\b(?:your )?(?:family|friends|parents)\b" + _G + r"{0,12}?\b(?:won'?t|don'?t|will never|wouldn'?t)\b" + _G + r"{0,6}?\bunderstand (?:us|our)\b",
               r"(?:เขา|พวกเขา|ใคร)(?:ก็)?(?:จะ)?ไม่(?:มีวัน)?เข้าใจ(?:ความรัก(?:ของเรา)?|เรา(?:สองคน)?)",
               r"\bthey(?:'re| are) (?:just )?jealous of us\b"), neg_flips=False),
    Signal("come_alone", 3, "ให้มาคนเดียว ไม่ให้พาใครมา",
           "การกันไม่ให้มีเพื่อนไปด้วย ทำให้ถ้ามีอะไรเกิดขึ้น ไม่มีใครอยู่ข้างคุณ",
           "Tells you to come alone",
           "Keeping friends away means nobody is with you if something goes wrong.",
           _rx(r"มาคนเดียว", r"(?:อย่า|ห้าม|ไม่ต้อง)(?:พา|เอา|ชวน)(?:ใคร|เพื่อน|คนอื่น|แฟน)(?:มา|ไป)?",
               r"\bcome (?:by )?(?:yourself|alone|solo)\b", r"\b(?:don'?t|dont|do not|no need to) bring (?:anyone|anybody|any1|a friend|friends|ur|your|ya|ppl|people|mates|buddies)\b"), neg_flips=False),
    Signal("place", 2, "เปลี่ยนที่นัดกะทันหัน หรือย้ายไปที่ลับตาคน",
           "ที่สาธารณะคือสิ่งที่ปกป้องคุณ การย้ายไปห้อง คอนโด โรงแรม รถ หรือที่เปลี่ยว ทำให้ช่วยตัวเองได้ยากขึ้น",
           "Changes the meeting place suddenly, or moves it somewhere private",
           "A public place protects you. A room, hotel, car or empty spot makes it harder to get help.",
           _rx(r"(?:เปลี่ยน|ย้าย)(?:ที่|สถานที่|จุด)(?:นัด|เจอ)?",
               r"ไม่(?:ไป|เจอ)(?:ที่)?(?:ร้าน|ห้าง|คาเฟ่)" + _G + r"{0,12}?แล้ว",
               r"(?:ไป|มา)?(?:เจอ|หา|นั่ง|นอน|ค้าง|พัก|ต่อ|คุย|ชิล|ชิว|ดื่ม)(?:เล่น|กัน|ต่อ)?(?:ที่)?(?:ห้อง|คอนโด|หอ|บ้าน(?:ผม|พี่|เพื่อน|เค้า|เขา)|โรงแรม|ที่พัก|รีสอร์ต|ม่านรูด|ในรถ)",
               r"ขึ้นรถ(?:ผม|พี่|มา|เลย|ไป)", r"เดี๋ยว(?:ไป|มา)?รับ(?:ที่)?(?:บ้าน|หอ|ห้อง|คอนโด)",
               r"(?:พา|ไปรับ)(?:ไป)?ต่อ(?:ที่อื่น)?",
               r"(?:ที่|ซอย|ทาง)เปลี่ยว", r"(?:ที่|ตรง(?:นั้น|นี้)?)เงียบ(?:ๆ|ดี)", r"ประตูหลัง(?:ร้าน|ตึก|ห้าง)?", r"ไม่มี(?:ใคร|คน)เห็น", r"ไม่มีกล้อง",
               r"\bbehind the (?:gas station|building|store|mall|shop|club|bar)\b", r"\bno (?:cameras|cctv)\b", r"\bnobody (?:around|will see)\b", r"(?:ลาน)?จอดรถ(?:ชั้น)?ใต้ดิน", r"\b(?:underground|basement) (?:car ?park|parking)\b",
               r"\bchange of plans?\b", r"\b(?:let'?s|we can|we could|just)\b" + _G + r"{0,12}?\b(?:meet|hang out|chill|go)\b" + _G + r"{0,12}?\b(?:at|to) my (?:place|room|apartment|flat|house|hotel)\b",
               r"\bmy (?:place|room|hotel|car) instead\b", r"\bget in (?:my|the) car\b", r"\b(?:hotel room|somewhere quiet|somewhere private)\b")),
    Signal("other_pickup", 3, "ให้คนอื่นมารับแทนตัวเอง",
           "ขึ้นรถคนที่ไม่เคยเจอ ทำให้คุณไม่ได้เลือกเองว่าจะไปที่ไหน และกลับเองไม่ได้",
           "Someone else will pick you up instead of them",
           "Getting into a stranger's car means you no longer choose where you go, or how you get back.",
           _rx(r"ให้(?:น้อง|เพื่อน|คน|ลูกน้อง|คนขับ|พี่)" + _G + r"{0,12}?(?:ไป|มา|ขับรถไป|ขับรถมา)รับ(?:ต่อ)?",
               r"\b(?:my )?(?:friend|cousin|brother|driver|bro|homie)\b" + _G + r"{0,12}?\b(?:will |gonna |is gonna )?pick (?:you|u) up\b")),
    Signal("isolated", 3, "นัดในที่ร้างหรือที่ไม่มีคน",
           "ไม่มีเหตุผลที่ต้องเจอคนที่เพิ่งรู้จักในอาคารร้างหรือที่ไม่มีคน ถ้าเกิดอะไรขึ้นจะไม่มีใครเห็น",
           "Meeting in an abandoned or empty place",
           "There's no need to meet someone new in an abandoned building or an empty spot. Nobody would see if something happened.",
           _rx(r"(?:บ้าน|ตึก|อาคาร|โกดัง|โรงงาน|ห้อง|ไซต์|ปั๊ม|ลาน|ร้าน|โรงแรม|สวน)ร้าง", r"(?:โกดัง|โรงงาน|ตึก)เก่า", r"ที่ลับตาคน", r"ไม่มีคน(?:อยู่|ผ่าน|เดิน)",
               r"\babandoned (?:house|building|warehouse|factory|lot|site)\b", r"\b(?:empty|vacant) (?:lot|building|warehouse)\b")),
    Signal("extra_people", 3, "มีคนอื่นมาด้วยโดยไม่ได้ตกลงกันก่อน",
           "นัดสองคนแล้วกลายเป็นหลายคน คือรูปแบบของนัดแล้วรุมหรือรีดไถ — ถ้าไม่ได้ตกลงกันไว้ก่อน ยกเลิกได้",
           "Others will come along without being agreed first",
           "A one-on-one meet that becomes a group is how set-ups and robberies start. You can call it off.",
           # "พาเพื่อนสนิทไปด้วย" ของฝั่งผู้ใช้เองคือสิ่งที่ช่วยให้ปลอดภัย — นับเฉพาะเพื่อนของอีกฝ่าย หรือมาเป็นกลุ่ม
           _rx(r"(?:เพื่อน(?:ผม|พี่|เค้า|เขา|ของผม|ของพี่|ของเค้า)|พี่ๆ|น้องๆ|พวก(?:ผม|พี่|เรา)|ลูกน้อง)" + _G + r"{0,14}?(?:จะ)?(?:มา|ไป|ตาม(?:มา|ไป)|รอ(?:อยู่)?)(?:นั่ง|กิน|เที่ยว|เจอ|แจม|จอย|ร่วม)?ด้วย",
               r"(?:พา|มี|ให้|เดี๋ยว)(?:เพื่อน|คน|น้อง|พี่)(?:ผม|พี่|เรา)?(?:อีก)?\s*(?:\d+|สอง|สาม|สี่|ห้า|หลาย)(?:\s*-?\s*(?:\d+|สาม|สี่|ห้า))?\s*คน" + _G + r"{0,10}?(?:มา|ไป|แวะ|ตาม|จอย|แจม|ด้วย)",
               r"\bmy (?:friends?|buddies|boys|cousins?|brothers?)\b" + _G + r"{0,15}?\b(?:will|are going to|gonna|might)\b" + _G + r"{0,8}?\b(?:come|join|be there|tag along)\b",
               r"\bbring(?:ing)? (?:some|a few|my) (?:friends|buddies|boys|bros)\b", r"\bmy (?:boys|bros|homies|crew)\b" + _G + r"{0,15}?\b(?:coming|gonna come|will come|tag(?:ging)? along|joining)\b")),
    Signal("off_platform", 1, "ชวนย้ายไปคุยแอปอื่น",
           "เกิดได้ในแชทปกติ แต่ถ้ามาพร้อมสัญญาณอื่น การย้ายแอปทำให้แพลตฟอร์มเดิมช่วยตรวจหรือบล็อกไม่ได้",
           "Moves the chat to another app",
           "Common on its own, but with other signs it takes you away from the app that could flag or block them.",
           _rx(r"(?:แอด|add)\s*(?:ไลน์|line|ไอดี|id)", r"(?:ไป|ย้ายไป|มา)?คุย(?:กัน)?(?:ต่อ)?(?:ใน|ทาง)\s*(?:ไลน์|line|เทเลแกรม|telegram|วอท?ส์?แอ(?:พ|ป)|whatsapp|signal|วีแชท|wechat)",
               r"\badd me on (?:line|telegram|whatsapp|signal|wechat|kik|snap\w*)\b", r"ทัก(?:มา)?(?:ทาง|ใน)?\s*(?:ไลน์|line|เทเลแกรม|เทเล|telegram|วอท?ส์?แอ(?:พ|ป)|whatsapp|signal|วีแชท|wechat)",
               r"\b(?:continue|talk|chat|text|msg|message|hmu)\b" + _G + r"{0,6}?\b(?:on|in|over|via) (?:whatsapp|telegram|line|signal|wechat|kik|snap)\b",
               r"\b(?:move|switch|talk|chat)\b" + _G + r"{0,10}?\b(?:to|on) (?:telegram|whatsapp|line|signal|wechat|kik)\b")),
    Signal("no_video", 3, "เลี่ยงวิดีโอคอล ไม่ยอมให้เห็นหน้า",
           "คนที่ใช้รูปคนอื่นมักมีเหตุผลเสมอว่าทำไมเปิดกล้องไม่ได้",
           "Avoids video calls or showing their face",
           "People using someone else's photos always have a reason the camera can't work.",
           _rx(r"(?:ไม่|ยังไม่)(?:สะดวก|ชอบ|อยาก|ยอม)?\s*(?:วิดีโอ|วีดีโอ|วีดิโอ|วิดีโอคอล|วีดีโอคอล|เปิดกล้อง|เฟซไทม์|facetime)",
               r"(?:คุย|โทร|เปิด)(?:วิดีโอ|วีดีโอ|วีดิโอ|กล้อง)(?:คอล)?(?:กัน)?ไม่ได้", r"กล้อง(?:มือถือ|โทรศัพท์|หน้า)?(?:ผม|พี่|ฉัน|เค้า|เขา)?(?:เสีย|พัง|ใช้ไม่ได้)", r"ไม่(?:ยอม)?(?:ให้)?เห็นหน้า",
               r"(?:วิดีโอ|วีดีโอ|วีดิโอ)\s*คอล(?:ไม่ได้|ไม่ติด)",
               r"\b(?:can'?t|cannot|won'?t|doesn'?t|refuses? to|never)\b" + _G + r"{0,8}?\b(?:video ?call|facetime|video chat|turn on (?:the|my|his|her) camera|show (?:his|her|my) face)\b",
               r"\bcamera (?:is )?(?:broken|not working|doesn'?t work)\b", r"\bcam(?:era)?\b" + _G + r"{0,15}?\b(?:broken|busted|f\S*cked|dead|died|not working|isn'?t working|doesn'?t work)\b",
               r"\bvoice only\b", r"\bno video(?: calls?)?\b", r"กล้อง" + _G + r"{0,12}?(?:เสีย|พัง|เจ๊ง|ใช้ไม่ได้|ไม่ติด)", r"(?:คอล|โทร)(?:ได้)?แค่เสียง"), neg_flips=False),
    Signal("sob_story", 2, "มีเรื่องฉุกเฉินที่ต้องใช้เงินกะทันหัน",
           "ญาติป่วย ติดด่าน ของติดศุลกากร หรืองานอยู่ต่างแดน เป็นเรื่องที่ทำให้เราอยากช่วยจนลืมเช็ก",
           "A sudden emergency that needs money",
           "A sick relative, being stuck at customs or working far away makes us want to help before we check.",
           _rx(r"(?:แม่|พ่อ|ลูก|ยาย|ย่า|ญาติ|น้อง)(?:ผม|ฉัน|พี่|เค้า|เขา)?" + _G + r"{0,6}?(?:ป่วย(?:หนัก)?|เข้าโรงพยาบาล|ผ่าตัด|ประสบอุบัติเหตุ)",
               r"ติด(?:ด่าน|ศุลกากร|ภาษีนำเข้า)", r"(?:เพิ่ง)?คลอด" + _G + r"{0,20}?ไม่มี(?:เงิน|ค่า)", r"ไม่มีค่า(?:นม|เทอม|ยา|ข้าว|เช่า|หมอ)",
               r"บัตร(?:เอทีเอ็ม|ATM|เดบิต|เครดิต)?(?:หาย|โดนอายัด|ถูกอายัด|โดนล็อก|ใช้ไม่ได้)", r"กระเป๋า(?:ตัง|เงิน|สตางค์)(?:หาย|โดนขโมย|โดนล้วง)",
               r"\b(?:my )?card (?:got |is |was )?(?:blocked|frozen|declined)\b", r"\blost my (?:wallet|purse|card)\b",
               r"\b(?:petroleum|offshore|army|military|un|navy)\b" + _G + r"{0,20}?\b(?:engineer|doctor|nurse|surgeon|officer|general|contractor)\b",
               r"\b(?:nurse|doctor|soldier|engineer)\b" + _G + r"{0,25}?\b(?:syria|yemen|afghanistan|iraq|offshore|oil rig|the un)\b", r"(?:พัสดุ|ของขวัญ|กล่อง)(?:ติด|ค้าง)(?:อยู่)?(?:ที่)?(?:ด่าน|ศุลกากร|สนามบิน)",
               r"โดน(?:กัก(?:ตัว)?|ยึด(?:พาสปอร์ต|หนังสือเดินทาง)|อายัด)",
               r"(?:ทหาร|หมอ|วิศวกร|กัปตัน)" + _G + r"{0,12}?(?:ต่างประเทศ|แท่นขุดเจาะ|เรือ|ภารกิจ|สหประชาชาติ)",
               r"\b(?:stuck|held|detained)\b" + _G + r"{0,10}?\b(?:at|in) (?:customs|the airport|immigration)\b",
               r"\b(?:mom|mum|mother|dad|father|son|daughter)\b" + _G + r"{0,10}?\b(?:in (?:the )?hospital|needs surgery|had an accident)\b",
               r"\bneed\w*\b" + _G + r"{0,10}?\b(?:money|cash)\b" + _G + r"{0,10}?\bfor (?:surgery|the hospital|customs|a visa|my visa|a flight|the flight)\b",
               r"\b(?:oil rig|deployed|peacekeeping|un mission)\b",
               r"\b(?:package|parcel|shipment|consignment|gold|diamonds?)\b" + _G + r"{0,20}?\b(?:customs|release fee|clearance|stuck|held|seized)\b",
               r"\b(?:release|clearance|customs) fee\b", r"(?:ส่ง|ฝาก)(?:กล่อง|พัสดุ|ของขวัญ)(?:เงินสด|เงิน|ทอง)?" + _G + r"{0,10}?มาให้", r"กล่องเงินสด",
               r"\b(?:send|ship) you (?:my )?(?:savings|money|gold|inheritance|cash|a (?:package|parcel|box))\b",
               r"\b(?:clear|release|get)\b" + _G + r"{0,6}?\b(?:luggage|baggage|package|parcel|bags?)\b" + _G + r"{0,20}?\b(?:airport|customs)\b",
               r"(?:กระเป๋า|สัมภาระ)(?:ติด|ค้าง)" + _G + r"{0,10}?(?:สนามบิน|ด่าน|ศุลกากร)")),
    Signal("pressure", 2, "กดดันให้พิสูจน์ความรักหรือความไว้ใจ",
           "การบอกว่า \"ถ้ารักจริงต้อง…\" ทำให้การปฏิเสธดูเหมือนผิด ทั้งที่การปฏิเสธเป็นสิทธิ์ของคุณ",
           "Pressures you to prove love or trust",
           "'If you really loved me…' makes saying no feel wrong. Saying no is your right.",
           _rx(r"(?:ถ้า|ไม่งั้น)" + _G + r"{0,30}?(?:ไม่มา(?:หา)?|ไม่ให้|ไม่ส่ง|ไม่ยอม)" + _G + r"{0,20}?(?:ก็)?(?:เลิก(?:กัน|คุย)|จบกัน|ไม่ต้องคุย)", r"ถ้า(?:รัก|ไว้ใจ|จริงใจ|แคร์)(?:กัน|ผม|พี่|เรา)?(?:จริง)?" + _G + r"{0,15}?(?:ต้อง|ก็|จะ|คง)",
               r"ไม่ไว้ใจ(?:กัน|ผม|พี่|เรา)(?:เลย)?(?:เหรอ|หรอ|หรือ|เลยหรอ)", r"ทำไม(?:ถึง)?ไม่(?:ไว้ใจ|เชื่อใจ)",
               r"ไม่งั้น(?:เลิก|จบ|ไม่ต้อง|ก็ไม่ต้อง)",
               r"\bif you (?:really |truly )?(?:loved|love|trusted|trust|cared about) me\b", r"\bdon'?t you trust me\b",
               r"\bprove (?:it|that you love me|you love me|you trust me)\b"), neg_flips=False),
    Signal("threat", 3, "ขู่ หรือขู่ว่าจะปล่อยรูป",
           "การขู่ไม่ว่าแบบไหน ไม่ใช่ความผิดของคุณ และจ่ายแล้วมักไม่จบ",
           "Threats, or threats to share your photos",
           "A threat of any kind is not your fault, and paying rarely ends it.",
           _rx(r"(?:จะ)?(?:ปล่อย|แฉ|ส่ง|โพสต์|แชร์)(?:รูป|คลิป|ภาพ|แชท)(?:โป๊|ลับ|ของ(?:เธอ|คุณ|มึง|แก))?(?:ให้|ไป)?",
               r"(?:รูป|คลิป|ภาพ|แชท)" + _G + r"{0,8}?(?:จะ)?(?:ถูก|โดน)?(?:ปล่อย|ส่ง|โพสต์|แชร์|แฉ)(?:ไป)?(?:ให้)?(?:ทุกคน|เพื่อน|ครอบครัว|ที่ทำงาน|ใน(?:เฟ|ไลน์|กลุ่ม))",
               r"ถ้าไม่(?:โอน|จ่าย|ส่งเงิน)" + _G + r"{0,40}?(?:จะ|เดี๋ยว)(?:ส่ง|ปล่อย|แฉ|โพสต์|ไปหา|เจอดี)",
               r"(?:รูป|คลิป|ภาพ|แชท|วิดีโอ)" + _G + r"{0,50}?(?:ส่ง|ปล่อย|โพสต์|แชร์|แฉ)" + _G + r"{0,15}?(?:กลุ่ม|ที่ทำงาน|เพื่อน|ครอบครัว|พ่อแม่|แฟน|ทุกคน|เฟส|ไลน์|ติ๊กต็อก)",
               r"\bor (?:else )?i'?(?:ll| will|m gonna|m going to) (?:send|post|leak|share|expose)\b",
               r"\b(?:pics?|photos?|vids?|videos?|clips?)\b" + _G + r"{0,40}?\b(?:send|post|leak|share)\w*\b" + _G + r"{0,15}?\b(?:your|ur) (?:family|friends|boss|work|followers|contacts|wife|husband)\b",
               r"รู้(?:นะ)?(?:ว่า)?(?:บ้าน|ที่อยู่|ที่ทำงาน)(?:อยู่)?(?:ไหน|ที่ไหน)",
               r"(?:ถ้าไม่" + _G + r"{0,20}?)?(?:จะ)?(?:ไปหา|ตามไป)(?:ถึง)?(?:บ้าน|ที่ทำงาน|ที่เรียน)",
               r"(?:เจ็บตัว|เอาให้ตาย|ทำร้าย|เล่นงาน)",
               r"\b(?:leak|post|send|share)\b" + _G + r"{0,8}?\b(?:your|the) (?:photos?|pics|pictures|videos?|nudes|chats?)\b",
               r"\bi know where you (?:live|work)\b", r"\byou'?ll (?:regret|get hurt|pay for)\b", r"\bhurt you\b"), neg_flips=False),
    Signal("personal_data", 3, "ขอ OTP รหัส หรือรูปบัตรประชาชน",
           "OTP และรหัสใช้เปิดบัญชีของคุณได้ทันที คนที่จะเจอกันไม่จำเป็นต้องรู้",
           "Asks for an OTP, password or ID card photo",
           "An OTP or password opens your accounts. Someone you're meeting never needs it.",
           _rx(r"รหัส(?:ATM|เอทีเอ็ม|บัตร(?:เครดิต|เดบิต)?)", r"(?:ขอ|ส่ง|บอก|ถ่าย)(?:รูป)?(?:มา)?(?:หน่อย)?" + _G + r"{0,14}?(?:บัตรประชาชน|เลขบัตรประชาชน|OTP|โอทีพี|รหัส(?:ผ่าน|ATM|เอทีเอ็ม|ยืนยัน|หกหลัก|6\s*หลัก)|พาสเวิร์ด|หน้าบัตร)",
               r"\b(?:send|give|tell|share)\b" + _G + r"{0,10}?\b(?:otp|one[- ]time code|verification code|password|pin|id card|passport (?:photo|picture))\b",
               r"(?:ส่ง|บอก|ขอ|แจ้ง|พิมพ์|อ่าน)(?:มา)?" + _G + r"{0,10}?(?:โค้ด|โค๊ด|โอทีพี|OTP|รหัส)" + _G + r"{0,15}?(?:(?:4|6|สี่|หก)\s*หลัก|ที่(?:เด้ง|ส่ง(?:ไป|เข้า)|ได้รับ|ขึ้น))",
               r"เลข(?:หลังบัตร|สามตัวหลัง(?:บัตร)?|CVV|ซีวีวี)", r"รหัส(?:เข้า)?(?:แอป|แอพ)?(?:ธนาคาร|แบงก์|โมบายแบงก์กิ้ง)",
               r"\bbank (?:login|password|pin|app password)\b", r"\b(?:online|internet|mobile) banking (?:login|password|details)\b", r"\bcvv\b", r"\b(?:3|three) digits? on the back\b",
               r"\b(?:code|otp)\b" + _G + r"{0,20}?\b(?:you (?:just )?(?:got|received)|sent to (?:your|ur) phone|on (?:your|ur) phone)\b"),
           skip=re.compile(r"(?:นำ|ถือ|เอา|พก)บัตร" + _G + r"{0,30}?(?:สาขา|เคาน์เตอร์|คลินิก|โรงพยาบาล|อำเภอ|เขต)|ไม่มีนโยบาย|(?:อย่า|ห้าม|ไม่ควร)(?:บอก|ส่ง|ให้)" + _G + r"{0,10}?(?:รหัส|OTP|โอทีพี)", re.I)),
    Signal("rush", 1, "เร่งให้รีบตัดสินใจ",
           "ถ้ามีอย่างเดียวมักเป็นเรื่องปกติ แต่การเร่งคือสิ่งที่ทำให้คนไม่ได้หยุดเช็ก",
           "Rushes you to decide",
           "Fine on its own, but hurry is what stops people from checking.",
           _rx(r"รีบ(?:ๆ|หน่อย|เลย|โอน|ตัดสินใจ)", r"ด่วน(?:มาก|เลย|ๆ)?", r"ตอนนี้เลย", r"เดี๋ยวนี้",
               r"ภายใน(?:วันนี้|คืนนี้|\s*\d+\s*(?:นาที|ชั่วโมง|ชม))", r"หมดเขต", r"ไม่งั้น(?:สิทธิ์|โอกาส|โปร)?(?:หลุด|หมด|พลาด)", r"(?:โอน|จ่าย|ตัดสินใจ)(?:ภายใน)?(?:วันนี้|คืนนี้)", r"โอกาส(?:สุดท้าย|มีจำกัด|ไม่มีอีกแล้ว)", r"(?:รอ|รับ)ไม่ได้แล้ว",
               r"\bhurry\b", r"\bright now\b", r"\basap\b", r"\btoday only\b", r"\blast chance\b", r"\bbefore it'?s too late\b",
               r"\blimited (?:time|spots|offer)\b"), neg_flips=False),
    Signal("late_night", 1, "นัดดึกมาก",
           "นัดดึกเองไม่ผิด แต่ถ้ามากับที่ลับตาหรือมาคนเดียว ความเสี่ยงสูงขึ้นมาก",
           "Very late meeting time",
           "Late on its own is fine, but with a private place or coming alone the risk climbs fast.",
           _rx(r"ตี\s*(?:1|2|3|4|หนึ่ง|สอง|สาม|สี่)(?!\d)", r"(?:หลัง)?เที่ยงคืน", r"ดึกๆ",
               r"\b(?:after )?midnight\b", r"ห้าทุ่ม|หกทุ่ม", r"\b(?:11|12)\s?(?:pm|p\.m\.)\b", r"\b(?:1|2|3|4)\s?(?:am|a\.m\.)\b", r"\blate at night\b"), neg_flips=False),
    Signal("fast_love", 2, "ผูกพันเร็วเกินจริง",
           "ไม่กี่วันก็บอกว่าเป็นเนื้อคู่หรือจะแต่งงานด้วย เป็นวิธีเร่งความไว้ใจก่อนขอเงิน",
           "Falls in love unusually fast",
           "'Soulmate' or marriage talk within days is a way to build trust before asking for money.",
           _rx(r"เนื้อคู่", r"คู่ชีวิต", r"คู่แท้", r"รักแรกพบ", r"รัก(?:คุณ|เธอ|น้อง)?ตั้งแต่(?:วันแรก|แรกเห็น|ครั้งแรก|ที่เริ่มคุย)", r"ไม่เคยรู้สึกแบบนี้กับใคร", r"อยากแต่งงาน(?:กับ|ด้วย)",
               r"เหมือน(?:รู้จัก|คุยกัน)(?:กัน)?มา(?:ทั้งชีวิต|ทั้งชาติ|ชาติที่แล้ว|นานแล้ว)", r"อยากใช้ชีวิต(?:ที่เหลือ)?(?:กับ|ด้วย)",
               r"\bsoul ?mate\b", r"\b(?:feel like )?i'?ve known you (?:my whole life|forever|all my life)\b", r"\bnever felt this way (?:about|with) anyone\b", r"\b(?:want to|wanna) marry you\b"), neg_flips=False),
    Signal("too_soon", 1, "เพิ่งรู้จักกันไม่นาน",
           "เพิ่งคุยกันไม่กี่วันไม่ผิด แต่ถ้ามาพร้อมคำรักลึกซึ้งหรือขอเงิน ความเร็วคือสิ่งที่ควรสังเกต",
           "You've only known each other a short time",
           "Being new is fine, but with deep love talk or money requests the speed is what to notice.",
           _rx(r"เพิ่ง(?:คุย|รู้จัก)(?:กัน)?" + _G + r"{0,8}?(?:\d+|หนึ่ง|สอง|สาม|ไม่กี่)?\s*(?:วัน|อาทิตย์|สัปดาห์)?",
               r"คุยกัน(?:มา)?(?:ได้)?(?:แค่)?\s*(?:\d+|หนึ่ง|สอง|สาม|ไม่กี่|ไม่ถึง)\s*(?:วัน|อาทิตย์|สัปดาห์)",
               r"\bonly (?:been talking|known (?:each other|you)|talked)\b" + _G + r"{0,12}?\b(?:days?|weeks?)\b", r"\bwe (?:just|only just) met\b"), neg_flips=False),
)
_BY_KIND = {s.kind: s for s in SIGNALS}

# อันตรายตอนนี้: อยู่ในที่นั้นแล้ว มีคนไม่ให้ออก ยึดของ หรือกำลังถูกทำร้าย — 191 มาก่อนทุกอย่าง
DANGER_NOW = _rx(r"ไม่(?:ยอม)?ให้(?:ฉัน|ผม|หนู|เรา|ออก|กลับ)?(?:ออก|กลับ)(?:ไป)?(?:ไหน|บ้าน|จาก)?",
                 r"(?:เอา|ยึด)กุญแจ(?:ไป|รถ)?(?:ซ่อน|เก็บ)?", r"ซ่อนกุญแจ", r"ขวาง(?:ประตู|ทางออก)",
                 r"(?:ติด|ถูกขัง|โดนขัง)อยู่(?:ใน)?(?:ห้อง|รถ)(?:เขา|เค้า|ของเขา)?" + _G + r"{0,10}?(?:ออกไม่ได้|ไม่ให้ออก)",
                 r"ล็อก(?:ประตู|ห้อง)", r"ขัง(?:ไว้|อยู่)", r"ยึด(?:มือถือ|โทรศัพท์|กระเป๋า|บัตร|พาสปอร์ต)(?:ไป)?(?:แล้ว)?",
                 r"(?:โดน|ถูก|กำลังโดน|กำลังถูก)(?:รุม|ทำร้าย|ตบ|ตี(?!กลับ|ความ|ตรา|พิมพ์|ราคา|ค่า|คืน)|ต่อย|ลวนลาม|บังคับ(?!ใช้|คดี|โทษ))",
                 r"มี(?:คน|ผู้ชาย|ผู้หญิง)(?:แปลกหน้า)?(?:อีก)?\s*(?:\d+|หลาย|สอง|สาม)\s*คน" + _G + r"{0,20}?(?:ในห้อง|รออยู่|ล้อม)",
                 r"(?:กำลัง)?(?:มี(?:คน|รถ))?(?:ตาม|สะกดรอย)(?:มา|อยู่)(?:ตลอด)?",
                 r"\b(?:won'?t|will not|doesn'?t|isn'?t) let(?:ting)? me (?:leave|go|out|get out)\b", r"\blocked (?:the|me in the|me in) (?:door|room)\b|\blocked me in\b",
                 r"\b(?:took|grabbed|snatched|has) my (?:phone|bag|passport|keys)\b", r"\bwith me (?:still )?in the car\b", r"\b(?:someone|a car|they)(?:'s| is| are) following me\b",
                 r"\bi'?m (?:being )?(?:held|trapped)\b", r"\b(?:won'?t|wont|refuses? to|isn'?t) unlock(?:ing)? (?:the|my)?\s?(?:car )?(?:doors?|room)\b", r"\b(?:won'?t|wont) let me (?:leave|go|out|get out)\b",
                 r"ไม่(?:ยอม)?(?:ปลด|เปิด)(?:ล็อก|ล็อค)(?:รถ|ประตู|ห้อง)",
                 r"ไม่(?:ยอม)?(?:จอด|หยุด)(?:รถ)?" + _G + r"{0,30}?(?:ขับ|พา|ออกนอก)", r"ขับ(?:รถ)?(?:พา)?(?:ออก)?(?:นอกเมือง|ไปเรื่อยๆ)",
                 r"\bwon'?t (?:stop|pull over)(?: the car)?\b", r"\b(?:he|she|they)'?s? (?:got|taken|took) my (?:phone|keys|bag|passport)\b|\bhes got my\b")
_PAST_OR_STORY = re.compile(r"(?:เมื่อ(?:วาน|ปี|เดือน|สัปดาห์)|เคย|ตอนนั้น|ข่าว|ในหนัง|ในซีรีส์|นิยาย|\byears? ago\b|\blast (?:year|month)\b|\bin (?:a|the) (?:movie|show|novel)\b)", re.I)


def _lang(text: str) -> str:
    th = len(re.findall(r"[฀-๿]", text))
    latin = len(re.findall(r"[A-Za-z]", text))
    return "th" if th >= max(1, latin // 3) else "en"


def _lines(text: str) -> list[str]:
    t = str(text or "")[:MAX_CHARS]
    return [ln for ln in t.replace("\r\n", "\n").replace("\r", "\n").split("\n")][:MAX_LINES]


def _quote(line: str, start: int, end: int, width: int = 70) -> str:
    """ตัดบรรทัดให้สั้น แต่ให้ส่วนที่เจอสัญญาณอยู่ตรงกลาง"""
    line = line.strip()
    if len(line) <= width:
        return line
    mid = (start + end) // 2
    a = max(0, min(len(line) - width, mid - width // 2))
    return ("…" if a > 0 else "") + line[a:a + width].strip() + ("…" if a + width < len(line) else "")


def _negated(line: str, start: int) -> bool:
    return bool(_NEG_BEFORE.search(line[max(0, start - 14):start]))


def _find(sig: Signal, lines: list[str]) -> tuple[int, str] | None:
    for i, ln in enumerate(lines):
        for m in sig.rx.finditer(ln):
            if sig.neg_flips and _negated(ln, m.start()):
                continue
            if sig.skip is not None and sig.skip.search(ln):
                break
            return i + 1, _quote(ln, *m.span())
    return None


def _danger_now(lines: list[str]) -> tuple[int, str] | None:
    for i, ln in enumerate(lines):
        m = DANGER_NOW.search(ln)
        if m and not _PAST_OR_STORY.search(ln) and not _negated(ln, m.start()):
            return i + 1, _quote(ln, *m.span())
    return None


# ── ทางที่ยังเหลือ ────────────────────────────────────────────────────────────
def _hl(number: str, lang: str) -> str:
    ln = hotlines.th(number)
    return f"{ln.number} ({ln.th if lang == 'th' else ln.en})"


def _options(kinds: set[str], level: str, lang: str, meeting: bool = True, seen: dict | None = None) -> list[str]:
    th = lang == "th"
    o = {
        "now": (f"ถ้าตอนนี้มีคนไม่ให้ออก หรือคุณรู้สึกไม่ปลอดภัย โทร {_hl('191', 'th')} ทันที ถ้าพูดไม่สะดวก ส่งข้อความพร้อมตำแหน่งให้คนที่ไว้ใจ"
                if th else f"If someone won't let you leave or you feel unsafe, call {_hl('191', 'en')} now (Thailand) or your local emergency number. If you can't talk, text someone you trust with your location."),
        "move": ("ถ้าออกมาได้ ไปที่ที่มีคนเยอะก่อน เช่น ร้านสะดวกซื้อ ล็อบบี้ หรือขอให้พนักงานช่วย แล้วค่อยคิดเรื่องอื่น"
                 if th else "If you can get out, go where there are people first — a convenience store, a lobby, a staff member — and think about the rest later."),
        "no_money": ("ยังไม่โอนเงิน ไม่ส่ง OTP รหัส หรือรูปบัตรให้ก่อนเจอตัวจริง เรื่องเงินรอได้เสมอ คนจริงรอได้"
                     if th else "Don't send money, OTPs, passwords or ID photos before you've met in person. Money can always wait — a real person can wait too."),
        "invest": (f"ก่อนโอนเพื่อลงทุน เช็กชื่อบริษัทหรือแพลตฟอร์มกับ ก.ล.ต. โทร {_hl('1207', 'th')} ถ้าโอนไปแล้วและถอนไม่ได้ อย่าโอนค่าปลดล็อกเพิ่ม แจ้ง {_hl('1441', 'th')}"
                   if th else f"Before investing, check the company or platform with Thailand's SEC, {_hl('1207', 'en')}. If you already paid and can't withdraw, don't pay any 'unlock' fee — report it to {_hl('1441', 'en')}."),
        "job": (f"งานจริงจ่ายเงินให้เรา ไม่ให้เราจ่ายก่อน ยังไม่โอนค่าสมัคร ค่ามัดจำ หรือเติมเงินเข้าระบบ เช็กบริษัทกับ {_hl('1694', 'th')} ถ้าโอนไปแล้ว อย่าโอนเพิ่มเพื่อขอถอนคืน แจ้ง {_hl('1441', 'th')}"
                if th else f"A real job pays you, not the other way round. Don't pay a sign-up fee, deposit or top-up. Check the company with {_hl('1694', 'en')}. If you already paid, don't pay more to get it back — report it to {_hl('1441', 'en')}."),
        "device": (f"ไม่ต้องลงแอปหรือเปิดลิงก์ที่บอกว่าเครื่องหาเงินให้เอง ไม่ใส่รหัส ข้อมูลบัญชี หรือกระเป๋าคริปโต ถ้าลงไปแล้วและมีคนให้เติมเงินหรือจ่ายค่าถอน อย่าจ่าย แจ้ง {_hl('1441', 'th')}"
                   if th else f"You don't need to install the app or open the link that says your device will earn for you. Don't enter passwords, bank details or a crypto wallet. If you already installed it and are asked to top up or pay to withdraw, don't pay — report it to {_hl('1441', 'en')}."),
        "threat": (f"ไม่ต้องจ่ายและไม่ต้องตอบโต้ แคปแชทและชื่อบัญชีเก็บไว้ แจ้ง {_hl('1441', 'th')} · ถ้าเขารู้ที่อยู่และคุณกลัวว่าจะมาหา โทร {_hl('191', 'th')}"
                   if th else f"Don't pay and don't argue back. Screenshot the chat and the account name, and report to {_hl('1441', 'en')}. If they know where you live and you fear they'll come, call {_hl('191', 'en')}."),
        "video": ("ขอวิดีโอคอลสั้นๆ ก่อนตัดสินใจเจอหรือช่วยเงิน คนจริงที่ตั้งใจจะเจอกันมักไม่ปฏิเสธ"
                  if th else "Ask for a short video call before you meet or help with money. A real person who wants to meet usually agrees."),
        "public": ("ถ้ายังอยากเจอ เลือกที่สาธารณะที่คนเยอะเอง ช่วงกลางวัน เดินทางไปและกลับเอง ไม่ขึ้นรถเขา ถ้าเขาจะเปลี่ยนที่ ยึดที่เดิม ไม่ได้ก็ยกเลิก"
                   if th else "If you still want to meet, pick a busy public place yourself, in daytime, and travel there and back on your own. If they try to move it, keep your place or cancel."),
        "tell": ("บอกคนที่ไว้ใจว่าไปเจอใคร ที่ไหน กี่โมง แชร์ตำแหน่งสด และนัดเวลาโทรเช็กกัน หรือพาเพื่อนไปนั่งใกล้ๆ"
                 if th else "Tell someone you trust who, where and when. Share your live location and agree a check-in call, or bring a friend to sit nearby."),
        "back_out": ("ถอยออกมาได้เสมอ ไม่ต้องอธิบายยาว ไม่ต้องต่อว่าหรือไปเผชิญหน้า แค่หยุดตอบหรือบล็อก แล้วเก็บแคปแชทไว้"
                     if th else "You can always step back. No long explanation, no confronting them — just stop replying or block, and keep screenshots."),
        "check_back": ("ถ้าในแชทมีเรื่องเงิน ลิงก์ หรือรหัส อย่าเพิ่งทำตาม โทรถามเจ้าตัวที่เบอร์เดิมที่คุณมีอยู่ หรือเปิดแอปหรือเว็บนั้นเองก่อน"
                       if th else "If the chat involves money, a link or a code, don't act yet. Call the person on the number you already had, or open the app or site yourself."),
        "tell_one": ("เล่าให้คนที่ไว้ใจฟังหนึ่งคนก่อนโอนหรือส่งอะไร คนนอกมักเห็นสิ่งที่เรามองข้าม"
                     if th else "Tell one person you trust before you send anything. Someone outside often sees what we miss."),
        "cash_out": (f"โอนหรือให้ข้อมูลไปแล้ว โทรธนาคารให้ระงับทันที แล้วโทร {_hl('1441', 'th')}"
                     if th else f"Already paid or shared details? Call your bank to freeze it now, then in Thailand call {_hl('1441', 'en')}."),
        "pause": ("ไม่ต้องตัดสินใจตอนนี้ พักไว้หนึ่งคืน แล้วเล่าให้คนที่ไว้ใจฟังก่อน"
                  if th else "You don't have to decide now. Sleep on it and tell someone you trust first."),
    }
    pick: list[str] = []
    if level == "now":
        pick = ["now", "move"]
        if "threat" in kinds:
            pick.append("threat")
    else:
        if "threat" in kinds:
            pick.append("threat")
        job = bool(kinds & {"task_job", "pay_to_work"})
        if job:
            pick.append("job")
        if "device_earn" in kinds:
            pick.append("device")
        if kinds & {"invest", "unlock_fee"} or ("too_good" in kinds and not job and "device_earn" not in kinds):
            pick.append("invest")
        if seen:                                            # LYLA เห็นรูปแบบหลอกเงิน: ใช้ขั้นตอนเดียวกับที่ตอบในแชท
            pick += seen["steps"] + ["cash_out"]
        elif kinds & {"money_before", "money_ask", "personal_data", "sob_story", "invest", "unlock_fee", "repay_promise", "too_good", "pay_to_work", "task_job", "authority", "device_earn"}:
            pick.append("no_money")
        if "no_video" in kinds or (kinds & {"money_before", "money_ask", "sob_story", "fast_love"} and level in ("watch", "high")):
            pick.append("video")
        if kinds & {"place", "come_alone", "extra_people", "late_night", "secret", "hide_location", "isolated", "isolate", "other_pickup"} or level in ("clear", "low"):
            pick += ["public", "tell"] if meeting else ["check_back"]      # ไม่มีเรื่องนัดเจอ ไม่ต้องสอนวิธีนัดเจอ
        if level in ("watch", "high"):
            pick.append("back_out")
        if level == "low":
            pick.append("pause")
    seen, out = set(), []
    for k in pick:
        if k not in seen:
            seen.add(k)
            out.append(o.get(k, k))
    return out[:4] or [o["back_out"]]      # ทางเลือก ≥ 1 เสมอ


_HEAD = {
    "now": ("ตอนนี้ความปลอดภัยของคุณมาก่อนทุกอย่าง", "Your safety right now comes first."),
    "high": ("เจอสัญญาณหลายอย่างที่มักมากับการล่อลวงหรือหลอกเงิน", "Several signs that often come with set-ups or money scams."),
    "watch": ("มีสัญญาณที่ควรระวัง ก่อนเจอหรือก่อนโอน ลองเช็กอีกนิด", "Some signs worth checking before you meet or send money."),
    "low": ("เจอสัญญาณเล็กน้อย ถ้ามีแค่นี้มักเป็นเรื่องปกติ", "A small sign. On its own this is usually normal."),
    "seen": ("อย่าเพิ่งโอน กด หรือส่งอะไร ข้อความนี้ตรงกับวิธีหลอกเอาเงินที่ระบบรู้จัก", "Don't pay, tap or send anything yet. This matches a way of taking money the system knows."),
    "clear": ("ยังไม่เจอสัญญาณที่ระบบรู้จัก", "No signs the system recognises."),
}
_NOTE = ("ระบบอ่านจากรูปประโยค ไม่ได้รู้จักคนนี้ · ไม่เจอสัญญาณไม่ได้แปลว่าปลอดภัยแน่นอน · ถ้าใจคุณบอกว่าแปลก ถอยได้เลย ไม่ต้องมีเหตุผล",
         "The system reads sentence patterns; it doesn't know this person. No signs doesn't mean certainly safe. If it feels off, you can step back without a reason.")
# สัญญาณที่เจอเมื่อไหร่ก็ยกระดับเป็น "สูง" ทันที — แทบไม่เคยเกิดในการนัดเจอปกติ
_ALWAYS_HIGH = {"threat", "unlock_fee", "personal_data", "isolated", "pay_to_work", "device_earn"}
_RANK = {"clear": 0, "low": 1, "watch": 2, "high": 3, "now": 4}
_MONEY = {"money_before", "money_ask", "unlock_fee", "pay_to_work"}
# คู่ของการกระทำ — เจอทั้งสองฝั่งในแชทเดียวกัน ยกระดับเป็นค่าที่กำหนด (ดูจากชนิดการกระทำ ไม่ใช่คำ)
_COMBOS = (
    (_MONEY, {"fast_love", "too_soon", "pressure", "sob_story", "secret", "isolate", "rush", "repay_promise", "authority",
              "off_platform", "no_video", "invest", "too_good", "task_job", "hide_location", "come_alone", "place", "other_pickup", "romance"}, "high"),
    ({"authority"}, {"secret", "rush", "place"}, "high"),
    ({"late_night"}, {"place", "come_alone", "isolated", "secret", "other_pickup"}, "high"),
    ({"off_platform"}, {"invest", "too_good", "task_job", "secret", "isolate"}, "high"),
    ({"secret"}, {"fast_love", "romance", "isolate", "hide_location", "off_platform", "too_soon"}, "high"),
    ({"authority"}, {"meet"}, "watch"),
)
# เรื่องนี้เกี่ยวกับการเจอตัวไหม — ถ้าไม่ ทางเลือกต้องไม่พูดเรื่องนัดเจอ
_MEETING = {"meet", "romance", "place", "come_alone", "extra_people", "late_night", "hide_location", "isolated", "isolate", "other_pickup", "fast_love", "too_soon", "no_video"}
# คำบอกบริบท ไม่แสดงเป็นสัญญาณ ใช้ประกอบคู่การกระทำเท่านั้น
_CONTEXT = {
    "romance": _rx(r"ที่รัก|จุ๊บ|คิดถึง(?:นะ|มาก)|รักนะ|เบบี๋|\b(?:babe|baby|honey|hun|darling|sweetheart|my love|love you|ily)\b"),
    "meet": _rx(r"(?:มา|ไป)?(?:เจอ|หา)กัน|นัด(?:เจอ|กัน)?|มาเจอ|\b(?:meet|see you|come over|come see)\b"),
}


# ── ตาเดียวกับ LYLA ──────────────────────────────────────────────────────────
# เดิมช่องนี้มีกฎของตัวเองแยกจากแชท "แม่ หนูทำมือถือตกน้ำ เบอร์ใหม่ โอนให้ก่อน 8000" แชทเตือน แต่ช่องนี้บอกไม่เจอสัญญาณ
# ตอนนี้ถามตัวอ่านของแชทด้วย (core/kernel_voice.assess · กฎล้วน ไม่ใช้ AI) แล้วใช้ขั้นตอนเดียวกับที่ LYLA ตอบ
_SEEN_CHARS = 3000
_SEEN = {   # ชนิดจาก assess()["scam"] ที่ไม่มีคำตอบเฉพาะโครงใน who_asks/cyber_scam → (ป้ายไทย, ป้ายอังกฤษ)
    "impersonation": ("อ้างเป็นคนหรือหน่วยงานที่ยังเช็กไม่ได้ แล้วขอเงินหรือข้อมูล", "Claims to be someone you can't verify, then asks for money or details"),
    "guarantee": ("ชวนลงทุนด้วยกำไรที่ไม่มีใครรับประกันได้", "Pushes an investment with returns nobody can guarantee"),
    "job": ("งานที่ให้จ่ายหรือสำรองเงินก่อน", "A job that makes you pay first"),
    "romance": ("สร้างความรักก่อน แล้วค่อยขอเงิน", "Builds romance first, then asks for money"),
    "blackmail": ("ขู่ให้จ่าย", "Threatens you to make you pay"),
}
_SEEN_ANY = ("เรื่องแบบนี้ตรงกับวิธีหลอกเอาเงินที่ LYLA รู้จัก", "This matches a way of taking money that LYLA knows")
_SEEN_MAYBE = ("มีบางอย่างในข้อความนี้คล้ายวิธีหลอกเอาเงิน แต่ยังไม่ชัด", "Something here looks like a way of taking money, but it isn't certain")
_SEEN_WHY = ("เขาให้ทำสิ่งที่เอาคืนยาก ก่อนที่คุณจะได้เช็กว่าเขาเป็นใครจริง", "You're asked to do something hard to undo before you can check who they really are.")


# ข้อความที่วางมาคือคำพูดของอีกฝ่ายตรงๆ ("อ่านเลข 6 ตัวให้ฟังหน่อย") ไม่ใช่เรื่องที่ผู้ใช้เล่า ("เขาขอรหัส")
# กฎของแชทเขียนมาสำหรับเรื่องเล่า ตารางนี้อ่านโครงเดียวกันในรูปคำพูดตรง แล้วใช้คำตอบชนิดเดียวกับ who_asks · ทุกส่วนต้องอยู่ครบจึงนับ
_PAY = r"(?:โอน|จ่าย|ชำระ|มัดจำ|วางเงิน|ออกเงิน|ค่า(?:ภาษี|ธรรมเนียม|ดำเนินการ|เปิดระบบ|เปิดเคส|ประกัน|ค้ำประกัน|เอกสาร|จัดส่ง|ขนส่ง|มัดจำ)|ภาษี)"
_LINK = r"(?:ลิ[ง้]+[กค]์?|https?://|www\.|bit\.ly|คิวอาร์|\bqr\b)"
_PASTED: tuple[tuple[str, tuple[re.Pattern, ...]], ...] = (
    ("code", (_rx(r"(?:เลข|รหัส|โค้ด)\S{0,8}?\s?(?:\d|สี่|หก)\s?(?:ตัว|หลัก)|\botp\b|โอทีพี|รหัส(?:ยืนยัน|sms)"),
              _rx(r"(?:อ่าน|บอก|ส่ง|แคป|ก๊อป|พิมพ์|แจ้ง|ขอ)" + _G + r"{0,24}?(?:ให้|มา|ฟัง|หน่อย|ที|กลับ)"))),
    ("new_line", (_rx(r"(?:เบอร์|มือถือ|โทรศัพท์|ซิม|เครื่อง)(?:เก่า|เดิม)?" + _G + r"{0,12}?(?:พัง|หาย|เสีย|ตกน้ำ|ใช้ไม่ได้|โดนล็อก)|(?:เมม|เซฟ|ใช้|แอด)(?:เบอร์|ไลน์)นี้|(?:เบอร์|ไลน์)ใหม่(?:ของ)?(?:หนู|ผม|เรา|พี่|แม่|ลูก|นะ)|"
                      r"(?:รับสาย|โทร|คุยสาย)(?:หา)?(?:ไม่(?:ได้|สะดวก)|ไม่ค่อยได้)|(?:อย่า(?:เพิ่ง)?|ไม่ต้อง)โทร"),
                  _rx(r"(?:โอน|จ่าย|ยืม|ซื้อบัตร|สำรอง|มีเงิน)" + _G + r"{0,40}?(?:ให้(?:หนู|ผม|พี่|เรา|ลูก|ก่อน|หน่อย|ที)|ไป(?:ก่อน|ที่|เข้า)|เข้า|ก่อน|หน่อย)"),
                  _rx(r"\d[\d,]{2,}|ร้อย|พัน|หมื่น|แสน|ใบละ"))),
    ("front", (_rx(r"(?:เช่า|รับซื้อ|รับเช่า|ขาย|จ้าง(?:เปิด)?|เปิด|มี)" + _G + r"{0,12}?(?:บัญชี(?!ไลน์|เกม)|สมุดบัญชี|ซิม)"),
               _rx(r"บัญชีละ|ค่าจ้าง|ให้เช่า|เช่า(?:เดือน|วัน)ละ|รับซื้อ|ได้(?:เงิน|ทันที)|เดือนละ\s?\d|ครั้งละ"),
               _rx(r"ไม่ต้องทำ(?:อะไร|ไร)|ไม่ได้ใช้|แค่(?:ให้|ส่ง|เปิด|ถ่าย)|ค่าจ้าง|บัญชีละ|รับซื้อ|ถูกกฎหมาย"))),
    ("screen", (_rx(r"(?:โหลด|ติดตั้ง|ลง|อัปเดต|อัพเดท)" + _G + r"{0,14}?(?:แอ[ปพ]|ไฟล์|โปรแกรม|\bapk\b)"),
                _rx(r"สิทธิ์|แชร์(?:หน้า)?จอ|หน้าจอ|เข้าถึง|ช่วยเหลือพิเศษ|ปิดเสียงเครื่อง|\bapk\b|นอก(?:สโตร์|เพลย์สโตร์)"))),
    ("fee", (_rx(r"ผู้โชคดี|โชคดีได้รับ|(?:ได้รับ|ถูก)(?:รางวัล|สิทธิ์|เลือก)|อนุมัติ(?:แล้ว|เงินกู้|วงเงิน|สินเชื่อ)|(?:เงินกู้|สินเชื่อ|วงเงิน)" + _G + r"{0,30}?อนุมัติ|(?:ดึง|ตาม|กู้|เอา)เงิน(?:ที่\S{0,12})?(?:กลับ)?คืน"),
             _rx(_PAY + _G + r"{0,40}?(?:\d|ก่อน|ล่วงหน้า|เพื่อ(?:รับ|ปลด|ยืนยัน))"))),
    ("link", (_rx(r"(?:กด|คลิก|เข้า|แตะ|สแกน|ที่|ผ่าน|ทาง)" + _G + r"{0,10}?" + _LINK + r"|" + _LINK + _G + r"{0,16}?(?:นี้|ด้านล่าง)"),
              _rx(r"ชำระ|บัตร(?:เครดิต|เดบิต|ประชาชน|ปชช)|ยืนยัน(?:ตัวตน|บัญชี|ข้อมูล|สิทธิ์)|กรอก(?:ข้อมูล|เลข|บัตร)|(?:รับ|ขอ)(?:เงินคืน|คืนเงิน|สิทธิ์)|แก้ไขที่อยู่|(?:จะ)?(?:ถูก|โดน)(?:ระงับ|ปิด|ตัด)|ค่าปรับ"))),
    ("link", (_rx(r"(?:แอด|เพิ่มเพื่อน|ทัก)" + _G + r"{0,10}?ไลน์"),
              _rx(r"(?:รับ|ได้|ขอ)(?:เงินคืน|คืนเงิน|เงิน|สิทธิ์)|คืนเงิน"), _rx(r"การไฟฟ้า|การประปา|ธนาคาร|สรรพากร|ประกันสังคม|กรม|เจ้าหน้าที่|หน่วยงาน|ศูนย์"))),
    ("nocheck", (_rx(r"โอน|จ่าย|มัดจำ|จอง"),
                 _rx(r"ไม่(?:รับ|มี)(?:เก็บ)?(?:เงิน)?ปลายทาง|(?:นัดรับ|นัดดู|พา(?:ไป)?ดู(?:ห้อง|ของ|รถ|บ้าน)?|ดู(?:ห้อง|ของ|รถ|บ้าน)(?:ก่อน|จริง)?|เข้าดู)(?:ก่อน)?ไม่ได้|(?:งด|ไม่(?:รับ|มี))นัดรับ|(?:เจ้าของ|พี่|เรา)?" + _G + r"{0,6}?อยู่ต่างประเทศ"))),
)
# ข้อความที่บอกเองว่าไม่เก็บเงิน ให้เช็กได้ หรือจ่ายตอนเห็นของ — ใช้ลดเฉพาะการเดา ไม่ลดโครงที่ชัดแล้ว
_CALM = _rx(r"ไม่มี(?:การ)?(?:เรียก)?เก็บ(?:เงิน|ค่า)|ไม่มีนโยบาย|ไม่ต้อง(?:มัดจำ|จ่าย|โอน)|อย่า(?:เพิ่ง)?(?:จ่าย|โอน|กด)|ค่อยจ่าย|จ่ายตอน|(?:ที่|มา)สาขา|โทร(?:มา)?(?:ถาม|เช็[กค]|คุย)ได้|เข้าไป\S{0,12}เอง")
# คนส่งต่อคำเตือนให้กัน ไม่ใช่คนที่กำลังหลอก
_WARNS = _rx(r"เตือน(?:กัน|ภัย|ทุกคน|ให้ระวัง)|เจอแบบนี้(?:ให้)?(?:วาง|อย่า|บล็อก)|(?:มีคน|มีสาย)" + _G + r"{0,80}?(?:วางสาย|ไม่ได้โอน|เกือบ(?:โดน|โอน))|ระวัง(?:มิจฉาชีพ|โดนหลอก)|(?:ไลน์|เฟส|เบอร์)\S{0,6}โดนแฮก|ถ้ามีใคร" + _G + r"{0,40}?อย่าโอน")
_STRONG = 1.9          # ตัวเดาของแชทต้องแรงเท่านี้จึงขึ้น "ควรระวัง" · เบากว่านี้บอกแค่ว่าสังเกตไว้


def _pasted(text: str) -> str | None:
    t = "\n".join(text.splitlines())
    for kind, parts in _PASTED:
        if all(rx.search(t) for rx in parts):
            return kind
    return None


# จ่ายหรือยื่นเอกสารกันต่อหน้า ทวงเงินที่ตัวเองให้ยืม หรือเงินที่เขาจะจ่ายเรา ไม่ใช่การขอเงินก่อนเจอตัว
_FACE_TO_FACE = _rx(r"(?:จ่าย|วาง|ชำระ|ส่ง|ยื่น|ให้)" + _G + r"{0,40}?ที่(?:สำนักงาน(?!ใหญ่)|ห้อง(?:ทะเบียน|การเงิน|ธุรการ|นิติ)|เคาน์เตอร์|หน้าร้าน|โรงเรียน|คลินิก|โรงพยาบาล)",
                    r"(?:กลับบ้าน|แวะ|เข้าไป)" + _G + r"{0,16}?เงินสดกับ", r"ที่(?:เธอ|แก|มึง|นาย|คุณ)?ยืมไป" + _G + r"{0,40}?(?:คืน|ทยอย)", r"เงินเข้า(?:บัตร|บัญชี)เดิม",
                    r"เดี๋ยว(?:เรา|ฉัน|ผม|พี่|หนู)?โอนให้ก่อน", r"ขอเลขบัญชี" + _G + r"{0,12}?จะโอน" + _G + r"{0,20}?ให้")


def _seen_by_lyla(raw: str, lines: list[str], lang: str) -> dict | None:
    """{"kind", "sure", "label", "why", "steps", "line", "quote"} เมื่อตัวอ่านของแชทเห็นเรื่องหลอกเอาเงิน · ไม่เห็นคืน None"""
    from core import cyber_scam, kernel_voice, scam_shape, who_asks
    text = raw[:_SEEN_CHARS]
    if len(text.strip()) < 8:
        return None
    a = kernel_voice.assess(text)
    if a.get("crisis"):
        return None
    i, scam = (0 if lang == "th" else 1), [k for k in (a.get("scam") or []) if k != "lost"]
    linky = bool(re.search(_LINK, re.sub(r"ไม่มีนโยบาย[^\n]*", "", text), re.I))
    if _WARNS.search(text) and not linky:
        return None
    cyber, suspect = a.get("cyber"), a.get("suspect") or {}
    who = next((c[6:] for c in (a.get("conditions") or []) if c.startswith("asked_")), None) if (a.get("text_risk") or 0) >= 60 else None
    calm = bool(_CALM.search(text)) and not linky
    who = who or (None if calm else _pasted(text))
    generic = lambda label: (label[i], _SEEN_WHY[i], ["check_back", "tell_one"])       # noqa: E731
    if cyber in cyber_scam.REPLY:
        why, steps, _ = cyber_scam.REPLY[cyber][lang]
        kind, sure, found = "seen_" + cyber, True, (_SEEN_ANY[i], why, list(steps))
    elif who in who_asks.SAY[lang]:
        why, steps, _ = who_asks.SAY[lang][who]
        label = "ให้ระวัง: " + who_asks._KIND_TH[who] if i == 0 and who in who_asks._KIND_TH else _SEEN_ANY[i]
        kind, sure, found = "seen_" + who, True, (label, why, list(steps))
    elif scam and not calm:
        kind, sure, found = "seen_" + scam[0], True, generic(_SEEN.get(scam[0], _SEEN_ANY))
    elif suspect.get("kind") == "scam" and suspect.get("ask") and not calm and suspect.get("strength", 0) >= 1:
        kind, sure, found = ("seen_maybe" if suspect["strength"] >= _STRONG else "seen_faint"), False, generic(_SEEN_MAYBE)
    else:
        kind, sure, found = "", False, ()
    if not sure and lang == "th" and kind != "seen_maybe":
        shape = scam_shape.read(text)                                  # ไม่มีกฎไหนรู้จักเรื่องนี้ ดูโครง: ให้ทำอะไร อ้างอะไร บีบยังไง
        if shape:
            kind, found = "seen_maybe", ("มีหลายอย่างที่มักมาด้วยกันตอนโดนหลอก: " + " · ".join(p[1] for p in shape["parts"]), _SEEN_WHY[i], ["check_back", "tell_one"])
    if not kind:
        return None
    at = next((n for n, ln in enumerate(lines) if ln.strip() and who_asks.read(ln)), None)
    if at is None:
        at = next((n for n, ln in enumerate(lines) if who_asks.MONEY.search(ln)), None)
    if at is None:
        at = next((n for n, ln in enumerate(lines) if ln.strip()), 0)
    m = who_asks.MONEY.search(lines[at])
    return {"kind": kind, "sure": sure, "label": found[0], "why": found[1], "steps": found[2],
            "line": at + 1, "quote": _quote(lines[at], *(m.span() if m else (0, 0)))}


def check(text) -> dict:
    """ตรวจแชทที่ผู้ใช้วางมา

    คืน dict:
      level    "now" (อันตรายตอนนี้) · "high" · "watch" · "low" · "clear"
      score    ผลรวมน้ำหนักของสัญญาณที่ไม่ซ้ำชนิด
      signals  [{kind, weight, label, why, line, quote}] เรียงจากน้ำหนักมากไปน้อย
      options  ทางที่ยังเหลือ อย่างน้อย 1 ทางเสมอ (ไม่เกิน 4)
      headline หัวข้อสั้น · note ข้อจำกัดของการตรวจ · lang "th" | "en"
      urgent   [{number, name}] เบอร์ที่ควรเห็นก่อน (ว่างถ้าไม่จำเป็น)
    """
    raw = str(text or "")
    lines = _lines(raw)
    lang = _lang(raw[:MAX_CHARS])
    th = lang == "th"
    found = []
    for sig in SIGNALS:
        hit = _find(sig, lines)
        if hit:
            line_no, quote = hit
            found.append({"kind": sig.kind, "weight": sig.weight,
                          "label": sig.th if th else sig.en, "why": sig.th_why if th else sig.en_why,
                          "line": line_no, "quote": quote})
    if any(f["kind"] == "money_before" for f in found):
        found = [f for f in found if f["kind"] != "money_ask"]
    # ค่าสมัครงานเป็นเงินของงาน ไม่ใช่เงินก่อนได้เจอตัว: บรรทัดเดียวกับ pay_to_work ไม่ขึ้นป้ายเงินซ้อน
    # ถ้ามีขอเงินบรรทัดอื่นด้วย ยังขึ้นตามบรรทัดนั้น
    job_lines = {f["line"] for f in found if f["kind"] == "pay_to_work"}
    if job_lines:
        rest = ["" if i + 1 in job_lines else ln for i, ln in enumerate(lines)]
        by_kind = {sig.kind: sig for sig in SIGNALS}
        kept = []
        for f in found:
            if f["kind"] in ("money_before", "money_ask") and f["line"] in job_lines:
                hit = _find(by_kind[f["kind"]], rest)
                if not hit:
                    continue
                f = {**f, "line": hit[0], "quote": hit[1]}
            kept.append(f)
        found = kept
    if _FACE_TO_FACE.search(raw) and not re.search(_LINK, raw, re.I):
        found = [f for f in found if f["kind"] not in ("money_before", "personal_data", "device_earn")]
    if _WARNS.search(raw) and not re.search(_LINK, raw, re.I):       # เตือนกันต่อ: คำของมิจฉาชีพในเรื่องเล่าไม่ใช่คำขอถึงเรา
        found = [f for f in found if f["kind"] not in _MONEY | {"authority"}]
    now = _danger_now(lines)
    if now:
        found.insert(0, {"kind": "danger_now", "weight": 5,
                         "label": "อาจอยู่ในอันตรายตอนนี้" if th else "May be in danger right now",
                         "why": ("มีคนไม่ให้ออก ยึดของ หรือกำลังถูกทำร้าย — ไม่ต้องเช็กอะไรต่อ ช่วยตัวเองก่อน" if th
                                 else "Someone is holding you, took your things or is hurting you — don't check anything else, get safe first."),
                         "line": now[0], "quote": now[1]})
    seen = None if now else _seen_by_lyla(raw, lines, lang)
    own = {f["kind"] for f in found}
    if seen and not own & _ALWAYS_HIGH:                    # กฎของช่องนี้ชี้ชัดแล้ว ไม่ขึ้นป้ายซ้ำเรื่องเดิม
        found.append({"kind": seen["kind"], "weight": 3 if seen["sure"] else 2 if seen["kind"] == "seen_maybe" else 1, "label": seen["label"], "why": seen["why"],
                      "line": seen["line"], "quote": seen["quote"]})
    kinds = {f["kind"] for f in found}
    score = sum(f["weight"] for f in found if f["kind"] != "danger_now")
    ctx = kinds | {k for k, rx in _CONTEXT.items() if any(rx.search(ln) for ln in lines)}
    combo = max((lvl for a, b, lvl in _COMBOS if ctx & a and ctx & b), key=_RANK.get, default="clear")
    if now:
        level = "now"
    elif kinds & _ALWAYS_HIGH or score >= 5:
        level = "high"
    elif score >= 3:
        level = "watch"
    elif score >= 1:
        level = "low"
    else:
        level = "clear"
    if level != "now" and _RANK[combo] > _RANK[level]:
        level = combo
    if seen and level != "now":
        floor = "high" if seen["sure"] or "authority" in own else "low" if seen["kind"] == "seen_faint" else "watch"
        level = max(level, floor, key=_RANK.get)
    found.sort(key=lambda f: (-f["weight"], f["line"]))
    urgent = []
    if level == "now" or "threat" in kinds:
        urgent.append({"number": "191", "name": hotlines.th("191").th if th else hotlines.th("191").en})
    if (kinds & {"threat", "unlock_fee", "invest", "too_good", "personal_data", "pay_to_work", "task_job", "authority", "device_earn"} or seen and _RANK[level] >= _RANK["watch"]) and level != "now":
        urgent.append({"number": "1441", "name": hotlines.th("1441").th if th else hotlines.th("1441").en})
    return {
        "level": level,
        "score": score,
        "signals": found,
        "options": _options(kinds, level, lang, bool(ctx & _MEETING), seen),
        "headline": _HEAD["seen" if level == "high" and seen and seen["sure"] else level][0 if th else 1],
        "note": _NOTE[0 if th else 1],
        "urgent": urgent,
        "lang": lang,
    }
