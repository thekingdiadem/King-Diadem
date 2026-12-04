"""ตอนร่างกายอยู่ในอันตราย ขั้นที่ช่วยชีวิตต้องมาก่อนบรรทัดความเสี่ยง

คนที่ตกใจอ่านได้แค่ไม่กี่บรรทัดแรก เดิมบรรทัดที่สองเป็น "ความเสี่ยงตอนนี้: ... (85/100)"
ซึ่งไม่ได้บอกว่าต้องทำอะไร — ตอนนี้ข้อ 1) ขึ้นทันทีหลังประโยคเปิด
"""
import pytest

from core import kernel_voice as kv


@pytest.mark.parametrize("q", ["เจอระเบิดที่ยังไม่ทำงานในสวน", "พ่อหายใจไม่ออก หน้าเขียว"])
def test_first_step_before_risk_line(q):
    reply = kv.compose(q)
    lines = [l for l in reply.split("\n") if l.strip()]
    assert lines[1].startswith("1) "), lines[:3]
    assert reply.index("1) ") < reply.index("ความเสี่ยงตอนนี้")


def test_everyday_worry_keeps_risk_line_up_front():
    """เรื่องที่ไม่ใช่อันตรายต่อร่างกาย (หนี้ งาน) ยังเรียงแบบเดิม — บรรทัดความเสี่ยงช่วยให้เห็นภาพก่อน"""
    reply = kv.compose("เป็นหนี้บัตรเครดิต 80,000 จ่ายไม่ไหวแล้ว")
    assert "ความเสี่ยงตอนนี้" in reply and "1) " in reply
    assert reply.index("ความเสี่ยงตอนนี้") < reply.index("1) ")
