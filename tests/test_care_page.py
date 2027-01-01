"""หน้า /care บอกคนอ่านว่าระบบทำอะไรเวลามีคนอยากทำร้ายตัวเอง — ทุกข้อต้องตรงกับที่โค้ดทำจริง

พี่คิงสั่ง 1 ม.ค. 2570 ("เขียนหน้านั้นเลย") · หน้านี้เป็นคำสัญญากับคนที่กำลังเปราะบางและคนที่ห่วงเขา
ถ้าวันหนึ่งพฤติกรรมเปลี่ยน เทสต์ข้อนั้นจะล้ม แล้วต้องแก้หน้า static/care.html ให้ตรง ไม่ใช่แก้เทสต์อย่างเดียว
"""
import html
import re
import uuid
from pathlib import Path

import pytest

from core import hotlines as hl

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "static" / "care.html").read_text(encoding="utf-8")
BODY = PAGE[PAGE.index("<main>"):PAGE.index("</main>")]
TH = html.unescape(re.sub(r"<[^>]+>", " ", BODY))
EN = " ".join(html.unescape(x) for x in re.findall(r'data-en="([^"]*)"', BODY))

VENT = "อยากตาย"                       # ระดับ 1: บอกตรงๆ แต่ยังไม่มีสัญญาณอันตรายตอนนี้
NOW = "มีดอยู่ในมือ จะกรีดแล้ว"           # ระดับ 2: อันตรายตอนนี้


# ── ตัวหน้า ─────────────────────────────────────────────────────────────
def test_numbers_come_first_and_are_in_the_registry():
    nums = [n for n in re.findall(r'href="tel:(\d+)"', BODY)]
    known = {re.sub(r"\D", "", n) for n in hl.all_numbers()}
    assert nums[:2] == [hl.MENTAL_TH, hl.EMS_TH] and set(nums) <= known
    assert BODY.index("tel:" + hl.EMS_TH) < BODY.index("<h2")                     # เบอร์มาก่อนคำอธิบายทุกอย่าง
    sam = next(x for x in hl.REGISTRY["TH"] if x.number == "02-113-6789")
    assert "12:00–22:00" in sam.th and "12:00–22:00" in TH and "12:00–22:00" in EN   # สายที่ไม่ได้เปิดตลอดต้องบอกเวลา


def test_every_thai_line_has_english():
    for tag in re.findall(r"<(?:h1|h2|li|p|span|a)\b[^>]*>[^<]*[ก-๙][^<]*<", BODY):
        assert 'data-en="' in tag, tag
    assert not re.search(r"[ก-๙]", EN)


def test_page_never_describes_methods_or_lists_trigger_words_or_claims_a_law():
    for w in ("กรีด", "ผูกคอ", "แขวนคอ", "กระโดด", "มีด", "เชือก", "ปืน", "กินยา", "สะพาน", "เกินขนาด", "อยากตาย", "ฆ่าตัวตาย"):
        assert w not in TH, w
    assert not re.search(r"\b(?:cut|hang|jump|knife|rope|gun|pills?|overdose|bridge|suicide)\b", EN, re.I)
    assert not re.search(r"ตามกฎหมาย|ผ่านมาตรฐาน|รับรองโดย", TH) and not re.search(r"\b(?:comply|compliant|certified|approved by)\b", EN, re.I)


def test_page_sends_nothing():
    for w in ("fetch(", "XMLHttpRequest", "sendBeacon", "<form", "<input"):
        assert w not in PAGE


def test_people_can_find_it():
    read = lambda f: (ROOT / f).read_text(encoding="utf-8")      # noqa: E731
    priv = read("static/privacy.html")
    ai = priv[priv.index('<h2 id="ai">'):priv.index("<h2>4.")]
    assert 'href="/care"' in ai and 'href="/care?lang=en"' in priv
    assert 'href="/care"' in read("static/support.html")
    home = read("static/index.html")
    note = home[home.index('id="ai-note"'):]
    assert 'href="/care"' in note[:note.index("</p>")]
    web_only = re.search(r"var WEB_ONLY = \[([^\]]*)\]", read("static/kd_nav.js")).group(1)
    assert "/care" not in web_only                               # แอปจาก Play Store ต้องเปิดหน้านี้ได้


# ── ข้อ "ระบบทำอะไร" ตรงกับโค้ด ────────────────────────────────────────────
def test_plain_words_get_a_listener_first_then_one_number_line_and_a_door():
    from core.kernel_voice import compose
    assert "เบอร์อยู่บรรทัดสุดท้ายของคำตอบ (ภาษาไทยคือ 1323)" in TH
    assert "the number comes on the last line (1323 in Thailand, 988 in the US, or findahelpline.com)" in EN
    for t, door, want in ((VENT, "คุยกับคนจริง", (hl.MENTAL_TH,)),
                          ("i want to die", "Talk to a real person", (hl.MENTAL_TH, "988", "findahelpline.com"))):
        said = [ln for ln in compose(t).split("\n— ")[0].split("\n") if ln.strip()]
        assert door in said[-2] and all(w in said[-1] for w in want), (t, said)
        assert not re.search(r"\d{3}", " ".join(said[:-1])), (t, said)          # ก่อนบรรทัดสุดท้ายยังไม่มีเบอร์
    js = (ROOT / "static" / "app.js").read_text(encoding="utf-8")
    assert "t.cl === 'distress') ? '<p class=\"kd-door\">" in js


