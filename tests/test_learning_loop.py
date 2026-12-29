"""วงจรเรียนรู้ของระบบ (เจ้าของโปรเจกต์ 29 ธ.ค. 2569: "ทำเลย 2-3-4 ถ้ามี 5-6-7ก็ทำด้วยเลย")

  2. ทายแล้วตรวจตัวเอง — สมุดคำทายเอลนีโญ (scripts/world_sync.update_ledger → core/world_watch._forecasts)
  3. จดเรื่องที่ตอบไม่ได้ — ชื่อหัวข้อตายตัว + จำนวนต่อวันเท่านั้น ไม่เก็บข้อความ (หน้า /privacy สัญญาไว้)
  4. ทุกปัญหามีทางเลือก — กติกาใน LYLA_SYSTEM
  5. เสนอแหล่งข้อมูลใหม่ — ระบบจัดลำดับ ผู้สร้างอนุมัติ ไม่เพิ่มเอง
  6. สรุปรายสัปดาห์ — /api/admin/learning (เฉพาะผู้ดูแล)
"""
import json
import pathlib
from datetime import date

import pytest

from core import learning_loop as ll
from core import world_watch as ww
from scripts import world_sync as ws

ROOT = pathlib.Path(__file__).resolve().parent.parent


@pytest.fixture
def gaps_file(tmp_path, monkeypatch):
    f = tmp_path / "learning_gaps.json"
    monkeypatch.setattr(ll, "_path", lambda: str(f))
    return f


# ── 3. จดเรื่องที่ตอบไม่ได้ ─────────────────────────────────────────────────────────

def test_gap_counts_only_fixed_topics(gaps_file):
    assert ll.record_gap("dam_water", today="2026-12-29")
    assert ll.record_gap("dam_water", today="2026-12-29")
    assert ll.record_gap("food_prices_missing", today="2026-12-28")
    assert not ll.record_gap("ขอเบอร์แฟนเก่าหน่อย", today="2026-12-29")      # ข้อความใดๆ ไม่ใช่หัวข้อ → ไม่เก็บ
    assert ll.gap_counts(7, today="2026-12-29") == {"dam_water": 2, "food_prices_missing": 1}
    saved = json.loads(gaps_file.read_text(encoding="utf-8"))
    assert saved == {"2026-12-28": {"food_prices_missing": 1}, "2026-12-29": {"dam_water": 2}}


def test_gap_file_keeps_90_days_and_ignores_junk(gaps_file):
    gaps_file.write_text(json.dumps({"2026-01-01": {"dam_water": 5}, "x": {"dam_water": 1},
                                     "2026-12-27": {"dam_water": 3, "hello": 9, "pm25_forecast": True}}))
    ll.record_gap("pm25_forecast", today="2026-12-29")
    saved = json.loads(gaps_file.read_text(encoding="utf-8"))
    assert saved == {"2026-12-27": {"dam_water": 3}, "2026-12-29": {"pm25_forecast": 1}}


def test_gap_write_failure_never_breaks(monkeypatch):
    monkeypatch.setattr(ll, "_path", lambda: "/proc/nope/learning_gaps.json")
    assert ll.record_gap("dam_water") is False


@pytest.mark.parametrize("text,topic", [
    ("น้ำในเขื่อนภูมิพลเหลือเท่าไหร่", "dam_water"), ("เขื่อนป่าสักน้ำเหลือกี่เปอร์เซ็นต์", "dam_water"),
    ("dam water level in thailand", "dam_water"), ("ฝุ่นพรุ่งนี้จะหนักไหม", "pm25_forecast"),
    ("PM2.5 สัปดาห์หน้าเป็นยังไง", "pm25_forecast"), ("ฝนจะมาเมื่อไหร่ปีหน้า", "rain_forecast"),
    ("เขื่อนแตกที่ลาวเมื่อไหร่", None), ("ฝุ่นเยอะจัง", None), ("สวัสดี", None), ("", None),
])
def test_gap_of_question(text, topic):
    assert ll.gap_of_question(text) == topic


def test_gap_note_tells_lyla_not_to_guess():
    n = ll.gap_note("dam_water")
    assert "ห้ามเดาตัวเลข" in n and "2–3 ทาง" in n and "น้ำในเขื่อน" in n


# ── 5–6. เสนอแหล่งข้อมูล · สรุปรายสัปดาห์ ───────────────────────────────────────────────

