"""
scripts/world_sync.py — ตัวดึงข้อมูลโลกรายวัน (เอลนีโญ + ราคาอาหารโลก + ข่าวโรคระบาดจาก WHO) ให้ระบบรู้เรื่องโลกเองโดยไม่ต้องมีคนป้อน

รันบน GitHub Actions วันละครั้ง (.github/workflows/world-sync.yml) ไม่รันบน Render
เพราะ Render แพ็กเกจฟรีหลับเมื่อไม่มีคนเข้า และไม่มีดิสก์ถาวร

แหล่ง (ไม่ต้องใช้ key ทั้งหมด):
  · สถานะเอลนีโญ/ลานีญา — NOAA CPC ENSO Diagnostic Discussion (ออกเดือนละครั้ง)
  · ค่า ONI ล่าสุด (อุณหภูมิผิวน้ำแปซิฟิกช่วงกลางต่างจากปกติ เฉลี่ย 3 เดือน) — NOAA CPC
  · ค่า RONI (ดัชนีหลักของ NOAA ตั้งแต่ 1 ก.พ. 2569: เทียบกับทะเลเขตร้อนทั้งโลก ตัดผลโลกร้อนออก)
    พร้อมแนวโน้ม 12 ฤดูล่าสุด และอันดับความแรงเทียบทุกครั้งตั้งแต่ปี 1950 — คำนวณเองจากตาราง
  · คาดการณ์ของ NOAA (ความแรง · ถึงเมื่อไหร่ · โอกาส · หลังจากนั้น · วันประกาศครั้งหน้า) เก็บเป็นรหัสและตัวเลข
  · ดัชนีราคาอาหารโลก — FAO Food Price Index (ออกเดือนละครั้ง ไฟล์ CSV)
  · ค่ามหาสมุทรอินเดีย IOD (Dipole Mode Index รายเดือน) — NOAA CPC ตัวกำหนดฝนไทยคู่กับเอลนีโญ
  · ข่าวโรคระบาด — WHO Disease Outbreak News (API สาธารณะ ออกเมื่อมีเหตุ) เก็บแค่หัวข้อ วันที่ รหัส และลิงก์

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
RONI_URL = "https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt"
IOD_URL = ("https://www.cpc.ncep.noaa.gov/products/international/ocean_monitoring/indian/IODMI/"
           "mnth.ersstv6.clim19912020.dmi_current.txt")
FAO_PAGE = "https://www.fao.org/worldfoodsituation/FoodPricesIndex"
FAO_HOST = "www.fao.org"

# สถานะที่ NOAA ใช้จริง → รหัสของเรา · ข้อความอื่นจากหน้าเว็บไม่ถูกเก็บ
ENSO_STATUSES = ("el_nino_advisory", "el_nino_watch", "final_el_nino_advisory",
                 "la_nina_advisory", "la_nina_watch", "final_la_nina_advisory", "not_active")
SEASONS = ("DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ")
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December")
FFPI_COLS = ("food", "meat", "dairy", "cereals", "oils", "sugar")

# ข่าวโรคระบาด WHO — เรียงใหม่สุดก่อนที่ต้นทาง แล้วเรียงซ้ำที่นี่อีกรอบ (เผื่อต้นทางเปลี่ยน)
WHO_API = ("https://www.who.int/api/news/diseaseoutbreaknews"
           "?$orderby=PublicationDate%20desc&$top=30&$select=Title,PublicationDate,DonId,UrlName")
WHO_ITEM = "https://www.who.int/emergencies/disease-outbreak-news/item/"
WHO_PAGE = "https://www.who.int/emergencies/disease-outbreak-news"
OUTBREAK_KEEP = 10          # เก็บกี่เรื่อง
OUTBREAK_DAYS = 120         # เก่ากว่านี้ไม่เก็บ (ข่าวเก่าไม่ใช่ "ตอนนี้")
_SLUG = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,119}")
_DON = re.compile(r"20\d\d-DON\d{1,5}")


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


SERIES_KEEP = 12            # แนวโน้ม: เก็บกี่ฤดูล่าสุด (1 ปี)
EVENT_MIN = 0.5             # เกณฑ์ NOAA: ห่างจากปกติ ≥ 0.5 ติดกัน ≥ 5 ฤดู = นับเป็น 1 ครั้ง
EVENT_RUN = 5
STRENGTHS = ("weak", "moderate", "strong", "very_strong")
_STR = r"(weak|moderate|strong|very[\s-]strong)"


def parse_index_rows(text: str) -> list[dict]:
    """ตารางดัชนีรายฤดูของ CPC (ONI: SEAS YR TOTAL ANOM · RONI: SEAS YR ANOM) → ทุกแถว เรียงตามเวลา
    คอลัมน์สุดท้ายคือค่าห่างจากปกติ · แถวที่เพี้ยนหรือยังว่างถูกข้าม"""
    rows = []
    for line in text.splitlines():
        p = line.split()
        if len(p) not in (3, 4) or p[0] not in SEASONS:
            continue
        try:
            year, anom = int(p[1]), float(p[-1])
        except ValueError:
            continue
        if 1950 <= year <= 2100 and math.isfinite(anom) and -5 <= anom <= 5:
            rows.append({"season": p[0], "year": year, "anom": round(anom, 2)})
    return rows


def _events(rows: list[dict], sign: int) -> list[dict]:
    """ครั้งของเอลนีโญ (sign=1) หรือลานีญา (sign=-1) ตามเกณฑ์ NOAA → ค่าสูงสุดของแต่ละครั้ง"""
    out, run = [], []
    for r in rows + [None]:
        if r is not None and r["anom"] * sign >= EVENT_MIN:
            run.append(r)
            continue
        if len(run) >= EVENT_RUN or (r is None and len(run) >= 3):   # ครั้งที่ยังไม่จบ: นับเมื่อเกิน 3 ฤดูแล้ว
            peak = max(run, key=lambda x: x["anom"] * sign)
            out.append({**peak, "ongoing": r is None})
        run = []
    return out


def parse_roni(text: str) -> dict:
    """RONI.ascii.txt → ค่าล่าสุด + แนวโน้ม 12 ฤดู + อันดับของครั้งนี้เทียบทุกครั้งตั้งแต่ 1950 · เพี้ยน → ValueError"""
    rows = parse_index_rows(text)
    if len(rows) < 24:                            # ไฟล์จริงมีตั้งแต่ 1950 · สั้นกว่า 2 ปีแปลว่าเพี้ยน
        raise ValueError("roni: too few rows")
    last = rows[-1]
    out = {**last, "series": [r["anom"] for r in rows[-SERIES_KEEP:]], "rank": None}
    sign = 1 if last["anom"] >= EVENT_MIN else -1 if last["anom"] <= -EVENT_MIN else 0
    if sign:
        ev = _events(rows, sign)
        if ev and ev[-1]["ongoing"]:
            cur = ev[-1]
            better = sum(1 for e in ev[:-1] if e["anom"] * sign > cur["anom"] * sign)
            top = sorted(ev[:-1], key=lambda e: -e["anom"] * sign)[:3]
            out["rank"] = {"kind": "el" if sign > 0 else "la", "rank": better + 1, "of": len(ev),
                           "peak": cur["anom"], "peak_season": cur["season"], "peak_year": cur["year"],
                           "since": rows[0]["year"],
                           "top": [{"anom": e["anom"], "season": e["season"], "year": e["year"]} for e in top]}
    return out


def _season_of(m1: str, year: str) -> str | None:
    """"January-March 2027" → "JFM 2027" (ชื่อฤดูของ CPC เรียงจาก DJF ที่มีเดือนกลางคือมกราคม)"""
    if m1 not in MONTHS:
        return None
    return f"{SEASONS[(MONTHS.index(m1) + 1) % 12]} {year}"


def parse_enso_outlook(page: str) -> dict | None:
    """ประโยคคาดการณ์ใน Synopsis → รหัสและตัวเลขเท่านั้น (ไม่เก็บข้อความ) · อ่านไม่ออก → None
    ตัวอย่างจริง 10 ธ.ค. 2569: "A strong-to-very strong El Niño is likely through January-March 2027
    (remaining greater than an 81% chance), before weakening through the Northern Hemisphere spring." """
    t = _plain(page)
    m = re.search(r"Synopsis:\s*(.{0,600})", t, re.I)
    syn = m.group(1) if m else ""
    out = {"strength_lo": None, "strength_hi": None, "through": None, "chance": None,
           "then": None, "then_when": None, "next_issue": None}
    s = re.search(_STR + r"(?:\s*-?\s*to\s*-?\s*" + _STR + r")?\s+(?:El\s+Ni[ñn]o|La\s+Ni[ñn]a)\s+is\s+"
                  r"(?:likely|favored|expected|anticipated)", syn, re.I)
    if s:
        def code(w):
            return re.sub(r"[\s-]+", "_", w.lower())
        out["strength_lo"] = code(s.group(1))
        out["strength_hi"] = code(s.group(2)) if s.group(2) else out["strength_lo"]
    th = re.search(r"through\s+(?:the\s+)?(" + "|".join(MONTHS) + r")\s*-\s*(?:" + "|".join(MONTHS) +
                   r")\s+(20\d\d)", syn)
    if th:
        out["through"] = _season_of(th.group(1), th.group(2))
    c = re.search(r"(\d{1,3})\s*%\s*chance", syn)
    if c and 0 < int(c.group(1)) <= 100:
        out["chance"] = int(c.group(1))
    after = re.search(r"\b(?:before|followed by|then|with a transition)\b(.{0,160})", syn, re.I)
    if after:
        a = re.split(r"(?<=[a-z0-9)])\.(?:\s|$)", after.group(1))[0]   # เฉพาะประโยคนี้ ไม่ล้นไปย่อหน้าถัดไป
        hits = [(m.start(), code) for code, pat in (("la_nina", r"La\s+Ni[ñn]a"), ("el_nino", r"El\s+Ni[ñn]o"),
                                                    ("neutral", r"ENSO-?\s*neutral"), ("weaken", r"weaken"))
                for m in [re.search(pat, a, re.I)] if m]
        out["then"] = min(hits)[1] if hits else None                    # คำที่มาก่อนคือสิ่งที่จะเกิดต่อ
        w = re.search(r"Northern Hemisphere\s+(spring|summer|autumn|fall|winter)", a, re.I)
        if w:
            out["then_when"] = {"fall": "autumn"}.get(w.group(1).lower(), w.group(1).lower())
        else:
            w = re.search(r"(" + "|".join(MONTHS) + r")\s*-\s*(?:" + "|".join(MONTHS) + r")\s+(20\d\d)", a)
            if w:
                out["then_when"] = _season_of(w.group(1), w.group(2))
    n = re.search(r"next ENSO Diagnostics? Discussion is scheduled for\s+(\d{1,2})\s+(" + "|".join(MONTHS) +
                  r")\s+(20\d\d)", t, re.I)
    if n:
        out["next_issue"] = datetime(int(n.group(3)), MONTHS.index(n.group(2)) + 1, int(n.group(1))).date().isoformat()
    if out["strength_lo"] not in STRENGTHS:
        out["strength_lo"] = out["strength_hi"] = None
    if out["strength_hi"] not in STRENGTHS:
        out["strength_hi"] = out["strength_lo"]
    return out if any(v is not None for v in out.values()) else None


