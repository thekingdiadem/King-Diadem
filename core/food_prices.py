"""ราคาอาหารในไทย — ข้อมูลเปิดของกรมการค้าภายใน กระทรวงพาณิชย์ (dataapi.moc.go.th)

ใช้กับหน้า /food และการ์ดในแชทเมื่อผู้ใช้ถามเรื่องราคาของกิน/ค่าครองชีพ

หลักที่ห้ามพัง (ปลายทางล่มหรือตอบช้า หน้าแชทต้องไม่ค้าง):
  · แต่ละคำขอหมดเวลา TIMEOUT วินาที และทั้งตะกร้ามีเส้นตาย DEADLINE รวม — ไม่ทันก็ตัด ไม่รอ
  · ดึงได้ → แคช TTL (6 ชม. ราคาอัปเดตวันละครั้ง) · ดึงไม่ได้ → จำว่าเพิ่งล้มไว้ FAIL_TTL ไม่ยิงซ้ำถี่ๆ
  · ดึงไม่ได้แต่เคยมีข้อมูลจริง → ส่งของเดิมพร้อมบอกว่า "ข้อมูลเมื่อ ..." (state=stale)
  · ไม่เคยมีเลย → state=unavailable บอกตรงๆ ไม่แต่งตัวเลขขึ้นมาเอง
  · ข้อความจากปลายทาง (ชื่อสินค้า หน่วย) ผ่าน injection_guard.field ก่อนใช้

รูปแบบคำตอบอ้างตามเอกสาร MOC Open Data (gis-products / gis-product-prices) — parser ยอมรับชื่อฟิลด์หลายแบบ
เพราะยังไม่ได้ยืนยันกับคำตอบจริง (ดู tests/fixtures/moc_*.json ซึ่งเป็นตัวอย่างตามเอกสาร ไม่ใช่ราคาจริง)
"""
from __future__ import annotations

import json
import math
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import date, timedelta

BASE = os.getenv("MOC_PRICE_API", "https://dataapi.moc.go.th")
TTL, FAIL_TTL = 6 * 3600, 3600   # ยิงตรงล้ม (เช่น IP นอกไทยโดนบล็อก) → พัก 60 นาที ไม่ให้ผู้ใช้รอหมดเวลาซ้ำๆ
TIMEOUT = 4.0          # ต่อคำขอ
DEADLINE = 5.0         # ทั้งตะกร้า (หน้า /food)
CHAT_DEADLINE = 3.0    # ในแชท — สั้นกว่า เพราะคนรอคำตอบอยู่
WINDOW_DAYS = 35       # ดูย้อนหลังพอเทียบกับราว 30 วันก่อน
UP, SPIKE = 5.0, 15.0  # % ขึ้น / ขึ้นแรง (เทียบราว 30 วันก่อน)

# ตะกร้าของกินพื้นฐาน — จับคู่กับรายการสินค้าของกรมการค้าภายในด้วยคำในชื่อ (ไม่ผูกรหัส เพราะรหัสอาจเปลี่ยน)
# key, คำที่ต้องมีในชื่อ (ทุกคำ), ชื่ออังกฤษ
BASKET = (
    ("rice", ("ข้าวสาร",), "Rice"),
    ("egg", ("ไข่ไก่",), "Chicken eggs"),
    ("pork", ("สุกร",), "Pork"),
    ("chicken", ("ไก่",), "Chicken"),
    ("oil", ("น้ำมันพืช",), "Cooking oil"),
    ("morning_glory", ("ผักบุ้ง",), "Morning glory"),
    ("cabbage", ("กะหล่ำปลี",), "Cabbage"),
    ("lime", ("มะนาว",), "Lime"),
    ("chili", ("พริก",), "Chili"),
    ("shallot", ("หอมแดง",), "Shallot"),
)
BASKET_KEYS = tuple(k for k, _, _ in BASKET)
_AVOID = ("ไข่ไก่", "เป็ด")   # "ไก่" ห้ามไปจับ "ไข่ไก่" หรือ "เป็ด"


def _http_get(url: str, params: dict):
    import httpx
    r = httpx.get(url, params=params, timeout=TIMEOUT, headers={"User-Agent": "KING-DIADEM/1.0", "Accept": "application/json"})
    r.raise_for_status()
    return r.json()


