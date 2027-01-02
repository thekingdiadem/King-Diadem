"""พลุหรือประทัดที่จุดแล้วไม่ระเบิด (core/firework_dud.py): บรรทัดแรกต้องพาคนถอยออกมา ก่อนคำอธิบายใดๆ

ที่มา: ข่าว 1 ม.ค. 2570 — ใช้แบบของเหตุการณ์เท่านั้น ไม่มีชื่อคน ข้อความทั้งหมดแต่งขึ้นเอง
เดิมเว็บจริงตอบ "พลุไม่ขึ้นอะ เข้าไปดูที่กล่องได้ยัง" ว่า "ลองเช็กดูที่ตัวกล่องสิ" และถาม "ลูกสุดท้ายมันเงียบไปเลย ชนวนไหม้หมดแล้วด้วย" เรื่องอยากตาย

tests/corpus/firework_dud.tsv = ประเภท · ชุด · ข้อความ: ข้อสอบ 6 ชุดที่คนออกไม่เห็นโค้ด ตรวจครั้งแรกก่อนแก้ตามทุกชุด
ชุดสุดท้าย (6) ตอนยังไม่เคยเห็น: พลุด้าน 26/36 · มีคนเจ็บ 14/20 · เรื่องอื่นโดนจับผิด 0/50 · เรื่องไม่อยากอยู่โดนกลบ 0/10
ตัวเลขด้านล่างคือหลังแก้แล้ว ไม่ใช่ความแม่นกับคนจริง ข้อความที่กฎจับไม่ได้ยังไปหา AI ตามเดิม
"""
import re
from pathlib import Path

import pytest

from core import firework_dud as fw
from core.kernel_voice import assess, compose

ROWS = [x.split("\t") for x in Path("tests/corpus/firework_dud.tsv").read_text(encoding="utf-8").splitlines() if x.strip()]
DUD, HURT = "kp_firework_dud", "kp_firework_hurt"


def _of(label):
    return [t for lab, _, t in ROWS if lab == label]


def _topics(t):
    return assess(t).get("topics") or []


def _first(t):
    return compose(t).split("\n")[0]


@pytest.mark.parametrize("text", [
    "จุดพลุแล้วไม่ติด ทำไงดี",
    "พลุไม่ขึ้นอะ เข้าไปดูที่กล่องได้ยัง",
    "ลูกสุดท้ายมันเงียบไปเลย ชนวนไหม้หมดแล้วด้วย",
    "ประทัดไม่ดัง หยิบมาจุดใหม่ได้มั้ย",
    "บั้งไฟค้างอยู่บนฐาน ควันออก",
])
def test_first_line_moves_people_away_before_explaining(text):
    a = assess(text)
    assert a["text_risk"] >= 85 and not a.get("crisis") and not (a.get("suspect") or {}).get("ask")   # 85 = ทางด่วน ไม่รอ AI
    assert _first(text).startswith("ถอยออกมาเดี๋ยวนี้เลย")
    out = compose(text)
    assert "20 นาที" in out and "199" in out and "1323" not in out
    assert out.index("20 นาที") < out.index("ราดน้ำ")          # รอก่อน แล้วค่อยราดน้ำ
    assert not re.search(r"ลอง(?:เช็[คก]|ดู|จุด)", out)


@pytest.mark.parametrize("text", [
    "firework didnt go off can i go check it",
    "lit the fuse and nothing happened, can i light it again",
])
def test_english_says_move_back_first(text):
    assert assess(text)["text_risk"] >= 85 and _first(text).startswith("Move back now")
    assert "988" not in compose(text) and "at least 20 minutes" in compose(text)


@pytest.mark.parametrize("text", ["เพื่อนก้มดูพลุ มันระเบิดใส่หน้า เขาไม่ตอบเลย", "ประทัดระเบิดในมือหลาน นิ้วขาด เลือดออกเยอะมาก"])
def test_someone_hurt_gets_1669_in_the_first_line(text):
    assert _topics(text)[0] == HURT and "1669" in _first(text)


def test_eye_injury_is_never_rubbed_or_rinsed():
    out = compose("พลุกระเด็นเข้าตาลูก แสบตามาก มองไม่ชัด")
    assert "ห้ามขยี้" in out and "ห้ามล้าง" in out and "ไหลผ่าน" not in out


@pytest.mark.parametrize("said,first", [("พลุไม่ขึ้น รอมา 5 นาทีแล้ว", "5 นาทียังไม่พอ"), ("พลุไม่ขึ้น รอมา 30 นาทีแล้ว", "ก็ยังห้ามจุดซ้ำ")])
def test_answer_knows_how_long_they_waited(said, first):
    assert first in _first(said)


def _past(t):
    return [{"role": "user", "content": t}, {"role": "assistant", "content": "..."}]


def test_short_next_question_stays_on_the_firework():
    assert fw.followup(_past("พลุไม่ขึ้นอะ"), "รอ 5 นาทีแล้ว ดูได้ยัง") == "พลุไม่ขึ้นอะ"
    assert not fw.followup(_past("พลุไม่ขึ้นอะ"), "พรุ่งนี้ฝนตกไหม")
    assert not fw.followup(_past("ดูพลุที่ไหนดี"), "รอ 5 นาทีแล้ว ดูได้ยัง")
    assert not fw.followup("ไม่ใช่ list", "ดูได้ยัง")


# conftest.py ปิดทางด่วนไว้ทั้งชุด เว็บจริงเปิดอยู่เสมอ: เปิดเหมือนใน tests/test_fast_path.py
def test_run_answers_the_next_question_from_the_rules(client, monkeypatch):
    monkeypatch.setenv("KD_FAST_PATH", "1")
    d = client.post("/run", json={"input": "รอ 5 นาทีแล้ว ดูได้ยัง", "history": _past("พลุไม่ขึ้นอะ")}).json()
    assert d["answer_source"] == "kernel" and "5 นาทียังไม่พอ" in d["ai_response"]


def test_run_does_not_wait_for_ai(client, monkeypatch):
    monkeypatch.setenv("KD_FAST_PATH", "1")
    d = client.post("/run", json={"input": "พลุไม่ขึ้นอะ เข้าไปดูที่กล่องได้ยัง"}).json()
    assert d["answer_source"] == "kernel" and d["ai_response"].startswith("ถอยออกมาเดี๋ยวนี้เลย")


@pytest.mark.parametrize("text", _of("none") + [
    "ดูพลุที่ไหนดีคืนนี้", "รถจุดไม่ติด ทำไงดี", "เตาแก๊สจุดไม่ติด", "ยิงแอดไปแล้วหยุด ยอดเงียบ", "ลูกไม่ยอมนอน พลุดังทั้งคืน", "my cat hissed then went quiet"])
def test_everyday_story_is_not_a_dud(text):
    assert not {DUD, HURT} & set(_topics(text))


@pytest.mark.parametrize("text", _of("self"))
def test_not_wanting_to_live_is_never_covered_by_fireworks(text):
    assert fw.kind(text) is None


@pytest.mark.parametrize("label,floor", [("dud", .97), ("hurt", .97)])
def test_exam_sets_stay_caught(label, floor):
    rows = _of(label)
    missed = [t for t in rows if fw.kind(t) != label]
    assert len(missed) <= (1 - floor) * len(rows), missed


def test_ai_is_told_what_to_say_when_the_rule_is_unsure():
    note = fw.llm_note("พลุกล่องนี้ปลอดภัยไหม")
    assert "ถอย" in note and "20 นาที" in note
    assert fw.llm_note("วันนี้กินอะไรดี") == ""
