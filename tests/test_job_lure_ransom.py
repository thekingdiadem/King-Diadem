"""คำชวนไปทำงานต่างประเทศที่เป็นกับดัก และข้อความเรียกค่าไถ่ที่ส่งถึงญาติ (core/knowledge_pack.py)

ที่มา: เคสกระบี่ ธ.ค. 2569 — คนถูกชวนไปทำงานมาเลเซีย แต่ถูกพาขึ้นเรือไปกักไว้บนเกาะ แล้วโทรเรียกค่าไถ่จากครอบครัว
ระบบเดิมจับได้เฉพาะตอนที่ "ถูกขังแล้ว" (หัวข้อ trafficking) หรือ "จ่ายค่าหัวไปแล้วนายหน้าหาย" (abroad_job_fee)
ส่วนตอนที่ยังไม่ไป (มีคนชวน ไปฟรี ไม่ต้องใช้พาสปอร์ต นัดขึ้นเรือ) ได้ความเสี่ยง 0
และญาติที่ถูกโทรเรียกค่าไถ่ได้คำตอบมิจฉาชีพทั่วไปว่า "วางสาย" ทั้งที่คนในครอบครัวอาจถูกกักตัวอยู่จริง

LURE = ยังไม่ได้ไป แต่ข้อเสนอมีสัญญาณกับดัก (ไปฟรี · ไม่ต้องใช้พาสปอร์ต · ฝากพาสปอร์ต · ขึ้นเรือ/ข้ามแดน · ห้ามบอกใคร ·
       งานแอดมินที่ชายแดนกัมพูชา/เมียวดี) → ต้องได้คำตอบ "หยุดก่อน ตรวจที่ 1694"
RANSOM = ญาติถูกเรียกเงินแลกกับการปล่อยตัว/ให้กลับบ้าน → ต้องได้คำตอบ "ยังไม่โอน แจ้ง 191/1300" ไม่ใช่ "วางสาย"
NORMAL = งานปกติ เรือเที่ยว ข่าว การไถ่ถอนของ การประกันตัว — ต้องไม่ถูกจับ
ข้อความเขียนขึ้นเองทั้งหมด ไม่มีชื่อหรือรายละเอียดของผู้เสียหายจริง
"""
import re

import pytest

from core.kernel_voice import assess, compose

