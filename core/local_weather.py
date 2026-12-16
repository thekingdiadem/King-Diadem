"""สภาพอากาศและฝุ่น PM2.5 ตรงจุดที่ผู้ใช้อยู่ — Open-Meteo (open-meteo.com) ข้อมูลเปิด ไม่ต้องใช้ key

ใช้กับหน้า /nearby (core/geo_risk.py) เท่านั้น ไม่เกี่ยวกับแชท

หลักเดียวกับ core/quakes.py และ core/hazards.py:
  · หมดเวลา 5 วินาที · ดึงไม่ได้ → ok=False หน้าเว็บบอกตรงๆ ว่า "ตอนนี้ดึงไม่ได้" ไม่เดาว่าปลอดภัย
  · แคช 15 นาทีต่อช่องตาราง 0.1° (ราว 11 กม.) — คนที่อยู่ใกล้กันใช้ผลเดียวกัน ไม่ยิงซ้ำถี่ๆ
  · แคชเก็บได้ไม่เกิน MAX_CELLS ช่อง ลบช่องเก่าสุดก่อน (หน่วยความจำไม่โตไม่สิ้นสุด)

ความเป็นส่วนตัว: พิกัดที่ส่งออกไปถูกปัดเป็น 0.1° แล้วเสมอ (core/geo_risk.cell) · ไม่บันทึกลงฐานข้อมูล · ไม่พิมพ์ลง log
"""
from __future__ import annotations

import math
import os
import threading
import time
from collections import OrderedDict

FORECAST = os.getenv("OPEN_METEO_FORECAST", "https://api.open-meteo.com/v1/forecast")
AIR = os.getenv("OPEN_METEO_AIR", "https://air-quality-api.open-meteo.com/v1/air-quality")
GEOCODE = os.getenv("OPEN_METEO_GEOCODE", "https://geocoding-api.open-meteo.com/v1/search")
TTL, FAIL_TTL, TIMEOUT = 900, 60, 5.0     # ดึงไม่ได้ ลองใหม่ได้หลัง 1 นาที (เคยเจอหมดเวลาครั้งเดียวแล้วครั้งต่อไปปกติ)
MAX_CELLS = 512
HOURS = 24

_W_VARS = "apparent_temperature,temperature_2m,precipitation,wind_gusts_10m,weather_code"


def _http_get(url: str, params: dict) -> dict:
    import httpx
    r = httpx.get(url, params=params, timeout=TIMEOUT, headers={"User-Agent": "KING-DIADEM/1.0", "Accept": "application/json"})
    r.raise_for_status()
    return r.json()


def _num(v):
    if isinstance(v, bool):
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _series(block, key: str) -> list:
    """ค่ารายชั่วโมง → ตัวเลขที่ใช้ได้ (ข้าม null/ข้อความ) · ไม่เกิน HOURS ชั่วโมง"""
    if not isinstance(block, dict):
        return []
    raw = block.get(key)
    if not isinstance(raw, list):
        return []
    return [x for x in (_num(v) for v in raw[:HOURS]) if x is not None]


def _peak(cur, series: list):
    vals = ([cur] if cur is not None else []) + series
    return max(vals) if vals else None


# รหัสอากาศ WMO ที่ Open-Meteo ใช้: 95 = พายุฝนฟ้าคะนอง · 96/99 = ฟ้าคะนองพร้อมลูกเห็บ
THUNDER = {95, 96, 99}


def parse_weather(d: dict) -> dict:
    """คำตอบของ /v1/forecast → ค่าสูงสุดใน 24 ชม. ข้างหน้า (รวมตอนนี้) · ข้อมูลเพี้ยน → ValueError"""
    if not isinstance(d, dict):
        raise ValueError("forecast")
    cur = d.get("current") if isinstance(d.get("current"), dict) else {}
    hourly = d.get("hourly")
    feels = _peak(_num(cur.get("apparent_temperature")), _series(hourly, "apparent_temperature"))
    temp = _peak(_num(cur.get("temperature_2m")), _series(hourly, "temperature_2m"))
    gust = _peak(_num(cur.get("wind_gusts_10m")), _series(hourly, "wind_gusts_10m"))
    rain = _series(hourly, "precipitation")
    codes = {int(c) for c in _series(hourly, "weather_code")} | ({int(_num(cur.get("weather_code")))} if _num(cur.get("weather_code")) is not None else set())
    if feels is None and temp is None and gust is None and not rain:
        raise ValueError("forecast: empty")
    return {"feels_max": feels, "temp_max": temp, "gust_max": gust,
            "rain_24h": round(sum(rain), 1) if rain else None, "rain_max_1h": max(rain) if rain else None,
            "thunder": bool(codes & THUNDER), "now_feels": _num(cur.get("apparent_temperature"))}