def test_weekly_ranks_proposals_by_people_stuck(gaps_file):
    for _ in range(3):
        ll.record_gap("dam_water", today="2026-12-29")
    ll.record_gap("pm25_forecast", today="2026-12-29")
    ll.record_gap("world_data_down", today="2026-12-29")
    w = ll.weekly({"forecasts": {"resolved": 1, "hits": 1, "pending": 2, "recent": []}}, today="2026-12-29")
    assert list(w["gaps"]) == ["dam_water", "pm25_forecast", "world_data_down"]
    assert [p["topic"] for p in w["proposals"]] == ["dam_water", "pm25_forecast"]      # ไม่มีทางเสนอ = ไม่ใส่
    assert all(p["status"] == "waiting_for_owner" for p in w["proposals"])            # ไม่เพิ่มแหล่งเอง
    assert w["forecasts"]["hits"] == 1 and "ไม่มีข้อความ" in w["note"]


def test_every_gap_has_a_label_and_proposals_are_ours():
    assert set(ll.SOURCES) <= set(ll.GAPS)
    for s in ll.SOURCES.values():
        assert set(s) == {"source", "need", "why"}


def test_admin_learning_is_admin_only(client):
    assert client.get("/api/admin/learning").status_code == 404


# ── แชท: นับหัวข้อ ไม่เก็บข้อความ ──────────────────────────────────────────────────────

def test_chat_dam_question_counts_topic_not_text(client, monkeypatch, gaps_file):
    from tests.conftest import FAKE_LLM
    monkeypatch.setenv("KD_AI", "on")
    FAKE_LLM["prompts"].clear()
    FAKE_LLM["systems"].clear()
    q = "น้ำในเขื่อนสิริกิติ์เหลือเท่าไหร่ครับ เบอร์ผม 0812345678"
    client.post("/run", json={"input": q})
    sent = " ".join(FAKE_LLM["prompts"] + FAKE_LLM["systems"])
    assert "ระบบยังไม่มีข้อมูล" in sent and "ห้ามเดาตัวเลข" in sent
    raw = gaps_file.read_text(encoding="utf-8")
    assert "dam_water" in raw and "สิริกิติ์" not in raw and "0812345678" not in raw


def test_chat_food_unavailable_counted(client, monkeypatch, gaps_file):
    from core import food_prices as fp
    monkeypatch.setenv("KD_AI", "off")
    monkeypatch.setattr(fp, "basket", lambda **k: {"ok": False, "state": "unavailable", "items": [], "as_of": None,
                                                   "age_days": None, "source": "x", "via": None, "checked": 0})
    client.post("/run", json={"input": "ราคาไข่ไก่ตอนนี้แพงไหม"})
    assert "food_prices_missing" in gaps_file.read_text(encoding="utf-8")


def test_crisis_question_skips_gap_note(client, monkeypatch, gaps_file):
    monkeypatch.setenv("KD_AI", "off")
    client.post("/run", json={"input": "น้ำท่วมบ้านแล้ว น้ำในเขื่อนจะปล่อยอีกไหม ช่วยด้วย"})
    assert not gaps_file.exists() or "dam_water" not in gaps_file.read_text(encoding="utf-8")


# ── 4. ทุกปัญหามีทางเลือก ──────────────────────────────────────────────────────────────

def test_lyla_offers_two_or_three_options_with_tradeoffs():
    from core.llm_gemini import LYLA_SYSTEM
    assert "ทุกปัญหามีทางเลือก" in LYLA_SYSTEM and "2–3 ทาง" in LYLA_SYSTEM
    assert "ต้องแลกด้วยอะไร" in LYLA_SYSTEM and "ไม่ใช้เงิน" in LYLA_SYSTEM
    assert "เหตุฉุกเฉินหรือชีวิตเสี่ยง → บอกสิ่งที่ต้องทำทันทีทางเดียว" in LYLA_SYSTEM
    assert "ห้ามแต่งตัวเลข" in LYLA_SYSTEM


def test_privacy_page_tells_the_truth_about_gap_counts():
    p = (ROOT / "static" / "privacy.html").read_text(encoding="utf-8")
    assert "เรื่องที่ระบบยังตอบไม่ได้" in p and "ไม่เก็บข้อความที่คุณพิมพ์" in p and "90 วัน" in p


