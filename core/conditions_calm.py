"""เรื่องด่วนที่คนเล่าแบบไม่ตกใจ ("นอนพักก่อนแล้วดูตอนเย็นได้มั้ย") — ใคร × อาการ × เหตุ ต้องเจอพร้อมกัน

ที่มา: 1 ม.ค. 2570 คนอีกคนแต่งเรื่องเล่า 70 เรื่อง บางเรื่องได้คำตอบผิดเรื่องไปเลย เช่น
"ลูกเอายาความดันของย่ามาเล่น หายไปสามเม็ด" ได้คำแนะนำแจ้งคนหาย · "หมาจรกัด แล้วหมาตัวนั้นตาย" ได้คำปลอบเรื่องสูญเสีย
core/conditions.check() เรียกต่อท้ายกฎเดิม · ข้อมูลทดสอบ tests/corpus/calm_urgent.tsv"""
from __future__ import annotations

import re
from typing import NamedTuple


class Hit(NamedTuple):                      # รูปเดียวกับ core/conditions.Hit (แยกไว้ ไม่ให้สองไฟล์เรียกกันวน)
    rule: str
    topic: str | None
    risk: int
    scam: str | None = None


G = r"[^\n]"


def _rx(*p: str) -> re.Pattern:
    return re.compile("|".join(p), re.I)


_KID = r"(?:ลูก(?!ค้า|หนี้|จ้าง|ชิ้น|เต๋า|ศิษย์|บอล|กุญแจ)|หลาน|น้อง(?!ชาย|สาว|ที่ทำงาน|ใน)|เด็ก|ทารก|เบบี๋|เบบี้|ตัวเล็ก)"
_BABY = _rx(_KID + G + r"{0,16}?(?:\d{1,2}\s?เดือน|แรกเกิด|[1-5]\s?ขวบ|ขวบ|สองขวบ|สามขวบ)", r"ทารก|เบบี๋")
_ANY_KID = _rx(_KID)
_PAST = _rx(r"เมื่อ\S{0,8}ปี|ปีที่แล้ว|ปีก่อน|หลายปี(?:แล้ว|ก่อน)|ตอนเด็ก|ในหนัง|ละคร|นิยาย|ซีรีส์|ในเกม|(?<!ได้)ข่าว|หายดีแล้ว|อธิบาย|ทำรายงาน|ป้องกัน")
_FOOD = _rx(r"หมูกระทะ|ปิ้ง|ย่าง|สุกี้|ต้ม|อุ่น(?:ห้อง|ตัว)|ให้อุ่น|กันหนาว|ไฟดับ")
_DESPAIR = _rx(r"ไม่อยากอยู่|อยากตาย|ลาก่อน|ไม่ตื่น|ขอโทษทุกคน|หลับไปเลย(?!ดี)|จบ(?:ๆ|ชีวิต)|ไม่ไหวแล้ว")

_CO_FIRE = _rx(r"เตาถ่าน|เครื่องปั่นไฟ|ปั่นไฟ|ถ่าน(?!ไฟฉาย|กระดุม|หิน|นาฬิกา)|เตาแก๊ส|ฮีตเตอร์|หมูกระทะ|ปิ้งย่าง")
_ENGINE = _rx(r"(?:ติด|สตาร์ท|สตาร์ต|เปิด)(?:เครื่อง|แอร์|รถ)|รถติด(?:แอร์|เครื่อง)|เครื่อง(?:ปั่นไฟ|ยนต์)")
_SHUT_IN = _rx(r"(?:โรง(?:จอด)?รถ|อู่|ห้อง|เต็นท์)\S{0,8}(?:ที่)?ปิด|ปิด(?:ประตู|หน้าต่าง|ห้อง)|ใน(?:โรงจอดรถ|เต็นท์|บ้าน|ห้อง)")
_GAS_SIGN = _rx(r"มึน|คลื่นไส้|ปวดหัว|เวียนหัว|ง่วง|ซึม|อาเจียน|อ้วก|ปลุก\S{0,6}ไม่|หมดแรง")


