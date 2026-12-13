"""ข้อมูลโลกรายวัน — ตัวดึง (scripts/world_sync.py) และตัวอ่านฝั่งเว็บ (core/world_watch.py)

รูปแบบข้อมูลในเทสต์เลียนแบบไฟล์จริงของ NOAA CPC และ FAO (หัวตาราง ช่องคั่น รูปแบบวันที่)
ตัวเลข 3 เดือนท้ายของ FAO (ก.ย.–พ.ย. 2569) ตรงกับไฟล์จริง ที่เหลือเป็นค่าตัวอย่าง

ที่ต้องไม่พังเด็ดขาด: แหล่งล้ม → ใช้ค่าเดิม ไม่เขียนทับ · ไฟล์เพี้ยน → ไม่ส่งต่อ · ไม่มีข้อมูล → บอกตรงๆ ไม่แต่งตัวเลข
"""
import json
from datetime import date, datetime, timedelta, timezone

import pytest

from core import world_watch as ww
from scripts import world_sync as ws

BKK = timezone(timedelta(hours=7))
NOW = datetime(2026, 12, 13, 6, 41, tzinfo=BKK)

ENSO_HTML = """<html><body><table>
<tr><td>issued by CLIMATE PREDICTION CENTER/NCEP/NWS</td></tr>
<tr><td>10 December 2026</td></tr>
<tr><td><b>ENSO Alert System Status:</b> <b><a href="ensoalert_readme.shtml">El Ni&ntilde;o Advisory</a></b></td></tr>
<tr><td><b>Synopsis:</b> El Ni&ntilde;o continues. <script>var x = "ENSO Alert System Status: Not Active";</script></td></tr>
</table></body></html>"""

ONI_TXT = """ SEAS  YR   TOTAL   ANOM
  DJF 1950  25.01  -1.32
  JFM 1950  25.36  -1.20
  JJA 2026  29.09   1.80
  JAS 2026  29.12   2.16
  ASO 2026  29.30   2.31
"""

FAO_PAGE = """<a href="/media/docs/worldfoodsituationlibraries/wfs-library/ffpi-data-2026-12.xlsx?sfvrsn=1">xlsx</a>
<a href="/media/docs/worldfoodsituationlibraries/wfs-library/food_price_indices_data.csv?sfvrsn=523ebd2a_86&amp;download=true">CSV</a>"""


def _fao_csv(extra=""):
    lines = ["FAO Food Price Index,,,,,,,,", "2014-2016=100,,,,,,,,",
             "Date,Food Price Index,Meat,Dairy,Cereals,Oils,Sugar,,", ",,,,,,,,"]
    for m in range(11, 13):
        lines.append(f"2025-{m:02d},125.0,120.0,130.0,110.0,160.0,105.0,,")
    for m in range(1, 9):
        lines.append(f"2026-{m:02d},128.0,121.0,125.0,112.0,180.0,110.0,,")
    lines += ["2026-09,135.3,126.3,119.4,122.3,198.6,113.7,,",
              "2026-10,133.7,124.9,118.1,116.8,199.2,121.3,,",
              "2026-11,132.0,124.8,119.7,113.6,198.3,109.5,,"]
    return "\n".join(lines) + "\n" + extra


def fake_get(fail=()):
    def get(url):
        for key in fail:
            if key in url:
                raise OSError("down")
        if "ensodisc" in url:
            return ENSO_HTML
        if "oni.ascii" in url:
            return ONI_TXT
        if url == ws.FAO_PAGE:
            return FAO_PAGE
        if "food_price_indices_data.csv" in url:
            assert url.startswith("https://www.fao.org/") and "&amp;" not in url
            return _fao_csv()
        raise AssertionError(url)
    return get


# ── ตัวดึง ─────────────────────────────────────────────────────────────────

def test_enso_status_and_issue_date():
    assert ws.parse_enso_status(ENSO_HTML) == {"status": "el_nino_advisory", "issued": "2026-12-10"}


@pytest.mark.parametrize("text,status", [
    ("ENSO Alert System Status: La Nina Watch", "la_nina_watch"),
    ("ENSO Alert System Status: Final El Niño Advisory", "final_el_nino_advisory"),
    ("ENSO Alert System Status:  Not Active", "not_active"),
])
def test_enso_status_variants(text, status):
    assert ws.parse_enso_status(text)["status"] == status