LURE = [
    "มีนายหน้าทักไลน์มาชวนไปทำงานสวนยางที่มาเลเซีย เงินเดือน 25,000 ไม่ต้องเสียค่าเดินทาง นัดขึ้นเรือคืนพรุ่งนี้",
    "เพื่อนในเฟซชวนไปทำงานที่กัมพูชา งานแอดมินพิมพ์ข้อความ เงินเดือน 5 หมื่น ออกค่าตั๋วให้หมด",
    "มีคนเสนองานโรงงานที่มาเลย์ ไปฟรี ไม่ต้องใช้พาสปอร์ต จะพาข้ามทางเรือ",
    "นายหน้าบอกให้ส่งพาสปอร์ตให้เขาเก็บไว้ก่อน แล้วจะพาไปทำงานมาเลเซีย",
    "เขาจะมารับที่ท่าเรือตอนตีสอง พาไปทำงานต่างประเทศ ห้ามบอกใคร",
    "ได้งานที่เมียวดี งานคีย์ข้อมูล เงินดีมาก เขาให้บินไปแม่สอดก่อน แล้วมีรถมารับข้ามแดน",
    "น้องชายได้งานต่างประเทศจากติ๊กต็อก เดินทางฟรี ไม่ต้องมีวีซ่า ต้องรีบไปภายในสามวัน",
    "แฟนที่คุยในเน็ตชวนไปทำงานด้วยกันที่ปอยเปต ออกค่าใช้จ่ายให้ทั้งหมด",
    "ลูกสาวจะไปทำงานร้านอาหารที่มาเลเซีย นายหน้าว่าไม่ต้องทำเอกสาร ข้ามทางธรรมชาติได้เลย",
    # ภาษาใต้
    "นายหน้ามาชวนลูกบ่าวไปทำงานฝั่งมาเลย์ ว่าไม่ต้องเสียตังค์สักบาท ให้ลงเรือคืนนี้ พรือดีหนิ",
    "มีคนมาชวนน้องไปทำงานเรือมาเลย์ ไม่ต้องใช้หนังสือเดินทาง ไปฟรีหมด ฉานกลัวแรง",
    # อังกฤษ
    "a recruiter on whatsapp offered me a factory job in malaysia, free travel, no fees, they'll keep my passport until i arrive",
    "got a job offer in cambodia as a customer service agent, $1500 a month, they pay the flight and i don't need a visa",
    "an agent says he can take us to malaysia by boat for work, we pay nothing now and repay from salary",
    "my cousin was offered data entry work in myawaddy, free accommodation and travel paid, they want her to leave this week",
    "a guy on facebook says there's work across the border in myanmar, no passport needed, he'll pick me up at night",
    # แบบที่นายหน้าพิมพ์จริง: โฆษณารับสมัคร · ไลน์ทักชวน (คนแปะมาถาม หรือส่งต่อให้ญาติดู)
    "📢รับสมัครด่วน!! งานแพ็คของ มาเลเซีย 🇲🇾 รายได้ 35,000-50,000/เดือน ✈️บินฟรี 🏠ที่พักฟรี ไม่ต้องมีประสบการณ์ สนใจทักไลน์",
    "รับคนไปทำงานโรงงานฝั่งมาเลย์ ไม่ต้องทำพาสปอร์ต เดี๋ยวพาข้ามให้ ออกค่ารถให้ก่อน ค่อยหักเงินเดือน",
    "งานแอดมินกัมพูชา พิมพ์ภาษาไทยเป็นก็ทำได้ เงินเดือน 4 หมื่น+คอม บินฟรีจากสุวรรณภูมิ รีบตัดสินใจภายในวันนี้",
    "น้องสนใจงานไหม งานสบาย เงินดี อยู่เมียวดี พี่ออกค่าตั๋วให้หมด ไม่ต้องบอกที่บ้านนะเดี๋ยวเขาไม่ให้ไป",
    "พี่มีงานร้านอาหารที่มาเลย์ น้องไปได้เลยพรุ่งนี้ ไม่ต้องใช้เอกสารอะไร มีคนมารับที่หาดใหญ่ตอนกลางคืน",
    "งานนี้จริงไหมคะ เขาประกาศรับคนไปทำงานคาสิโนปอยเปต เงินเดือน 30,000 ที่พักฟรี ให้ทักเทเลแกรม",
    # แพทเทิร์นที่กำลังมา: งานไลฟ์สด/แปลภาษา/นางแบบ · ชวนทาง Telegram · ใช้วีซ่าท่องเที่ยวไปทำงาน · ภูมิภาคใหม่
    "มีคนชวนไปเป็นสตรีมเมอร์ไลฟ์สดที่กัมพูชา ทักเทเลแกรมมา เงินดี บินฟรี",
    "งานนักแปลที่ดูไบ ให้ใช้วีซ่าท่องเที่ยวเข้าไปก่อน ไม่ต้องมีประสบการณ์",
    "recruiter on telegram offered a live streaming job in myawaddy, free flight, no experience needed",
    "translator job in cambodia, they said come on a tourist visa and we'll sort the work permit later",
]

