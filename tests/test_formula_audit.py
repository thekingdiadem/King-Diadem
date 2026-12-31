"""ตรวจสูตรทั้งระบบ (1 ม.ค. 2570): คิดซ้ำอีกวิธีแล้วเทียบ · ตัวสมการถูก แต่เลขที่ป้อนเข้าสูตรผิด (จำนวนเงินแบบไทย หน่วย ช่วงเวลา)"""
import math
import random

import pytest

from core import calc, chronic_care, decision_facts, lab_values
from core.amounts import digits, rates
from core.engine_bridge import analyze
from ENGINE.debt_engine import build_debt, simulate_payoff
from ENGINE.waterline_gauge import gauge


@pytest.mark.parametrize("text, want", [
    ("2 ล้าน 5 แสน", "2,500,000"), ("1แสน2หมื่น", "120,000"), ("แสนสองหมื่นห้า", "125,000"), ("มีแสนห้า", "มี150,000"),
    ("สองพันห้าร้อย", "2,500"), ("สามแสนห้า", "350,000"), ("2 ล้านครึ่ง", "2,500,000"), ("แสนนึง", "100,000"),
    ("สองร้อยล้าน", "200,000,000"), ("1.2 พันล้าน", "1,200,000,000"), ("เดือนละหมื่นห้า", "เดือนละ 15,000"),
    ("2-3 หมื่น", "20,000 ถึง 30,000"), ("5 พัน 2 หมื่น", "5,000 20,000"), ("๒ แสน", "200,000"), ("2หมื่น5", "25,000"), ("2พัน 5คน", "2,000 5คน"),
])
def test_thai_amounts(text, want):
    assert digits(text) == want


@pytest.mark.parametrize("text", ["สองสามพัน", "หลายหมื่น", "ร้อยละ 5", "พันธุ์หมา", "ความสัมพันธ์สองคน", "อายุห้าสิบ", "อยู่ร้อยเอ็ด", "ล้านนา", "เป็นล้าน", "1,500 บาท"])
def test_amount_reader_leaves_other_words_alone(text):
    assert digits(text) == text


def test_rate_words():
    assert "5% ต่อเดือน" in rates("ดอกเดือนละ 5%") and "20% ต่อเดือน" in rates("ดอกร้อยละ 20 ต่อเดือน")
    assert rates("ดอกวันละ 20 บาท") == "ดอกวันละ 20 บาท"


@pytest.mark.parametrize("text, want", [
    ("10% ของ 2 แสน เท่าไหร่", "20,000"), ("1,000,000 - 5 แสน เท่าไหร่", "500,000"),
    ("1500 ลด 20% แล้วลดอีก 10% เท่าไหร่", "1,080"), ("1 มิลลิเมตร เป็นกี่กิโลเมตร", "0.000001 กิโลเมตร"),
    ("ยืม 10000 ดอกเบี้ย 5% ต่อเดือน 3 เดือน เท่าไหร่", "1,500 บาท"),
    ("ฝาก 1 แสน ดอกเบี้ย 0.5% ต่อเดือน 12 เดือน", "6,000 บาท"),
    ("กู้บ้าน 2 ล้าน 5 แสน ดอกเบี้ย 6% 30 ปี ผ่อนเดือนละเท่าไหร่", "14,988.76 บาท"),
    ("ผ่อนรถ ราคา 800000 ดาวน์ 200000 ดอกเบี้ย 3% 5 ปี", "11,500 บาท"),
    ("ผ่อนรถ ราคา 800000 ดาวน์ 25% ดอกเบี้ย 3% 5 ปี", "11,500 บาท"),
    ("ผ่อนมอเตอร์ไซค์ ราคา 60000 ดอกเบี้ย 0% 12 งวด", "งวดละ 5,000 บาท"),
])
def test_calculator_real_messages(text, want):
    assert want in calc.solve(text)[0]


def test_calculator_stays_quiet_when_a_step_is_left_out():
    assert calc.percent("1500 ลด 20% แล้วลดอีก 100 บาท") is None
    assert calc.solve("เงินเดือน 2-3 หมื่น เท่าไหร่") is None          # ช่วง ไม่ใช่โจทย์ลบ