def _num(v):
    if isinstance(v, bool):
        return None
    try:
        x = float(str(v).replace(",", "")) if isinstance(v, str) else float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) and x >= 0 else None


def _text(v, n: int = 80) -> str:
    if not isinstance(v, (str, int)) or isinstance(v, bool):
        return ""
    from core.injection_guard import field
    return " ".join(field(str(v)).split())[:n]


def _rows(d) -> list:
    """คำตอบอาจเป็น list ตรงๆ หรือห่อใน data/items/result"""
    if isinstance(d, list):
        return d
    if isinstance(d, dict):
        for k in ("data", "items", "result", "results", "products"):
            if isinstance(d.get(k), list):
                return d[k]
    return []


def _pick(row: dict, *keys):
    for k in keys:
        if row.get(k) not in (None, ""):
            return row.get(k)
    return None


def parse_products(d) -> list:
    """/gis-products → [{id, name, unit, category}] · ว่างหมด → ValueError"""
    out = []
    for r in _rows(d):
        if not isinstance(r, dict):
            continue
        pid = _text(_pick(r, "product_id", "productId", "id"), 20)
        name = _text(_pick(r, "product_name", "productName", "name"))
        if not pid or not name or not re.fullmatch(r"[A-Za-z0-9_\-]{1,20}", pid):
            continue
        out.append({"id": pid, "name": name, "unit": _text(_pick(r, "unit", "unit_name", "unitName"), 30),
                    "category": _text(_pick(r, "category_name", "product_category", "group_name", "category"), 60)})
    if not out:
        raise ValueError("products: empty")
    return out


def _day(v) -> str | None:
    s = str(v or "")[:10]
    try:
        return date.fromisoformat(s).isoformat()
    except ValueError:
        return None


def parse_prices(d) -> dict:
    """/gis-product-prices → {name, unit, points: [(วันที่, ราคากลาง)] เรียงตามวัน} · ไม่มีราคาเลย → ValueError"""
    if isinstance(d, list):
        d = d[0] if d and isinstance(d[0], dict) else {}
    if isinstance(d, dict) and not isinstance(d.get("price_list"), list) and isinstance(d.get("data"), dict):
        d = d["data"]
    if not isinstance(d, dict):
        raise ValueError("prices")
    pts = {}
    for p in d.get("price_list") or d.get("prices") or []:
        if not isinstance(p, dict):
            continue
        day = _day(_pick(p, "date", "price_date"))
        lo, hi = _num(_pick(p, "price_min", "min")), _num(_pick(p, "price_max", "max"))
        one = _num(_pick(p, "price", "price_avg"))
        mid = (lo + hi) / 2 if lo is not None and hi is not None else (one if one is not None else (lo if lo is not None else hi))
        if day and mid is not None and mid > 0:
            pts[day] = (mid, lo if lo is not None else mid, hi if hi is not None else mid)
    if not pts:
        raise ValueError("prices: empty")
    return {"name": _text(_pick(d, "product_name", "productName", "name")),
            "unit": _text(_pick(d, "unit", "unit_name"), 30),
            "points": [(k, *pts[k]) for k in sorted(pts)]}


def trend(points: list) -> dict:
    """ราคาล่าสุด เทียบกับราคาราว 30 วันก่อน (จุดแรกที่อายุ ≥ 25 วัน หรือจุดเก่าสุดที่มี)"""
    day, mid, lo, hi = points[-1]
    last = date.fromisoformat(day)
    base = None
    for d0, m0, _, _ in points:
        if (last - date.fromisoformat(d0)).days >= 25:
            base = (d0, m0)
    if base is None and len(points) > 1:
        base = (points[0][0], points[0][1])
    pct = round((mid - base[1]) / base[1] * 100, 1) if base and base[1] else None
    if pct is None:
        move = "unknown"
    elif pct >= SPIKE:
        move = "spike"
    elif pct >= UP:
        move = "up"
    elif pct <= -UP:
        move = "down"
    else:
        move = "steady"
    return {"date": day, "price": round(mid, 2), "low": round(lo, 2), "high": round(hi, 2),
            "since": base[0] if base else None, "change_pct": pct, "move": move}


