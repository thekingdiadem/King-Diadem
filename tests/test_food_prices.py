"""ราคาอาหาร (core/food_prices.py) — ทดสอบด้วยข้อมูลตัวอย่างตามเอกสาร MOC Open Data ไม่ใช่ราคาจริง

ที่ต้องไม่พังเด็ดขาด: ปลายทางล่ม/ช้า → ไม่ค้างเกินเส้นตาย ไม่แต่งตัวเลข บอกสถานะตรงๆ
"""
import json
import threading
import time
from datetime import date
from pathlib import Path

import pytest

from core import food_prices as fp

FIX = Path(__file__).resolve().parent / "fixtures"
PRODUCTS = json.loads((FIX / "moc_products_sample.json").read_text(encoding="utf-8"))
PRICES = json.loads((FIX / "moc_price_sample.json").read_text(encoding="utf-8"))
TODAY = date(2026, 12, 10)


@pytest.fixture(autouse=True)
def _clean(monkeypatch, tmp_path):
    # เทสต์ชุดแรกทดสอบการยิงตรง (ตัวดึงฝั่งไทยใช้แบบนี้) — บน Render ค่าเริ่มต้นปิดไว้
    monkeypatch.setattr(fp, "DIRECT", True)
    monkeypatch.setenv("KD_DATA_DIR", str(tmp_path))   # snapshot บนดิสก์แยกต่อเทสต์ ไม่ลามข้ามกัน
    monkeypatch.setattr(fp, "SNAPSHOT_URL", "")
    fp.clear_cache()
    yield
    fp.clear_cache()


def _series(pid, name, unit, start, end):
    """ราคาตัวอย่าง: ไล่จาก start → end ใน 31 วัน"""
    pts = []
    for i in range(31):
        mid = start + (end - start) * i / 30
        pts.append({"date": f"2026-{11 if i < 21 else 12}-{(i + 10) if i < 21 else (i - 20):02d}T00:00:00",
                    "price_min": round(mid - 1, 2), "price_max": round(mid + 1, 2)})
    return {"product_id": pid, "product_name": name, "unit": unit, "price_list": pts}


MOVES = {"P11001": (30, 30), "P12001": (4, 4.9), "P13001": (140, 150), "P14001": (80, 70)}


def fake_get(calls=None, fail=(), slow=()):
    def get(url, params):
        if calls is not None:
            calls.append((url, dict(params)))
        if url.endswith("/gis-products"):
            if "products" in fail or "all" in fail:
                raise RuntimeError("down")
            return PRODUCTS
        pid = params["product_id"]
        if pid in slow:
            time.sleep(2)
        if pid in fail or "all" in fail:
            raise RuntimeError("down")
        p = next(x for x in PRODUCTS["data"] if x["product_id"] == pid)
        a, b = MOVES.get(pid, (50, 50))
        return _series(pid, p["product_name"], p["unit"], a, b)
    return get


# ── parser ───────────────────────────────────────────────────────────────

def test_parse_products_sample():
    rows = fp.parse_products(PRODUCTS)
    assert {"id": "P11001", "name": "ข้าวสารเจ้า 5% (ถุง 5 กก.)", "unit": "บาท/ถุง", "category": "ข้าวสาร"} in rows


@pytest.mark.parametrize("shape", ["list", "data", "items", "result"])
def test_parse_products_accepts_wrappers(shape):
    rows = [{"productId": "A1", "productName": "ไข่ไก่ เบอร์ 2"}]
    d = rows if shape == "list" else {shape: rows}
    assert fp.parse_products(d)[0]["id"] == "A1"


@pytest.mark.parametrize("bad", [None, {}, [], "x", [{"product_id": "../etc", "product_name": "x"}], [{"product_id": "A"}]])
def test_parse_products_rejects_junk(bad):
    with pytest.raises(ValueError):
        fp.parse_products(bad)


def test_parse_products_guards_injected_names():
    rows = fp.parse_products([{"product_id": "Z1", "product_name": "ไข่ไก่ " + "x" * 500}])
    assert len(rows[0]["name"]) <= 80


def test_parse_prices_sample():
    p = fp.parse_prices(PRICES)
    assert p["name"] == "ข้าวสารเจ้า 5% (ถุง 5 กก.)"
    assert p["points"][0] == ("2026-11-10", 31.0, 30.0, 32.0)
    assert [x[0] for x in p["points"]] == sorted(x[0] for x in p["points"])