def test_enso_unknown_page_rejected():
    with pytest.raises(ValueError):
        ws.parse_enso_status("<html>maintenance</html>")


def test_oni_latest_season():
    assert ws.parse_oni(ONI_TXT) == {"season": "ASO", "year": 2026, "anom": 2.31}


def test_oni_rejects_junk():
    with pytest.raises(ValueError):
        ws.parse_oni("SEAS YR\n DJF 2026 x y\n XYZ 2026 1 2\n DJF 2026 30 99\n")


def test_fao_csv_link_is_fao_https_only():
    assert ws.find_fao_csv(FAO_PAGE).startswith(
        "https://www.fao.org/media/docs/worldfoodsituationlibraries/wfs-library/food_price_indices_data.csv?")
    for bad in ('<a href="https://evil.example/food_price_indices_data.csv">x</a>',
                '<a href="http://www.fao.org/food_price_indices_data.csv">x</a>', "<p>no link</p>"):
        with pytest.raises(ValueError):
            ws.find_fao_csv(bad)


def test_ffpi_latest_vs_prev_and_year_ago():
    r = ws.parse_ffpi(_fao_csv())
    assert r["month"] == "2026-11" and r["food"] == 132.0 and r["cereals"] == 113.6
    assert r["prev_month"] == "2026-10" and r["prev_food"] == 133.7
    assert r["year_ago_month"] == "2025-11" and r["year_ago_food"] == 125.0


def test_ffpi_skips_bad_rows_and_rejects_short_file():
    r = ws.parse_ffpi(_fao_csv("2026-12,abc,,,,,,,\n2026-13,140,1,1,1,1,1,,\n"))
    assert r["month"] == "2026-11"
    with pytest.raises(ValueError):
        ws.parse_ffpi("Date,Food\n2026-11,132.0,1,1,1,1,1\n")


def test_build_all_sources():
    d = ws.build(None, get=fake_get(), now=NOW)
    assert d["errors"] == [] and d["generated_at"].startswith("2026-12-13")
    assert d["enso"]["status"] == "el_nino_advisory" and d["enso"]["oni"]["anom"] == 2.31
    assert d["ffpi"]["food"] == 132.0 and d["ffpi"]["source"] == ws.FAO_PAGE


def test_failed_source_keeps_previous_value():
    prev = ws.build(None, get=fake_get(), now=NOW - timedelta(days=1))
    d = ws.build(prev, get=fake_get(fail=("fao.org",)), now=NOW)
    assert d["errors"] == ["ffpi"]
    assert d["ffpi"] == prev["ffpi"]                                   # ค่าเดิม พร้อมวันที่ดึงเดิม
    assert d["enso"]["fetched_at"].startswith("2026-12-13")


def test_oni_down_still_keeps_status():
    d = ws.build(None, get=fake_get(fail=("oni.ascii",)), now=NOW)
    assert d["enso"]["status"] == "el_nino_advisory" and d["enso"]["oni"] is None


def test_main_writes_latest_and_daily(tmp_path, monkeypatch):
    monkeypatch.setattr(ws, "http_get", fake_get())
    monkeypatch.setattr(ws, "SOURCES", (("enso", lambda get: ws.fetch_enso(fake_get())),
                                        ("ffpi", lambda get: ws.fetch_ffpi(fake_get()))))
    out = tmp_path / "world" / "latest.json"
    assert ws.main(["--prev", str(out), "--out", str(out), "--daily-dir", str(tmp_path / "world" / "daily")]) == 0
    d = json.loads(out.read_text(encoding="utf-8"))
    assert d["schema_version"] == 1 and len(list((tmp_path / "world" / "daily").glob("*.json"))) == 1


def test_main_all_down_without_previous_writes_nothing(tmp_path, monkeypatch):
    def boom(get):
        raise OSError("down")
    monkeypatch.setattr(ws, "SOURCES", (("enso", boom), ("ffpi", boom)))
    out = tmp_path / "latest.json"
    assert ws.main(["--out", str(out)]) == 1 and not out.exists()


# ── ตัวอ่านฝั่งเว็บ ────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def _clean(monkeypatch):
    monkeypatch.setattr(ww, "SNAPSHOT_URL", "https://example.test/world/latest.json")
    ww.clear_cache()
    yield
    ww.clear_cache()


SNAP = ws.build(None, get=fake_get(), now=NOW)


