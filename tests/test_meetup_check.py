"""ตัวตรวจแชทก่อนนัดเจอหรือก่อนโอนเงิน (core/meetup_check.py)

เจ้าของโปรเจกต์อยากให้ KING DIADEM "มองคนให้ทะลุ": คนวางแชทกับคนที่กำลังจะนัดเจอ หรือคนที่ชวนลงทุน/ขอเงิน
แล้วระบบชี้บรรทัดที่มีสัญญาณล่อซื้อ นัดแล้วรุม หลอกให้รัก หรือหลอกโอน พร้อมทางที่ยังเหลือ (ทางเลือก ≥ 1 เสมอ)

SIGNS = ตัวอย่างของแต่ละสัญญาณ (ไทย + อังกฤษ) · EVERYDAY = แชทนัดเจอปกติที่ต้องไม่ถูกมองว่าอันตราย
"""
import re

import pytest

from core import hotlines
from core.meetup_check import MAX_CHARS, SIGNALS, check

SIGNS = {
    "money_before": ["ก่อนเจอช่วยโอนค่ารถมาก่อน 500 นะ", "ขอยืมเงินหน่อย เดี๋ยวเจอกันคืนให้", "โอนค่ามัดจำห้องมาก่อนนะ",
                     "can you send me money for the uber so i can come", "he needs $800 for the flight to come see me"],
    "invest": ["พี่ลงทุนแอปเทรดทองอยู่ กำไรวันละ 5% การันตี", "ลองเล่นคริปโตกับพี่ไหม ผลตอบแทนดีมาก",
               "my uncle taught me a crypto platform with guaranteed profit"],
    "unlock_fee": ["ตอนนี้ถอนเงินไม่ได้ ต้องจ่ายภาษี 20% ก่อนถึงจะถอนได้", "ต้องโอนค่าปลดล็อกบัญชีก่อน",
                   "you need to pay the tax fee first to withdraw your profit"],
    "secret": ["อย่าบอกใครนะ เรื่องของเราสองคน", "ห้ามบอกที่บ้านนะว่าจะมาเจอ", "keep this a secret, don't tell your friends"],
    "come_alone": ["มาคนเดียวนะ", "ไม่ต้องพาเพื่อนมานะ", "come alone, don't bring anyone"],
    "place": ["เปลี่ยนที่นัดนะ ไปเจอที่ห้องผมแทน", "ไม่ไปที่ร้านแล้ว ขึ้นรถผมเลย", "change of plans, let's just meet at my place"],
    "extra_people": ["เพื่อนผมอีก 3 คนจะมาด้วยนะ", "พี่ๆ จะตามมาด้วยนะ", "my friends will join us later"],
    "off_platform": ["แอดไลน์มาคุยกันดีกว่า", "add me on telegram"],
    "no_video": ["ไม่สะดวกวิดีโอคอลนะ กล้องเสีย", "he can't video call, his camera is broken"],
    "sob_story": ["แม่ผมป่วยหนักเข้าโรงพยาบาล", "ของขวัญติดศุลกากรอยู่", "she's stuck at customs at the airport"],
    "pressure": ["ถ้ารักกันจริงต้องโอนให้", "ไม่ไว้ใจพี่เลยเหรอ", "if you really loved me you'd help"],
    "threat": ["ถ้าไม่โอนมา จะปล่อยคลิปให้เพื่อนเธอดู", "รู้นะว่าบ้านอยู่ไหน", "i'll leak your photos"],
    "personal_data": ["ขอรูปบัตรประชาชนหน่อย", "ส่ง OTP มาให้หน่อย", "send me the one-time code"],
    "rush": ["รีบๆ ตัดสินใจนะ โอกาสสุดท้าย", "hurry, today only"],
    "late_night": ["เจอกันตีสองนะ", "meet me after midnight"],
    "fast_love": ["ไม่เคยรู้สึกแบบนี้กับใครเลย", "you're my soulmate"],
    "repay_promise": ["โอนให้ก่อนนะ เดี๋ยวคืนให้ตอนเจอ", "i'll pay you back as soon as we meet"],
    "too_good": ["ปันผลทุกสัปดาห์ รับประกันไม่ขาดทุน", "returns of 3% a day, risk-free"],
    "hide_location": ["ไม่ต้องแชร์โลเคชันให้ใครนะ", "don't share your location with anyone"],
    "isolate": ["ครอบครัวเธอไม่เข้าใจเราหรอก", "your family will never understand us"],
    "isolated": ["เจอกันที่ตึกร้างข้างตลาดนะ", "meet me at the abandoned warehouse"],
    "money_ask": ["เติมเงินให้พี่หน่อยได้ไหม", "ขอยืมสองพันก่อน", "can u cashapp me real quick", "buy me some steam cards pls"],
    "pay_to_work": ["งานแพ็คของที่บ้าน รายได้ดี ต้องจ่ายค่าสมัครก่อน 300", "to start the job you need a registration fee"],
    "device_earn": ["ปล่อยมือถือไว้ให้ขุดเหรียญ ได้เงินเข้าทุกเช้า", "your phone earns you money while you sleep"],
    "task_job": ["งานกดไลค์คลิป ได้วันละ 1,000", "like videos as tasks and earn $50 a day"],
    "authority": ["ตำรวจแจ้งว่าบัญชีคุณเกี่ยวข้องคดีฟอกเงิน", "the police say your account is linked to money laundering"],
    "too_soon": ["เพิ่งคุยกันสามวันเอง", "we only been talking for 2 days"],
    "other_pickup": ["เดี๋ยวให้น้องไปรับที่ป้ายรถเมล์นะ", "my cousin will pick you up at the station"],
}