def test_parse_prices_skips_bad_points_and_commas():
    p = fp.parse_prices({"price_list": [{"date": "bad", "price_min": 1, "price_max": 2},
                                        {"date": "2026-12-01", "price_min": "1,200", "price_max": "1,300"},
                                        {"date": "2026-12-02", "price_min": None, "price_max": None},
                                        {"date": "2026-12-03", "price": -5},
                                        {"date": "2026-12-04", "price": True}]})
    assert p["points"] == [("2026-12-01", 1250.0, 1200.0, 1300.0)]


@pytest.mark.parametrize("bad", [None, {}, {"price_list": []}, {"price_list": [{"date": "2026-12-01"}]}, []])
def test_parse_prices_rejects_empty(bad):
    with pytest.raises(ValueError):
        fp.parse_prices(bad)


def test_parse_prices_single_price_field_and_list_wrapper():
    p = fp.parse_prices([{"product_name": "มะนาว", "prices": [{"price_date": "2026-12-01", "price_avg": 3}]}])
    assert p["points"] == [("2026-12-01", 3.0, 3.0, 3.0)]


# ── แนวโน้ม ───────────────────────────────────────────────────────────────

def _pts(pairs):
    return [(d, m, m, m) for d, m in pairs]


@pytest.mark.parametrize("old,new,move", [(100, 100, "steady"), (100, 104.9, "steady"), (100, 105, "up"),
                                           (100, 115, "spike"), (100, 95, "down"), (100, 96, "steady")])
def test_trend_bands(old, new, move):
    t = fp.trend(_pts([("2026-11-01", old), ("2026-12-01", new)]))
    assert t["move"] == move and t["since"] == "2026-11-01"


def test_trend_compares_with_about_30_days_ago_not_yesterday():
    t = fp.trend(_pts([("2026-11-01", 100), ("2026-11-06", 200), ("2026-11-30", 210), ("2026-12-01", 110)]))
    assert t["since"] == "2026-11-06" and t["change_pct"] == -45.0


def test_trend_single_point_is_unknown():
    t = fp.trend(_pts([("2026-12-01", 10)]))
    assert t["move"] == "unknown" and t["change_pct"] is None and t["price"] == 10


# ── จับคู่ตะกร้า ───────────────────────────────────────────────────────────

def test_basket_matching():
    m = fp.match_basket(fp.parse_products(PRODUCTS))
    assert m["rice"]["id"] == "P11001"
    assert m["egg"]["id"] == "P12001"
    assert m["chicken"]["id"] == "P14001"           # ไม่ไปจับ "ไข่ไก่" หรือ "เป็ด"
    assert "lime" not in m                          # ไม่มีในรายการ → ไม่แต่ง


def test_chicken_never_matches_eggs_or_duck():
    m = fp.match_basket([{"id": "1", "name": "ไข่ไก่ เบอร์ 0", "unit": "", "category": ""},
                         {"id": "2", "name": "เป็ดไก่", "unit": "", "category": ""}])
    assert "chicken" not in m


# ── ตะกร้า: ปกติ / ล่ม / ช้า / แคช ─────────────────────────────────────────

def test_basket_live():
    r = fp.basket(get=fake_get(), today=TODAY, now=1000)
    assert r["state"] == "live" and r["ok"]
    by = {x["key"]: x for x in r["items"]}
    assert by["egg"]["move"] == "spike" and by["chicken"]["move"] == "down" and by["rice"]["move"] == "steady"
    assert by["pork"]["move"] == "up"
    assert r["as_of"] == "2026-12-10"
    assert [x["key"] for x in r["items"]] == [k for k in fp.BASKET_KEYS if k in by]


def test_request_params_window():
    calls = []
    fp.basket(get=fake_get(calls), today=TODAY, now=1000)
    assert calls[0] == (fp.BASE + "/gis-products", {"sell_type": "retail"})
    q = [p for u, p in calls if u.endswith("/gis-product-prices")][0]
    assert q["from_date"] == "2026-11-05" and q["to_date"] == "2026-12-10"


def test_api_down_without_history_is_unavailable_not_made_up():
    r = fp.basket(get=fake_get(fail=("products",)), today=TODAY, now=1000)
    assert r == {**r, "ok": False, "state": "unavailable", "items": [], "as_of": None}


