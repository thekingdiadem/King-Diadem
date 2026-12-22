"""รายชื่อรุ่น Gemini ต้องเป็นรุ่นที่ยังเปิดอยู่ และอยู่ที่เดียว

22 ธ.ค. 2569: 3 ใน 4 ชื่อในรายการใช้ไม่ได้แล้ว (404) ทุกครั้งที่เซิร์ฟเวอร์เริ่มใหม่ คนแรกที่ถามต้องรอระบบลองชื่อเก่าจนครบ"""
import ast
from datetime import date
from pathlib import Path

from core import llm_provider_policy as P

ROOT = Path(__file__).resolve().parents[1]
# ชื่อที่ได้ 404 จริงในบันทึกของเซิร์ฟเวอร์ · รุ่นที่ Google ประกาศวันปลดไว้ (ai.google.dev/gemini-api/docs/deprecations)
GONE = {"gemini-2.0-flash-lite", "gemini-2.0-flash", "gemini-2.5-flash-lite", "gemini-1.5-flash", "gemini-1.5-flash-8b"}
RETIRES = {"gemini-3.1-flash-lite": date(2027, 5, 7)}


def test_no_retired_model_in_the_defaults(monkeypatch):
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.delenv("GEMINI_FALLBACK_MODELS", raising=False)
    chain = P.gemini_chain()
    assert P.gemini_model() == chain[0] and len(chain) == len(set(chain)) >= 2          # มีตัวสำรองเสมอ
    assert not GONE & set(chain)
    late = [m for m in chain if m in RETIRES and date.today() >= RETIRES[m]]
    assert not late, f"ถึงวันปลดแล้ว เอาออกจาก GEMINI_MODELS ใน core/llm_provider_policy.py: {late}"
    assert P.status()["fallback"]["gemini_models"] == chain


def test_owner_can_still_choose_models(monkeypatch):
    monkeypatch.setenv("GEMINI_MODEL", "gemini-4-hydrogen")
    monkeypatch.setenv("GEMINI_FALLBACK_MODELS", " a , b,, ")
    assert P.gemini_model() == "gemini-4-hydrogen" and P.gemini_chain() == ["a", "b"]
    monkeypatch.setenv("GEMINI_MODEL", "  ")                       # ตั้งไว้แต่ว่าง = ใช้ค่าเริ่มต้น
    assert P.gemini_model() == P.GEMINI_MODELS[0]


def test_model_names_live_in_one_place():
    """ชื่อรุ่นที่ถูกปลดต้องไม่โผล่ในโค้ดที่รันจริง (คอมเมนต์และคำอธิบายพูดถึงได้)"""
    bad = []
    for f in [ROOT / "app.py", *sorted((ROOT / "core").rglob("*.py"))]:
        for n in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and {x.strip() for x in n.value.split(",")} & GONE:
                bad.append(f"{f.relative_to(ROOT)}:{n.lineno}")
    assert not bad, bad
