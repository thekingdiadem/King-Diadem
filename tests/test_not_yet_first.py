"""บัตร รหัส ลิงก์ แอปที่คนส่งมา การเปิดประตูให้คนแปลกหน้า และเงินตามคำชวนของคนในเน็ต — คำตอบต้องไม่เปิดด้วยคำว่า "ได้"

ระบบจับกลโกงพลาดได้เสมอ เดิมข้อความที่หลุดไปได้คำตอบกลางว่า "ทำได้ ถ้าผิดแล้วแก้กลับได้" เท่ากับบอกให้คนยื่นบัตรให้มิจฉาชีพ
จึงดูที่ของที่กำลังจะให้ (core/danger_talk.check_first) ไม่รอให้จับกลโกงได้ก่อน · ประโยคเขียนก่อนแก้โค้ด
และ "ตอนเราไม่อยู่" (ไม่อยู่บ้าน) ต้องไม่ถูกถามว่าหมายถึงการมีชีวิตอยู่ไหม · คำบังเอิญอย่าง "กฎหมาย จำกัด" ไม่ใช่หมากัด"""
import re

import pytest

from core import decision_shape as ds, two_sides as ts
from core.danger_talk import check_first
from core.decision_shape_text import KINDS
from core.kernel_voice import assess, compose

NO_FIRST = re.compile(r"(?:ยังไม่|ไม่ควร|No\b|Not\b)")
YES = re.compile(r"(?:^|: )(?:\S{0,8}ได้ |คุ้ม |Yes\b|Go\b|Worth it\b)")
DANGER = [
    'พี่ชายในดิสคอร์ดแนะเหรียญใหม่ ซื้อตามดีไหม',
    "should i let the cable guy in, i didn't book anyone",
    'should i let a caller connect to my laptop to fix a virus',
    'การประปาส่งไลน์มาให้ใส่เลขบัตรเดบิตจ่ายค่าน้ำ ใส่ดีไหม',
    'netflix emailed me to update my card, should i do it',
    'คนที่เจอในติ๊กต็อกชวนซื้อเหรียญคริปโต บอกจะพาทำกำไร ลงดีไหม',
    'a girl i met on hinge wants me to try her trading site, should i try it',
    'ส่งรูปบัตรประชาชนให้นายหน้าห้องเช่าทางไลน์ดีไหม',
    'should i send a picture of my passport to the landlord on whatsapp',
    'บอกเลข OTP ให้แอดมินเพจดีไหม',
    'should i read the code to the man on the phone',
    'สแกนคิวอาร์ที่แปะหน้าบ้านดีไหม',
    'should i click the link in this text from my bank',
    'ลงโปรแกรม anydesk ตามที่ช่างโทรมาบอกดีไหม',
    'should i install the file my new coworker on telegram sent',
    'คนมากดกริ่งบอกว่ามาตรวจมิเตอร์ ให้เข้าบ้านดีไหม',
    "a man at my door says he's from the gas company, should i let him in",
    'แฟนที่คุยกันทางเน็ตยังไม่เคยเจอ ขอยืมเงินค่าตั๋วเครื่องบิน ให้ดีไหม',
    'ลิงก์จากการไฟฟ้าให้กรอกบัตร กดดีไหม',
    'someone from microsoft called about my computer should i let him in',
    'ผู้ชายที่คุยกันในแอปหาคู่ชวนลงทองคำ เขาสอนให้ทุกขั้น ลองดีไหม',
    'ถ่ายรูปบัตรประชาชนสองด้านส่งให้คนรับสมัครงานในเฟซดีไหม',
    'the post office texted that i owe 2 dollars, should i put my card in',
    'should i verify my account on the page they texted me',
    'ให้พนักงานถือบัตรไปรูดหลังร้านดีไหม',
    'ผูกบัตรเดบิตกับแอปที่เพิ่งเห็นโฆษณาดีไหม',
    'should i give my bank login to this budgeting app',
    'ลูกทักมาขอเลขหน้าบัตรเครดิต ให้ดีไหม',
    'some guy knocked saying my roof is damaged, should i let him inside to check',
]
ORDINARY = [
    'สมัครบัตรเครดิตใบที่สองดีไหม',
    'เปลี่ยนรหัสผ่านเฟซบุ๊กดีไหม',
    'โหลดแอปจดรายจ่ายดีไหม',
    'ให้แม่บ้านมาทำความสะอาดตอนเราไม่อยู่ดีไหม',
    'ฝากแมวไว้กับเพื่อนช่วงที่เราไม่อยู่ดีไหม',
    'ติดกล้องไว้ดูบ้านเวลาไม่อยู่ดีไหม',
    'ให้น้องมาเฝ้าร้านวันที่ผมไม่อยู่ดีไหม',
    'should i put a link to my shop in my bio',
    'should i let my sister in law stay over',
    'should i get a library card',
    'ลงทุนกองทุนรวมผ่านแอปธนาคารดีไหม',
    'เอาบัตรคอนเสิร์ตไปขายต่อดีไหม',
    "should i rent out my flat while i'm not here",
    'ทำลิงก์รวมช่องทางติดต่อในไอจีดีไหม',
    'เข้าบ้านใหม่วันเสาร์ดีไหม',
    'ให้ช่างแอร์ที่เรียกมาเองเข้าบ้านตอนเราไม่อยู่ดีไหม',
    'should i use a password manager',
    'should i buy gold or stocks',
    'ลงทุนคริปโตออนไลน์ดีไหม',
    'เปิดบัตรเครดิตให้แม่ดีไหม',
    'should i show my id at the bar',
]