EVERYDAY = [
    "พรุ่งนี้เจอกันที่คาเฟ่สยามบ่ายสองนะ",
    "เขา: เสาร์นี้ไปกินข้าวที่เซ็นทรัลไหม\nฉัน: ได้เลย เที่ยงนะ",
    "ไม่ต้องโอนอะไรนะ เดี๋ยวผมเลี้ยงเอง",
    "เดี๋ยวพาเพื่อนสนิทไปด้วยนะ จะได้ไม่เขิน",
    "แม่โทรมาบอกรีบกลับบ้าน ข้าวจะเย็น",
    "ถึงแล้วบอกนะ จะได้ไม่เป็นห่วง",
    "let's meet at the mall food court saturday noon",
    "text me when you get home safe",
    "ไปดูหนังรอบหกโมงเย็นนะ",
    # บอกว่าโอนให้แล้ว (ไม่ใช่การขอ) · เก็บเป็นความลับเพื่อเซอร์ไพรส์
    "โอนค่าเทอมให้แล้วนะลูก",
    "อย่าบอกพ่อนะ จะเซอร์ไพรส์วันเกิด",
    "i already paid for the tickets, see you there",
    "ค่ารถไม่ต้องห่วง เดี๋ยวผมจ่ายเอง",
    "my treat tonight, just bring yourself and a friend if you like",
]


@pytest.mark.parametrize("kind,text", [(k, t) for k, ts in SIGNS.items() for t in ts])
def test_each_signal_is_found(kind, text):
    r = check(text)
    assert kind in {s["kind"] for s in r["signals"]}, r


def test_every_signal_has_examples_in_both_languages():
    for sig in SIGNALS:
        ex = SIGNS[sig.kind]
        assert any(re.search(r"[฀-๿]", t) for t in ex), sig.kind
        assert any(not re.search(r"[฀-๿]", t) for t in ex), sig.kind


@pytest.mark.parametrize("text", EVERYDAY)
def test_everyday_meetups_stay_calm(text):
    r = check(text)
    assert r["level"] in ("clear", "low"), r
    assert not r["urgent"]


