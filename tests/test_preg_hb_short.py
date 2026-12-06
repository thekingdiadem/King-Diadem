"""คนท้องบอกค่า Hb สั้นๆ โดยไม่มีคำว่า "ผลเลือด" ต้องยังอ่านได้"""
from core import lab_values as L


def _hb(text):
    return [(x[1], x[2]) for x in L.read(text) if x[0] == "hb"]


def test_short_pregnant_hb_is_read():
    assert _hb("คนท้อง Hb 6.5") == [(6.5, "urgent")]
    assert _hb("pregnant hb 6.5") == [(6.5, "urgent")]
    assert _hb("ท้อง 5 เดือน hb 9")[0][1] == "high"


def test_no_pregnancy_still_needs_context():
    assert L.read("Hb 6.5") == []
    assert L.read("ไม่ตั้งครรภ์ Hb 6.5") == []
    assert L.read("คนท้องกินไข่ 2 ฟอง") == []
