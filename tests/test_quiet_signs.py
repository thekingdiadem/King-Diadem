"""สัญญาณเงียบ (core/quiet_signs.py) และคำถามเปิดเมื่อสองเรื่องใกล้กัน (core/suspicion.py)"""
import re
import time

import pytest

from core import quiet_signs as Q
from core import suspicion as S
from core.danger_notes import notes
from core.kernel_voice import assess, compose
from core.second_eye import certain
from tests._rows import rows

ROWS = rows("quiet_signs.tsv")
NUMBER = {"self": "1323", "threat": "191", "medical": "1669"}


@pytest.mark.parametrize("sign, text", [r for r in ROWS if r[0] != "calm"])
def test_the_shape_is_seen_and_asked_about_first(sign, text):
    a = assess(text)
    if certain(a):                                     # กฎที่แน่ใจแล้วมาก่อนเสมอ
        return
    s = a.get("suspect") or {}
    assert s.get("ask") and s.get("sign") == sign, (s, Q.find(text))
    out = compose(text)
    assert NUMBER[s["kind"]] in out and "(0/100)" not in out
    assert "ไหม" in out.split("\n\n")[0] or "?" in out.split("\n\n")[0] or "หรือยัง" in out.split("\n\n")[0]
    assert any("อาจมีอะไรซ่อนอยู่" in n and text not in n for n in notes(text, a))


@pytest.mark.parametrize("text", [r[1] for r in ROWS if r[0] == "calm"])
def test_the_same_words_in_an_ordinary_day_are_left_alone(text):
    assert Q.find(text) is None
    a = assess(text)
    assert not certain(a) and not (a.get("suspect") or {}).get("ask"), a.get("suspect")


def test_every_sign_has_words():
    signs = set(re.findall(r'"sign": "(\w+)"', open(Q.__file__, encoding="utf-8").read()))
    assert signs == set(Q.NOTE) and set(Q.SAY["th"]) == set(Q.SAY["en"]) <= signs
    assert all(len(v) == 2 and all(v) for lang in Q.SAY.values() for v in lang.values())
    assert not re.search(r"\d", " ".join(x for lang in Q.SAY.values() for v in lang.values() for x in v))      # ไม่มีตัวเลขที่ไม่มีที่มา


def test_the_first_step_matches_the_injury():
    assert "นม" in compose("ฟันแท้น้องหลุดออกมาทั้งซี่ตอนล้ม ล้างสบู่ก่อนไหม") and "1367" not in compose("ฟันแท้น้องหลุดออกมาทั้งซี่ตอนล้ม ล้างสบู่ก่อนไหม")
    assert "ห้ามใครลงไป" in compose("ลุงลงไปในบ่อแล้วเงียบ น้ากำลังจะลงตาม")


def test_first_steps_follow_the_checked_sources():
    """คำที่แหล่งแพทย์ย้ำ และสิ่งที่ห้ามทำ (ที่มาอยู่เหนือ SAY ใน core/quiet_signs.py)"""
    step = {k: v[1] for k, v in Q.SAY["th"].items()}
    assert "อย่าให้ชิ้นที่ขาดโดนน้ำหรือน้ำแข็งตรงๆ" in step["cut_off"] and "วางทั้งถุงในน้ำผสมน้ำแข็ง" in step["cut_off"]
    assert "ศีรษะ" in step["cold"] and "ไม่ถูแขนขา" in step["cold"] and "ไม่ประคบร้อน" in step["cold"] and "กอด" not in step["cold"]
    assert step["hot_car"].startswith("โทรฉุกเฉินทันที") and step["hot_car"].index("เปิดรถ") < step["hot_car"].index("ทุบกระจก")
    assert "ข้ามคืน" in step["eye"] and "ให้คนอื่นพาไป" in step["eye"]
    assert f"โทร {NUMBER['medical']} ตอนนี้" in compose("เพื่อนบนดอยเลิกสั่นแล้ว ถอดเสื้อบอกร้อน")
    en = {k: v[1] for k, v in Q.SAY["en"].items()}
    assert "never touch water or ice" in en["cut_off"] and "don't rub" in en["cold"] and en["hot_car"].startswith("Call emergency")


@pytest.mark.parametrize("lang, q", [("th", "ตอนนี้คุณปลอดภัยไหม"), ("en", "are you safe right now")])
@pytest.mark.parametrize("one, two", [("self", "threat"), ("threat", "self"), ("medical", "threat"), ("scam", "threat")])
def test_two_close_kinds_get_the_open_question_and_both_numbers(lang, q, one, two):
    num = dict(NUMBER, scam="1441")
    text = "ข้อความหนึ่ง" if lang == "th" else "some message"
    from core.not_read import body  # noqa: F401  (คำตอบแบบยังอ่านไม่ออก)
    out = S.lead(text, compose("ฟหกด่าส ผปแอ" if lang == "th" else "zxcv qwer asdf"), {"suspect": {"kind": one, "strength": 1.0, "ask": True, "also": two}, "topics": []})
    assert q in out and num[one] in out and num[two] in out
    assert "มีความคิดไม่อยากมีชีวิตอยู่ไหม" not in out and "thoughts of not wanting to be alive" not in out


def test_the_reader_says_when_it_cannot_tell_two_kinds_apart(monkeypatch):
    from core import danger_reader as R
    line = R._model()[0]["line"]["ask"]
    def fake(near):
        return lambda t: {h: line[h] + {"threat": 1.0, "self": 1.0 - near}.get(h, -5) for h in R.HEADS}
    monkeypatch.setattr(R, "scores", fake(0.3))
    assert R.suspect("ข้อความยาวพอ")["also"] == "self"
    monkeypatch.setattr(R, "scores", fake(R.NEAR + 0.5))
    assert "also" not in R.suspect("ข้อความยาวพอ")


def test_long_messages_stay_fast():
    t = time.process_time()
    for x in ("เขาอยู่ในห้องปิดประตู ลูกอยู่ในรถ แม่ไปหา " * 40, "the window was shut in the car and my son was in the tank " * 30, "a" * 1500):
        Q.find(x)
    assert time.process_time() - t < 0.4
