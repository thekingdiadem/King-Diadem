"""โพแทสเซียมสูงในคนที่กินยาความดันกลุ่ม ACEI/ARB หรือสไปโรโนแลคโตน"""
from core.lab_values import read


def _k(t):
    return next(x for x in read(t) if x[0] == "k")


def test_k_above_55_on_acei_calls_doctor_today():
    x = _k("ผลเลือด K 5.8 กิน enalapril")
    assert x[2] == "high" and "วันนี้" in x[3] and "อย่าหยุดยาเอง" in x[3]


def test_k_51_to_55_on_arb_keeps_drug_with_recheck():
    x = _k("ผลเลือด K 5.3 กิน losartan")
    assert "ใช้ยาต่อได้" in x[3]


def test_k_critical_stays_urgent_without_drug_note():
    x = _k("ผลเลือด K 6.8 กิน enalapril")
    assert x[2] == "urgent" and "โรงพยาบาล" in x[3] and "ใช้ยาต่อได้" not in x[3]


def test_no_drug_no_note():
    assert "ACEI" not in _k("ผลเลือด K 5.8")[3]