def test_api_down_after_success_serves_stale_with_date():
    fp.basket(get=fake_get(), today=TODAY, now=1000)
    r = fp.basket(get=fake_get(fail=("all",)), today=TODAY, now=1000 + fp.TTL + 1)
    assert r["state"] == "stale" and r["ok"] and r["as_of"] == "2026-12-10" and r["items"]


def test_some_items_fail_is_partial():
    r = fp.basket(get=fake_get(fail=("P12001",)), today=TODAY, now=1000)
    assert r["state"] == "partial" and "egg" not in {x["key"] for x in r["items"]}


def _hang_on(blocked):
    """แหล่งที่ค้างจนกว่าเทสต์จะปล่อย · คืน (get, ปล่อย, รายการที่ค้างแล้วเสร็จ)
    basket ตอบได้ทั้งที่ยังไม่มีอะไรเสร็จ = ไม่ได้รอจริง — ไม่ต้องจับเวลา จึงไม่ล้มเพราะเครื่อง CI แน่น"""
    gate, finished, ok = threading.Event(), [], fake_get()

    def get(url, params):
        if blocked(url, params):
            gate.wait(20)
            finished.append(url)
        return ok(url, params)
    return get, gate.set, finished


def test_slow_api_never_blocks_past_deadline():
    get, release, finished = _hang_on(lambda url, p: p.get("product_id") in ("P11001", "P12001"))
    try:
        r = fp.basket(get=get, today=TODAY, now=1000, deadline=0.5)
        assert not finished
    finally:
        release()
    assert r["state"] == "partial" and "rice" not in {x["key"] for x in r["items"]}


def test_hanging_product_list_respects_deadline():
    get, release, finished = _hang_on(lambda url, p: url.endswith("/gis-products"))
    try:
        r = fp.basket(get=get, today=TODAY, now=1000, deadline=0.3)
        assert not finished
    finally:
        release()
    assert r["state"] == "unavailable"


def test_cache_avoids_refetch():
    calls = []
    fp.basket(get=fake_get(calls), today=TODAY, now=1000)
    n = len(calls)
    fp.basket(get=fake_get(calls), today=TODAY, now=1000 + 60)
    assert len(calls) == n


def test_failure_cooldown_avoids_hammering():
    calls = []
    fp.basket(get=fake_get(calls, fail=("products",)), today=TODAY, now=1000)
    fp.basket(get=fake_get(calls, fail=("products",)), today=TODAY, now=1000 + 10)
    assert len(calls) == 1
    fp.basket(get=fake_get(calls, fail=("products",)), today=TODAY, now=1000 + fp.FAIL_TTL + 1)
    assert len(calls) == 2


def test_only_missing_items_are_refetched():
    calls = []
    fp.basket(get=fake_get(calls, fail=("P12001",)), today=TODAY, now=1000)
    calls.clear()
    r = fp.basket(get=fake_get(calls), today=TODAY, now=1000 + 200)
    prices = [p["product_id"] for u, p in calls if u.endswith("/gis-product-prices")]
    assert prices == ["P12001"] and r["state"] == "live"


def test_basket_never_raises_on_weird_payload():
    r = fp.basket(get=lambda u, p: {"data": "nope"}, today=TODAY, now=1000)
    assert r["state"] == "unavailable"


def test_failure_log_has_no_payload(capsys):
    fp.basket(get=fake_get(fail=("products",)), today=TODAY, now=1000)
    out = capsys.readouterr().out
    assert "RuntimeError" in out and "down" not in out


# ── แชท ───────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("t", ["ไข่ไก่ราคาเท่าไหร่ตอนนี้", "ช่วงนี้ของแพงมาก", "หมูแพงไหม", "ราคาผักขึ้นไหม", "ค่าครองชีพสูง",
                               "food prices in Thailand", "price of eggs", "cost of living is crazy", "มะนาวโลละเท่าไหร่"])
def test_wants_food(t):
    assert fp.wants_food(t)


@pytest.mark.parametrize("t", ["วันนี้เหนื่อย", "ไก่ชนตัวนี้สวย", "ราคาหุ้นตก", "ฉันกินข้าวแล้ว", "hello", "", None, "price of gold"])
def test_not_food(t):
    assert not fp.wants_food(t)


