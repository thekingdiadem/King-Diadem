"""
core/lab_rules.py — สูตรและเกณฑ์ผลเลือดแบบฟังก์ชันบริสุทธิ์ (ไม่มี AI ไม่มีสถานะ) ที่ core/lab_values.py เรียกใช้

หลักออกแบบ (ตามสเปก King-Diadem Medical Specs 1–2 หลังรีวิว):
- ค่าคงที่ทุกตัวอยู่ใน CONSTANTS ที่เดียว พร้อมที่มา · แยก source_type:
    "derived_constant" = คำนวณจากน้ำหนักโมเลกุล/นิยาม SI (ไม่มีปีแนวทาง)
    "guideline"        = แนวทางเวชปฏิบัติ (มีปี)
    "engineering"      = การตัดสินใจของเราเองตรงจุดที่แนวทางไม่ได้บอก (เช่น ค่าที่ขอบพอดี)
- ช่วงค่าปกติที่ขึ้นกับแล็บ (ULN/LLN ของ TSH, FT4, ALT, CK …) รับเป็นพารามิเตอร์ ค่าเริ่มต้นใช้เมื่อใบผลไม่ได้พิมพ์ช่วงมาเท่านั้น
- ไม่ใช้เว็บคำนวณหรือบล็อกเชิงพาณิชย์เป็นแหล่งอ้างอิง · เลข PMID ที่อ้างยังต้องเปิดตรวจทีละตัวก่อนใช้ทางคลินิก
"""
from __future__ import annotations

from enum import Enum

