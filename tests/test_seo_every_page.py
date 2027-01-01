"""ทุกหน้าที่อยากให้คนค้นเจอ ต้องมีป้ายครบชุดเดียวกัน — เวลาแชร์ลิงก์ในไลน์/เฟซบุ๊กจะได้ขึ้นหัวข้อ คำอธิบาย และภาพ
และ Google รู้ว่าหน้านี้คือหน้าไหน (canonical + JSON-LD) · เดิมบางหน้ามีแค่ title บางหน้าไม่มี og:url
"""
import json
import re
from pathlib import Path

import pytest

STATIC = Path(__file__).resolve().parent.parent / "static"
BASE = "https://king-diadem.onrender.com"

PUBLIC = ["architecture", "ask", "black_saturn", "care", "circuit", "equations", "food", "give", "guide", "index", "kidney",
          "king_diadem_universe", "learn", "letter", "nearby", "planets", "power", "privacy", "proof", "refund", "safe", "sky", "support", "terms"]
LOCALE = {"th": "th_TH", "en": "en_US"}
# ราคาอาหารยังไม่มีราคา เจ้าของโปรเจกต์ให้ซ่อนไว้ก่อน (18 ธ.ค. 2569) · ป้ายแชร์ยังต้องครบ แต่ไม่อยู่ใน sitemap
HIDDEN = {"food"}


def _tags(h):
    head = h[:h.index("</head>")]
    def meta(attr, key):
        m = re.search(rf'<meta {attr}="{re.escape(key)}" content="([^"]*)"', head)
        return m.group(1) if m else None
    can = re.search(r'<link rel="canonical" href="([^"]+)"', head)
    return head, meta, (can.group(1) if can else None)


@pytest.mark.parametrize("name", PUBLIC)
def test_public_page_has_full_share_and_search_tags(name):
    h = (STATIC / f"{name}.html").read_text(encoding="utf-8")
    head, meta, can = _tags(h)
    lang = re.search(r'<html[^>]*lang="([a-z]+)"', h).group(1)
    assert can and can.startswith(BASE), f"{name}: ไม่มี canonical"
    assert meta("name", "description"), f"{name}: ไม่มี description"
    for k in ("og:title", "og:description", "og:url", "og:image", "og:type", "og:site_name", "og:locale"):
        assert meta("property", k), f"{name}: ไม่มี {k}"
    assert meta("property", "og:url") == can, f"{name}: og:url ต้องตรงกับ canonical"
    assert meta("property", "og:locale") == LOCALE[lang], f"{name}: og:locale ไม่ตรงกับภาษาของหน้า"
    assert meta("name", "twitter:card") == "summary_large_image", f"{name}: ไม่มี twitter:card"
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', head, re.S)
    assert blocks, f"{name}: ไม่มี JSON-LD"
    for b in blocks:
        json.loads(b)                                  # ต้องเป็น JSON ที่อ่านได้จริง ไม่งั้น Google ทิ้งทั้งก้อน


@pytest.mark.parametrize("name", PUBLIC)
def test_every_public_page_is_in_the_sitemap(name):
    from core.site_pages import SITEMAP_PAGES
    _, _, can = _tags((STATIC / f"{name}.html").read_text(encoding="utf-8"))
    path = can[len(BASE):] or "/"
    if name in HIDDEN:                                 # ซ่อนไว้ชั่วคราว ไม่ให้ค้นเจอหน้าว่าง
        assert path not in [p for p, _, _ in SITEMAP_PAGES], f"{name}: ยังซ่อนอยู่ ไม่ควรอยู่ใน sitemap"
        return
    assert path in [p for p, _, _ in SITEMAP_PAGES], f"{name}: {path} ไม่อยู่ใน sitemap"


@pytest.mark.parametrize("lang", ["th", "en"])
def test_survival_guide_has_share_tags_in_its_language(lang):
    from core.survival_page import render
    h = render(lang)
    head, meta, can = _tags(h)
    assert meta("property", "og:url") == can and meta("property", "og:locale") == LOCALE[lang]
    assert meta("property", "og:title") and meta("property", "og:description") and meta("name", "twitter:card")


def test_pregnancy_guide_has_share_tags():
    from core.pregnancy_page import render
    head, meta, can = _tags(render())
    assert meta("property", "og:url") == can == f"{BASE}/pregnancy"
    assert meta("property", "og:title") and meta("property", "og:description") and meta("name", "twitter:card")