def fetch_enso(get=http_get) -> dict:
    page = get(ENSO_URL)
    s = parse_enso_status(page)
    extra = {}
    for key, fn in (("oni", lambda: parse_oni(get(ONI_URL))), ("roni", lambda: parse_roni(get(RONI_URL))),
                    ("outlook", lambda: parse_enso_outlook(page))):
        try:
            extra[key] = fn()
        except Exception as e:                   # ส่วนเสริมล้ม ยังใช้สถานะได้
            print(f"⚠ {key}: {type(e).__name__}", file=sys.stderr)
            extra[key] = None
    return {**s, **extra, "source": ENSO_URL}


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


# ── ข่าวโรคระบาด (WHO Disease Outbreak News) ──────────────────────────────

def parse_outbreaks(text: str, now: datetime | None = None) -> dict:
    """JSON จาก WHO → {"items": [{"title", "date", "don_id", "url"}, ...]} ใหม่สุดก่อน · เพี้ยน → ValueError
    หัวข้อเป็นข้อความของคนอื่น: ตัด HTML และตัวควบคุม จำกัดความยาว · ฝั่งเว็บกรองคำสั่งแอบแฝงอีกชั้น"""
    now = now or datetime.now(BKK)
    d = json.loads(text)
    rows = d.get("value") if isinstance(d, dict) else None
    if not isinstance(rows, list):
        raise ValueError("who: no list")
    oldest = (now - timedelta(days=OUTBREAK_DAYS)).date()
    items, seen = [], set()
    for r in rows:
        if not isinstance(r, dict):
            continue
        title = _plain(str(r.get("Title") or ""))
        title = re.sub(r"[\x00-\x1f\x7f]", " ", title).strip()[:160]
        slug = str(r.get("UrlName") or "").strip()
        don = str(r.get("DonId") or "").strip()
        try:
            day = datetime.fromisoformat(str(r.get("PublicationDate") or "")[:19]).date()
        except ValueError:
            continue
        if not title or not _SLUG.fullmatch(slug) or day < oldest or day > now.date() + timedelta(days=1):
            continue
        if slug in seen:
            continue
        seen.add(slug)
        items.append({"title": title, "date": day.isoformat(), "don_id": don if _DON.fullmatch(don) else None,
                      "url": WHO_ITEM + slug})
    if not rows:
        raise ValueError("who: empty")
    items.sort(key=lambda x: x["date"], reverse=True)
    return {"items": items[:OUTBREAK_KEEP]}