def match_basket(products: list) -> dict:
    """ของในตะกร้า → สินค้าในรายการที่ชื่อตรงที่สุด (ชื่อสั้นสุดที่มีคำครบ = ตัวทั่วไปที่สุด)"""
    found = {}
    for key, words, _ in BASKET:
        cands = [p for p in products if all(w in p["name"] for w in words)
                 and not (key == "chicken" and any(a in p["name"] for a in _AVOID))]
        if cands:
            found[key] = min(cands, key=lambda p: (len(p["name"]), p["id"]))
    return found


class _Store:
    """ผลล่าสุดที่ดึงได้จริง + เวลาที่ล้มครั้งล่าสุด (ไม่ยิงซ้ำถี่ตอนปลายทางล่ม)"""

    def __init__(self):
        self.lock = threading.Lock()
        self.products = None       # (at, list)
        self.items = {}            # key -> (at, dict)
        self.failed_at = None      # ยังไม่เคยล้ม
        self.wanted = None         # ของในตะกร้าที่รายการของกรมฯ มีจริง (รู้หลังดึงรายการครั้งแรก)
        self.gen = 0               # เพิ่มทุกครั้งที่ล้างแคช — งานเบื้องหลังที่เริ่มก่อนล้างจะไม่เขียนทับของใหม่

    def clear(self):
        with self.lock:
            self.products, self.items, self.failed_at, self.wanted = None, {}, None, None
            self.gen += 1


_store = _Store()
_pool = ThreadPoolExecutor(max_workers=6, thread_name_prefix="food")


def clear_cache() -> None:
    _store.clear()
    _snap.clear()


def _get_products(get, now: float, gen: int):
    with _store.lock:
        if _store.products and now - _store.products[0] < 24 * 3600:
            return _store.products[1]
    rows = parse_products((get or _http_get)(BASE + "/gis-products", {"sell_type": "retail"}))
    with _store.lock:
        if _store.gen == gen:
            _store.products = (now, rows)
    return rows


def _get_item(key: str, prod: dict, get, today: date, now: float, gen: int) -> dict:
    params = {"product_id": prod["id"], "from_date": (today - timedelta(days=WINDOW_DAYS)).isoformat(),
              "to_date": today.isoformat()}
    p = parse_prices((get or _http_get)(BASE + "/gis-product-prices", params))
    t = trend(p["points"])
    en = next(e for k, _, e in BASKET if k == key)
    row = {"key": key, "name": p["name"] or prod["name"], "name_en": en, "unit": p["unit"] or prod["unit"], **t}
    with _store.lock:
        if _store.gen == gen:          # ไม่ทับแคชที่ถูกล้างไปแล้วระหว่างรอคำตอบ
            _store.items[key] = (now, row)
    return row


def _fresh(now: float) -> dict:
    with _store.lock:
        return {k: v for k, (at, v) in _store.items.items() if now - at < TTL}


def _stale() -> dict:
    with _store.lock:
        return {k: v for k, (_, v) in _store.items.items()}


def _refresh(get, today: date, now: float, deadline: float) -> tuple[dict, bool]:
    """(ของใหม่ที่ดึงได้ในเวลา, ล้มไหม) · ไม่รอเกิน deadline — ที่ยังไม่เสร็จปล่อยให้ทำต่อเบื้องหลังแล้วเก็บแคชเอง"""
    t0 = time.monotonic()
    with _store.lock:
        gen = _store.gen
    fut = _pool.submit(_get_products, get, now, gen)
    done, _ = wait([fut], timeout=deadline)
    if not done or fut.exception() is not None:
        if done:
            print(f"⚠ food_prices: {type(fut.exception()).__name__}")
        return {}, True
    want = match_basket(fut.result())
    with _store.lock:
        _store.wanted = set(want)
        have = {k for k, (at, _) in _store.items.items() if now - at < TTL}
    want = {k: p for k, p in want.items() if k not in have}
    if not want:
        return {}, not have
    left = max(0.1, deadline - (time.monotonic() - t0))
    futs = {_pool.submit(_get_item, k, p, get, today, now, gen): k for k, p in want.items()}
    done, _ = wait(list(futs), timeout=left)
    got, errs = {}, 0
    for f in done:
        if f.exception() is None:
            got[futs[f]] = f.result()
        else:
            errs += 1
    if errs:
        print(f"⚠ food_prices: {errs} item(s) failed")
    return got, len(got) < len(want)


