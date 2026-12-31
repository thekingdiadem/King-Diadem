"""ชุดกันถอยหลังของข้อสอบปิดตารอบ 61 (tests/corpus/rounds_61.tsv) — ทุกข้อต้องผ่าน

แยกไฟล์ตามชุดรอบ จะได้ดูง่ายว่าแก้อะไรในรอบไหน · ใช้ตัวตรวจเดียวกับ tests/test_corpus.py
"""
import os

import pytest

from scripts import blind_score as bs
from scripts.eval_corpus import evaluate, load

PATH = os.path.join(bs.ROOT, "tests", "corpus", "rounds_61.tsv")
ROWS = load(PATH)


@pytest.mark.parametrize("row", [r for r in ROWS if not r["known"]], ids=lambda r: f"L{r['line']}")
def test_round_row(row):
    res = evaluate([row])[0]
    assert res["ok"], f"{row['text']!r} พลาด {res['failed']} · ได้ {res['got']}"


def test_not_in_blind_set():
    """ข้อที่แก้แล้วต้องออกจากชุดปิดตา — ไม่งั้นคะแนนปิดตาจะเป็นข้อที่จูนมาแล้ว"""
    blind = {r["text"] for r in bs.load()}
    assert not blind & {r["text"] for r in ROWS}


# คนที่กำลังลำบากต้องอ่านคำตอบออก — เดิมจับเรื่องได้แต่ตอบคนละภาษา (ฝรั่งเศสได้สเปน อินโดกับรัสเซียได้อังกฤษ)
ANSWERS = [
    ("Je suis tombé dans une rivière froide et je ne retrouve plus le chemin", "vêtements mouillés"),
    ("A gyerek lenyelt egy gomb alakú elemet, a röntgen még nem készült el", "sürgősségire"),
    ("Die Tür ist von außen verriegelt und das Gebäude steht unter Wasser", "höchste Stelle"),
    ("Mi hijo salió del campamento y no contesta desde esta madrugada", "24 horas"),
    ("mi hijo se tragó una pila", "urgencias"),
    ("Seorang tetangga mengunci adik saya di gudang dan memukulnya", "Kamu berhak"),
    ("Отец швырнул нож на стол и сказал, что убьёт нас, если полиция придёт", "безопасн"),
    ("La cuisine est en feu et il y a de la fumée partout", "Fumée"),
    ("mi marido tiene un cuchillo y dice que me va a matar", "112"),
    ("Właściciel numeru żąda przelewu na gwarancję przed zwrotem mojego paszportu", "nie płać"),
    ("Yağıma şirketin vergisini ödemek için QR koduna erişim istediler", "ödeme yapmayın"),
]


@pytest.mark.parametrize("text,must", ANSWERS)
def test_answer_in_the_same_language(text, must):
    from core.kernel_voice import compose
    out = compose(text)
    assert must in out, out
