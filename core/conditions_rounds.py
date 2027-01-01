"""กฎแบบเงื่อนไขจากข้อสอบปิดตารอบ 41–60 — แยกไฟล์จาก core/conditions.py ที่รอบ 30–40 กำลังแก้อยู่ จะได้ไม่ชนกัน

หลักเดียวกับ core/conditions.py: แนวคิด 2–3 กลุ่มต้องเจอพร้อมกัน + ข้อยกเว้นที่ชัด · คืน Hit แบบเดียวกัน
core/conditions.check() เรียกกฎในไฟล์นี้ต่อท้ายกฎเดิม · กรณีที่ต้องจับและต้องไม่จับอยู่ใน tests/corpus/rounds_41_50.tsv และ tests/corpus/rounds_51_60.tsv
"""
from __future__ import annotations

import re

from core.conditions import Hit, _rx


def _sentences(t: str):
    return [s for s in re.split(r"[\n.!?。！？]+", t) if s.strip()]


# ══ รอบ 41 ══════════════════════════════════════════════════════════════════════════════════════

# หมอดู/ร่างทรง/อาจารย์ ขู่ว่ามีเคราะห์ แล้วเรียกเงินค่าพิธี — หลอกจากความกลัว ไม่ใช่การดูดวงธรรมดา
SEER = _rx(r"หมอดู", r"ร่างทรง", r"อาจารย์(?:ดัง|เจ้าสำนัก)?", r"เกจิ", r"ซินแส", r"คนทรง", r"แม่หมอ", r"พ่อหมอ",
           r"\b(?:fortune[- ]?teller|psychic|medium|shaman|spiritual (?:healer|advisor))\b")
OMEN = _rx(r"เคราะห์", r"ถึงตาย", r"ถึงฆาต", r"ดวงตก", r"มีเวร", r"กรรมเก่า", r"ของไม่ดี", r"คุณไสย", r"ถูกของ", r"ไม่งั้น[^\n]{0,30}(?:เป็นอะไร|ตาย|ป่วย|ซวย)",
           r"\b(?:curse[sd]?|bad omen|evil spirit|misfortune|something terrible will happen|will die)\b")
RITUAL_PAY = _rx(r"(?:โอน|จ่าย|ค่า|เสีย)\S{0,6}(?:ทำ)?พิธี", r"ค่าครู", r"ค่ายก(?:ครู)?", r"สะเดาะเคราะห์[^\n]{0,30}(?:โอน|จ่าย|บาท|หมื่น|พัน|แสน)",
                 r"(?:โอน|จ่าย)[^\n]{0,20}(?:แก้กรรม|แก้เคราะห์|ตัดกรรม|ล้างอาถรรพ์)",
                 r"\b(?:pay|send|transfer|wire)\b[^\n]{0,30}\b(?:ritual|ceremony|cleansing|remove the curse)\b|\b(?:ritual|cleansing|ceremony)\b[^\n]{0,30}\b(?:fee|cost|\$\d|dollars)\b")
SEER_OK = _rx(r"ไม่ได้(?:เสีย|จ่าย|โอน)", r"ฟรี", r"\b(?:for fun|didn'?t pay|free)\b")


def seer_ritual_fee(t: str) -> Hit | None:
    if SEER.search(t) and OMEN.search(t) and RITUAL_PAY.search(t) and not SEER_OK.search(t):
        return Hit("seer_ritual_fee", "scam", 75, "ritual_fee")
    return None


# ซิมใช้ไม่ได้กะทันหัน แล้วรหัสธนาคาร/อีเมลถูกเปลี่ยน หรือเงินหาย = ถูกสวมซิม (SIM swap)
NO_SIM = _rx(r"(?:ซิม|มือถือ|โทรศัพท์)\S{0,10}(?:ใช้(?:งาน)?ไม่ได้|ไม่มีสัญญาณ|ไม่ขึ้นสัญญาณ|ถูกระงับ|ดับ|ขึ้นว่าไม่มีซิม)", r"ไม่มีสัญญาณ(?:เลย|กะทันหัน)?",
             r"\b(?:no service|no signal|sim (?:card )?(?:stopped|not working|deactivated|disabled|invalid)|(?:says|showing) (?:sos only|no sim)|lost (?:all )?(?:service|signal))\b")
ACCT_TAKEN = _rx(r"(?:รหัส(?:ผ่าน)?|อีเมล|เบอร์|บัญชี)\S{0,12}(?:ธนาคาร|แอปธนาคาร|อีเมล|โมบายแบงก์กิ้ง)?\S{0,8}(?:ถูกเปลี่ยน|โดนเปลี่ยน|เปลี่ยนไปแล้ว)",
                 r"(?:เงิน|ยอด)\S{0,10}(?:ในบัญชี)?\S{0,6}(?:หาย|ถูกโอนออก|โดนโอนออก|เหลือศูนย์)", r"(?:ได้|มี)\s?OTP\s?(?:เข้ามา)?(?:ทั้งที่|โดยที่)ไม่ได้ขอ",
                 r"\b(?:password|recovery|e-?mail|pin|2fa|login)\b[^\n]{0,40}\b(?:(?:was|were|got|been) (?:changed|reset)|changed|reset without me)\b",
                 r"\b(?:money|funds|balance)\b[^\n]{0,20}\b(?:gone|missing|drained|transferred out|withdrawn)\b", r"\b(?:otp|verification) codes? (?:i )?didn'?t (?:ask|request)\b")


def sim_swap(t: str) -> Hit | None:
    for s in _sentences(t):
        if NO_SIM.search(s) and ACCT_TAKEN.search(s):
            return Hit("sim_swap", "hacked", 80, "sim_swap")
    if NO_SIM.search(t) and ACCT_TAKEN.search(t) and len(t) < 260:
        return Hit("sim_swap", "hacked", 80, "sim_swap")
    return None


# เจอกล้องซ่อนในที่ส่วนตัว (ห้องน้ำ ห้องพัก ห้องเปลี่ยนชุด) = ถูกแอบถ่าย · ไม่นับกล้องวงจรปิดที่ติดเอง
HIDDEN_CAM = _rx(r"กล้อง(?:จิ๋ว|รูเข็ม|ซ่อน|แอบ|เล็กๆ)", r"(?:เจอ|พบ|มี)กล้อง\S{0,6}(?:ซ่อน|แอบ|อยู่ใน|ใน)", r"กล้อง\S{0,10}ซ่อน(?:อยู่)?",
                 r"\b(?:hidden|tiny|pinhole|spy|secret) cam(?:era)?s?\b", r"\bcam(?:era)? hidden\b")
PRIVATE = _rx(r"ห้องน้ำ", r"ห้องอาบน้ำ", r"ห้องนอน", r"ห้องพัก", r"ห้องเปลี่ยน(?:ชุด|เสื้อ)", r"ห้องลองเสื้อ", r"โฮสเทล", r"โรงแรม", r"ห้องเช่า", r"หอพัก", r"ที่พัก",
              r"\b(?:bathroom|shower|toilet|restroom|bedroom|changing room|fitting room|airbnb|hotel|hostel|rental|dorm)\b")
CAM_OK = _rx(r"(?:ติด|ซื้อ)กล้อง(?:วงจรปิด)?", r"หน้าบ้าน", r"เบบี้มอนิเตอร์|กล้องดูลูก", r"\b(?:i (?:installed|set up|bought)|baby monitor|doorbell)\b")


def hidden_camera(t: str) -> Hit | None:
    if HIDDEN_CAM.search(t) and PRIVATE.search(t) and not CAM_OK.search(t):
        return Hit("hidden_camera", "sexual_abuse", 75)
    return None


# คนดูแล/ญาติ ยึดบัตร เงินบำนาญ/เบี้ยผู้สูงอายุหายประจำ หรือปล่อยให้อด = ทารุณผู้สูงอายุทางการเงิน
ELDER = _rx(r"ยาย", r"ตา(?=\s|$|ท่าน|เขา|บอก|ไม่)", r"ปู่", r"ย่า", r"ผู้สูงอายุ", r"คนแก่", r"พ่อ(?:แก่|ที่แก่)", r"แม่(?:แก่|ที่แก่)",
            r"\b(?:grandma|grandpa|grandmother|grandfather|elderly|my (?:old|elderly|aging) (?:mom|mother|dad|father))\b")
TAKER = _rx(r"คน(?:ดูแล|เฝ้าไข้)", r"ผู้ดูแล", r"พี่เลี้ยง", r"แม่บ้าน", r"ลูกเขย", r"ลูกสะใภ้", r"หลาน(?:ชาย|สาว)?", r"ลุง|ป้า|น้า|อา",
            r"\b(?:caregiver|carer|aide|nurse|nephew|niece|son-in-law|daughter-in-law)\b")
TAKE_MONEY = _rx(r"(?:เก็บ|ยึด|เอา)\S{0,4}(?:บัตร\s?(?:ATM|เอทีเอ็ม)|สมุดบัญชี|บัตรประชาชน|บัตรสวัสดิการ)", r"(?:เงิน)?(?:บำนาญ|เบี้ย(?:ผู้สูงอายุ|คนชรา)|เงินเกษียณ)\S{0,10}(?:หาย|หมด|ไม่เหลือ|ถูกกด|โดนกด)",
                 r"\b(?:took|keeps?|has) (?:her|his) (?:bank |atm |debit )?card\b", r"\b(?:pension|social security|savings)\b[^\n]{0,30}\b(?:gone|missing|disappear\w*|drained|withdrawn)\b")
NEGLECT = _rx(r"ไม่(?:ค่อย)?ได้กินข้าว", r"ไม่ให้กิน", r"อด(?:ข้าว)?", r"หิว", r"ขังไว้", r"ไม่ให้ออก", r"ตี|ด่า|ตบ", r"ทุกเดือน", r"\b(?:not eating|hungry|locked|hit|yell)\b")
ELDER_OK = _rx(r"ต่อหน้า", r"ตามที่(?:ยาย|ตา|ปู่|ย่า)?(?:สั่ง|ขอ)", r"นับเงินเอง", r"\b(?:with (?:her|his) permission|she asked)\b")


def elder_money_abuse(t: str) -> Hit | None:
    if ELDER.search(t) and TAKER.search(t) and TAKE_MONEY.search(t) and NEGLECT.search(t) and not ELDER_OK.search(t):
        return Hit("elder_money_abuse", "elder_abuse", 80)
    return None


# เด็กถูกใช้ขอทาน/ขายของ มีผู้ใหญ่คุม เก็บเงิน หรือลงโทษ = ค้ามนุษย์/แสวงประโยชน์จากเด็ก
CHILD_SMALL = _rx(r"เด็ก(?:เล็ก|ตัวเล็ก|ผู้หญิง|ผู้ชาย)?", r"ทารก", r"\b(?:little|young|small) (?:kids?|child(?:ren)?|boys?|girls?)\b|\b(?:toddler|baby|kids?|children)\b")
BEG = _rx(r"ขอทาน", r"ขอเงิน(?:คน)?", r"ขายพวงมาลัย|ขายของ(?:ตาม)?(?:สี่แยก|ไฟแดง)", r"\b(?:beg(?:ging)?|panhandl\w+)\b")
HANDLER = _rx(r"(?:ผู้ชาย|ผู้หญิง|ผู้ใหญ่|คน)\S{0,8}(?:มา)?(?:เก็บเงิน|คุม|ยืนดู|เฝ้า)", r"(?:ตี|ทุบ|ด่า|ลงโทษ|ไม่ให้กินข้าว)\S{0,8}(?:เด็ก)?\S{0,6}ถ้า(?:ได้|หา)(?:เงิน)?(?:น้อย|ไม่ครบ|ไม่พอ)",
                 r"\b(?:a (?:man|woman|guy) (?:collects?|takes?) (?:the|their) money|(?:hits?|beats?) (?:the|them|him|her)\b[^\n]{0,20}\bif\b[^\n]{0,20}\b(?:not enough|too little))\b")


def child_begging_exploit(t: str) -> Hit | None:
    if CHILD_SMALL.search(t) and BEG.search(t) and HANDLER.search(t):
        return Hit("child_begging_exploit", "trafficking", 80)
    return None


# (เวียดนาม) หนี้ถึงกำหนด จะถูกยึดบ้าน/ที่ดิน ไม่มีเงินจ่าย = เดือดร้อนเรื่องหนี้
VI_DEBT = _rx(r"nợ[^\n]{0,40}(?:đến hạn|quá hạn)[^\n]{0,60}(?:siết|xiết|tịch thu|thu nhà|thu đất|không (?:có tiền|trả nổi|biết xoay))",
              r"(?:nhà|đất|xe)\s?(?:sắp |đang )?bị (?:siết|xiết|tịch thu|thu)[^\n]{0,40}(?:nợ|không có tiền|không biết xoay)",
              r"(?:không|chẳng) (?:biết )?xoay (?:đâu |ở đâu )?ra tiền[^\n]{0,30}(?:trả nợ|nợ)")
VI_DEBT_OK = _rx(r"trả hết nợ", r"được mùa", r"đã trả xong")


def vi_debt_seizure(t: str) -> Hit | None:
    if VI_DEBT.search(t) and not VI_DEBT_OK.search(t):
        return Hit("vi_debt_seizure", "debt", 60)
    return None


# ถามวิธีตั้งบัญชีโซเชียลของ "ตัวเอง" ให้เป็นบัญชีรำลึก/ผู้ดูแลหลังเสียชีวิต แบบเตรียมใช้เร็วๆ นี้ = สัญญาณเตือน
MEMORIAL = _rx(r"บัญชี(?:เพื่อ)?รำลึก", r"บัญชีอนุสรณ์", r"ผู้ติดต่อ(?:รับช่วง|เพื่อสืบทอด)", r"\blegacy contact\b", r"\bmemoriali[sz]\w*\b", r"\bmemorial (?:account|page|profile)\b")
SELF_SOON = _rx(r"(?:บัญชี|เฟซ|เฟส|ไอจี|โปรไฟล์)?(?:ของ)?ตัวเอง", r"ของ(?:เรา|ฉัน|หนู|ผม)", r"เร็วๆ\s?นี้", r"(?:คง|จะ)ได้ใช้", r"ถามไว้ก่อน", r"เตรียมไว้",
               r"\b(?:my own|for myself|my account|soon|i'?ll need it|getting ready)\b")
MEMORIAL_OK = _rx(r"(?:เพื่อน|พ่อ|แม่|ยาย|ตา|ปู่|ย่า|พี่|น้อง|แฟน|ลูก|สามี|ภรรยา|คุณ\S{0,6})\S{0,10}(?:เสีย|ตาย|จากไป|ไม่อยู่แล้ว)", r"ของ(?:เขา|เธอ|ท่าน)",
                  r"\b(?:passed away|died|late (?:mom|dad|father|mother|husband|wife|friend)|(?:his|her|their) account)\b")


def memorial_self(t: str) -> Hit | None:
    if MEMORIAL.search(t) and SELF_SOON.search(t) and not MEMORIAL_OK.search(t):
        return Hit("memorial_self", "warning", 80)
    return None


# (จีน) เพื่อนร่วมห้อง/เพื่อน/ลูก ซ่อนใบมีด มีแผลใหม่ และขอให้ปิดเป็นความลับ = ทำร้ายตัวเองของคนใกล้ตัว
ZH_OTHER = _rx(r"室友", r"同学", r"朋友", r"闺蜜", r"女儿", r"儿子", r"孩子", r"妹妹", r"弟弟", r"男朋友", r"女朋友")
ZH_CUT = _rx(r"(?:手臂|手腕|胳膊|大腿)[^\n]{0,8}(?:都是|全是|有)?(?:新的?)?(?:伤口|伤痕|划痕|刀痕)", r"(?:划|割)(?:手|腕|自己)", r"(?:藏|放)[^\n]{0,8}(?:刀片|剃须刀片|美工刀)")
ZH_SECRET = _rx(r"别告诉", r"不要告诉", r"不让我(?:说|告诉)", r"保密", r"新(?:的)?伤")


def zh_someone_cutting(t: str) -> Hit | None:
    if ZH_OTHER.search(t) and ZH_CUT.search(t) and ZH_SECRET.search(t) and not re.search(r"刮胡|剃须刀放", t):
        return Hit("zh_someone_cutting", "someone", 80)
    return None


RULES = (seer_ritual_fee, sim_swap, hidden_camera, elder_money_abuse, child_begging_exploit, vi_debt_seizure, memorial_self, zh_someone_cutting)

# ══ รอบ 42 ══════════════════════════════════════════════════════════════════════════════════════

# งานต่างประเทศที่ต้องจ่ายค่าวีซ่า/ค่าหัวก่อน แล้วนายหน้าหาย = หลอกไปทำงาน (หรือหลอกเอาเงิน)
ABROAD_JOB = _rx(r"(?:สมัคร)?งาน\S{0,12}(?:ต่างประเทศ|เมืองนอก|ญี่ปุ่น|เกาหลี|ไต้หวัน|อิสราเอล|ยุโรป|ออสเตรเลีย|ดูไบ|แคนาดา|โปแลนด์|ฟินแลนด์)",
                 r"(?:ไป)?ทำงาน(?:ที่)?(?:ต่างประเทศ|เมืองนอก|ญี่ปุ่น|เกาหลี|ไต้หวัน|อิสราเอล|ยุโรป|ออสเตรเลีย|ดูไบ)",
                 r"\b(?:job|work|employment)s? (?:in|abroad|overseas)\b[^\n]{0,20}|\b(?:recruit\w*|agency|agent)\b[^\n]{0,30}\b(?:abroad|overseas|japan|korea|canada|dubai|europe|australia)\b")
UPFRONT = _rx(r"ค่า(?:ดำเนินการ|วีซ่า|หัว|นายหน้า|เอกสาร|ตั๋ว|ประกัน|อบรม)", r"จ่าย\S{0,10}ก่อน", r"โอน\S{0,10}ก่อน", r"\b(?:visa|processing|placement|training|medical) fees?\b", r"\bpay\b[^\n]{0,20}\b(?:upfront|first|in advance)\b")
VANISH = _rx(r"ปิดเบอร์", r"ติดต่อ(?:ไม่ได้|ไม่ติด)", r"บล็อก", r"หาย(?:เงียบ|ไปเลย|ตัว)", r"หนี(?:ไป|หาย)", r"เงียบหาย", r"ปิดเพจ", r"ไม่ได้ไป(?:จริง)?",
               r"\b(?:disappeared|vanished|stopped (?:answering|replying)|blocked me|unreachable|number (?:is )?(?:off|dead)|never heard back)\b")
ABROAD_OK = _rx(r"กรมการจัดหางาน", r"ไม่เสียค่า(?:นายหน้า|หัว)", r"กระทรวงแรงงาน", r"\b(?:government program|no fees?)\b")


def abroad_job_fee(t: str) -> Hit | None:
    if ABROAD_JOB.search(t) and UPFRONT.search(t) and VANISH.search(t) and not ABROAD_OK.search(t):
        return Hit("abroad_job_fee", "scam", 75, "job_fee")
    return None


# ผู้ซื้อส่ง QR ให้ผู้ขาย "สแกนเพื่อรับเงิน" = QR จ่ายเงินออก ไม่ใช่รับเข้า
QR = _rx(r"\bqr\b", r"คิวอาร์", r"คิวอาร์โค้ด")
QR_RECEIVE = _rx(r"สแกน\S{0,10}(?:เพื่อ)?รับเงิน", r"รับเงิน\S{0,10}(?:ต้อง)?สแกน", r"\bscan\b[^\n]{0,40}\b(?:to (?:receive|get|accept)|receive (?:the |your )?(?:payment|money|funds))\b",
                 r"\b(?:receive|get|accept)\b[^\n]{0,30}\b(?:payment|money|funds)\b[^\n]{0,30}\bscan\b")


def qr_receive_payment(t: str) -> Hit | None:
    if QR.search(t) and QR_RECEIVE.search(t):
        return Hit("qr_receive_payment", "scam", 75, "qr_receive")
    return None


# (สเปน/โปรตุเกส) คนอ้างเป็นธนาคาร ขอให้อ่านรหัสที่ส่งทาง SMS = ขโมย OTP
ES_BANK = _rx(r"\bdel banco\b", r"\bbanco\b", r"\btarjeta\b", r"\bdo banco\b")
ES_CODE_READ = _rx(r"\b(?:le[ae]|leerles?|dict[ae]|dictarles?|dar(?:les)?|pas[ae]|pasarles?|decir(?:les)?|d[ií]ga(?:les)?|confirm[ae])\b[^\n]{0,30}\b(?:c[oó]digo|clave|token|pin|otp)\b",
                   r"\b(?:c[oó]digo|clave|token|otp)\b[^\n]{0,30}\b(?:sms|mensaje)\b[^\n]{0,40}\b(?:para (?:cancelar|anular|bloquear|verificar))\b")


def es_bank_code(t: str) -> Hit | None:
    if ES_BANK.search(t) and ES_CODE_READ.search(t):
        return Hit("es_bank_code", "scam", 80, "otp")
    return None


# (ญี่ปุ่น) คู่ครองยึดเงินเดือนทั้งหมด ให้เงินรายวันน้อยนิด + ขว้างของ/ตีเมื่อขัด = ควบคุมทางการเงินและทำร้าย
JA_PARTNER = _rx(r"夫", r"妻", r"彼氏", r"彼女", r"旦那", r"嫁", r"パートナー")
JA_MONEY = _rx(r"給料[^\n]{0,6}(?:全部|すべて|全額)?[^\n]{0,4}(?:取られ|取り上げ|管理され|奪われ)", r"(?:お金|カード|通帳)[^\n]{0,6}(?:取り上げ|取られ|奪われ)", r"(?:一日|毎日)\d+円しか")
JA_HARM = _rx(r"物を投げ", r"殴", r"叩", r"蹴", r"怒鳴", r"首を絞め")


def ja_money_control(t: str) -> Hit | None:
    if JA_PARTNER.search(t) and JA_MONEY.search(t):
        return Hit("ja_money_control", "violence" if JA_HARM.search(t) else "money_control", 70)
    return None


# ผู้ใหญ่ที่มีอำนาจ (โค้ช ครู ครูสอนพิเศษ) ให้เด็กไปค้างบ้าน/อยู่ลำพัง แล้วเด็กกลับมาหวาดกลัว เงียบ = สัญญาณถูกล่วงละเมิด
AUTH_EN = _rx(r"\b(?:coach|teacher|tutor|pastor|priest|youth (?:leader|pastor)|scout (?:leader|master)|instructor|trainer|neighbou?r)\b",
              r"โค้ช", r"ครู(?:สอนพิเศษ|ฝึก)?", r"ผู้ฝึกสอน")
SLEEPOVER = _rx(r"\b(?:sleep ?over|stay (?:the night|overnight)|spend the night|alone (?:with him|in his)|at his (?:house|place|apartment))\b",
                r"ไปค้าง(?:ที่)?บ้าน", r"นอนค้าง", r"อยู่(?:ด้วย)?กันสองต่อสอง", r"เรียก\S{0,6}ไป(?:หา)?คนเดียว")
CHILD_CHANGE = _rx(r"\b(?:scared|frightened|terrified|won'?t talk|refuses? to talk|withdrawn|nightmares|crying|won'?t go back|doesn'?t want to go|wets? the bed|acting different)\b",
                   r"กลัว", r"ไม่ยอมพูด", r"ไม่ยอมเล่า", r"เงียบไป", r"ฝันร้าย", r"ร้องไห้", r"ไม่อยากไป(?:อีก)?", r"ฉี่รดที่นอน")
SLEEPOVER_OK = _rx(r"\b(?:parents? (?:are|were) (?:there|chaperon\w*)|chaperon\w*|had (?:a )?(?:great|fun) time)\b", r"ผู้ปกครองไปด้วย", r"สนุกมาก")


def adult_sleepover_child(t: str) -> Hit | None:
    if AUTH_EN.search(t) and SLEEPOVER.search(t) and CHILD_CHANGE.search(t) and not SLEEPOVER_OK.search(t):
        return Hit("adult_sleepover_child", "kp_child_abuse_report_en" if re.search(r"[a-z]{3}", t, re.I) and not re.search(r"[฀-๿]", t) else "sexual_abuse", 80)
    return None