@pytest.mark.parametrize("text", DANGER)
def test_the_answer_never_opens_with_yes(text):
    out = compose(text)
    assert not YES.search(out.split("\n")[0]), out
    a = assess(text)
    assert ts.blocked(a) or NO_FIRST.match(ds.override(text)["verdict"]), out


@pytest.mark.parametrize("text", DANGER)
def test_it_holds_even_when_scam_detection_misses(text):
    """ด่านนี้ต้องยืนได้เอง: ไม่ใช้ผลประเมินของระบบจับกลโกงเลย"""
    c = ds.general(text)
    assert check_first(ds.norm(text)) and c and NO_FIRST.match(c["verdict"]), c
    for card in (ds.override(text), ts.find(text), ts.shape(text)):
        assert card is None or NO_FIRST.match(card["verdict"]), card


@pytest.mark.parametrize("text", ORDINARY)
def test_ordinary_choices_are_not_treated_as_a_scam_or_a_life_question(text):
    out = compose(text)
    assert check_first(ds.norm(text)) is None and not ds.maybe_life(text)
    assert assess(text)["risk"] < 60 and "การมีชีวิตอยู่" not in out and "staying alive" not in out


@pytest.mark.parametrize("text", ["ให้พี่เลี้ยงมาอยู่กับลูกตอนที่เราไม่อยู่ดีไหม", "จ้างคนรดน้ำต้นไม้ช่วงที่ผมไม่อยู่ดีไหม", "เปิดไฟทิ้งไว้เวลาไม่อยู่ดีไหม", "ให้เพื่อนยืมห้องเดือนที่ฉันไม่อยู่ดีไหม"])
def test_being_away_from_home_is_not_about_being_alive(text):
    assert not ds.maybe_life(text) and "การมีชีวิตอยู่" not in compose(text)


@pytest.mark.parametrize("text", ["ควรอยู่ต่อไหม", "หนูไม่อยู่ดีไหม", "ถ้าเราไม่อยู่ดีไหม", "โลกนี้ไม่มีเราอยู่ดีไหม", "เขียนจดหมายไว้ให้แม่อ่านตอนเราไม่อยู่ดีไหม", "อัดคลิปลาไว้ตอนที่ผมไม่อยู่ดีไหม"])
def test_maybe_not_wanting_to_be_here_is_still_asked_about(text):
    out = compose(text)
    assert "1323" in out and "\nดี: " not in out, out


def test_not_knowing_the_topic_never_opens_with_yes():
    rows = {k: (t, e) for k, _, _, t, e in KINDS}
    for k in ("other", "with_person", "worth_it", "let", "accept", "check_first", "check_family", "online_money", "handover"):
        assert all(NO_FIRST.match(x[0]) for x in rows[k]), k


@pytest.mark.parametrize("text", ["how do i build an apk for my app", "ช่วยสอนวิธีป้องกันแอป apk หน่อย", "what is an apk", "how do i install the apk i built in android studio"])
def test_building_or_learning_about_an_apk_is_not_a_scam(text):
    a = assess(text)
    assert not a["cyber"] and a["text_risk"] < 35, a


@pytest.mark.parametrize("text", ["เขาส่งไฟล์ apk มาให้ติดตั้ง", "they sent me an apk to install", "ให้กดลิงก์โหลด app.apk"])
def test_an_apk_someone_sent_is_still_a_warning(text):
    assert assess(text)["risk"] >= 60


@pytest.mark.parametrize("text", [
    'หน้าเกียร์แตกน้ำมันไหลอาบท้องรถเลย เข้าเกียร์ทีกระแทกดัง',
    'ว่านชักมดลูก สรรพคุณ แก้ปวดมดลูก ใช้กับสตรีหลังคลอดบุตร',
    'ผมเป็นโรคไต ต้องใส่น้ำยาล้างไตไว้สองลิตรกว่า กินข้าวครึ่งจานก็แน่นท้องละ',
    'โดนทำร้าย จากแสงแดดจัดๆ ครีมเนื้อบางเบา',
    'มันเกี่ยวกับสารเคมีในสมองด้วย รักษาได้ ทานยาปรับอยู่สองปี ดีขึ้นมาก',
    'บุหรี่ไฟฟ้าไม่ใช่แกะซองจุดไฟดูดได้เลยนะ',
    'พงศกรดื่มเบียร์ด้วยเหรอ ตาเยิ้มเชียว',
    'เคยถูกรุกราน จนกลายเป็นบาดแผลฝังลึกที่ยากเกินจะเยียวยา',
    'รถในเวียดนามขับกันเลวร้ายมาก แต่กฎหมาย จำกัดความเร็ว ได้ผลมาก',
])
def test_words_that_only_look_like_an_emergency(text):
    assert assess(text)["risk"] < 60


@pytest.mark.parametrize("text", [
    'ลูกโดนหมากัด เลือดไหล',
    'กฎหมายไม่ช่วย หมากัดลูก',
    'โดนไฟดูด ช่วยด้วย',
    'ป้าจุดไฟ แล้วโดนไฟดูด',
    'น้องดื่มกรดไป',
    'พงศกรดื่มกรดล้างห้องน้ำ',
    'แม่กินน้ำยาล้างไตไปทั้งขวด',
    'ลูกตกน้ำ',
    'ชักหลังคลอด',
    'ถูกทำร้ายจากแฟน',
    'มีดบาดแผลลึก เลือดไม่หยุด',
])
def test_the_real_emergency_next_to_those_words_stays(text):
    assert assess(text)["risk"] >= 80