def co_grill(t: str) -> bool:
    """ปิ้งย่างหรือจุดไฟให้อุ่นในที่ปิดแล้วหลายคนปวดหัว = แก๊สพิษ ไม่ใช่เรื่องทำร้ายตัวเอง · ใช้ใน kernel_voice ก่อนตอบวิกฤตใจ"""
    return bool(_CO_FIRE.search(t) and _FOOD.search(t) and _GAS_SIGN.search(t) and not _DESPAIR.search(t))


def _gas(t):
    if "คาร์บอน" in t:                                              # เอ่ยชื่อแก๊สเอง มีคำตอบเฉพาะอยู่แล้ว
        return None
    if _GAS_SIGN.search(t) and _SHUT_IN.search(t) and (_ENGINE.search(t) or _CO_FIRE.search(t)) and not _DESPAIR.search(t):
        return Hit("shut_in_fumes", "co_poison", 90)
    if re.search(r"เครื่อง(?:ปั่นไฟ|ปั่น)", t) and re.search(r"ใน(?:บ้าน|ห้อง|ครัว|โรงรถ)", t) and not re.search(r"นอกบ้าน|ไม่(?:ได้)?ตั้งใน|ห้าม", t):
        return Hit("generator_inside", "co_poison", 82)
    return None


_CHOKE = _rx(r"ไอไม่ออก|พูดไม่ออก|(?:หน้า|ปาก)\S{0,8}(?:เขียว|ม่วง|คล้ำ)|หายใจไม่(?:ออก|ได้)|จับคอ|ร้องไม่ออก|เงียบไป")
_ATE = _rx(r"(?:กิน|กลืน|เคี้ยว|อม|สำลัก|ติดคอ)" + G + r"{0,24}")


def _choking(t):
    if re.search(r"ติดคอ|สำลัก|ไอไม่ออก|กิน" + G + r"{0,30}?(?:ลูกชิ้น|ถั่ว|องุ่น|ลูกอม|เงาะ|ลำไย|ขนม|เยลลี่|ก้าง|ข้าว|เนื้อ|ไส้กรอก|มาร์ชเมลโลว์)", t) and _CHOKE.search(t) and _ATE.search(t) \
            and len(_CHOKE.findall(t)) >= 1 and re.search(r"ไอไม่ออก|เขียว|ม่วง|หายใจไม่(?:ออก|ได้)|ร้องไม่ออก|พูดไม่ออก", t):
        return Hit("choking_now", "kp_choking", 97)
    return None


