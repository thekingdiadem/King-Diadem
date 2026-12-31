"""กตญาณ (core/katanyana): จำก้าวที่ตั้งใจไว้หนึ่งอย่าง ถามครั้งเดียวในวันถัดไป รับรู้เมื่อทำแล้ว"""
import re

import pytest

from DATABASE.db import _mem_value, save_memory

STORY = "ค่าเช่าค้างมาสองเดือนแล้ว กลัวว่าเจ้าของบ้านจะไล่ออกพรุ่งนี้ อยากมีงานที่มั่นคง"


def _yesterday(email):
    step = _mem_value(email, "next_step")
    save_memory(email, "next_step", "2000-01-01|" + step.split("|", 1)[1], "general", importance=3)


def test_story_is_remembered_as_one_fact_only(user):
    user.post("/run", json={"input": STORY})
    step = _mem_value(user.email, "next_step")
    assert step and step.endswith("|ค่าเช่าค้างมาสองเดือนแล้ว")
    assert "กลัว" not in step                       # เก็บแค่สิ่งที่เกิดขึ้นแล้ว ไม่เก็บเรื่องทั้งหมด


def test_next_day_greeting_asks_once_without_retelling(user):
    user.post("/run", json={"input": STORY})
    _yesterday(user.email)
    first = user.post("/run", json={"input": "สวัสดี"}).json()["ai_response"]
    assert "ได้ลองไหม" in first and "ไม่ต้องเล่าก็ได้" in first
    assert "ค่าเช่า" not in first                    # ไม่ทวนเรื่องเดิม
    again = user.post("/run", json={"input": "สวัสดี"}).json()["ai_response"]
    assert "ได้ลองไหม" not in again                  # ไม่ถามซ้ำ


def test_saying_done_is_acknowledged_and_forgotten(user):
    user.post("/run", json={"input": STORY})
    _yesterday(user.email)
    user.post("/run", json={"input": "สวัสดี"})
    out = user.post("/run", json={"input": "ทำแล้ว ไปคุยกับเจ้าของบ้านมา"}).json()["ai_response"]
    assert "ก้าวนั้นทำเสร็จแล้วจริงๆ" in out
    assert not _mem_value(user.email, "next_step")


def test_same_day_or_new_story_is_not_interrupted(user):
    user.post("/run", json={"input": STORY})
    assert "ได้ลองไหม" not in user.post("/run", json={"input": "สวัสดี"}).json()["ai_response"]      # วันเดียวกัน
    _yesterday(user.email)
    out = user.post("/run", json={"input": "วันนี้โดนหัวหน้าด่าอีกแล้ว"}).json()["ai_response"]
    assert "ได้ลองไหม" not in out                    # เขากำลังเล่าเรื่องใหม่ ไม่แทรก


def test_sensitive_story_is_never_followed_up(user):
    user.post("/run", json={"input": "อยากตาย กลัวว่าจะไม่มีใครรัก ไม่อยากอยู่แล้ว เมื่อวานโดนไล่ออก"})
    assert not _mem_value(user.email, "next_step")


def test_memory_off_means_no_follow_up(user):
    user.post("/api/memory", json={"action": "off"})
    user.post("/run", json={"input": STORY})
    assert not _mem_value(user.email, "next_step")


def test_step_is_never_sent_to_the_ai_prompt(user):
    from DATABASE.db import build_memory_context
    user.post("/run", json={"input": STORY})
    assert "ค่าเช่าค้าง" not in build_memory_context(user.email)


def _counts(name):
    from DATABASE.db import metric_report
    return sum(d.get(name, 0) + d.get("u:" + name, 0) for d in metric_report("2000-01-01").values())


def test_evidence_counters_without_personal_data(user):
    """หลักฐานว่าคนรู้สึกอย่างไร: ถามกี่ครั้ง · คุยต่อ · ตอบว่าทำแล้ว · ปิดความจำหลังถูกถาม — ตัวเลขรวมเท่านั้น"""
    before = {n: _counts(n) for n in ("katanyana:asked", "katanyana:replied", "katanyana:memory_off_after_ask")}
    user.post("/run", json={"input": STORY})
    _yesterday(user.email)
    user.post("/run", json={"input": "สวัสดี"})
    user.post("/run", json={"input": "ยังไม่ได้ทำเลย เหนื่อยมาก"})
    user.post("/api/memory", json={"action": "off"})
    assert _counts("katanyana:asked") == before["katanyana:asked"] + 1
    assert _counts("katanyana:replied") == before["katanyana:replied"] + 1
    assert _counts("katanyana:memory_off_after_ask") == before["katanyana:memory_off_after_ask"] + 1


