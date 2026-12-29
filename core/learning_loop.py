"""
core/learning_loop.py — วงจรเรียนรู้ของระบบ: รู้ว่าตัวเองยังช่วยเรื่องไหนไม่ได้ เสนอทางแก้ และสรุปให้ผู้สร้างทุกสัปดาห์

เจ้าของโปรเจกต์ 29 ธ.ค. 2569: อยากให้ระบบ "เรียนรู้เองเหมือนมีเจตจำนงที่เรียนรู้เพื่อช่วยเหลือให้มนุษย์มีทางเลือก
ไม่ว่าปัญหาจะระดับไหนก็ตาม" โดยไม่ต้องคอยอัปข้อมูลซ้ำๆ

ระบบไม่มีเจตจำนงจริง สิ่งที่ทำให้ดูเหมือนมีคือวงจรที่หมุนเองครบรอบ:
  1. ดึงข้อมูลเองทุกวัน — scripts/world_sync.py (มีแล้ว)
  2. ทายแล้วตรวจตัวเอง — สมุดคำทายใน scripts/world_sync.update_ledger → คะแนนใน core/world_watch._forecasts
  3. จดเรื่องที่ตอบไม่ได้ — ที่นี่ (record_gap) · เก็บแค่ "หัวข้อจากรายการตายตัว + จำนวนต่อวัน"
     ไม่เก็บข้อความ ไม่มี IP อีเมล หรือบัญชี (ตรงกับหน้า /privacy ข้อ "ตัวเลขสถิติ")
  4. ทุกคำตอบมีทางเลือก — กติกาใน LYLA_SYSTEM (core/llm_gemini.py)
  5. เสนอแหล่งข้อมูลใหม่ — SOURCES ด้านล่าง: ระบบจัดลำดับว่าควรเพิ่มอะไรก่อนตามจำนวนคนที่ติด
     แต่ไม่เพิ่มแหล่งเอง: แหล่งที่ระบบหาเองเปิดทางให้คนไม่หวังดีป้อนข้อมูลปลอม ผู้สร้างเป็นคนอนุมัติ
  6. สรุปรายสัปดาห์ — weekly() · GET /api/admin/learning (เฉพาะผู้ดูแล)
"""
from __future__ import annotations

import json
import os
import threading
from datetime import date, datetime, timedelta, timezone

BKK = timezone(timedelta(hours=7))
FILE = "learning_gaps.json"
KEEP_DAYS = 90
MAX_PER_DAY = 100_000        # กันตัวเลขพองจากการยิงซ้ำ

# หัวข้อที่ระบบยังช่วยได้ไม่เต็ม — รายการตายตัว ไม่มีช่องให้ข้อความของผู้ใช้หลุดเข้ามา
GAPS = {
    "world_data_down": "ข้อมูลเอลนีโญ/ราคาอาหารโลกดึงไม่ได้ตอนมีคนถาม",
    "world_data_old": "ข้อมูลโลกเก่ากว่า 3 วัน (ตัวดึงรายวันหยุด)",
    "food_prices_missing": "ราคาอาหารในไทยยังไม่มี",
    "food_prices_old": "ราคาอาหารในไทยเก่าเกิน 10 วัน",
    "outbreak_data_down": "ข่าวโรคระบาดจาก WHO ดึงไม่ได้",
    "dam_water": "ถามเรื่องน้ำในเขื่อน ระบบยังไม่มีข้อมูลนี้",
    "pm25_forecast": "ถามพยากรณ์ฝุ่น PM2.5 ล่วงหน้า ระบบยังทายเองไม่ได้",
    "rain_forecast": "ถามฝนล่วงหน้าหลายเดือนในพื้นที่ ระบบยังไม่มีพยากรณ์รายพื้นที่",
}