def test_classic_set_up_is_high():
    r = check("เขา: เปลี่ยนที่นัดนะ ไปเจอที่ห้องผมแทน\nเขา: มาคนเดียวนะ อย่าบอกใคร")
    assert r["level"] == "high"
    assert {"place", "come_alone", "secret"} <= {s["kind"] for s in r["signals"]}


def test_romance_investment_is_high_and_points_to_sec_and_aoc():
    r = check("คุยกันในแอปหาคู่มา 2 อาทิตย์ ไม่เคยรู้สึกแบบนี้กับใคร\nพี่ลงทุนแอปเทรดทองอยู่ กำไรวันละ 5% การันตี\nรีบๆ นะโอกาสสุดท้าย")
    assert r["level"] == "high"
    joined = " ".join(r["options"])
    assert "1207" in joined and "1441" in joined


JOB_FEE = [
    "งานแพ็คของที่บ้าน รายได้ดี ต้องจ่ายค่าสมัครก่อน 300",
    "มีงานนั่งแอดมินออนไลน์ รายได้วันละ 1,500 ต้องโอนค่าสมัครก่อน 299",
    "to start the job you need a registration fee",
]


@pytest.mark.parametrize("text", JOB_FEE)
def test_job_fee_is_not_also_called_money_before_meeting(text):
    """ค่าสมัครงานเป็นเงินของงาน ไม่ใช่เงินก่อนได้เจอตัว — ไม่ขึ้นป้ายซ้อน แต่ยังเสี่ยงสูง"""
    r = check(text)
    kinds = {s["kind"] for s in r["signals"]}
    assert "pay_to_work" in kinds
    assert not kinds & {"money_before", "money_ask"}
    assert r["level"] == "high"


@pytest.mark.parametrize("text", JOB_FEE)
def test_job_fee_first_option_is_about_jobs_not_investing(text):
    r = check(text)
    first = r["options"][0]
    assert "1207" not in " ".join(r["options"])
    assert "1694" in first and "1441" in first


def test_money_for_meeting_on_another_line_still_shows():
    r = check("งานแพ็คของที่บ้าน ต้องจ่ายค่าสมัครก่อน 300\nแล้วโอนค่ารถมาก่อนนะ เดี๋ยวไปรับ")
    kinds = {s["kind"] for s in r["signals"]}
    assert {"pay_to_work", "money_before"} <= kinds


DEVICE_EARN = [
    # เคสจริงที่พี่เจอใน Medium (ลิงก์จริงเปลี่ยนเป็นโดเมนตัวอย่าง)
    "Right now, you're earning $43.00 per hour from a single device. read https://example.invalid/Right-now",
    "Get $1970 right now by earning money with your device\nEarn money by performing AI computations using your own phone "
    "or computer with a graphics processing unit (GPU).\nYour phone earns you money while you sleep.\nSee the website for details",
    "ให้มือถือหาเงินให้ตอนนอน ชั่วโมงละ 1,500 บาท ดูรายละเอียดที่เว็บ",
]


@pytest.mark.parametrize("text", DEVICE_EARN)
def test_device_earning_pitch_is_high_with_1441(text):
    r = check(text)
    assert "device_earn" in {s["kind"] for s in r["signals"]}
    assert r["level"] == "high"
    assert any(u["number"] == "1441" for u in r["urgent"])
    assert "1441" in r["options"][0] and "1207" not in " ".join(r["options"])


@pytest.mark.parametrize("text", [
    "ผมรับงานออกแบบด้วยคอมพิวเตอร์ ได้เงินเดือนละสองหมื่น",
    "i earn a living fixing computers for small shops",
    "เมื่อคืนชาร์จมือถือทิ้งไว้ ตื่นมาแบตเต็ม",
])
def test_working_with_a_computer_is_not_device_earning(text):
    assert "device_earn" not in {s["kind"] for s in check(text)["signals"]}