def test_chat_card_and_note_from_real_numbers_only():
    r = fp.basket(get=fake_get(), today=TODAY, now=1000)
    c = fp.chat_card(r)
    assert c["state"] == "live" and c["items"][0]["key"] == "egg"       # ขึ้นแรงสุดมาก่อน
    assert set(c["items"][0]) == {"key", "name", "name_en", "unit", "price", "change_pct", "move"}
    note = fp.llm_note(r)
    assert "ห้ามแต่ง" in note and "2026-12-10" in note and "ไข่ไก่" in note


def test_chat_when_unavailable_says_so():
    r = fp.basket(get=fake_get(fail=("products",)), today=TODAY, now=1000)
    assert fp.chat_card(r) == {"state": "unavailable", "items": []}
    assert "อย่าเดาตัวเลข" in fp.llm_note(r)
    assert fp.chat_card(None) is None


# ── API หน้าเว็บ และแชท ────────────────────────────────────────────────────

@pytest.fixture
def stub_basket(monkeypatch):
    real = fp.basket
    monkeypatch.setattr(fp, "basket", lambda get=None, today=None, now=None, deadline=fp.DEADLINE:
                        real(get=fake_get(), today=TODAY, now=1000, deadline=deadline))


def test_api_food_prices(client, stub_basket):
    r = client.get("/api/food-prices")
    j = r.json()
    assert r.status_code == 200 and j["state"] == "live" and j["items"][0]["key"] == "rice"


def test_api_food_prices_down_still_answers_200(client, monkeypatch):
    real = fp.basket
    monkeypatch.setattr(fp, "basket", lambda **k: real(get=fake_get(fail=("all",)), today=TODAY, now=1000))
    j = client.get("/api/food-prices").json()
    assert j["state"] == "unavailable" and j["items"] == []


def test_api_food_prices_rate_limited(client, stub_basket, monkeypatch):
    import app as app_mod
    monkeypatch.setattr(app_mod, "_rate_check", lambda ident: not ident.startswith("fp|"))
    assert client.get("/api/food-prices").status_code == 429


def test_food_page_served(client):
    r = client.get("/food")
    assert r.status_code == 200 and "/static/food.js" in r.text


@pytest.fixture
def chat(client, monkeypatch):
    monkeypatch.setenv("KD_AI", "off")
    seen = []
    real = fp.basket
    monkeypatch.setattr(fp, "basket", lambda get=None, today=None, now=None, deadline=fp.DEADLINE:
                        (seen.append(deadline), real(get=fake_get(), today=TODAY, now=1000, deadline=deadline))[1])
    return client, seen


def test_chat_food_question_gets_real_card_with_short_deadline(chat):
    client, seen = chat
    d = client.post("/run", json={"input": "ช่วงนี้ไข่ไก่แพงไหม"}).json()
    assert seen == [fp.CHAT_DEADLINE] and fp.CHAT_DEADLINE <= 3
    assert d["food"]["state"] == "live" and d["food"]["items"][0]["key"] == "egg"


def test_chat_other_topics_do_not_fetch_prices(chat):
    client, seen = chat
    d = client.post("/run", json={"input": "ทะเลาะกับแฟนมา"}).json()
    assert not seen and "food" not in d


def test_chat_food_down_tells_user_not_made_up(client, monkeypatch):
    monkeypatch.setenv("KD_AI", "off")
    real = fp.basket
    monkeypatch.setattr(fp, "basket", lambda **k: real(get=fake_get(fail=("all",)), today=TODAY, now=1000))
    d = client.post("/run", json={"input": "ราคาผักขึ้นไหม"}).json()
    assert d["food"] == {"state": "unavailable", "items": []}


def test_chat_food_crash_never_breaks_chat(client, monkeypatch):
    monkeypatch.setenv("KD_AI", "off")
    monkeypatch.setattr(fp, "basket", lambda **k: 1 / 0)
    r = client.post("/run", json={"input": "หมูแพงไหม"})
    assert r.status_code == 200 and "food" not in r.json()


def test_client_card_and_links():
    js = open("static/app.js", encoding="utf-8").read()
    assert "function foodCard(r)" in js and "fd: d.food" in js and "foodCard(m.fd)" in js
    assert 'href="/food"' in js
    page = open("static/food.js", encoding="utf-8").read()
    assert "AbortController" in page and "8000" in page            # หน้าไม่ค้างถ้าเซิร์ฟเวอร์ช้า


