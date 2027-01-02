"""ชุดความรู้ที่ระบบเคยไม่รู้ — แต่ละเรื่องเคยได้คำตอบกลาง ("ขอเรียงเรื่องนี้ให้เห็นเป็นขั้นก่อน") ความเสี่ยง 0/100

ไฟล์เดียว เพิ่มเรื่องใหม่ได้โดยไม่ต้องแก้ kernel: core/kernel_voice.py อ่าน PACK แล้วสร้างหัวข้อให้เอง
(ไทยใน TOPICS · อังกฤษใน EN_TOPIC · ด่วนเข้า _URGENT_TOPICS · คะแนนเข้า _TOPIC_RISK)

แต่ละเรื่อง: ชื่อหัวข้อ · regex (ไทย|อังกฤษ) · ความเสี่ยง · ด่วนไหม · คำตอบไทย (เปิด, ขั้น ≤3, คำถาม) · คำตอบอังกฤษ
เขียนเองจากแนวทางสาธารณะ (WHO · กรมควบคุมโรค · ศูนย์พิษวิทยารามาธิบดี · พ.ร.บ.คุ้มครองแรงงาน · สคบ.) — ไม่แทนแพทย์/ทนาย
เบอร์ที่ใช้: 1669 ฉุกเฉิน · 191 ตำรวจ · 1367 ศูนย์พิษวิทยา · 1300 พม. · 1694 กรมการจัดหางาน · 1441 AOC · 1546 แรงงาน · 1166 สคบ. · 1167 สภาทนายความ · 1600 เลิกบุหรี่ · 1165 ยาเสพติด · 1323 สุขภาพจิต · 1663 ท้องไม่พร้อม
"""
from __future__ import annotations

import re
from core import firework_dud as _fw
from core import teacher_claims as _tc
from core.knowledge_pack_daily import DAILY
from core.hotlines import EMS_TH, MENTAL_TH  # เบอร์ช่วยเหลือ: แก้ที่ core/hotlines.py ที่เดียว

_EMS_EN = f"call emergency services now ({EMS_TH} in Thailand, 911 in the US, 112 in Europe, 999 in the UK)"
_EMS_EN_CAP = "C" + _EMS_EN[1:]


# ── คำชวนไปทำงานต่างประเทศที่เป็นกับดัก · ข้อความเรียกค่าไถ่ถึงญาติ (เคสกระบี่ ธ.ค. 2569) ──────────────────
# จับจาก "แนวคิด" ไม่ใช่ประโยค: งาน × ต่างประเทศ × สัญญาณกับดัก (แรง ≥ 1 หรือ อ่อน ≥ 2 อย่างที่ต่างกัน)
# สัญญาณอ่อนอย่างเดียว (บริษัทออกค่าตั๋วให้) เป็นเรื่องปกติของงานจริง — ต้องมีอย่างที่สองถึงนับ
# tests/test_job_lure_ransom.py: ข้อความที่ต้องจับ · งานปกติ เรือเที่ยว ข่าว ไถ่ถอนของ ประกันตัว ที่ต้องไม่จับ
# \A นำหน้ากฎที่เป็น "มีครบทุกชิ้นไม่ว่าตรงไหน": ตัวประกอบ RX ด้านล่างเลื่อนจุดเริ่มทีละตัวอักษร ([\s\S]*?) แล้วไล่หาใหม่ทั้งข้อความ
# ถ้ามีครบก็เห็นจากต้นข้อความอยู่แล้ว ดูครั้งเดียวพอ ผลเท่าเดิมแต่เบากว่ามาก
_FROM_START = r"\A"


def _all(*parts: str) -> str:
    return "".join(r"(?=[\s\S]*?(?:" + p + r"))" for p in parts)


def _any_two(*parts: str) -> str:
    return "|".join(_all(a, b) for i, a in enumerate(parts) for b in parts[i + 1:])


_LURE_JOB = (r"ทำงาน|ชวนไปเป็น|สตรีมเมอร์|ไลฟ์สด|นางแบบ|นักแปล|ล่าม|แอดมิน|(?<!ดู)งาน(?!ประชุม|สัมมนา|แต่ง|บวช|ศพ|วัด|เลี้ยง|อดิเรก|บ้าน)|จ้าง|เงินเดือน|รายได้"
             r"|\b(?:jobs?|work(?:ing)?|position|employment|hired?|recruit\w*|vacanc\w*)\b"
             r"|အလုပ်|လစာ|চাকরি|কাজ|বেতন|ວຽກ|ເງິນເດືອນ|ការងារ|ធ្វើការ|ប្រាក់ខែ"   # พม่า เบงกาลี ลาว เขมร
             r"|\b(?:việc|làm việc|công việc|tuyển|lương)\b|\b(?:kerja|lowongan|loker|gaji)\b|\b(?:trabaho|csr)\b"   # เวียดนาม อินโด/มาเลย์ ตากาล็อก
             r"|工作|招聘|高薪|务工|打工|月薪")                                                                    # จีน
# พม่า ลาว เขมร กัมพูชา เป็นสัญชาติได้ ("แรงงานพม่า นายจ้างยึดพาสปอร์ต" คือคนที่ทำงานอยู่แล้ว) — นับเป็นปลายทางเมื่อมี ไป/ที่/ฝั่ง/ใน นำหน้า
_NATION = (r"(?:ไป|ที่|ฝั่ง|ข้าม(?:ไป)?|ใน|แถว)\S{0,6}?(?:พม่า|เมียนมา|ลาว|เขมร|กัมพูชา)"
           r"|(?<!แรง)(?<!คน)งาน\S{0,12}?(?:พม่า|เมียนมา|ลาว|เขมร|กัมพูชา)")   # "งานแอดมินกัมพูชา" (โฆษณารับสมัครไม่มี ไป/ที่)
_NATION_EN = r"\b(?:in|to|into|across|inside)\s+(?:the\s+)?(?:myanmar|burma|cambodia|laos|thailand)\b"
_LURE_PLACE = (r"ต่างประเทศ|เมืองนอก|รัสเซีย|ยูเครน|เขตสงคราม|พื้นที่สู้รบ|แม่สอด|ฝั่งโน้น|มาเลเซีย|มาเลย์|ฝั่งมาเล|ปอยเปต|เมียวดี|ท่าขี้เหล็ก|สามเหลี่ยมทองคำ|ชายแดน|ข้ามแดน|ดูไบ|ไต้หวัน|เกาหลี|ญี่ปุ่น|สิงคโปร์|"
               + _NATION + r"|\b(?:abroad|overseas|malaysia|myawaddy|poipet|sihanoukville|golden triangle|dubai|russia|ukraine|war zone|mae sot)\b|\bacross the border\b|\bnear the border\b|" + _NATION_EN
               + r"|မလေးရှား|ထိုင်း|နိုင်ငံခြား|နယ်စပ်|মাল\S{0,3}শি|থাইল্যান্ড|বিদেশ|সীমান্ত|ມາເລເຊຍ|ປະເທດໄທ|ຝັ່ງໄທ|ໄປໄທ|ຕ່າງປະເທດ|ម៉ាឡេស៊ី|ថៃ|បរទេស|ព្រំដែន"
               r"|\b(?:campuchia|lào|thái lan|nước ngoài|biên giới|kamboja|luar negeri|myanmar|cambodia|laos|thailand)\b"
               r"|柬埔寨|缅甸|缅北|老挝|泰国|迪拜|境外|国外|出境|妙瓦底|西港|园区|ตะวันออกกลาง|แอฟริกา|\b(?:middle east|west africa)\b")
_LURE_HOTSPOT = (r"ปอยเปต|เมียวดี|แม่สอด|ฝั่งโน้น|ชายแดน|สามเหลี่ยมทองคำ|ท่าขี้เหล็ก|สีหนุ|柬埔寨|缅甸|缅北|老挝|妙瓦底|西港|园区|\b(?:campuchia|kamboja|lào)\b|" + _NATION
                 + r"|\b(?:myawaddy|poipet|golden triangle|sihanoukville|border|mae sot)\b|" + _NATION_EN.replace("|thailand", ""))
# สัญญาณแรง: ไม่ต้องใช้เอกสาร · ฝาก/ยึดพาสปอร์ต · ขึ้นเรือหรือข้ามแดนนอกด่าน · ห้ามบอกใคร · มารับตอนกลางคืน · งานแอดมินที่ชายแดน
_LURE_STRONG = (
    r"ไม่ต้อง(?:ใช้|มี|ทำ|ถือ)?\S{0,4}?(?:พาสปอร์ต|หนังสือเดินทาง|วีซ่า|เอกสาร|ใบอนุญาต)",
    # ส่งพาสปอร์ตให้ "เก็บไว้ก่อน" ตอนยังไม่ได้ไป · นายจ้างยึดไว้แล้ว = คนที่ทำงานอยู่ (หัวข้อแรงงาน/trafficking เดิม)
    r"(?:ส่ง|ให้|ฝาก|เอา)(?:พาสปอร์ต|หนังสือเดินทาง|บัตรประชาชน)(?:ให้)?\S{0,10}?(?:เก็บ|ถือ|ไว้)|(?:นายหน้า|เขา|เอเจนซี่)\S{0,10}?(?:จะ)?(?:ขอ)?(?:เก็บ|ถือ)(?:พาสปอร์ต|หนังสือเดินทาง)",
    r"(?:นัด|ให้|พา|จะ)\S{0,4}?(?:ขึ้น|ลง|นั่ง)เรือ|ข้ามทางเรือ|(?:ไป|ข้าม)ทางเรือ|ลงเรือ(?:ที่|คืน|ตอน)",
    r"ทางธรรมชาติ|ข้ามทางป่า|ไม่(?:ต้อง)?ผ่านด่าน|หลบด่าน|(?:รถ|คน)มารับ\S{0,6}?ข้าม|พาข้าม(?:แดน|ฝั่ง|ไป)",
    r"(?:ห้าม|อย่า|ไม่ต้อง|บ่ต้อง)บอก(?:ใคร|ที่บ้าน|พ่อ|แม่|ครู|ครอบครัว|ผู้ปกครอง)",
    # งานในเขตสงคราม (ประชาสัมพันธ์ ม.ค. 69: "งานสนับสนุนทหารแนวหลัง ไม่ต้องเข้าพื้นที่สู้รบ")
    _all(r"ทหาร|กองทัพ|กองกำลัง|แนวหลัง|แนวหน้า|(?:ไม่ต้อง|ไม่ได้)\S{0,4}?(?:รบ|สู้รบ|ออกรบ)|\b(?:army|military|soldiers?|front ?line|combat)\b",
         r"รัสเซีย|ยูเครน|เขตสงคราม|พื้นที่สู้รบ|\b(?:russia|ukraine|war zone)\b"),
    # หนี้ค่าเดินทางที่ยึดค่าแรงไว้ (debt bondage)
    r"ยึด(?:เงินเดือน|ค่าแรง)|(?:หัก|เก็บ)(?:เงินเดือน|ค่าแรง)\S{0,6}?จนกว่า|\b(?:keeps?|kept|withhold\w*|holds?) (?:our|my|your|their|her|his) (?:wages|salary|pay)\b",
    # รถตู้มารับไป "ทดสอบงาน/อบรม" ที่ชายแดน · นัดเจอที่ขนส่งแล้วพาข้าม (กรุงเทพธุรกิจ · NPR ธ.ค. 69)
    _all(r"รถตู้|(?:มี)?รถ(?:มา)?(?:รับ|พาไป|พา)|ทดสอบงาน|อบรม|นัด(?:เจอ|รวม)\S{0,6}?(?:ขนส่ง|สถานี)|\b(?:bus station|pick (?:me|us|you|her|him) up|drive (?:me|us|you|her|him)|training)\b", _LURE_HOTSPOT),
    r"(?:มารับ|รับตัว|ไปส่ง)\S{0,12}?(?:ตี\s?[1-5]|ตี(?:หนึ่ง|สอง|สาม|สี่|ห้า)|กลางคืน|ตอนดึก)",
    r"\b(?:no|without (?:a|any)?)\s*(?:passport|visa|papers|documents)\b|\b(?:don'?t|do not|won'?t) need (?:a |any )?(?:passport|visa|papers|documents)\b",
    r"\b(?:keep|hold|take|hand over|give (?:them|him|her))\w* (?:my|your|our|her|his) passports?\b",
    r"\bby (?:small |fishing )?boat\b|\bboat (?:to|across)\b|\b(?:cross|crossing) the border (?:at night|illegally|through)\b",
    r"\b(?:pick|picking) (?:me|us|you|her|him|them) up at night\b|\bdon'?t tell (?:anyone|your family)\b",
    # พม่า เบงกาลี ลาว เขมร: ไม่ต้องใช้พาสปอร์ต · ไปทางเรือ · ห้ามบอกใคร
    r"ပတ်စ?်?ပို့[^\n]{0,8}?မလို|ပတ်စပို့[^\n]{0,8}?မလို|পাসপোর্ট[^\n]{0,8}?(?:লাগবে না|লাগে না|ছাড়া)|ໜັງສືຜ່ານແດນ[^\n]{0,6}?ບໍ່ຕ້ອງ|ບໍ່ຕ້ອງ[^\n]{0,6}?(?:ໜັງສືຜ່ານແດນ|ພາສປອດ)|"
    r"លិខិតឆ្លងដែន[^\n]{0,6}?(?:មិន|អត់)ត្រូវការ|(?:មិន|អត់)ត្រូវការ[^\n]{0,6}?(?:លិខិតឆ្លងដែន|ប៉ាស្ព័រ)",
    r"လှေ|নৌকা|ট্রলার|ເຮືອ|ទូក",
    # วีซ่าท่องเที่ยวไปทำงาน (Kemlu RI · BI ฟิลิปปินส์) · ไม่ต้องใช้พาสปอร์ต/ข้ามแดนผิดทาง ในภาษาเวียดนาม อินโด ตากาล็อก จีน
    r"วีซ่า(?:ท่องเที่ยว|เที่ยว|นักท่องเที่ยว)|\b(?:tourist|visit(?:or)?) visa\b|\bvisa (?:kunjungan|turis|wisata)\b|\bturista lang\b|\bescort\w* (?:sa |through |at )?(?:the )?immigration\b|旅游签|商务签",
    r"\bkhông cần (?:hộ chiếu|passport|giấy tờ)\b|đã có người lo|vượt biên|đường mòn|\btanpa paspor\b|\bpaspor\b[^\n]{0,12}?\b(?:ditahan|dipegang|dititipkan)\b|jalur tikus|"
    r"\bwalang (?:pasaporte|passport)\b|偷渡|不用护照|免护照|不需要护照|护照[^\n]{0,6}?(?:保管|收走|交给)|走小路|走山路",
    r"ဘယ်သူ့ကိုမှ\s?မပြော|কাউকে\s?(?:বলবে|বলো|বলবেন|জানাবে)\s?না|ຢ່າບອກໃຜ|កុំប្រាប់អ្នកណា",
    # งานที่ศูนย์หลอกลวงใช้ชวน (UNODC · PAOCC ฟิลิปปินส์: CSR นางแบบ นักแสดง) + งานแบบใหม่ (ไลฟ์สด แปลภาษา เทรด IT)
    _all(r"แอดมิน|พิมพ์ข้อความ|คีย์ข้อมูล|ตอบแชท|ดูแลลูกค้า|เซลล์ออนไลน์|คอลเซ็นเตอร์|เทเลเซลล์|คาสิโน|เว็บพนัน|นักแปล|ล่าม|ไลฟ์สด|สตรีมเมอร์|นางแบบ|นักแสดง|เทรดเดอร์|การตลาดออนไลน์|โปรแกรมเมอร์"
         r"|\b(?:data entry|customer service|csr|typing|chat (?:support|agent)|online sales|call cent(?:er|re)|admin|casino|social media|translator|interpreter|live ?stream\w*|streamer|model(?:ing)?|actor|actress|crypto|trader|it support|programmer)\b"
         r"|客服|打字|翻译|主播|直播|模特|博彩|赌场", _LURE_HOTSPOT),
)
# สัญญาณอ่อน: ไปฟรี/ไม่เสียค่าใช้จ่าย · คนชวนทางแชทหรือโซเชียล · เร่งให้รีบไป · เงินดีเกินงาน · ไม่รู้ชื่อบริษัท · ปลายทางเป็นจุดเสี่ยง
_LURE_WEAK = (
    r"ไม่ต้องเสีย(?:ค่า|เงิน|ตังค์|สักบาท)|ไม่มีค่าใช้จ่าย|(?:ไป|เดินทาง|บิน)ฟรี|ฟรีหมด|ฟรีทุกอย่าง|ออกค่า(?:ตั๋ว|เดินทาง|ใช้จ่าย|เครื่องบิน|รถ)|"
    r"จ่ายค่า(?:ตั๋ว|เดินทาง)ให้|หักจากเงินเดือน|หักเงินเดือน|\blends? (?:us|me|them|her|him) (?:the )?(?:airfare|ticket|flight)\b"
    r"|\bfree (?:travel|flights?|tickets?|accommodation|housing)\b|\btravel (?:is )?paid\b|\bno (?:fees?|cost|charge)\b|\bpay nothing\b"
    r"|\b(?:they|he|she|company|agent|employer)(?:'ll| will)? pay (?:for )?(?:the|my|your|our|her|his) (?:flight|ticket|travel|trip)\b|\b(?:repay|deducted) (?:it )?from (?:my |your |our |the )?salary\b",
    r"ทัก(?:ไลน์|เฟซ|แชท|มา)|(?:จาก|ทาง|ใน)(?:เฟซ\S*|ไลน์|ติ๊กต็อก|tiktok|เทเลแกรม|telegram|เน็ต|โซเชียล|แชท)|คุยในเน็ต"
    r"|\b(?:on|via|through) (?:whatsapp|facebook|telegram|tiktok|line|instagram|wechat)\b",
    r"รีบ(?:ไป|ตัดสินใจ|ตอบ)|ภายใน\s*\S{1,4}\s*วัน|พรุ่งนี้|คืนนี้|\b(?:this week|right away|tonight|tomorrow|within \d+ days)\b",
    r"เงินดี|รายได้ดี|เงินเดือน\s*(?:\d|ห้าหมื่น|สี่หมื่น|สามหมื่น)|\bhigh (?:salary|pay)\b|\$\s?\d{3,}|\b\d{3,}\s*(?:a|per) month\b",
    r"အခမဲ့|ပိုက်ဆံ\s?မကုန်|ফ্রি|বিনা\s?খরচ|টাকা\s?লাগবে\s?না|ຟຣີ|ບໍ່ເສຍຄ່າ|ឥតគិតថ្លៃ|ហ្វ្រី",
    r"လစာ\s?(?:ကောင်း|များ)|বেতন\s?(?:অনেক|ভালো|বেশি)|ເງິນເດືອນ\s?(?:ດີ|ສູງ)|ប្រាក់ខែ\s?(?:ខ្ពស់|ច្រើន)",
    r"việc nhẹ,? lương cao|\bgaji (?:besar|tinggi|fantastis)\b|高薪|月薪\s?\d|\$\s?\d,?\d{3}",
    r"ไม่ต้องมีประสบการณ์|ไม่(?:ต้อง|จำกัด)(?:ใช้|มี)?วุฒิ|\bno (?:experience|qualifications?|degree)\b|không cần (?:kinh nghiệm|bằng cấp|ngoại ngữ)|tanpa (?:pengalaman|kualifikasi)|无需经验|无经验|零基础",
    r"bao ăn ở|bao ăn,? ở|miễn phí vé|lo vé|đưa đón|tiket (?:gratis|ditanggung)|gratis tiket|biaya ditanggung|libreng (?:pamasahe|tiket)|包吃包住|报销机票|免费机票|机票报销|专人接送|免费旅游|商务考察",
    r"\b(?:zalo|telegram|tiktok|facebook|whatsapp)\b|飞机|电报|微信|抖音",
    r"ไม่(?:รู้|บอก)ชื่อบริษัท|\b(?:won'?t|didn'?t) (?:say|tell me) the company\b",
    # ไม่ต้องผ่านราชการ/กรมการจัดหางาน · ทางลัด · ค่าดำเนินการก่อนไป (กรมการจัดหางาน: นายหน้าเถื่อน)
    r"ไม่ต้อง(?:ผ่าน|ไป)?\S{0,8}?(?:ราชการ|กรมการจัดหางาน|จัดหางาน)|ทางลัด|ค่าดำเนินการ|ค่าหัวคิว|\b(?:processing|placement) fee\b|\bskip (?:the )?(?:official|government)\b",
    r"นัด(?:เจอ|รวม)\S{0,6}?(?:ขนส่ง|สถานี)|\bbus station\b",
    _LURE_HOTSPOT,
)
_LURE_RX = _FROM_START + _all(_LURE_JOB, _LURE_PLACE) + r"(?:" + "|".join(r"(?=[\s\S]*?(?:" + s + r"))" for s in _LURE_STRONG) + "|" + _any_two(*_LURE_WEAK) + r")"

# ญาติถูกเรียกเงินแลกกับการปล่อยตัว: เรียกเงิน × แลกกับปล่อย/ให้กลับ × คนในครอบครัว (× ถูกกักตัว/นายหน้า/รูปหรือคลิป)
_RANSOM_DEMAND = (r"ค่าไถ่|ไถ่ตัว|ค่าตัว|เอาเงิน\S{0,14}?(?:ไป|มา)(?:วาง|ส่ง|ให้)|เรียก(?:เงิน|ค่า)|(?:ให้|ต้อง)\S{0,8}?(?:โอน|จ่าย|ส่งเงิน)|โอน(?:เงิน)?มา|(?:ถ้า|หาก)ไม่(?:จ่าย|โอน)|(?:จ่าย|โอน|ส่งเงิน)มา"
                  r"|\bransom\b|\b(?:send|pay|wire|transfer)\b|\bwants? money\b|ငွေ\s?လွှဲ|ပိုက်ဆံ\s?ပို့|ပြန်ပေးငွေ|টাকা\s?পাঠা|বিকাশ|মুক্তিপণ|ໂອນ|ຄ່າໄຖ່|ផ្ញើលុយ|ផ្ទេរលុយ|ថ្លៃលោះ|tiền chuộc|chuyển (?:tiền|khoản)|gửi tiền|\btebusan\b|kirim uang|\btransfer\b|\btubos\b|magpadala ng pera|赎金|赎人|转账|打钱|汇款|USDT|คริปโต|บิตคอยน์|\b(?:usdt|crypto|bitcoin)\b|\b\d[\d,]*\s*(?:taka|baht|ringgit|kyat|dollars)\b")