def direct_basket(get=None, today: date | None = None, now: float | None = None, deadline: float = DEADLINE) -> dict:
    """ยิงตรงไปกรมการค้าภายใน (ใช้ในสคริปต์ฝั่งไทย หรือเมื่อ MOC_DIRECT_ENABLED) · ไม่โยน error · ไม่รอเกิน deadline

    state: live (สดครบ) · partial (สดบางอย่าง) · stale (ข้อมูลเก่าที่เคยดึงได้จริง) · unavailable (ไม่มีเลย)
    """
    now = time.time() if now is None else now
    today = today or date.today()
    items = _fresh(now)
    failed = False
    with _store.lock:
        wanted = _store.wanted if _store.wanted is not None else set(BASKET_KEYS)
    if not wanted <= set(items):
        with _store.lock:
            cooling = _store.failed_at is not None and now - _store.failed_at < FAIL_TTL
        if not cooling:
            try:
                got, failed = _refresh(get, today, now, deadline)
            except Exception as e:
                print(f"⚠ food_prices: {type(e).__name__}")
                got, failed = {}, True
            if failed and not got:
                with _store.lock:
                    _store.failed_at = now
            items.update(got)
        else:
            failed = True
    old = _stale()
    if items:
        state = "partial" if failed else "live"
    elif old:
        items, state = old, "stale"
    else:
        state = "unavailable"
    rows = [items[k] for k in BASKET_KEYS if k in items]
    latest = max((r["date"] for r in rows), default=None)
    return {"ok": state != "unavailable", "state": state, "items": rows, "as_of": latest,
            "source": "กรมการค้าภายใน กระทรวงพาณิชย์ (data.moc.go.th)", "failed": failed,
            "checked": int(now)}


def rising(r: dict) -> list:
    return [x for x in r.get("items") or [] if x.get("move") in ("up", "spike")]


# ── ชั้นข้อมูล: แคชในเครื่อง → snapshot จากตัวดึงในไทย → ยิงตรง (ปิดไว้เป็นค่าเริ่มต้น) ──────────────────
# Render อยู่นอกไทย กรมฯ ไม่ตอบ IP นอกไทย — ยิงตรงทุกครั้งที่มีคนถาม = ผู้ใช้รอหมดเวลาฟรีๆ
# จึงให้เครื่องในไทย (scripts/sync_moc_prices.py) ดึงวันละ 1–2 รอบ แล้วส่ง snapshot ของจริงมาให้
#   · POST /api/food/sync (มี FOOD_SYNC_TOKEN) → เก็บในหน่วยความจำทันที + ลงดิสก์ถาวร (รีสตาร์ตแล้วอ่านกลับ)
#   · หรือ MOC_SNAPSHOT_URL (เช่น raw ไฟล์ใน branch data-snapshots) → ดึงมาแคชไว้ 30 นาที
# อายุข้อมูล (นับจากวันที่ของราคา): 0–3 วัน ปกติ (เผื่อเสาร์–อาทิตย์/วันหยุด) · 4–10 วัน stale · เกิน 10 วัน old (แชทไม่ฟันธงถูก/แพง)
DIRECT = os.getenv("MOC_DIRECT_ENABLED", "").strip().lower() in ("1", "true", "yes", "on")
SNAPSHOT_URL = os.getenv("MOC_SNAPSHOT_URL", "").strip()
SNAP_TTL, SNAP_FAIL_TTL, SNAP_TIMEOUT = 1800, 600, 3.0
FRESH_DAYS, STALE_DAYS = 3, 10
SCHEMA = 1


def to_snapshot(r: dict, fetched_at: str) -> dict:
    """ผลยิงตรง → ไฟล์ snapshot (รูปแบบที่ตัวดึงฝั่งไทยส่งมา)"""
    items = {}
    for x in r.get("items") or []:
        items[x["key"]] = {"name_th": x["name"], "name_en": x.get("name_en"), "unit_th": x.get("unit") or "",
                           "current_price": x["price"], "low": x.get("low"), "high": x.get("high"),
                           "change_pct": x.get("change_pct"), "trend": x.get("move"),
                           "since": x.get("since"), "as_of_date": x["date"]}
    return {"schema_version": SCHEMA, "source": "moc_gis_retail", "fetched_at": fetched_at,
            "latest_price_date": r.get("as_of"), "items_complete": r.get("state") == "live", "items": items}


MOVES = ("spike", "up", "steady", "down", "unknown")


