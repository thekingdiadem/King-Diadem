"""งานมาถึงไหนแล้ว — ให้คนและ Google เห็นว่างานเดินมาไกลแค่ไหน โดยไม่พิมพ์ตัวเลขเอง

เจ้าของโปรเจกต์อยากให้ Google รู้ว่าทำมาถึง PR เท่าไร และเรื่องประตูที่ผิดทีละบานเกี่ยวกับโปรเจกต์ยังไง
ตัวเลขมาจาก static/progress.json (scripts/build_progress.py) และมีวันที่กำกับเสมอ หน้าเว็บจึงไม่โกหกแม้ลืมรันใหม่
"""
import datetime
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROOF = (ROOT / "static" / "proof.html").read_text(encoding="utf-8")
INDEX = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
PROG = json.loads((ROOT / "static" / "progress.json").read_text(encoding="utf-8"))
BASE = "https://king-diadem.onrender.com"


def _ld(h):
    return json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S).group(1))


def test_progress_file_has_dated_whole_numbers():
    days = [datetime.date.fromisoformat(PROG[k]) for k in ("started", "first_pr", "as_of")]
    assert days == sorted(days), "วันเริ่ม → PR แรก → วันที่นับ ต้องเรียงตามเวลา"
    for k in ("commits", "merged_prs"):
        assert isinstance(PROG[k], int) and PROG[k] > 0, k
    assert PROG["commits"] >= PROG["merged_prs"]


def test_proof_page_loads_progress_and_does_not_type_the_numbers():
    assert "/static/progress.json" in PROOF and 'id="journey"' in PROOF
    body = PROOF[PROOF.index("<body>"):]
    for n in (PROG["commits"], PROG["merged_prs"], f'{PROG["commits"]:,}', f'{PROG["merged_prs"]:,}'):
        assert not re.search(rf"(?<![\d,]){re.escape(str(n))}(?![\d,])", body), f"พิมพ์ตัวเลข {n} ลงในหน้า"
    assert "Choice(t) ≥ 1" in body and "ตัวเลข ณ " in body       # มีวันที่กำกับตัวเลขเสมอ


def test_home_tells_search_engines_what_it_does_and_where_the_proof_is():
    from core.site_pages import SITEMAP_PAGES
    app = next(n for n in _ld(INDEX)["@graph"] if n["@type"] == "WebApplication")
    assert "Choice(t) ≥ 1" in app["slogan"] and len(app["featureList"]) >= 4 and app["isAccessibleForFree"] is True
    paths = [p for p, _, _ in SITEMAP_PAGES]
    for page in app["subjectOf"]:
        assert page["url"].startswith(BASE) and page["url"][len(BASE):] in paths, page["url"]


def test_proof_structured_data_points_at_the_app_and_its_sections():
    d = _ld(PROOF)
    assert d["about"] == {"@id": f"{BASE}/#app"}
    for part in d["hasPart"]:
        anchor = part["@id"].split("#", 1)[1]
        assert f'id="{anchor}"' in PROOF, anchor