def test_bmi_label_matches_the_number_shown():
    assert "BMI = 23.0 — น้ำหนักเกิน" in calc.solve("bmi สูง 165 น้ำหนัก 62.6")[0]


def test_loans_match_a_month_by_month_ledger():
    rnd = random.Random(7)
    for _ in range(300):
        P, r, n = rnd.randint(1, 60) * 50_000, rnd.choice([0, 1, 3, 6, 12, 16, 25]), rnd.randint(1, 360)
        pay = float(calc.solve(f"กู้ {P} ดอกเบี้ย {r}% {n} งวด")[0].split("เดือนละ ")[1].split(" บาท")[0].replace(",", ""))
        bal = P
        for _ in range(n):
            bal = bal * (1 + r / 1200) - pay
        assert abs(bal) <= 0.006 * ((1 + r / 1200) ** n - 1) / (r / 1200) + 1 if r else abs(bal) <= 0.006 * n + 1
        monthly = int(P * r / 1200 * rnd.uniform(1.1, 3) + P / rnd.randint(5, 80) + 1)
        left, months, interest = float(P), 0, 0.0
        while left > 0.005:
            i = left * r / 1200
            interest += i
            left = max(0.0, left + i - monthly)
            months += 1
        got = simulate_payoff([build_debt("x", P, r)], monthly)
        assert abs(got["payoff_months"] - months) <= (0 if months < 360 else 1) and abs(got["total_interest"] - interest) < 1


@pytest.mark.parametrize("text, want", [
    ("เหลือเงิน 3000 บาท ใช้วันละ 300 อยู่ได้กี่วัน", "≈ 10 วัน"),
    ("หนี้ 1 แสน 5 หมื่น ดอก 16% เงินเดือน 25,000 รายจ่าย 15,000", "150,000 บาท"),
    ("รายได้ 2 หมื่น 5 พัน รายจ่าย 1 หมื่น 8 พัน", "เหลือ 7,000"),
    ("เงินเดือน 18,000 ค่าห้อง 4,000 ค่ากิน 6,000 ส่งแม่ 3,000 เหลือเท่าไหร่", "เหลือ 5,000"),
    ("หนี้นอกระบบ 10,000 ดอก 5% ต่ออาทิตย์", "ดอก 260%"),
    ("เป็นหนี้นอกระบบ 10,000 ดอกเดือนละ 5%", "ดอก 60%"),
    ("ยืมเงิน 1,000 ดอกวันละ 20 บาท", "ดอก 730%"),
])
def test_what_the_ai_is_told(text, want):
    assert want in " ".join(analyze(text)["lines"])


def test_daily_sales_are_not_mixed_with_monthly_rent():
    assert "ขาดทุน" not in " ".join(analyze("ร้านขายได้วันละ 3,000 ต้นทุนวันละ 1,800 ค่าเช่าเดือนละ 8,000")["lines"])


def test_assumed_daily_cost_is_said_out_loud():
    assert "สมมติ" in " ".join(analyze("เหลือเงิน 500 บาท")["lines"])


def test_decision_facts():
    assert "เหลือ 70,000" in decision_facts.said("มีเงินเก็บ 1 แสน 2 หมื่น จะลงทุน 5 หมื่น ดีไหม")[0]
    assert "36,000" in decision_facts.said("กู้ 200,000 ดอกเบี้ย 1.5% ต่อเดือน ดีไหม")[0]
    assert gauge("ตอนนี้มีเงิน 1 แสน 5 หมื่น ขั้นต่ำ 1 แสน")["current"] == 150_000


# ── ผลเลือด ─────────────────────────────────────────────────────────────
def _v(text, key):
    return next((x for x in lab_values.read(text) if x[0] == key), None)


def test_creatinine_in_si_units():
    assert _v("ผลเลือด Cr 100 umol/L", "cr")[1:3] == (1.13, "ok")            # เดิมบอกว่าสูง
    assert 45 <= _v("ผลเลือด ครีเอตินิน 150 umol/L อายุ 60 ชาย", "egfr")[1] <= 46
    assert _v("ค่าไต 88", "egfr")[1] == 88