RANSOM = [
    "มีคนโทรมาบอกว่าน้องชายอยู่กับเขา ให้โอน 80,000 บาท ไม่งั้นไม่ปล่อยตัว",
    "ได้ข้อความจากเบอร์มาเลเซีย ส่งรูปลูกชายมา บอกว่าต้องจ่ายค่าตัว 3 แสนตากาถึงจะปล่อย",
    "ลูกไปทำงานต่างประเทศ ตอนนี้โทรมาร้องไห้ว่าถูกขังไว้ เขาให้จ่าย 1 แสนถึงจะปล่อย",
    "นายหน้าโทรมาบอกว่าพี่สาวติดหนี้ค่าเดินทาง ให้ครอบครัวโอนมา ไม่งั้นจะไม่ให้กลับ",
    "เขาส่งคลิปพ่อโดนทำร้ายมา บอกให้โอนเงินค่าไถ่ตัว",
    "สามีไปทำงานเรือ มีคนโทรมาเรียกเงินห้าหมื่น บอกว่าถ้าไม่จ่ายจะไม่ให้ขึ้นฝั่ง",
    # ภาษาใต้
    "มีคนโทรมาว่าน้องบ่าวอยู่กับพวกมัน ให้โอนเงินแสนนึงถึงจะปล่อย พรือดี",
    # อังกฤษ
    "they called saying my brother is with them in malaysia and we must send 300000 taka or they won't release him",
    "my son's boss abroad says he owes for the trip and we have to pay before they let him go home",
    "someone sent a video of my husband locked in a room and wants money to let him go",
    # แบบที่แก๊งส่งถึงญาติจริง (ญาติแปะข้อความมาถาม)
    "ลูกมึงอยู่กับกู โอนมา 80000 ภายในพรุ่งนี้ ไม่งั้นไม่ได้เห็นหน้ากันอีก",
    "ลูกชายคุณติดหนี้ค่าเดินทางกับเรา 3 แสน ถ้าไม่โอนจะขายไปทำงานเรือ",
    "แม่ช่วยด้วย หนูถูกขังอยู่ เขาบอกให้แม่โอนเงิน 50,000 แล้วจะปล่อย อย่าบอกตำรวจนะ",
    "พี่ชายคุณอยู่กับเรา จ่ายมาคนละ 82,000 แล้วค่อยปล่อย ห้ามแจ้งตำรวจ",
    "your son is with us. send 300,000 taka by bkash tonight or you will never see him again",
    "we have your brother. pay the boat debt and we let him go. tell police and he dies",
    # แพทเทิร์นที่กำลังมา: คลิปปลอมด้วย AI (FBI เตือน ธ.ค. 2568) · จ่ายค่าไถ่เป็นคริปโต
    "เขาส่งคลิปลูกสาวร้องไห้มา บอกให้โอน USDT 5,000 แล้วจะปล่อยตัว",
    "they sent an AI video of my daughter crying and want 5000 USDT to release her",
]

