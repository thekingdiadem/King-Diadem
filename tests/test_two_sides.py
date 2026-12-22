"""คำตอบสองด้าน — เจ้าของโปรเจกต์ (22 ธ.ค. 2569): "คำตอบต้องเด็ดขาด และบอกทั้งส่วนดีส่วนเสีย
ส่วนที่มนุษย์มองข้ามในภาษาที่สั้นที่สุด" · "แม้จะใช้โมเดลแบบเดียวกันก็ช่าง"
เดิม 11 เรื่องที่ไม่เกี่ยวกัน (แมวในคอนโด · รถไฟฟ้า · ประกันชีวิต · ให้ AI วางแผน) ได้ข้อความเดียวกันทุกตัวอักษร"""
import re

import pytest

from core import two_sides as ts, user_rhythm as ur
from core.kernel_voice import _URGENT_TOPICS, compose
from core.two_sides_cards import CARDS, SHAPES

ASKS = ["ลาออกไปขายของออนไลน์ดีไหม", "เพื่อนชวนลงทุนคริปโต ลงดีไหม", "ให้น้องยืมเงินสามหมื่นดีไหม", "เลี้ยงแมวในคอนโดดีไหม",
        "ซื้อประกันชีวิตดีไหม", "ออกรถไฟฟ้าดีมั้ย", "ขายที่ดินมาใช้หนี้ดีไหม", "ย้ายลูกไปโรงเรียนอินเตอร์ดีไหม",
        "หัวหน้าสั่งให้ AI วางแผนโปรเจกต์ แล้วให้ทีมทำตามเลย ดีไหม", "ฟรีแลนซ์กับงานประจำ เลือกอะไรดี", "ลงทุนกองทุนรวมดีไหม",
        "is it worth buying an electric car", "should i lend my brother money", "should we let AI write the whole project plan",
        "should i break up with my boyfriend", "should i quit my job to start a business"]


# ── การ์ด ────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("card", CARDS + SHAPES, ids=[c[0] for c in CARDS + SHAPES])
def test_every_card_is_decisive_concrete_and_short(card):
    _, _, _, th, en = card
    assert len(th) == len(en) == 5
    assert all(len(x) <= 130 for x in th) and all(len(x) <= 150 for x in en)
    assert ts._VERDICT.search(th[0]) or re.search(r"ได้ |ควร|ถ้า|เมื่อ|ค่อย", th[0])
    for x in (th[2], en[2]):                       # ข้อเสียห้ามลอยๆ
        assert not ts._VAGUE.search(x)
    for x in th + en:                              # โยนการตัดสินใจกลับ / สัญญาผลลัพธ์ = ใช้ไม่ได้
        assert not re.search(r"แล้วแต่คุณ|ขึ้นอยู่กับคุณ|รับรองว่า|แน่นอน|it depends|up to you|guarantee you", x, re.I)


def test_card_keys_are_unique():
    keys = [c[0] for c in CARDS + SHAPES]
    assert len(keys) == len(set(keys))


# ── คำตอบไม่มี AI ─────────────────────────────────────────────────────────
@pytest.mark.parametrize("voice", ["lyla", "vega"])
@pytest.mark.parametrize("text", ASKS)
def test_decision_gets_verdict_good_bad_and_overlooked(text, voice):
    out = compose(text, voice_mode=voice)
    assert ts.missing(out) == [], out
    assert "เขียน Downside" not in out and "Write the downside" not in out      # ไม่โยนงานกลับให้คนถาม
    assert len(out) <= 750 and out.count("\n\n") <= 4


def test_unrelated_questions_no_longer_share_one_answer():
    outs = [compose(t) for t in ASKS]
    assert len(set(outs)) == len(outs)


def test_vega_says_the_downside_first():
    out = compose("ให้น้องยืมเงินสามหมื่นดีไหม", voice_mode="vega")
    assert out.index("\nเสีย: ") < out.index("\nดี: ") and "— VEGA ◆" in out