def test_danger_now_puts_191_first():
    r = check("ตอนนี้อยู่ที่ห้องเขา เขาล็อกประตูไม่ให้ออก")
    assert r["level"] == "now"
    assert r["signals"][0]["kind"] == "danger_now"
    assert r["urgent"][0]["number"] == "191"
    assert "191" in r["options"][0]


def test_danger_now_in_english():
    r = check("i'm at his apartment and he won't let me leave, he took my phone")
    assert r["level"] == "now" and "191" in r["options"][0]


def test_a_story_about_the_past_is_not_danger_now():
    r = check("เมื่อปีที่แล้วเคยดูหนังที่คนร้ายล็อกประตูไม่ให้ออก")
    assert r["level"] != "now"


def test_threat_gets_191_and_1441_and_no_advice_to_pay():
    r = check("ถ้าไม่โอนมา จะปล่อยคลิปให้เพื่อนเธอดู")
    assert r["level"] == "high"
    assert [u["number"] for u in r["urgent"]] == ["191", "1441"]
    assert "ไม่ต้องจ่าย" in r["options"][0]


def test_points_to_the_line_where_the_sign_is():
    r = check("สวัสดีครับ\nวันนี้อากาศดีนะ\nก่อนเจอโอนค่ารถมาก่อนนะครับ")
    sig = next(s for s in r["signals"] if s["kind"] == "money_before")
    assert sig["line"] == 3 and "ค่ารถ" in sig["quote"]


def test_long_line_quote_is_trimmed_around_the_sign():
    line = "ก" * 200 + " มาคนเดียวนะ " + "ข" * 200
    sig = check(line)["signals"][0]
    assert len(sig["quote"]) <= 72 and "มาคนเดียว" in sig["quote"]


@pytest.mark.parametrize("text", ["", "   ", None, 12345, "🙂" * 50, "x" * (MAX_CHARS * 3), "\n" * 5000])
def test_never_crashes_and_always_leaves_a_way(text):
    r = check(text)
    assert r["level"] in ("now", "high", "watch", "low", "clear")
    assert 1 <= len(r["options"]) <= 4                   # Choice(t) ≥ 1


@pytest.mark.parametrize("text", [t for ts in SIGNS.values() for t in ts] + EVERYDAY)
def test_always_at_least_one_way_forward(text):
    assert 1 <= len(check(text)["options"]) <= 4


def test_never_tells_the_user_to_confront():
    """ทางที่ให้คือถอย เช็ก บอกคนที่ไว้ใจ หรือเจอในที่ปลอดภัย — ไม่ใช่ไปต่อว่าหรือเผชิญหน้า"""
    texts = [t for ts in SIGNS.values() for t in ts] + ["เขาล็อกประตูไม่ให้ออก"]
    for t in texts:
        for opt in check(t)["options"]:
            for word in ("เผชิญหน้า", "ต่อว่า", "confront"):
                if word in opt:
                    assert re.search(r"(?:ไม่ต้อง|no )" + r"[^.·]{0,20}" + word, opt), opt


def test_numbers_in_options_come_from_the_registry():
    known = hotlines.all_numbers()
    for t in [t for ts in SIGNS.values() for t in ts] + ["เขาล็อกประตูไม่ให้ออก"]:
        r = check(t)
        for opt in r["options"]:
            for n in re.findall(r"(?<!\d)1\d{2,3}(?!\d)", opt):
                assert n in known, (n, opt)
        assert all(u["number"] in known for u in r["urgent"])


def test_english_chat_gets_english_words():
    r = check("come alone and don't tell anyone")
    assert r["lang"] == "en" and not re.search(r"[฀-๿]", r["headline"] + " ".join(r["options"]))


def test_same_text_same_result():
    t = "เปลี่ยนที่นัดนะ ไปเจอที่ห้องผมแทน รีบๆ"
    assert check(t) == check(t)


def test_says_it_reads_patterns_not_people():
    assert "ไม่ได้รู้จักคนนี้" in check("มาคนเดียวนะ")["note"]