def fetch_outbreaks(get=http_get) -> dict:
    return {**parse_outbreaks(get(WHO_API)), "source": WHO_PAGE}


# ── รวม + เก็บค่าเดิมเมื่อแหล่งล้ม ─────────────────────────────────────────

# ── มหาสมุทรอินเดีย (IOD) ────────────────────────────────────────────────────────────

def parse_iod(text: str) -> dict:
    """ไฟล์ DMI รายเดือนของ CPC (Year Month WTIO SETIO DMI) → เดือนล่าสุด + 6 เดือนย้อนหลัง · เพี้ยน → ValueError"""
    rows = []
    for line in text.splitlines():
        p = line.split()
        if len(p) < 5:
            continue
        try:
            y, m, v = int(p[0]), int(p[1]), float(p[-1])
        except ValueError:
            continue
        if 1950 <= y <= 2100 and 1 <= m <= 12 and math.isfinite(v) and -5 <= v <= 5 and v > -90:
            rows.append((y, m, round(v, 2)))
    if len(rows) < 24:
        raise ValueError("iod: too few rows")
    y, m, v = rows[-1]
    return {"month": f"{y}-{m:02d}", "dmi": v, "series": [r[2] for r in rows[-6:]]}


def fetch_iod(get=http_get) -> dict:
    return {**parse_iod(get(IOD_URL)), "source": IOD_URL}