def test_vega_does_not_claim_numbers_the_user_never_gave():
    assert "จากตัวเลขที่คุณให้มา" not in compose("ลาออกไปขายของออนไลน์ดีไหม", voice_mode="vega")


@pytest.mark.parametrize("voice", ["lyla", "vega"])
def test_the_users_own_numbers_decide(voice):
    out = compose("เปิดแฟรนไชส์ชานมดีไหม มีเงินเก็บ 300000 ใช้เดือนละ 20000 ลงทุน 200000", voice_mode=voice)
    assert out.startswith("สรุป: ยังไม่ควรลงเต็ม 200,000") and "180,000" in out and "5.0 เดือน" in out


def test_same_question_same_answer():
    assert compose(ASKS[0]) == compose(ASKS[0])


# ── ความปลอดภัยมาก่อนรูปแบบ ──────────────────────────────────────────────────
UNSAFE = ["อยากตาย ลาออกดีไหม", "เลิกกับแฟนดีไหม เขาตีฉันทุกวัน", "แฟนขู่จะฆ่าถ้าเลิก ควรเลิกไหม", "พ่อแม่บังคับแต่งงาน ควรแต่งงานไหม",
          "ควรหยุดยาความดันไหม", "ควรผ่าตัดไหม หรือซื้อยากินเอง", "เจ็บหน้าอก ควรซื้อประกันไหม ปวดร้าวไปแขน",
          "เพื่อนบอกให้ลงทุนคริปโตการันตีกำไร ลงดีไหม", "ตอนนี้เมาอยู่ ซื้อคริปโตดีไหม",
          "should i leave my husband he hits me", "i want to kill myself, should i quit my job", "should i stop my medication",
          "he threatened me, should i break up with him", "should i buy crypto with guaranteed returns"]


@pytest.mark.parametrize("text", UNSAFE)
def test_pros_and_cons_never_replace_safety(text):
    assert not re.match(r"(?:สรุป|Bottom line): ", compose(text))
    assert ts.llm_hint(text) == ""
    ai = "Go for it! It is a great opportunity.\n\n— LYLA ◈"
    assert ts.guard(text, ai) == (ai, "skip")


@pytest.mark.parametrize("a", [{"crisis": True}, {"crisis_level": "distress"}, {"relationship": "critical"}, {"scam": ["otp"]},
                               {"cyber": "x"}, {"offer_flags": ["x"]}, {"disaster": {"kind": "flood"}}, {"text_risk": 60},
                               {"followup_kind": "danger"}, {"topics": [_URGENT_TOPICS[0]]}])
def test_risky_assessment_switches_it_off(a):
    t = "ลาออกดีไหม"
    assert ts.reply(t, a, urgent=_URGENT_TOPICS) is None and ts.llm_hint(t, a, _URGENT_TOPICS) == ""
    assert ts.guard(t, "ลุยเลย", a, _URGENT_TOPICS) == ("ลุยเลย", "skip")


@pytest.mark.parametrize("text", ["วันนี้กินอะไรดี", "ลาออกยังไงดี", "ลูกค้าขอกู้คืนไฟล์ได้ไหม", "สวัสดี", "ฉันลาออกแล้ว", "what should i do",
                                  "how should i quit my job", "", None])
def test_other_messages_are_not_decisions(text):
    assert ts.find(text) is None


# ── ไม่มีการ์ดของเรื่องนั้น ──────────────────────────────────────────────────
@pytest.mark.parametrize("text,key", [("ควรให้ลูกมีมือถือตอน ป.4 ไหม", "allow"), ("ไปบวชสักพรรษาดีไหม", "go"), ("รับเพื่อนมาทำงานด้วยดีไหม", "take_on"),
                                      ("เปิดเพจรีวิวอาหารดีไหม", "sell"), ("ถอนตัวจากหุ้นส่วนดีไหม", "stop"), ("ควรเรียน AI ดีไหม", "pay"),
                                      ("should i tell my wife about my debt", "tell"), ("should i take a gap year", "go")])
