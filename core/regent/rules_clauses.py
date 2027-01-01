"""ข้อในสัญญาที่ยกอำนาจให้อีกฝ่าย — รูปประโยคไทยและอังกฤษ · ใช้โดย core/regent/examine.py

back = เอาคืนยากแค่ไหน (1 เลิกได้ง่าย · 2 เลิกได้แต่เสียของ · 3 เอาคืนแทบไม่ได้)
slow = ยกให้ทีละนิด วันแรกไม่รู้สึก
actor = ใครต้องเป็นคนทำ ข้อนี้ถึงจะเสียเปรียบ ("ผู้รับจ้างบอกเลิกได้ทุกเมื่อ" เป็นผลดี ไม่ใช่ผลเสีย)"""
from __future__ import annotations

import re

from core.regent.clause import Clause
from core.regent.rules_daily import DAILY

G = r"[^\n]"

# คำเรียกคู่สัญญา: ฝ่ายที่มักเป็นคนยกให้ กับฝ่ายที่มักเป็นคนได้
YOU = (r"ผู้รับจ้าง", r"ลูกจ้าง", r"พนักงาน", r"ผู้กู้", r"ผู้เช่า(?!ซื้อ)", r"ผู้เช่าซื้อ", r"ผู้พัก(?:อาศัย)?", r"ผู้ใช้(?:งาน|บริการ)?", r"ผู้(?:รับบริการ|เรียน|ปกครอง|ประกันตน|เอาประกัน)", r"ไรเดอร์", r"นักกีฬา", r"ครีเอเตอร์", r"ร้านค้า", r"ผู้ซื้อ", r"สมาชิก", r"ผู้ค้ำประกัน", r"ผู้สมัคร", r"ศิลปิน", r"นักเขียน",
       r"ผู้มอบอำนาจ", r"ผู้รับทุน", r"แฟรนไชส์ซี", r"ลูกค้า", r"คุณ", r"ท่าน", r"ข้าพเจ้า", r"ลูกหนี้",
       r"\byou\b", r"\bcontractor\b", r"\bfreelancer\b", r"\bemployee\b", r"\btenant\b", r"\bborrower\b", r"\blessee\b", r"\buser\b", r"\bcustomer\b", r"\bmember\b", r"\bguarantor\b",
       r"\bartist\b", r"\bauthor\b", r"\bfranchisee\b", r"\bbuyer\b", r"\bsubscriber\b", r"\bfounder\b", r"\blicensee\b")
THEM = (r"ผู้ว่าจ้าง", r"นายจ้าง", r"ผู้ให้กู้", r"ผู้ให้เช่า(?:ซื้อ)?", r"ผู้ให้บริการ", r"ผู้ขาย", r"บริษัท", r"ธนาคาร", r"เจ้าหนี้", r"ค่าย", r"สำนักพิมพ์", r"ผู้รับมอบอำนาจ", r"ผู้ให้ทุน", r"แฟรนไชส์ซอร์",
        r"แพลตฟอร์ม", r"เจ้าของ(?:ห้อง|หอ|บ้าน|ที่)", r"ทางหอ", r"ทาง(?:เรา|โครงการ|สถาบัน|คลินิก|โรงเรียน)", r"(?<![ก-๙])เรา(?![ก-๙])", r"(?<![ก-๙])เรา(?=อาจ|จะ|ขอ|มี(?:สิทธิ|อำนาจ)|สามารถ|สงวน|ปรับ|เปลี่ยน|ยกเลิก|ระงับ)", r"(?:สถาบัน|โรงเรียน|ฟิตเนส|คลินิก|โครงการ|ผู้พัฒนา(?:แอป)?|ผู้จัด)", r"ทางร้าน", r"นักลงทุน", r"\bwe\b", r"\bus\b", r"\bcompany\b", r"\bclient\b", r"\bemployer\b", r"\blandlord\b",
        r"\blender\b", r"\blessor\b", r"\bprovider\b", r"\bplatform\b", r"\bpublisher\b", r"\blabel\b", r"\bfranchisor\b", r"\bseller\b", r"\bbank\b", r"\binvestors?\b", r"\blicensor\b", r"\bcreditor\b")
MUTUAL = (r"ทั้งสองฝ่าย", r"คู่สัญญา(?:ทั้งสอง)?ฝ่าย(?:หนึ่ง)?ฝ่ายใด", r"คู่สัญญา(?:แต่ละ|ทุก)ฝ่าย", r"ฝ่ายใดฝ่ายหนึ่ง", r"ต่างฝ่ายต่าง", r"\beither party\b", r"\bboth parties\b", r"\beach party\b", r"\bmutual(?:ly)?\b", r"\bneither party\b")

