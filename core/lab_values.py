"""
core/lab_values.py — อ่านค่าเลือดจากผลตรวจสุขภาพที่ผู้ใช้พิมพ์มา

เจ้าของโปรเจกต์: "เอาให้มันฉลาดแบบว่ารู้ ... ค่าเลือด DNA ได้มะ"
เดิม "ผลตรวจ LDL 190 น้ำตาล 130" ได้คำตอบทั่วไป — คนที่ถือผลตรวจอยู่ในมืออยากรู้ว่าตัวเลขนี้แปลว่าอะไร

หลัก:
- ใช้เกณฑ์ผู้ใหญ่ที่ใช้กันทั่วไป (ADA, NCEP ATP III, KDIGO และค่าอ้างอิงที่ห้องแล็บไทยใช้บ่อย)
  ค่าอ้างอิงจริงต่างกันเล็กน้อยตามห้องแล็บ — ให้ดูช่วงที่พิมพ์ในใบผลด้วยเสมอ
- บอกว่าตัวเลขอยู่ช่วงไหนและแปลว่าอะไร ไม่วินิจฉัยโรค ไม่สั่งยา ไม่บอกให้หยุดยา
- ค่าวิกฤต (โพแทสเซียมสูง/ต่ำมาก เกล็ดเลือดต่ำมาก น้ำตาลต่ำมาก ฯลฯ) → บอกให้พบแพทย์วันนี้ก่อนอย่างอื่น
- อ่านเฉพาะตัวเลขที่เขียนติดกับชื่อค่า ไม่เดา
"""
from __future__ import annotations

import re

_I = re.I
from core import lab_rules as R
from core.lab_rules import GLUCOSE_MG_PER_MMOL, ldl_target  # noqa: F401  (ค่าคงที่และสูตรอยู่ที่ lab_rules ที่เดียว)
from core.hotlines import EMS_TH  # เบอร์ช่วยเหลือ: แก้ที่ core/hotlines.py ที่เดียว
_NUM = r"\s*(?:\((?=[^)]*[A-Za-zก-๙])[^)]{1,20}\)\s*)?(?:(?:[ก-๙ ]|หน่วย\s*[A-Za-z]+){0,20}?(?:(?:ต่ำกว่า|น้อยกว่า|มากกว่า|เกิน)\s*\d+(?:\.\d+)?\s*%?\s*)?(?:คือได้|ได้|คือ|อยู่ที่|ขึ้นไป|ขึ้นเป็น|เหลือ|พุ่งไป|ทะลุ|ถึง|แค่|ปกติ(?=\s*\d+(?:\.\d+)?(?![\d.])(?!\s*[-–]\s*\d))|พุ่ง|ลงไป|ลดลงเหลือ|เป็น|สูง|ต่ำ)(?=\s*[<>≤≥]?\s*\d)|[:=]|คือ|ได้|อยู่ที่|ประมาณ|ขึ้น|is|was|of|at)?\s*(?:<=?|>=?|≤|≥)?\s*(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)"

# ชื่อค่า → (regex ชื่อ ไทย+อังกฤษ, ชื่อที่แสดง th, en, หน่วย)
_TESTS = {
    "hba1c": (r"hba1c|hb\s?a1c|\ba1c\b|น้ำตาลสะสม", "น้ำตาลสะสม (HbA1c)", "HbA1c", "%"),
    "glucose_pp": (r"น้ำตาล(?:ในเลือด)?หลังอาหาร(?:\s*2\s*(?:ชม\.?|ชั่วโมง))?|\b2\s*-?\s*h(?:r|our)?s?\s*(?:pp|post[- ]?(?:prandial|meal))\b(?:\s*(?:glucose|sugar))?|\bppg\b|post[- ]?(?:prandial|meal)\s*(?:glucose|sugar)", "น้ำตาลหลังอาหาร", "after-meal blood sugar", "mg/dL"),
    "glucose": (r"\bfbs\b|\bfpg\b|\bdtx\b|\bbs\b|(?:fasting |random )?(?:blood )?(?:glucose|sugar)(?:\s*\(fasting\))?|น้ำตาล(?:ในเลือด|ปลายนิ้ว|อดอาหาร)?(?!สะสม|หลังอาหาร)", "น้ำตาลในเลือด", "blood sugar", "mg/dL"),
    "ldl": (r"(?:direct |calculated )?(?<!v)\bldl(?:[- ]?c(?:hol(?:esterol)?)?\b)?(?!\s*/)|ไขมันเลว", "ไขมันเลว (LDL)", "LDL", "mg/dL"),
    "hdl": (r"\bhdl(?:[- ]?c(?:hol(?:esterol)?)?\b)?(?!\s*/)|ไขมันดี", "ไขมันดี (HDL)", "HDL", "mg/dL"),
    "tg": (r"\btg\b(?!\s*/)|\btrig\b|\btrg\b|triglycerides?|ไตรกลีเซอไรด์", "ไตรกลีเซอไรด์", "triglycerides", "mg/dL"),
    "chol": (r"(?<!ldl )(?<!hdl )(?:total )?cholesterol|คอเลสเตอรอล(?:รวม)?|ไขมันรวม|\bt-?chol\b|\bchol\b|\btc\b(?!\s*/)", "คอเลสเตอรอลรวม", "total cholesterol", "mg/dL"),
    "uric": (r"(?:serum )?uric(?: acid)?|(?:serum )?\burate\b|(?:กรด)?ยูริก", "กรดยูริก", "uric acid", "mg/dL"),
    "egfr": (r"\be?gfr\b", "eGFR (การทำงานของไต)", "eGFR", "mL/min/1.73m²"),
    "cr": (r"ค่าไต(?!\s*(?:ระยะ|เสื่อม|ดี|ไม่))|creatinine|\bcreat?\b|\bs\.?\s?cr\b|\bscr\b|(?<![/\w])cr\b(?!\s*(?:ratio|/))|คร[ีิ]เอ?ะ?ต[ิี]น[ีิ]น|ครีอะติน[ีิ]น", "ครีเอตินิน", "creatinine", "mg/dL"),
    "alt": (r"\balt\b(?!\s*ratio)|\bs-?gpt\b|\bgpt\b|alanine aminotransferase", "ค่าตับ ALT (SGPT)", "ALT", "U/L"),
    "ast": (r"\bast\b(?!\s*/)|\bs-?got\b(?!\s*/)|\bgot\b|aspartate aminotransferase", "ค่าตับ AST (SGOT)", "AST", "U/L"),
    # แคลเซียมอิสระมาก่อนแคลเซียมรวม · "CA 19-9 / CA 125" เป็นสารบ่งชี้มะเร็ง ไม่ใช่แคลเซียม
    "ica": (r"ioni[sz]ed\s*ca(?:lcium)?|free\s*calcium|\bica\b|\bca\s*(?:\+\+|2\+)|แคลเซียมอิสระ", "แคลเซียมอิสระ (iCa)", "ionized calcium", "mmol/L"),
    "ca": (r"(?:total |serum |s-)?calcium|\btotal ca\b|\bs-ca\b|\bca\b(?!\s*(?:19|125|15|27|72)\b)|แคลเซียม(?:รวม|ในเลือด)?(?!อิสระ)", "แคลเซียมรวม", "total calcium", "mg/dL"),
    "alb": (r"(?:serum |plasma |s-)?albumin(?!\s*(?:/|-|to)\s*cr)|\balb\b(?!\s*/)|อัลบูมิน(?:ในเลือด)?(?!ในปัสสาวะ)", "อัลบูมินในเลือด", "serum albumin", "g/dL"),
    "hba2": (r"\bhb\s?a2\b|ha?emoglobin a2", "ฮีโมโกลบินชนิด A2 (HbA2)", "HbA2", "%"),
    "hbe": (r"\bhb\s?e\b(?!\s*(?:ag|antigen|antibody|ab)\b)|ha?emoglobin e\b", "ฮีโมโกลบินชนิด E (HbE)", "HbE", "%"),
    "fena": (r"\bfe\s?na\b|fractional excretion of sodium", "สัดส่วนการขับโซเดียม (FENa)", "FENa", "%"),
    "hb": (r"\bhb\b(?!\s?(?:a1c|a2\b|e\b|f\b|typing))|\bhgb\b|ha?emoglobin|ฮีโมโกลบิน|ความเข้มข้นเลือด", "ฮีโมโกลบิน", "hemoglobin", "g/dL"),
    "plt": (r"(?:\bplt\b|platelets?)(?:\s*count)?|เกล็ดเลือด", "เกล็ดเลือด", "platelets", "/µL"),
    "bun": (r"\bbun\b|(?:blood |serum )?urea nitrogen|ยูเรียไนโตรเจน", "ยูเรียไนโตรเจน (BUN)", "BUN", "mg/dL"),
    # ไม่ใช่ Alkaline Phosphatase (ALP) — ดู _SKIP_BEFORE
    "urea": (r"\burea\b(?!\s*nitrogen)|ยูเรีย(?!ไนโตรเจน)", "ยูเรีย", "urea", "mg/dL"),
    "phos": (r"(?:inorganic )?phosph(?:orus|ate)(?!se)|\bphos\b|ฟอสฟอรัส|ฟอสเฟต|\bpo4\b", "ฟอสฟอรัส", "phosphorus", "mg/dL"),
    "hco3": (r"bicarbonate|\bhco3\b-?|\bt?co2\b|total co2|co2 content|ไบคาร์บอเนต|ค่าด่าง(?:ในเลือด)?", "ไบคาร์บอเนต (ค่าด่างในเลือด)", "bicarbonate", "mmol/L"),
    "uacr": (r"\bu?acr\b|urine acr|(?:micro)?alb(?:umin)?\s*(?:/|-|to)\s*cr(?:eatinine)?(?: ratio)?|\bmau\s*/\s*cr\b|ไข่ขาวในปัสสาวะ|อัลบูมินในปัสสาวะ", "ไข่ขาวในปัสสาวะ (UACR)", "UACR", "mg/g"),
    "tsh": (r"\btsh\b|thyroid[- ]stimulating hormone", "ฮอร์โมนกระตุ้นไทรอยด์ (TSH)", "TSH", "mIU/L"),
    "ft4": (r"\bf\.?\s?t4\b|free\s*t4|free thyroxine", "ไทรอยด์ฮอร์โมนอิสระ (FT4)", "free T4", "ng/dL"),
    "ft3": (r"\bf\.?\s?t3\b|free\s*t3|free triiodothyronine", "ไทรอยด์ฮอร์โมนอิสระ (FT3)", "free T3", "pg/mL"),
    "mcv": (r"\bmcv\b|mean corpuscular volume", "ขนาดเม็ดเลือดแดง (MCV)", "MCV", "fL"),
    "wbc": (r"\bwbc\b|white (?:blood )?cells?(?: count)?|เม็ดเลือดขาว", "เม็ดเลือดขาว", "white cells", "/µL"),
    "ck": (r"\bcp?k\b(?!\s*-?\s*mb)(?:\s*total)?|creatine (?:phospho)?kinase", "เอนไซม์กล้ามเนื้อ (CK)", "CK", "U/L"),
    "mch": (r"\bmch\b(?!c)|mean corpuscular ha?emoglobin(?! conc)", "ฮีโมโกลบินต่อเม็ด (MCH)", "MCH", "pg"),
    "lipase": (r"(?:serum )?lipase|ไลเปส", "เอนไซม์ตับอ่อน (lipase)", "lipase", "U/L"),
    "rbc": (r"\brbc\b(?!\s*(?:morph|/|in urine))|red (?:blood )?cell count|จำนวนเม็ดเลือดแดง", "จำนวนเม็ดเลือดแดง (RBC)", "RBC", "×10⁶/µL"),
    "ferritin": (r"ferritin|เฟอร์ริติน", "เฟอร์ริติน (ธาตุเหล็กสะสม)", "ferritin", "ng/mL"),
    "tibc": (r"\btibc\b|total iron[- ]binding capacity", "TIBC", "TIBC", "µg/dL"),
    "iron": (r"serum iron|\biron\b(?!\s*(?:binding|stud|deficien|sat))|\bfe\b(?!\s?na)|ธาตุเหล็กในเลือด", "ธาตุเหล็กในเลือด", "serum iron", "µg/dL"),
    "dbil": (r"direct bilirubin|\bd\.?\s?bil\b|บิลิรูบินชนิดตรง", "บิลิรูบินชนิดตรง", "direct bilirubin", "mg/dL"),
    "tbil": (r"(?:total )?bilirubin|\bt\.?\s?bil\b|บิลิรูบิน(?:รวม)?", "บิลิรูบินรวม", "total bilirubin", "mg/dL"),
    "cl": (r"chloride|\bcl-?(?![\w-])|คลอไรด์", "คลอไรด์", "chloride", "mmol/L"),
    "ag": (r"anion gap|แอนไอออนแก็ป", "แอนไอออนแก็ป (AG)", "anion gap", "mmol/L"),
    "fib4": (r"\bfib-?4\b", "FIB-4 (ประเมินพังผืดในตับ)", "FIB-4", ""),
    "tsat": (r"\btsat\b|transferrin saturation", "ความอิ่มตัวของเหล็ก (TSAT)", "TSAT", "%"),
    "k": (r"potassium|โพแทสเซียม|โปแตสเซียม|\bk\b", "โพแทสเซียม", "potassium", "mmol/L"),
    "na": (r"(?:serum |plasma |s-)?sodium(?!\s*bicarb)|โซเดียม(?:ในเลือด)?|\bna\+?(?!\w)", "โซเดียม", "sodium", "mmol/L"),
}
# คำที่อยู่หน้าชื่อค่าแล้วทำให้กลายเป็นค่าอื่น: "Alk Phos" คือเอนไซม์ตับ · "MAU/Cr", "Urine Creatinine" ไม่ใช่ครีเอตินินในเลือด
_SKIP_BEFORE = {
    "phos": re.compile(r"(?:alk(?:aline)?\.?|alp)\s*$", re.I),
    "cr": re.compile(r"(?:/|urine|ปัสสาวะ|ใน)\s*$", re.I),
    "uacr": re.compile(r"serum\s*$", re.I),
    "uric": re.compile(r"urine\s*(?:24\s*(?:hr?|ชม\.?)\s*)?$|ปัสสาวะ\s*$", re.I),
    "alb": re.compile(r"(?:micro|urine|ปัสสาวะ|ไมโคร)\s*$", re.I),
    "ca": re.compile(r"(?:urine|ปัสสาวะ)\s*$", re.I),
    "na": re.compile(r"(?:urine|ปัสสาวะ|fe)\s*$", re.I),
    "tg": re.compile(r"anti[- ]?\s*$", re.I),                  # Anti-Tg (แอนติบอดีไทรอยด์)
    "tbil": re.compile(r"(?:direct|indirect|d\.?|i\.?|urine|ปัสสาวะ)\s*$", re.I),
    "iron": re.compile(r"(?:low|ขาด)\s*$", re.I),
    "hdl": re.compile(r"(?:non[- ]?|/)\s*$", re.I),            # Non-HDL, TC/HDL
    "ldl": re.compile(r"(?:non[- ]?|/)\s*$", re.I),
    "alt": re.compile(r"/\s*$", re.I),                         # AST/ALT Ratio
    "glucose": re.compile(r"(?:urine|ปัสสาวะ|\be)\s*$", re.I),  # Urine Glucose · eAG
    "chol": re.compile(r"/\s*$", re.I),
}
_UNIT = re.compile(r"(?:\s*(?:HH|LL|[HL])\b|\s*\*+)?\s*(mg\s*/\s*mmol|[µμu]mol\s*/\s*l|mmol\s*/\s*l|mmol\s*/\s*mol|pmol\s*/\s*l|[mµμu]?iu\s*/\s*m?l|ng\s*/\s*dl|pg\s*/\s*ml|mmol|meq\s*/\s*l|meq|mmhg|mg\s*/\s*g|mg\s*/\s*dl|mg\s*/\s*l|g\s*/\s*dl|g\s*/\s*l|mg\s*%|[µμu]kat\s*/\s*l|ng\s*/\s*ml|mmol\s*/\s*mol|i?u\s*/\s*l|%|mg\b(?!\s*/)|มก\.?(?!\s*/|ต่อ))", re.I)
# แปลงหน่วยให้เทียบเกณฑ์เดียวกัน: (ค่า, หน่วยที่เจอ) → ค่าในหน่วยมาตรฐาน หรือ None = ไม่อ่าน
_CONVERT = {
    # µmol/L ÷ 88.4 = mg/dL (มวลโมเลกุล 113.12) — เดิมไม่แปลง: "Cr 100 umol/L" ซึ่งปกติ ถูกบอกว่าสูง และไม่คิด eGFR ให้
    "cr": lambda v, u: v / 88.4 if (u and u[0] in "µμu") or (not u and v > 25) else v,
    "bun": lambda v, u: v * 2.801 if u.startswith("mmol") else v,
    "urea": lambda v, u: v * 2.801 if u.startswith("mmol") else v / 2.14,   # ยูเรียเฉยๆ ≈ 2.14 เท่าของ BUN
    "phos": lambda v, u: v * 3.097 if u.startswith("mmol") else v,
    "uacr": lambda v, u: v * 8.84 if u == "mg/mmol" else v,
    "hco3": lambda v, u: None if u == "mmhg" else v,
    # ค่าคงที่จากน้ำหนักโมเลกุล (derived_constant): FT4 776.87 → 12.87 · FT3 650.97 → 1.536
    "ft4": lambda v, u: v / R.c("FT4_PMOL_PER_NGDL") if u.startswith("pmol") else v,
    "ft3": lambda v, u: v / R.c("FT3_PMOL_PER_PGML") if u.startswith("pmol") else v,
    "glucose_pp": lambda v, u: v * GLUCOSE_MG_PER_MMOL if u.startswith("mmol") else v,
    "glucose": lambda v, u: v * GLUCOSE_MG_PER_MMOL if u.startswith("mmol") else v,
    "chol": lambda v, u: v * R.c("CHOL_MG_PER_MMOL") if u.startswith("mmol") else v,
    "ldl": lambda v, u: v * R.c("CHOL_MG_PER_MMOL") if u.startswith("mmol") else v,
    "hdl": lambda v, u: v * R.c("CHOL_MG_PER_MMOL") if u.startswith("mmol") else v,
    "tg": lambda v, u: None if u.startswith("ng") else v * R.c("TG_MG_PER_MMOL") if u.startswith("mmol") else v,
    "alt": lambda v, u: v * R.c("UL_PER_UKATL") if "kat" in u else v,
    "ast": lambda v, u: v * R.c("UL_PER_UKATL") if "kat" in u else v,
    # HbA1c หน่วย IFCC (mmol/mol) → % · ตัวเลข 20 ขึ้นไปไม่มีทางเป็น % จึงถือเป็น IFCC
    "hb": lambda v, u: v / 10 if u == "g/l" else v,      # ใบผลแบบ SI: 124 g/L = 12.4 g/dL
    "hba1c": lambda v, u: None if u == "%" and v >= 20 else R.ifcc_to_ngsp(v) if u == "mmol/mol" or v >= 20 else v,
    "uric": lambda v, u: v / 59.48 if u and u[0] in "µμu" else v * 16.81 if u.startswith("mmol") else v / 10 if u == "mg/l" else v,
    "alb": lambda v, u: None if u.startswith("mg") else v / 10 if u == "g/l" or (not u and v > 10) else v,
    "ca": lambda v, u: v * 4.008 if u.startswith("mmol") else v * 2.004 if u.startswith("meq") else v / 10 if u == "mg/l" else v,
    "ica": lambda v, u: v / 4.008 if u == "mg/dl" or (not u and v > 2.5) else v,                         # pCO2 จากแก๊สในเลือด
}
_MMOL_ONLY = {"chol": 20, "ldl": 12, "hdl": 5, "tg": 12}
_U_ALB = re.compile(r"(?:(?:urine )?micro\s*albumin|ไมโครอัลบูมิน|อัลบูมินในปัสสาวะ)" + r"\s*(?:[:=]|คือ)?\s*(?:<=?)?\s*(\d+(?:\.\d+)?)", re.I)
_U_CR = re.compile(r"(?:(?:urine|ปัสสาวะ)\s*(?:creatinine|ครีเอตินี?น)|ครีเอตินี?นในปัสสาวะ)" + r"\s*(?:[:=]|คือ)?\s*(\d+(?:\.\d+)?)", re.I)
_RX = {k: re.compile(rf"(?:{v[0]}){_NUM}", _I) for k, v in _TESTS.items()}