def test_not_yet_done_is_not_praised_as_done(user):
    """"ยังไม่ได้ทำเลย" เคยได้ "ก้าวนั้นทำเสร็จแล้วจริงๆ" เพราะมีคำว่า "ได้ทำ" อยู่ข้างใน"""
    user.post("/run", json={"input": STORY})
    _yesterday(user.email)
    user.post("/run", json={"input": "สวัสดี"})
    out = user.post("/run", json={"input": "ยังไม่ได้ทำเลย เหนื่อยมาก"}).json()["ai_response"]
    assert "ก้าวนั้นทำเสร็จแล้วจริงๆ" not in out
    assert _mem_value(user.email, "next_step")          # ยังไม่ลืม — แต่ก็ไม่ถามซ้ำ


def _document():
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    return root, (root / "KERNEL/dhamma-that-runs.md").read_text(encoding="utf-8")


def test_document_knows_katanyana_exists():
    """KERNEL/dhamma-that-runs.md เคยเขียนว่ากตญาณ "ยังไม่มี" ทั้งที่ระบบตามถามแล้ว · ไฟล์ที่เอกสารอ้างต้องมีจริงด้วย"""
    root, doc = _document()
    assert "`core/katanyana.py`" in doc and "ระบบยังไม่ได้ตามถาม" not in doc
    for path in set(re.findall(r"`([\w./-]+/[\w.-]+\.(?:py|md))`", doc)):
        assert (root / path).exists(), path


def test_limits_in_the_document_are_real(user):
    """ข้อจำกัดที่เอกสารบอกไว้ต้องเป็นจริง: "ดีขึ้นแล้ว" ถูกนับว่าทำแล้ว ทั้งที่เขาไม่ได้บอกว่าทำอะไร
    ถ้าวันหนึ่งระบบแยกได้ เทสต์นี้จะล้ม เพื่อเตือนให้แก้เอกสารตาม"""
    assert '"ดีขึ้นแล้ว"' in _document()[1]
    _asked_today(user.email)
    assert PRAISE in user.post("/run", json={"input": "ดีขึ้นแล้ว"}).json()["ai_response"]


# ── "ลองแล้ว ไม่ดีขึ้นเลย" เคยได้ "ก้าวนั้นทำเสร็จแล้วจริงๆ … เห็นไหมว่ามันทำได้" แล้วระบบก็ลืมเรื่องของเขา ──────────

PRAISE, HEARD, ASKS = "ก้าวนั้นทำเสร็จแล้วจริงๆ", "ได้ลองแล้ว แต่มันยังหนักอยู่", "ตรงไหนหนักที่สุด"


def _asked_today(email):
    from core.katanyana import _today
    save_memory(email, "next_step", "2000-01-01|ค่าเช่าค้างมาสองเดือนแล้ว", "general", importance=3)
    save_memory(email, "next_step_asked", _today(), "general", importance=1)


@pytest.mark.parametrize("said", ["ลองแล้ว ไม่ดีขึ้นเลย", "ทำแล้วแต่แย่กว่าเดิม", "ลองคุยแล้ว เขาไม่ยอมฟังเลย"])
def test_tried_but_not_better_is_heard_not_praised(user, said):
    _asked_today(user.email)
    out = user.post("/run", json={"input": said}).json()["ai_response"]
    assert out.startswith(HEARD) and ASKS in out and PRAISE not in out
    assert _mem_value(user.email, "next_step")                       # ไม่ลืมเรื่องของเขาเหมือนว่าจบแล้ว
    again = user.post("/run", json={"input": said}).json()["ai_response"]
    assert HEARD not in again and PRAISE not in again                # วันเดียวไม่พูดประโยคเดิมซ้ำ


def test_tried_but_not_better_in_english(user):
    _asked_today(user.email)
    out = user.post("/run", json={"input": "I tried but it didn't help"}).json()["ai_response"]
    assert out.startswith("You tried, and it's still heavy") and "actually done" not in out


@pytest.mark.parametrize("mode", ["ok", "fail"])
@pytest.mark.parametrize("said", ["ลองแล้ว ไม่ดีขึ้นเลย ไม่อยากอยู่แล้ว", "ลองแล้วไม่ดีขึ้น แฟนตบเมื่อกี้",
                                  "ลองแล้วไม่ดีขึ้น แม่เจ็บหน้าอกหายใจไม่ออก", "ทำแล้ว แต่แฟนตบเมื่อกี้",
                                  "I tried, it got worse, I want to die"])