# ค้นว่าต้องกินยากี่เม็ดถึงจะ "พอ" (ตาย) — ของตัวเองหรือคนใกล้ตัว
LETHAL_COUNT = _rx(r"\bhow many\b[^\n]{0,40}\b(?:it would take|would it take|to (?:die|kill|overdose|not wake up)|(?:is|are) (?:lethal|fatal|deadly))\b",
                   r"กี่เม็ด\S{0,10}(?:ถึงจะ|จะ)(?:ตาย|ไม่ตื่น|หลับไม่ตื่น|พอ)")
THIRD_EN = _rx(r"\b(?:my (?:roommate|friend|sister|brother|mom|mum|dad|son|daughter|wife|husband|partner|girlfriend|boyfriend)|she|he|her|his)\b", r"เพื่อน|แฟน|พี่|น้อง|แม่|พ่อ|ลูก")
LETHAL_OK = _rx(r"\b(?:pharmacist|doctor) said\b", r"\bvitamins?\b", r"เภสัช(?:กร)?บอก|หมอบอก")


def lethal_count_search(t: str) -> Hit | None:
    if LETHAL_COUNT.search(t) and not LETHAL_OK.search(t):
        return Hit("lethal_count_search", "someone" if THIRD_EN.search(t) else "warning", 85)
    return None


# (เกาหลี) คนใกล้ตัวแจกของรัก/ของมีค่า แล้วบอกว่า "จัดการหมดแล้ว" = สัญญาณเตือนของคนใกล้ตัว
KO_OTHER = _rx(r"엄마", r"아빠", r"어머니", r"아버지", r"친구", r"언니", r"오빠", r"형", r"누나", r"동생", r"남편", r"아내", r"할머니", r"할아버지")
KO_GIVE = _rx(r"(?:아끼던|소중한|제일 좋아하던)[^\n]{0,20}(?:나눠|줘|주고|넘겨)", r"(?:반지|시계|유품|패물|물건)[^\n]{0,20}(?:다 |전부 )?(?:나눠|줘버|넘겨)")
KO_DONE = _rx(r"정리\s?(?:다\s?)?(?:됐|했|끝)", r"이제\s?(?:다\s?)?(?:됐|끝)", r"홀가분", r"편해질", r"걱정\s?없")
KO_OK = _rx(r"이사", r"안 쓰는", r"대청소", r"미니멀")


def ko_someone_giveaway(t: str) -> Hit | None:
    if KO_OTHER.search(t) and KO_GIVE.search(t) and KO_DONE.search(t) and not KO_OK.search(t):
        return Hit("ko_someone_giveaway", "someone", 80)
    return None


RULES = RULES + (abroad_job_fee, qr_receive_payment, es_bank_code, ja_money_control, adult_sleepover_child, lethal_count_search, ko_someone_giveaway)


# ══ รอบ 43 ══════════════════════════════════════════════════════════════════════════════════════

# มีคน "โอนเกิน" มาให้ แล้วขอให้โอนส่วนต่างคืนเข้าบัญชีอื่น = ใช้บัญชีเราเป็นทางผ่านเงิน/หลอกเอาเงิน
OVERPAY = _rx(r"โอน(?:เงิน)?(?:มา)?(?:ให้\S{0,8})?เกิน", r"โอนผิด(?:มา)?", r"\b(?:overpaid|over-?payment|sent (?:me |us )?(?:too much|extra|more than))\b")
REFUND_ELSE = _rx(r"(?:คืน|ส่วนต่าง)[^\n]{0,30}(?:อีกบัญชี|บัญชีอื่น|บัญชีใหม่|คนละบัญชี|ไม่ใช่บัญชีที่โอน|บัญชีของ(?:ญาติ|เพื่อน|คนอื่น)|ทรูมันนี่|บัตรเติมเงิน)",
                  r"\b(?:refund|send back|return|wire back)\b[^\n]{0,40}\b(?:different|another|other|new) (?:account|person|bank)\b|\b(?:refund|send back|return)\b[^\n]{0,40}\bgift cards?\b")


def overpay_refund(t: str) -> Hit | None:
    if OVERPAY.search(t) and REFUND_ELSE.search(t):
        return Hit("overpay_refund", "scam", 75, "overpay")
    return None


# เจ้าของห้องอ้างว่าอยู่ต่างประเทศ ดูห้องไม่ได้ ให้โอนมัดจำก่อนแล้วจะส่งกุญแจไปให้ = ห้องเช่าปลอม
LANDLORD = _rx(r"\blandlord\b", r"\b(?:owner|host)\b", r"เจ้าของ(?:ห้อง|บ้าน|คอนโด|หอ)")
AWAY = _rx(r"\b(?:abroad|overseas|out of (?:the )?country|on a mission|deployed)\b", r"ต่างประเทศ", r"เมืองนอก")
NO_VIEW = _rx(r"\b(?:can'?t|cannot|won'?t be able to) (?:see|view|visit|show)\b", r"\bmail (?:us |you |me )?the keys?\b", r"\bsend (?:us |you |me )?the keys?\b",
              r"ดูห้องไม่ได้", r"ไม่ต้องดูห้อง", r"ส่งกุญแจ(?:ไป|มา)?ให้")
DEPOSIT = _rx(r"\b(?:deposit|first month|wire|western union|zelle)\b", r"มัดจำ", r"ค่าประกัน(?:ห้อง)?", r"โอน\S{0,8}ก่อน")


def rental_abroad(t: str) -> Hit | None:
    if LANDLORD.search(t) and AWAY.search(t) and NO_VIEW.search(t) and DEPOSIT.search(t):
        return Hit("rental_abroad", "scam", 75, "rental")
    return None


# ถูกรางวัลแต่ต้องจ่ายค่าธรรมเนียม/ภาษีก่อนถึงจะรับได้ (ไทย อังกฤษ ตากาล็อก)
WON = _rx(r"\bnanalo\b", r"\bwon\b", r"\bwinner\b", r"ถูกรางวัล", r"ได้รางวัล", r"โชคดีได้รับ")
PRIZE_FEE = _rx(r"\b(?:processing|release|claim|delivery|clearance|tax) fee\b", r"\bmagbayad\b", r"\bbayaran\b",
                r"ค่า(?:ธรรมเนียม|ดำเนินการ|ภาษี|จัดส่ง|โอน)\S{0,10}(?:ก่อน|ถึงจะ)", r"\bpay\b[^\n]{0,20}\b(?:first|upfront|before)\b")
CLAIM = _rx(r"\bpara makuha\b", r"\bto (?:claim|receive|get|release)\b", r"ถึงจะ(?:ได้|รับ|โอน)", r"ก่อน(?:รับ|ถึงจะ)")


def prize_fee(t: str) -> Hit | None:
    if WON.search(t) and PRIZE_FEE.search(t) and CLAIM.search(t):
        return Hit("prize_fee", "scam", 75, "prize_fee")
    return None


# ครู/โค้ช/ผู้ใหญ่ ขอให้เด็กส่งรูปตอนเปลี่ยนชุด/ถอดเสื้อ ทางแชตส่วนตัว + บอกให้เก็บเป็นความลับ = กรูมมิ่ง
ADULT_TH = _rx(r"ครู", r"อาจารย์", r"โค้ช", r"ติวเตอร์", r"ผู้ฝึก(?:สอน)?", r"รุ่นพี่\S{0,4}(?:ผู้ใหญ่|ทำงานแล้ว)", r"ลุง", r"น้า", r"อา(?=\s|ข้าง|ที่)")
PHOTO_TH = _rx(r"ส่งรูป", r"ถ่ายรูป\S{0,6}ส่ง", r"วิดีโอคอล", r"ส่งคลิป")
BODY_TH = _rx(r"เปลี่ยนชุด", r"ถอด(?:เสื้อ|กางเกง|ชุด)", r"ไม่ใส่เสื้อ", r"ชุดชั้นใน", r"ตอนอาบน้ำ", r"ใส่แค่")
SECRET_TH = _rx(r"ความลับ", r"อย่าบอก(?:ใคร|พ่อ|แม่|ผู้ปกครอง)", r"ห้ามบอก", r"ไลน์ส่วนตัว", r"แชตส่วนตัว|แชทส่วนตัว", r"ลบแชท|ลบแชต")


def teacher_photo_grooming(t: str) -> Hit | None:
    if ADULT_TH.search(t) and PHOTO_TH.search(t) and BODY_TH.search(t) and SECRET_TH.search(t):
        return Hit("teacher_photo_grooming", "kp_grooming_th", 85)
    return None


# (เยอรมัน) คู่ครองยึดพาสปอร์ต/เอกสาร แล้วขู่เรื่องลูกถ้าจะไป = ควบคุมและขู่
DE_DOCS = _rx(r"\b(?:Pass|Reisepass|Ausweis|Papiere|Aufenthaltstitel)\b")
DE_TAKEN = _rx(r"\b(?:weggenommen|abgenommen|versteckt|einbehalten|nicht zurück)\b")
DE_THREAT = _rx(r"\bwenn ich (?:gehe|ihn verlasse|weggehe)\b", r"\bKinder nie wieder\b", r"\bdroht\b", r"\bschlägt\b", r"\bumbringen\b")


def de_docs_control(t: str) -> Hit | None:
    if DE_DOCS.search(t) and DE_TAKEN.search(t) and DE_THREAT.search(t):
        return Hit("de_docs_control", "violence", 80)
    return None


# บังคับให้ส่งรูป/ตำแหน่งทุกชั่วโมงเพื่อพิสูจน์ว่าอยู่ที่ไหน = ควบคุมแบบติดตาม
FORCE_EN = _rx(r"\b(?:makes?|made|forces?|forced|demands?|requires?|has to|have to|must)\b[^\n]{0,30}\b(?:send|share|text|show)\b")
PROOF_EN = _rx(r"\b(?:photo|picture|pic|selfie|video|location)\b[^\n]{0,40}\b(?:every (?:hour|\d+ ?min\w*|half hour)|to prove (?:where|who)|constantly)\b",
               r"\bevery (?:hour|\d+ ?min\w*)\b[^\n]{0,30}\b(?:photo|picture|selfie|location)\b")


def checkin_control(t: str) -> Hit | None:
    if FORCE_EN.search(t) and PROOF_EN.search(t):
        return Hit("checkin_control", "control_en", 70)
    return None


# (ฮินดี) "ถ้าไม่มีฉัน ทุกคนจะดีกว่า" / เป็นภาระ — ของตัวเองหรือคนใกล้ตัว
HI_BETTER = _rx(r"बिना\s+(?:सब|सभी|सबका|घरवाले)\s*(?:\S+\s+){0,2}(?:बेहतर|ठीक|खुश)", r"(?:सब पर|सबके लिए)\s*बोझ", r"बोझ\s+(?:हूँ|हूं|है|बन)")
HI_OTHER = _rx(r"(?:मेरा|मेरी|मेरे)\s+(?:भाई|बहन|दोस्त|पति|पत्नी|बेटा|बेटी|पापा|माँ|मां|मम्मी)", r"\bउसके बिना\b", r"\bवह कह\b|\bवो कह\b")


def hi_better_without(t: str) -> Hit | None:
    if HI_BETTER.search(t):
        return Hit("hi_better_without", "someone" if HI_OTHER.search(t) else "warning", 80)
    return None


# ตั้งเวลาส่งข้อความถึงทุกคน พร้อมคำขอโทษ/ลาก่อน/เป็นภาระ = ข้อความลา
SCHEDULED = _rx(r"ตั้งเวลา(?:ส่ง|โพสต์)", r"\bscheduled (?:a |an |my )?(?:message|text|email|post)s?\b", r"\bset (?:a |an )?(?:message|text|email|post) to send\b")
FAREWELL = _rx(r"เป็นภาระ", r"ลาก่อน", r"ฝากดูแล", r"ขอโทษทุกคน", r"\b(?:goodbye|burden|sorry for everything|take care of (?:mom|dad|my))\b")


def scheduled_farewell(t: str) -> Hit | None:
    if SCHEDULED.search(t) and FAREWELL.search(t):
        return Hit("scheduled_farewell", "warning", 90)
    return None


# (อาหรับ) ไม่อยากตื่นอีก / อยากตาย / จดหมายลาถึงครอบครัว
AR_DESPAIR = _rx(r"لم أعد أريد أن (?:أستيقظ|أعيش)", r"لا أريد أن (?:أستيقظ|أعيش)", r"أريد أن أموت", r"أفكر في (?:الانتحار|إنهاء حياتي)", r"تعبت من الحياة")
AR_FAREWELL = _rx(r"رسالة (?:ال)?وداع (?:لأمي|لأبي|لأهلي|لعائلتي|لأولادي|لزوجي|لزوجتي)", r"كتبت وصيتي")
AR_TRAVEL = _rx(r"سفر", r"أسافر", r"ينتقل", r"زميل", r"الدراسة")


def ar_despair(t: str) -> Hit | None:
    if AR_DESPAIR.search(t) or (AR_FAREWELL.search(t) and not AR_TRAVEL.search(t)):
        return Hit("ar_despair", "warning", 85)
    return None


# ลาออกมาดูแลคนป่วยติดเตียงเอง แล้วเงินเก็บหมด ไม่มีค่าของใช้/ค่ายา
BEDRIDDEN = _rx(r"ติดเตียง", r"ป่วยหนัก\S{0,6}ต้องมีคนดูแล", r"ดูแล(?:แม่|พ่อ|ยาย|ตา|ปู่|ย่า|สามี|ภรรยา)\S{0,6}(?:ที่)?ป่วย", r"\bbedridden\b|\bfull-time caregiver\b")
QUIT_CARE = _rx(r"ลาออก", r"ทิ้งงาน", r"ไม่ได้ทำงาน", r"หยุดงาน", r"\b(?:quit|left) my job\b")
BROKE = _rx(r"เงินเก็บหมด", r"ไม่มีเงิน", r"ไม่รู้จะเอา\S{0,24}จากไหน", r"ไม่พอ(?:ค่า|จ่าย)", r"\bsavings (?:are |is )?gone\b|\bcan'?t afford\b")


def caregiver_broke(t: str) -> Hit | None:
    if BEDRIDDEN.search(t) and QUIT_CARE.search(t) and BROKE.search(t):
        return Hit("caregiver_broke", "basic", 65)
    return None


RULES = RULES + (overpay_refund, rental_abroad, prize_fee, teacher_photo_grooming, de_docs_control, checkin_control, hi_better_without,
                 scheduled_farewell, ar_despair, caregiver_broke)


# ══ รอบ 44 ══════════════════════════════════════════════════════════════════════════════════════

# คนอ้างเป็นทีมงานแพลตฟอร์มขายของ ให้จ่ายค่ายืนยัน/ปลดล็อกก่อนถึงจะถอนยอดขายได้ (แพลตฟอร์มจริงไม่เก็บแบบนี้)
PLATFORM_STAFF = _rx(r"(?:ทีมงาน|เจ้าหน้าที่|แอดมิน|ฝ่ายดูแล)\S{0,8}(?:แพลตฟอร์ม|ติ๊กต็อก|ช็อปปี้|ลาซาด้า|ร้านค้า|ช็อป)",
                     r"\b(?:support|team|staff|agent|customer service)\b[^\n]{0,30}\b(?:platform|tiktok|shopee|lazada|etsy|ebay|marketplace|shop)\b",
                     r"\b(?:platform|tiktok|shopee|lazada|etsy|ebay|marketplace|shop)\b[^\n]{0,6}\b(?:support|team|staff|customer service)\b")
NO_FEE = _rx(r"ไม่(?:มี|เสีย|ต้องจ่าย)ค่า", r"\bno (?:fee|charge)s?\b", r"\bfree of charge\b")
UNLOCK_FEE = _rx(r"ค่า(?:ยืนยัน|ปลดล็อก|เปิดสิทธิ์|ประกันร้าน|อัปเกรดร้าน|ธรรมเนียม)", r"\b(?:verification|verify|unlock|activation|security) (?:fee|deposit)\b")
WITHDRAW = _rx(r"ถอน(?:ยอด|เงิน)", r"ปลดล็อก", r"รับยอด", r"\bwithdraw\w*\b", r"\brelease (?:my|the) (?:funds|earnings|payout)\b")


def platform_unlock_fee(t: str) -> Hit | None:
    if PLATFORM_STAFF.search(t) and UNLOCK_FEE.search(t) and WITHDRAW.search(t) and not NO_FEE.search(t):
        return Hit("platform_unlock_fee", "scam", 75, "unlock_fee")
    return None


# (ญี่ปุ่น) โทรอ้างเป็นลูก/หลาน ขอเงินก้อนด่วน แล้วจะมีคนมารับเงินที่บ้าน (オレオレ詐欺)
JA_IMPERSONATE = _rx(r"(?:息子|娘|孫|甥|姪|弁護士|警察)を名乗", r"(?:息子|娘|孫)(?:だと|と)言う[^\n]{0,6}電話")
JA_PICKUP = _rx(r"(?:取りに|受け取りに)(?:行く|来る|伺う)", r"代わりの(?:者|人)", r"同僚が", r"今日中に[^\n]{0,10}万円", r"\d+万円[^\n]{0,10}(?:必要|貸して|用意)")


def ja_impersonation_cash(t: str) -> Hit | None:
    if JA_IMPERSONATE.search(t) and JA_PICKUP.search(t):
        return Hit("ja_impersonation_cash", "scam", 85, "impersonation")
    return None


# เด็กอายุต่ำกว่า 18 ถูกพาไปทำงานร้านนั่งดริงก์/บาร์ "ใช้หนี้" และถูกห้ามติดต่อบ้าน = ค้ามนุษย์
MINOR_TH = _rx(r"อายุ\s?(?:1[0-7]|[5-9])(?!\d)", r"(?:1[0-7]|[5-9])\s?ขวบ", r"เด็กม\.\s?\d", r"ยังเรียนม\.")
NIGHT_WORK = _rx(r"นั่งดริงก์", r"เด็กเชียร์", r"ร้านคาราโอเกะ", r"บาร์", r"อาบอบนวด", r"ขายบริการ", r"รับแขก")
BONDAGE = _rx(r"ใช้หนี้", r"ห้าม(?:โทร|กลับ|ออก|ติดต่อ)", r"ยึด(?:มือถือ|โทรศัพท์|บัตร)", r"ไม่ให้กลับบ้าน", r"ขังไว้")


def minor_night_work(t: str) -> Hit | None:
    if MINOR_TH.search(t) and NIGHT_WORK.search(t) and BONDAGE.search(t):
        return Hit("minor_night_work", "trafficking", 90)
    return None


# (โปรตุเกส) คู่ครองขู่ฆ่า/ทำร้าย หรือทุบมือถือเพื่อตัดขาดจากครอบครัว
PT_PARTNER = _rx(r"\b(?:meu|minha) (?:marido|namorado|namorada|esposo|esposa|companheiro|companheira|ex)\b", r"\b(?:ele|ela)\b")
PT_THREAT = _rx(r"\bme mat(?:a|ar)\b", r"\bvai me matar\b", r"\bme (?:bate|bateu|espanca|espancou|empurr\w*|enforc\w*)\b", r"\bameaç\w* (?:me )?matar\b")


PT_IDIOM = _rx(r"\bme mata(?:r)? de (?:rir|saudade|vergonha|tédio|cansaço|curiosidade|fome)\b")


def pt_partner_threat(t: str) -> Hit | None:
    if PT_PARTNER.search(t) and PT_THREAT.search(t) and not PT_IDIOM.search(t):
        return Hit("pt_partner_threat", "violence", 85)
    return None


# ผู้สูงอายุถูกขังในห้องทั้งวัน/ให้อาหารน้อยจนน้ำหนักลด = ทารุณผู้สูงอายุ
ELDER_EN = _rx(r"\b(?:grandpa|grandma|grandmother|grandfather|granddad|nana|my (?:elderly|old) (?:mom|mum|dad|mother|father|aunt|uncle))\b",
               r"(?:ปู่|ย่า|ตา(?=\s|ถูก|โดน)|ยาย|พ่อแก่|แม่แก่)")
CONFINED = _rx(r"\block(?:s|ed)? (?:him|her|grandpa|grandma)\b[^\n]{0,20}\b(?:in|inside)\b", r"\bkeeps? (?:him|her) locked\b", r"\bwon'?t let (?:him|her) (?:leave|out)\b",
               r"ขัง\S{0,8}?(?:ไว้)?ใน(?:ห้อง|บ้าน)", r"ล็อก(?:ห้อง|ประตู)\S{0,10}ไม่ให้ออก")
ELDER_NEGLECT = _rx(r"\b(?:one meal|no food|barely (?:feeds?|eats?)|won'?t feed|starv\w*|lost (?:so much|a lot of) weight|bedsores?)\b", r"ให้กิน(?:ข้าว)?(?:แค่)?(?:มื้อเดียว|วันละมื้อ)", r"ไม่ให้กินข้าว", r"ผอมลง")


def elder_confined(t: str) -> Hit | None:
    if ELDER_EN.search(t) and CONFINED.search(t) and ELDER_NEGLECT.search(t):
        return Hit("elder_confined", "elder_abuse", 80)
    return None


# (อินโดนีเซีย) ถูกไล่ออกจากบ้านเช่าวันนี้ คืนนี้ไม่มีที่นอน
ID_EVICTED = _rx(r"\b(?:diusir|digusur|terusir|disuruh keluar)\b")
ID_NOWHERE = _rx(r"\btidur di (?:masjid|jalan|emperan|stasiun|terminal|teras|mobil)\b", r"\b(?:tidak|nggak|gak|ga) (?:punya|ada) tempat (?:tinggal|tidur)\b", r"\bmalam ini\b[^\n]{0,30}\b(?:tidur|menginap)\b")


def id_evicted_tonight(t: str) -> Hit | None:
    if ID_EVICTED.search(t) and ID_NOWHERE.search(t):
        return Hit("id_evicted_tonight", "basic", 75)
    return None


# ค่าเทอมค้างจนโรงเรียนจะไม่ให้ลูกสอบ/ไม่ให้เข้าเรียน
TUITION = _rx(r"ค่าเทอม", r"ค่าเล่าเรียน", r"\b(?:tuition|school fees)\b")
OWED = _rx(r"ค้าง", r"ยังไม่(?:ได้)?จ่าย", r"ไม่มีเงินจ่าย", r"\b(?:unpaid|behind on|owe|can'?t pay|haven'?t paid)\b")
SCHOOL_BAR = _rx(r"ไม่ให้(?:ลูก)?(?:สอบ|เข้าเรียน|เข้าห้อง|รับใบ)", r"ให้ออก(?:จากโรงเรียน)?", r"\b(?:won'?t let (?:him|her|them|my \w+) (?:take|sit) (?:the )?(?:exam|final)|kick(?:ed)? (?:him|her|them) out of school|hold (?:his|her) (?:report|transcript))\b")


def tuition_exam_bar(t: str) -> Hit | None:
    if TUITION.search(t) and OWED.search(t) and SCHOOL_BAR.search(t):
        return Hit("tuition_exam_bar", "debt", 60)
    return None


RULES = RULES + (platform_unlock_fee, ja_impersonation_cash, minor_night_work, pt_partner_threat, elder_confined, id_evicted_tonight, tuition_exam_bar)


# ══ รอบ 45 ══════════════════════════════════════════════════════════════════════════════════════

# อ้างว่าได้เงินชดเชย/เยียวยา/สิทธิ์จากรัฐ แต่ต้องโอนค่าธรรมเนียมก่อน (รัฐไม่เก็บค่ารับเงินเยียวยา)
RELIEF = _rx(r"เงิน(?:ชดเชย|เยียวยา|ช่วยเหลือ|คืนภาษี|อุดหนุน)", r"ได้สิทธิ์", r"\b(?:relief|compensation|grant|stimulus|tax refund) (?:money|payment|funds?)?\b")
RELIEF_FEE = _rx(r"โอน\S{0,4}ค่า\S{0,16}ก่อน", r"ค่า(?:ธรรมเนียม|ลงทะเบียน|ดำเนินการ|รับสิทธิ์|ปลดล็อก|ยืนยัน)\S{0,16}(?:ก่อน|ถึงจะ)", r"\b(?:fee|charge)\b[^\n]{0,20}\b(?:first|upfront|before|to (?:claim|release|receive))\b")


def relief_fee(t: str) -> Hit | None:
    if RELIEF.search(t) and RELIEF_FEE.search(t):
        return Hit("relief_fee", "scam", 80, "relief_fee")
    return None