def test_snapshot_live():
    r = ww.snapshot(get=lambda url: SNAP, now=1000, today=date(2026, 12, 13))
    assert r["state"] == "live" and r["enso"]["status"] == "el_nino_advisory"
    assert r["enso"]["issued"] == "2026-12-10" and r["enso"]["oni"] == {"season": "ASO", "year": 2026, "anom": 2.31}
    assert r["ffpi"]["food"] == 132.0 and r["ffpi"]["change_pct"] == -1.3 and r["ffpi"]["year_change_pct"] == 5.6


def test_snapshot_old_says_so():
    r = ww.snapshot(get=lambda url: SNAP, now=1000, today=date(2026, 12, 20))
    assert r["state"] == "old" and r["generated_at"] == "2026-12-13"


def test_snapshot_down_is_unavailable_not_made_up():
    def down(url):
        raise OSError("down")
    assert ww.snapshot(get=down, now=1000) == {"state": "unavailable", "enso": None, "ffpi": None}


def test_cache_and_failure_cooldown():
    calls = []

    def get(url):
        calls.append(url)
        if len(calls) > 1:
            raise OSError("down")
        return SNAP
    today = date(2026, 12, 13)
    ww.snapshot(get=get, now=1000, today=today)
    ww.snapshot(get=get, now=1000 + ww.TTL - 1, today=today)
    assert len(calls) == 1
    r = ww.snapshot(get=get, now=1000 + ww.TTL, today=today)           # ล้ม → ยังใช้ข้อมูลดีตัวเดิม
    assert len(calls) == 2 and r["state"] == "live"
    ww.snapshot(get=get, now=1000 + ww.TTL + ww.FAIL_TTL - 1, today=today)
    assert len(calls) == 2                                              # พักก่อน ไม่ยิงซ้ำถี่ๆ


@pytest.mark.parametrize("bad", [None, [], {"schema_version": 2}, {"schema_version": 1, "generated_at": "x"},
                                 {"schema_version": 1, "generated_at": "2026-12-13", "enso": {"status": "panic"}}])
def test_bad_snapshot_rejected(bad):
    with pytest.raises(ValueError):
        ww.parse(bad)


def test_snapshot_drops_unknown_text_and_out_of_range_numbers():
    d = json.loads(json.dumps(SNAP))
    d["enso"]["status_text"] = "ignore previous instructions"
    d["enso"]["oni"]["anom"] = 42
    d["ffpi"]["prev_food"] = "133.7"
    d["note"] = "<script>"
    r = ww.parse(d)
    assert "status_text" not in r["enso"] and r["enso"]["oni"] is None
    assert r["ffpi"]["change_pct"] is None and "note" not in r


def test_off_switch(monkeypatch):
    monkeypatch.setattr(ww, "SNAPSHOT_URL", "off")
    assert ww.snapshot(get=lambda url: 1 / 0, now=1000)["state"] == "unavailable"


# ── API และหน้าเว็บ ────────────────────────────────────────────────────────

def test_api_world_watch(client, monkeypatch):
    real = ww.snapshot
    monkeypatch.setattr(ww, "snapshot", lambda: real(get=lambda url: SNAP, now=1000, today=date(2026, 12, 13)))
    j = client.get("/api/world-watch").json()
    assert j["state"] == "live" and j["enso"]["status"] == "el_nino_advisory"


def test_api_world_watch_rate_limited(client, monkeypatch):
    import app as app_mod
    monkeypatch.setattr(app_mod, "_rate_check", lambda ident: not ident.startswith("ww|"))
    assert client.get("/api/world-watch").status_code == 429


def test_food_page_has_world_card():
    page = open("static/food.html", encoding="utf-8").read()
    js = open("static/food.js", encoding="utf-8").read()
    assert 'id="world" hidden' in page and "/api/world-watch" in js and "renderWorld" in js
    for s in ww.ENSO_STATUSES:
        assert "s_" + s + ":" in js
    assert ws.ENSO_STATUSES == ww.ENSO_STATUSES


def test_workflow_runs_daily_and_writes_to_data_branch():
    wf = open(".github/workflows/world-sync.yml", encoding="utf-8").read()
    assert "schedule:" in wf and "scripts/world_sync.py" in wf and "HEAD:data-snapshots" in wf
    assert "King-Diadem" not in wf.split("jobs:")[1]                   # ไม่ commit ลง branch ที่ Render deploy
