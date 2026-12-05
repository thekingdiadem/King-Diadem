"""ถาม-ตอบโรคไตระยะแรก: คำถามเจาะจงต้องได้คำตอบเจาะจง ไม่ใช่คำตอบไตทั่วไป"""
import pytest

import core.kernel_voice as kv


@pytest.mark.parametrize("q, must", [
    ("กินยาความดันนานๆ ไตพังจริงไหม", "ไม่จริง"),
    ("เป็นไตระยะ 3 ต้องกินโปรตีนวันละเท่าไร", "0.6–0.8"),
    ("โรคไตใช้น้ำปลาโลว์โซเดียมได้ไหม", "เกลือโพแทสเซียม"),
    ("โรคไตระยะแรกต้องดื่มน้ำเยอะไหม", "ไม่ต้องอดน้ำ"),
    ("โรคไตกินถั่งเช่าได้ไหม", "พาราเซตามอล"),
])
def test_kidney_question_gets_its_own_answer(q, must):
    assert must in kv.compose(q)


def test_kidney_emergency_still_wins():
    assert "1669" in kv.compose("เป็นโรคไต ดื่มน้ำเยอะ ตอนนี้หอบ นอนราบไม่ได้").split("\n\n")[1]