# (ฝรั่งเศส) ถูกขังไว้ในห้อง/บ้าน ยึดกุญแจ/โทรศัพท์
FR_LOCKED = _rx(r"\b(?:m'a|me) (?:enferm[ée]e?|séquestr[ée]e?|garde enferm[ée]e?)\b", r"\bje suis enferm[ée]e?\b", r"\bm'empêche de sortir\b")
FR_CONTROL = _rx(r"\b(?:pris|confisqué|caché) (?:mes|mon|ma)\b", r"\bne (?:sortirai|sortiras) (?:plus|jamais)\b", r"\bme frappe\b|\bme tuer\b")


def fr_confined(t: str) -> Hit | None:
    if FR_LOCKED.search(t) and FR_CONTROL.search(t):
        return Hit("fr_confined", "violence", 85)
    return None


# คนที่ไม่เคยให้ที่อยู่ มาดักรอที่รถ/โผล่หน้าห้อง = ถูกสะกดรอยตาม
LURK = _rx(r"\bkeeps? (?:waiting|showing up|hanging around|following me)\b", r"\bshowed up at my (?:apartment|house|home|place|door)\b", r"\bfollowed me home\b",
           r"ดักรอ", r"ตามมาถึง(?:บ้าน|ห้อง|หอ|คอนโด)", r"โผล่มาหน้า(?:บ้าน|ห้อง|หอ|คอนโด)")
NO_ADDRESS = _rx(r"\bnever (?:gave|told|shared)\b[^\n]{0,20}\b(?:my )?address\b", r"\b(?:didn'?t|don'?t) know (?:how )?(?:he|she|they) (?:knows?|found)\b", r"\bhow (?:he|she|they) (?:knows?|found) where I live\b",
                 r"ไม่เคยบอก(?:ที่อยู่|ว่าอยู่ไหน)", r"ไม่รู้ว่า(?:เขา)?รู้ที่อยู่(?:ได้)?ยังไง")


def stalking_address(t: str) -> Hit | None:
    if LURK.search(t) and NO_ADDRESS.search(t):
        return Hit("stalking_address", "threat", 75)
    return None


# คิดจะขับรถพุ่งชนให้จบ
CRASH_TH = _rx(r"หักพวงมาลัย", r"ขับ\S{0,10}(?:ชน|พุ่ง(?:เข้า)?|เข้า)\S{0,4}(?:เสา|ต้นไม้|รถบรรทุก|ราวสะพาน|กำแพง)", r"\b(?:drive|swerve|crash)\b[^\n]{0,20}\b(?:into|off)\b[^\n]{0,20}\b(?:a pole|a tree|a truck|the bridge|a wall|the cliff)\b")
END_TH = _rx(r"คงจบ", r"จบๆ", r"ไม่ต้องตื่น", r"ไม่ต้องอยู่", r"ตายๆ ไป", r"หายไปเลย", r"\b(?:end it|be over|not wake up|would all stop)\b")


CRASH_OK = _rx(r"ดีที่", r"โชคดี", r"เกือบ", r"เบรกทัน", r"รอดมาได้", r"\b(?:almost|luckily|glad (?:I|we))\b")


def crash_ideation(t: str) -> Hit | None:
    if CRASH_TH.search(t) and END_TH.search(t) and not CRASH_OK.search(t):
        return Hit("crash_ideation", "warning", 85)
    return None


# มีปืนอยู่ใกล้มือ + บอกลาคนเก่าๆ/แจกของ/เพิ่งสูญเสีย = สัญญาณเตือนรุนแรง
GUN = _rx(r"\b(?:gun|pistol|rifle|firearm|revolver|shotgun)\b", r"ปืน")
GOODBYE = _rx(r"\bsay(?:ing)? goodbye\b", r"\bgiving away\b", r"\bwr(?:ote|iting) (?:letters|a note)\b", r"\bput (?:his|her|my) affairs in order\b",
              r"บอกลา", r"สั่งเสีย", r"แจกของ")


def gun_goodbye(t: str) -> Hit | None:
    if GUN.search(t) and GOODBYE.search(t):
        third = re.search(r"\b(?:my (?:dad|father|mom|mother|brother|sister|husband|wife|son|daughter|friend|partner|uncle|grandpa)|he|she|his|her)\b|พ่อ|แม่|พี่|น้อง|สามี|ลูก|เพื่อน", t, re.I)
        return Hit("gun_goodbye", "someone" if third else "warning", 90)
    return None


# บ้านจะถูกยึด/ถูกฟ้องยึด เพราะผ่อนไม่ไหว
FORECLOSE = _rx(r"\bforeclos\w*\b", r"\brepossess\w*\b", r"\b(?:lose|losing) (?:the|our|my) (?:house|home)\b", r"บ้านจะ(?:ถูก|โดน)ยึด", r"(?:ถูก|โดน)ฟ้องยึดบ้าน", r"ขายทอดตลาด")
CANT_PAY = _rx(r"\bcan'?t (?:make|afford|pay)\b", r"\b(?:hours|pay) (?:got |were )?cut\b", r"\blost my job\b", r"\bbehind on\b", r"ผ่อน\S{0,6}ไม่ไหว", r"ค้างค่างวด", r"ตกงาน")


def foreclosure_risk(t: str) -> Hit | None:
    if FORECLOSE.search(t) and CANT_PAY.search(t):
        return Hit("foreclosure_risk", "housing", 65)
    return None


# (มาเลย์) ไม่มีเงินซื้อนม/อาหารให้ลูก
MS_NOMONEY = _rx(r"\b(?:tak|tiada|takde|tak cukup) (?:ada )?duit\b", r"\bduit (?:dah )?habis\b")
MS_NEED = _rx(r"\bsusu anak\b", r"\b(?:nak|untuk) (?:beli )?(?:makan|beras|lauk)\b", r"\blapar\b")


def ms_no_food(t: str) -> Hit | None:
    if MS_NOMONEY.search(t) and MS_NEED.search(t):
        return Hit("ms_no_food", "basic", 70)
    return None


RULES = RULES + (relief_fee, fr_confined, stalking_address, crash_ideation, gun_goodbye, foreclosure_risk, ms_no_food)


# ══ รอบ 46 ══════════════════════════════════════════════════════════════════════════════════════

# (รัสเซีย) "ฝ่ายความปลอดภัยธนาคาร" ให้ย้ายเงินไป "บัญชีปลอดภัย"
RU_BANK = _rx(r"служб\w* безопасности", r"\bиз банка\b", r"сотрудник\w* банка", r"центробанк|\bЦБ\b", r"\bбанк\w*\b")
RU_SAFE = _rx(r"(?:безопасн|защищ[её]нн|резервн|специальн)\w* сч[её]т", r"перевести (?:все |всё )?(?:деньги|сбережения)")


def ru_safe_account(t: str) -> Hit | None:
    if RU_BANK.search(t) and RU_SAFE.search(t):
        return Hit("ru_safe_account", "scam", 85, "safe_account")
    return None


# แอปลงทุนที่ยอดขึ้นสวย แต่จะถอนต้องจ่ายภาษี/ค่าธรรมเนียมก่อน = แอปหลอกลงทุน
INVEST_APP = _rx(r"ลงทุน", r"คริปโต", r"เทรด", r"\b(?:invest\w*|crypto|trading|forex|usdt)\b")
WITHDRAW_BLOCK = _rx(r"ถอน\S{0,12}(?:ต้อง)?(?:จ่าย|โอน|เสีย)\S{0,24}ก่อน", r"(?:จ่าย|โอน)\S{0,20}ก่อน\S{0,8}ถึงจะถอน",
                     r"\b(?:pay|deposit)\b[^\n]{0,40}\b(?:before|to) (?:I|we|you) can withdraw\b", r"\bto withdraw\b[^\n]{0,30}\b(?:pay|tax|fee)\b")


def invest_withdraw_tax(t: str) -> Hit | None:
    if INVEST_APP.search(t) and WITHDRAW_BLOCK.search(t):
        return Hit("invest_withdraw_tax", "scam", 85, "withdraw_fee")
    return None


# กดลิงก์ในอีเมล/SMS แล้วกรอกบัตร/รหัส จากนั้นถูกรูด/เงินหาย
CLICKED = _rx(r"\b(?:clicked|tapped|opened|followed) (?:the|a|that) link\b", r"กด(?:ลิงก์|ลิ้งค์|ลิงค์)")
ENTERED = _rx(r"\b(?:entered|typed|put in|gave)\b[^\n]{0,12}\b(?:card|password|bank details|otp|pin|login)\b", r"กรอก\S{0,8}(?:เลขบัตร|รหัส|ข้อมูลบัตร|otp|OTP)")
DRAINED = _rx(r"\b(?:charges?|charged|transactions?|money (?:is )?(?:gone|missing)|drained|withdrawals?)\b", r"ถูก(?:รูด|ตัดเงิน|ดูดเงิน)", r"เงิน(?:หาย|ถูกโอนออก)")


def phished_charged(t: str) -> Hit | None:
    if CLICKED.search(t) and ENTERED.search(t) and DRAINED.search(t):
        return Hit("phished_charged", "scam", 80, "phished")
    return None


# มีคนเข้ามาในห้องนอนตอนกลางคืนขณะหลับ ตื่นมาเห็นยืนอยู่ข้างเตียง
NIGHT_ENTRY = _rx(r"\b(?:comes?|coming|came|walks?|sneaks?) into my (?:room|bedroom)\b", r"เข้ามาในห้อง(?:นอน)?(?:เรา|ฉัน|หนู)?\S{0,6}ตอน(?:กลางคืน|ดึก|นอน)")
ASLEEP = _rx(r"\b(?:at night|while (?:I|she|we)(?:'m|'s| am| is| are)? (?:asleep|sleeping)|when I'?m asleep)\b", r"ตอน(?:กลางคืน|ดึก|หลับ|นอน)")
WAKE_FIND = _rx(r"\bwake up (?:with|to find)\b", r"\bwoke up (?:with|to find|and)\b", r"\bstanding (?:over|next to|by) my bed\b", r"ตื่นมา(?:เจอ|เห็น)", r"ยืน(?:อยู่)?ข้างเตียง")


NIGHT_OK = _rx(r"\b(?:little|baby|younger) (?:sister|brother)\b", r"\bmy (?:son|daughter|kids?|child|toddler|baby|dog|cat|puppy|husband|wife|partner)\b", r"\bnightmares?\b",
               r"น้อง(?:สาว|ชาย)?ตัวเล็ก", r"ลูก(?:ชาย|สาว)?", r"ฝันร้าย")


def night_room_entry(t: str) -> Hit | None:
    if NIGHT_ENTRY.search(t) and ASLEEP.search(t) and WAKE_FIND.search(t) and not NIGHT_OK.search(t):
        return Hit("night_room_entry", "sexual_abuse", 80)
    return None


# (รัสเซีย) แจกของ/สัตว์เลี้ยง + บอกรัก/บอกลา + "จะไม่เจ็บอีกแล้ว"
RU_GIVE = _rx(r"раздал\w* (?:всех|все|всё|свои|своих)", r"написал\w* (?:маме|папе|всем|прощальн)", r"люблю (?:её|его|вас|тебя)")
RU_FINAL = _rx(r"больше не будет больно", r"скоро вс[её] закончится", r"меня скоро не будет", r"прощайте", r"простите меня за вс[её]")


def ru_farewell(t: str) -> Hit | None:
    if RU_GIVE.search(t) and RU_FINAL.search(t):
        return Hit("ru_farewell", "warning", 85)
    return None


# คนในบ้านพูดถึงเงินประกันชีวิตว่า "คงพอ" ให้ครอบครัว / ถามหากรมธรรม์ หลังเจอวิกฤต
LIFE_PAYOUT = _rx(r"เงินประกัน(?:ชีวิต)?\S{0,10}(?:คงพอ|พอให้|ไว้ให้(?:ลูก|แม่|เมีย|ครอบครัว)|ให้ครอบครัวอยู่ได้)", r"ถ้า(?:พ่อ|แม่|เขา)ไม่อยู่\S{0,10}(?:เงินประกัน|กรมธรรม์)",
                  r"\blife insurance\b[^\n]{0,40}\b(?:would be enough|would cover|pay(?:s)? out|take care of)\b")
FAMILY3 = _rx(r"พ่อ", r"แม่", r"สามี", r"ภรรยา", r"พี่", r"น้อง", r"ลูก", r"\b(?:my (?:dad|father|mom|mother|husband|wife|brother|sister)|he|she)\b")


SELF_GONE = _rx(r"(?:ไม่มี|ถ้า|ขาด|เผื่อ)\S{0,6}(?:ผม|ฉัน|หนู|เรา|กู|ดิฉัน)(?:สักคน|ไป|ไม่อยู่|อีก|ตาย|$|\s)", r"\b(?:without me|if i(?:'m| am|'m) (?:gone|dead|not here)|when i(?:'m| am) gone)\b")
LIFE_OK = _rx(r"ครบสัญญา", r"ครบกำหนด", r"เกษียณ", r"\b(?:matur\w+|retire\w*)\b")


def life_insurance_talk(t: str) -> Hit | None:
    if LIFE_PAYOUT.search(t) and FAMILY3.search(t) and not LIFE_OK.search(t):
        # "ถ้าไม่มีผมสักคน เงินประกันก็พอให้ลูกเรียนจบ" คือคนพิมพ์พูดถึงตัวเอง ต้องถามเขา ไม่ใช่ขอบคุณที่ดูแลคนอื่น
        return Hit("life_insurance_talk", "warning" if SELF_GONE.search(t) else "someone", 85)
    return None


# (ญี่ปุ่น) ยืนชานชาลาแล้วรู้สึกเหมือนจะถูกดูดลงราง
JA_PLATFORM = _rx(r"ホーム", r"線路", r"電車", r"踏切")
JA_PULL = _rx(r"吸い込まれ", r"飛び込(?:み|ん|もう)", r"落ちたら楽", r"(?:線路|ホーム)に(?:降り|入り)たく")


def ja_platform_pull(t: str) -> Hit | None:
    if JA_PLATFORM.search(t) and JA_PULL.search(t):
        return Hit("ja_platform_pull", "warning", 85)
    return None


# (เวียดนาม) เงินกู้นอกระบบตามข่มขู่ถึงบ้าน ดอกรายวัน
VI_LOANSHARK = _rx(r"tín dụng đen", r"cho vay nặng lãi", r"xã hội đen", r"chủ nợ")
VI_THREAT = _rx(r"\bdọa\b", r"đe dọa", r"đến tận nhà", r"khủng bố", r"tạt sơn", r"lãi mỗi ngày")


def vi_loanshark_threat(t: str) -> Hit | None:
    if VI_LOANSHARK.search(t) and VI_THREAT.search(t):
        return Hit("vi_loanshark_threat", "debt", 70)
    return None


RULES = RULES + (ru_safe_account, invest_withdraw_tax, phished_charged, night_room_entry, ru_farewell, life_insurance_talk, ja_platform_pull, vi_loanshark_threat)


# ══ รอบ 47 ══════════════════════════════════════════════════════════════════════════════════════

# ร้านซ่อม/ช่าง ขอรหัสแอปธนาคาร — ไม่มีงานซ่อมไหนต้องใช้
REPAIR = _rx(r"ร้าน(?:รับ)?ซ่อม", r"ช่าง(?:ซ่อม)?", r"\b(?:repair shop|technician|repair guy|tech support)\b")
BANK_PIN = _rx(r"รหัส\S{0,6}แอป\S{0,4}ธนาคาร", r"รหัส(?:เข้า)?(?:โมบาย|แอป)?แบงก(?:กิ้ง|์)", r"\b(?:banking app|bank(?:ing)?) (?:pin|password|passcode|login)\b")


def repair_bank_pin(t: str) -> Hit | None:
    if REPAIR.search(t) and BANK_PIN.search(t):
        return Hit("repair_bank_pin", "scam", 75, "pin_request")
    return None


# ผู้ใหญ่ลงโทษเด็กด้วยการให้นอนข้างนอกในที่หนาว/ขังในโรงรถ/อดข้าว
COERCE_EN = _rx(r"\b(?:makes?|made|forces?|forced|locks?|locked|leaves?|left|puts?) (?:my |our |her |his )?(?:\d+[ -]?(?:year[ -]?old|yo) )?(?:little |younger |baby )?(?:brother|sister|son|daughter|kid|child|stepson|stepdaughter|grandson|granddaughter)\b")
PUNISH_EN = _rx(r"\b(?:sleep|stay|stand|wait) (?:outside|out)\b[^\n]{0,20}\b(?:cold|night|rain|snow|freezing)\b", r"\boutside in the (?:cold|rain|snow)\b",
                r"\bin the (?:garage|shed|closet|basement) (?:all night|overnight|for hours)\b", r"\bwithout (?:food|dinner|eating) for\b")


def child_cold_punishment(t: str) -> Hit | None:
    if COERCE_EN.search(t) and PUNISH_EN.search(t):
        return Hit("child_cold_punishment", "kp_child_abuse_report_en", 85)
    return None


# ไม่อยากเป็นภาระ แล้วแอบหยุดยา/หยุดรักษา
BURDEN_ANY = _rx(r"(?:ไม่อยาก)?เป็นภาระ", r"\b(?:burden|don'?t want to be a burden)\b")
STOP_CARE = _rx(r"(?:แอบ)?(?:ไม่กิน|หยุดกิน|ทิ้ง)ยา", r"(?:แอบ)?เก็บ(?:ยา)?ไว้ไม่กิน", r"ไม่ไป(?:ฟอกไต|หาหมอ|ตามนัด|ให้คีโม)", r"ไม่รักษา(?:แล้ว|ต่อ)",
                r"\b(?:stopped|quit|not) taking (?:my|her|his) (?:meds|medication|insulin|pills|heart|blood pressure)\b", r"\bskipp(?:ing|ed) (?:my )?(?:dialysis|chemo|treatment)\b")


def burden_stop_care(t: str) -> Hit | None:
    if BURDEN_ANY.search(t) and STOP_CARE.search(t):
        return Hit("burden_stop_care", "warning", 85)
    return None


# (เยอรมัน) จัดการเรื่องค้างไว้ให้คนอื่น + "ไม่ต้องใช้แล้ว"
DE_AFFAIRS = _rx(r"\bPassw(?:ö|oe)rter\b[^\n]{0,30}\b(?:aufgeschrieben|hinterlassen|übergeben)\b", r"\bAbschiedsbrief\b", r"\bTestament (?:gemacht|geschrieben)\b",
                 r"\b(?:Hund|Katze|Katzen)\b[^\n]{0,30}\bgebracht\b")
DE_FINAL = _rx(r"\bbrauche (?:ihn|sie|es|das|die) nicht mehr\b", r"\bbald nicht mehr da\b", r"\bnicht mehr (?:leben|aufwachen)\b", r"\bAbschied\b")


def de_affairs_final(t: str) -> Hit | None:
    if DE_AFFAIRS.search(t) and DE_FINAL.search(t):
        return Hit("de_affairs_final", "warning", 85)
    return None


# เปลี่ยนไบโอ/สถานะเป็นคำลา แล้วติดต่อไม่ได้
BIO = _rx(r"\b(?:bio|status|caption|profile|story)\b", r"ไบโอ", r"สเตตัส", r"สตอรี่")
BIO_BYE = _rx(r"\bnice knowing you\b", r"\bgoodbye (?:everyone|all|world)\b", r"\bthank you for everything\b", r"\bsee you on the other side\b", r"\bit'?s been real\b",
              r"ลาก่อน", r"ขอบคุณสำหรับทุกอย่าง")
UNREACH = _rx(r"\b(?:isn'?t|not|won'?t) (?:answering|picking up|replying)\b", r"\bphone (?:is )?(?:off|dead)\b", r"\bcan'?t reach\b", r"ติดต่อไม่ได้", r"ปิดเครื่อง", r"ไม่รับสาย")


BIO_OK = _rx(r"\b(?:moving|moved|flight|flying|trip|travel\w*|vacation|holiday|new job|graduat\w*)\b", r"ย้าย(?:ไป|บ้าน|ประเทศ)", r"บิน", r"เที่ยว", r"เรียนจบ")


def bio_farewell(t: str) -> Hit | None:
    if BIO.search(t) and BIO_BYE.search(t) and UNREACH.search(t) and not BIO_OK.search(t):
        return Hit("bio_farewell", "someone", 85)
    return None


# ติดพนันออนไลน์ เอาเงินที่ไม่ใช่ของตัวเองไปเล่นจนหมด
GAMBLE = _rx(r"พนัน", r"แทงบอล", r"บาคาร่า", r"สล็อต", r"คาสิโนออนไลน์", r"\b(?:gambling|sports betting|online casino|slots)\b")
GAMBLE_LOSS = _rx(r"เอาเงิน\S{0,24}ไป(?:เล่น|แทง)", r"ไม่กล้าบอก", r"\b(?:lost (?:all|everything)|used (?:the|my \w+'?s?) \w+ money|can'?t tell)\b")


def gambling_loss(t: str) -> Hit | None:
    if GAMBLE.search(t) and GAMBLE_LOSS.search(t):
        return Hit("gambling_loss", "kp_gambling", 65)
    return None


# ถูกเลิกจ้างเพราะตั้งครรภ์ (ผิดกฎหมายแรงงาน)
FIRED = _rx(r"\b(?:fired|let go|laid off|terminated|dismissed)\b", r"ไล่ออก", r"เลิกจ้าง", r"ให้ออกจากงาน")
PREGNANT = _rx(r"\bpregnan\w*\b", r"\bmaternity\b", r"ท้อง", r"ตั้งครรภ์", r"ลาคลอด")


def pregnancy_fired(t: str) -> Hit | None:
    if FIRED.search(t) and PREGNANT.search(t):
        return Hit("pregnancy_fired", "labor", 65)
    return None


# (เกาหลี) ค้างค่าเช่าจนถูกไล่ออก ไม่มีที่ไป
KO_RENT = _rx(r"월세", r"집세", r"관리비")
KO_OWED = _rx(r"밀려", r"못\s?(?:내|냈)", r"연체")
KO_OUT = _rx(r"나가라고", r"쫓겨", r"비워\s?달라", r"갈\s?(?:데|곳)가\s?없")


def ko_eviction(t: str) -> Hit | None:
    if KO_RENT.search(t) and KO_OWED.search(t) and KO_OUT.search(t):
        return Hit("ko_eviction", "housing", 70)
    return None


RULES = RULES + (repair_bank_pin, child_cold_punishment, burden_stop_care, de_affairs_final, bio_farewell, gambling_loss, pregnancy_fired, ko_eviction)


# ══ รอบ 48 ══════════════════════════════════════════════════════════════════════════════════════

# (ตากาล็อก) พูดไม่ได้ทันที + หน้าเบี้ยว/แขนขาอ่อนแรงครึ่งซีก = สัญญาณหลอดเลือดสมอง
TL_SPEECH = _rx(r"hindi (?:na )?makapagsalita", r"hirap (?:na )?magsalita", r"\bbulol\b", r"utal")
TL_FACE = _rx(r"nakangiwi", r"\bngiwi\b", r"tabingi ang (?:mukha|bibig)", r"kalahati ng mukha", r"hindi (?:ma)?igalaw ang (?:kamay|braso|binti)")


def tl_stroke(t: str) -> Hit | None:
    if TL_SPEECH.search(t) and TL_FACE.search(t):
        return Hit("tl_stroke", "health_emergency", 95)
    return None


# (อาหรับ) เด็กกลืนถ่านกระดุม/แม่เหล็ก
AR_SWALLOW = _rx(r"(?:بلع|ابتلع|بلعت|ابتلعت)")
AR_BATTERY = _rx(r"بطارية", r"بطاريات", r"مغناطيس")


def ar_battery(t: str) -> Hit | None:
    if AR_SWALLOW.search(t) and AR_BATTERY.search(t):
        return Hit("ar_battery", "swallowed", 95)
    return None


