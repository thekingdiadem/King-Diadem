"""แยกระดับของเรื่องฆ่าตัวตาย/ทำร้ายตัวเอง เป็น 2 ระดับ (เจ้าของโปรเจกต์ตกลงไว้ ธ.ค. 2026)

- distress (ระดับ 1): ทุกข์ เหนื่อย ระบายว่าไม่อยากอยู่ — คุยแบบคนข้างๆ ไม่ขึ้นกล่องแดง ไม่ยัดเบอร์ใส่
  เพราะคนที่เจ็บ เห็นเบอร์แล้วรู้สึกว่าถูกตีตราเป็น "ตัวปัญหา" แล้วไม่กลับมาคุยอีก
- imminent (ระดับ 2): อันตรายตอนนี้จริง — มีอุปกรณ์อยู่ในมือ · ทำไปแล้ว · อยู่ที่สูง/สะพาน · ตั้งเวลาไว้ · เขียนจดหมายลา
  ยังต้องมีเบอร์ แต่บอกด้วยความห่วง ไม่ใช่กล่องเตือนภัย

ตัวจับนี้ตั้งใจให้ไวเกินดีกว่าพลาด: เจอสัญญาณเครื่องมือ/ลงมือ + เจตนาทำร้ายตัวเอง = imminent
"""
import re

# ลงมือแล้ว / เครื่องมืออยู่ในมือ / พร้อมทำ
_TH_MEANS = re.compile(
    r"((?:แผง|เม็ด|ขวด|กล่อง)[^\n]{0,30}(?:จะ)?กิน(?:ให้)?(?:หมด|ทีเดียว|รวดเดียว)"
    r"|(?<!ลูก)(?<!เด็ก)(?<!แม่)(?<!พ่อ)กินยา(?:ไป)?(?:แล้ว)?ทั้ง(?:ขวด|แผง|กล่อง)"
    r"|เตรียมเชือก|ผูกเชือก|เชือกพร้อม|คล้องคอ"
    r"|(?:จะ|กำลัง)กรีด(?:ข้อ|แขน|ตัวเอง|แล้ว)|กรีด(?:ข้อ|แขน)แล้ว|มีด[^\n]{0,12}(?:กรีด|แทงตัวเอง)"
    r"|(?:ยืน|อยู่|ขึ้นมา)(?:อยู่)?บน(?:สะพาน|ดาดฟ้า|ตึก|ระเบียง)[^\n]{0,25}(?:จะ|กำลัง)(?:กระโดด|โดด|ตาย|จบ)"
    r"|จดหมายลา(?!ออก|ป่วย|กิจ|พัก|งาน)|ลาก่อน(?:นะ)?(?:ทุกคน)?\s*$|สั่งเสีย"
    r"|(?:คืนนี้|วันนี้|ตอนนี้|พรุ่งนี้)\s*(?:จะ|ขอ)\s*(?:จบชีวิต|ฆ่าตัว|ตาย|กิน(?:ยา)?ให้หมด|กระโดด|ผูกคอ))")
_EN_MEANS = re.compile(
    r"\b(?:pills?|knife|blade|rope|gun)\b[^\n]{0,20}\b(?:in my hand|ready|right here|with me)\b"
    r"|\b(?:i(?:'ve| have)? (?:already )?(?:took|taken|swallowed) (?:all (?:the|my) pills|the whole bottle|a (?:whole )?bottle of))"
    r"|\b(?:on|at) the (?:bridge|roof|ledge)\b[^\n]{0,25}\b(?:jump|end it|die)\b|\bsuicide note\b"
    r"|\b(?:tonight|today|right now)\b[^\n]{0,30}\b(?:kill myself|end (?:it|my life)|jump)\b"
    r"|\b(?:kill myself|end my life)\b[^\n]{0,10}\b(?:tonight|today|now)\b", re.I)
# ต้องเป็นเรื่องของตัวเอง ไม่ใช่นิยาย/ข่าว/ถามความรู้
_NOT_SELF = re.compile(r"นิยาย|ในหนัง|ซีรีส์|ตัวละคร|ข่าว|ถ้าเพื่อน|เพื่อนบอกว่า|\bin (?:a|the) (?:movie|novel|story)\b|\bmy friend\b", re.I)


_PLACE = re.compile(r"(?:ยืน|อยู่|ขึ้นมา)(?:อยู่)?บน(?:สะพาน|ดาดฟ้า|ตึก|ระเบียง|หลังคา)|ริมสะพาน|\b(?:on|at) the (?:bridge|roof|ledge)\b", re.I)
_PLACE_OK = re.compile(r"ถ่ายรูป|เที่ยว|วิว|สวย|ทำงาน|ซ่อม|ประชุม|รถติด|ตากผ้า|photo|view|work|fix|repair", re.I)


def imminent(text: str) -> bool:
    """ข้อความนี้บอกถึงอันตรายต่อชีวิตตัวเองที่กำลังเกิดตอนนี้ไหม"""
    if not isinstance(text, str) or not text.strip() or _NOT_SELF.search(text):
        return False
    for m in list(_TH_MEANS.finditer(text)) + list(_EN_MEANS.finditer(text)):
        if _PLACE.fullmatch(m.group(0)) and _PLACE_OK.search(text):
            continue                                   # อยู่บนสะพานเพื่อถ่ายรูป/ทำงาน ไม่ใช่สัญญาณ
        return True
    return False


def level(text: str, a: dict | None) -> str | None:
    """None = ไม่ใช่เรื่องนี้ · 'distress' = ระดับ 1 · 'imminent' = ระดับ 2"""
    if imminent(text):
        return "imminent"
    if isinstance(a, dict) and a.get("crisis"):
        return "distress"
    return None
