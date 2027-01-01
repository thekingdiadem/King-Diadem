"""กดโทรแล้วไม่มีคนรับ ต้องมีทางต่อทันที (static/pickup.js)

เดิมคนกด 1323 แล้วสายไม่มีคนรับ กลับมาหน้าเว็บก็ไม่มีอะไรเปลี่ยน ไม่มีเบอร์ถัดไปให้
พี่คิง: "เอาแบบขนาดเล็กไม่ต้องบังจอผู้ใช้" """
import json
import re
import subprocess
from pathlib import Path

import pytest

from core.hotlines import REGISTRY, all_numbers
from tests._front import i18n_source

ROOT = Path(__file__).resolve().parent.parent
JS = (ROOT / "static/pickup.js").read_text(encoding="utf-8")
CODE = re.sub(r"/\*[\s\S]*?\*/|(?<!:)//[^\n]*", "", JS)          # ตัดคอมเมนต์
PAGES = ["index.html", "safe.html", "filmed.html", "ask.html", "care.html"]
SAM = "021136789"


def _digits(n):
    return re.sub(r"\D", "", n)


def _node(expr):
    """โหลดไฟล์จริงใน node ด้วยหน้าเว็บจำลองที่เล็กที่สุด แล้วอ่านค่า"""
    src = ("global.window={addEventListener(){}};global.document={addEventListener(){},documentElement:{lang:'th'}};"
           f"require({json.dumps(str(ROOT / 'static/pickup.js'))});const P=window.KDPickup;"
           f"process.stdout.write(JSON.stringify({expr}))")
    return json.loads(subprocess.run(["node", "-e", src], capture_output=True, text=True, check=True).stdout)


PLAN = _node("P.plan")


def _next(n, utc):
    return _node(f"P.next({json.dumps(n)}, Date.parse({json.dumps(utc)}))")


def test_every_number_is_in_the_registry():
    known = {_digits(n) for n in all_numbers()}
    used = set(PLAN) | {x for p in PLAN.values() for x in p["next"]} | {p["danger"] for p in PLAN.values() if p.get("danger")}
    assert not used - known, sorted(used - known)


def test_foreign_emergency_number_is_from_the_same_country():
    """เลขเดียวกันใช้คนละเรื่องในคนละประเทศได้ — ถามเฉพาะเบอร์ที่ทุกประเทศที่มีเบอร์นั้นใช้เบอร์ฉุกเฉินเดียวกัน"""
    th = {_digits(ln.number) for ln in REGISTRY["TH"]}
    foreign = [n for n in PLAN if n not in th]
    assert foreign
    for n in foreign:
        homes = [c for c, lines in REGISTRY.items() if n in {_digits(ln.number) for ln in lines}]
        assert homes and not PLAN[n]["next"], n
        for c in homes:
            assert PLAN[n]["danger"] in {ln.number for ln in REGISTRY[c] if ln.kind == "emergency"}, (n, c)


def test_no_number_leads_back_to_itself():
    for n, p in PLAN.items():
        assert n not in p["next"] and n != p.get("danger")


@pytest.mark.parametrize("utc,want", [
    ("2026-12-23T05:00:00Z", SAM),        # 12:00 ไทย สะมาริตันส์เพิ่งเปิด
    ("2026-12-23T14:59:00Z", SAM),        # 21:59
    ("2026-12-23T15:00:00Z", "1300"),     # 22:00 ปิดแล้ว ไม่พาไปเจอสายที่ไม่มีคนรับอีก
    ("2026-12-23T20:00:00Z", "1300"),     # ตี 3
    ("2026-12-23T04:59:00Z", "1300"),     # 11:59 ยังไม่เปิด
])
def test_1323_next_number_answers_at_that_hour(utc, want):
    assert _next("1323", utc) == want


def test_emergency_numbers_back_each_other_up():
    assert _next("1669", "2026-12-23T20:00:00Z") == "191" and _next("191", "2026-12-23T20:00:00Z") == "1669"
    for n in ("1323", SAM):
        assert PLAN[n]["danger"] == "1669"


def test_nothing_is_sent_or_stored():
    """ว่าใครโทรหาสายวิกฤต เป็นเรื่องของเขาคนเดียว"""
    for bad in ("fetch(", "XMLHttpRequest", "sendBeacon", "localStorage", "sessionStorage", "cookie", "indexedDB", "Image(", "/api/", "console."):
        assert bad not in CODE, bad


def test_stays_in_the_page_and_never_floats():
    """ไม่บังจอ: ไม่มี position ลอย ไม่มี dialog ไม่มีแอนิเมชัน · ปุ่มสูง 44px"""
    for bad in ("position:fixed", "position:absolute", "position:sticky", "z-index", "aria-modal", "'dialog'", "alert(", "confirm(", "animation", "transition"):
        assert bad not in CODE, bad
    assert "min-height:44px" in CODE and "'role', 'status'" in CODE


@pytest.mark.parametrize("page", PAGES)
def test_pages_load_it(page):
    html = (ROOT / "static" / page).read_text(encoding="utf-8")
    assert html.count('<script src="/static/pickup.js" defer></script>') == 1
    assert "'/static/pickup.js'" in (ROOT / "static/service-worker.js").read_text(encoding="utf-8")


def test_wording_matches_the_site_dictionary():
    """หน้าแรกแปลจากพจนานุกรมกลาง หน้า /safe ใช้อังกฤษในไฟล์ — สองที่ต้องตรงกัน และทุกข้อความที่ใช้ต้องมีคำแปล"""
    base = dict(re.findall(r"'([^']*[ก-๙][^']*)':\s*\['([^']*)'", i18n_source()))
    en = _node("P.text")
    assert not {k: v for k, v in en.items() if base.get(k) != v}
    used = set(re.findall(r"'([^'\n]*[ก-๙][^'\n]*)'", CODE))
    assert not used - set(en), sorted(used - set(en))