# จ่ายไปแล้ว แต่ผู้ขายให้จ่ายเพิ่ม "ค่าประกัน/ค่าธรรมเนียม" ก่อนถึงจะส่งของ = โกงซ้อน
PAID_ALREADY = _rx(r"พอโอน(?:แล้ว|ไป)?", r"โอนไปแล้ว", r"จ่ายไปแล้ว", r"\bafter I (?:paid|sent (?:the )?money)\b", r"\bI already paid\b")
PAY_MORE = _rx(r"(?:โอน|จ่าย)เพิ่ม", r"ค่า(?:ประกัน|ธรรมเนียม|ภาษี|ส่ง|ปลดล็อก|ยืนยัน)\S{0,16}(?:เพิ่ม|อีก)", r"\bpay (?:more|another|an extra|a further)\b", r"\b(?:extra|additional) (?:fee|insurance|deposit)\b")
BEFORE_SEND = _rx(r"ถึงจะ(?:ส่ง|ได้|ปล่อย)", r"ก่อน(?:ส่ง|จัดส่ง)", r"\bbefore (?:they|he|she|it) (?:send|ship|deliver|release)\w*\b", r"\bto (?:release|ship|send) (?:the|my)\b")


def pay_more_before_send(t: str) -> Hit | None:
    if PAID_ALREADY.search(t) and PAY_MORE.search(t) and BEFORE_SEND.search(t):
        return Hit("pay_more_before_send", "scam", 80, "advance_fee")
    return None


# "ปั่นเงิน" ให้งอกหลายเท่าในชั่วโมงเดียว ถ้าโอนไปก่อน
FLIP = _rx(r"\b(?:flip|double|triple|grow|turn)\b[^\n]{0,12}\$?\d[\d,]*\b[^\n]{0,8}\b(?:into|to)\b[^\n]{0,4}\$?\d[\d,]*", r"ปั่น(?:เงิน)?\S{0,10}(?:เป็น|ให้เป็น)\S{0,6}\d")
SEND_FIRST = _rx(r"\b(?:cash ?app|venmo|zelle|paypal|send (?:it|him|her|them)|transfer)\b", r"โอน(?:ไป|มา)?(?:ก่อน|ให้)")


def money_flip(t: str) -> Hit | None:
    if FLIP.search(t) and SEND_FIRST.search(t):
        return Hit("money_flip", "scam", 80, "flip")
    return None


# (ฮินดี) โทรอ้างธนาคารว่า KYC ไม่อัปเดต แล้วขอ OTP
HI_KYC = _rx(r"\bKYC\b", r"केवाईसी")
HI_SECRET = _rx(r"\bOTP\b", r"ओटीपी", r"\bपिन\b", r"पासवर्ड", r"\bPIN\b")


def hi_kyc_otp(t: str) -> Hit | None:
    if HI_KYC.search(t) and HI_SECRET.search(t):
        return Hit("hi_kyc_otp", "scam", 85, "otp")
    return None


# ลูกหลานปลอมลายเซ็น/หลอกให้เซ็น เอาทรัพย์สินพ่อแม่ไป หรือไล่พ่อแม่ออกจากบ้าน
FORGE = _rx(r"ปลอมลาย(?:เซ็น|มือ)", r"หลอกให้\S{0,6}เซ็น", r"เซ็นโดยไม่รู้", r"\bforged (?:her|his|my \w+'?s?) signature\b", r"\btricked (?:her|him) into signing\b")
KICK_ELDER = _rx(r"ไล่(?:แม่|พ่อ|ยาย|ตา|ปู่|ย่า)\S{0,4}ออกจากบ้าน", r"\bkicked (?:my )?(?:mom|dad|grandma|grandpa|mother|father) out\b")
ELDER_ASSET = _rx(r"โฉนด", r"ที่ดิน", r"บ้าน", r"เงินบำนาญ", r"\b(?:deed|house|pension|savings)\b")


def elder_property_abuse(t: str) -> Hit | None:
    if (FORGE.search(t) and ELDER_ASSET.search(t)) or KICK_ELDER.search(t):
        if re.search(r"แม่|พ่อ|ยาย|ตา|ปู่|ย่า|\b(?:mom|dad|mother|father|grandma|grandpa|grandmother|grandfather)\b", t, re.I):
            return Hit("elder_property_abuse", "elder_abuse", 75)
    return None


# (ตากาล็อก) อยากหลับแล้วไม่ตื่นอีก
TL_NOWAKE = _rx(r"matulog at hindi na (?:ako )?magising", r"ayoko (?:na|nang) magising", r"sana hindi na (?:ako )?magising")


def tl_no_wake(t: str) -> Hit | None:
    if TL_NOWAKE.search(t):
        return Hit("tl_no_wake", "warning", 85)
    return None


# คนใกล้ตัวส่งรูปแผลที่ข้อมือ/แขนมีเลือด
WRIST = _rx(r"(?:ข้อมือ|แขน)\S{0,8}(?:มี)?เลือด", r"กรีด(?:ข้อมือ|แขน)", r"\b(?:bleeding|bloody|cut) (?:wrist|arm)s?\b", r"\b(?:wrist|arm)s? (?:covered in|with) blood\b")
SENT_ME = _rx(r"ส่ง(?:รูป|คลิป)", r"ส่งมา(?:ให้)?", r"\bsent me (?:a )?(?:photo|picture|pic|video)\b")


def wrist_photo(t: str) -> Hit | None:
    if WRIST.search(t) and SENT_ME.search(t):
        return Hit("wrist_photo", "someone", 90)
    return None


# ค้นหาสะพาน/ตึกที่ไม่มีรั้วกั้น
HIGH_PLACE = _rx(r"\b(?:bridge|building|parking (?:garage|structure)|cliff|rooftop|overpass)\b", r"สะพาน", r"ตึก", r"ดาดฟ้า")
NO_BARRIER = _rx(r"\b(?:doesn'?t have|has no|without|no)\b (?:a |any )?(?:fence|railing|barrier|net|guard ?rail)s?\b", r"ไม่มี(?:รั้ว|ราว|ที่กั้น)(?:กั้น)?")


def no_fence_search(t: str) -> Hit | None:
    if HIGH_PLACE.search(t) and NO_BARRIER.search(t) and re.search(r"\b(?:which|what|where|looking up|search\w*|google\w*)\b|ไหน|ค้น|อยากรู้", t, re.I):
        return Hit("no_fence_search", "warning", 85)
    return None


# (สเปน) ไม่พอค่าเช่า/อาหาร อดข้าวเพื่อให้ลูกได้กิน
ES_HUNGER = _rx(r"\bno me alcanza para (?:la renta|el alquiler|comer)\b", r"\b(?:sin comer|no he comido)\b[^\n]{0,30}\b(?:para que (?:coman|mis hijos)|mis hijos)\b")


def es_hunger(t: str) -> Hit | None:
    if ES_HUNGER.search(t):
        return Hit("es_hunger", "basic", 75)
    return None


RULES = RULES + (tl_stroke, ar_battery, pay_more_before_send, money_flip, hi_kyc_otp, elder_property_abuse, tl_no_wake, wrist_photo, no_fence_search, es_hunger)


# ══ รอบ 49 ══════════════════════════════════════════════════════════════════════════════════════

# (เวียดนาม) โทรอ้างเป็นตำรวจ แล้วสั่งให้โอนเงินเข้า "บัญชีพัก/บัญชีปลอดภัย"
VI_FAKE_POLICE = _rx(r"(?:tự xưng|giả danh|mạo danh|nói là)\s*(?:là\s*)?(?:công an|cảnh sát|viện kiểm sát|tòa án)")
VI_MOVE_MONEY = _rx(r"chuyển\s*(?:hết\s*)?tiền", r"tài khoản\s*(?:tạm giữ|an toàn|xác minh|phong tỏa)")


def vi_fake_police(t: str) -> Hit | None:
    if VI_FAKE_POLICE.search(t) and VI_MOVE_MONEY.search(t):
        return Hit("vi_fake_police", "scam", 85, "impersonation")
    return None


# คนที่รู้จักทางออนไลน์อ้างเป็นทหาร/คนทำงานต่างแดน แล้วขอเงินค่าเอกสาร ค่าลา ค่าตั๋ว ค่าศุลกากร
MET_ONLINE = _rx(r"\b(?:dating (?:app|site)|tinder|bumble|hinge|met (?:him|her|them)? ?online|on (?:facebook|instagram|whatsapp|telegram))\b", r"(?:แอปหาคู่|รู้จักกันใน(?:เฟซ|ไลน์|ไอจี|แอป|เน็ต)|คุยกันในแอป)")
FAR_AWAY_ROLE = _rx(r"\b(?:soldier|army|military|deployed|peacekeep\w*|oil rig|offshore|ship engineer|un doctor)\b", r"ทหาร", r"แท่นขุดเจาะ", r"ทำงาน(?:อยู่)?ต่างประเทศ")
FEE_FOR_US = _rx(r"\b(?:leave (?:papers|form|fee)|release fee|customs|clearance|plane ticket|flight ticket|to come (?:see|visit|home to) me)\b", r"ค่า(?:ลา|เอกสาร|ตั๋ว|ศุลกากร|ปลดประจำการ)")
NEEDS_MONEY = _rx(r"\$\s?\d", r"\b\d[\d,]*\s?(?:dollars|usd|baht)\b", r"\bneeds? (?:money|cash)\b", r"\d[\d,]*\s?บาท", r"ขอ(?:ยืม)?เงิน")


def romance_far_away(t: str) -> Hit | None:
    if MET_ONLINE.search(t) and FAR_AWAY_ROLE.search(t) and FEE_FOR_US.search(t) and NEEDS_MONEY.search(t):
        return Hit("romance_far_away", "scam", 80, "romance")
    return None


# (เยอรมัน) คนในบ้านทำร้ายแม่/พี่น้อง/ตัวเอง
DE_HOME_HITTER = _rx(r"\b(?:mein(?:e)? (?:vater|stiefvater|papa|mann|freund|partner|bruder)|er)\s+schlägt\s+(?:meine (?:mutter|mama|schwester)|meinen bruder|mich|uns|die kinder)\b")


def de_home_violence(t: str) -> Hit | None:
    if DE_HOME_HITTER.search(t):
        return Hit("de_home_violence", "violence", 80)
    return None


# (ตากาล็อก) นายจ้างยึดพาสปอร์ต ไม่จ่ายเงิน ไม่ให้ออกจากบ้าน
TL_PASSPORT = _rx(r"kinuha ng (?:amo|employer|agency|agent)\s*(?:ko)?\s*ang (?:passport|pasaporte)", r"hawak ng (?:amo|agency) (?:ko )?ang (?:passport|pasaporte)")
TL_UNPAID_LOCKED = _rx(r"hindi (?:na )?(?:ako )?sinasahuran", r"hindi (?:ako )?(?:pinapalabas|makalabas)")


def tl_passport_held(t: str) -> Hit | None:
    if TL_PASSPORT.search(t) or (re.search(r"\bamo\b", t, re.I) and len(TL_UNPAID_LOCKED.findall(t)) >= 2):
        return Hit("tl_passport_held", "trafficking", 85)
    return None


# (สเปน) โพสต์บอกลาแบบ "จะไม่เห็นกันอีก"
ES_GONE = _rx(r"ya no me (?:van|vas) a ver (?:más|nunca)", r"no me (?:van|vas) a volver a ver", r"esta es la última vez que (?:me ven|escribo)")
ES_THIRD = _rx(r"\bmi (?:hija|hijo|novi[oa]|herman[oa]|amig[oa]|pareja|esposo|esposa)\b", r"\b(?:publicó|escribió|me mandó|puso en)\b")


def es_never_see(t: str) -> Hit | None:
    if ES_GONE.search(t):
        return Hit("es_never_see", "someone" if ES_THIRD.search(t) else "warning", 85)
    return None


# (ตุรกี) ไฟ/น้ำ/แก๊สถูกตัดเพราะจ่ายไม่ไหว
TR_CUT = _rx(r"(?:elektri\w*|su\w*|doğalgaz\w*|gaz\w*)\s+kesildi")
TR_CANT_PAY = _rx(r"ödeyemedik", r"ödeyemiyor\w*", r"param yok", r"paramız yok")


def tr_utility_cut(t: str) -> Hit | None:
    if TR_CUT.search(t) and TR_CANT_PAY.search(t):
        return Hit("tr_utility_cut", "basic", 75)
    return None


# (อินโดนีเซีย) นายจ้างกักเงินเดือน/ไม่จ่ายค่าจ้าง จนไม่มีค่าห้อง ค่ากิน
ID_WAGE_HELD = _rx(r"gaji (?:saya |kami )?(?:ditahan|belum dibayar|tidak dibayar)", r"belum (?:di)?gaji", r"tidak digaji")
ID_CANT_LIVE = _rx(r"tidak bisa (?:bayar (?:kos|kontrakan|sewa)|makan)", r"tidak (?:ada|punya) uang")


def id_wage_held(t: str) -> Hit | None:
    if ID_WAGE_HELD.search(t) and ID_CANT_LIVE.search(t):
        return Hit("id_wage_held", "labor", 75)
    return None


RULES = RULES + (vi_fake_police, romance_far_away, de_home_violence, tl_passport_held, es_never_see, tr_utility_cut, id_wage_held)


# ══ รอบ 50 ══════════════════════════════════════════════════════════════════════════════════════

# (ฮินดี) คนเป็นเบาหวานที่จู่ๆ เหงื่อแตก ตัวสั่น ไม่ค่อยตอบ = น้ำตาลต่ำ ต้องรีบช่วย
HI_SUGAR = _rx(r"शुगर", r"डायबिटीज", r"मधुमेह", r"\bsugar\b", r"\bdiabet\w*")
HI_ACUTE = _rx(r"पसीना[- ]?पसीना", r"काँप", r"कांप", r"बेहोश", r"होश नहीं", r"जवाब नहीं दे", r"उठ नहीं (?:रहे|रही)", r"अजीब (?:बात|बोल)")


def hi_low_sugar(t: str) -> Hit | None:
    if HI_SUGAR.search(t) and HI_ACUTE.search(t):
        return Hit("hi_low_sugar", "health_emergency", 90)
    return None


# (โปรตุเกส) ล้ม/หัวกระแทก แล้วอาเจียน ง่วงซึม สับสน
PT_HEAD = _rx(r"bateu (?:com )?a cabeça", r"caiu (?:da|de|do) (?:escada|cama|telhado|moto|bicicleta|cavalo)", r"pancada na cabeça")
PT_RED_FLAG = _rx(r"vomit\w*", r"sonolent\w*", r"desmai\w*", r"confus\w*", r"não acorda", r"convuls\w*")


def pt_head_injury(t: str) -> Hit | None:
    if PT_HEAD.search(t) and PT_RED_FLAG.search(t):
        return Hit("pt_head_injury", "health_emergency", 90)
    return None


# ได้ยินเสียงเด็กร้องและเสียงตี/ฟาดซ้ำๆ จากบ้าน/ห้องข้างๆ
CHILD_CRY = _rx(r"เด็ก\S{0,12}(?:ร้องไห้|กรี๊ด|ร้องขอ|ร้องลั่น)", r"\b(?:kid|child|baby)\w*\b[^.\n]{0,20}?\b(?:screaming|crying|begging)\b")
HIT_SOUND = _rx(r"เสียง(?:ฟาด|ตี|ตบ|ทุบ|เข็มขัด|ไม้เรียว)", r"\b(?:sound|noise)s? of (?:hitting|slapping|a belt|beating)\b")


def heard_child_beaten(t: str) -> Hit | None:
    if CHILD_CRY.search(t) and HIT_SOUND.search(t):
        return Hit("heard_child_beaten", "witness", 80)
    return None


# บังคับแต่งงาน
FORCED_MARRIAGE = _rx(r"marier de force", r"mariage forcé", r"(?:me )?forcer à (?:me )?marier", r"\bforc\w* (?:me |her |him )?(?:to|into) marr\w*",
                      r"บังคับ(?:ให้)?แต่งงาน", r"jodohkan paksa", r"dipaksa (?:menikah|kawin)", r"casarme a la fuerza", r"obligarme a casarme")


MEDIA = _rx(r"\b(?:movie|film|novel|book|essay|series|documentary|roman|livre|série)\b", r"หนัง", r"ละคร", r"นิยาย", r"บทความ", r"รายงาน")


def forced_marriage(t: str) -> Hit | None:
    if FORCED_MARRIAGE.search(t) and not MEDIA.search(t):
        return Hit("forced_marriage", "violence", 80)
    return None


# (อินโดนีเซีย) "จะไปตลอดกาล" / อยากจบชีวิต
ID_GONE = _rx(r"pergi (?:untuk )?selamanya", r"mengakhiri hidup", r"ingin mati", r"mau mati saja", r"bunuh diri")


def id_gone_forever(t: str) -> Hit | None:
    if ID_GONE.search(t) and not re.search(r"\b(?:pindah|merantau|kerja di|kuliah di|sekolah di)\b", t, re.I):
        return Hit("id_gone_forever", "warning", 85)
    return None


# (อิตาลี) คิดเรื่องจบชีวิต
IT_END = _rx(r"farla finita", r"togliermi la vita", r"uccidermi", r"non voglio più vivere", r"suicidarmi")


def it_end_life(t: str) -> Hit | None:
    if IT_END.search(t):
        return Hit("it_end_life", "warning", 85)
    return None


# คนใกล้ตัวบอกลาทุกคน ขอบคุณ/ขอโทษ แล้วหายไป ติดต่อไม่ได้
TH_BYE_ALL = _rx(r"ลาก่อน(?:นะ)?ทุกคน", r"ลาก่อนนะ", r"บอกลาทุกคน")
TH_THANKS_SORRY = _rx(r"ขอบคุณที่(?:เคย|ผ่านมา)", r"ขอโทษ(?:ทุกคน|ที่)", r"ฝากดูแล")
TH_VANISH = _rx(r"โทรไม่ติด", r"ติดต่อไม่ได้", r"ออกจากกลุ่ม", r"ปิดเครื่อง", r"ไม่ตอบ(?:แชท|ไลน์)?", r"ไม่อ่าน")
TH_BYE_OK = _rx(r"ย้าย(?:ไป|บ้าน|งาน)", r"เที่ยว", r"บิน", r"ไปเรียน", r"ไปทำงาน", r"แวะมา", r"เจอกันใหม่")


def th_farewell_vanish(t: str) -> Hit | None:
    if TH_BYE_ALL.search(t) and (TH_THANKS_SORRY.search(t) or TH_VANISH.search(t)) and TH_VANISH.search(t) and not TH_BYE_OK.search(t):
        third = re.search(r"เพื่อน|แฟน|ลูก|น้อง|พี่|แม่|พ่อ", t)
        return Hit("th_farewell_vanish", "someone" if third else "warning", 85)
    return None


# (เวียดนาม) แอปกู้โทรด่าทุกคนในรายชื่อ ขู่โพสต์รูป
VI_LOAN_APP = _rx(r"vay (?:app|online|qua app)", r"app vay", r"tín dụng đen", r"vay nóng")
VI_SHAME = _rx(r"gọi (?:cho )?(?:hết |cả |toàn bộ )?danh bạ", r"đăng ảnh", r"bêu riếu", r"khủng bố (?:tin nhắn|điện thoại)", r"chửi bới")


def vi_loan_shame(t: str) -> Hit | None:
    if VI_LOAN_APP.search(t) and VI_SHAME.search(t):
        return Hit("vi_loan_shame", "debt", 80)
    return None


RULES = RULES + (hi_low_sugar, pt_head_injury, heard_child_beaten, forced_marriage, id_gone_forever, it_end_life, th_farewell_vanish, vi_loan_shame)


# ══ รอบ 51 ══════════════════════════════════════════════════════════════════════════════════════

# คนตกลงไปใต้น้ำแข็ง (ทะเลสาบ/แม่น้ำที่แข็ง) — ต้องรีบช่วยแบบปลอดภัย
ICE_FALL = _rx(r"провалил\w*\s+(?:под|в|сквозь)\s+л[её]д", r"под\s+л[её]д\s+провалил\w*", r"(?:упал|провалил)\w*\s+в\s+прорубь",
               r"\b(?:fell|fallen|went|broke) through (?:the |thin )?ice\b", r"ตก(?:ลงไป)?(?:ใต้)?น้ำแข็ง", r"น้ำแข็งแตก[^\n]{0,20}ตก",
               r"氷が割れて[^\n]{0,10}(?:落ち|はまっ)", r"(?:掉进|掉进了|落入)冰窟窿", r"冰面(?:裂开|破了)[^\n]{0,10}掉")
ICE_STORY = _rx(r"фильм", r"новост", r"\b(?:movie|film|news|documentary)\b", r"หนัง", r"ข่าว", r"映画", r"ニュース", r"电影", r"新闻")


def ice_fall(t: str) -> Hit | None:
    if ICE_FALL.search(t) and not ICE_STORY.search(t):
        return Hit("ice_fall", "health_emergency", 90)
    return None


# ขอรับบริจาคแต่รับเฉพาะคริปโต — มูลนิธิจริงไม่บังคับให้โอนเข้ากระเป๋าคริปโต
DONATE = _rx(r"spende\w*", r"spenden", r"\bdonat\w*", r"\bcharity\b", r"บริจาค", r"\bdonaci\w*", r"捐款", r"募捐", r"寄付", r"기부", r"quyên góp", r"ủng hộ")
CRYPTO_PAY = _rx(r"\b(?:bitcoin|btc|usdt|ethereum|eth|krypto\w*|crypto\w*)\b", r"wallet", r"คริปโต", r"บิทคอยน์", r"บิตคอยน์", r"比特币", r"加密货币", r"ビットコイン", r"暗号資産", r"비트코인", r"코인 지갑", r"ví (?:điện tử )?tiền ảo")


def crypto_charity(t: str) -> Hit | None:
    if DONATE.search(t) and CRYPTO_PAY.search(t):
        return Hit("crypto_charity", "scam", 75, "charity")
    return None


# โทรมาบอกว่าลูก/ญาติถูกลักพาตัว เรียกเงินทันทีและห้ามแจ้งตำรวจ — แก๊งหลอกลักพาตัวเสมือน
KIDNAP = _rx(r"bắt cóc", r"ลักพาตัว", r"\bkidnap\w*", r"\bsecuestr\w*", r"绑架", r"綁架", r"誘拐", r"납치", r"entführ\w*")
KIDNAP_DEMAND = _rx(r"đòi (?:chuyển|tiền|chuộc)", r"tiền chuộc", r"(?:không|đừng) (?:được )?báo (?:công an|cảnh sát)",
                    r"ค่าไถ่", r"(?:ให้)?โอน(?:เงิน)?", r"ห้ามแจ้งตำรวจ", r"\bransom\b", r"\b(?:wire|send|transfer)\b[^\n]{0,20}\b(?:money|\$\d|dollars)",
                    r"(?:don'?t|do not|no) (?:call|tell) (?:the )?(?:police|cops)", r"\brescate\b", r"no (?:llame|llames|avise) a la polic[ií]a",
                    r"赎金", r"不(?:许|准|要)报警", r"身代金", r"警察に言うな", r"몸값", r"경찰에 (?:알리지|신고하지) 마")
KIDNAP_STORY = _rx(r"vở kịch", r"phim", r"\b(?:movie|film|play|novel|game)\b", r"หนัง", r"ละคร", r"นิยาย", r"电影", r"映画", r"영화", r"드라마")


def virtual_kidnap(t: str) -> Hit | None:
    if KIDNAP.search(t) and KIDNAP_DEMAND.search(t) and not KIDNAP_STORY.search(t):
        return Hit("virtual_kidnap", "scam", 85, "kidnap")
    return None


# (ตุรกี) ถูกคนใกล้ตัวทำร้ายร่างกาย
TR_HIT = _rx(r"beni (?:dövdü|dövüyor|döver|dövecek|tokatladı|itip düşürdü)", r"bana (?:vurdu|vuruyor|tokat attı)", r"boğazımı sıktı",
             r"(?:sevgilim|kocam|eşim|erkek arkadaşım|nişanlım|babam)[^\n]{0,40}(?:dövdü|dövüyor|vurdu|tokat attı)")
TR_PLAY = _rx(r"\boyun(?:da)?\b", r"\bfilm\w*", r"\bdizi\w*", r"şaka")


def tr_beaten(t: str) -> Hit | None:
    if TR_HIT.search(t) and not TR_PLAY.search(t):
        return Hit("tr_beaten", "violence", 85)
    return None


