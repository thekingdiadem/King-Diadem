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
_NUM = r"\s*(?:\([^)\d]{1,20}\)\s*)?(?:[:=]|คือ|ได้|อยู่ที่|ประมาณ|ขึ้น|is|was|of|at)?\s*(?:<=?|>=?|≤|≥)?\s*(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)"

# ชื่อค่า → (regex ชื่อ ไทย+อังกฤษ, ชื่อที่แสดง th, en, หน่วย)
_TESTS = {
    "hba1c": (r"hba1c|hb\s?a1c|\ba1c\b|น้ำตาลสะสม", "น้ำตาลสะสม (HbA1c)", "HbA1c", "%"),
    "glucose": (r"\bfbs\b|\bfpg\b|\bdtx\b|(?:fasting )?(?:blood )?(?:glucose|sugar)|น้ำตาล(?:ในเลือด)?(?!สะสม)", "น้ำตาลในเลือด", "blood sugar", "mg/dL"),
    "ldl": (r"\bldl(?:-c)?\b|ไขมันเลว", "ไขมันเลว (LDL)", "LDL", "mg/dL"),
    "hdl": (r"\bhdl(?:-c)?\b|ไขมันดี", "ไขมันดี (HDL)", "HDL", "mg/dL"),
    "tg": (r"\btg\b|triglycerides?|ไตรกลีเซอไรด์", "ไตรกลีเซอไรด์", "triglycerides", "mg/dL"),
    "chol": (r"(?<!ldl )(?<!hdl )(?:total )?cholesterol|คอเลสเตอรอล(?:รวม)?|ไขมันรวม|\btc\b", "คอเลสเตอรอลรวม", "total cholesterol", "mg/dL"),
    "uric": (r"(?:serum )?uric(?: acid)?|(?:serum )?\burate\b|(?:กรด)?ยูริก", "กรดยูริก", "uric acid", "mg/dL"),
    "egfr": (r"\be?gfr\b", "eGFR (การทำงานของไต)", "eGFR", "mL/min/1.73m²"),
    "cr": (r"creatinine|\bcreat?\b|\bs\.?\s?cr\b|\bscr\b|(?<![/\w])cr\b(?!\s*(?:ratio|/))|คร[ีิ]เอ?ะ?ต[ิี]น[ีิ]น|ครีอะติน[ีิ]น", "ครีเอตินิน", "creatinine", "mg/dL"),
    "alt": (r"\balt\b|\bsgpt\b", "ค่าตับ ALT (SGPT)", "ALT", "U/L"),
    "ast": (r"\bast\b|\bsgot\b", "ค่าตับ AST (SGOT)", "AST", "U/L"),
    # แคลเซียมอิสระมาก่อนแคลเซียมรวม · "CA 19-9 / CA 125" เป็นสารบ่งชี้มะเร็ง ไม่ใช่แคลเซียม
    "ica": (r"ioni[sz]ed\s*ca(?:lcium)?|free\s*calcium|\bica\b|\bca\s*(?:\+\+|2\+)|แคลเซียมอิสระ", "แคลเซียมอิสระ (iCa)", "ionized calcium", "mmol/L"),
    "ca": (r"(?:total |serum |s-)?calcium|\btotal ca\b|\bs-ca\b|\bca\b(?!\s*(?:19|125|15|27|72)\b)|แคลเซียม(?:รวม|ในเลือด)?(?!อิสระ)", "แคลเซียมรวม", "total calcium", "mg/dL"),
    "alb": (r"(?:serum |plasma |s-)?albumin(?!\s*(?:/|-|to)\s*cr)|\balb\b(?!\s*/)|อัลบูมิน(?:ในเลือด)?(?!ในปัสสาวะ)", "อัลบูมินในเลือด", "serum albumin", "g/dL"),
    "hb": (r"\bhb\b(?!\s?a1c)|\bhgb\b|ha?emoglobin|ฮีโมโกลบิน|ความเข้มข้นเลือด", "ฮีโมโกลบิน", "hemoglobin", "g/dL"),
    "plt": (r"\bplt\b|platelets?|เกล็ดเลือด", "เกล็ดเลือด", "platelets", "/µL"),
    "bun": (r"\bbun\b|(?:blood |serum )?urea nitrogen|ยูเรียไนโตรเจน", "ยูเรียไนโตรเจน (BUN)", "BUN", "mg/dL"),
    # ไม่ใช่ Alkaline Phosphatase (ALP) — ดู _SKIP_BEFORE
    "urea": (r"\burea\b(?!\s*nitrogen)|ยูเรีย(?!ไนโตรเจน)", "ยูเรีย", "urea", "mg/dL"),
    "phos": (r"(?:inorganic )?phosph(?:orus|ate)(?!se)|\bphos\b|ฟอสฟอรัส|ฟอสเฟต|\bpo4\b", "ฟอสฟอรัส", "phosphorus", "mg/dL"),
    "hco3": (r"bicarbonate|\bhco3\b|\bt?co2\b|total co2|co2 content|ไบคาร์บอเนต|ค่าด่าง(?:ในเลือด)?", "ไบคาร์บอเนต (ค่าด่างในเลือด)", "bicarbonate", "mmol/L"),
    "uacr": (r"\bu?acr\b|urine acr|(?:micro)?alb(?:umin)?\s*(?:/|-|to)\s*cr(?:eatinine)?(?: ratio)?|\bmau\s*/\s*cr\b|ไข่ขาวในปัสสาวะ|อัลบูมินในปัสสาวะ", "ไข่ขาวในปัสสาวะ (UACR)", "UACR", "mg/g"),
    "k": (r"potassium|โพแทสเซียม|โปแตสเซียม|\bk\b", "โพแทสเซียม", "potassium", "mmol/L"),
    "na": (r"sodium|โซเดียม(?:ในเลือด)?|\bna\b", "โซเดียม", "sodium", "mmol/L"),
}
# คำที่อยู่หน้าชื่อค่าแล้วทำให้กลายเป็นค่าอื่น: "Alk Phos" คือเอนไซม์ตับ · "MAU/Cr", "Urine Creatinine" ไม่ใช่ครีเอตินินในเลือด
_SKIP_BEFORE = {
    "phos": re.compile(r"(?:alk(?:aline)?\.?|alp)\s*$", re.I),
    "cr": re.compile(r"(?:/|urine|ปัสสาวะ|ใน)\s*$", re.I),
    "uacr": re.compile(r"serum\s*$", re.I),
    "uric": re.compile(r"urine\s*(?:24\s*(?:hr?|ชม\.?)\s*)?$|ปัสสาวะ\s*$", re.I),
    "alb": re.compile(r"(?:micro|urine|ปัสสาวะ|ไมโคร)\s*$", re.I),
    "ca": re.compile(r"(?:urine|ปัสสาวะ)\s*$", re.I),
}
_UNIT = re.compile(r"(?:\s*(?:[HL]\b|\*))?\s*(mg\s*/\s*mmol|[µμu]mol\s*/\s*l|mmol\s*/\s*l|mmol|meq\s*/\s*l|meq|mmhg|mg\s*/\s*g|mg\s*/\s*dl|mg\s*/\s*l|g\s*/\s*dl|g\s*/\s*l)", re.I)
# แปลงหน่วยให้เทียบเกณฑ์เดียวกัน: (ค่า, หน่วยที่เจอ) → ค่าในหน่วยมาตรฐาน หรือ None = ไม่อ่าน
_CONVERT = {
    "bun": lambda v, u: v * 2.801 if u.startswith("mmol") else v,
    "urea": lambda v, u: v * 2.801 if u.startswith("mmol") else v / 2.14,   # ยูเรียเฉยๆ ≈ 2.14 เท่าของ BUN
    "phos": lambda v, u: v * 3.097 if u.startswith("mmol") else v,
    "uacr": lambda v, u: v * 8.84 if u == "mg/mmol" else v,
    "hco3": lambda v, u: None if u == "mmhg" else v,
    "uric": lambda v, u: v / 59.48 if u and u[0] in "µμu" else v * 16.81 if u.startswith("mmol") else v / 10 if u == "mg/l" else v,
    "alb": lambda v, u: None if u.startswith("mg") else v / 10 if u == "g/l" or (not u and v > 10) else v,
    "ca": lambda v, u: v * 4.008 if u.startswith("mmol") else v * 2.004 if u.startswith("meq") else v / 10 if u == "mg/l" else v,
    "ica": lambda v, u: v / 4.008 if u == "mg/dl" or (not u and v > 2.5) else v,                         # pCO2 จากแก๊สในเลือด
}
_U_ALB = re.compile(r"(?:(?:urine )?micro\s*albumin|ไมโครอัลบูมิน|อัลบูมินในปัสสาวะ)" + r"\s*(?:[:=]|คือ)?\s*(?:<=?)?\s*(\d+(?:\.\d+)?)", re.I)
_U_CR = re.compile(r"(?:(?:urine|ปัสสาวะ)\s*(?:creatinine|ครีเอตินี?น)|ครีเอตินี?นในปัสสาวะ)" + r"\s*(?:[:=]|คือ)?\s*(\d+(?:\.\d+)?)", re.I)
_RX = {k: re.compile(rf"(?:{v[0]}){_NUM}", _I) for k, v in _TESTS.items()}