def from_snapshot(d) -> list:
    """snapshot → แถวราคา (ตรวจทุกช่อง ข้อมูลเพี้ยนทิ้งทั้งแถว) · ใช้ไม่ได้เลย → ValueError"""
    if not isinstance(d, dict) or d.get("schema_version") != SCHEMA or not isinstance(d.get("items"), dict):
        raise ValueError("snapshot")
    rows = []
    for key in BASKET_KEYS:
        x = d["items"].get(key)
        if not isinstance(x, dict):
            continue
        price, day, name = _num(x.get("current_price")), _day(x.get("as_of_date")), _text(x.get("name_th"))
        if not price or not day or not name:
            continue
        c = x.get("change_pct")                    # ติดลบได้ (_num ไม่รับค่าลบ)
        pct = float(c) if isinstance(c, (int, float)) and not isinstance(c, bool) and math.isfinite(c) else None
        if pct is not None and not -100 <= pct <= 1000:
            pct = None
        move = x.get("trend") if x.get("trend") in MOVES else "unknown"
        en = next(e for k, _, e in BASKET if k == key)
        lo, hi = _num(x.get("low")), _num(x.get("high"))
        rows.append({"key": key, "name": name, "name_en": en, "unit": _text(x.get("unit_th"), 30), "date": day,
                     "price": round(price, 2), "low": round(lo if lo else price, 2), "high": round(hi if hi else price, 2),
                     "since": _day(x.get("since")), "change_pct": None if pct is None else round(pct, 1),
                     "move": move if pct is not None else "unknown"})
    if not rows:
        raise ValueError("snapshot: empty")
    return rows


class _Snap:
    def __init__(self):
        self.lock = threading.Lock()
        self.rows = None           # (at, rows) จาก POST /api/food/sync หรือ MOC_SNAPSHOT_URL
        self.url_at = 0.0          # ดึงจาก URL ล่าสุดเมื่อไหร่ (สำเร็จหรือไม่ก็ตาม)
        self.disk_tried = False    # อ่านไฟล์ที่เก็บไว้บนดิสก์แล้วหรือยัง (ทำครั้งเดียวต่อ process)

    def clear(self):
        # ล้างแค่ในหน่วยความจำ — ไฟล์บนดิสก์ไม่ถูกลบ (เหมือนเริ่ม process ใหม่)
        with self.lock:
            self.rows, self.url_at, self.disk_tried = None, 0.0, False


_snap = _Snap()

# เก็บ snapshot ลงดิสก์ถาวร (/var/data บน Render ผ่าน core/paths.py) — ไม่งั้น deploy / รีสตาร์ต /
# gunicorn เปลี่ยน worker (--max-requests) แล้วหน้า /food ว่างจนตัวดึงฝั่งไทยส่งรอบถัดไป (อาจข้ามคืน)
SNAP_FILE = "food_prices_snapshot.json"
SNAP_MAX_BYTES = 64_000            # เท่ากับเพดานของ POST /api/food/sync


def _snap_path() -> str:
    from core.paths import data_path
    return data_path(SNAP_FILE)


def _save_snapshot(d) -> None:
    """เขียนแบบ atomic · เขียนไม่ได้ (ดิสก์เต็ม/ไม่มีสิทธิ์) = ใช้ในหน่วยความจำต่อไป ไม่โยน error"""
    try:
        raw = json.dumps(d, ensure_ascii=False)
        if len(raw.encode("utf-8")) > SNAP_MAX_BYTES:
            return
        path = _snap_path()
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(raw)
        os.replace(tmp, path)
    except Exception as e:
        print(f"⚠ food_prices save: {type(e).__name__}")


def _load_saved():
    """อ่าน snapshot ที่เก็บไว้ → (at, rows) · ไม่มี/เพี้ยน/ใหญ่เกิน → None (ไม่โยน error)"""
    try:
        path = _snap_path()
        if not os.path.isfile(path) or os.path.getsize(path) > SNAP_MAX_BYTES:
            return None
        with open(path, encoding="utf-8") as f:
            rows = from_snapshot(json.load(f))   # ตรวจด้วยตัวเดียวกับตอนรับ
        return (os.path.getmtime(path), rows)
    except Exception as e:
        print(f"⚠ food_prices load: {type(e).__name__}")
        return None


