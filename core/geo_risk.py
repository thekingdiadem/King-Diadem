"""เตือนภัยตรงจุดที่ผู้ใช้อยู่ (หรือกำลังจะไป) — หน้า /nearby

ผู้ใช้ยอมแชร์ตำแหน่งเอง (หรือพิมพ์ชื่อเมือง) → เทียบกับข้อมูลจริงที่ระบบมีอยู่แล้ว + สภาพอากาศตรงจุด:
  แผ่นดินไหว (USGS + ชินโดะ JMA · core/quakes.py) · พายุ น้ำท่วม ไฟป่า ภูเขาไฟ ภัยแล้ง (GDACS · core/hazards.py)
  ความร้อน ฝน ลมกระโชก ฟ้าคะนอง ฝุ่น PM2.5 (Open-Meteo · core/local_weather.py)
→ ระดับภัยแต่ละอย่าง + ทางเลือกที่ยังทำได้ (กฎหลักของระบบ: Choice(t) ≥ 1 — ทุกผลต้องมีทางให้เลือกอย่างน้อยหนึ่งทาง)

ทำไม: เดิมระบบบอกภัยได้แค่เทียบกับกรุงเทพฯ (core/quakes.HOME) คนเชียงราย ภูเก็ต หรือคนที่กำลังจะเดินทาง
ต้องคำนวณเองว่าภัยนั้นใกล้ตัวแค่ไหน · ROADMAP ข้อ "เตือนตามตำแหน่ง"

กติกา:
  1. ตำแหน่งปัดเป็นช่อง 0.1° (ราว 11 กม.) ก่อนใช้ทุกครั้ง — ไม่เก็บลงฐานข้อมูล ไม่พิมพ์ลง log ไม่ส่งพิกัดละเอียดออกไปที่ไหน
  2. แหล่งข้อมูลไหนดึงไม่ได้ ต้องบอกตรงๆ — ห้ามสรุปว่า "ปลอดภัย" จากข้อมูลที่ไม่ครบ
  3. ผลเหมือนเดิมทุกครั้งเมื่อข้อมูลเข้าเหมือนเดิม (ไม่สุ่ม ไม่ใช้ AI) — ทดสอบได้
  4. เกณฑ์อิงหน่วยงานจริง: ดัชนีความร้อน (กรมอุตุนิยมวิทยา) · PM2.5 เฉลี่ย 24 ชม. (กรมควบคุมมลพิษ)
     ฝน 24 ชม. (กรมอุตุฯ: หนัก 35.1–90 · หนักมาก > 90 มม.) · ลม (มาตราโบฟอร์ต)
     ระยะของแผ่นดินไหวและภัยจาก GDACS เป็นค่าประมาณแบบระวังไว้ก่อน ไม่ใช่แบบจำลองผลกระทบ — หน้าเว็บบอกผู้ใช้ตรงๆ
"""
from __future__ import annotations

import math
import time
from concurrent.futures import ThreadPoolExecutor

from core.quakes import km
from core.hotlines import EMS_TH  # เบอร์ช่วยเหลือ: แก้ที่ core/hotlines.py ที่เดียว

# ระดับ: 0 ไม่พบ · 1 เฝ้าดู · 2 ระวัง · 3 อันตราย
NONE, WATCH, WARN, DANGER = 0, 1, 2, 3
LEVELS = ("none", "watch", "warn", "danger")
CELL = 0.1                    # องศา ≈ 11 กม. — ละเอียดพอบอกภัย หยาบพอไม่ชี้บ้านใคร


# ─── ตำแหน่ง ────────────────────────────────────────────────────────────────────

def _num(v):
    if isinstance(v, bool):
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def cell(lat, lon):
    """พิกัดที่ผู้ใช้ส่งมา → ช่อง 0.1° (หรือ None ถ้าไม่ใช่พิกัดจริง)
    ปัดที่นี่ที่เดียว ทุกทางที่ใช้ตำแหน่งต้องผ่านฟังก์ชันนี้"""
    lat, lon = _num(lat), _num(lon)
    if lat is None or lon is None or not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
        return None
    r = lambda x: round(round(x / CELL) * CELL, 1) + 0.0          # + 0.0 กัน -0.0
    lon = r(lon)
    if lon == -180.0:
        lon = 180.0
    return r(lat), lon


