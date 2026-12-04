"""รูปแบบการระบาด (ENGINE/outbreak_pattern.py): เลขทวีคูณถูก · ระยะวัดจากวันที่ระบบจะเต็ม · ข้อมูลไม่ครบไม่เดา"""
import pytest

from ENGINE.outbreak_pattern import LESSONS, PHASES, assess, days_until, project


def test_exponential_math():
    c = project(100, 2, 10)
    assert c[0]["cases"] == 100 and c[2]["cases"] == 200 and c[10]["cases"] == 3200
    assert days_until(100, 3, 800) == 9.0 and days_until(900, 3, 800) == 0.0


@pytest.mark.parametrize("cases,doubling,phase", [
    (1000, 3, "surge"),          # 1,000 คน เพิ่มเท่าตัวทุก 3 วัน → อีก 10 วันเต็ม
    (1000, 8, "flatten"),        # ช้ากว่า → อีกราว 27 วัน
    (1000, 30, "contain"),
    (20000, 3, "overwhelmed"),   # ผู้ป่วยหนัก 1,000 > เตียง 500
])
def test_phase_is_about_time_left_not_case_count(cases, doubling, phase):
    assert assess(cases, doubling, 500, 0.05)["phase"] == phase


def test_fast_small_outbreak_is_more_urgent_than_big_flat_one():
    assert assess(1000, 2, 500, 0.05)["phase"] == "surge"
    assert assess(9000, 365, 500, 0.05)["phase"] == "contain"


@pytest.mark.parametrize("bad", [("x", 3, 500, 0.05), (1000, 0, 500, 0.05), (1000, 3, -1, 0.05), (1000, 3, 500, 2),
                                 (float("nan"), 3, 500, 0.05), (1000, float("inf"), 500, 0.05), (None, None, None, None)])
def test_missing_or_broken_numbers_are_not_guessed(bad):
    r = assess(*bad)
    assert r["ok"] is False and r["missing"]


def test_every_phase_has_three_actions_and_danger_signs_include_1669():
    for p in PHASES.values():
        assert len(p["actions"]) == 3
    assert any("1669" in a for a in PHASES["surge"]["actions"] + PHASES["overwhelmed"]["actions"])
    assert any("94%" in a for a in PHASES["surge"]["actions"])


def test_every_lesson_is_a_real_event_with_a_source():
    for event, pattern, use, source in LESSONS:
        assert event and pattern and use and "." in source


def test_api(client):
    r = client.get("/api/outbreak?cases=1000&doubling=3&capacity=500&severe=0.05&days=12").json()
    assert r["ok"] and r["phase"] == "surge" and r["days_until_full"] == 10.0 and len(r["curve"]) == 13
    assert client.get("/api/outbreak?cases=abc").json()["ok"] is False


@pytest.mark.parametrize("text", ["โรงพยาบาลเต็ม แม่ไข้สูง ไอหนัก", "ไม่มีเตียง พ่อติดเชื้อ", "รพ.ไม่รับแล้ว ทำยังไง", "the hospitals are full"])
def test_chat_when_hospitals_are_full(text):
    from core.kernel_voice import compose, everyday_key
    if any("฀" <= ch <= "๿" for ch in text):
        out = compose(text)
        assert "1669" in out and "94%" in out and out.index("1669") < out.index("2)")
    assert everyday_key(text) == "hospital_full"


@pytest.mark.parametrize("text", ["เตียงนอนเต็มไปด้วยตุ๊กตา", "ไปเยี่ยมเพื่อนที่โรงพยาบาลมา"])
def test_ordinary_sentences_do_not_trigger(text):
    from core.kernel_voice import everyday_key
    assert everyday_key(text) != "hospital_full"


# ── จากเอกสาร Exponential Outbreak Survival Matrix (คุยกับ LYLA) — ตรวจข้อเท็จจริงก่อนใช้ ─────────────
def test_home_care_uses_safe_official_thresholds():
    from ENGINE.outbreak_pattern import DANGER_SIGNS, HOME_CARE
    text = " ".join(HOME_CARE + DANGER_SIGNS)
    assert "94%" in text and "95%" not in text                       # เกณฑ์ CDC/กรมการแพทย์
    assert "ห้ามผสมน้ำยาฟอกขาว" in text and "พ่น" not in text           # ไม่แนะนำพ่นสารเคมี
    assert "แพทย์หรือคู่มือทางการ" in text                              # ท่านอนคว่ำมีเงื่อนไขเสมอ


def test_phase_brings_watch_signals_and_home_care_only_when_needed():
    surge, calm = assess(1000, 3, 500, 0.05), assess(1000, 30, 500, 0.05)
    assert surge["watch"] and surge["home_care"] and "ประมาทช่วงต้น" in surge["arc"]
    assert calm["watch"] and calm["home_care"] == []


def test_handoff_message_is_short_complete_and_flags_low_oxygen():
    from ENGINE.outbreak_pattern import handoff_message
    m = handoff_message({"name": "สมศรี", "age": 72, "conditions": "เบาหวาน", "spo2": "91", "location": "บ้านเลขที่ 5", "phone": "081"})
    assert m.splitlines()[0] == "ผู้ป่วยต้องการความช่วยเหลือ" and "91% (ต่ำ — อันตราย)" in m and "อาการ: ไม่ทราบ" in m
    assert "ไม่ทราบ" in handoff_message({"spo2": "abc"}) and handoff_message(None).count("ไม่ทราบ") == 7
    assert len(handoff_message({"name": "x" * 5000})) < 400