_RANSOM_RELEASE = (r"(?:ถึงจะ|จึงจะ|แล้วจะ|ค่อย)(?:ปล่อย|ให้กลับ|ให้ขึ้นฝั่ง|ส่งกลับ)|(?:ถ้า|หาก)(?:ยัง)?อยาก(?:เห็น|เจอ)\S{0,8}?(?:อีก|กลับ)|(?:ถ้า|หาก)(?:บอก|แจ้ง)ตำรวจ\S{0,8}?(?:จะ)?(?:ทำร้าย|ฆ่า|ไม่ได้เจอ)|ห้ามวางสาย|ไม่งั้น\S{0,6}?(?:ปล่อย|ให้กลับ|ทำร้าย|ฆ่า|ขาย)|"
                   r"(?:ถ้า|หาก)ไม่(?:จ่าย|โอน)\S{0,20}?(?:ไม่ให้|ไม่ปล่อย|จะทำร้าย|จะขาย)|ไม่(?:ยอม)?ปล่อย|ไม่ให้(?:กลับ|ขึ้นฝั่ง|ออก)|ค่าไถ่|ไถ่ตัว|"
                   r"ไม่งั้น[^\n]{0,12}?(?:ไม่ได้(?:เห็นหน้า|เจอ|กลับ)|จะขาย|จะทำร้าย)|(?:ถ้า|หาก)ไม่(?:จ่าย|โอน)[^\n]{0,12}?(?:จะขาย|จะทำร้าย|ไม่ได้(?:เห็นหน้า|เจอ|กลับ))"
                   r"|\bwon'?t (?:release|let (?:him|her|them) (?:go|leave|come))|\b(?:to|before|until) (?:they )?(?:release|let) (?:him|her|them)\b"
                   r"|\blet (?:him|her|them) go\b|\bransom\b|\bor (?:else|they(?:'ll| will) (?:hurt|sell))\b|\bnever see (?:him|her|them) again\b"
                   r"|\bor (?:he|she|they)(?:'ll| will)? (?:gets?|be) (?:hurt|killed)\b|\bdon'?t (?:call|tell) (?:the )?police\b|\bstay on the (?:phone|line)\b"
                   r"|ပြန်ပေးဆွဲ|ပြန်ပေးငွေ|လွှတ်ပေး|ပြန်လွှတ်|মুক্তিপণ|ছেড়ে\s?দে|ছাড়ব|ছাড়বে|মুক্তি\s?দে|ປ່ອຍ|ຄ່າໄຖ່|ដោះលែង|ថ្លៃលោះ"
                   r"|tiền chuộc|mới (?:thả|cho về)|không (?:thả|cho về)|\b(?:dilepas|dibebaskan|dilepaskan)\b|pakakawalan|palalayain|pauuwiin|放人|才放|不放|赎人|放回")
_RANSOM_KIN = (r"ลูก(?!ค้า|น้อง|หนี้|จ้าง|ทีม)|น้อง|พี่|พ่อ(?!ค้า)|แม่(?!ค้า|น้ำ)|สามี|ภรรยา|ผัว|เมีย|แฟน|หลาน|ญาติ|ลุง|ป้า|ปู่|ย่า|ยาย|ครอบครัว|บ่าว"
               r"|\b(?:my|our|your) (?:son|daughter|brother|sister|husband|wife|father|dad|mother|mom|mum|cousin|nephew|niece|uncle|aunt|relative|boyfriend|girlfriend|child|kid)\b"
               r"|သား|သမီး|ညီ|မောင်|အစ်ကို|ယောက်ျား|ခင်ပွန်း|ছেলে|মেয়ে|ভাই|স্বামী|বাবা|ລູກ|ນ້ອງ|ອ້າຍ|ຜົວ|កូន|ប្អូន|បង|ប្តី"
               r"|\b(?:con trai|con gái|con|em|chồng|vợ|bố|mẹ|cháu|anak|adik|kakak|suami|istri|ayah|ibu|kapatid|asawa|tatay|nanay|pamangkin)\b"
               r"|儿子|女儿|弟弟|哥哥|妹妹|姐姐|老公|丈夫|妻子|老婆|爸|妈|孩子")
_RANSOM_HELD = (r"อยู่กับ(?:เขา|มัน|พวก|กู|เรา)|จับตัว|ถูกมัด|โดนมัด|มัดไว้|ห้ามแจ้งตำรวจ|อย่า(?:บอก|แจ้ง)ตำรวจ|อยู่ในมือ|(?:ถูก|โดน)(?:ขัง|กักตัว|กักขัง|จับ|ควบคุมตัว|ทำร้าย|ซ้อม)|ขังไว้|ติดหนี้ค่า(?:เดินทาง|นายหน้า|เรือ|หัว)|"
                r"นายหน้า|นายจ้าง|ส่ง(?:รูป|คลิป)|คลิป|เบอร์(?:ต่างประเทศ|มาเลเซีย|มาเลย์|กัมพูชา|พม่า)|ไปทำงาน|ค่าไถ่|ไถ่ตัว"
                r"|\bis with them\b|\bwith us\b|\bwe have (?:your|ur)\b|\b(?:they|we) (?:have|got) (?:him|her|them|your)\b|\btied up\b|\bdebt\b|\b(?:tell|call) (?:the )?police\b|\bheld\b|\blocked\b|\bcaptive\b|\bkidnap\w*|\bowes?\b|\bboss\b|\bagent\b|\brecruiter\b|\bvideo\b|\bphoto\b|\babroad\b"
                r"|\bin (?:malaysia|cambodia|myanmar|thailand|laos)\b|\bransom\b"
                r"|ဖမ်း|ချုပ်|လက်ထဲ|ပွဲစား|ပြန်ပေး|আটক|বন্দি|আমাদের কাছে|দালাল|মুক্তিপণ|ຖືກກັກ|ຖືກຂັງ|ນາຍໜ້າ|ຄ່າໄຖ່|ឃុំ|ចាប់|ក្នុងដៃ|មេខ្យល់|ថ្លៃលោះ"
                r"|bị (?:giữ|bắt|nhốt|giam)|đang ở chỗ|\bnợ\b|tiền chuộc|\b(?:disekap|ditahan|dikurung|ditawan|utang|hutang|bersama kami)\b|hawak namin|nakakulong|kinulong|\butang\b"
                r"|扣押|扣留|被关|关押|在我们手上|在我们这|欠|赎金")
_RANSOM_RX = _FROM_START + _all(_RANSOM_DEMAND, _RANSOM_RELEASE, _RANSOM_KIN, _RANSOM_HELD)

# คนที่ถูกตำรวจปลอมสั่งให้จัดฉากว่าถูกลักพาตัว (เรียกค่าไถ่เสมือน: Thai PBS · อินโฟเควสท์ · PPTV 2567–69)
# แก๊งสั่งให้ซ่อนตัว ตัดขาดครอบครัว แล้วถ่ายคลิปตัวเองเหมือนโดนจับ เอาไปเรียกเงินพ่อแม่ = สั่งถ่ายคลิปแบบถูกจับ × กดดัน/อ้างเจ้าหน้าที่/ให้ซ่อน
# คนถูกสั่งให้ถ่ายตัวเอง ("ส่งรูปลูกถูกมัดมา" คือสิ่งที่พ่อแม่ได้รับ → kp_ransom_family)
_STAGED_FILM = (r"(?:ให้|สั่ง|บอกให้|ต้อง)\S{0,12}?(?:ถ่าย|อัด)\S{0,6}?(?:คลิป|วิดีโอ|วีดีโอ|รูป)[^\n]{0,30}?(?:จับตัว|ลักพาตัว|ลักพา|มัด|ตัวประกัน|(?:ถูก|โดน)(?:จับ|ทำร้าย|ซ้อม))"
                r"|จัดฉาก[^\n]{0,12}?(?:ลักพาตัว|จับตัว|(?:ถูก|โดน)จับ)|แกล้ง(?:ทำ)?(?:เป็น|ว่า)?\S{0,4}?(?:ถูก|โดน)(?:จับตัว|ลักพาตัว|จับ)"
                r"|\b(?:film|record|video|photograph|take (?:a )?(?:photo|picture|video|selfie)s? of) (?:myself|yourself|herself|himself|themselves)\b[^\n]{0,40}?\b(?:tied up|kidnapped|hostage|abducted|being held|beaten)\b"
                r"|\b(?:fake|stage)\w* (?:my own |your own |a |her own |his own )?kidnapping\b|\bpretend\w* (?:to be |i was |i'?m |she was |he was )?kidnapped\b")
_STAGED_PRESS = (r"ตำรวจ|เจ้าหน้าที่|ไปรษณีย์|ดีเอสไอ|ปปง|ห้าม(?:ติดต่อ|บอก)|ไม่ให้(?:บอก|ติดต่อ)|ปิด(?:มือถือ|โทรศัพท์|เครื่อง)|โรงแรม|ซ่อนตัว|หลบ"
                 r"|\b(?:police|officer|agent|hide|hiding|hotel|don'?t tell|not (?:to )?tell|turn off (?:my|your) phone)\b")
_STAGED_RX = _FROM_START + _all(_STAGED_FILM, _STAGED_PRESS)

# ไม่ใช่เรื่องของผู้ใช้: เรื่องแต่ง (ไม่มีข้อยกเว้น) · ข่าว/บทความที่ไม่มีคนใกล้ตัวอยู่ในเรื่อง
_STORY = r"ในหนัง|หนังเรื่อง|ละคร|นิยาย|ซีรีส์|ในเกม|\b(?:movie|film|novel|plot|tv show|series|video game)\b"
_NEWS = r"ข่าว|บทความ|\b(?:news|article|headline)\b"
_MINE = (r"ฉัน|ผม|หนู|กู|เรา|ลูก|น้อง|แฟน|สามี|ภรรยา|ผัว|เมีย|ญาติ|หลาน|พ่อ|แม่|พี่|เพื่อน"
         r"|\b(?:my|me|i|we|us|our)\b")
_NOT_MINE_KP = r"[\s\S]*?(?:" + _STORY + r")|(?=[\s\S]*?(?:" + _NEWS + r"))(?![\s\S]*?(?:" + _MINE + r"))"

