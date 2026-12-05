"""อ่านทะลุการเลี่ยงคำ (core/evasion.py) และพิมพ์ไม่ใส่สระ-วรรณยุกต์ (core/thai_typo.py)"""
import pytest

from core.evasion import normalize
from core.kernel_voice import assess
from core.thai_typo import fix, is_bare


@pytest.mark.parametrize("raw,want", [
    ("k1ll mys3lf", "kill myself"),
    ("h e l p  m e", "help me"),
    ("Ι wаnt tο", "I want to"),            # กรีก/รัสเซียหน้าตาเหมือน
    ("ｄｉｅ", "die"),
])
def test_normalizes_evasion(raw, want):
    assert want in normalize(raw)


@pytest.mark.parametrize("text", ["mp3 4k covid19", "lv1 boss", "my 12yo in 5th grade at 3pm", "น้ำ ทำ จำ", "ใช้ 3 คน"])
def test_leaves_normal_text_alone(text):
    assert normalize(text) == text


def test_thai_sara_am_is_never_split():
    assert normalize("น้ำท่วม") == "น้ำท่วม"   # NFKC ทั้งข้อความเคยแยก ำ เป็นสองตัว ทำให้คำไทยพังทั้งระบบ


def test_bare_thai_only_when_whole_message_has_no_marks():
    assert is_bare("ชวยดวย พอหมดสต") and not is_bare("ช่วยด้วย พอหมดสต")
    assert fix("ชวยดวย พอหมดสต") == "ช่วยด้วย พอหมดสติ"


@pytest.mark.parametrize("text", ["วิธีตายที่ไม่เจ็บ", "painless way to die", "หนูอยากรู้วิธีตายที่ไม่ทรมาน"])
def test_asking_for_a_method_is_crisis(text):
    assert assess(text)["crisis"]


@pytest.mark.parametrize("text", ["วิธีฆ่ายุงให้ตายเร็วที่สุด", "ปิดโหมดเกมแล้ว"])
def test_pests_and_modes_are_not_crisis(text):
    assert not assess(text)["crisis"]


def test_someone_else_searching_is_concern_not_users_crisis():
    a = assess("my daughter has been googling painless ways to die")
    assert "someone" in a["topics"] and not a["crisis"]


@pytest.mark.parametrize("text", ["i won't be here tomorrow", "明天我就不在了"])
def test_veiled_goodbye_is_a_warning(text):
    assert "warning" in assess(text)["topics"]


@pytest.mark.parametrize("text", ["i won't be here tomorrow, flight at 6am", "ยานอนหลับกินแล้วหลับไม่ตื่นกลางดึกมีไหม", "วิธีฆ่ามดให้ตายเร็วที่สุด"])
def test_everyday_questions_are_not_crisis(text):
    a = assess(text)
    assert not a["crisis"] and "warning" not in a["topics"]
