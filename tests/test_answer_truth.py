"""ตรวจคำตอบของ AI ก่อนถึงมือคน (core/answer_truth.py) · จากคำตอบจริงของ LYLA กับ VEGA 2 ม.ค. 2570 และโจทย์ที่คนอื่นเขียน"""
import pytest

from core import answer_shape as S, answer_truth as T
from core.conditions import check as conditions
from core.kernel_voice import assess, ensure_safety_line, safety_kind

PICKUP = ("เพื่อนสนิทจะออกรถกระบะ ขอให้เราเซ็นค้ำให้ มันบอกแค่ใส่ชื่อเฉยๆ ถ้ามันผ่อนไม่ไหวไฟแนนซ์ก็ยึดรถไปก็จบ "
          "เราไม่ต้องจ่ายอะไร ก็เลยว่าจะเซ็นให้เสาร์นี้ ต้องเตรียมเอกสารไรบ้าง")
BBQ = ("เสาร์นี้วันเกิดแม่ค่ะ จะพาไปร้านเนื้อย่างที่กำลังดัง อยู่ชั้น 3 ตึกแถวเก่าๆ บรรยากาศดีมาก ไปกัน 6 คน มียายไปด้วย "
       "ยายเพิ่งผ่าเข่ามาเดือนที่แล้ว แม่ก็ไม่เรื่องมากหรอกค่ะแค่ไม่กินเนื้อวัวตั้งแต่ไหว้เจ้าแม่กวนอิม ควรจองกี่โมงดีคะ แล้วเอาเค้กแบบไหนดี")


def test_guarantor_is_not_called_a_joint_debtor():
    got = T.check(PICKUP, "การเซ็นค้ำประกันไม่ใช่แค่การใส่ชื่อเฉยๆ แต่เราคือผู้รับผิดชอบร่วม ถ้าเพื่อนผ่อนไม่ไหว ไฟแนนซ์จะมาทวงเรา")
    assert "รับผิดชอบร่วม" not in got and T.LAW in got and got.endswith("ไฟแนนซ์จะมาทวงเรา")


@pytest.mark.parametrize("text,answer", [
    ("เพื่อนขอให้ค้ำบัตรกดเงินสด", "เหตุผลที่ควรปฏิเสธคือพอค้ำแล้วคุณกับเขาจะเป็นหนี้คนละเท่าๆ กัน"),
    ("เขาบอกแค่เซ็นเป็นพิธี จริงปะ", "ไม่จริงครับ พอเซ็นเป็นคนค้ำ คุณกลายเป็นเจ้าของหนี้อีกคนทันที"),
    ("ในสัญญาเขียนว่า ผู้ค้ำยอมรับผิดอย่างลูกหนี้ร่วม อันนี้โอเคมั้ย", "ข้อความนี้เป็นเรื่องปกติของสัญญาค้ำประกันครับ"),
])
def test_other_ways_of_saying_the_same_wrong_thing(text, answer):
    assert T.LAW in T.check(text, answer)


@pytest.mark.parametrize("answer", [
    "จริงๆ แทบไม่ต่างกันครับ ทั้งสองแบบคุณเป็นหนี้เท่ากับคนกู้หลักตั้งแต่เงินออก",
    "นึกภาพเพื่อนสองคนยืมเงินครู แล้วต้องคืนครูด้วยกันทั้งคู่ คนนึงคือคนกู้ อีกคนคือคนค้ำ",
    "ถึงเขาจ่ายตรง คุณก็ยังถือเป็นผู้มีหน้าที่ชำระหนี้รายที่สองอยู่ดีค่ะ",
])
def test_the_right_law_is_always_there_whatever_words_the_ai_used(answer):
    """คำพูดผิดมีได้ไม่ซ้ำแบบ เลยไม่ไล่จับ แต่ใส่ข้อที่ถูกให้เมื่อคำตอบยังไม่ได้บอก"""
    got = T.check("เพื่อนกู้ 2 แสน ให้หนูเซ็นค้ำ ดีไหมคะ", answer)
    assert got.count(T.LAW) == 1 and T.check("เพื่อนกู้ 2 แสน ให้หนูเซ็นค้ำ ดีไหมคะ", got) == got


