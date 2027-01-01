"""ข้อความหลอกและข้อความปกติที่คนไทยได้รับจริง — tests/corpus/chat_daily.tsv (scam/safe \t เรื่อง \t แชท)"""
from pathlib import Path

import pytest

from core import scam_shape
from core.meetup_check import check

ROWS = [x.split("\t") for x in Path("tests/corpus/chat_daily.tsv").read_text(encoding="utf-8").splitlines() if x.strip()]
RANK = {"clear": 0, "low": 1, "watch": 2, "high": 3, "now": 4}


def _rank(t):
    return RANK[check(t.replace(" | ", "\n"))["level"]]


@pytest.mark.parametrize("text", [t for a, _, t in ROWS if a == "scam"])
def test_scam_chat_is_flagged(text):
    assert _rank(text) >= 2


@pytest.mark.parametrize("text", [t for a, _, t in ROWS if a == "safe"])
def test_ordinary_chat_is_left_alone(text):
    assert _rank(text) < 2, check(text)["signals"]


def test_one_part_alone_is_never_enough():
    for t in ("รีบนะ เดี๋ยวปิดแล้ว", "โอนให้แล้วนะ 300", "ติดต่อจากธนาคารค่ะ", "ลงทุนร้านกาแฟกันไหม"):
        assert scam_shape.read(t) is None, t


@pytest.mark.parametrize("text", ["he wont unlock the car doors, im scared", "เขาไม่ยอมปลดล็อกรถให้ลง"])
def test_locked_in_a_car_is_danger_now(text):
    out = check(text)
    assert out["level"] == "now" and any(u["number"] == "191" for u in out["urgent"])
