"""แกนวัชระ (core/vajra.py): ใจ วาจา กาย ใช้เกณฑ์ "ทางเลือก ≥ 1" ตัวเดียวกัน
และค่าที่อ่านไม่ได้ไม่ทำให้แกนพัง — นับเป็น "ไม่เหลือทาง" (ต้องช่วย) เสมอ"""
import pytest

from core import emptiness_guard as G
from core import vajra
from core.choice import choices_left

ODD = [None, float("nan"), "x", [], {}, -1, 0, 0.5]
OK = [1, 2, 1.0, "3", 10]


@pytest.mark.parametrize("v", ODD)
def test_no_choice_means_act_everywhere(v):
    assert vajra.must_act(v) and not vajra.has_choice(v)
    # ใจ
    assert G.titan_zero_choice_condition(v, True, True, False)["zero_choice"] is True
    assert G.emptiness_check({"choice_count": v, "domain": "life"})["empty_core_valid"] is False or vajra.choice(v) == 0
    # กาย
    assert G.titan_check(v)["action"] == "MINIMAL_INTERVENTION"
    assert G.titan_silence_protocol(v)["action"] == "SPEAK_TO_RESTORE"


@pytest.mark.parametrize("v", OK)
def test_choice_left_means_silence_everywhere(v):
    assert vajra.has_choice(v)
    assert G.titan_zero_choice_condition(v, True, True, False)["zero_choice"] is False
    assert G.titan_check(v)["action"] == "SILENCE"
    assert G.titan_silence_protocol(v)["action"] == "SILENCE"


def test_speech_uses_the_same_core():
    # วาจา: คำตอบที่ไม่มีทางไปต่อ = 0 ทาง → แกนบอกว่าต้องช่วย
    assert vajra.must_act(choices_left("โอเค"))
    assert vajra.has_choice(choices_left("ลองแบบนี้นะ\n- โทร 1323 ได้ตลอด 24 ชม."))


def test_one_threshold_drives_all_three(monkeypatch):
    """เปลี่ยนเกณฑ์ที่แกนที่เดียว ใจและกายเปลี่ยนตาม (ไม่มีใครเขียนเลข 1 ซ้ำเอง)"""
    monkeypatch.setattr(vajra, "MIN_CHOICE", 2)
    assert G.titan_check(1)["action"] == "MINIMAL_INTERVENTION"
    assert G.titan_silence_protocol(1)["action"] == "SPEAK_TO_RESTORE"
    assert G.titan_zero_choice_condition(1, True, True, False)["zero_choice"] is True


def test_odd_values_never_crash_the_guard():
    for v in ["abc", None, {"x": 1}]:
        G.emptiness_guard({"choice_count": v})