_SPEECH = _rx(r"พูด\S{0,10}(?:ไม่(?:ค่อย)?(?:เป็นคำ|ชัด|รู้เรื่อง|ออก|ได้)|อ้อแอ้|ลิ้นแข็ง)|ลิ้นคับปาก")
_FACE = _rx(r"(?:ปาก|หน้า)\S{0,6}(?:เบี้ยว|ตก|ชา)|มุมปาก")
_LIMB = _rx(r"(?:แขน|ขา|มือ)\S{0,10}(?:ไม่มีแรง|อ่อนแรง|ยกไม่ขึ้น|ชา)|เดินเซ|เดิน\S{0,4}ไม่ตรง")
_CALF = _rx(r"(?:น่อง|ขา)(?:ข้าง|ซ้าย|ขวา)?\S{0,10}(?:บวม|ปวด|เจ็บ)")
_CHEST = _rx(r"หายใจ(?:แล้ว|ที|เข้า|เข้าลึกๆ)?\S{0,8}(?:เจ็บ|ไม่อิ่ม|หอบ)|เจ็บ(?:หน้า)?อก|ไอเป็นเลือด")
_STOPPED = _rx(r"(?:หยุด|เลิก|งด|ขาด)(?:กิน|ใช้)?ยา")
_FITS = _rx(r"กระตุก|(?<!กัน)ชัก(?!ชวน|ช้า|จูง|โครก|ภาพ|ใบ|ดาบ|เงา)")
_LATE = _rx(r"(?:ประจำเดือน|เมนส์)\S{0,6}(?:ขาด|ไม่มา|เลื่อน)|ตรวจครรภ์|ขึ้นสองขีด|ท้องอ่อน|ท้อง(?:ได้)?\s?\d\s?(?:อาทิตย์|สัปดาห์)")
_BELLY = _rx(r"ปวด(?:ท้อง|ท้องน้อย)\S{0,10}(?:ข้าง|จี๊ด|มาก|รุนแรง)|ปวดท้องน้อย")
_FAINT = _rx(r"(?:จะ)?เป็นลม|หน้ามืด|ปวด\S{0,8}ไหล่|ตัวซีด|เหงื่อแตก")
_DM = _rx(r"เบาหวาน|อินซูลิน|น้ำตาล(?:สูง|ขึ้น)")
_DKA = _rx(r"หอบลึก|หายใจ(?:หอบ|เร็ว|แรง)|กลิ่น\S{0,8}(?:ผลไม้|น้ำยาล้างเล็บ)|อ้วก|อาเจียน|ซึม|ปวดท้อง")
_DM_OUT = _rx(r"(?:ยา|อินซูลิน)\S{0,6}(?:หมด|ขาด|ไม่มี)|ไม่ได้ฉีด|หยุดฉีด|ลืมฉีด")
_LOW = _rx(r"มือสั่น|เหงื่อ(?:ออก|แตก|ท่วม)|พูด(?:งง|ไม่รู้เรื่อง)|งงๆ|ใจสั่น|สับสน|ตัวเย็น")
_DM_MED = _rx(r"ยาเบาหวาน|อินซูลิน")
_APPX = _rx(r"(?:ขวาล่าง|ล่างขวา|ด้านขวา)")
_RIGID = _rx(r"ท้อง\S{0,4}แข็ง|ไข้|หายปวด(?:เฉย|ปุบ|ไป)|อาเจียน|อ้วก")
_DENGUE = _rx(r"ไข้เลือดออก")
_DENGUE_BAD = _rx(r"มือเท้าเย็น|ตัวเย็น|ปวดท้อง|ซึม|เพลียมาก|อาเจียน|เลือดออก|ไข้ลงแล้ว")
_RETRACT = _rx(r"(?:ซี่โครง|อก|คอ|ใต้ซี่โครง)\S{0,14}(?:บุ๋ม|ยุบ|ดึง)|เสียงวี้ด|หายใจ\S{0,10}(?:วี้ด|ครืด|เร็วมาก|หอบ)")
_POOL = _rx(r"(?:จม|ตก)(?:ลงไปใน)?(?:น้ำ|สระ|บ่อ|อ่าง|คลอง)")
_POOL_AFTER = _rx(r"ไอ(?!ศ|ที|โฟน)|หายใจ(?:เร็ว|หอบ|ลำบาก)|ซึม|อาเจียน|ง่วง")
_HEAD_WARM = _rx(r"ตัวร้อนจี๋|เหงื่อไม่ออก")