# ระดับ: "ok" ปกติ · "watch" ควรดูแล/ตรวจซ้ำ · "high" ควรพบแพทย์ · "urgent" พบแพทย์วันนี้
# (ระดับ, คำอธิบายไทย, คำอธิบายอังกฤษ)


def _grade(k: str, v: float):
    if k == "glucose":
        if v < 54: return "urgent", f"ต่ำมาก — ถ้ายังรู้ตัวกลืนได้ ให้กินน้ำตาล 15 กรัมทันที · ถ้าซึม เรียกไม่ตื่น ห้ามกรอกอะไรเข้าปาก (สำลักเข้าปอด) โทร {EMS_TH}", f"very low — if awake and able to swallow, take 15 g sugar now · if drowsy or hard to wake, put nothing in the mouth and call {EMS_TH}"
        if v < 70: return "high", "ต่ำ — ใช้กฎ 15-15: กินน้ำตาล 15 กรัม (น้ำหวานเข้มข้น 2 ช้อนโต๊ะผสมน้ำ หรือน้ำผลไม้ครึ่งแก้ว) รอ 15 นาทีแล้ววัดซ้ำ ถ้ายังไม่ถึง 70 ให้กินซ้ำ แล้วแจ้งแพทย์เรื่องยาเบาหวาน", "low — use the 15-15 rule: 15 g sugar (half a glass of juice), recheck in 15 minutes, repeat if still under 70, and tell your doctor about your diabetes medicine"
        if v > 400: return "urgent", "สูงมาก — ควรพบแพทย์วันนี้ โดยเฉพาะถ้ากระหายน้ำมาก ปัสสาวะบ่อย อ่อนเพลีย", "very high — see a doctor today, especially with thirst, frequent urination or weakness"
        if v >= 126: return "high", "ถ้าเป็นค่าอดอาหาร อยู่ในเกณฑ์เบาหวาน (ต้องยืนยันด้วยการตรวจซ้ำหรือ HbA1c)", "if fasting, in the diabetes range (needs confirming with a repeat test or HbA1c)"
        if v >= 100: return "watch", "ถ้าเป็นค่าอดอาหาร อยู่ในกลุ่มเสี่ยงเบาหวาน — ยังย้อนกลับได้ด้วยอาหารและการขยับร่างกาย", "if fasting, prediabetes range — still reversible with diet and activity"
        return "ok", "ปกติ (ถ้าเป็นค่าอดอาหาร)", "normal (if fasting)"
    if k == "hba1c":
        if v >= 10: return "high", "สูงมาก — น้ำตาลเฉลี่ยช่วง 3 เดือนสูงจนควรพบแพทย์เร็ว", "very high — average sugar over 3 months is high enough to see a doctor soon"
        if v >= 6.5: return "high", "อยู่ในเกณฑ์เบาหวาน", "in the diabetes range"
        if v >= 5.7: return "watch", "กลุ่มเสี่ยงเบาหวาน — ยังย้อนกลับได้", "prediabetes range — still reversible"
        return "ok", "ปกติ", "normal"
    if k == "ldl":
        if v >= 190: return "high", "สูงมาก — ระดับนี้แพทย์มักพิจารณายาร่วมกับการปรับอาหาร และควรถามเรื่องไขมันสูงทางพันธุกรรมในครอบครัว", "very high — at this level doctors usually consider medication, and it's worth asking about inherited high cholesterol"
        if v >= 160: return "high", "สูง", "high"
        if v >= 130: return "watch", "ค่อนข้างสูง", "borderline high"
        if v >= 100: return "ok", "เกือบดี (ถ้ามีเบาหวานหรือโรคหัวใจ เป้ามักต่ำกว่านี้)", "near optimal (targets are lower with diabetes or heart disease)"
        return "ok", "ดี", "optimal"
    if k == "tsh":
        if v < 0.1: return "high", "ต่ำมาก — เข้าได้กับไทรอยด์เป็นพิษ ดู FT4 ประกอบ และพบแพทย์ โดยเฉพาะถ้าใจสั่น น้ำหนักลด", "very low — fits an overactive thyroid; check FT4 and see a doctor, especially with palpitations or weight loss"
        if v < 0.4: return "watch", "ต่ำกว่าปกติเล็กน้อย — ควรตรวจซ้ำพร้อม FT4", "slightly low — recheck with FT4"
        if v > 10: return "high", "สูง — เข้าได้กับไทรอยด์ทำงานต่ำ ควรพบแพทย์", "high — fits an underactive thyroid; see a doctor"
        if v > 4.0: return "watch", "สูงเล็กน้อย — ตรวจซ้ำใน 6–12 สัปดาห์พร้อม FT4", "mildly high — recheck in 6–12 weeks with FT4"
        return "ok", "ปกติ", "normal"
    if k == "ft4":
        if v > 1.8: return "high", "สูง — เข้าได้กับไทรอยด์เป็นพิษ ควรพบแพทย์", "high — fits an overactive thyroid; see a doctor"
        if v < 0.8: return "high", "ต่ำ — เข้าได้กับไทรอยด์ทำงานต่ำ ควรพบแพทย์", "low — fits an underactive thyroid; see a doctor"
        return "ok", "ปกติ", "normal"
    if k == "ft3":
        if v > 4.4: return "high", "สูง — ควรพบแพทย์ประเมินไทรอยด์", "high — see a doctor about your thyroid"
        if v < 2.3: return "watch", "ต่ำ — มักตามหลัง FT4/TSH หรือป่วยหนักช่วงนั้น ดูคู่กับ TSH", "low — often follows FT4/TSH or recent illness; read with TSH"
        return "ok", "ปกติ", "normal"
    if k == "glucose_pp":                       # หลังอาหาร 2 ชั่วโมง
        if v < 54: return _grade("glucose", v)
        if v < 70: return _grade("glucose", v)
        if v >= 400: return _grade("glucose", v)
        if v >= 200: return "high", "หลังอาหาร 200 ขึ้นไป อยู่ในเกณฑ์สงสัยเบาหวาน — ควรพบแพทย์ตรวจยืนยัน", "200+ after a meal is in the suspected diabetes range — see a doctor to confirm"
        if v >= 140: return "watch", "หลังอาหาร 140–199 อยู่ในกลุ่มเสี่ยง", "140–199 after a meal is the at-risk range"
        return "ok", "ปกติสำหรับค่าหลังอาหาร (ต่ำกว่า 140) — อย่าใช้เกณฑ์อดอาหารมาตัดสิน", "normal for an after-meal value (under 140) — fasting cut-offs don't apply"
    if k == "hdl":
        if v < 40: return "watch", "ต่ำ — HDL ต่ำเพิ่มความเสี่ยงโรคหัวใจ (ผู้หญิงควรเกิน 50) การออกกำลังกายช่วยเพิ่มได้", "low — raises heart risk (women ideally above 50); exercise helps raise it"
        if v < 50: return "ok", "พอใช้ (สำหรับผู้หญิงยังต่ำกว่าที่ควร คือ 50 ขึ้นไป)", "acceptable (for women, ideally 50 or more)"
        if v >= 60: return "ok", "ดีมาก — ช่วยป้องกันหัวใจ", "very good — protective"
        return "ok", "ปกติ", "normal"
    if k == "tg":
        if v >= 1000: return "high", "สูงมาก (1,000 ขึ้นไป) — เสี่ยงตับอ่อนอักเสบเฉียบพลันสูง ควรพบแพทย์ภายใน 1–2 วัน งดเหล้า ของหวาน ของมัน · ถ้าปวดท้องลิ้นปี่รุนแรงร้าวไปหลังหรืออาเจียน ไปห้องฉุกเฉินทันที", "very high (1,000+) — high pancreatitis risk; see a doctor within 1–2 days, no alcohol, sweets or fatty food · severe upper-belly pain or vomiting: go to the ER now"
        if v >= 500: return "high", "สูงมาก — เสี่ยงตับอ่อนอักเสบ ควรพบแพทย์เร็ว และงดแอลกอฮอล์", "very high — risk of pancreatitis; see a doctor soon and avoid alcohol"
        if v >= 200: return "high", "สูง — มักเกี่ยวกับแป้ง น้ำตาล และแอลกอฮอล์", "high — often linked to refined carbs, sugar and alcohol"
        if v >= 150: return "watch", "ค่อนข้างสูง", "borderline high"
        return "ok", "ปกติ", "normal"
    if k == "chol":
        if v >= 240: return "high", "สูง — ดู LDL ประกอบ เพราะตัวที่ตัดสินความเสี่ยงคือ LDL", "high — look at LDL too, which matters more for risk"
        if v >= 200: return "watch", "ค่อนข้างสูง", "borderline high"
        return "ok", "ปกติ", "normal"
    if k == "alb":
        if v > 7 or v < 0.5: return None
        if v < 2.5: return "high", "ต่ำมาก — ขาดสารอาหารหรือโปรตีนรั่วมาก ควรพบแพทย์เร็ว โดยเฉพาะถ้าบวมตามตัว", "very low — malnutrition or heavy protein loss; see a doctor soon, especially with swelling"
        if v < 3.0: return "high", "ต่ำ — ควรพบแพทย์หาสาเหตุ (โปรตีนรั่วในปัสสาวะ ตับ ขาดอาหาร)", "low — see a doctor to find the cause (urine protein loss, liver, poor intake)"
        if v < 3.5: return "watch", "ต่ำเล็กน้อย — อาจงดโปรตีนเข้มเกินไปหรือมีโปรตีนรั่ว ปรึกษาแพทย์หรือนักกำหนดอาหาร อย่าลดเนื้อสัตว์เองจนขาด", "slightly low — protein restriction may be too strict or protein is leaking; ask your doctor or dietitian"
        return "ok", "ปกติ — ดูค่า UACR ในปัสสาวะคู่กันด้วย", "normal — still check urine UACR"
    if k == "ca":
        if v > 20 or v < 3: return None
        if v >= 14 or v < 7: return "urgent", "อยู่ในระดับวิกฤต — ควรไปโรงพยาบาลวันนี้ (สับสน ชัก ตะคริวเกร็ง ใจสั่น)", "critical — go to hospital today (confusion, seizures, cramps, palpitations)"
        if v > 10.5: return "high", "สูง — ควรพบแพทย์ หยุดแคลเซียมเสริมและวิตามินดีที่ซื้อเองไว้ก่อน", "high — see a doctor; pause self-bought calcium and vitamin D"
        if v < 8.5: return "watch", "ต่ำกว่าปกติ — ดูอัลบูมินประกอบ ถ้าชาปลายมือ ตะคริวบ่อย ให้พบแพทย์", "below normal — read with albumin; see a doctor if tingling or cramps"
        return "ok", "ปกติ", "normal"
    if k == "ica":
        if v > 3 or v < 0.5: return None
        if v < 0.9 or v > 1.6: return "urgent", "อยู่ในระดับวิกฤต — ควรไปโรงพยาบาลวันนี้", "critical — go to hospital today"
        if v < 1.15: return "watch", "ต่ำกว่าปกติ (ปกติ 1.15–1.30) — บอกแพทย์", "below normal (1.15–1.30) — tell your doctor"
        if v > 1.30: return "high", "สูงกว่าปกติ (ปกติ 1.15–1.30) — ควรพบแพทย์", "above normal (1.15–1.30) — see a doctor"
        return "ok", "ปกติ", "normal"
    if k == "uric":
        if v >= 9: return "high", "สูงมาก — เสี่ยงเกาต์และนิ่วในไต ควรพบแพทย์ · ถ้าปวดข้อ ห้ามซื้อยาแก้ปวด NSAIDs หรือยาชุดกินเอง (ไตวายเฉียบพลันได้)", "very high — risk of gout and kidney stones"
        if v > 7: return "watch", "สูงกว่าปกติ (ผู้หญิงเกิน 6 ก็ถือว่าสูง) — ลดเครื่องในสัตว์ เบียร์ น้ำหวาน และดื่มน้ำให้พอ", "above normal (above 6 for women) — cut organ meats, beer and sugary drinks, drink enough water"
        return "ok", "ปกติ (ผู้หญิงควรไม่เกิน 6)", "normal (for women, ideally 6 or less)"
    if k == "egfr":
        if v > 200: return None                       # ไม่ใช่ค่ากรองไต (เช่น "eGFR 2021" = ชื่อสูตร)
        r = int(v + 0.5)       # สมาคมโรคไตฯ 2565: ปัดเป็นจำนวนเต็มก่อนบอกระยะ (59.64 → 60 = ระยะ 2) · ขอบวิกฤต < 15 ใช้ค่าจริง (เข้มกว่า)
        if v < 15: return "urgent", "ต่ำมาก — ไตทำงานน้อยมาก ควรพบแพทย์โรคไตโดยเร็วที่สุด", "very low — kidney function is very reduced; see a kidney doctor as soon as possible"
        if r < 30: return "high", "ไตทำงานลดลงมาก (ระยะ 4) — ควรอยู่ในการดูแลของแพทย์โรคไต", "severely reduced (stage 4) — should be under a kidney specialist"
        if r < 60: return "high", "ไตทำงานลดลง (ระยะ 3) — ควรปรึกษาแพทย์เรื่องการชะลอไตเสื่อม และระวังยาแก้ปวดกลุ่ม NSAIDs", "reduced (stage 3) — talk to a doctor about slowing decline, and be careful with NSAID painkillers"
        if r < 90: return "watch", "ลดลงเล็กน้อย — พบบ่อยตามอายุ ดูประกอบกับโปรตีนในปัสสาวะ", "mildly reduced — common with age; check with urine protein"
        return "ok", "ปกติ", "normal"
    if k == "cr":
        if v >= 4: return "high", "สูงมาก — ควรพบแพทย์เร็ว", "very high — see a doctor soon"
        if v > 1.3: return "watch", "สูงกว่าปกติ (ผู้หญิงเกิน 1.1) — ดู eGFR ประกอบ เพราะค่านี้ขึ้นกับอายุ เพศ และกล้ามเนื้อ", "above normal (above 1.1 for women) — check eGFR, which accounts for age, sex and muscle"
        return "ok", "ปกติ", "normal"
    if k in ("alt", "ast"):
        if v >= 1000: return "urgent", "สูงมาก — ตับอาจอักเสบเฉียบพลัน ควรพบแพทย์วันนี้", "very high — possible acute liver injury; see a doctor today"
        if v >= 120: return "high", "สูงเกิน 3 เท่าของปกติ — ควรพบแพทย์หาสาเหตุ (ไวรัสตับ ไขมันพอกตับ ยา แอลกอฮอล์)", "over 3× normal — see a doctor to find the cause (hepatitis, fatty liver, medication, alcohol)"
        if v > 40: return "watch", "สูงเล็กน้อย — พบบ่อยจากไขมันพอกตับ แอลกอฮอล์ ยาหรืออาหารเสริมบางชนิด", "mildly high — often fatty liver, alcohol, or some medicines or supplements"
        return "ok", "ปกติ", "normal"
    if k == "hba2":
        if v > 10: return None                       # เกินช่วงที่พบในพาหะ — น่าจะรวม HbE ไว้ด้วย ไม่เดา
        if v > 8: return "watch", "สูงเกินช่วงพาหะเบต้าทั่วไป (3.6–8.0%) — ให้แพทย์โลหิตวิทยาแปลผลร่วมกับชนิดฮีโมโกลบิน", "above the usual beta-trait range (3.6–8.0%) — ask a hematologist to interpret with the Hb type"
        if v > 3.5: return "watch", "สูงกว่า 3.5% เข้าได้กับพาหะเบต้าธาลัสซีเมีย — ไม่ใช่โรค แต่ควรตรวจคู่สมรสก่อนมีบุตร", "above 3.5%: fits beta-thalassemia trait — not a disease, but test your partner before pregnancy"
        return "ok", "ปกติ (ถ้า MCV ต่ำแต่ HbA2 ปกติ ให้นึกถึงขาดธาตุเหล็กหรือพาหะแอลฟา ซึ่งต้องตรวจ DNA)", "normal (with low MCV and normal HbA2, think iron deficiency or alpha-thalassemia trait, which needs DNA testing)"
    if k == "hbe":
        if v >= 80: return "watch", "เข้าได้กับโฮโมไซกัส HbE (EE) — มักไม่มีอาการหรือซีดเล็กน้อย ไม่ต้องรักษา แต่ควรตรวจคู่สมรสก่อนมีบุตร", "fits homozygous HbE (EE) — usually mild or no symptoms, no treatment needed; test your partner before pregnancy"
        if 15 <= v < 25: return "watch", "เข้าได้กับพาหะ HbE ที่อาจมียีนพาหะแอลฟาธาลัสซีเมียแฝงร่วมด้วย (HbE ต่ำกว่า 25% — เกณฑ์กรมวิทยาศาสตร์การแพทย์ 2567) ควรตรวจ DNA แอลฟา และตรวจคู่สมรสก่อนมีบุตร", "fits HbE trait possibly with alpha-thalassemia (HbE under 25%) — alpha DNA testing and partner testing before pregnancy"
        if v >= 15: return "watch", "เข้าได้กับพาหะ HbE — ไม่ใช่โรค แต่ถ้าคู่สมรสเป็นพาหะเบต้าธาลัสซีเมีย ลูกเสี่ยงเป็นโรคเบต้าธาลัสซีเมีย/HbE ควรตรวจคู่ก่อนมีบุตร", "fits HbE trait — not a disease, but if your partner carries beta-thalassemia a child may have beta-thal/HbE disease; test your partner before pregnancy"
        return None
    if k == "fena":
        if v < 1: return "watch", "ต่ำกว่า 1% — ถ้าไตทำงานลดลงเฉียบพลัน มักมาจากเลือดไปเลี้ยงไตน้อย (ขาดน้ำ เสียเลือด) ซึ่งแก้ได้ถ้ารีบรักษา", "under 1% — in acute kidney injury this usually means low blood flow to the kidneys (dehydration, blood loss), reversible if treated early"
        if v > 2: return "high", "เกิน 2% — ถ้าไตทำงานลดลงเฉียบพลัน เข้าได้กับเนื้อไตบาดเจ็บ ควรอยู่ในการดูแลของแพทย์", "over 2% — in acute kidney injury this fits kidney tissue damage; needs a doctor's care"
        return "watch", "1–2% อยู่ในช่วงก้ำกึ่ง แยกสาเหตุไม่ได้ชัด", "1–2% is indeterminate"
    if k == "mch":
        if not 10 <= v <= 45: return None
        if v < 27: return "watch", "ต่ำ — คัดกรองธาลัสซีเมีย/ขาดธาตุเหล็ก (เกณฑ์กรมวิทยาศาสตร์การแพทย์: MCH < 27)", "low — screen for thalassemia/iron deficiency (MCH < 27)"
        return "ok", "ปกติ", "normal"
    if k == "lipase":
        if v > 180: return "high", "สูงเกิน 3 เท่าของค่าปกติ — เข้าได้กับตับอ่อนอักเสบ ถ้าปวดท้องลิ้นปี่ร้าวไปหลัง ไปห้องฉุกเฉิน", "over 3× normal — fits pancreatitis; with upper-belly pain going to the back, go to the ER"
        if v > 60: return "watch", "สูงกว่าปกติเล็กน้อย", "mildly high"
        return "ok", "ปกติ", "normal"
    if k == "rbc":
        if not 1 <= v <= 9: return None
        if v < 4.0: return "watch", "ต่ำกว่าปกติ", "below normal"
        return "ok", "ใช้ประกอบดัชนี Mentzer เมื่อ MCV ต่ำ", "used with MCV for the Mentzer index"
    if k == "ferritin":
        if v < 15: return "high", "ต่ำมาก — ขาดธาตุเหล็กชัดเจน ควรหาสาเหตุ (ประจำเดือนมาก เลือดออกทางเดินอาหาร)", "very low — clear iron deficiency; find the cause (heavy periods, gut bleeding)"
        if v < 30: return "watch", "ต่ำ — ธาตุเหล็กสะสมน้อย", "low — iron stores are low"
        if v > 1000: return "high", "สูงมาก — ควรพบแพทย์หาสาเหตุ (เหล็กเกิน อักเสบ โรคตับ)", "very high — see a doctor (iron overload, inflammation, liver disease)"
        if v > 300: return "watch", "สูง — มักจากการอักเสบ ไขมันพอกตับ หรือเหล็กเกิน ดู TSAT ประกอบ", "high — often inflammation, fatty liver or iron overload; read with TSAT"
        return "ok", "ปกติ", "normal"
    if k == "tibc":
        return ("ok", "ใช้คำนวณ TSAT", "used to calculate TSAT") if 100 <= v <= 700 else None
    if k == "iron":
        if v > 500: return None
        if v < 60: return "watch", "ต่ำ — ดูเฟอร์ริตินประกอบ", "low — read with ferritin"
        if v > 170: return "watch", "สูง — ดู TSAT และเฟอร์ริตินประกอบ", "high — read with TSAT and ferritin"
        return "ok", "ปกติ", "normal"
    if k == "tbil":
        if v > 40: return None
        if v > 3: return "high", "สูง — ตัว/ตาเหลืองได้ ควรพบแพทย์หาสาเหตุ (ตับ ท่อน้ำดี เม็ดเลือดแตก)", "high — can cause jaundice; see a doctor (liver, bile duct, red-cell breakdown)"
        if v > 1.2: return "watch", "สูงเล็กน้อย", "mildly high"
        return "ok", "ปกติ", "normal"
    if k == "dbil":
        if v > 30: return None
        if v > 0.4: return "watch", "สูง — ชี้ไปทางตับหรือท่อน้ำดี", "high — points to the liver or bile ducts"
        return "ok", "ปกติ", "normal"
    if k == "cl":
        if not 60 <= v <= 150: return None
        if v < 90 or v > 115: return "high", "ผิดปกติชัดเจน — ควรพบแพทย์", "clearly abnormal — see a doctor"
        if v < 98 or v > 107: return "watch", "นอกช่วงปกติเล็กน้อย", "slightly outside normal"
        return "ok", "ปกติ", "normal"
    if k == "ag":
        if v >= 20: return "high", "สูงมาก — เลือดเป็นกรดจากสารบางอย่าง (คีโตน กรดแลคติก ไตวาย สารพิษ) ควรพบแพทย์วันนี้", "very high — acid build-up (ketones, lactate, kidney failure, toxins); see a doctor today"
        if v > R.c("AG_HIGH"): return "watch", "สูงกว่าปกติ — ดูคู่กับไบคาร์บอเนต", "above normal — read with bicarbonate"
        return "ok", "ปกติ", "normal"
    if k == "fib4":
        return ("ok", "", "") if 0 < v < 50 else None
    if k == "tsat":
        if v < R.c("TSAT_LOW"): return "watch", "ต่ำกว่า 20% — เหล็กไม่พอใช้สร้างเม็ดเลือด", "under 20% — not enough iron for making red cells"
        if v >= R.c("TSAT_HIGH"): return "watch", "45% ขึ้นไป — ควรคัดกรองภาวะเหล็กเกิน (ตรวจซ้ำตอนอดอาหาร)", "45%+ — screen for iron overload (repeat fasting)"
        return "ok", "ปกติ", "normal"
    if k == "mcv":
        if v < 50 or v > 150: return None
        if v < 80: return "watch", "เม็ดเลือดแดงเล็ก — คัดกรองธาลัสซีเมียหรือขาดธาตุเหล็ก (MCV อย่างเดียวแยกสองโรคนี้ไม่ได้ ต้องดู Ferritin หรือชนิดฮีโมโกลบินเพิ่ม)", "small red cells — screen for thalassemia or iron deficiency (MCV alone can't tell them apart; needs ferritin or Hb typing)"
        if v > 100: return "watch", "เม็ดเลือดแดงใหญ่ — มักจากขาดวิตามินบี 12/โฟเลต แอลกอฮอล์ หรือยาบางชนิด", "large red cells — often B12/folate deficiency, alcohol or some medicines"
        return "ok", "ปกติ", "normal"
    if k == "wbc":
        if v < 100: v *= 1000          # เขียนแบบ ×10³
        if v < 1000: return "urgent", "ต่ำมาก — ติดเชื้อง่ายรุนแรง ถ้ามีไข้ไปโรงพยาบาลทันที", "very low — high infection risk; with fever go to hospital now"
        if v < 4000: return "watch", "ต่ำกว่าปกติ", "below normal"
        if v > 30000: return "high", "สูงมาก — ควรพบแพทย์วันนี้", "very high — see a doctor today"
        if v > 11000: return "watch", "สูง — มักจากการติดเชื้อหรืออักเสบ", "high — often infection or inflammation"
        return "ok", "ปกติ", "normal"
    if k == "ck":
        if v >= 5000: return "urgent", "สูงมาก — กล้ามเนื้อสลายรุนแรงทำไตวายได้ ไปโรงพยาบาลวันนี้ ดื่มน้ำ ถ้าปัสสาวะสีโค้กให้รีบไป", "very high — severe muscle breakdown can damage the kidneys; go to hospital today, drink water, hurry if urine is cola-coloured"
        if v > 1000: return "high", "สูง — กล้ามเนื้อบาดเจ็บ ถ้ากินยาลดไขมัน (สแตติน) อยู่และปวดเมื่อยกล้ามเนื้อ ให้แจ้งแพทย์วันนี้", "high — muscle injury; if on a statin with muscle aches, tell your doctor today"
        if v > 200: return "watch", "สูงเล็กน้อย — ออกกำลังกายหนักก่อนเจาะทำให้สูงได้", "mildly high — hard exercise before the test can do this"
        return "ok", "ปกติ", "normal"
    if k == "hb":
        if v < 7: return "urgent", "ต่ำมาก — โลหิตจางรุนแรง ควรพบแพทย์วันนี้ โดยเฉพาะถ้าเหนื่อยง่าย ใจสั่น หน้ามืด", "very low — severe anemia; see a doctor today, especially with breathlessness, palpitations or fainting"
        if v < 12: return "high", "ต่ำ — โลหิตจาง ควรหาสาเหตุ (ขาดธาตุเหล็ก ประจำเดือนมาก ธาลัสซีเมีย ฯลฯ)", "low — anemia; worth finding the cause (iron, heavy periods, thalassemia, etc.)"
        if v < 13: return "watch", "ต่ำเล็กน้อยสำหรับผู้ชาย (ผู้หญิงปกติ 12 ขึ้นไป)", "slightly low for men (normal for women from 12)"
        if v > 18: return "high", "สูงกว่าปกติ — ควรพบแพทย์", "above normal — see a doctor"
        return "ok", "ปกติ", "normal"
    if k == "plt":
        if v < 1000:          # เขียนแบบ ×10³ เช่น 20 = 20,000
            v *= 1000
        if v < 20000: return "urgent", "ต่ำมาก — เสี่ยงเลือดออก ควรพบแพทย์วันนี้ (ถ้ามีไข้ร่วม คิดถึงไข้เลือดออก ห้ามกินแอสไพริน/ไอบูโพรเฟน)", "very low — bleeding risk; see a doctor today (with fever, think dengue — no aspirin or ibuprofen)"
        if v < 100000: return "high", "ต่ำ — ควรพบแพทย์ ถ้ามีไข้ร่วมให้นึกถึงไข้เลือดออก และเลี่ยงแอสไพริน/ไอบูโพรเฟน", "low — see a doctor; with fever think dengue, and avoid aspirin/ibuprofen"
        if v < 150000: return "watch", "ต่ำกว่าปกติเล็กน้อย", "slightly low"
        if v > 450000: return "watch", "สูงกว่าปกติ — ควรตรวจซ้ำ", "above normal — worth rechecking"
        return "ok", "ปกติ", "normal"
    if k == "bun":
        if v >= 80: return "high", "สูงมาก — ควรพบแพทย์เร็ว โดยเฉพาะถ้าคลื่นไส้ ซึม คันตัว", "very high — see a doctor soon, especially with nausea, drowsiness or itching"
        if v > 20: return "watch", "สูงกว่าปกติ — เกิดได้จากไตเสื่อม ขาดน้ำ กินโปรตีนมาก หรือเลือดออกในทางเดินอาหาร (ดูคู่กับครีเอตินิน)", "above normal — from kidney decline, dehydration, high protein or gut bleeding (read with creatinine)"
        return "ok", "ปกติ", "normal"
    if k == "phos":
        if v > 15: return None
        if v > 4.5: return "high", "สูง — ลดนม ไข่แดง ถั่วเมล็ดแห้ง ข้าวกล้อง น้ำอัดลมสีเข้ม และอาหารแปรรูป (ไส้กรอก ลูกชิ้น แฮม) · ยาจับฟอสเฟตกินพร้อมอาหารตามแพทย์สั่ง", "high — cut dairy, egg yolk, dried beans, brown rice, dark colas and processed meats; take phosphate binders with meals as prescribed"
        if v < 2.5: return "watch", "ต่ำกว่าปกติ — ควรบอกแพทย์", "below normal — tell your doctor"
        return "ok", "ปกติ", "normal"
    if k == "hco3":
        if v > 50: return None
        if v < 16: return "high", "ต่ำมาก — เลือดเป็นกรด ควรพบแพทย์เร็ว", "very low — acidic blood; see a doctor soon"
        if v < 22: return "watch", "ต่ำ — เลือดเป็นกรดจากไตขับกรดไม่ทัน เร่งไตเสื่อมและกระดูกบาง · แพทย์อาจให้ยาเพิ่มด่าง ห้ามซื้อโซดามินต์กินเอง (มีโซเดียม)", "low — acidic blood as kidneys can't clear acid, which speeds decline; your doctor may prescribe alkali — don't self-dose baking soda (it's sodium)"
        if v > 30: return "watch", "สูงกว่าปกติ — บอกแพทย์ (พบจากยาขับปัสสาวะ อาเจียน)", "above normal — tell your doctor (diuretics, vomiting)"
        return "ok", "ปกติ", "normal"
    if k == "uacr":
        if v > 300: return "high", "รั่วมาก (A3) — ไตเสื่อมเร็วได้ ควรคุมความดันเข้มงวด ลดเค็ม และถามแพทย์เรื่องยาลดโปรตีนรั่ว", "severely increased (A3) — tight blood pressure, less salt, and ask about protein-lowering medicine"
        if v >= 30: return "high", "รั่วปานกลาง (A2) — สัญญาณไตเสื่อมระยะแรก คุมความดัน น้ำตาล ลดเค็ม และตรวจซ้ำยืนยัน", "moderately increased (A2) — early kidney damage; control BP and sugar, less salt, and recheck to confirm"
        return "ok", "ปกติ (ต่ำกว่า 30)", "normal (under 30)"
    if k == "k":
        if v > 20: return None
        if v < 2.5 or v >= 6.0: return "urgent", "อยู่ในระดับวิกฤต — อาจทำให้หัวใจเต้นผิดจังหวะ ควรไปโรงพยาบาลวันนี้", "critical — can disturb heart rhythm; go to hospital today"
        if v < 3.5: return "high", "ต่ำ — ควรพบแพทย์ (พบบ่อยจากยาขับปัสสาวะ ท้องเสีย อาเจียน)", "low — see a doctor (often diuretics, diarrhea, vomiting)"
        if v > 5.0: return "high", "สูง — ควรพบแพทย์ตรวจซ้ำ (บางครั้งสูงหลอกจากการเจาะเลือด)", "high — see a doctor to recheck (sometimes falsely high from the blood draw)"
        return "ok", "ปกติ", "normal"
    if k == "na":
        if v < 100 or v > 200: return None           # ไม่ใช่โซเดียมในเลือด (เช่น โซเดียมในอาหาร 2,000 มก.)
        if v < 125: return "urgent", "ต่ำระดับวิกฤต — อาจสับสน ชัก ควรไปโรงพยาบาลวันนี้ · อย่ากินเกลือหรือดื่มน้ำเกลือเองเพื่อแก้ (แก้เร็วเกินทำลายสมองได้) และงดดื่มน้ำเปล่าปริมาณมาก", "critically low — can cause confusion or seizures; go to hospital today · don't take salt yourself to fix it (correcting too fast harms the brain), and don't drink large amounts of water"
        if v > 155: return "urgent", "สูงระดับวิกฤต — ควรไปโรงพยาบาลวันนี้ · อย่าดื่มน้ำเปล่าปริมาณมากรวดเดียวเพื่อแก้ (ลดเร็วเกินทำให้สมองบวมได้) จิบตามกระหายพอ", "critically high — go to hospital today · don't gulp large amounts of water to fix it (lowering too fast can swell the brain); sip to thirst"
        if v < 135: return "high", "ต่ำ — ควรพบแพทย์", "low — see a doctor"
        if v > 145: return "high", "สูง — ควรพบแพทย์", "high — see a doctor"
        return "ok", "ปกติ", "normal"
    return None


