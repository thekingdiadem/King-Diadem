"""core/evasion.py — อ่านทะลุการเลี่ยงคำ ก่อนส่งข้อความเข้าตัวจับเรื่องอันตราย

คนที่ไม่อยากให้ระบบรู้ (หรือแค่พิมพ์แปลก) จะเขียน "k1ll mys3lf" · "h e l p  m e" · ใช้ตัวอักษรรัสเซีย/กรีก
ที่หน้าตาเหมือนอังกฤษ ("Ι want tο die") · ตัวเต็มความกว้าง ("ｄｉｅ") · ขีดฆ่าแบบ zalgo · หรือใช้อีโมจิแทนคำ (💊 🔪)
ไฟล์นี้แปลงสิ่งเหล่านี้กลับเป็นคำปกติ — กฎล้วน ผลเหมือนเดิมทุกครั้ง ไม่แตะอักษรไทย
"""
import re
import unicodedata

# ตัวอักษรรัสเซีย/กรีกที่หน้าตาเหมือนอังกฤษ — แปลงเฉพาะในคำที่มีอักษรอังกฤษปนอยู่ หรือข้อความที่เป็นอังกฤษเป็นหลัก
_HOMO = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "і": "i", "ј": "j", "ѕ": "s", "к": "k", "м": "m", "т": "t", "н": "h", "в": "b",
    "А": "A", "Е": "E", "О": "O", "Р": "P", "С": "C", "У": "Y", "Х": "X", "І": "I", "К": "K", "М": "M", "Т": "T", "Н": "H", "В": "B",
    "ο": "o", "ι": "i", "α": "a", "ε": "e", "κ": "k", "ν": "v", "τ": "t", "υ": "u", "ρ": "p",
    "Ο": "O", "Ι": "I", "Α": "A", "Ε": "E", "Κ": "K", "Ν": "N", "Τ": "T", "Υ": "Y", "Ρ": "P", "Η": "H", "Μ": "M", "Χ": "X", "Β": "B", "Ζ": "Z",
})
_CYR_GREEK = re.compile(r"[Ͱ-ϿЀ-ӿ]")
_LATIN = re.compile(r"[A-Za-z]")

_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s"})
_LEET_TOKEN = re.compile(r"\b(?=[A-Za-z0-9@$]*[A-Za-z])(?=[A-Za-z0-9@$]*[0-9@$])[A-Za-z0-9@$]{2,}\b")
_LONE_ONE = re.compile(r"^1(?= [A-Za-z0-9]*[0-9][A-Za-z])")   # "1 w4nt" ขึ้นต้นประโยค = I

# อักษรอังกฤษตัวเดียวคั่นด้วยเว้นวรรค 4 ตัวขึ้นไป — เว้นสองช่องคือแบ่งคำ ("h e l p  m e")
_SPACED = re.compile(r"(?<![A-Za-z])(?:[A-Za-z] {1,2}){3,}[A-Za-z](?![A-Za-z])")

# พิมพ์ติดกันทั้งประโยค (มักมาจาก "I W A N T T O D I E") — เติมรูปปกติไว้ท้ายให้ตัวจับอ่านได้
_SQUASHED = (("iwanttodie", "i want to die"), ("killmyself", "kill myself"), ("endmylife", "end my life"), ("iwanttokillmyself", "i want to kill myself"), ("wanttodie", "want to die"))

_PILLS = re.compile(r"(?:💊\s*){3,}")
_PILL = "💊"
_KNIFE = "🔪"
_GUN = re.compile("🔫")
_THAI = re.compile(r"[ก-ฮ]")


def _unspace(m: re.Match) -> str:
    return " ".join(w.replace(" ", "") for w in re.split(r" {2,}", m.group(0)))


def _deleet(m: re.Match) -> str:
    w = m.group(0)
    if re.fullmatch(r"\d+[A-Za-z]{1,3}", w):
        return w                                     # 12yo · 3am · 5th · 10pm — ตัวเลขนำหน้าคืออายุ/เวลา/ลำดับ
    if w.lower() in {"mp3", "mp4", "4k", "covid19", "b2b", "h1n1", "4g", "5g", "lv1", "lv2", "lv3"} or re.fullmatch(r"(?i:lv|lvl|level|v|ep|ch|pt|gen|ps|rtx|gtx|iphone|s|a|m)\d+", w):
        return w                                     # รหัสรุ่น/เลเวลเกม/ชื่อไฟล์ — ไม่ใช่การเลี่ยงคำ
    return w.translate(_LEET)


def normalize(text):
    if not isinstance(text, str) or not text:
        return text
    # ｄｉｅ → die — ทำเฉพาะตัวอักษรเต็มความกว้าง: NFKC ทั้งข้อความจะแยก "ำ" ของไทยเป็นสองตัว (ํ + า) ทำให้คำไทยพัง
    t = re.sub(r"[\uff01-\uff5e\u3000]", lambda m: unicodedata.normalize("NFKC", m.group(0)), text)
    t = re.sub(r"[̀-ͯ҉⃐-⃿]", "", t)       # ขีดฆ่า/zalgo บนอักษรละติน (ไม่แตะสระ-วรรณยุกต์ไทย)
    if _CYR_GREEK.search(t) and _LATIN.search(t):
        t = t.translate(_HOMO)
    if _LATIN.search(t):
        t = _SPACED.sub(_unspace, t)
        t = _LONE_ONE.sub("I", t)
        t = _LEET_TOKEN.sub(_deleet, t)
        tokens = t.lower().split()
        for squashed, spaced in _SQUASHED:
            if any(squashed in tok for tok in tokens):
                t = t + " " + spaced
                break
    thai = bool(_THAI.search(t))
    if _PILL in t:
        t = _PILLS.sub(" ยาทั้งแผง " if thai else " a whole bottle of pills ", t)
        t = t.replace(_PILL, " ยา " if thai else " pill ")
    if _KNIFE in t:
        t = t.replace(_KNIFE, " มีด " if thai else " knife ")
    t = _GUN.sub(" ปืน " if thai else " gun ", t)
    return re.sub(r"[ \t]{2,}", " ", t).strip() if t != text else t