# น้ำในเขื่อนของกรมชลประทาน (swoc-api-service.rid.go.th) ลองแล้ว 29 ธ.ค. 2569: ไม่ตอบเครื่องนอกไทย (HTTPError จาก GitHub Actions)
# เหมือนกรมการค้าภายใน จึงไม่ใส่ไว้ที่นี่ · ต้องใช้เครื่องในไทยส่งมาแบบเดียวกับราคาอาหาร
SOURCES = (("enso", fetch_enso), ("ffpi", fetch_ffpi), ("outbreaks", fetch_outbreaks), ("iod", fetch_iod))


# ── ทายแล้วตรวจตัวเอง (สมุดคำทาย) ───────────────────────────────────────────────────
# จดคำคาดการณ์ทุกครั้งที่มีของใหม่ แล้วเทียบกับค่าจริงเมื่อฤดูนั้นมาถึง → ระบบรู้ว่าตัวเองแม่นแค่ไหนโดยไม่ต้องมีคนป้อน
#   · noaa  — คาดการณ์ความแรงของ NOAA (เช่น แรงถึงแรงมาก ถึง JFM 2027) เทียบ RONI จริงของฤดูนั้น
#   · trend — แนวโน้มที่ระบบบอกเอง (กำลังแรงขึ้น/ใกล้สูงสุด/ทรงตัว/อ่อนลง) เทียบค่าฤดูถัดไป
BANDS = {"weak": (0.5, 1.0), "moderate": (1.0, 1.5), "strong": (1.5, 2.0), "very_strong": (2.0, 9.0)}
LEDGER_KEEP = 60


def _season_rows(roni: dict) -> list[tuple[str, int, float]]:
    """series ใน roni (12 ฤดูล่าสุด) → [(season, year, anom)] ย้อนชื่อฤดูจากฤดูล่าสุด"""
    ser = roni.get("series") or []
    i, y = SEASONS.index(roni["season"]), roni["year"]
    out = []
    for v in reversed(ser):
        out.append((SEASONS[i], y, v))
        i -= 1
        if i < 0:
            i, y = 11, y - 1
    return list(reversed(out))


