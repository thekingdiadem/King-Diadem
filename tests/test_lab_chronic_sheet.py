"""ใบผลโรคเรื้อรังแบบที่คนไทยพิมพ์/ถ่ายมา: ตับ โซเดียม น้ำตาล ไขมัน (เคส L/G/F จากสเปกเจ้าของโปรเจกต์)"""
import pytest

from core import lab_values as lab


def got(q):
    return {x[0]: x for x in lab.read(q)}


@pytest.mark.parametrize("q, want", [
    ("ผลตรวจ SGOT/SGPT 52/78", {"ast": 52, "alt": 78}),           # คู่ทับกันต้องแยกได้
    ("ALT 0.9 ukat/L AST 1.2 ukat/L", {"alt": 54, "ast": 72}),     # µkat/L ×60
    ("FBS 7.2 mmol/L", {"glucose": 129.7}),                        # mmol ×18 แทนการทิ้ง
    ("HbA1c 53 mmol/mol", {"hba1c": 7.0}),                         # IFCC → %
    ("ผลเลือด LDL Cholesterol 165 mg/dL", {"ldl": 165}),
    ("Cholesterol 5.7 mmol/L HDL 1.0 mmol/L TG 1.7 mmol/L", {"chol": 220.4, "hdl": 38.7, "tg": 150.6}),
    ("Na+ 128 mEq/L", {"na": 128}),
    ("น้ำตาลปลายนิ้ว 60", {"glucose": 60}),
])
def test_reads_value(q, want):
    g = got(q)
    for k, v in want.items():
        assert k in g and g[k][1] == pytest.approx(v, abs=0.1), (q, g)


@pytest.mark.parametrize("q, absent", [
    ("ผลเลือด Non-HDL 145 HDL 40 mg/dL", 145),     # Non-HDL ไม่ใช่ HDL
    ("urine Na 40 mmol/L", None),                   # โซเดียมในปัสสาวะ
    ("Thyroglobulin TG 20 ng/mL", None),            # ไม่ใช่ไตรกลีเซอไรด์
])
def test_skips_lookalikes(q, absent):
    vals = lab.read(q)
    if absent is None:
        assert not vals, vals
    else:
        assert all(x[1] != absent for x in vals), vals


def test_dka_pattern_is_urgent():
    g = got("ผลเลือด FBS 320 HCO3 12")
    assert g["glucose"][2] == "urgent" and "DKA" in g["glucose"][3]


def test_low_sugar_gives_15_15_and_no_mouth_when_drowsy():
    assert "15-15" in got("น้ำตาลปลายนิ้ว 60")["glucose"][3]
    assert "1669" in got("น้ำตาลปลายนิ้ว 45")["glucose"][3]


def test_after_meal_uses_its_own_cutoffs():
    assert got("น้ำตาลหลังอาหาร 130")["glucose_pp"][2] == "ok"
    assert got("2hr PP 210 mg/dL")["glucose_pp"][2] == "high"


def test_katz_corrected_sodium():
    assert "131.5" in got("ผลเลือด FBS 320 Na 128")["na"][3]


def test_hba1c_shows_eag_and_anemia_caveat():
    a = got("ผลเลือด HbA1c 7 Hb 10")["hba1c"][3]
    assert "154" in a and "คลาดเคลื่อน" in a


def test_friedewald_and_non_hdl():
    g = got("ผลเลือด Cholesterol 220 HDL 45 TG 150")
    assert g["ldl"][1] == 145 and "Friedewald" in g["ldl"][3]
    g = got("ผลเลือด Cholesterol 260 HDL 40 TG 450")       # 400–799 ใช้สูตร Sampson แทน (tests/test_lab_indices.py)
    assert "Sampson" in g["ldl"][3] and "220" in g["chol"][3]
    g = got("ผลเลือด Cholesterol 300 HDL 40 TG 900")       # 800 ขึ้นไป ไม่มีสูตรไหนใช้ได้ — ดู Non-HDL
    assert "ldl" not in g and "260" in g["chol"][3]


def test_liver_patterns():
    assert "แอลกอฮอล์" in got("ผลตรวจ AST 120 ALT 50")["ast"][3]
    assert "กล้ามเนื้อ" in got("ผลตรวจ AST 80 ALT 30")["ast"][3]
    assert got("ผลตรวจ ALT 250 ตาเหลือง")["alt"][2] == "urgent"


def test_lipid_context_rules():
    assert got("นางสมศรี HDL 45 LDL 90 mg/dL")["hdl"][2] == "watch"
    assert got("ผลเลือด LDL 120 เป็นเบาหวาน")["ldl"][2] == "high"
    assert got("ผลเลือด TG 600 ปวดท้อง")["tg"][2] == "urgent"


def test_sodium_advice_against_self_correction():
    assert "อย่ากินเกลือ" in got("ผลเลือด โซเดียม 120")["na"][3]
    assert "อย่าดื่มน้ำเปล่า" in got("ผลเลือด โซเดียม 160")["na"][3]


def test_context_words_were_real_word_boundaries():
    # เดิมไฟล์มีอักขระ backspace แทน \b ทำให้ "lab" / "blood test" ไม่เคยนับเป็นบริบท
    assert "\x08" not in open(lab.__file__, encoding="utf-8").read()
    assert got("my blood test: LDL 170")["ldl"][1] == 170


def test_dka_bicarbonate_boundary_is_strictly_below_18():
    assert "DKA" in got("ผลเลือด FBS 320 HCO3 17.9")["glucose"][3]
    assert "DKA" not in got("ผลเลือด FBS 320 HCO3 18.0")["glucose"][3]


def test_glucose_factor_single_constant():
    assert lab.GLUCOSE_MG_PER_MMOL == 18.016
    assert got("FBS 10 mmol/L")["glucose"][1] == pytest.approx(180.2, abs=0.05)


@pytest.mark.parametrize("kw, want", [
    (dict(egfr=45), 70), (dict(egfr=29.9), 55), (dict(egfr=30), 70),
    (dict(egfr=45, ascvd=True), 55),               # เดิมดู eGFR อย่างเดียวจะได้ 70 — หลวมเกิน
    (dict(egfr=45, diabetes=True), 55), (dict(uacr=30, diabetes=True), 55),
    (dict(diabetes=True), 70), (dict(egfr=90), None),
])
def test_ldl_target_takes_the_strictest(kw, want):
    r = lab.ldl_target(**kw)
    assert (r[0] if r else None) == want


def test_ldl_note_uses_target():
    assert "55" in got("ผลเลือด LDL 80 เคยเป็นโรคหัวใจใส่ขดลวด")["ldl"][3]


@pytest.mark.parametrize("q, k, v", [
    ("ผลเลือด FT4 15 pmol/L", "ft4", 1.17), ("ผลเลือด FT3 5 pmol/L", "ft3", 3.26),
    ("ผลเลือด TSH 2.1 mIU/L", "tsh", 2.1), ("ผลเลือด FT4 1.2 ng/dL", "ft4", 1.2),
])
def test_thyroid_units(q, k, v):
    assert got(q)[k][1] == pytest.approx(v, abs=0.01)


def test_thyroid_grades():
    assert got("ผลเลือด TSH 0.05")["tsh"][2] == "high"
    assert got("ผลเลือด TSH 12")["tsh"][2] == "high"