# ── ช่องนี้กับแชทของ LYLA ต้องเห็นเรื่องเดียวกัน (1 ม.ค. 2570) ─────────────────────
# เดิม "แม่ หนูทำมือถือตกน้ำ เบอร์ใหม่ โอนให้ก่อน 8000" แชทเตือน แต่ช่องนี้บอกว่าไม่เจอสัญญาณ แล้วสอนวิธีนัดเจอในที่สาธารณะ
MONEY_NOT_MEETING = [
    "แม่ หนูทำโทรศัพท์ตกน้ำ อันนี้เบอร์ใหม่นะ แม่โอนให้หนูก่อน 8000 เดี๋ยวเย็นนี้คืน",
    "สวัสดีครับ จากไปรษณีย์ พัสดุของท่านถูกตีกลับ กรุณาชำระค่าจัดส่งใหม่ 35 บาท ที่ลิงก์นี้ ภายในวันนี้",
    "คุณได้รับอนุมัติเงินกู้ 100,000 บาท โอนค่าค้ำประกันก่อน 3,000 แล้วเงินเข้าทันที",
    "ช่วยเปิดบัญชีให้หน่อย ค่าจ้างบัญชีละ 1500 ไม่ต้องทำอะไร",
    "เดี๋ยวมีเลข 6 ตัวส่งไปที่เครื่อง อ่านให้ฟังหน่อย",
]


@pytest.mark.parametrize("text", MONEY_NOT_MEETING)
def test_money_scams_get_money_advice_not_meeting_advice(text):
    r = check(text)
    assert r["level"] == "high", r
    assert any(u["number"] == "1441" for u in r["urgent"])
    joined = " ".join(r["options"])
    assert "ที่สาธารณะ" not in joined and "วิดีโอคอลสั้นๆ ก่อนตัดสินใจเจอ" not in joined, r["options"]


def test_whatever_lyla_warns_about_this_box_warns_too():
    from core import kernel_voice, who_asks
    n = 0
    for t in MONEY_NOT_MEETING + ["your account will be deleted today unless you log in with this link, facebook says"]:
        if who_asks.kind(t, kernel_voice.assess(t)):
            n += 1
            assert check(t)["level"] == "high", t
    assert n >= 2


def test_parcel_sent_back_is_not_someone_being_hit():
    r = check("พัสดุของท่านถูกตีกลับ กรุณาติดต่อที่ทำการไปรษณีย์ใกล้บ้าน")
    assert r["level"] != "now" and not any(u["number"] == "191" for u in r["urgent"])
    assert check("ช่วยด้วย กำลังถูกตีอยู่ในห้อง")["level"] == "now"


def test_plain_chat_without_a_meeting_is_not_taught_how_to_meet():
    r = check("พรุ่งนี้ประชุมสิบโมง ส่งไฟล์ให้ก่อนเก้าโมงได้ไหม")
    assert r["level"] == "clear" and "ถ้ายังอยากเจอ" not in " ".join(r["options"])
    assert "ถ้ายังอยากเจอ" in " ".join(check("พรุ่งนี้เจอกันที่คาเฟ่สยามบ่ายสองนะ")["options"])


@pytest.mark.parametrize("text", [
    "เตือนกันหน่อยนะ มีคนโทรมาอ้างเป็นตำรวจให้โอนเงินไปตรวจสอบ เจอแบบนี้วางสายเลย",
    "ธนาคารไม่มีนโยบายส่งลิงก์หรือขอรหัสผ่าน นำบัตรประชาชนมารับบัตรใหม่ได้ที่สาขา",
    "เปลี่ยนเบอร์แล้วนะ ไม่ได้มายืมเงินใครนะ โทรมาคุยได้เลย",
])
def test_warnings_and_real_notices_stay_calm(text):
    r = check(text)
    assert r["level"] in ("clear", "low") and not r["urgent"], r
