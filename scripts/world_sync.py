"""
scripts/world_sync.py — ตัวดึงข้อมูลโลกรายวัน (ขั้น 1: เอลนีโญ + ราคาอาหารโลก) ให้ระบบรู้เรื่องโลกเองโดยไม่ต้องมีคนป้อน

รันบน GitHub Actions วันละครั้ง (.github/workflows/world-sync.yml) ไม่รันบน Render
เพราะ Render แพ็กเกจฟรีหลับเมื่อไม่มีคนเข้า และไม่มีดิสก์ถาวร

แหล่ง (ไม่ต้องใช้ key ทั้งหมด):
  · สถานะเอลนีโญ/ลานีญา — NOAA CPC ENSO Diagnostic Discussion (ออกเดือนละครั้ง)
  · ค่า ONI ล่าสุด (อุณหภูมิผิวน้ำแปซิฟิกช่วงกลางต่างจากปกติ เฉลี่ย 3 เดือน) — NOAA CPC
  · ดัชนีราคาอาหารโลก — FAO Food Price Index (ออกเดือนละครั้ง ไฟล์ CSV)

ตรวจก่อนเขียน: แหล่งไหนดึงไม่ได้หรือค่าเพี้ยน เก็บค่าเดิมจาก --prev ไว้ ไม่เขียนทับ
เก็บแค่ตัวเลข สถานะจากรายการที่รู้จัก และลิงก์ต้นทาง ไม่คัดลอกข้อความจากหน้าเว็บของคนอื่น

รัน:
  python scripts/world_sync.py --prev snap/world/latest.json --out snap/world/latest.json --daily-dir snap/world/daily

ออก 0 = เขียนไฟล์แล้ว (แม้บางแหล่งล้ม ก็ใช้ค่าเดิมแทน) · 1 = ทุกแหล่งล้มและไม่มีค่าเดิมเลย (ไม่เขียนไฟล์)
"""
from __future__ import annotations

import argparse
import csv
import html
import io
import json
import math
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

SCHEMA = 1
BKK = timezone(timedelta(hours=7))
UA = "KING-DIADEM-world-sync/1.0 (+https://king-diadem.onrender.com)"
TIMEOUT = 30

ENSO_URL = "https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml"
ONI_URL = "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt"
FAO_PAGE = "https://www.fao.org/worldfoodsituation/FoodPricesIndex"
FAO_HOST = "www.fao.org"

# สถานะที่ NOAA ใช้จริง → รหัสของเรา · ข้อความอื่นจากหน้าเว็บไม่ถูกเก็บ
ENSO_STATUSES = ("el_nino_advisory", "el_nino_watch", "final_el_nino_advisory",
                 "la_nina_advisory", "la_nina_watch", "final_la_nina_advisory", "not_active")
SEASONS = ("DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ")
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December")
FFPI_COLS = ("food", "meat", "dairy", "cereals", "oils", "sugar")


def http_get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:          # noqa: S310 (ปลายทางคงที่ https เท่านั้น)
        raw = r.read(5_000_000)
    return raw.decode("utf-8", errors="replace")


def _plain(page: str) -> str:
    """HTML → ข้อความเรียบ (ช่องว่างเดียว)"""
    t = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", page)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t).strip()


# ── เอลนีโญ ────────────────────────────────────────────────────────────────

def parse_enso_status(page: str) -> dict:
    """หน้า ENSO Diagnostic Discussion → {"status", "issued"} · หาไม่เจอ → ValueError"""
    t = _plain(page)
    m = re.search(r"ENSO Alert System Status:\s*(Final\s+)?(El\s+Ni[ñn]o|La\s+Ni[ñn]a)\s+(Advisory|Watch)", t, re.I)
    if m:
        kind = "el_nino" if m.group(2).lower().startswith("el") else "la_nina"
        level = m.group(3).lower()
        if m.group(1):
            if level != "advisory":
                raise ValueError("enso: unknown final status")
            status = f"final_{kind}_advisory"
        else:
            status = f"{kind}_{level}"
    elif re.search(r"ENSO Alert System Status:\s*Not\s+Active", t, re.I):
        status = "not_active"
    else:
        raise ValueError("enso: status not found")
    issued = None
    d = re.search(r"\b(\d{1,2})\s+(" + "|".join(MONTHS) + r")\s+(20\d\d)\b", t)
    if d:
        issued = datetime(int(d.group(3)), MONTHS.index(d.group(2)) + 1, int(d.group(1))).date().isoformat()
    return {"status": status, "issued": issued}


