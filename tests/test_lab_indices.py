"""ดัชนีที่คำนวณจริงจากหลายค่าบนใบผล: AG, FIB-4, Mentzer, TSAT, Sampson LDL, กิลเบิร์ต"""
import pytest

from core import lab_rules as R
from core import lab_values as lab


def got(q):
    return {x[0]: x for x in lab.read(q)}


def test_anion_gap_with_albumin_correction():
    assert R.anion_gap(135, 100, 12) == 23
    assert R.anion_gap(135, 100, 12, alb=3.0) == pytest.approx(25.5)
    assert got("ผลเลือด Na 135 Cl 100 HCO3 12 Albumin 3.0")["ag"][1] == 25.5


@pytest.mark.parametrize("ag, level", [(12, "ok"), (12.1, "watch"), (19.9, "watch"), (20, "high")])
def test_anion_gap_edges(ag, level):
    assert lab._grade("ag", ag)[0] == level


def test_fib4_formula_and_band():
    f = R.fib4(55, 60, 45, 140)
    assert f == pytest.approx(55 * 60 / (140 * 45 ** 0.5))
    assert got("ผลเลือด ชาย 55 ปี AST 60 ALT 45 Plt 140")["fib4"][2] == "high"


@pytest.mark.parametrize("score, age, band", [
    (1.29, 50, "low"), (1.3, 50, "mid"), (2.67, 50, "mid"), (2.68, 50, "high"),
    (1.9, 65, "low"), (2.0, 65, "mid"),
])
def test_fib4_band_edges(score, age, band):
    assert R.fib4_band(score, age) == band


def test_fib4_skipped_under_35_or_no_age():
    assert "fib4" not in got("ผลเลือด อายุ 30 ปี AST 60 ALT 45 Plt 140")
    assert "fib4" not in got("ผลเลือด AST 60 ALT 45 Plt 140")


def test_mentzer():
    assert "ธาลัสซีเมีย" in got("ผลเลือด MCV 65 RBC 6.1")["mcv"][3]
    assert "ขาดธาตุเหล็ก" in got("ผลเลือด MCV 72 RBC 4.0")["mcv"][3]


def test_iron_panel():
    g = got("ผลเลือด Iron 40 TIBC 450 Ferritin 8 Hb 9.5")
    assert g["tsat"][1] == pytest.approx(8.9, abs=0.05)
    assert "ขาดธาตุเหล็ก" in g["hb"][3]


def test_sampson_ldl_between_400_and_800():
    assert R.sampson_ldl(260, 40, 800) is None
    g = got("ผลเลือด Cholesterol 260 HDL 40 TG 450")
    assert g["ldl"][1] == 137 and "Sampson" in g["ldl"][3]


def test_gilbert_pattern():
    assert "กิลเบิร์ต" in got("ผลเลือด Total bilirubin 2.4 Direct bilirubin 0.3 ALT 20")["tbil"][3]


def test_iron_words_not_misread():
    assert "iron" not in got("Fe deficiency anemia ผลเลือด Hb 10")
    assert "cl" not in got("ผลเลือด Hb 13")


def test_kfre_known_case_and_limits():
    r2, r5 = R.kfre(60, True, 30, 300)
    assert r2 == pytest.approx(5.9, abs=0.1) and r5 == pytest.approx(20.9, abs=0.1)
    assert R.kfre(60, True, 60, 300) is None          # ใช้เฉพาะ eGFR < 60
    assert R.kfre(60, True, 9.9, 300) is None
    assert R.kfre(17, True, 30, 300) is None


def test_kfre_on_sheet_needs_age_and_sex():
    assert "KFRE" in got("ผลเลือด ชาย 60 ปี eGFR 30 UACR 300")["egfr"][3]
    assert "KFRE" not in got("ผลเลือด eGFR 30 UACR 300")["egfr"][3]


def test_unitless_index_has_no_double_space():
    assert "3.51  " not in lab.reply("ผลเลือด ชาย 55 ปี AST 60 ALT 45 Plt 140")
