"""พร้อมส่ง Google Play (docs/PLAY_STORE.md) — ไฟล์ตั้งค่าแอปต้องตรงกับเว็บเสมอ และสิ่งที่ Play บังคับต้องมีจริง"""
import json
import re
import subprocess

from tests._front import front_page
from tests.test_calm_menu import _DOM, _READ, NAV, needs_node

TWA = json.load(open("android/twa-manifest.json", encoding="utf-8"))
WEB = json.load(open("static/manifest.json", encoding="utf-8"))
PRIVACY = open("static/privacy.html", encoding="utf-8").read()
DOC = open("docs/PLAY_STORE.md", encoding="utf-8").read()


def test_app_config_matches_the_web_manifest():
    assert TWA["startUrl"] == "/?src=twa" and TWA["display"] == WEB["display"]   # src=twa = รู้ว่าเปิดจากแอป
    assert TWA["backgroundColor"].lower() == WEB["background_color"].lower()
    assert TWA["themeColor"].lower() == WEB["theme_color"].lower()
    assert TWA["webManifestUrl"].endswith("/static/manifest.json")
    for key in ("iconUrl", "maskableIconUrl"):
        path = re.sub(r"^https://[^/]+", "", TWA[key])
        assert any(i["src"] == path for i in WEB["icons"]), key
    assert TWA["host"] in TWA["fullScopeUrl"] and TWA["host"] in TWA["iconUrl"]


def test_signing_key_never_enters_git():
    ignore = open("android/.gitignore", encoding="utf-8").read()
    assert "*.keystore" in ignore and "*.jks" in ignore
    assert TWA["signingKey"]["path"].endswith(".keystore")


def test_asset_links_follow_render_settings(client, monkeypatch):
    monkeypatch.delenv("TWA_PACKAGE", raising=False)
    assert client.get("/.well-known/assetlinks.json").json() == []
    monkeypatch.setenv("TWA_PACKAGE", TWA["packageId"])
    monkeypatch.setenv("TWA_SHA256", "aa:bb, cc:dd")
    j = client.get("/.well-known/assetlinks.json").json()
    assert j[0]["target"]["package_name"] == TWA["packageId"]
    assert j[0]["target"]["sha256_cert_fingerprints"] == ["AA:BB", "CC:DD"]


def test_play_requirements_exist():
    page = front_page()
    assert "ลบบัญชีของฉัน" in page                                  # ลบบัญชีได้เองในแอป
    assert 'id="delete"' in PRIVACY and "ลบบัญชีได้เองทันที" in PRIVACY  # ลิงก์ลบบัญชีบนเว็บ
    assert "/privacy#delete" in DOC and "Data safety" in DOC


def test_privacy_policy_matches_what_the_flag_button_really_keeps():
    """ปุ่มธงเก็บประโยคที่ผู้ใช้พิมพ์ได้ (เมื่อติ๊กเอง) — นโยบายเดิมบอกว่าไม่เก็บ ซึ่ง Play ตรวจและอาจปฏิเสธแอป"""
    assert "ไม่เก็บข้อความที่คุณพิมพ์ถาม" not in PRIVACY
    assert "แนบประโยคที่ฉันพิมพ์ไปด้วย" in PRIVACY and "90 วัน" in PRIVACY      # คำเดียวกับช่องติ๊กที่ผู้ใช้เห็น
    assert "attach my message" in PRIVACY
    assert "แนบประโยคที่ฉันพิมพ์ไปด้วย" in front_page()


def test_no_buying_inside_the_play_app():
    """ทาง 1 (ใช้เงินน้อยสุด): ในแอปไม่ขาย — บอกเป็นข้อความว่าสมัครที่เว็บได้ (Google ยอม) แต่ห้ามมีลิงก์หรือปุ่มพาไปจ่าย"""
    page = front_page()
    assert 'id="card-pay" data-buy' in page and '<div class="dlg-f" data-buy>' in page
    assert "html.in-app [data-buy]{display:none!important}" in page
    assert "sessionStorage.setItem('kd-in-app', '1')" in page and "localStorage.setItem('kd-in-app'" not in page
    notes = re.findall(r'<p class="[^"]*app-note"[^>]*>(.*?)</p>', page)
    assert any("20 ข้อความ" in n and "1669" in n for n in notes)
    assert sum("เว็บไซต์ KING DIADEM" in n and "บัญชีเดียวกัน" in n for n in notes) == 2        # กล่องครบโควตา + แท็บเครื่องมือ
    for n in notes:
        assert not re.search(r"<a|<button|https?:|onrender|Stripe|฿|บาท", n), n                  # ไม่มีลิงก์ ไม่มีราคา
    card = re.search(r'<div class="card glass" id="card-app-premium" data-app-only>.*?\n        </div>', page, re.S).group(0)
    assert "<a" not in card and "<button" not in card
    assert "e.status === 402 && IN_APP" in page                                                     # ข้อความในแชทตอนครบโควตาก็ไม่ชวนเติมเงิน
    wallet = open("static/wallet.html", encoding="utf-8").read()
    assert "sessionStorage.getItem('kd-in-app') === '1'" in wallet


def test_play_app_shows_no_upgrade_pill_or_paid_plan_text():
    """เดิมในแอป Play ยังเห็นปุ่ม "▲ อัปเกรด" และกล่องที่พูดถึงเครดิต/Premium แม้ปุ่มจ่ายจะซ่อนแล้ว"""
    page = front_page()
    assert 'id="upgrade-pill" data-buy' in page
    assert '<p class="up-why" data-buy>' in page
    assert '<div class="quota mono" data-buy>' in page


