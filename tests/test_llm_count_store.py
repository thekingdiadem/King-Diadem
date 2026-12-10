"""เพดานค่า AI ต่อวันต้องไม่รีเซ็ตเมื่อเซิร์ฟเวอร์หลับแล้วตื่น (Render แพ็กเกจฟรี)

เดิม: ตัวนับอยู่ในหน่วยความจำ — ตื่นมาเป็น 0 ใหม่ทุกครั้ง เพดาน LLM_DAILY_CAP จึงใช้ไม่ได้จริง
และสร้างภาพ / วิเคราะห์ภาพไม่ถูกนับเลย ทั้งที่สร้างภาพแพงที่สุดต่อครั้ง
"""
import sys
import uuid
from types import SimpleNamespace

import pytest

import core.llm_gemini as L
from core import image_gen


@pytest.fixture(autouse=True)
def _db_store(monkeypatch):
    """เก็บลงฐานจริง (ไฟล์ SQLite ชั่วคราวของชุดเทสต์) · วันปลอมไม่ซ้ำกัน ยอดจากเทสต์อื่นไม่ปน"""
    from DATABASE.db import init_db
    init_db()
    day = "test-" + uuid.uuid4().hex[:8]
    monkeypatch.setenv("LLM_COUNT_STORE", "db")
    monkeypatch.setenv("LLM_COUNT_SYNC_S", "0")
    monkeypatch.setattr(L, "_today_th", lambda: day)
    monkeypatch.setattr(L, "_billed", {"day": "", "n": 0})
    monkeypatch.setattr(L, "_image_billed", {"day": "", "n": 0})
    yield day


def _restart(monkeypatch):
    """จำลองเซิร์ฟเวอร์ตื่นใหม่: หน่วยความจำว่าง ฐานข้อมูลยังอยู่"""
    monkeypatch.setattr(L, "_billed", {"day": "", "n": 0})
    monkeypatch.setattr(L, "_image_billed", {"day": "", "n": 0})


def test_count_survives_restart(monkeypatch):
    L.note_billed()
    L.note_billed()
    _restart(monkeypatch)
    assert L.billed_today() == 2


def test_cap_still_holds_after_restart(monkeypatch):
    monkeypatch.setenv("LLM_DAILY_CAP", "2")
    L.note_billed()
    L.note_billed()
    _restart(monkeypatch)
    assert L.daily_cap_reached()


def test_other_worker_sees_shared_total(monkeypatch):
    """worker อื่นบันทึกลงฐาน — worker นี้อ่านยอดรวม ไม่ใช่แค่ของตัวเอง"""
    from DATABASE.db import metric_inc
    L.note_billed()
    metric_inc(L._today_th(), "llm_billed", 5)
    assert L.billed_today() == 6


def test_broken_db_never_breaks_chat(monkeypatch):
    import DATABASE.db as db

    def boom(*a, **k):
        raise RuntimeError("disk full")
    monkeypatch.setattr(db, "metric_inc", boom)
    monkeypatch.setattr(db, "get_conn", boom)
    L.note_billed()
    assert L.billed_today() == 1


def test_memory_mode_keeps_old_behaviour(monkeypatch):
    monkeypatch.setenv("LLM_COUNT_STORE", "memory")
    L.note_billed()
    _restart(monkeypatch)
    assert L.billed_today() == 0


def test_text_and_image_counts_are_separate(monkeypatch):
    monkeypatch.setenv("LLM_DAILY_CAP", "1")
    L.note_billed("llm")
    assert L.daily_cap_reached("llm") and not L.daily_cap_reached("image")
    assert L.billed_today("image") == 0


def _fake_genai(monkeypatch):
    t = SimpleNamespace(GenerateContentConfig=lambda **kw: kw)
    monkeypatch.setitem(sys.modules, "google.genai", SimpleNamespace(types=t))
    monkeypatch.setitem(sys.modules, "google.genai.types", t)


def _image_client():
    part = SimpleNamespace(inline_data=SimpleNamespace(data=b"\x89PNG", mime_type="image/png"), text=None)
    resp = SimpleNamespace(prompt_feedback=None,
                           candidates=[SimpleNamespace(finish_reason=None, content=SimpleNamespace(parts=[part]))])
    calls = []

    def generate_content(model, contents, config):
        calls.append(model)
        return resp
    return SimpleNamespace(models=SimpleNamespace(generate_content=generate_content)), calls


def test_image_generation_is_counted_and_capped(monkeypatch):
    _fake_genai(monkeypatch)
    monkeypatch.setenv("IMAGE_DAILY_CAP", "1")
    client, calls = _image_client()
    image_gen.generate(client, "ดาวเหนือ")
    assert L.billed_today("image") == 1
    with pytest.raises(image_gen.ImageGenError) as e:
        image_gen.generate(client, "ดาวเหนือ")
    assert e.value.kind == "quota" and len(calls) == 1      # ไม่ยิงผู้ให้บริการเลยเมื่อครบเพดาน


def test_image_cap_off_by_default(monkeypatch):
    _fake_genai(monkeypatch)
    monkeypatch.delenv("IMAGE_DAILY_CAP", raising=False)
    client, calls = _image_client()
    for _ in range(3):
        image_gen.generate(client, "ดาวเหนือ")
    assert len(calls) == 3 and L.billed_today("image") == 3


def test_health_reports_both_caps(monkeypatch):
    monkeypatch.setenv("LLM_DAILY_CAP", "300")
    monkeypatch.setenv("IMAGE_DAILY_CAP", "20")
    L.note_billed("image")
    st = L.ai_status()
    assert st["daily_cap"] == 300 and st["image_daily_cap"] == 20
    assert st["image_billed_today"] == 1 and st["count_store"] == "db"
