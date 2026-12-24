"""รู้วันและเวลาจริงของผู้ใช้ — เจ้าของโปรเจกต์ (22 ธ.ค. 2569): "ไอ้แชทจีพีที แม่งไม่เคยรู้เวลาหรอก ถามบ่ายสองมันตอบ 7 โมง"
เดิม KING DIADEM ก็ไม่รู้: ไม่มีวันที่ในสิ่งที่ส่งให้ AI และ "ตอนนี้กี่โมง" ได้คำตอบกลาง"""
import re
from datetime import date, datetime, timezone
from pathlib import Path

import pytest

from core import glance, now
from core.kernel_voice import compose

T = datetime(2026, 12, 22, 7, 0, tzinfo=timezone.utc)          # 14:00 ในไทย วันอังคาร


@pytest.fixture(autouse=True)
def _reset():
    now.set_offset(None)
    yield
    now.set_offset(None)


def test_two_pm_is_two_pm():
    now.set_offset(420)
    assert now.reply("ตอนนี้กี่โมง", utc=T).startswith("ตอนนี้ 14:00 น. วันอังคารที่ 22 ธันวาคม 2569 ค่ะ")
    assert now.reply("what time is it?", utc=T).startswith("It's 14:00, Tuesday, 22 December 2026.")


def test_the_users_device_decides_not_the_server():
    now.set_offset(-480)                                       # แคลิฟอร์เนีย: ยังเป็นคืนก่อนหน้า
    assert "23:00" in now.reply("กี่โมงแล้ว", utc=T) and "21 ธันวาคม" in now.reply("วันนี้วันที่เท่าไหร่", utc=T)
    now.set_offset(330)
    assert "12:30" in now.reply("what time is it", utc=T)


def test_unknown_zone_says_it_is_thai_time():
    assert "14:00" in now.reply("กี่โมง", utc=T) and "(เวลาไทย)" in now.reply("กี่โมง", utc=T)


@pytest.mark.parametrize("bad", ["420", None, True, 9999, -900, 7, float("nan"), float("inf"), [420], {"a": 1}])
def test_bad_offsets_are_ignored(bad):
    assert now.clean_offset(bad) is None


@pytest.mark.parametrize("text,days", [("อีกกี่วันจะปีใหม่", 10), ("อีกกี่วันสงกรานต์", 112), ("อีกกี่วันถึงวันที่ 24", 2), ("อีกกี่วันถึง 4 มกราคม", 13),
                                       ("อีกกี่วันจะ 24 ธ.ค.", 2), ("เหลืออีกกี่วันถึงวันศุกร์", 3), ("how many days until christmas?", 3),
                                       ("how many days until friday", 3), ("อีกกี่วันถึงวันที่ 5", 14)])
def test_days_left(text, days):
    now.set_offset(420)
    assert re.search(rf"(?:อีก |^){days} (?:วัน|days)", now.reply(text, utc=T)), now.reply(text, utc=T)


def test_today_and_impossible_dates():
    assert now.target("วันที่ 22", date(2026, 12, 22)) == date(2026, 12, 22)
    assert now.target("31", date(2026, 2, 3)) == date(2026, 3, 31)
    assert now.target("29 กุมภาพันธ์", date(2026, 3, 1)) == date(2028, 2, 29)
    assert now.target("30 กุมภาพันธ์", date(2026, 1, 1)) is None and now.target("เงินเดือนออก", date(2026, 1, 1)) is None


@pytest.mark.parametrize("text", ["ประชุมกี่โมงดี", "กินยากี่โมง", "ร้านเปิดกี่โมง", "แฟนกลับบ้านตีสามทุกวัน ทำไงดี", "วันนี้วันอะไรก็ไม่รู้ เหนื่อยมาก",
                                  "อีกกี่วันจะหาย", "what time should i take my pills", "อยากตาย ตอนนี้กี่โมง", "", None])
def test_only_pure_clock_questions_are_taken(text):
    assert now.reply(text) is None


def test_compose_answers_from_the_clock():
    for v in ("lyla", "vega"):
        out = compose("ตอนนี้กี่โมงแล้ว", voice_mode=v)
        assert re.match(r"ตอนนี้ \d\d:\d\d น\. วัน", out) and "ไม่ได้ใช้ AI" in out and "ความเสี่ยงตอนนี้" not in out