# (คำฝั่งยกให้, คำฝั่งได้, ชื่อไทย, ชื่ออังกฤษ)
PAIRS = (
    (r"ผู้รับจ้าง|\bcontractor\b|\bfreelancer\b", r"ผู้ว่าจ้าง|\bclient\b|\bcompany\b", ("ผู้รับจ้าง", "ผู้ว่าจ้าง"), ("the contractor", "the client")),
    (r"ลูกจ้าง|พนักงาน|\bemployee\b", r"นายจ้าง|บริษัท|\bemployer\b|\bcompany\b", ("ลูกจ้าง", "นายจ้าง"), ("the employee", "the employer")),
    (r"ผู้กู้|ลูกหนี้|\bborrower\b", r"ผู้ให้กู้|เจ้าหนี้|ธนาคาร|\blender\b|\bbank\b", ("ผู้กู้", "ผู้ให้กู้"), ("the borrower", "the lender")),
    (r"ผู้เช่าซื้อ", r"ผู้ให้เช่าซื้อ", ("ผู้เช่าซื้อ", "ผู้ให้เช่าซื้อ"), ("the hirer", "the finance company")),
    (r"ผู้เช่า(?!ซื้อ)|\btenant\b|\blessee\b", r"ผู้ให้เช่า(?!ซื้อ)|\blandlord\b|\blessor\b", ("ผู้เช่า", "ผู้ให้เช่า"), ("the tenant", "the landlord")),
    (r"ผู้มอบอำนาจ", r"ผู้รับมอบอำนาจ", ("ผู้มอบอำนาจ", "ผู้รับมอบอำนาจ"), ("the person giving it", "the person given it")),
    (r"ศิลปิน|\bartist\b", r"ค่าย|\blabel\b", ("ศิลปิน", "ค่าย"), ("the artist", "the label")),
    (r"นักเขียน|\bauthor\b", r"สำนักพิมพ์|\bpublisher\b", ("นักเขียน", "สำนักพิมพ์"), ("the author", "the publisher")),
    (r"แฟรนไชส์ซี|\bfranchisee\b", r"แฟรนไชส์ซอร์|\bfranchisor\b", ("ผู้ซื้อแฟรนไชส์", "เจ้าของแฟรนไชส์"), ("the franchisee", "the franchisor")),
    (r"ผู้ก่อตั้ง|\bfounders?\b", r"นักลงทุน|\binvestors?\b", ("ผู้ก่อตั้ง", "นักลงทุน"), ("the founder", "the investor")),
    (r"ผู้ใช้(?:งาน|บริการ)?|สมาชิก|คุณ|ท่าน|\byou\b|\busers?\b", r"ผู้ให้บริการ|บริษัท|แพลตฟอร์ม|\bwe\b|\bus\b|\bcompany\b|\bprovider\b|\bplatform\b", ("ผู้ใช้", "ผู้ให้บริการ"), ("the user", "the service")),
)


def _rx(*p: str) -> re.Pattern:
    return re.compile("|".join(p), re.I)


_ANYTIME = r"(?:ได้)?\s*(?:ทันที|ทุกเมื่อ|เมื่อใดก็ได้|เมื่อไหร่ก็ได้|ตลอดเวลา)|โดยไม่(?:ต้อง|จำเป็นต้อง)(?:แจ้ง|บอกกล่าว|ให้เหตุผล|ระบุเหตุผล)|โดยมิ(?:ต้อง|พัก)(?:แจ้ง|บอกกล่าว)"