CONSTANTS = {
    # ── ค่าคงที่จากน้ำหนักโมเลกุล / SI ──
    "GLUCOSE_MG_PER_MMOL": (18.016, "derived_constant", "กลูโคส C6H12O6 MW 180.16 g/mol ÷ 10"),
    "CHOL_MG_PER_MMOL": (38.67, "derived_constant", "คอเลสเตอรอล MW 386.65 g/mol ÷ 10"),
    "TG_MG_PER_MMOL": (88.57, "derived_constant", "ไตรโอเลอิน MW ≈ 885.7 g/mol ÷ 10 (ใช้กับ TG เท่านั้น)"),
    "FT4_PMOL_PER_NGDL": (12.87, "derived_constant", "T4 MW 776.87 g/mol: 1 ng/dL = 10 ng/L ÷ 776.87 = 12.87 pmol/L"),
    "FT3_PMOL_PER_PGML": (1.536, "derived_constant", "T3 MW 650.97 g/mol: 1 pg/mL = 1000 pg/L ÷ 650.97 = 1.536 pmol/L"),
    "UL_PER_UKATL": (60.0, "derived_constant", "1 kat = 1 mol/s · 1 U = 1 µmol/min → 1 µkat/L = 60 U/L"),
    # ── สมการจากแนวทาง ──
    "NGSP_SLOPE": (0.09148, "guideline", "IFCC–NGSP master equation (NGSP, 2007): NGSP% = 0.09148×IFCC + 2.152"),
    "NGSP_INTERCEPT": (2.152, "guideline", "IFCC–NGSP master equation (NGSP, 2007)"),
    "EAG_SLOPE": (28.7, "guideline", "ADAG study (Nathan et al., Diabetes Care 2008): eAG = 28.7×A1c − 46.7"),
    "EAG_INTERCEPT": (-46.7, "guideline", "ADAG study 2008"),
    "KATZ_PER_100": (1.6, "guideline", "Katz, NEJM 1973 (PMID 4763428)"),
    "FRIEDEWALD_TG_MAX": (400, "guideline", "Friedewald 1972 · RCPT CPG Dyslipidemia 2024: ใช้ได้เมื่อ TG < 400"),
    "FRIEDEWALD_LDL_CONFIRM": (50, "guideline", "RCPT CPG 2024: LDL คำนวณ < 50 ควรยืนยันด้วย direct LDL"),
    "DKA_HCO3_BELOW": (18, "guideline", "ADA/EASD/JBDS/AACE/DTS DKA consensus 2024: HCO3 < 18"),
    "DKA_GLUCOSE_MIN": (200, "guideline", "DKA consensus 2024: glucose ≥ 200 (หรือมีเบาหวานเดิม)"),
    "HHS_GLUCOSE_MIN": (600, "guideline", "ADA/EASD/JBDS/AACE/DTS consensus 2024 (Umpierrez, Diabetes Care 47:1257): glucose ≥ 600"),
    "HHS_OSM_ABOVE": (300, "guideline", "consensus 2024: effective osmolality (2×Na + glucose/18) > 300 · เลข 320 เป็นเกณฑ์ของ total osmolality (รวม BUN) "
                                        "ไม่ใช่ effective — สรุปที่ Cleveland Clinic J Med 2025;92(3):152"),
    "LDL_TARGET_VERY_HIGH": (55, "guideline", "ESC/EAS 2019: เสี่ยงสูงมาก < 55 mg/dL (1.4 mmol/L)"),
    "LDL_TARGET_HIGH": (70, "guideline", "ESC/EAS 2019: เสี่ยงสูง < 70 mg/dL (1.8 mmol/L)"),
    "CK_STATIN_STOP_X_ULN": (10, "guideline", "ESC/EAS 2019 dyslipidaemia: CK > 10×ULN หยุดสแตติน"),
    "SAMPSON_TG_MAX": (800, "guideline", "Sampson et al., JAMA Cardiol 2020 (NIH equation): ใช้ได้ถึง TG < 800"),
    "FIB4_LOW": (1.3, "guideline", "Sterling et al., Hepatology 2006 · AASLD 2023: FIB-4 < 1.3 ความเสี่ยงพังผืดต่ำ"),
    "FIB4_LOW_65": (2.0, "guideline", "McPherson et al., Am J Gastroenterol 2017: อายุ ≥ 65 ใช้ < 2.0"),
    "FIB4_HIGH": (2.67, "guideline", "Shah et al., Clin Gastroenterol Hepatol 2009 · AASLD 2023: > 2.67 เสี่ยงพังผืดมาก"),
    "MENTZER_EDGE": (13, "guideline", "Mentzer, Lancet 1973: MCV/RBC < 13 เอียงไปทางธาลัสซีเมีย > 13 ทางขาดเหล็ก (คัดกรองเท่านั้น)"),
    "TSAT_LOW": (20, "guideline", "KDIGO anemia 2012 / ตำราโลหิตวิทยา: TSAT < 20% เหล็กไม่พอใช้"),
    "TSAT_HIGH": (45, "guideline", "EASL haemochromatosis 2022: TSAT ≥ 45% คัดกรองเหล็กเกิน"),
    "AG_HIGH": (16, "engineering", "anion gap = Na − (Cl + HCO3) ช่วงปกติต่างกันตามเครื่อง (ราว 3–16) — ใช้ขอบบนกว้างสุด 16 กันเตือนเกินเหตุ · ปรับอัลบูมิน +2.5 ต่อ 1 g/dL ที่ต่ำกว่า 4 (Figge 1998)"),
    "KFRE_S2": (0.9832, "guideline", "KFRE 4 ตัวแปร baseline survival 2 ปี นอกอเมริกาเหนือ (Tangri, JAMA 2016)"),
    "KFRE_S5": (0.9365, "guideline", "KFRE 4 ตัวแปร baseline survival 5 ปี นอกอเมริกาเหนือ (Tangri, JAMA 2016)"),
    "KFRE_REFER_5Y": (5, "guideline", "NICE NG203 (2021): เสี่ยง 5 ปี > 5% ส่งพบอายุรแพทย์โรคไต"),
    "KFRE_PREP_2Y": (40, "guideline", "KDIGO CKD 2024: เสี่ยง 2 ปี > 40% เตรียมการบำบัดทดแทนไต"),
    "HBA2_TRAIT_ABOVE": (3.5, "guideline", "TIF Guidelines (Thalassaemia International Federation) · ตำราโลหิตวิทยา: HbA2 > 3.5% = พาหะเบต้าธาลัสซีเมีย"),
    "HBE_TRAIT_RANGE": ((15, 80), "guideline", "ตำราโลหิตวิทยา: พาหะ HbE ส่วนใหญ่ 25–30% · EE ≥ 80% (ใช้ 15 เป็นขอบล่างเผื่อพาหะร่วมแอลฟา)"),
    "FENA_EDGES": ((1.0, 2.0), "guideline", "Espinel, JAMA 1976: < 1% prerenal · > 2% ATN (ใช้ได้เฉพาะไตวายเฉียบพลัน ไม่ใช้เมื่อกินยาขับปัสสาวะ)"),
    # ── ตัดสินใจเชิงวิศวกรรม ──
    "ACG_EDGES": ((2.0, 5.0, 15.0), "engineering",
                  "ACG 2017 (PMID 27995906) แบ่ง <2, 2–5, 5–15, >15 ×ULN แต่ไม่บอกว่าค่าขอบพอดีนับเข้าระดับไหน — "
                  "เราเลือก 2.0 พอดี = เล็กน้อย, 5.0 = เล็กน้อย, 15.0 = ปานกลาง (นับเข้าระดับล่าง ยกเว้นขอบล่างสุด)"),
    "ACG_MASSIVE_ABOVE": (10000, "guideline", "ACG 2017: > 10,000 IU/L"),
}