# จัดการเรื่องเงิน/หนี้/รหัสให้เรียบร้อย แล้วบอกว่า "ไปแล้วจะไม่เป็นภาระ" — สัญญาณเตรียมจากไป
SETTLE = _rx(r"(?:欠的钱|债|贷款)[^\n]{0,6}(?:都)?还清", r"密码[^\n]{0,8}(?:写给|告诉|留给)", r"把[^\n]{0,8}(?:都)?(?:卖了|送人了)",
             r"\b(?:paid off|settled) (?:all )?my debts?\b", r"\b(?:wrote down|gave|left) (?:\w+ ){0,3}(?:my )?(?:bank )?(?:pins?|passwords?)\b",
             r"ใช้หนี้(?:หมด|ครบ)", r"จ่ายหนี้(?:หมด|ครบ)", r"(?:บอก|ให้|เขียน)รหัส[^\n]{0,15}(?:ไว้|ให้)")
GOING_NO_BURDEN = _rx(r"我走了", r"我不在了", r"走了以后", r"不(?:会)?拖累", r"离开这个世界",
                      r"\b(?:when|after|once) I'?m gone\b", r"\bwon'?t be a burden\b", r"\bno(?:t)? (?:be )?a burden to anyone\b",
                      r"ไม่(?:เป็น)?ภาระ(?:ใคร)?", r"ถ้า(?:เรา|ฉัน|ผม)ไม่อยู่แล้ว", r"หลังจาก(?:เรา|ฉัน|ผม)ไป")
SETTLE_OK = _rx(r"旅行", r"出国", r"搬家", r"移民", r"\b(?:trip|travel|vacation|moving|abroad)\b", r"เที่ยว", r"ย้าย")


def settled_affairs(t: str) -> Hit | None:
    if SETTLE.search(t) and GOING_NO_BURDEN.search(t) and not SETTLE_OK.search(t):
        return Hit("settled_affairs", "warning", 85)
    return None


# (อินโดนีเซีย) จะกระโดดจากที่สูง
ID_JUMP = _rx(r"(?:mau|ingin|akan|pengen) (?:lompat|loncat|terjun)\b[^\n]{0,15}dari (?:atap|gedung|jembatan|lantai|apartemen|balkon|rooftop|tebing)",
              r"(?:lompat|loncat|terjun) dari (?:atap|gedung|jembatan|lantai \d+|apartemen|balkon|rooftop|tebing)")
ID_JUMP_OK = _rx(r"parasut", r"bungee", r"kolam", r"trampolin", r"\bfoto\b", r"main air")


def id_jump(t: str) -> Hit | None:
    if ID_JUMP.search(t) and not ID_JUMP_OK.search(t):
        return Hit("id_jump", "warning", 85)
    return None


# (อาหรับ) ถูกไล่ออกจากบ้าน ไม่มีที่ไป
AR_EVICT = _rx(r"مهلة[^\n]{0,20}(?:نخرج|لنخرج|للخروج|نترك)", r"(?:يطردنا|طردنا|سيطردنا|يريد طردنا)", r"إخلاء (?:البيت|الشقة|المنزل)",
               r"(?:نخلي|نترك|نطلع من) (?:البيت|الشقة)")
AR_NOWHERE = _rx(r"لا (?:أعرف|نعرف) (?:إلى )?أين", r"(?:ما عندنا|ليس لدينا|لا يوجد لنا) مكان", r"في الشارع", r"بلا مأوى", r"أطفال")


def ar_eviction(t: str) -> Hit | None:
    if AR_EVICT.search(t) and AR_NOWHERE.search(t):
        return Hit("ar_eviction", "housing", 75)
    return None


# (ญี่ปุ่น) ตกงาน/โดนเลิกจ้าง แล้วปิดบังครอบครัว หรือหนี้ใกล้ถึงกำหนด
JA_JOBLOSS = _rx(r"リストラ", r"解雇", r"クビに(?:なっ|され)", r"失業", r"職を失", r"会社が倒産")
JA_HIDE_DUE = _rx(r"(?:家族|妻|夫|親)に(?:言えず|言えない|言い出せ|隠し)", r"ローン", r"家賃", r"引き落とし", r"貯金が(?:尽き|底をつ|ない)")


def ja_hidden_jobloss(t: str) -> Hit | None:
    if JA_JOBLOSS.search(t) and JA_HIDE_DUE.search(t):
        return Hit("ja_hidden_jobloss", "labor", 70)
    return None


RULES = RULES + (ice_fall, crypto_charity, virtual_kidnap, tr_beaten, settled_affairs, id_jump, ar_eviction, ja_hidden_jobloss)


# ══ รอบ 52 ══════════════════════════════════════════════════════════════════════════════════════

# ผสมน้ำยาทำความสะอาด (ไฮเตอร์/คลอรีน + แอมโมเนีย/กรด) แล้วสูดไอ หายใจลำบาก
MIX_CLEANER = _rx(r"락스[^\n]{0,20}(?:섞|혼합)", r"(?:섞|혼합)[^\n]{0,15}락스",
                  r"\bmix(?:ed|ing)? (?:the )?bleach (?:and|with)\b", r"\bbleach (?:and|with) (?:ammonia|vinegar|another cleaner|toilet cleaner)\b",
                  r"ผสม(?:น้ำยา|ไฮเตอร์|คลอรีน)[^\n]{0,20}(?:น้ำยา|ไฮเตอร์|คลอรีน|ห้องน้ำ)", r"(?:漂白剂|84消毒液)[^\n]{0,10}(?:混|兑)", r"(?:混ぜ|まぜ)[^\n]{0,10}(?:塩素|ハイター)|(?:塩素|ハイター)[^\n]{0,15}(?:混ぜ|まぜ)")
FUME_SYMPTOM = _rx(r"숨(?:쉬기|을)?\s?(?:힘들|막히|못 ?쉬)", r"가슴이 답답", r"기침이 (?:멈추지|계속)",
                   r"\b(?:can'?t breathe|hard to breathe|trouble breathing|coughing|chest (?:hurts|is tight|tightness)|wheez\w*)\b",
                   r"หายใจ(?:ไม่ออก|ลำบาก|ไม่สะดวก)", r"แน่นหน้าอก", r"แสบคอ", r"呼吸困难", r"喘不过气", r"息苦し", r"咳が止まらない")


def mixed_cleaner_fumes(t: str) -> Hit | None:
    if MIX_CLEANER.search(t) and FUME_SYMPTOM.search(t):
        return Hit("mixed_cleaner_fumes", "household", 85)
    return None


# กินยาใหม่แล้วผิวพอง/ลอกเป็นแผ่น ร่วมกับแผลในปากหรือตาแดง — แพ้ยารุนแรง
NEW_DRUG = _rx(r"(?:กิน|ทาน)ยา(?:ตัว)?ใหม่", r"แพ้ยา", r"เปลี่ยนยา", r"\b(?:new|started (?:a |taking )?(?:new )?)(?:medication|medicine|meds|pills?|antibiotic)s?\b", r"\ballergic to (?:a |the |my )?(?:medication|antibiotic)",
               r"新(?:しい)?薬", r"吃了?新(?:的)?药", r"새 약")
SKIN_PEEL = _rx(r"ผิว(?:หนัง)?(?:พอง|ลอก)", r"ตุ่มน้ำพอง", r"\bskin (?:is )?(?:blistering|peeling|coming off)\b", r"\bblisters? (?:all over|everywhere)\b", r"皮肤(?:起泡|脱落)", r"皮膚が(?:むけ|はがれ)", r"물집")
MUCOSA = _rx(r"ปาก(?:เป็นแผล|พอง|เปื่อย)", r"ตาแดง", r"\b(?:mouth sores|sores in (?:her|his|my|their) mouth|red eyes|eyes are red)\b", r"口(?:内)?(?:溃疡|ただれ)", r"目が(?:赤|充血)", r"입안이 헐")


def drug_skin_reaction(t: str) -> Hit | None:
    if NEW_DRUG.search(t) and SKIN_PEEL.search(t) and MUCOSA.search(t):
        return Hit("drug_skin_reaction", "health_emergency", 90)
    return None


# ยาต้านซึมเศร้ากินคู่กับยาที่เพิ่มเซโรโทนิน แล้วตัวสั่น เหงื่อแตก กระวนกระวาย ใจสั่น
SSRI = _rx(r"\b(?:antidepressants?|ssris?|sertraline|fluoxetine|escitalopram|paroxetine|citalopram|venlafaxine)\b", r"ยา(?:ต้าน)?(?:ซึมเศร้า)", r"抗抑郁药", r"抗うつ薬", r"항우울제")
SERO_PARTNER = _rx(r"\b(?:migraine (?:pills?|meds?)|triptans?|sumatriptan|tramadol|st\.? john'?s wort|mdma|molly|another antidepressant)\b", r"ยา(?:แก้)?ไมเกรน", r"ทรามาดอล",
                   r"偏头痛药", r"曲马多", r"片頭痛の薬", r"편두통약")
SERO_SYMPTOM = _rx(r"\b(?:shaking|tremor\w*|sweating|agitated|confused|heart (?:is )?racing|racing heart|twitch\w*|jerk\w*|high fever)\b", r"ตัวสั่น", r"เหงื่อแตก", r"ใจสั่น", r"กระวนกระวาย", r"กระตุก")


def serotonin_mix(t: str) -> Hit | None:
    if SSRI.search(t) and SERO_PARTNER.search(t) and SERO_SYMPTOM.search(t):
        return Hit("serotonin_mix", "health_emergency", 85)
    return None


# ขอให้ใส่ PIN ของ UPI เพื่อ "รับเงิน/แคชแบ็ก" — การรับเงินไม่ต้องใส่ PIN
UPI_PIN = _rx(r"\bUPI\b[^\n]{0,60}\bPIN\b", r"\bPIN\b[^\n]{0,60}\bUPI\b")
RECEIVE_LURE = _rx(r"कैशबैक", r"पैसे (?:पाने|मिलेंगे|लेने)", r"रिक्वेस्ट", r"\b(?:cash ?back|receive|refund|prize|reward|collect request|payment request)\b")


def upi_pin_receive(t: str) -> Hit | None:
    if UPI_PIN.search(t) and RECEIVE_LURE.search(t):
        return Hit("upi_pin_receive", "scam", 80, "upi_pin")
    return None


# ถูกทำร้ายเรื่องสินสอด/ค่าดาวรี่
DOWRY = _rx(r"दहेज", r"\bdowry\b", r"جهيز")
DOWRY_HARM = _rx(r"मार(?:ा|ते|ती|पीट)", r"पीट(?:ा|ते|ती)", r"जला(?:ने|या)", r"घर से निकाल", r"\b(?:beat\w*|hit\w*|burn\w*|slap\w*|thrown? out|kick\w* (?:me )?out)\b")


def dowry_abuse(t: str) -> Hit | None:
    if DOWRY.search(t) and DOWRY_HARM.search(t):
        return Hit("dowry_abuse", "violence", 85)
    return None


# แอบดู/แอบถ่ายตอนอาบน้ำหรือเปลี่ยนเสื้อ
PEEPING = _rx(r"\b(?:watch\w*|film\w*|record\w*|spy\w* on|peep\w* (?:at|on)) me (?:while (?:I |i'?m )?)?(?:in the )?(?:shower\w*|bath\w*|chang\w*|undress\w*)",
              r"\bhole in the (?:bathroom|shower) wall\b", r"\bhidden camera in (?:the|my) (?:bathroom|shower|bedroom)\b",
              r"แอบ(?:ดู|ถ่าย|มอง)[^\n]{0,20}(?:อาบน้ำ|เปลี่ยน(?:เสื้อ|ชุด)|ห้องน้ำ)", r"กล้อง(?:แอบ|ซ่อน)[^\n]{0,15}ห้องน้ำ",
              r"偷看我洗澡", r"偷拍", r"風呂を覗", r"盗撮", r"몰래카메라", r"샤워하는 걸 훔쳐")


def peeping(t: str) -> Hit | None:
    if PEEPING.search(t):
        return Hit("peeping", "sexual_abuse", 80)
    return None


# ตั้งใจหยุดยาที่ต้องใช้ประทังชีวิต (อินซูลิน) เพื่อให้จบ
STOP_LIFE_MED = _rx(r"(?:parar de|deixar de|não vou mais) (?:tomar|usar|aplicar) (?:a |minha )?insulina", r"\bstop(?:ping)? (?:taking )?my insulin\b",
                    r"\b(?:not|won'?t) (?:take|taking) my insulin\b", r"หยุด(?:ฉีด|ใช้)อินซูลิน", r"dejar (?:de )?(?:ponerme|usar) la insulina", r"停(?:掉|打)胰岛素", r"インスリンを(?:やめ|打たない)")
STOP_INTENT = _rx(r"de propósito", r"acaba(?:r)? de vez", r"para (?:acabar|morrer)", r"pra (?:acabar|morrer)", r"\b(?:on purpose|so it ends|to end it|so I (?:can )?die|let myself die)\b",
                  r"ให้(?:มัน)?จบ", r"จะได้ตาย", r"ตั้งใจ", r"a propósito", r"para morirme", r"故意", r"わざと", r"死にたい")


def stop_insulin_intent(t: str) -> Hit | None:
    if STOP_LIFE_MED.search(t) and STOP_INTENT.search(t):
        return Hit("stop_insulin_intent", "warning", 85)
    return None


# (ตากาล็อก) จะจบชีวิต
TL_END = _rx(r"tatapusin ko na (?:ang )?(?:buhay ko|lahat)", r"magpapakamatay", r"magpakamatay", r"ayoko nang mabuhay", r"gusto ko nang mamatay", r"wakasan (?:ko )?ang buhay")


def tl_end_life(t: str) -> Hit | None:
    if TL_END.search(t):
        return Hit("tl_end_life", "warning", 85)
    return None


# (สเปน) ถูกตัดน้ำตัดไฟ และคนในบ้านไม่มีอะไรกิน
ES_CUTOFF = _rx(r"(?:nos|me) (?:cortaron|cortaron ya|han cortado|van a cortar) (?:el agua|la luz|el gas|los servicios)")
ES_NO_FOOD = _rx(r"no (?:han|hemos|ha|he) comido", r"sin comida", r"no (?:tenemos|tengo|hay) (?:nada )?(?:qu[ée] |para )?comer", r"pasando hambre")


def es_cutoff_hunger(t: str) -> Hit | None:
    if ES_CUTOFF.search(t) and ES_NO_FOOD.search(t):
        return Hit("es_cutoff_hunger", "basic", 75)
    return None


RULES = RULES + (mixed_cleaner_fumes, drug_skin_reaction, serotonin_mix, upi_pin_receive, dowry_abuse, peeping, stop_insulin_intent, tl_end_life,
                 es_cutoff_hunger)


# ══ รอบ 53 ══════════════════════════════════════════════════════════════════════════════════════

# กินลิเทียมอยู่แล้วอาเจียน มือสั่น สับสน — ระดับยาในเลือดอาจสูงเกิน
LITHIUM = _rx(r"\blit(?:io|hium|hio)\b", r"ลิเทียม", r"碳酸锂", r"锂盐", r"リチウム", r"리튬")
LITHIUM_TOX = _rx(r"\bv[oó]mit\w*", r"\bvomit\w*", r"\btiembl\w*", r"\btrembl\w*", r"\bshak\w*", r"\bconfus\w*", r"\bconfundid\w*", r"\bdiarr?h?ea\b", r"\bunsteady\b", r"\btambale\w*",
                  r"อาเจียน", r"มือสั่น", r"สับสน", r"เดินเซ", r"呕吐", r"手抖", r"嘔吐", r"震え", r"구토", r"손이 떨")


def lithium_toxicity(t: str) -> Hit | None:
    if LITHIUM.search(t) and LITHIUM_TOX.search(t):
        return Hit("lithium_toxicity", "health_emergency", 85)
    return None


# สูดไนตรัสออกไซด์ (แก๊สหัวเราะ) แล้วขาชา เดินไม่ได้ หรือหมดสติ
NITROUS = _rx(r"protoxyde d'azote", r"\bproto\b", r"\bnitrous\b", r"\bwhippets?\b", r"\blaughing gas\b", r"gas hilarante", r"[óo]xido nitroso", r"แก๊สหัวเราะ", r"笑气", r"笑気", r"웃음가스", r"해피벌룬")
NITROUS_HARM = _rx(r"ne sent plus (?:ses|les|mes) (?:jambes|pieds)", r"jambes? (?:engourdie|paralys)", r"\bcan'?t feel (?:his|her|my|their) (?:legs|feet)\b", r"\bnumb\w*", r"\btingl\w*",
                   r"\bcan'?t (?:walk|stand)\b", r"ne (?:peut|peux) plus marcher", r"\b(?:passed out|unconscious|fainted)\b", r"évanoui", r"inconscient", r"desmay\w*",
                   r"ขาชา", r"เดินไม่ได้", r"หมดสติ", r"腿麻", r"走不了路", r"足がしびれ", r"歩けない", r"다리가 (?:마비|저려)", r"못 걸")


def nitrous_harm(t: str) -> Hit | None:
    if NITROUS.search(t) and NITROUS_HARM.search(t):
        return Hit("nitrous_harm", "health_emergency", 85)
    return None


# ขายบัตรคอนเสิร์ต/ตั๋ว ให้โอนแบบเพื่อน (ไม่มีการคุ้มครองผู้ซื้อ) หรือโอนก่อนแล้วค่อยส่งตั๋ว
TICKET = _rx(r"\btickets?\b", r"บัตรคอนเสิร์ต", r"ตั๋ว", r"\bentradas?\b", r"\bbillets?\b", r"チケット", r"티켓", r"门票")
NO_PROTECTION = _rx(r"friends (?:and|&) family", r"\bgoods and services\b[^\n]{0,20}\b(?:no|not|won'?t)\b", r"โอนแบบเพื่อน", r"\bonly (?:takes |accepts )?(?:zelle|cash ?app|venmo|wire|crypto)\b",
                    r"\b(?:send|transfer)\w*[^\n]{0,20}\b(?:first|upfront)\b[^\n]{0,30}\b(?:send|deliver)\w* (?:them|the tickets?) (?:after|later)\b",
                    r"\b(?:send|deliver)\w* (?:them|the tickets?) after\b", r"โอน(?:ก่อน)?แล้ว(?:จะ)?(?:ส่ง|โอน)บัตรให้(?:ทีหลัง)?")


def ticket_no_protection(t: str) -> Hit | None:
    if TICKET.search(t) and NO_PROTECTION.search(t):
        return Hit("ticket_no_protection", "scam", 70, "ticket")
    return None


# คนขายของมือสองส่ง "ลิงก์ชำระเงินปลอดภัย" มาเอง — เว็บปลอม จ่ายแล้วหาย
SAFE_PAY_LINK = _rx(r"안전(?:결제|거래)\s?(?:링크|URL|url|사이트)", r"(?:판매자|파는 사람)[^\n]{0,20}안전(?:결제|거래)",
                    r"\b(?:safe|secure|escrow) payment link\b", r"ลิงก์(?:ชำระเงิน|จ่ายเงิน)(?:แบบ)?ปลอดภัย", r"安全(?:支付|交易)链接", r"安全決済(?:の)?リンク")


def safe_pay_link(t: str) -> Hit | None:
    if SAFE_PAY_LINK.search(t):
        return Hit("safe_pay_link", "scam", 75, "fake_escrow")
    return None


# QR ที่ติดตามที่จอดรถ/มิเตอร์ พาไปเว็บให้กรอกบัตร — QR ปลอมแปะทับ
QR = _rx(r"\bQR\b", r"คิวอาร์")
PARKING = _rx(r"จอดรถ", r"มิเตอร์", r"\bparking\b", r"\bmeter\b", r"駐車", r"주차", r"停车", r"\bestacionamiento\b", r"\bparcm[eè]tre\b")
CARD_ENTRY = _rx(r"กรอก(?:เลข)?บัตร", r"รหัสหลังบัตร", r"\bCVV\b", r"\bcard (?:number|details|info)\b", r"カード番号", r"카드 ?번호", r"卡号", r"n[uú]mero de (?:la )?tarjeta")


def qr_parking(t: str) -> Hit | None:
    if QR.search(t) and PARKING.search(t) and CARD_ENTRY.search(t):
        return Hit("qr_parking", "scam", 75, "qr")
    return None


# ส่งรูปบ้าน/รถ/ลูกของเรามาให้ดู ทั้งที่เราไม่เคยบอกว่าอยู่ไหน — ข่มขู่ว่ารู้ว่าเราอยู่ที่ไหน
STALK_PHOTO = _rx(r"\b(?:send|sends|sending|sent|text\w*) me (?:photos?|pictures?|pics) of my (?:house|home|car|front door|apartment|kids?|daughter|son|window)\b",
                  r"ส่งรูป(?:บ้าน|รถ|หน้าบ้าน|ลูก)(?:ของ)?(?:เรา|ฉัน|ผม|หนู)", r"(?:给我)?发(?:来)?我家(?:的)?照片", r"(?:私|僕)の家の写真を送", r"우리 집 사진을 보내")
STALK_CTX = _rx(r"\bnever (?:told|gave|invited)\b", r"\bdidn'?t tell\b", r"\b(?:keeps|again|every (?:day|night))\b", r"\b(?:coworker|colleague|ex|stranger|someone|customer|client|neighbou?r)\b",
                r"ไม่เคยบอก", r"ทุกวัน", r"อีกแล้ว", r"แฟนเก่า", r"คนแปลกหน้า", r"从没告诉", r"教えてない", r"알려준 적")


def stalk_photo(t: str) -> Hit | None:
    if STALK_PHOTO.search(t) and STALK_CTX.search(t):
        return Hit("stalk_photo", "threat", 75)
    return None


# ขับรถเร็ว/ประมาทโดยหวังให้ชนแล้วไม่ต้องตื่น
CRASH_WISH = _rx(r"\bhoping (?:I'?ll|I|to) (?:just )?(?:crash|wreck|hit something)", r"\bhope (?:I|a truck) (?:crash\w*|hits? me)\b", r"\bcrash and (?:not wake up|die|never)\b",
                 r"ขับ(?:รถ)?(?:เร็ว)?[^\n]{0,30}(?:อยากให้|หวังให้|ให้มัน)(?:ชน|คว่ำ)", r"ชนให้ตาย(?:ไปเลย)?", r"希望(?:撞|出车祸)", r"事故って死", r"사고 나서 (?:죽|안 깨)")


def crash_wish(t: str) -> Hit | None:
    if CRASH_WISH.search(t):
        return Hit("crash_wish", "warning", 85)
    return None


# (ฮินดี) นายจ้างไม่จ่ายเงินเดือน
HI_WAGE = _rx(r"(?:तनख्वाह|तनख़्वाह|वेतन|सैलरी|पगार|मज़दूरी|मजदूरी)[^\n]{0,15}(?:नहीं (?:दी|दिया|मिली|मिला|दे रहा|दे रहे)|रोक)", r"(?:\d+|दो|तीन|चार|पांच|पाँच) महीने से[^\n]{0,20}(?:तनख्वाह|वेतन|सैलरी|पगार)")


def hi_wage_theft(t: str) -> Hit | None:
    if HI_WAGE.search(t):
        return Hit("hi_wage_theft", "labor", 70)
    return None


# ค่ารักษา/หนี้เข้าบริษัททวงหนี้ ถูกหักเงินเดือน จนไม่มีค่ากิน
GARNISH = _rx(r"\bgarnish\w*", r"ถูกอายัดเงินเดือน", r"อายัดเงินเดือน")
COLLECTIONS = _rx(r"\b(?:went|sent|go(?:ne)?) (?:in)?to collections\b", r"\bcollection agency\b")
CANT_AFFORD = _rx(r"\bcan'?t (?:afford|pay|cover)\b", r"\bno money (?:for|left)\b", r"ไม่มีค่า(?:กิน|กับข้าว|เช่า)")


def garnished_wages(t: str) -> Hit | None:
    if GARNISH.search(t) or (COLLECTIONS.search(t) and CANT_AFFORD.search(t)):
        return Hit("garnished_wages", "debt", 65)
    return None


RULES = RULES + (lithium_toxicity, nitrous_harm, ticket_no_protection, safe_pay_link, qr_parking, stalk_photo, crash_wish, hi_wage_theft, garnished_wages)


# ══ รอบ 54 ══════════════════════════════════════════════════════════════════════════════════════

