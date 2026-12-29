"""อริยสัจ 4 ต้องเห็นจากเรื่องจริงก่อนมรรค 8 — เจ้าของโปรเจกต์: "ต้องรู้เห็นความเป็นจริงอย่างอริยสัจสี่แจ่มแจ้งก่อน ไม่งั้นมรรค 8 ไม่ตรง"
เดิมขั้นอริยสัจ 4 เป็นแม่แบบเดียวกันทุกข้อความ ("ทุกข์ = ปัญหาจริงในประโยคเดียว · …") ระบบไม่ได้เห็นทุกข์ของเรื่องไหนเลย"""
import pytest

from core.kernel_voice import compose
from ENGINE.ariya_sacca import UNCLEAR, four_truths
from ENGINE.bodhipakkhiya_engine import guardian_check

HS = {"entropy": 40, "resource": 50, "stability": 60}


@pytest.mark.parametrize("text,dukkha", [
    ("นอนไม่หลับมาหลายวันแล้ว ทำยังไงดี", "นอนไม่หลับ"),
    ("หนี้บัตรเครดิต 50000 ผ่อนไม่ไหว", "หนี้"),
    ("จะโกหกลูกค้าเพื่อปิดการขาย", "พูดไม่จริง"),
    ("ตำรวจโทรมาบอกให้โอนเงินไปบัญชีปลอดภัย", "มิจฉาชีพ"),
    ("แมวหายไป 2 วันแล้ว", "สัตว์เลี้ยงหาย"),
])
def test_each_story_gets_its_own_suffering(text, dukkha):
    assert dukkha in four_truths(text)["dukkha"]


def test_not_one_template_for_everything():
    seen = {four_truths(t)["dukkha"] for t in ("นอนไม่หลับมาหลายวันแล้ว", "หนี้บัตรเครดิต 50000 ผ่อนไม่ไหว",
                                               "จะโกหกลูกค้าเพื่อปิดการขาย", "แมวหายไป 2 วันแล้ว")}
    assert len(seen) == 4


def test_users_own_because_is_the_cause_first():
    t = four_truths("อยากลาออกเพราะหัวหน้าด่าทุกวัน")
    assert t["samudaya"] == "หัวหน้าด่าทุกวัน" and t["own"] and t["clear"]


def test_unknown_is_said_not_guessed():
    t = four_truths("วันนี้อากาศดี")
    assert t["dukkha"] == UNCLEAR and not t["clear"]


def test_path_is_the_first_step_of_the_real_answer():
    text = "หนี้บัตรเครดิต 50000 ผ่อนไม่ไหว"
    assert "1) " + four_truths(text)["magga"] in compose(text)


def test_right_view_stands_on_the_truths():
    note = lambda t: {x["name"]: x["note"] for x in guardian_check(t, HS)["layers"][-1]["items"]}["สัมมาทิฏฐิ"]
    assert note("อยากลาออกเพราะหัวหน้าด่าทุกวัน") == "เห็นทุกข์และเหตุชัด"
    assert "เหตุยังไม่ชัด" in note("แมวหายไป 2 วันแล้ว")


def test_truths_reach_the_ai_and_the_panel(client, monkeypatch):
    from core.king_diadem_core import quick_assess
    assert "ทุกข์=หนี้มากกว่ากำลังผ่อน" in quick_assess("หนี้บัตรเครดิต 50000 ผ่อนไม่ไหว", HS)["wise_ctx"]
    monkeypatch.setenv("KD_AI", "off")
    d = client.post("/run", json={"input": "หนี้บัตรเครดิต 50000 ผ่อนไม่ไหว"}).json()
    assert d["ariya"]["dukkha"] == "หนี้มากกว่ากำลังผ่อน"
    from tests._front import front_page
    assert "h + ariyaHTML(t) + maggaHTML(t)" in front_page()          # เห็นทุกข์ก่อน แล้วค่อยมรรค


@pytest.mark.parametrize("q,want", [
    ("สัมมาสมาธิคืออะไรนะ", "ตั้งใจมั่น"), ("อริยสัจ 4 คืออะไร", "สมุทัย"), ("อธิบายมรรค 8 หน่อย", "ศีล"),
    ("ไตรลักษณ์หมายถึงอะไร", "อนิจจัง"), ("ทางสายกลางคืออะไร", "สุดโต่ง"),
])
def test_dharma_questions_answered_without_ai(q, want):
    assert want in compose(q).split("\n")[0]


