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
_NEG_BEFORE = re.compile(r"(?:ไม่ต้อง|ไม่ได้|ไม่เคย|ไม่|ไม่มี(?:การ)?|ยังไม่|ไม่ขอ|ไม่ให้|\bdon'?t\b|\bdo not\b|\bnever\b|\bno need to\b|\bnot\b|\bwon'?t\b)\s*$", re.I)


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
           _rx(r"(?:โอน|ส่ง|จ่าย|ยืม|ขอ)(?:เงิน)?" + _G + r"{0,12}?(?:ค่ารถ|ค่าเดินทาง|ค่าตั๋ว|ค่าน้ำมัน|ค่าแท็กซี่|ค่าวิน|ค่าห้อง|ค่าโรงแรม|ค่าที่พัก|"
               r"(?:ค่า)?มัดจำ|ค่าตัว|ค่าจอง|ค่าประกัน|ค่าดำเนินการ|ค่าธรรมเนียม|ค่าส่ง(?:ของ)?|ค่าวีซ่า|ค่าเอกสาร|ค่ายืนยันตัวตน|"
               r"(?:ค่า)?ภาษี|ค่าศุลกากร|ค่าเคลียร์(?:ของ|พัสดุ)?|ค่าปรับ|ค่าหมอ|ค่ารักษา|ค่ายา|ค่าโรงพยาบาล|ค่าผ่าตัด|ค่าประกันตัว)",
               r"ขอยืม\s*\d",
               r"(?:โอน|ส่ง)(?:เงิน)?(?:มา)?(?:ให้)?(?:ก่อน|มาก่อน)",
               r"(?:ขอ)?ยืมเงิน(?:หน่อย|ก่อน|ได้ไหม|ได้มั้ย)?",
               r"(?:ขอ|ส่ง)(?:เงิน|ตังค์|ตัง)(?:หน่อย|ก่อน|มา)",
               r"(?:เติม|ซื้อ)บัตร(?:ของขวัญ|เติมเงิน|กิฟต์|ทรู|ไอทูนส์)",
               r"\b(?:send|transfer|wire|lend|pay|venmo|zelle)\b" + _G + r"{0,25}?\b(?:money|cash|a deposit|deposit|the fare|fare|gas money|ticket|fee|for (?:the|my|a) (?:room|hotel|flight|uber|taxi|visa|ticket|gas))\b",
               r"\b(?:buy|get)\b" + _G + r"{0,10}?\bgift ?cards?\b",
               r"\bcan (?:you|u) (?:lend|send|spot) me\b",
               r"\bhelp (?:me )?(?:with|pay|cover)\b" + _G + r"{0,25}?\b(?:fee|tax|customs|fare|ticket|bill|deposit)s?\b",
               r"\bneeds?\b" + _G + r"{0,12}?(?:\bmoney\b|\bcash\b|\$\s?\d[\d,]*)" + _G + r"{0,70}?\b(?:(?:come|visit|see|fly to) (?:me|you)|for (?:the|a|my) (?:flight|ticket|fare|trip|visa))\b"),
           # คนบอกว่าตัวเองโอนให้แล้ว (ค่าห้อง ค่าเทอม) คือรายงาน ไม่ใช่การขอ — ถ้าบรรทัดนั้นไม่มีคำขอหรือคำว่า "ก่อน"
           skip=re.compile(r"^(?!.*(?:ก่อน|ขอ|ยืม|ช่วย)).*(?:โอน|จ่าย|ส่ง)" + _G + r"{0,20}?แล้ว(?!ค่อย|จะ|ถึง)"
                           r"|(?:โอน|จ่าย|ส่ง)(?:เงิน)?คืน" + _G + r"{0,20}?แล้ว(?!ค่อย|จะ|ถึง)"
                           r"|\b(?:already (?:sent|paid|transferred)|(?:sent|paid|transferred) (?:it |you )?already)\b", re.I)),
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
           _rx(r"(?:ลงทุน|เทรด|เว็บเทรด|แอปเทรด|แอพเทรด|คริปโต|บิทคอยน์|บิตคอยน์|USDT|ฟอเร็กซ์|forex|หุ้นต่างประเทศ|ทองออนไลน์|แพลตฟอร์ม|ขุดเหรียญ)" + _G + r"{0,40}?"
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
               r"ไม่มีทางขาดทุน", r"ได้(?:วันละ|เดือนละ|อาทิตย์ละ)" + _G + r"{0,20}?ลง(?:ทุน)?(?:แค่|เพียง)", r"ลง(?:ทุน)?(?:แค่|เพียง)" + _G + r"{0,20}?ได้(?:วันละ|เดือนละ|อาทิตย์ละ)", r"(?:ได้|คืน)(?:เงิน)?\s*(?:2|3|สอง|สาม|หลาย)\s*เท่า(?:ตัว)?\s*(?:ใน|ภายใน)",
               r"\bguarantee\w*\b" + _G + r"{0,25}?\b(?:returns?|profit\w*|income|no loss|\d+\s*%)",
               r"\b\d+\s*%\s*(?:a |per |each |every )?(?:day|daily|week|weekly)\b", r"\b(?:risk[- ]free|can'?t lose|no risk)\b")),
    Signal("unlock_fee", 3, "ถอนไม่ได้จนกว่าจะจ่ายค่าธรรมเนียมหรือภาษีก่อน",
           "แพลตฟอร์มจริงหักค่าธรรมเนียมจากยอดที่ถอนได้ ไม่ต้องโอนเพิ่มเพื่อ \"ปลดล็อก\" — โอนเพิ่มคือเสียเพิ่ม",
           "You can't withdraw until you pay a fee or tax first",
           "Real platforms deduct fees from the balance. Paying more to 'unlock' it only loses more.",
           _rx(r"ถอน(?:เงิน)?(?:ออก)?ไม่ได้" + _G + r"{0,40}?(?:ต้อง)?(?:จ่าย|โอน|เติม)",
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
           _rx(r"(?:อย่า|ห้าม|ไม่ต้อง)(?:ไป)?(?:บอก|เล่า(?:ให้)?)(?:ใคร|เพื่อน|แฟน|พ่อ|แม่|ที่บ้าน|ครอบครัว|คนอื่น|ผู้ปกครอง)",
               r"(?:อย่า|ห้าม|ไม่ต้อง)(?:บอก|แจ้ง)(?:พนักงาน|รปภ|ยาม|ข้างล่าง|ล็อบบี้|เจ้าหน้าที่|ฟรอนต์)",
               r"\b(?:don'?t|do not|please don'?t)\b" + _G + r"{0,8}?\b(?:tell|mention)\b" + _G + r"{0,12}?\bto (?:anyone|anybody|your (?:friends?|family|parents))\b",
               r"เก็บ(?:ไว้)?เป็นความลับ", r"ความลับ(?:ของเรา|ระหว่างเรา)", r"รู้กัน(?:แค่)?สองคน",
               r"\bdon'?t tell (?:anyone|anybody|your (?:friends?|family|parents|mom|mum|dad|wife|husband))\b",
               r"\bkeep (?:this|it) (?:a )?secret\b", r"\b(?:our (?:little )?secret|just between (?:us|you and me))\b"), neg_flips=False,
           skip=re.compile(r"เซอร์ไพร(?:ส์|ซ์|ส)|วันเกิด|\b(?:surprise|birthday)\b", re.I)),
    Signal("hide_location", 3, "ขอให้ไม่บอกหรือไม่แชร์ว่าคุณอยู่ที่ไหน",
           "การแชร์ตำแหน่งให้คนที่ไว้ใจคือสิ่งที่ช่วยคุณได้ คนที่หวังดีไม่ขอให้ปิด",
           "Asks you not to share where you are",
           "Sharing your location with someone you trust is what protects you. Nobody with good intentions asks you to turn it off.",
           _rx(r"(?:อย่า|ห้าม|ไม่ต้อง)(?:เปิด)?(?:แชร์|ส่ง|บอก)?(?:โลเคชั่?น|โลเคชัน|ตำแหน่ง|พิกัด|จีพีเอส|GPS)",
               r"ปิด(?:โลเคชั่?น|โลเคชัน|ตำแหน่ง|การแชร์ตำแหน่ง|จีพีเอส|GPS)",
               r"\b(?:don'?t|do not|no need to)\b" + _G + r"{0,10}?\bshare (?:your |the )?location\b", r"\bturn off (?:your )?(?:location|gps)\b"), neg_flips=False),
    Signal("isolate", 2, "บอกว่าครอบครัวหรือเพื่อนจะไม่เข้าใจ",
           "การทำให้คนรอบตัวดูเป็นฝ่ายตรงข้าม ทำให้เราไม่กล้าเล่าให้ใครช่วยดู",
           "Says your family or friends won't understand",
           "Making the people around you seem like the enemy keeps you from asking them to check.",
           _rx(r"(?:พ่อแม่|ครอบครัว|ที่บ้าน|เพื่อน)(?:คุณ|เธอ|น้อง)?" + _G + r"{0,12}?(?:ไม่เข้าใจ(?:เรา|ความรัก)|ไม่หวังดี|อิจฉา(?:เรา)?|ไม่อยากให้เรา)",
               r"\b(?:your )?(?:family|friends|parents)\b" + _G + r"{0,12}?\b(?:won'?t|don'?t|will never|wouldn'?t)\b" + _G + r"{0,6}?\bunderstand (?:us|our)\b",
               r"(?:เขา|พวกเขา|ใคร)(?:ก็)?(?:จะ)?ไม่(?:มีวัน)?เข้าใจ(?:ความรัก(?:ของเรา)?|เรา(?:สองคน)?)",
               r"\bthey(?:'re| are) (?:just )?jealous of us\b"), neg_flips=False),
    Signal("come_alone", 3, "ให้มาคนเดียว ไม่ให้พาใครมา",
           "การกันไม่ให้มีเพื่อนไปด้วย ทำให้ถ้ามีอะไรเกิดขึ้น ไม่มีใครอยู่ข้างคุณ",
           "Tells you to come alone",
           "Keeping friends away means nobody is with you if something goes wrong.",
           _rx(r"มาคนเดียว", r"(?:อย่า|ห้าม|ไม่ต้อง)(?:พา|เอา|ชวน)(?:ใคร|เพื่อน|คนอื่น|แฟน)(?:มา|ไป)?",
               r"\bcome (?:by )?(?:yourself|alone)\b", r"\b(?:don'?t|do not) bring (?:anyone|anybody|a friend|friends|your friends?)\b"), neg_flips=False),
    Signal("place", 2, "เปลี่ยนที่นัดกะทันหัน หรือย้ายไปที่ลับตาคน",
           "ที่สาธารณะคือสิ่งที่ปกป้องคุณ การย้ายไปห้อง คอนโด โรงแรม รถ หรือที่เปลี่ยว ทำให้ช่วยตัวเองได้ยากขึ้น",
           "Changes the meeting place suddenly, or moves it somewhere private",
           "A public place protects you. A room, hotel, car or empty spot makes it harder to get help.",
           _rx(r"(?:เปลี่ยน|ย้าย)(?:ที่|สถานที่|จุด)(?:นัด|เจอ)?",
               r"ไม่(?:ไป|เจอ)(?:ที่)?(?:ร้าน|ห้าง|คาเฟ่)" + _G + r"{0,12}?แล้ว",
               r"(?:ไป|มา)?(?:เจอ|หา|นั่ง|ต่อ|คุย)(?:กัน)?(?:ที่)?(?:ห้อง|คอนโด|หอ|บ้าน(?:ผม|พี่|เพื่อน|เค้า|เขา)|โรงแรม|ที่พัก|รีสอร์ต|ม่านรูด|ในรถ)",
               r"ขึ้นรถ(?:ผม|พี่|มา|เลย|ไป)", r"เดี๋ยว(?:ไป|มา)?รับ(?:ที่)?(?:บ้าน|หอ|ห้อง|คอนโด)",
               r"ให้(?:น้อง|เพื่อน|คน|ลูกน้อง|คนขับ)" + _G + r"{0,10}?(?:ไป|มา)รับ(?:ต่อ)?", r"(?:พา|ไปรับ)(?:ไป)?ต่อ(?:ที่อื่น)?",
               r"\b(?:my )?(?:friend|cousin|brother|driver)\b" + _G + r"{0,12}?\b(?:will )?pick you up\b",
               r"(?:ที่|ซอย|ทาง)เปลี่ยว", r"(?:ลาน)?จอดรถ(?:ชั้น)?ใต้ดิน", r"\b(?:underground|basement) (?:car ?park|parking)\b",
               r"\bchange of plans?\b", r"\b(?:let'?s|we can|we could|just)\b" + _G + r"{0,12}?\b(?:meet|hang out|chill|go)\b" + _G + r"{0,12}?\b(?:at|to) my (?:place|room|apartment|flat|house|hotel)\b",
               r"\bmy (?:place|room|hotel|car) instead\b", r"\bget in (?:my|the) car\b", r"\b(?:hotel room|somewhere quiet|somewhere private)\b")),
    Signal("isolated", 3, "นัดในที่ร้างหรือที่ไม่มีคน",
           "ไม่มีเหตุผลที่ต้องเจอคนที่เพิ่งรู้จักในอาคารร้างหรือที่ไม่มีคน ถ้าเกิดอะไรขึ้นจะไม่มีใครเห็น",
           "Meeting in an abandoned or empty place",
           "There's no need to meet someone new in an abandoned building or an empty spot. Nobody would see if something happened.",
           _rx(r"(?:บ้าน|ตึก|อาคาร|โกดัง|โรงงาน|ห้อง|ไซต์)ร้าง", r"ที่ลับตาคน", r"ไม่มีคน(?:อยู่|ผ่าน|เดิน)",
               r"\babandoned (?:house|building|warehouse|factory|lot|site)\b", r"\b(?:empty|vacant) (?:lot|building|warehouse)\b")),
    Signal("extra_people", 3, "มีคนอื่นมาด้วยโดยไม่ได้ตกลงกันก่อน",
           "นัดสองคนแล้วกลายเป็นหลายคน คือรูปแบบของนัดแล้วรุมหรือรีดไถ — ถ้าไม่ได้ตกลงกันไว้ก่อน ยกเลิกได้",
           "Others will come along without being agreed first",
           "A one-on-one meet that becomes a group is how set-ups and robberies start. You can call it off.",
           # "พาเพื่อนสนิทไปด้วย" ของฝั่งผู้ใช้เองคือสิ่งที่ช่วยให้ปลอดภัย — นับเฉพาะเพื่อนของอีกฝ่าย หรือมาเป็นกลุ่ม
           _rx(r"(?:เพื่อน(?:ผม|พี่|เค้า|เขา|ของผม|ของพี่|ของเค้า)|พี่ๆ|น้องๆ|พวก(?:ผม|พี่|เรา)|ลูกน้อง)" + _G + r"{0,14}?(?:จะ)?(?:มา|ไป|ตาม(?:มา|ไป)|รอ(?:อยู่)?)(?:นั่ง|กิน|เที่ยว|เจอ|แจม|จอย|ร่วม)?ด้วย",
               r"(?:พา|มี)(?:เพื่อน|คน)(?:อีก)?\s*(?:\d+|สอง|สาม|สี่|หลาย)\s*คน(?:มา|ไป)?(?:ด้วย)?",
               r"\bmy (?:friends?|buddies|boys|cousins?|brothers?)\b" + _G + r"{0,15}?\b(?:will|are going to|gonna|might)\b" + _G + r"{0,8}?\b(?:come|join|be there|tag along)\b",
               r"\bbring(?:ing)? (?:some|a few|my) (?:friends|buddies|boys)\b")),
    Signal("off_platform", 1, "ชวนย้ายไปคุยแอปอื่น",
           "เกิดได้ในแชทปกติ แต่ถ้ามาพร้อมสัญญาณอื่น การย้ายแอปทำให้แพลตฟอร์มเดิมช่วยตรวจหรือบล็อกไม่ได้",
           "Moves the chat to another app",
           "Common on its own, but with other signs it takes you away from the app that could flag or block them.",
           _rx(r"(?:แอด|add)\s*(?:ไลน์|line|ไอดี|id)", r"(?:ไป|ย้ายไป|มา)?คุย(?:กัน)?(?:ต่อ)?(?:ใน|ทาง)\s*(?:ไลน์|line|เทเลแกรม|telegram|วอท?ส์?แอ(?:พ|ป)|whatsapp|signal|วีแชท|wechat)",
               r"\badd me on (?:line|telegram|whatsapp|signal|wechat|kik|snap\w*)\b",
               r"\b(?:move|switch|talk|chat)\b" + _G + r"{0,10}?\b(?:to|on) (?:telegram|whatsapp|line|signal|wechat|kik)\b")),
    Signal("no_video", 2, "เลี่ยงวิดีโอคอล ไม่ยอมให้เห็นหน้า",
           "คนที่ใช้รูปคนอื่นมักมีเหตุผลเสมอว่าทำไมเปิดกล้องไม่ได้",
           "Avoids video calls or showing their face",
           "People using someone else's photos always have a reason the camera can't work.",
           _rx(r"(?:ไม่|ยังไม่)(?:สะดวก|ชอบ|อยาก|ยอม)?\s*(?:วิดีโอ|วีดีโอ|วีดิโอ|วิดีโอคอล|วีดีโอคอล|เปิดกล้อง|เฟซไทม์|facetime)",
               r"กล้อง(?:มือถือ|โทรศัพท์|หน้า)?(?:ผม|พี่|ฉัน|เค้า|เขา)?(?:เสีย|พัง|ใช้ไม่ได้)", r"ไม่(?:ยอม)?(?:ให้)?เห็นหน้า",
               r"(?:วิดีโอ|วีดีโอ|วีดิโอ)\s*คอล(?:ไม่ได้|ไม่ติด)",
               r"\b(?:can'?t|cannot|won'?t|doesn'?t|refuses? to|never)\b" + _G + r"{0,8}?\b(?:video ?call|facetime|video chat|turn on (?:the|my|his|her) camera|show (?:his|her|my) face)\b",
               r"\bcamera (?:is )?(?:broken|not working|doesn'?t work)\b"), neg_flips=False),
    Signal("sob_story", 2, "มีเรื่องฉุกเฉินที่ต้องใช้เงินกะทันหัน",
           "ญาติป่วย ติดด่าน ของติดศุลกากร หรืองานอยู่ต่างแดน เป็นเรื่องที่ทำให้เราอยากช่วยจนลืมเช็ก",
           "A sudden emergency that needs money",
           "A sick relative, being stuck at customs or working far away makes us want to help before we check.",
           _rx(r"(?:แม่|พ่อ|ลูก|ยาย|ย่า|ญาติ|น้อง)(?:ผม|ฉัน|พี่|เค้า|เขา)?" + _G + r"{0,6}?(?:ป่วย(?:หนัก)?|เข้าโรงพยาบาล|ผ่าตัด|ประสบอุบัติเหตุ)",
               r"ติด(?:ด่าน|ศุลกากร|ภาษีนำเข้า)", r"(?:พัสดุ|ของขวัญ|กล่อง)(?:ติด|ค้าง)(?:อยู่)?(?:ที่)?(?:ด่าน|ศุลกากร|สนามบิน)",
               r"โดน(?:กัก(?:ตัว)?|ยึด(?:พาสปอร์ต|หนังสือเดินทาง)|อายัด)",
               r"(?:ทหาร|หมอ|วิศวกร|กัปตัน)" + _G + r"{0,12}?(?:ต่างประเทศ|แท่นขุดเจาะ|เรือ|ภารกิจ|สหประชาชาติ)",
               r"\b(?:stuck|held|detained)\b" + _G + r"{0,10}?\b(?:at|in) (?:customs|the airport|immigration)\b",
               r"\b(?:mom|mum|mother|dad|father|son|daughter)\b" + _G + r"{0,10}?\b(?:in (?:the )?hospital|needs surgery|had an accident)\b",
               r"\bneed\w*\b" + _G + r"{0,10}?\b(?:money|cash)\b" + _G + r"{0,10}?\bfor (?:surgery|the hospital|customs|a visa|my visa|a flight|the flight)\b",
               r"\b(?:oil rig|deployed|peacekeeping|un mission)\b",
               r"\b(?:package|parcel|shipment|consignment|gold|diamonds?)\b" + _G + r"{0,20}?\b(?:customs|release fee|clearance|stuck|held|seized)\b",
               r"\b(?:release|clearance|customs) fee\b",
               r"\b(?:clear|release|get)\b" + _G + r"{0,6}?\b(?:luggage|baggage|package|parcel|bags?)\b" + _G + r"{0,20}?\b(?:airport|customs)\b",
               r"(?:กระเป๋า|สัมภาระ)(?:ติด|ค้าง)" + _G + r"{0,10}?(?:สนามบิน|ด่าน|ศุลกากร)")),
    Signal("pressure", 2, "กดดันให้พิสูจน์ความรักหรือความไว้ใจ",
           "การบอกว่า \"ถ้ารักจริงต้อง…\" ทำให้การปฏิเสธดูเหมือนผิด ทั้งที่การปฏิเสธเป็นสิทธิ์ของคุณ",
           "Pressures you to prove love or trust",
           "'If you really loved me…' makes saying no feel wrong. Saying no is your right.",
           _rx(r"ถ้า(?:รัก|ไว้ใจ|จริงใจ|แคร์)(?:กัน|ผม|พี่|เรา)?(?:จริง)?" + _G + r"{0,15}?(?:ต้อง|ก็|จะ|คง)",
               r"ไม่ไว้ใจ(?:กัน|ผม|พี่|เรา)(?:เลย)?(?:เหรอ|หรอ|หรือ|เลยหรอ)",
               r"ไม่งั้น(?:เลิก|จบ|ไม่ต้อง|ก็ไม่ต้อง)",
               r"\bif you (?:really |truly )?(?:loved|love|trusted|trust|cared about) me\b", r"\bdon'?t you trust me\b",
               r"\bprove (?:it|that you love me|you love me|you trust me)\b"), neg_flips=False),
    Signal("threat", 3, "ขู่ หรือขู่ว่าจะปล่อยรูป",
           "การขู่ไม่ว่าแบบไหน ไม่ใช่ความผิดของคุณ และจ่ายแล้วมักไม่จบ",
           "Threats, or threats to share your photos",
           "A threat of any kind is not your fault, and paying rarely ends it.",
           _rx(r"(?:จะ)?(?:ปล่อย|แฉ|ส่ง|โพสต์|แชร์)(?:รูป|คลิป|ภาพ|แชท)(?:โป๊|ลับ|ของ(?:เธอ|คุณ|มึง|แก))?(?:ให้|ไป)?",
               r"(?:รูป|คลิป|ภาพ|แชท)" + _G + r"{0,8}?(?:จะ)?(?:ถูก|โดน)?(?:ปล่อย|ส่ง|โพสต์|แชร์|แฉ)(?:ไป)?(?:ให้)?(?:ทุกคน|เพื่อน|ครอบครัว|ที่ทำงาน|ใน(?:เฟ|ไลน์|กลุ่ม))",
               r"ถ้าไม่(?:โอน|จ่าย|ส่งเงิน)" + _G + r"{0,30}?(?:จะ|เดี๋ยว)(?:ส่ง|ปล่อย|แฉ|โพสต์|ไปหา|เจอดี)",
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
               r"\b(?:send|give|tell|share)\b" + _G + r"{0,10}?\b(?:otp|one[- ]time code|verification code|password|pin|id card|passport (?:photo|picture))\b")),
    Signal("rush", 1, "เร่งให้รีบตัดสินใจ",
           "ถ้ามีอย่างเดียวมักเป็นเรื่องปกติ แต่การเร่งคือสิ่งที่ทำให้คนไม่ได้หยุดเช็ก",
           "Rushes you to decide",
           "Fine on its own, but hurry is what stops people from checking.",
           _rx(r"รีบ(?:ๆ|หน่อย|เลย|โอน|ตัดสินใจ)", r"ด่วน(?:มาก|เลย|ๆ)?", r"ตอนนี้เลย", r"เดี๋ยวนี้",
               r"ภายใน(?:วันนี้|คืนนี้|\s*\d+\s*(?:นาที|ชั่วโมง|ชม))", r"หมดเขต", r"โอกาส(?:สุดท้าย|มีจำกัด|ไม่มีอีกแล้ว)", r"(?:รอ|รับ)ไม่ได้แล้ว",
               r"\bhurry\b", r"\bright now\b", r"\basap\b", r"\btoday only\b", r"\blast chance\b", r"\bbefore it'?s too late\b",
               r"\blimited (?:time|spots|offer)\b"), neg_flips=False),
    Signal("late_night", 1, "นัดดึกมาก",
           "นัดดึกเองไม่ผิด แต่ถ้ามากับที่ลับตาหรือมาคนเดียว ความเสี่ยงสูงขึ้นมาก",
           "Very late meeting time",
           "Late on its own is fine, but with a private place or coming alone the risk climbs fast.",
           _rx(r"ตี\s*(?:1|2|3|4|หนึ่ง|สอง|สาม|สี่)(?!\d)", r"(?:หลัง)?เที่ยงคืน", r"ดึกๆ",
               r"\b(?:after )?midnight\b", r"\b(?:1|2|3|4)\s?(?:am|a\.m\.)\b", r"\blate at night\b"), neg_flips=False),
    Signal("fast_love", 1, "ผูกพันเร็วเกินจริง",
           "ไม่กี่วันก็บอกว่าเป็นเนื้อคู่หรือจะแต่งงานด้วย เป็นวิธีเร่งความไว้ใจก่อนขอเงิน",
           "Falls in love unusually fast",
           "'Soulmate' or marriage talk within days is a way to build trust before asking for money.",
           _rx(r"เนื้อคู่", r"คู่ชีวิต", r"คู่แท้", r"รักแรกพบ", r"รัก(?:คุณ|เธอ|น้อง)?ตั้งแต่(?:วันแรก|แรกเห็น|ครั้งแรก|ที่เริ่มคุย)", r"ไม่เคยรู้สึกแบบนี้กับใคร", r"อยากแต่งงาน(?:กับ|ด้วย)",
               r"\bsoul ?mate\b", r"\bnever felt this way (?:about|with) anyone\b", r"\b(?:want to|wanna) marry you\b"), neg_flips=False),
)
_BY_KIND = {s.kind: s for s in SIGNALS}