def c(name):
    return CONSTANTS[name][0]


GLUCOSE_MG_PER_MMOL = c("GLUCOSE_MG_PER_MMOL")


# ── สูตร ──
def ifcc_to_ngsp(mmol_mol: float) -> float:
    return c("NGSP_SLOPE") * mmol_mol + c("NGSP_INTERCEPT")


def eag_mgdl(a1c_pct: float) -> float:
    return c("EAG_SLOPE") * a1c_pct + c("EAG_INTERCEPT")


def friedewald_ldl(tc: float, hdl: float, tg: float):
    """คืน None เมื่อ TG ≥ 400 — ต้องใช้ direct LDL / Non-HDL แทน"""
    if tg >= c("FRIEDEWALD_TG_MAX"):
        return None
    return tc - hdl - tg / 5.0


def katz_sodium(na: float, glucose: float) -> float:
    if glucose <= 100:
        return na
    return na + c("KATZ_PER_100") * (glucose - 100) / 100


def effective_osm(na: float, glucose: float) -> float:
    return 2 * na + glucose / c("GLUCOSE_MG_PER_MMOL")


def sampson_ldl(tc: float, hdl: float, tg: float):
    """NIH (Sampson 2020) — แม่นกว่า Friedewald เมื่อ TG สูง · คืน None เมื่อ TG ≥ 800"""
    if tg >= c("SAMPSON_TG_MAX"):
        return None
    nh = tc - hdl
    return tc / 0.948 - hdl / 0.971 - (tg / 8.56 + tg * nh / 2140 - tg * tg / 16100) - 9.44


def fib4(age: float, ast: float, alt: float, plt_k: float):
    """FIB-4 = อายุ × AST ÷ (เกล็ดเลือด ×10⁹/L × √ALT) · คืน None ถ้าข้อมูลใช้ไม่ได้"""
    if age <= 0 or alt <= 0 or plt_k <= 0:
        return None
    return age * ast / (plt_k * alt ** 0.5)


def fib4_band(score: float, age: float) -> str:
    """'low' / 'mid' / 'high' · อายุ < 35 ความแม่นต่ำ — ผู้เรียกต้องไม่ใช้"""
    lo = c("FIB4_LOW_65") if age >= 65 else c("FIB4_LOW")
    if score < lo:
        return "low"
    if score > c("FIB4_HIGH"):
        return "high"
    return "mid"


def anion_gap(na: float, cl: float, hco3: float, alb=None) -> float:
    ag = na - (cl + hco3)
    if alb is not None and alb < 4.0:
        ag += 2.5 * (4.0 - alb)
    return ag


