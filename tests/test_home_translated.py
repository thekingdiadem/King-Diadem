"""หน้าแรกแต่ละภาษาต้องส่งเนื้อหาภาษานั้นจริง ไม่ใช่แปลแค่ชื่อเรื่อง (core/home_translate.py)

27 ธ.ค. 2569 เจ้าของโปรเจกต์ค้น "King diadem" ในไทยแล้วเจอชื่อเว็บเป็นภาษาเปอร์เซีย
ทุกลิงก์ /?lang=xx ส่งเนื้อหาไทยเหมือนกันหมด Google จึงรวม 57 หน้าเป็นหน้าเดียวแล้วเลือกชื่อเรื่องภาษาไหนก็ได้"""
import html
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from core import home_translate as H
from core.seo_langs import LANGS, META, head_for

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
THAI = re.compile(r"[\u0E01-\u0E3A\u0E40-\u0E5B]")                    # ไทย (ยกเว้น ฿)
OTHERS = [lg for lg in LANGS if lg != "th"]
BASE = "https://king-diadem.onrender.com"


def _body(page: str) -> str:
    page = page[page.index("<body"):]
    return re.sub(r"<!--.*?-->|<(script|style)\b.*?</\1\s*>", "", page, flags=re.S)


def _texts(page: str) -> list:
    return [html.unescape(t).strip() for t in re.split(r"<[^>]*>", _body(page)) if t.strip()]


def _digits(page: str) -> list:
    return re.findall(r"(?:tel:|sms:)[\d+]+", _body(page))


@pytest.mark.parametrize("lg", OTHERS)
def test_server_sends_the_body_in_the_language_of_the_title(lg):
    page = head_for(H.translate_body(PAGE, lg), lg, BASE)
    left = [t for t in _texts(page) if THAI.search(t)]
    assert not left, f"{lg}: ยังมีข้อความไทยในหน้า {left[:5]}"
    head = page[:page.index("</head>")]
    head = re.sub(r"<!--.*?-->|<(script|style)>.*?</\1>", "", head, flags=re.S)
    # ชื่อไทยของเว็บ (คิงไดอาเด็ม) อยู่ใน alternateName ทุกภาษาโดยตั้งใจ
    assert not THAI.search(head.replace("คิงไดอาเด็ม", "")), f"{lg}: ส่วนหัวยังมีภาษาไทย"


@pytest.mark.parametrize("lg", OTHERS)
def test_most_of_the_page_is_not_the_english_fallback(lg):
    if lg in ("en", "en-GB"):
        return
    words, en = H.dictionary(lg), H.dictionary("en")
    src = [t for t in _texts(PAGE) if t in words and re.search("[a-z]{3}", en[t])]
    same = [t for t in src if words[t] == en[t]]
    assert len(src) > 150 and len(same) / len(src) < 0.1, (lg, len(same), len(src))


def test_every_language_page_is_a_different_page():
    """อังกฤษ UK กับ US ต่างกันแค่คำสะกด · ที่เหลือต้องไม่ซ้ำกันเลย"""
    pages = {lg: "\n".join(_texts(H.translate_body(PAGE, lg))) for lg in LANGS}
    assert len(set(pages.values())) == len(LANGS)


def test_thai_home_page_is_left_as_written():
    assert H.translate_body(PAGE, "th") == PAGE


@pytest.mark.parametrize("lg", OTHERS)
def test_only_words_change_not_the_page_itself(lg):
    """แท็ก ปุ่ม ลิงก์ สคริปต์ และเบอร์ฉุกเฉินต้องอยู่ครบเหมือนหน้าไทย"""
    strip = re.compile(r'(\s(?:title|placeholder|aria-label|alt)=)(?:"[^"]*"|\'[^\']*\')')
    tags = lambda p: strip.sub(r"\1", "".join(m[0] for m in H._TOKEN.finditer(p)))   # noqa: E731
    out = H.translate_body(PAGE, lg)
    assert tags(out) == tags(PAGE)
    assert _digits(out) == _digits(PAGE)


def test_translated_words_cannot_become_html(monkeypatch):
    page = '<head></head><body><p title="ก">ก &amp; ข</p><b data-i18n-skip><i>ก</i><b>ก</b>ก</b><p>ก</p></body>'
    monkeypatch.setattr(H, "dictionary", lambda lg: {"ก": '<img src=x> "&', "ก & ข": "A & B"})
    monkeypatch.setattr(H, "_base", lambda: {})
    out = H._translated.__wrapped__(page, "xx")
    assert '<p title="&lt;img src=x&gt; &quot;&amp;">A &amp; B</p>' in out
    assert "<b data-i18n-skip><i>ก</i><b>ก</b>ก</b>" in out              # ส่วนที่เว้นไว้ ไม่แตะ แม้มีแท็กชื่อเดียวกันซ้อน
    assert "<img" not in out and out.count("&lt;img") == 2