def test_creatinine_trend_in_si_units():
    r = _v("creatinine ปีที่แล้ว 88 ปีนี้ 124 umol/L", "cr")
    assert r[1] == 1.4 and "จาก 1 เป็น 1.4" in r[3]


def test_urine_values_are_not_blood_values():
    t = "urine microalbumin 30 mg/L urine creatinine 8 mmol/L ผลตรวจ อายุ 60 ชาย"
    assert _v(t, "uacr")[1] == pytest.approx(33.2, abs=0.1)                  # 30 ÷ 8 = 3.75 mg/mmol × 8.84
    assert "creatinine" not in chronic_care.parse_text(t)
    assert "uacr" not in chronic_care.parse_text("albumin 4.1 g/dL")
    assert chronic_care.parse_text("ไตเสื่อม albumin 300")["uacr"] == 300


def test_lipids_in_mmol():
    t = "ผลเลือดจากเมืองนอก total chol 5.8 hdl 1.2 tg 1.65 หน่วยmmol/Lหมด ldlเท่าไหร่"
    assert _v(t, "chol")[1] == pytest.approx(224.3, abs=0.1) and 145 < _v(t, "ldl")[1] < 152
    assert _v("ผลเลือด hdl 1.2", "hdl") is None                              # ไม่มีหน่วย ไม่เดา


def test_hhs_uses_the_2024_consensus_limit():
    assert "HHS" in _v("น้ำตาล 620 โซเดียม 140 ผลเลือด", "glucose")[3]        # effective osm 314 > 300


def test_distance_to_the_other_side_of_the_world():
    from core.quakes import km
    rnd = random.Random(1)
    for _ in range(3000):
        a, b = rnd.uniform(-90, 90), rnd.uniform(-180, 180)
        assert km(a, b, -a, b + 180) == pytest.approx(math.pi * 6371, abs=0.01)


# ── โจทย์ที่คนอื่นเขียน 120 ข้อ: 27 ข้อระบบเคยส่งเลขผิดให้ AI ──────────────────────
@pytest.mark.parametrize("text, wrong", [
    ("มือถือราคา 15,000-18,000 จะเอาตัวแพงสุด ร้านลดให้12% จ่ายเท่าไร", "-3,000"),
    ("ไอโฟน32,900ผ่อน0% 10เดือน เดือนละเท่าไร", "= 0"),
    ("กู้แสนนึง ดอก24%ต่อปี ลดต้นลดดอก 12งวด ผ่อนงวดละเท่าไหร่", "2.27"),
    ("บ้าน3.2ล้าน แบงค์ให้กู้90% ดอก5.5%ต่อปี 25ปี ลดต้นลดดอก ผ่อนเดือนละเท่าไหร่", "6.75"),
    ("กู้240,000 ดอก9%ต่อปีลดต้นลดดอก เพื่อนผ่อน3ปีแต่เราจะผ่อน5ปี ของเราเดือนละเท่าไร", "7,631"),
    ("แบงค์ให้ดอก1.5%-2.2%ต่อปี เราได้เรทสูงสุด ฝาก3แสน1ปี ได้ดอกเท่าไหร่", "-0.007"),
    ("กู้8,000 ดอก10%ต่อเดือนไม่ทบ กู้มา3เดือน จ่ายดอกไปแล้ว1เดือน ค้างดอกอีกกี่บาท", "3,216"),
    ("เงินเดือน28,000 ค่าบ้าน30% ค่ากิน25% เก็บ10% เหลือใช้กี่บาท", "27,995"),
    ("เงินเดือน13,000 ค่าห้อง3,000 ค่ากิน5,400 ค่าไฟ800-1,200คิดแบบแพงสุดไว้ก่อน เหลือเท่าไหร่", "3,800"),
    ("เงินเดือน15,000 ใช้อาทิตละ2,000 ค่าห้องเดือนละ3,800 เหลือเท่าไหร่", "11,200"),
    ("หมูปิ้งไม้ละ10 ต้นทุนไม้ละ6.5 ขายได้200ไม้ กำไรเท่าไหร่", "194"),
])
def test_wrong_numbers_are_no_longer_given(text, wrong):
    said = " ".join([(calc.solve(text) or [""])[0]] + analyze(text)["lines"])
    assert wrong not in said