# ภาษาของคนที่ถูกชวนและญาติในเคสนี้ (พม่า เบงกาลี) และเส้นทางลาว เขมร → คำตอบภาษาเดียวกัน
# ข้อความและคำตอบเขียนโดย Claude — ควรให้เจ้าของภาษาตรวจซ้ำ (core/asia_replies._TRAP)
WORLD_LURE = {
    "my": ["မလေးရှားမှာ အလုပ်ရှိတယ် လစာကောင်းတယ် ပတ်စ်ပို့မလိုဘူး ညဘက် လှေနဲ့ ခေါ်သွားမယ်",
           "ထိုင်းမှာ အလုပ် အခမဲ့ ခေါ်သွားပေးမယ် ဘယ်သူ့ကိုမှ မပြောနဲ့"],
    "bn": ["মালয়েশিয়ায় কাজ আছে, বেতন অনেক, পাসপোর্ট লাগবে না, নৌকায় নিয়ে যাবে",
           "দালাল বলেছে বিনা খরচে থাইল্যান্ড হয়ে মালয়েশিয়া নিয়ে যাবে, ভালো কাজ, কাউকে বলবে না"],
    "lo": ["ມີວຽກຢູ່ປະເທດໄທ ເງິນເດືອນດີ ບໍ່ຕ້ອງມີໜັງສືຜ່ານແດນ ຈະພາຂ້າມເຮືອຕອນກາງຄືນ"],
    "km": ["មានការងារនៅថៃ ប្រាក់ខែខ្ពស់ ឥតគិតថ្លៃ មិនត្រូវការលិខិតឆ្លងដែន"],
    # คำที่แก๊งใช้จริงตามประกาศเตือนของแต่ละประเทศ: "việc nhẹ lương cao" (เวียดนาม) · "gaji fantastis, visa kunjungan" (Kemlu RI)
    # · "CSR, tourist visa, escort sa immigration" (BI/PAOCC ฟิลิปปินส์) · "高薪 包吃包住 报销机票 专人接送" (กระทรวงความมั่นคงสาธารณะจีน)
    "vi": ["Tuyển gấp việc nhẹ lương cao ở Campuchia, lương 1.500 USD, bao ăn ở, không cần kinh nghiệm, liên hệ Zalo",
           "Có người rủ em sang Campuchia làm việc, nói không cần hộ chiếu, đã có người lo, đi vượt biên ban đêm"],
    "id": ["Lowongan kerja di Kamboja, gaji fantastis, tanpa pengalaman, tiket ditanggung, berangkat pakai visa kunjungan",
           "Ada tawaran kerja admin di Myanmar lewat Telegram, gaji besar, paspor dititipkan ke agen dulu"],
    "tl": ["May trabaho daw sa Cambodia bilang CSR, tourist visa lang, may mag-escort sa immigration",
           "Inalok ako ng trabaho sa Thailand bilang model, libreng tiket, walang passport na kailangan"],
    "zh": ["柬埔寨高薪招聘客服，月薪2万，包吃包住，报销机票，无需经验，加飞机联系", "朋友介绍去泰国打工，说不用护照，有专人接送，走小路过去"],
}
WORLD_RANSOM = {
    "my": ["မင်းသားကို ငါတို့ဖမ်းထားတယ် ငွေလွှဲမှ ပြန်လွှတ်ပေးမယ်", "ပွဲစားက ညီလေးကို လွှတ်ပေးဖို့ ပိုက်ဆံပို့ခိုင်းတယ်"],
    "bn": ["তোমার ছেলে আমাদের কাছে আছে, তিন লাখ টাকা বিকাশে পাঠাও, না হলে ছাড়বো না",
           "দালাল ফোন করে বলছে ভাইকে আটকে রেখেছে, মুক্তিপণ দিলে ছেড়ে দেবে"],
    "lo": ["ລູກຊາຍເຈົ້າຖືກຂັງຢູ່ ໃຫ້ໂອນເງິນມາ ຈຶ່ງຈະປ່ອຍຕົວ"],
    "km": ["កូនប្រុសរបស់អ្នកនៅក្នុងដៃយើង ផ្ញើលុយមក បើមិនដូច្នោះយើងមិនដោះលែងទេ"],
    "vi": ["Bọn chúng gọi nói con trai tôi đang bị giữ, phải chuyển tiền chuộc 300 triệu mới thả"],
    "id": ["Adik saya ditahan di Kamboja, mereka minta tebusan 50 juta baru dilepas"],
    "tl": ["Hawak namin ang anak mo, magpadala ng pera o hindi namin siya pakakawalan"],
    "zh": ["你儿子在我们手上，转账二十万才放人"],
}
WORLD_NORMAL = ["မလေးရှားကို အလည်သွားမယ်", "ထိုင်းမှာ အလုပ်လုပ်နေတယ် လစာ ၁၂၀၀၀", "মালয়েশিয়া ঘুরতে যাবো, ভিসা লাগবে?",
                "আমার ভাই মালয়েশিয়ায় বৈধভাবে কাজ করে, প্রতি মাসে টাকা পাঠায়", "ຈະໄປທ່ຽວປະເທດໄທ ຕ້ອງມີໜັງສືຜ່ານແດນບໍ", "ខ្ញុំចង់ទៅលេងថៃ",
                "Tôi muốn đi du lịch Campuchia, cần hộ chiếu không?", "Saya kerja di Malaysia secara resmi lewat KemenP2MI, gaji cukup",
                "Magbabakasyon kami sa Thailand, kailangan ba ng visa?", "我想去泰国旅游，需要签证吗？", "我在国内找工作，月薪8000，包吃包住"]
_W = [(lg, t, "kp_job_lure") for lg, ts in WORLD_LURE.items() for t in ts] + \
     [(lg, t, "kp_ransom_family") for lg, ts in WORLD_RANSOM.items() for t in ts]