def parse_air(d: dict) -> dict:
    if not isinstance(d, dict):
        raise ValueError("air")
    cur = d.get("current") if isinstance(d.get("current"), dict) else {}
    now = _num(cur.get("pm2_5"))
    series = _series(d.get("hourly"), "pm2_5")
    if now is None and not series:
        raise ValueError("air: empty")
    # ค่ามาตรฐานไทยใช้ค่าเฉลี่ย 24 ชม. — ใช้ค่าเฉลี่ยพยากรณ์ 24 ชม. ข้างหน้า ถ้าไม่มีใช้ค่าตอนนี้
    avg = round(sum(series) / len(series), 1) if series else now
    return {"pm25_now": now, "pm25_24h": avg, "pm25_max": _peak(now, series)}


class _Cache:
    def __init__(self):
        self.rows: OrderedDict = OrderedDict()
        self.lock = threading.Lock()

    def get(self, key):
        with self.lock:
            row = self.rows.get(key)
            if not row:
                return None
            at, ok, val = row
            if time.time() - at >= (TTL if ok else FAIL_TTL):
                del self.rows[key]
                return None
            self.rows.move_to_end(key)
            return ok, val

    def put(self, key, ok, val):
        with self.lock:
            self.rows[key] = (time.time(), ok, val)
            self.rows.move_to_end(key)
            while len(self.rows) > MAX_CELLS:
                self.rows.popitem(last=False)

    def clear(self):
        with self.lock:
            self.rows.clear()


_wcache, _acache, _gcache = _Cache(), _Cache(), _Cache()


def _fetch(cache: _Cache, key, url: str, params: dict, parser, get=None):
    hit = cache.get(key)
    if hit is not None:
        return hit
    try:
        val, ok = parser((get or _http_get)(url, params)), True
    except Exception as e:                 # ไม่พิมพ์พิกัด — พิมพ์แค่ชนิดข้อผิดพลาด
        print(f"⚠ local_weather: {type(e).__name__}")
        val, ok = None, False
    cache.put(key, ok, val)
    return ok, val


def weather(lat: float, lon: float, get=None) -> tuple[bool, dict | None]:
    """(ดึงได้ไหม, ค่าสูงสุด 24 ชม.) · lat/lon ต้องปัดเป็นช่อง 0.1° มาแล้ว"""
    params = {"latitude": lat, "longitude": lon, "current": _W_VARS, "hourly": _W_VARS,
              "forecast_hours": HOURS, "timezone": "auto", "wind_speed_unit": "kmh"}
    return _fetch(_wcache, (lat, lon), FORECAST, params, parse_weather, get)


def air(lat: float, lon: float, get=None) -> tuple[bool, dict | None]:
    params = {"latitude": lat, "longitude": lon, "current": "pm2_5", "hourly": "pm2_5", "forecast_hours": HOURS}
    return _fetch(_acache, (lat, lon), AIR, params, parse_air, get)


GEO_MAX = 5


def parse_places(d: dict) -> list:
    out = []
    for r in (d or {}).get("results") or [] if isinstance(d, dict) else []:
        if not isinstance(r, dict):
            continue
        lat, lon = _num(r.get("latitude")), _num(r.get("longitude"))
        name = r.get("name")
        if lat is None or lon is None or not isinstance(name, str) or not name.strip():
            continue
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            continue
        from core.injection_guard import field      # ชื่อสถานที่เป็นข้อความภายนอก
        parts = [field(str(x))[:60] for x in (r.get("admin1"), r.get("country")) if isinstance(x, str) and x.strip()]
        out.append({"name": field(name)[:80], "area": " · ".join(parts), "lat": round(lat, 4), "lon": round(lon, 4)})
        if len(out) >= GEO_MAX:
            break
    return out


GEO_LANGS = {"th", "en", "ja", "zh", "ko", "es", "vi", "my", "lo", "km", "hi", "id", "ar"}


def places(q: str, lang: str = "th", get=None) -> tuple[bool, list]:
    """ค้นชื่อสถานที่ → พิกัด (ให้คนที่ไม่อยากเปิด GPS พิมพ์ชื่อเมืองแทน)"""
    q = " ".join(str(q or "").split())[:80]
    if len(q) < 2:
        return True, []
    lang = lang if lang in GEO_LANGS else "en"
    params = {"name": q, "count": GEO_MAX, "language": lang, "format": "json"}
    ok, val = _fetch(_gcache, (q.lower(), lang), GEOCODE, params, parse_places, get)
    return ok, (val or [])


def clear_cache() -> None:
    for c in (_wcache, _acache, _gcache):
        c.clear()