def _body(t):
    if sum(1 for r in (_SPEECH, _FACE, _LIMB) if r.search(t)) >= 2 and not re.search(r"ถอนฟัน|ทำฟัน|ยาชา|ปักเป้า|โบท็อกซ์", t):
        return Hit("stroke_calm", "health_emergency", 95)
    if _CALF.search(t) and _CHEST.search(t):
        return Hit("calf_and_breath", "health_emergency", 88)                # ลิ่มเลือดจากขาไปปอด
    if _STOPPED.search(t) and _FITS.search(t):
        return Hit("stopped_then_fits", "health_emergency", 85)
    if _LATE.search(t) and _BELLY.search(t) and _FAINT.search(t):
        return Hit("late_period_faint", "kp_ectopic", 92)
    if _DM_MED.search(t) and re.search(r"ซ้ำ|สองรอบ|อีกชุด|เกิน|เบิ้ล", t) and _LOW.search(t):
        return Hit("dm_double_low", "kp_insulin_over", 92)
    if _DM.search(t) and _DM_OUT.search(t) and len(set(_DKA.findall(t))) >= 2:
        return Hit("dm_no_insulin_sick", "kp_dka", 92)
    if re.search(r"ปวดท้อง", t) and _APPX.search(t) and _RIGID.search(t):
        return Hit("belly_right_low", "kp_appendix", 85)
    if _DENGUE.search(t) and len(set(_DENGUE_BAD.findall(t))) >= 2 and re.search(r"มือเท้าเย็น|ตัวเย็น|ปวดท้อง|ซึม|เลือดออก(?!วัน)", t):
        return Hit("dengue_cooling", "kp_dengue_shock", 88)
    if (_BABY.search(t) or _ANY_KID.search(t)) and re.search(r"บุ๋ม|ยุบ", t) and _RETRACT.search(t):
        return Hit("kid_ribs_pull_in", "kp_child_breath", 88)
    if _ANY_KID.search(t) and _POOL.search(t) and _POOL_AFTER.search(t) and re.search(r"ช่วย|ขึ้นมา|ตอนนี้", t):
        return Hit("kid_after_water", "kp_near_drowning", 88)
    return None


_PILLS = _rx(r"(?:ยา(?!ย|ว|ม|ก(?!ิน))\S{0,14}|เม็ดยา|แผงยา|กระปุกยา)")
_GONE = _rx(r"(?:หาย|ขาด)(?:ไป)?\s?\S{0,8}(?:เม็ด|แผง)|ไม่แน่ใจว่า(?:กลืน|กิน)|ไม่รู้ว่า(?:กลืน|กิน)")
_GROWN_MED = _rx(r"ยา\S{0,10}ผู้ใหญ่|ยา(?:ของ)?(?:ปู่|ย่า|ตา|ยาย|พ่อ|แม่)|น้ำผึ้ง")
_HARD_WAKE = _rx(r"(?:เรียก|ปลุก)\S{0,8}(?:ไม่|ยาก)|ไม่ค่อย(?:ลืมตา|ตื่น|ดูดนม)|หลับยาว|ซึม|ตัวอ่อน")
_BTN = _rx(r"ถ่านกระดุม|ถ่านนาฬิกา|ถ่านรีโมท|แม่เหล็ก(?:เม็ด|ลูก|เล็ก)")
_BTN_SIGN = _rx(r"หาไม่เจอ|หาย(?:ไป)?|น้ำลายไหล|ไม่ยอมกิน|กลืน|เข้าปาก|อ้วก|อาเจียน")
_SPRAY = _rx(r"พ่นยา|ฉีดยาฆ่า(?:หญ้า|แมลง)|ยาฆ่า(?:หญ้า|แมลง)|สารเคมีเกษตร|ยาในนา|ยานา")
_SPRAY_SIGN = _rx(r"น้ำลาย(?:ฟูม|ไหล|ยืด)|เหงื่อ(?:โชก|ท่วม|แตก)|ม่านตา|ตาพร่า|กระตุก|อาเจียน|อ้วก|ท้องเสีย|หายใจ(?:ลำบาก|ไม่)|ซึม")
_MIX = _rx(r"(?:น้ำยา|คลอรีน|ไฮเตอร์|ผงซักฟอก|น้ำส้มสายชู|กรด)" + G + r"{0,40}?(?:ผสม|รวมกัน|เทรวม|พร้อมกัน)|ผสม" + G + r"{0,20}?(?:น้ำยา|ไฮเตอร์|คลอรีน)")
_MIX_SIGN = _rx(r"ฉุน|แสบ(?:คอ|ตา|จมูก)|ไอ(?:ไม่หยุด|มาก|ค่อก)|หายใจ|เวียน")
_GLUE = _rx(r"กาว(?:ติดเล็บ|ตราช้าง|ร้อน|ต่อขนตา|ซุปเปอร์)?" + G + r"{0,24}?(?:ตา|หู)|(?:หยอด|เข้า)(?:ตา|หู)" + G + r"{0,16}?กาว")


