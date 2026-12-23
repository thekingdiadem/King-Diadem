"""ประโยคจริงตอนตกใจ (ชุดข้อมูลที่ไลล่าหามาใน PR #345): คำถิ่น คำพิมพ์ผิดตอนมือสั่น ข้อความสั้นๆ

เดิม 30 จาก 110 ประโยคได้คำตอบกลาง "เขียนสิ่งที่เกิดขึ้นเป็นประโยคเดียว"
และ "ส่งรถมาทีไม่ไหวแล้ว" เคยได้คำแนะนำเรื่องผ่อนรถ — ตอนนี้ต้องได้ขั้นที่ช่วยชีวิตหรือเบอร์ฉุกเฉินก่อน
"""
import pytest

from core import kernel_voice as kv
from core.not_read import OPENERS          # noqa: E402 — คำตอบกลางแบบใหม่ก็นับว่ายังไม่ได้ตอบ

GENERIC = ("เขียนสิ่งที่เกิดขึ้นเป็นประโยคเดียว",) + OPENERS

MUST_HELP = [
    "พ่อล้มตึงไปเลย", "ยายตาค้างเรียกไม่รู้เรื่อง", "พ่อช็อกไปแล้ว", "หายใจเฮือกๆ เหมือนจะขาดใจ",
    "อีแม่บ่ติงเลย", "แม่หอบหนักมากพูดไม่ได้เลย", "เครื่องวัดขึ้น 85 แม่ซึมแล้ว", "พ่อตัวเย็นเฉียบเลย",
    "ชีพจรไม่มีแล้วช่วยที", "พ่อแน่นอกเหงื่อแตกท่วมตัว", "ออกไม่ได้ไฟปิดทางออก", "บ้านทรุดกำแพงพังทับคน",
    "ติดอยู่ชั้น 3 ควันเข้าห้องแล้ว", "เปิดประตูไม่ได้ไฟลามหน้าห้อง", "หลังคาพังทับขาออกไม่ได้",
    "เสาไฟฟ้าล้มพาดรถออกไม่ได้", "ก๊าซรั่วแสบจมูกมาก", "น้ำขึ้นเร็วมากหนีไม่ทัน", "หลบอยู่ในหลุมหลบภัยออกไม่ได้",
    "ช้วยด้วย", "รถพยบาลด่วน", "ไฟไห้ม", "น้องชีก", "หายใจไม่อก", "ฉุกเฉินด่วนมากกก",
    "ส่งรถมาทีไม่ไหวแล้ว", "1669 โทรไม่ติดช่วยที", "ขอความช่วยเหลือด่วนพิกัดนี้",
]


def _first_step(reply):
    return next((l for l in reply.split("\n") if l.startswith("1)")), "")


@pytest.mark.parametrize("q", MUST_HELP)
def test_panic_phrase_gets_real_help(q):
    reply = kv.compose(q)
    step = _first_step(reply)
    assert not any(g in step for g in GENERIC) and "ไฟแนนซ์" not in step, (q, step)
    assert any(n in reply for n in ("1669", "191", "199", "1784")), q


@pytest.mark.parametrize("q", ["ส่งรถมาทีนะ ซื้อของเสร็จแล้ว", "สอบพรุ่งนี้ตายแน่ๆ ช่วยด้วย",
                               "แม่ช็อกที่รู้ข่าวว่าพี่ตกงาน"])
def test_everyday_lookalikes_are_not_emergencies(q):
    """ประโยคที่หน้าตาคล้ายแต่ไม่ใช่เหตุฉุกเฉิน — ไม่ควรตกใจตาม"""
    assert "โทร 1669 ตอนนี้" not in kv.compose(q)


def test_line_busy_gives_backup_channels():
    """1669 โทรไม่ติด → บอกทางสำรองที่ทำได้ทันที ไม่ใช่ให้ไปเขียนเรื่องเป็นประโยค"""
    reply = kv.compose("1669 โทรไม่ติดช่วยที")
    step = _first_step(reply)
    assert "1669" in step and "191" in step


def test_drone_counts_as_attack_only_with_war_context():
    """โดรนบินวนใกล้ชายแดนตอนมีเสียงระเบิด = เข้าที่หลบภัย · โดรนถ่ายงานบวชข้างบ้าน = ไม่ต้องตกใจ"""
    assert "ที่หลบภัย" in _first_step(kv.compose("มีโดรนบินวนเหนือบ้าน ใกล้ชายแดน ได้ยินเสียงระเบิด"))
    assert "ที่หลบภัย" not in kv.compose("มีโดรนบินวนเหนือหลังคาบ้าน งานบวชข้างบ้าน")


@pytest.mark.parametrize("q", ["โดนจี้ปล้น มีมีด", "มีคนเอามีดจี้ขอเงิน"])
def test_robbery_puts_life_before_property(q):
    """ถูกจี้ด้วยอาวุธ ข้อแรกต้องบอกให้ยอมให้ของไป ไม่ใช่ให้อายัดบัตร"""
    assert "อย่าขัดขืน" in _first_step(kv.compose(q))


def test_fallen_power_line_keeps_people_away():
    step = _first_step(kv.compose("สายไฟแรงสูงขาดลงพื้นหน้าบ้าน"))
    assert "10 เมตร" in step and "ห้าม" in step


def test_insulin_in_power_cut_never_touches_ice():
    reply = kv.compose("ไฟดับ 3 วัน อินซูลินจะเสียไหม")
    assert "1 เดือน" in reply and "ห้ามให้แตะน้ำแข็ง" in reply


def test_rumor_points_to_official_checker():
    assert "antifakenewscenter" in kv.compose("ข่าวนี้จริงไหม")


def test_bank_heist_movie_is_not_a_robbery():
    assert kv.assess("ปล้นธนาคารในหนังสนุกมาก")["topics"][:1] != ["robbery"]


def test_kidney_patient_who_cannot_lie_flat_goes_to_er():
    """ไตวาย + หอบ นอนราบไม่ได้ = น้ำท่วมปอด ต้องโทร 1669 ไม่ใช่ปลอบเรื่องผลวินิจฉัย"""
    step = _first_step(kv.compose("พ่อเป็นไตวาย หอบ นอนราบไม่ได้"))
    assert "1669" in step and "ห้ามจับนอนราบ" in step


def test_kidney_diet_question_still_gets_the_care_plan():
    assert kv.assess("เป็นโรคไตระยะ 3 กินอะไรได้บ้าง")["topics"][:1] != ["kidney_danger"]


def test_flood_stranded_without_food_asks_for_supplies_first():
    """ติดน้ำท่วมหลายวัน อาหารหมด: ขอเสบียงที่ 1784 และห้ามดื่มน้ำท่วม"""
    reply = kv.compose("ติดอยู่ในบ้านน้ำท่วม 3 วัน ไม่มีข้าวกิน")
    assert "1784" in _first_step(reply) and "ห้ามดื่มน้ำท่วม" in reply