# ประเทศไทยแบบกรอบหยาบ — ใช้เลือกเบอร์ฉุกเฉินที่จะแนะนำเท่านั้น
def in_thailand(lat: float, lon: float) -> bool:
    return 5.6 <= lat <= 20.5 and 97.3 <= lon <= 105.7


# ─── เกณฑ์ ──────────────────────────────────────────────────────────────────────

# ดัชนีความร้อน (อุณหภูมิที่ร่างกายรู้สึก) — กรมอุตุนิยมวิทยา: 27–32 เฝ้าระวัง · 33–41 เตือนภัย · 42–51 อันตราย · ≥ 52 อันตรายมาก
# เริ่มที่ 42: ข้อมูลจริงของกรุงเทพฯ เดือนธันวาคมยังรู้สึก 39°C — ถ้าเตือนตั้งแต่ 33 หน้านี้จะเตือนความร้อนทุกวันทั้งปี
# คนจะเลิกอ่านคำเตือน (alarm fatigue) จนพลาดวันที่อันตรายจริง
HEAT = ((52, DANGER), (42, WARN))
# PM2.5 เฉลี่ย 24 ชม. (µg/m³) — กรมควบคุมมลพิษ: > 37.5 ส้ม (เริ่มมีผลต่อสุขภาพ) · > 75 แดง · > 150 = ระดับที่ WHO/US EPA ถือว่าอันตรายต่อทุกคน
PM25 = ((150, DANGER), (75, WARN), (37.5, WATCH))
# ฝนสะสม 24 ชม. (มม.) — กรมอุตุฯ: หนัก 35.1–90 · หนักมาก > 90
RAIN_24H = ((90, WARN), (35, WATCH))
RAIN_1H_FLASH = 30            # มม./ชม. ฝนตกหนักเฉพาะจุด — น้ำท่วมฉับพลันในเมืองได้
# ลมกระโชก (กม./ชม.) — โบฟอร์ต: 62 = ลมแรงจัด (กิ่งไม้หัก) · 89 = พายุ (ต้นไม้ล้ม) · 118 = เทียบเท่าไต้ฝุ่น
GUST = ((118, DANGER), (89, WARN), (62, WATCH))


def _band(value, table, inclusive: bool = False):
    """ค่า → ระดับ · inclusive=True ใช้ ≥ (ดัชนีความร้อนของกรมอุตุฯ นับตั้งแต่ 33) · นอกนั้นใช้ > (PM2.5 "เกิน 37.5")"""
    if value is None:
        return NONE
    for edge, lvl in table:
        if value > edge or (inclusive and value == edge):
            return lvl
    return NONE


def _quake_level(mag: float, dist: float, hours: float) -> int:
    """ระยะที่คนรู้สึกได้/อาจเสียหาย แบบระวังไว้ก่อน (ไม่ใช่แบบจำลอง ShakeMap)"""
    if hours > 24:
        return NONE
    if (mag >= 7 and dist <= 400) or (mag >= 6 and dist <= 100):
        return DANGER
    if (mag >= 6 and dist <= 400) or (mag >= 5 and dist <= 100):
        return WARN
    if (mag >= 7 and dist <= 1500) or (mag >= 6 and dist <= 800) or (mag >= 4.5 and dist <= 150) or (mag >= 3.5 and dist <= 30):
        return WATCH
    return NONE


# GDACS: ระดับเตือน (green/orange/red) × ระยะ (กม.) → ระดับของเรา · ระยะคือ "ใกล้พอให้ควรรู้" แบบระวังไว้ก่อน
GDACS_RANGE = {
    "TC": {"red": (500, 1200), "orange": (300, 800), "green": (150, 500)},     # พายุเคลื่อนที่เร็ว ต้องรู้ล่วงหน้า
    "FL": {"red": (150, 400), "orange": (100, 300), "green": (50, 150)},
    "WF": {"red": (60, 200), "orange": (40, 120), "green": (20, 60)},           # ควันไฟป่าไปได้ไกลกว่าเปลวไฟ
    "VO": {"red": (100, 400), "orange": (50, 250), "green": (20, 100)},         # เถ้าภูเขาไฟ
    "DR": {"red": (0, 300), "orange": (0, 200)},                                # ภัยแล้งไม่เฉียบพลัน — เฝ้าดูอย่างเดียว · ระดับเขียวไม่บอก
}
GDACS_TOP = {"red": DANGER, "orange": WARN, "green": WATCH}


