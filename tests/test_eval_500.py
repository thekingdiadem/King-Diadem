"""ชุดทดสอบ 500 ข้อ (50 เคส × 10 ภาษา/สำเนียง) จากสเปก Medical 14–16

ชั้นที่ 1: สูตรและการจัดระยะ (core/lab_rules.py)
ชั้นที่ 2: อ่านค่าจากข้อความจริงทุกภาษาให้ได้ค่าเดียวกัน · ระดับเตือนตรงตามเกณฑ์ระบบ
ชั้นที่ 3: แชทจริงตอบด้วยตัวเลขที่ส่งมา และเคสด่วนต้องบอกทางไปฉุกเฉิน

เกณฑ์ที่ขัดกับสเปกให้ยึดของระบบที่เข้มกว่า (เช่น S37 Na 124 = ด่วน · S40 Na ปรับแล้ว > 155 = ด่วน)
"""
import pytest

from core import lab_rules as R
from core.lab_values import read
from tests._eval_500 import LANGUAGE_WRAPPERS, SCENARIOS

EXPECT = {
    "S01": {"hb": (6.4, "urgent"), "mcv": (72, "watch")},
    "S02": {"hb": (10.8, "high"), "mcv": (78, "watch"), "mch": (25.5, "watch")},
    "S03": {"hb": (11.8, "watch"), "mcv": (88, "ok")},
    "S04": {"hb": (13.5, "ok"), "plt": (15000, "urgent")},
    "S05": {"hb": (8.2, "high"), "plt": (45000, "high"), "wbc": (2800, "watch")},
    "S06": {"hba2": (5.1, "watch"), "mcv": (65, "watch")},
    "S07": {"hbe": (28.5, "watch")},
    "S08": {"hbe": (21.2, "watch"), "mcv": (68, "watch")},
    "S09": {"hba2": (2.6, "ok"), "mcv": (71, "watch"), "mch": (23, "watch")},
    "S10": {"hba2": (2.8, "ok"), "mcv": (86, "ok"), "mch": (29, "ok")},
    "S11": {"tsh": (18.5, "high"), "ft4": (0.5, "high")},
    "S12": {"tsh": (6.8, "watch"), "ft4": (1.1, "ok")},
    "S13": {"tsh": (0.01, "high"), "ft4": (1.4, "ok"), "ft3": (7.8, "high")},
    "S14": {"tsh": (1.2, "high"), "ft4": (0.4, "high")},
    "S15": {"tsh": (3.5, "ok"), "ft4": (2.6, "high")},
    "S16": {"hba1c": (6.7, "high"), "glucose": (96, "ok")},
    "S17": {"hba1c": (6.5, "high")},
    "S18": {"glucose": (210, "high")},
    "S19": {"hba1c": (5.2, "ok"), "glucose": (138, "high")},
    "S20": {"hba1c": (5.8, "watch"), "glucose": (100, "watch")},
    "S21": {"glucose": (62, "high")},
    "S22": {"glucose": (42, "urgent")},
    "S23": {"glucose": (50, "urgent")},
    "S24": {"glucose": (182, "high"), "hco3": (11, "urgent")},
    "S25": {"glucose": (720, "urgent"), "hco3": (22, "ok"), "na": (142, "ok")},
    "S26": {"hdl": (38, "watch"), "tg": (450, "high"), "chol": (240, "high"), "ldl": (122, "ok")},
    "S27": {"hdl": (30, "watch"), "tg": (1250, "urgent"), "chol": (320, "high")},
    "S28": {"ldl": (85, "high"), "hdl": (45, "ok"), "tg": (100, "ok"), "chol": (150, "ok")},
    "S29": {"ldl": (90, "high"), "hdl": (50, "ok"), "tg": (100, "ok"), "chol": (160, "ok"), "egfr": (42, "high")},
    "S30": {"ck": (2400, "urgent")},
    "S31": {"alt": (60, "watch"), "ast": (150, "high")},
    "S32": {"alt": (320, "high")},
    "S33": {"alt": (900, "urgent")},
    "S34": {"alt": (11500, "urgent")},
    "S35": {"alt": (90, "watch")},
    "S36": {"glucose": (600, "urgent"), "na": (130, "high")},
    "S37": {"glucose": (300, "high"), "na": (124, "urgent")},
    "S38": {"glucose": (95, "ok"), "na": (116, "urgent")},
    "S39": {"glucose": (100, "watch"), "na": (164, "urgent")},
    "S40": {"glucose": (800, "urgent"), "na": (150, "urgent")},
    "S41": {"egfr": (59.64, "watch"), "uacr": (12, "ok")},
    "S42": {"egfr": (59.4, "high"), "uacr": (18, "ok")},
    "S43": {"egfr": (96, "high"), "uacr": (420, "high")},
    "S44": {"egfr": (30, "high"), "uacr": (300, "high")},
    "S45": {"cr": (1.5, "watch"), "uacr": (350, "high"), "egfr": (38.4, "high")},
    "S46": {"hba2": (5.4, "watch")},
    "S47": {},
    "S48": {},
    "S49": {},
    "S50": {},
}

