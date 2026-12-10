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