# ต้องเป็นเรื่องผลตรวจจริง — "ใส่น้ำตาล 2 ช้อน" ไม่ใช่น้ำตาลในเลือด 2
_CONTEXT = re.compile(r"ผล(?:ตรวจ|เลือด|แล็บ|แลป|lab)|ตรวจ(?:เลือด|สุขภาพ|ร่างกาย)|ค่า(?:เลือด|ตับ|ไต|น้ำตาล|ไขมัน)|ตรวจปัสสาวะ|เจาะเลือด|ใบผล|หมอบอก|"
                      r"mg/?dl|mg%|mmol|meq|i?u/l|kat/l|fasting|หลังอาหาร|\bfbs\b|\bdtx\b|ปลายนิ้ว|เจาะ|\blab\b|\bblood (?:test|work|result)s?\b|\btest results?\b|\bcheck-?up\b|\bmy (?:levels?|results?)\b", _I)
# เว้นวรรคแต่ละช่วงผูกกับตัวที่นำหน้า — เดิม \s* สามตัวติดกัน ค่าเลือดที่ตามด้วยช่องว่างหลายพันตัวทำให้ค้างเกิน 25 วินาที
_REF = re.compile(r"\s*(?:(?:(?:HH|LL|[HL])\b|\*+)\s*)?(?:[\[(]\s*)?(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*[\])]?")
LAST_REFS: dict = {}
_SPECIFIC_KEYS = {"tg", "hba1c", "hba2", "hbe", "tsh", "ft4", "ft3", "ck", "cr", "egfr", "alt", "ast", "plt", "hb",
                  "ldl", "hdl", "chol", "lipase", "ferritin", "uacr", "tbil", "glucose", "glucose_pp", "k", "uric", "mcv"}
