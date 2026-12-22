"""
ตั้งค่าก่อน import แอป: ฐานข้อมูล/ไฟล์ข้อมูลอยู่ในโฟลเดอร์ชั่วคราว, Gemini เป็นตัวปลอม (ไม่ใช้เน็ต ไม่เสียเงิน)

FAKE_LLM ปรับพฤติกรรมของ Gemini ปลอมได้ในแต่ละเทสต์:
    mode = "ok"    → ตอบข้อความสั้นๆ
    mode = "fail"  → ทำเหมือนโควตาหมด (ระบบต้องตอบจากสมการแทน)
    calls / systems / prompts → นับจำนวนครั้งที่เรียก, system prompt และข้อความสุดท้ายที่ส่งให้ LLM
    text = "..."    → ให้ Gemini ปลอมตอบข้อความนี้ (เช่น ทดสอบ canon gate)
"""
import os
import sys
import tempfile
import uuid

_TMP = tempfile.mkdtemp(prefix="kd-tests-")
os.environ.update({
    "SHIELD_OFF": "1",   # โล่หน่วงเครื่องที่ยิงลิงก์มั่วถี่ๆ — ชุดเทสต์ทำแบบนั้นตั้งใจ · ตรวจโล่เองที่ tests/test_shield.py
    "SECRET_KEY": "test-secret",
    "DB_PATH": os.path.join(_TMP, "kd.db"),
    "KD_DATA_DIR": _TMP,
    "GEMINI_API_KEY": "fake",
    "FREE_DAILY_RUNS": "3",
    "TRUST_CF_HEADER": "1",          # แยกผู้ใช้ไม่ล็อกอินด้วย cf-connecting-ip ในเทสต์
    "STRIPE_WEBHOOK_SECRET": "whsec_test",
    "STRIPE_PRICE_ID": "price_basic",
    "STRIPE_PREMIUM_PRICE_ID": "price_prem",
    "KD_BACKUP": "0",
    # ตัวนับเพดาน LLM ต่อวันเก็บในหน่วยความจำระหว่างเทสต์ (ยอดในฐานสะสมข้ามเทสต์ได้) · tests/test_llm_count_store.py ตรวจแบบเก็บลงฐานเอง
    "LLM_COUNT_STORE": "memory",
    # ทางด่วนเรื่องวิกฤต (app.py · fast_path) เปิดอยู่ในเว็บจริง — เทสต์เดิมตรวจสิ่งที่ส่งให้ AI ในเรื่องวิกฤต
    # จึงปิดไว้เป็นค่าเริ่มต้น เพื่อให้ทาง AI (ใช้เมื่อปิดทางด่วน) ยังถูกคุ้มครอง · tests/test_fast_path.py เปิดแล้วตรวจของจริง
    "WORLD_SNAPSHOT_URL": "off",        # ข้อมูลโลก (core/world_watch.py) ไม่ยิงเน็ตจริงระหว่างเทสต์ · tests/test_world_watch.py ส่งข้อมูลเอง
    "KD_FAST_PATH": "0",                # ไม่เปิดเธรดสำรองฐานข้อมูลระหว่างเทสต์ (tests/test_db_backup.py ทดสอบเอง)
})
os.environ.pop("KD_AI", None)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if os.environ.get("KD_DB_DRIVER") == "hrana-fake":   # รันทั้งชุดผ่านตัวต่อ Turso (Python ล้วน) กับเซิร์ฟเวอร์จำลอง
    from tests._fake_hrana import install as _install_fake_turso
    _install_fake_turso()

import pytest  # noqa: E402
import core.llm_gemini as L  # noqa: E402

FAKE_LLM = {"mode": "ok", "calls": 0, "systems": [], "prompts": [], "text": None}


def _fake_call(self, system, contents, temperature=0.72, max_tokens=1024):
    if L.ai_disabled() or FAKE_LLM["mode"] == "fail":
        L._tls.fallback = True
        return self._fallback_response(system, "")
    FAKE_LLM["calls"] += 1
    FAKE_LLM["systems"].append(system)
    FAKE_LLM["prompts"].append(contents[-1].parts[0].text if contents else "")
    return FAKE_LLM["text"] or "เข้าใจค่ะ มี 2 ทาง 1) พักก่อน 2) เขียนสิ่งที่กังวล\n— LYLA ◈"


REAL_CALL = L.GeminiLLM._call          # ตัวจริง — ใช้ทดสอบการจัดการคำตอบจาก API ด้วย client ปลอม
L.GeminiLLM._call = _fake_call
L.GeminiLLM._init_client = lambda self: None

import app as _app  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402


@pytest.fixture(autouse=True)
def _reset_fake_llm():
    FAKE_LLM.update(mode="ok", calls=0, systems=[], prompts=[], text=None)
    # ทั้งชุดเทสต์ยิงจากที่อยู่เดียวกันหลายพันข้อความในนาทีเดียว — งบต่อคน (core/fair_share) เริ่มใหม่ทุกข้อ · ตรวจของจริงที่ tests/test_withstand_attacks.py
    from core import fair_share
    fair_share.reset_for_tests()
    yield