@pytest.mark.parametrize("text, want", [
    ("ยืม20k เดือนนึงคืน23k", "ดอก 3,000 บาท (15%"),
    ("ยืม5,000 ดอกร้อยละยี่สิบต่อเดือน", "ดอก 240%"),
    ("ยืมหมื่นนึง โดนเก็บดอกวันละ150", "10,000 บาท ดอก 548%"),
    ("ยืมเงิน 6,000 ไม่มีดอก", "ดอก 0%"),
])
def test_informal_loans(text, want):
    assert want in " ".join(analyze(text)["lines"])


@pytest.mark.parametrize("text", [
    "แนนยืมเรา1500 คืนมาละ400 แล้วยืมเพิ่มอีก250 ตอนนี้แนนติดเราเท่าไหร่",
    "พี่โอ๋ยืมไปหมื่นนึง ทยอยคืนมาสามรอบรอบละ1200 เหลืออีกเท่าไร",
    "ยืมป้ามา2หมื่น5 ใช้คืนไป4เดือน เดือนละ2,500 ป้าใจดียกให้อีกพันนึง ยังเหลือหนี้ป้าเท่าไหร่",
    "กู้2หมื่น ดอก2%ต่อเดือนคิดจากต้นที่เหลือ ครบเดือนแรกคืนต้นไป5พัน เดือนที่สองดอกกี่บาท",
    "รถมือสอง 285,000 วางดาวน์ 45,000 ที่เหลือญาติให้ผ่อน48งวดไม่มีดอก งวดละกี่บาท",
    "เพื่อนติดตังเรา6000 มันโอนมาให้ละ2200 แล้วเมื่อวานเราไปยืมมันกลับอีก500 หักกันแล้วมันยังค้างเราเท่าไหร่",
    "บัตรเครดิตยอดเต็ม18500 จ่ายขั้นต่ำ8% ต้องจ่ายกี่บาท",
    "มีหนี้3ก้อน 12000 กับ 7500 กับสามพันห้า รวมเป็นเท่าไหร่",
    "เมื่อวานหนี้บ้านเหลือ1.24ล้าน วันนี้โปะเงินต้นไปห้าหมื่น เหลือหนี้กี่บาท",
    "กินข้าววันละ3มื้อ มื้อละ55 เดือนนี้มี31วัน ค่าข้าวทั้งเดือนกี่บาท",
    "เงินเดือน25000 หักประกันสังคม875 หักกองทุน3% รับจริงกี่บาท",
    "จ่ายแบงพัน ค่าข้าว3กล่องกล่องละ65 น้ำ2ขวดขวดละ12 ได้ทอนมา771 เค้าทอนขาดกี่บาท",
])
def test_quiet_when_the_balance_moved(text):
    assert not analyze(text)["lines"] and calc.solve(text) is None


def test_informal_loan_law_is_still_said_when_the_sum_is_not():
    assert "15%" in " ".join(analyze("กู้นอกระบบมา 10,000 คืนไปแล้ว 3,000 เขายังทวงอยู่")["lines"])


def test_monthly_compounding_and_comma_next_to_thai():
    assert "240 บาท" in calc.solve("ฝากประจำ3เดือน 80000 ดอกเบี้ย1.2%ต่อปี ครบ3เดือนได้ดอกกี่บาท")[0]
    assert "104,912.04" in calc.solve("ฝากแสนนึง ดอก2.4%ต่อปี ทบต้นทุกเดือน ครบ2ปีมีเงินรวมเท่าไหร่")[0]
    assert "1,400" in calc.solve("คำนวณ 200 + 1,200บาทเท่าไหร่")[0]