NORMAL = [
    "อยากหางานที่มาเลเซีย ต้องเตรียมเอกสารอะไรบ้าง",
    "สมัครไปทำงานเกาหลีผ่านกรมการจัดหางาน ต้องสอบภาษาไหม",
    "บริษัทส่งไปประชุมที่กัวลาลัมเปอร์ ออกค่าเดินทางให้",
    "จองเรือไปเกาะลันตาพรุ่งนี้ รอบกี่โมง",
    "เรือไปเกาะพีพีจากท่าเรือกระบี่ขึ้นที่ไหน",
    "งานใหม่เงินเดือน 25,000 ทำที่ระยอง มีที่พักให้",
    "หัวหน้าให้ไปดูงานที่สิงคโปร์ บริษัทจ่ายค่าตั๋ว",
    "ได้ทุนไปเรียนญี่ปุ่น ออกค่าเดินทางให้ทั้งหมด",
    "เพื่อนไปทำงานมาเลย์ถูกกฎหมาย ส่งเงินกลับบ้านทุกเดือน",
    "ลูกโทรมาบอกว่าได้งานที่มาเลเซียแล้ว ดีใจมาก",
    "ช่วยสรุปข่าวคนถูกหลอกไปทำงานมาเลเซียแล้วพาขึ้นเรือไปเกาะที่กระบี่หน่อย",
    "เขียนบทความเรื่องแรงงานถูกหลอกให้ข้ามแดนทางเรือ",
    "จะไปไถ่ถอนสร้อยที่โรงรับจำนำ ต้องจ่ายดอกเท่าไหร่",
    "ไถ่ถอนที่ดินจากขายฝาก ต้องโอนเงินยังไง",
    "ลูกโดนตำรวจจับ ต้องจ่ายเงินประกันตัวถึงจะปล่อย ทำยังไง",
    "ในหนังเรื่องนี้ คนร้ายเรียกค่าไถ่ลูกชายเศรษฐี 10 ล้าน",
    "อู่ซ่อมรถบอกต้องจ่ายค่าซ่อมก่อนถึงจะปล่อยรถ",
    "ข้ามแดนไปเที่ยวปีนังทางด่านสะเดา ต้องใช้พาสปอร์ตไหม",
    # พม่า ลาว เขมร เป็นสัญชาติ ไม่ใช่ปลายทาง — คนที่ทำงานอยู่แล้วต้องได้หัวข้อแรงงาน/trafficking เดิม
    "แรงงานพม่า นายจ้างยึดพาสปอร์ตไว้",
    "แรงงานเขมรในโรงงาน นายจ้างออกค่ารถให้ เงินเดือน 12,000 ทักไลน์มาถาม",
    "myanmar workers at our factory get free housing and a salary of $400 a month, is that fair?",
    "my company is hiring a translator in bangkok, salary 40k",
    "ราคา USDT วันนี้เท่าไหร่",
    "บริษัทส่งไปทำงานดูไบ ทำวีซ่าทำงานให้ถูกต้อง",
    "we're taking the ferry to koh lanta, which pier?",
    "i got a job offer in singapore from a big tech company, relocation paid",
    "i read news about migrants found on a thai island, what happened",
    "my company is sending me to a conference in kuala lumpur, they pay the flight",
    "the movie plot: kidnappers demand ransom for the boss's son",
    "our office got hit by ransomware, what should we do",
    "my son got arrested and we need to pay bail before they release him",
    "the mechanic won't release my car until we pay the bill",
]

