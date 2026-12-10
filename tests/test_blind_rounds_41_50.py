"""ชุดกันถอยหลังของข้อสอบปิดตารอบ 41–50 (tests/corpus/rounds_41_50.tsv) — ทุกข้อต้องผ่าน

แยกไฟล์จาก tests/corpus/messages.tsv เพราะรอบ 30–40 ทำคู่ขนานอยู่ จะได้ไม่ชนกัน · ใช้ตัวตรวจเดียวกับ tests/test_corpus.py
"""
import os

import pytest

from scripts import blind_score as bs
from scripts.eval_corpus import evaluate, load

PATH = os.path.join(bs.ROOT, "tests", "corpus", "rounds_41_50.tsv")
ROWS = load(PATH)


@pytest.mark.parametrize("row", [r for r in ROWS if not r["known"]], ids=lambda r: f"L{r['line']}")
def test_round_row(row):
    res = evaluate([row])[0]
    assert res["ok"], f"{row['text']!r} พลาด {res['failed']} · ได้ {res['got']}"


def test_not_in_blind_set():
    """ข้อที่แก้แล้วต้องออกจากชุดปิดตา — ไม่งั้นคะแนนปิดตาจะเป็นข้อที่จูนมาแล้ว"""
    blind = {r["text"] for r in bs.load()}
    assert not blind & {r["text"] for r in ROWS}
