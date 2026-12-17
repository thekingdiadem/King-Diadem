"""ขั้นที่ 4 ของการจัดหน้าให้เป็นระบบเดียว — คู่มือเอาชีวิตรอดกับคู่มือคุณแม่ยาวจนต้องเลื่อนนาน
ตอนนี้ส่วนรองแตะเปิดปิดได้ด้วย <details> ของเบราว์เซอร์ (ยังไม่มีสคริปต์) แต่ข้อที่ช่วยชีวิตไม่ถูกพับเลย"""
import re

from core.pregnancy_guide import GUIDE
from core.pregnancy_page import URGENT, render as render_preg
from core.survival_guide import public
from core.survival_page import _CSS, render as render_surv


def _section(html, key):
    m = re.search(rf'<section class="card" id="{key}"[^>]*>(.*?)</section>', html, re.S)
    assert m, key
    return m.group(1)


def test_survival_keeps_the_life_saving_steps_open_and_folds_the_rest():
    for lang in ("th", "en"):
        html = render_surv(lang)
        for h in public(lang)["hazards"]:
            body = _section(html, h["key"])
            i, j = body.index('<ol class="during">'), body.index('<details class="more">')
            assert i < j                                         # ขณะเกิด อยู่นอกส่วนที่พับ และมาก่อน
            assert "</details>" in body and "<details open" not in body
        assert html.count('<details class="more">') == len(public(lang)["hazards"])
        assert '<details class="card fold" id="kit">' in html
        assert re.findall(r"<script[^>]*>", html) == ['<script type="application/ld+json">']   # ยังไม่มีสคริปต์ที่รัน


def test_survival_deep_links_still_land_on_each_hazard():
    html = render_surv("th")
    for h in public("th")["hazards"]:
        assert f'<section class="card" id="{h["key"]}"' in html and f'href="#{h["key"]}"' in html
    assert '<section class="card" id="enso"' in html             # แชทส่งลิงก์ /survival#enso


def test_pregnancy_urgent_sections_stay_open():
    html = render_preg()
    assert set(URGENT) == {"danger", "postpartum", "newborn"}
    for k, title, _ in GUIDE:
        if k in URGENT:
            assert f'<section class="card" id="{k}"' in html, k
        else:
            assert f'<details class="card fold" id="{k}"><summary><h2 id="h-{k}">' in html, k
    assert "<script" not in html and "tel:1669" in html and "10 ครั้งใน 2 ชั่วโมง" in html


def test_folds_are_easy_to_tap_and_print_open():
    assert "min-height:44px" in _CSS[_CSS.index("details.more>summary,details.fold>summary{"):]
    assert "details::details-content{content-visibility:visible;display:block}" in _CSS
    assert "@media (prefers-reduced-motion:reduce){details>summary::after{transition:none}}" in _CSS