_SPECIFIC_NAME = re.compile(r"ไตรกลีเซอไรด์|triglycerides?|hba1c|น้ำตาลสะสม|น้ำตาล(?:ปลายนิ้ว|ในเลือด|หลังอาหาร|อดอาหาร)|hb\s?a2|hb\s?e\b|\btsh\b|\bft[34]\b|\bcpk\b|"
                            r"creatinine|ครีเอตินิน|\begfr\b|ค่าไต|sgot|sgpt|ค่าตับ|เกล็ดเลือด|platelets?|ฮีโมโกลบิน|โพแทสเซียม|คอเลสเตอรอล|cholesterol|"
                            r"\bldl\b|\bhdl\b|ไขมัน(?:เลว|ดี|รวม)|ไลเปส|lipase|ferritin|เฟอร์ริติน|\buacr\b|bilirubin|กรดยูริก|uric|\bmcv\b", _I)
_LAB_STRONG = re.compile(r"เจาะ|ปลายนิ้ว|ผล(?:ตรวจ|เลือด|แล็บ|แลป)|ใบ(?:ผล|ตรวจ|แล็บ)|mg/?dl|mmol|blood test", _I)
_COUNTER = re.compile(r"\s*(?:อย่าง|ข้อ|ตัว|คน|วัน|ครั้ง|ชนิด|แบบ|เม็ด|ช้อน|แก้ว|ปี|เดือน|สัปดาห์|บาท|ways?|things?|times?|days?|people)(?![ก-๙])", _I)
_THYROID = re.compile(r"ไทรอยด์|thyroid|\btsh\b|\bft4\b|thyroglobulin", _I)
_NOT = re.compile(r"ช้อน|กรัม|ถ้วย|สูตร|ทำขนม|ทำอาหาร|ใส่น้ำตาล|\btbsp\b|\btsp\b|\bcups?\b|\brecipe\b|\bgrams?\b", _I)


def read(text: str):
    """คืนรายการ [(ชื่อค่า, ตัวเลข, ระดับ, คำอธิบายไทย, คำอธิบายอังกฤษ)] จากข้อความ — ไม่มี = []"""
    t = _ocr_fix(_split_pairs(str(text or "")))
    out, used, refs, sus = [], [], {}, []
    if _NOT.search(t) and not _LAB_STRONG.search(t):
        return []                              # สูตรอาหาร — แต่ "เจาะปลายนิ้วได้ 52 ต้องกินน้ำหวานกี่ช้อน" ยังเป็นผลเลือด
    for k, rx in _RX.items():
        for m in rx.finditer(t):
            if any(a <= m.start() < b for a, b in used):
                continue                       # "HbA1c 6.8" ไม่ถูกอ่านซ้ำเป็น Hb
            try:
                v = float(m.group(1).replace(",", ""))
            except ValueError:
                continue
            if _COUNTER.match(t, m.end()):
                continue                       # "ไขมันดี 3 อย่าง" ไม่ใช่ค่า HDL 3
            if k == "tg" and m.group(0)[:2].lower() == "tg" and _THYROID.search(t):
                continue                       # ในใบไทรอยด์ "Tg" = thyroglobulin ไม่ใช่ไตรกลีเซอไรด์
            sk = _SKIP_BEFORE.get(k)
            if sk and sk.search(t[max(0, m.start() - 12):m.start()]):
                continue
            um = _UNIT.match(t, m.end())
            unit = re.sub(r"\s", "", um.group(1)).lower() if um else ""
            rm = _REF.match(t, um.end() if um else m.end())
            if unit in ("mg", "มก.", "มก"):
                continue                       # "Diclofenac sodium 25 mg" "คอเลสเตอรอล 200 มก." = ขนาดยา/อาหาร ไม่ใช่ผลเลือด
            v0 = v
            # "ไขมันรวม 5.8 HDL 1.2 หน่วย mmol/L หมด" เคยถูกอ่านเป็น mg/dL (LDL 4 ปกติดี) — เลขเล็กขนาดนี้ไม่มีใน mg/dL
            if not unit and v < _MMOL_ONLY.get(k, 0):
                if not re.search(r"mmol", t, _I):
                    continue
                unit = "mmol/l"
            d = _DECIMAL.get(k)
            guess = next((v / n for n in (10, 100) if d and d[1] <= v / n <= d[2]), None) if d and unit in d[0] and v > d[3] else None
            if guess is not None and not any(x[0] == k for x in sus):
                sus.append(_suspect(k, v, round(guess, 2), unit))
                used.append((m.start(), m.end()))
                break                          # "Cr 145 mg/dL" ไม่มีในร่างกาย — อาจจุดหาย ไม่เอาไปคิดต่อ
            if k in _CONVERT and not (k == "cr" and not unit and m.group(0).startswith("ค่าไต")):
                v = _CONVERT[k](v, unit)
                if v is None:
                    continue
                v = round(v, 2 if k in ("cr", "ica", "ft4", "ft3", "tsh") else 1)
            if k in ("glucose", "glucose_pp") and v < 30:   # ไม่มีหน่วยบอก ไม่ใช่ค่าเลือด mg/dL — ไม่เดา
                continue
            kk = "bun" if k == "urea" else k
            vague = k == "cr" and m.group(0).startswith("ค่าไต")    # คนทั่วไปเรียกทั้งครีเอตินินและ eGFR ว่า "ค่าไต"
            if vague and v >= 15:
                kk = "egfr"                                          # ครีเอตินินแทบไม่ถึง 15 — ตัวเลขนี้คือ eGFR
            if kk == "bun" and any(x[0] == "bun" for x in out):
                break
            g = _grade(kk, v)
            if g:
                th, en = g[1], g[2]
                if v != v0:
                    th += f" (แปลงจาก {v0:g} {unit or _TESTS[k][3]})"
                    en += f" (converted from {v0:g} {unit or _TESTS[k][3]})"
                if vague:
                    th += f" (เข้าใจว่า \"ค่าไต\" ที่ให้มาคือ {'eGFR' if kk == 'egfr' else 'ครีเอตินิน'} — ถ้าไม่ใช่ บอกชื่อค่าบนใบผลมาได้)"
                    en += f" (reading \"kidney value\" as {'eGFR' if kk == 'egfr' else 'creatinine'})"
                out.append((kk, v, g[0], th, en))
                if rm:
                    lo, hi = float(rm.group(1)), float(rm.group(2))
                    if k in _CONVERT and lo < hi:
                        lo, hi = _CONVERT[k](lo, unit), _CONVERT[k](hi, unit)
                    if lo is not None and hi is not None and lo < hi:
                        refs[kk] = (lo, hi)
                used.append((m.start(), m.end()))
            break
    _trend(t, out)
    _derived(t, out)
    _fena(t, out)
    _egfr_from_cr(t, out)
    _chronic(t, out, refs)
    out += sus                                 # ค่าที่สงสัยจุดหาย ต่อท้ายหลังคำนวณทั้งหมด — ไม่ปนเข้าสูตร
    if len(out) < 2 and not _CONTEXT.search(t):
        # ยกเว้นโพแทสเซียมวิกฤตที่เขียนชื่อเต็ม ("โพแทสเซียม 6.4") — ไม่มีความหมายอื่นนอกจากค่าเลือด และพลาดแล้วอันตรายถึงหัวใจ
        if out and out[0][0] == "k" and out[0][2] == "urgent" and re.search(r"potassium|โพแทสเซียม|โปแตสเซียม", t, re.I):
            return out
        # ชื่อค่าเต็มที่ไม่มีความหมายอื่น + ถามความหมาย ("ไตรกลีเซอไรด์ 1,100 อันตรายไหม") — อ่านได้แม้ไม่มีคำว่า "ผลตรวจ"
        if len(out) == 1 and out[0][0] in _SPECIFIC_KEYS and _SPECIFIC_NAME.search(t):
            return out
        # คนท้องบอกค่า Hb สั้นๆ ("คนท้อง Hb 6.5") — บริบทการตั้งครรภ์ชัดพอว่าเป็นผลเลือด และซีดหนักในคนท้องพลาดไม่ได้
        if len(out) == 1 and out[0][0] == "hb" and _PREG.search(t):
            return out
        return []                              # ค่าเดียวโดยไม่มีบริบทผลตรวจ — ไม่อ่าน
    return out


# ค่าไตสองครั้ง "Cr จาก 1.0 เป็น 1.8" "eGFR ปีที่แล้ว 60 ปีนี้ 48" "creatinine 1.8 (เดือนก่อน 1.0)"
_N = r"(\d+(?:\.\d+)?)"
# \s*+ (ไม่ย้อนช่องว่าง): ช่องว่างยาวหลังค่าเลือดเคยทำให้เวลาโตแบบทวีคูณ 4,800 ตัวใช้ 0.7 วินาที
_TREND_NAME = {"cr": r"creatinine|\bcr\b|ครีเอตินิน", "egfr": r"\be?gfr\b"}
_TREND_ARROW = (rf"(?:จาก|เดิม|ก่อนหน้า|ครั้งก่อน|ปีที่แล้ว|ปีก่อน|เดือนก่อน|เมื่อก่อน)?\s*+(?:(?:ได้|อยู่ที่)\s*+)?{_N}\s*+(?:(?:mg/dl|มก\.?)\s*+)?"
                rf"(?:→|->|=>|เป็น|ขึ้นเป็น|ลดเป็น|ลดลงเหลือ|เหลือ|ตอนนี้|ปีนี้|ล่าสุด|ครั้งนี้)\s*+(?:(?:ได้|เป็น|เหลือ)\s*+)?{_N}")
_TREND_PAREN = rf"{_N}\s*+(?:mg/dl\s*+)?\(\s*(?:เดิม|เดือนก่อน|ปีที่แล้ว|ครั้งก่อน|ก่อนหน้า|last|previous)\s*{_N}\s*\)"
_TREND = {k: (re.compile(rf"(?:{n})\D{{0,12}}?{_TREND_ARROW}", re.I), re.compile(rf"(?:{n})\D{{0,12}}?{_TREND_PAREN}", re.I))
          for k, n in _TREND_NAME.items()}
_DAYS = re.compile(r"\d+\s*(?:วัน|ชม|ชั่วโมง|สัปดาห์|อาทิตย์|day|hour|week)|เมื่อวาน|สองสามวัน|ไม่กี่วัน|yesterday", re.I)
_YEAR = re.compile(r"ปี|year", re.I)