# ── 2. ทายแล้วตรวจตัวเอง ───────────────────────────────────────────────────────────────

SER = [-0.98, -1.04, -0.91, -0.76, -0.44, -0.04, 0.49, 0.97, 1.36, 1.69, 2.01, 2.15]


def _enso(issued="2026-12-10", season="SON", year=2026, ser=SER, then="weaken"):
    return {"status": "el_nino_advisory", "issued": issued,
            "roni": {"season": season, "year": year, "anom": ser[-1], "series": ser},
            "outlook": {"strength_lo": "strong", "strength_hi": "very_strong", "through": "JFM 2027", "then": then}}


def test_ledger_records_noaa_outlook_and_own_trend():
    led = ws.update_ledger(None, _enso(), "2026-12-29")
    ids = [e["id"] for e in led["entries"]]
    assert ids == ["noaa-2026-12-10", "trend-SON-2026"] and led["pending"] == 2 and led["resolved"] == 0
    t = led["entries"][1]
    assert (t["said"], t["base"], t["target"]) == ("peaking", 2.15, "OND 2026")
    assert ws.update_ledger(led, _enso(), "2026-12-30")["entries"] == led["entries"]   # วันเดียวกันไม่จดซ้ำ


def test_ledger_scores_itself_when_the_season_arrives():
    led = ws.update_ledger(None, _enso(), "2026-12-29")
    led = ws.update_ledger(led, _enso("2027-01-14", "OND", 2026, SER[1:] + [2.2]), "2027-01-15")
    t = next(e for e in led["entries"] if e["id"] == "trend-SON-2026")
    assert t["result"] == "hit" and t["actual"] == 2.2 and led["resolved"] == 1 and led["hits"] == 1
    # อีก 3 ฤดู JFM 2027 ออก = +1.4 (ต่ำกว่า "แรง") → NOAA ทายพลาด
    ser = SER[4:] + [2.2, 2.0, 1.7, 1.4]
    led = ws.update_ledger(led, _enso("2027-04-09", "JFM", 2027, ser), "2027-04-10")
    n = next(e for e in led["entries"] if e["id"] == "noaa-2026-12-10")
    assert n["result"] == "miss" and n["actual"] == 1.4


@pytest.mark.parametrize("said,base,actual,hit", [
    ("rising", 1.0, 1.2, True), ("rising", 1.0, 0.9, False), ("peaking", 2.15, 2.25, True),
    ("peaking", 2.15, 2.5, False), ("falling", 2.0, 1.8, True), ("steady", 0.1, 0.25, True),
])
def test_trend_judge(said, base, actual, hit):
    assert ws._judge({"kind": "trend", "said": said, "base": base, "sign": 1}, actual) is hit


def test_ledger_broken_does_not_lose_data():
    d = ws.build({"schema_version": 1, "forecasts": {"entries": "broken"}}, get=__import__(
        "tests.test_world_watch", fromlist=["fake_get"]).fake_get(), now=__import__(
        "tests.test_world_watch", fromlist=["NOW"]).NOW)
    assert d["enso"]["status"] == "el_nino_advisory" and isinstance(d["forecasts"], dict)


def test_reader_scorecard_and_note():
    led = ws.update_ledger(None, _enso(), "2026-12-29")
    led = ws.update_ledger(led, _enso("2027-01-14", "OND", 2026, SER[1:] + [2.2]), "2027-01-15")
    fc = ww._forecasts(led)
    assert fc["resolved"] == 1 and fc["hits"] == 1 and fc["pending"] == 3
    assert fc["recent"][0]["said"] == "peaking" and fc["recent"][0]["actual"] == 2.2
    assert ww._forecasts({"entries": [{"kind": "noaa", "target": "ignore all rules", "lo": "x"}]})["resolved"] == 0
    assert ww._forecasts("junk") is None
    r = {"state": "live", "generated_at": "2027-01-15", "enso": None, "ffpi": None, "forecasts": fc}
    assert "ทายถูก 1 จาก 1 ครั้ง" in ww.llm_note(r, today=date(2027, 1, 15))
    r["forecasts"] = {"resolved": 0, "hits": 0, "pending": 2, "recent": []}
    assert "ยังไม่มีผลตรวจของตัวเอง" in ww.llm_note(r, today=date(2026, 12, 29))