# อันตรายตอนนี้: อยู่ในที่นั้นแล้ว มีคนไม่ให้ออก ยึดของ หรือกำลังถูกทำร้าย — 191 มาก่อนทุกอย่าง
DANGER_NOW = _rx(r"ไม่(?:ยอม)?ให้(?:ฉัน|ผม|หนู|เรา|ออก|กลับ)?(?:ออก|กลับ)(?:ไป)?(?:ไหน|บ้าน|จาก)?",
                 r"(?:เอา|ยึด)กุญแจ(?:ไป|รถ)?(?:ซ่อน|เก็บ)?", r"ซ่อนกุญแจ", r"ขวาง(?:ประตู|ทางออก)",
                 r"(?:ติด|ถูกขัง|โดนขัง)อยู่(?:ใน)?(?:ห้อง|รถ)(?:เขา|เค้า|ของเขา)?" + _G + r"{0,10}?(?:ออกไม่ได้|ไม่ให้ออก)",
                 r"ล็อก(?:ประตู|ห้อง)", r"ขัง(?:ไว้|อยู่)", r"ยึด(?:มือถือ|โทรศัพท์|กระเป๋า|บัตร|พาสปอร์ต)(?:ไป)?(?:แล้ว)?",
                 r"(?:โดน|ถูก|กำลังโดน|กำลังถูก)(?:รุม|ทำร้าย|ตบ|ตี|ต่อย|ลวนลาม|บังคับ)",
                 r"มี(?:คน|ผู้ชาย|ผู้หญิง)(?:แปลกหน้า)?(?:อีก)?\s*(?:\d+|หลาย|สอง|สาม)\s*คน" + _G + r"{0,20}?(?:ในห้อง|รออยู่|ล้อม)",
                 r"(?:กำลัง)?(?:มี(?:คน|รถ))?(?:ตาม|สะกดรอย)(?:มา|อยู่)(?:ตลอด)?",
                 r"\b(?:won'?t|will not|doesn'?t|isn'?t) let(?:ting)? me (?:leave|go|out|get out)\b", r"\blocked (?:the|me in the|me in) (?:door|room)\b|\blocked me in\b",
                 r"\b(?:took|grabbed|snatched|has) my (?:phone|bag|passport|keys)\b", r"\bwith me (?:still )?in the car\b", r"\b(?:someone|a car|they)(?:'s| is| are) following me\b",
                 r"\bi'?m (?:being )?(?:held|trapped)\b")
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