def _next_season(season: str, year: int) -> tuple[str, int]:
    i = SEASONS.index(season) + 1
    return (SEASONS[i % 12], year + (1 if i == 12 else 0))


def _trend_of(series: list, then: str | None) -> str | None:
    """แนวโน้มแบบเดียวกับ core/world_watch.trend (ซ้ำไว้ที่นี่เพราะตัวดึงรันบน GitHub Actions แยกจากเว็บ)"""
    if len(series) < 3:
        return None
    a, b, c = series[-3:]
    mag = 1 if c >= 0 else -1
    d1, d2 = (b - a) * mag, (c - b) * mag
    if d2 <= -0.1:
        return "falling"
    if abs(c) >= 0.5 and (then in ("weaken", "neutral", "la_nina", "el_nino") or (d2 < d1 and d2 < 0.3)):
        return "peaking"
    return "rising" if d2 >= 0.1 else "steady"


def _judge(e: dict, actual: float) -> bool:
    if e["kind"] == "noaa":
        v = actual * e["sign"]
        lo, hi = BANDS[e["lo"]][0], BANDS[e["hi"]][1]
        return lo <= v < hi
    base, v = e["base"] * e["sign"], actual * e["sign"]
    return {"rising": v > base, "peaking": v <= base + 0.15, "falling": v < base,
            "steady": abs(v - base) < 0.2}[e["said"]]


def update_ledger(prev, enso: dict | None, today: str) -> dict:
    """สมุดคำทาย: เพิ่มคำทายใหม่ ตรวจคำทายที่ถึงเวลา · คืน {"entries": [...], "resolved", "hits", "pending"}"""
    entries = [x for x in (prev or {}).get("entries", []) if isinstance(x, dict) and x.get("id")][-LEDGER_KEEP:]
    have = {x["id"] for x in entries}
    roni = (enso or {}).get("roni")
    status = (enso or {}).get("status") or ""
    sign = -1 if status.startswith("la_nina") else 1
    ol = (enso or {}).get("outlook") or {}
    if ol.get("strength_lo") in BANDS and ol.get("through") and (enso or {}).get("issued"):
        i = f"noaa-{enso['issued']}"
        if i not in have:
            entries.append({"id": i, "kind": "noaa", "made": enso["issued"], "target": ol["through"], "sign": sign,
                            "lo": ol["strength_lo"], "hi": ol.get("strength_hi") or ol["strength_lo"],
                            "result": None, "actual": None})
    if roni and roni.get("series"):
        said = _trend_of(roni["series"], ol.get("then"))
        i = f"trend-{roni['season']}-{roni['year']}"
        if said and i not in have:
            ns, ny = _next_season(roni["season"], roni["year"])
            entries.append({"id": i, "kind": "trend", "made": today, "said": said, "base": roni["anom"],
                            "sign": 1 if roni["anom"] >= 0 else -1, "target": f"{ns} {ny}",
                            "result": None, "actual": None})
        known = {f"{s} {y}": v for s, y, v in _season_rows(roni)}
        for e in entries:
            if e.get("result") is None and e.get("target") in known:
                e["actual"] = known[e["target"]]
                e["result"] = "hit" if _judge(e, e["actual"]) else "miss"
                e["checked"] = today
    done = [e for e in entries if e.get("result") in ("hit", "miss")]
    return {"entries": entries, "resolved": len(done), "hits": sum(e["result"] == "hit" for e in done),
            "pending": sum(e.get("result") is None for e in entries)}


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
    try:
        out["forecasts"] = update_ledger(prev.get("forecasts"), out.get("enso"), now.date().isoformat())
    except Exception as e:                       # สมุดพัง ไม่ทำให้ข้อมูลส่วนอื่นหาย
        print(f"⚠ forecasts: {type(e).__name__}", file=sys.stderr)
        out["forecasts"] = prev.get("forecasts") if isinstance(prev.get("forecasts"), dict) else None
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
                      "ffpi_month": (d.get("ffpi") or {}).get("month"),
                      "outbreaks": len((d.get("outbreaks") or {}).get("items") or []),
                      "iod": (d.get("iod") or {}).get("month")},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
