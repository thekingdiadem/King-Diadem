"""เรื่องที่ผู้ใช้เจอจริงและเคยตอบผิด — เก็บไว้ไม่ให้กลับมา (ส่วนใหญ่อยู่ใน tests/corpus/*.tsv)"""
import pytest

from ENGINE.ariya_sacca import four_truths
from core import decision_shape as ds
from core.kernel_voice import assess, compose
from core.progress import risk_note


@pytest.mark.parametrize("text,key", [
    ("เจอทัวร์ไฟไหม้ไปญี่ปุ่นเก้าพัน จองเลยดีไหม", "cheap_trip"), ("found a last minute tour to japan, should i book it", "cheap_trip"),
    ("โอนค่าเช่าให้เจ้าของหอล่วงหน้าสามเดือนดีไหม", "prepay"), ("should i pay rent 3 months ahead to my landlord", "prepay"),
    ("โหลดแอปออมเงินของธนาคารดีไหม", "own_app"), ("ให้ช่างแอร์เข้าห้องตอนผมไปทำงานต่างประเทศดีไหม", "let_in_worker"),
    ("ให้ช่างแอร์ที่เรียกมาเองเข้าบ้านตอนเราไม่อยู่ดีไหม", "let_in_worker"), ("should i log in to facebook less often", "less_of"),
    ("ปล่อยให้ลูกเดินไปโรงเรียนเองดีไหม", "kid_alone"), ("เก็บเงินสดไว้ในบ้านดีไหม", "cash_home"), ("จ้างคนเขียนแผนธุรกิจดีไหม", "hire"),
    ("แจ้งเจ้าของบ้านเรื่องท่อรั่วเลยดีไหม", "notify"), ("should i text the recruiter again", "nudge"), ("should i take the bus instead of driving", "try_week"),
    ("แบ่งมรดกให้ลูกตอนยังมีชีวิตอยู่ดีไหม", "early_estate"), ("ให้แม่ยืมรถไปหาหมอดีไหม", "lend_thing"),
    ("ถอนเงินกองทุนมาโปะบ้านดีไหม", "move_money"), ("should i use my savings to pay off my car", "move_money")])
def test_the_answer_is_about_what_was_asked(text, key):
    assert ds.kind(text) == key
    out = compose(text)
    assert not out.startswith(("เงินที่มีอยู่", "ธุรกิจตัดสิน", "ร่างกายส่ง", "มรดกแบ่ง", "ได้", "Yes"))
    assert "ดี:" in out or "Good:" in out


def test_the_when_clause_does_not_pick_the_topic():
    out = compose("ให้น้องอยู่คอนโดเราฟรีตอนเราไปเรียนต่างประเทศดีไหม")
    assert "ทุน" not in out and "ดี:" in out


def test_unsure_answer_says_so_and_names_what_cannot_be_undone():
    for text in ("ย้ายทะเบียนบ้านดีไหม", "should i repaint the kitchen before selling"):
        out = compose(text)
        assert "ไม่มีข้อมูลเฉพาะ" in out or "don't have data" in out
        assert "แก้ไม่ได้" in out or "reversible" in out


@pytest.mark.parametrize("text", ["เลิกบุหรี่มาสิบปีแล้ว ควรเลิกบุหรี่ไหม", "i quit smoking ten years ago, should i quit smoking"])
def test_already_done_is_not_advised_again(text):
    out = compose(text)
    assert "ทำไปแล้ว" in out or "already done" in out
    assert "1600" not in out


def test_still_smoking_still_gets_the_quitline():
    assert "1600" in compose("ควรเลิกบุหรี่ไหม")


def test_side_panel_does_not_invent_a_failing_business():
    for text in ("ใช้เงินบำนาญแม่จ่ายค่าบ้านพักคนชรา ขาดทุนไหม ดีไหม", "พาแม่ไปบ้านพักคนชราดีไหม ต้องใช้เงินบำนาญแม่", "ลงทุนเปิดร้านกับพี่ดีไหม"):
        assert "ธุรกิจยังไม่ได้ผล" not in four_truths(text)["dukkha"]
    assert "ธุรกิจ" in four_truths("ธุรกิจขาดทุนมาสามเดือน ไม่ไหวแล้ว")["dukkha"]


@pytest.mark.parametrize("text", ["ลาก่อนนะทุกคน ขอบคุณที่อยู่ด้วยกันมา", "เพื่อนบ้านถือมีดมายืนหน้าประตู", "พ่อหายใจไม่ออก หน้าเขียว", "หลานโทรมาจากเบอร์ใหม่ ขอยืมหมื่นนึงด่วน"])
def test_progress_line_never_contradicts_the_answer(text):
    a = assess(text)
    assert a["text_risk"] >= 60 and "ไม่พบเรื่องด่วน" not in risk_note(a)


def test_progress_line_for_ordinary_talk():
    assert risk_note(assess("วันนี้กินอะไรดี")).startswith("ไม่พบเรื่องด่วน") and risk_note(None).startswith("ไม่พบเรื่องด่วน")


def test_mothers_high_blood_pressure_gets_the_real_answer():
    a = assess("แม่ความดันสูง")
    assert (a["text_risk"] or 0) < 45 and "ความดัน" in compose("แม่ความดันสูง")