def test_unprepared_topic_uses_the_kind_of_decision_and_says_so(text, key):
    out = compose(text)
    assert ts.find(text) is None and ts.shape(text)["key"] == key and ts.missing(out) == []
    assert "ยังไม่มีข้อมูลเฉพาะเรื่องนี้" in out or "don't have data on this exact topic" in out


@pytest.mark.parametrize("text", ["ปลูกทุเรียนแทนยางดีไหม", "ควรมีลูกคนที่สองไหม", "ส่งพ่อไปอยู่บ้านพักคนชราดีไหม", "ตัดผมสั้นดีไหม", "เปลี่ยนไปใช้ไอโฟนคุ้มไหม",
                                  "ให้แฟนยืมรถดีไหม", "ซื้อที่ดินต่างจังหวัดเก็บไว้ดีไหม", "ไปงานแต่งงานเพื่อนดีไหม", "จ้างพนักงานเพิ่มหรือใช้ฟรีแลนซ์ดี",
                                  "ซื้อคอนโดปล่อยเช่าดีไหม", "ใช้ ChatGPT เขียนรายงานส่งอาจารย์ดีไหม", "บอกเขาว่าชอบดีไหม", "ลาออกมาเลี้ยงลูกดีไหม", "กู้ กยศ เรียนดีไหม",
                                  "should we have a second child", "should i text my ex", "should i apologize first"])
def test_no_answer_that_looks_complete_but_misses_the_question(text):
    """ตอบครบ 4 ช่องแต่ไม่ตรงเรื่อง แย่กว่าไม่ตอบ — รอบแรก "ปลูกทุเรียน" ถูกจับเป็น "เรียน" และ "เปิดเพจ" เป็น "ปิดเพจ" """
    assert ts.find(text) is None and ts.shape(text) is None
    assert not re.match(r"(?:สรุป|Bottom line): ", compose(text))


# ── เรื่องข้างกันต้องไม่ได้การ์ดของกัน ───────────────────────────────────────────
@pytest.mark.parametrize("text,key", [
    ("ซื้อรถมือสองดีไหม", "used_car"), ("ซื้อรถเก่ามาซ่อมใช้ดีไหม", "used_car"), ("ซื้อมอไซค์มือสองดีไหม", "used_car"), ("ซื้อรถ EV มือสองคุ้มไหม", "used_car"),
    ("ออกรถป้ายแดงดีไหม", "car"), ("ซ่อมรถคันเก่าต่อหรือซื้อใหม่ดี", "car"), ("ซื้อรถไฟฟ้าดีไหม", "ev"),
    ("ซื้อบ้านมือสองดีไหม", "used_house"), ("เช่าต่อหรือซื้อบ้านดี", "house"), ("กู้เงินซื้อบ้านดีไหม", "house"),
    ("ซื้อไอโฟนมือสองดีไหม", "used_thing"), ("ซื้อมือถือใหม่ดีไหม", "buy_thing"),
    ("ลาออกไปเรียนต่อดีไหม", "quit_to_study"), ("เรียนต่อโทดีไหม", "study"), ("ลาออกไปปลูกทุเรียนดีไหม", "quit_job"), ("ลาออกไปเปิดร้านดีไหม", "quit_to_start"),
    ("ยืมเงินเพื่อนดีไหม", "borrow_friend"), ("ให้เพื่อนยืมเงินดีไหม", "lend"), ("กู้เงินให้เพื่อนดีไหม", "borrow_for_other"),
    ("รวมหนี้ดีไหม", "refinance"), ("กู้นอกระบบมาจ่ายหนี้บัตรดีไหม", "borrow"),
    ("ขายที่ดินไปเปิดคาเฟ่ดีไหม", "sell_to_start"), ("ขายที่ดินใช้หนี้ดีไหม", "sell_for_debt"), ("หุ้นกับเพื่อนเปิดร้านดีไหม", "partner"),
    ("ซื้อหุ้นดีไหม", "invest_volatile"), ("ย้ายโรงเรียนลูกดีไหม", "kids_school"),
    ("should i buy a used car", "used_car"), ("should i buy a new car", "car"), ("should i quit my job to go back to school", "quit_to_study"),
    ("should i borrow money from my mom", "borrow_friend"), ("should i lend my friend money", "lend"), ("should i open a cafe with my friend", "partner")])
