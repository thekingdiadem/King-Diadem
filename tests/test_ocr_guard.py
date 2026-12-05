"""ใบแล็บจากภาพเบลอ/OCR (สเปก Medical 10): จุดทศนิยมหาย ตัวอักษรเพี้ยน และยาที่ห้ามตามค่าไต"""
import pytest

from core.lab_values import read


def _one(t, k):
    return next(x for x in read(t) if x[0] == k)


@pytest.mark.parametrize("text,k,guess", [
    ("ผลเลือด Creatinine 145 mg/dL", "cr", "1.45"),
    ("ผลเลือด Potassium (K+) 45 mmol/L", "k", "4.5"),
    ("ผลเลือด Hb 124 g/dL", "hb", "12.4"),
    ("ผลเลือด HbA1c 68 %", "hba1c", "6.8"),
    ("ผลเลือด Na 1385 mmol/L", "na", "138.5"),
])
def test_missing_decimal_not_interpreted(text, k, guess):
    x = _one(text, k)
    assert x[2] == "watch" and "จุดทศนิยม" in x[3] and guess in x[3]


def test_suspect_value_not_used_in_calculations():
    # Cr 145 mg/dL ต้องไม่ถูกเอาไปคำนวณ eGFR จนดูเหมือนไตวาย
    assert "egfr" not in {x[0] for x in read("ผู้หญิง อายุ 60 ปี ผลเลือด Creatinine 145 mg/dL")}


def test_si_units_still_read():
    assert _one("ผลเลือด Hb 124 g/L", "hb")[1] == 12.4
    assert _one("HbA1c 48 mmol/mol", "hba1c")[1] == 6.5


@pytest.mark.parametrize("text,k,v", [
    ("ผลเลือด Hgb lO.5 g/dL", "hb", 10.5),        # แอล-โอ แทน 1-0
    ("ผลเลือด FBS 126,5 mg/dL", "glucose", 126.5), # จุลภาคแทนจุดทศนิยม
])
def test_ocr_characters_repaired(text, k, v):
    assert _one(text, k)[1] == v


def test_thousands_and_words_untouched():
    assert _one("ไตรกลีเซอไรด์ 1,250 mg/dL อันตรายไหม", "tg")[1] == 1250
    assert read("B12 300 Iron 50") == []


def test_nsaid_with_low_egfr():
    x = _one("eGFR 38 กิน Diclofenac sodium 25 mg", "egfr")
    assert x[2] == "high" and "NSAIDs" in x[3] and "พาราเซตามอล" in x[3]


def test_metformin_with_egfr_below_30():
    x = _one("eGFR 22 กิน Metformin 500 mg", "egfr")
    assert "ไม่ควรใช้เมทฟอร์มิน" in x[3] and "อย่าหยุดยา" in x[3]
    assert "ไม่ควรใช้เมทฟอร์มิน" not in _one("eGFR 40 กิน metformin", "egfr")[3]


def test_low_dose_aspirin_not_flagged_as_nsaid_risk():
    assert "ที่กล่าวถึงเสี่ยงไตวาย" not in _one("eGFR 45 กินแอสไพริน", "egfr")[3]