def accept_snapshot(d, now: float | None = None) -> int:
    """รับ snapshot จากตัวดึงฝั่งไทย → จำนวนรายการที่ใช้ได้ · เพี้ยน → ValueError (ไม่ทับของดีตัวเดิม ทั้งในหน่วยความจำและบนดิสก์)"""
    rows = from_snapshot(d)
    with _snap.lock:
        _snap.rows = (time.time() if now is None else now, rows)
        _snap.disk_tried = True
    _save_snapshot(d)
    return len(rows)


def _snapshot_rows(snap_get, now: float):
    with _snap.lock:
        need_disk = _snap.rows is None and not _snap.disk_tried
        _snap.disk_tried = True
    if need_disk:
        saved = _load_saved()
        if saved:
            with _snap.lock:
                if _snap.rows is None:
                    _snap.rows = saved
    with _snap.lock:
        have = _snap.rows
        due = bool(SNAPSHOT_URL) and now - _snap.url_at >= (SNAP_TTL if have else SNAP_FAIL_TTL)
        if due:
            _snap.url_at = now
    if due:
        try:
            import httpx
            raw = snap_get(SNAPSHOT_URL) if snap_get else httpx.get(SNAPSHOT_URL, timeout=SNAP_TIMEOUT).json()
            accept_snapshot(raw, now)
        except Exception as e:
            print(f"⚠ food_prices snapshot: {type(e).__name__}")
    with _snap.lock:
        return _snap.rows[1] if _snap.rows else None


_WHY_EVERY = 3600
_why_at = [0.0]


def why_unavailable() -> str:
    """เหตุผลที่ไม่มีราคา (ไม่มีความลับ) — ไว้ใน log ให้คนดูแลรู้ทันทีว่าต้องแก้ตรงไหน"""
    parts = []
    if not SNAPSHOT_URL and not os.getenv("FOOD_SYNC_TOKEN", ""):
        parts.append("no Thai price source set up: FOOD_SYNC_TOKEN and MOC_SNAPSHOT_URL are both empty, "
                     "so no machine in Thailand can send prices (docs/FOOD_PRICES.md)")
    elif not SNAPSHOT_URL:
        parts.append("no snapshot received yet on /api/food/sync from the Thailand-side syncer")
    else:
        parts.append("MOC_SNAPSHOT_URL gave no usable snapshot")
    parts.append("direct fetch is off (MOC_DIRECT_ENABLED)" if not DIRECT
                 else "direct fetch to dataapi.moc.go.th failed (it does not answer servers outside Thailand)")
    return "; ".join(parts)


def _why_none(now: float) -> None:
    if now - _why_at[0] >= _WHY_EVERY:          # ชั่วโมงละครั้ง ไม่ให้ log ท่วม
        _why_at[0] = now
        print(f"⚠ food_prices unavailable: {why_unavailable()}")


def _age(rows: list, today: date) -> int | None:
    latest = max((r["date"] for r in rows), default=None)
    return (today - date.fromisoformat(latest)).days if latest else None


def basket(get=None, today: date | None = None, now: float | None = None, deadline: float = DEADLINE,
           snap_get=None) -> dict:
    """ตะกร้าของกินพร้อมแนวโน้ม — ใช้แหล่งที่ใหม่ที่สุดที่มี · ไม่โยน error · ไม่รอเกิน deadline

    state: live · partial · stale (4–10 วัน หรือดึงใหม่ไม่ได้) · old (เกิน 10 วัน) · unavailable
    """
    now = time.time() if now is None else now
    today = today or date.today()
    best = None
    try:
        snap = _snapshot_rows(snap_get, now)
        if snap:
            best = {"state": "live", "items": snap, "via": "snapshot"}
    except Exception as e:
        print(f"⚠ food_prices: {type(e).__name__}")
    if DIRECT and (best is None or (_age(best["items"], today) or 0) > FRESH_DAYS):
        d = direct_basket(get=get, today=today, now=now, deadline=deadline)
        if d["items"] and (best is None or max(r["date"] for r in d["items"]) >= max(r["date"] for r in best["items"])):
            best = {"state": d["state"], "items": d["items"], "via": "direct"}
    if best is None:
        _why_none(now)
        return {"ok": False, "state": "unavailable", "items": [], "as_of": None, "age_days": None,
                "source": "กรมการค้าภายใน กระทรวงพาณิชย์ (data.moc.go.th)", "via": None, "checked": int(now)}
    rows = [r for k in BASKET_KEYS for r in best["items"] if r["key"] == k]
    age = _age(rows, today)
    state = best["state"]
    if age is not None and age > STALE_DAYS:
        state = "old"
    elif age is not None and age > FRESH_DAYS:
        state = "stale"
    return {"ok": True, "state": state, "items": rows, "as_of": max(r["date"] for r in rows), "age_days": age,
            "source": "กรมการค้าภายใน กระทรวงพาณิชย์ (data.moc.go.th)", "via": best["via"], "checked": int(now)}


