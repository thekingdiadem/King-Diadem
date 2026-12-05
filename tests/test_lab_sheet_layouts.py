"""รูปแบบใบผลที่พบบ่อย: ตารางแท็บ ธง H/L/* ช่วงอ้างอิงใน () [] วงเล็บชื่อวิธี และคำเรียกแบบชาวบ้าน"""
import pytest

from core import lab_values as lab


def got(q):
    return {x[0]: x[1] for x in lab.read(q)}


SHEETS = {
    "ตารางแท็บ + ธง H": ("CHEMISTRY\nFBS\t126\tmg/dL\t70-100\tH\nBUN\t18\tmg/dL\t7-20\nCreatinine\t1.45\tmg/dL\t0.67-1.17\tH\n"
                        "eGFR\t52\tmL/min/1.73m2\t>90\nUric acid\t8.1\tmg/dL\t3.4-7.0\tH",
                        {"glucose": 126, "bun": 18, "cr": 1.45, "egfr": 52, "uric": 8.1}),
    "ไขมันมีช่วงในวงเล็บ": ("Lipid Profile\nCholesterol 245 mg/dL (<200)\nTriglyceride 180 mg/dL (<150)\nHDL-C 38 mg/dL (>40)\n"
                           "LDL-C (calculated) 171 mg/dL (<130)", {"chol": 245, "tg": 180, "hdl": 38, "ldl": 171}),
    "ตับ ชื่อในวงเล็บ ช่วงใน []": ("LFT\nAST (SGOT) 85 U/L [0-40] H\nALT (SGPT) 120 U/L [0-41] H\nALP 95 U/L\nTotal Bilirubin 0.8 mg/dL\nAlbumin 4.2 g/dL",
                                  {"ast": 85, "alt": 120, "tbil": 0.8, "alb": 4.2}),
    "CBC หน่วย x10^": ("CBC\nWBC 7.8 x10^3/uL\nRBC 5.9 x10^6/uL\nHb 10.9 g/dL L\nHct 34 %\nMCV 62 fL L\nPlatelet 250 x10^3/uL",
                      {"wbc": 7.8, "rbc": 5.9, "hb": 10.9, "mcv": 62, "plt": 250}),
    "อิเล็กโทรไลต์แบบโคลอน": ("Glucose: 98 mg/dL\nHbA1c: 5.9 %\nSodium: 139 mmol/L\nPotassium: 4.1 mmol/L\nChloride: 101 mmol/L\nCO2: 25 mmol/L",
                              {"glucose": 98, "hba1c": 5.9, "na": 139, "k": 4.1, "cl": 101, "hco3": 25}),
    "ธงดาว": ("TSH 5.8* uIU/mL (0.27-4.2)\nFT4 1.1 ng/dL (0.93-1.7)", {"tsh": 5.8, "ft4": 1.1}),
    "ภาษาชาวบ้าน": ("ผลตรวจสุขภาพ น้ำตาล 132 ไขมันรวม 230 ไขมันเลว 160 ไขมันดี 45 ค่าไต 1.1",
                    {"glucose": 132, "chol": 230, "ldl": 160, "hdl": 45, "cr": 1.1}),
}


@pytest.mark.parametrize("name", SHEETS)
def test_sheet_layout(name):
    text, want = SHEETS[name]
    g = got(text)
    for k, v in want.items():
        assert g.get(k) == pytest.approx(v), (name, k, g)


def test_alp_not_read_as_anything_else():
    assert set(got(SHEETS["ตับ ชื่อในวงเล็บ ช่วงใน []"][0])) <= {"ast", "alt", "tbil", "alb", "fib4"}


def test_vague_kidney_value():
    assert "egfr" in got("ผลเลือด ค่าไต 45") and "cr" in got("ผลเลือด ค่าไต 1.4")
    assert not got("ค่าไตเสื่อม 3")


def test_normal_electrolytes_do_not_flag_anion_gap():
    assert lab._grade("ag", 13)[0] == "ok"


def test_platelets_and_wbc_shown_as_real_counts():
    r = lab.reply("ผลเลือด Plt 150 WBC 7.8 Hb 13")
    assert "150,000" in r and "7,800" in r


def test_english_age_feeds_fib4():
    import core.kernel_voice as kv
    assert "FIB-4" in kv.compose("My blood test: AST 85 ALT 120 platelets 150, I am 52 male")


def test_one_ldl_target_across_modules():
    from core import chronic_care as cc
    from core import lab_rules as R
    assert cc.ldl_target(True, False, None) == R.ldl_target(diabetes=True)[0] == 70
    assert cc.ldl_target(True, False, True) == 55          # เบาหวาน + ไตเสื่อม
    assert cc.ldl_target(False, False, None) == 130
    assert cc.parse_text("I'm 70kg").get("age") is None
