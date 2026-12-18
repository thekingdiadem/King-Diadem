"""หน้าแรกแปลครบทุกภาษา + อังกฤษ UK/US + จีน 3 แบบ + ค้นภาษาด้วยรหัสโทร (+66)

เจ้าของโปรเจกต์: "แก้เลย47เอาคนละภาษา แล้วก็อังกฤษอังกฤษ อังกฤษอเมริกาด้วย จีนมีกี่แบบเอาหมด
แต่ขอไม่รกให้คนเสริชก็ได้ หรือกด+หมายเลขนะ เช่นไทย+66"
Google มองหน้าแปลที่เนื้อหาหลักยังเป็นอังกฤษว่าเป็นหน้าซ้ำ จึงต้องแปลข้อความหน้าแรกให้ครบทุกภาษา
"""
import json
import re
import subprocess
from pathlib import Path

import pytest

from core.seo_langs import LANGS, lang_of
from core.seo_langs_world import WORLD
from tests._front import i18n_source

ROOT = Path(__file__).resolve().parent.parent
PACKS = ROOT / "static" / "i18n"
JS = i18n_source()
THAI = re.compile(r"[\u0E01-\u0E3A\u0E40-\u0E5B]")                    # ไทย (ยกเว้น ฿)


def _pack(code):
    out = subprocess.run(["node", "-e", f"global.window={{}};require({json.dumps(str(PACKS / (code + '.js')))});"
                          f"process.stdout.write(JSON.stringify(window.KD_I18N_PACKS[{json.dumps(code)}]))"],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


HOME = set(_pack("fr"))                                               # ข้อความหน้าแรกชุดเดียวกันทุกภาษา


def _nums(s):
    s = s.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹०१२३४५६७८९০১২৩৪৫৬৭৮৯", "0123456789" * 4))
    return set(re.findall(r"\d{3,}", re.sub(r"(?<=\d)[ ,.\u00a0\u202f'](?=\d{3}\b)", "", s)))


def test_home_page_text_is_a_real_set():
    assert len(HOME) >= 200


@pytest.mark.parametrize("code", sorted(WORLD))
def test_every_world_language_translates_the_whole_home_page(code):
    p = _pack(code)
    assert set(p) == HOME, code
    assert not [k for k, v in p.items() if THAI.search(v) or not v.strip()]
    en = _pack("es")                                                   # ใช้เบอร์ในชุดสเปน (แปลครบอยู่แล้ว) เทียบ
    for th, v in p.items():
        # เบอร์โทร 1669 · 1323 · 191 ฯลฯ ต้องอยู่ครบ — ห้ามหายหรือถูกแปลงเป็นเลขอื่น
        assert _nums(th) <= _nums(v) or _nums(en.get(th, "")) <= _nums(v), (code, th)


@pytest.mark.parametrize("code", sorted(WORLD))
def test_world_search_title_is_in_its_own_language(code):
    title, desc, _loc = WORLD[code]
    assert title.startswith("KING DIADEM — ") and "O ≥ 1" in desc and "DriftZero" in desc and "LYLA" in desc
    assert not THAI.search(title + desc)


def test_english_uk_and_chinese_variants_are_their_own_languages():
    for code in ("en-GB", "zh-TW", "zh-HK"):
        assert code in LANGS and f'"{code}": [' in JS
        assert lang_of(code.lower()) == code                           # ลิงก์ ?lang=zh-tw ก็เปิดได้
    assert lang_of("fr-CA") == "fr" and lang_of("xx") == "th"
    assert any("colour" in v for v in _pack("en-GB").values())      # สะกดแบบอังกฤษ (UK)
    tw, hk = _pack("zh-TW"), _pack("zh-HK")
    assert len(tw) == len(hk) >= 900 and tw != hk


def test_hreflang_tells_search_engines_which_region_each_page_is_for(client):
    h = client.get("/?lang=zh-HK").text
    assert '<html lang="zh-HK">' in h
    for code in ("en-US", "en-GB", "zh-CN", "zh-TW", "zh-HK", "zh-MO", "x-default"):
        assert f'hreflang="{code}"' in h, code


def test_regional_pages_fall_back_to_the_closest_language():
    assert "var FB = { 'zh-HK': 'zh-TW', 'zh-TW': 'zh', 'en-GB': 'en' };" in JS
    assert "packOf(lang, th) || D[th][0]" in JS


def test_language_search_finds_thai_by_typing_plus_66():
    cc = json.loads(re.search(r"var CC = (\{.*?\});", JS).group(1))
    assert set(cc) == set(re.findall(r'(?:\{|, )"?([\w-]+)"?: \[', re.search(r"var NAMES = (\{.*?\});", JS).group(1)))
    assert cc["th"] == "66" and "44" in cc["en-GB"].split() and "852" in cc["zh-HK"].split()
    assert "String(CC[c] || '').replace(/(\\d+)/g, '+$1')" in JS        # พิมพ์ +66 แล้วเจอไทย
    assert "ค้นหาภาษา หรือ +66" in JS                                   # ตัวอย่างในช่องค้นหา
