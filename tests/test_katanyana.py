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


@pytest.mark.parametrize("said", ["ลองแล้ว ไม่ดีขึ้นเลย", "ดีขึ้นแล้ว"])
def test_limits_in_the_document_are_real(user, said):
    """ข้อจำกัดที่เอกสารบอกไว้ต้องเป็นจริง: รู้ว่าทำแล้ว ยังไม่ใช่รู้ว่าทุกข์ลดลง
    ถ้าวันหนึ่งระบบแยกสองอย่างนี้ได้ เทสต์นี้จะล้ม เพื่อเตือนให้แก้เอกสารตาม"""
    assert f'"{said}"' in _document()[1]
    user.post("/run", json={"input": STORY})
    _yesterday(user.email)
    user.post("/run", json={"input": "สวัสดี"})
    assert "ก้าวนั้นทำเสร็จแล้วจริงๆ" in user.post("/run", json={"input": said}).json()["ai_response"]
