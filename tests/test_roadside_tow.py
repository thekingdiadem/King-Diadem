"""ขอเบอร์รถยก ต้องได้ปุ่มที่กดได้กับเบอร์จริง — ไม่ใช่ "โทร (ตัดเบอร์ที่ยืนยันไม่ได้ออก)" ที่โทรหาใครไม่ได้ (เว็บจริง 22 ธ.ค. 2569)"""
import pytest

from core.engine_bridge import nearby
from core.roadside import asks_tow, buttons, coach_hint, followup_kind, guard, kind, reply

FIRST = "รถพังกลางทาง แดดร้อน ทำไงดี"
ASK = "อยู่แถวบางนา ขอเบอร์รถยกหน่อย"
HIST = [{"role": "user", "content": FIRST}, {"role": "assistant", "content": "กดปุ่มอู่ซ่อมรถด้านล่าง ตอนนี้อยู่แถวไหนคะ"}]
# คำตอบจริงของ LYLA (เบอร์สมมติแทนเบอร์ที่ AI แต่ง)
LIVE = ("อยู่บางนารถยกหาง่ายค่ะ ลองโทรเบอร์เหล่านี้ดูนะคะ เลือกเบอร์ที่สะดวกติดต่อได้เลย\n\n"
        "1. ศูนย์บริการรถยก รถสไลด์ 24 ชม. (พื้นที่กรุงเทพฯ และปริมณฑล): โทร 081-234-5678 หรือ 02-111-2222\n"
        "2. ถ้าทำประกันภัยรถยนต์ ลองโทรหาเบอร์ฉุกเฉินของประกันที่คุณใช้อยู่ได้เลยค่ะ\n\n"
        "มีเบอร์ไหนโทรติดแล้วบ้างไหมคะ\n\n— LYLA ◈")


def labels(text, history=None, answer=""):
    return [x["label"] for x in nearby(text, history=history, reply=answer)]


def test_live_answer_becomes_something_you_can_tap():
    out = guard(ASK, LIVE, HIST)
    assert "ตัดเบอร์" not in out and "เบอร์เหล่านี้" not in out and "เบอร์ไหน" not in out
    assert "081" not in out and "02-111" not in out
    assert "กดปุ่มรถยก" in out and "1193" in out and "1543" in out and "ประกัน" in out
    assert out.endswith("— LYLA ◈") and guard(ASK, out, HIST) == out
    assert labels(ASK, HIST, out) == ["รถยก · รถสไลด์", "อู่ซ่อมรถ"]


@pytest.mark.parametrize("text", [
    "ขอเบอร์รถยกหน่อย", "หารถสไลด์แถวชลบุรี", "เรียกรถลากยังไง", "มีรถยกแถวนี้ไหม", "โทรเรียกรถยกที่ไหน", "รถดับบนทางด่วน สตาร์ทไม่ติด ขอเบอร์รถลาก",
    "I need a tow truck", "any towing service near me", "give me a tow number"])
def test_asking_for_a_tow_gets_the_tow_button_first(text):
    lang = "en" if text.isascii() else "th"
    assert kind(text) and buttons(text) == ["tow", "mechanic"]
    assert labels(text)[0] == ("Tow truck" if lang == "en" else "รถยก · รถสไลด์")
    assert "1543" in reply(text, lang)                      # ไม่มี AI ก็ได้เบอร์จริง
    out = guard(text, "โทร 081-234-5678 ได้เลย" if lang == "th" else "Call 081-234-5678 now")
    assert "081" not in out and "ตัดเบอร์" not in out and "removed" not in out


@pytest.mark.parametrize("text", [
    "หารถยกมือสอง", "อบรมขับรถยก หาที่ไหน", "รถโดนยกไป ต้องโทรที่ไหน", "มีรถจอดขวางหน้าบ้าน ขอเบอร์รถยก", "โกดังมีรถยก 2 คัน", "มีรถยกสูงคันหนึ่ง", "อยากเปิดธุรกิจรถสไลด์ มีรถสไลด์แล้ว",
    "my car got towed", "I need a tow bar", "my brother has a towing business, any near you?", "ช่างมันเถอะ", "วันนี้เหนื่อย"])
def test_other_meanings_are_left_alone(text):
    assert not asks_tow(text) and not kind(text) and buttons(text) == [] and guard(text, "โทร 081-234-5678") == "โทร 081-234-5678"


def test_asking_after_a_few_messages_still_counts():
    longer = HIST + [{"role": "user", "content": "อยู่แถวบางนา"}, {"role": "assistant", "content": "รับทราบค่ะ"}]
    assert followup_kind(longer, "มีอู่แถวนี้ไหม") == "road" and buttons("มีอู่แถวนี้ไหม", longer) == ["mechanic"]
    assert "081" not in guard("มีอู่แถวนี้ไหม", "โทร 081-234-5678 ค่ะ", longer)
    assert followup_kind(longer, "ขอเบอร์ร้านพิซซ่า") is None      # เปลี่ยนเรื่องแล้ว


def test_the_button_is_there_whenever_the_answer_says_so_and_not_otherwise():
    assert buttons("ไม่มีเครื่องมือเลย", HIST, "งั้นรอช่างในที่ร่มนะคะ") == []
    out = guard("ซ่อมเองได้ไหม", "อย่าเพิ่งเปิดฝาหม้อน้ำ แล้วโทร 081-234-5678", HIST)
    assert "ฝาหม้อน้ำ" in out and "081" not in out           # คำแนะนำของ AI ยังอยู่
    assert "กดปุ่มอู่ซ่อมรถ" in out and labels("ซ่อมเองได้ไหม", HIST, out) == ["อู่ซ่อมรถ"]


def test_first_aid_in_the_answer_is_never_replaced():
    hist = HIST + [{"role": "user", "content": "แม่หน้ามืด"}]
    for text, h in ((ASK, hist), ("แม่เป็นลม ขอเบอร์รถยก", HIST)):
        assert "นอนยกขา" in guard(text, "ให้แม่นอนยกขา แล้วโทร 1669 ส่วนรถยก โทร 081-234-5678", h)


def test_road_named_earlier_decides_the_number():
    out = guard("ขอเบอร์รถยก", LIVE, [{"role": "user", "content": "ยางแตกบนทางด่วน"}])
    assert "1543" in out and "1193" not in out and out.index("1543") < out.index("ปุ่มรถยก")
    first = guard("รถเสียกลางทาง ขอเบอร์รถยก", LIVE)
    assert "เปิดไฟฉุกเฉิน" in first and first.index("ไฟฉุกเฉิน") < first.index("ปุ่มรถยก")


def test_hint_tells_the_ai_it_has_no_shop_number():
    for h in (coach_hint("broken", "ขอเบอร์รถยก"), coach_hint("road", "มีอู่ไหม", followup=True)):
        assert "คุณไม่มีเบอร์ร้าน" in h and "ห้ามแต่งชื่อหรือเบอร์อู่" in h


def test_real_route_sends_the_button_with_the_answer(client):
    from tests.conftest import FAKE_LLM
    old, FAKE_LLM["text"] = FAKE_LLM["text"], LIVE
    try:
        d = client.post("/run", json={"input": ASK, "history": HIST}).json()
    finally:
        FAKE_LLM["text"] = old
    assert "ตัดเบอร์" not in d["ai_response"] and "ปุ่มรถยก" in d["ai_response"]
    assert [x["label"] for x in d["help_links"]] == ["รถยก · รถสไลด์", "อู่ซ่อมรถ"]