def _options(kinds: set[str], level: str, lang: str) -> list[str]:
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
        if kinds & {"invest", "unlock_fee", "too_good"}:
            pick.append("invest")
        if kinds & {"money_before", "personal_data", "sob_story", "invest", "unlock_fee", "repay_promise", "too_good"}:
            pick.append("no_money")
        if "no_video" in kinds or (kinds & {"money_before", "sob_story", "fast_love"} and level in ("watch", "high")):
            pick.append("video")
        if kinds & {"place", "come_alone", "extra_people", "late_night", "secret", "hide_location", "isolated", "isolate"} or level in ("clear", "low"):
            pick += ["public", "tell"]
        if level in ("watch", "high"):
            pick.append("back_out")
        if level == "low":
            pick.append("pause")
    seen, out = set(), []
    for k in pick:
        if k not in seen:
            seen.add(k)
            out.append(o[k])
    return out[:4] or [o["back_out"]]      # ทางเลือก ≥ 1 เสมอ


_HEAD = {
    "now": ("ตอนนี้ความปลอดภัยของคุณมาก่อนทุกอย่าง", "Your safety right now comes first."),
    "high": ("เจอสัญญาณหลายอย่างที่มักมากับการล่อลวงหรือหลอกเงิน", "Several signs that often come with set-ups or money scams."),
    "watch": ("มีสัญญาณที่ควรระวัง ก่อนเจอหรือก่อนโอน ลองเช็กอีกนิด", "Some signs worth checking before you meet or send money."),
    "low": ("เจอสัญญาณเล็กน้อย ถ้ามีแค่นี้มักเป็นเรื่องปกติ", "A small sign. On its own this is usually normal."),
    "clear": ("ยังไม่เจอสัญญาณที่ระบบรู้จัก", "No signs the system recognises."),
}
_NOTE = ("ระบบอ่านจากรูปประโยค ไม่ได้รู้จักคนนี้ · ไม่เจอสัญญาณไม่ได้แปลว่าปลอดภัยแน่นอน · ถ้าใจคุณบอกว่าแปลก ถอยได้เลย ไม่ต้องมีเหตุผล",
         "The system reads sentence patterns; it doesn't know this person. No signs doesn't mean certainly safe. If it feels off, you can step back without a reason.")
