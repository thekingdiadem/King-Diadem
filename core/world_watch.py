"""
core/world_watch.py — อ่านข้อมูลโลกที่ตัวดึงรายวัน (scripts/world_sync.py) เขียนไว้ แล้วส่งให้หน้าเว็บ

ทำไมไม่ดึงจากต้นทางตรงๆ: Render แพ็กเกจฟรีหลับ ไม่มีดิสก์ถาวร และต้นทางออกข้อมูลเดือนละครั้ง
ให้ GitHub Actions ดึงวันละครั้งแล้ว commit ลง branch data-snapshots → ที่นี่อ่านไฟล์นั้นผ่าน WORLD_SNAPSHOT_URL
ระบบจึงอัปเดตความรู้โลกเองทุกวัน ไม่ต้องมีใครป้อน

  · แคช 30 นาที · ดึงไม่ได้ พัก 10 นาทีแล้วค่อยลองใหม่ (ไม่ให้ผู้ใช้รอซ้ำๆ) · ดึงไม่ได้เลย = unavailable ไม่แต่งตัวเลข
  · ตรวจทุกช่องก่อนส่ง: สถานะต้องอยู่ในรายการที่รู้จัก ตัวเลขต้องอยู่ในช่วงที่เป็นไปได้ ข้อความอื่นจากไฟล์ไม่ถูกส่งต่อ
  · ข้อมูลเก่าเกิน 3 วัน (ตัวดึงหยุดทำงาน) → state "old" หน้าเว็บบอก "ข้อมูลเมื่อ ..." ไม่ทำเหมือนสด
  · WORLD_SNAPSHOT_URL=off ปิดทั้งหมด
"""
from __future__ import annotations

import math
import os
import re
import threading
import time
from datetime import date, datetime

DEFAULT_URL = "https://raw.githubusercontent.com/thekingdiadem/King-Diadem/data-snapshots/world/latest.json"
SNAPSHOT_URL = os.getenv("WORLD_SNAPSHOT_URL", DEFAULT_URL).strip()
TTL, FAIL_TTL, TIMEOUT = 1800, 600, 3.0
FRESH_DAYS = 3
SCHEMA = 1
MAX_BYTES = 64_000

ENSO_STATUSES = ("el_nino_advisory", "el_nino_watch", "final_el_nino_advisory",
                 "la_nina_advisory", "la_nina_watch", "final_la_nina_advisory", "not_active")
SEASONS = ("DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ")
FFPI_COLS = ("food", "meat", "dairy", "cereals", "oils", "sugar")
_MONTH = re.compile(r"(19|20)\d\d-(0[1-9]|1[0-2])")


def _day(v) -> str | None:
    """ISO วันที่หรือเวลา → YYYY-MM-DD · อย่างอื่น → None"""
    if not isinstance(v, str) or len(v) > 40:
        return None
    try:
        return datetime.fromisoformat(v).date().isoformat()
    except ValueError:
        try:
            return date.fromisoformat(v).isoformat()
        except ValueError:
            return None


def _num(v, lo: float, hi: float) -> float | None:
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not lo <= v <= hi:
        return None
    return float(v)


def _month(v) -> str | None:
    return v if isinstance(v, str) and _MONTH.fullmatch(v) else None


def _enso(x) -> dict | None:
    if not isinstance(x, dict) or x.get("status") not in ENSO_STATUSES:
        return None
    oni = None
    o = x.get("oni")
    if isinstance(o, dict) and o.get("season") in SEASONS:
        y, a = o.get("year"), _num(o.get("anom"), -5, 5)
        if isinstance(y, int) and not isinstance(y, bool) and 1950 <= y <= 2100 and a is not None:
            oni = {"season": o["season"], "year": y, "anom": round(a, 2)}
    return {"status": x["status"], "issued": _day(x.get("issued")), "oni": oni,
            "as_of": _day(x.get("fetched_at"))}


def _ffpi(x) -> dict | None:
    if not isinstance(x, dict) or not _month(x.get("month")):
        return None
    vals = {k: _num(x.get(k), 10, 500) for k in FFPI_COLS}
    if vals["food"] is None:
        return None
    prev_m, prev = _month(x.get("prev_month")), _num(x.get("prev_food"), 10, 500)
    ya_m, ya = _month(x.get("year_ago_month")), _num(x.get("year_ago_food"), 10, 500)

    def pct(old):
        return round((vals["food"] - old) / old * 100, 1) if old else None
    return {"month": x["month"], **vals,
            "prev_month": prev_m if prev else None, "prev_food": prev if prev_m else None,
            "change_pct": pct(prev) if prev_m else None,
            "year_ago_month": ya_m if ya else None, "year_ago_food": ya if ya_m else None,
            "year_change_pct": pct(ya) if ya_m else None,
            "as_of": _day(x.get("fetched_at"))}


def parse(d) -> dict:
    """ไฟล์ latest.json → ข้อมูลที่ตรวจแล้ว · ใช้ไม่ได้เลย → ValueError"""
    if not isinstance(d, dict) or d.get("schema_version") != SCHEMA:
        raise ValueError("world: schema")
    gen = _day(d.get("generated_at"))
    out = {"generated_at": gen, "enso": _enso(d.get("enso")), "ffpi": _ffpi(d.get("ffpi"))}
    if not gen or (out["enso"] is None and out["ffpi"] is None):
        raise ValueError("world: empty")
    return out


class _Cache:
    def __init__(self):
        self.lock = threading.Lock()
        self.data = None       # ข้อมูลที่ตรวจแล้วรอบล่าสุดที่สำเร็จ
        self.at = 0.0          # ลองดึงล่าสุดเมื่อไหร่ (สำเร็จหรือไม่)
        self.ok = False

    def clear(self):
        with self.lock:
            self.data, self.at, self.ok = None, 0.0, False


_cache = _Cache()


def clear_cache() -> None:
    _cache.clear()


def _http_get(url: str):
    import httpx
    r = httpx.get(url, timeout=TIMEOUT, headers={"User-Agent": "KING-DIADEM/1.0"})
    r.raise_for_status()
    if len(r.content) > MAX_BYTES:
        raise ValueError("world: too large")
    return r.json()


def _enabled() -> bool:
    return bool(SNAPSHOT_URL) and SNAPSHOT_URL.lower() not in ("off", "0", "false", "no")


def snapshot(get=None, now: float | None = None, today: date | None = None) -> dict:
    """{"state": "live"|"old"|"unavailable", ...} · ไม่โยน error"""
    now = time.time() if now is None else now
    today = today or date.today()
    if _enabled():
        with _cache.lock:
            due = now - _cache.at >= (TTL if _cache.ok else FAIL_TTL)
            if due:
                _cache.at = now
        if due:
            try:
                data = parse((get or _http_get)(SNAPSHOT_URL))
                with _cache.lock:
                    _cache.data, _cache.ok = data, True
            except Exception as e:
                print(f"⚠ world_watch: {type(e).__name__}")
                with _cache.lock:
                    _cache.ok = False
    with _cache.lock:
        data = _cache.data
    if not data:
        return {"state": "unavailable", "enso": None, "ffpi": None}
    age = (today - date.fromisoformat(data["generated_at"])).days
    return {"state": "live" if age <= FRESH_DAYS else "old", **data}
