"""เพดานเวลาจริงของการเรียก Gemini 1 ครั้ง — ใช้ร่วมกันทั้งแชท วิเคราะห์ภาพ และสร้างภาพ

ที่มา: เดิมไม่ได้ตั้ง timeout เลย ปลายทางที่เงียบไปทำให้คนรอไม่มีวันจบ เพดาน LLM_CALL_BUDGET_S ก็หยุดไม่ได้
เพราะโค้ดตรวจเวลาได้เฉพาะ "ระหว่าง" การเรียก ไม่ใช่ตอนที่ค้างอยู่ข้างใน

ทำไมต้องสองชั้น:
1. timeout ของไลบรารี — ปิดสายที่เงียบ แต่นับใหม่ทุกครั้งที่มีข้อมูลเข้า ปลายทางที่ทยอยส่งทีละนิดจึงลากยาวได้
2. นาฬิกาของเราเอง — เรียกในเธรดแยก ครบเวลาแล้วเลิกรอทันที เธรดที่ค้างเป็น daemon จบเองเมื่อสายปิด
"""
from __future__ import annotations

import os
import re
import threading
import time

# Gemini อาจปฏิเสธคำขอที่บอกเพดานสั้นเกินไป (ไลบรารีส่งค่า timeout ไปให้ฝั่ง Google ด้วย)
# จึงไม่บอกต่ำกว่านี้ · เวลาที่คนรอจริงคุมด้วยนาฬิกาของเราเองอยู่แล้ว
_MIN_HTTP_S = 10.0


class LLMTimeout(TimeoutError):
    """ปลายทางไม่ตอบภายในเวลาที่ให้"""


def env_seconds(name: str, default: float) -> float:
    """ค่าวินาทีจาก env · ว่าง/ไม่ใช่ตัวเลข/ไม่เกินศูนย์ = ใช้ค่าเริ่มต้น"""
    try:
        v = float(os.getenv(name, "") or default)
    except ValueError:
        return default
    return v if 0 < v < 3600 else default


def budget_s() -> float:
    """เวลารวมต่อ 1 คำถาม (ทุกรุ่น ทุกครั้งที่ลอง)"""
    return env_seconds("LLM_CALL_BUDGET_S", 45.0)


def attempt_s() -> float:
    """เวลาต่อการเรียก 1 ครั้ง — สั้นกว่าเวลารวม เพื่อให้เหลือเวลาลองรุ่นสำรอง"""
    return env_seconds("LLM_ATTEMPT_TIMEOUT_S", 20.0)


def _with_timeout(config, seconds: float):
    ms = int(max(seconds, _MIN_HTTP_S) * 1000)
    if isinstance(config, dict):
        return {**config, "http_options": {"timeout": ms}}
    if hasattr(config, "model_copy"):
        from google.genai import types
        # ใส่เฉพาะ timeout — base_url ของ client (ล็อกไว้ที่ Google) ยังอยู่เหมือนเดิม
        return config.model_copy(update={"http_options": types.HttpOptions(timeout=ms)})
    return config


def run(call, config, seconds: float, on_late=None):
    """call(config) ที่จบภายใน seconds แน่นอน · ไม่ทัน = LLMTimeout
    ผู้เรียกเขียนคำสั่งยิงออกไปหา AI ไว้ที่ไฟล์ตัวเอง บัญชีอำนาจ (core/regent/house.py) จึงยังเห็นว่าใครส่งอะไรออก
    on_late: เรียกเมื่อคำตอบมาถึงหลังเลิกรอไปแล้ว (Google คิดเงินแล้ว ตัวนับต้องรู้)"""
    if seconds <= 0:
        raise LLMTimeout("timed out (no time left)")
    cfg = _with_timeout(config, seconds)
    box, lock, done = {}, threading.Lock(), threading.Event()

    def work():
        try:
            out = {"resp": call(cfg)}
        except Exception as e:
            out = {"error": e}
        with lock:
            late = box.get("abandoned", False)
            box.update(out)
        done.set()
        if late and "resp" in out and on_late:
            try:
                on_late()
            except Exception as e:
                print(f"⚠ on_late: {type(e).__name__}")

    threading.Thread(target=work, name="llm-call", daemon=True).start()
    done.wait(seconds)
    with lock:
        if "resp" not in box and "error" not in box:
            box["abandoned"] = True
            raise LLMTimeout(f"timed out after {seconds:.0f}s")
    if "error" in box:
        raise box["error"]
    return box["resp"]


def is_transient(err: BaseException) -> bool:
    """รุ่นนี้ล่ม/แน่น/ไม่ตอบชั่วคราว (5xx, หมดเวลา) — ลองรุ่นอื่นดีกว่ายิงรุ่นเดิมซ้ำ"""
    if isinstance(err, TimeoutError) or "timeout" in type(err).__name__.lower():
        return True
    if getattr(err, "code", None) in (500, 502, 503, 504):
        return True
    e = str(err).lower()
    return bool(re.match(r"\s*50[0234]\b", e)) or any(
        k in e for k in ("unavailable", "overloaded", "high demand", "timed out", "deadline_exceeded", "deadline exceeded"))


def left(deadline: float) -> float:
    return deadline - time.time()
