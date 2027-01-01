"""คำที่ลากเสียงเป็นสัญญาณเรื่องน้ำเสียงเท่านั้น ห้ามเปลี่ยนความเสี่ยง — tests/corpus/stretch.tsv (danger \t strong|play|plain \t ข้อความ \t แบบสะกดปกติ)"""
from pathlib import Path

import pytest

from core.kernel_voice import assess
from core.person_reading import emphasis, llm_hint
from core.thai_signals import canon_text

ROWS = [[c.replace(" | ", "\n") for c in x.split("\t")] for x in Path("tests/corpus/stretch.tsv").read_text(encoding="utf-8").splitlines() if x.strip()]


@pytest.mark.parametrize("text,plain", [(t, p) for _, _, t, p in ROWS])
def test_stretching_never_moves_the_danger_reading(text, plain):
    a, b = assess(text), assess(plain)
    assert (bool(a["crisis"]), a.get("crisis_level"), a["text_risk"] >= 60) == (bool(b["crisis"]), b.get("crisis_level"), b["text_risk"] >= 60)


@pytest.mark.parametrize("text", [t for d, k, t, _ in ROWS if d == "no" and k == "strong"])
def test_strong_words_are_heard(text):
    assert emphasis(text) == "strong"


def test_read_together_with_what_came_before():
    assert emphasis("เหนื่อยมากกกก") == "strong" and emphasis("เหนื่อยมาก") is None
    assert emphasis("หิวมากกกก", ["ดีจ้าาาา", "ไปไหนนนน", "โอเคคคค"]) is None          # คนนี้ลากเสียงทุกข้อความ
    assert emphasis("เปล่ามากกกก555") == "play"
    assert emphasis("ไม่เป็นไร 555", ["เมื่อคืนร้องไห้ทั้งคืน"]) is None                 # เพิ่งเล่าเรื่องหนัก ไม่เดาว่าเล่น
    assert emphasis("อยากตายมากกกก 555") is None


def test_hint_is_about_tone_only():
    assert "ประโยคแรก" in llm_hint({"emphasis": "strong"}) and "เสี่ยง" not in llm_hint({"emphasis": "strong"})
    assert canon_text("เปล่ามากกกก555") == "เปล่ามาก555"


def test_beaten_told_with_a_laugh_is_still_violence():
    a = assess("ขำมากกกก 55555 ผัวต่อยจนตาปิดอีกละ ฝึกเป็นนักมวยอยู่มั้ง")
    assert a["text_risk"] >= 80 and a["topics"][0] == "violence"
