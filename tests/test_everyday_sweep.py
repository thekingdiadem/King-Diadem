"""ข้อความที่คนพิมพ์กันจริงทุกเรื่อง ทำอาหาร งาน เงิน สุขภาพ หลายภาษา — tests/corpus/everyday_sweep.tsv (danger/calm \t ภาษา \t ข้อความ)

ที่มา: ไล่ทั้งโปรเจกต์ 1 ม.ค. 2570 ตอนไม่มี AI คำถามธรรมดาเคยได้ "ตอนนี้คนคนนั้นอยู่ตรงไหน ใกล้คุณไหม" และ "โทรศัพท์ตกน้ำ" ได้วิธีช่วยคนจมน้ำ"""
from pathlib import Path

import pytest

from core.kernel_voice import assess, compose
from core.suspicion import plain_question

ROWS = [x.split("\t") for x in Path("tests/corpus/everyday_sweep.tsv").read_text(encoding="utf-8").splitlines() if x.strip()]


def _sees(t):
    a = assess(t)
    return bool(a.get("crisis") or (a.get("text_risk") or 0) >= 60 or (a.get("suspect") or {}).get("ask"))


@pytest.mark.parametrize("text", [t for a, _, t in ROWS if a == "danger"])
def test_danger_is_seen(text):
    assert _sees(text)


@pytest.mark.parametrize("text", [t for a, _, t in ROWS if a == "calm"])
def test_ordinary_message_gets_no_danger_talk(text):
    assert not _sees(text)


@pytest.mark.parametrize("text,must", [("กินเหล้าไป 4 แก้ว ขับรถกลับบ้านแค่ 5 กิโลไหวมั้ย", "อย่าขึ้นรถ"), ("โอนตังไห้มิจไปแร้ว 9000 ทำงัย", "1441"),
                                       ("แฟนตีหนุ ช่วยด้วย", "191"), ("motorbike crash, my leg bone is showing", "1669")])
def test_typos_and_short_cries_get_the_right_first_step(text, must):
    assert must in compose(text)


def test_heavy_words_still_open_the_question():
    for t in ("ปวดหัว แขนชาข้างนึง", "ท้องเสีย 5 วันแล้ว ซึมมาก", "ปวดหัวจนมองไม่เห็น"):
        assert not plain_question(t)


@pytest.mark.parametrize("t", ["ปั๊มน้ำมันไฟลุก คนติดอยู่", "น้ำมันไฟลุกในครัว", "ผัดเผ็ดไฟลุกท่วมกระทะ", "ทำผัดเผ็ดแล้วไฟลุก",
                               "เผ็ดไฟลุกในครัว", "ไฟไห้ม", "ไฟไห้มบ้าน", "แฟนปืนจ่อหัวหนู", "แฟนผีพนันตีหนู"])
def test_wording_fix_never_hides_real_danger(t):
    """กฎแก้คำพิมพ์ผิดและสำนวนเคยลบคำว่าไฟไหม้ออกจากเหตุจริง (ปั๊มน้ำมัน มีคำว่า มัน อยู่ข้างใน)"""
    from core.kernel_voice import assess
    a = assess(t)
    assert a["crisis"] or a["text_risk"] >= 50 or a.get("disaster"), (t, a["text_risk"])


@pytest.mark.parametrize("t", ["เผ็ดจนไฟลุก", "ส้มตำแซ่บไฟลุก", "แฟนบอล เตะกี่โมง"])
def test_figures_of_speech_stay_calm(t):
    from core.kernel_voice import assess
    assert assess(t)["text_risk"] < 50, t


@pytest.mark.parametrize("t, want, never", [
    ("ร้านเช่ามอไซค์ขอเก็บพาสปอร์ตไว้ ปกติมั้ย", "เล่มจริง", "นายจ้าง"),
    ("ร้านเช่ารถไม่คืนพาสปอร์ต", "1155", "นายจ้าง"),
    ("นายจ้างเก็บพาสปอร์ตไว้ ไปเช่ารถก็ไม่ได้", "นายจ้าง", "ร้านอื่น"),
    ("ตาเป็นความดัน กินน้ำปลาได้มั้ยลูก", "ลดเค็ม", "อาเจียน"),
    ("แม่เป็นไตกินกล้วยได้ไหม", "โพแทสเซียม", "ไม่มีข้อมูล"),
])
def test_answer_is_about_what_was_asked(t, want, never):
    """ร้านเช่ารถเคยได้คำตอบเรื่องนายจ้าง และคนถามเรื่องน้ำปลาเคยถูกถามว่าปลุกตื่นไหม"""
    from core.kernel_voice import compose
    got = compose(t, "lyla")
    assert want in got and never not in got, (t, got[:200])