def test_sleepless_many_days_gets_the_sleep_answer():
    assert compose("นอนไม่หลับมาหลายวันแล้ว ทำยังไงดี").startswith("ไม่ได้นอนหลายวัน")


# ── ปรัชญาปารมิตาหฤทัยสูตร (เจ้าของโปรเจกต์มอบฉบับที่ตรวจกับต้นฉบับสันสกฤตแล้ว) ──
@pytest.mark.parametrize("q,want", [
    ("คะเต คะเต แปลว่าอะไร", "ไปถึงฝั่งแล้ว"), ("ความว่างคืออะไร", "ไม่ได้แปลว่าไม่มีอะไรเลย"),
    ("ขันธ์ 5 คืออะไร", "เวทนา"), ("หฤทัยสูตรคืออะไร", "ไม่หวาดกลัว"),
])
def test_heart_sutra_terms(q, want):
    assert want in compose(q).split("\n")[0]


def test_mantra_uses_the_corrected_reading():
    """ใช้ "โพธิ สวาหา" ตามสันสกฤต (bodhi svāhā) ไม่ใช่ "โบดิซัวฮา" ของบทที่ถอดผ่านสำเนียงจีน"""
    out = compose("คะเต คะเต แปลว่าอะไร")
    assert "ปาระสังคะเต โพธิ สวาหา" in out and "โบดิซัวฮา" not in out


def test_truths_are_a_guide_not_a_verdict():
    """หฤทัยสูตร: "ไม่มีทุกข์ สมุทัย นิโรธ มรรค" — อริยสัจ 4 ก็ว่าง ใช้ข้ามฟาก ไม่ใช่สิ่งที่ยึด"""
    from ENGINE.ariya_sacca import llm_hint
    assert "ห้ามตีตราผู้ใช้" in llm_hint(four_truths("หนี้บัตรเครดิต 50000 ผ่อนไม่ไหว"))
    from tests._front import front_page
    assert "ไม่ใช่คำตัดสิน" in front_page()


# ── ทุกภาษา (เจ้าของโปรเจกต์: "งานอริยสัจสี่ต้องครอบคลุมทุกภาษานะ") ──
@pytest.mark.parametrize("text,dukkha", [
    ("I cannot pay my credit card debt", "หนี้"), ("my cat is missing since yesterday", "สัตว์เลี้ยงหาย"),
    ("I can't sleep for days", "นอนไม่หลับ"), ("Thinking about the war, should we prepare?", "สงคราม"),
])
def test_english_messages_are_seen_too(text, dukkha):
    assert dukkha in four_truths(text)["dukkha"]


def test_own_words_kept_in_any_language():
    t = four_truths("I want to quit because my boss yells every day")
    assert t["own"] and t["samudaya"] == "my boss yells every day"


def test_unseen_story_asks_the_ai_to_see_the_truths_in_the_users_language():
    from ENGINE.ariya_sacca import llm_hint
    h = llm_hint(four_truths("Ich weiß nicht, was ich tun soll"))
    assert "เห็นอริยสัจ 4 ของเรื่องนี้ก่อน" in h and "ตอบในภาษาเดียวกับผู้ใช้" in h


def test_every_truth_label_is_translated():
    import pathlib
    from ENGINE.ariya_sacca import ROOT_TH, TRUTHS
    from tests._front import i18n_source
    i18n = i18n_source()
    texts = {x for v in TRUTHS.values() for x in v if x} | set(ROOT_TH.values()) | {"ตามที่เล่า", "ยังไม่ชัด"}
    missing = [x for x in texts if f"'{x}':" not in i18n]
    assert not missing, missing


