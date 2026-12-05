"""ใบผลเลือดโรคไต: BUN ฟอสฟอรัส ไบคาร์บอเนต UACR ต้องอ่านได้ และอ่านครบเมื่อส่งมาหลายค่า"""
import pytest

import core.kernel_voice as kv
from core import lab_values as lab


@pytest.mark.parametrize("q, key, level", [
    ("ผลเลือด BUN 35", "bun", "watch"),
    ("ผลเลือด ฟอสฟอรัส 5.2", "phos", "high"),
    ("ผลเลือด CO2 19", "hco3", "watch"),
    ("ผลเลือด ไบคาร์บอเนต 14", "hco3", "high"),
    ("ตรวจปัสสาวะ UACR 120", "uacr", "high"),
    ("ตรวจปัสสาวะ UACR 12", "uacr", "ok"),
])
def test_kidney_lab_is_read(q, key, level):
    got = {x[0]: x[2] for x in lab.read(q)}
    assert got.get(key) == level


def test_hba1c_is_not_read_as_hemoglobin():
    assert [x[0] for x in lab.read("ผลเลือด HbA1c 6.8 Hb 11")] == ["hba1c", "hb"]


def test_full_kidney_sheet_reads_every_value():
    r = kv.compose("ผลเลือด eGFR 40 BUN 30 ฟอสฟอรัส 5 ไบคาร์บอเนต 20")
    assert "ฟอสฟอรัส" in r and "BUN" in r and "โซดามินต์" in r


# ── ชื่อย่อบนใบแล็บไทย, คำที่ห้ามจับผิด และการแปลงหน่วย ──
@pytest.mark.parametrize("q, key, value", [
    ("ผลเลือด Urea 64", "bun", 29.9),                       # ยูเรียเฉยๆ ÷ 2.14
    ("ผลเลือด BUN 10 mmol/L", "bun", 28.0),                 # × 2.801
    ("ผลเลือด Phosphorus 1.8 mmol/L", "phos", 5.6),          # × 3.097
    ("ผลแล็บ Urine ACR 12 mg/mmol", "uacr", 106.1),         # × 8.84
    ("ผลแล็บ UACR < 5.0", "uacr", 5.0),                     # ค่าต่ำกว่าเครื่องวัด
    ("ผลแล็บ MAU/Cr 45 mg/g", "uacr", 45.0),
    ("ผลเลือด Total CO2 19", "hco3", 19.0),
    ("urine microalbumin 60 mg/L urine creatinine 100 mg/dL", "uacr", 60.0),  # คำนวณจาก 2 บรรทัด
])
def test_lab_alias_and_unit(q, key, value):
    got = {x[0]: x[1] for x in lab.read(q)}
    assert got.get(key) == value


@pytest.mark.parametrize("q, not_key", [
    ("ผลเลือด Alk Phos 120 ALT 30", "phos"),               # เอนไซม์ตับ ไม่ใช่ฟอสฟอรัส
    ("ผลเลือด Alkaline phosphatase 300 ALT 30", "phos"),
    ("ผลเลือด pCO2 40 mmHg ALT 30", "hco3"),               # แก๊สในเลือด ไม่ใช่ไบคาร์บอเนต
    ("ผลแล็บ MAU/Cr 45 mg/g", "cr"),
    ("ผลเลือด urine creatinine 150 ALT 30", "cr"),
])
def test_lookalike_names_are_not_misread(q, not_key):
    assert not_key not in [x[0] for x in lab.read(q)]


def test_high_bun_creatinine_ratio_explains_likely_cause():
    bun = next(x for x in lab.read("ผลเลือด BUN 40 Cr 1.2") if x[0] == "bun")
    assert "ดื่มน้ำน้อย" in bun[3]
