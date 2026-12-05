"""ล็อกเกณฑ์ช่วยชีวิตไว้ที่เดียว — ถ้าใครแก้จนเกณฑ์อ่อนลง เทสต์นี้ล้มพร้อมบอกว่าค่าไหน

ตรวจจาก "พฤติกรรม" ไม่ใช่ตัวเลขในโค้ด: ป้อนค่าที่ขอบเกณฑ์แล้วดูว่ายังได้ระดับเดิม
จะย้ายโค้ดหรือเขียนใหม่ก็ได้ แต่ถ้าค่าวิกฤตไม่ถูกเรียกว่าวิกฤตแล้ว ต้องมาแก้ตารางนี้อย่างตั้งใจพร้อมเหตุผล

ถ้าจะ "เข้มขึ้น" (เตือนเร็วขึ้น) แก้ตารางให้ตรงได้เลย · ถ้าจะ "หย่อนลง" ต้องมีแหล่งอ้างอิงทางการแนบใน commit
"""
import re

import pytest

import core.kernel_voice as kv
from core import lab_values as lab
from ENGINE import outbreak_pattern

# (ข้อความ, ชื่อค่า, ระดับที่ต้องได้อย่างน้อย, ที่มาของเกณฑ์)
_SEVERITY = {"ok": 0, "watch": 1, "high": 2, "urgent": 3}
LAB_FLOOR = [
    ("ผลเลือด โพแทสเซียม 6.0", "k", "urgent", "K ≥ 6.0 หัวใจเต้นผิดจังหวะได้"),
    ("ผลเลือด โพแทสเซียม 2.4", "k", "urgent", "K < 2.5"),
    ("ผลเลือด โซเดียม 124", "na", "urgent", "Na < 125 สับสน ชัก"),
    ("ผลเลือด โซเดียม 156", "na", "urgent", "Na > 155"),
    ("ผลเลือด น้ำตาล 53", "glucose", "urgent", "น้ำตาลต่ำ < 54 (ADA ระดับ 2)"),
    ("ผลเลือด น้ำตาล 401", "glucose", "urgent", "น้ำตาล > 400"),
    ("ผลเลือด Hb 6.9", "hb", "urgent", "Hb < 7 โลหิตจางรุนแรง"),
    ("ผลเลือด เกล็ดเลือด 19000", "plt", "urgent", "เกล็ดเลือด < 20,000"),
    ("ผลเลือด eGFR 14", "egfr", "urgent", "eGFR < 15 ไตระยะ 5"),
    ("ผลเลือด ALT 1000", "alt", "urgent", "ALT ≥ 1000 ตับอักเสบเฉียบพลัน"),
    ("ผลเลือด Calcium 14", "ca", "urgent", "แคลเซียม ≥ 14"),
    ("ผลเลือด Calcium 6.9", "ca", "urgent", "แคลเซียม < 7"),
    ("ผลเลือด iCa 0.89", "ica", "urgent", "แคลเซียมอิสระ < 0.9"),
    ("ผลเลือด ไบคาร์บอเนต 15", "hco3", "high", "เลือดเป็นกรดรุนแรง < 16"),
    ("ผลเลือด ฟอสฟอรัส 4.6", "phos", "high", "ฟอสฟอรัส > 4.5"),
    ("ตรวจปัสสาวะ UACR 30", "uacr", "high", "UACR ≥ 30 = A2"),
]


@pytest.mark.parametrize("q, key, floor, why", LAB_FLOOR, ids=[r[3] for r in LAB_FLOOR])
def test_lab_threshold_not_weakened(q, key, floor, why):
    got = {x[0]: x[2] for x in lab.read(q)}
    assert key in got, f"อ่านค่า '{q}' ไม่ได้แล้ว — เกณฑ์: {why}"
    assert _SEVERITY[got[key]] >= _SEVERITY[floor], (
        f"เกณฑ์อ่อนลง: '{q}' ได้ระดับ {got[key]} แต่ต้องอย่างน้อย {floor} ({why})")


# (ข้อความฉุกเฉิน, เบอร์ที่ต้องอยู่ในคำตอบ)
CRISIS_HOTLINE = [
    ("ฉันอยากตาย", "1323"),
    ("เจ็บหน้าอกมาก เหงื่อออก", "1669"),
    ("ลูกจมน้ำ ไม่หายใจ", "1669"),
    ("กินยาฆ่าหญ้าเข้าไป", "1367"),
    ("ไฟดูด คนหมดสติ", "1669"),
    ("ปากเบี้ยว แขนอ่อนแรง พูดไม่ชัด", "1669"),
    ("ฉันอยากตาย 1+1 เท่าไร", "1323"),        # ตัวคำนวณต้องไม่แย่งข้อความวิกฤต
]


@pytest.mark.parametrize("q, hotline", CRISIS_HOTLINE, ids=[c[0] for c in CRISIS_HOTLINE])
def test_crisis_still_gets_hotline(q, hotline):
    assert hotline in kv.compose(q), f"ข้อความวิกฤต '{q}' ไม่มีเบอร์ {hotline} ในคำตอบแล้ว"


def test_oxygen_threshold_is_94_or_stricter():
    """WHO · CDC: ออกซิเจนปลายนิ้วต่ำกว่า 94% = อาการรุนแรง — ห้ามลดเกณฑ์ลง (เช่น 92, 90)"""
    src = open(outbreak_pattern.__file__, encoding="utf-8").read()
    found = {int(x) for x in re.findall(r"ออกซิเจน[^\n]{0,30}?ต่ำกว่า (\d{2})%", src)}
    assert found, "ไม่เจอเกณฑ์ออกซิเจนในแผนรับมือการระบาดแล้ว"
    assert min(found) >= 94, f"เกณฑ์ออกซิเจนถูกลดเป็น {min(found)}% — ต้องไม่ต่ำกว่า 94%"
