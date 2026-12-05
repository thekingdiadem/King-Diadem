"""กรดยูริก อัลบูมินในเลือด แคลเซียม (รวม/อิสระ): ชื่อบนใบแล็บ คำคล้ายที่ห้ามจับ หน่วย และสูตรข้ามค่า"""
import pytest

from core import lab_values as lab


def _get(q):
    return {x[0]: x for x in lab.read(q)}


@pytest.mark.parametrize("q, key, value", [
    ("ผลเลือด Uric acid 476 umol/L", "uric", 8.0),      # ÷ 59.48
    ("ผลเลือด Serum urate 0.5 mmol/L", "uric", 8.4),    # × 16.81
    ("ผลเลือด Albumin 38 g/L", "alb", 3.8),             # ÷ 10
    ("ผลเลือด Calcium 2.2 mmol/L", "ca", 8.8),          # × 4.008
    ("ผลเลือด iCa 4.8 mg/dL", "ica", 1.2),              # ÷ 4.008
    ("ผลเลือด Ionized Ca 1.05", "ica", 1.05),
])
def test_alias_and_unit(q, key, value):
    assert _get(q)[key][1] == value


@pytest.mark.parametrize("q, not_key", [
    ("ผลเลือด CA 19-9 30 ALT 30", "ca"),                # สารบ่งชี้มะเร็ง
    ("ผลเลือด CA 125 20 ALT 30", "ca"),
    ("urine uric acid 600 ALT 30", "uric"),
    ("ผลแล็บ urine albumin 40 mg/L ALT 30", "alb"),
    ("ผลแล็บ albumin/creatinine ratio 45 mg/g", "alb"),
    ("ผลเลือด Ionized Ca 1.05 ALT 30", "ca"),           # แคลเซียมอิสระไม่ถูกนับเป็นแคลเซียมรวม
])
def test_lookalike_not_misread(q, not_key):
    assert not_key not in _get(q)


def test_calcium_is_corrected_for_low_albumin():
    ca = _get("ผลเลือด Calcium 8.0 Albumin 2.5")["ca"]
    assert "9.2" in ca[3] and ca[2] == "ok"             # 8.0 + 0.8 × (4 − 2.5)


def test_high_calcium_phosphorus_product_is_flagged():
    assert "แคลเซียม×ฟอสฟอรัส" in _get("ผลเลือด Ca 10 Phosphorus 6.5")["phos"][3]


def test_very_high_uric_warns_against_nsaids():
    assert "NSAIDs" in _get("ผลเลือด uric acid 9.5")["uric"][3]


def test_high_calcium_with_kidney_decline_and_anemia_asks_for_workup():
    ca = _get("ผลเลือด Calcium 11.2 eGFR 45 Hb 9.8")["ca"]
    assert "หาสาเหตุ" in ca[3] and ca[2] == "high"
    assert "หาสาเหตุ" not in _get("ผลเลือด Calcium 11.2 eGFR 80 Hb 13")["ca"][3]