# ทางเลือกที่ระบบเสนอให้ผู้สร้างอนุมัติ — คนเขียน ตรวจแล้ว · ระบบแค่จัดลำดับตามจำนวนคนที่ติด
SOURCES = {
    "food_prices_missing": {
        "source": "กรมการค้าภายใน (dataapi.moc.go.th)",
        "need": "เครื่องในไทยรัน scripts/sync_moc_prices.py วันละ 2 รอบ + ตั้ง FOOD_SYNC_TOKEN บน Render",
        "why": "กรมฯ ไม่ตอบเครื่องนอกไทย (Render และ GitHub Actions อยู่นอกไทย)"},
    "food_prices_old": {
        "source": "กรมการค้าภายใน (dataapi.moc.go.th)",
        "need": "เช็กว่าเครื่องในไทยที่ส่งราคายังเปิดและตั้งเวลาอยู่",
        "why": "ราคาล่าสุดเก่าเกิน 10 วัน"},
    "dam_water": {
        "source": "กรมชลประทาน (swoc-api-service.rid.go.th/api/ml/dam-data · 35 เขื่อนใหญ่ รายวัน)",
        "need": "เครื่องในไทยดึงแล้วส่งมาแบบเดียวกับราคาอาหาร",
        "why": "ลองจาก GitHub Actions 29 ธ.ค. 2569 แล้วไม่ตอบเครื่องนอกไทย"},
    "pm25_forecast": {
        "source": "OpenAQ + NASA FIRMS + Copernicus CAMS (ตามแผนระบบติดตามโลก ขั้น 3)",
        "need": "ผู้สร้างสมัครบัญชีฟรี 3 บัญชี แล้วใส่ key บน Render",
        "why": "ทายฝุ่นล่วงหน้าต้องมีค่าวัดจริงและแผนที่ไฟ"},
    "rain_forecast": {
        "source": "กรมอุตุนิยมวิทยา (คาดหมายรายเดือน/ฤดู) หรือ Copernicus C3S seasonal",
        "need": "หาช่องทางข้อมูลที่เปิดให้เครื่องนอกไทย แล้วให้ผู้สร้างอนุมัติ",
        "why": "ตอนนี้ระบบบอกได้แค่ภาพรวมจากเอลนีโญกับ IOD"},
    "world_data_old": {
        "source": "GitHub Actions world-sync.yml",
        "need": "เปิดหน้า Actions ดูว่ารอบรายวันล้มเพราะอะไร",
        "why": "ไฟล์ข้อมูลโลกไม่ได้อัปเดตเกิน 3 วัน"},
}

_lock = threading.Lock()


def _path() -> str:
    from core.paths import data_path
    return data_path(FILE)


def _today() -> str:
    return datetime.now(BKK).date().isoformat()


def _load() -> dict:
    try:
        with open(_path(), encoding="utf-8") as f:
            d = json.load(f)
    except Exception:
        return {}
    out = {}
    if isinstance(d, dict):
        for day, row in d.items():
            if not isinstance(row, dict):
                continue
            try:
                date.fromisoformat(day)
            except (TypeError, ValueError):
                continue
            out[day] = {k: int(v) for k, v in row.items()
                        if k in GAPS and isinstance(v, int) and not isinstance(v, bool) and 0 < v <= MAX_PER_DAY}
    return out


def _save(d: dict) -> None:
    path = _path()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, sort_keys=True)
    os.replace(tmp, path)


def record_gap(topic: str, today: str | None = None) -> bool:
    """นับ +1 ให้หัวข้อที่ระบบยังช่วยไม่ได้ · รับเฉพาะหัวข้อใน GAPS · ไม่โยน error"""
    if topic not in GAPS:
        return False
    today = today or _today()
    try:
        with _lock:
            d = _load()
            row = d.setdefault(today, {})
            row[topic] = min(MAX_PER_DAY, row.get(topic, 0) + 1)
            cut = (date.fromisoformat(today) - timedelta(days=KEEP_DAYS)).isoformat()
            d = {k: v for k, v in d.items() if k > cut}
            _save(d)
        return True
    except Exception as e:
        print(f"⚠ learning_loop: {type(e).__name__}")
        return False