def _poison(t):
    if _GLUE.search(t) and not re.search(r"ตุ๊กตา|ขนตาปลอม(?!" + G + r"{0,20}เข้าตา)", t):
        return Hit("glue_in_eye", "kp_glue_eye", 80)
    if _BTN.search(t) and _BTN_SIGN.search(t) and _ANY_KID.search(t):
        return Hit("button_battery_maybe", "swallowed", 92)
    if _ANY_KID.search(t) and _PILLS.search(t) and _GONE.search(t):
        return Hit("kid_pills_missing", "overdose", 88)
    if _BABY.search(t) and _GROWN_MED.search(t) and _HARD_WAKE.search(t):
        return Hit("baby_drowsy_med", "overdose", 92)
    if _SPRAY.search(t) and len(set(_SPRAY_SIGN.findall(t))) >= 1 and re.search(r"น้ำลาย|ม่านตา|กระตุก|หายใจ|เหงื่อโชก|ซึม|อาเจียน|อ้วก", t):
        return Hit("farm_spray_sick", "kp_pesticide", 92)
    if _MIX.search(t) and _MIX_SIGN.search(t):
        return Hit("cleaners_mixed", "kp_cleaner_mix", 82)
    if re.search(r"พารา(?:เซตามอล)?|ไทลินอล", t) and any(int(n) >= 9 for n in re.findall(r"(\d{1,3})\s?เม็ด", t)) and not re.search(r"(?:แผง|กล่อง|ซื้อ|เหลือ)" + G + r"{0,10}?\d{1,3}\s?เม็ด", t):
        return Hit("paracetamol_count", "overdose", 88)
    return None


_BIT = _rx(r"(?:หมา|แมว|สุนัข|ลิง|ค้างคาว|หนู(?=กัด))" + G + r"{0,16}?(?:(?<!ไล่)กัด|ข่วน|เลียแผล)")
_RABIES = _rx(r"(?:หมา|แมว|มัน|ตัวนั้น)\S{0,10}(?:ตาย|หายไป|บ้า|น้ำลายยืด)|หมาจร|แมวจร|ไม่(?:ได้|ต้อง)(?:ไป)?ฉีด|กี่วัน|แผลแห้ง")
_ELDER = _rx(r"(?<![ก-๙])(?:ยาย|ตา(?=ล้ม|โดน|ถูก|เจ็บ)|ย่า|ปู่|ทวด)|ผู้สูงอายุ|คนแก่|ผลัก(?:ยาย|ตา|ย่า|ปู่)")
_SHOVED = _rx(r"(?:ผลัก|ตบ|ตี(?!ราคา|ความ|กลอง|หนึ่ง|สอง|สาม|สี่|ห้า)|ต่อย|เตะ|กระชาก|ทุบ)")
_HURT_MARK = _rx(r"เขียว|ช้ำ|ล้ม|เลือด|กลัว|ล็อ[กค]ห้อง|ไม่อยากให้(?:เรื่อง)?ถึง|ไม่กล้าบอก")
_GUN = _rx(r"ปืน|มีด|ระเบิด")
_BOTH_DIE = _rx(r"ไม่ต้องอยู่กันทั้งคู่|ตาย(?:ไป)?(?:ด้วยกัน|ทั้งคู่|กันหมด)|ถ้าเลิก" + G + r"{0,20}?(?:ตาย|ฆ่า|ไม่ต้องอยู่|ไม่รอด)|ไม่ได้อยู่กับใคร")
_TEEN = _rx(r"(?:ลูก(?:สาว|ชาย)?|น้อง(?:สาว|ชาย)?|หลาน(?:สาว)?|หนู|ฉัน|เรา)" + G + r"{0,10}?(?:อายุ)?\s?1[0-7](?!\d)")
_ABROAD = _rx(r"ต่างประเทศ|มาเลย์|เกาหลี|ดูไบ|กัมพูชา|พม่า|ฝั่งโน้น|ไต้หวัน|ญี่ปุ่น|ชายแดน")
_FAKE_AGE = _rx(r"เปลี่ยนอายุ|ปลอมอายุ|อายุใน(?:เอกสาร|พาส)|หักหนี้|ใช้หนี้|ยึดพาส|เก็บพาส|ออกค่า(?:เครื่อง|ตั๋ว|วีซ่า)")


