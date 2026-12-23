"""อันตรายอยู่ตรงไหนเทียบกับผู้ใช้ (core/where_danger.py)"""
import re

import pytest

from core import where_danger as wd
from core.danger_notes import notes
from core.kernel_voice import assess, compose
from tests._rows import rows

ROWS = rows("where_danger.tsv")
GO_OUT = re.compile(r"(?<!อย่า)ออกไปอยู่ในที่ที่มีคน|คืนนี้ คุณนอนที่ไหนได้|get to a place with other people", re.I)


@pytest.mark.parametrize("place,text", ROWS)
def test_place_is_read_from_the_story(place, text):
    assert (wd.read(text) or "-") == place


@pytest.mark.parametrize("place,text", [r for r in ROWS if r[0] != "-"])
def test_steps_follow_the_place(place, text):
    a = assess(text)
    assert (a["text_risk"] or 0) >= 60
    out = compose(text)
    if place in ("door", "vehicle"):
        assert not GO_OUT.search(out), out
        assert re.search(r"อย่าเปิดประตู|อย่าลงไปคุย|don't open the door|don't get out", out, re.I)
    if place != "other":
        assert "191" in out


def test_someone_with_a_knife_outside_the_door():
    out = compose("เพื่อนบ้านถือมีดมายืนหน้าประตู")
    assert out.startswith("อย่าเปิดประตู") and "โทร 191 ตอนนี้" in out and "1300" not in out and "นอนที่ไหน" not in out
    n = " ".join(notes("เพื่อนบ้านถือมีดมายืนหน้าประตู", assess("เพื่อนบ้านถือมีดมายืนหน้าประตู")))
    assert "ผู้ใช้อยู่ข้างใน" in n and "ห้ามบอกให้ออกไปข้างนอก" in n


def test_ai_reply_that_sends_them_out_is_cut():
    text = "เพื่อนบ้านถือมีดมายืนหน้าประตู"
    a = assess(text)
    bad = "ใจเย็นๆ นะ\n\n1) รีบออกไปอยู่กับเพื่อนบ้านคนอื่น\n2) โทร 191"
    out = wd.guard(text, bad, a)
    assert "ออกไปอยู่กับ" not in out and out.startswith("อย่าเปิดประตู") and "2) โทร 191" in out
    good = "อย่าออกไปข้างนอก โทร 191"
    assert wd.guard(text, good, a) == good
    assert wd.guard("วันนี้กินอะไรดี", bad, assess("วันนี้กินอะไรดี")) == bad


def test_every_place_has_both_languages_and_three_steps():
    assert set(wd.STEPS["th"]) == set(wd.STEPS["en"]) == set(wd._WHERE_TH)
    assert all(len(v[1]) == 3 for lang in wd.STEPS.values() for v in lang.values())


@pytest.mark.parametrize("text", [
    "my boss won't let me leave early today", "how do i break in new shoes", "เจอตะขาบในบ้าน ตีตายแล้ว", "เด็กปีนรั้วโรงเรียนออกไปกินขนม",
    "ทุบประตูห้องน้ำเพราะลูกบิดค้าง", "my dad is cutting the grass with a machete", "อยากให้แม่คอยตามแก้ปัญหาให้", "follow me on instagram"])
def test_ordinary_words_are_not_an_attacker(text):
    assert wd.read(text) is None and (assess(text)["text_risk"] or 0) < 45