@pytest.fixture(autouse=True)
def _fresh_billing_counters(monkeypatch):
    """ตัวนับค่า AI รายวันเริ่มที่ 0 ทุกเทสต์ — เดิมยอดของเทสต์ก่อนค้างอยู่ ผลจึงขึ้นกับว่าใครรันก่อนใคร (test_vibe_code เคยล้มเพราะเรื่องนี้)"""
    for name in ("_billed", "_image_billed", "_code_billed"):
        monkeypatch.setattr(L, name, {"day": "", "n": 0})


@pytest.fixture(autouse=True)
def _no_real_usgs(monkeypatch):
    """เทสต์ไม่ยิง USGS / GDACS จริง (ผลจะเปลี่ยนทุกครั้ง และ CI ไม่ควรพึ่งเน็ตภายนอก) — เทสต์ไหนอยากได้ข้อมูลก็แทน _http_get เอง"""
    from core import hazards, quakes

    def _offline(url):
        raise OSError("tests do not call USGS or GDACS")
    for mod in (quakes, hazards):
        monkeypatch.setattr(mod, "_http_get", _offline)
        monkeypatch.setattr(mod, "_cache", {"at": 0.0, "ok": False, "items": []})
    monkeypatch.setattr(quakes, "_wcache", {"at": 0.0, "ok": False, "items": []})
    yield


@pytest.fixture
def app_module():
    return _app


@pytest.fixture
def client(monkeypatch):
    """ผู้ใช้ใหม่ทุกเทสต์ (IP ไม่ซ้ำ) — โควตา/rate limit/สถานะอารมณ์ไม่ปนกัน
    วันของโควตาถูกตรึงไว้ตลอดเทสต์ เพราะวันใหม่เริ่มเที่ยงคืนเวลาไทย (17:00 UTC)
    ถ้า CI รันคร่อมเวลานั้น โควตาจะรีเซ็ตกลางเทสต์"""
    day = _app._today()
    monkeypatch.setattr(_app, "_today", lambda: day)
    ip = "10.%d.%d.%d" % tuple(uuid.uuid4().bytes[:3])
    return TestClient(_app.app, base_url="https://testserver", headers={"cf-connecting-ip": ip})


@pytest.fixture
def user(client):
    """ผู้ใช้ที่ล็อกอินแล้ว (อีเมลไม่ซ้ำ)"""
    email = f"u{uuid.uuid4().hex[:10]}@test.co"
    r = client.post("/register", json={"email": email, "password": "secret12"})
    assert r.status_code == 200
    client.email = email
    return client


def verify_email(email: str) -> None:
    """ทำเหมือนเข้าด้วย Google มาแล้ว 1 ครั้ง (พิสูจน์ว่าเป็นเจ้าของอีเมล) — สิทธิ์ผู้ดูแลต้องใช้
    ไม่ใช้ claim_verified_email เพราะตัวนั้นลบรหัสผ่านทิ้งด้วย (เทสต์ยังล็อกอินด้วยรหัสผ่านต่อ)"""
    from DATABASE.db import get_conn
    conn = get_conn()
    try:
        conn.execute("INSERT OR IGNORE INTO verified_emails (email) VALUES (?)", (email.lower(),))
        conn.commit()
    finally:
        conn.close()


def pytest_collection_modifyitems(config, items):
    """KD_SHARD=K/N → รันเฉพาะไฟล์ในชุดที่ K (CI แบ่งงานให้หลายเครื่องรันพร้อมกัน · tests/_shard.py)"""
    from tests import _shard
    spec = _shard.parse(os.environ.get("KD_SHARD", ""))
    if not spec:
        return
    keep, drop = _shard.select(items, *spec)
    if drop:
        config.hook.pytest_deselected(items=drop)
        items[:] = keep


# KD_DURATIONS_OUT=ไฟล์.json → เก็บเวลารวมของแต่ละไฟล์เทสต์ (วินาที) ไว้อัปเดต tests/ci_durations.json
# ที่ใช้แบ่งชุดใน CI · ไม่ตั้ง = ไม่ทำอะไร
_FILE_SECONDS = {}


def pytest_runtest_logreport(report):
    if os.environ.get("KD_DURATIONS_OUT"):
        f = report.nodeid.split("::", 1)[0]
        _FILE_SECONDS[f] = _FILE_SECONDS.get(f, 0.0) + report.duration


def pytest_sessionfinish(session):
    out = os.environ.get("KD_DURATIONS_OUT")
    if out and _FILE_SECONDS and not hasattr(session.config, "workerinput"):   # เขียนจากตัวคุมเครื่องเดียว (pytest-xdist)
        import json
        with open(out, "w", encoding="utf-8") as fh:
            json.dump({k: round(v, 2) for k, v in sorted(_FILE_SECONDS.items())}, fh, ensure_ascii=False, indent=0)