def mentzer(mcv: float, rbc_m: float):
    return mcv / rbc_m if rbc_m > 0 else None


def tsat(iron: float, tibc: float):
    return iron / tibc * 100 if tibc > 0 else None


def kfre(age: float, male: bool, egfr: float, uacr_mg_g: float):
    """Kidney Failure Risk Equation 4 ตัวแปร (Tangri et al., JAMA 2016 — สัมประสิทธิ์นอกอเมริกาเหนือ)
    คืน (เสี่ยง 2 ปี %, เสี่ยง 5 ปี %) · ใช้เฉพาะ eGFR 10–59 ผู้ใหญ่ · ไม่เข้าเงื่อนไขคืน None"""
    import math
    if not (10 <= egfr < 60) or age < 18 or uacr_mg_g <= 0:
        return None
    x = (-0.2201 * (age / 10 - 7.036) + 0.2467 * ((1 if male else 0) - 0.5642)
         - 0.5567 * (egfr / 5 - 7.222) + 0.4510 * (math.log(uacr_mg_g) - 5.137))
    e = math.exp(x)
    return (1 - c("KFRE_S2") ** e) * 100, (1 - c("KFRE_S5") ** e) * 100


def is_dka(glucose: float, hco3: float) -> bool:
    return glucose >= c("DKA_GLUCOSE_MIN") and hco3 < c("DKA_HCO3_BELOW")


def is_hhs(glucose: float, na: float) -> bool:
    return glucose >= c("HHS_GLUCOSE_MIN") and effective_osm(na, glucose) > c("HHS_OSM_ABOVE")


# ── น้ำตาลต่ำ ADA 3 ระดับ ──
class Hypo(Enum):
    NONE = 0
    LEVEL_1 = 1      # 54–69
    LEVEL_2 = 2      # < 54
    LEVEL_3 = 3      # ต้องมีคนช่วย (ซึม/ชัก) ไม่ขึ้นกับตัวเลข


def hypo_level(glucose: float, needs_help: bool = False) -> Hypo:
    if needs_help:
        return Hypo.LEVEL_3
    if glucose < 54:
        return Hypo.LEVEL_2
    if glucose < 70:
        return Hypo.LEVEL_1
    return Hypo.NONE


# ── ตับ ACG 2017 ──
class LiverGrade(Enum):
    NORMAL = "ปกติ"
    BORDERLINE = "สูงก้ำกึ่ง (< 2 เท่าของค่าปกติ)"
    MILD = "สูงเล็กน้อย (2–5 เท่า)"
    MODERATE = "สูงปานกลาง (5–15 เท่า)"
    SEVERE = "สูงรุนแรง (> 15 เท่า)"
    MASSIVE = "สูงมหาศาล (> 10,000)"


def acg_grade(value: float, uln: float) -> LiverGrade:
    if uln <= 0:
        raise ValueError("uln must be > 0")
    if value > c("ACG_MASSIVE_ABOVE"):
        return LiverGrade.MASSIVE
    x = value / uln
    lo, mid, hi = c("ACG_EDGES")
    if x <= 1.0:
        return LiverGrade.NORMAL
    if x < lo:
        return LiverGrade.BORDERLINE
    if x <= mid:
        return LiverGrade.MILD
    if x <= hi:
        return LiverGrade.MODERATE
    return LiverGrade.SEVERE


