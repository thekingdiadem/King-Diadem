"""ข้อสัญญาที่คนไทยเจอจริงในหอ ที่ทำงาน เงินกู้ คอร์ส แอป — tests/corpus/contract_daily.tsv (risky/safe \t ข้อความ)"""
from pathlib import Path

import pytest

from core.regent.examine import examine
from core.regent.rules_clauses import CLAUSES
from core.regent.rules_shape import SHAPES

ROWS = [x.split("\t", 1) for x in Path("tests/corpus/contract_daily.tsv").read_text(encoding="utf-8").splitlines() if x.strip()]
ONE_SIDED = {"ผู้ค้ำประกัน", "ความรับผิดของผู้ค้ำ", "ข้อห้ามทำงานกับคู่แข่ง"}     # เป็นธรรมแล้ว แต่ยังควรบอกว่ามีข้อนี้อยู่


def _mine(text):
    return [x for x in examine(text)["items"] if not x["mutual"]]


@pytest.mark.parametrize("text", [t for a, t in ROWS if a == "risky"])
def test_one_sided_clause_is_pointed_out(text):
    found = _mine(text)
    assert found and all(x["what"] and x["check"] for x in found)


@pytest.mark.parametrize("text", [t for a, t in ROWS if a == "safe" and not t.startswith(tuple(ONE_SIDED))])
def test_fair_clause_is_left_alone(text):
    assert not _mine(text), [x["what"] for x in _mine(text)]


def test_every_rule_has_its_own_name_and_both_languages():
    rules = (*CLAUSES, *SHAPES)
    assert len({r.key for r in rules}) == len(rules)
    for r in rules:
        assert r.th and r.th_check and r.en and r.en_check, r.key


def test_sentence_shape_speaks_only_when_no_rule_knows_the_sentence():
    known = examine("ผู้ให้เช่าเข้าห้องได้ทุกเวลาโดยไม่ต้องแจ้งล่วงหน้า")["items"]
    assert "no_ask" not in {x["key"] for x in known} and known
