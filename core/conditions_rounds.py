"""กฎแบบเงื่อนไขจากข้อสอบปิดตารอบ 41–50 — แยกไฟล์จาก core/conditions.py ที่รอบ 30–40 กำลังแก้อยู่ จะได้ไม่ชนกัน

หลักเดียวกับ core/conditions.py: แนวคิด 2–3 กลุ่มต้องเจอพร้อมกัน + ข้อยกเว้นที่ชัด · คืน Hit แบบเดียวกัน
core/conditions.check() เรียกกฎในไฟล์นี้ต่อท้ายกฎเดิม · กรณีที่ต้องจับและต้องไม่จับอยู่ใน tests/corpus/rounds_41_50.tsv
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