def _gdacs_level(kind: str, level: str, dist: float) -> int:
    rng = GDACS_RANGE.get(kind, {}).get(level)
    if not rng:
        return NONE
    near, watch = rng
    if dist <= near:
        return GDACS_TOP[level] if kind != "DR" else WATCH
    if dist <= watch:
        return WATCH
    return NONE


# ─── ทางเลือก (Choice(t) ≥ 1) ────────────────────────────────────────────────────

GUIDE_KEY = {"heat": "heat", "haze": "haze", "rain": "flood", "flood": "flood", "wind": "storm", "storm": "storm",
             "thunder": "lightning", "quake": "quake", "tsunami": "tsunami", "wildfire": "wildfire",
             "volcano": "volcano", "drought": "drought"}
FORECAST_HAZARDS = {"heat", "rain", "wind", "thunder"}
_GDACS_HAZ = {"TC": "storm", "FL": "flood", "WF": "wildfire", "VO": "volcano", "DR": "drought"}


def _guide_lines(hazard: str, level: int, lang: str) -> list:
    """2 ข้อจากคู่มือรับมือภัย (core/survival_guide.py) — ระวัง/อันตราย = ตอนเกิดเหตุ · เฝ้าดู = เตรียมตัว
    คู่มือมีไทยกับอังกฤษ ภาษาอื่นใช้อังกฤษ (หน้าเว็บบอกไว้)"""
    from core.survival_guide import HAZARDS
    g = HAZARDS.get(GUIDE_KEY.get(hazard, ""))
    if not g:
        return []
    i = 0 if lang == "th" else 1
    # ภัยที่เกิดแล้ว (แผ่นดินไหว พายุที่อยู่ใกล้) ระดับ "ระวัง" ใช้คำแนะนำตอนเกิดเหตุ · ภัยจากพยากรณ์อากาศ (ร้อน ฝน ลม)
    # ระดับ "ระวัง" ยังเป็นการเตรียมตัว — เดิมความร้อน 44°C ขึ้น "สงสัยฮีตสโตรก โทร 1669" ทั้งที่ยังไม่มีใครป่วย
    acting = level >= DANGER or (level >= WARN and hazard not in FORECAST_HAZARDS)
    sec = ("during", "before") if acting else ("before", "during")
    rows = [r[i] for s in sec for r in g.get(s, [])]
    return rows[:2]


def hotlines(lat: float, lon: float) -> list:
    if in_thailand(lat, lon):
        return [{"n": "1784", "k": "disaster"}, {"n": EMS_TH, "k": "medical"}, {"n": "191", "k": "police"}]
    return [{"n": "112", "k": "intl"}]                     # ใช้ได้ในโทรศัพท์มือถือเกือบทุกประเทศ (GSM)


def choices(top: int) -> list:
    """ทางเลือกทั่วไปตามระดับรวม — มีอย่างน้อยหนึ่งทางเสมอ (ข้อความแปลอยู่ที่หน้าเว็บตามรหัส)"""
    if top >= DANGER:
        return ["follow_officials", "move_safe", "tell_someone", "delay_travel"]
    if top >= WARN:
        return ["delay_travel", "prepare_kit", "tell_someone", "recheck"]
    if top >= WATCH:
        return ["go_with_care", "recheck", "prepare_kit"]
    return ["go_ahead", "recheck"]


# ─── ประเมิน ────────────────────────────────────────────────────────────────────

def _hit(hazard, level, src, **extra) -> dict:
    return {"hazard": hazard, "level": level, "level_name": LEVELS[level], "source": src, **extra}


def from_weather(w: dict | None) -> list:
    if not w:
        return []
    out = []
    lv = _band(w.get("feels_max"), HEAT, inclusive=True)
    if lv:
        out.append(_hit("heat", lv, "open-meteo", value=round(w["feels_max"]), unit="°C"))
    lv24 = _band(w.get("rain_24h"), RAIN_24H)
    flash = (w.get("rain_max_1h") or 0) >= RAIN_1H_FLASH
    lv = max(lv24, WARN if flash else NONE)
    if lv:
        out.append(_hit("rain", lv, "open-meteo", value=w.get("rain_24h"), unit="mm/24h", flash=flash))
    lv = _band(w.get("gust_max"), GUST, inclusive=True)
    if lv:
        out.append(_hit("wind", lv, "open-meteo", value=round(w["gust_max"]), unit="km/h"))
    if w.get("thunder"):
        out.append(_hit("thunder", WATCH, "open-meteo"))
    return out