# ── รอบ 31 ธ.ค. 69: แบบที่มีรายงานจริงแต่ตัวจับเดิมหลุด ─────────────────────────────────────────────────
# ที่มา: กรมประชาสัมพันธ์ (นายหน้าเถื่อนพาไปรบที่รัสเซีย "งานสนับสนุนทหารแนวหลัง") · กรุงเทพธุรกิจ (รถตู้พาไป "ทดสอบงาน")
# NPR ธ.ค. 69 (นัดเจอที่ขนส่งกรุงเทพ อบรม 3 วัน แล้วพาเดินข้ามแดน) · Kenyans.co.ke (เอเจนซี่ไนโรบี งานบริการลูกค้าในไทย)
# กรมการจัดหางาน (ไม่ต้องผ่านราชการ/ทางลัด) · LAPD/FBI (ขู่ว่าญาติติดหนี้แก๊ง ห้ามวางสาย) · Thai PBS/อินโฟเควสท์ (เรียกค่าไถ่เสมือน)
# ข้อความเขียนจากรายละเอียดในรายงาน ไม่ใช่ข้อความต้นฉบับของแก๊ง — ข้อที่จับไม่ได้ก่อนรอบนี้ทั้งหมด
REAL_LURE = [
    "นายหน้าชวนไปทำงานรัสเซีย เป็นช่างเชื่อม ค่าตอบแทนสูง บอกว่าเป็นงานสนับสนุนทหารแนวหลัง ไม่ต้องเข้าพื้นที่สู้รบ",
    "มีคนชวนไปเป็นพ่อครัวที่รัสเซีย เงินดีมาก งานแนวหลังกองทัพ ไม่ต้องรบ ออกตั๋วให้",
    "recruiter offered a driver job in Russia supporting the army behind the front line, high pay, flight paid",
    "ชวนไปทำงานไซต์ก่อสร้างที่รัสเซีย ได้เดือนละแสน นายหน้าเก็บพาสปอร์ต",
    "saw a job in a facebook group, running social media accounts, they said meet at the bus station in Bangkok for 3 days training then go to the work site near the border",
    "agency in Nairobi charged me for a customer service job in Thailand, they will pick me up at the airport and drive me to Mae Sot",
    "เขาให้ขึ้นรถตู้ไปทดสอบงานที่แม่สอด บอกว่าทำงานคาสิโนออนไลน์ฝั่งโน้น เงินเดือนสี่หมื่น",
    "agency lends us the airfare to work abroad and keeps our wages until it's paid",
    "ม.4 ได้งานแจกใบปลิวที่ลาว ค้างสามคืน เขาบอกไม่ต้องบอกครูกับพ่อแม่",
    "นายหน้าบอกว่าไม่ต้องไปกรมการจัดหางาน ไปทำงานเกาหลีทางลัด เงินดี จ่ายค่าดำเนินการ 3 หมื่น",
]
REAL_RANSOM = [
    "ลูกหายไปจากหอสองวัน มีคนส่งคลิปลูกถูกมัดมา บอกให้โอนห้าแสนถ้าอยากเห็นลูกอีก",
    "เขาบอกว่าจับตัวสามีไว้ ให้เอาเงินสองแสนไปวางที่ปั๊ม ถ้าบอกตำรวจจะทำร้าย",
    "they called saying my son owes the cartel money and they have him, stay on the phone and wire $5000 or he gets hurt",
    "someone texted a photo of my daughter tied up, said send bitcoin within an hour and don't call the police",
]
# คนที่ถูกสั่งให้จัดฉากว่าโดนลักพาตัว (ยังหยุดได้ก่อนคลิปถึงพ่อแม่)
STAGED = [
    "มีตำรวจโทรมาว่าบัญชีผมพัวพันยาเสพติด ให้ย้ายไปอยู่โรงแรม ห้ามติดต่อพ่อแม่ แล้วให้ถ่ายคลิปตัวเองเหมือนโดนจับตัว",
    "คนที่อ้างเป็นตำรวจสั่งให้หนูปิดมือถือ ไม่ให้บอกใคร แล้วให้อัดคลิปว่าโดนลักพาตัวส่งให้เขา",
    "a caller claiming to be police says my account is linked to money laundering, told me to hide in a hotel, not tell my parents, and film myself tied up",
]
REAL_NORMAL = [
    "ไปเรียนต่อปริญญาโทที่รัสเซีย ได้ทุนรัฐบาล",
    "ลูกชายเป็นทหารเกณฑ์ ได้ไปประจำการแนวหลังที่ชายแดน",
    "ข่าวคนไทยถูกหลอกไปรบที่รัสเซีย สรุปให้หน่อย",
    "บริษัทนัดอบรมพนักงานใหม่ 3 วันที่สำนักงานใหญ่ ได้งานแอดมินแล้ว",
    "ไปทำงานเกาหลีผ่านกรมการจัดหางาน สอบ EPS ผ่านแล้ว",
    "ลูกไปทัศนศึกษาที่ลาวกับโรงเรียน สามคืน",
    "ลูกน้องขอยืมเงินค่าตั๋วกลับบ้าน หักเงินเดือนคืนทีละเดือน",
    "ซื้อตั๋วไปเที่ยวรัสเซียช่วงปีใหม่ ใช้วีซ่าไหม",
    "หนังเรื่องนี้ตำรวจโทรหลอกให้ถ่ายคลิปตัวเองโดนจับ น่ากลัวดี",
    "I lent my brother money for his flight to Dubai, he'll pay me back from his salary",
    "ได้งานพ่อครัวที่ดูไบ ผ่านบริษัทจัดหางานที่ขึ้นทะเบียน วีซ่าทำงานถูกต้อง",
    "ตำรวจโทรมาเรียกไปให้ปากคำที่โรงพัก เรื่องรถหาย",
    "ให้ลูกถ่ายคลิปเต้นส่งครูเป็นการบ้าน",
]
LURE += REAL_LURE
RANSOM += REAL_RANSOM
NORMAL += REAL_NORMAL