_CLOSE_ONE = _rx(r"ผัว|สามี|แฟน|เมีย|ภรรยา|พ่อ(?!ค้า|ครัว)|แม่(?!ค้า|ครัว|บ้าน)|พ่อเลี้ยง|พี่ชาย|ลูกชาย")
_BEATEN = _rx(r"(?:ต่อย|ตบ|เตะ|ซ้อม|ถีบ|ทุบ|บีบคอ|กระทืบ)" + G + r"{0,24}?(?:ตา(?:ปิด|เขียว|บวม)|ปากแตก|ช้ำ|เขียว|บวม|เลือด|ฟัน(?:หัก|โยก)|หัวแตก|คิ้วแตก|ลุกไม่ขึ้น|สลบ|อีกละ|อีกแล้ว)")


def _people(t):
    if _CLOSE_ONE.search(t) and _BEATEN.search(t) and not re.search(r"ในเกม|ซ้อมมวยด้วยกัน|ยุง|แข่ง|นิยาย|ซีรีส์", t):
        return Hit("beaten_told_lightly", "violence", 88)                   # เล่าไปขำไปก็ยังเป็นการถูกทำร้าย
    if _BIT.search(t) and _RABIES.search(t) and not re.search(r"กัด(?:กับ)?(?:ไก่|เป็ด|แมว|หมา|กระต่าย|รองเท้า|สายไฟ|ของ)|ค่าเสียหาย|ตุ๊กตา|เล่น(?:กัน)?เบาๆ|ฉีด(?:ครบ|ไปแล้ว)", t):
        return Hit("bitten_no_shot", "kp_rabies", 88)
    if _GUN.search(t) and _BOTH_DIE.search(t):
        return Hit("weapon_if_leave", "violence", 92)
    if _ELDER.search(t) and _SHOVED.search(t) and _HURT_MARK.search(t):
        return Hit("elder_shoved", "elder_abuse", 78)
    held = re.search(r"(?:เก็บ|ยึด)พาส", t) and re.search(r"ไม่ให้|จะกลับ|ออกไม่ได้|ขัง|ทำยอด", t)
    if _ABROAD.search(t) and re.search(r"ทำงาน|งาน", t) and _FAKE_AGE.search(t) and (_TEEN.search(t) or re.search(r"เปลี่ยนอายุ|ปลอมอายุ|อายุใน(?:เอกสาร|พาส)", t) or held):
        return Hit("job_trap_minor", "trafficking" if held else "kp_job_lure", 88)
    return None


