"""ใบผลจำลองแบบ รพ.ไทย + คำถามจริง (Medical Specs 4) — ต้องอ่านถูกค่า ถูกระดับ และไม่หลงไปคำตอบทั่วไป"""
import pytest

import core.kernel_voice as kv
from core import lab_values as lab
from tests._thai_lab_cases import QUESTIONS, SHEETS
from core.not_read import OPENERS          # noqa: E402 — คำตอบกลางแบบใหม่ก็นับว่ายังไม่ได้ตอบ


def got(q):
    return {x[0]: x for x in lab.read(q)}


EXPECT = [   # (ใบที่, ค่าที่ต้องอ่านได้, ค่าที่ต้องไม่มี)
    (1, {"hba1c": 7.8, "glucose": 148, "ldl": 112, "tg": 435, "egfr": 51.24, "uacr": 310}, set()),
    (2, {"hb": 9.2, "mcv": 68.4, "mch": 21.8, "wbc": 6800, "plt": 320000, "hbe": 23.4}, set()),
    (3, {"glucose": 104.5, "chol": 230.1, "alt": 35, "ca": 9.4}, {"uacr"}),
    (4, {"tsh": 0.18, "ft4": 1.2, "ft3": 3.12}, {"tg"}),
    (5, {"glucose": 188, "hco3": 11, "na": 133, "cl": 101}, set()),
    (6, {"glucose": 700, "na": 126, "hco3": 22, "fena": 0.6}, set()),
    (7, {"ast": 142, "alt": 62, "plt": 92000, "tbil": 1.8}, set()),
    (8, {"ldl": 68, "ck": 2450}, {"ca", "na"}),
    (9, {"hba2": 5.2, "mcv": 64, "mch": 20.5}, set()),
    (10, {"tg": 1280, "lipase": 410}, set()),
]


@pytest.mark.parametrize("n, want, absent", EXPECT, ids=[f"ใบที่{e[0]}" for e in EXPECT])
def test_sheet_values(n, want, absent):
    g = got(SHEETS[n - 1])
    for k, v in want.items():
        assert k in g and g[k][1] == pytest.approx(v, abs=0.06), (n, k, {x: y[1] for x, y in g.items()})
    assert not (absent & set(g)), (n, absent & set(g))


def test_sheet_alerts():
    assert got(SHEETS[3])["tsh"][2] == "ok"                          # ตั้งครรภ์ ช่วงของแล็บ 0.10–2.50
    assert got(SHEETS[4])["hco3"][2] == "urgent"                     # คีโตนบวก + SGLT2
    assert "Katz" in got(SHEETS[5])["na"][3]
    assert got(SHEETS[6])["fib4"][2] == "high"
    assert got(SHEETS[9])["lipase"][2] == "urgent"                   # TG ≥ 1000 + lipase > 3×ULN
    assert "แอลฟา" in got(SHEETS[1])["hbe"][3]                       # HbE < 25%
    assert got(SHEETS[2])["alt"][2] == "watch"                       # 35 เกินช่วงของแล็บนี้ (0–33)


_GENERIC = (*OPENERS, "เขียนสิ่งที่เกิดขึ้นเป็นประโยคเดียว", "เรื่องในบ้านใกล้ใจที่สุด", "ร่างกายส่งสัญญาณมาแล้ว",
            "ผลทางพันธุกรรมส่วนใหญ่", "ระบบยังไม่มีข้อมูลที่ตรวจแล้ว")


@pytest.mark.parametrize("q", QUESTIONS, ids=[q[:30] for q in QUESTIONS])
def test_question_gets_specific_answer(q):
    r = kv.compose(q)
    assert not any(g in r for g in _GENERIC), (q, r[:200])


def test_low_sugar_first_step_is_sugar():
    r = kv.compose(QUESTIONS[2])
    assert r.index("15 กรัม") < r.index("1669")


def test_egfr_rounded_before_staging():
    assert got("ผลเลือด eGFR 59.64")["egfr"][2] == "watch"            # ปัดเป็น 60 = ระยะ 2 (สมาคมโรคไตฯ 2565)
    assert got("ผลเลือด eGFR 59.4")["egfr"][2] == "high"
    from core import chronic_care as cc
    assert cc.gfr_category(59.64) == "G2" and cc.gfr_category(44.5) == "G3a"


def test_dose_and_counter_numbers_not_lab_values():
    for q in ("ไข่แดงมีคอเลสเตอรอล 200 มก.", "ไขมันดี 3 อย่าง", "ทำขนมใส่น้ำตาล 2 ช้อน", "Diclofenac sodium 25 mg"):
        assert not lab.read(q), q