def _in_app(path="/", app=True):
    """เปิดเมนูกลางจริงใน node เหมือนเปิดจากแอป (DOM จำลองเดียวกับ tests/test_calm_menu.py)"""
    store = "global.sessionStorage={getItem:function(k){return %s;},setItem:function(){}};" % ("k==='kd-in-app'?'1':null" if app else "null")
    go = "var WENT=null;global.location.replace=function(u){WENT=u;};"
    read = _READ.replace("window.KDNav.open(", "if(WENT){console.log(JSON.stringify({went:WENT}));process.exit(0);}window.KDNav.open(", 1)
    css = "console.log(JSON.stringify({steps:out,css:document.head.kids.map(function(k){return k.textContent;}).join('')}));"
    code = f"var PATH={json.dumps(path)},LANG='th';" + _DOM + store + go + NAV + read + css
    r = subprocess.run(["node", "-e", code], capture_output=True, text=True, timeout=20)
    assert r.returncode == 0, r.stderr[-800:]
    return json.loads(r.stdout.strip().splitlines()[-1])


@needs_node
def test_medical_pages_are_only_on_the_web_not_in_the_play_app():
    """Google ให้แอปการแพทย์ใช้บัญชีองค์กรเท่านั้น — แอปรุ่นแรกจึงไม่มีหน้าโรคไตกับหน้าตั้งครรภ์ แต่บนเว็บยังอยู่ครบ"""
    app, web = _in_app(), _in_app(app=False)
    hrefs = {a["href"] for a in app["steps"][0]["links"]}
    assert not {"/kidney", "/pregnancy"} & hrefs
    assert {"/kidney", "/pregnancy"} <= {a["href"] for a in web["steps"][0]["links"]}
    assert {"/safe", "/care", "/survival", "/nearby", "/filmed"} <= hrefs                                    # ทางออกตอนอันตรายต้องอยู่ครบในแอป
    for p in ("/kidney", "/pregnancy", "/wallet"):
        assert f'a[href^="{p}"]' in app["css"] and f'a[href^="{p}"]' not in web["css"]
    assert not any("ดูแลไต" in g["name"] for g in app["steps"][0]["groups"])


@needs_node
def test_opening_a_web_only_page_in_the_app_goes_back_to_tools():
    assert _in_app("/kidney") == {"went": "/?tab=tools"}
    assert "steps" in _in_app("/kidney", app=False) and "steps" in _in_app("/survival")


@needs_node
def test_app_replies_drop_only_the_pointer_to_web_only_pages():
    """ตัดแค่ประโยคชวนไปหน้าเว็บ — เบอร์ฉุกเฉินและสิ่งที่ต้องทำห้ามหาย"""
    js = open("static/app.js", encoding="utf-8").read()
    fn = re.search(r"function appReply\(t\)\{.*?\n\}", js, re.S).group(0)
    from core.chronic_care import _PAGE_LINE
    lines = ["ค่าไตอยู่ระยะ G3a", "โทร 1669 ถ้าหายใจไม่ออก"]
    texts = ["\n".join([lines[0], x, lines[1]]) for x in _PAGE_LINE.values()]
    texts.append("In Thailand, 1300 helps, 1506 with maternity pay, and 1323 if you feel overwhelmed — the full guide is at /pregnancy.")
    code = "var IN_APP=%s;" + fn + ";console.log(JSON.stringify(" + json.dumps(texts) + ".map(appReply)));"
    run = lambda on: json.loads(subprocess.run(["node", "-e", code % on], capture_output=True, text=True, timeout=20, check=True).stdout)   # noqa: E731
    got = run("true")
    assert all(g == "\n".join(lines) for g in got[:-1])
    assert got[-1] == "In Thailand, 1300 helps, 1506 with maternity pay, and 1323 if you feel overwhelmed."
    assert run("false") == texts                                                                     # บนเว็บไม่แตะสักตัว


def test_store_listing_fits_what_google_accepts():
    """ชื่อ 30 · คำอธิบายสั้น 80 ตัวอักษร · ภาพปก 1024x500 ไม่โปร่งใส (Play Console Help)"""
    name = re.search(r"\*\*ชื่อแอป[^*]*\*\*\s*(.+)", DOC).group(1).strip()
    assert name.startswith("KING DIADEM") and len(name) <= 30
    for label in ("คำอธิบายสั้น", "Short description"):
        assert len(re.search(rf"\*\*{label}[^*]*\*\*\s*(.+)", DOC).group(1).strip()) <= 80, label
    assert "ไม่ใช่อุปกรณ์การแพทย์" in DOC
    from PIL import Image
    im = Image.open("static/brand/play-feature.png")
    assert im.size == (1024, 500) and im.mode == "RGB"


def test_cloud_build_never_leaks_the_signing_key():
    wf = open(".github/workflows/android-app.yml", encoding="utf-8").read()
    assert "contents: read" in wf and "write" not in wf.split("jobs:")[0]
    real = wf[wf.index("กุญแจจริง (เฉพาะตอนกด"):wf.index("กุญแจชั่วคราว (เฉพาะตอนตรวจ")]
    assert "if: github.event_name == 'workflow_dispatch'" in real and wf.count("secrets.") == real.count("secrets.") == 2
    assert "pull_request_target" not in wf                                                          # PR จากคนนอกต้องไม่เห็นกุญแจ
    kept = wf[wf.index("upload-artifact"):wf.index("ลบกุญแจออกจากเครื่องรัน")]
    assert "keystore" not in kept and "if: github.event_name == 'workflow_dispatch'" in kept
    assert re.search(r"@bubblewrap/cli@\d+\.\d+\.\d+", wf) and "targetSdkVersion:'36'" in wf
