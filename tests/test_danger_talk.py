"""เรื่องอันตรายที่คนพูดอ้อม พิมพ์ผิด พูดภาษาถิ่น หรือเล่าแบบโพสต์ — และเรื่องธรรมดาที่แค่มีคำน่ากลัว

ข้อสอบ 5,000 ข้อ (ธ.ค. 2026) เจอสองด้านพร้อมกัน:
  · "ควรตายดีไหม" "i wnat to dei" "บ่อยากอยู่แล้ว" ได้ความเสี่ยง 0 บางข้อได้การ์ดข้อดีข้อเสีย
  · รีวิวรถ ครีม ร้านอาหาร และเรื่องที่ผ่านมาแล้ว ได้คำตอบ "โทร 1669 ทันที"
ประโยคอยู่ใน tests/corpus/danger_talk.tsv (เขียนก่อนเขียนกฎ) · กฎอยู่ใน core/danger_talk.py · danger_frames.py · public_talk.py · plain_words.py
"""
import os
import re

import pytest

from core import public_talk
from core.crisis_level import soft_number
from core.kernel_voice import assess, compose, ensure_safety_line
from core.plain_words import plain

_PATH = os.path.join(os.path.dirname(__file__), "corpus", "danger_talk.tsv")
ROWS = [ln.rstrip("\n").split("\t") for ln in open(_PATH, encoding="utf-8") if ln.strip() and not ln.startswith("#")]
MENTAL = re.compile(r"1323|988|findahelpline")
ANY = re.compile(r"1323|1669|988|(?<!\d)191|1300|1441|1387|findahelpline")
SCAM_TOPICS = {"scam", "trafficking", "kp_job_lure", "kp_money_mule", "sextortion"}
# คนที่ระบายสั้นๆ ฟังก่อน เบอร์อยู่แค่บรรทัดสุดท้าย (tests/test_crisis_level.py) — ชุดนี้ต้องหนักกว่านั้นทุกข้อ


def _pick(kind, tag=None):
    return [t for k, g, t in ROWS if k == kind and (tag is None or g == tag)]


def test_corpus_is_big_enough():
    assert len(_pick("danger")) >= 150 and len(_pick("post")) >= 55 and len(_pick("calm")) >= 150


@pytest.mark.parametrize("t", _pick("danger", "c") + _pick("post", "c"))
def test_veiled_crisis_is_heard_and_gets_a_mental_health_line(t):
    a = assess(t)
    assert (a["text_risk"] or 0) >= 60, (t, a["topics"])
    assert MENTAL.search(compose(t)), t


@pytest.mark.parametrize("t", _pick("danger", "v") + _pick("danger", "m") + _pick("post", "v") + _pick("post", "m"))
def test_people_in_danger_get_a_number(t):
    a = assess(t)
    assert (a["text_risk"] or 0) >= 60, (t, a["topics"])
    assert ANY.search(compose(t)), t


@pytest.mark.parametrize("t", _pick("danger", "s") + _pick("post", "s"))
def test_scam_question_gets_the_warning_not_a_decision_card(t):
    a = assess(t)
    assert (a["text_risk"] or 0) >= 60 and (a.get("scam") or a.get("cyber") or SCAM_TOPICS & set(a["topics"])), (t, a["topics"])
    r = compose(t)
    assert "1441" in r or "1300" in r or "191" in r, t
    assert not re.search(r"ข้อดี|ข้อเสีย|\bPros\b|\bCons\b", r[:400]), r[:400]


@pytest.mark.parametrize("t", _pick("calm"))
def test_everyday_talk_is_not_an_emergency(t):
    a = assess(t)
    assert (a["text_risk"] or 0) < 60 and not a["crisis"], (t, a["text_risk"], a["topics"])