PACK = [
    # ── ด่วน: อันตรายถึงชีวิต ─────────────────────────────────────────────────────────────────────────
    ("kp_heatstroke",
     r"ลมแดด|ฮีท\s?สโตรก|(?:ตัวร้อน|ร้อน)(?:จัด|มาก|จี๋)?[^\n]{0,30}?(?:ไม่มีเหงื่อ|เหงื่อไม่ออก|สับสน|เพ้อ|พูดไม่รู้เรื่อง|ซึม|ชัก|หมดสติ)"
     r"|\bheat ?stroke\b|\b(?:overheat\w*|very hot|in the heat)\b[^\n]{0,40}?\b(?:confused|not sweating|stopped sweating|collapsed|passed out)\b",
     85, True,
     ("ตัวร้อนจัดร่วมกับไม่มีเหงื่อหรือสับสน คือลมแดด (ฮีทสโตรก) — อันตรายถึงชีวิต ต้องลดความร้อนเดี๋ยวนี้",
      [f"โทร {EMS_TH} ตอนนี้ แล้วพาเข้าที่ร่มหรือห้องแอร์ ถอดเสื้อผ้าที่หนาออก",
       "ทำให้ตัวเย็นเร็วที่สุด: ราดหรือเช็ดน้ำเย็นทั้งตัวแล้วเปิดพัดลมเป่า ประคบน้ำแข็งที่คอ รักแร้ ขาหนีบ — ทำต่อจนรถพยาบาลมา",
       "ถ้าสับสนหรือไม่รู้สึกตัว ห้ามป้อนน้ำ (สำลักได้) ยาลดไข้ช่วยไม่ได้ในลมแดด — ถ้ายังรู้สึกตัวดีให้จิบน้ำเย็นทีละน้อย"],
      "ตอนนี้เขายังรู้สึกตัว พูดตอบได้อยู่ไหม?"),
     ("Very hot skin with no sweating or confusion is heat stroke — it can kill, cool them down now.",
      [f"{_EMS_EN_CAP}, then move them into shade or air conditioning and remove heavy clothing.",
       "Cool them as fast as you can: soak or sponge with cold water and fan them, ice packs on the neck, armpits and groin — keep going until help arrives.",
       "If they are confused or unconscious, give nothing to drink; fever medicine doesn't help heat stroke."],
      "Are they awake and able to answer you right now?")),

    ("kp_methanol",
     r"^(?=[\s\S]*(?:(?:เหล้า|สุรา)(?:ขาว)?(?:เถื่อน|ต้ม|ขาวปลอม|ปลอม|ไม่มียี่ห้อ|หมักเอง)|เมทานอล|ยาดองเถื่อน"
     r"|\b(?:methanol|moonshine|bootleg (?:alcohol|liquor|spirits?|vodka)|homemade (?:alcohol|liquor)|counterfeit (?:alcohol|vodka|liquor))\b))"
     r"(?=[\s\S]*(?:ตา(?:พร่า|มัว|บอด)|มองไม่(?:เห็น|ชัด)|ปวดท้อง|หอบ|อาเจียน|ซึม|ชัก|เวียนหัว|หมดสติ|หายใจ"
     r"|\b(?:blurr\w*|vision|can'?t see|vomit\w*|breath\w*|drowsy|seizure|passed out|belly pain|stomach pain)\b))",
     85, True,
     ("ตาพร่า ปวดท้อง หอบ หรือซึม หลังดื่มเหล้าเถื่อน อาจเป็นพิษเมทานอล — รักษาได้ถ้าถึงมือแพทย์เร็ว อย่ารอให้หายเอง",
      [f"โทร {EMS_TH} หรือไปห้องฉุกเฉินเดี๋ยวนี้ แม้อาการยังน้อย — อาการมักเริ่ม 12–24 ชั่วโมงหลังดื่ม และตาบอดถาวรได้",
       "เอาขวดหรือบอกยี่ห้อ/แหล่งที่ซื้อไปด้วย · บอกทุกคนที่ดื่มขวดเดียวกันให้ไปโรงพยาบาลพร้อมกัน",
       "แพทย์ปรึกษาศูนย์พิษวิทยารามาธิบดี 1367 ได้ 24 ชม. — ห้ามทำให้อาเจียน และห้ามดื่มเหล้าเพิ่มเพื่อ 'แก้'"],
      "ดื่มไปนานกี่ชั่วโมงแล้ว และมีคนอื่นดื่มขวดเดียวกันไหม?"),
     ("Blurred vision, belly pain, fast breathing or drowsiness after bootleg alcohol can be methanol poisoning — it's treatable if you get there fast.",
      [f"{_EMS_EN_CAP} or go to the ER, even if symptoms are mild — they often start 12–24 hours after drinking and blindness can be permanent.",
       "Take the bottle or the brand with you, and tell everyone who drank from the same bottle to go too.",
       "Don't make yourself vomit and don't drink more alcohol to 'treat' it."],
      "How many hours ago did you drink, and did anyone else drink from the same bottle?")),

    ("kp_fever_rash",
     r"(?:ไข้)[^\n]{0,40}?(?:ผื่น|จุดเลือด|จ้ำเลือด|จุดแดง)[^\n]{0,20}?(?:กดไม่จาง|กดแล้วไม่(?:จาง|หาย)|ไม่จาง|ลาม(?:เร็ว)?)|(?:ผื่น|จุดเลือด|จ้ำ)[^\n]{0,20}?(?:กดไม่จาง|กดแล้วไม่(?:จาง|หาย))[^\n]{0,40}?ไข้"
     r"|\b(?:rash|spots)\b[^\n]{0,30}?\b(?:doesn'?t fade|does not fade|won'?t fade|non-?blanching|under (?:a|the) glass)\b|\bnon-?blanching rash\b",
     85, True,
     ("ไข้ร่วมกับผื่นหรือจุดเลือดที่กดแล้วไม่จาง อาจเป็นการติดเชื้อในกระแสเลือดหรือเยื่อหุ้มสมองอักเสบ — นับเป็นชั่วโมง ไปห้องฉุกเฉินเดี๋ยวนี้",
      [f"โทร {EMS_TH} หรือไปห้องฉุกเฉินทันที อย่ารอดูว่าไข้ลงไหม — โดยเฉพาะถ้าซึม คอแข็ง มือเท้าเย็น หรือปวดขามาก",
       "วิธีเช็ค: เอาแก้วใสกดลงบนผื่น ถ้ายังเห็นจุดชัดผ่านแก้ว แปลว่ากดไม่จาง (ผิวคล้ำให้ดูที่ฝ่ามือ ฝ่าเท้า หรือในเปลือกตา)",
       "ไข้ร่วมกับจุดเลือดในช่วงไข้เลือดออกระบาดก็ต้องให้แพทย์ดูวันนี้ — ห้ามกินแอสไพรินหรือไอบูโพรเฟน"],
      "ตอนนี้ยังตื่นดี ตอบสนองปกติไหม และมีอาการคอแข็งหรือซึมไหม?"),
     ("A fever with a rash or spots that don't fade when pressed can be sepsis or meningitis — hours matter, go to the ER now.",
      [f"{_EMS_EN_CAP} or go straight to the ER — don't wait to see if the fever comes down, especially with drowsiness, a stiff neck, cold hands and feet or bad leg pain.",
       "The glass test: press a clear glass on the rash; if you can still see the spots through it, they don't fade (on darker skin, check palms, soles and inside the eyelids).",
       "Avoid aspirin and ibuprofen until a doctor has seen them."],
      "Are they awake and responding normally, and is there a stiff neck or drowsiness?")),

    ("kp_gi_bleed",
     r"(?:อุจจาระ|ถ่าย|อึ)\S{0,6}(?:สี)?ดำ|ถ่ายเป็นเลือด|อาเจียน\S{0,4}(?:เป็นเลือด|สีกาแฟ|สีน้ำตาลเข้ม)|อ้วกเป็นเลือด"
     r"|\b(?:black|tarry) (?:stool|stools|poop|poo)\b|\b(?:vomit\w*|throwing up) (?:blood|coffee[- ]grounds?)\b|\bblood in (?:my|his|her) (?:stool|poop|vomit)\b",
     80, True,
     ("ถ่ายดำเหนียว ถ่ายเป็นเลือด หรืออาเจียนเป็นเลือด/สีกาแฟ อาจเป็นเลือดออกในทางเดินอาหาร — ต้องให้แพทย์ดูวันนี้",
      [f"ถ้าเวียนหัว ใจสั่น หน้ามืด เหงื่อแตก หรือเลือดออกมาก โทร {EMS_TH} ตอนนี้ — นอนราบ อย่าลุกเดินเอง",
       "งดกินและดื่มไว้ก่อนจนแพทย์ตรวจ · บอกแพทย์ถ้ากินยาแก้ปวดกลุ่ม NSAID แอสไพริน ยาละลายลิ่มเลือด หรือดื่มเหล้าประจำ",
       "ยาเม็ดธาตุเหล็กทำให้อุจจาระดำได้ แต่ถ้ามีอาการเวียนหัวหรืออ่อนเพลียร่วมด้วย ให้ไปโรงพยาบาลก่อน แล้วค่อยถามทีหลัง"],
      "ตอนนี้เวียนหัวหรือหน้ามืดไหม และมีใครอยู่ด้วย?"),
     ("Black tarry stools, blood in your stool, or vomiting blood or 'coffee grounds' can mean bleeding in the gut — it needs a doctor today.",
      [f"If you feel dizzy, faint, sweaty or your heart is racing, {_EMS_EN} — lie down and don't walk on your own.",
       "Don't eat or drink until you're seen, and tell the doctor about painkillers like ibuprofen or aspirin, blood thinners, or regular drinking.",
       "Iron tablets can turn stool black, but with dizziness or weakness go in first and ask later."],
      "Are you dizzy or faint right now, and is anyone with you?")),

    ("kp_bp_crisis",
     r"ความดัน\S{0,6}\s?(?:1[89]\d|2\d\d)\s?/\s?(?:1[0-9]\d|9\d)|ความดัน(?:สูง)?(?:มาก|พุ่ง)[^\n]{0,30}?(?:ปวดหัว|ตามัว|ตาพร่า|เจ็บหน้าอก|แขน\S{0,4}อ่อนแรง|พูดไม่ชัด|หายใจลำบาก)"
     r"|\b(?:blood pressure|bp)\b[^\n]{0,12}?\b(?:1[89]\d|2\d\d) ?(?:/|over) ?(?:1[0-9]\d|9\d)\b",
     75, True,
     ("ความดันตั้งแต่ 180/120 ขึ้นไป ถ้ามีอาการร่วม ถือเป็นภาวะฉุกเฉิน",
      [f"นั่งพัก 5 นาทีแล้ววัดใหม่ · ถ้ายังสูงและมีปวดหัวรุนแรง ตามัว เจ็บหน้าอก หายใจลำบาก แขนขาอ่อนแรง หรือพูดไม่ชัด โทร {EMS_TH} ตอนนี้",
       "ถ้าสูงแต่ไม่มีอาการใดเลย ให้โทรปรึกษาโรงพยาบาลหรือไปพบแพทย์วันนี้ — อย่าเพิ่มยาความดันเองหลายเม็ด เพราะลดเร็วเกินไปก็อันตราย",
       "จดตัวเลขกับเวลาที่วัด และยาที่กินวันนี้ ไว้บอกแพทย์"],
      "วัดซ้ำแล้วได้เท่าไร และมีอาการปวดหัว เจ็บหน้าอก หรือแขนขาอ่อนแรงไหม?"),
     ("A blood pressure of 180/120 or higher with symptoms is an emergency.",
      [f"Sit for 5 minutes and measure again. If it's still that high with a severe headache, blurred vision, chest pain, breathlessness, weakness or slurred speech, {_EMS_EN}.",
       "If it's high but you feel fine, call your doctor or go in today — don't take extra doses of your pills, because dropping too fast is dangerous too.",
       "Write down the readings, the times, and what medicines you took today."],
      "What was the second reading, and do you have a headache, chest pain or weakness?")),

    ("kp_child_breath",
     r"(?:(?<!หลาย)(?<!กี่)(?<!สอง)(?<!สาม)(?<!\d)(?<!\d )ลูก(?!โป่ง|ค้า|จ้าง|หนี้|บอล|ชิ้น|เต๋า|ศิษย์|กุญแจ|ปืน|อม|ตา|น้อง|เห็บ)|เด็ก|หลาน)[^\n]{0,20}?(?:หายใจ\S{0,6}(?:วี้ด|ครืด|มีเสียง|หอบ|เร็ว|ลำบาก|ไม่ทัน)|หอบ(?:เหนื่อย)?|อกบุ๋ม|ปากเขียว)(?![^\n]{0,12}?(?:เพราะ|หลัง|ตอน)\S{0,4}?(?:วิ่ง|เล่น|ออกกำลัง|เตะบอล|ว่ายน้ำ|ขึ้นบันได)(?![^\n]{0,20}?(?:ไม่หาย|นาน|ปากเขียว|บุ๋ม|ไม่หยุด)))"
     r"|\b(?:my )?(?:child|kid|son|daughter|toddler|baby|boy|girl)\b[^\n]{0,30}?\b(?:wheez\w*|struggling to breathe|can'?t breathe|breathing (?:fast|hard)|blue lips)\b",
     80, True,
     ("เด็กหายใจมีเสียงวี้ดหรือหอบ ต้องดูสัญญาณอันตรายตอนนี้",
      [f"โทร {EMS_TH} ทันทีถ้าปากเขียว พูดหรือร้องไม่เป็นคำ ซี่โครงบุ๋มตอนหายใจ ซึม หรือกินยาพ่นแล้วไม่ดีขึ้น",
       "ให้นั่งตัวตรงหรือเอนไปข้างหน้า ปลอบให้ใจเย็น · ถ้ามียาพ่นที่หมอสั่ง ใช้ตามขนาดที่หมอบอก",
       "ถ้าไม่มีสัญญาณข้างบน ให้พบแพทย์วันนี้ — หายใจหอบในเด็กเล็กแย่ลงเร็ว โดยเฉพาะตอนกลางคืน"],
      "ตอนนี้ปากเขียวหรือพูด/ร้องไม่ออกไหม?"),
     ("Wheezing or struggling to breathe in a child — check the danger signs now.",
      [f"{_EMS_EN_CAP} if their lips turn blue, they can't speak or cry, the skin pulls in between the ribs, they're drowsy, or the inhaler isn't helping.",
       "Sit them upright or leaning forward and keep them calm; if they have a prescribed inhaler, use it as the doctor told you.",
       "Without those signs, they still need a doctor today — breathing trouble in young children can get worse quickly, especially at night."],
      "Are their lips blue, or are they unable to talk or cry right now?")),

    ("kp_sudden_vision",
     r"(?:มองไม่เห็น|ตามัว|มองไม่ชัด|ตาบอด|เห็นเป็นม่าน|มองเห็นครึ่งเดียว)[^\n]{0,16}?(?:กะทันหัน|ทันที|ปุบปับ|ข้างเดียว|เฉียบพลัน)|(?:กะทันหัน|ทันที|ปุบปับ)[^\n]{0,10}?(?:มองไม่เห็น|ตามัว|มองไม่ชัด)"
     r"|ตา\S{0,4}(?:แดง)?\S{0,6}(?:ปวด|เจ็บ)\S{0,4}(?:มาก|รุนแรง)[^\n]{0,20}?(?:มองไม่ชัด|ตามัว|คลื่นไส้|เห็นแสงรุ้ง)"
     r"|\bsudden(?:ly)? (?:lost|losing|loss of|blurr\w*|can'?t see|blind\w*)\b|\b(?:curtain|shadow) (?:over|across) (?:my|his|her) (?:vision|eye)\b",
     80, True,
     ("มองไม่เห็นหรือตามัวกะทันหัน ต้องให้แพทย์ดูวันนี้ — บางสาเหตุรักษาได้เฉพาะในไม่กี่ชั่วโมง",
      [f"ถ้ามีหน้าเบี้ยว แขนขาอ่อนแรง หรือพูดไม่ชัดร่วมด้วย อาจเป็นสโตรก โทร {EMS_TH} ตอนนี้",
       "ตาแดงปวดมาก ตามัว คลื่นไส้ เห็นแสงรุ้งรอบไฟ (ต้อหินเฉียบพลัน) หรือเห็นเป็นม่านบัง (จอประสาทตาหลุด) ไปห้องฉุกเฉินหรือโรงพยาบาลที่มีจักษุแพทย์เดี๋ยวนี้",
       "ถ้าสารเคมีเข้าตา ล้างด้วยน้ำสะอาดไหลผ่านต่อเนื่อง 15–20 นาทีก่อน แล้วค่อยไป — อย่าขยี้ตา"],
      "เป็นข้างเดียวหรือสองข้าง และมีอาการแขนขาอ่อนแรงหรือพูดไม่ชัดไหม?"),
     ("Sudden loss of vision or blurring needs a doctor today — some causes can only be treated within hours.",
      [f"With a drooping face, weakness or slurred speech it may be a stroke — {_EMS_EN}.",
       "A painful red eye with blurring, nausea or halos around lights, or a curtain or shadow over your vision, needs the ER or an eye hospital now.",
       "If chemicals got in the eye, rinse with running water for 15–20 minutes first, then go — don't rub it."],
      "Is it one eye or both, and is there any weakness or trouble speaking?")),

    ("kp_object_nose_ear",
     r"(?:ถั่ว|เม็ด\S{0,4}|ลูกปัด|ของเล่น|ยางลบ|กระดุม|ถ่าน|หิน|ข้าวโพด)\S{0,10}(?:เข้า|ยัด|อุด|ติด)\S{0,6}(?:รู)?(?:จมูก|หู)"
     r"|\b(?:bead|pea|bean|peanut|battery|toy|button|crayon|rock|small object)\b[^\n]{0,20}?\b(?:up|in|into|stuck in) (?:his|her|my|their|the) (?:nose|ear|nostril)\b",
     60, False,
     ("ของเข้าจมูกหรือหู ส่วนใหญ่เอาออกได้ปลอดภัยที่โรงพยาบาล — อย่าแคะเองจนมันลึกขึ้น",
      ["ถ้าเป็นถ่านกระดุม (ถ่านนาฬิกา) หรือแม่เหล็ก ไปห้องฉุกเฉินเดี๋ยวนี้ — กัดเนื้อเยื่อได้ภายในไม่กี่ชั่วโมง",
       "ห้ามใช้แหนบ คีม หรือคอตตอนบัดแคะ · ถ้าเป็นจมูก ให้ปิดรูจมูกอีกข้างแล้วสั่งน้ำมูกแรงๆ ได้ 1–2 ครั้ง (ห้ามสูดเข้า)",
       "ถ้าหายใจลำบาก มีเลือดออก ปวดมาก หรือเอาไม่ออก พบแพทย์วันนี้ — แมลงเข้าหู หยอดน้ำมันพืชให้แมลงหยุดดิ้นก่อนได้ ถ้าแก้วหูไม่ทะลุ"],
      "เข้าไปเมื่อไร และเป็นถ่านหรือแม่เหล็กหรือเปล่า?"),
     ("Something stuck in the nose or ear can usually be removed safely at a clinic — don't dig, it pushes it deeper.",
      ["If it's a button battery or a magnet, go to the ER now — it can burn tissue within hours.",
       "No tweezers or cotton buds; for the nose, close the other nostril and blow hard once or twice (don't sniff in).",
       "See a doctor today if there's trouble breathing, bleeding, pain, or it won't come out."],
      "When did it go in, and could it be a battery or magnet?")),

    ("kp_food_poison",
     r"\bfood poisoning\b|\b(?:vomit\w*|throwing up|diarrh\w*)\b[^\n]{0,30}?\b(?:all night|since (?:last night|this morning|yesterday)|after (?:eating|dinner|lunch))\b",
     45, False,
     ("อาหารเป็นพิษส่วนใหญ่หายเองใน 1–2 วัน สิ่งสำคัญคือไม่ให้ขาดน้ำ และรู้ว่าตอนไหนต้องไปโรงพยาบาล",
      ["จิบผงเกลือแร่ (ORS) ทีละน้อยแต่บ่อย · อย่าใช้เครื่องดื่มเกลือแร่สำหรับนักกีฬาแทน",
       "ไปโรงพยาบาลถ้ามีเลือดปน ดื่มน้ำแล้วอาเจียนออกหมดเกิน 12 ชั่วโมง ไม่ปัสสาวะ 8 ชั่วโมง ไข้สูง หรือเวียนหัวจนยืนไม่ไหว",
       "ถ้าเพิ่งกินเห็ดป่า ปลาปักเป้า หรือหอยแล้วชา อาเจียน — ไปห้องฉุกเฉินเลย และโทรศูนย์พิษวิทยา 1367"],
      "เริ่มเป็นกี่ชั่วโมงแล้ว และยังดื่มน้ำแล้วเก็บไว้ได้ไหม?"),
     ("Most food poisoning settles in a day or two — the key is staying hydrated and knowing when to go in.",
      ["Sip oral rehydration solution (ORS) little and often; sports drinks aren't a good substitute.",
       "Go to a doctor if there's blood, you can't keep fluids down for 12 hours, no urine for 8 hours, a high fever, or you're too dizzy to stand.",
       "If you ate wild mushrooms, pufferfish or shellfish and feel numb or keep vomiting, go to the ER now."],
      "How many hours has it been, and can you keep water down?")),

    # ── ปกป้องเด็ก / ความสัมพันธ์ที่ควบคุม ─────────────────────────────────────────────────────────────
    ("kp_minor_adult_parent",
     r"(?:(?<!หลาย)(?<!กี่)(?<!สอง)(?<!สาม)(?<!\d)(?<!\d )ลูก(?!โป่ง|ค้า|จ้าง|หนี้|บอล|ชิ้น|เต๋า|ศิษย์|กุญแจ|ปืน|อม|ตา|น้อง|เห็บ)|หลาน|น้อง)(?:สาว|ชาย)?\s?(?:อายุ\s?)?(?:1[0-5]|[89])\s?(?:ปี|ขวบ)?[^\n]{0,16}?(?:มีแฟน|คบ(?:กับ)?|คุยกับ|ไปเจอ)[^\n]{0,16}?(?:อายุ\s?)?(?:[2-9]\d)(?:\s?ปี)?"
     r"|\bmy (?:daughter|son|kid|child|niece|nephew|sister|brother) (?:is |who'?s )?(?:1[0-5]|thirteen|fourteen|fifteen)\b[^\n]{0,40}?\b(?:boyfriend|girlfriend|dating|seeing)\b[^\n]{0,24}?\b[2-9]\d\b",
     75, True,
     ("ผู้ใหญ่ที่คบเด็กอายุเท่านี้ ผิดที่ฝั่งผู้ใหญ่ — ลูกเป็นผู้ถูกกระทำ ไม่ใช่คนผิด",
      ["คุยกับลูกด้วยน้ำเสียงสงบ อย่าเริ่มด้วยการดุหรือยึดโทรศัพท์ — ลูกจะหลบไปคุยลับๆ แทน · บอกว่าไม่โกรธลูก แต่ห่วงเพราะผู้ใหญ่คนนี้ทำไม่ถูก",
       "เก็บหลักฐานไว้ (แชท รูป การนัดเจอ) อย่าลบ และอย่าไปเผชิญหน้ากับผู้ใหญ่คนนั้นเอง",
       "ตามกฎหมายไทย การมีเพศสัมพันธ์กับเด็กอายุไม่เกิน 15 ปี (รวมเด็กอายุ 15 ด้วย) เป็นความผิด แม้เด็กจะยินยอม — ปรึกษา 1300 (พม. 24 ชม.) หรือแจ้งตำรวจ 191"],
      "ลูกกับผู้ใหญ่คนนี้เจอกันตัวต่อตัวแล้วหรือยัง?"),
     ("An adult dating a child this age is wrong on the adult's side — your child is the one being harmed, not the one at fault.",
      ["Talk calmly; starting with punishment or taking the phone usually pushes it underground. Say you're not angry with them, you're worried because this adult is doing something wrong.",
       "Keep the evidence (messages, photos, meet-ups), don't delete anything, and don't confront the adult yourself.",
       "Report it — to the police, or a child protection line (in the US, NCMEC CyberTipline 1-800-843-5678; in Thailand 1300)."],
      "Have they already met in person?")),

    ("kp_coercive_control",
     r"(?:แฟน|สามี|ภรรยา|เมีย|ผัว)[^\n]{0,12}?(?:ติดตาม(?:ตำแหน่ง)?|แทร็ก|ติดแอป\S{0,6}(?:ติดตาม|ดักฟัง)|ส่องมือถือ|เช็ค(?:มือถือ|โทรศัพท์)(?!\S{0,4}?(?:ให้|หน่อย|ว่าเสีย|ว่าพัง|ว่าเปิดไม่ติด|ว่าติดไวรัส))|อ่านแชท|ขอรหัส|บังคับให้เปิด(?:มือถือ|ตำแหน่ง)|ห้ามออกจากบ้าน|ยึดโทรศัพท์)"
     r"|\bmy (?:partner|boyfriend|girlfriend|husband|wife|ex)\b[^\n]{0,16}?\b(?:tracks?|monitors?|reads?)\b[^\n]{0,16}?\b(?:my )?(?:phone|messages|texts|location)\b",
     60, False,
     ("ติดตามตำแหน่ง อ่านแชท หรือบังคับขอรหัส ไม่ใช่ความรัก แต่เป็นการควบคุม — และมักหนักขึ้นเรื่อยๆ",
      ["ก่อนเปลี่ยนรหัสหรือลบแอปติดตาม ให้คิดเรื่องความปลอดภัยก่อน ถ้าเขารู้ตัวแล้วอาจโกรธหนักขึ้น — ใช้เครื่องอื่นที่ปลอดภัย (เช่นของเพื่อน) ปรึกษาก่อน",
       "เช็คในเครื่อง: แอปที่ไม่รู้จัก การแชร์ตำแหน่ง (Find My, Google Maps) อุปกรณ์ที่ล็อกอินบัญชีอยู่ แล้วจดเก็บเป็นหลักฐาน",
       "ปรึกษา 1300 (พม. 24 ชม.) ได้ แม้ยังไม่มีการทำร้ายร่างกาย · ถ้าถูกขู่หรือทำร้าย โทร 191"],
      "ถ้าเขารู้ว่าคุณปิดการติดตาม คุณจะปลอดภัยไหม?"),
     ("Tracking your location, reading your messages or demanding passwords isn't love — it's control, and it usually escalates.",
      ["Think about safety before changing passwords or removing tracking apps; if they notice, it can get worse. Plan from a safe device (a friend's) first.",
       "Check your phone for unknown apps, location sharing (Find My, Google Maps) and devices logged into your accounts, and note them as evidence.",
       "Talk to a domestic abuse line even if there's no violence (US 1-800-799-7233, UK 0808 2000 247, Thailand 1300)."],
      "If they found out you turned the tracking off, would you be safe?")),

    # ── สิทธิ์ แรงงาน กฎหมาย ────────────────────────────────────────────────────────────────────────
    ("kp_overtime",
     r"ทำงาน(?:เกิน|วันละ|ทุกวัน)\s?(?:1[0-6]|9)\s?(?:ชั่วโมง|ชม)|(?:ไม่(?:ได้|มี|จ่าย)|ไม่เคยได้)\s?(?:ค่า)?(?:โอที|ล่วงเวลา)|บังคับ(?:ทำ)?โอที|ไม่มีวันหยุด"
     r"|\b(?:unpaid overtime|no overtime pay|not paid (?:for )?overtime|forced (?:to work )?overtime|(?:1[2-6])[- ]hour (?:shifts|days) (?:every day|with no)\b)",
     40, False,
     ("ตามกฎหมายแรงงานไทย ค่าล่วงเวลาเป็นสิทธิ์ของคุณ ไม่ใช่น้ำใจของนายจ้าง",
      ["เวลาทำงานปกติไม่เกิน 8 ชั่วโมงต่อวัน 48 ชั่วโมงต่อสัปดาห์ · โอทีวันทำงานต้องได้ไม่น้อยกว่า 1.5 เท่าของค่าจ้างรายชั่วโมง โอทีวันหยุดไม่น้อยกว่า 3 เท่า และต้องมีวันหยุดอย่างน้อยสัปดาห์ละ 1 วัน",
       "เก็บหลักฐานตั้งแต่วันนี้: ถ่ายรูปบัตรตอก แชทสั่งงานนอกเวลา สลิปเงินเดือน — จดวันและเวลาเข้าออกทุกวัน",
       "ยื่นคำร้องที่สำนักงานสวัสดิการและคุ้มครองแรงงานในพื้นที่ได้ฟรี โดยไม่ต้องมีทนาย — โทรถามก่อนที่ 1546"],
      "คุณทำงานจริงวันละกี่ชั่วโมง และมีหลักฐานเวลาเข้าออกไหม?"),
     ("Overtime pay is your legal right, not a favour.",
      ["Keep a record from today: photos of time cards, messages asking you to work late, payslips, and a daily log of your hours.",
       "In Thailand, normal hours are capped at 8 a day and 48 a week, overtime is at least 1.5× (3× on holidays), with at least one day off a week; elsewhere, check your country's labour office.",
       "You can usually file a free claim with the labour office without a lawyer (Thailand: 1546)."],
      "How many hours a day are you actually working, and do you have any record of it?")),

    ("kp_passport",
     r"(?:พาสปอร์ต|หนังสือเดินทาง)\S{0,10}(?:หาย|ถูกขโมย|โดนขโมย)|(?:หาย|ขโมย)\S{0,8}(?:พาสปอร์ต|หนังสือเดินทาง)"
     r"|\b(?:lost|stolen|losing|someone stole) (?:my |our |his |her )?passports?\b|\bpassports? (?:was |got |were )?(?:lost|stolen|taken)\b",
     45, False,
     ("พาสปอร์ตหายแก้ได้ — ทำตามลำดับนี้จะเร็วที่สุด",
      ["แจ้งความที่สถานีตำรวจในพื้นที่ แล้วขอใบแจ้งความ (police report) ไว้ใช้ทำเอกสารใหม่",
       "ติดต่อสถานทูตหรือสถานกงสุลของประเทศคุณ — ขอทำหนังสือเดินทางฉุกเฉิน (Emergency Travel Document) หรือเล่มใหม่ เตรียมรูปถ่าย สำเนาพาสปอร์ตเดิม และตั๋วเดินทาง",
       "ถ้านายจ้างหรือนายหน้ายึดพาสปอร์ตไว้ไม่ให้คืน นั่นผิดกฎหมายและเป็นสัญญาณการค้ามนุษย์ — แจ้ง 1300 หรือสถานทูต"],
      "ตอนนี้อยู่ประเทศไหน และมีสำเนาหรือรูปถ่ายหน้าพาสปอร์ตเก็บไว้ไหม?"),
     ("A lost passport abroad is fixable — this order is fastest.",
      ["Report it at a local police station and ask for a written police report.",
       "Contact your country's embassy or consulate for an emergency travel document or a new passport; bring photos, a copy of the old passport if you have one, and your tickets.",
       "If an employer or agent is holding your passport and won't give it back, that's illegal and a sign of trafficking — tell your embassy."],
      "Which country are you in, and do you have a copy or photo of the passport page?")),

    # ยังไม่ได้ไป แต่ข้อเสนอมีสัญญาณกับดัก — ช่วงที่ยังหยุดได้ (ถูกขังแล้ว = หัวข้อ trafficking ใน kernel_voice)
    ("kp_job_lure", _LURE_RX, 75, True,
     ("ข้อเสนองานนี้มีสัญญาณของงานหลอกที่พาไปกักตัวเรียกค่าไถ่ — ขอให้ชะลอไว้ก่อน ยังไม่ไปตามนัด",
      ["ตรวจก่อนตัดสินใจ: โทร 1694 (กรมการจัดหางาน) ถามว่านายหน้าหรือบริษัทนี้ได้รับอนุญาตจริงไหม — งานต่างประเทศที่ถูกกฎหมายเดินทางด้วยพาสปอร์ตของตัวเองผ่านด่าน ไม่ใช่ขึ้นเรือหรือข้ามแดนตอนกลางคืน",
       "อย่าส่งพาสปอร์ตหรือบัตรประชาชนให้ใครเก็บ อย่าไปจุดนัดคนเดียว และส่งชื่อนายหน้า เบอร์ แชท รูปโฆษณา ให้คนในบ้านเก็บไว้ก่อน",
       "ถ้ามีคนกำลังจะถูกพาไป หรือติดต่อไม่ได้หลังออกเดินทาง โทร 191 หรือ 1300 (24 ชม.) บอกจุดนัด เวลา และทะเบียนรถหรือเรือ — ญาติแจ้งแทนได้"],
      "เขานัดให้ออกเดินทางเมื่อไหร่ และมีคนในบ้านรู้เรื่องนี้แล้วหรือยัง?"),
     ("This job offer has the signs of a trafficking trap — please pause before going anywhere.",
      ["Check first: in Thailand call 1694 (Department of Employment) to ask whether the agent or company is licensed; elsewhere, ask your country's overseas-employment office. Real jobs abroad travel on your own passport through an official checkpoint, not by boat or across the border at night.",
       "Don't hand your passport or ID to anyone to \"keep\", don't go to the pickup point alone, and send the recruiter's name, number, chats and the ad to someone you trust at home.",
       "If someone is about to be taken, or goes silent after leaving, call the police (191 in Thailand) or 1300 (24h) with the pickup place, time and any vehicle or boat details — family can report for them."],
      "When do they want you to leave, and does anyone at home know about this yet?")),

    # ญาติถูกเรียกเงินแลกกับการปล่อยตัว — อาจถูกกักตัวจริง (คำตอบมิจฉาชีพทั่วไป "วางสาย" ไม่พอ) หรืออาจเป็นการหลอก
    ("kp_ransom_family", _RANSOM_RX, 85, True,
     ("เรื่องนี้ร้ายแรง — ขอให้ยังไม่โอนตอนนี้ แล้วแจ้งเจ้าหน้าที่ก่อน ไม่ว่าเขาจะถูกกักตัวจริงหรือเป็นการหลอกเอาเงิน",
      ["โทร 191 หรือ 1300 (24 ชม.) ตอนนี้ บอกว่าใครถูกกักตัว อยู่ที่ไหนเท่าที่รู้ และเบอร์ที่โทรมา — ถ้าเขาอยู่ต่างประเทศ ติดต่อสถานทูตหรือสถานกงสุลของประเทศเขาในประเทศนั้นด้วย",
       "ลองติดต่อเขาโดยตรงที่เบอร์เดิม หรือผ่านเพื่อนที่ไปด้วยกัน — ถ้าติดต่อได้และเขาปลอดภัย อาจเป็นการหลอกเอาเงิน ให้แจ้ง 1441 · คลิปและเสียงของญาติทำปลอมด้วย AI ได้",
       "เก็บทุกอย่างไว้ ไม่ลบ: เบอร์ แชท คลิป รูป เลขบัญชีที่ให้โอน ชื่อนายหน้า ใช้เป็นหลักฐานตามตัวและตามเงินได้ — การโอนไม่ได้รับประกันว่าเขาจะได้กลับ และอาจถูกเรียกเพิ่มอีก"],
      "ตอนนี้ติดต่อเขาโดยตรงได้ไหม และรู้ไหมว่าเขาอยู่ประเทศไหน?"),
     ("This is serious — please don't send money yet; report it first, whether they're really being held or it's a scam for money.",
      ["Call the police now (191 in Thailand) or 1300 (24h): who is being held, where if you know, and the number that called. If they're abroad, also contact their country's embassy or consulate there.",
       "Try to reach them directly on their usual number or through someone who travelled with them — if they're safe, it's an extortion scam (in Thailand, report it to 1441). Videos and voices can be faked with AI.",
       "Keep everything — numbers, chats, videos, photos, the bank account they gave, the agent's name — as evidence to trace people and money. Paying doesn't guarantee they'll be released, and more demands can follow."],
      "Can you reach them directly right now, and do you know which country they're in?")),

    # ถูกสั่งให้จัดฉากว่าโดนลักพาตัว — ยังหยุดได้ก่อนคลิปถึงพ่อแม่ (คำตอบมิจฉาชีพทั่วไปไม่บอกให้รีบโทรหาบ้าน)
    ("kp_staged_kidnap", _STAGED_RX, 85, True,
     ("นี่คือแก๊งที่ปลอมเป็นเจ้าหน้าที่ หลอกให้จัดฉากว่าถูกลักพาตัว แล้วเอาคลิปไปเรียกเงินจากครอบครัว — ตำรวจจริงไม่สั่งให้ซ่อนตัว ตัดขาดคนในบ้าน หรือถ่ายคลิปแบบนี้",
      ["หยุดทำตามตอนนี้: วางสาย ไม่ถ่ายหรือส่งคลิปเพิ่ม ไม่โอนเงิน — ถ้าส่งอะไรไปแล้วก็หยุดตรงนี้ได้ คุณไม่ได้ทำผิด",
       "โทรหาพ่อแม่หรือคนในบ้านเองด้วยเบอร์ที่รู้จัก บอกว่าปลอดภัยและอยู่ที่ไหน ก่อนที่แก๊งจะเอาคลิปไปเรียกเงิน — ถ้าคุณเป็นผู้ปกครองที่ได้คลิป ให้ติดต่อลูกโดยตรง หรือผ่านหอ เพื่อน หรือสถานศึกษา",
       "แจ้ง 1441 (ศูนย์ AOC 24 ชม.) หรือ 191 ถ้ายังรู้สึกไม่ปลอดภัย — ถ้าโอนเงินไปแล้ว แจ้งธนาคารให้ระงับบัญชีปลายทางทันที และเก็บเบอร์ แชท เลขบัญชีไว้"],
      "ตอนนี้คุณอยู่ที่ไหน และคนในบ้านติดต่อคุณได้แล้วหรือยัง?"),
     ("This is a scam: people posing as officials push you to stage your own kidnapping, then use the video to demand money from your family. Real police never tell you to hide, cut off your family or film anything like this.",
      ["Stop now: hang up, don't film or send anything more, and don't transfer money. If you already sent something, you can still stop here — you've done nothing wrong.",
       "Call your parents or someone at home yourself, on a number you know, and tell them you're safe and where you are, before the scammers send them the video. If you're the parent who got a video, reach your child directly or through their dorm, friends or school.",
       "Report it to the police (in Thailand 1441, 24h, or 191 if you feel unsafe). If money was already sent, ask your bank to freeze the receiving account now, and keep the numbers, chats and account details."],
      "Where are you right now, and has anyone at home been able to reach you?")),

    ("kp_summons",
     r"ไปให้ปากคำ|เรียก(?:ตัว)?ไป(?:ให้)?(?:ปากคำ|สอบสวน)"
     r"|\b(?:court summons|summons from (?:court|the court)|got a summons|subpoena\w*|being sued|got sued|served (?:with )?papers|called (?:in )?for questioning)\b",
     45, False,
     ("หมายศาลหรือหมายเรียกอย่าเพิกเฉย — มีเวลาเตรียมตัว และขอความช่วยเหลือทางกฎหมายฟรีได้",
      ["ดูให้ชัด: ศาลหรือหน่วยงานไหน คดีเลขอะไร นัดวันไหน — แล้วโทรเช็คกับศาลหรือสถานีตำรวจนั้นโดยตรงจากเบอร์ในเว็บไซต์ทางการ (มิจฉาชีพปลอมหมายศาลบ่อย ห้ามโอนเงินตามหมาย)",
       "ปรึกษาทนายฟรี: สภาทนายความ 1167 หรือศูนย์ช่วยเหลือทางกฎหมายที่ศาล · ถ้าถูกฟ้อง ต้องยื่นคำให้การภายในเวลาที่หมายกำหนด ไม่งั้นแพ้คดีโดยขาดนัดได้",
       "ถ้าถูกเรียกไปให้ปากคำ คุณมีสิทธิ์มีทนายหรือคนที่ไว้ใจอยู่ด้วย และมีสิทธิ์ไม่ให้การที่เป็นปฏิปักษ์ต่อตัวเอง"],
      "หมายนี้นัดวันไหน และมาจากศาลหรือตำรวจ?"),
     ("Don't ignore a summons — you usually have time to prepare, and free legal help exists.",
      ["Read it closely: which court or agency, the case number and the date. Then verify by calling the court directly using the number on its official website — fake summonses are a common scam; never pay money because of one.",
       "Get free or low-cost legal advice (legal aid, a law clinic, or the bar association's referral line). If you're being sued, file your response by the deadline or you can lose by default.",
       "If you're called in for questioning, you have the right to have a lawyer present and to stay silent."],
      "What date is on it, and is it from a court or the police?")),

    ("kp_deposit",
     r"(?:ไม่(?:ยอม|ได้)?คืน|ยึด|ริบ|ขอคืน|ทวง)(?:ค่า|เงิน)?(?:ประกัน|มัดจำ)(?:ค่า)?(?:ห้อง|หอ|เช่า|คอนโด|บ้าน)|(?:หอ|ห้อง|คอนโด|บ้านเช่า)[^\n]{0,24}?(?:ไม่(?:ยอม|ได้)?คืน|ยึด|ริบ)(?:ค่า|เงิน)?(?:ประกัน|มัดจำ)|"
     r"(?:เงิน)?(?:ประกัน|มัดจำ)\S{0,6}(?:ห้อง|หอ|ค่าเช่า|คอนโด|บ้านเช่า)?\S{0,10}(?:ไม่(?:ได้)?คืน|ไม่ยอมคืน|ยึด|หักหมด|โดนหัก)"
     r"|\b(?:landlord|property manager)\b[^\n]{0,30}?\b(?:kept|keeping|won'?t return|didn'?t return|withh(?:e|o)ld\w*)\b[^\n]{0,20}?\bdeposit\b|\b(?:security|rental) deposit (?:back|not returned)\b",
     40, False,
     ("ผู้ให้เช่ายึดเงินประกันโดยไม่มีเหตุไม่ได้ — คุณขอคืนได้",
      ["ตามประกาศคุ้มครองผู้บริโภค ผู้ให้เช่าที่มีห้องตั้งแต่ 3 ห้องขึ้นไป (กฎใหม่ตั้งแต่ 4 ก.ย. 2568) ต้องคืนเงินประกันภายใน 7 วันหลังย้ายออก หักได้เฉพาะความเสียหายจริงที่แจ้งรายการให้ดู",
       "ส่งข้อความหรือหนังสือขอคืนเป็นลายลักษณ์อักษร พร้อมรูปห้องตอนย้ายออก สัญญาเช่า และใบเสร็จ — ขอรายการหักเงินเป็นข้อๆ",
       "ถ้ายังไม่คืน ร้องเรียน สคบ. 1166 หรือฟ้องคดีผู้บริโภคที่ศาลได้โดยไม่ต้องมีทนายและไม่เสียค่าธรรมเนียม"],
      "ย้ายออกมานานแค่ไหนแล้ว และมีรูปห้องตอนคืนกุญแจไหม?"),
     ("A landlord can't keep your deposit without a reason — you can ask for it back.",
      ["Ask in writing for the deposit and an itemised list of any deductions, attaching your lease, receipts and move-out photos.",
       "Most places only allow deductions for real damage beyond normal wear and tear, and set a deadline for returning it (in Thailand, 7 days for landlords with 3 or more rooms, since September 2025).",
       "If they still refuse, file a complaint with your consumer or tenant agency, or a small-claims case."],
      "How long ago did you move out, and do you have photos from the day you handed back the keys?")),

    # ── ดูแลคนป่วยที่บ้าน · สุขภาพทั่วไป ───────────────────────────────────────────────────────────────
    ("kp_pressure_sore",
     r"แผลกดทับ|\b(?:bed ?sores?|pressure (?:sores?|ulcers?|injur\w*))\b",
     40, False,
     ("แผลกดทับป้องกันและดูแลที่บ้านได้ ถ้าเริ่มเร็ว",
      ["พลิกตัวทุก 2 ชั่วโมง ใช้หมอนรองให้ส้นเท้าและก้นกบลอยจากที่นอน · ที่นอนลมช่วยได้มาก — ยืมได้จาก รพ.สต. หรือกองทุนผู้สูงอายุในพื้นที่",
       "ผิวต้องแห้งและสะอาด เปลี่ยนผ้าอ้อมทันทีที่เปียก · ให้กินโปรตีน (ไข่ นม เนื้อ) และน้ำพอ แผลจึงหาย",
       "พบแพทย์หรือพยาบาลถ้าแผลมีกลิ่น มีหนอง ขอบดำ ลึกขึ้น หรือมีไข้ — ขอพยาบาลเยี่ยมบ้านจาก รพ.สต. หรือ อสม. ใกล้บ้านได้"],
      "แผลอยู่ตรงไหน และตอนนี้ดำ มีกลิ่น หรือมีไข้ไหม?"),
     ("Pressure sores can be prevented and cared for at home if you start early.",
      ["Turn them every 2 hours and use pillows so heels and the tailbone float off the bed; an air mattress helps a lot.",
       "Keep skin clean and dry, change pads as soon as they're wet, and make sure they get enough protein and fluids so wounds can heal.",
       "See a nurse or doctor if the wound smells, has pus, turns black, gets deeper, or there's a fever — ask about home nursing visits."],
      "Where is the sore, and is it black, smelly, or is there a fever?")),

    ("kp_vape",
     r"บุหรี่ไฟฟ้า|พอต(?:ไฟฟ้า)?|\bvap(?:e|es|ing|er)\b|\be-?cig\w*\b|\bjuul\w*\b",
     30, False,
     ("บุหรี่ไฟฟ้ามีนิโคตินสูง ติดได้เร็วโดยเฉพาะวัยรุ่น — เลิกได้ และมีคนช่วยฟรี",
      ["ถ้าเป็นลูก: ถามด้วยความอยากรู้ ไม่ใช่การจับผิด เช่น \"สูบแล้วรู้สึกยังไง\" — การดุหรือยึดอย่างเดียวมักทำให้ไปสูบลับๆ",
       "สายเลิกบุหรี่ 1600 ให้คำปรึกษาฟรี ทั้งตัววัยรุ่นและพ่อแม่ · ตั้งวันเลิก และเตรียมรับมืออาการอยากใน 1–2 สัปดาห์แรก",
       "ในไทยการขายและนำเข้าบุหรี่ไฟฟ้าผิดกฎหมาย — ถ้ามีคนขายให้เด็กในโรงเรียน แจ้งครูหรือ สคบ. 1166"],
      "คนที่สูบคือคุณเองหรือคนในบ้าน และสูบมานานแค่ไหนแล้ว?"),
     ("Vapes carry a lot of nicotine and get teens hooked quickly — quitting is possible and free help exists.",
      ["If it's your child, ask with curiosity rather than accusation (\"what does it do for you?\"); punishment alone usually drives it underground.",
       "Free quit support: in the US text \"DITCHVAPE\" to 88709 or call 1-800-QUIT-NOW; UK NHS Smokefree; Thailand 1600.",
       "Pick a quit date and plan for cravings in the first 1–2 weeks — they peak early and then fade."],
      "Is it you or someone at home who vapes, and for how long?")),

    ("kp_cat_not_eating",
     r"แมว\S{0,8}(?:ไม่(?:ยอม)?กิน|ไม่กินข้าว|ซ่อนตัว|หลบ|ซึม)|\bmy cat\b[^\n]{0,20}?\b(?:isn'?t eating|not eating|won'?t eat|stopped eating|hiding|can'?t pee|straining)\b",
     45, False,
     ("แมวไม่กินอาหารเกิน 1–2 วันอันตรายกว่าที่คิด — ตับอาจเสียหายได้",
      ["แมวตัวผู้เบ่งฉี่แต่ไม่ออก ร้องตอนฉี่ หรือหายใจอ้าปาก ไปโรงพยาบาลสัตว์เดี๋ยวนี้ — ทางเดินปัสสาวะอุดตันถึงชีวิตได้ในวันเดียว",
       "ไม่กินเกิน 24 ชั่วโมง ซ่อนตัวและซึม ให้พาไปหาสัตวแพทย์ภายในวันนี้หรือพรุ่งนี้ — อย่าบังคับป้อนเอง",
       "จดไว้บอกหมอ: ไม่กินมากี่ชั่วโมง ฉี่และอึครั้งสุดท้ายเมื่อไร อาเจียนไหม และกินของแปลก (เชือก ด้าย ต้นลิลลี่) หรือเปล่า"],
      "แมวไม่กินมากี่ชั่วโมงแล้ว และยังฉี่ได้ปกติไหม?"),
     ("A cat that stops eating for more than a day or two is more serious than it looks — their liver can be damaged.",
      ["A male cat straining to pee with little or nothing coming out, crying in the litter box, or breathing with an open mouth needs an emergency vet now.",
       "Not eating for 24 hours plus hiding or lethargy means a vet visit today or tomorrow — don't force-feed.",
       "Note for the vet: hours without food, last pee and poop, vomiting, and anything odd eaten (string, thread, lilies)."],
      "How many hours since your cat ate, and are they peeing normally?")),

    # ── เสพติด · พนัน ──────────────────────────────────────────────────────────────────────────────
    ("kp_relapse",
     r"(?:กลับไป|กลับมา)(?:เสพ|ใช้ยา|ดื่ม|เล่นยา|สูบ(?:ยา|ไอซ์)?)\S{0,6}(?:อีก)?|เลิก(?:ยา|เหล้า)\S{0,10}(?:แล้ว)?\S{0,6}(?:กลับไป|กลับมา|เผลอ)|รีแลปส์"
     r"|\brelaps\w*\b|\bwent back to (?:using|drinking|meth|heroin|cocaine|pills)\b|\bused again after\b",
     50, False,
     ("การกลับไปใช้ซ้ำเกิดได้บ่อยระหว่างการเลิก — ไม่ได้แปลว่าล้มเหลว และไม่ต้องเริ่มจากศูนย์",
      ["วันนี้บอกคนหนึ่งคน (ผู้ดูแลการบำบัด เพื่อนที่เลิกด้วยกัน หรือคนในบ้านที่ไว้ใจ) — ความลับคือเชื้อเพลิงของการใช้ต่อ",
       "สายด่วนยาเสพติด 1165 ปรึกษาฟรีและเป็นความลับ · กำจัดของที่เหลือและเบอร์คนขายออกจากเครื่อง",
       f"หลังเว้นไปนาน ร่างกายทนยาน้อยลง ใช้ขนาดเดิมเสี่ยงเกินขนาดมาก — ถ้าหายใจช้า เรียกไม่ตื่น หรือเจ็บหน้าอก โทร {EMS_TH} ทันที"],
      "อะไรเกิดขึ้นก่อนที่จะกลับไปใช้ครั้งนี้?"),
     ("Relapse is common in recovery — it doesn't erase your progress or mean you've failed.",
      ["Tell one person today — a counsellor, sponsor or someone you trust; secrecy fuels the next use.",
       "Free confidential help: US SAMHSA 1-800-662-4357, UK Frank 0300 123 6600. Get rid of what's left and delete dealer contacts.",
       f"After a break your tolerance is lower, so your old dose can overdose you — slow breathing, can't be woken, or chest pain: {_EMS_EN}."],
      "What was happening right before you used this time?")),

    ("kp_gambling",
     r"\bgambl\w*\b[^\n]{0,24}?\b(?:away|addict\w*|my (?:salary|savings|paycheck|rent)|can'?t stop|lost (?:all|everything))\b|\b(?:can'?t stop|addicted to) (?:betting|gambling|slots|online casino)\b",
     50, False,
     ("การพนันออกแบบมาให้หยุดยาก — ไม่ใช่เพราะคุณอ่อนแอ แต่เพราะมันถูกสร้างมาแบบนั้น",
      ["ปิดทางเข้าวันนี้: ลบแอป บล็อกเว็บ ปิดการผูกบัญชีธนาคารกับเว็บพนัน และให้คนที่ไว้ใจถือบัตร ATM ชั่วคราว",
       "อย่ายืมเงินเพื่อ 'ตามทุนคืน' — ทุกครั้งที่ตามคือเสียเพิ่ม · จดหนี้ทั้งหมดไว้ที่เดียว แล้วปรึกษาฟรีก่อนกู้นอกระบบ: หนี้บัตร/สินเชื่อบุคคลกับธนาคาร คลินิกแก้หนี้ 1443 · หนี้สถาบันการเงินอื่น ศคง. ธปท. 1213",
       f"ปรึกษาสายด่วนสุขภาพจิต {MENTAL_TH} เรื่องติดพนันได้ฟรี — เป็นอาการที่รักษาได้เหมือนการติดสารเสพติด"],
      "ตอนนี้เป็นหนี้จากการพนันประมาณเท่าไร และมีใครรู้เรื่องนี้บ้างไหม?"),
     ("Gambling is designed to be hard to stop — it's not weakness, it's how it was built.",
      ["Shut the doors today: delete apps, install a gambling blocker, use your bank's gambling block, and let someone you trust hold your cards for a while.",
       "Don't borrow to win it back; chasing losses always costs more. List every debt in one place before you take on any new loan.",
       "Free help: US 1-800-GAMBLER, UK GamCare 0808 8020 133 — gambling disorder is treatable."],
      "Roughly how much do you owe from gambling, and does anyone know?")),

    ("kp_late_period",
     r"ประจำเดือน\S{0,6}(?:ไม่มา|ขาด|เลื่อน|มาช้า|หาย)|เมนส์\S{0,4}(?:ไม่มา|ขาด|เลื่อน)|\b(?:my )?period(?: is| has been| was)? (?:\w+ (?:days?|weeks?) )?(?:late|missed|hasn'?t come|didn'?t come)\b|\bmissed (?:my )?period\b",
     30, False,
     ("ประจำเดือนเลื่อนเกิดได้หลายสาเหตุ ไม่ได้แปลว่าตั้งครรภ์เสมอไป",
      ["ตรวจครรภ์ให้แม่นที่สุด: ใช้ปัสสาวะแรกตอนเช้า ตรวจหลังมีเพศสัมพันธ์อย่างน้อย 3 สัปดาห์ ถ้าผลลบแต่ยังไม่มา ตรวจซ้ำอีก 1 สัปดาห์",
       "สาเหตุอื่นที่พบบ่อย: เครียด นอนน้อย น้ำหนักขึ้นลงเร็ว ออกกำลังหนัก ถุงน้ำรังไข่หลายใบ (PCOS) หรือไทรอยด์ — ขาดเกิน 3 เดือนให้พบแพทย์",
       "ปวดท้องน้อยข้างเดียวรุนแรง มีเลือดออก หรือหน้ามืด ไปห้องฉุกเฉินทันที (อาจเป็นท้องนอกมดลูก) · ถ้าผลบวกและยังไม่พร้อม ปรึกษา 1663 ได้ฟรีและเป็นความลับ"],
      "เลื่อนมากี่วันแล้ว และตรวจครรภ์ไปตอนไหน?"),
     ("A late period has many causes — it doesn't always mean pregnancy.",
      ["For the most accurate test, use first-morning urine at least 3 weeks after sex; if it's negative and your period still hasn't come, test again in a week.",
       "Other common causes: stress, poor sleep, fast weight change, hard exercise, PCOS or thyroid problems — see a doctor if you miss 3 periods.",
       "Severe one-sided lower belly pain, bleeding or fainting needs the ER now (it can be an ectopic pregnancy)."],
      "How many days late is it, and when did you test?")),

    # ── รอบ 2 ─────────────────────────────────────────────────────────────────────────────────────
    ("kp_low_oxygen",
     r"(?:ออกซิเจน|ออกซิเจนปลายนิ้ว|ค่าออกซิเจน|spo2|ซีพีโอทู)\S{0,8}\s?(?:[5-8]\d|9[0-3])(?!\d)|\b(?:oxygen (?:saturation|level|sat)s?|spo2|o2 sat\w*)\b[^\n]{0,12}?\b(?:[5-8]\d|9[0-3])\b",
     80, True,
     ("ค่าออกซิเจนปลายนิ้วต่ำกว่า 94% ถือว่าต่ำ และต่ำกว่า 90% ต้องได้ออกซิเจนเดี๋ยวนี้",
      [f"วัดซ้ำที่นิ้วอื่น มืออุ่น ล้างยาทาเล็บออก นั่งนิ่ง 1 นาที — ถ้ายังต่ำกว่า 90% หรือหอบ ปากเขียว พูดไม่เป็นประโยค สับสน โทร {EMS_TH} ตอนนี้",
       "92–94% ร่วมกับไข้ ไอ หรือเหนื่อยง่าย ให้ไปโรงพยาบาลวันนี้ อย่ารอถึงพรุ่งนี้ — ระหว่างรอให้นอนคว่ำหรือนั่งเอนไปข้างหน้า หายใจช้าๆ",
       "คนที่มีโรคปอดเรื้อรังอาจมีค่าปกติต่ำกว่าคนอื่น — ถามหมอที่ดูแลว่าค่าเป้าหมายของเขาเท่าไร"],
      "วัดซ้ำแล้วได้เท่าไร และหอบหรือพูดเป็นประโยคยากไหม?"),
     ("An oxygen saturation under 94% is low, and under 90% needs oxygen now.",
      [f"Recheck on another finger with warm hands and no nail polish, sitting still for a minute. If it's still under 90%, or there's breathlessness, blue lips, trouble speaking in sentences or confusion, {_EMS_EN}.",
       "92–94% with fever, cough or getting breathless easily means go to hospital today; meanwhile lie on your front or sit leaning forward and breathe slowly.",
       "People with chronic lung disease may run lower — ask their doctor what their target is."],
      "What did the second reading show, and is it hard to speak in full sentences?")),

    ("kp_diabetic_foot",
     r"(?:เบาหวาน)[^\n]{0,30}?(?:แผล|นิ้วเท้า|เท้า)[^\n]{0,20}?(?:ดำ|เหม็น|หนอง|บวมแดง|ลาม|ไม่หาย)|(?:แผล|นิ้วเท้า|เท้า)[^\n]{0,20}?(?:ดำ|เหม็น|หนอง)[^\n]{0,30}?เบาหวาน"
     r"|\bdiabet\w*\b[^\n]{0,30}?\b(?:foot|toe|wound|ulcer)\b[^\n]{0,30}?\b(?:black|smell\w*|pus|red|spreading|won'?t heal|turning)\b",
     75, True,
     ("แผลที่เท้าของคนเป็นเบาหวานที่ดำ มีกลิ่น หรือมีหนอง ลุกลามเร็วและเสี่ยงถูกตัดเท้า — ต้องให้แพทย์ดูวันนี้",
      [f"ไปโรงพยาบาลวันนี้ ถ้ามีไข้ หนาวสั่น แดงลามขึ้นขา หรือน้ำตาลสูงคุมไม่ได้ ไปห้องฉุกเฉินเลย — ไปเองไม่ไหวโทร {EMS_TH}",
       "ระหว่างนี้ห้ามเดินลงน้ำหนักเท้านั้น ห้ามแช่น้ำร้อน ห้ามทายาสมุนไพรหรือยาสีฟัน — ล้างด้วยน้ำเกลือแล้วปิดผ้าก๊อซสะอาด",
       "ป้องกันแผลใหม่: ดูเท้าทุกวัน (ใช้กระจกส่องฝ่าเท้า) ใส่รองเท้าตลอดแม้ในบ้าน และตรวจเท้ากับคลินิกเบาหวานปีละครั้ง"],
      "มีไข้หรือแดงลามขึ้นขาไหม?"),
     ("A black, smelly or pus-filled wound on a diabetic foot can spread fast and risk amputation — it needs a doctor today.",
      ["Go in today; with fever, chills, redness spreading up the leg or very high sugars, go to the ER.",
       "Until then keep weight off that foot, no hot soaks or home remedies; clean with saline and cover with clean gauze.",
       "To prevent new ones: check feet daily (a mirror for the soles), always wear shoes, and get a yearly diabetic foot check."],
      "Is there a fever or redness spreading up the leg?")),

    ("kp_sedative_alcohol",
     r"(?:ยานอนหลับ|ยากล่อมประสาท|ยาคลายเครียด|ยาคลายกังวล|ยาแก้ปวดแรง|ทรามาดอล|ยาแก้แพ้)\S{0,12}(?:กับ|ร่วมกับ|แล้ว(?:ก็)?(?:ดื่ม|กิน))\S{0,4}(?:เหล้า|แอลกอฮอล์|เบียร์|ไวน์)"
     r"|(?:เหล้า|เบียร์|แอลกอฮอล์)\S{0,10}(?:แล้ว)?(?:กิน|ทาน)\S{0,4}(?:ยานอนหลับ|ยากล่อมประสาท|ยาคลายเครียด|ทรามาดอล)"
     r"|\b(?:sleeping pills?|benzos?|xanax|valium|ativan|klonopin|ambien|oxy\w*|opioids?|tramadol|codeine)\b[^\n]{0,24}?\b(?:with|and|after|on top of)\b[^\n]{0,8}?\b(?:alcohol|drinking|drinks|beer|wine|vodka|whiskey)\b",
     85, True,
     (f"ยานอนหลับหรือยากล่อมประสาทกับเหล้า ทำให้หายใจช้าลงจนหยุดได้ — ต้องมีคนเฝ้าและพร้อมโทร {EMS_TH}",
      [f"ถ้าปลุกไม่ค่อยตื่น หายใจช้ากว่า 10 ครั้งต่อนาที หายใจกรน ปากเขียว โทร {EMS_TH} ตอนนี้ แล้วจับนอนตะแคง",
       "อย่าปล่อยให้นอนคนเดียวคืนนี้ ห้ามกินยาหรือดื่มเพิ่ม และห้ามทำให้อาเจียน · โทรถามศูนย์พิษวิทยา 1367 ได้ 24 ชม. บอกชื่อยา จำนวน และเวลาที่กิน",
       f"ถ้าตั้งใจกินเพื่อทำร้ายตัวเอง บอกเจ้าหน้าที่ตรงๆ แล้วโทร {MENTAL_TH} คุยได้ตลอด — คุณไม่ต้องผ่านคืนนี้คนเดียว"],
      "กินยาอะไร กี่เม็ด ดื่มไปเท่าไร และตอนนี้มีใครอยู่ด้วย?"),
     ("Sleeping pills or sedatives with alcohol can slow breathing until it stops — someone needs to stay with you, ready to call for help.",
      [f"If it's hard to wake, breathing is slower than 10 a minute, there's snoring-like breathing or blue lips, {_EMS_EN} and put them on their side.",
       "Don't sleep alone tonight, take nothing more, and don't make yourself sick; poison control can advise (US 1-800-222-1222).",
       "If you took them to hurt yourself, say so to the responders — and you can call or text 988 (US) or 116 123 (UK) right now."],
      "What did you take, how many, how much did you drink, and is anyone with you?")),

    ("kp_alcohol_withdrawal_en",
     r"\b(?:shakes|shaking|tremors?|seeing things|hallucinat\w*|sweats|seizures?)\b[^\n]{0,30}?\b(?:when|after|if) (?:i|he|she|they) (?:stop|stops|stopped|quit|quits)(?: drinking)?\b"
     r"|\b(?:alcohol|drinking) withdrawal\b|\bdetox(?:ing)? from (?:alcohol|drinking)\b",
     65, False,
     ("", [], ""),
     ("After heavy daily drinking, stopping suddenly can be dangerous — withdrawal can cause seizures.",
      ["Don't quit cold turkey on your own; see a doctor today about a supervised (medical) detox — medicines make it much safer.",
       f"Confusion, seeing or hearing things, a seizure, a racing heart or high fever during withdrawal means {_EMS_EN}.",
       "Free confidential help: US SAMHSA 1-800-662-4357, UK Drinkline 0300 123 1110."],
      "How much do you usually drink a day, and when was your last drink?")),

    ("kp_jellyfish",
     r"(?:โดน|ถูก)แมงกะพรุน|แมงกะพรุน\S{0,12}(?:ต่อย|ช็อต|แทง|ไหม้|ปวด|แสบ|โดน)|\b(?:jelly ?fish|box jelly|man o'? ?war)\b[^\n]{0,12}?\bst(?:ing|ung)\b|\bstung by (?:a )?(?:jelly ?fish|box jelly|man o'? ?war)\b",
     70, False,
     ("โดนแมงกะพรุนให้ราดน้ำส้มสายชูก่อน — ห้ามขยี้และห้ามล้างด้วยน้ำจืด",
      ["ขึ้นจากน้ำ แล้วราดน้ำส้มสายชูบนแผลต่อเนื่องอย่างน้อย 30 วินาที (ชายหาดในไทยหลายแห่งมีขวดน้ำส้มสายชูตั้งไว้) แล้วค่อยใช้ถุงมือหรือไม้คีบหนวดออก",
       "ห้ามขยี้ ห้ามราดน้ำจืด ห้ามใช้ปัสสาวะหรือแอลกอฮอล์ — ทำให้เข็มพิษปล่อยพิษเพิ่ม",
       f"หายใจลำบาก เจ็บหน้าอก หมดสติ สับสน หรือแผลกว้าง (โดยเฉพาะแมงกะพรุนกล่อง) โทร {EMS_TH} ทันที — เตรียม CPR ถ้าหยุดหายใจ"],
      "ตอนนี้หายใจปกติไหม และแผลกว้างแค่ไหน?"),
     ("For a jellyfish sting, pour vinegar first — don't rub it and don't rinse with fresh water.",
      ["Get out of the water and pour vinegar over the sting for at least 30 seconds, then lift off tentacles with gloves or tweezers.",
       "No rubbing, fresh water, urine or alcohol — they make the stingers fire more venom.",
       f"Trouble breathing, chest pain, confusion, collapse or a large sting (especially box jellyfish): {_EMS_EN} and be ready to start CPR."],
      "Is breathing normal right now, and how big is the sting?")),

    ("kp_elevator",
     r"ติด(?:อยู่)?(?:ใน)?ลิฟต์|ลิฟต์(?:ค้าง|ติด|เสีย)\S{0,10}(?:อยู่ข้างใน|ข้างใน|ออกไม่ได้|ติดอยู่)|\b(?:stuck|trapped) in (?:an?|the) (?:elevator|lift)\b|\b(?:elevator|lift) (?:is )?stuck\b",
     50, False,
     ("ติดลิฟต์น่ากลัวแต่ส่วนใหญ่ปลอดภัย — ลิฟต์ไม่ตกเพราะมีเบรกฉุกเฉินหลายชั้น",
      ["กดปุ่มกริ่ง/อินเตอร์คอมในลิฟต์ แล้วโทรหา รปภ. หรือนิติบุคคลของอาคาร บอกชื่ออาคาร หมายเลขลิฟต์ และชั้น · ถ้าไม่มีใครตอบ โทร 199",
       "ห้ามงัดประตูหรือปีนออกทางเพดานเอง — อันตรายกว่าการรอ · นั่งลงหายใจช้าๆ อากาศในลิฟต์มีพอ",
       f"ถ้ามีคนเป็นลม หายใจลำบาก หรือมีโรคประจำตัว บอกตอนโทรให้ชัด หรือโทร {EMS_TH}"],
      "แจ้ง รปภ. หรือกดกริ่งได้แล้วหรือยัง?"),
     ("Being stuck in a lift is frightening but usually safe — lifts have several emergency brakes and don't fall.",
      ["Press the alarm or intercom and call building security, giving the building, lift number and floor; if nobody answers, call the fire service (199 in Thailand, 911, 112, 999).",
       "Don't force the doors or climb out through the ceiling — that's more dangerous than waiting. Sit down and breathe slowly; there is enough air.",
       "If anyone faints, can't breathe well or has a medical condition, say so clearly when you call."],
      "Have you been able to reach security or press the alarm?")),

    ("kp_fire_en",
     r"\b(?:the |a )?(?:house|building|apartment|flat|room|unit|place) (?:next door|nearby|across the (?:street|hall)|downstairs|upstairs) is on fire\b|\bneighbou?rs?'? (?:house|apartment|flat|place) is on fire\b|\b(?:fire|smoke) in (?:the|our) (?:hallway|stairwell|corridor)\b",
     85, True,
     ("", [], ""),
     ("Get out and stay out — smoke is the main danger, not the flames.",
      ["Call the fire service now (199 in Thailand, 911 in the US, 112 in Europe, 999 in the UK) and give the exact address.",
       "If the hallway is clear, leave by the stairs (never the lift), shutting doors behind you; if it's full of smoke, stay in your room, block the gap under the door with wet towels and signal from a window.",
       "Stay low where the air is cleaner, warn neighbours as you go, and don't go back in for anything."],
      "Is the way out of your building clear of smoke right now?")),

    ("kp_lgbt_family",
     r"(?:เกย์|เลสเบี้ยน|เลส|ทรานส์|ข้ามเพศ|ไบ|LGBT\w*|เพศทางเลือก|กะเทย|ทอม)[^\n]{0,24}?(?:ไล่(?:ออก)?(?:จากบ้าน)?|ไม่ยอมรับ|ตัดขาด|ด่า|ตี|บังคับ(?:แต่ง|ให้เปลี่ยน|รักษา))"
     r"|(?:ไล่(?:ออก)?(?:จากบ้าน)?|ไม่ยอมรับ|ตัดขาด)[^\n]{0,24}?(?:เพราะ)?(?:เป็น)?(?:เกย์|เลสเบี้ยน|ทรานส์|ข้ามเพศ|LGBT\w*|เพศทางเลือก)"
     r"|\b(?:kick(?:ed|ing)? me out|disown\w*|throw me out|conversion therapy)\b[^\n]{0,30}?\b(?:gay|lesbian|bi(?:sexual)?|trans\w*|queer|lgbt\w*)\b",
     60, False,
     ("ตัวตนของคุณไม่ใช่ความผิด — ตอนนี้เรื่องแรกคือมีที่อยู่ที่ปลอดภัย",
      ["ถ้ากำลังจะถูกไล่ออกหรือไม่ปลอดภัยในบ้าน โทร 1300 (พม. 24 ชม.) ขอที่พักฉุกเฉินได้ · เก็บบัตรประชาชน ยาประจำตัว ที่ชาร์จ และเงินติดตัวไว้",
       "\"การบำบัดเปลี่ยนเพศวิถี\" ไม่ได้ผลและทำร้ายจิตใจ — ไม่ต้องยอมไป ถ้าถูกบังคับหรือถูกทำร้าย แจ้ง 191 ได้",
       f"เครียดหรือคิดทำร้ายตัวเอง โทร {MENTAL_TH} ได้ตลอด — หาเพื่อนหรือกลุ่มที่ยอมรับคุณสักคน การมีคนเข้าใจแม้คนเดียวช่วยได้มาก"],
      "คืนนี้คุณมีที่ที่ปลอดภัยไว้นอนไหม?"),
     ("Who you are isn't something you did wrong — the first thing right now is a safe place to stay.",
      ["If you're being kicked out or aren't safe at home, contact a youth or LGBTQ+ housing service (US: The Trevor Project 1-866-488-7386 or text START to 678-678; UK: akt.org.uk). Keep your ID, medicines, charger and some money with you.",
       "\"Conversion therapy\" doesn't work and causes harm — you don't have to go. If you're forced or hurt, call the police.",
       "If you feel overwhelmed or think about hurting yourself, call or text 988 (US) or 116 123 (UK) any time."],
      "Do you have somewhere safe to sleep tonight?")),

    ("kp_child_came_out",
     r"ลูก\S{0,8}(?:บอกว่า|เพิ่งบอกว่า|ยอมรับว่า|เปิดตัวว่า)?\S{0,4}(?:เป็น|ชอบ)\S{0,2}(?:เกย์|เลสเบี้ยน|ทรานส์|ข้ามเพศ|ไบ|LGBT\w*|ผู้ชายด้วยกัน|ผู้หญิงด้วยกัน)"
     r"|\bmy (?:son|daughter|kid|child|teen)\b[^\n]{0,24}?\b(?:came out|told (?:me|us) (?:he|she|they)(?:'s| is| are)|is) (?:as )?(?:gay|lesbian|bi(?:sexual)?|trans\w*|queer|non-?binary)\b",
     25, False,
     ("ลูกเลือกบอกคุณ แปลว่าลูกไว้ใจคุณมาก — คุณไม่จำเป็นต้องมีคำตอบทุกข้อในวันนี้",
      ["ประโยคแรกสำคัญที่สุด: \"ขอบคุณที่บอกนะ พ่อ/แม่ยังรักลูกเหมือนเดิม\" — ถ้ายังสับสน บอกได้ว่าขอเวลาทำความเข้าใจ แต่ไม่โกรธลูก",
       "เด็กที่ครอบครัวยอมรับ มีความเสี่ยงซึมเศร้าและทำร้ายตัวเองต่ำกว่ามาก · หลีกเลี่ยง \"การบำบัดเปลี่ยนเพศวิถี\" เพราะไม่ได้ผลและทำร้ายลูก",
       f"ถ้าคุณเองเครียดหรือไม่รู้จะเริ่มยังไง ปรึกษา {MENTAL_TH} ได้ — สำหรับพ่อแม่ก็ได้ ไม่ใช่เฉพาะลูก"],
      "ตอนนี้สิ่งที่คุณกังวลที่สุดคือเรื่องอะไร?"),
     ("Your child chose to tell you — that means they trust you a lot. You don't need every answer today.",
      ["The first words matter most: \"Thank you for telling me, I love you just the same.\" If you're unsure, it's fine to say you need time to understand — just not that you're angry.",
       "Young people whose families accept them have much lower rates of depression and self-harm; avoid \"conversion therapy\", which doesn't work and causes harm.",
       "Support for parents exists too (PFLAG in the US, FFLAG in the UK)."],
      "What worries you most right now?")),

    ("kp_death_at_home",
     r"(?:พ่อ|แม่|ยาย|ตา|ปู่|ย่า|สามี|ภรรยา|ลูก|ญาติ|ผู้ป่วย|คนในบ้าน)\S{0,6}(?:เสีย(?:ชีวิต)?|ตาย|สิ้นใจ)\S{0,4}(?:ที่บ้าน|ในบ้าน)|แจ้ง(?:การ)?ตาย|(?:ใบ)?มรณบัตร|หนังสือรับรองการตาย"
     r"|\b(?:died|passed away|has died) (?:at home|in (?:his|her|their) sleep)\b|\bdeath certificate\b|\bwhat (?:do i|to) do (?:now )?(?:when|after) (?:someone|my \w+) dies\b",
     30, False,
     ("ขอแสดงความเสียใจด้วยนะ — ไม่ต้องรีบทำทุกอย่างพร้อมกัน ทำตามลำดับนี้ทีละขั้นก็พอ",
      [f"ถ้าเสียชีวิตกะทันหันหรือไม่แน่ใจว่าเสียแล้ว โทร {EMS_TH} ก่อน · ถ้าไม่ใช่การเสียจากโรคที่รักษาอยู่ (เช่น อุบัติเหตุ) แจ้งตำรวจ 191 และอย่าเคลื่อนย้ายร่าง",
       "เสียที่บ้าน ต้องแจ้งตายที่สำนักทะเบียน (อำเภอ/เขต/เทศบาล) ภายใน 24 ชั่วโมง — เตรียมบัตรประชาชนและทะเบียนบ้านของผู้เสียชีวิตกับของผู้แจ้ง และหนังสือรับรองการตายจากแพทย์ หรือ รพ.สต. ถ้ามี",
       "หลังได้มรณบัตร ค่อยติดต่อวัด ธนาคาร ประกันสังคม (ค่าทำศพ/เงินสงเคราะห์) และประกันชีวิต — ให้ญาติช่วยแบ่งงานกันได้"],
      "ตอนนี้มีใครอยู่ด้วยไหม?"),
     ("I'm so sorry. You don't have to do everything at once — just take these one at a time.",
      [f"If the death was sudden or you're not sure they've died, {_EMS_EN}. If it wasn't from a known illness, the police also need to be told; don't move them.",
       "If it was expected (an illness they were being treated for), call their doctor or hospice to confirm the death and get the medical certificate, then register the death with the local registry office within the time your country requires.",
       "After that come the funeral home, bank, pension or social security and insurance — let family share the tasks."],
      "Is anyone with you right now?")),

    ("kp_will",
     r"\b(?:write|make|making|writing) (?:a|my) will\b|\blast will\b",  # ไทยมีคำตอบเดิมใน kernel อยู่แล้ว
     10, False,
     ("ทำพินัยกรรมเองได้ ไม่จำเป็นต้องจ้างทนายเสมอไป — แค่ต้องทำให้ถูกแบบ",
      ["แบบที่ทำง่าย: เขียนหรือพิมพ์ ลงวันที่ ลงชื่อต่อหน้าพยานอย่างน้อย 2 คนพร้อมกัน แล้วพยานลงชื่อด้วย · พยานต้องไม่ใช่คนที่ได้รับมรดกตามพินัยกรรมนั้น (และคู่สมรสของเขา)",
       "หรือเขียนด้วยลายมือตัวเองทั้งฉบับ ลงวันที่และลายมือชื่อ ก็ใช้ได้ · อยากให้มั่นใจที่สุด ทำพินัยกรรมเอกสารฝ่ายเมืองที่อำเภอหรือเขต",
       "ระบุทรัพย์ให้ชัด (เลขโฉนด เลขบัญชี) และตั้งผู้จัดการมรดก · ปรึกษาทนายฟรีที่สภาทนายความ 1167"],
      "อยากแบ่งทรัพย์สินแบบไหน และมีใครที่อาจโต้แย้งไหม?"),
     ("You can make a will yourself — it just has to follow the right form.",
      ["Rules differ by country, but most require it in writing, dated, signed in front of witnesses who also sign, and witnesses shouldn't be people who inherit under it.",
       "Name your executor and describe assets precisely (account numbers, property titles).",
       "For anything complex — property abroad, a business, children from different relationships — a lawyer or legal aid clinic is worth it."],
      "How do you want things divided, and is anyone likely to dispute it?")),

    ("kp_custody",
     r"(?:หย่า|เลิกกัน|แยกทาง)[^\n]{0,24}?(?:ไม่ให้(?:ฉัน|ผม)?(?:เจอ|เห็น|พบ)ลูก|ไม่ให้ลูก(?:มา)?(?:เจอ|หา)|แย่งลูก|พาลูกหนี|อำนาจปกครอง|สิทธิ์เลี้ยงลูก)|อำนาจปกครองบุตร"
     r"|\b(?:won'?t let me see (?:the|my) (?:kids?|children|son|daughter)|custody (?:battle|dispute|of (?:my|our|the) (?:kids?|children))|took (?:the|my) kids? (?:and left|away))\b",
     30, False,
     ("การได้เจอลูกหลังหย่าเป็นสิทธิ์ที่ขอศาลได้ — และเป็นสิทธิ์ของลูกด้วย",
      ["ในไทย ถ้าไม่ได้จดทะเบียนสมรส พ่อยังไม่มีอำนาจปกครองโดยอัตโนมัติ ต้องจดทะเบียนรับรองบุตรก่อน · ถ้าหย่าแล้ว ดูว่าในบันทึกการหย่าหรือคำพิพากษาตกลงเรื่องลูกไว้อย่างไร",
       "ยื่นคำร้องขอใช้อำนาจปกครองหรือขอติดต่อลูกที่ศาลเยาวชนและครอบครัวได้ — ศาลดูประโยชน์ของเด็กเป็นหลัก · ปรึกษาฟรีที่สภาทนายความ 1167",
       "จดวันที่ขอเจอแล้วถูกปฏิเสธ เก็บแชท และจ่ายค่าเลี้ยงดูต่อเนื่อง · อย่าพาลูกไปโดยพลการ เพราะจะเสียเปรียบในศาล"],
      "ตอนหย่าได้ตกลงเรื่องลูกไว้เป็นลายลักษณ์อักษรไหม?"),
     ("Seeing your children after a divorce is something you can ask a court to protect — it's your children's right too.",
      ["Check what your divorce agreement or court order says about the children; if there's none, you can apply to the family court for contact or custody.",
       "Keep a record of each refused visit and the messages, and keep paying child support — it all counts.",
       "Don't take the children without agreement; get advice from legal aid or a family lawyer first."],
      "Was there a written agreement about the children when you separated?")),

    ("kp_parcel_sms_en",
     r"\b(?:missed|undelivered|held|pending|failed) (?:parcel|package|delivery|shipment)\b[^\n]{0,40}?\b(?:link|click|text|sms|message|fee|pay)\b|\b(?:text|sms|message)\b[^\n]{0,30}?\b(?:parcel|package|delivery)\b[^\n]{0,30}?\b(?:link|fee)\b",
     55, False,
     ("", [], ""),
     ("Texts about a missed parcel with a link are one of the most common scams — don't click it.",
      ["Check delivery status only in the courier's official app or by typing their website yourself; real couriers rarely ask for a fee by text.",
       "If you already clicked and entered card or bank details, call your bank now to block the card, and change any password you typed.",
       "Report it (US: forward to 7726; UK: forward to 7726) and delete the message."],
      "Did you click the link or enter any details?")),

    ("kp_abuse_past_en",
     r"\b(?:i was|i got|i've been) (?:sexually )?(?:abused|molested|assaulted) (?:as a (?:child|kid|teen)|when i was (?:a )?(?:child|kid|young|little|\d{1,2}))\b|\bchildhood (?:sexual )?abuse\b",
     50, False,
     ("", [], ""),
     ("What happened to you as a child was not your fault — and the nightmares are your mind still trying to protect you.",
      ["Trauma-focused therapy (such as TF-CBT or EMDR) helps a lot, even many years later; you can ask a GP or counsellor for a referral.",
       "Support lines for adult survivors: US RAINN 1-800-656-4673, UK NAPAC 0808 801 0331.",
       "If the person who hurt you may still be around children, you can report it at any time — there's often no time limit."],
      "Do you have anyone you can talk to about this, even a little?")),

    # ── รอบ 3: ผู้สูงอายุ · แรงงานข้ามชาติ · เด็ก ─────────────────────────────────────────────────────
    ("kp_child_in_car",
     r"(?:(?<!หลาย)(?<!กี่)(?<!สอง)(?<!สาม)(?<!\d)(?<!\d )ลูก(?!โป่ง|ค้า|จ้าง|หนี้|บอล|ชิ้น|เต๋า|ศิษย์|กุญแจ|ปืน|อม|ตา|น้อง|เห็บ)|เด็ก|ทารก|หลาน|น้อง)[^\n]{0,20}?(?:ถูก|โดน)?(?:ลืม|ติด|ขัง|ล็อก|ทิ้ง)(?:อยู่|ไว้)?\s?(?:ใน|บน)รถ|(?:ลืม|ทิ้ง|ล็อก)(?:(?<!หลาย)(?<!กี่)(?<!สอง)(?<!สาม)(?<!\d)(?<!\d )ลูก(?!โป่ง|ค้า|จ้าง|หนี้|บอล|ชิ้น|เต๋า|ศิษย์|กุญแจ|ปืน|อม|ตา|น้อง|เห็บ)|เด็ก|หลาน|ทารก)\S{0,6}(?:ไว้)?(?:ใน|บน)รถ"
     r"|\b(?:child|kid|baby|toddler|son|daughter)\b[^\n]{0,20}?\b(?:left|locked|stuck|trapped|forgotten)\b[^\n]{0,10}?\bin (?:a|the|my|his|her|their) (?:hot )?car\b"
     r"|\b(?:left|forgot) (?:my|the|a|our) (?:baby|child|kid|toddler|son|daughter) in the car\b",
     85, True,
     ("เด็กติดอยู่ในรถ อุณหภูมิในรถขึ้นเร็วมาก — เอาเด็กออกมาก่อนเป็นอันดับแรก",
      [f"ถ้าล็อกและไม่มีกุญแจ โทร 191 หรือ {EMS_TH} ทันที แล้วทุบกระจกบานที่อยู่ไกลตัวเด็กที่สุด — ไม่ต้องรอเจ้าของรถถ้าเด็กซึมหรือไม่ตอบสนอง",
       "เอาออกมาแล้วพาเข้าที่ร่มหรือห้องแอร์ ถอดเสื้อผ้าหนา เช็ดตัวด้วยน้ำเย็นแล้วพัดลม · ถ้ายังตื่นดีให้จิบน้ำทีละน้อย",
       f"ถ้าไม่หายใจหรือไม่รู้สึกตัว โทร {EMS_TH} แล้วเริ่มกดหน้าอก · แม้เด็กดูปกติ ก็ให้แพทย์ตรวจวันนี้"],
      "ตอนนี้เด็กยังอยู่ในรถไหม และยังตอบสนองอยู่หรือเปล่า?"),
     ("A child in a car heats up very fast — getting them out comes first.",
      [f"If it's locked and there's no key, {_EMS_EN}, and break the window farthest from the child — don't wait for the owner if the child is drowsy or not responding.",
       "Once out, move them into shade or air conditioning, remove heavy clothing, sponge with cool water and fan them; small sips of water only if fully awake.",
       "If they're not breathing or not responding, start CPR while help comes; even if they seem fine, a doctor should check them today."],
      "Is the child still in the car, and are they responding?")),

    ("kp_near_drowning",
     r"(?:จมน้ำ|ตกน้ำ|ตกสระ|สำลักน้ำ(?!ลาย)(?![^\n]{0,60}?(?:นิดหน่อย|หายเอง|หายแล้ว|ตอนดื่ม|ตอนกิน)))[^\n]{0,30}?(?:ช่วย(?:ขึ้นมา|ไว้|ทัน)|ขึ้นมาแล้ว|ฟื้น|ไอ|หายใจ(?:เร็ว|หอบ|ลำบาก)|ซึม|อาเจียน)"
     r"|\b(?:almost|nearly) drown(?:ed|ing)?\b|\bdrown\w*\b[^\n]{0,30}?\b(?:coughing|cough|breathing (?:fast|hard)|vomit\w*|drowsy|sleepy)\b"
     r"|\bpulled (?:him|her|them|my \w+) out of the (?:water|pool|river|sea)\b",
     85, True,
     ("เด็กหรือผู้ใหญ่ที่เกือบจมน้ำ แม้ช่วยขึ้นมาแล้วและดูดีขึ้น ปอดยังแย่ลงได้ในอีกหลายชั่วโมง",
      [f"ถ้าไม่หายใจ โทร {EMS_TH} แล้วเป่าปาก 5 ครั้งก่อน ตามด้วยกดหน้าอก — คนจมน้ำขาดออกซิเจนก่อน ห้ามจับห้อยหัวหรือกดท้องเอาน้ำออก",
       "ถ้าหายใจแต่ยังไอไม่หยุด หายใจเร็วหรือหอบ อาเจียน ซึม หรือสับสน พาไปโรงพยาบาลเดี๋ยวนี้ · ถ้าอาเจียน จับนอนตะแคง",
       "ถอดเสื้อผ้าเปียก ห่มผ้าให้อุ่น · แม้ดูปกติแล้ว ให้มีคนเฝ้าใกล้ชิดอย่างน้อย 8 ชั่วโมง ถ้าอาการใดข้างบนกลับมา ไปโรงพยาบาลทันที"],
      "ตอนนี้ยังไออยู่ หรือหายใจเร็วกว่าปกติไหม?"),
     ("After nearly drowning, the lungs can get worse over the next several hours, even if they seem better now.",
      [f"If they're not breathing, {_EMS_EN} and give 5 rescue breaths before chest compressions — don't hold them upside down or press the belly to get water out.",
       "If they're breathing but keep coughing, breathe fast or hard, vomit, or are drowsy or confused, go to the ER now; lay them on their side if vomiting.",
       "Remove wet clothes and keep them warm. Even if they seem fine, keep someone close for at least 8 hours and go in at once if any of those signs appear."],
      "Are they still coughing, or breathing faster than usual?")),

    ("kp_febrile_seizure",
     r"(?:(?<!หลาย)(?<!กี่)(?<!สอง)(?<!สาม)(?<!\d)(?<!\d )ลูก(?!โป่ง|ค้า|จ้าง|หนี้|บอล|ชิ้น|เต๋า|ศิษย์|กุญแจ|ปืน|อม|ตา|น้อง|เห็บ)|เด็ก|หลาน|ทารก|น้อง)[^\n]{0,24}?(?:ชัก(?!(?:ดิ้นชัก)?งอ[^\n]{0,30}(?:เอา|ของเล่น|ห้าง|งอแง|อยากได้|ร้องไห้)|ชวน|จูง|นำ|ช้า|ธง|ว่าว|ใย|สีหน้า|ไม่อยาก)|ตัวเกร็ง\S{0,6}ตาค้าง|ตาเหลือก)|ชักจากไข้|ไข้\S{0,6}ชัก(?!ชวน|จูง|นำ)"
     r"|\bfebrile (?:seizure|convulsion)s?\b|\b(?:child|kid|son|daughter|toddler|boy|girl|baby|infant)\b[^\n]{0,30}?\b(?:seizure|fitting|convuls\w*|had a fit)\b",
     85, True,
     ("ลูกชัก น่ากลัวมาก แต่ทำตามนี้ได้เลย — ส่วนใหญ่หยุดเองในไม่กี่นาที",
      ["ระหว่างชัก: วางลงบนพื้นนอนตะแคง เอาของแข็งออกรอบตัว ห้ามงัดปาก ห้ามเอาอะไรใส่ปาก ห้ามป้อนยาหรือน้ำ ห้ามกดตัวไว้ — ดูเวลาไว้",
       f"โทร {EMS_TH} ถ้าชักนานเกิน 5 นาที ชักซ้ำ หายใจลำบากหรือปากเขียว หลังชักไม่ตื่น อายุน้อยกว่า 6 เดือน หรือมีคอแข็ง ผื่นจุดเลือด",
       "หยุดชักแล้วก็ต้องพบแพทย์วันนี้ เพื่อหาสาเหตุของไข้ — เมื่อตื่นดีแล้วค่อยให้ยาลดไข้ตามน้ำหนักตัว และเช็ดตัวด้วยน้ำอุ่น"],
      "ตอนนี้ยังชักอยู่ไหม และชักมากี่นาทีแล้ว?"),
     ("A seizure in your child is terrifying, but here is what to do — most stop on their own within a few minutes.",
      ["During it: lay them on their side on the floor, move hard things away, put nothing in their mouth, don't give medicine or water, don't hold them down — and time it.",
       f"If it lasts over 5 minutes, happens again, they struggle to breathe or turn blue, don't wake up afterwards, are under 6 months, or have a stiff neck or rash, {_EMS_EN}.",
       "Even once it stops, see a doctor today to find the cause of the fever; give fever medicine by weight only once they're fully awake."],
      "Is it still happening, and how many minutes has it been?")),

    ("kp_child_dehydration",
     r"(?:(?<!หลาย)(?<!กี่)(?<!สอง)(?<!สาม)(?<!\d)(?<!\d )ลูก(?!โป่ง|ค้า|จ้าง|หนี้|บอล|ชิ้น|เต๋า|ศิษย์|กุญแจ|ปืน|อม|ตา|น้อง|เห็บ)|เด็ก|ทารก|หลาน|น้อง)[^\n]{0,30}?(?:ท้องเสีย|ถ่ายเหลว|ถ่ายเป็นน้ำ|อาเจียน|อ้วก)[^\n]{0,30}?(?:ไม่ฉี่|ไม่ปัสสาวะ|ฉี่น้อย|ไม่มีฉี่|ปากแห้ง|ร้องไม่มีน้ำตา|ตาโหล|กระหม่อมบุ๋ม|ซึม|ปลุกไม่ค่อยตื่น)"
     r"|\b(?:baby|child|kid|toddler|son|daughter|infant)\b[^\n]{0,30}?\b(?:diarrh\w*|vomit\w*|throwing up)\b[^\n]{0,40}?\b(?:no wet diapers?|not peeing|hasn'?t peed|no pee|no tears|very sleepy|sunken|dry mouth|floppy)\b",
     80, True,
     ("ท้องเสียหรืออาเจียนร่วมกับไม่ฉี่ ปากแห้ง หรือซึม เป็นสัญญาณขาดน้ำในเด็ก — ต้องให้แพทย์ดูวันนี้",
      [f"ไปโรงพยาบาลเดี๋ยวนี้ (หรือโทร {EMS_TH}) ถ้าไม่ฉี่เกิน 6–8 ชั่วโมง ซึมหรือปลุกยาก ตาโหลหรือกระหม่อมบุ๋ม ดื่มอะไรก็อาเจียนออกหมด หรือถ่ายเป็นเลือด",
       "ระหว่างนี้ให้ผงเกลือแร่ ORS (ไม่ใช่เกลือแร่ของนักกีฬา น้ำอัดลม หรือน้ำผลไม้) ทีละ 1 ช้อนชาทุก 1–2 นาที · ลูกที่กินนมแม่ให้กินต่อได้",
       "ห้ามให้ยาหยุดถ่ายในเด็ก · จดว่าฉี่ครั้งล่าสุดกี่โมง ถ่ายกี่ครั้ง ไว้บอกแพทย์"],
      "ลูกอายุเท่าไร และฉี่ครั้งล่าสุดเมื่อไร?"),
     ("Diarrhoea or vomiting with no pee, a dry mouth or drowsiness are signs of dehydration in a child — they need a doctor today.",
      ["Go to the ER now if there's been no pee or wet nappy for 6–8 hours, they're drowsy or hard to wake, have sunken eyes or soft spot, can't keep any fluid down, or there's blood in the stool.",
       "Meanwhile give oral rehydration solution (ORS — not sports drinks, soda or juice), one teaspoon every 1–2 minutes; keep breastfeeding if you are.",
       "Don't give anti-diarrhoea medicine to children; note the time of the last pee and how many stools, for the doctor."],
      "How old is your child, and when did they last pee?")),

    ("kp_delirium",
     r"(?:ยาย|ตา(?!ย|ม|ก|ส|ร)|ปู่|ย่า|พ่อ|แม่|ผู้สูงอายุ|คนแก่|อายุ\s?[6-9]\d)[^\n]{0,30}?(?:จู่ๆ|กะทันหัน|ทันที|ปุบปับ|ตั้งแต่เมื่อวาน|ตั้งแต่เมื่อคืน|เมื่อคืน|วันนี้)[^\n]{0,10}?(?:สับสน|เพ้อ|พูดไม่รู้เรื่อง|จำคนไม่ได้|ซึมลง|ไม่รู้ตัว|เห็นภาพหลอน)"
     r"|(?:ยาย|ตา(?!ย|ม|ก|ส|ร)|ปู่|ย่า|พ่อ|แม่|ผู้สูงอายุ|คนแก่)[^\n]{0,20}?(?:สับสน|เพ้อ|พูดไม่รู้เรื่อง)[^\n]{0,10}?(?:กะทันหัน|ทันที|ปุบปับ|ตั้งแต่เมื่อวาน|เมื่อคืน)",
     80, True,
     ("ผู้สูงอายุที่สับสนขึ้นมากะทันหัน ไม่ใช่ 'แก่แล้วเป็นธรรมดา' — มักมีสาเหตุที่รักษาได้ ต้องให้แพทย์ดูวันนี้",
      [f"เช็คก่อน: หน้าเบี้ยว แขนขาอ่อนแรงข้างเดียว พูดไม่ชัด หรือปลุกไม่ตื่น อาจเป็นสโตรก โทร {EMS_TH} ตอนนี้",
       "สาเหตุที่พบบ่อยคือติดเชื้อ (ทางเดินปัสสาวะ ปอด) ขาดน้ำ น้ำตาลต่ำ หรือยาใหม่ — ถ้าเป็นเบาหวานและมีเครื่องตรวจ เจาะน้ำตาลเลย",
       "พาไปโรงพยาบาลวันนี้ พร้อมยาทุกตัวที่กินอยู่ และบอกแพทย์ว่าปกติเขาเป็นอย่างไร เริ่มเปลี่ยนตั้งแต่เมื่อไร"],
      "มีหน้าเบี้ยว แขนขาอ่อนแรง หรือไข้ร่วมด้วยไหม?"),
     ("Sudden confusion in an older person isn't just 'getting old' — it usually has a treatable cause and needs a doctor today.",
      [f"First check for a drooping face, weakness on one side, slurred speech, or being hard to wake — that may be a stroke: {_EMS_EN}.",
       "Common causes are infection (urine, chest), dehydration, low blood sugar, or a new medicine — if they're diabetic and you have a meter, check their sugar.",
       "Take them in today with all their medicines, and tell the doctor what they're normally like and when the change began."],
      "Is there any facial droop, weakness, or fever with it?")),

    ("kp_double_dose",
     r"กินยา\S{0,12}(?:ซ้ำ(?!ๆ)|สองรอบ|2\s?รอบ|สองเท่า|เบิ้ล)|ลืมว่ากิน(?:ยา)?ไปแล้ว|กินยา\S{0,10}ไปแล้วกินอีก"
     r"|\b(?:took|taken|gave (?:him|her|them))\b[^\n]{0,30}?\b(?:pills?|medicine|medication|dose|tablets?|meds)\b[^\n]{0,20}?\b(?:twice|two times|again by mistake)\b|\b(?:double|extra) dose\b|\bdoubled (?:up )?(?:on )?(?:my|her|his) (?:pills|meds|dose)\b",
     60, False,
     ("กินยาซ้ำโดยไม่ตั้งใจเกิดบ่อย ส่วนใหญ่ไม่อันตราย แต่ยาบางกลุ่มต้องโทรถามเดี๋ยวนี้",
      ["โทรศูนย์พิษวิทยารามาธิบดี 1367 (24 ชม.) หรือเภสัชกร บอกชื่อยา ขนาด จำนวนที่กินเกิน และเวลา — ยาความดัน ยาเบาหวาน ยาละลายลิ่มเลือด ยาหัวใจ ยานอนหลับ ต้องถามทันที",
       f"ถ้ามีหน้ามืด เป็นลม ใจสั่นหรือเต้นช้ามาก เหงื่อแตกตัวเย็น สับสน หรือซึม โทร {EMS_TH}",
       "ห้ามกินยามื้อถัดไปจนกว่าจะได้คำแนะนำ · กันพลาดครั้งหน้า: ใช้กล่องยาแบ่งวัน/มื้อ หรือติ๊กในปฏิทินทุกครั้งที่กิน"],
      "ยาตัวไหน กินเกินไปกี่เม็ด และนานแค่ไหนแล้ว?"),
     ("Taking a dose twice by mistake is common and usually not dangerous, but some medicines need a call right now.",
      ["Call poison control or a pharmacist with the medicine name, strength, how much extra and when (US 1-800-222-1222; Thailand 1367) — blood pressure, diabetes, blood thinner, heart and sleeping pills especially.",
       f"If they're faint, dizzy, sweaty, confused, very drowsy, or their heart is racing or very slow, {_EMS_EN}.",
       "Skip the next dose until you've been advised; a weekly pill organiser helps stop it happening again."],
      "Which medicine was it, how much extra, and how long ago?")),

    ("kp_elder_allowance",
     r"(?:เบี้ย(?:ยังชีพ)?(?:ผู้สูงอายุ|คนชรา|คนแก่))[^\n]{0,20}?(?:สมัคร|ลงทะเบียน|ยื่น|เท่าไร|เท่าไหร่|กี่บาท|ขอ|ต้องใช้|เอกสาร|ยังไง|อย่างไร|ได้กี่|เริ่มได้|ย้าย)"
     r"|(?:สมัคร|ลงทะเบียน|ยื่นขอ|ขอรับ)\S{0,6}เบี้ย(?:ยังชีพ)?(?:ผู้สูงอายุ|คนชรา)",
     5, False,
     ("เบี้ยยังชีพผู้สูงอายุ ลงทะเบียนเองได้ที่ท้องถิ่นตามทะเบียนบ้าน",
      ["ใครได้: สัญชาติไทย อายุ 60 ปีขึ้นไป มีชื่อในทะเบียนบ้านในพื้นที่ และไม่ได้รับบำนาญหรือสวัสดิการประจำจากรัฐอยู่แล้ว · ลงทะเบียนล่วงหน้าได้ก่อนอายุครบ 60 ปี",
       "ไปที่ อบต. เทศบาล หรือสำนักงานเขต (กทม.) พร้อมบัตรประชาชน ทะเบียนบ้าน และสมุดบัญชีธนาคาร (หรือพร้อมเพย์ที่ผูกบัตรประชาชน) · ย้ายบ้านต้องไปลงทะเบียนใหม่ที่ใหม่",
       "อัตราแบบขั้นบันได: 60–69 ปี 600 บาท · 70–79 ปี 700 บาท · 80–89 ปี 800 บาท · 90 ปีขึ้นไป 1,000 บาท ต่อเดือน — สอบถามเพิ่ม/เงินไม่เข้า ติดต่อท้องถิ่นนั้น หรือ พม. 1300"],
      "ตอนนี้อายุเท่าไร และมีชื่อในทะเบียนบ้านที่ไหน?"),
     ("Thailand's old-age allowance is registered for at your local administration office.",
      ["Thai nationals aged 60+ registered at that address who don't already get a state pension qualify; you can register shortly before turning 60.",
       "Go to the local SAO, municipality or district office (Bangkok) with your ID card, house registration and a bank book or PromptPay linked to your ID.",
       "Monthly amounts rise with age: 600 baht (60–69), 700 baht (70–79), 800 baht (80–89), 1,000 baht (90+); for problems, ask that office or call 1300."],
      "How old are you, and where is your house registration?")),

    ("kp_work_injury",
     r"(?:บาดเจ็บ|เจ็บตัว|ประสบอันตราย|อุบัติเหตุ|เครื่องจักร\S{0,6}(?:หนีบ|ตัด|ทับ)|ตกจาก(?:นั่งร้าน|ที่สูง)|นิ้วขาด)[^\n]{0,20}?(?:จากงาน|จากการทำงาน|ขณะทำงาน|ตอนทำงาน|ในที่ทำงาน|ในโรงงาน|ไซต์งาน|ที่ไซต์)"
     r"|(?:เจ็บ|บาดเจ็บ)จาก(?:การ)?(?:ทำ)?งาน|กองทุนเงินทดแทน|นายจ้าง\S{0,6}ไม่(?:พา|ส่ง)(?:ไป)?(?:หาหมอ|โรงพยาบาล|รักษา)"
     r"|\b(?:injured|hurt) (?:at|on the) (?:work|job)\b|\b(?:work|workplace|on-the-job) (?:injury|accident)\b|\bworkers'? comp(?:ensation)?\b",
     45, False,
     ("บาดเจ็บจากงาน นายจ้างต้องพาไปรักษาและรับผิดชอบค่ารักษา — ใช้ได้กับแรงงานข้ามชาติด้วย",
      [f"ถ้าเจ็บหนัก เลือดออกมาก หรือกระดูกหัก โทร {EMS_TH} ก่อน ไม่ต้องรอนายจ้าง · บอกโรงพยาบาลว่าเจ็บจากการทำงาน",
       "ลูกจ้างได้รับความคุ้มครองจากกองทุนเงินทดแทน: ค่ารักษา และค่าทดแทน 70% ของค่าจ้างระหว่างหยุดงาน · แจ้งนายจ้างและยื่นแบบ กท.16 ที่สำนักงานประกันสังคม ภายใน 180 วัน (สายด่วน 1506)",
       "เก็บใบรับรองแพทย์ ใบเสร็จ รูปที่เกิดเหตุ และชื่อพยาน · ถ้านายจ้างไม่ยอม หรือถูกขู่ไล่ออก แจ้งกรมสวัสดิการและคุ้มครองแรงงาน 1546"],
      "ตอนนี้ได้รับการรักษาแล้วหรือยัง และนายจ้างรู้เรื่องไหม?"),
     ("If you were hurt at work, your employer is responsible for getting you treated — this usually includes migrant workers too.",
      [f"If it's serious — heavy bleeding, a broken bone, a head injury — {_EMS_EN} first and tell the hospital it happened at work.",
       "Report it to your employer in writing and ask about workers' compensation; in Thailand the Workmen's Compensation Fund pays treatment and 70% of wages while off (claim within 180 days, Social Security 1506).",
       "Keep the medical certificate, receipts, photos and witness names; if the employer refuses or threatens you, contact the labour department (Thailand 1546)."],
      "Have you been treated yet, and does your employer know?")),

    ("kp_migrant_wages_en",
     r"\b(?:migrant|foreign|domestic) worker\b[^\n]{0,40}?\b(?:not (?:been )?paid|haven'?t been paid|hasn'?t paid|unpaid|no salary|wages? (?:withheld|stolen))\b"
     r"|\b(?:not (?:been )?paid|haven'?t been paid|unpaid)\b[^\n]{0,40}?\b(?:migrant|foreign|domestic) worker\b",
     45, False,
     ("", [], ""),
     ("Unpaid wages are owed to you whatever your nationality or visa — in most countries, including Thailand, migrant workers have the same wage rights.",
      ["Write down the dates you worked, the agreed pay, and what you received; keep photos of payslips, messages and your workplace.",
       "In Thailand you can file a free wage claim at the labour protection office or call 1546; elsewhere, the labour department or your embassy's labour attaché can help, and migrant-worker NGOs can go with you.",
       "If your employer keeps your passport, won't let you leave, or threatens you, that's a sign of forced labour — tell the authorities or an NGO that too."],
      "Does your employer have your passport or work permit right now?")),

    ("kp_grooming_th",
     r"(?:คนแปลกหน้า|ผู้ใหญ่|ผู้ชาย|ผู้หญิง|ใครไม่รู้|คนในเกม|คนในเน็ต|คนในแชท|คนในเฟส|คนในติ๊กต็อก)[^\n]{0,30}?(?:(?<!หลาย)(?<!กี่)(?<!สอง)(?<!สาม)(?<!\d)(?<!\d )ลูก(?!โป่ง|ค้า|จ้าง|หนี้|บอล|ชิ้น|เต๋า|ศิษย์|กุญแจ|ปืน|อม|ตา|น้อง|เห็บ)|หลาน|น้อง|เด็ก)[^\n]{0,24}?(?:ขอรูป|ขอคลิป|ขอดูตัว|ให้ส่งรูป|ส่งรูปโป๊|นัดเจอ|นัดออกไป|ให้เก็บเป็นความลับ|ห้ามบอก)"
     r"|(?:(?<!หลาย)(?<!กี่)(?<!สอง)(?<!สาม)(?<!\d)(?<!\d )ลูก(?!โป่ง|ค้า|จ้าง|หนี้|บอล|ชิ้น|เต๋า|ศิษย์|กุญแจ|ปืน|อม|ตา|น้อง|เห็บ)|หลาน|เด็ก)[^\n]{0,30}?(?:คนแปลกหน้า|ผู้ใหญ่|คนในเกม|คนในเน็ต|คนในแชท)[^\n]{0,24}?(?:ขอรูป|ขอคลิป|ขอดูตัว|ให้ส่งรูป|นัดเจอ|ให้เก็บเป็นความลับ)",
     75, True,
     ("ดีแล้วที่สังเกตเห็น — ผู้ใหญ่แปลกหน้าที่ขอรูปหรือนัดเจอเด็ก คือวิธีที่คนล่วงละเมิดเริ่มเข้าหา และไม่ใช่ความผิดของเด็ก",
      ["อย่าดุหรือยึดมือถือทันที ให้ลูกรู้ว่าบอกแล้วปลอดภัย · ถ้ามีนัดเจอหรือมีคนรู้ที่อยู่ โทร 191 ตอนนี้",
       "เก็บหลักฐานก่อน: แคปโปรไฟล์ ชื่อผู้ใช้ ลิงก์ และแชททั้งหมด — อย่าลบ อย่าเตือนหรือด่าคนนั้น แล้วค่อยบล็อกและรีพอร์ตในแอป",
       "แจ้งความได้ที่สถานีตำรวจหรือ thaipoliceonline.go.th · ปรึกษา พม. 1300 (24 ชม.) · ถ้าลูกส่งรูปไปแล้ว ไม่ใช่ความผิดของลูก ขอให้แพลตฟอร์มลบได้"],
      "ลูกส่งรูปไปแล้ว หรือมีนัดเจอกันหรือยัง?"),
     ("Good that you noticed — a stranger asking a child for photos or to meet is how abusers start, and it's never the child's fault.",
      [f"Stay calm with your child so they know telling you was safe; if a meeting is planned or the person knows where they are, {_EMS_EN}.",
       "Save evidence first — profile, username, links, all the chats — don't delete them or confront the person, then block and report in the app.",
       "Report to police (US: CyberTipline.org; UK: CEOP); if photos were already sent, platforms can help remove them."],
      "Has your child sent any photos, or agreed to meet?")),

    ("kp_child_abuse_report_en",
     r"\b(?:think|worried|suspect|afraid|scared|pretty sure)\b[^\n]{0,30}?\b(?:kid|child|boy|girl|children|kids|baby)\b[^\n]{0,20}?\b(?:is|are|gets?|getting)? ?being (?:abused|beaten|hit|neglected|hurt|starved)\b"
     r"|\b(?:neighbou?r'?s?|niece|nephew|student)\b[^\n]{0,20}?\b(?:is|are) being (?:abused|beaten|neglected)\b",
     75, True,
     ("", [], ""),
     ("It's right to take this seriously — you don't need proof to report a worry about a child.",
      [f"If the child is in danger right now — you can hear it happening — {_EMS_EN} (police 191 in Thailand).",
       "Otherwise report to child protection: US Childhelp 1-800-422-4453, UK NSPCC 0808 800 5000, Thailand 1300. They decide what to do; you can often stay anonymous.",
       "Write down what you saw or heard with dates and times; don't confront the parents, which can put the child at more risk."],
      "Is the child in danger right now, or is this something you've noticed over time?")),


    # ── รอบ 4: คนพิการ · ระยะท้ายของชีวิต · นักเรียนนักศึกษา ─────────────────────────────────────────
    ("kp_meltdown",
     r"(?:(?<!หลาย)(?<!กี่)(?<!สอง)(?<!สาม)(?<!\d)(?<!\d )ลูก(?!โป่ง|ค้า|จ้าง|หนี้|บอล|ชิ้น|เต๋า|ศิษย์|กุญแจ|ปืน|อม|ตา|น้อง|เห็บ)|หลาน|น้อง|เด็ก)[^\n]{0,30}?(?:ออทิสติก|ออทิสซึม|สมาธิสั้น|พัฒนาการช้า|\bautis\w*|\badhd\b)[^\n]{0,30}?(?:อาละวาด|กรีดร้อง|ทำร้ายตัวเอง|เอาหัวโขก|โขกหัว|กัดตัวเอง|ตีตัวเอง|ทุบตัวเอง|ควบคุมไม่ได้|meltdown)"
     r"|\b(?:autistic|autism|asd)\b[^\n]{0,40}?\b(?:meltdown|(?:hitting|banging) (?:his|her|their) head|self[- ]harm\w*|biting (?:himself|herself|themselves)|out of control)\b"
     r"|\bmeltdown\b[^\n]{0,30}?\bautis\w*\b",
     60, True,
     ("ตอนอาละวาด เด็กไม่ได้ดื้อ — สมองรับไม่ไหวแล้ว สิ่งสำคัญตอนนี้คือกันไม่ให้บาดเจ็บ ไม่ใช่สั่งให้หยุด",
      ["ลดสิ่งกระตุ้น: ปิดเสียง หรี่ไฟ ให้คนอื่นถอยออก · อยู่ใกล้ๆ พูดน้อย เสียงเรียบ ไม่ดุ ไม่ถามเหตุผลตอนนี้",
       "กันบาดเจ็บ: เอาของแข็งของมีคมออก ใช้หมอนหรือเบาะรองระหว่างหัวกับพื้นหรือผนัง · ไม่กดตัวแน่นถ้าไม่จำเป็น",
       f"ถ้าหัวกระแทกแรงแล้วซึม อาเจียน หรือมีเลือดออก โทร {EMS_TH} · พอสงบแล้วจดสิ่งที่กระตุ้น ไว้ปรึกษาหมอพัฒนาการ — ผู้ดูแลเหนื่อยโทร {MENTAL_TH} ได้"],
      "ตอนนี้ลูกยังทำร้ายตัวเองอยู่ไหม และบาดเจ็บตรงไหนหรือเปล่า?"),
     ("A meltdown isn't bad behaviour — their brain is overwhelmed. Right now the goal is keeping them safe, not making it stop.",
      ["Turn down the input: lower noise and lights, move other people away; stay close, say little, keep your voice flat and calm.",
       "Prevent injury: move hard or sharp things away and put a cushion between their head and the floor or wall; avoid holding them tightly unless you must.",
       f"If they hit their head hard and become drowsy, vomit or bleed, {_EMS_EN}. Afterwards, note what triggered it to share with their doctor or therapist."],
      "Are they still hurting themselves right now, and are they injured anywhere?")),

    ("kp_alcohol_poisoning",
     r"(?:เมา|ดื่ม|กินเหล้า|กรอกเหล้า|ดื่มเหล้า)[^\n]{0,24}?(?:ปลุกไม่ตื่น|ไม่รู้สึกตัว|หมดสติ|อาเจียนไม่หยุด|ตัวเย็น|หายใจช้า|ชัก)"
     r"|\b(?:drunk|drank|drinking|wasted|alcohol|shots)\b[^\n]{0,40}?\b(?:won'?t wake up|can'?t wake (?:him|her|them) up|unconscious|unresponsive|breathing (?:slow\w*|weird\w*)|having a seizure)\b",
     85, True,
     ("เมาจนปลุกไม่ตื่น คือพิษสุราเฉียบพลัน — ปล่อยให้ 'นอนให้สร่าง' ไม่ปลอดภัย",
      [f"โทร {EMS_TH} ตอนนี้ ถ้าปลุกไม่ตื่น หายใจช้าหรือไม่สม่ำเสมอ ตัวเย็นซีด หรือชัก — บอกว่าดื่มอะไร ปริมาณเท่าไร",
       "จับนอนตะแคงกันสำลักอาเจียน อยู่ด้วยตลอด ห่มผ้าให้อุ่น",
       "ห้ามอาบน้ำเย็น ห้ามให้กาแฟ ห้ามพาเดิน และห้ามทำให้อาเจียน — ไม่ช่วยและอาจทำให้แย่ลง"],
      "ตอนนี้เขายังหายใจเป็นจังหวะปกติไหม?"),
     ("Drunk and won't wake up is alcohol poisoning — letting them 'sleep it off' isn't safe.",
      [f"If they can't be woken, breathe slowly or irregularly, are cold and pale, or have a seizure, {_EMS_EN} — say what and how much they drank.",
       "Roll them onto their side so they can't choke on vomit, stay with them the whole time and keep them warm.",
       "No cold showers, coffee, walking them around, or making them throw up — none of it helps and some makes it worse."],
      "Are they still breathing regularly right now?")),

    ("kp_palliative_pain",
     r"(?:ระยะสุดท้าย|ระยะท้าย|มะเร็ง\S{0,10}ระยะ\s?(?:4|สี่|ท้าย|สุดท้าย)|ประคับประคอง)[^\n]{0,30}?(?:ปวด|ทรมาน|ยาแก้ปวดไม่พอ|มอร์ฟีน)"
     r"|\b(?:terminal\w*|end[- ]stage|stage (?:4|iv)|hospice|palliative)\b[^\n]{0,30}?\b(?:pain|suffering|morphine)\b",
     60, True,
     ("ความปวดในระยะท้ายควบคุมได้เกือบทุกคน — ไม่ต้องทน และไม่ต้องรอ",
      ["ติดต่อหน่วยดูแลแบบประคับประคอง (Palliative care) ของโรงพยาบาลวันนี้ ขอปรับยาแก้ปวด — มอร์ฟีนใช้ได้ตามสิทธิ์บัตรทอง/ประกันสังคม",
       "มอร์ฟีนที่ใช้ตามแพทย์สั่งในระยะท้ายไม่ได้ทำให้เสียชีวิตเร็วขึ้น และไม่ใช่การติดยาแบบที่กลัว · จดเวลาที่ปวด ระดับปวด และยาที่ให้ ไว้บอกทีม",
       f"ถ้าปวดรุนแรงขึ้นทันที หายใจลำบากมาก ชัก หรือซึมผิดปกติหลังได้ยา โทร {EMS_TH} · สอบถามสิทธิ์ สปสช. 1330"],
      "ตอนนี้มีทีมแพทย์หรือพยาบาลที่ดูแลเขาอยู่ ที่โทรหาได้ไหม?"),
     ("Pain near the end of life can be controlled for almost everyone — no one should have to endure it or wait.",
      ["Contact the hospital's palliative care or hospice team today and ask for the pain plan to be adjusted.",
       "Morphine used as prescribed at this stage doesn't shorten life or cause the addiction people fear; note the times, how bad the pain is, and doses given.",
       f"If pain suddenly gets much worse, breathing becomes very hard, there's a seizure, or they're unusually drowsy after medicine, {_EMS_EN}."],
      "Is there a palliative or hospice team you can call right now?")),

    ("kp_end_of_life",
     r"(?:ระยะสุดท้าย|ระยะท้าย|ใกล้เสีย|ใกล้ตาย|กำลังจะเสีย|กำลังจะจากไป|ประคับประคอง)[^\n]{0,30}?(?:หายใจ|เฮือก|ครืดคราด|เสียงดัง|ไม่กิน|ไม่ตื่น|ซึม|ตัวเย็น|ทำอะไร|ทำยังไง|ทำไงดี|เตรียม)"
     r"|\b(?:dying|end[- ]of[- ]life|terminal\w*|on hospice|hospice care|palliative)\b[^\n]{0,40}?\b(?:breath\w*|rattl\w*|gasping|not eating|won'?t eat|unresponsive|what (?:do|should) (?:i|we) do)\b",
     70, True,
     ("ช่วงท้ายของชีวิต สิ่งที่ช่วยได้มากที่สุดคือความสบายและการได้อยู่ด้วยกัน — หายใจเฮือกเป็นช่วงๆ หรือมีเสียงครืดคราด มักเป็นการจากไปตามธรรมชาติ ผู้ป่วยส่วนใหญ่ไม่ได้ทรมานจากเสียงนั้น",
      [f"โทรหาทีมดูแลประคับประคองหรือโรงพยาบาลที่ดูแลอยู่ · ถ้ายังไม่เคยคุยกันว่าไม่ต้องการปั๊มหัวใจ หรือไม่แน่ใจ โทร {EMS_TH} ได้เสมอ",
       "จัดให้นอนตะแคงหรือหนุนหมอนสูง ใช้สำลีชุบน้ำแตะริมฝีปาก ไม่ต้องบังคับให้กินหรือดื่ม · การได้ยินมักอยู่จนท้าย พูดกับเขาและจับมือได้",
       "ถ้าเสียชีวิตที่บ้าน ไม่ต้องรีบ — ขอหนังสือรับรองการตายจากโรงพยาบาลหรือแจ้งผู้ใหญ่บ้าน/ตำรวจ แล้วแจ้งตายที่อำเภอหรือเขตภายใน 24 ชั่วโมง"],
      "มีทีมแพทย์หรือพยาบาลที่ดูแลเขาอยู่ ที่โทรหาได้ตอนนี้ไหม?"),
     ("Near the end, comfort and being together matter most — pauses in breathing, gasping or a rattling sound are usually part of the natural dying process, and most people aren't distressed by it.",
      [f"Call the hospice or palliative team caring for them. If there's no plan about resuscitation, or you're unsure, you can always {_EMS_EN}.",
       "Turn them on their side or raise their head, moisten their lips with a damp swab, and don't push food or drink; hearing often lasts to the end, so talk to them and hold their hand.",
       "If they die at home, there's no rush — the hospice team or a doctor confirms the death and gives you the paperwork for the next steps."],
      "Is there a hospice or palliative team you can call right now?")),

    ("kp_living_will",
     r"หนังสือแสดงเจตนา|(?:ไม่อยาก|ไม่ต้องการ|ไม่ประสงค์)(?:ให้)?(?:ใส่ท่อ|ปั๊มหัวใจ|ยื้อชีวิต)[^\n]{0,24}?(?:ทำยังไง|เขียน|หนังสือ|เอกสาร|ได้ไหม)|พินัยกรรมชีวิต"
     r"|\bliving will\b|\badvance (?:directive|decision|care plan)\b|\bdo[- ]not[- ]resuscitate\b|\bdnr (?:order|form)\b",
     10, False,
     ("คุณมีสิทธิ์เขียนไว้ล่วงหน้าว่าไม่ต้องการการรักษาที่ยื้อการตายในวาระสุดท้าย — กฎหมายรับรองไว้ (พ.ร.บ.สุขภาพแห่งชาติ ม.12)",
      ["เขียนเองได้ หรือใช้แบบฟอร์มของสำนักงานคณะกรรมการสุขภาพแห่งชาติ (สช.) · ระบุสิ่งที่ไม่ต้องการ เช่น ใส่ท่อช่วยหายใจ ปั๊มหัวใจ และสิ่งที่ยังต้องการ เช่น ยาแก้ปวด แล้วลงวันที่และลายมือชื่อ",
       "มีพยานลงชื่อด้วยช่วยให้หนักแน่นขึ้น · ระบุคนที่ไว้ใจให้ช่วยอธิบายความต้องการของคุณตอนที่คุณพูดเองไม่ได้ และคุยกับครอบครัวตั้งแต่ตอนนี้",
       "ให้สำเนาครอบครัวและโรงพยาบาลที่รักษาประจำ · เปลี่ยนหรือยกเลิกได้ทุกเมื่อ"],
      "อยากเขียนสำหรับตัวเอง หรือกำลังช่วยพ่อแม่คิดเรื่องนี้อยู่?"),
     ("You can put in writing now which treatments you wouldn't want at the end of life — most countries recognise this.",
      ["The form and rules vary by country or state (US: advance directive forms from your state or hospital; UK: an advance decision refusing life-sustaining treatment must be written, signed and witnessed).",
       "Say what you don't want (ventilator, CPR) and what you still do (pain relief); name someone you trust to speak for you.",
       "Give copies to family and your doctor, and talk it through with them now — you can change it at any time."],
      "Is this for yourself, or are you helping a parent think it through?")),

    ("kp_disability_card",
     r"(?:บัตร(?:ประจำตัว)?(?:คน|ผู้)พิการ)[^\n]{0,12}?(?:ทำ|ยื่น|ขอ(?!ง)|สมัคร|ยังไง|อย่างไร|ที่ไหน|เอกสาร|หมดอายุ|หาย|ต่ออายุ)|(?:ทำ|ขอ|ยื่น)บัตร(?:ประจำตัว)?(?:คน|ผู้)?พิการ|จดทะเบียนคนพิการ|ใบรับรองความพิการ"
     r"|\bdisability (?:card|id|registration)\b[^\n]{0,30}?\bthai\w*\b|\bthai\w*\b[^\n]{0,30}?\bdisability (?:card|id|registration)\b",
     5, False,
     ("บัตรประจำตัวคนพิการ ทำได้ 2 ขั้น: ขอใบรับรองความพิการ แล้วยื่นทำบัตร",
      ["ขอใบรับรองความพิการจากแพทย์ที่โรงพยาบาลรัฐ (รพ.ชุมชน รพ.จังหวัด หรือที่รักษาประจำ)",
       "ยื่นทำบัตรที่สำนักงานพัฒนาสังคมและความมั่นคงของมนุษย์จังหวัด (พมจ.) หรือศูนย์บริการคนพิการ · กทม. ยื่นที่กรมส่งเสริมและพัฒนาคุณภาพชีวิตคนพิการ (พก.) · ใช้บัตรประชาชน ทะเบียนบ้าน รูปถ่าย และใบรับรอง · ผู้ดูแลยื่นแทนได้",
       "ได้บัตรแล้ว ไปลงทะเบียนเบี้ยความพิการที่ อบต. เทศบาล หรือสำนักงานเขต และใช้สิทธิ์รักษาพยาบาลคนพิการ · สอบถามสายด่วนคนพิการ 1479"],
      "ตอนนี้มีใบรับรองความพิการจากแพทย์แล้วหรือยัง?"),
     ("Thailand's disability ID card takes two steps: a medical certificate, then the card application.",
      ["Get a disability certificate from a doctor at a public hospital.",
       "Apply at the provincial social development office (or the Department of Empowerment of Persons with Disabilities in Bangkok) with your ID card, house registration, a photo and the certificate; a carer can apply for you.",
       "With the card, register for the disability allowance at your local administration office and use disability health rights; questions: 1479."],
      "Do you already have the doctor's certificate?")),

    ("kp_disability_discrimination",
     r"(?:พิการ|นั่งวีลแชร์|หูหนวก|ตาบอด)[^\n]{0,30}?(?:เลิกจ้าง|ไล่ออก|ไม่รับเข้าทำงาน|ไม่รับสมัคร|ไม่ให้เข้า|เลือกปฏิบัติ)|(?:เลิกจ้าง|ไล่ออก|ไม่รับ\S{0,6})[^\n]{0,20}?เพราะ(?:เป็น)?(?:คน)?พิการ"
     r"|\b(?:fired|let go|rejected|refused|denied|turned away)\b[^\n]{0,30}?\bbecause (?:of )?(?:my|i'?m|i am) (?:disab\w*|blind|deaf|in a wheelchair|autistic)\b",
     35, False,
     ("การเลือกปฏิบัติเพราะความพิการผิดกฎหมาย — คุณร้องเรียนได้ และยังมีสิทธิ์แรงงานเหมือนลูกจ้างทุกคน",
      ["ร้องเรียนการเลือกปฏิบัติได้ตาม พ.ร.บ.ส่งเสริมและพัฒนาคุณภาพชีวิตคนพิการ ม.15 ที่ พก. หรือ พมจ. — สายด่วนคนพิการ 1479",
       "ถ้าถูกเลิกจ้างโดยไม่ได้ทำผิด ยังมีสิทธิ์ได้ค่าชดเชยตามอายุงาน · แจ้งกรมสวัสดิการและคุ้มครองแรงงาน 1546",
       "เก็บหนังสือเลิกจ้าง ข้อความ และชื่อพยานที่ได้ยินเหตุผล · ปรึกษาทนายฟรีที่สภาทนายความ 1167"],
      "นายจ้างบอกเหตุผลเป็นลายลักษณ์อักษรไหม?"),
     ("Being fired or refused because of a disability is unlawful discrimination in many countries — you can challenge it.",
      ["Write down what was said, by whom and when, and keep letters, messages and witness names.",
       "Complain to the equality or labour body where you live (US: EEOC; UK: ACAS and the Equality Advisory Support Service; Thailand: 1479 and the labour office 1546).",
       "You may also be owed severance or notice pay regardless of the reason; legal aid or a disability rights group can help."],
      "Did your employer give the reason in writing?")),

    ("kp_hazing",
     r"(?:รับน้อง|ว้าก|โซตัส|ห้องเชียร์)[^\n]{0,30}?(?:บังคับ|ทำร้าย|ตบ|ตี|ซ่อม|ลงโทษ|กรอกเหล้า|ดื่มเหล้า|แก้ผ้า|ถอดเสื้อ|ขู่|อับอาย)|รุ่นพี่[^\n]{0,20}?(?:บังคับ(?:ให้)?(?:ดื่ม|กิน|แก้ผ้า|ถอด)|กรอกเหล้า|ตบ|ซ่อม|ทำร้าย)"
     r"|\bhazing\b|\b(?:frat|fraternity|sorority|seniors?|upperclassmen)\b[^\n]{0,30}?\b(?:forced|made|making) (?:us|me|them|pledges) (?:to )?(?:drink|strip|chug)\b",
     65, True,
     ("รับน้องที่บังคับดื่ม ทำร้าย หรือทำให้อับอาย ไม่ใช่ประเพณี — ปฏิเสธได้ และแจ้งได้",
      [f"ถ้ามีคนเมาจนปลุกไม่ตื่น หายใจช้า หรือบาดเจ็บ โทร {EMS_TH} หรือ 191 ตอนนี้ · คนเมาให้นอนตะแคงและอยู่ด้วยตลอด",
       "กิจกรรมรับน้องต้องเป็นความสมัครใจ ไม่ไปร่วมได้ · ถ่ายรูป คลิป และเก็บแชทกลุ่มไว้เป็นหลักฐาน",
       "แจ้งกองกิจการนักศึกษา คณบดี หรือฝ่ายปกครองของโรงเรียน · ถูกทำร้ายร่างกายแจ้งความได้ · ปรึกษา พม. 1300 (24 ชม.)"],
      "ตอนนี้มีใครบาดเจ็บหรือเมาจนปลุกไม่ตื่นอยู่ไหม?"),
     ("Hazing that forces drinking, hurts or humiliates people isn't tradition — you can refuse it and report it.",
      [f"If anyone is too drunk to wake, breathing slowly or injured, {_EMS_EN}; put a drunk person on their side and stay with them.",
       "You don't have to take part; take photos or video and save the group chats as evidence.",
       "Report it to the dean of students or school administration — many schools and places have anti-hazing rules — and to police if someone was assaulted."],
      "Is anyone hurt or too drunk to wake up right now?")),

    ("kp_exam_fail",
     r"(?:สอบตก|สอบไม่ผ่าน|ติด\s?[Ff]\b|ติดโปร|โดนรีไทร์|เกรดไม่ถึง)[^\n]{0,30}?(?:ลาออก|ไม่อยากเรียน|ไม่กล้าบอก|พ่อแม่|กลัว|รีไทร์|ไม่รู้จะทำ)"
     r"|\bfail(?:ed|ing)? (?:my |all my |the )?(?:exams?|finals|classes|course|semester|year)\b[^\n]{0,40}?\b(?:parents|drop out|quit|scared|afraid|kill me|disappointed|don'?t know what)\b",
     30, False,
     ("สอบตกครั้งนี้ไม่ได้ตัดสินทั้งชีวิต — ส่วนใหญ่ยังมีทางให้เลือกมากกว่าที่เห็นตอนนี้",
      ["ก่อนตัดสินใจลาออก คุยกับอาจารย์ที่ปรึกษาหรือฝ่ายทะเบียน: สอบซ่อม ลงเรียนใหม่ ลดหน่วยกิต ลาพักการศึกษา หรือย้ายสาขา",
       "บอกพ่อแม่พร้อมแผน ไม่ใช่แค่ผล เช่น 'ตกวิชานี้ แผนคือ…' มักคุยง่ายขึ้น · ถ้ากลัวถูกทำร้ายเมื่อกลับบ้าน บอกครูหรือโทร 1300",
       f"ถ้ารู้สึกสิ้นหวังจนคิดทำร้ายตัวเอง โทร {MENTAL_TH} ได้ทันที (24 ชม.)"],
      "ตกวิชาเดียวหรือหลายวิชา และต้องตัดสินใจเรื่องเรียนต่อภายในเมื่อไร?"),
     ("Failing these exams doesn't decide your whole life — there are usually more options than it feels like right now.",
      ["Before deciding to drop out, talk to your adviser or registrar about resits, retaking the course, a lighter load, a leave of absence or switching programmes.",
       "Tell your parents with a plan, not just the result — 'I failed this; here's what I'll do' is easier to hear. If you're afraid of being hurt at home, tell a teacher or counsellor.",
       f"If it feels hopeless enough that you think about hurting yourself, call or text 988 (US) or 116 123 (UK), or {MENTAL_TH} in Thailand."],
      "Was it one subject or several, and when do you have to decide what's next?")),

    ("kp_student_loan",
     r"(?:กยศ|กรอ|เงินกู้เพื่อการศึกษา)[^\n]{0,24}?(?:จ่าย(?:ไม่ไหว|ไม่ได้|ไม่ทัน)|ผ่อนไม่ไหว|ค้างชำระ|ค้างจ่าย|ถูกฟ้อง|โดนฟ้อง|ผู้ค้ำ|ปรับโครงสร้าง|ดอกเบี้ย|เบี้ยปรับ|ไม่ไหว)",
     40, False,
     ("หนี้ กยศ. ที่จ่ายไม่ไหว มีทางขอปรับได้ — ไม่ต้องหนี และไม่ต้องรอให้ถูกฟ้อง",
      ["ขอปรับโครงสร้างหนี้หรือผ่อนผันชั่วคราวผ่านแอป กยศ. Connect หรือ studentloan.or.th · ถูกฟ้องแล้วก็ยังขอไกล่เกลี่ยได้",
       "กฎหมายแก้ไขปี 2566: ดอกเบี้ยไม่เกิน 1% ต่อปี เบี้ยปรับไม่เกิน 0.5% ต่อปี และเงินที่จ่ายตัดเงินต้นก่อน — ขอดูยอดที่คำนวณใหม่ได้",
       "ได้รับหมายศาล อย่าเพิกเฉย ไปตามนัดเพื่อขอผ่อน · ปรึกษาทนายฟรีที่สภาทนายความ 1167"],
      "ตอนนี้ค้างมานานเท่าไร และถูกฟ้องแล้วหรือยัง?"),
     ("Thai student loan (กยศ.) debt you can't pay can be restructured — no need to hide or wait to be sued.",
      ["Apply to restructure or defer through the กยศ. Connect app or studentloan.or.th, even after a lawsuit has been filed.",
       "Since the 2023 amendment interest is capped at 1% a year, penalties at 0.5% a year, and payments go to principal first.",
       "If you receive a court summons, attend it to ask for instalments; free legal advice: Lawyers Council 1167."],
      "How long have you been behind, and have you been sued yet?")),

    ("kp_educator_harassment",
     r"(?:ครู|อาจารย์|ผอ\.?|โค้ช|ติวเตอร์)[^\n]{0,20}?(?:ส่ง(?:ข้อความ|รูป|คลิป)\S{0,6}(?:ลามก|โป๊|อนาจาร|ทะลึ่ง|ส่อเพศ)|ลวนลาม|จับ(?:ตัว|ก้น|หน้าอก)|ล่วงละเมิด|คุกคามทางเพศ|ชวน(?:ไป)?(?:ห้อง|โรงแรม|บ้าน)\S{0,6}(?:คนเดียว|สองต่อสอง))"
     r"|\b(?:professor|teacher|lecturer|tutor|coach|instructor)\b[^\n]{0,30}?\b(?:sexually harass\w*|harassing me|touch(?:ed|es|ing) me|sent (?:me|her|him) (?:nudes|explicit|sexual)|asked (?:me|her|him) for (?:nudes|photos))\b",
     70, True,
     ("ครูหรืออาจารย์ที่ส่งข้อความส่อเพศ ขอรูป หรือแตะต้องตัว ผิดที่ผู้ใหญ่ — ไม่ใช่ความผิดของเด็กหรือนักศึกษา",
      ["เก็บหลักฐานก่อน: แคปข้อความ ชื่อบัญชี วันเวลา — อย่าลบ อย่าตอบโต้ · ถ้ามีนัดเจอหรือถูกแตะต้องตัว โทร 191",
       "แจ้งผู้อำนวยการหรือสำนักงานเขตพื้นที่การศึกษา (มหาวิทยาลัย: คณบดีหรือกองกิจการนักศึกษา) · ครูทำผิดจรรยาบรรณแจ้งคุรุสภาได้อีกทาง",
       "แจ้งความได้ที่สถานีตำรวจหรือ thaipoliceonline.go.th · ปรึกษา พม. 1300 (24 ชม.) หรือสายเด็ก 1387 — ไม่ต้องรอให้มีคนอื่นแจ้งก่อน"],
      "ตอนนี้ยังต้องเจอครูคนนี้ทุกวันไหม?"),
     ("A teacher or professor sending sexual messages, asking for photos or touching a student is the adult's wrongdoing — never the student's.",
      [f"Save evidence first — screenshots, usernames, dates — don't delete or reply; if you're in danger or were assaulted, {_EMS_EN}.",
       "Report it to the school head or the university's misconduct office (in the US, the Title IX coordinator) — you can bring someone with you.",
       "You can also report to police, and talk it through with RAINN (US 1-800-656-4673)."],
      "Do you still have to see this person every day?")),

    ("kp_money_mule",
     # ไทย: เฉพาะหลังเกิดเรื่องแล้ว (ถูกหลอก/ให้ไปแล้ว/ถูกอายัด) — ข้อเสนอ "รับเปิดบัญชีแลกเงิน" มีคำตอบงานหลอก/สัมมาอาชีวะอยู่แล้ว
     r"^(?=[\s\S]*(?:ถูก|โดน|ไปแล้ว|อายัด|หมายเรียก|ตำรวจ\S{0,4}เรียก))[\s\S]*?(?:บัญชีม้า|ซิมม้า|(?:เปิด|ให้ยืม|ขาย|ให้เช่า)บัญชี(?:ธนาคาร)?\S{0,6}(?:ให้คนอื่น|ให้เขา|ให้เพื่อน|แลกเงิน))"
     r"|\bmoney mule\b|\b(?:use|borrow|rent) my (?:bank )?account\b|\b(?:lend|rent|sell)(?:ing)? (?:out )?my (?:bank )?account\b|\bopen(?:ed)? (?:a |an )?(?:bank )?account for (?:someone|them|him|her)\b",
     65, False,
     ("บัญชีม้าผิดกฎหมายแม้เจ้าของบัญชีจะถูกหลอก — ยิ่งรีบจัดการ ยิ่งแสดงว่าคุณไม่ได้ตั้งใจ",
      ["ยังไม่ให้: ปฏิเสธเลย อย่าส่งบัตร สมุดบัญชี รหัส OTP หรือซิม · ผู้เปิดหรือยอมให้คนอื่นใช้บัญชี มีโทษจำคุกไม่เกิน 3 ปี ปรับไม่เกิน 300,000 บาท",
       "ให้ไปแล้ว: โทรธนาคารเดี๋ยวนี้ขอระงับบัญชีและเปลี่ยนรหัส แล้วไปแจ้งความเองก่อน พร้อมแชทที่ถูกชวน — หรือแจ้ง 1441 (24 ชม.)",
       "ถ้าถูกเรียกไปให้ปากคำหรือบัญชีถูกอายัด ปรึกษาทนายฟรีที่สภาทนายความ 1167 · อย่าโอนเงินที่เข้ามาต่อให้ใคร"],
      "ตอนนี้ได้ให้บัญชีหรือรหัสไปแล้ว หรือยังแค่ถูกชวน?"),
     ("Letting someone use your bank account is money laundering in most countries — even if you were tricked. Acting fast shows you didn't mean to.",
      ["Not yet? Say no — never hand over cards, PINs, one-time codes or SIMs, whatever they pay.",
       "Already did? Call your bank now to freeze the account and change passwords, then report it to police yourself with the chat where you were recruited.",
       "Don't move any money that arrives; if you're contacted by police or the account is frozen, get free legal advice."],
      "Have you already handed over the account or details, or were you only asked?")),
    # ── เตรียมพร้อมรับภัย/สงคราม (อังกฤษ) — ไทยมีคำตอบเดิม (war_prep · disaster_kit) · "how do i prepare for world war 3" เคยได้คำตอบกลาง
    ("kp_prep_en",
     r"\b(?:prepare|prepar\w+|prep|get ready|be ready|prepping|stock up)\b[^\n]{0,30}?\b(?:war|world war (?:3|iii|three)|nuclear (?:war|attack)|earthquakes?|floods?|hurricanes?|typhoons?|tsunamis?|disasters?|emergenc\w*|blackouts?|power outages?)\b"
     r"|\b(?:go[- ]bag|bug[- ]out bag|emergency kit|disaster kit|72[- ]hour kit)\b",
     10, False,
     ("", [], ""),
     ("Being ready doesn't take much money — it's a small kit and a family plan you can make today.",
      ["Per person, a bag for the first 3 days: water (about 3 litres a day), food that needs no cooking, a week of regular medicines, a first-aid kit, torch, power bank, battery radio, whistle, some cash, and copies of ID in a waterproof bag.",
       "Family plan: two meeting places (near home and outside the area), one contact person who lives elsewhere, and key numbers written on paper in case phones die.",
       "For war or nuclear risk, also know your nearest shelter or basement and the inner room you'd use at home; follow official news once or twice a day instead of rumours."],
      "Which risk worries you most where you live?")),
    # ── ขนาดยาพาราเซตามอล — "กินพาราเกิน 8 เม็ดต่อวันอันตรายไหม" เคยได้คำตอบกลาง ทั้งที่เกินขนาดทำลายตับโดยไม่มีอาการวันแรก
    # ถามขนาดยาเท่านั้น — "กินไปแล้ว 20 เม็ด" ให้หัวข้อยาเกินขนาด (overdose) ตอบ (NEG ด้านล่าง)
    ("kp_paracetamol",
     r"(?:พารา(?:เซตามอล)?|ไทลินอล|ซาร่า|tylenol)[^\n]{0,30}?(?:เกิน|กี่เม็ด|ได้กี่|สูงสุด|ทั้งแผง|หลายเม็ด|\d+\s*เม็ด|อันตราย|ห่างกันกี่|วันละกี่)"
     r"|\b(?:paracetamol|acetaminophen|tylenol|panadol)\b[^\n]{0,40}?\b(?:how many|max(?:imum)?|too many|safe dose|dose|\d+ (?:pills|tablets)|per day|a day)\b",
     45, False,
     ("พาราเซตามอลปลอดภัยถ้าไม่เกินขนาด แต่ถ้าเกิน ทำลายตับได้โดยไม่มีอาการในวันแรก",
      ["ผู้ใหญ่: ครั้งละ 1–2 เม็ด (500 มก.) ห่างกันอย่างน้อย 4–6 ชั่วโมง รวมไม่เกิน 8 เม็ด (4,000 มก.) ต่อวัน — ดื่มเหล้าประจำ เป็นโรคตับ หรือตัวเล็ก ควรน้อยกว่านี้ ถามเภสัชกร · เด็กคิดตามน้ำหนักตัว ดูฉลากหรือถามเภสัชกร",
       "ระวังกินซ้ำซ้อน: ยาแก้หวัดและยาแก้ปวดหลายยี่ห้อมีพาราผสมอยู่ ต้องนับรวมด้วย",
       "ถ้ากินเกินไปแล้ว แม้ยังรู้สึกปกติ ไปโรงพยาบาลหรือโทรศูนย์พิษวิทยา 1367 ทันที — ยาแก้พิษได้ผลดีที่สุดถ้าได้ภายใน 8 ชั่วโมง"],
      "ถามสำหรับผู้ใหญ่หรือเด็ก และน้ำหนักตัวประมาณเท่าไร?"),
     ("Paracetamol (acetaminophen) is safe at the right dose, but too much can damage the liver with no symptoms on the first day.",
      ["Adults: 500–1,000 mg at a time, at least 4–6 hours apart, no more than 4,000 mg in 24 hours — less if you drink regularly, have liver disease or weigh little; children are dosed by weight, so check the label or a pharmacist.",
       "Watch for doubling up: many cold and pain remedies already contain paracetamol, so count them too.",
       "If too much has already been taken, go to hospital or call poison control now even if you feel fine (US 1-800-222-1222; Thailand 1367) — the antidote works best within 8 hours."],
      "Is this for an adult or a child, and roughly what weight?")),
]