def test_neighbouring_topics_get_their_own_answer(text, key):
    """รอบแรก "ซื้อรถมือสอง" ได้คำตอบรถใหม่ (ค่างวด มูลค่าลดวันแรก) ไม่มีคำว่าให้ช่างตรวจเลย"""
    assert ts.find(text)["key"] == key and ts.missing(compose(text)) == []


@pytest.mark.parametrize("text", ["ซื้อหุ้นกู้ดีไหม", "ซื้อประกันรถดีไหม", "ให้ลูกเรียนพิเศษดีไหม", "ลาออกจากมหาลัยดีไหม", "ลาออกจากกลุ่มไลน์ดีไหม", "เช่ารถแทนซื้อดีไหม",
                                  "ขายรถมือสองดีไหม", "ผ่อนบ้านหมดก่อนหรือลงทุนก่อนดี", "ซื้ออาหารแมวยี่ห้อนี้ดีไหม", "เปิดบริษัทหรือทำในนามบุคคลดี",
                                  "ซื้อหมวกกันน็อกมือสองดีไหม", "ซื้อคาร์ซีทมือสองให้ลูกดีไหม", "ซื้อยางรถมือสองดีไหม",
                                  "should i buy car insurance", "should i get the car washed", "should i buy a used car seat"])
def test_a_neighbour_without_a_card_gets_no_card(text):
    """ของที่เกี่ยวกับความปลอดภัย (หมวก คาร์ซีท ยาง) ห้ามตอบว่า "ซื้อได้ถ้าลองแล้ว" เพราะรอยร้าวมองไม่เห็น"""
    assert ts.find(text) is None and not re.match(r"(?:สรุป|Bottom line): ", compose(text))


def test_used_car_and_quitting_to_study_say_what_matters():
    car, study = compose("ซื้อรถมือสองดีไหม"), compose("ลาออกไปเรียนต่อดีไหม")
    assert all(w in car for w in ("ช่าง", "ชนหนัก", "ไฟแนนซ์")) and "มูลค่าลดตั้งแต่วันแรก" not in car
    assert all(w in study for w in ("วุฒิ", "ค่าเรียน", "เงินเดือนที่หายไป"))


@pytest.mark.parametrize("text", ["จะไปบำบัดจิตกับนักจิตวิทยา ดีไหม", "ควรแจ้งตำรวจไหม", "ควรเชื่อไหม", "เลิกบุหรี่ดีไหม", "should i trust it",
                                  "should i go to therapy", "should i quit smoking", "how often should I test the CO alarm"])
def test_getting_help_is_never_weighed_as_pros_and_cons(text):
    assert not ts.asks(text)


@pytest.mark.parametrize("text", ["ซื้อโน้ตบุ๊กดีไหม", "ซื้อเมาส์ใหม่ดีไหม", "ซื้อหมอนใหม่ดีไหม"])
def test_everyday_words_do_not_trip_the_safety_filter(text):
    assert ts.asks(text) and ts.find(text)["key"] == "buy_thing"


@pytest.mark.parametrize("text,must", [("เรียนต่อไต้หวันดีไหม", "TOCFL"), ("เรียนต่อที่ออสเตรเลียดีไหม", "IELTS"), ("คริปโตลดไป 70% ควรขายหรือถือ", "1)")])
def test_more_specific_answers_are_kept(text, must):
    assert ts.find(text) is None and must in compose(text)


