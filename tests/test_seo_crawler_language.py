"""เครื่องมือค้นหาต้องเห็นหน้าเป็นภาษาที่ลิงก์ประกาศไว้ ไม่ใช่ภาษาของเครื่องที่มันใช้เปิด

Googlebot เปิดหน้าด้วยเครื่องที่ตั้งภาษาอังกฤษ · static/i18n.js เคยสลับหน้าตามภาษาเครื่องเสมอ
หน้า "/" ที่ประกาศว่าเป็นไทย (<html lang="th"> · hreflang="th") จึงกลายเป็นอังกฤษตอน Google อ่าน
ซ้ำกับ /?lang=en — Google ถือว่าหน้าแปลที่เนื้อหาหลักไม่ได้แปลเป็นหน้าซ้ำ และเก็บไว้หน้าเดียว
คนจริงยังสลับตามภาษาเครื่องเหมือนเดิม"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

JS = (Path(__file__).resolve().parent.parent / "static" / "i18n.js").read_text(encoding="utf-8")

GOOGLEBOT = ("Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 (KHTML, like Gecko) "
             "Chrome/120.0.0.0 Mobile Safari/537.36 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)")
BINGBOT = "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm) Chrome/120.0.0.0 Safari/537.36"
NAVER = "Mozilla/5.0 (compatible; Yeti/1.1; +https://naver.me/spd)"
HUMAN = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
CUBOT = "Mozilla/5.0 (Linux; Android 12; Cubot X30) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"


def _picked(ua: str, nav_lang: str, html_lang: str = "th", search: str = "") -> str:
    """รัน static/i18n.js ใน node ด้วยหน้าเว็บจำลอง แล้วถามว่าเลือกภาษาอะไร"""
    stub = f"""
    var node = {{ closest: function () {{ return null; }}, querySelectorAll: function () {{ return []; }}, hasAttribute: function () {{ return false; }}, nodeType: 1 }};
    global.window = global;
    global.location = {{ search: {json.dumps(search)} }};
    // node 21+ มี navigator ของตัวเอง (อ่านอย่างเดียว) — ต้องแทนด้วย defineProperty
    Object.defineProperty(globalThis, 'navigator', {{ configurable: true, value: {{ userAgent: {json.dumps(ua)}, language: {json.dumps(nav_lang)}, languages: [{json.dumps(nav_lang)}] }} }});
    global.localStorage = {{ getItem: function () {{ return null; }}, setItem: function () {{}} }};
    global.NodeFilter = {{ SHOW_TEXT: 4, FILTER_ACCEPT: 1, FILTER_REJECT: 2 }};
    global.document = {{
      readyState: 'complete', currentScript: null, documentElement: {{ lang: {json.dumps(html_lang)} }}, body: node,
      head: {{ appendChild: function () {{}} }}, getElementById: function () {{ return null; }},
      createElement: function () {{ return {{}}; }}, createTreeWalker: function () {{ return {{ nextNode: function () {{ return null; }} }}; }},
      addEventListener: function () {{}}, dispatchEvent: function () {{}}
    }};
    """
    out = subprocess.run(["node", "-e", stub + JS + "\nprocess.stdout.write(window.KD_I18N.get());"],
                         capture_output=True, text=True, check=True, timeout=30)
    return out.stdout


node = pytest.mark.skipif(not shutil.which("node"), reason="ต้องใช้ node")


@node
@pytest.mark.parametrize("ua", [GOOGLEBOT, BINGBOT, NAVER])
def test_search_engine_sees_thai_on_the_thai_home_page(ua):
    assert _picked(ua, "en-US") == "th"


@node
def test_search_engine_follows_the_language_the_server_declared():
    assert _picked(GOOGLEBOT, "en-US", html_lang="ja") == "ja"


@node
def test_lang_link_still_wins_for_search_engines():
    assert _picked(GOOGLEBOT, "en-US", search="?lang=de") == "de"


@node
@pytest.mark.parametrize("ua", [HUMAN, CUBOT])
def test_real_people_still_get_their_device_language(ua):
    """มือถือยี่ห้อ Cubot มีคำว่า "bot" ในชื่อเครื่อง — ต้องไม่ถูกนับเป็นเครื่องมือค้นหา"""
    assert _picked(ua, "de-DE") == "de"
    assert _picked(ua, "fr-FR") == "fr"


def test_crawler_rule_is_in_the_language_picker():
    pick = JS[JS.index("function pick()"):JS.index("function tr(")]
    assert "BOT.test(navigator.userAgent" in pick
    assert pick.index("get('lang')") < pick.index("BOT.test") < pick.index("navigator.languages")