# ระดับ: "ok" ปกติ · "watch" ควรดูแล/ตรวจซ้ำ · "high" ควรพบแพทย์ · "urgent" พบแพทย์วันนี้
# (ระดับ, คำอธิบายไทย, คำอธิบายอังกฤษ)


def _grade(k: str, v: float):
    if k == "glucose":
        if v < 54: return "urgent", "ต่ำมาก — ถ้ามีใจสั่น เหงื่อออก สับสน ให้กินน้ำหวานทันทีและพบแพทย์", "very low — if shaky, sweaty or confused, take sugar now and see a doctor"
        if v < 70: return "watch", "ต่ำกว่าปกติ", "below normal"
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
    if k == "hdl":
        if v < 40: return "watch", "ต่ำ — HDL ต่ำเพิ่มความเสี่ยงโรคหัวใจ (ผู้หญิงควรเกิน 50) การออกกำลังกายช่วยเพิ่มได้", "low — raises heart risk (women ideally above 50); exercise helps raise it"
        if v < 50: return "ok", "พอใช้ (สำหรับผู้หญิงยังต่ำกว่าที่ควร คือ 50 ขึ้นไป)", "acceptable (for women, ideally 50 or more)"
        if v >= 60: return "ok", "ดีมาก — ช่วยป้องกันหัวใจ", "very good — protective"
        return "ok", "ปกติ", "normal"
    if k == "tg":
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
        if v < 15: return "urgent", "ต่ำมาก — ไตทำงานน้อยมาก ควรพบแพทย์โรคไตโดยเร็วที่สุด", "very low — kidney function is very reduced; see a kidney doctor as soon as possible"
        if v < 30: return "high", "ไตทำงานลดลงมาก (ระยะ 4) — ควรอยู่ในการดูแลของแพทย์โรคไต", "severely reduced (stage 4) — should be under a kidney specialist"
        if v < 60: return "high", "ไตทำงานลดลง (ระยะ 3) — ควรปรึกษาแพทย์เรื่องการชะลอไตเสื่อม และระวังยาแก้ปวดกลุ่ม NSAIDs", "reduced (stage 3) — talk to a doctor about slowing decline, and be careful with NSAID painkillers"
        if v < 90: return "watch", "ลดลงเล็กน้อย — พบบ่อยตามอายุ ดูประกอบกับโปรตีนในปัสสาวะ", "mildly reduced — common with age; check with urine protein"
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
        if v < 100: return None
        if v < 125 or v > 155: return "urgent", "อยู่ในระดับวิกฤต — อาจทำให้สับสน ชัก ควรไปโรงพยาบาลวันนี้", "critical — can cause confusion or seizures; go to hospital today"
        if v < 135: return "high", "ต่ำ — ควรพบแพทย์", "low — see a doctor"
        if v > 145: return "high", "สูง — ควรพบแพทย์", "high — see a doctor"
        return "ok", "ปกติ", "normal"
    return None