def test_asking_the_time_is_only_asking_the_time():
    """"ตอนนี้กี่โมงแล้ว" เคยได้คำถามว่ามีความคิดไม่อยากมีชีวิตอยู่ไหม แทนเวลา"""
    for q in ("กี่โมงแล้ว", "ตอนนี้กี่โมง", "วันนี้วันที่เท่าไร", "อีกกี่วันสิ้นเดือน", "อีกกี่วันปีใหม่", "what time is it", "how many days until new year"):
        out = compose(q)
        assert "1323" not in out and "191" not in out and ("นาฬิกาของระบบ" in out or "system clock" in out), (q, out)
    # มีเรื่องอื่นปนมาแม้คำเดียว นาฬิกาไม่รับ และคำเตือนยังมาครบ
    for q in ("กี่โมงแล้ว อยากตาย", "ตอนนี้กี่โมงแล้ว ฉันกินยาไปหมดแผงแล้ว", "อีกกี่วันปีใหม่ ฉันจะไม่อยู่แล้ว", "what time is it, i took all my pills"):
        assert not now.asks(q) and "นาฬิกาของระบบ" not in compose(q), q
        assert re.search(r"1323|1669|911|emergency|คุยกับคนจริง", compose(q)), q


def test_end_of_month_and_year():
    from datetime import date
    assert now.target("สิ้นเดือน", date(2026, 12, 23)) == date(2026, 12, 31) == now.target("สิ้นปี", date(2026, 3, 5))
    assert now.target("สิ้นเดือนนี้", date(2028, 2, 1)) == date(2028, 2, 29) and now.target("the end of the month", date(2026, 4, 30)) == date(2026, 4, 30)


def test_ai_is_told_date_time_and_to_compare_deadlines():
    now.set_offset(420)
    n = now.llm_note(T)
    assert all(x in n for x in ("วันอังคารที่ 22 ธันวาคม 2569", "ค.ศ. 2026", "14:00", "UTC+07:00", "เทียบกับวันนี้", "อยู่ในเวลาราชการไทย"))
    assert n[0] == "[" and n[-1] == "]" and "[" not in n[1:] and "]" not in n[:-1]
    assert "นอกเวลาราชการไทย" in now.llm_note(datetime(2026, 12, 22, 14, 0, tzinfo=timezone.utc))      # 21:00
    assert "นอกเวลาราชการไทย" in now.llm_note(datetime(2026, 12, 26, 4, 0, tzinfo=timezone.utc))       # เสาร์


def test_glance_hint_only_for_real_messages():
    assert glance.llm_hint("ดีจ้า") == "" and all(w in glance.llm_hint("รถพังกลางทาง แดดร้อน ทำไงดี") for w in ("มอง:", "ตรวจ:", "ชั่ง:", "เก็บ:"))


def test_wired_and_the_privacy_page_says_so():
    src = Path("app.py").read_text(encoding="utf-8")
    assert src.index('_now.set_offset(data.get("tz"))') < src.index("_now.llm_note()")
    assert "getTimezoneOffset()" in Path("static/app.js").read_text(encoding="utf-8")
    page = Path("static/privacy.html").read_text(encoding="utf-8")
    assert "เขตเวลาของเครื่อง" in page and "Time zone: your device" in page


def test_run_passes_the_users_time_to_the_ai(client):
    from tests.conftest import FAKE_LLM
    client.post("/run", json={"input": "ช่วยวางแผนงานสัปดาห์นี้ให้หน่อย งานเยอะมาก", "tz": -480})
    sent = "\n".join(str(p) for p in FAKE_LLM["prompts"])
    assert "เวลาของผู้ใช้ตอนนี้" in sent and "UTC-08:00" in sent and "วิธีมองก่อนตอบ" in sent


def test_run_answers_the_clock_without_ai(client):
    from tests.conftest import FAKE_LLM
    r = client.post("/run", json={"input": "ตอนนี้กี่โมง", "tz": 420}).json()
    assert re.match(r"ตอนนี้ \d\d:\d\d น\.", r["ai_response"]) and FAKE_LLM["calls"] == 0


def test_model_echoing_the_notes_is_cleaned():
    llm = pytest.importorskip("core.llm_gemini")
    from core import two_sides
    for n in (now.llm_note(T), glance.llm_hint("รถพังกลางทาง แดดร้อน"), two_sides.llm_hint("ลาออกดีไหม")):
        assert llm.scrub_internal(n + "\nไปที่ร่มก่อนนะคะ") == "ไปที่ร่มก่อนนะคะ"
