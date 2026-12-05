"""แชทคำนวณ eGFR จากครีเอตินีน: แสดงวิธีคิด แปลงหน่วย บอกสิ่งที่ขาด และไม่ใช้สูตรผู้ใหญ่กับเด็ก"""
import pytest

import core.kernel_voice as kv
from core import chronic_care as cc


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