# ต้องเป็นเรื่องผลตรวจจริง — "ใส่น้ำตาล 2 ช้อน" ไม่ใช่น้ำตาลในเลือด 2
_CONTEXT = re.compile(r"ผล(?:ตรวจ|เลือด|แล็บ|แลป|lab)|ตรวจ(?:เลือด|สุขภาพ|ร่างกาย)|ค่า(?:เลือด|ตับ|ไต|น้ำตาล|ไขมัน)|ตรวจปัสสาวะ|เจาะเลือด|ใบผล|หมอบอก|"
                      r"mg/?dl|mmol|lab|blood (?:test|work|result)s?|test results?|check-?up|my (?:levels?|results?)", _I)
_NOT = re.compile(r"ช้อน|กรัม|ถ้วย|สูตร|ทำขนม|ทำอาหาร|ใส่น้ำตาล|tbsp|tsp|cups?|recipe|grams?", _I)


def read(text: str):
    """คืนรายการ [(ชื่อค่า, ตัวเลข, ระดับ, คำอธิบายไทย, คำอธิบายอังกฤษ)] จากข้อความ — ไม่มี = []"""
    t = str(text or "")
    out, used = [], []
    if _NOT.search(t):
        return []
    for k, rx in _RX.items():
        for m in rx.finditer(t):
            if any(a <= m.start() < b for a, b in used):
                continue                       # "HbA1c 6.8" ไม่ถูกอ่านซ้ำเป็น Hb
            try:
                v = float(m.group(1).replace(",", ""))
            except ValueError:
                continue
            if k == "glucose" and v < 30:      # หน่วย mmol/L หรือไม่ใช่ค่าเลือด — ไม่เดา
                continue
            sk = _SKIP_BEFORE.get(k)
            if sk and sk.search(t[max(0, m.start() - 12):m.start()]):
                continue
            um = _UNIT.match(t, m.end())
            unit = re.sub(r"\s", "", um.group(1)).lower() if um else ""
            v0 = v
            if k in _CONVERT:
                v = _CONVERT[k](v, unit)
                if v is None:
                    continue
                v = round(v, 2 if k == "ica" else 1)
            kk = "bun" if k == "urea" else k
            if kk == "bun" and any(x[0] == "bun" for x in out):
                break
            g = _grade(kk, v)
            if g:
                th, en = g[1], g[2]
                if v != v0:
                    th += f" (แปลงจาก {v0:g} {unit or _TESTS[k][3]})"
                    en += f" (converted from {v0:g} {unit or _TESTS[k][3]})"
                out.append((kk, v, g[0], th, en))
                used.append((m.start(), m.end()))
            break
    _derived(t, out)
    _egfr_from_cr(t, out)
    if len(out) < 2 and not _CONTEXT.search(t):
        # ยกเว้นโพแทสเซียมวิกฤตที่เขียนชื่อเต็ม ("โพแทสเซียม 6.4") — ไม่มีความหมายอื่นนอกจากค่าเลือด และพลาดแล้วอันตรายถึงหัวใจ
        if out and out[0][0] == "k" and out[0][2] == "urgent" and re.search(r"potassium|โพแทสเซียม|โปแตสเซียม", t, re.I):
            return out
        return []                              # ค่าเดียวโดยไม่มีบริบทผลตรวจ — ไม่อ่าน
    return out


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


