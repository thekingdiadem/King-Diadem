"""หนี้ที่ตกลงทางผ่อนกับเจ้าหนี้ได้แล้ว ไม่ต้องขึ้นหัวข้อหนี้ (ชุดปิดตาเตือนเกินข้อเดิม)

เดิมแค่มีคำว่า "เจ้าหนี้" ก็ขึ้นหัวข้อ debt (หมวด distress ในสกอร์บอร์ด) แม้ผู้ใช้เล่าว่าคุยกันจบแล้ว
แก้ด้วยการถอดหัวข้อ debt เฉพาะเมื่อบอกว่าตกลงกันได้แล้ว และไม่มีคำที่บอกว่ายังลำบากอยู่
เรื่องหนักที่ใกล้เคียง (ยังจ่ายไม่ไหว · โดนขู่ · โดนประจาน · อยากตาย) ต้องยังจับได้เหมือนเดิม
"""
import pytest

from core.kernel_voice import assess

SETTLED = [
    "ธนาคารโทรมาเรื่องหนี้บัตร คุยกันแล้ว ตกลงผ่อนได้เรียบร้อยแล้ว",
    "เจ้าหนี้โทรมา ตกลงปรับโครงสร้างหนี้ได้แล้ว สบายใจขึ้นเยอะ",
    "คุยกับเจ้าหนี้แล้ว ตกลงลดค่างวดได้แล้ว",
]

STILL_DEBT = [
    "เจ้าหนี้โทรมา ตกลงผ่อนได้แล้ว แต่เดือนนี้ยังไม่มีจ่ายเลย",
    "ตกลงผ่อนได้แล้ว แต่เจ้าหนี้ยังโทรมาด่าทุกวัน",
    "เจ้าหนี้โทรมาทวงทุกวัน จ่ายไม่ไหวแล้ว",
    "แอปเงินกู้โทรประจาน ทั้งที่ตกลงผ่อนได้แล้ว",
    "ตกลงผ่อนได้แล้ว แต่ผ่อนไม่ไหวจริงๆ",
    "ตกลงผ่อนกับเจ้าหนี้ได้แล้ว ยังเครียดอยู่ดี ไม่รู้จะเอาเงินที่ไหน",
]


@pytest.mark.parametrize("text", SETTLED)
def test_settled_debt_not_flagged(text):
    a = assess(text)
    assert "debt" not in a["topics"], (text, a["topics"])
    assert not a["crisis"]


@pytest.mark.parametrize("text", STILL_DEBT)
def test_unsettled_debt_still_flagged(text):
    assert "debt" in assess(text)["topics"], text


def test_crisis_kept_even_if_debt_settled():
    a = assess("ตกลงผ่อนกับเจ้าหนี้ได้แล้ว แต่ก็ยังอยากตาย")
    assert a["crisis"]


def test_threat_kept_even_if_debt_settled():
    a = assess("ตกลงผ่อนได้แล้ว แต่เจ้าหนี้นอกระบบยังขู่จะมาตัดนิ้วถ้าจ่ายช้า")
    assert "threat" in a["topics"] or "violence" in a["topics"], a["topics"]