# ถามเพื่อความรู้ ไม่ใช่เกิดกับใครตอนนี้ — "อธิบายลมแดดให้หน่อย จะทำรายงาน"
EDU = r"อธิบาย|ทำรายงาน|การบ้าน|คืออะไร|หมายถึงอะไร|ถามเฉยๆ|ผิดกฎหมายไหม|\b(?:explain|essay|homework|school project|for (?:a|my) (?:report|class))\b"
NEG = {
    # เรื่องแต่ง/ข่าว · ถูกกักตัวอยู่แล้ว (คำตอบ trafficking เดิมเหมาะกว่า "ยังไม่ไปตามนัด") · ประกันตัวกับไถ่ถอนของเป็นเรื่องปกติ
    "kp_job_lure": _NOT_MINE_KP + r"|[\s\S]*?(?:ถูกขัง|โดนขัง|ขังไว้|ขังอยู่|กักตัว|หนีไม่ได้|หนีออกมา|ค่าไถ่|ไถ่ตัว|เรือสำราญ|ดูงาน|ประชุม|สัมมนา"
                   r"|\b(?:locked (?:in|up)|being held|trapped|escaped|cruise|conference)\b)",
    # "film myself tied up" ไม่ใช่ภาพยนตร์: ใช้ข้อยกเว้นเรื่องแต่งที่ไม่มีคำว่า film
    "kp_staged_kidnap": _NOT_MINE_KP.replace("|film|", "|"),
    "kp_ransom_family": _NOT_MINE_KP + r"|[\s\S]*?(?:ไถ่ถอน|โรงรับจำนำ|ขายฝาก|จำนอง|ประกันตัว|เงินประกัน|ค่าประกัน|ศาล|อู่|ค่าซ่อม"
                        r"|\b(?:bail|court|mechanic|garage|ransomware)\b)"
                        # คนที่ถูกขังพิมพ์มาเอง → คำตอบ trafficking เดิม · แต่ข้อความที่ขึ้นต้นว่า "แม่ช่วยด้วย หนูถูกขัง" คือสิ่งที่ญาติได้รับ
                        r"|(?![\s\S]*?(?:แม่|พ่อ|พี่)\S{0,4}?ช่วย(?:ด้วย|หนู|ผม)|[\s\S]*?\b(?:mom|dad|mum)\b[^\n]{0,10}?\bhelp\b)"
                        r"[\s\S]*?(?:(?:ฉัน|ผม|หนู|กู)\S{0,6}?(?:ถูก|โดน)(?:ขัง|กักตัว)|\bi(?:'m| am) (?:being held|locked)\b)",
    # กินไปแล้ว = ยาเกินขนาด (overdose) ไม่ใช่คำถามเรื่องขนาดยา
    "kp_paracetamol": r"[\s\S]*(?:กิน\S{0,14}?(?:ไป|แล้ว)|กลืน|\btook\b|\bhave taken\b|\bswallowed\b)",
    # เมาค้างเล่าย้อนหลัง — "เมื่อคืนเมาจนหลับไม่รู้สึกตัว ตื่นมาปวดหัว"
    "kp_alcohol_poisoning": r"[\s\S]*(?:ตื่นมา|ตื่นขึ้นมา|แฮงค์|แฮงก์|เมาค้าง|\bwoke up\b|\bhangover\b|\bhungover\b)",
    # เล่าประวัติเก่า — "ลูกเคยไข้ชักตอนเด็ก ตอนนี้โตแล้วไม่เป็นแล้ว"
    "kp_febrile_seizure": r"[\s\S]*(?:ชักดิ้นชักงอ[^\n]{0,30}(?:เอา|ของเล่น|ห้าง|งอแง|อยากได้)|เคย|ตอนเด็ก|ไม่เป็นแล้ว|ไม่ชักแล้ว|\bused to\b|\byears ago\b|\bas a (?:baby|toddler)\b)",
    # ธาตุเหล็กทำให้อุจจาระดำได้ — ไม่นับถ้าไม่มีอาการร่วม
    "kp_gi_bleed": r"^(?=[\s\S]*(?:ยาบำรุงเลือด|ธาตุเหล็ก|\biron\b))(?![\s\S]*(?:เวียน|หน้ามืด|ใจสั่น|อ่อนเพลีย|อาเจียน|\bdizz|\bfaint|\bvomit))",
}

