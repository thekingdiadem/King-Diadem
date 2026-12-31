"""หน้าไทยใน static/ ที่มีฉบับอังกฤษจริง: /architecture · /equations

หน้าไทยเป็นต้นฉบับหน้าเดียว ฉบับอังกฤษสร้างจากหน้านั้นโดยแทนข้อความตาม core/page_en/<ชื่อหน้า>.json ([[ไทย, อังกฤษ], …])
แก้ข้อความไทยแล้วลืมคำแปล tests/test_page_lang.py จะบอกว่าค้างประโยคไหน · Google นับเป็นคนละหน้าเพราะเนื้อหาแปลจริงทั้งหน้า
"""
from __future__ import annotations

import html
import json
import re
from functools import lru_cache
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
BASE = "https://king-diadem.onrender.com"

# ชื่อหน้า: (title, og:title, description, og:description)
_HEAD = {
    "architecture": ("System architecture: logic before and after the AI · KING DIADEM", "System architecture · KING DIADEM",
                     "How KING DIADEM works: a layered system whose own logic checks every message before and after the AI, with a live map of every file and how the files connect.",
                     "How KING DIADEM works: a layered system whose own logic checks every message before and after the AI, with a live map of every file."),
    "equations": ("Choice(t) ≥ 1 → collapse = False · Risk = Drift × Exposure × Time / Remaining Choice · KING DIADEM", "The equations of KING DIADEM",
                  "The two equations behind KING DIADEM. While at least one option remains, a system has not collapsed. Risk grows with drift, exposure and time, and shrinks with every option you still have.",
                  "As long as at least one option remains, the system has not collapsed. Risk = Drift × Exposure × Time / Remaining Choice."),
}

ENGLISH_PAGES = tuple(_HEAD)                 # core/http_guard.py ใช้อนุญาตสคริปต์ในหน้าเหล่านี้


def wants_english(lang: str) -> bool:
    """ภาษาที่เรารู้จักแต่ไม่ใช่ไทย ได้ฉบับอังกฤษ · รหัสแปลกๆ ได้ฉบับไทย"""
    from core.seo_langs import lang_of
    return lang_of(lang) != "th"


@lru_cache(maxsize=None)
def english(name: str) -> str:
    page = (_ROOT / "static" / f"{name}.html").read_text(encoding="utf-8")
    pairs = json.loads((_ROOT / "core" / "page_en" / f"{name}.json").read_text(encoding="utf-8"))
    cut = page.index("<body")
    head, body = page[:cut], page[cut:]
    body = re.sub(r'<p class="dim">English: .*?</p>\n', "", body, flags=re.S)             # หน้าไทยมีสรุปอังกฤษแทรกไว้ ฉบับอังกฤษไม่ต้องซ้ำ
    for th, en in sorted(pairs, key=lambda p: -len(p[0])):
        body = body.replace(th, en)
    body = body.replace(f'href="/{name}?lang=en" hreflang="en" lang="en">English<', f'href="/{name}?lang=th" hreflang="th" lang="th">ภาษาไทย<')

    title, og_title, desc, og_desc = (html.escape(x, quote=True) for x in _HEAD[name])
    th_url, url = f"{BASE}/{name}", f"{BASE}/{name}?lang=en"
    head = head.replace('<html lang="th">', '<html lang="en">', 1).replace("th_TH", "en_US")
    head = re.sub(r"<title>[^<]*</title>", lambda _: f"<title>{title}</title>", head, count=1)
    for key, val in (('name="description"', desc), ('property="og:title"', og_title), ('property="og:description"', og_desc), ('property="og:url"', url)):
        head = re.sub(rf'(<meta {key} content=")[^"]*', lambda m, v=val: m[1] + v, head, count=1)
    head = head.replace(f'rel="canonical" href="{th_url}"', f'rel="canonical" href="{url}"', 1)
    head = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', lambda m: m[1] + _ld(m[2], name, th_url, url) + m[3], head, flags=re.S)
    return head + body


def _ld(raw: str, name: str, th_url: str, url: str) -> str:
    data = json.loads(raw.replace(th_url, url))
    data["inLanguage"] = "en"
    if data["@type"] == "WebPage":
        data["name"], data["description"] = _HEAD[name][0], _HEAD[name][2]
    return json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