# ── แชท: ถามเรื่องราคาของกิน/ค่าครองชีพ ────────────────────────────────────────────────────────
FOOD_ASK = re.compile(
    r"(?:ราคา|แพง|ขึ้นราคา|ถูกลง|ลดราคา)\S{0,12}(?:ข้าว|ไข่|หมู|ไก่|ผัก|น้ำมันพืช|มะนาว|พริก|หอม|ของกิน|อาหาร|กับข้าว|ของสด)"
    r"|(?:ข้าว|ไข่|หมู|ไก่|ผัก|น้ำมันพืช|มะนาว|พริก|หอมแดง|ของกิน|อาหาร|กับข้าว|ของสด)\S{0,12}(?:ราคา|แพง|ขึ้น(?:ราคา)?ไหม|ถูกลง|กิโลละ|โลละ)"
    r"|ค่าครองชีพ|ของแพง|ของขึ้นราคา|เงินเฟ้อ"
    r"|\b(?:food|grocery|groceries|rice|egg|eggs|pork|chicken|vegetable)s?\s+(?:price|prices|cost)"
    r"|\b(?:price|prices|cost)\s+of\s+(?:food|groceries|rice|eggs?|pork|chicken|vegetables)"
    r"|\bcost of living\b",
    re.I,
)


def wants_food(text: str) -> bool:
    return bool(FOOD_ASK.search(str(text or "")[:2000]))


def chat_card(r: dict) -> dict | None:
    """ผลย่อให้การ์ดใต้คำตอบในแชท"""
    if not isinstance(r, dict) or not r.get("ok"):
        return {"state": "unavailable", "items": []} if isinstance(r, dict) else None
    keep = ("key", "name", "name_en", "unit", "price", "change_pct", "move")
    rows = sorted(r["items"], key=lambda x: -(x.get("change_pct") or 0))[:6]
    return {"state": r["state"], "as_of": r.get("as_of"), "items": [{k: x.get(k) for k in keep} for x in rows]}


def llm_note(r: dict) -> str:
    """บริบทสั้นๆ ให้ LYLA (ภาษาไทย) — มีแต่ตัวเลขที่ดึงมาได้จริง"""
    if not isinstance(r, dict) or not r.get("ok"):
        return ("[ราคาอาหาร: ตอนนี้ดึงข้อมูลราคาจากกรมการค้าภายในไม่ได้ — อย่าเดาตัวเลขราคา "
                "บอกผู้ใช้ตรงๆ ว่ายังไม่มีข้อมูลล่าสุด แนะนำดูที่หน้า /food ภายหลัง]")
    parts = []
    for x in r["items"][:10]:
        ch = "" if x.get("change_pct") is None else f" ({x['change_pct']:+.1f}% เทียบ {x.get('since')})"
        unit = x["unit"] or "บาท"
        parts.append(f"{x['name']} {x['price']:g} {unit if 'บาท' in unit else 'บาท/' + unit}{ch}")
    stale = " (ข้อมูลเก่า ดึงใหม่ไม่ได้)" if r["state"] == "stale" else ""
    if r["state"] == "old":
        stale = (f" (เก่าเกิน {STALE_DAYS} วัน — ห้ามฟันธงว่าตอนนี้ถูกหรือแพง บอกผู้ใช้ว่าเป็นราคาย้อนหลัง"
                 " และยังไม่มีข้อมูลล่าสุด)")
    return (f"[ราคาขายปลีกจากกรมการค้าภายใน ณ {r.get('as_of')}{stale}: " + "; ".join(parts) +
            " — ใช้เฉพาะตัวเลขนี้ ห้ามแต่งราคาอื่น ราคาจริงแต่ละตลาดต่างกันได้]")