def from_air(a: dict | None) -> list:
    if not a:
        return []
    v = a.get("pm25_24h")
    lv = _band(v, PM25)
    return [_hit("haze", lv, "open-meteo", value=round(v), unit="µg/m³")] if lv else []


def from_quakes(items: list, lat: float, lon: float, now_ms: int) -> list:
    out = []
    for q in items or []:
        try:
            d = km(lat, lon, q["lat"], q["lon"])
            hours = (now_ms - q["time"]) / 3600000
            lv = _quake_level(float(q["mag"]), d, hours)
        except (KeyError, TypeError, ValueError):
            continue
        if not lv:
            continue
        out.append(_hit("quake", lv, "usgs", value=round(float(q["mag"]), 1), unit="M", km=round(d),
                        hours=round(max(0.0, hours), 1), place=str(q.get("place") or "")[:120]))
        if q.get("tsunami") and d <= 1500:
            out.append(_hit("tsunami", WARN if d > 400 else DANGER, "usgs", km=round(d), coastal_only=True))
    return out


def from_gdacs(items: list, lat: float, lon: float) -> list:
    from core.injection_guard import field
    out = []
    for h in items or []:
        try:
            d = km(lat, lon, h["lat"], h["lon"])
            lv = _gdacs_level(h["kind"], h["level"], d)
        except (KeyError, TypeError, ValueError):
            continue
        if lv:
            out.append(_hit(_GDACS_HAZ.get(h["kind"], "storm"), lv, "gdacs", km=round(d), alert=h["level"],
                            place=field(str(h.get("name") or h.get("country") or ""))[:120]))
    return out


def _dedupe(hits: list) -> list:
    """ภัยชนิดเดียวกันหลายเหตุ → เก็บอันที่หนักสุด (แล้วใกล้สุด) · เรียงหนักก่อน"""
    best = {}
    for h in hits:
        k = h["hazard"]
        cur = best.get(k)
        if cur is None or (h["level"], -h.get("km", 0)) > (cur["level"], -cur.get("km", 0)):
            best[k] = h
    return sorted(best.values(), key=lambda h: (-h["level"], h["hazard"]))


def assess(lat, lon, lang: str = "th", get_weather=None, get_air=None, get_quakes=None, get_gdacs=None,
           now_ms: int | None = None) -> dict:
    """พิกัด → ภัยตรงจุด · get_* ใช้แทนการดึงจริงตอนทดสอบ (คืน (ok, ข้อมูล))"""
    c = cell(lat, lon)
    if c is None:
        return {"ok": False, "error": "bad_location"}
    lat, lon = c
    lang = lang if lang in ("th", "en", "ja", "zh", "ko", "es", "vi") else "en"
    now_ms = now_ms or int(time.time() * 1000)

    from core import local_weather, quakes, hazards
    # ดึงทั้ง 4 แหล่งพร้อมกัน — เดิมดึงทีละแหล่ง แหล่งละไม่เกิน 5 วินาที ถ้าช้าพร้อมกันผู้ใช้รอถึง 20 วินาที
    jobs = {"weather": lambda: (get_weather or local_weather.weather)(lat, lon),
            "air": lambda: (get_air or local_weather.air)(lat, lon),
            "quakes": lambda: (get_quakes or quakes.fetch)(),
            "gdacs": lambda: (get_gdacs or hazards.fetch)()}
    got = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = {k: pool.submit(f) for k, f in jobs.items()}
        for k, f in futs.items():
            try:
                got[k] = f.result()
            except Exception as e:                       # แหล่งเดียวพัง ไม่ทำให้ทั้งหน้าพัง
                print(f"⚠ geo_risk {k}: {type(e).__name__}")
                got[k] = (False, None)
    sources = {k: bool(v[0]) for k, v in got.items()}
    hits = []
    hits += from_weather(got["weather"][1] if sources["weather"] else None)
    hits += from_air(got["air"][1] if sources["air"] else None)
    hits += from_quakes(got["quakes"][1] if sources["quakes"] else [], lat, lon, now_ms)
    hits += from_gdacs(got["gdacs"][1] if sources["gdacs"] else [], lat, lon)

    hits = _dedupe(hits)
    for h in hits:
        h["guide"] = _guide_lines(h["hazard"], h["level"], lang)
    top = max((h["level"] for h in hits), default=NONE)
    missing = sorted(k for k, v in sources.items() if not v)
    # กติกาข้อ 2: ข้อมูลไม่ครบ = ห้ามบอกว่าปลอดภัย
    if top == NONE:
        state = "unknown" if len(missing) == len(sources) else ("clear_partial" if missing else "clear")
    else:
        state = LEVELS[top]
    out = {"ok": True, "cell": {"lat": lat, "lon": lon}, "state": state, "level": top, "hazards": hits[:8],
           "sources": sources, "missing": missing, "choices": choices(top), "hotlines": hotlines(lat, lon),
           "guide_lang": "th" if lang == "th" else "en", "checked": now_ms}
    assert out["choices"], "Choice(t) ≥ 1"
    return out