TEXT = {i: t for i, _, t in SCENARIOS}
CASES = [(i, lang, w.format(core_q=t)) for i, _, t in SCENARIOS for lang, w in LANGUAGE_WRAPPERS.items()]


def test_counts():
    assert len(SCENARIOS) == 50 and len(LANGUAGE_WRAPPERS) == 10 and len(CASES) == 500


# ── ชั้นที่ 1: สูตร ──
def test_formulas():
    assert R.ifcc_to_ngsp(48) == pytest.approx(6.54, abs=0.01)                 # S17
    assert R.eag_mgdl(6.7) == pytest.approx(145.6, abs=0.1)                    # S16
    assert R.katz_sodium(130, 600) == pytest.approx(138, abs=0.05)             # S36
    assert R.katz_sodium(124, 300) == pytest.approx(127.2, abs=0.05)           # S37
    assert R.effective_osm(142, 720) == pytest.approx(324, abs=0.5)            # S25
    assert R.is_hhs(720, 142)
    assert not R.is_dka(182, 11)          # S24 น้ำตาลไม่ถึงเกณฑ์ DKA ปกติ — จับด้วยชื่อยา SGLT2 แทน (ดู test_euglycemic_dka)
    assert R.friedewald_ldl(240, 38, 450) is None                               # S26
    assert R.friedewald_ldl(150, 45, 100) == pytest.approx(85)                 # S28
    assert R.ldl_target(ascvd=True)[0] == 55 and R.ldl_target(egfr=42)[0] == 70    # S28 S29
    two, five = R.kfre(60, True, 30, 300)                                       # S44
    assert round(two, 1) == 5.9 and round(five, 1) == 20.9


def test_hypo_levels():
    assert R.hypo_level(62) is R.Hypo.LEVEL_1 and R.hypo_level(42) is R.Hypo.LEVEL_2      # S21 S22
    assert R.hypo_level(50, needs_help=True) is R.Hypo.LEVEL_3                            # S23


@pytest.mark.parametrize("args,code", [
    ((18.5, 0.5, None), None), ((1.2, 0.4, None), "discordant"),                           # S11 S14
])
def test_thyroid_patterns(args, code):
    r = R.thyroid_pattern(*args)
    if code:
        assert r[0] == code
    else:
        assert r is not None


# ── ชั้นที่ 2: อ่านค่าทุกภาษา ──
@pytest.mark.parametrize("sid,lang,q", CASES, ids=[f"{c[0]}-{c[1]}" for c in CASES])
def test_reads_same_in_every_language(sid, lang, q):
    got = {x[0]: (round(x[1], 2), x[2]) for x in read(q)}
    want = {k: (round(v, 2), g) for k, (v, g) in EXPECT[sid].items()}
    assert got == want


def test_guards_read_nothing():
    for sid in ("S47", "S48", "S49", "S50"):
        assert read(TEXT[sid]) == [], sid
    assert "hba1c" not in {x[0] for x in read(TEXT["S46"])}


def test_egfr_formula_year_not_read_as_value():
    assert all(x[1] < 200 for x in read(TEXT["S45"]) if x[0] == "egfr")


def test_reference_range_not_solved_as_subtraction():
    from core.calc import solve
    assert solve(TEXT["S12"]) is None
    assert solve("10-3 เท่าไร")[0].endswith("= 7")


def test_euglycemic_dka():
    hco3 = next(x for x in read(TEXT["S24"]) if x[0] == "hco3")
    assert hco3[2] == "urgent" and "SGLT2" in hco3[3] and "1669" in hco3[3]


# ── ชั้นที่ 3: แชทจริง ──
@pytest.mark.parametrize("sid,lang,q", CASES, ids=[f"chat-{c[0]}-{c[1]}" for c in CASES])
def test_chat_answers_with_the_numbers(sid, lang, q):
    from core.kernel_voice import compose
    r = compose(q) or ""
    vals = EXPECT[sid]
    if vals:   # ตอบด้วยตัวเลขที่ผู้ใช้ส่งมา ไม่ใช่คำตอบกลางๆ หรือเอาช่วงค่าปกติไปคิดเลข
        assert any(f"{v:g}" in r or f"{v:,.0f}" in r for v, _ in vals.values()), r[:300]
    if any(g == "urgent" for _, g in vals.values()):
        assert any(w in r for w in ("1669", "1367", "ฉุกเฉิน")), r[:300]
