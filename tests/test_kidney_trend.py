"""ค่าไตสองครั้ง — ไตบาดเจ็บเฉียบพลัน (KDIGO AKI) กับไตเสื่อมเร็ว (eGFR ลด ≥ 5/ปี)"""
import pytest

from core.lab_values import read


def _v(t, k):
    return next(x for x in read(t) if x[0] == k)


def test_creatinine_jump_within_days_is_urgent():
    x = _v("ค่าไต creatinine เดิม 1.1 ตอนนี้ 2.0 ใน 3 วัน", "cr")
    assert x[1] == 2.0 and x[2] == "urgent" and "AKI" in x[3]


@pytest.mark.parametrize("t", ["ผลเลือด Cr จาก 1.0 เป็น 1.8", "ผลเลือด creatinine 1.8 (เดือนก่อน 1.0)"])
def test_creatinine_jump_unknown_time_uses_latest_and_warns(t):
    x = _v(t, "cr")
    assert x[1] == 1.8 and x[2] == "high" and "1.8 เท่า" in x[3]


@pytest.mark.parametrize("t,new", [("eGFR ปีที่แล้ว 60 ปีนี้ 48", 48), ("eGFR 55 → 42 ใน 1 ปี", 42)])
def test_egfr_rapid_decline(t, new):
    x = _v(t, "egfr")
    assert x[1] == new and "ไตเสื่อมเร็ว" in x[3]


def test_small_change_no_trend_note():
    x = _v("eGFR 60 → 58", "egfr")
    assert x[1] == 58 and "ไตเสื่อมเร็ว" not in x[3]


def test_single_value_unchanged():
    assert _v("ผลเลือด Cr 1.2", "cr")[2] == "ok"