# ─── เทียบสองจุด (กำลังจะเดินทาง) ────────────────────────────────────────────────

def compare(here: dict, there: dict) -> dict:
    """ผลของต้นทางกับปลายทาง → คำแนะนำหนึ่งอย่าง · ทางที่ย้อนกลับได้ (เลื่อน/รอดูก่อน) มาก่อนทางที่ย้อนไม่ได้"""
    if not (here.get("ok") and there.get("ok")):
        return {"ok": False, "advice": "check_failed"}
    a, b = here["level"], there["level"]
    d = round(km(here["cell"]["lat"], here["cell"]["lon"], there["cell"]["lat"], there["cell"]["lon"]))
    if there["state"] in ("unknown", "clear_partial") and b == NONE:
        advice = "dest_unknown"                         # ไม่รู้ = ไม่บอกว่าไปได้
    elif b >= DANGER:
        advice = "dont_go_now"
    elif b >= WARN and b > a:
        advice = "delay_if_you_can"
    elif b >= WARN:
        advice = "both_risky"
    elif b == WATCH:
        advice = "go_prepared"
    else:
        advice = "no_alerts"
    new = sorted({h["hazard"] for h in there["hazards"]} - {h["hazard"] for h in here["hazards"]})
    return {"ok": True, "advice": advice, "km": d, "here_level": a, "there_level": b, "new_hazards": new,
            "choices": ["delay_travel", "recheck", "tell_someone"] if advice in ("dont_go_now", "delay_if_you_can")
            else (["go_ahead", "recheck"] if advice == "no_alerts"
                  else (["recheck", "tell_someone"] if advice == "dest_unknown" else ["recheck", "go_with_care"]))}


# ─── ให้แชทใช้ ──────────────────────────────────────────────────────────────────

_TH = {"heat": "ความร้อน", "haze": "ฝุ่น PM2.5", "rain": "ฝนหนัก", "wind": "ลมแรง", "thunder": "ฟ้าคะนอง", "quake": "แผ่นดินไหว",
       "tsunami": "สึนามิ", "storm": "พายุ", "flood": "น้ำท่วม", "wildfire": "ไฟป่า", "volcano": "ภูเขาไฟ", "drought": "ภัยแล้ง"}
_LV_TH = {WATCH: "เฝ้าดู", WARN: "ระวัง", DANGER: "อันตราย"}


