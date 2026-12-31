"""หน้าระบบที่มีฉบับอังกฤษจริง (/architecture · /equations): แปลครบทั้งหน้า และเครื่องมือค้นหารู้ว่าเป็นหน้าเดียวกันคนละภาษา"""
import json
import re
from pathlib import Path

import pytest

from core.page_lang import BASE, ENGLISH_PAGES, _HEAD, english, wants_english

ROOT = Path(__file__).resolve().parent.parent
PAGES = list(_HEAD)


def _th(name):
    return (ROOT / "static" / f"{name}.html").read_text(encoding="utf-8")


def _seen(h):
    """เฉพาะสิ่งที่คนเห็น: ตัดสไตล์กับคอมเมนต์ในโค้ดออก"""
    h = re.sub(r"<style>.*?</style>|/\*.*?\*/", "", h, flags=re.S)
    return [re.sub(r"(^|\s)//.*$", "", x) for x in h.split("\n")]


@pytest.mark.parametrize("name", PAGES)
def test_no_thai_is_left_in_the_english_page(name):
    """แก้ข้อความในหน้าไทยแล้ว ต้องแก้คู่คำแปลใน core/page_en/ ด้วย"""
    left = [x.strip()[:120] for x in _seen(english(name)) if re.search(r"[ก-๙]", x) and 'class="kd-lang"' not in x]
    assert not left, f"ยังไม่มีคำแปลใน core/page_en/{name}.json: {left}"


@pytest.mark.parametrize("name", PAGES)
def test_every_translation_is_still_used(name):
    page = _th(name)
    pairs = json.loads((ROOT / "core" / "page_en" / f"{name}.json").read_text(encoding="utf-8"))
    assert all(a in page for a, _ in pairs), [a for a, _ in pairs if a not in page]
    assert not [b for _, b in pairs if re.search(r"[ก-๙]", b)]


@pytest.mark.parametrize("name", PAGES)
def test_both_languages_point_at_each_other(name):
    th, en = _th(name), english(name)
    for h, lang, url in ((th, "th", f"{BASE}/{name}"), (en, "en", f"{BASE}/{name}?lang=en")):
        head = h[:h.index("</head>")]
        assert f'<html lang="{lang}">' in h and f'<link rel="canonical" href="{url}">' in head
        assert f'<meta property="og:url" content="{url}">' in head
        for code, to in (("th", ""), ("en", "?lang=en"), ("x-default", "?lang=en")):
            assert f'<link rel="alternate" hreflang="{code}" href="{BASE}/{name}{to}">' in head
        json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', head, re.S).group(1))
    assert f'href="/{name}?lang=en"' in th and f'href="/{name}?lang=th"' in en
    assert 'content="en_US"' in en and '"inLanguage": "en"' in en


@pytest.mark.parametrize("name", PAGES)
def test_translation_keeps_the_structure(name):
    """คำแปลไม่ทำให้แท็ก ลิงก์ หรือชื่อไฟล์หาย"""
    th, en = _th(name), english(name)
    th = re.sub(r'<p class="dim">English: .*?</p>\n', "", th, flags=re.S)
    for tag in ("p", "h2", "h3", "a", "strong", "code", "button", "td"):
        assert th.count(f"<{tag}") == en.count(f"<{tag}") and th.count(f"</{tag}>") == en.count(f"</{tag}>"), tag
    assert en.count("<span") == en.count("</span>")
    assert re.findall(r"<code>[^<]*</code>", th) == re.findall(r"<code>[^<]*</code>", en)
    assert re.findall(r'data-f="([^"]+)"', th) == re.findall(r'data-f="([^"]+)"', en)


def test_scripts_in_the_english_page_are_allowed_to_run():
    """CSP อนุญาตสคริปต์ตาม hash · สคริปต์ฉบับอังกฤษมีข้อความต่างจากไฟล์ไทย ถ้าไม่บวก hash ไว้ แผนที่ไฟล์กับคะแนนจะไม่ขึ้น (31 ธ.ค. 2569)"""
    import base64
    import hashlib
    from core.http_guard import _CSP_SCRIPT, _INLINE_SCRIPT
    n = 0
    for name in ENGLISH_PAGES:
        for m in _INLINE_SCRIPT.finditer(english(name)):
            if "ld+json" not in m.group(1):
                assert base64.b64encode(hashlib.sha256(m.group(2).encode()).digest()) in _CSP_SCRIPT, name
                n += 1
    assert n == 1


def test_language_code_decides_the_version():
    assert [wants_english(x) for x in ("en", "ja", "zh-HK", "en-GB")] == [True] * 4
    assert [wants_english(x) for x in ("th", "", '"><script>')] == [False] * 3


def test_script_moves_only_people_who_chose_another_language():
    js = (ROOT / "static" / "page_lang.js").read_text(encoding="utf-8")
    assert "kept === 'th'" in js and "get('lang')) return" in js
    for h in (*(_th(n) for n in PAGES), *(english(n) for n in PAGES)):
        assert h.index('hreflang="x-default"') < h.index("/static/page_lang.js") < h.index("</head>")


@pytest.mark.parametrize("name", PAGES)
def test_served_and_in_sitemap(client, name):
    r = client.get(f"/{name}?lang=en")
    assert r.status_code == 200 and r.text == english(name)
    assert client.get(f"/{name}").text == client.get(f"/{name}?lang=th").text == _th(name)
    x = client.get("/sitemap.xml").text
    assert x.count(f"/{name}</loc>") == 1 and x.count(f"/{name}?lang=en</loc>") == 1