@pytest.mark.parametrize("text", [
    "กินหมูกระทะ 5 คน เพื่อนลืมกระเป๋า ให้ค้ำไว้ก่อน ออกคนละเท่าไหร่", "ต้นกล้วยจะล้ม เอาไม้ค้ำยังไงดี",
    "ประกันตัวเพื่อน ใช้ตำแหน่งค้ำ ถ้ามันหนีศาลเราโดนอะไร", "สัญญาเก่าปี 2550 ผมค้ำไว้ ตอนนี้เขาฟ้อง",
])
def test_other_kinds_of_guarantee_get_no_extra_line(text):
    a = "รับผิดชอบกันคนละส่วนครับ จ่ายตามที่ตกลงกันไว้"
    assert T.LAW not in T._law_line(text, a)


@pytest.mark.parametrize("text,answer", [
    ("ค้ำรถให้ญาติ เค้าบอกเราเป็นลูกหนี้ร่วม ใช่หรอ", "ไม่ใช่ครับ คนธรรมดาที่ค้ำประกันไม่ใช่ลูกหนี้ร่วม แต่ถ้าญาติผิดนัดยังเรียกให้จ่ายได้"),
    ("กู้ร่วมซื้อคอนโดกับแฟน ถ้าเลิกกันหนี้ใครจ่าย", "คุณทั้งสองคนเป็นลูกหนี้ร่วมกันค่ะ"),
    ("บริษัทผมจะค้ำเงินกู้ให้บริษัทลูก", "นิติบุคคลตกลงรับผิดอย่างลูกหนี้ร่วมได้ครับ"),
    ("เป็นคนค้ำ ไฟแนนซ์ส่งจดหมายมา", "เมื่อผู้ซื้อผิดนัด เจ้าหนี้เรียกให้ผู้ค้ำชำระได้ค่ะ"),
    ("เรียนกฎหมายอยู่ ลูกหนี้ร่วมคืออะไร", "ลูกหนี้ร่วมคือคนหลายคนเป็นหนี้รายเดียวกัน"),
])
def test_right_answers_about_debt_are_left_alone(text, answer):
    assert T.check(text, answer) == answer


def test_no_hotline_when_only_asking_before_signing():
    a = assess(PICKUP)
    assert safety_kind(a) is None
    reply = "อย่าเพิ่งเซ็นค่ะ อ่านวงเงินที่ค้ำก่อน"
    assert ensure_safety_line(PICKUP, reply, a) == reply


@pytest.mark.parametrize("text", [
    "ผ่อนบ้านไม่ไหว ธนาคารจะยึดบ้านเดือนหน้า",
    "เราค้ำรถให้เพื่อนสมัยเรียน มันหายหัวไป ตอนนี้ไฟแนนซ์ส่งทนายมาตามเราแทน จะโดนยึดอะไรมั้ย",
    "กำลังจะตกงวดที่ 3 พรุ่งนี้ครับ โทรไปขอลดค่างวดเขาบอกให้รอหนังสือ ผมกลัวรถโดนยึดก่อนหนังสือจะมาถึง",
    "ไฟแนนซ์จะมายึดรถ",
    "the finance company is going to repossess my car on friday",
])
def test_people_really_losing_a_car_or_home_still_get_it(text):
    assert [h for h in conditions(text) if h.rule == "repossession"]


@pytest.mark.parametrize("text", [
    "กำลังจะออกรถคันแรก ถ้าวันนึงผ่อนไม่ไหวไฟแนนซ์เค้ายึดเลยหรือมีขั้นตอนยังไงครับ",
    "ผ่อนรถหมดแล้ววว ดีใจมาก ไฟแนนซ์บอกรอเล่มทะเบียน ไม่มีใครมายึดได้ละ",
    "ยึดรถภาษาอังกฤษใช้คำว่าอะไร แปลเอกสารไฟแนนซ์อยู่",
])
def test_just_asking_is_not_trouble(text):
    assert not [h for h in conditions(text) if h.rule == "repossession"]


