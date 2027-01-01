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