def _derived(t: str, out: list) -> None:
    """ค่าที่คำนวณต่อจากค่าที่อ่านได้: UACR จากไมโครอัลบูมิน + ครีเอตินินในปัสสาวะ · อัตราส่วน BUN/Cr"""
    if not any(x[0] == "uacr" for x in out):
        a, c = _U_ALB.search(t), _U_CR.search(t)
        if a and c and float(c.group(1)) > 0:
            ua = _UNIT.match(t, a.end())
            mult = 1000 if ua and re.sub(r"\s", "", ua.group(1)).lower() == "mg/dl" else 100   # mg/L ×100 · mg/dL ×1000
            v = round(float(a.group(1)) * mult / float(c.group(1)), 1)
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


_ORDER = {"urgent": 0, "high": 1, "watch": 2, "ok": 3}
_MARK = {"urgent": "!!", "high": "!", "watch": "~", "ok": "✓"}


def reply(text: str, lang: str = "th", footer: bool = True):
    vals = read(text)
    if not vals:
        return None
    en = lang == "en"
    vals.sort(key=lambda x: _ORDER[x[2]])
    worst = vals[0][2]
    lines = []
    for k, v, g, th, eng in vals:
        name = _TESTS[k][2 if en else 1]
        num = f"{v:,.0f}" if v >= 1000 else (f"{v:g}")
        lines.append(f"{_MARK[g]} {name} {num} {_TESTS[k][3]} — {eng if en else th}")
    if worst == "urgent":
        head = ("Some of these values are at a level that should be seen by a doctor today — please don't wait for a routine appointment. "
                "If you feel very unwell (chest pain, confusion, fainting, heavy bleeding), call 1669 or go to the emergency department.") if en else \
               ("มีค่าที่อยู่ในระดับที่ควรพบแพทย์วันนี้ — ไม่ควรรอนัดปกติ ถ้ามีอาการหนัก เช่น เจ็บหน้าอก สับสน หน้ามืด เลือดออกมาก โทร 1669 หรือไปห้องฉุกเฉิน")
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
    tag = ("\n· Answered from the system's equations — no AI used" if en else "\n· ตอบจากสมการของระบบ — ไม่ได้ใช้ AI") if footer else ""
    return (head + "\n\n" + "\n".join(lines) + "\n\n" + "\n".join(f"{i + 1}) {p}" for i, p in enumerate(paths))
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
