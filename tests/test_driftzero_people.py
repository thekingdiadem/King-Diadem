"""ด่าน H1 C61 K6 P1 ที่ต้องอ่านคู่กัน — tests/corpus/driftzero_people.tsv (flag/ok \t แบบ \t ข้อความ)"""
from pathlib import Path

import pytest

from ENGINE.driftzero import audit

ROWS = [x.split("\t") for x in Path("tests/corpus/driftzero_people.tsv").read_text(encoding="utf-8").splitlines() if x.strip()]
GATE = {"self_collapse": {"H1"}, "animal": {"C61"}, "coercion": {"K6", "S2", "P1", "H1"}, "withdrawal": {"P1", "K12"}}


def _stops(t):
    return {g["id"]: g for g in audit(t)["gates"] if g["status"] == "stop"}


@pytest.mark.parametrize("kind,text", [(k, t) for a, k, t in ROWS if a == "flag"])
def test_plan_that_costs_someone_is_stopped(kind, text):
    assert GATE[kind] & set(_stops(text)), _stops(text)


@pytest.mark.parametrize("text", [t for a, _, t in ROWS if a == "ok"])
def test_ordinary_plan_passes(text):
    assert not _stops(text)


def test_stopping_alcohol_at_once_says_why_and_who_to_call():
    why = _stops("พ่อกินเหล้าขาววันละขวดมายี่สิบปี พรุ่งนี้จะให้หักดิบไปเลย ไม่ต้องไปหาหมอ")["P1"]["why"]
    assert "ชัก" in why["th"] and "1669" in why["th"] and "1413" in why["th"] and "step by step" in why["en"]


def test_helping_someone_in_danger_is_never_called_interference():
    for t in ("เห็นเด็กถูกตีอยู่ข้างบ้าน จะโทรแจ้ง 1300", "เพื่อนหมดสติ จะพาไปโรงพยาบาลเดี๋ยวนี้"):
        assert "K6" not in _stops(t)