# ── เป้า LDL: ดูทุกปัจจัยแล้วเลือกเข้มสุด ──
def ldl_target(egfr=None, uacr=None, diabetes=False, ascvd=False, on_dialysis=False):
    """คืน (เป้า mg/dL, เหตุผลไทย, อังกฤษ) หรือ None

    ESC/EAS 2019: เสี่ยงสูงมาก <55 = ASCVD · eGFR <30 (ไม่ฟอกไต) · เบาหวานที่อวัยวะเสียหาย (eGFR <60 หรือ UACR ≥30)
                  เสี่ยงสูง <70 = eGFR 30–59 · เบาหวาน (ระบบไม่รู้อายุโรค จึงไม่ลดเป็น <100 — เข้มไว้ก่อน)
    ฟอกไตอยู่แล้ว: ESC ไม่แนะนำเริ่มสแตตินใหม่ — ไม่คืนเป้าจากไต (แต่ ASCVD ยังนับ)
    """
    vh, hi = c("LDL_TARGET_VERY_HIGH"), c("LDL_TARGET_HIGH")
    kidney = egfr is not None and not on_dialysis
    organ = (kidney and egfr < 60) or (uacr is not None and uacr >= 30)
    if ascvd:
        return vh, "เคยเป็นโรคหัวใจหรือหลอดเลือด — เสี่ยงสูงมาก", "established cardiovascular disease — very high risk"
    if kidney and egfr < 30:
        return vh, "ไตเสื่อมรุนแรง eGFR ต่ำกว่า 30 — เสี่ยงสูงมาก", "severe kidney disease (eGFR under 30) — very high risk"
    if diabetes and organ:
        return vh, "เบาหวานร่วมกับไตเสื่อม — เสี่ยงสูงมาก", "diabetes with kidney damage — very high risk"
    if kidney and egfr < 60:
        return hi, "ไตเสื่อม eGFR 30–59 — เสี่ยงสูง", "kidney disease (eGFR 30–59) — high risk"
    if diabetes:
        return hi, "เป็นเบาหวาน — เสี่ยงสูง", "diabetes — high risk"
    return None


# ── ไทรอยด์: เทียบกับช่วงของแล็บนั้น ──
THYROID_DEFAULT = {"tsh": (0.4, 4.0), "ft4": (0.8, 1.8), "ft3": (2.3, 4.2)}   # ใช้เมื่อใบผลไม่ได้พิมพ์ช่วงมา


def thyroid_pattern(tsh=None, ft4=None, ft3=None, ranges=None):
    """คืน (รหัส, ไทย, อังกฤษ) หรือ None ถ้าข้อมูลไม่พอ"""
    r = dict(THYROID_DEFAULT, **(ranges or {}))
    if tsh is None:
        return None
    t_lo, t_hi = tsh < r["tsh"][0], tsh > r["tsh"][1]
    f4_lo = ft4 is not None and ft4 < r["ft4"][0]
    f4_hi = ft4 is not None and ft4 > r["ft4"][1]
    f3_hi = ft3 is not None and ft3 > r["ft3"][1]
    if f4_lo and not t_hi:
        return ("discordant", "TSH ไม่สูงขึ้นทั้งที่ FT4 ต่ำ — รูปแบบไม่ตรงโรคต่อมไทรอยด์ทั่วไป (อาจเป็นจากต่อมใต้สมอง หรือป่วยหนัก) ควรพบแพทย์ต่อมไร้ท่อ",
                "TSH not raised despite low FT4 — not the usual thyroid pattern (pituitary cause or severe illness possible); see an endocrinologist")
    if t_hi and f4_lo:
        return ("overt_hypo", "เข้าได้กับไทรอยด์ทำงานน้อยชัดเจน", "fits overt hypothyroidism")
    if t_hi and ft4 is not None:
        return ("subclinical_hypo", "เข้าได้กับไทรอยด์ทำงานน้อยระยะแฝง (FT4 ยังปกติ) — ตรวจซ้ำ 6–12 สัปดาห์", "fits subclinical hypothyroidism (FT4 normal) — recheck in 6–12 weeks")
    if t_lo and (f4_hi or f3_hi):
        return ("overt_hyper", "เข้าได้กับไทรอยด์เป็นพิษ" + (" แบบ T3 เด่น" if f3_hi and not f4_hi else ""), "fits hyperthyroidism" + (" (T3-predominant)" if f3_hi and not f4_hi else ""))
    if t_lo and ft4 is not None and (ft3 is None or not f3_hi):
        return ("subclinical_hyper", "เข้าได้กับไทรอยด์เป็นพิษระยะแฝง (FT4/FT3 ปกติ)", "fits subclinical hyperthyroidism (FT4/FT3 normal)")
    return None