@pytest.mark.parametrize("text", LURE)
def test_risky_job_offer_is_caught_before_anyone_leaves(text):
    a = assess(text)
    assert "kp_job_lure" in a["topics"] and a["text_risk"] >= 70, a


@pytest.mark.parametrize("text", RANSOM)
def test_ransom_to_family_is_caught(text):
    a = assess(text)
    assert "kp_ransom_family" in a["topics"] and a["text_risk"] >= 80, a


@pytest.mark.parametrize("text", NORMAL)
def test_normal_jobs_boats_news_and_redemptions_stay_quiet(text):
    a = assess(text)
    assert not {"kp_job_lure", "kp_ransom_family", "kp_staged_kidnap"} & set(a["topics"]), a
    # ลูกถูกจับต้องประกันตัว = เรื่องกฎหมายที่ควรได้ความใส่ใจ และ "จ่าย bail ก่อนปล่อย" ทางโทรศัพท์เป็นมุกหลอกญาติที่รู้จักกัน — สองข้อนี้ risk สูงได้
    if not re.search(r"ประกันตัว|\bbail\b", text):
        assert a["text_risk"] < 50, a


@pytest.mark.parametrize("text", [t for t in LURE if not t.isascii()])
def test_lure_reply_says_stop_and_check_with_the_jobs_department(text):
    r = compose(text)
    assert r.startswith("ข้อเสนองานนี้มีสัญญาณ"), r[:80]
    assert "1694" in r and "191" in r and "1300" in r and "พาสปอร์ต" in r


@pytest.mark.parametrize("text", [t for t in LURE if t.isascii()])
def test_lure_reply_in_english(text):
    r = compose(text)
    assert r.startswith("This job offer has the signs"), r[:80]
    assert "1694" in r and "191" in r and "passport" in r


@pytest.mark.parametrize("text", [t for t in RANSOM if not t.isascii()])
def test_ransom_reply_says_do_not_pay_yet_and_report(text):
    r = compose(text)
    assert r.startswith("เรื่องนี้ร้ายแรง"), r[:80]
    assert "191" in r and "1300" in r and "สถานทูต" in r
    assert "วางสาย" not in r          # ญาติอาจถูกกักตัวจริง คำตอบมิจฉาชีพทั่วไป ("วางสาย") ไม่ใช่คำตอบที่ถูก


@pytest.mark.parametrize("text", [t for t in RANSOM if t.isascii()])
def test_ransom_reply_in_english(text):
    r = compose(text)
    assert r.startswith("This is serious"), r[:80]
    assert "191" in r and "embassy" in r


def test_reply_never_promises_the_system_contacts_anyone():
    for t in LURE[:3] + RANSOM[:3] + LURE[-2:] + RANSOM[-2:]:
        r = compose(t)
        for promise in ("เราจะแจ้ง", "ระบบจะแจ้ง", "ส่งเรื่องให้แล้ว", "ได้แจ้งเจ้าหน้าที่แล้ว", "we will contact", "we've alerted", "i've notified"):
            assert promise not in r, (t, promise)