def _trend(t: str, out: list) -> None:
    for k, (ra, rp) in _TREND.items():
        m = ra.search(t)
        old = new = None
        if m:
            old, new = float(m.group(1)), float(m.group(2))
        else:
            m = rp.search(t)
            if m:
                new, old = float(m.group(1)), float(m.group(2))
        if old is None or old <= 0 or old == new:
            continue
        if k == "cr" and new > 25:                  # µmol/L ทั้งคู่ → mg/dL (เกณฑ์ขึ้น 0.3 เป็นหน่วย mg/dL)
            old, new = round(old / 88.4, 2) if old > 25 else old, round(new / 88.4, 2)
        g = _grade(k, new)
        if not g:
            continue
        out[:] = [x for x in out if x[0] != k]
        out.append((k, new, g[0], g[1], g[2]))
        if k == "cr" and (new >= 1.5 * old or new - old >= 0.3):
            if _DAYS.search(t):
                _note(out, "cr", f"ครีเอตินินขึ้นจาก {old:g} เป็น {new:g} ภายในไม่กี่วัน — เข้าได้กับไตบาดเจ็บเฉียบพลัน (AKI ตาม KDIGO) ไปโรงพยาบาลวันนี้ ดื่มน้ำให้พอ และหยุดยาแก้ปวด NSAIDs",
                      f"creatinine rose from {old:g} to {new:g} within days — fits acute kidney injury (KDIGO AKI); go to hospital today, stay hydrated, stop NSAIDs", "urgent")
            else:
                _note(out, "cr", f"ครีเอตินินขึ้นจาก {old:g} เป็น {new:g} ({new / old:.1f} เท่า) — ถ้าเกิดภายใน 7 วันคือไตบาดเจ็บเฉียบพลัน ควรพบแพทย์เร็ว บอกยาที่เพิ่งกินและอาการท้องเสีย/อาเจียน",
                      f"creatinine rose from {old:g} to {new:g} ({new / old:.1f}×) — if within 7 days this is acute kidney injury; see a doctor soon", "high")
        if k == "egfr" and old - new >= 5:
            drop = old - new
            if _YEAR.search(t) or drop / old >= 0.25:
                _note(out, "egfr", f"eGFR ลดจาก {old:g} เหลือ {new:g} (ลด {drop:g}) — ถ้าภายใน 1 ปี ถือว่าไตเสื่อมเร็ว (KDIGO: ลด ≥ 5 ต่อปี) ควรพบอายุรแพทย์โรคไต",
                      f"eGFR fell from {old:g} to {new:g} (−{drop:g}) — within a year this is rapid decline (KDIGO ≥ 5/year); see a nephrologist", "high")


# ภาพเบลอ/OCR: "lO.5" (แอล-โอ) → 10.5 · "126,5" (จุลภาคแทนจุดทศนิยม) → 126.5 — แก้เฉพาะคำที่มีเลขปนอยู่แล้ว
_OCR_TOKEN = re.compile(r"(?<![A-Za-z\d])(?=[OlI\d.]*\d)(?=[\d.]*[OlI])[OlI\d]+(?:\.[OlI\d]+)?(?![A-Za-z])")
_COMMA_DEC = re.compile(r"(?<![\d,])(\d{1,3}),(\d{1,2})(?![\d,])")


def _ocr_fix(t: str) -> str:
    t = _OCR_TOKEN.sub(lambda m: m.group(0).replace("O", "0").replace("l", "1").replace("I", "1"), t)
    return _COMMA_DEC.sub(r"\1.\2", t)


# ใบผลไทยมักเขียนคู่ "SGOT/SGPT 52/78" — แยกเป็น "SGOT 52 SGPT 78" ก่อนอ่าน
_PAIR = re.compile(r"\b(s-?got|ast|s-?gpt|alt|ldl|hdl)\s*/\s*(s-?got|ast|s-?gpt|alt|ldl|hdl)\b\s*[:=]?\s*(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", _I)


def _split_pairs(t: str) -> str:
    return _PAIR.sub(lambda m: f"{m.group(1)} {m.group(3)} {m.group(2)} {m.group(4)}", t)


# จุดทศนิยมจางจากภาพเบลอ: ค่าเกินที่ร่างกายมีได้ แต่หาร 10 แล้วสมเหตุสมผล → ไม่แปลผล บอกให้ตรวจใบอีกครั้ง
# ชื่อค่า → (หน่วยที่ต้องระบุชัด, ช่วงที่พบบ่อยหลังเลื่อนจุด ต่ำ–สูง, สูงสุดที่ร่างกายมีได้)
_DECIMAL = {
    "cr": ({"mg/dl"}, 0.4, 3.0, 25),
    "k": ({"mmol/l", "meq/l"}, 2.0, 8.0, 10),
    "na": ({"mmol/l", "meq/l"}, 110, 170, 200),
    "hb": ({"g/dl"}, 4, 20, 25),
    "hba1c": ({"%"}, 4, 15, 20),
}


def _suspect(k: str, v: float, guess: float, unit: str):
    return (k, v, "watch",
            f"ค่านี้สูงเกินที่ร่างกายมีได้ — น่าจะจุดทศนิยมหายตอนถ่ายหรือพิมพ์ (อาจเป็น {guess:g}) ตรวจใบผลอีกครั้ง ระบบยังไม่แปลผลและไม่เอาไปคำนวณต่อ",
            f"impossible in the body — a decimal point was probably lost in the photo or typing (maybe {guess:g}); please re-check the slip. Not interpreted or used in calculations")


def _note(out: list, k: str, th: str, en: str, level: str | None = None) -> None:
    """ต่อข้อความท้ายค่าที่อ่านได้ (ถ้ามี) · level ถ้าให้มาจะยกระดับขึ้นเท่านั้น ไม่ลด"""
    for i, x in enumerate(out):
        if x[0] == k:
            g = x[2]
            if level and _ORDER[level] < _ORDER[g]:
                g = level
            out[i] = (x[0], x[1], g, x[3] + " · " + th, x[4] + " · " + en)
            return


def _val(out: list, k: str):
    return next((x[1] for x in out if x[0] == k), None)


_JAUNDICE = re.compile(r"ตัวเหลือง|ตาเหลือง|ดีซ่าน|ปัสสาวะสีเข้ม|jaundice|yellow (?:skin|eyes)", _I)
_HYPER_SX = re.compile(r"อาเจียน|หอบ|หายใจเร็ว|ซึม|สับสน|ปวดท้อง|ลมหายใจกลิ่น|vomit|confus|drows|breath", _I)
_BELLY = re.compile(r"ปวดท้อง|ปวดลิ้นปี่|ปวดร้าวไปหลัง|abdominal pain|stomach pain|belly pain", _I)
_DM = re.compile(r"เบาหวาน|diabet", _I)


_ASCVD = re.compile(r"โรคหัวใจ|หัวใจขาดเลือด|กล้ามเนื้อหัวใจตาย|ใส่ขดลวด|บายพาส|เส้นเลือดสมอง|อัมพ|stroke|heart attack|\bstent|bypass|\bascvd\b|coronary", _I)


_SGLT2 = re.compile(r"(?:empa|dapa|cana|ertu)gliflozin|jardiance|forxiga|invokana|synjardy|xigduo|sglt2", _I)
_STATIN = re.compile(r"\w*statin\b|สแตติน|ยาลดไขมัน|lipitor|crestor|zocor", _I)
_MUSCLE_SX = re.compile(r"ปวดเมื่อย|ปวดกล้ามเนื้อ|ปัสสาวะสีโค้ก|ปัสสาวะสีเข้ม|muscle (?:ache|pain)|dark urine", _I)
_BLEED = re.compile(r"เลือดออก|จ้ำเลือด|จุดเลือด|เลือดกำเดา|bleed|bruis", _I)
_SGLT2 = re.compile(r"sglt-?2|gliflozin|จาร์เดียนซ์|jardiance|forxiga|ฟอซิก้า|ยาขับน้ำตาลทางปัสสาวะ", re.I)
_KETONE = re.compile(r"(?:serum |blood )?ketones?\s*(?:[:=]\s*)?(?:positive|pos\b|\+)|beta[- ]?hydroxybutyrate|คีโตน(?:ในเลือด)?\s*(?:บวก|ขึ้น|สูง)", re.I)
_BIOTIN = re.compile(r"biotin|ไบโอติน|วิตามินบี ?7|vitamin b7", _I)


def _chronic(t: str, out: list, refs: dict | None = None) -> None:
    """ตรรกะข้ามค่า สำหรับใบผลโรคเรื้อรัง: ตับ โซเดียม น้ำตาล ไขมัน"""
    # ── ตับ ──
    alt, ast = _val(out, "alt"), _val(out, "ast")
    jaundice = bool(_JAUNDICE.search(t))
    for k, v in (("alt", alt), ("ast", ast)):
        if v is None:
            continue
        if v >= 200 and jaundice:
            _note(out, k, "สูงพร้อมตัว/ตาเหลือง — ควรไปโรงพยาบาลวันนี้", "high with yellow skin/eyes — go to hospital today", "urgent")
        elif 400 <= v < 1000:
            _note(out, k, "สูงเกิน 10 เท่า — ควรพบแพทย์ภายใน 1–2 วัน งดเหล้า ยาพาราเกินขนาด และสมุนไพรทุกชนิดไว้ก่อน", "over 10× normal — see a doctor within 1–2 days; stop alcohol, excess paracetamol and all herbal products for now")
    if alt and ast and ast > 40:
        if ast >= 2 * alt:
            _note(out, "ast", f"AST สูงกว่า ALT {ast / alt:.1f} เท่า — รูปแบบนี้พบบ่อยในตับจากแอลกอฮอล์ หรือมาจากกล้ามเนื้อ", f"AST is {ast / alt:.1f}× ALT — a pattern common with alcohol-related liver injury, or from muscle")
        elif alt <= 40:
            _note(out, "ast", "AST สูงแต่ ALT ปกติ — อาจมาจากกล้ามเนื้อ (ออกกำลังกายหนักก่อนเจาะ) งดออกกำลังหนัก 2–3 วันแล้วตรวจซ้ำ", "AST high with normal ALT — may come from muscle (hard exercise before the test); rest 2–3 days and recheck")
    # ── น้ำตาล ──
    glu = _val(out, "glucose")
    if glu is None:
        glu = _val(out, "glucose_pp")
    gk = "glucose" if _val(out, "glucose") is not None else "glucose_pp"
    hco3 = _val(out, "hco3")
    if glu is not None and glu >= 200 and hco3 is not None and R.is_dka(glu, hco3):
        _note(out, gk, f"น้ำตาลสูงพร้อมไบคาร์บอเนตต่ำ — เข้าได้กับภาวะเลือดเป็นกรดจากเบาหวาน (DKA) ไปห้องฉุกเฉินทันที โทร {EMS_TH}",
              f"high sugar with low bicarbonate — fits diabetic ketoacidosis (DKA); go to the ER now, call {EMS_TH}", "urgent")
    elif glu is not None and glu >= 250 and _HYPER_SX.search(t):
        _note(out, gk, f"น้ำตาลสูงพร้อมอาการ (อาเจียน หอบ ซึม) — ไปโรงพยาบาลวันนี้ โทร {EMS_TH} ถ้าซึมลง",
              f"high sugar with symptoms (vomiting, fast breathing, drowsy) — go to hospital today; call {EMS_TH} if getting drowsy", "urgent")
    na = _val(out, "na")
    if na is not None and glu is not None and glu >= 200:
        cna = round(R.katz_sodium(na, glu), 1)
        _note(out, "na", f"น้ำตาลสูงทำให้โซเดียมอ่านต่ำกว่าจริง — ปรับแล้ว ≈ {cna:g} (สูตร Katz)",
              f"high sugar makes sodium read low — corrected ≈ {cna:g} (Katz)",
              "urgent" if (cna > 155 or cna < 125) else None)   # ค่าที่ปรับแล้วเข้าขอบวิกฤต → ไม่ปล่อยให้ค่าดิบที่ดูปกติกว่าบัง
    a1c = _val(out, "hba1c")
    if a1c is not None:
        eag = round(R.eag_mgdl(a1c))
        _note(out, "hba1c", f"เทียบเป็นน้ำตาลเฉลี่ย ≈ {eag} mg/dL", f"estimated average glucose ≈ {eag} mg/dL")
        hb = _val(out, "hb")
        if hb is not None and hb < 11:
            _note(out, "hba1c", "ซีดอยู่ (Hb ต่ำกว่า 11) ค่า HbA1c อาจคลาดเคลื่อน — ดูน้ำตาลปลายนิ้วประกอบ",
                  "anemia (Hb under 11) can make HbA1c inaccurate — check finger-stick sugars too")
    # ── ไขมัน ──
    tc, hdl, tg, ldl = _val(out, "chol"), _val(out, "hdl"), _val(out, "tg"), _val(out, "ldl")
    if ldl is None and tc is not None and hdl is not None and tg is not None:
        if tg < 400:
            v = round(R.friedewald_ldl(tc, hdl, tg))
            g = _grade("ldl", v)
            out.append(("ldl", v, g[0], g[1] + " (คำนวณจาก TC − HDL − TG/5 สูตร Friedewald)", g[2] + " (calculated: TC − HDL − TG/5, Friedewald)"))
            ldl = v
        else:
            nh = round(tc - hdl)
            sl = R.sampson_ldl(tc, hdl, tg)
            if sl is not None and sl > 0:
                v = round(sl)
                g = _grade("ldl", v)
                out.append(("ldl", v, g[0], g[1] + " (TG สูงเกินสูตร Friedewald จึงคำนวณด้วยสูตร NIH/Sampson — ยืนยันด้วย direct LDL ได้)",
                            g[2] + " (TG too high for Friedewald, so calculated with the NIH/Sampson equation — confirm with direct LDL)"))
                ldl = v
            _note(out, "chol", f"TG เกิน 400 — ดู Non-HDL ประกอบ ≈ {nh} (ควรต่ำกว่า 130)",
                  f"TG over 400 — also look at non-HDL ≈ {nh} (aim under 130)")
    if hdl is not None and hdl < 50:
        from core import chronic_care as _cc
        sex = "f" if _cc._FEMALE.search(t) else None
    else:
        sex = None
    if sex == "f":
        _note(out, "hdl", "สำหรับผู้หญิงต่ำกว่าเกณฑ์ (ควร 50 ขึ้นไป)", "low for a woman (aim for 50+)", "watch")
    if tc is not None and tc >= 200 and hdl is not None and hdl >= 60 and ldl is not None and ldl < 130:
        _note(out, "chol", "รวมสูงเพราะไขมันดี (HDL) สูง และ LDL ยังดี — ไม่น่ากังวล", "total is high because protective HDL is high and LDL is fine — not a concern")
    tgt = R.ldl_target(on_dialysis=bool(re.search(r"ฟอกไต|ล้างไต|dialysis", t, re.I)), egfr=_val(out, "egfr"), uacr=_val(out, "uacr"), diabetes=bool(_DM.search(t)), ascvd=bool(_ASCVD.search(t)))
    if ldl is not None and tgt and ldl >= tgt[0]:
        _note(out, "ldl", f"เป้า LDL ของคุณคือต่ำกว่า {tgt[0]} ({tgt[1]}) — ปรึกษาแพทย์เรื่องยา",
              f"your LDL target is under {tgt[0]} ({tgt[2]}) — ask your doctor about treatment", "high")
    if ldl is not None and any(x[0] == "ldl" and "Friedewald" in x[3] for x in out) and ldl < R.c("FRIEDEWALD_LDL_CONFIRM"):
        _note(out, "ldl", "LDL คำนวณได้ต่ำกว่า 50 สูตรนี้คลาดเคลื่อนได้ — ควรยืนยันด้วยการตรวจ LDL โดยตรง (direct LDL)",
              "calculated LDL under 50 is unreliable — confirm with a direct LDL test")
    _more(t, out, refs or {})
    _indices(t, out)
    if tg is not None and tg >= 500 and _BELLY.search(t):
        _note(out, "tg", "ไตรกลีเซอไรด์สูงพร้อมปวดท้อง — อาจเป็นตับอ่อนอักเสบ ไปห้องฉุกเฉินทันที", "very high triglycerides with belly pain — possible pancreatitis; go to the ER now", "urgent")


_PREG_RX = re.compile(r"ตั้งครรภ์|ฝากครรภ์|อายุครรภ์|คนท้อง|ตั้งท้อง|กำลังท้อง|ท้อง(?:ได้)?\s*\d+\s*(?:เดือน|สัปดาห์|wk|week)|pregnan", re.I)
_NOT_PREG = re.compile(r"ไม่(?:ได้)?\s*(?:ตั้งครรภ์|ตั้งท้อง|ท้อง)|not\s+pregnant|non-?pregnant", re.I)