def test_food_page_translations_complete():
    import re
    page = open("static/food.js", encoding="utf-8").read()
    th_keys = set(re.findall(r"(\w+):", re.search(r"th: \{(.+?)\n    en:", page, re.S).group(1)))
    for lang in ("ja", "zh", "ko", "es", "vi"):
        block = re.search(r"T\." + lang + r" = \{(.+?)\};", page, re.S).group(1)
        assert th_keys <= set(re.findall(r"(\w+):", block)), lang


def test_progress_knows_food_and_nearby_stages():
    from core import progress
    assert {"food", "nearby"} <= set(progress.KNOWN)


def test_price_endpoint_is_plural():
    """เส้นทางจริงคือ /gis-product-prices — แบบเอกพจน์ตอบ 404 ทันที (ทดลองแล้ว 10 ธ.ค. 2026)"""
    calls = []
    fp.basket(get=fake_get(calls), today=TODAY, now=1000)
    urls = {u for u, _ in calls}
    assert fp.BASE + "/gis-product-prices" in urls and fp.BASE + "/gis-product-price" not in urls


# ── ชั้นข้อมูล: snapshot จากตัวดึงฝั่งไทย · อายุข้อมูล · ปิดยิงตรงบน Render ─────────────────────

def _snap(day="2026-12-09", **over):
    r = fp.direct_basket(get=fake_get(), today=date.fromisoformat(day), now=1)
    fp.clear_cache()
    s = fp.to_snapshot(r, "2026-12-10T10:30:00+07:00")
    for x in s["items"].values():            # ข้อมูลตัวอย่างลงวันที่ 10 ธ.ค. เสมอ — ย้ายไปเป็นวันที่ต้องการทดสอบ
        x["as_of_date"] = day
    s["latest_price_date"] = day
    s.update(over)
    return s


def test_snapshot_round_trip_keeps_real_numbers():
    s = _snap()
    assert s["schema_version"] == 1 and s["source"] == "moc_gis_retail" and s["items_complete"]
    rows = fp.from_snapshot(json.loads(json.dumps(s)))
    by = {x["key"]: x for x in rows}
    assert by["egg"]["move"] == "spike" and by["chicken"]["change_pct"] < 0 and by["rice"]["price"] == 30.0


@pytest.mark.parametrize("bad", [None, [], {}, {"schema_version": 2, "items": {}}, {"schema_version": 1, "items": []},
                                 {"schema_version": 1, "items": {"egg": {"current_price": -1, "as_of_date": "2026-12-09", "name_th": "x"}}},
                                 {"schema_version": 1, "items": {"egg": {"current_price": 4, "as_of_date": "bad", "name_th": "x"}}},
                                 {"schema_version": 1, "items": {"nope": {"current_price": 4, "as_of_date": "2026-12-09", "name_th": "x"}}}])
def test_bad_snapshot_rejected(bad):
    with pytest.raises(ValueError):
        fp.from_snapshot(bad)


def test_snapshot_sanitizes_fields():
    s = {"schema_version": 1, "items": {"egg": {"current_price": 4, "as_of_date": "2026-12-09", "name_th": "ไข่ " + "x" * 300,
                                                 "change_pct": 1e9, "trend": "<script>", "unit_th": True}}}
    x = fp.from_snapshot(s)[0]
    assert len(x["name"]) <= 80 and x["change_pct"] is None and x["move"] == "unknown" and x["unit"] == ""


def test_render_default_never_calls_moc_directly(monkeypatch):
    monkeypatch.setattr(fp, "DIRECT", False)
    calls = []
    r = fp.basket(get=fake_get(calls), today=TODAY, now=1000)
    assert not calls and r["state"] == "unavailable"


def test_direct_is_off_unless_env_says_so():
    import importlib
    src = open(fp.__file__, encoding="utf-8").read()
    assert 'os.getenv("MOC_DIRECT_ENABLED", "")' in src and fp.FAIL_TTL >= 3600
    assert importlib.import_module("core.food_prices") is fp


def test_pushed_snapshot_is_served_without_moc(monkeypatch):
    monkeypatch.setattr(fp, "DIRECT", False)
    assert fp.accept_snapshot(_snap(), now=1000) >= 8
    r = fp.basket(today=TODAY, now=1001)
    assert r["state"] == "live" and r["via"] == "snapshot" and r["age_days"] == 1