CLAUSES: tuple[Clause, ...] = (
    Clause("blank_sign", 3, 9, False, "", "เซ็นเอกสารที่ยังเว้นว่างไว้", "ขีดฆ่าช่องว่างทุกช่อง และถ่ายรูปทุกหน้าก่อนส่งคืน",
           "You sign papers with blanks still in them", "Strike out every blank and photograph every page before handing it back.",
           _rx(r"(?:เซ็น|ลงนาม|ลง(?:ลายมือ)?ชื่อ)" + G + r"{0,40}?(?:เอกสารเปล่า|กระดาษเปล่า|แบบฟอร์มเปล่า|โดย(?:ยัง)?ไม่(?:ได้|ต้อง)?(?:กรอก|ใส่|ระบุ)|เว้น(?:ว่าง|ช่อง|ที่ว่าง))", r"(?:เอกสารเปล่า|กระดาษเปล่า|สัญญาเปล่า)" + G + r"{0,25}?(?:เซ็น|ลงนาม)",
               r"(?:เซ็น|ลงนาม|ลง(?:ลาย)?มือชื่อ)" + G + r"{0,50}?(?:ยัง)?ไม่(?:ได้)?(?:กรอก|ระบุ|เติม)(?:จำนวน|ตัวเลข|วันที่|ข้อความ|ยอด)?", r"(?:กรอก|เติม)(?:ข้อความ|จำนวนเงิน|รายละเอียด|ตัวเลข|จำนวน|ยอด)" + G + r"{0,30}?(?:ภายหลัง|ในภายหลัง|เองได้)", r"\bsign(?:ed|ing)?\b" + G + r"{0,25}?\bblank\b", r"\b(?:fill|complete)\b" + G + r"{0,20}?\bblanks?\b" + G + r"{0,20}?\blater\b")),
    Clause("sign_for_you", 3, 8, False, "", "ให้คนอื่นเซ็นหรือทำแทนคุณได้", "เขียนให้ชัดว่าทำแทนได้เรื่องไหน วงเงินเท่าไหร่ ถึงวันไหน",
           "Someone else can sign or act for you", "Write down exactly which matters, up to what amount, and until what date.",
           _rx(r"มอบอำนาจ(?:ให้)?" + G + r"{0,80}?(?:แทน(?:ข้าพเจ้า|ผู้มอบ)?|ทุกประการ|ในนาม)", r"มีอำนาจ" + G + r"{0,30}?(?:ลงนาม|เซ็น|ทำนิติกรรม|ขาย|จำนอง|ถอนเงิน)" + G + r"{0,30}?แทน",
               r"\b(?:attorney[- ]in[- ]fact|power of attorney)\b", r"\b(?:sign|act|execute)\b" + G + r"{0,30}?\bon (?:your|my|the \w+'s) behalf\b", r"\bin (?:your|the \w+'s) name and (?:on|stead)\b")),
    Clause("keep_papers", 3, 8, False, "", "ให้เขาถือของสำคัญของคุณไว้ (บัตร พาสปอร์ต โฉนด เล่มรถ)", "ให้ดูตัวจริงแล้วเอากลับทันที ให้ได้แค่สำเนาที่ขีดว่าใช้ทำอะไร",
           "They hold your documents (ID, passport, deed)", "Show the original and take it straight back. Leave only a copy marked with its purpose.",
           _rx(r"(?:ยึด|เก็บ|ถือ(?:ไว้)?|ฝาก|ส่งมอบ|มอบ)" + G + r"{0,20}?(?:บัตรประชาชน|พาสปอร์ต|หนังสือเดินทาง|โฉนด|เล่ม(?:ทะเบียน)?รถ|สมุดบัญชี|บัตร\s?เอทีเอ็ม|บัตร ATM)(?!" + G + r"{0,8}สำเนา)",
               r"\b(?:retain|hold|keep|surrender|withhold)\b" + G + r"{0,30}?\b(?:passport|identity (?:card|document)s?|ID card|title deed|ATM card)\b"), skip=_rx(r"สำเนา(?:บัตร|หนังสือ|โฉนด)", r"\bcop(?:y|ies) of\b", r"เก็บ" + G + r"{0,10}?(?:เป็นความลับ|อย่างปลอดภัย)")),
    Clause("collateral", 3, 7, False, "", "เอาบ้าน ที่ดิน รถ หรือทรัพย์มาค้ำไว้ ผิดนัดแล้วเสียของ", "ถามวันสุดท้ายที่ไถ่คืนได้ และเสียของเมื่อผิดนัดกี่งวด",
           "Your home, land, car or belongings back the deal, and you lose them if you miss payments", "Ask the last day you can redeem it, and how many missed payments cost you the item.",
           _rx(r"ขายฝาก", r"จำนอง", r"จำนำ(?!ข้าว)", r"ใช้(?:เป็น)?" + G + r"{0,30}?เป็นหลักประกัน", r"(?:ยึด|ริบ)(?:ทรัพย์|รถ|บ้าน|ที่ดิน)", r"\b(?:mortgage|foreclos\w+|repossess\w*|pledg\w+ (?:as|the))\b", r"\b(?:as|for) (?:collateral|security for)\b", r"\bsecurity interest in\b"),
           skip=_rx(r"เงินประกัน", r"มอบอำนาจ", r"ต้อง(?:คืน|ไถ่ถอน)" , r"\bsecurity deposit\b")),
    Clause("guarantee", 3, 8, False, "", "รับหนี้แทนคนอื่น", "ถามว่าเต็มวงเงินคือเท่าไหร่ และขอเขียนเพดานกับวันหมดภาระไว้",
           "You take on someone else's debt", "Ask for the full amount in writing, with a cap and an end date.",
           _rx(r"ค้ำประกัน(?!คุณภาพ|สินค้า|งาน)", r"ผู้ค้ำ(?!ประกัน)", r"(?:เป็น)?ลูกหนี้ร่วม", r"รับผิด(?:ชอบ)?(?:ร่วมกัน)?อย่างลูกหนี้ร่วม", r"\b(?:personally|unconditionally) guarant\w+\b", r"\bjointly and severally\b", r"\bguarantor\b" + G + r"{0,40}?\b(?:liable|pay)\b"),
           skip=_rx(r"ไม่เกิน\s*[\d,]+\s*บาท" + G + r"{0,80}?(?:ทวง|แจ้ง|ก่อน)")),
    Clause("own_work", 3, 7, False, "", "ผลงานหรือไอเดียของคุณเป็นของเขาทั้งหมด", "ขอเก็บสิทธิ์งานที่ทำก่อนหน้าและงานส่วนตัวไว้ และให้โอนหลังจ่ายครบ",
           "Your work or ideas become theirs", "Keep the rights to earlier and personal work, and let the transfer happen after full payment.",
           _rx(r"(?:ลิขสิทธิ์|ทรัพย์สินทางปัญญา|งาน|เพลง|ภาพ|คลิป|บทความ|โค้ด|สิ่งประดิษฐ์|ไอเดีย)" + G + r"{0,160}?(?:ตกเป็น(?:กรรมสิทธิ์)?ของ|เป็นกรรมสิทธิ์ของ|เป็นของ(?:ผู้ว่าจ้าง|บริษัท|นายจ้าง|ค่าย|สำนักพิมพ์))", r"โอน(?:ลิขสิทธิ์|สิทธิ(?:ใน)?(?:ผลงาน|งาน)|ทรัพย์สินทางปัญญา)",
               r"\bwork[- ](?:made[- ])?for[- ]hire\b", r"\bassigns?\b" + G + r"{0,60}?\b(?:right,? title|intellectual property|inventions?|copyrights?|work product)\b",
               r"\b(?:work product|deliverables|inventions|intellectual property)\b" + G + r"{0,60}?\b(?:(?:sole|exclusive) property of|belongs? (?:solely |exclusively )?to|owned by)\b"),
           skip=_rx(r"ยังคงเป็นของผู้(?:รับจ้าง|ใช้)", r"\bremains? (?:the property of |with |yours|your )", r"\byou (?:own|retain|keep)\b", r"\b(?:we|company|provider|licensor) (?:own|retain)s?\b")),
    Clause("forever_license", 3, 6, True, "", "ให้เขาใช้ภาพ งาน หรือข้อมูลของคุณได้ตลอดไป", "ขอให้มีวันสิ้นสุด และบอกว่าใช้ทำอะไรได้บ้าง",
           "They can use your images, work or data forever", "Ask for an end date and a list of allowed uses.",
           _rx(r"(?:ใช้|เผยแพร่|ดัดแปลง|สิทธิ)" + G + r"{0,90}?(?:ตลอดไป|ตลอดกาล|ไม่มีกำหนด(?:ระยะ)?(?:เวลา)?|เพิกถอนไม่ได้|ไม่(?:สามารถ|อาจ)เพิกถอน)", r"\b(?:perpetual|irrevocable)\b" + G + r"{0,80}?\b(?:licen[sc]e|right)s?\b", r"\blicen[sc]e\b" + G + r"{0,80}?\b(?:perpetual|irrevocable|in perpetuity)\b")),
    Clause("give_up_rights", 3, 7, False, "", "สละสิทธิ์ฟ้องหรือเรียกร้อง", "ขอตัดข้อนี้ออก หรืออย่างน้อยเว้นเรื่องที่เขาทำผิดเอง",
           "You give up the right to sue or claim", "Ask to remove it, or at least to carve out harm they cause themselves.",
           _rx(r"สละ(?:สิทธิ์?|ซึ่งสิทธิ)" + G + r"{0,30}?(?:ฟ้อง|เรียกร้อง|ดำเนินคดี|ใดๆ|โต้แย้ง)", r"ไม่(?:ติดใจ|ขอ)?(?:เรียกร้อง|เอาความ|ดำเนินคดี|ฟ้องร้อง)(?:ค่า|เงิน|สิทธิ|ทั้ง|ต่อ|กับ|ไม่ว่า|ใน)", r"สละ(?:เงิน|ค่า|สิทธิ)", r"ไม่มีสิทธิ์?" + G + r"{0,24}?(?:เรียก(?:ร้อง)?ค่าเสียหาย|ฟ้อง|ร้องเรียน)", r"(?:จะ)?ไม่(?:มีสิทธิ์?)?(?:เรียกร้อง|ฟ้องร้อง)(?:ค่าเสียหาย|ค่าชดเชย)?ใด",
               r"\bwaives?\b" + G + r"{0,50}?\b(?:right|claim|jury|class)\w*\b", r"\b(?:release|discharge)s?\b" + G + r"{0,40}?\bfrom (?:any|all) (?:and all )?(?:claims|liabilit)", r"\bclass action waiver\b"), neg=False,
           skip=_rx(r"\bno waiver\b", r"\bnot (?:be )?(?:deemed |considered |constitute )?a? ?waive", r"ไม่ถือ(?:ว่า)?(?:เป็นการ)?สละ")),
    Clause("cover_them", 3, 7, False, "you", "คุณต้องชดใช้แทนเขาเมื่อเกิดเรื่อง", "ขอเพดานเงิน และให้เหลือเฉพาะเรื่องที่คุณเป็นคนทำผิด",
           "You pay for them when something goes wrong", "Ask for a money cap, limited to what you caused.",
           _rx(r"(?:ชดใช้|รับผิดชอบ)(?:ค่าเสียหาย)?(?:ทั้งหมด|ทั้งสิ้น|ทุกกรณี|แทน)", r"รับผิด(?:ชอบ)?(?:ใน|ต่อ)?ความเสียหาย(?:ทั้งหมด|ทั้งสิ้น|ทุกกรณี)", r"\bindemnif(?:y|ies)\b", r"\bhold (?:us |the \w+ )?harmless\b", r"\bunlimited liability\b")),
    Clause("equity", 3, 7, True, "", "เสียหุ้นหรือเสียงข้างมากในงานของคุณเอง", "นับว่าหลังเซ็นแล้วคุณเหลือเสียงกี่เปอร์เซ็นต์ และใครไล่คุณออกได้",
           "You lose shares or the majority vote in your own work", "Count the votes you keep after signing, and who could remove you.",
           _rx(r"(?:โอน|จัดสรร|ออก)หุ้น" + G + r"{0,40}?(?:ร้อยละ|\d+\s?%)", r"แปลง(?:หนี้|สภาพ)?เป็น(?:หุ้น|ทุน)", r"สิทธิออกเสียง" + G + r"{0,30}?(?:เกินกึ่งหนึ่ง|ข้างมาก)", r"\b(?:convert(?:s|ible)?)\b" + G + r"{0,30}?\b(?:equity|shares|stock)\b",
               r"\b(?:drag[- ]along|liquidation preference|board control|majority of the (?:votes|voting|board))\b", r"\bfounder\b" + G + r"{0,40}?\bvest")),
    Clause("non_compete", 2, 6, True, "you", "ห้ามคุณไปทำงานหรือทำธุรกิจแบบเดียวกัน", "ดูว่าห้ามกี่เดือน พื้นที่ไหน และเขาจ่ายชดเชยช่วงที่ห้ามไหม",
           "You can't do similar work elsewhere", "Check for how long, where, and whether they pay you during that time.",
           _rx(r"(?:ห้าม|ไม่|งด)(?:มิให้)?" + G + r"{0,30}?(?:ประกอบ(?:กิจการ|ธุรกิจ|อาชีพ)|ทำงาน(?:ให้)?|รับงาน)" + G + r"{0,40}?(?:แข่งขัน|คู่แข่ง|ลักษณะเดียวกัน|ประเภทเดียวกัน)", r"\bnon[- ]?compet\w*\b",
               r"\bshall not\b" + G + r"{0,60}?\b(?:compete|competing|competitor)\b"), neg=False),
    Clause("exclusive", 2, 5, True, "", "ผูกกับเขาคนเดียว รับจากคนอื่นไม่ได้", "ขอให้มีวันจบ และมีขั้นต่ำที่เขาต้องจ่ายแลกกับการผูกขาด",
           "You are tied to them alone", "Ask for an end date and a minimum they must pay in return.",
           _rx(r"(?<!ดุลพินิจ)(?<!ดุลยพินิจ)แต่เพียงผู้เดียว(?!ใน(?:การ)?(?:พิจารณา|ตัดสิน))", r"(?:เอ็กซ์คลูซีฟ|exclusive)(?: (?:basis|agreement|provider|rights?|licen[sc]e))?\b", r"(?:ห้าม|ไม่)(?:รับ|ขาย|ซื้อ|จัดหา)" + G + r"{0,30}?(?:จาก|ให้)[ก-๙]{0,14}?อื่น", r"\bexclusively (?:to|for|with|through)\b"),
           skip=_rx(r"ดุล(?:ย)?พินิจ", r"\bnon[- ]?exclusive\b", r"\b(?:sole|exclusive) (?:discretion|property|jurisdiction|remedy|venue)\b")),
    Clause("penalty", 2, 6, False, "", "ผิดเงื่อนไขแล้วโดนปรับหรือโดนริบเงิน", "คิดเป็นเงินจริงว่าเลิกวันนี้เสียเท่าไหร่ เทียบกับที่ได้ทั้งสัญญา",
           "Break a term and you are fined or lose your money", "Work out in money what leaving today would cost, against what the whole deal pays you.",
           _rx(r"(?:เสีย|ชำระ|จ่าย|คิด|เรียก)?(?:ค่าปรับ|เบี้ยปรับ)", r"(?:ถูก)?ปรับ(?:เงิน|วันละ|ครั้งละ|เป็นเงิน|ร้อยละ|\s?\d)", r"ริบ(?:เงิน)?(?:มัดจำ|ประกัน|จอง|ค่าจ้าง)?", r"\b(?:liquidated damages|forfeit\w*|late fee|penalt(?:y|ies))\b"),
           skip=_rx(r"ค่าปรับ(?:ให้(?:แก่)?)(?:ผู้ซื้อ|ผู้เช่า|ผู้รับจ้าง|ลูกค้า|คุณ|ท่าน)", r"รวม(?:แล้ว)?(?:ทั้งหมด)?ไม่เกิน\s*\d+\s*%")),
    Clause("exit_fee", 2, 7, False, "you", "เลิกก่อนกำหนดต้องเสียเงิน", "ถามเป็นตัวเลขว่าเลิกเดือนที่ 1, 6, 12 เสียเท่าไหร่",
           "Leaving early costs you money", "Ask for the exact cost of leaving in month 1, 6 and 12.",
           _rx(r"(?:ยกเลิก|เลิก|ลาออก|ออก)(?:สัญญา)?ก่อน(?:ครบ)?(?:กำหนด|ระยะ|อายุสัญญา)" + G + r"{0,60}?(?:ชำระ|จ่าย|เสีย|ชดใช้|ปรับ|คืนเงิน|ริบ)", r"(?:ลาออก|ย้ายออก|ออก|เลิก)ก่อน" + G + r"{0,70}?(?:ชดใช้|จ่าย|ชำระ|คืนค่า|เสียค่า)", r"(?:ชำระ|จ่าย|ชดใช้|คืน)" + G + r"{0,40}?(?:ที่เหลือ|ส่วนที่เหลือ)" + G + r"{0,25}?(?:สัญญา|งวด)",
               r"\b(?:early termination|cancellation) (?:fee|charge)s?\b", r"\b(?:terminat|cancel|leav)\w+\b" + G + r"{0,40}?\b(?:early|before the end)\b" + G + r"{0,60}?\b(?:pay|fee|repay|remaining)\b", r"\brepay\b" + G + r"{0,50}?\b(?:training|signing bonus|relocation)\b"),
           skip=_rx(r"ไม่(?:ต้อง)?(?:เสีย|จ่าย|ชำระ|มี|คิด)ค่า(?:ปรับ|ธรรมเนียม)")),
    Clause("no_refund", 2, 5, False, "", "จ่ายแล้วไม่คืนทุกกรณี", "จ่ายเป็นงวดตามงานที่ได้รับ อย่าจ่ายเต็มก่อนเห็นของ",
           "Money paid is never returned", "Pay in stages as you receive things, not in full up front.",
           _rx(r"ไม่(?:สามารถ)?(?:ขอ)?คืนเงิน", r"ไม่มีการคืนเงิน", r"ไม่มีสิทธิ์?(?:ใน)?(?:การ)?(?:ขอ|เรียก|ได้)?(?:รับ)?(?:คืนเงิน|เงิน\S{0,10}คืน)", r"ไม่(?:ได้)?คืน(?:เงิน)?(?:ค่า|มัดจำ|ประกัน|ส่วน)", r"(?:เงิน|ค่า)" + G + r"{0,30}?(?:จะ)?ไม่(?:ได้รับ)?คืน(?:ทุกกรณี|ไม่ว่า)", r"\bnon[- ]?refundable\b", r"\bno refunds?\b"), neg=False),
    Clause("change_terms", 2, 8, True, "them", "เขาเปลี่ยนเงื่อนไขเองได้", "เก็บฉบับวันนี้ไว้ และขอให้แจ้งล่วงหน้าพร้อมสิทธิ์ออกฟรีถ้าไม่ตกลง",
           "They can change the terms on their own", "Keep today's copy, and ask for notice plus a free way out if you disagree.",
           _rx(r"(?P<v>แก้ไข|เปลี่ยนแปลง|ปรับ(?:เปลี่ยน|ปรุง)?|ขึ้น)" + G + r"{0,60}?(?:" + _ANYTIME + r"|ได้ตาม(?:ที่)?เห็นสมควร|แต่(?:เพียง)?ฝ่ายเดียว|โดยไม่แจ้ง)", r"สงวนสิทธิ์?(?:ใน)?(?:การ)?" + G + r"{0,20}?(?:แก้ไข|เปลี่ยนแปลง|ปรับ)", r"(?P<v3>ปรับ(?:ขึ้น|เพิ่ม|ราคา|ค่า\S{0,8})|ขึ้น(?:ค่า|ราคา)|เปลี่ยน(?:ราคา|ค่า|เงื่อนไข|ขอบเขต))" + G + r"{0,70}?(?:ตาม(?:ที่)?(?:เห็น)?(?:สมควร|ควร|เหมาะสม)|ระหว่าง(?:สัญญา|อายุ)|ได้ทุก|เมื่อใดก็ได้|โดยไม่(?:ต้อง|แจ้ง|ขอ|ได้รับ|บอก))",
               r"\b(?P<v2>modify|change|amend|update|revise|increase)\b" + G + r"{0,70}?\b(?:at any time|without (?:prior )?notice|at (?:our|its) (?:sole )?discretion|from time to time|unilaterally)\b",
               r"\breserves? the right to (?:modify|change|amend|update|revise)\b"),
           skip=_rx(r"ไม่สามารถ(?:เพิ่ม|แก้ไข|ลบ)")),
    Clause("one_side_end", 2, 7, False, "them", "เขาเลิกได้ทันที คุณตั้งตัวไม่ทัน", "ขอให้แจ้งล่วงหน้าเท่ากันทั้งสองฝ่าย และจ่ายงานที่ทำไปแล้ว",
           "They can end it at once, with no time for you to prepare", "Ask for the same notice on both sides, and pay for work already done.",
           _rx(r"(?P<v>บอกเลิก|ยกเลิก|เลิก(?:จ้าง|สัญญา)|ระงับ(?:บัญชี|การใช้|การให้)?)" + G + r"{0,60}?(?:" + _ANYTIME + r"|ไม่ว่าด้วยเหตุใด)", r"\b(?P<v2>terminate|suspend|cancel|end)\b" + G + r"{0,70}?\b(?:at any time|immediately|without (?:prior )?notice|for any (?:or no )?reason|without cause|at will)\b")),
    Clause("decide_alone", 2, 6, False, "", "เรื่องสำคัญเขาตัดสินคนเดียว", "ขอเกณฑ์ที่วัดได้ เช่น ตัวเลขหรือวันที่ แทนคำว่าเห็นสมควร",
           "They alone decide what matters", "Ask for a test you can measure, like a number or a date, in place of 'as they see fit'.",
           _rx(r"ดุล(?:ย)?พินิจ(?:ของ)?" + G + r"{0,30}?(?:แต่(?:เพียง)?(?:ผู้|ฝ่าย)เดียว|ถือเป็น(?:ที่สุด|อันสิ้นสุด))", r"(?:คำ)?(?:ตัดสิน|วินิจฉัย|พิจารณา)" + G + r"{0,40}?(?:ถือเป็น(?:ที่สุด|อันสิ้นสุด|เด็ดขาด)|แต่เพียงผู้เดียว)", r"ตามที่(?:บริษัท|ผู้ว่าจ้าง|นายจ้าง|ผู้ให้\S{2,8}?)เห็นสมควร",
               r"คำ(?:ตัดสิน|วินิจฉัย)" + G + r"{0,30}?เป็น(?:ที่สุด|อันสิ้นสุด|เด็ดขาด)", r"\b(?:sole|absolute) (?:and absolute )?discretion\b", r"\bdecisions?\b" + G + r"{0,60}?\b(?:is|shall be) final\b")),
    Clause("no_liability", 2, 6, False, "", "เกิดเรื่องแล้วเขาไม่รับผิดชอบ", "ขอให้เขารับผิดอย่างน้อยเท่าเงินที่คุณจ่าย",
           "If something goes wrong, they aren't responsible", "Ask them to be liable for at least what you paid.",
           _rx(r"(?P<v>ไม่(?:ต้อง|ขอ)?รับผิด(?:ชอบ)?)" + G + r"{0,40}?(?:ใดๆ|ทุกกรณี|ทั้งสิ้น|ไม่ว่า|ความเสียหาย|ความสูญหาย)", r"\b(?:shall|will) (?P<v2>not be) (?:held )?(?:liable|responsible)\b", r"\b(?:in )?no event\b" + G + r"{0,40}?\bliable\b", r"\bdisclaims? all\b" + G + r"{0,30}?\b(?:warrant|liabilit)", r"\bto the maximum extent permitted\b" + G + r"{0,80}?\bliab"),
           neg=False),
    Clause("auto_renew", 1, 5, True, "", "ต่ออายุเองถ้าคุณไม่บอกเลิก", "ตั้งเตือนในมือถือก่อนวันต่ออายุตามที่สัญญากำหนด",
           "It renews by itself unless you stop it", "Set a phone reminder ahead of the notice date in the contract.",
           _rx(r"ต่อ(?:อายุ|สัญญา|สมาชิก)[ก-๙\s\d,.]{0,44}?(?:อัตโนมัติ|เอง)", r"(?:ทดลอง|ฟรี)" + G + r"{0,50}?(?:ตัด(?:เงิน|บัตร)|เรียกเก็บ|หักเงิน|คิดเงิน)" + G + r"{0,20}?(?:อัตโนมัติ|ทันที|รายปี)?", r"(?:ถือว่า|ให้)" + G + r"{0,20}?ต่อ(?:อายุ|สัญญา)" + G + r"{0,30}?(?:อัตโนมัติ|คราวละ|อีก)", r"หัก(?:เงิน|บัญชี|บัตร)" + G + r"{0,15}?(?:อัตโนมัติ|ทุกเดือน)",
               r"\bauto(?:matic(?:ally)?)?[- ]?renew\w*\b", r"\brenews? automatically\b", r"\bsuccessive (?:\w+[- ])?(?:terms|periods)\b", r"\brecurring (?:charge|payment|billing)\b"),
           skip=_rx(r"ไม่ต้องผูกบัตร|ไม่(?:คิด|ตัด|หัก|เรียกเก็บ)(?:เงิน|บัตร)")),
    Clause("share_data", 3, 6, True, "", "ข้อมูลของคุณถูกส่งต่อให้คนอื่น", "ถามว่าส่งให้ใครบ้าง เพื่ออะไร และขอปิดเรื่องโฆษณา",
           "Your data is passed to others", "Ask who gets it and why, and turn off the advertising part.",
           _rx(r"(?:เปิดเผย|ส่งต่อ|แบ่งปัน|แชร์|โอน|ขาย)" + G + r"{0,40}?(?:ข้อมูล)" + G + r"{0,60}?(?:บุคคลภายนอก|บุคคลที่สาม|พันธมิตร|บริษัทในเครือ|คู่ค้า|ผู้โฆษณา)", r"ข้อมูล" + G + r"{0,40}?(?:เปิดเผย|ส่งต่อ|แบ่งปัน|แชร์|ขาย)" + G + r"{0,40}?(?:บุคคลภายนอก|บุคคลที่สาม|พันธมิตร|บริษัทในเครือ|คู่ค้า|ผู้โฆษณา)",
               r"\b(?:share|sell|disclose|transfer|provide)\b" + G + r"{0,60}?\b(?:data|information)\b" + G + r"{0,50}?\b(?:third part(?:y|ies)|partners|affiliates|advertisers)\b"),
           skip=_rx(r"\b(?:do|does|will|shall|may) not (?:share|sell|disclose)\b", r"\bnever (?:share|sell|disclose)\b", r"ไม่(?:เปิดเผย|ส่งต่อ|แบ่งปัน|แชร์|ขาย|โอน)", r"ความลับ|\bconfidential")),
    Clause("secret_forever", 2, 4, True, "you", "ต้องเก็บความลับแบบไม่มีวันจบ", "ขอให้มีจำนวนปี และเว้นเรื่องที่คนรู้อยู่แล้วหรือกฎหมายให้พูด",
           "You must stay silent with no end date", "Ask for a number of years, with exceptions for public facts and what the law lets you say.",
           _rx(r"(?:รักษา|เก็บ|ปกปิด)" + G + r"{0,30}?(?:ความ)?ลับ" + G + r"{0,90}?(?:ตลอดไป|ไม่มีกำหนด|แม้(?:ว่า)?สัญญา" + G + r"{0,20}?สิ้นสุด)", r"\bconfidential\w*\b" + G + r"{0,120}?\b(?:perpetuity|indefinitely|survives? (?:any |the )?terminat\w+|perpetual)\b")),
    Clause("cut_pay", 2, 6, False, "", "เขาหักเงินที่คุณควรได้เอง", "ขอสลิปทุกครั้งที่หัก และจดยอดเองคู่กันตั้งแต่เดือนแรก",
           "They can deduct from what you're owed", "Ask for a slip every time and keep your own tally from month one.",
           _rx(r"หัก(?:เงินเดือน|ค่าจ้าง|ค่าแรง|เงินประกัน|ออกจากค่าจ้าง)", r"หัก" + G + r"{0,25}?จาก(?:เงินเดือน|ค่าจ้าง|ค่าแรง)", r"\b(?:deduct|withhold|set[- ]off)\b" + G + r"{0,40}?\b(?:wages?|salary|pay(?:ment)?s?|fees?|amounts?)\b"), skip=_rx(r"ภาษี|ประกันสังคม|\btax\b")),
    Clause("pay_late", 1, 4, False, "", "ได้เงินช้า หรือได้เมื่อเขาพอใจ", "ขอวันจ่ายเป็นวันที่ และมัดจำก่อนเริ่ม",
           "You are paid late, or only when they are satisfied", "Ask for a payment date and a deposit before you start.",
           _rx(r"(?:ชำระ|จ่าย)(?:เงิน|ค่าจ้าง)?" + G + r"{0,40}?ภายใน\s*(?:6\d|7\d|9\d|1[2-9]\d)\s*วัน", r"(?:ชำระ|จ่าย)" + G + r"{0,40}?(?:เมื่อ|หลัง)" + G + r"{0,15}?(?:พอใจ|ลูกค้าของ|ได้รับเงินจาก)", r"\bnet[- ]?(?:60|75|90|120)\b", r"\bpaid? (?:only )?(?:when|if|upon)\b" + G + r"{0,30}?\b(?:satisfied|receives? payment|client pays)\b")),
    Clause("watch_you", 2, 5, True, "them", "เขาตรวจหรือดูคุณได้ตลอด", "ถามว่าดูอะไร เก็บนานแค่ไหน และแยกเครื่องส่วนตัวออก",
           "They can watch or inspect you", "Ask what they see and how long they keep it, and keep personal devices apart.",
           _rx(r"(?P<v>ตรวจสอบ|เข้าถึง|ติดตาม|บันทึก|ตรวจค้น|เข้า(?:ไป)?ตรวจ|เข้าไปใน)" + G + r"{0,40}?(?:อุปกรณ์ส่วนตัว|โทรศัพท์|อีเมล|การใช้งาน|ตำแหน่ง|กระเป๋า|ที่พัก|ห้อง|บ้าน)" + G + r"{0,40}?(?:" + _ANYTIME + r"|ได้)", r"\b(?P<v2>monitor|inspect|search|enter)\b" + G + r"{0,50}?\b(?:devices?|emails?|communications|premises|location|belongings)\b"),
           skip=_rx(r"\bwith (?:\d+ \w+|\w+ hours?|prior|reasonable) (?:\w+ )?notice\b", r"(?<!ไม่ต้อง)(?<!ไม่)(?<!จำเป็นต้อง)(?<!มิต้อง)แจ้ง(?:ให้ทราบ)?ล่วงหน้า")),
    Clause("far_court", 2, 4, False, "", "มีเรื่องแล้วต้องไปว่ากันในที่ของเขา", "ถามค่าเดินทางและค่าดำเนินการ แล้วขอที่ใกล้คุณหรือทางออนไลน์",
           "Disputes are settled on their ground", "Ask what it would cost to go there, and for somewhere near you or online.",
           _rx(r"(?:ศาล|อนุญาโตตุลาการ)" + G + r"{0,20}?(?:ใน|ของ|ณ)(?:ประเทศ)?" + G + r"{0,30}?(?:เท่านั้น|แต่เพียงแห่งเดียว)", r"\b(?:binding|mandatory|final) arbitration\b", r"\bexclusive (?:jurisdiction|venue)\b", r"\bcourts? (?:of|in|located in) [A-Z]\w+" + G + r"{0,40}?\bexclusive\b")),
) + DAILY