@pytest.mark.parametrize("text,dukkha", [
    ("失眠好几天了", "นอนไม่หลับ"), ("眠れない日が続いています", "นอนไม่หลับ"),
    ("No puedo dormir desde hace días", "นอนไม่หลับ"), ("Tôi mất ngủ nhiều ngày rồi", "นอนไม่หลับ"),
    ("빚을 못 갚아요", "หนี้"), ("Nợ thẻ tín dụng trả không nổi", "หนี้"),
    ("我的猫丢了", "สัตว์เลี้ยงหาย"), ("perdí mi perro", "สัตว์เลี้ยงหาย"), ("Con mèo bị lạc 2 ngày rồi", "สัตว์เลี้ยงหาย"),
    ("Tôi vừa chia tay người yêu", "ความสัมพันธ์"),
])
def test_suffering_is_seen_in_every_ui_language(text, dukkha):
    """หน้าเว็บมีจีน ญี่ปุ่น เกาหลี สเปน เวียดนาม — เดิมเห็นทุกข์ได้แค่ไทย/อังกฤษ ที่เหลือได้ "ยังไม่ชัด" หมด"""
    assert dukkha in four_truths(text)["dukkha"]


# ── เรื่องธรรมดาไม่ใช่ปัญหา (เจอตอนลองบนเว็บจริง 29 ธ.ค. 2026) ──
@pytest.mark.parametrize("text", [
    "จัดโต๊ะทำงานใหม่ควรเริ่มตรงไหนดี", "แต่งงานปีหน้าเริ่มยังไง", "ซื้อของขวัญวันเกิดให้แฟนอะไรดี",
    "สัมภาษณ์งานควรแต่งตัวยังไง", "เงินเดือนออกแล้วแบ่งเก็บยังไงดี", "เปิดร้านกาแฟเล็กๆ เริ่มยังไง",
    "พาพ่อแม่ไปเที่ยวที่ไหนดี", "อ่านหนังสือสอบยังไงให้จำได้", "อยู่คนเดียวทำกับข้าวอะไรดี", "เงินฝากประจำที่ไหนดอกเบี้ยดี",
    "How should I set up my new desk for work", "What should I get my wife for her birthday",
    "My boss is retiring, what gift is good", "Is it fun to travel alone", "What is national debt",
    "When did World War 2 start", "我想给女朋友买生日礼物", "彼女の誕生日プレゼントは何がいい", "Qué regalo le compro a mi novia",
])
def test_an_ordinary_question_is_not_called_a_problem(text):
    t = four_truths(text)
    assert t["dukkha"] == UNCLEAR and not t["seen"], t["dukkha"]


@pytest.mark.parametrize("text,dukkha", [
    ("หัวหน้าด่าทุกวัน อยากลาออก", "กดขี่"), ("ตกงานมาสามเดือนแล้ว", "งาน"), ("ตกงานตอนอายุสี่สิบห้า ทำไงดี", "งาน"),
    ("แฟนไม่คุยด้วยมาสามวันแล้ว ต้องง้อยังไง", "ความสัมพันธ์"), ("เงินไม่พอใช้ถึงสิ้นเดือน", "เงิน"),
    ("ร้านขาดทุนมาสามเดือน", "ธุรกิจ"), ("อยู่คนเดียวเหงามาก", "โดดเดี่ยว"),
    ("My wife left me", "ความสัมพันธ์"), ("I'm scared the war will reach us", "สงคราม"),
    # เล่าเรื่องหนักโดยไม่มีคำว่าทุกข์เลย ก็ยังต้องอ่านออก
    ("แต่งงานมาสิบปี ตอนนี้นอนแยกห้องกัน", "ความสัมพันธ์"), ("ภรรยาเก็บเสื้อผ้าออกจากบ้านไปแล้ว", "ความสัมพันธ์"),
    ("สมัครงานไปสามสิบที่ไม่มีที่ไหนเรียก", "งาน"), ("My girlfriend stopped replying to me", "ความสัมพันธ์"),
])
def test_real_trouble_is_still_seen(text, dukkha):
    assert dukkha in four_truths(text)["dukkha"]


@pytest.mark.parametrize("text", ["แฟนขู่ว่าถ้าเลิกจะฆ่า วันเกิดฉันเขาถือมีดมา", "ของขวัญวันเกิดแฟน เขาให้โอนค่าภาษีก่อนถึงจะได้รับพัสดุ"])
def test_a_gift_or_birthday_word_never_hides_danger(text):
    assert four_truths(text)["seen"]
