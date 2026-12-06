"""ตารางสีความเสี่ยงโรคไต KDIGO (eGFR × UACR) ในคำตอบผลแล็บ — สเปก Medical 15 (S41–S45)"""
import pytest

from core.lab_values import read
from tests._eval_500 import SCENARIOS

TEXT = {i: t for i, _, t in SCENARIOS}


def _egfr(t):
    return next(x for x in read(t) if x[0] == "egfr")


@pytest.mark.parametrize("sid,cell,color,level", [
    ("S41", "G2A1", "เขียว", "watch"),     # 59.64 ปัดเป็น 60 → ยังไม่ใช่โรคไตเรื้อรัง
    ("S42", "G3aA1", "เหลือง", "high"),
    ("S43", "G1A3", "ส้ม", "high"),        # eGFR ดีแต่โปรตีนรั่วมาก — ต้องไม่ขึ้นว่า "ปกติ"
    ("S44", "G3bA2", "แดง", "high"),     # สเปกเขียนส้ม แต่ตาราง KDIGO 2012/2024 G3b×A2 = แดง
    ("S45", "G3bA3", "แดง", "high"),
])
def test_kdigo_cell_and_color(sid, cell, color, level):
    x = _egfr(TEXT[sid])
    assert f"{cell} = {color}" in x[3] and x[2] == level


def test_not_ckd_and_three_month_rule():
    assert "ยังไม่เข้าเกณฑ์โรคไตเรื้อรัง" in _egfr(TEXT["S41"])[3]
    assert "เกิน 3 เดือน" in _egfr(TEXT["S43"])[3]


def test_nephrologist_for_a3():
    assert "อายุรแพทย์โรคไต" in _egfr(TEXT["S43"])[3]


def test_no_grid_without_uacr():
    assert "KDIGO" not in _egfr("ผลเลือด eGFR 50 Cr 1.3")[3]