def test_bad_push_keeps_previous_good_snapshot(monkeypatch):
    monkeypatch.setattr(fp, "DIRECT", False)
    fp.accept_snapshot(_snap(), now=1000)
    with pytest.raises(ValueError):
        fp.accept_snapshot({"schema_version": 1, "items": {}}, now=1001)
    assert fp.basket(today=TODAY, now=1002)["state"] == "live"


# ── snapshot บนดิสก์: deploy / รีสตาร์ต / gunicorn เปลี่ยน worker แล้วราคาต้องไม่หาย ────────────────

def test_pushed_snapshot_survives_restart(monkeypatch):
    monkeypatch.setattr(fp, "DIRECT", False)
    fp.accept_snapshot(_snap(), now=1000)
    assert Path(fp._snap_path()).is_file()
    fp.clear_cache()                                   # เหมือน process ใหม่: หน่วยความจำว่าง ไฟล์ยังอยู่
    r = fp.basket(today=TODAY, now=2000)
    assert r["state"] == "live" and r["via"] == "snapshot" and len(r["items"]) >= 8


def test_restart_without_saved_file_is_unavailable(monkeypatch):
    monkeypatch.setattr(fp, "DIRECT", False)
    assert fp.basket(today=TODAY, now=1000)["state"] == "unavailable"


@pytest.mark.parametrize("junk", ["not json", "{}", '{"schema_version": 1, "items": {}}', "[1,2,3]"])
def test_corrupt_saved_file_is_ignored_not_crash(monkeypatch, junk):
    monkeypatch.setattr(fp, "DIRECT", False)
    Path(fp._snap_path()).write_text(junk, encoding="utf-8")
    assert fp.basket(today=TODAY, now=1000)["state"] == "unavailable"


def test_bad_push_does_not_overwrite_saved_file(monkeypatch):
    monkeypatch.setattr(fp, "DIRECT", False)
    fp.accept_snapshot(_snap(), now=1000)
    before = Path(fp._snap_path()).read_text(encoding="utf-8")
    with pytest.raises(ValueError):
        fp.accept_snapshot({"schema_version": 1, "items": {}}, now=1001)
    assert Path(fp._snap_path()).read_text(encoding="utf-8") == before
    fp.clear_cache()
    assert fp.basket(today=TODAY, now=1002)["state"] == "live"


def test_unwritable_disk_still_serves_from_memory(monkeypatch, tmp_path):
    monkeypatch.setattr(fp, "DIRECT", False)
    blocker = tmp_path / "blocker"
    blocker.write_text("x")                            # ทำให้สร้างโฟลเดอร์ไม่ได้
    monkeypatch.setattr(fp, "_snap_path", lambda: str(blocker / "sub" / fp.SNAP_FILE))
    assert fp.accept_snapshot(_snap(), now=1000) >= 8
    assert fp.basket(today=TODAY, now=1001)["state"] == "live"


def test_newer_push_replaces_saved_file(monkeypatch):
    monkeypatch.setattr(fp, "DIRECT", False)
    fp.accept_snapshot(_snap("2026-12-01"), now=1000)
    fp.accept_snapshot(_snap("2026-12-09"), now=2000)
    fp.clear_cache()
    assert fp.basket(today=TODAY, now=3000)["as_of"] == "2026-12-09"


def test_saved_file_read_once_per_process(monkeypatch):
    monkeypatch.setattr(fp, "DIRECT", False)
    fp.accept_snapshot(_snap(), now=1000)
    fp.clear_cache()
    calls = []
    real = fp._load_saved
    monkeypatch.setattr(fp, "_load_saved", lambda: calls.append(1) or real())
    for i in range(3):
        fp.basket(today=TODAY, now=2000 + i)
    assert calls == [1]


@pytest.mark.parametrize("day,state", [("2026-12-10", "live"), ("2026-12-07", "live"), ("2026-12-06", "stale"),
                                       ("2026-11-30", "stale"), ("2026-11-29", "old")])
def test_staleness_policy(monkeypatch, day, state):
    monkeypatch.setattr(fp, "DIRECT", False)
    fp.accept_snapshot(_snap(day), now=1000)
    assert fp.basket(today=TODAY, now=1001)["state"] == state


def test_old_data_tells_lyla_not_to_judge(monkeypatch):
    monkeypatch.setattr(fp, "DIRECT", False)
    fp.accept_snapshot(_snap("2026-11-20"), now=1000)
    r = fp.basket(today=TODAY, now=1001)
    assert r["state"] == "old" and "ห้ามฟันธง" in fp.llm_note(r) and fp.chat_card(r)["state"] == "old"