@pytest.mark.skipif(not shutil.which("node"), reason="ต้องใช้ node")
def test_dictionaries_read_the_same_as_the_browser_reads_them():
    """อ่านไฟล์พจนานุกรมด้วย Python ต้องได้ตรงกับที่เบราว์เซอร์อ่าน ทุกไฟล์ ทุกคำ"""
    js = ("global.window={};const fs=require('fs');for(const f of fs.readdirSync('static/i18n'))if(f.endsWith('.js'))require(process.cwd()+'/static/i18n/'+f);"
          "process.stdout.write(JSON.stringify([window.KD_I18N_BASE,window.KD_I18N_PACKS]))")
    base, packs = json.loads(subprocess.run(["node", "-e", js], cwd=ROOT, capture_output=True, text=True, check=True, timeout=60).stdout)
    assert H._base() == base
    assert set(packs) == {lg for lg in LANGS if lg not in ("th", "en", "ja")}
    for lg, words in packs.items():
        assert H._pack(lg) == words, lg


def test_rules_match_the_browser_side():
    js = (ROOT / "static" / "i18n.js").read_text(encoding="utf-8")
    assert "ATTRS = ['title', 'placeholder', 'aria-label', 'alt']" in js
    assert "{ 'zh-HK': 'zh-TW', 'zh-TW': 'zh', 'en-GB': 'en' }" in js
    assert "'script,style,.m,.bubble,#sim-out,[data-i18n-skip]'" in js
    assert H._native_name("fa") == "فارسی" and H._native_name("zh-HK").startswith("繁體中文")


def test_live_route_serves_the_translated_page(client):
    fa = client.get("/?lang=fa").text
    assert '<html lang="fa">' in fa and "گفت‌وگوی جدید" in fa and "แชทใหม่" not in _body(fa)
    th = client.get("/").text
    assert '<html lang="th">' in th and "แชทใหม่" in _body(th)
    assert META["fa"][0] not in th


@pytest.mark.parametrize("lg", ["th", "en", "fa"])
def test_every_home_page_tells_google_the_same_site_name(lg):
    """ผลค้นหาขึ้นชื่อเว็บว่า "Render" (เจ้าของโดเมน onrender.com) — Google ใช้ WebSite.name ในหน้าแรกเป็นชื่อเว็บ
    https://developers.google.com/search/docs/appearance/site-names"""
    page = head_for(H.translate_body(PAGE, lg), lg, BASE)
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])
    site = [n for n in ld["@graph"] if n["@type"] == "WebSite"]
    assert len(site) == 1 and site[0]["name"] == "KING DIADEM" and site[0]["url"] == BASE + "/"


def test_every_public_page_declares_the_language_it_is_written_in():
    """คู่มือ (/guide) เขียนเป็นไทยแต่เคยประกาศว่าเป็นอังกฤษ — ตรวจทุกหน้าที่อยู่ใน static/"""
    wrong = []
    for f in sorted((ROOT / "static").glob("*.html")):
        page = f.read_text(encoding="utf-8")
        if 'rel="canonical"' not in page:
            continue
        text, lang = " ".join(_texts(page)), re.search(r'<html[^>]*lang="([\w-]+)"', page)[1]
        thai, latin = len(THAI.findall(text)), len(re.findall("[A-Za-z]", text))
        if lang != "th" and thai > latin:
            wrong.append((f.name, lang, thai, latin))
    assert not wrong, wrong


@pytest.mark.parametrize("lg", LANGS)
def test_home_page_says_what_king_diadem_is(lg):
    """หน้าแรกไทยถูก Google อ่านแล้วแต่ไม่เก็บ (29 ธ.ค. 2569) — หัวเรื่องของหน้ามีแค่ Σ และไม่มีประโยคไหนบอกว่าเว็บนี้คืออะไร
    ตอนนี้หน้าระบบมีหัวเรื่องจริงกับข้อความสั้นๆ ตรงกับชื่อเรื่องที่ Google เห็น (core/seo_langs.META)"""
    body = _body(H.translate_body(PAGE, lg))
    heads = re.findall(r"<h1[^>]*>(.*?)</h1>", body, re.S)
    assert len(heads) == 1
    text = " ".join(html.unescape(re.sub(r"<[^>]*>", "", heads[0])).split())
    assert text.lower() == META[lg][0].replace(" — ", " ").lower()
    about = [html.unescape(re.sub(r"<[^>]*>", "", p)) for p in re.findall(r'<p class="sys-about">(.*?)</p>', body, re.S)]
    said = " ".join(about).lower()
    assert len(about) == 2 and "driftzero" in said and "lyla" in said
    assert about[0].lower() in META[lg][1].lower()


def test_what_king_diadem_is_can_be_seen_by_people():
    """ข้อความต้องเห็นได้จริง ไม่ใช่ซ่อนไว้ให้เครื่องมือค้นหาอ่านอย่างเดียว"""
    css = (ROOT / "static" / "scenes" / "scenes.css").read_text(encoding="utf-8")
    assert ".sys-hero h1{display:block" in css and ".sys-hero p.sys-about{font-size:15px" in css