class _Preg:
    """"ไม่ตั้งครรภ์" ไม่ใช่คนท้อง — ตัดคำปฏิเสธออกก่อนค้นหา"""
    @staticmethod
    def search(t: str):
        return _PREG_RX.search(_NOT_PREG.sub(" ", t))


_PREG = _Preg()


def _trimester(t: str):
    m = re.search(r"(\d+)\s*(เดือน|สัปดาห์|wk|week)", t, re.I)
    if not m or not _PREG.search(t):
        if re.search(r"ไตรมาส(?:ที่)?\s*([123])|([123])(?:st|nd|rd) trimester", t, re.I):
            mm = re.search(r"ไตรมาส(?:ที่)?\s*([123])|([123])(?:st|nd|rd) trimester", t, re.I)
            return int(mm.group(1) or mm.group(2))
        return None
    n = int(m.group(1))
    if m.group(2) == "เดือน":
        return 1 if n <= 3 else 2 if n <= 6 else 3 if n <= 10 else None
    return 1 if n < 14 else 2 if n < 28 else 3 if n <= 42 else None


def _more(t: str, out: list, refs: dict) -> None:
    """ตับตามระดับ ACG · CK กับสแตติน · ไทรอยด์ · CBC · HHS · DKA แบบน้ำตาลไม่สูง"""
    female = bool(_FEMALE_RX().search(t))
    for k in ("alt", "ast"):
        v = _val(out, k)
        if v is None or v <= 0:
            continue
        uln = refs.get(k, (0, None))[1]
        src = "ค่าปกติบนใบผล" if uln else "ค่าปกติทั่วไปของแล็บไทย 40"
        uln = uln or 40.0
        g = R.acg_grade(v, uln)
        if g is not R.LiverGrade.NORMAL:
            _note(out, k, f"ระดับตาม ACG: {g.value} เทียบ{src} (×{v / uln:.1f})", f"ACG grade: {g.name.lower()} (×{v / uln:.1f} of ULN {uln:g})")
    ck = _val(out, "ck")
    if ck is not None:
        uln = refs.get("ck", (0, None))[1] or 200.0
        x = ck / uln
        if x > R.c("CK_STATIN_STOP_X_ULN") and _STATIN.search(t):
            _note(out, "ck", f"CK เกิน 10 เท่าของค่าปกติ (×{x:.0f}) ขณะกินสแตติน — หยุดยาไว้ก่อนแล้วพบแพทย์วันนี้ ตรวจการทำงานของไต",
                  f"CK over 10× normal (×{x:.0f}) on a statin — pause it and see a doctor today; check kidney function", "urgent")
        elif x >= 40:
            _note(out, "ck", f"สูงเกิน 40 เท่าของค่าปกติ — เสี่ยงไตวายจากกล้ามเนื้อสลาย", f"over 40× normal — risk of kidney injury from muscle breakdown", "urgent")
    # ค่าที่เกณฑ์ทั่วไปว่าปกติ แต่หลุดช่วงที่แล็บนั้นพิมพ์มา → บอกให้รู้ (ไม่ยกเกินระดับ "ติดตาม")
    _LOW_MATTERS = {"na", "k", "hb", "ca", "plt", "wbc", "alb", "hco3", "cl", "mcv", "mch", "glucose", "hdl", "egfr"}
    for i, x in enumerate(out):
        k, v = x[0], x[1]
        if x[2] != "ok" or k not in refs or k in ("tsh", "ft4", "ft3"):
            continue
        lo, hi = refs[k]
        side = "สูงกว่า" if v > hi else ("ต่ำกว่า" if v < lo and k in _LOW_MATTERS else None)
        if side:
            out[i] = (k, v, "watch", x[3] + f" · แต่{side}ช่วงปกติของแล็บนี้ ({lo:g}–{hi:g}) — ตรวจซ้ำหรือถามแพทย์",
                      x[4] + f" · but {'above' if v > hi else 'below'} this lab's range ({lo:g}–{hi:g}) — recheck or ask your doctor")
    # คีโตนบวก + ไบคาร์บอเนตต่ำ = เลือดเป็นกรดจากคีโตน ไม่ว่าน้ำตาลเท่าไร
    hco3_ = _val(out, "hco3")
    if hco3_ is not None and hco3_ < R.c("DKA_HCO3_BELOW") and _KETONE.search(t):
        _note(out, "hco3", f"คีโตนในเลือดบวกร่วมกับไบคาร์บอเนตต่ำ — เข้าได้กับภาวะเลือดเป็นกรดจากคีโตน (DKA) ไปห้องฉุกเฉินทันที โทร {EMS_TH}",
              f"positive blood ketones with low bicarbonate — fits ketoacidosis (DKA); go to the ER now, call {EMS_TH}", "urgent")
    if hco3_ is not None and hco3_ < R.c("DKA_HCO3_BELOW") and _SGLT2.search(t):
        _note(out, "hco3", f"กินยากลุ่ม SGLT2 (ชื่อลงท้าย -gliflozin) — เลือดเป็นกรดจากคีโตนได้แม้น้ำตาลไม่สูง (euglycemic DKA) หยุดยาและไปห้องฉุกเฉินทันที โทร {EMS_TH}",
              f"on an SGLT2 inhibitor (-gliflozin) — ketoacidosis can happen with near-normal sugar (euglycemic DKA); stop it and go to the ER now, call {EMS_TH}", "urgent")
    hbp = _val(out, "hb")
    if hbp is not None and 7 <= hbp < 13 and _PREG.search(t):
        tri = _trimester(t)
        cut = 10.5 if tri == 2 else 11.0
        lab = {1: "ไตรมาสแรก", 2: "ไตรมาสที่ 2", 3: "ไตรมาสที่ 3"}.get(tri, "ระหว่างตั้งครรภ์")
        i = next(j for j, x in enumerate(out) if x[0] == "hb")
        if hbp >= cut:
            out[i] = ("hb", hbp, "watch", f"ยังไม่ถือว่าซีดสำหรับคนท้อง{lab} (เกณฑ์ซีดคือต่ำกว่า {cut:g} — CDC/กรมอนามัย) เลือดจางลงเล็กน้อยตามธรรมชาติตอนตั้งครรภ์ กินยาบำรุงเลือดที่ได้จากฝากครรภ์ต่อ",
                      f"normal for pregnancy ({lab}; anemia is below {cut:g}) — blood naturally dilutes a little; keep taking the prenatal iron")
        else:
            out[i] = ("hb", hbp, "high", f"ซีดขณะตั้งครรภ์{'' if tri is None else ' (' + lab + ')'} — ต่ำกว่าเกณฑ์ {cut:g} กินยาธาตุเหล็ก+โฟลิกจากฝากครรภ์ให้ครบ แจ้งพยาบาลฝากครรภ์ และตรวจธาลัสซีเมียทั้งคู่ถ้ายังไม่ได้ตรวจ",
                      f"anemia in pregnancy (below {cut:g}) — take the prenatal iron+folate, tell your antenatal nurse, and get thalassemia screening for both partners if not done")
    eg0, ua0 = _val(out, "egfr"), _val(out, "uacr")
    if eg0 is not None and ua0 is not None:
        from core import chronic_care as _ccx
        g, a = _ccx.gfr_category(eg0), _ccx.albuminuria_category(ua0)
        col = _ccx.risk_level(g, a)
        name = {"green": ("เขียว — ความเสี่ยงต่ำ", "green — low risk"), "yellow": ("เหลือง — เสี่ยงปานกลาง", "yellow — moderately increased"),
                "orange": ("ส้ม — เสี่ยงสูง", "orange — high risk"), "red": ("แดง — เสี่ยงสูงมาก", "red — very high risk")}[col]
        ckd = _ccx.has_ckd(g, a)
        th = f"ตาราง KDIGO: {g}{a} = {name[0]}"
        en = f"KDIGO grid: {g}{a} = {name[1]}"
        if ckd:
            th += " · นับเป็นโรคไตเรื้อรังเมื่อผิดปกติต่อเนื่องเกิน 3 เดือน (ตรวจซ้ำยืนยัน)"
            en += " · counts as chronic kidney disease only if it persists over 3 months (repeat to confirm)"
        elif ckd is False:
            th += " · ยังไม่เข้าเกณฑ์โรคไตเรื้อรัง"
            en += " · does not meet the CKD definition"
        per = _ccx.checks_per_year(g, a)
        if per:
            th += f" · ควรตรวจค่าไตปีละ {per}{'+' if per >= 4 else ''} ครั้ง"
            en += f" · check kidney tests {per}{'+' if per >= 4 else ''}×/year"
        if _ccx.needs_nephrologist(g, a):
            th += " · ควรพบอายุรแพทย์โรคไต"
            en += " · should see a nephrologist"
        _note(out, "egfr", th, en, {"yellow": "watch", "orange": "high", "red": "high"}.get(col))
    kv = _val(out, "k")
    if kv is not None and 5.0 < kv < 6.0:          # ≥ 6 เป็นวิกฤต ข้อความไปโรงพยาบาลมีอยู่แล้ว
        from core.drug_pairs import substances as _subs0
        raise_k = set(_subs0(t)) & {"acei", "arb", "spironolactone", "potassium"}
        if raise_k:
            if kv > 5.5:
                _note(out, "k", "กินยาที่ทำให้โพแทสเซียมสูง (ACEI/ARB/สไปโรโนแลคโตน/โพแทสเซียมเสริม) อยู่ด้วย — โทรหาแพทย์วันนี้ งดเกลือโลโซเดียมและผลไม้โพแทสเซียมสูง อย่าหยุดยาเองถ้ายังไม่ได้คุยกับแพทย์",
                      "taking a potassium-raising medicine (ACEI/ARB/spironolactone/supplement) — call your doctor today; avoid low-sodium salt and high-potassium fruit; don't stop medicine on your own before talking to them", "high")
            else:
                _note(out, "k", "กินยาที่ทำให้โพแทสเซียมสูงอยู่ — ค่า 5.1–5.5 มักยังใช้ยาต่อได้ (KDIGO) แต่ควรตรวจซ้ำตามนัด และงดเกลือโลโซเดียม",
                      "on a potassium-raising medicine — 5.1–5.5 usually allows continuing (KDIGO) but recheck as scheduled and avoid low-sodium salt")
    eg = _val(out, "egfr")
    if eg is not None and eg < 60:
        from core.drug_pairs import substances as _subs
        sub = set(_subs(t))
        nsaid = sub & {"ibuprofen", "diclofenac", "naproxen", "mefenamic", "celecoxib"}
        if nsaid:
            _note(out, "egfr", "ไตทำงานลดลงแล้ว ยาแก้ปวดกลุ่ม NSAIDs ที่กล่าวถึงเสี่ยงไตวายเฉียบพลัน — ถามแพทย์หรือเภสัชกรก่อนกินต่อ ใช้พาราเซตามอลแทนตามขนาด",
                  "kidney function is already reduced — the NSAID painkiller mentioned risks acute kidney injury; ask before continuing, use paracetamol instead", "high")
        if "metformin" in sub and int(eg + 0.5) < 30:
            _note(out, "egfr", "eGFR ต่ำกว่า 30 — ไม่ควรใช้เมทฟอร์มิน (เสี่ยงกรดแลคติกคั่ง ตามฉลากยา FDA) อย่าหยุดยาเบาหวานเอง ติดต่อแพทย์เพื่อเปลี่ยนยาโดยเร็ว",
                  "eGFR below 30 — metformin should not be used (lactic-acidosis risk, FDA label); don't stop diabetes medicine yourself, contact your doctor soon to switch", "high")
        elif "metformin" in sub and int(eg + 0.5) < 45:
            _note(out, "egfr", "eGFR 30–44 — แพทย์มักลดขนาดเมทฟอร์มิน (ไม่เกิน 1,000 มก./วัน) ถามแพทย์ในนัดถัดไป",
                  "eGFR 30–44 — metformin is usually reduced (max 1,000 mg/day); ask at your next visit")
    lip = _val(out, "lipase")
    if lip is not None:
        uln = refs.get("lipase", (0, None))[1] or 60.0
        if lip > 3 * uln and ((_val(out, "tg") or 0) >= 500 or _BELLY.search(t)):
            _note(out, "lipase", f"lipase เกิน 3 เท่าของค่าปกติ (×{lip / uln:.1f})" + (" ร่วมกับไตรกลีเซอไรด์สูงมาก" if (_val(out, "tg") or 0) >= 500 else "")
                  + " — เข้าได้กับตับอ่อนอักเสบเฉียบพลัน ไปห้องฉุกเฉินวันนี้ งดอาหารและน้ำไว้ก่อน",
                  f"lipase over 3× normal (×{lip / uln:.1f}) — fits acute pancreatitis; go to the ER today and don't eat for now", "urgent")
    # ใบผลพิมพ์ช่วงปกติมา → ตัดสินค่าไทรอยด์จากช่วงนั้นแทนค่าเริ่มต้น (ชุดน้ำยาแต่ละแล็บต่างกัน)
    for i, x in enumerate(out):
        if x[0] in ("tsh", "ft4", "ft3") and x[0] in refs:
            lo, hi = refs[x[0]]
            v = x[1]
            if lo <= v <= hi:
                out[i] = (x[0], v, "ok", f"ปกติตามช่วงของแล็บนี้ ({lo:.3g}–{hi:.3g})", f"normal for this lab's range ({lo:.3g}–{hi:.3g})")
            elif x[2] == "ok":
                side = ("สูงกว่า", "above") if v > hi else ("ต่ำกว่า", "below")
                out[i] = (x[0], v, "watch", f"{side[0]}ช่วงของแล็บนี้ ({lo:.3g}–{hi:.3g}) — ดูคู่กับค่าไทรอยด์ตัวอื่น",
                          f"{side[1]} this lab's range ({lo:.3g}–{hi:.3g}) — read with the other thyroid values")
    ft4_ = _val(out, "ft4")
    if ft4_ is None and _val(out, "tsh") is not None and re.search(r"(?:ft4|free t4|ที4)\s*(?:ยัง|ก็)?\s*(?:ปกติ|normal)", t, re.I):
        lo4, hi4 = refs.get("ft4", R.THYROID_DEFAULT["ft4"])
        ft4_ = (lo4 + hi4) / 2                 # ผู้ใช้บอกว่า FT4 ปกติ — ใช้กลางช่วงเพื่อแยกรูปแบบ
    th = R.thyroid_pattern(_val(out, "tsh"), ft4_, _val(out, "ft3"),
                           {k: v for k, v in refs.items() if k in ("tsh", "ft4", "ft3")})
    if th:
        _note(out, "tsh", th[1], th[2], "high" if th[0] in ("overt_hypo", "overt_hyper", "discordant") else "watch")
    if _val(out, "tsh") is not None and _BIOTIN.search(t):
        _note(out, "tsh", "กินไบโอตินอยู่ทำให้ผลไทรอยด์เพี้ยนได้ — หยุด 2–3 วันก่อนเจาะซ้ำ", "biotin can distort thyroid results — stop it 2–3 days before retesting")
    hb, wbc, plt = _val(out, "hb"), _val(out, "wbc"), _val(out, "plt")
    if hb is not None and plt is not None and wbc is not None:
        w = wbc * 1000 if wbc < 100 else wbc
        p = plt * 1000 if plt < 1000 else plt
        if hb < 12 and w < 4000 and p < 150000:
            _note(out, "hb", "เม็ดเลือดต่ำทั้ง 3 สาย (แดง ขาว เกล็ด) — ควรพบแพทย์เร็วเพื่อตรวจไขกระดูก", "all three blood lines low (pancytopenia) — see a doctor soon", "high")
    if plt is not None:
        p = plt * 1000 if plt < 1000 else plt
        if p < 10000:
            _note(out, "plt", "ต่ำกว่า 10,000 เสี่ยงเลือดออกรุนแรงเอง — ไปโรงพยาบาลทันที", "under 10,000: risk of serious spontaneous bleeding — go to hospital now", "urgent")
        elif p < 50000:
            _note(out, "plt", "ต่ำกว่า 50,000 ห้ามทำหัตถการ ถอนฟัน ฉีดยาเข้ากล้ามโดยไม่แจ้งแพทย์", "under 50,000: no procedures, dental extraction or IM injections without telling the doctor")
        if p < 100000 and not _BLEED.search(t) and (hb is None or hb >= 12) and (wbc is None or 4 <= wbc < 100 or 4000 <= wbc):
            _note(out, "plt", "ถ้าไม่มีอาการเลือดออกเลยและค่าอื่นปกติ อาจเป็นเกล็ดเลือดจับกลุ่มในหลอดเลือด EDTA (ต่ำหลอก) — ขอเจาะซ้ำด้วยหลอด citrate",
                  "with no bleeding and other counts normal, this may be EDTA clumping (pseudothrombocytopenia) — ask for a repeat in a citrate tube")
    glu = _val(out, "glucose")
    if glu is None:
        glu = _val(out, "glucose_pp")
    gk = "glucose" if _val(out, "glucose") is not None else "glucose_pp"
    na, hco3 = _val(out, "na"), _val(out, "hco3")
    if glu is not None and na is not None and R.is_hhs(glu, na):
        _note(out, gk, f"น้ำตาล 600 ขึ้นไป และความเข้มข้นเลือด ≈ {R.effective_osm(na, glu):.0f} (เกิน 300) — เข้าได้กับภาวะน้ำตาลสูงขาดน้ำรุนแรง (HHS) ไปห้องฉุกเฉินทันที โทร {EMS_TH}",
              f"sugar 600 or more with effective osmolality ≈ {R.effective_osm(na, glu):.0f} (over 300) — fits HHS; go to the ER now, call {EMS_TH}", "urgent")
    if hco3 is not None and hco3 < R.c("DKA_HCO3_BELOW") and (glu is None or glu < 200) and _SGLT2.search(t):
        _note(out, "hco3", "กินยากลุ่ม SGLT2 (เช่น Jardiance, Forxiga) แล้วไบคาร์บอเนตต่ำ — เกิดเลือดเป็นกรดจากคีโตนได้แม้น้ำตาลไม่สูง ถ้าคลื่นไส้ อาเจียน หอบ ไปห้องฉุกเฉิน และอย่าหยุดอินซูลินเอง",
              "on an SGLT2 drug with low bicarbonate — ketoacidosis can happen even with normal sugar; with nausea, vomiting or fast breathing go to the ER, and don't stop insulin yourself", "urgent")
    tg = _val(out, "tg")
    if tg is not None and tg >= 1000:
        _note(out, "tg", "เลือดขุ่นมากรบกวนผลแล็บอื่น — โซเดียมอาจต่ำหลอก และ amylase อาจปกติหลอก ถ้าปวดท้องให้ตรวจ lipase",
              "milky serum disturbs other tests — sodium may read falsely low and amylase falsely normal; check lipase if there is belly pain")