def test_note_units_not_doubled():
    r = fp.basket(get=fake_get(), today=TODAY, now=1000)
    assert "บาท/บาท" not in fp.llm_note(r)


def test_snapshot_url_fetched_and_cached(monkeypatch):
    monkeypatch.setattr(fp, "DIRECT", False)
    monkeypatch.setattr(fp, "SNAPSHOT_URL", "https://example.invalid/snap.json")
    hits = []
    snap = _snap()
    g = lambda u: (hits.append(u), snap)[1]
    assert fp.basket(today=TODAY, now=1000, snap_get=g)["via"] == "snapshot"
    fp.basket(today=TODAY, now=1000 + 60, snap_get=g)
    assert len(hits) == 1
    fp.basket(today=TODAY, now=1000 + fp.SNAP_TTL + 1, snap_get=g)
    assert len(hits) == 2


def test_snapshot_url_down_backs_off(monkeypatch):
    monkeypatch.setattr(fp, "DIRECT", False)
    monkeypatch.setattr(fp, "SNAPSHOT_URL", "https://example.invalid/snap.json")
    hits = []

    def g(u):
        hits.append(u)
        raise RuntimeError("down")
    assert fp.basket(today=TODAY, now=1000, snap_get=g)["state"] == "unavailable"
    fp.basket(today=TODAY, now=1100, snap_get=g)
    assert len(hits) == 1


def test_direct_used_only_when_snapshot_is_too_old():
    calls = []
    fp.accept_snapshot(_snap("2026-12-09"), now=1000)
    fp.basket(get=fake_get(calls), today=TODAY, now=1001)
    assert not calls                                            # snapshot ยังใหม่ ไม่ต้องยิงตรง
    fp.accept_snapshot(_snap("2026-11-20"), now=1002)
    r = fp.basket(get=fake_get(calls), today=TODAY, now=1003)
    assert calls and r["via"] == "direct" and r["as_of"] == "2026-12-10"


# ── POST /api/food/sync ────────────────────────────────────────────────

def test_sync_disabled_without_token(client, monkeypatch):
    monkeypatch.delenv("FOOD_SYNC_TOKEN", raising=False)
    assert client.post("/api/food/sync", json=_snap()).status_code == 404


def test_sync_rejects_wrong_token(client, monkeypatch):
    monkeypatch.setenv("FOOD_SYNC_TOKEN", "s3cret-token-value")
    for h in ({}, {"Authorization": "Bearer nope"}, {"Authorization": "s3cret-token-value"}):
        assert client.post("/api/food/sync", json=_snap(), headers=h).status_code == 403


def test_sync_accepts_good_snapshot_and_serves_it(client, monkeypatch):
    monkeypatch.setenv("FOOD_SYNC_TOKEN", "s3cret-token-value")
    monkeypatch.setattr(fp, "DIRECT", False)
    r = client.post("/api/food/sync", json=_snap(time.strftime("%Y-%m-%d")), headers={"Authorization": "Bearer s3cret-token-value"})
    assert r.status_code == 200 and r.json()["items"] >= 8
    j = client.get("/api/food-prices").json()
    assert j["via"] == "snapshot" and j["state"] == "live"
    fp.clear_cache()                                   # Render รีสตาร์ต → อ่านจากดิสก์กลับมา
    j = client.get("/api/food-prices").json()
    assert j["via"] == "snapshot" and j["state"] == "live"


def test_sync_rejects_bad_and_huge_bodies(client, monkeypatch):
    monkeypatch.setenv("FOOD_SYNC_TOKEN", "s3cret-token-value")
    h = {"Authorization": "Bearer s3cret-token-value"}
    assert client.post("/api/food/sync", content=b"not json", headers=h).status_code == 400
    assert client.post("/api/food/sync", json={"schema_version": 1, "items": {}}, headers=h).status_code == 400
    assert client.post("/api/food/sync", content=b"x" * 70_000, headers=h).status_code == 413


# ── scripts/sync_moc_prices.py ──────────────────────────────────────────

def test_sync_script_writes_snapshot(tmp_path):
    from scripts import sync_moc_prices as s
    out = tmp_path / "snap.json"
    assert s.main(["--out", str(out)], get=fake_get()) == 0
    d = json.loads(out.read_text(encoding="utf-8"))
    assert fp.from_snapshot(d) and d["source"] == "moc_gis_retail"