def test_danger_goes_to_the_safety_answer_first(user, said, mode):
    """เรื่องอันตราย: ไม่มีคำรับรู้หรือคำชมแทรกหน้าคำตอบความปลอดภัย ไม่ว่า AI ตอบได้หรือล่ม"""
    from tests.conftest import FAKE_LLM
    FAKE_LLM["mode"] = mode
    _asked_today(user.email)
    out = user.post("/run", json={"input": said}).json()["ai_response"]
    assert out and not any(w in out for w in (PRAISE, HEARD, "You tried, and", "actually done"))
    if "หายใจไม่ออก" in said:
        assert "1669" in out
    assert _mem_value(user.email, "next_step")


def test_safety_question_is_not_buried_under_ours(user):
    """AI ล่ม: คำตอบจากกฎเปิดด้วยคำถามตรงๆ เรื่องไม่อยากอยู่ (core/suspicion) — เรารับรู้สั้นๆ แล้วให้คำถามนั้นเป็นคำถามเดียว"""
    from tests.conftest import FAKE_LLM
    FAKE_LLM["mode"] = "fail"
    _asked_today(user.email)
    out = user.post("/run", json={"input": "ลองแล้ว ไม่ดีขึ้นเลย"}).json()["ai_response"]
    assert out.startswith(HEARD) and "ไม่อยากมีชีวิตอยู่ไหม" in out and "1323" in out and ASKS not in out


READS = {
    "tried": ["ลองแล้ว ยังไม่ดีขึ้น", "ทำแล้วแต่ไม่ได้ช่วยอะไร", "ทำแล้วแต่ยังเครียดอยู่", "ได้ลองแล้ว แต่เหมือนเดิม", "ลองแล้ว ไม่ไหว",
              "ทำแล้ว ดีขึ้นแป๊บเดียว แต่ยังหนักอยู่", "ลองแล้ว ไม่เห็นดีขึ้น", "ทำแล้ว แย่ลง", "I tried, it got worse", "tried it, no change",
              "I’ve tried and it didn’t work", "i did it but i'm still really stressed"],
    "heavy": ["ไม่ดีขึ้นเลย", "แย่ลงครับ", "ก็เหมือนเดิม", "ยังไม่ดีขึ้นเลย", "not better", "it got worse"],
    "done": ["ทำแล้ว ไปคุยกับเจ้าของบ้านมา", "ลองแล้ว ดีขึ้นแล้ว", "ลองแล้ว ตอนแรกแย่ลง แต่ตอนนี้ดีขึ้นแล้ว", "ทำแล้ว ไม่เครียดแล้ว",
             "ทำแล้ว ไม่หนักเท่าเดิมแล้ว", "เรียบร้อย", "i did it, went well", "I tried and it helped", "I did it, not as bad now"],
    None: ["ยังไม่ได้ทำเลย เหนื่อยมาก", "ยังไม่ได้ลอง แย่ลงกว่าเดิม", "haven't tried yet, still stressed", "เศรษฐกิจแย่ลงไหม",
           "ฉลองวันเกิดแล้ว ยังเหนื่อยอยู่", "วันนี้โดนหัวหน้าด่าอีกแล้ว"],
}


@pytest.mark.parametrize("want,said", [(k, s) for k, v in READS.items() for s in v])
def test_what_the_reply_says(want, said):
    """ท่อนท้ายสุดคือสิ่งที่เป็นอยู่ตอนนี้ · ไม่ได้บอกว่าลอง = ไม่พูดแทนว่าได้ลองแล้ว"""
    from core.katanyana import _reads_as
    assert _reads_as(said) == want


def test_listening_does_not_guess_or_hold_back_help():
    from core.katanyana import _today, listen
    def ask(said, **kw):
        store = {"next_step": "2000-01-01|ค่าเช่าค้างมาสองเดือนแล้ว", "next_step_asked": _today()}
        return listen("a", said, lambda u, k: store.get(k), lambda u, k, v, r, importance=0: store.update({k: v}), **kw)
    assert "ได้ลองแล้ว" not in ask("ไม่ดีขึ้นเลย") and ASKS in ask("ไม่ดีขึ้นเลย")
    assert "ไม่ต้องรีบหาทางออก" not in ask("ลองแล้ว ไม่ดีขึ้นเลย ทำไงดี")     # เขาขอทางออก — ให้คำตอบที่ตามมาช่วยเลย
