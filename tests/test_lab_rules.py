"""สูตรและค่าขอบใน core/lab_rules.py — ทุกค่าที่ขอบพอดีมีเทสต์ (สเปก Medical Specs 1–2)"""
import pytest

from core import lab_rules as R
from core import lab_values as lab


def got(q):
    return {x[0]: x for x in lab.read(q)}


def test_every_constant_has_type_and_source():
    for name, (val, kind, src) in R.CONSTANTS.items():
        assert kind in ("derived_constant", "guideline", "engineering"), name
        assert src and val is not None, name
        for bad in ("palomahealth", "justlabs", "mediki", "calcengines", "omnicalculator", "glucoly", "docsity"):
            assert bad not in src.lower(), (name, bad)


def test_derived_constants_match_molecular_weight():
    assert R.c("GLUCOSE_MG_PER_MMOL") == pytest.approx(180.16 / 10, abs=1e-3)
    assert R.c("CHOL_MG_PER_MMOL") == pytest.approx(386.65 / 10, abs=1e-2)
    assert R.c("FT4_PMOL_PER_NGDL") == pytest.approx(10_000 / 776.87, abs=1e-2)
    assert R.c("FT3_PMOL_PER_PGML") == pytest.approx(1000 / 650.97, abs=1e-3)


def test_enzyme_roundtrip():
    u = R.c("UL_PER_UKATL")
    assert (45.0 / u) * u == pytest.approx(45.0) and 45.0 / u == pytest.approx(0.75)


def test_ngsp_and_eag():
    assert R.ifcc_to_ngsp(48) == pytest.approx(6.543, abs=1e-3)
    assert R.eag_mgdl(7.0) == pytest.approx(154.2, abs=0.05)


@pytest.mark.parametrize("tg, want", [(399.9, 100.0), (400, None)])
def test_friedewald_stops_at_400(tg, want):
    r = R.friedewald_ldl(220, 40, tg)
    assert (None if r is None else round(r, 0)) == (None if want is None else round(220 - 40 - tg / 5, 0))


@pytest.mark.parametrize("glu, na", [(100, 130), (99, 130)])
def test_katz_no_change_at_or_below_100(glu, na):
    assert R.katz_sodium(na, glu) == na


@pytest.mark.parametrize("glu, hco3, want", [(200, 17.9, True), (200, 18.0, False), (199.9, 10, False)])
def test_dka_edges(glu, hco3, want):
    assert R.is_dka(glu, hco3) is want


def test_hhs_edges():
    assert R.is_hhs(900, 145)               # 290 + 50 = 340
    assert R.is_hhs(600, 160)               # consensus 2024: ตั้งแต่ 600
    assert R.is_hhs(700, 140)               # 280 + 38.9 = 318.9 เกิน 300 (320 เป็นเกณฑ์ของ total osmolality)
    assert not R.is_hhs(599, 160)
    assert not R.is_hhs(620, 130)           # 260 + 34.4 = 294.4


@pytest.mark.parametrize("g, help_, want", [(70, False, 0), (69.9, False, 1), (54, False, 1), (53.9, False, 2), (120, True, 3)])
def test_hypo_levels(g, help_, want):
    assert R.hypo_level(g, help_).value == want


@pytest.mark.parametrize("v, want", [
    (40, "NORMAL"), (79.9, "BORDERLINE"), (80, "MILD"), (200, "MILD"),
    (200.1, "MODERATE"), (600, "MODERATE"), (600.1, "SEVERE"), (10001, "MASSIVE"),
])
def test_acg_edges_engineering_choice(v, want):
    # ULN 40: 2.0×=80, 5.0×=200, 15.0×=600 — ขอบพอดีเป็นการตัดสินใจของเรา (ดู CONSTANTS["ACG_EDGES"])
    assert R.acg_grade(v, 40).name == want


def test_acg_rejects_zero_uln():
    with pytest.raises(ValueError):
        R.acg_grade(50, 0)