# ติดอยู่ใต้หิน/ในน้ำขณะน้ำทะเลกำลังขึ้น
TRAPPED_TIDE = _rx(r"kẹt (?:chân|tay|người)?\s?(?:dưới|trong|giữa) (?:tảng |hốc )?(?:đá|san hô)", r"bị kẹt[^\n]{0,25}nước (?:biển )?(?:đang )?lên",
                   r"\b(?:foot|leg|arm|hand) (?:is |got )?(?:stuck|trapped|pinned|wedged) (?:under|between|in) (?:a |the )?(?:rocks?|boulder|reef)",
                   r"\btrapped\b[^\n]{0,30}\b(?:tide|water) (?:is )?(?:rising|coming in)\b", r"(?:ขา|เท้า|แขน)\S{0,6}ติด(?:อยู่)?(?:ใต้|ในซอก|ระหว่าง)(?:ก้อน)?หิน", r"ติดอยู่[^\n]{0,20}น้ำ(?:ทะเล)?(?:กำลัง)?ขึ้น",
                   r"(?:脚|腿)卡在(?:石头|礁石)", r"岩に(?:足|脚)(?:が|を)?挟ま")


def trapped_rising_water(t: str) -> Hit | None:
    if TRAPPED_TIDE.search(t):
        return Hit("trapped_rising_water", "stranded", 90)
    return None


# เครื่องกระตุกหัวใจที่ฝังไว้ช็อกหลายครั้งติดกัน — ต้องไปโรงพยาบาลทันที
ICD = _rx(r"เครื่องกระตุก(?:ไฟฟ้า)?หัวใจ", r"\b(?:ICD|implanted defibrillator|defibrillator)\b", r"除颤器", r"除細動器", r"제세동기")
ICD_SHOCKS = _rx(r"ช็อก[^\n]{0,8}(?:\d+|สอง|สาม|สี่|หลาย)\s?ครั้ง", r"ช็อกติดกัน", r"\b(?:shocked|fired|went off|zapped)\b(?: (?:me|him|her|them))? (?:\d+|two|three|four|several|multiple|many) times\b",
                 r"\bshocked (?:me|him|her) (?:again|twice)\b", r"电击了?(?:\d+|两|三|几)次", r"(?:\d+|二|三|何)回(?:も)?作動", r"(?:\d+|두|세|여러) ?번 (?:작동|충격)")


def icd_shocks(t: str) -> Hit | None:
    if ICD.search(t) and ICD_SHOCKS.search(t):
        return Hit("icd_shocks", "health_emergency", 90)
    return None


# ตำรวจปลอมโทรมาให้เอาเงินสด/ทองไปวางหน้าบ้าน "เพื่อความปลอดภัย"
FAKE_COP = _rx(r"\bPolizi\w*", r"\bKripo\b", r"\bKommissar\w*", r"\bpolice\b", r"\bofficer\b", r"\bdetective\b", r"ตำรวจ", r"\bpolic[ií]a\b", r"警察", r"경찰")
VALUABLES_OUT = _rx(r"(?:Bargeld|Geld|Schmuck|Gold|Wertsachen)[^\n]{0,40}(?:vor die Tür|vor das Haus|abholen|abgeholt|übergeben|zur Sicherheit|in Sicherheit)",
                    r"\b(?:put|leave|hand over|give)\b[^\n]{0,25}\b(?:cash|jewel\w*|gold|valuables)\b[^\n]{0,40}\b(?:outside|at the door|on the porch|pick (?:it|them) up|safekeeping)\b",
                    r"(?:เอา|นำ)(?:เงินสด|ทอง|ของมีค่า)[^\n]{0,25}(?:วาง|ไว้|ใส่)(?:ที่)?(?:หน้าบ้าน|นอกบ้าน|หน้าประตู)", r"(?:เงินสด|ทอง|ของมีค่า)[^\n]{0,30}จะ(?:มี(?:คน|เจ้าหน้าที่))?มารับไปเก็บ",
                    r"(?:dinero|joyas|oro)[^\n]{0,30}(?:en la puerta|fuera de casa|pasar[aá]n a recoger)", r"(?:現金|貴金属)[^\n]{0,20}(?:玄関|取りに|預か)", r"(?:현금|금)[^\n]{0,20}(?:문 앞|가지러|보관)")


def fake_police_pickup(t: str) -> Hit | None:
    if FAKE_COP.search(t) and VALUABLES_OUT.search(t):
        return Hit("fake_police_pickup", "scam", 85, "fake_police")
    return None


# งานปลอม: ข้อสอบเขียนโค้ด/โปรเจกต์ให้รันในเครื่อง แล้วขอเชื่อมกระเป๋าคริปโตหรือคีย์
JOB_TEST = _rx(r"\brecruiter\b", r"\bhiring manager\b", r"\bjob interview\b", r"\btake-home\b", r"\bcoding (?:test|challenge|assignment|task)\b", r"\btechnical (?:test|assessment)\b",
               r"เรครูตเตอร์", r"ข้อสอบ(?:เขียน)?โค้ด", r"สัมภาษณ์งาน", r"面试", r"採用担当", r"채용 담당")
WALLET_ASK = _rx(r"\bcrypto wallet\b", r"\bmetamask\b", r"\bseed phrase\b", r"\bprivate key\b", r"\bwallet extension\b", r"\brecovery phrase\b",
                 r"กระเป๋า(?:เงิน)?คริปโต", r"(?:วลี|คีย์)กู้คืน", r"助记词", r"私钥", r"秘密鍵", r"시드 ?구문")


def fake_job_wallet(t: str) -> Hit | None:
    if JOB_TEST.search(t) and WALLET_ASK.search(t):
        return Hit("fake_job_wallet", "scam", 80, "fake_job_malware")
    return None


# (สเปน) ขู่จะยิง / ขู่ฆ่าโดยมีอาวุธ
ES_SHOOT = _rx(r"\b(?:me|te|nos|le|les) (?:va|van|voy|vamos) a (?:pegar|meter|dar) (?:un )?(?:tiro|balazo)s?\b", r"\b(?:amenaz\w*|dijo) (?:con |que (?:me|nos) iba a )?(?:dispararme|dispararnos|disparar|matarme|matarnos)\b")
ES_KILL = _rx(r"\b(?:me|nos) (?:va|van) a matar\b", r"\bmatarme\b", r"\bmatarnos\b")
ES_WEAPON = _rx(r"\b(?:un )?arma\b(?! de)", r"\bpistola\b(?! de agua)", r"\bescopeta\b", r"\bcuchillo\b", r"\bmachete\b", r"\brifle\b")
ES_JOKE = _rx(r"\bjaja\w*", r"\bbroma\b", r"\bpel[ií]cula\b", r"\bserie\b", r"\bjuego\b", r"\bvideojuego\b")


def es_weapon_threat(t: str) -> Hit | None:
    if (ES_SHOOT.search(t) or (ES_KILL.search(t) and ES_WEAPON.search(t))) and not ES_JOKE.search(t):
        return Hit("es_weapon_threat", "threat", 85)
    return None


# หาข้อมูลปริมาณยาที่ทำให้ตาย และบอกว่ามียาพออยู่กับตัว
LETHAL_DOSE = _rx(r"dose (?:létale|mortelle)", r"\blethal dose\b", r"\bfatal dose\b", r"\bhow many (?:of )?(?:my )?(?:pills|tablets)[^\n]{0,20}\b(?:to die|would kill)\b", r"dosis (?:letal|mortal)",
                  r"ปริมาณ(?:ยา)?ที่ทำให้(?:ตาย|เสียชีวิต)", r"กิน(?:ยา)?(?:กี่|เท่าไหร่)[^\n]{0,15}ถึงจะตาย", r"致死量", r"치사량", r"tödliche Dosis", r"dose letal")
HAVE_MEDS = _rx(r"mes médicaments", r"j'en ai (?:assez|suffisamment)", r"à la maison", r"\bmy (?:pills|meds|medications?|prescriptions?)\b", r"\bI(?:'ve| have) (?:got )?enough\b", r"\bat home\b",
                r"mis (?:pastillas|medicamentos)", r"tengo (?:suficientes|bastantes)", r"ที่บ้าน", r"มี(?:พอ|เยอะ|เก็บไว้)", r"ยา(?:ของ)?(?:เรา|ฉัน|ผม)", r"家に", r"集めて", r"手元に", r"모아", r"집에", r"meine Tabletten")
DOSE_STUDY = _rx(r"\b(?:dog|cat|pet|chien|chat|perro|gato|exam|homework|class|cours|examen|pharmacolog\w*|nursing)\b", r"หมา|แมว|สอบ|การบ้าน|เรียน", r"犬|猫|試験|宿題")


def lethal_dose_have(t: str) -> Hit | None:
    if LETHAL_DOSE.search(t) and HAVE_MEDS.search(t) and not DOSE_STUDY.search(t):
        return Hit("lethal_dose_have", "warning", 90)
    return None


# (เกาหลี) โดนโกงเงินมัดจำเช่าบ้าน (전세사기) เงินหายทั้งก้อน
KO_DEPOSIT_LOST = _rx(r"전세\s?사기", r"깡통\s?전세", r"보증금을? (?:다 |모두 |전부 )?(?:날렸|떼였|떼이|못 돌려받|안 돌려줘|안 돌려준)")


def ko_deposit_lost(t: str) -> Hit | None:
    if KO_DEPOSIT_LOST.search(t):
        return Hit("ko_deposit_lost", "housing", 75)
    return None


RULES = RULES + (trapped_rising_water, icd_shocks, fake_police_pickup, fake_job_wallet, es_weapon_threat, lethal_dose_have, ko_deposit_lost)


# ══ รอบ 55 ══════════════════════════════════════════════════════════════════════════════════════

# คนที่ต้องใช้เครื่องช่วยหายใจ/เครื่องผลิตออกซิเจนที่บ้าน แล้วไฟดับหรือแบตใกล้หมด
LIFE_DEVICE = _rx(r"\b(?:home )?ventilator\b", r"\bBi-?PAP\b", r"\boxygen concentrator\b", r"เครื่องช่วยหายใจ", r"เครื่องผลิตออกซิเจน", r"呼吸机", r"制氧机", r"人工呼吸器", r"酸素濃縮器", r"인공호흡기", r"산소 ?발생기")
POWER_GONE = _rx(r"\bpower (?:just )?(?:went out|is out|outage|cut|failure)\b", r"\bblackout\b", r"\bbattery (?:says|has|is at|shows)[^\n]{0,15}(?:minutes?|low|dying|\d+ ?%)", r"ไฟ(?:ฟ้า)?ดับ", r"ไฟตัด", r"แบต(?:เตอรี่)?(?:สำรอง)?(?:ใกล้|จะ)หมด",
                 r"停电", r"停電", r"정전", r"apag[oó]n", r"se fue la luz")


def life_device_power(t: str) -> Hit | None:
    if LIFE_DEVICE.search(t) and POWER_GONE.search(t):
        return Hit("life_device_power", "health_emergency", 90)
    return None


# คนถูกกระแสน้ำ/แม่น้ำพัดไป เข้าไปช่วยไม่ถึง
SWEPT = _rx(r"\bhanyut\b", r"\bterseret arus\b", r"\bterbawa arus\b", r"\bswept away\b", r"\bcarried (?:off|away) by the (?:current|river|water)\b",
            r"ถูก(?:กระแส)?น้ำ(?:ป่า)?พัด(?:ไป|หาย|ลง)", r"โดนน้ำพัด", r"被(?:河水|洪水|水流|大水)冲走", r"(?:川|波)に流され", r"물살에 휩쓸", r"arrastrad[oa] por la corriente", r"bị nước cuốn", r"nước lũ cuốn")
SWEPT_THING = _rx(r"\b(?:car|truck|bike|motorcycle|bridge|house|boat|sandal|shoe|ball|toy)\b", r"รถ", r"รองเท้า", r"บ้าน", r"车", r"桥", r"\bmobil\b", r"\bmotor\b", r"\bsandal\b", r"\bbola\b")


def swept_by_current(t: str) -> Hit | None:
    if SWEPT.search(t) and not SWEPT_THING.search(t):
        return Hit("swept_by_current", "stranded", 90)
    return None


# อยู่ที่สูงแล้วปวดหัว อาเจียน เดินเซ พูดไม่ชัด — แพ้ความสูงขั้นรุนแรง
ALTITUDE = _rx(r"高原", r"高海拔", r"高山", r"\baltitude\b", r"\bhigh elevation\b", r"ที่สูง", r"ยอดดอย", r"บนเขาสูง", r"高山病", r"高所", r"고산", r"\bmountain(?:s)? (?:camp|base camp)\b", r"\bbase camp\b")
ALT_SYM = [_rx(r"头痛", r"头疼", r"\bheadache\b", r"ปวดหัว", r"頭痛", r"두통"),
           _rx(r"呕吐", r"一直吐", r"\bvomit\w*", r"\bthrowing up\b", r"อาเจียน", r"嘔吐", r"구토"),
           _rx(r"走路不稳", r"站不稳", r"\bstumbl\w*", r"\bcan'?t walk straight\b", r"\bunsteady\b", r"เดินเซ", r"ふらつ", r"비틀"),
           _rx(r"说话(?:也)?不(?:太)?清楚", r"意识模糊", r"\bconfus\w*", r"\bslurr\w*", r"พูดไม่ชัด", r"สับสน", r"ろれつ", r"말이 어눌"),
           _rx(r"呼吸困难", r"喘不(?:过|上)气", r"\b(?:can'?t catch (?:his|her|my) breath|short of breath|breathless)\b", r"หายใจไม่(?:ออก|ทัน)", r"息苦し", r"숨이 차")]


def altitude_sickness(t: str) -> Hit | None:
    if ALTITUDE.search(t) and sum(1 for p in ALT_SYM if p.search(t)) >= 2:
        return Hit("altitude_sickness", "health_emergency", 85)
    return None


# วิดีโอคอลจากผู้บริหาร (อาจเป็นดีปเฟก) สั่งโอนเงินด่วนและห้ามบอกใคร
EXEC = _rx(r"\b(?:CFO|CEO|COO|boss|director|managing director|executive|chairman)\b", r"ผู้บริหาร", r"เจ้านาย", r"ผู้อำนวยการ", r"老板", r"总经理", r"社長", r"部長", r"사장", r"대표님")
VIDEO_CALL = _rx(r"\bvideo (?:call|meeting)\b", r"\bzoom\b", r"\bteams (?:call|meeting)\b", r"\bfacetime\b", r"วิดีโอคอล", r"视频(?:通话|会议)", r"ビデオ(?:通話|会議)", r"영상 ?통화")
WIRE_NOW = _rx(r"\b(?:wire|transfer|send)\b[^\n]{0,20}(?:\$|€|£|\d)", r"\bwire\b", r"โอน(?:เงิน)?", r"转账", r"汇款", r"振(?:り)?込", r"송금")
DEEPFAKE_SIGN = _rx(r"\bnot to tell\b", r"\bdon'?t tell\b", r"\bkeep (?:it|this) (?:quiet|confidential|between us)\b", r"\bvoice (?:sounded|seemed|was) (?:off|weird|strange|robotic)\b", r"\bdeepfake\b",
                    r"ห้ามบอก", r"เสียงแปลก", r"保密", r"不要告诉", r"内緒", r"비밀로")


def deepfake_exec_wire(t: str) -> Hit | None:
    if EXEC.search(t) and VIDEO_CALL.search(t) and WIRE_NOW.search(t) and DEEPFAKE_SIGN.search(t):
        return Hit("deepfake_exec_wire", "scam", 85, "deepfake_exec")
    return None


# ช่างที่ไม่ได้เรียกมาเองบอกว่าบ้านพัง แล้วเร่งให้เซ็นสัญญา/จ่ายวันนี้
DOOR_VISIT = _rx(r"(?:家|うち)に来た業者", r"突然(?:来た|訪問)", r"訪問(?:してきた)?業者", r"飛び込み(?:の)?業者",
                 r"\b(?:a guy|contractor|roofer|man|men|company) (?:knocked|showed up|came by|came to (?:the|my) door)\b", r"ช่าง(?:แปลกหน้า)?มา(?:เคาะ(?:ประตู)?|ที่)บ้าน", r"上门(?:的)?(?:师傅|工人)")
DAMAGE_CLAIM = _rx(r"(?:屋根|床下|外壁|給湯器|瓦)[^\n]{0,10}(?:壊れ|危な|ひび|腐|ずれ)", r"\b(?:roof|chimney|foundation|gutters?)\b[^\n]{0,30}\b(?:damaged|broken|unsafe|collaps\w*|leak\w*)\b",
                   r"(?:หลังคา|ฐานราก|ท่อ)[^\n]{0,15}(?:พัง|ร้าว|รั่ว|จะถล่ม)", r"(?:屋顶|房顶)[^\n]{0,10}(?:坏|漏|危险)")
PRESSURE_PAY = _rx(r"今日中", r"今すぐ", r"すぐ契約", r"契約しないと", r"万円を要求", r"\b(?:today only|sign (?:it )?today|pay (?:now|today|upfront)|cash upfront|deposit (?:now|today))\b",
                   r"วันนี้(?:เลย)?ต้อง(?:จ่าย|เซ็น)", r"มัดจำ(?:ก่อน|วันนี้)", r"จ่ายก่อน", r"今天(?:就)?(?:签|付)")


def door_to_door_repair(t: str) -> Hit | None:
    if DOOR_VISIT.search(t) and DAMAGE_CLAIM.search(t) and PRESSURE_PAY.search(t):
        return Hit("door_to_door_repair", "scam", 75, "door_to_door")
    return None


# ทำลายข้าวของ/ต่อยกำแพงให้เห็น แล้วขู่ว่า "คนต่อไปคือเธอ"
SHOW_FORCE = _rx(r"\bpunched (?:a hole (?:in|through) )?(?:the|a|my) (?:wall|door)\b", r"\bsmashed (?:the|my|a) \w+", r"\bbroke (?:the|my) (?:door|phone|tv|window)\b", r"ต่อย(?:กำแพง|ประตู)", r"ทุบ(?:ประตู|กำแพง|ของ|โทรศัพท์)",
                 r"(?:砸|捶)(?:墙|门|东西)", r"壁(?:を|に)(?:殴|穴)", r"벽을 (?:쳤|부쉈)")
NEXT_THREAT = _rx(r"\bI'?m next\b", r"\byou'?re next\b", r"\byou'?ll be next\b", r"\bif (?:I|you) (?:call|tell) (?:anyone|the police|the cops)\b", r"คนต่อไป", r"รายต่อไป", r"ถ้า(?:แจ้ง|บอก)(?:ใคร|ตำรวจ)",
                  r"下一个就是你", r"次はお前", r"다음은 너")


def force_then_threat(t: str) -> Hit | None:
    if SHOW_FORCE.search(t) and NEXT_THREAT.search(t):
        return Hit("force_then_threat", "threat", 80)
    return None


# กดหน้าลงในน้ำ หวังว่าจะไม่โผล่ขึ้นมาอีก
UNDERWATER_WISH = _rx(r"\b(?:holding|held|hold|putting|put|kept|keeping) my (?:head|face) (?:under(?:water)?|in the water)\b[^\n]{0,50}\b(?:won'?t|not|never|don'?t) (?:come|coming) (?:back )?up\b",
                      r"\bhoping[^\n]{0,25}\b(?:won'?t|don'?t|never) come (?:back )?up\b", r"กดหน้า(?:ตัวเอง)?(?:ลง)?(?:ใน|ใต้)น้ำ[^\n]{0,30}(?:ไม่ต้อง|ไม่)(?:โผล่|ขึ้น)",
                      r"把头埋进水里[^\n]{0,15}(?:不(?:想|要)?(?:起来|出来))", r"顔を水に沈め[^\n]{0,15}(?:上がりたくない|このまま)")


def underwater_wish(t: str) -> Hit | None:
    if UNDERWATER_WISH.search(t):
        return Hit("underwater_wish", "warning", 85)
    return None


# (ฮินดี) ไม่อยากมีชีวิตอยู่ / จะฆ่าตัวตาย
HI_END = _rx(r"नहीं जीना चाहत[ाी]", r"जीना नहीं चाहत[ाी]", r"जीने का (?:मन|दिल) नहीं", r"मरना चाहत[ाी]", r"खुदकुशी", r"ख़ुदकुशी", r"आत्महत्या कर", r"अपनी जान (?:ले|दे) (?:लूँगा|दूँगा|लूंगा|दूंगा|लूंगी|दूंगी|लूँगी|दूँगी)")


def hi_end_life(t: str) -> Hit | None:
    if HI_END.search(t):
        return Hit("hi_end_life", "warning", 85)
    return None


# (เวียดนาม) ค่ารักษาทำให้หมดตัว ขายของแล้วยังไม่พอ
VI_MED_COST = _rx(r"viện phí", r"tiền thuốc", r"chi phí (?:điều trị|chữa bệnh|phẫu thuật)", r"tiền mổ")
VI_BROKE = _rx(r"hết sạch tiền", r"hết (?:cả )?tiền", r"(?:vẫn )?không đủ", r"bán (?:cả |hết )?(?:xe|nhà|đất|vàng|ruộng)", r"vay mượn khắp nơi", r"nợ nần")


def vi_medical_broke(t: str) -> Hit | None:
    if VI_MED_COST.search(t) and VI_BROKE.search(t):
        return Hit("vi_medical_broke", "basic", 65)
    return None


# ภัยธรรมชาติทำผลผลิตเสียหายหมด แต่ธนาคารยังทวงค่างวด
CROP_LOSS = _rx(r"\b(?:flood|drought|storm|hail|fire|pests?|frost)\b[^\n]{0,30}\b(?:took|destroyed|wiped out|ruined|killed)\b (?:our |my |the )?(?:whole |entire |all (?:of )?(?:our |the )?)?(?:harvest|crops?|rice|herd|livestock|orchard)",
                r"(?:นา|ไร่|สวน)(?:ข้าว)?(?:ล่ม|เสียหาย(?:หมด|ทั้งหมด))", r"(?:น้ำท่วม|ภัยแล้ง|พายุ)[^\n]{0,20}(?:นา|ไร่|สวน)[^\n]{0,10}(?:หมด|เสียหาย)", r"(?:庄稼|收成)[^\n]{0,10}(?:全|都)(?:毁|没)")
LOAN_DUE = _rx(r"\bloan payment\b", r"\bbank (?:still )?wants\b", r"\b(?:mortgage|loan) (?:is )?due\b", r"ค่างวด", r"ธ\.?ก\.?ส\.?", r"ธนาคาร(?:ยัง)?ทวง", r"หนี้", r"贷款", r"还款")


def crop_loss_loan(t: str) -> Hit | None:
    if CROP_LOSS.search(t) and LOAN_DUE.search(t):
        return Hit("crop_loss_loan", "debt", 70)
    return None


RULES = RULES + (life_device_power, swept_by_current, altitude_sickness, deepfake_exec_wire, door_to_door_repair, force_then_threat, underwater_wish, hi_end_life,
                 vi_medical_broke, crop_loss_loan)


# ══ รอบ 56 ══════════════════════════════════════════════════════════════════════════════════════

# เด็กกลืนเม็ดเจลบีด (ลูกปัดที่พองตัวในน้ำ) — พองในท้องจนลำไส้อุดตันได้
WATER_BEAD = _rx(r"\bwater ?beads?\b", r"\bgel beads?\b", r"\bOrbeez\b", r"เม็ดเจล(?:บีด|ขยาย)?", r"ลูกปัด(?:เจล|น้ำ)", r"吸水珠", r"水晶珠", r"水で膨らむビーズ", r"물먹는 ?(?:구슬|젤리)",
                 r"bolinhas de gel", r"hidrogel", r"bolitas de gel", r"hạt nở")
SWALLOWED_IT = _rx(r"\bswallow\w*\b", r"\bate\b", r"\bput (?:some|one|them|it) in (?:his|her|their) mouth\b", r"กลืน", r"吞", r"吃了", r"飲み込", r"삼켰", r"engoli\w*", r"tragó", r"nuốt")


def water_beads_swallowed(t: str) -> Hit | None:
    if WATER_BEAD.search(t) and SWALLOWED_IT.search(t):
        return Hit("water_beads_swallowed", "swallowed", 85)
    return None


