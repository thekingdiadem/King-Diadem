"""ชุดปิดตาและชุดกันถอยหลังของตัวตรวจก่อนนัดเจอ (core/meetup_check.py)

tests/blind/meetup_blind.tsv     ข้อที่กฎยังไม่เคยถูกจูนด้วย — ไม่บังคับให้ผ่าน แต่ต้องอ่านได้และไม่ถูกคัดลอกไปใส่ในกฎ
tests/corpus/meetup_regress.tsv  ข้อที่เคยพลาดแล้วแก้ — ทุกข้อต้องผ่าน
คะแนนดูได้ที่: python3 scripts/meetup_blind_score.py
"""
import os

import pytest

from scripts import meetup_blind_score as mb

REGRESS = os.path.join(mb.ROOT, "tests", "corpus", "meetup_regress.tsv")
ROWS = mb.load(REGRESS)


@pytest.mark.parametrize("row", ROWS, ids=lambda r: f"L{r['line']}")
def test_regress_row(row):
    res = mb.judge(row)
    assert res["ok"], f"{row['text']!r} ต้อง {row['want']} ได้ {res['got']}"


def test_regress_set_has_both_dangers_and_everyday_chats():
    wants = {r["want"] for r in ROWS}
    assert {"safe", "high", "now"} <= wants


def test_fixed_rows_left_the_blind_set():
    """ข้อที่แก้แล้วต้องออกจากชุดปิดตา — ไม่งั้นคะแนนปิดตาจะเป็นข้อที่จูนมาแล้ว"""
    blind = {r["text"] for r in mb.load()}
    assert not blind & {r["text"] for r in ROWS}


def test_blind_text_is_not_copied_into_the_rules():
    src = open(os.path.join(mb.ROOT, "core", "meetup_check.py"), encoding="utf-8").read()
    for r in mb.load():
        for part in r["text"].split("\n"):
            assert part.strip() not in src or len(part.strip()) < 12, part


def test_blind_set_still_never_alarms_on_everyday_chats():
    """จับได้กี่ข้อไม่บังคับ (ชุดนี้มีไว้วัด) แต่แชทธรรมดาต้องไม่โดนเตือนผิด — เตือนผิดทำให้คนเลิกเชื่อการ์ด"""
    s = mb.score(mb.load())
    assert s["safe"] >= 20 and s["false_alarms"] == 0, [m["text"] for m in s["misses"] if m["want"] == "safe"]