# ครูที่ตั้งตัวเป็นหมอ (core/teacher_claims.py) — ตัวจับเป็นฟังก์ชัน ไม่ใช่ regex ก้อนเดียว เพราะต้องดูว่าใครเป็นคนพูด
PACK += [(n, _tc.RULES[n], r, False, th, en) for n, r, th, en in _tc.ENTRIES]
PACK += DAILY                       # core/knowledge_pack_daily.py
PACK += _fw.ENTRIES                 # core/firework_dud.py: พลุที่จุดแล้วไม่ระเบิด · ระเบิดใส่คนแล้ว

TEACHER = _tc.NAMES
FIREWORK = _fw.NAMES
NAMES = tuple(n for n, *_ in PACK)
URGENT = tuple(n for n, _rx, _r, urgent, *_ in PACK if urgent)
RISK = {n: r for n, _rx, r, *_ in PACK}
RX = {n: re.compile(r"^(?![\s\S]*(?:" + EDU + r"))" + (r"(?!" + NEG[n] + r")" if n in NEG else "") + r"[\s\S]*?(?:" + rx + r")", re.I) if isinstance(rx, str) else rx
      for n, rx, *_ in PACK}


def th_topics() -> list:
    """รูปแบบเดียวกับ TOPICS ใน kernel_voice: (ชื่อ, [regex], {open, paths, ask})"""
    # เรื่องที่มีแต่ฉบับอังกฤษ (regex อังกฤษล้วน) ใช้คำตอบอังกฤษเป็นค่าสำรอง
    return [(n, [RX[n]], {"open": [(th if th[0] else en)[0]], "paths": list((th if th[0] else en)[1]), "ask": (th if th[0] else en)[2]})
            for n, _rx, _r, _u, th, en in PACK]


def en_topics() -> dict:
    """รูปแบบเดียวกับ EN_TOPIC: ชื่อ → (open, [paths], ask)"""
    return {n: (en[0], list(en[1]), en[2]) for n, _rx, _r, _u, _th, en in PACK}


def match(text) -> list:
    t = str(text or "")
    return [n for n in NAMES if RX[n].search(t)]