# ข้อที่คุ้มครองคุณ — เห็นแล้วบอกด้วย จะได้ไม่มีแต่เรื่องน่ากลัว
DOORS: tuple[Clause, ...] = (
    Clause("leave_free", 1, 1, False, "you", "คุณเลิกได้เอง", "", "You can end it yourself", "",
           _rx(r"(?P<v>บอกเลิก|ยกเลิก|เลิกสัญญา|เลิกใช้)" + G + r"{0,60}?(?:" + _ANYTIME + r"|โดยไม่(?:เสีย|มี)ค่า|ล่วงหน้า)", r"\b(?P<v2>cancel|terminate|withdraw|leave|opt out)\b" + G + r"{0,60}?\b(?:at any time|any time|without (?:penalty|charge|a fee)|for free|upon|with \d+ days|by giving)\b")),
    Clause("same_notice", 1, 1, False, "", "แจ้งล่วงหน้าเท่ากันทั้งสองฝ่าย", "", "Both sides give the same notice", "",
           _rx(r"(?:คู่สัญญา)?(?:ฝ่ายใด(?:ฝ่ายหนึ่ง)?|ทั้งสองฝ่าย)" + G + r"{0,60}?(?:บอกเลิก|เลิกสัญญา|ยกเลิก)" + G + r"{0,60}?(?:ล่วงหน้า|วัน)", r"\beither party\b" + G + r"{0,60}?\bterminat\w+\b" + G + r"{0,80}?\b(?:notice|days)\b")),
    Clause("cap", 1, 1, False, "", "มีเพดานความรับผิด", "", "Liability has a cap", "",
           _rx(r"รับผิด" + G + r"{0,40}?(?:ไม่เกิน|สูงสุดไม่เกิน)", r"\bliabilit\w+\b" + G + r"{0,80}?\b(?:exceed|limited to|capped at)\b")),
    Clause("paid", 1, 1, False, "", "เขียนไว้ว่าได้เงินเมื่อไหร่", "", "It says when you are paid", "",
           _rx(r"(?:ชำระ|จ่าย)(?:เงิน|ค่าจ้าง|ค่าตอบแทน)?" + G + r"{0,60}?(?:ภายใน\s*\d+\s*วัน|งวด(?:ที่)?|ล่วงหน้า|มัดจำ|ทุกวันที่|ก่อนเริ่ม)", r"\bpa(?:y|id|yment)\b" + G + r"{0,60}?\b(?:within \d+ days|net[- ]?\d+|up ?front|milestones?|upon (?:delivery|receipt|signing)|deposit)\b")),
    Clause("data_out", 1, 1, False, "", "ขอลบข้อมูลของตัวเองได้", "", "You can have your data deleted", "",
           _rx(r"(?:ขอ)?ลบ(?:ข้อมูล|บัญชี)" + G + r"{0,30}?(?:ได้|ของคุณ|ของท่าน)", r"\b(?:delete|erase|removal of)\b" + G + r"{0,30}?\b(?:your|personal) (?:data|information|account)\b")),
    Clause("no_sell", 1, 1, False, "", "บอกว่าไม่ขายหรือไม่ส่งข้อมูลให้คนอื่น", "", "It says your data isn't sold or shared", "",
           _rx(r"ไม่(?:ขาย|แชร์|เปิดเผย|ส่งต่อ|แบ่งปัน)" + G + r"{0,20}?ข้อมูล", r"\b(?:do not|don'?t|never|will not) (?:sell|share|disclose)\b" + G + r"{0,30}?\b(?:data|information)\b"), neg=False),
)