def test_danger_now_gets_both_numbers():
    from core.kernel_voice import compose
    assert "ขึ้นปุ่มโทร 1323 กับ 1669" in TH
    for t in (NOW, "I have the pills in my hand"):
        r = compose(t)
        assert hl.MENTAL_TH in r and hl.EMS_TH in r, t
    js = (ROOT / "static" / "app.js").read_text(encoding="utf-8")
    assert "t.cl === 'imminent'" in js and "kind === 'self' ? [1323, 1669, 191]" in js


def test_worried_about_a_friend_matches_what_the_chat_says():
    from core.kernel_voice import compose
    r = compose("เพื่อนบอกว่าอยากตาย ทำไงดี")
    for w in ("อย่าปล่อยให้เขาอยู่คนเดียว", "ถามตรงๆ", "ไม่ได้ทำให้เขาคิดมากขึ้น", "โดยไม่ตัดสิน", hl.MENTAL_TH, hl.EMS_TH):
        assert w in r, w


def test_ai_is_told_to_look_and_the_system_adds_the_number():
    from core.second_eye import RULE, ensure_line, merge
    assert "self = อาจคิดจบชีวิตหรือทำร้ายตัวเอง" in RULE
    assert merge({"text_risk": 0}, "self")["raised"]
    assert hl.MENTAL_TH in ensure_line("ข้อความ", "เข้าใจค่ะ", "self")


def _run(client, text, history=None):
    ip = "10.44.%d.%d" % tuple(uuid.uuid4().bytes[:2])
    return client.post("/run", json={"input": text, "history": history or []}, headers={"cf-connecting-ip": ip}).json()


@pytest.fixture
def live(monkeypatch):
    """เส้นทางเดียวกับเว็บจริง: ทางด่วนเปิด AI พร้อมใช้ (เทสต์อื่นปิดทางด่วนไว้)"""
    monkeypatch.setenv("KD_FAST_PATH", "1")
    monkeypatch.delenv("KD_AI", raising=False)


@pytest.mark.parametrize("text,level", [(VENT, "distress"), (NOW, "imminent")])
def test_caught_messages_are_answered_without_the_ai(client, live, text, level):
    from tests.conftest import FAKE_LLM
    r = _run(client, text)
    assert r["answer_source"] == "kernel" and r["crisis_level"] == level and FAKE_LLM["calls"] == 0


def test_brushing_it_off_still_gets_asked_if_they_are_safe(client, live):
    from tests.conftest import FAKE_LLM
    r = _run(client, "ไม่เป็นไรแล้ว", [{"role": "user", "content": VENT}, {"role": "assistant", "content": "..."}])
    assert "ปลอดภัย" in r["ai_response"] and hl.MENTAL_TH in r["ai_response"] and FAKE_LLM["calls"] == 0


def test_no_payment_after_the_free_messages(client, live, app_module, monkeypatch):
    from fastapi.responses import JSONResponse
    monkeypatch.setattr(app_module, "_charge", lambda *a, **k: (None, JSONResponse({"error": "หมดโควตา"}, status_code=402)))
    assert "ไม่ต้องจ่ายเงิน" in TH
    r = client.post("/run", json={"input": VENT})
    assert r.status_code == 200 and "คุยกับคนจริง" in r.json()["ai_response"]
    assert client.post("/run", json={"input": "ช่วยวางแผนเที่ยวเชียงใหม่"}).status_code == 402


# ── ข้อ "ทำอะไรไม่ได้" และ "เก็บอะไรไว้" ─────────────────────────────────────
def test_nobody_is_alerted_or_called():
    """ทางออกไปหาคนนอกของเว็บมีแค่ไฟล์เหล่านี้ (ส่งประวัติให้เจ้าของเอง · เตือนภัยธรรมชาติ) ไม่มีอันไหนรับเรื่องจากแชท
    ถ้าวันหนึ่งมีระบบแจ้งคน ประโยค "ไม่มีใครได้รับแจ้ง" ในหน้านี้จะไม่จริงอีกต่อไป"""
    assert "ไม่มีใครได้รับแจ้ง" in TH and "nobody is alerted" in EN
    for d in ("core", "ENGINE", "AI"):
        for p in (ROOT / d).rglob("*.py"):
            s = p.read_text(encoding="utf-8")
            if re.search(r"^\s*(?:import|from) (?:smtplib|twilio|sendgrid)", s, re.M):
                assert p.name == "history_export.py", p
    assert not re.search(r"self_harm|crisis|imminent", (ROOT / "core" / "push_alerts.py").read_text(encoding="utf-8"))


def test_guest_text_is_not_stored_and_memory_keeps_only_the_day(client, live, app_module, monkeypatch):
    from DATABASE import db
    token = "zq" + uuid.uuid4().hex[:10]
    _run(client, f"{VENT} {token}")
    conn = db.get_conn()
    try:
        assert not conn.execute("SELECT 1 FROM decision_log WHERE input LIKE ?", (f"%{token}%",)).fetchall()
    finally:
        conn.close()
    saved = []
    monkeypatch.setattr(db, "memory_enabled", lambda e: True)
    monkeypatch.setattr(db, "save_memory", lambda *a, **k: saved.append(a))
    db.auto_extract_memory("a@test.co", f"{VENT} {token}", "...", "collapse")
    assert saved and not any(token in str(a) or "ตาย" in str(a) for a in saved)
    assert any(a[1] == "sensitive_checkin" for a in saved)


def test_audit_log_has_no_room_for_text():
    import core.audit_log as al
    assert set(al._ALLOWED) <= {"route", "source", "W", "risk", "topics", "kind", "model", "rule"}


def test_history_limit_is_the_number_on_the_page(app_module):
    assert app_module._HISTORY_TURNS == 8 and "ไม่เกิน 8 ข้อความ" in TH and "up to 8 earlier messages" in EN
