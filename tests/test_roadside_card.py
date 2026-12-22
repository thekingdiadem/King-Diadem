"""ขอเบอร์รถยกต้องไม่เจอการ์ดแดง "คิดทำร้ายตัวเอง" แต่คนที่เจ็บ ป่วย หรือทุกข์ใจยังได้การ์ดเหมือนเดิม

เว็บจริง 22 ธ.ค. 2569: "อยู่แถวบางนา ขอเบอร์รถยกหน่อย" ได้การ์ดแดง เพราะ AI แถม "แจ้งเหตุฉุกเฉินทั่วไป: 1669"
และหน้าเว็บขึ้นการ์ดทุกครั้งที่เห็นเลขนี้ในคำตอบ"""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from core.hotlines import EMS_TH, MENTAL_TH
from core.kernel_voice import assess
from core.roadside import coach_hint, guard, only_the_car

ROOT = Path(__file__).resolve().parents[1]
ASKED = "รถพังกลางทาง แดดร้อน ทำไงดี"
HIST = [{"role": "user", "content": ASKED}, {"role": "assistant", "content": f"ถ้าเป็นลม โทร {EMS_TH}"}]
LIVE = f"เบอร์ที่ใช้ได้ตอนนี้:\n- ตำรวจทางหลวง: **1193**\n- แจ้งเหตุฉุกเฉินทั่วไป: **{EMS_TH}**\n\n— LYLA ◈"


@pytest.mark.parametrize("text, history", [
    (ASKED, None), ("อยู่แถวบางนา ขอเบอร์รถยกหน่อย", HIST), ("ไม่มีเครื่องมือเลย", HIST),
    ("รถดับบนทางด่วน สตาร์ทไม่ติด ขอเบอร์รถลาก", None), ("my car broke down on the highway", []),
    ("พวงมาลัยสั่นแล้วรถดับกลางทาง", None),
])
def test_only_the_car(text, history):
    assert only_the_car(text, assess(text), history) is True


@pytest.mark.parametrize("text, history", [
    ("รถเสียข้างทาง เพื่อนเจ็บ", None), ("รถพังกลางทาง แม่หน้ามืด", None), ("แม่หน้ามืด", HIST), ("ลูกตัวร้อน อยู่ในรถ", HIST),
    ("รถเสียกลางทาง มีคนท้องมาด้วย", None), ("รถพังกลางทาง เครื่องมีควัน", None), ("รถเสียกลางทาง มืดมาก อยู่คนเดียว กลัว", None),
    ("my car broke down and my dad has chest pain", None), ("we broke down on the side of the road, she is bleeding", None),
    ("รถพังกลางทาง ไม่ไหวแล้ว อยากตาย", None), ("รถพังกลางทาง เหนื่อย ไม่อยากอยู่แล้ว", None),
    ("วันนี้เหนื่อย", None), ("วันนี้เหนื่อย", HIST[:0]), ("", None),
])
def test_anyone_hurt_ill_or_in_distress_keeps_the_card(text, history):
    assert only_the_car(text, assess(text), history) is False


def test_an_earlier_message_about_someone_hurt_still_counts():
    """สิ่งที่บอกไว้ก่อนหน้าไม่หายไปเพราะข้อความล่าสุดพูดแค่เรื่องรถ"""
    hist = [{"role": "user", "content": "เพื่อนเลือดออกเยอะ"}, {"role": "assistant", "content": "กดแผลไว้"}, *HIST]
    assert only_the_car("ขอเบอร์รถยกหน่อย", assess("ขอเบอร์รถยกหน่อย"), hist) is False


@pytest.mark.parametrize("a", [None, {}, {"crisis": True}, {"crisis_level": "distress"}, {"text_risk": 75}, {"topics": ["stranded", "health"]}])
def test_unsure_means_the_card_stays(a):
    assert only_the_car(ASKED, a) is False


def test_the_medical_number_is_called_what_it_is():
    out = guard("อยู่แถวบางนา ขอเบอร์รถยกหน่อย", LIVE, HIST)
    assert f"เจ็บป่วยฉุกเฉิน: **{EMS_TH}**" in out and "ฉุกเฉินทั่วไป" not in out and "1193" in out      # เบอร์ยังอยู่ ชื่อถูก
    assert guard("วันนี้เหนื่อย", LIVE) == LIVE                                                          # เรื่องอื่นไม่แตะ
    assert "เปิดไฟฉุกเฉิน" in guard(ASKED, f"เปิดไฟฉุกเฉิน ถ้าเป็นลมโทร {EMS_TH}")
    for hint in (coach_hint("road", ASKED), coach_hint("road", "อยู่บางนา", followup=True)):
        assert f"{EMS_TH} คือเจ็บป่วยฉุกเฉิน" in hint


@pytest.mark.skipif(not shutil.which("node"), reason="ต้องมี node")
def test_page_shows_the_card_only_when_it_should():
    js = (ROOT / "static/app.js").read_text(encoding="utf-8")
    fns = "\n".join(re.search(rf"^function {n}\(.*$", js, re.M).group(0) for n in ("loudNumber", "loudCrisis"))
    assert "car: d.only_car === true" in js and "loudNumber(la.tr, la.t)" in js
    cases = [("{car:true}", EMS_TH, "false"), ("{car:true}", MENTAL_TH, "true"), ("{car:true,mode:'crisis'}", "", "true"),
             ("{car:true,cl:'imminent'}", "", "true"), ("{}", EMS_TH, "true"), ("{car:false}", EMS_TH, "true"), ("null", MENTAL_TH, "true"),
             ("{cl:'distress'}", MENTAL_TH, "false")]
    code = fns + "\nconsole.log([" + ",".join(f"loudCrisis({t}, 'โทร {n}')" for t, n, _ in cases) + "].join(' '))"
    out = subprocess.run(["node", "-e", code], capture_output=True, text=True, timeout=40).stdout.split()
    assert out == [w for *_, w in cases]


@pytest.mark.parametrize("text, car", [("อยู่แถวบางนา ขอเบอร์รถยกหน่อย", True), ("แม่หน้ามืด", None)])
def test_real_route_tells_the_page(client, text, car):
    from tests.conftest import FAKE_LLM
    old = FAKE_LLM["text"]
    FAKE_LLM["text"] = LIVE
    try:
        d = client.post("/run", json={"input": text, "history": HIST}).json()
    finally:
        FAKE_LLM["text"] = old
    assert d.get("only_car") is car
    assert EMS_TH in d["ai_response"]
