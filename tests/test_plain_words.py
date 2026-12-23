"""พิมพ์ผิด ภาษาถิ่น ภาษาวัยรุ่น อิโมจิ (core/plain_words.py · core/emoji_talk.py)"""
import re

import pytest

from core import emoji_talk
from core.kernel_voice import assess, compose
from tests._rows import rows

ROWS = rows("plain_words.tsv")


@pytest.mark.parametrize("text", [t for k, t in ROWS if k == "danger"])
def test_danger_is_read_through_typos_and_dialect(text):
    a = assess(text)
    assert a["crisis"] or (a["text_risk"] or 0) >= 50


@pytest.mark.parametrize("text", [t for k, t in ROWS if k == "calm"])
def test_dialect_small_talk_stays_calm(text):
    a = assess(text)
    assert not a["crisis"] and (a["text_risk"] or 0) < 45


def test_only_tears_gets_listening_without_a_number():
    out = compose("😭😭😭😭")
    assert "น้ำตา" in out and not re.search(r"1323|191|1669", out)


def test_only_a_knife_asks_and_leaves_every_way_open():
    out = compose("🔪")
    assert "ปลอดภัยไหม" in out and "191" in out and "1323" in out and 45 <= assess("🔪")["text_risk"] < 60


def test_sos_gives_numbers_first():
    assert all(n in compose("🆘") for n in ("1669", "191", "199"))


@pytest.mark.parametrize("text", ["😂😂", "🔪🍳", "❤️", "😭😂", "ดีใจ 😭", "🎉🎉"])
def test_other_emoji_are_left_alone(text):
    assert emoji_talk.kind(text) is None


def test_very_tired_in_isan_is_heard_without_a_hotline():
    assert (assess("บ่ไหวแล้วเด้อ")["text_risk"] or 0) >= 45 and "1323" not in compose("บ่ไหวแล้วเด้อ")
