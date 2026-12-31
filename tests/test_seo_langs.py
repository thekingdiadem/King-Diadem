"""SEO หลายภาษา — ให้คนทั่วโลกค้นเจอ (core/seo_langs.py)
เดิมหน้าแรกมีชื่อเรื่อง/คำอธิบายแค่ภาษาไทย ภาษาอื่นแปลด้วย JS หลังโหลด เครื่องมือค้นหาเลยเห็นแค่หน้าไทย"""
from tests._front import i18n_source
import re
import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def client():
    import app as A
    return TestClient(A.app)


@pytest.mark.parametrize("lg,word", [("en", "way forward"), ("ja", "道"), ("zh", "出路"), ("ko", "길"),
                                     ("es", "camino"), ("vi", "lối đi")])
def test_each_language_has_its_own_title_and_description(client, lg, word):
    h = client.get(f"/?lang={lg}").text
    assert f'<html lang="{lg}">' in h
    title = re.search(r"<title>([^<]*)</title>", h).group(1)
    desc = re.search(r'<meta name="description" content="([^"]*)"', h).group(1)
    assert word in title + desc
    assert re.search(rf'<link rel="canonical" href="[^"]*/\?lang={lg}">', h)


def test_every_page_lists_all_languages_for_search_engines(client):
    h = client.get("/").text
    assert '<html lang="th">' in h
    for lg in ("th", "en", "ja", "zh", "ko", "es", "vi", "x-default"):
        assert f'hreflang="{lg}"' in h, lg
    assert h.count('<meta property="og:locale:alternate"') == 9          # 10 ภาษาที่แปลทั้งเว็บ ลบภาษาของหน้าเอง


def test_unknown_lang_falls_back_to_thai_and_is_not_injected(client):
    h = client.get('/?lang="><script>alert(1)</script>').text
    assert '<html lang="th">' in h and "alert(1)" not in h


def test_sitemap_lists_every_language_with_hreflang(client):
    x = client.get("/sitemap.xml").text
    assert 'xmlns:xhtml="http://www.w3.org/1999/xhtml"' in x
    for lg in ("en", "ja", "zh", "ko", "es", "vi"):
        assert f"/?lang={lg}</loc>" in x
    from core.seo_langs import LANGS
    assert x.count('hreflang="x-default"') == len(LANGS) + 3 * 2 + 5   # หน้าแรกทุกภาษา + คู่มือเอาชีวิตรอด สถาปัตยกรรม สมการ อย่างละ 2 ภาษา + หลักคิด (/ideas) 5 ภาษา


def test_frontend_opens_in_the_language_from_the_link():
    from pathlib import Path
    js = i18n_source()
    assert "URLSearchParams(location.search).get('lang')" in js


def test_descriptions_speak_about_the_system_and_teachings():
    """เจ้าของโปรเจกต์: ไม่ใส่เรื่องส่วนตัว เน้นระบบ คำสอน และสิ่งที่ทำให้ต่าง โดยไม่เปรียบเทียบกับใคร"""
    from core.seo_langs import META
    for lg, (title, desc, _) in META.items():
        assert "O ≥ 1" in desc and "DriftZero" in desc and "LYLA" in desc, lg
    for word in ("better than", "unlike", "ดีกว่า", "ต่างจาก", "แทนที่จะ"):
        assert all(word not in d for _, d, _ in META.values()), word


def test_sitemap_lists_the_english_survival_guide(client):
    """คู่มือเอาชีวิตรอดมีฉบับอังกฤษจริง (/survival?lang=en) แต่ sitemap เคยมีแค่ฉบับไทย"""
    x = client.get("/sitemap.xml").text
    assert "/survival?lang=en</loc>" in x and x.count("/survival</loc>") == 1


@pytest.mark.parametrize("lg", ["th", "en"])
def test_survival_guide_tells_search_engines_both_languages(lg):
    from core.survival_page import render
    h = render(lg)
    for x in ("th", "en", "x-default"):
        assert f'<link rel="alternate" hreflang="{x}"' in h, x


def test_site_verification_accepts_a_pasted_whole_meta_tag():
    """เคยวางแท็กทั้งบรรทัดลงใน Render → รหัสกลายเป็น "metanamegoogle-site-verificationcontent…" ยืนยันไม่ผ่าน"""
    import app as A
    code = "nz4_fWcDMapEmRRf89wQz8H9TxbL9eeumkIBJJrEgkE"
    assert A._site_code(f'<meta name="google-site-verification" content="{code}" />') == code
    assert A._site_code(code) == code
    assert A._site_code("") == ""


# ── ทุกประเทศ: 54 ภาษาที่แชทตอบได้ มีชื่อเรื่อง/คำอธิบายให้เครื่องมือค้นหา (core/seo_langs_world.py) ──
# เจ้าของโปรเจกต์: "ทำ SEO ให้ค้นหาเจอทุกประเทศ" — เดิมคนค้นเป็นภาษาฝรั่งเศส ฮินดี อาหรับ ฯลฯ เห็นแค่หน้าไทย/อังกฤษ

def test_every_chat_language_has_search_title_and_description():
    """ทุกภาษาที่แชทตอบได้ (ตาราง 54 ภาษา) ต้องมีหน้าให้เครื่องมือค้นหา"""
    from core.seo_langs import META
    from tests.test_54_languages import MATRIX
    assert set(MATRIX) <= set(META), sorted(set(MATRIX) - set(META))
    for lg, (title, desc, locale) in META.items():
        assert title.startswith("KING DIADEM — ") and len(desc) > 80 and "_" in locale, lg


@pytest.mark.parametrize("lg,word", [("fr", "issue"), ("de", "Weg"), ("hi", "रास्ता"), ("ar", "طريق"),
                                     ("id", "jalan"), ("sw", "njia"), ("ru", "выход")])
def test_world_language_page_is_in_its_language(client, lg, word):
    h = client.get(f"/?lang={lg}").text
    assert f'<html lang="{lg}">' in h
    title = re.search(r"<title>([^<]*)</title>", h).group(1)
    desc = re.search(r'<meta name="description" content="([^"]*)"', h).group(1)
    assert word in title + desc
    assert re.search(rf'<link rel="canonical" href="[^"]*/\?lang={lg}">', h)


def test_every_language_is_listed_and_serbo_croatian_uses_codes_google_knows(client):
    from core.seo_langs import LANGS
    h = client.get("/").text
    for lg in LANGS:
        if lg != "sh":
            assert f'hreflang="{lg}"' in h, lg
    for code in ("hr", "bs", "sr-Latn"):                    # "sh" เลิกใช้ในมาตรฐานแล้ว
        assert f'hreflang="{code}" href="' in h and '/?lang=sh"' in h
    assert 'hreflang="sh"' not in h
    x = client.get("/sitemap.xml").text
    for lg in LANGS:
        assert f"/?lang={lg}</loc>" in x or lg == "th", lg


def test_world_languages_open_in_the_browser_from_the_link():
    """ลิงก์ /?lang=xx ต้องเปิดหน้าเป็นภาษานั้นได้จริง — i18n.js รู้จักทุกภาษา"""
    from pathlib import Path
    from core.seo_langs import LANGS
    js = i18n_source()
    names = js[js.index("var NAMES = {"):js.index("};", js.index("var NAMES = {"))]
    for lg in LANGS:
        assert f"{lg}: [" in names or f'"{lg}": [' in names, lg
