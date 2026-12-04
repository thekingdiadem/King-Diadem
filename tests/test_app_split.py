"""แยก app.py เป็นไฟล์ย่อย (core/http_guard · core/site_pages · core/guides_world) ต้องไม่ทำให้ URL หายหรือซ้ำ

ถ้าย้ายแล้วลืมลบของเดิม URL เดียวกันจะถูกลงทะเบียนสองครั้ง — ตัวที่สองเงียบหายไม่มีใครเห็น
"""
from collections import Counter

from starlette.routing import Route

from tests._routes import all_routes

MOVED = ["/robots.txt", "/sitemap.xml", "/privacy", "/terms", "/refund", "/support", "/.well-known/assetlinks.json",
         "/survival", "/pregnancy", "/api/survival", "/api/hazards", "/api/quakes", "/api/choice-lab"]


def _routes(app_module):
    return [(m, r.path) for r in all_routes(app_module.app) if isinstance(r, Route) for m in (r.methods or [])]


def test_no_url_is_registered_twice(app_module):
    dup = [k for k, n in Counter(_routes(app_module)).items() if n > 1]
    assert not dup, dup


def test_helper_sees_routes_inside_included_routers(app_module):
    """FastAPI 0.143 ไม่กางเส้นทางของ include_router ลง app.routes — ตัวช่วยต้องมองเห็น"""
    direct = {r.path for r in app_module.app.routes if isinstance(r, Route)}
    assert "/robots.txt" not in direct
    assert "/robots.txt" in {r.path for r in all_routes(app_module.app) if isinstance(r, Route)}


def test_every_moved_page_is_still_served(app_module):
    paths = {p for _, p in _routes(app_module)}
    assert not [p for p in MOVED if p not in paths]