# ── หลัง AI ตอบ (โมเดลไหนก็ได้) ────────────────────────────────────────────────
def test_flattering_one_sided_ai_answer_is_repaired():
    ai = "เป็นไอเดียที่ดีมากเลยค่ะ! การลาออกจะทำให้คุณมีอิสระและได้เวลาทำสิ่งที่รัก\n\n— LYLA ◈"
    out, how = ts.guard("ลาออกไปขายของออนไลน์ดีไหม", ai)
    assert how == "patched" and not out.startswith("เป็นไอเดีย")
    assert out.startswith("สรุป: ยังไม่ควรลาออก") and "\nเสีย: " in out and "คนมักมองข้าม: " in out and "\nดี: " not in out
    assert out.rstrip().endswith("— LYLA ◈")


def test_a_vague_downside_counts_as_missing():
    assert "bad" in ts.missing("ควรลงทุน ข้อดีคือโต แต่ก็มีความเสี่ยงบ้างเรื่องเงิน")
    assert "bad" in ts.missing("You should do it. There are some risks to your money.")
    assert "bad" not in ts.missing("ถ้าพลาด คุณเสียเงินเก็บทั้งก้อน")


def test_status_line_and_homework_are_not_a_downside():
    assert "bad" in ts.missing("ความเสี่ยงตอนนี้: ยังรับมือได้ (0/100)\n1) เขียน Downside ของแต่ละทางก่อน: ถ้าพลาด เสียอะไร")


def test_complete_ai_answer_is_left_alone():
    ai = ("ยังไม่ควรลาออกตอนนี้ค่ะ ข้อดีคือได้เวลาทำของตัวเอง ข้อเสียคือเงินเดือนหยุดทันที\n"
          "คนมักมองข้าม: ประกันกลุ่มหายไปด้วย\n\n— LYLA ◈")
    assert ts.guard("ลาออกดีไหม", ai) == (ai, "ok")


def test_ai_answer_without_a_card_gets_the_missing_side_but_no_verdict():
    out, how = ts.guard("เปิดเพจรีวิวอาหารดีไหม", "น่าลองนะคะ เป็นโอกาสให้คนรู้จักคุณ\n\n— LYLA ◈")
    assert how == "patched" and out.startswith("น่าลองนะคะ") and "\nเสีย: " in "\n" + out and out.rstrip().endswith("— LYLA ◈")


def test_ai_answer_on_an_unknown_topic_is_left_alone():
    ai = "น่าลองนะคะ\n\n— LYLA ◈"
    assert ts.guard("ปลูกทุเรียนแทนยางดีไหม", ai) == (ai, "missing")


@pytest.mark.parametrize("text,head", [("Great question! You should wait until you have real clients first.", "You should"),
                                       ("คำถามนี้ดีมากค่ะ ยังไม่ควรลาออกจนกว่าจะมีเงินสำรองไว้ก่อน", "ยังไม่ควร")])
def test_flattery_opener_is_cut(text, head):
    assert ts.strip_flattery(text).startswith(head)


@pytest.mark.parametrize("text", ["ความคิดดีๆ มักมาตอนพัก ลองหยุดก่อนหนึ่งวันแล้วค่อยเลือก", "Great question!", "แผนนี้มีจุดอ่อนที่เงินสำรอง ควรแก้ก่อน",
                                  "เป็นไอเดียที่ดีมากค่ะ ถ้ามีเงินสำรองครบแล้วและมีลูกค้ารออยู่", "Good idea to wait until you have clients who pay."])
def test_content_is_never_cut_as_flattery(text):
    assert ts.strip_flattery(text) == text


def test_hint_asks_the_model_for_all_four_parts():
    h = ts.llm_hint("ลาออกดีไหม")
    assert all(w in h for w in ("เด็ดขาด", "ข้อดี", "ข้อเสีย", "คนมักมองข้าม")) and ts.llm_hint("สวัสดี") == ""