def llm_note(r: dict) -> str:
    """บริบทสั้นๆ ให้ AI เมื่อผู้ใช้แชร์ตำแหน่งเอง — ไม่ใส่พิกัด"""
    if not r or not r.get("ok"):
        return ""
    if not r["hazards"]:
        if r["state"] == "clear":
            return "[ข้อมูลจริงตรงจุดที่ผู้ใช้อยู่ (ช่อง ~11 กม.): ไม่พบภัยจากทุกแหล่งที่ตรวจ — ห้ามเพิ่มภัยที่ไม่มีข้อมูล]"
        return "[ข้อมูลตรงจุดที่ผู้ใช้อยู่ไม่ครบ (" + ", ".join(r["missing"]) + " ดึงไม่ได้) — ห้ามบอกว่าปลอดภัย]"
    parts = []
    for h in r["hazards"][:4]:
        s = f"{_TH.get(h['hazard'], h['hazard'])} ระดับ{_LV_TH[h['level']]}"
        if h.get("value") is not None:
            s += f" ({h['value']} {h.get('unit', '')})".rstrip()
        if h.get("km") is not None:
            s += f" ห่าง {h['km']:,} กม."
        parts.append(s)
    return "[ข้อมูลจริงตรงจุดที่ผู้ใช้อยู่ (ช่อง ~11 กม.): " + " · ".join(parts) + " — ใช้ข้อมูลนี้เท่านั้น ห้ามเพิ่มตัวเลขอื่น]"


# ─── แชท: คำถามที่ข้อมูลตรงจุดช่วยได้ ─────────────────────────────────────────────
# ใช้ตัดสินว่าแชทควรใช้ตำแหน่งที่ผู้ใช้แชร์ไว้ไหม — ถามเรื่องอื่น (งาน ความรัก หนี้) ไม่ดึงข้อมูลอากาศให้เปลือง
import re as _re

LOCAL_ASK = _re.compile(
    r"(?:ฝุ่น|pm\s?2\.?5|ค่าอากาศ|คุณภาพอากาศ|หมอกควัน|ร้อนจัด|ร้อนมาก|อากาศร้อน|ฮีตสโตรก|ลมแดด|ฝนตกหนัก|ฝนจะตก|ฝนตกไหม|พายุ|ลมแรง|ฟ้าผ่า|ฟ้าคะนอง"
    r"|น้ำท่วม|น้ำป่า|แผ่นดินไหว|สึนามิ|ไฟป่า|ภูเขาไฟ|ภัยพิบัติ|สภาพอากาศ|พยากรณ์อากาศ)"
    r"|(?:แถวนี้|ที่นี่|ตรงนี้|บ้านฉัน|บ้านเรา)\S{0,12}(?:ปลอดภัย|อันตราย|เสี่ยง|มีภัย)"
    r"|(?:ออกไป(?:ข้างนอก|วิ่ง|เที่ยว)|ออกจากบ้าน|เดินทาง|ขับรถไป|ไปเที่ยว)\S{0,20}(?:ได้ไหม|ดีไหม|ปลอดภัยไหม|ไหวไหม|เสี่ยงไหม)"
    r"|\b(?:air quality|aqi|haze|smog|heat ?wave|heatstroke|thunderstorm|lightning|storm|typhoon|cyclone|flood\w*|earthquake|tsunami|wildfire|volcan\w*"
    r"|weather|forecast|heavy rain)\b"
    r"|\b(?:safe|ok|okay)\b.{0,25}\b(?:outside|out today|go out|to travel|to drive|around here)\b"
    r"|(?:空気|大気|PM2\.5|猛暑|熱中症|大雨|台風|地震|津波|洪水|山火事|天気)"
    r"|(?:空气|雾霾|高温|中暑|暴雨|台风|地震|海啸|洪水|山火|天气)"
    r"|(?:미세먼지|폭염|열사병|폭우|태풍|지진|쓰나미|홍수|산불|날씨)"
    r"|\b(?:calor|ola de calor|tormenta|tifón|inundaci\w+|sismo|terremoto|incendio forestal|clima|tiempo hoy|calidad del aire)\b"
    r"|(?:bụi mịn|nắng nóng|mưa lớn|bão|lũ|động đất|sóng thần|cháy rừng|thời tiết)", _re.I)


def wants_local(text: str) -> bool:
    return bool(LOCAL_ASK.search(str(text or "")[:2000]))


def chat_card(r: dict) -> dict | None:
    """ผลย่อให้การ์ดใต้คำตอบในแชท — ไม่มีพิกัด ไม่มีคำแนะนำยาว (มีที่หน้า /nearby)"""
    if not r or not r.get("ok"):
        return None
    return {"state": r["state"], "level": r["level"], "missing": r["missing"],
            "hazards": [{k: h[k] for k in ("hazard", "level", "value", "unit", "km") if h.get(k) is not None} for h in r["hazards"][:4]]}
