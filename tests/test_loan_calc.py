"""วางแผนผ่อนหนี้: ลดต้นลดดอก ดอกเบี้ยคงที่ ผ่อนไม่พอดอก และดอกเกินเพดาน"""
import pytest

import core.kernel_voice as kv
from core import calc


@pytest.mark.parametrize("q, want", [
    ("กู้ 100000 ดอกเบี้ย 18% ต่อปี ผ่อน 24 เดือน เดือนละเท่าไร", "4,992.41"),
    ("กู้บ้าน 2 ล้าน ดอกเบี้ย 6% 30 ปี ผ่อนเท่าไร", "11,991.01"),
    ("หนี้บัตร 50000 ดอกเบี้ย 16% ผ่อนเดือนละ 2000 กี่เดือนหมด", "หมดใน 31 เดือน"),
    ("ผ่อนรถ ยอดจัด 500000 ดอกเบี้ยคงที่ 3% 48 งวด", "11,666.67"),
])
def test_loan_numbers(q, want):
    assert want in kv.compose(q)


def test_flat_rate_shows_real_rate():
    r = calc.solve("ผ่อนรถ ยอดจัด 500000 ดอกเบี้ยคงที่ 3% 48 งวด")
    assert any("5.7%" in x for x in r[1])


def test_payment_below_interest_is_caught_not_looped():
    r = calc.solve("กู้ 100000 ดอกเบี้ย 18% ต่อปี ผ่อนเดือนละ 1200 กี่เดือนหมด")
    assert "ไม่พอแม้แต่ดอกเบี้ย" in r[0] and any("1,500" in x for x in r[1])


def test_loan_shark_rate_warns_legal_cap():
    r = calc.solve("กู้ 5 หมื่น ดอก 20% ต่อเดือน ส่งงวดละ 12000 กี่งวดหมด")
    assert any("15% ต่อปี" in x and "1567" in x for x in r[1])


def test_debt_without_term_still_goes_to_debt_guide():
    assert calc.solve("กู้นอกระบบ 10000 ดอก 20% ต่อเดือน") is None


def test_english_loan_term_is_case_insensitive():
    lower = calc.loan("loan principal 100000 6% 1 year")
    upper = calc.loan("loan principal 100000 6% 1 Year")
    assert upper == lower