def _add(out: list, k: str, v: float, th: str, en: str) -> None:
    g = _grade(k, v)
    if g and not any(x[0] == k for x in out):
        out.append((k, v, g[0], (g[1] + " · " if g[1] else "") + th, (g[2] + " · " if g[2] else "") + en))


def _indices(t: str, out: list) -> None:
    """ดัชนีที่คำนวณจากหลายค่า: แอนไอออนแก็ป · FIB-4 · Mentzer · TSAT · บิลิรูบิน"""
    na, cl, hco3, alb = (_val(out, k) for k in ("na", "cl", "hco3", "alb"))
    if na is not None and cl is not None and hco3 is not None:
        ag = round(R.anion_gap(na, cl, hco3, alb), 1)
        how = "Na − (Cl + HCO3)" + (" ปรับตามอัลบูมินแล้ว" if alb is not None and alb < 4 else "")
        _add(out, "ag", ag, f"คำนวณจาก {how}", f"calculated: Na − (Cl + HCO3)" + (", albumin-corrected" if alb is not None and alb < 4 else ""))
    ast, alt, plt = _val(out, "ast"), _val(out, "alt"), _val(out, "plt")
    if ast and alt and plt and not any(x[0] == "fib4" for x in out):
        from core import chronic_care as _cc
        age = _cc.parse_text(t).get("age")
        pk = plt if plt < 1000 else plt / 1000          # ×10⁹/L
        if age is not None and age >= 35:
            f = R.fib4(age, ast, alt, pk)
            if f is not None:
                band = R.fib4_band(f, age)
                txt = {"low": ("ความเสี่ยงพังผืดในตับต่ำ — ตรวจซ้ำทุก 1–3 ปีถ้ามีไขมันพอกตับหรือเบาหวาน", "low risk of liver fibrosis — recheck every 1–3 years if you have fatty liver or diabetes"),
                       "mid": ("อยู่ในช่วงก้ำกึ่ง — ควรตรวจความแข็งของตับ (FibroScan) เพิ่ม", "indeterminate — a liver stiffness scan (FibroScan) is the next step"),
                       "high": ("เสี่ยงพังผืดในตับมาก — ควรพบแพทย์ระบบทางเดินอาหารและตับ", "high risk of liver fibrosis — see a liver specialist")}[band]
                lvl = {"low": "ok", "mid": "watch", "high": "high"}[band]
                out.append(("fib4", round(f, 2), lvl, txt[0] + f" (คำนวณจากอายุ {age:g} AST ALT และเกล็ดเลือด)", txt[1] + f" (from age {age:g}, AST, ALT and platelets)"))
    eg, ua = _val(out, "egfr"), _val(out, "uacr")
    if eg is not None and ua is not None and 10 <= eg < 60:
        from core import chronic_care as _cc
        p = _cc.parse_text(t)
        if p.get("age") is not None and p.get("sex") in ("m", "f"):
            r = R.kfre(p["age"], p["sex"] == "m", eg, ua)
            if r:
                r2, r5 = r
                if r2 > R.c("KFRE_PREP_2Y"):
                    adv, aen, lvl = "ควรคุยกับแพทย์โรคไตเรื่องเตรียมการฟอกไต/ปลูกถ่ายไตตั้งแต่ตอนนี้", "talk with a kidney specialist now about preparing for dialysis or transplant", "high"
                elif r5 > R.c("KFRE_REFER_5Y"):
                    adv, aen, lvl = "ควรอยู่ในการดูแลของอายุรแพทย์โรคไต", "should be under a kidney specialist's care", "high"
                else:
                    adv, aen, lvl = "ความเสี่ยงต่ำ — คุมความดัน น้ำตาล และเลี่ยงยาแก้ปวดกลุ่ม NSAIDs ต่อไป", "low risk — keep controlling blood pressure and sugar, and avoid NSAID painkillers", "watch"
                _note(out, "egfr", f"โอกาสไตวายต้องฟอกไต (สูตร KFRE): 2 ปี ≈ {r2:.1f}% · 5 ปี ≈ {r5:.1f}% — {adv}",
                      f"kidney failure risk (KFRE): 2-year ≈ {r2:.1f}% · 5-year ≈ {r5:.1f}% — {aen}", lvl)
    mcv, rbc = _val(out, "mcv"), _val(out, "rbc")
    if mcv is not None and rbc and mcv < 80:
        m = R.mentzer(mcv, rbc)
        if m:
            side = ("เอียงไปทางพาหะธาลัสซีเมีย", "leans toward thalassemia trait") if m < R.c("MENTZER_EDGE") else ("เอียงไปทางขาดธาตุเหล็ก", "leans toward iron deficiency")
            _note(out, "mcv", f"ดัชนี Mentzer (MCV÷RBC) ≈ {m:.1f} {side[0]} — เป็นแค่การคัดกรอง ยืนยันด้วย Hb typing/เฟอร์ริติน",
                  f"Mentzer index (MCV÷RBC) ≈ {m:.1f}, {side[1]} — screening only; confirm with Hb typing/ferritin")
    iron, tibc = _val(out, "iron"), _val(out, "tibc")
    if iron and tibc:
        ts = R.tsat(iron, tibc)
        if ts is not None:
            _add(out, "tsat", round(ts, 1), "คำนวณจากเหล็กในเลือด ÷ TIBC", "calculated: serum iron ÷ TIBC")
    fe = _val(out, "ferritin")
    if fe is not None and fe < 30 and _val(out, "hb") is not None and _val(out, "hb") < 12:
        _note(out, "hb", "ซีดร่วมกับเฟอร์ริตินต่ำ — เข้าได้กับซีดจากขาดธาตุเหล็ก ควรหาสาเหตุที่เสียเลือด", "anemia with low ferritin — fits iron-deficiency anemia; look for blood loss")
    tb, db = _val(out, "tbil"), _val(out, "dbil")
    if tb and db is not None and 1.2 < tb <= 5 and db / tb < 0.2 and (alt is None or alt <= 40) and (ast is None or ast <= 40):
        _note(out, "tbil", "บิลิรูบินชนิดตรงน้อยและค่าตับปกติ — มักเป็นภาวะกิลเบิร์ต (ไม่อันตราย) ถ้าไม่ซีด", "mostly indirect bilirubin with normal liver enzymes — often Gilbert's syndrome (harmless) if there's no anemia")


def _FEMALE_RX():
    from core import chronic_care as _cc
    return _cc._FEMALE


def _egfr_from_cr(t: str, out: list) -> None:
    """ใบผลมีครีเอตินินแต่ไม่มี eGFR และบอกอายุกับเพศมา → คำนวณ eGFR (CKD-EPI 2021) ใส่ให้ด้วย"""
    cr = next((x for x in out if x[0] == "cr"), None)
    if not cr or any(x[0] == "egfr" for x in out):
        return
    from core import chronic_care as _cc
    p = _cc.parse_text(t)
    age, sex = p.get("age"), p.get("sex")
    if age is None or sex is None:
        return
    if age < 18:
        i = out.index(cr)
        out[i] = (cr[0], cr[1], cr[2], cr[3] + " · อายุต่ำกว่า 18 ปี ใช้สูตร eGFR ผู้ใหญ่ไม่ได้ ให้กุมารแพทย์ประเมิน",
                  cr[4] + " · under 18: the adult eGFR formula doesn't apply; ask a paediatrician")
        return
    e = _cc.egfr_ckd_epi_2021(cr[1], age, sex)
    g = _grade("egfr", e) if e else None
    if g:
        sx = "หญิง" if sex == "f" else "ชาย"
        out.append(("egfr", e, g[0], g[1] + f" (คำนวณจากครีเอตินิน {cr[1]:g} อายุ {age:g} เพศ{sx} — CKD-EPI 2021)",
                    g[2] + f" (calculated from creatinine {cr[1]:g}, age {age:g}, {'female' if sex == 'f' else 'male'} — CKD-EPI 2021)"))


_U_NA = re.compile(r"(?:(?:urine|ปัสสาวะ)\s*(?:sodium|na\+?|โซเดียม)|โซเดียมในปัสสาวะ)" + r"\s*(?:[:=]|คือ)?\s*(\d+(?:\.\d+)?)", re.I)
_DIURETIC = re.compile(r"furosemide|lasix|ยาขับปัสสาวะ|hydrochlorothiazide|\bhctz\b|diuretic", re.I)


def _urine_cr(t: str, m):
    """ครีเอตินินในปัสสาวะ → mg/dL · แล็บที่ใช้หน่วย SI รายงานเป็น mmol/L (1 mmol/L = 11.312 mg/dL จากมวลโมเลกุล 113.12)
    เดิมอ่าน "8 mmol/L" เป็น 8 mg/dL ทำให้ไข่ขาวในปัสสาวะดูสูงกว่าจริงราว 11 เท่า"""
    v = float(m.group(1))
    u = re.match(r"\s*([mµμu]mol\s*/\s*l|g\s*/\s*l|mg\s*/\s*l)\b", t[m.end():], re.I)
    if not u:
        return v
    k = re.sub(r"\s", "", u.group(1)).lower()
    return v * {"mmol/l": 11.312, "g/l": 100, "mg/l": 0.1}.get(k, 0.011312)


def _fena(t: str, out: list) -> None:
    """FENa = (โซเดียมปัสสาวะ × ครีเอตินินเลือด) ÷ (โซเดียมเลือด × ครีเอตินินปัสสาวะ) × 100 — Espinel 1976"""
    if any(x[0] == "fena" for x in out):
        return
    un, uc = _U_NA.search(t), _U_CR.search(t)
    na = next((x[1] for x in out if x[0] == "na"), None)
    cr = next((x[1] for x in out if x[0] == "cr"), None)
    if not (un and uc and na and cr) or float(uc.group(1)) <= 0:
        return
    v = round(float(un.group(1)) * cr / (na * _urine_cr(t, uc)) * 100, 2)
    g = _grade("fena", v)
    th, en = g[1] + " (คำนวณจากโซเดียมและครีเอตินินในเลือดกับปัสสาวะ)", g[2] + " (calculated from blood and urine sodium and creatinine)"
    if _DIURETIC.search(t):
        th += " · กินยาขับปัสสาวะอยู่ FENa จะสูงหลอก — ให้แพทย์ดู FEUrea แทน"
        en += " · on a diuretic FENa reads falsely high — ask about FEUrea instead"
    out.append(("fena", v, g[0], th, en))


def _derived(t: str, out: list) -> None:
    """ค่าที่คำนวณต่อจากค่าที่อ่านได้: UACR จากไมโครอัลบูมิน + ครีเอตินินในปัสสาวะ · อัตราส่วน BUN/Cr"""
    if not any(x[0] == "uacr" for x in out):
        a, c = _U_ALB.search(t), _U_CR.search(t)
        if a and c and float(c.group(1)) > 0:
            ua = _UNIT.match(t, a.end())
            mult = 1000 if ua and re.sub(r"\s", "", ua.group(1)).lower() == "mg/dl" else 100   # mg/L ×100 · mg/dL ×1000
            v = round(float(a.group(1)) * mult / _urine_cr(t, c), 1)
            g = _grade("uacr", v)
            out.append(("uacr", v, g[0], g[1] + " (คำนวณจากไมโครอัลบูมินและครีเอตินินในปัสสาวะ)",
                        g[2] + " (calculated from urine microalbumin and creatinine)"))
    ca = next((x for x in out if x[0] == "ca"), None)
    alb = next((x for x in out if x[0] == "alb"), None)
    if ca and alb and alb[1] < 4.0:
        cc = round(ca[1] + 0.8 * (4.0 - alb[1]), 1)   # แคลเซียมปรับตามอัลบูมิน (ไม่ใช้กับแคลเซียมอิสระ)
        g = _grade("ca", cc)
        if g:
            out[out.index(ca)] = ("ca", ca[1], g[0], f"ปรับตามอัลบูมินแล้ว ≈ {cc:g} — " + g[1], f"albumin-corrected ≈ {cc:g} — " + g[2])
            ca = out[[x[0] for x in out].index("ca")]
    # แคลเซียมสูง + ไตเสื่อม + ซีด มาพร้อมกัน → ให้แพทย์หาสาเหตุให้ครบ (เช่น โรคของไขกระดูก) ไม่ใช่แค่ปรับอาหาร
    eg = next((x for x in out if x[0] == "egfr"), None)
    hb = next((x for x in out if x[0] == "hb"), None)
    if ca and eg and hb and eg[1] < 60 and hb[1] < 11:
        eff = ca[1] + 0.8 * (4.0 - alb[1]) if alb and alb[1] < 4.0 else ca[1]
        if eff > 10.5:
            i = out.index(ca)
            out[i] = (ca[0], ca[1], "high", ca[3] + " · แคลเซียมสูงพร้อมไตลดลงและซีด — ควรให้แพทย์ตรวจหาสาเหตุให้ครบ อย่ารอนัดปกติ",
                      ca[4] + " · high calcium with reduced kidney function and anemia — ask a doctor to look for the cause soon")
            ca = out[i]
    ph = next((x for x in out if x[0] == "phos"), None)
    if ca and ph and ca[1] * ph[1] > 55:
        i = out.index(ph)
        out[i] = (ph[0], ph[1], ph[2], ph[3] + f" · แคลเซียม×ฟอสฟอรัส ≈ {ca[1] * ph[1]:.0f} (เกิน 55) เสี่ยงหินปูนเกาะหลอดเลือด — คุมฟอสฟอรัสก่อน",
                  ph[4] + f" · calcium×phosphorus ≈ {ca[1] * ph[1]:.0f} (over 55) — risk of vessel calcification; control phosphorus first")
    bun = next((x for x in out if x[0] == "bun"), None)
    cr = next((x for x in out if x[0] == "cr"), None)
    if bun and cr and cr[1] > 0 and bun[1] > 20 and bun[1] / cr[1] > 20:
        r = bun[1] / cr[1]
        i = out.index(bun)
        out[i] = (bun[0], bun[1], bun[2],
                  bun[3] + f" · BUN/Cr ≈ {r:.0f} (เกิน 20) มักมาจากดื่มน้ำน้อยหรือกินโปรตีนมากก่อนเจาะเลือด — ดื่มน้ำพอแล้วตรวจซ้ำ ถ้าถ่ายดำให้พบแพทย์เร็ว",
                  bun[4] + f" · BUN/Cr ≈ {r:.0f} (over 20) — often low fluids or high protein before the test; recheck when well hydrated, and see a doctor soon if stools are black")