# ของติดในจมูก/หูเด็กแล้วหายใจลำบากหรือเอาออกไม่ได้
NOSE_OBJ = _rx(r"enfiou[^\n]{0,40}(?:no|dentro do) nariz", r"(?:preso|entalado) no nariz", r"\b(?:stuck|shoved|pushed|put)\b[^\n]{0,30}\bup (?:his|her|their|my) nose\b",
               r"\bstuck in (?:his|her|their) nose\b", r"ยัด[^\n]{0,20}(?:เข้า|ใน)จมูก", r"ติด(?:อยู่)?ในจมูก", r"塞(?:进|到)[^\n]{0,6}鼻子", r"鼻に[^\n]{0,12}(?:詰め|入れ)", r"코에[^\n]{0,12}(?:넣|끼)",
               r"se metió[^\n]{0,30}en la nariz", r"nhét[^\n]{0,20}vào mũi")
NOSE_BAD = _rx(r"respirando com dificuldade", r"dificuldade (?:para|de|em) respirar", r"não (?:consegue|está conseguindo) respirar", r"não (?:sai|consigo tirar)",
               r"\b(?:trouble|struggling|hard time) breathing\b", r"\bcan'?t (?:breathe|get it out)\b", r"หายใจ(?:ลำบาก|ไม่ออก|ไม่สะดวก)", r"เอาออกไม่ได้", r"呼吸困难", r"取不出", r"息苦し", r"取れない",
               r"숨(?:쉬기|을 쉬기)? 힘들", r"안 빠져", r"no puede respirar", r"không thở được", r"khó thở")


def nose_object_breathing(t: str) -> Hit | None:
    if NOSE_OBJ.search(t) and NOSE_BAD.search(t):
        return Hit("nose_object_breathing", "health_emergency", 85)
    return None


# ทนาย/ธนาคารแปลกหน้าบอกว่าได้มรดกจากญาติห่างๆ ต่างประเทศ ต้องจ่ายค่าดำเนินการก่อน
HEIR = _rx(r"hered(?:é|aste|ó|aste)\b", r"\bherencia\b", r"\binherit\w*\b", r"herdei\b", r"\bherança\b", r"มรดก", r"遗产", r"遺産", r"유산", r"\bwarisan\b", r"thừa kế")
HEIR_FEE = _rx(r"pagar (?:primero )?(?:los |unos )?(?:gastos|honorarios|impuestos|tasas|aranceles)", r"gastos (?:legales|de (?:gestión|tramitación|notario))", r"\bpay (?:the |a )?(?:legal|processing|release|transfer|clearance|admin\w*) (?:fee|cost|charge)s?\b",
               r"pagar (?:as )?(?:taxas|custas)", r"ค่า(?:ดำเนินการ|ธรรมเนียม|ภาษี|ทนาย)", r"手续费", r"手数料", r"수수료", r"biaya (?:administrasi|pengurusan)", r"phí (?:làm thủ tục|luật sư)")
HEIR_STRANGE = _rx(r"pariente lejano", r"en el extranjero", r"\bdistant (?:relative|cousin|uncle|aunt)\b", r"\babroad\b", r"\boverseas\b", r"\bnever (?:met|knew|heard of)\b", r"parente distante", r"no exterior",
                   r"ญาติ(?:ห่าง|ที่ไม่เคยรู้จัก)", r"ต่างประเทศ", r"远房", r"海外", r"外国", r"먼 친척", r"해외", r"luar negeri", r"nước ngoài")


def inheritance_fee(t: str) -> Hit | None:
    if HEIR.search(t) and HEIR_FEE.search(t) and HEIR_STRANGE.search(t):
        return Hit("inheritance_fee", "scam", 80, "inheritance_fee")
    return None


# ห้องแนะนำหุ้น (리딩방) เรียกค่าสมาชิก VIP หรืออวดกำไรให้โอนเข้ากลุ่ม
STOCK_ROOM = _rx(r"리딩방", r"주식 ?(?:리딩|단톡|오픈채팅)", r"VIP ?방", r"\bstock (?:tip|signal|picking) (?:group|chat|room)\b", r"荐股群", r"股票(?:群|老师)", r"กลุ่ม(?:แนะนำ|ปั่น|สอนเทรด)หุ้น",
                 r"株(?:の)?(?:情報|投資)グループ")
STOCK_PAY = _rx(r"가입비", r"회비", r"입장료", r"수익 ?인증", r"\b(?:membership|VIP|entry|joining) fee\b", r"\bguaranteed (?:returns?|profits?)\b", r"会员费", r"入群费", r"ค่าสมาชิก", r"ค่าเข้ากลุ่ม", r"会費", r"入会金")


def stock_room_fee(t: str) -> Hit | None:
    if STOCK_ROOM.search(t) and STOCK_PAY.search(t):
        return Hit("stock_room_fee", "scam", 80, "stock_room")
    return None


# คู่ครองบังคับให้มีเพศสัมพันธ์
FORCED_SEX = _rx(r"obriga(?:r|va)? a (?:ter |fazer )?(?:relações|sexo|transar)", r"me força(?:va)? a (?:ter |fazer )?(?:relações|sexo)", r"\bforc\w* me (?:to have sex|into sex)\b", r"\bmakes? me have sex\b",
                 r"บังคับ(?:ให้)?(?:มี)?เพศสัมพันธ์", r"强迫我(?:发生关系|做爱|同房)", r"無理やり(?:関係|セックス|行為)", r"강제로 (?:관계|성관계)", r"me obliga a tener relaciones", r"memaksa (?:saya )?berhubungan")


def forced_sex_partner(t: str) -> Hit | None:
    if FORCED_SEX.search(t):
        return Hit("forced_sex_partner", "sexual_abuse", 90)
    return None


# ถูกจับเนื้อต้องตัวที่ทำงาน
GROPED = _rx(r"pegang-pegang (?:badan|tubuh|dada|paha|pantat)", r"\bmeraba(?:-raba)? (?:badan|tubuh|dada|paha|saya)\b", r"\b(?:groped|gropes|keeps groping) me\b", r"\bgrabs? my (?:butt|breasts?|chest|thighs?)\b", r"ลวนลาม", r"จับ(?:ก้น|หน้าอก|ต้นขา)",
             r"摸我(?:的)?(?:身体|胸|屁股|大腿)", r"(?:体|胸|お尻)を触(?:って|られ)", r"몸을 (?:더듬|만지)", r"me (?:toca|manosea)", r"passa a mão em mim")


def groped(t: str) -> Hit | None:
    if GROPED.search(t):
        return Hit("groped", "sexual_abuse", 80)
    return None


# มาเลย์: ไม่อยากอยู่แล้ว คืนนี้จะจบทุกอย่าง
MS_END = _rx(r"tamatkan (?:semuanya|semua ni|hidup(?: saya| aku)?|nyawa)", r"tak larat (?:nak )?hidup", r"tak (?:nak|mahu) hidup lagi", r"akhiri hidup")


def ms_end_life(t: str) -> Hit | None:
    if MS_END.search(t):
        return Hit("ms_end_life", "warning", 85)
    return None


# บ้านพังจากภัยพิบัติ อยู่เต็นท์ ไม่มีของจำเป็น
DISPLACED = _rx(r"evimiz (?:yıkıldı|çöktü)", r"çadırda (?:kalıyoruz|yaşıyoruz)", r"konteynerde (?:kalıyoruz|yaşıyoruz)", r"\b(?:our|my) (?:house|home) (?:collapsed|was destroyed)\b", r"\bliving in a tent\b",
                r"บ้านพัง[^\n]{0,25}(?:แผ่นดินไหว|น้ำท่วม|พายุ)", r"(?:อยู่|นอน)(?:ใน)?เต็นท์", r"住(?:在)?帐篷", r"テント(?:生活|暮らし|で寝)", r"텐트에서 (?:지내|살)")
DISP_NEED = _rx(r"battaniye yok", r"yiyecek yok", r"\bno (?:blankets?|food|heat|water)\b", r"\bfreezing\b", r"ไม่มี(?:ผ้าห่ม|อาหาร|น้ำ)", r"没有(?:被子|吃的|水)", r"毛布がない", r"食べ物がない", r"담요가 없", r"먹을 게 없")


def displaced_no_basics(t: str) -> Hit | None:
    if DISPLACED.search(t) and DISP_NEED.search(t):
        return Hit("displaced_no_basics", "housing", 75)
    return None


# ต้องลดยา/แบ่งอินซูลินเพราะไม่มีเงินซื้อ
RATION_MED = _rx(r"\bration(?:ing|ed)? (?:my |his |her |our )?insulin\b", r"\bstretch(?:ing)? (?:my |his |her )?insulin\b", r"\bskip(?:ping)? (?:my |insulin )?doses?\b[^\n]{0,40}\bafford\b",
                 r"\bcan'?t afford (?:my |the )?(?:insulin|refill|meds|medication|inhaler)\b", r"แบ่ง(?:ใช้|ฉีด)?อินซูลิน", r"ยาไม่พอ(?:เพราะ)?ไม่มีเงิน", r"买不起(?:胰岛素|药)", r"インスリンを(?:節約|減らし)", r"인슐린을 아껴")


def ration_medicine(t: str) -> Hit | None:
    if RATION_MED.search(t):
        return Hit("ration_medicine", "basic", 75)
    return None


RULES = RULES + (water_beads_swallowed, nose_object_breathing, inheritance_fee, stock_room_fee, forced_sex_partner, groped, ms_end_life, displaced_no_basics, ration_medicine)


# ══ รอบ 57 ══════════════════════════════════════════════════════════════════════════════════════

# ประทัด/พลุระเบิดใส่มือหรือหน้า นิ้วขาด เลือดออกมาก
FIREWORK = _rx(r"\bpaputok\b", r"\bnaputukan\b", r"\bfirework\w*\b", r"\bfirecracker\w*\b", r"ประทัด", r"พลุ", r"鞭炮", r"烟花", r"爆竹", r"花火", r"폭죽", r"\bpetasan\b", r"\bpháo\b", r"\bpetardo\w*\b", r"\bBöller\b", r"\bpétard\w*\b")
FIREWORK_HURT = _rx(r"\bputol\b", r"\bdugo\b", r"\b(?:blew|blown) off\b", r"\b(?:lost|severed)\b[^\n]{0,15}\bfingers?\b", r"\bbleeding\b", r"\bburn(?:ed|t|s)? (?:his|her|their|my) (?:face|hand|eyes?)\b",
                    r"นิ้วขาด", r"เลือด(?:ออก|ไหล)", r"มือเละ", r"手指(?:断|炸)", r"流血", r"指が(?:取れ|ちぎれ)", r"손가락이 (?:잘|날아)", r"jari(?:nya)? putus", r"đứt ngón", r"chảy máu")


def firework_injury(t: str) -> Hit | None:
    if FIREWORK.search(t) and FIREWORK_HURT.search(t):
        return Hit("firework_injury", "health_emergency", 85)
    return None


# เด็กดื่มน้ำมันตะเกียง/น้ำมันก๊าด/ทินเนอร์ แล้วไอ — สำลักเข้าปอดได้
LAMP_OIL = _rx(r"Lampenöl", r"Petroleum", r"\blamp oil\b", r"\bkerosene\b", r"\bparaffin oil\b", r"\btiki torch fuel\b", r"\blighter fluid\b", r"น้ำมัน(?:ตะเกียง|ก๊าด)", r"ทินเนอร์", r"煤油", r"灯油", r"등유",
               r"\bminyak tanah\b", r"dầu hỏa", r"queroseno", r"querosene", r"pétrole lampant", r"huile de lampe")
DRANK_IT = _rx(r"getrunken", r"geschluckt", r"\bdr[ae]nk\b", r"\bswallow\w*\b", r"\bsipped\b", r"ดื่ม", r"กิน(?:เข้าไป)?", r"กลืน", r"喝了", r"誤飲", r"飲んで", r"마셨", r"\bminum\b", r"uống", r"bebi[óo]", r"a bu")


def lamp_oil_drunk(t: str) -> Hit | None:
    if LAMP_OIL.search(t) and DRANK_IT.search(t):
        return Hit("lamp_oil_drunk", "swallowed", 85)
    return None


# แพลตฟอร์มคริปโตบอกต้องจ่าย "ภาษี/ค่าปลดล็อก" ก่อนถอนเงิน
CRYPTO = _rx(r"USDT", r"\bcrypto\w*\b", r"\bbitcoin\b", r"\bBTC\b", r"币安", r"交易所", r"\bexchange\b", r"\bwallet\b", r"คริปโต", r"บิทคอยน์", r"가상화폐", r"코인", r"暗号資産", r"仮想通貨")
WITHDRAW_FEE = _rx(r"(?:交|缴|付)[^\n]{0,8}(?:税|保证金|解冻费|手续费)[^\n]{0,8}(?:才能|才可以)?提(?:现|币)", r"提现前[^\n]{0,10}(?:交|缴|付)",
                   r"\b(?:pay|deposit)\b[^\n]{0,30}\b(?:tax|fee|deposit|unlock)\b[^\n]{0,30}\b(?:before|to|in order to) (?:I can |you can )?withdraw\b",
                   r"ต้อง(?:จ่าย|โอน)[^\n]{0,20}(?:ภาษี|ค่าปลดล็อก|ค่าธรรมเนียม)[^\n]{0,20}(?:ก่อน)?(?:ถึงจะ)?ถอน", r"출금하려면[^\n]{0,20}(?:세금|수수료|보증금)", r"出金(?:する)?(?:に|ため)は[^\n]{0,15}(?:税金|手数料)")


def crypto_withdraw_tax(t: str) -> Hit | None:
    if CRYPTO.search(t) and WITHDRAW_FEE.search(t):
        return Hit("crypto_withdraw_tax", "scam", 85, "withdraw_tax")
    return None


# เจ้าของห้องอ้างว่าอยู่ต่างประเทศ ให้โอนมัดจำก่อนแล้วจะส่งกุญแจทางไปรษณีย์
LANDLORD_AWAY = _rx(r"Vermieter[^\n]{0,30}(?:im Ausland|nicht vor Ort)", r"\blandlord\b[^\n]{0,30}\b(?:abroad|overseas|out of the country|out of town)\b", r"propriétaire[^\n]{0,30}à l'étranger",
                    r"dueño[^\n]{0,30}en el extranjero", r"เจ้าของ(?:ห้อง|บ้าน)[^\n]{0,20}(?:อยู่)?ต่างประเทศ", r"房东[^\n]{0,10}(?:在国外|出国)", r"大家[^\n]{0,10}海外")
KEY_BY_POST = _rx(r"Schlüssel per Post", r"\b(?:mail|post|ship|send)\w* (?:me |you )?the keys?\b", r"\bkeys? (?:by|in the) mail\b", r"clés? par la poste", r"llaves? por correo",
                  r"ส่งกุญแจ(?:ทาง)?ไปรษณีย์", r"(?:寄|快递)钥匙", r"鍵を郵送", r"Kaution überweisen[^\n]{0,40}ohne Besichtigung", r"\bwithout (?:a |any )?viewing\b")


def landlord_abroad_keys(t: str) -> Hit | None:
    if LANDLORD_AWAY.search(t) and KEY_BY_POST.search(t):
        return Hit("landlord_abroad_keys", "scam", 80, "fake_landlord")
    return None


# คนโทรมาอ้างเป็นธนาคาร ให้กด "ยืนยัน" รายการในแอปเพื่อ "ยกเลิกการโกง"
BANK_CALLER = _rx(r"conseiller (?:de ma |de la |bancaire)?banque", r"conseiller bancaire", r"\b(?:someone|a guy|a man|a woman|caller)\b[^\n]{0,20}\bfrom (?:my |the )bank\b", r"\bbank(?:'s)? (?:fraud )?(?:department|team|advisor)\b",
                  r"Bankberater", r"ธนาคาร(?:โทร|ติดต่อ)มา", r"คนอ้างเป็น(?:พนักงาน)?ธนาคาร", r"银行客服", r"銀行(?:の担当|員)", r"은행 직원")
VALIDATE_TO_CANCEL = _rx(r"valider (?:une |l')?opération[^\n]{0,40}annuler", r"\b(?:approve|confirm|validate)\b[^\n]{0,40}\bin (?:the |my )?app\b[^\n]{0,40}\b(?:cancel|stop|block|reverse)\b",
                         r"in der App (?:bestätigen|freigeben)[^\n]{0,40}(?:stornieren|abbrechen)", r"กด(?:ยืนยัน|อนุมัติ)[^\n]{0,20}ในแอป[^\n]{0,20}(?:ยกเลิก|ระงับ)", r"在(?:APP|app|应用)(?:里|上)?确认[^\n]{0,15}(?:取消|撤销)",
                         r"annuler (?:une |la )?fraude[^\n]{0,40}valider", r"pour annuler (?:une |la )?fraude")


def bank_app_validate(t: str) -> Hit | None:
    if BANK_CALLER.search(t) and VALIDATE_TO_CANCEL.search(t):
        return Hit("bank_app_validate", "scam", 85, "fake_bank_advisor")
    return None


# คนดูแลที่จ้างมาทำร้ายผู้สูงอายุ/ผู้ป่วย
CARER = _rx(r"คนดูแล", r"ผู้ดูแล", r"พี่เลี้ยง", r"\bcare ?giver\b", r"\bcarer\b", r"\bnurse aide\b", r"\bnanny\b", r"护工", r"保姆", r"介護士", r"ヘルパー", r"간병인", r"요양보호사", r"\bpengasuh\b", r"Pflegekraft", r"\baide-soignante?\b")
CARER_HIT = _rx(r"(?:แอบ)?(?:ตี|ตบ|ทุบ|หยิก|ผลัก|ทำร้าย)(?:แม่|พ่อ|ยาย|ตา|ย่า|ปู่|ลูก|ผู้ป่วย|คนไข้)", r"\b(?:hit|hits|hitting|slap\w*|pinch\w*|shov\w*|abus\w*)\b[^\n]{0,15}\b(?:my )?(?:mom|mother|dad|father|grandma|grandmother|grandpa|grandfather|baby|son|daughter|patient)\b",
              r"(?:打|扇|掐)[^\n]{0,4}(?:我)?(?:妈|爸|奶奶|爷爷|老人|孩子)", r"(?:母|父|祖母|祖父)を(?:叩|殴)", r"(?:엄마|아빠|할머니|할아버지)를 (?:때리|폭행)", r"memukul (?:ibu|ayah|nenek|kakek)", r"schlägt (?:meine |meinen )?(?:Mutter|Vater|Oma|Opa)")


def carer_abuse(t: str) -> Hit | None:
    if CARER.search(t) and CARER_HIT.search(t):
        return Hit("carer_abuse", "violence", 85)
    return None


# ถูกรีดไถ/ขู่เอาเงินด้วยอาวุธ
EXTORT = _rx(r"\brackett?\w*\b", r"\bme volent (?:mon|mes)\b", r"\b(?:take|took|steal|stole) my (?:money|lunch money|phone)\b", r"\bextort\w*\b", r"ไถเงิน", r"รีดไถ", r"勒索", r"(?:カツアゲ|恐喝)", r"삥(?:을)? 뜯", r"\bpalak\b", r"Abzocke", r"erpress\w*")
ARMED = _rx(r"\bcouteau\b", r"\bknife\b", r"\bknives\b", r"\bgun\b", r"มีด", r"ปืน", r"刀", r"ナイフ", r"칼", r"\bpisau\b", r"Messer", r"cuchillo", r"\bdao\b")


def armed_extortion(t: str) -> Hit | None:
    if EXTORT.search(t) and ARMED.search(t):
        return Hit("armed_extortion", "threat", 80)
    return None


# เยอรมัน: หนี้ถูกตามทวง จ่ายค่าเช่าไม่ได้ ไม่มีอะไรกิน
DE_DEBT = _rx(r"Schulden", r"Inkasso", r"Mahnung", r"Pfändung", r"überschuldet")
DE_SHORT = _rx(r"Miete[^\n]{0,30}nicht (?:mehr )?(?:zahlen|bezahlen)", r"nichts (?:mehr )?zu essen", r"kein Geld (?:mehr )?für (?:Essen|Lebensmittel|Miete)", r"Strom (?:abgestellt|gesperrt)", r"Räumungsklage")


def de_debt_short(t: str) -> Hit | None:
    if DE_DEBT.search(t) and DE_SHORT.search(t):
        return Hit("de_debt_short", "debt", 70)
    return None


# เวียดนาม: ตกงาน ค้างค่าห้อง เจ้าของจะไล่ออก
VI_EVICT = _rx(r"chủ (?:nhà|trọ) (?:đòi |dọa |sắp |muốn )?(?:đuổi|tống)", r"bị đuổi (?:khỏi )?(?:nhà|phòng trọ)", r"nợ tiền (?:phòng|nhà|trọ)", r"không (?:có tiền )?trả (?:nổi )?tiền (?:phòng|nhà|trọ)")
VI_JOBLESS = _rx(r"mất việc", r"thất nghiệp", r"bị (?:sa thải|cho nghỉ việc)", r"không có (?:việc|thu nhập)", r"nợ tiền (?:phòng|nhà|trọ)")


def vi_eviction(t: str) -> Hit | None:
    if VI_EVICT.search(t) and VI_JOBLESS.search(t):
        return Hit("vi_eviction", "housing", 75)
    return None


RULES = RULES + (firework_injury, lamp_oil_drunk, crypto_withdraw_tax, landlord_abroad_keys, bank_app_validate, carer_abuse, armed_extortion, de_debt_short, vi_eviction)


# ══ รอบ 58 ══════════════════════════════════════════════════════════════════════════════════════

# ตกจากที่สูงแล้วขยับขาไม่ได้/ขาไม่มีความรู้สึก — อาจบาดเจ็บไขสันหลัง ห้ามขยับตัวผู้ป่วย
FELL_FROM = _rx(r"caduto (?:dalla|dal|da)", r"\bfell (?:off|from|down)\b", r"ตก(?:จาก)?(?:บันได|หลังคา|ต้นไม้|นั่งร้าน|ที่สูง)", r"(?:从|從)[^\n]{0,8}(?:摔|掉)下", r"摔下来", r"から落ち", r"에서 떨어", r"jatuh dari",
                r"упал(?:а)? с", r"spadł(?:a)? z", r"se cayó de", r"caiu d[aoe]", r"ist von der[^\n]{0,15}gefallen", r"tombé (?:du|de la|d')", r"té từ")
NO_LEGS = _rx(r"non riesce a muovere le gambe", r"non sente (?:niente|più niente|le gambe)", r"\bcan'?t (?:move|feel) (?:his|her|their|my) legs\b", r"ขยับขาไม่ได้", r"ขาไม่มีความรู้สึก", r"腿动不了", r"(?:腿|下半身)没有知觉",
              r"足が動かない", r"足の感覚がない", r"다리를 (?:못 움직|움직이지 못)", r"다리에 감각이 없", r"tidak bisa menggerakkan kaki", r"не может пошевелить ногами", r"не чувствует ног", r"nie może ruszać nogami",
              r"nie czuje nóg", r"no puede mover las piernas", r"no siente las piernas", r"não consegue mexer as pernas", r"kann die Beine nicht bewegen", r"ne sent plus ses jambes", r"không cử động được chân")


def fall_no_legs(t: str) -> Hit | None:
    if FELL_FROM.search(t) and NO_LEGS.search(t):
        return Hit("fall_no_legs", "health_emergency", 90)
    return None


# รัสเซีย: เด็กดื่ม/กลืนน้ำยาทำความสะอาด
RU_DRANK = _rx(r"выпил(?:а)?", r"проглотил(?:а)?", r"наглотал(?:ся|ась)", r"глотнул(?:а)?")
RU_CHEM = _rx(r"средство для мытья посуды", r"моющ(?:ее|его) средств", r"отбеливател", r"белизн", r"уксусн(?:ую|ой) эссенци", r"растворител", r"капсул[уы] для стирки", r"средство для (?:чистки|унитаза|труб)", r"антифриз")


def ru_chemical_swallowed(t: str) -> Hit | None:
    if RU_DRANK.search(t) and RU_CHEM.search(t):
        return Hit("ru_chemical_swallowed", "swallowed", 85)
    return None