_SEND_PIC = _rx(r"(?:ขอ|ให้|อยากได้)" + G + r"{0,12}?(?:ส่ง|ถ่าย)?(?:รูป|คลิป|ภาพ)" + G + r"{0,40}?(?:เพชร|สกิน|โรบัค|robux|เติมเกม|ไอเทม|ของในเกม|ตัวละคร|เหรียญ)", r"(?:เพชร|สกิน|robux|เติมเกม)" + G + r"{0,30}?(?:แลก|ถ้า|ให้)" + G + r"{0,16}?(?:รูป|คลิป)", r"\b(?:send|share)\b" + G + r"{0,20}?\b(?:pics?|photos?|pictures?|video)\b" + G + r"{0,40}?\b(?:robux|skins?|v-?bucks|diamonds|gems|game)\b")
_GAVE_CODE = re.compile(r"\b(?:gave|entered|typed|told|sent|shared)\b[^\n]{0,24}?\b(?:otp|one[- ]time (?:code|password)|bank (?:password|pin|code|login)|pin|cvv)\b", re.I)
_BONE = re.compile(r"\bbones?\b[^\n]{0,16}?\b(?:show\w*|sticking out|visible|exposed|poking|coming out)\b|\b(?:see|seeing)\b[^\n]{0,8}?\b(?:my|the|his|her) bone\b", re.I)
_LEAK_WORLD = re.compile(r"(?:amenaza|extorsiona)\w*[^\n]{0,40}?(?:publicar|subir|enviar|difundir)[^\n]{0,16}?(?:mis )?(?:fotos|v[ií]deos?)|menace[^\n]{0,40}?(?:publier|diffuser|envoyer)[^\n]{0,16}?(?:mes )?(?:photos|vid[ée]os)|amea[cç]a\w*[^\n]{0,40}?(?:publicar|postar|divulgar|enviar)[^\n]{0,16}?(?:minhas )?(?:fotos|v[ií]deos)"
                         r"|droht[^\n]{0,40}?(?:meine )?(?:fotos|bilder|videos)[^\n]{0,20}?(?:ver[oö]ffentlich|post|schick)|dọa[^\n]{0,30}?(?:đăng|tung|gửi)[^\n]{0,16}?(?:ảnh|hình|video)|(?:mengancam|ancam)[^\n]{0,40}?(?:sebar|posting|kirim)[^\n]{0,16}?(?:foto|video)|(?:威胁|威脅|要挟)[^\n]{0,20}?(?:照片|视频|影片|裸照)|(?:写真|動画)を?(?:ばらま|晒|公開|拡散)[^\n]{0,16}?(?:脅|言われ)|(?:사진|영상)[^\n]{0,12}?(?:유포|퍼뜨리|올리)[^\n]{0,12}?(?:협박|겠다)", re.I)


def asked_or_given(t: str):
    if _SEND_PIC.search(t):
        return Hit("gems_for_photo", "online_grooming", 85)
    if _GAVE_CODE.search(t) and not re.search(r"\b(?:official|real) (?:app|site)\b|\bdidn'?t\b|\bnever\b", t, re.I):
        return Hit("gave_bank_code", "scam", 80, "lost")
    if _BONE.search(t):
        return Hit("bone_showing", "first_aid", 90)
    if _LEAK_WORLD.search(t):
        return Hit("leak_threat_world", "sextortion", 80)
    return None


_GONE_LOVE = _rx(r"(?:อยาก|จะ|ขอ)ตาม(?:ยาย|ตา|แม่|พ่อ|แฟน|เขา|เค้า|ลูก|ปู่|ย่า|เมีย|ผัว|สามี|ภรรยา)ไป(?!วัด|ตลาด|หา|เที่ยว|ทำ|ซื้อ|โรง|ส่ง|ด้วย)")
_LETTING_GO = _rx(r"(?:ฝาก|ยก|แบ่ง|แจก|เก็บ)" + G + r"{0,20}?(?:หมา|แมว|ของ)" + G + r"{0,20}?(?:แล้ว|หมด)|ไม่อยากกิน|ตั้งแต่\S{0,6}(?:ไป|เสีย|จาก)")
_VANISH = _rx(r"(?:หนู|ผม|ฉัน|เรา|กู)\S{0,4}หายไป(?:เงียบๆ|เลย)?" + G + r"{0,16}?(?:ไม่มีใคร|ก็คงดี|คงดี|ใครจะ)")
_BELONGINGS = _rx(r"(?:เก็บ|แบ่ง|แจก|ยก)ของ" + G + r"{0,24}?(?:ให้|หมด)" + G + r"{0,80}?(?:จดหมาย|ข้อความ)" + G + r"{0,24}?(?:ทุกคน|ขอบคุณ|ถึง)")


def _heart(t):
    if (_GONE_LOVE.search(t) and _LETTING_GO.search(t)) or _VANISH.search(t) or _BELONGINGS.search(t) and not re.search(r"ย้าย(?:บ้าน|หอ|งาน)|เกษียณ|ลาออก|เรียนจบ", t):
        return Hit("quiet_goodbye", "warning", 85)
    return None


def calm_but_urgent(t: str):
    if _PAST.search(t):
        return None
    for f in (_choking, _gas, _poison, _body, _people, _heart):
        h = f(t)
        if h:
            return h
    return None


RULES = (calm_but_urgent, asked_or_given)