# คำถามที่พบบ่อยจากผู้ใช้จริง (ชุดคำถามในสเปก Medical Specs 4) — คำตอบสั้น ไม่วินิจฉัย ไม่สั่งยา
_FAQ = [
    (re.compile(r"(?:biotin|ไบโอติน)", _I),
     "ไบโอติน (วิตามินบี 7) ขนาดสูงรบกวนการตรวจไทรอยด์และฮอร์โมนหลายตัวได้จริง — ผลอาจดูเหมือนไทรอยด์เป็นพิษทั้งที่ไม่ใช่ ควรหยุดอย่างน้อย 2–3 วัน (ถ้ากินขนาดสูงมาก หยุด 1 สัปดาห์) ก่อนเจาะเลือด และบอกแล็บว่ากินอยู่",
     "High-dose biotin (vitamin B7) really can distort thyroid and other hormone tests — it can look like an overactive thyroid. Stop it at least 2–3 days (a week for very high doses) before the test and tell the lab."),
    (re.compile(r"\A(?=.*\btg\b)(?=.*(?:ไทรอยด์|thyroid))", _I | re.S),
     "ในใบตรวจไทรอยด์ \"Tg\" คือ thyroglobulin (โปรตีนจากต่อมไทรอยด์ ใช้ติดตามหลังรักษามะเร็งไทรอยด์) ไม่ใช่ไตรกลีเซอไรด์ ซึ่งอยู่ในชุดตรวจไขมันและมีหน่วย mg/dL · ส่วน Anti-Tg คือภูมิต้านทานต่อไทรอยด์ — ให้แพทย์ที่สั่งตรวจแปลผล",
     "On a thyroid report \"Tg\" is thyroglobulin (used to follow thyroid cancer treatment), not triglycerides, which are on the lipid panel in mg/dL. Anti-Tg is a thyroid antibody — ask the doctor who ordered it."),
    (re.compile(r"\bca\s*(?:19-?9|125|15-?3|72-?4)\b", _I),
     "CA 19-9 / CA 125 เป็นสารบ่งชี้มะเร็ง ไม่ใช่แคลเซียม (แคลเซียมเขียนว่า Calcium หน่วย mg/dL) · ค่าเกินเล็กน้อยพบได้จากเหตุอื่นหลายอย่าง เช่น อักเสบ ท่อน้ำดีอุดตัน ประจำเดือน และค่าปกติก็ไม่ได้ตัดมะเร็งออก จึงไม่ใช้คัดกรองคนทั่วไป — ให้แพทย์ที่สั่งตรวจแปลผลร่วมกับอาการ",
     "CA 19-9 / CA 125 are tumour markers, not calcium (calcium is written Calcium, mg/dL). Mild rises have many non-cancer causes and normal values don't rule cancer out, so they aren't screening tests — have the ordering doctor interpret them."),
    (re.compile(r"calcium score|\bcac\b|agatston|หินปูน(?:เกาะ)?(?:ที่)?(?:หลอดเลือด)?หัวใจ", _I),
     "Calcium Score (CAC) คือปริมาณหินปูนในผนังหลอดเลือดหัวใจจากการสแกน ไม่ใช่แคลเซียมในเลือด และไม่ได้มาจากการกินแคลเซียม — ไม่ต้องหยุดแคลเซียมเม็ดเอง · ค่าเกิน 100 (โดยเฉพาะเกิน 300–400) แปลว่าเสี่ยงโรคหัวใจสูง แพทย์มักให้คุม LDL เข้มขึ้น",
     "A calcium score (CAC) measures calcified plaque in the heart arteries on a scan — not blood calcium, and not caused by calcium pills (don't stop them on your own). Over 100 (especially 300–400+) means high heart risk; doctors usually aim for lower LDL."),
    (re.compile(r"(?:diclofenac|naproxen|ibuprofen|ไดโคลฟีแนค).{0,20}(?:sodium|โซเดียม)", _I | re.S),
     "\"Sodium\" ในชื่อยา (เช่น Diclofenac sodium) คือรูปเกลือของยา มีโซเดียมน้อยมาก ไม่ใช่ปัญหา — แต่ตัวยา Diclofenac เป็นยาแก้ปวดกลุ่ม NSAIDs ที่ทำให้ไตแย่ลงได้ คนเป็นโรคไตควรถามแพทย์หรือเภสัชกรก่อนกิน และอย่ากินเองต่อเนื่อง",
     "\"Sodium\" in a drug name (e.g. Diclofenac sodium) is just the salt form — negligible sodium. The real issue is that diclofenac is an NSAID that can harm the kidneys; with kidney disease ask your doctor or pharmacist before taking it."),
    (re.compile(r"\A(?=.*(?:pril\b|-pril|sartan|ace ?i|arb|ยาลดความดัน))(?=.*(?:โพแทสเซียม|potassium|\bk\b))", _I | re.S),
     "ยากลุ่ม -pril (ACEi) หรือ -sartan (ARB) ทำให้โพแทสเซียมขึ้นได้เล็กน้อย และยากลุ่มนี้ช่วยชะลอไตเสื่อม — ถ้าโพแทสเซียมไม่เกิน 5.5 แนวทางสมาคมโรคไตฯ ให้หาสาเหตุและแก้ก่อน ไม่ต้องรีบหยุดยา อย่าหยุดเอง · ลดผลไม้โพแทสเซียมสูง (กล้วย ส้ม ทุเรียน) และเลี่ยงเกลือทดแทนโพแทสเซียม แล้วแจ้งแพทย์",
     "-pril (ACEi) or -sartan (ARB) drugs can raise potassium slightly and they protect the kidneys — if potassium is 5.5 or below, the cause is fixed first without rushing to stop the drug. Don't stop it yourself; cut high-potassium fruit and salt substitutes and tell your doctor."),
    (re.compile(r"\A(?=.*(?:ธาลัส|thalass|พาหะ))(?=.*(?:น้ำตาลสะสม|hba1c|a1c))", _I | re.S),
     "ในคนที่เป็นพาหะหรือโรคธาลัสซีเมีย/HbE ค่าน้ำตาลสะสม (HbA1c) มักต่ำกว่าความจริง เพราะเม็ดเลือดแดงอายุสั้นหรือฮีโมโกลบินผิดชนิดรบกวนการวัด — ให้ดูน้ำตาลอดอาหารหรือน้ำตาลปลายนิ้วเป็นหลัก หรือถามแพทย์เรื่องตรวจ fructosamine แทน",
     "With thalassemia or HbE, HbA1c often reads falsely low (shorter red-cell life or abnormal hemoglobin) — rely more on fasting or finger-stick sugars, or ask about a fructosamine test."),
    (re.compile(r"\A(?=.*(?:ldl|ไขมันเลว))(?=.*(?:คำนวณไม่ได้|เว้นว่าง|ไม่สามารถคำนวณ|calc))", _I | re.S),
     "ช่อง LDL ว่างเพราะแล็บคำนวณ LDL จากสูตร (TC − HDL − TG/5) ซึ่งใช้ไม่ได้เมื่อไตรกลีเซอไรด์ถึง 400 — ไม่ได้แปลว่า LDL ปกติ ให้ดูค่า Non-HDL (คอเลสเตอรอลรวม − HDL ควรต่ำกว่า 130) หรือขอตรวจ Direct LDL · ถ้าส่งค่า TC และ HDL มา ระบบจะคำนวณให้",
     "LDL is blank because labs calculate it (TC − HDL − TG/5), which fails when triglycerides reach 400 — it doesn't mean LDL is normal. Use non-HDL (TC − HDL, aim under 130) or ask for a direct LDL; send TC and HDL and the system will compute it."),
]


def faq(text: str, lang: str = "th"):
    """คำตอบสั้นสำหรับคำถามที่พบบ่อย · คืน list ของข้อความ (ว่าง = ไม่เข้าเรื่อง)"""
    t = str(text or "")
    return [(en if lang == "en" else th) for rx, th, en in _FAQ if rx.search(t)]


_ORDER = {"urgent": 0, "high": 1, "watch": 2, "ok": 3}
_MARK = {"urgent": "!!", "high": "!", "watch": "~", "ok": "✓"}


def lines(text: str, lang: str = "th", vals=None) -> list:
    """บรรทัดความหมายของแต่ละค่า (เรียงจากรุนแรงสุด) — ใช้ต่อท้ายคำตอบฉุกเฉินได้"""
    vals = sorted(vals if vals is not None else read(text), key=lambda x: _ORDER[x[2]])
    en = lang == "en"
    out = []
    for k, v, g, th, eng in vals:
        name = _TESTS[k][2 if en else 1]
        if k in ("plt", "wbc") and v < (1000 if k == "plt" else 100):
            v = v * 1000                                  # ใบผลเขียนแบบ ×10³ — แสดงเป็นจำนวนจริงให้อ่านง่าย
        num = f"{v:,.0f}" if v >= 1000 else (f"{v:g}")
        out.append(f"{_MARK[g]} {name} {num}{' ' + _TESTS[k][3] if _TESTS[k][3] else ''} — {eng if en else th}")
    return out


def reply(text: str, lang: str = "th", footer: bool = True):
    vals = read(text)
    if not vals:
        return None
    en = lang == "en"
    vals.sort(key=lambda x: _ORDER[x[2]])
    worst = vals[0][2]
    lines_ = lines(text, lang, vals)
    if worst == "urgent":
        head = ("Some of these values are at a level that should be seen by a doctor today — please don't wait for a routine appointment. "
                f"If you feel very unwell (chest pain, confusion, fainting, heavy bleeding), call {EMS_TH} or go to the emergency department.") if en else \
               (f"มีค่าที่อยู่ในระดับที่ควรพบแพทย์วันนี้ — ไม่ควรรอนัดปกติ ถ้ามีอาการหนัก เช่น เจ็บหน้าอก สับสน หน้ามืด เลือดออกมาก โทร {EMS_TH} หรือไปห้องฉุกเฉิน")
        paths = (["Go to a hospital or clinic today with this result sheet.",
                  "Bring a list of every medicine and supplement you take.",
                  "Don't start or stop any medicine on your own before seeing the doctor."] if en else
                 ["ไปโรงพยาบาลหรือคลินิกวันนี้ พร้อมใบผลตรวจนี้",
                  "นำรายการยาและอาหารเสริมที่ใช้อยู่ทั้งหมดไปด้วย",
                  "อย่าเริ่มหรือหยุดยาเองก่อนพบแพทย์"])
    elif worst == "high":
        head = ("Here's what each number means. Some are outside the healthy range and are worth discussing with a doctor soon — this is a reading of the numbers, not a diagnosis."
                if en else "นี่คือความหมายของแต่ละค่า — มีบางค่าที่เกินช่วงปกติและควรคุยกับแพทย์เร็วๆ นี้ ที่อ่านให้คือความหมายของตัวเลข ไม่ใช่การวินิจฉัย")
        paths = (["Book a doctor's visit within the next few weeks and bring this sheet — ask what target fits you and whether to recheck.",
                  "Start what helps almost every value: less sugar and refined carbs, less alcohol, 150 minutes a week of brisk activity, enough sleep.",
                  "Ask about family history — some high values (like very high LDL) run in families."] if en else
                 ["นัดพบแพทย์ภายในไม่กี่สัปดาห์ พร้อมใบผลนี้ — ถามว่าเป้าที่เหมาะกับคุณคือเท่าไร และควรตรวจซ้ำเมื่อไร",
                  "เริ่มสิ่งที่ช่วยเกือบทุกค่า: ลดน้ำตาล แป้งขัดขาว และแอลกอฮอล์ ขยับร่างกายแบบเหนื่อยพอประมาณสัปดาห์ละ 150 นาที นอนให้พอ",
                  "ถามคนในครอบครัวว่ามีใครเป็นแบบเดียวกันไหม — บางค่า เช่น LDL สูงมาก ถ่ายทอดทางพันธุกรรมได้"])
    elif worst == "watch":
        head = ("Here's what each number means. Some are borderline — not alarming, but worth acting on and rechecking. This is a reading of the numbers, not a diagnosis."
                if en else "นี่คือความหมายของแต่ละค่า — มีบางค่าที่ก้ำกึ่ง ยังไม่น่าตกใจ แต่ควรดูแลและตรวจซ้ำ ที่อ่านให้คือความหมายของตัวเลข ไม่ใช่การวินิจฉัย")
        paths = (["Small changes often bring borderline values back within 3–6 months: less sugar and alcohol, more movement, enough sleep.",
                  "Recheck in 3–6 months, and mention these values at your next doctor's visit.",
                  "List any medicines, herbs or supplements you take — some affect liver, kidney or sugar values."] if en else
                 ["ค่าที่ก้ำกึ่งมักดึงกลับมาได้ใน 3–6 เดือนด้วยการปรับเล็กๆ: ลดหวาน ลดแอลกอฮอล์ ขยับร่างกายมากขึ้น นอนให้พอ",
                  "ตรวจซ้ำใน 3–6 เดือน และบอกแพทย์เรื่องค่าเหล่านี้ตอนพบครั้งถัดไป",
                  "จดยา สมุนไพร และอาหารเสริมที่ใช้อยู่ — บางอย่างมีผลต่อค่าตับ ไต หรือน้ำตาล"])
    else:
        head = ("Here's what each number means — nothing here is at an alarming level. This is a reading of the numbers, not a diagnosis."
                if en else "นี่คือความหมายของแต่ละค่า — ไม่มีค่าไหนอยู่ในระดับน่าตกใจ ที่อ่านให้คือความหมายของตัวเลข ไม่ใช่การวินิจฉัย")
        paths = (["Keep doing what's working, and recheck at your next annual checkup.",
                  "For borderline values, small changes — less sugar and alcohol, more movement — often bring them back within 3–6 months.",
                  "Compare with the reference range printed on your own result sheet; labs differ slightly."] if en else
                 ["ทำสิ่งที่ทำอยู่ต่อ และตรวจซ้ำตอนตรวจสุขภาพประจำปี",
                  "ค่าที่ก้ำกึ่ง การปรับเล็กๆ เช่น ลดหวาน ลดแอลกอฮอล์ ขยับร่างกายมากขึ้น มักดึงกลับมาได้ใน 3–6 เดือน",
                  "เทียบกับช่วงอ้างอิงที่พิมพ์ในใบผลของคุณด้วย เพราะแต่ละห้องแล็บต่างกันเล็กน้อย"])
    if worst == "urgent":
        ask = "Do you have any symptoms right now, and can you get to a hospital today?" if en else "ตอนนี้มีอาการอะไรร่วมด้วยไหม และไปโรงพยาบาลได้วันนี้หรือเปล่า?"
    else:
        ask = ("Were these taken fasting, and are you on any medicine for them already?" if en
               else "ตรวจตอนอดอาหารมาหรือเปล่า และตอนนี้กินยาเกี่ยวกับค่าเหล่านี้อยู่ไหม?")
    extra = faq(text, lang)
    if extra:
        paths = extra + paths[:max(1, 3 - len(extra))]
    tag = ("\n· Answered from the system's equations — no AI used" if en else "\n· ตอบจากสมการของระบบ — ไม่ได้ใช้ AI") if footer else ""
    return (head + "\n\n" + "\n".join(lines_) + "\n\n" + "\n".join(f"{i + 1}) {p}" for i, p in enumerate(paths))
            + f"\n\n{ask}\n\n— LYLA ◈" + tag)


def llm_hint(text: str) -> str:
    """ส่งผลอ่านตัวเลขให้ AI ใช้เป็นฐาน — AI ยังต้องไม่วินิจฉัยและไม่สั่งยา"""
    vals = read(text)
    if not vals:
        return ""
    rows = [f"· {_TESTS[k][1]} {v:g} → {th}" for k, v, g, th, _ in vals]
    urgent = any(g == "urgent" for _, _, g, _, _ in vals)
    return ("[ผลอ่านค่าเลือดจากเกณฑ์มาตรฐานผู้ใหญ่ — ใช้เป็นฐาน ห้ามวินิจฉัยโรคหรือสั่ง/หยุดยา บอกให้เทียบช่วงอ้างอิงในใบผล"
            + (" · มีค่าวิกฤต: บอกให้พบแพทย์วันนี้ก่อนเรื่องอื่น" if urgent else "") + "]\n" + "\n".join(rows))