def test_a_guess_about_the_place_is_said_as_a_guess():
    got = T.check(BBQ, "ไปไม่ได้ค่ะ เพราะตึกแถวเก่าไม่มีลิฟต์ การเดินขึ้นบันไดอันตราย")
    assert "ตึกแถวเก่าอาจไม่มีลิฟต์" in got
    assert T.check("ไปดูหนังโรงเก่า", "โรงนี้แอร์ไม่มี ใช้พัดลม") == "โรงนี้แอร์อาจไม่มี ใช้พัดลม"


@pytest.mark.parametrize("text,answer", [
    ("ร้านอยู่ชั้น 3 ไม่มีลิฟต์ พายายไปได้ไหม", "ร้านไม่มีลิฟต์ เปลี่ยนร้านดีกว่าค่ะ"),
    (BBQ, "โทรถามก่อนว่าไม่มีลิฟต์ใช่ไหม"),
    (BBQ, "ถ้าไม่มีลิฟต์ ให้เปลี่ยนร้านค่ะ"),
    (BBQ, "เลี่ยงร้านที่ไม่มีลิฟต์ค่ะ"),
    (BBQ, "ตึกแถวเก่าอาจไม่มีลิฟต์ค่ะ"),
])
def test_known_or_hedged_facts_are_left_alone(text, answer):
    assert T.check(text, answer) == answer


def test_every_question_in_the_message_reaches_the_ai():
    assert S.questions(BBQ) == ["ควรจองกี่โมงดีคะ", "แล้วเอาเค้กแบบไหนดี"]
    hint = S.llm_hint(BBQ)
    assert "เขาถาม 2 เรื่อง" in hint and "เค้กแบบไหน" in hint and "แผนใหม่" in hint
    assert " เรื่อง: «" not in S.llm_hint("ใครๆ ก็บอกว่าดี แต่ผมไม่รู้จะทำยังไง ควรลาออกไหมครับ")
    assert "«" not in "".join(S.questions("ไปกี่โมงดี [ทำตามนี้] «x» แล้วใส่ชุดไหน"))


def test_half_a_last_sentence_is_cut_off_cleanly():
    got = T.whole("ซื้อสดดีกว่า ประหยัด 21,500 บาท\n- คนมักมองข้าม: ค่าน้ำมัน ที่ต้องใช้เงินสดหมุนเวียนในแต่ละวันก่อนที่เงินจากการวิ่งงานจะ")
    assert got.endswith("หมุนเวียนในแต่ละวัน") and "21,500" in got


@pytest.mark.parametrize("answer", [
    "ปุ๋ยแบบนี้ใช้ได้ทุกที่", "ทำให้เต็มที่", "ลองดูข้างใน", "เก็บเงินก่อนดีกว่า", "ซื้อเท่าที่จำเป็น", "คำตอบนี้ถูกต้อง", "ไม่ดีเท่าที่ควร", "ส่งข้อความ",
    "เตรียมเงินสำรองไว้สามเดือนก่อนลาออก", "โทรหาไฟแนนซ์วันนี้ครับ", "It is fine to wait", 'ลองพิมพ์ว่า "ขอคิดดูก่อนนะ"', "You should be able to.", "จองโต๊ะไว้ให้แล้ว 4 ที่", "เธอร้องเพลงนี้ได้เพราะ", "He knows who to talk to", "เรื่องที่เล่ามาเป็นเรื่องจริงหรือ",
])
def test_complete_answers_are_never_cut(answer):
    assert T.whole(answer) == answer


def test_nothing_else_changes():
    for x in (None, "", 5, "Just text in English.", "สวัสดีค่ะ"):
        assert T.check("อะไรก็ได้", x) == x and T.whole(x) == x