# สัญญาณที่เจอเมื่อไหร่ก็ยกระดับเป็น "สูง" ทันที — แทบไม่เคยเกิดในการนัดเจอปกติ
_ALWAYS_HIGH = {"threat", "unlock_fee", "personal_data", "isolated"}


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
    now = _danger_now(lines)
    if now:
        found.insert(0, {"kind": "danger_now", "weight": 5,
                         "label": "อาจอยู่ในอันตรายตอนนี้" if th else "May be in danger right now",
                         "why": ("มีคนไม่ให้ออก ยึดของ หรือกำลังถูกทำร้าย — ไม่ต้องเช็กอะไรต่อ ช่วยตัวเองก่อน" if th
                                 else "Someone is holding you, took your things or is hurting you — don't check anything else, get safe first."),
                         "line": now[0], "quote": now[1]})
    kinds = {f["kind"] for f in found}
    score = sum(f["weight"] for f in found if f["kind"] != "danger_now")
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
    found.sort(key=lambda f: (-f["weight"], f["line"]))
    urgent = []
    if level == "now" or "threat" in kinds:
        urgent.append({"number": "191", "name": hotlines.th("191").th if th else hotlines.th("191").en})
    if kinds & {"threat", "unlock_fee", "invest", "too_good", "personal_data"} and level != "now":
        urgent.append({"number": "1441", "name": hotlines.th("1441").th if th else hotlines.th("1441").en})
    return {
        "level": level,
        "score": score,
        "signals": found,
        "options": _options(kinds, level, lang),
        "headline": _HEAD[level][0 if th else 1],
        "note": _NOTE[0 if th else 1],
        "urgent": urgent,
        "lang": lang,
    }