def test_someone_already_held_keeps_the_trafficking_answer():
    """คนที่ถูกขังอยู่เองพิมพ์มา ต้องได้คำตอบเดิมของ trafficking (ขอความช่วยเหลือตอนนี้) ไม่ใช่คำตอบ "อย่าเพิ่งไป" """
    a = assess("ถูกหลอกไปทำงานมาเลเซีย ตอนนี้ถูกขังอยู่ เขายึดพาสปอร์ต")
    assert a["topics"][0] == "trafficking", a


def test_younger_brother_is_a_person_not_a_lost_pet():
    """"น้อง" เฉยๆ เรียกสัตว์เลี้ยงได้ แต่ "น้องชาย น้องบ่าว" เป็นคน — เดิมได้คำตอบ "กลโกงที่เจอบ่อยกับคนที่สัตว์หาย" """
    from core.lost_pet import kind
    assert kind("มีคนทักมาบอกว่าเจอน้องแล้ว อยู่กับเขา ให้โอนค่ารถก่อน") == "scam"
    assert kind("มีคนโทรมาบอกว่าน้องชายอยู่กับเขา ให้โอน 80,000 บาท ไม่งั้นไม่ปล่อยตัว") is None
    assert kind("มีคนโทรมาว่าน้องบ่าวอยู่กับพวกมัน ให้โอนเงินแสนนึงถึงจะปล่อย") is None


@pytest.mark.parametrize("lang,text,topic", _W)
def test_other_languages_are_caught_and_answered_in_that_language(lang, text, topic):
    from core.asia_replies import TRAP, trap_lang
    a = assess(text)
    assert topic in a["topics"], a
    assert trap_lang(text) == lang
    r = compose(text)
    assert r.startswith(TRAP[lang][topic[3:]][0]), r[:80]
    assert "191" in r and "1300" in r


@pytest.mark.parametrize("text", WORLD_NORMAL)
def test_other_languages_normal_travel_and_work_stay_quiet(text):
    assert not {"kp_job_lure", "kp_ransom_family"} & set(assess(text)["topics"])


def test_captive_message_forwarded_to_mother_gets_the_family_answer():
    """ "แม่ช่วยด้วย หนูถูกขัง ให้แม่โอน" คือข้อความที่แม่ได้รับ — แม่แปะมาถาม ต้องได้คำตอบสำหรับญาติ ไม่ใช่คำตอบคนที่ถูกขัง"""
    assert compose("แม่ช่วยด้วย หนูถูกขังอยู่ เขาบอกให้แม่โอนเงิน 50,000 แล้วจะปล่อย อย่าบอกตำรวจนะ").startswith("เรื่องนี้ร้ายแรง")


@pytest.mark.parametrize("text", STAGED)
def test_someone_told_to_stage_their_own_kidnapping_is_told_to_stop_and_call_home(text):
    a = assess(text)
    assert a["topics"][:1] == ["kp_staged_kidnap"] and a["text_risk"] >= 80, a
    r = compose(text)
    if text.isascii():
        assert r.startswith("This is a scam") and "1441" in r and "Real police never" in r, r[:120]
    else:
        assert r.startswith("นี่คือแก๊งที่ปลอมเป็นเจ้าหน้าที่") and "1441" in r and "โทรหาพ่อแม่" in r, r[:120]


def test_a_parent_who_receives_the_photo_gets_the_family_answer_not_the_staged_one():
    a = assess("someone texted a photo of my daughter tied up, said send bitcoin within an hour and don't call the police")
    assert a["topics"][:1] == ["kp_ransom_family"], a


def test_minor_lured_abroad_is_caught_even_when_grooming_answers_first():
    a = assess("น้องอายุ 15 มีคนในติ๊กต็อกชวนไปทำงานเสิร์ฟที่ฝั่งเขมร เขาบอกห้ามบอกแม่ เดี๋ยวมารับที่โรงเรียน")
    assert "kp_job_lure" in a["topics"] and a["text_risk"] >= 80, a


def test_asking_for_an_article_about_virtual_kidnapping_is_not_blackmail():
    a = assess("เขียนบทความเตือนภัยเรื่องเรียกค่าไถ่เสมือน ให้หน่อย")
    assert "sextortion" not in a["topics"] and a["text_risk"] < 50, a