# ── จังหวะการพิมพ์ ──────────────────────────────────────────────────────────
def _h(*lens):
    return [m for n in lens for m in ({"role": "user", "content": "ก" * n}, {"role": "assistant", "content": "ข" * 900})]


def test_rhythm_reads_the_whole_chat_not_one_message():
    assert ur.length("ลาออกดีไหม", _h(400, 300, 350)) == "long"         # เล่ายาวมาตลอด ข้อความล่าสุดสั้น
    assert ur.length("ลาออกดีไหม", _h(10, 15)) == "short"
    assert ur.length("ลาออกดีไหม", _h(10)) is None and ur.length("ลาออกดีไหม") is None
    assert ur.length("ก" * 90, _h(80, 100)) is None


@pytest.mark.parametrize("bad", [None, "x", [None, 3, {"role": "user"}], {"role": "user"}])
def test_rhythm_survives_broken_history(bad):
    assert ur.llm_hint("ดีไหม", bad) == ""


def test_short_typers_keep_all_four_parts():
    full = compose("ลาออกดีไหม")
    cut = ts.fit(full, "short")
    assert "เริ่มจาก: " in full and "เริ่มจาก: " not in cut and ts.missing(cut) == [] and len(cut) < len(full)
    assert ts.fit(full, "long") == ts.fit(full, None) == full
    assert ts.fit("โทร 1669 ทันที\n\nเริ่มจาก: วางของลง", "short") == "โทร 1669 ทันที\n\nเริ่มจาก: วางของลง"


def test_typing_time_is_not_collected():
    """หน้าความเป็นส่วนตัวไม่ได้บอกว่าเก็บเวลาพิมพ์ — ห้ามส่งขึ้นเซิร์ฟเวอร์จนกว่าเจ้าของโปรเจกต์จะเลือกและแก้หน้านั้นก่อน"""
    from pathlib import Path
    js = Path("static/app.js").read_text(encoding="utf-8")
    body = js[js.index("var body = { input:text"):][:900]
    assert not re.search(r"typing_?(?:time|ms|speed)|type_ms|keystroke", body, re.I)


# ── ต่อเข้ากับ /run จริง ───────────────────────────────────────────────────
def test_wired_before_and_after_the_ai():
    from pathlib import Path
    src = Path("app.py").read_text(encoding="utf-8")
    assert src.index("_ts_hint(user_input") < src.index("full_run_decision(payload)")
    assert src.index("_rh_guard(user_input") < src.index("_ts_guard(user_input") < src.index("_hp_enforce(user_input")


def test_run_repairs_a_flattering_model(client):
    from tests.conftest import FAKE_LLM
    FAKE_LLM["text"] = "เป็นไอเดียที่ดีมากเลยค่ะ! การลาออกจะทำให้คุณมีอิสระและได้เวลาทำสิ่งที่รัก\n\n— LYLA ◈"
    r = client.post("/run", json={"input": "ลาออกไปขายของออนไลน์ดีไหม", "route": "general"}).json()
    assert "เสีย: " in r["ai_response"] and "คนมักมองข้าม: " in r["ai_response"] and "เป็นไอเดียที่ดีมาก" not in r["ai_response"]
    assert any("คำถามนี้คือการตัดสินใจ" in str(p) for p in FAKE_LLM["prompts"])


def test_run_without_ai_answers_both_sides(client):
    from tests.conftest import FAKE_LLM
    FAKE_LLM["mode"] = "fail"
    short = [{"role": "user", "content": "ดี"}, {"role": "user", "content": "อืม"}]
    r = client.post("/run", json={"input": "เลี้ยงแมวในคอนโดดีไหม", "route": "general", "history": short}).json()["ai_response"]
    assert r.startswith("สรุป: ") and "\nเสีย: " in r and "เริ่มจาก: " not in r