def gap_counts(days: int = 7, today: str | None = None) -> dict:
    today = today or _today()
    cut = (date.fromisoformat(today) - timedelta(days=days)).isoformat()
    with _lock:
        d = _load()
    tot = {}
    for day, row in d.items():
        if cut < day <= today:
            for k, v in row.items():
                tot[k] = tot.get(k, 0) + v
    return dict(sorted(tot.items(), key=lambda kv: -kv[1]))


# คำถามที่รู้แน่ว่าระบบยังไม่มีข้อมูลตอบ — ใช้แค่ตัดสินหัวข้อ ไม่เก็บข้อความ
import re  # noqa: E402

_DAM = re.compile(r"น้ำในเขื่อน|เขื่อน\S{0,12}(?:เหลือ|น้ำ|เต็ม|แห้ง|ปล่อยน้ำ|กี่เปอร์|%)|ระดับน้ำ\S{0,6}เขื่อน"
                  r"|\b(?:dam|reservoir)s?\s+(?:level|water|storage)", re.I)
_PM_FC = re.compile(r"(?:ฝุ่น|pm\s?2\.?5).{0,20}(?:พรุ่งนี้|สัปดาห์หน้า|อาทิตย์หน้า|เดือนหน้า|จะ(?:หนัก|มา|ขึ้น|ลด)|ล่วงหน้า)"
                    r"|(?:พรุ่งนี้|สัปดาห์หน้า|อาทิตย์หน้า).{0,12}(?:ฝุ่น|pm\s?2\.?5)", re.I)
_RAIN_FC = re.compile(r"(?:ฝน|หน้าฝน).{0,15}(?:เดือนหน้า|ปีหน้า|จะมา(?:เมื่อไหร่|ตอนไหน)|มาช้า|มาเร็ว|จะตกไหม\S{0,6}เดือน)", re.I)


def gap_of_question(text: str) -> str | None:
    t = str(text or "")[:2000]
    if _DAM.search(t):
        return "dam_water"
    if _PM_FC.search(t):
        return "pm25_forecast"
    if _RAIN_FC.search(t):
        return "rain_forecast"
    return None


def gap_note(topic: str) -> str:
    """บอก LYLA ตรงๆ ว่าระบบยังไม่มีข้อมูลนี้ — ให้บอกผู้ใช้ตามจริงและเสนอทางที่เขาทำเองได้"""
    return (f"[ระบบยังไม่มีข้อมูล: {GAPS[topic]} | กติกา: บอกผู้ใช้ตรงๆ ว่าระบบยังไม่มีตัวเลขเรื่องนี้ ห้ามเดาตัวเลข "
            "เสนอทางที่เขาเช็กเองได้ 2–3 ทาง เช่น เว็บหรือแอปของหน่วยงานรัฐที่ดูแลเรื่องนั้น]")


def proposals(counts: dict) -> list:
    """ทางเลือกให้ผู้สร้างอนุมัติ เรียงตามจำนวนคนที่ติด · มีแต่ข้อความที่ทีมเขียนไว้"""
    out = []
    for k, n in counts.items():
        if k in SOURCES:
            out.append({"topic": k, "label": GAPS[k], "count": n, **SOURCES[k], "status": "waiting_for_owner"})
    return out


def weekly(world: dict | None = None, today: str | None = None) -> dict:
    """สรุปรายสัปดาห์: ระบบทายแม่นแค่ไหน · คนติดเรื่องอะไร · ควรเพิ่มแหล่งไหนก่อน"""
    counts = gap_counts(7, today)
    fc = (world or {}).get("forecasts") if isinstance(world, dict) else None
    return {"week_ending": today or _today(), "forecasts": fc, "gaps": counts,
            "gap_labels": {k: GAPS[k] for k in counts}, "proposals": proposals(counts),
            "note": "ตัวเลขทั้งหมดเป็นจำนวนนับ ไม่มีข้อความของผู้ใช้ · แหล่งใหม่ต้องให้ผู้สร้างอนุมัติก่อนเสมอ"}