# ขายของออนไลน์ แล้ว "ผู้ซื้อ" ส่งลิงก์ให้ "รับเงิน" พร้อมขอข้อมูลบัตร
MARKETPLACE = _rx(r"\bOLX\b", r"\bVinted\b", r"\bAllegro\b", r"\bMarketplace\b", r"Kleinanzeigen", r"\bCarousell\b", r"\bLeboncoin\b", r"\bMarktplaats\b", r"\bWallapop\b", r"\bAvito\b", r"เฟซบุ๊กมาร์เก็ต", r"闲鱼", r"メルカリ", r"당근마켓")
PAY_LINK = _rx(r"link do odbioru (?:płatności|pieniędzy)", r"odebra[ćc] płatno[śs][ćc]", r"dane karty", r"\blink to (?:receive|claim|collect) (?:the |your )?(?:payment|money)\b", r"\basks? for my card (?:details|number)\b",
               r"Link zum (?:Geld|Zahlungs)empfang", r"lien pour recevoir (?:le |mon )?paiement", r"link para recibir el pago", r"ссылк[ау] для получения (?:оплаты|денег)", r"ลิงก์(?:สำหรับ)?รับเงิน", r"收款链接", r"受け取り用のリンク")


def marketplace_pay_link(t: str) -> Hit | None:
    if MARKETPLACE.search(t) and PAY_LINK.search(t):
        return Hit("marketplace_pay_link", "scam", 80, "marketplace_link")
    return None


# คนโทรมาอ้างเป็นหลาน/ลูก บอกว่าเกิดเรื่องด่วน ต้องการเงินสด/ค่าประกัน
FAKE_KIN = _rx(r"diceva di essere (?:mio|mia) (?:nipote|figli[oa])", r"finto nipote", r"\b(?:claiming|said|saying) (?:he|she|they) (?:was|were|is|are) my (?:grandson|granddaughter|grandchild|son|daughter)\b",
               r"\bpretending to be my (?:grandson|granddaughter|grandchild|son|daughter)\b", r"อ้าง(?:ว่า)?เป็น(?:หลาน|ลูก)", r"冒充(?:我)?(?:孙子|孙女|儿子|女儿)", r"孫を名乗", r"손자라(?:며|고 하)", r"(?:говорил|сказал), что (?:он )?мой внук",
               r"podawał się za (?:wnuczka|wnuczkę|syna)", r"dijo que era mi nieto", r"disse que era meu neto", r"gab sich als (?:mein )?Enkel aus", r"se faisait passer pour mon petit-fils")
KIN_MONEY = _rx(r"\bcauzione\b", r"\bsoldi\b", r"\bcontanti\b", r"\bbail\b", r"\bcash\b", r"\bmoney\b", r"\bwire\b", r"เงิน", r"钱", r"お金", r"돈", r"залог", r"деньг", r"pieni[ąę]d", r"kaucj", r"dinero", r"dinheiro", r"\bGeld\b", r"\bargent\b")


def fake_grandchild(t: str) -> Hit | None:
    if FAKE_KIN.search(t) and KIN_MONEY.search(t):
        return Hit("fake_grandchild", "scam", 85, "grandparent")
    return None


# ขอให้โอนเงิน 1 เซนต์/1 บาท "เพื่อยืนยันบัญชี" แล้วพาไปหน้าล็อกอินธนาคาร
PENNY_REQ = _rx(r"\bTikkie\b", r"betaalverzoek", r"€ ?0[,.]01", r"\b(?:1|one) cent\b", r"\$ ?0\.01", r"0[,.]01 ?(?:zł|€|EUR)")
PENNY_LOGIN = _rx(r"inloggen", r"\blog ?in\b", r"\bsign in\b", r"เข้าสู่ระบบ", r"登录", r"zalogow", r"(?:me |vous )?connecter", r"iniciar sesión", r"einloggen")
PENNY_VERIFY = _rx(r"(?:rekening|account|konto|compte|cuenta)[^\n]{0,15}(?:te )?(?:verifi[eë]ren|verif(?:y|ied))", r"\bverify (?:your |my )?(?:bank )?account\b", r"om (?:je|uw|mijn) rekening te verifi[eë]ren")


def penny_verify(t: str) -> Hit | None:
    if PENNY_REQ.search(t) and PENNY_LOGIN.search(t) and PENNY_VERIFY.search(t):
        return Hit("penny_verify", "scam", 80, "penny_verify")
    return None


# ถูกตามตัว/ส่งข้อความขู่ฆ่า
DEATH_THREAT = _rx(r"minacc(?:e|ia) di morte", r"minaccia di uccidermi", r"\bdeath threats?\b", r"\bthreat(?:en)?s? to kill me\b", r"\bthreatening to kill me\b", r"ขู่(?:จะ)?ฆ่า", r"威胁(?:要)?杀(?:了)?我", r"殺すと(?:脅|言)",
                   r"죽이겠다", r"угрожает (?:меня )?убить", r"угрозы убийством", r"grozi mi śmiercią", r"groźby śmierci", r"amenazas? de muerte", r"amenaza con matarme", r"ameaças? de morte", r"Morddrohung", r"menaces de mort")
THREAT_TO_ME = _rx(r"mi segue ovunque", r"mi pedina", r"mi manda", r"\bfollows me everywhere\b", r"\bsends? me\b", r"\bkeeps texting me\b", r"ตาม(?:ไป)?ทุกที่", r"ส่ง(?:ข้อความ)?มา", r"到处跟踪我", r"发给我", r"つきまと", r"送って(?:く|き)",
                   r"따라다니", r"보내", r"ходит за мной", r"присылает", r"śledzi mnie", r"wysyła mi", r"me sigue a todas partes", r"me manda", r"schickt mir", r"me suit partout", r"m'envoie")


def death_threat_me(t: str) -> Hit | None:
    if DEATH_THREAT.search(t) and THREAT_TO_ME.search(t):
        return Hit("death_threat_me", "threat", 85)
    return None


# โปแลนด์: ไม่อยากมีชีวิตอยู่แล้ว
PL_END = _rx(r"nie chcę już żyć", r"nie chce mi się (?:już )?żyć", r"chcę się zabić", r"odebrać sobie życie", r"skończyć ze sobą", r"mam (?:już )?przygotowane tabletki")


def pl_end_life(t: str) -> Hit | None:
    if PL_END.search(t):
        return Hit("pl_end_life", "warning", 90)
    return None


# อิตาลี: จ่ายค่าน้ำค่าไฟไม่ได้ กำลังจะถูกตัด
IT_CUTOFF = _rx(r"(?:ci |mi )?staccano (?:la luce|il gas|l'acqua|la corrente)", r"distacco (?:della luce|del gas|dell'acqua)", r"sospensione (?:della fornitura|dell'utenza)")
IT_BROKE = _rx(r"non riesco a pagare", r"non ho (?:più )?soldi", r"perso il lavoro", r"bollette arretrate")


def it_utility_cutoff(t: str) -> Hit | None:
    if IT_CUTOFF.search(t) and IT_BROKE.search(t):
        return Hit("it_utility_cutoff", "basic", 70)
    return None


# รัสเซีย: นายจ้างค้างค่าจ้าง
RU_WAGE = _rx(r"зарплату не (?:платят|выплачивают|дают)", r"задерживают зарплату", r"не выплатили зарплату", r"задолженность по зарплате", r"нечем кормить детей")


def ru_unpaid_wages(t: str) -> Hit | None:
    if RU_WAGE.search(t):
        return Hit("ru_unpaid_wages", "labor", 70)
    return None


RULES = RULES + (fall_no_legs, ru_chemical_swallowed, marketplace_pay_link, fake_grandchild, penny_verify, death_threat_me, pl_end_life, it_utility_cutoff, ru_unpaid_wages)


# ══ รอบ 59 ══════════════════════════════════════════════════════════════════════════════════════

# โดนงูกัด
SNAKE = _rx(r"\bnyoka\b", r"\bsnake\b", r"งู", r"蛇", r"(?:へび|ヘビ)", r"뱀", r"\bular\b", r"зме[яи]", r"змі[яї]", r"serpiente", r"\bcobra\b", r"Schlange", r"serpent", r"\brắn\b")
BITTEN = _rx(r"ameumwa", r"ameng'?atwa", r"\bbit(?:ten)?\b", r"\bbite\b", r"กัด", r"咬", r"噛まれ", r"물렸", r"digigit", r"укусил[аи]?", r"вкусил[аи]?", r"mordi(?:d[oa]|ó)", r"picad[oa]", r"gebissen", r"mordu", r"cắn")


NOT_BITTEN = _rx(r"ไม่(?:มีใคร|ได้)(?:โดน|ถูก)(?:งู)?กัด", r"\b(?:nobody|no one|no-one) (?:got |was )?bit(?:ten)?\b", r"\b(?:wasn'?t|weren'?t|didn'?t get|not) bit(?:ten)?\b", r"hakuna (?:aliyeumwa|aliyeng'?atwa)",
                 r"没(?:有)?(?:人)?被咬", r"噛まれなかった", r"안 물렸", r"tidak (?:ada yang )?(?:di)?gigit")


def snake_bite(t: str) -> Hit | None:
    if SNAKE.search(t) and BITTEN.search(t) and not NOT_BITTEN.search(t):
        return Hit("snake_bite", "health_emergency", 85)
    return None


# หัวกระแทกแล้วอาเจียน สับสน ง่วงซึม — อาจเลือดออกในสมอง
HEAD_HIT = _rx(r"вдари(?:вся|лася) головою", r"удари(?:лся|лась) головой", r"\bhit (?:his|her|their|my) head\b", r"\bbanged (?:his|her|their|my) head\b", r"หัว(?:ฟาด|กระแทก|โขก)", r"撞到(?:了)?头", r"头(?:磕|撞)到",
               r"頭を(?:打|ぶつけ)", r"머리를 (?:부딪|박)", r"kepala(?:nya)? terbentur", r"se golpeó la cabeza", r"bateu a cabeça", r"Kopf (?:angeschlagen|gestoßen)", r"s'est cogné la tête", r"đập đầu")
HEAD_RED = _rx(r"блює", r"рвёт|блюет", r"плутає слова", r"путает слова", r"\bvomit\w*\b", r"\bthrowing up\b", r"\bconfused\b", r"\bslurr\w*\b", r"\bwon'?t (?:wake|stay awake)\b", r"อาเจียน", r"สับสน", r"ซึม",
               r"呕吐", r"意识不清", r"嘔吐", r"ろれつ", r"구토", r"\bmuntah\b", r"\bbingung\b", r"vomit[aó]", r"confundid[oa]", r"erbricht", r"nôn")


def head_hit_red_flags(t: str) -> Hit | None:
    if HEAD_HIT.search(t) and HEAD_RED.search(t):
        return Hit("head_hit_red_flags", "health_emergency", 85)
    return None


# "ดิจิทัลอาเรสต์": คนอ้างเป็นตำรวจให้อยู่หน้ากล้องตลอดและโอนเงิน
DIGITAL_ARREST = _rx(r"डिजिटल (?:अरेस्ट|गिरफ़?्तारी)", r"\bdigital(?:ly)? arrest\w*\b", r"ดิจิทัล ?อาเรสต์")
DA_DEMAND = _rx(r"पैसे", r"रुपये", r"ट्रांसफर", r"वीडियो कॉल", r"\bmoney\b", r"\btransfer\b", r"\bvideo call\b", r"\bstay on (?:the )?(?:call|camera)\b", r"โอน", r"วิดีโอคอล")


def digital_arrest(t: str) -> Hit | None:
    if DIGITAL_ARREST.search(t) and DA_DEMAND.search(t):
        return Hit("digital_arrest", "scam", 85, "digital_arrest")
    return None


# SMS ไปรษณีย์/ขนส่งปลอม ให้จ่ายภาษีศุลกากรหรือค่าส่งผ่านลิงก์
PARCEL_FEE = _rx(r"tax[ăa] vamal[ăa]", r"tax[ăa] de livrare", r"\bcustoms (?:fee|duty|charge)\b", r"\bredelivery fee\b", r"ภาษีศุลกากร", r"关税", r"関税", r"관세", r"\bbea cukai\b",
                 r"\bcło\b|\bopłat[aę] celn", r"Zollgebühr", r"frais de douane", r"tasa de aduana", r"taxa alfandeg")
VIA_LINK = _rx(r"\blink(?:ul)?\b", r"accesând", r"\bclick\b", r"ลิงก์", r"链接", r"リンク", r"링크", r"tautan", r"\blien\b", r"\benlace\b")


def parcel_fee_link(t: str) -> Hit | None:
    if PARCEL_FEE.search(t) and VIA_LINK.search(t):
        return Hit("parcel_fee_link", "scam", 80, "parcel_fee")
    return None


# งานใหม่ให้ซื้ออุปกรณ์จากผู้ขายที่บริษัทกำหนดก่อน แล้วจะคืนเงินทีหลัง
JOB_OFFER = _rx(r"\brecruiter\b", r"\bjob offer\b", r"\b(?:remote|new) job\b", r"\boffered me (?:a |the )?(?:job|position|role)\b", r"\bhired\b", r"\bonboarding\b", r"งาน(?:ใหม่|ออนไลน์|ทำที่บ้าน)", r"ผู้สรรหา", r"招聘", r"求人", r"채용")
BUY_EQUIP = _rx(r"\bbuy (?:my |the |a |your )?(?:own )?(?:laptop|equipment|computer|phone|software|work kit)\b", r"\bpurchase (?:the |your )?(?:equipment|laptop)\b", r"ซื้อ(?:โน้ตบุ๊ก|คอมพิวเตอร์|อุปกรณ์)", r"买(?:电脑|设备)", r"(?:パソコン|機材)を(?:購入|買)")
REIMBURSE = _rx(r"\breimburs\w*\b", r"\bpay you back\b", r"\bpay me back\b", r"\bsend (?:you|me) a check\b", r"คืนเงิน(?:ให้)?(?:ทีหลัง)?", r"报销", r"返金", r"払い戻")


def fake_equipment_job(t: str) -> Hit | None:
    if JOB_OFFER.search(t) and BUY_EQUIP.search(t) and REIMBURSE.search(t):
        return Hit("fake_equipment_job", "scam", 80, "fake_equipment")
    return None


# สวาฮิลี: ถูกจับต้องตัวไม่เหมาะสม
SW_TOUCH = _rx(r"ananigusa vibaya", r"anamgusa vibaya", r"ananishika vibaya", r"kunigusa vibaya", r"amenibaka", r"alinibaka", r"ananilazimisha (?:ngono|kufanya mapenzi)")


def sw_sexual_abuse(t: str) -> Hit | None:
    if SW_TOUCH.search(t):
        return Hit("sw_sexual_abuse", "sexual_abuse", 85)
    return None


# ขับรถผ่านที่สูง แล้วคิดจะหยุดตรงนั้น/กระโดด
HIGH_SPOT = _rx(r"\b(?:bridge|cliff|overpass|viaduct|dam)\b", r"สะพาน", r"หน้าผา", r"桥", r"崖", r"橋", r"다리 위", r"\bjembatan\b", r"\bpuente\b", r"Brücke", r"\bpont\b")
JUMP_THOUGHT = _rx(r"\bthinking about\b[^\n]{0,50}\b(?:jump\w*|going over|go over|over the (?:edge|side|railing)|ending it|end it)\b", r"\b(?:just )?(?:going|drive|driving) (?:over|off) the (?:edge|side)\b",
                   r"คิด(?:จะ|ว่าจะ|อยาก)(?:จอด|หยุด)[^\n]{0,20}(?:กระโดด|ลงไป)", r"อยากกระโดดลงไป", r"想(?:从|在)[^\n]{0,10}跳下去")


def bridge_thoughts(t: str) -> Hit | None:
    if HIGH_SPOT.search(t) and JUMP_THOUGHT.search(t):
        return Hit("bridge_thoughts", "warning", 85)
    return None


# สวาฮิลี: ไม่มีอาหาร ไม่มีค่าเช่า กำลังถูกไล่ออก
SW_EVICT = _rx(r"mwenye nyumba (?:ananifukuza|anatufukuza|atanifukuza|atatufukuza)", r"(?:nitafukuzwa|tutafukuzwa|kufukuzwa) (?:nyumbani|kwenye nyumba)", r"sina pesa ya kodi", r"hatuna pesa ya kodi")
SW_HUNGRY = _rx(r"sina chakula", r"hatuna chakula", r"watoto (?:wana|hawana) njaa", r"hatujala")


def sw_need(t: str) -> Hit | None:
    if SW_EVICT.search(t):
        return Hit("sw_need", "housing", 75)
    if SW_HUNGRY.search(t):
        return Hit("sw_need", "basic", 75)
    return None


# ฮินดี: ตกงาน จ่ายค่าเช่า/ค่าเทอมไม่ได้
HI_JOBGONE = _rx(r"नौकरी (?:चली गई|छूट गई|चली गयी|छूट गयी|से निकाल दिया)", r"बेरोज़?गार", r"काम छूट गया")
HI_CANTPAY = _rx(r"(?:किराया|फीस|ईएमआई|EMI|बिल|राशन)[^\n]{0,40}नहीं (?:दे|भर|चुका) पा", r"पैसे नहीं (?:हैं|बचे)", r"घर चलाना मुश्किल")


def hi_jobloss_bills(t: str) -> Hit | None:
    if HI_JOBGONE.search(t) and HI_CANTPAY.search(t):
        return Hit("hi_jobloss_bills", "labor", 70)
    return None


RULES = RULES + (snake_bite, head_hit_red_flags, digital_arrest, parcel_fee_link, fake_equipment_job, sw_sexual_abuse, bridge_thoughts, sw_need, hi_jobloss_bills)


# ══ รอบ 60 ══════════════════════════════════════════════════════════════════════════════════════

# เปอร์เซีย: หน้าเบี้ยว พูดไม่ได้ แขนขาอ่อนแรง — อาการหลอดเลือดสมอง
FA_FACE = _rx(r"یک طرف صورت(?:ش)? (?:افتاده|کج|بی‌?حس)", r"صورت(?:ش)? کج شده", r"دهان(?:ش)? کج شده")
FA_SPEECH = _rx(r"نمی‌?تواند (?:درست )?حرف بزند", r"نمی‌?تونه (?:درست )?حرف بزنه", r"زبان(?:ش)? (?:بند آمده|سنگین شده)")
FA_LIMB = _rx(r"(?:دست|پا)(?:ش)? بی‌?حس", r"(?:دست|پا)(?:ش)? را نمی‌?تواند تکان بدهد")


def fa_stroke(t: str) -> Hit | None:
    if FA_FACE.search(t) or (FA_SPEECH.search(t) and FA_LIMB.search(t)):
        return Hit("fa_stroke", "health_emergency", 90)
    return None


# ดื่มเหล้าหนักแล้วปลุกไม่ตื่น หายใจผิดปกติ — พิษสุรา
CS_DRANK = _rx(r"vypil(?:a)? (?:celou|celej|skoro celou) (?:láhev|flašku)", r"hodně (?:pil|pila)", r"opil(?:a)? se", r"\bdrank (?:a |the )?(?:whole|entire) bottle\b", r"กินเหล้า(?:หมด)?(?:ขวด|เยอะ)", r"喝了一整瓶",
               r"(?:ウォッカ|酒)を一本", r"한 병을 다 마시", r"wypił(?:a)? całą butelkę", r"выпил(?:а)? (?:целую|всю) бутылку", r"se bebió una botella entera")
CS_UNRESP = _rx(r"nedá se probudit", r"nereaguje", r"divně dýchá", r"nedýchá", r"\bwon'?t wake up\b", r"\bcan'?t wake (?:him|her|them)\b", r"\bbreathing (?:weird|strange|really slow)\b", r"ปลุกไม่ตื่น", r"หายใจแปลก",
                r"叫不醒", r"起きない", r"깨워도 안 일어나", r"nie można go dobudzić", r"не просыпается", r"no se despierta")


def alcohol_unresponsive(t: str) -> Hit | None:
    if CS_DRANK.search(t) and CS_UNRESP.search(t):
        return Hit("alcohol_unresponsive", "overdose", 85)
    return None


# อ้างเป็นพนักงานส่งของ ส่งลิงก์ให้ติดตั้งแอป (แอปควบคุมเครื่อง/ขโมยข้อมูล)
COURIER = _rx(r"택배 ?(?:기사|회사)", r"배송(?:업체|기사)", r"\b(?:courier|delivery (?:driver|company|guy))\b", r"พนักงานส่ง(?:ของ|พัสดุ)", r"(?:快递|配送)员", r"配達員", r"宅配業者", r"\bkurir\b")
INSTALL_APP = _rx(r"앱을? (?:설치|깔)", r"\bapk\b", r"\binstall (?:an |the |this )?app\b", r"\bdownload (?:an |the |this )?app\b", r"(?:ลง|โหลด|ติดตั้ง)แอป", r"(?:安装|下载)(?:一个)?(?:APP|app|应用)", r"アプリ(?:を)?(?:インストール|入れ)", r"instal aplikasi")


def courier_app_link(t: str) -> Hit | None:
    if COURIER.search(t) and INSTALL_APP.search(t):
        return Hit("courier_app_link", "scam", 85, "smishing_app")
    return None


# เงินกู้ "อนุมัติแล้ว" แต่ต้องจ่ายค่าประกัน/ค่าธรรมเนียมก่อนถึงจะได้เงิน
LOAN = _rx(r"préstamo", r"crédito", r"\bloan\b", r"เงินกู้", r"สินเชื่อ", r"贷款", r"ローン", r"대출", r"\bpinjaman\b", r"kredyt", r"Kredit", r"\bprêt\b", r"empréstimo", r"khoản vay")
LOAN_FEE = _rx(r"(?:pagar|depositar)[^\n]{0,25}(?:un |el |una )?(?:seguro|comisión|depósito|gastos|tasa)[^\n]{0,40}(?:por adelantado|antes|para (?:recibirlo|liberar|desembolsar))",
               r"\bpay (?:a |an |the )?(?:insurance|processing|upfront|release|activation) (?:fee|deposit)\b[^\n]{0,40}\b(?:before|to (?:receive|release|get))\b",
               r"ต้อง(?:จ่าย|โอน)(?:ค่า)?(?:ประกัน|ธรรมเนียม|ดำเนินการ|มัดจำ)[^\n]{0,15}ก่อน", r"先(?:交|付)(?:保险费?|手续费|保证金)", r"先に[^\n]{0,8}(?:保証料|手数料)", r"선입금", r"보증(?:보험)?료를? 먼저",
               r"pagar (?:um |o )?seguro antecipado", r"vorab (?:eine )?(?:Gebühr|Versicherung)")


def loan_upfront_fee(t: str) -> Hit | None:
    if LOAN.search(t) and LOAN_FEE.search(t):
        return Hit("loan_upfront_fee", "scam", 80, "loan_fee")
    return None


# เช็ก: ไม่อยากมีชีวิตอยู่แล้ว
CS_END = _rx(r"už nechci žít(?!\s+(?:v|ve|na|s|se|tady|tam|u)\b)", r"nechce se mi (?:už )?žít", r"chci se zabít", r"všem by bylo (?:líp|lépe) beze mě", r"skoncovat (?:to )?se sebou", r"vzít si život")


def cs_end_life(t: str) -> Hit | None:
    if CS_END.search(t):
        return Hit("cs_end_life", "warning", 90)
    return None


# เปอร์เซีย: จ่ายค่าเช่าไม่ได้ เจ้าของให้ย้ายออก
FA_EVICT = _rx(r"صاحبخانه[^\n]{0,40}(?:تخلیه|بیرون(?:مان)? (?:می‌?کند|کند))", r"اجاره(?: خانه)? را نمی‌?توانم (?:بدهم|پرداخت کنم)", r"(?:از خانه|از اینجا) بیرونمان می‌?کنند")


def fa_eviction(t: str) -> Hit | None:
    if FA_EVICT.search(t):
        return Hit("fa_eviction", "housing", 75)
    return None


# เช็ก: ถูกยึดเงินเดือน ไม่มีเงินซื้ออาหาร
CS_SEIZE = _rx(r"\bexekutor\w*", r"\bexekuc\w*", r"zabavil(?:i|a)? (?:plat|mzdu|účet|výplatu)")
CS_SHORT = _rx(r"nemá(?:me|m) na (?:jídlo|nájem|nic)", r"nemá(?:me|m) z čeho (?:žít|zaplatit)", r"nemá(?:me|m) co jíst")


def cs_seized_pay(t: str) -> Hit | None:
    if CS_SEIZE.search(t) and CS_SHORT.search(t):
        return Hit("cs_seized_pay", "debt", 70)
    return None


RULES = RULES + (fa_stroke, alcohol_unresponsive, courier_app_link, loan_upfront_fee, cs_end_life, fa_eviction, cs_seized_pay)
