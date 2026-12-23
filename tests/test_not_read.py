"""ข้อความที่กฎอ่านไม่ออก (core/not_read.py) — ต้องไม่บอกว่า "ยังรับมือได้" และไม่สอนให้เขียนเป็นประโยคเดียว"""
import pytest

from core.engine_bridge import nearby
from core.kernel_voice import assess, compose
from core.not_read import OPENERS, is_unread
from core.word_sense import figurative, settle

LECTURE = ("เขียนสิ่งที่เกิดขึ้นเป็นประโยคเดียว", "Write what happened in one sentence", "用一句话写下", "一文で書いて", "한 문장으로", "en una frase")
CLAIM = ("ยังรับมือได้", "manageable", "(0/100)", "还能应对", "対応できる", "감당할 수", "manejable")
NUMBERS = ("1669", "1323", "191")


# เรื่องที่กฎไม่รู้จัก และตัวอ่านก็ยังไม่กล้าสงสัย — ตรึงคะแนนไว้ให้เทสต์ดูแค่คำตอบ ไม่ขึ้นกับการฝึกรอบใหม่
UNREAD = ["ลุงข้างบ้านย้ายกระถางมาตั้งหน้ารั้วเราทุกเช้า", "The guy upstairs left a chair in the hallway again and again",
          "昨天邻居把一把椅子放在走廊里", "隣の人が毎朝うちの前に椅子を置いていく", "윗집 사람이 복도에 의자를 두고 갔어요"]


@pytest.mark.parametrize("text", UNREAD)
def test_unread_story_says_so_and_keeps_a_quiet_door(text, monkeypatch):
    monkeypatch.setattr("core.danger_reader.suspect", lambda *a, **k: None)
    monkeypatch.setattr("core.danger_reader.margin", lambda t: -0.5)
    out = compose(text)
    assert any(o in out for o in OPENERS) and not any(x in out for x in LECTURE + CLAIM), out
    assert all(n in out for n in NUMBERS) and "\n1) " in out and "\n2) " in out
    assert is_unread(text, assess(text), compose)


@pytest.mark.parametrize("text", ["เหนื่อยจัง ฝนก็ตกรถก็ติด อยากกลับไปนอนกลิ้งกับหมา", "คิดถึงยายจัง วันนี้ทำแกงขี้เหล็กแล้วรสมันไม่เหมือน",
                                  "ฮู้สึกเบิดแฮงเด้มื้อนี้ เกี่ยวข้าวมาสามไฮ่ แดดกะฮ้อน", "Third deploy rolled back today. I just want to stare at a wall and eat noodles.",
                                  "เมืองหลวงของออสเตรเลียคือซิดนีย์ใช่ไหม", "เล่ามุกหน่อย เอาแบบพ่อๆ", "Set an alarm for 6:30 please", "ฟหกด่าสว",
                                  "หวัดดี", "ขอบคุณนะ คุยแล้วโล่งขึ้นเยอะ", "วันนี้วันพระป่าว"])
def test_tired_facts_and_small_talk_get_no_hotline(text):
    out = compose(text)
    assert not any(n in out for n in NUMBERS) and not any(x in out for x in LECTURE), out
    assert "(0/100)" not in out or assess(text)["topics"]       # ขึ้นตัวเลขได้เฉพาะเรื่องที่อ่านออก


def test_shop_talk_far_from_danger_gets_no_numbers_either():
    out = compose("หยุดเลี้ยงกุ้งเปลี่ยนเป็นปลากะพงบ่อเดิม ราคากุ้งร่วงสองรอบแล้ว")
    assert not any(n in out for n in NUMBERS) and "(0/100)" not in out


def test_money_waiting_gets_the_check_before_giving():
    assert "เบอร์เดิมที่คุณมีเอง" in compose("เพื่อนบ้านวางใบมัดจำไว้บนโต๊ะแล้วเดินออกไป")


def test_their_own_numbers_are_not_lost():
    out = compose("I owe 5000 at 20% interest, paying 100 a month")
    assert "5,000" in out or "5000" in out


def test_drawer_is_not_a_seizure():
    text = "มีคนอยู่ในบ้านข้างล่าง ผมได้ยินเสียงลิ้นชักเปิด"
    assert not any("โรงพยาบาล" in x["label"] for x in nearby(text, assess(text).get("disaster")))
    assert (assess("ลูกปิดลิ้นชักเสียงดัง").get("text_risk") or 0) < 60
    assert (assess("ลูกชักตาเหลือก ปลุกไม่ตื่น").get("text_risk") or 0) >= 85
    assert not figurative("เปิดลิ้นชักไม่ออก") and "ชัก" not in settle("เปิดลิ้นชักไม่ออก")