def parse_oni(text: str) -> dict:
    """oni.ascii.txt → ค่าฤดูล่าสุด {"season", "year", "anom"} · เพี้ยน → ValueError"""
    last = None
    for line in text.splitlines():
        p = line.split()
        if len(p) != 4 or p[0] not in SEASONS:
            continue
        try:
            year, anom = int(p[1]), float(p[3])
        except ValueError:
            continue
        if 1950 <= year <= 2100 and math.isfinite(anom) and -5 <= anom <= 5:
            last = {"season": p[0], "year": year, "anom": round(anom, 2)}
    if not last:
        raise ValueError("oni: no rows")
    return last


def fetch_enso(get=http_get) -> dict:
    s = parse_enso_status(get(ENSO_URL))
    try:
        oni = parse_oni(get(ONI_URL))
    except Exception as e:                       # ONI ล้ม ยังใช้สถานะได้
        print(f"⚠ oni: {type(e).__name__}", file=sys.stderr)
        oni = None
    return {**s, "oni": oni, "source": ENSO_URL}


# ── ราคาอาหารโลก (FAO) ────────────────────────────────────────────────────

def find_fao_csv(page: str) -> str:
    """หน้า FAO → ลิงก์ไฟล์ CSV ดัชนีรายเดือน (ชื่อไฟล์คงที่ แต่เลขรุ่นท้าย URL เปลี่ยนทุกเดือน)
    รับเฉพาะลิงก์บน www.fao.org แบบ https"""
    for href in re.findall(r"""href\s*=\s*["']([^"']+)["']""", page, re.I):
        href = html.unescape(href)
        if "food_price_indices_data.csv" not in href:
            continue
        url = urllib.parse.urljoin(FAO_PAGE, href)
        u = urllib.parse.urlsplit(url)
        if u.scheme == "https" and u.hostname == FAO_HOST:
            return url
    raise ValueError("fao: csv link not found")


def _idx(v: str) -> float | None:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return round(x, 1) if math.isfinite(x) and 10 <= x <= 500 else None


def parse_ffpi(text: str) -> dict:
    """CSV ดัชนีราคาอาหาร FAO → เดือนล่าสุด เทียบเดือนก่อนและปีก่อน · เพี้ยน → ValueError"""
    rows = {}
    for r in csv.reader(io.StringIO(text)):
        if len(r) < 7 or not re.fullmatch(r"(19|20)\d\d-(0[1-9]|1[0-2])", r[0].strip()):
            continue
        vals = [_idx(v) for v in r[1:7]]
        if vals[0] is None:
            continue
        rows[r[0].strip()] = dict(zip(FFPI_COLS, vals))
    if len(rows) < 13:
        raise ValueError("fao: too few rows")
    months = sorted(rows)
    month, prev = months[-1], months[-2]
    y, m = map(int, month.split("-"))
    year_ago = f"{y - 1}-{m:02d}"
    return {"month": month, **rows[month],
            "prev_month": prev, "prev_food": rows[prev]["food"],
            "year_ago_month": year_ago if year_ago in rows else None,
            "year_ago_food": rows[year_ago]["food"] if year_ago in rows else None}


def fetch_ffpi(get=http_get) -> dict:
    url = find_fao_csv(get(FAO_PAGE))
    return {**parse_ffpi(get(url)), "source": FAO_PAGE}


# ── รวม + เก็บค่าเดิมเมื่อแหล่งล้ม ─────────────────────────────────────────

SOURCES = (("enso", fetch_enso), ("ffpi", fetch_ffpi))


def build(prev: dict | None, get=http_get, now: datetime | None = None) -> dict:
    now = now or datetime.now(BKK)
    stamp = now.isoformat(timespec="seconds")
    prev = prev if isinstance(prev, dict) and prev.get("schema_version") == SCHEMA else {}
    out = {"schema_version": SCHEMA, "generated_at": stamp, "errors": []}
    for name, fetch in SOURCES:
        try:
            out[name] = {**fetch(get), "fetched_at": stamp}
        except Exception as e:
            print(f"⚠ {name}: {type(e).__name__}", file=sys.stderr)
            out["errors"].append(name)
            out[name] = prev.get(name) if isinstance(prev.get(name), dict) else None
    return out


def _load(path: str | None):
    if not path or not os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def _write(path: str, d: dict) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(tmp, path)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--prev", help="ไฟล์ latest.json รอบก่อน (ใช้แทนเมื่อแหล่งล้ม)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--daily-dir", help="เก็บสำเนารายวัน YYYY-MM-DD.json")
    a = ap.parse_args(argv)
    d = build(_load(a.prev))
    if all(d.get(name) is None for name, _ in SOURCES):
        print("✗ ไม่มีข้อมูลเลย ไม่เขียนไฟล์", file=sys.stderr)
        return 1
    _write(a.out, d)
    if a.daily_dir:
        _write(os.path.join(a.daily_dir, d["generated_at"][:10] + ".json"), d)
    print(json.dumps({"errors": d["errors"], "enso": (d.get("enso") or {}).get("status"),
                      "ffpi_month": (d.get("ffpi") or {}).get("month")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
