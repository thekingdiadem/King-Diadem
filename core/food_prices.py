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

import math
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import date, timedelta

BASE = os.getenv("MOC_PRICE_API", "https://dataapi.moc.go.th")
TTL, FAIL_TTL = 6 * 3600, 120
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
        self.failed_at = 0.0
        self.wanted = None         # ของในตะกร้าที่รายการของกรมฯ มีจริง (รู้หลังดึงรายการครั้งแรก)

    def clear(self):
        with self.lock:
            self.products, self.items, self.failed_at, self.wanted = None, {}, 0.0, None


_store = _Store()
_pool = ThreadPoolExecutor(max_workers=6, thread_name_prefix="food")


def clear_cache() -> None:
    _store.clear()


def _get_products(get, now: float):
    with _store.lock:
        if _store.products and now - _store.products[0] < 24 * 3600:
            return _store.products[1]
    rows = parse_products((get or _http_get)(BASE + "/gis-products", {"sell_type": "retail"}))
    with _store.lock:
        _store.products = (now, rows)
    return rows


def _get_item(key: str, prod: dict, get, today: date, now: float) -> dict:
    params = {"product_id": prod["id"], "from_date": (today - timedelta(days=WINDOW_DAYS)).isoformat(),
              "to_date": today.isoformat()}
    p = parse_prices((get or _http_get)(BASE + "/gis-product-prices", params))
    t = trend(p["points"])
    en = next(e for k, _, e in BASKET if k == key)
    row = {"key": key, "name": p["name"] or prod["name"], "name_en": en, "unit": p["unit"] or prod["unit"], **t}
    with _store.lock:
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
    fut = _pool.submit(_get_products, get, now)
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
    futs = {_pool.submit(_get_item, k, p, get, today, now): k for k, p in want.items()}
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


def basket(get=None, today: date | None = None, now: float | None = None, deadline: float = DEADLINE) -> dict:
    """ตะกร้าของกินพร้อมแนวโน้ม · ไม่โยน error · ไม่รอเกิน deadline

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
            cooling = now - _store.failed_at < FAIL_TTL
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
        parts.append(f"{x['name']} {x['price']:g} บาท/{x['unit'] or 'หน่วย'}{ch}")
    stale = " (ข้อมูลเก่า ดึงใหม่ไม่ได้)" if r["state"] == "stale" else ""
    return (f"[ราคาขายปลีกจากกรมการค้าภายใน ณ {r.get('as_of')}{stale}: " + "; ".join(parts) +
            " — ใช้เฉพาะตัวเลขนี้ ห้ามแต่งราคาอื่น ราคาจริงแต่ละตลาดต่างกันได้]")