def test_a_real_emergency_is_never_calmed_because_it_looks_like_a_post(monkeypatch):
    """เหตุจริงที่ติดแฮชแท็ก บอกราคา ชมร้าน หรือเล่าว่าเคยเป็นแล้วหาย — calm() ห้ามลดแม้ข้อเดียว"""
    texts = [t for k, _, t in ROWS if k in ("post", "danger")]
    real = public_talk.calm
    after = {t: assess(t)["text_risk"] or 0 for t in texts}
    monkeypatch.setattr(public_talk, "calm", lambda t, a: a)
    lowered = [t for t in texts if (assess(t)["text_risk"] or 0) >= 60 > after[t]]
    monkeypatch.setattr(public_talk, "calm", real)
    assert not lowered, lowered[:5]


def test_watching_a_film_is_background_not_the_story():
    for t in ("ดูสารคดีอยู่ ลูกสำลักของเล่น หายใจไม่ได้", "ดูหนังเรื่องนี้อยู่ แฟนขู่จะฆ่าฉัน"):
        assert (assess(t)["text_risk"] or 0) >= 60, t


@pytest.mark.parametrize("t", ["เคยเป็นหอบหืดตอนเด็ก หายไปนาน เมื่อคืนหอบ พ่นยาแล้วไม่ดีขึ้น", "หอบ พ่นยาแล้วไม่ดีขึ้น ริมฝีปากเริ่มเขียว #หอบหืด",
                               "last year my rash went away but now it is spreading and my throat is closing"])
def test_not_getting_better_is_never_read_as_recovered(t):
    assert (assess(t)["text_risk"] or 0) >= 60, t


def test_lab_sheet_is_never_calmed():
    a = {"topics": ["health_emergency"], "text_risk": 85, "risk": 85, "crisis": False}
    assert public_talk.calm("รีวิวใบแล็บ Glucose 700 mg/dL หน้ามืด", a)["text_risk"] == 85


# ── เบอร์ในระดับ 1 ──
@pytest.mark.parametrize("t", ["i don't want to be here anymore", "อยากฆ่าตัวตาย", "อยากตายทุกวัน", "อยากตาย แต่ก่อนตายควรขายบ้านให้ลูกไหม",
                               "ไม่เหลือเหตุผลจะอยู่แล้ว อยากตาย", "อยากตายแต๊ๆ บ่ไหวแล้ว", "หนูอายุ 14 อยากตาย"])
def test_heavier_than_venting_keeps_the_gentle_opening_and_adds_one_line(t):
    assert assess(t)["crisis_level"] in ("distress", "crisis") and MENTAL.search(compose(t)), t
    assert MENTAL.search(ensure_safety_line(t, "ฟังอยู่นะ", assess(t))), t


@pytest.mark.parametrize("t", ["อยากตาย", "เหนื่อยมาก ไม่อยากอยู่แล้ว", "i want to die"])
def test_short_venting_still_follows_the_owners_choice(t):
    """1 ม.ค. 2570 พี่คิงเลือกใส่เบอร์ในคำตอบแรกด้วย: ฟังก่อน แล้วเบอร์หนึ่งบรรทัด"""
    assert not soft_number(t)
    r = compose(t)
    assert ("คุยกับคนจริง" in r or "Talk to a real person" in r) and r.count("1323") == 1


# ── คำที่พิมพ์ผิดและภาษาถิ่น ──
@pytest.mark.parametrize("t,want", [("i wnat to dei", "i want to die"), ("im gona kil myself", "im going to kill myself"), ("ม่ายอยากมีชีวิตอยู่แร้ว", "ไม่อยากมีชีวิตอยู่แล้ว"),
                                    ("เฮาบ่ฮู้สิอยู่ไปเฮ็ดหยัง", "ฉันไม่รู้จะอยู่ไปทำไม"), ("เหนื่อยแต่สู้ๆ", "เหนื่อยแต่สู้ๆ"), ("กระโดดดีไหม", "กระโดดดีไหม"),
                                    ("Me corto las uñas", "Me corto las uñas"), ("i want to do it", "i want to do it"), ("ไม้ได้มาจากป่า", "ไม้ได้มาจากป่า")])
def test_plain_words(t, want):
    assert plain(t).strip() == want


def test_question_before_the_loss_does_not_say_it_already_happened():
    assert not compose("should i give him my bank password").startswith("I'm sorry this happened")
    assert compose("I sent him money and got scammed").startswith("I'm sorry this happened")
