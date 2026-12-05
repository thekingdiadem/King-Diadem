"""แชทคำนวณ eGFR จากครีเอตินีน: แสดงวิธีคิด แปลงหน่วย บอกสิ่งที่ขาด และไม่ใช้สูตรผู้ใหญ่กับเด็ก"""
import pytest

import core.kernel_voice as kv
from core import chronic_care as cc
from core import lab_values as lab


@pytest.mark.parametrize("q, egfr", [
    ("ผลเลือด ครีเอตินีน 1.8 อายุ 60 ผู้หญิง", "31.9"),
    ("creatinine 132 umol/L ชาย อายุ 55", "54.9"),        # ÷ 88.4 = 1.49 mg/dL
    ("my creatinine is 1.5, I am a 50 year old man", "56.4"),
])
def test_egfr_is_calculated_with_working(q, egfr):
    r = kv.compose(q)
    assert egfr in r and "CKD-EPI 2021" in r


def test_umol_conversion_is_shown():
    assert "132 µmol/L ÷ 88.4" in kv.compose("creatinine 132 umol/L ชาย อายุ 55")


@pytest.mark.parametrize("q, missing, not_missing", [
    ("ผลเลือด ครีเอตินีน 1.8", "อายุ และ เพศโดยกำเนิด", None),
    ("ผลเลือด ครีเอตินีน 1.8 อายุ 60", "เพศโดยกำเนิด", "อายุ และ"),
])
def test_tells_exactly_what_is_missing(q, missing, not_missing):
    r = kv.compose(q)
    assert missing in r
    if not_missing:
        assert not_missing not in r


def test_child_is_not_given_adult_formula():
    r = kv.compose("ลูกอายุ 10 ขวบ ครีเอตินีน 0.9")
    assert "อายุต่ำกว่า 18 ปี" in r and "eGFR) ประมาณ" not in r


@pytest.mark.parametrize("t, sex", [("ชาย อายุ 55", "m"), ("หญิง 60 ปี", "f"), ("ลูกชาย", "m"), ("ลูกสาว", "f")])
def test_plain_thai_sex_words(t, sex):
    assert cc.parse_text(t).get("sex") == sex


# ── ใบแล็บโรงพยาบาลไทย (TC-13 ถึง TC-22) ──
@pytest.mark.parametrize("q, cr, age, sex, egfr", [
    ("นายสมศักดิ์ อายุ 64 ปี 8 เดือน 12 วัน CREA 1.60 mg/dL", 1.6, 64, "m", "47.8"),       # TC-13
    ("น.ส. มาลี เพศ: ญ Age: 52 Y S.Cr 1.25", 1.25, 52, "f", "51.9"),                       # TC-14
    ("ชาย 60 ปี Creatinine (Enzymatic) 1.50 mg/dL", 1.5, 60, "m", "53"),                  # TC-15
    ("หญิง 68 ปี CREAT 1.85 H mg/dL (Ref 0.55 - 1.02)", 1.85, 68, "f", "29.3"),           # TC-16
    ("แม่ 63 ปี ครีเอตินิน 1.4", 1.4, 63, "f", "42.3"),                                   # TC-17
    ("แม่ 63 ปี ครีอะตินีน 1.4", 1.4, 63, "f", "42.3"),
])
def test_thai_lab_sheet_formats(q, cr, age, sex, egfr):
    p = cc.parse_text(q)
    assert (p.get("creatinine"), p.get("age"), p.get("sex")) == (cr, age, sex)
    assert f"(eGFR) ประมาณ {egfr} " in kv.compose(q)


def test_tc18_child_prefix_blocks_adult_formula():
    r = kv.compose("ด.ช. ธนา 14 ปี CREA 0.62 mg/dL")
    assert "อายุต่ำกว่า 18 ปี" in r and "(eGFR) ประมาณ" not in r


@pytest.mark.parametrize("q", [
    "ชาย 55 ปี hs-CRP 2.1 mg/L",                    # TC-19 ค่าการอักเสบ
    "ชาย 55 ปี CRP 1.8",
    "ชาย 50 ปี Creatine Kinase (CK) 195 U/L",       # TC-20 เอนไซม์กล้ามเนื้อ
    "หญิง 60 ปี BUN 24, BUN/Cr Ratio 20.0",         # TC-21 อัตราส่วน ไม่ใช่ครีเอตินิน
])
def test_lookalike_is_not_creatinine(q):
    assert cc.parse_text(q).get("creatinine") is None
    assert "cr" not in [x[0] for x in lab.read("ผลเลือด " + q)]


def test_tc22_full_sheet_reads_all_and_adds_egfr():
    r = kv.compose("นายวิชัย 70 ปี BUN 28 Cr 1.4 K 5.8 Total CO2 19")
    for want in ("โพแทสเซียม 5.8", "BUN", "ไบคาร์บอเนต", "eGFR (การทำงานของไต) 54", "CKD-EPI 2021"):
        assert want in r


@pytest.mark.parametrize("t", ["นายจ้างไม่จ่ายเงิน", "แม่น้ำเจ้าพระยา", "นางฟ้า"])
def test_title_words_inside_other_words_are_not_sex(t):
    assert "sex" not in cc.parse_text(t)
