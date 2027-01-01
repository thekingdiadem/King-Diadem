"""แถบบนกับเมนูกลาง (static/kd_nav.js) — "บ้านหลังเดียว" ที่พี่คิงเลือก 14 ธ.ค. 2569

เดิมหน้าหลุมดำ (/saturn) · /kidney · /universe · /safe ไม่มีทางกลับหน้าแรก และหลายหน้าไม่มีทางเข้าจากแอปเลย
เทสต์นี้กันไม่ให้หน้าไหนกลับไปเป็นบ้านแยกอีก:
  1. ทุกหน้าสาธารณะโหลด kd_nav.js
  2. ทุกลิงก์ในเมนูมีหน้าจริง (ไม่พาไปหน้า 404)
  3. ทุกหน้าใน sitemap อยู่ในเมนู (หน้าที่ขึ้นมาก่อนถึงใน 2 แตะ ที่เหลือ 3 แตะ · tests/test_calm_menu.py)
อ่านไฟล์ตรงๆ ไม่ต้องเปิดเซิร์ฟเวอร์ — รันได้เร็ว"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAV = (ROOT / "static" / "kd_nav.js").read_text(encoding="utf-8")
CODE = re.sub(r"/\*.*?\*/", "", NAV, flags=re.S)          # ตัดคอมเมนต์ออก ตรวจเฉพาะโค้ดที่รันจริง
TAG = re.compile(r'<script src="/static/kd_nav\.js"[^>]*\bdefer\b[^>]*></script>')

# เส้นทาง → ไฟล์ที่วาดหน้านั้น (หน้าแรก "/" มีแถบของแอปเองอยู่แล้ว จึงไม่อยู่ในรายการนี้)
PAGES = {
    "/safe": "static/safe.html", "/care": "static/care.html", "/filmed": "static/filmed.html", "/lost": "static/lost.html", "/guide": "static/guide.html", "/learn": "static/learn.html",
    "/nearby": "static/nearby.html", "/food": "static/food.html",
    "/ask": "static/ask.html", "/kidney": "static/kidney.html", "/sky": "static/sky.html",
    "/universe": "static/king_diadem_universe.html",
    "/equations": "static/equations.html", "/architecture": "static/architecture.html", "/proof": "static/proof.html", "/power": "static/power.html", "/lock": "static/lock.html",
    "/circuit": "static/circuit.html", "/saturn": "static/black_saturn.html",
    "/static/planets.html": "static/planets.html", "/give": "static/give.html", "/letter": "static/letter.html",
    "/support": "static/support.html", "/privacy": "static/privacy.html", "/terms": "static/terms.html",
    "/refund": "static/refund.html", "/wallet": "static/wallet.html",
    "/ideas": "core/ideas_page.py",                         # สร้างจากเซิร์ฟเวอร์ แต่มีเมนูกลางเหมือนหน้าอื่น
}
# คู่มือภัยพิบัติกับคู่มือคนท้องตั้งใจไม่มีสคริปต์เลย (เปิดได้แม้เน็ตแทบไม่มี · tests/test_survival_guide.py, test_pregnancy.py)
# สองหน้านี้จึงไม่โหลดเมนู แต่ต้องมีลิงก์กลับหน้าแรกแบบ HTML ธรรมดาเสมอ
NO_SCRIPT = {"/survival": "core/survival_page.py", "/pregnancy": "core/pregnancy_page.py"}
EXTRA = ["static/notfound.html", "static/report.html"]      # หน้า 404 กับหน้ารายงาน — คนหลงมาต้องกลับบ้านได้
FULLSCREEN = {"static/black_saturn.html", "static/sky.html", "static/planets.html", "static/king_diadem_universe.html"}


def _sitemap():
    src = (ROOT / "core" / "site_pages.py").read_text(encoding="utf-8")
    block = re.search(r"SITEMAP_PAGES = \[(.*?)\]\n", src, re.S).group(1)
    return re.findall(r'\("(/[^"]*)",', block)


def _menu_links():
    return re.findall(r"\['(/[^']*)',", NAV)


def _app_tabs():
    js = (ROOT / "static" / "app.js").read_text(encoding="utf-8")
    return set(re.findall(r"(\w+)\s*:", re.search(r"VIEW_TITLE\s*=\s*\{([^}]*)\}", js).group(1)))


def test_every_public_page_loads_the_shared_nav():
    missing = [f for f in list(PAGES.values()) + EXTRA if not TAG.search((ROOT / f).read_text(encoding="utf-8"))]
    assert not missing, f"หน้าเหล่านี้ยังไม่มีแถบบนกับเมนูกลาง: {missing}"


def test_script_free_guides_still_link_home():
    for f in NO_SCRIPT.values():
        src = (ROOT / f).read_text(encoding="utf-8")
        assert '<a href="/">' in src and "kd_nav.js" not in src, f


def test_fullscreen_pages_use_the_small_floating_button():
    # หน้าเต็มจอมีปุ่มของตัวเองอยู่ทุกมุม แถบเต็มความกว้างจะไปบังของเดิม จึงใช้ปุ่มเม็ดยาเล็กลอยแทน
    for f in FULLSCREEN:
        tag = TAG.search((ROOT / f).read_text(encoding="utf-8")).group(0)
        assert 'data-mode="float"' in tag, f


def test_every_sitemap_page_is_known_here():
    unknown = [p for p in _sitemap() if p != "/" and p not in PAGES and p not in NO_SCRIPT]
    assert not unknown, f"มีหน้าใหม่ใน sitemap — เพิ่มใน PAGES และใน GROUPS ของ kd_nav.js: {unknown}"


def test_every_sitemap_page_is_in_the_menu():
    links = set(_menu_links())
    absent = [p for p in _sitemap() if p not in links]
    assert not absent, f"หน้าเหล่านี้ไม่อยู่ในเมนู คนใช้จะหาไม่เจอ: {absent}"


def test_every_menu_link_goes_to_a_real_page():
    tabs = _app_tabs()
    real = set(_sitemap()) | set(PAGES) | set(NO_SCRIPT)
    for link in _menu_links():
        if link.startswith("/?tab="):
            assert link.split("=", 1)[1] in tabs, link
        else:
            assert link in real, f"ลิงก์ในเมนูไม่มีหน้าจริง: {link}"


def test_nav_is_csp_safe_and_never_injects_html():
    assert "innerHTML" not in CODE and "insertAdjacentHTML" not in CODE and "document.write" not in CODE
    assert "eval(" not in CODE and "fetch(" not in CODE     # เมนูไม่เรียกเซิร์ฟเวอร์ ไม่รันโค้ดจากข้อความ
    assert not re.search(r"\son[a-z]+\s*=", CODE)


def test_menu_keeps_the_safety_way_out_first():
    # คนที่เปิดเมนูตอนไม่ปลอดภัยต้องเห็นทางออกก่อนอย่างอื่น
    sos = NAV.index("kdn-now', t('ไม่ปลอดภัยตอนนี้")
    first_group = NAV.index("GROUPS.forEach")
    assert sos < first_group


def test_menu_is_keyboard_and_screen_reader_friendly():
    for needle in ("aria-modal", "aria-expanded", "aria-controls", "aria-current", "'Escape'", "focus-visible"):
        assert needle in NAV, needle


def test_home_page_opens_the_same_menu():
    # หน้าแรกมีแถบของแอปเองอยู่แล้ว จึงไม่วาดแถบซ้ำ แต่ปุ่ม "หน้าทั้งหมด" ในแถบข้างเปิดเมนูเดียวกัน
    html = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
    assert '<script src="/static/kd_nav.js" data-mode="none" defer></script>' in html
    assert "data-kdnav-open" in html and "data-kdnav-open" in NAV


def test_page_styles_cannot_stretch_or_hide_the_bar():
    # หน้าโรคไตมี button{width:100%} ทำให้ปุ่มเมนูยืดเต็มแถบ และ KING DIADEM ตกบรรทัด (เห็นบนจอจริง 14 ธ.ค.)
    # บางหน้ามี span{display:none} หรือ *{animation} — เมนูต้องตั้งค่าของตัวเองทับไว้
    for needle in ("width:auto;height:auto;margin:0;white-space:nowrap", ".kdn span{display:inline-block", "animation:none"):
        assert needle in CODE, needle


def test_page_nav_rules_cannot_squash_the_menu_sheet():
    # หน้ารายงานตั้ง nav{position:sticky;height:56px} ไว้ เมนูเลยถูกบีบเหลือแถบเดียว (เห็นบนจอจริง 14 ธ.ค.)
    rule = re.search(r"\.kdn-sheet nav,[^{]*\{([^}]*)\}", CODE.replace("',\n    '", "")).group(1)
    for need in ("position:static", "height:auto", "max-height:none", "backdrop-filter:none"):
        assert need in rule, need


def test_bar_stays_on_top_when_the_page_body_is_a_row():
    # กระเป๋าเครดิตจัด body เป็น flex แนวนอน แถบเลยกลายเป็นคอลัมน์ครึ่งจอ (เห็นบนจอจริง 14 ธ.ค.)
    wallet = (ROOT / "static" / "wallet.html").read_text(encoding="utf-8")
    assert re.search(r"body \{ display:flex;", wallet), "ถ้ากระเป๋าเครดิตเลิกใช้ flex แล้ว ลบเทสต์ข้อนี้ได้"
    assert "kdn-fixed" in CODE and "getComputedStyle(document.body)" in CODE
    assert re.search(r"\.kdn-bar\.kdn-fixed\{position:fixed;left:0;right:0;top:0\}", CODE)


_CSS_RULE = re.compile(r"([^{}]+)\{([^{}]*)\}")


def test_page_headers_sit_below_the_shared_bar():
    # หน้าไหนมีแถบหัวของตัวเองติดบนสุด (fixed/sticky top:0) ต้องเลื่อนลงใต้แถบกลาง ไม่งั้นถูกบัง (จดหมาย: ปุ่ม ไทย/EN หาย)
    for f in list(PAGES.values()) + EXTRA:
        if f in FULLSCREEN:
            continue
        src = (ROOT / f).read_text(encoding="utf-8")
        css = re.sub(r"/\*.*?\*/", "", "".join(re.findall(r"<style[^>]*>(.*?)</style>", src, re.S)), flags=re.S)
        heads = [sel.strip() for sel, body in _CSS_RULE.findall(css)
                 if re.search(r"position:\s*(fixed|sticky)", body) and re.search(r"(^|;|\s)top:\s*0\b", body)
                 and "inset" not in body and "kdn-on" not in sel]
        if heads:
            assert re.search(r"body\.kdn-on[^{]*\{[^}]*top:\s*52px", css), f"{f}: {heads} ต้องมี body.kdn-on … top: 52px"
