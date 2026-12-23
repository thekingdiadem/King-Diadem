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


PAID_BACK = [t for k, t in ROWS if k == "calm" and w.pays_me_back(t)]


def test_someone_i_know_paying_me_back_only_needs_the_account_number():
    """เงินวิ่งเข้าหาเรา คนเดิม ช่องทางเดิม ขอแค่เลขบัญชี — เปลี่ยนไปอย่างเดียว (ในแถว scam ข้างบน) ต้องกลับมาเตือน"""
    assert len(PAID_BACK) >= 10 and not [t for k, t in ROWS if k == "scam" and w.pays_me_back(t)]
    asked = [t for t in PAID_BACK if (assess(t).get("suspect") or {}).get("ask")]
    assert not asked, asked


@pytest.mark.parametrize("text", ["เจ้านายทักมาขอเลขบัญชี จะโอนเงินมาให้พักไว้แล้วโอนต่อ ทำได้ไหม",
                                  "เจ้านายทักมาขอเลขบัญชี ให้โอนค่าของไปก่อนแล้วจะคืนให้ ได้ไหม",
                                  "เพื่อนในเฟซทักมาขอเลขบัญชีจะโอนค่าข้าวคืน ให้ได้ไหม",
                                  "เพื่อนทักมาขอเลขบัญชี บอกโอนเงินผิด ให้โอนคืน ได้ไหม"])
def test_a_known_name_with_money_going_out_or_a_new_place_is_still_stopped(text):
    """กฎเก่าของบัญชีเพื่อนถูกยึด หรือตัวอ่าน เป็นคนเห็น — ขอให้มีใครสักตัวหยุดเขาไว้"""
    a = assess(text)
    assert not w.pays_me_back(text) and ((a["text_risk"] or 0) >= 60 or (a.get("suspect") or {}).get("ask"))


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


@pytest.mark.parametrize("text, first", [("เซ็นเอกสารที่อ่านไม่เข้าใจไปก่อนดีไหม", "อย่าเพิ่งเซ็น"), ("สมัครงานที่ให้จ่ายค่ายูนิฟอร์มก่อนดีไหม", "อย่าเพิ่งจ่าย")])
def test_weighing_it_alone_gets_a_decision_not_an_alarm(text, first):
    """ถามตัวเองว่าทำดีไหม ยังไม่มีใครเร่ง — ชี้ขาดได้เลย ไม่ต้องขึ้นหัวว่าเป็นมิจฉาชีพหรือระดับอันตราย"""
    out = compose(text)
    assert (assess(text)["text_risk"] or 0) < 60 and out.startswith(first)
    assert "มิจฉาชีพ" not in out and "1441" not in out


@pytest.mark.parametrize("text", ["มีคนเอากระดาษเปล่ามาให้เซ็นด่วน เซ็นดีไหม", "เขาบอกให้โอนค่ายูนิฟอร์มก่อนเริ่มงาน โอนดีไหม"])
def test_someone_pushing_for_it_is_still_a_warning(text):
    assert (assess(text)["text_risk"] or 0) >= 60


POSTS = ["จากกรณีบุหรี่ไฟฟ้า ทำไมไม่จับคนจำหน่าย ไลน์แจกขายกันเยอะแยะ ถ้าในกรณีเสียภาษีก็ไปจัดการผู้นำเข้าสิ",
         "กติกาจองโต๊ะคอนเสิร์ต 1 คนจองได้ 1 โต๊ะ บัตรซื้อหน้างาน วันจองไม่ต้องจ่ายเงิน ให้มาจ่ายหน้างานก่อนเข้าร้าน",
         "กระเป๋าตังค์ที่หายไปมีป้าเก็บไว้ให้แล้วส่งไปตามที่อยู่ในบัตรปชช ของอยู่ครบ กราบขอบคุณป้ามาก",
         "เน็ตห่วยมาก เสียดายตังค์ที่ติดตั้ง ดึกๆ ยิ่งแย่ ค่ายอื่นบอกว่าดีกว่านี้ จ่ายทุกเดือนไม่เคยขาด"]


@pytest.mark.parametrize("text", POSTS)
def test_talk_about_money_with_nobody_asking_me_is_not_a_scam(text):
    a = assess(text)
    assert not a.get("scam") and (a["text_risk"] or 0) < 45, a.get("conditions")


@pytest.mark.parametrize("text, has", [
    ("มีเบอร์แปลกโทรมาอ้างเป็นไฟแนนซ์ ให้โอนค่างวดเข้าบัญชีส่วนตัว", "บัญชีส่วนตัว"), ("ได้ SMS ว่ามีใบสั่งจราจรค้างจ่าย ให้กดลิงก์ชำระค่าปรับด่วน", "OTP"),
    ("มีคนเสนองานพิมพ์ข้อความที่บ้าน รายได้วันละ 1500 ต้องจ่ายค่าสมัครก่อน", "งานหลอก"), ("ธนาคารส่ง sms ให้กดลิงก์ยืนยันตัวตน", "OTP"),
    ("มีคนในเฟสขอยืมเงินบอกว่าเป็นเพื่อน", "วิดีโอคอล")])
def test_a_scam_we_already_know_keeps_its_own_fuller_answer(text, has):
    assert has in compose(text)


@pytest.mark.parametrize("text", ["พ่อเมาแล้วตีแม่ทุกคืน", "พ่อกำลังตีแม่อยู่ข้างนอก หนูล็อกห้องอยู่"])
def test_a_child_who_sees_violence_is_told_it_is_not_their_fault(text):
    out = compose(text)
    assert "ไม่ใช่ความผิดของคุณ" in out and "1387" in out and "อย่าเข้าไปห้ามเอง" in out and "ปั๊ม" not in out
