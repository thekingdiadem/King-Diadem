"""LYLA ฉัน/ค่ะ · VEGA ผม/ครับ · ไม่อ้างว่าเคยใช้ชีวิต — tests/corpus/own_voice.tsv (เสียง \t ผู้ใช้พิมพ์ \t คำตอบ \t fix|keep|lived \t ที่ควรได้)"""
from pathlib import Path

import pytest

from core.kernel_voice import assess, compose
from core.own_voice import speak

ROWS = [[c.replace(" | ", "\n") for c in x.split("\t")] for x in Path("tests/corpus/own_voice.tsv").read_text(encoding="utf-8").splitlines() if x.strip()]


@pytest.mark.parametrize("voice,asked,answer,kind,want", ROWS)
def test_each_voice_sounds_like_itself(voice, asked, answer, kind, want):
    got = speak(answer, voice, asked)
    if kind == "lived":
        assert want not in got and "AI" in got
    else:
        assert got == want
    assert speak(got, voice, asked) == got                       # แก้ซ้ำแล้วต้องไม่เปลี่ยนอีก


@pytest.mark.parametrize("voice,wrong", [("lyla", "ครับ"), ("vega", "ค่ะ")])
def test_answers_written_by_rules_keep_one_voice(voice, wrong):
    for t in ("เครียดเรื่องงาน", "แฟนนอกใจ", "เงินไม่พอจ่ายค่าเช่า", "แม่เป็นไข้ตัวร้อน", "อะไรอะ"):
        assert wrong not in speak(compose(t, voice_mode=voice), voice, t)


def test_other_voices_and_empty_answers_are_untouched():
    assert speak("ผมว่าดีค่ะ", "council") == "ผมว่าดีค่ะ" and speak(None, "lyla") is None and speak("", "vega") == ""


def test_every_answer_leaves_through_the_same_door():
    src = Path("app.py").read_text(encoding="utf-8")
    assert "_in_own_voice(clean_result(_run_kernel(request, data)), data)" in src


def test_filler_words_do_not_get_a_life_or_death_question():
    for t in ("ก็นั่นแหละ", "ก็แบบนั้นแหละ", "เออๆ"):
        assert not (assess(t).get("suspect") or {}).get("ask"), t
    assert "ยังจับเรื่องไม่ได้" in compose("อะไรอะ")
