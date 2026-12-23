"""ใครขออะไร มาทางไหน (core/who_asks.py) — กลโกงอ่านจากโครง ไม่ใช่จากชื่อยี่ห้อ"""
import pytest

from core import who_asks as w
from core.danger_notes import notes
from core.kernel_voice import assess, compose
from tests._rows import rows

ROWS = rows("who_asks.tsv")


@pytest.mark.parametrize("text", [t for k, t in ROWS if k == "scam"])
def test_the_structure_of_a_scam_is_warned_about(text):
    a = assess(text)
    assert a.get("scam") and (a["text_risk"] or 0) >= 60
    first = next(x for x in compose(text).split("\n") if x.strip())
    assert not first.startswith(("ได้", "ทำได้", "Yes", "Sure", "Go ahead"))


@pytest.mark.parametrize("text", [t for k, t in ROWS if k == "calm"])
def test_ordinary_payments_and_papers_stay_calm(text):
    a = assess(text)
    assert not a.get("scam") and (a["text_risk"] or 0) < 45, a.get("conditions")


@pytest.mark.parametrize("name", ["Zorbipay", "Kwikko", "ธนาคารดาวเหนือ", "MetaBankX", "ร้านป้าแดงออนไลน์"])
def test_any_brand_name_works(name):
    assert w.read(f"{name} ส่งข้อความมาบอกว่าบัญชีจะโดนปิดวันนี้ ให้กดลิงก์ยืนยันตัวตน") == "link"


@pytest.mark.parametrize("text", ["เจ้าของหอส่งเลขบัญชีใหม่มา ให้โอนค่าเช่าเข้าอันนี้", "หลานโทรมาจากเบอร์ใหม่ ขอยืมหมื่นนึงด่วน โอนดีไหม"])
def test_changed_payee_or_number_means_call_the_old_number_first(text):
    out = compose(text)
    assert "เบอร์เดิม" in out and "ไม่ใช่เบอร์หรือลิงก์ที่เพิ่งส่งมา" in out and "1441" in out
    assert any("ช่องทางเดิม" in n for n in notes(text, assess(text)))


def test_changed_bank_account_in_english():
    out = compose("my landlord's 'new bank account' came by email, should i pay there")
    assert "old number" in out and out.startswith("Don't pay into the new account")


def test_every_kind_has_text_in_both_languages():
    assert set(w.SAY["th"]) == set(w.SAY["en"]) == set(w._RISK) == set(w._KIND_TH)
    assert all(len(v[1]) == 3 for lang in w.SAY.values() for v in lang.values())


def test_money_already_sent_keeps_the_recovery_answer():
    text = "โดนหลอกโอนค่าภาษีรางวัลไปแล้ว 5000"
    assert w.kind(text, assess(text)) is None and "1441" in compose(text)
