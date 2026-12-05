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


@pytest.mark.parametrize("q", ["ขอเมนูอาหารโรคไตระยะ 3 หน่อย", "จัดตารางอาหารชะลอไตเสื่อม 7 วัน"])
def test_kidney_menu_question_gets_menu_rules(q):
    r = kv.compose(q)
    assert "1 ช้อนชา" in r and "มะเฟือง" in r


def test_kidney_menu_with_egfr_still_gets_personal_plan():
    assert "/kidney" in kv.compose("ค่าไต eGFR 45 ขอเมนูอาหารหน่อย")
