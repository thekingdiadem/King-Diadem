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
