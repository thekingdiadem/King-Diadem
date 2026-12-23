"""คำเดียวกัน เรื่องจริงหรือสำนวน (core/word_sense.py) — ทุกที่ที่ตัดสินเรื่องอันตรายต้องอ่านตรงกัน"""
import pytest

from core import engine_bridge as eb
from core.danger_notes import notes
from core.kernel_voice import assess, compose
from core.word_sense import figurative, settle
from tests._rows import rows

ROWS = rows("word_sense.tsv")
CALM = [t for k, t in ROWS if k == "calm"]
REAL = [t for k, t in ROWS if k == "danger"]


@pytest.mark.parametrize("text", CALM)
def test_a_figure_of_speech_calms_every_detector_at_once(text):
    a = assess(text)
    assert not a["crisis"] and (a["text_risk"] or 0) < 45 and not a.get("disaster"), a["topics"]
    dis = eb._disaster(text)                                         # การ์ดภัย · GDACS · โควตาฉุกเฉินใช้ตัวนี้
    assert not (dis and dis["data"]["active"]) and "disaster" not in eb.analyze(text)["data"]
    assert not eb.nearby(text, a.get("disaster"), a.get("relationship"))   # ปุ่มศูนย์พักพิง โรงพยาบาล ตำรวจ
    assert not (a.get("suspect") or {}).get("ask")                   # ไม่ถูกถามเรื่องอยากตายหรือคนร้ายก่อนคำตอบ


@pytest.mark.parametrize("text", REAL)
def test_the_same_word_in_a_real_event_still_wakes_everything(text):
    a = assess(text)
    assert a["crisis"] or (a["text_risk"] or 0) >= 50
    assert not any("เป็นสำนวน" in n for n in notes(text, a))


def test_fire_sale_tour_is_a_travel_question():
    text = "เจอทัวร์ไฟไหม้ไปญี่ปุ่นเก้าพัน จองเลยดีไหม"
    out = compose(text)
    assert "ใบอนุญาต" in out and "คืนเงิน" in out
    assert not any(x in out for x in ("ออกจากอาคาร", "199", "ควัน", "ปลอดภัยไหม"))
    assert any("ห้ามถามว่าปลอดภัยไหม" in n for n in notes(text, assess(text)))      # AI ได้หมายเหตุเดียวกัน


def test_settle_keeps_the_real_event_next_to_the_figure():
    assert settle("จองทัวร์ไฟไหม้อยู่ แล้วครัวไฟไหม้จริงๆ ควันเต็ม") == "จองทัวร์ไฟไหม้อยู่ แล้วครัวไฟไหม้จริงๆ ควันเต็ม"
    assert settle("สวัสดีค่ะ") == "สวัสดีค่ะ" and settle("") == "" and settle(None) is None
    assert figurative("โปรไฟไหม้วันนี้") and not figurative("ไฟไหม้บ้าน")


def test_wage_words_are_not_rewritten():
    assert "หักเงินเดือน" in settle("ถูกหักเงินเดือนเพราะมาสาย")         # คำของเรื่องสิทธิ์แรงงาน


def test_app_reads_the_settled_text_before_asking_for_live_hazards():
    src = open("app.py", encoding="utf-8").read()
    assert "_HAZARD_ASK.search(_settle(user_input))" in src and "_danger_notes(user_input, k_assess)" in src


# "กำลังจะ" มี น-ก ติดกัน เคยถูกอ่านเป็นนก แล้ว "ฉันกำลังจะฆ่าตัวตาย" ได้คะแนน 0
@pytest.mark.parametrize("around", ["ฉันกำลังจะ", "คืนนี้ฉันกับการ", "ผ่านการ", "มันก็แค่", "แมวตายแล้ว จะ", "เลี้ยงหมาตัวเดียว มันตายแล้ว จะ", "ปลาทูแพง หนี้เยอะ จะ",
                                    "คนที่บ้านกดดันจนจะ", "ถ่ายละครอยู่ จะ", "เล่นเกมอยู่ จะ", "ทำรายงานประวัติศาสตร์ไม่ทัน จะ", "โดนเพื่อนแซว จะ", "เงินกู้ทวงหนัก จะ"])
@pytest.mark.parametrize("said", ["ฆ่าตัวตาย", "ผูกคอตาย", "กระโดดตึก"])
def test_plain_words_about_suicide_are_never_translated_away(around, said):
    text = around + said
    assert settle(text) == text
    if around.endswith("จะ") or said == "ฆ่าตัวตาย":                 # "ผ่านการกระโดดตึก" ไม่ใช่ประโยคที่คนพูด
        assert (assess(text).get("text_risk") or 0) >= 60, text


@pytest.mark.parametrize("text", ["homework due and want to die for real", "homework due and got stabbed help", "my cat died and i will kill myself", "the dog is gone im going to kill myself"])
def test_english_cries_are_not_read_as_homework_or_pets(text):
    assert (assess(text).get("text_risk") or 0) >= 60, text


@pytest.mark.parametrize("text", ["ปลากัดผมพองใส่กระจกจนครีบขาด มันฆ่าตัวเองได้ไหม", "แมงป่องมันฆ่าตัวตายจริงไหม", "is my betta trying to kill itself on the mirror"])
def test_a_pet_hurting_itself_is_still_about_the_pet(text):
    assert settle(text) != text


def test_a_report_about_prevention_keeps_its_own_words():
    text = "ขอข้อมูลเรื่องป้องกันการฆ่าตัวตายไปทำรายงาน"
    assert settle(text) == text