def test_sync_script_never_overwrites_good_file_on_failure(tmp_path):
    from scripts import sync_moc_prices as s
    out = tmp_path / "snap.json"
    out.write_text('{"good": true}', encoding="utf-8")
    assert s.main(["--out", str(out)], get=fake_get(fail=("all",))) == 1
    assert json.loads(out.read_text(encoding="utf-8")) == {"good": True}


def test_sync_script_rejects_mostly_missing_basket(tmp_path):
    from scripts import sync_moc_prices as s
    out = tmp_path / "snap.json"
    fail = ("P11001", "P12001", "P13001", "P14001", "P15001", "P16001")
    assert s.main(["--out", str(out)], get=fake_get(fail=fail)) == 1 and not out.exists()


def test_sync_script_push(monkeypatch):
    from scripts import sync_moc_prices as s
    monkeypatch.setenv("FOOD_SYNC_TOKEN", "tok")
    sent = []

    class R:
        status_code = 200
    post = lambda u, **k: (sent.append((u, k)), R())[1]
    assert s.main(["--push", "https://x.invalid/api/food/sync"], get=fake_get(), post=post) == 0
    assert sent[0][1]["headers"]["Authorization"] == "Bearer tok"
    assert fp.from_snapshot(json.loads(sent[0][1]["content"]))


def test_sync_script_push_failure_exit_code(monkeypatch):
    from scripts import sync_moc_prices as s
    monkeypatch.setenv("FOOD_SYNC_TOKEN", "tok")

    class R:
        status_code = 403
    assert s.main(["--push", "https://x.invalid"], get=fake_get(), post=lambda u, **k: R()) == 2


def test_sync_script_keeps_tls_verification():
    src = open("scripts/sync_moc_prices.py", encoding="utf-8").read()
    assert "verify=False" not in src and "verify=ca_bundle or True" in src


def test_late_background_answer_never_leaks_into_a_cleared_cache():
    """เคยล้มบน CI: งานช้าของเทสต์ก่อนหน้าเขียนผลลงแคชของเทสต์ถัดไป ทำให้ "ข้าว" หายจากตะกร้า"""
    fp.basket(get=fake_get(slow=("P11001",)), today=TODAY, now=1000, deadline=0.2)   # ข้าวยังค้างอยู่เบื้องหลัง
    fp.clear_cache()
    time.sleep(2.2)                                                                    # ปล่อยให้งานค้างเขียนเสร็จ
    assert "rice" not in fp._store.items
    r = fp.basket(get=fake_get(), today=TODAY, now=5)
    assert "rice" in {x["key"] for x in r["items"]}


# ── ทำไมไม่มีราคา: บอกเหตุผลใน log (29 ธ.ค. 2569 หน้า /food ขึ้น "ดึงไม่ได้" แต่ log ไม่มีบรรทัดไหนบอกสาเหตุ) ──

def test_unavailable_logs_the_reason_once_an_hour(monkeypatch, capsys):
    from core import food_prices as fp
    monkeypatch.setattr(fp, "SNAPSHOT_URL", "")
    monkeypatch.setattr(fp, "DIRECT", False)
    monkeypatch.delenv("FOOD_SYNC_TOKEN", raising=False)
    monkeypatch.setattr(fp, "_load_saved", lambda: None)
    monkeypatch.setattr(fp, "_why_at", [0.0])
    fp.clear_cache()
    r = fp.basket(now=10_000.0)
    assert r["state"] == "unavailable" and r["items"] == []          # หน้าเว็บยังบอกตรงๆ ไม่แต่งราคา
    out = capsys.readouterr().out
    assert "food_prices unavailable" in out and "FOOD_SYNC_TOKEN" in out and "MOC_DIRECT_ENABLED" in out
    fp.basket(now=10_500.0)
    assert "food_prices unavailable" not in capsys.readouterr().out    # ไม่ซ้ำภายในชั่วโมง
    fp.basket(now=14_000.0)
    assert "food_prices unavailable" in capsys.readouterr().out


def test_reason_never_prints_secret_values(monkeypatch):
    from core import food_prices as fp
    monkeypatch.setenv("FOOD_SYNC_TOKEN", "s3cret-token-value")
    monkeypatch.setattr(fp, "SNAPSHOT_URL", "")
    why = fp.why_unavailable()
    assert "s3cret" not in why and "/api/food/sync" in why