@pytest.mark.parametrize("kw, want", [
    (dict(egfr=60), None), (dict(egfr=59.9), 70), (dict(egfr=30), 70), (dict(egfr=29.9), 55),
    (dict(egfr=15, on_dialysis=True), None), (dict(egfr=15, on_dialysis=True, ascvd=True), 55),
])
def test_ldl_target_ckd_edges(kw, want):
    r = R.ldl_target(**kw)
    assert (r[0] if r else None) == want


@pytest.mark.parametrize("tsh, ft4, ft3, want", [
    (8, 0.6, None, "overt_hypo"), (8, 1.2, None, "subclinical_hypo"),
    (0.02, 2.5, None, "overt_hyper"), (0.02, 1.2, 6.0, "overt_hyper"),
    (0.02, 1.2, 3.0, "subclinical_hyper"), (1.0, 0.5, None, "discordant"), (2.0, 1.2, 3.0, None),
])
def test_thyroid_matrix(tsh, ft4, ft3, want):
    r = R.thyroid_pattern(tsh, ft4, ft3)
    assert (r[0] if r else None) == want


def test_thyroid_uses_sheet_range():
    # TSH 4.5 ปกติถ้าแล็บพิมพ์ช่วง 0.27–4.7
    assert R.thyroid_pattern(4.5, 1.2, ranges={"tsh": (0.27, 4.7)}) is None
    assert R.thyroid_pattern(4.5, 1.2)[0] == "subclinical_hypo"


# ── ผ่าน lab_values (ใบผลจริง) ──
def test_sheet_reference_range_becomes_uln():
    assert "×2.9" in got("ผลเลือด ALT 120 (0-41)")["alt"][3]


def test_statin_ck_stop():
    assert got("ผลเลือด CK 2500 กินยา atorvastatin")["ck"][2] == "urgent"


def test_hhs_and_euglycemic_dka_on_sheet():
    assert "HHS" in got("Glucose 900 mg/dL Na 145")["glucose"][3]
    assert got("ผลเลือด HCO3 14 Glucose 150 กิน Jardiance")["hco3"][2] == "urgent"


def test_cbc_flags():
    assert "3 สาย" in got("ผลเลือด Hb 9 WBC 2.1 Plt 60")["hb"][3]
    assert got("ผลเลือด Hb 11.4 ตั้งครรภ์")["hb"][2] == "watch"
    assert got("ผลเลือด Plt 8000")["plt"][2] == "urgent"
    assert "citrate" in got("ผลเลือด Plt 80000")["plt"][3]
    assert "ธาลัสซีเมีย" in got("ผลเลือด MCV 68")["mcv"][3]


def test_low_friedewald_needs_direct_ldl():
    assert "direct LDL" in got("ผลเลือด Cholesterol 150 HDL 70 TG 200")["ldl"][3]


def test_thyroid_grade_follows_sheet_range():
    assert got("ผลเลือด TSH 4.5 (0.27-4.7) FT4 1.2")["tsh"][2] == "ok"
    g = got("ผลเลือด FT4 1.9 (0.93-1.7) TSH 1.0")["ft4"]
    assert g[2] != "ok" or "1.7" in g[3]


@pytest.mark.parametrize("q, k, level", [
    ("ผลเลือด HbA2 3.5%", "hba2", "ok"), ("ผลเลือด HbA2 3.6%", "hba2", "watch"),
    ("ผลเลือด HbE 28%", "hbe", "watch"), ("ผลเลือด Hb E 85%", "hbe", "watch"),
])
def test_thalassemia_screening(q, k, level):
    assert got(q)[k][2] == level


def test_hb_variants_not_read_as_hemoglobin():
    assert "hb" not in got("ผลเลือด HbA2 5.2% HbE 28%")
    assert got("ผลเลือด Hb 12.5")["hb"][1] == 12.5


def test_fena_calculated_from_sheet():
    g = got("ผลเลือด Na 135 Cr 3.1 urine Na 10 urine creatinine 120")["fena"]
    assert g[1] == pytest.approx(10 * 3.1 / (135 * 120) * 100, abs=0.01)
    assert "FEUrea" in got("ผลเลือด Na 135 Cr 3.1 urine Na 60 urine creatinine 40 กิน lasix")["fena"][3]


def test_urine_sodium_still_not_serum():
    assert "na" not in got("urine Na 40 mmol/L ผลตรวจ")
