"""ขั้นที่ 5 ของการจัดหน้า (17 ธ.ค.): สิ่งเดียวกันไม่ขึ้นซ้ำสองที่บนจอเดียว

- ท้ายแถบข้างไม่ทำลิงก์ภัยใกล้ตัว/ราคาอาหารซ้ำ เพราะอยู่ในแท็บเครื่องมือและเมนูหน้าทั้งหมดแล้ว
- แท็บระบบโชว์ commit ที่ป้ายจุดสีที่เดียว
- หน้าปัด 5 วงบนมือถือเรียง 3 + 2 เต็มแถว ไม่มีวงไหนค้างอยู่วงเดียว
"""
import re
from pathlib import Path

STATIC = Path(__file__).resolve().parent.parent / "static"
HTML = (STATIC / "index.html").read_text(encoding="utf-8")
CSS = (STATIC / "app.css").read_text(encoding="utf-8")
JS = (STATIC / "app.js").read_text(encoding="utf-8")
NAV = (STATIC / "kd_nav.js").read_text(encoding="utf-8")


def _sidebar():
    return HTML[HTML.index('<aside id="sidebar"'):HTML.index("</aside>")]


def test_sidebar_footer_does_not_repeat_tool_pages():
    foot = re.search(r'<div class="legal-links">(.*?)</div>', _sidebar()).group(1)
    assert 'href="/nearby"' not in foot and 'href="/food"' not in foot
    for path in ("/support", "/privacy", "/terms"):        # หน้าช่วยเหลือกับกฎยังอยู่
        assert f'href="{path}"' in foot


def test_tool_pages_still_reachable_from_the_app():
    assert '<a class="tool-tile" href="/nearby">' in HTML
    assert "['/nearby'," in NAV                              # เมนูหน้าทั้งหมด
    assert "data-kdnav-open" in _sidebar()


def test_empty_food_page_is_hidden_until_prices_arrive():
    """18 ธ.ค. 2569 เจ้าของโปรเจกต์เลือก "ซ่อนหน้าไว้ก่อน": หน้าราคาอาหารยังไม่มีราคาเลย
    เพราะเว็บกรมการค้าภายในตอบแค่เครื่องในไทย และยังไม่มีเครื่องในไทยส่งราคามา
    ปุ่มในแท็บเครื่องมือ เมนูกลาง และลิงก์ท้ายการ์ดราคาอาหารโลกจึงไม่พาไปหน้าว่าง
    ส่วนหน้า /food กับไฟล์ยังอยู่ครบ เอากลับได้ตามวิธีใน docs/FOOD_PRICES.md"""
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    assert 'href="/food"' not in HTML
    assert "['/food'," not in NAV
    js = (root / "static" / "app.js").read_text(encoding="utf-8")
    world = js[js.index("function worldCard(r)"):js.index("function nearbyOffer()")]
    assert 'href="/food"' not in world
    assert (root / "static" / "food.html").exists() and (root / "static" / "food.js").exists()
    assert "ซ่อนไว้ก่อน" in (root / "docs" / "FOOD_PRICES.md").read_text(encoding="utf-8")


def test_system_tab_shows_commit_once():
    assert 'id="sys-commit"' not in HTML
    assert "#sys-commit" not in JS
    assert "pill.innerHTML = '<i></i>' + (MAP.commit ?" in JS
    assert "if(mapLive && MAP.built_at) pill.title += ' · ' + MAP.built_at;" in JS
    hero = HTML[HTML.index('<div class="sys-hero">'):HTML.index('<div class="stats gauges"')]
    assert 'id="to-sys-universe"' in hero and 'href="/architecture"' in hero


def test_gauges_fill_rows_on_phones():
    assert ".stats.gauges{display:grid;grid-template-columns:repeat(5,minmax(0,1fr))" in CSS
    m = re.search(r"@media \(max-width:640px\)\{\.stats\.gauges\{grid-template-columns:repeat\(6,minmax\(0,1fr\)\)\}"
                  r"\.stats\.gauges \.gauge\{grid-column:span 2\}\.stats\.gauges \.gauge:nth-child\(n\+4\)\{grid-column:span 3\}\}", CSS)
    assert m
    assert "auto-fit,minmax(96px,1fr)" not in CSS
    # ยังเป็น 5 วงเหมือนเดิม: 3 วงแรกกว้าง 2 ช่อง (= 6) · 2 วงหลังกว้าง 3 ช่อง (= 6)
    assert JS.count("ring(") >= 5 and "ring(fixed, F.length, 'ไฟล์ที่ซ่อมรอยรั่วแล้ว', 'ok')" in JS
