"""
core/site_pages.py — หน้าสาธารณะที่ไม่ต้องรู้จักส่วนอื่นของระบบ:
robots.txt · sitemap.xml · นโยบาย/ข้อกำหนด/คืนเงิน/ติดต่อ · Digital Asset Links ของแอป Android (TWA)

แยกออกจาก app.py ให้ไฟล์หลักเล็กลง · app.py include router นี้ ณ ตำแหน่งเดิม และ import ชื่อเดิมกลับ
(เช่น app.SUPPORT_EMAIL) — URL และเนื้อหาที่ผู้ใช้/Google เห็นเหมือนเดิมทุกอย่าง
"""
import os

from fastapi import APIRouter
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, Response

router = APIRouter()

_PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "https://king-diadem.onrender.com").rstrip("/")

def _public_url(path: str) -> str:
    return _PUBLIC_BASE_URL + path


# ── ให้ Google เจอหน้าเว็บ (SEO) ─────────────────────────────────────────
# robots.txt บอกว่าหน้าไหนให้เก็บ · หน้าส่วนตัว (API บัญชี รายงานที่แชร์) ห้ามเก็บ
# sitemap.xml บอก Google ว่ามีหน้าสาธารณะอะไรบ้าง — เดิมไม่มีทั้งสองไฟล์
# /food ซ่อนไว้ก่อน 18 ธ.ค. 2569 (ยังไม่มีราคา) · วิธีเอากลับอยู่ใน docs/FOOD_PRICES.md
SITEMAP_PAGES = [("/", "1.0", "daily"), ("/safe", "0.9", "monthly"), ("/filmed", "0.8", "monthly"), ("/lost", "0.8", "monthly"), ("/guide", "0.8", "weekly"), ("/learn", "0.8", "weekly"), ("/survival", "0.9", "weekly"), ("/nearby", "0.8", "daily"), ("/ask", "0.7", "weekly"), ("/kidney", "0.9", "monthly"),
                 ("/sky", "0.9", "daily"), ("/pregnancy", "0.8", "monthly"), ("/universe", "0.8", "weekly"), ("/equations", "0.8", "monthly"),
                 ("/proof", "0.8", "weekly"), ("/power", "0.8", "weekly"), ("/architecture", "0.6", "weekly"), ("/circuit", "0.6", "weekly"), ("/saturn", "0.5", "monthly"), ("/static/planets.html", "0.6", "monthly"), ("/give", "0.5", "monthly"), ("/letter", "0.6", "monthly"), ("/ideas", "0.7", "monthly"), ("/support", "0.5", "monthly"),
                 ("/privacy", "0.3", "yearly"), ("/terms", "0.3", "yearly"), ("/refund", "0.3", "yearly")]
_ROBOTS_BLOCK = ["/api/", "/report/", "/auth/", "/login", "/me", "/dashboard", "/wallet", "/credits", "/static/login.html",
                 "/static/register.html", "/static/report.html"]


@router.api_route("/robots.txt", methods=["GET", "HEAD"])      # HEAD: เครื่องมือตรวจบางตัวถามแบบนี้ก่อน เดิมได้ 405
def robots_txt():
    lines = ["User-agent: *", "Allow: /"] + [f"Disallow: {p}" for p in _ROBOTS_BLOCK] + ["", f"Sitemap: {_public_url('/sitemap.xml')}", ""]
    return PlainTextResponse("\n".join(lines))

@router.api_route("/sitemap.xml", methods=["GET", "HEAD"])
def sitemap_xml():
    from core import seo_langs as _seo
    urls = _seo.sitemap_home(_public_url("").rstrip("/"))      # หน้าแรกทุกภาษา + hreflang
    urls += "".join(f"<url><loc>{_public_url(p)}</loc><changefreq>{f}</changefreq><priority>{pr}</priority></url>"
                    for p, pr, f in SITEMAP_PAGES if p not in ("/", "/survival", "/ideas"))
    # คู่มือเอาชีวิตรอดมีฉบับไทยและอังกฤษจริง (core/survival_page.py) — บอกทั้งสองภาษา
    surv = "".join(f'<xhtml:link rel="alternate" hreflang="{lg}" href="{_public_url(u)}"/>'
                   for lg, u in (("th", "/survival"), ("en", "/survival?lang=en"), ("x-default", "/survival?lang=en")))
    urls += "".join(f"<url><loc>{_public_url(u)}</loc>{surv}<changefreq>weekly</changefreq><priority>0.9</priority></url>"
                    for u in ("/survival", "/survival?lang=en"))
    # หลักคิดที่อ่านแยกได้ มีสองภาษาจริงเหมือนกัน (core/ideas_page.py)
    idea = "".join(f'<xhtml:link rel="alternate" hreflang="{lg}" href="{_public_url(u)}"/>'
                   for lg, u in (("th", "/ideas"), ("en", "/ideas?lang=en"), ("x-default", "/ideas?lang=en")))
    urls += "".join(f"<url><loc>{_public_url(u)}</loc>{idea}<changefreq>monthly</changefreq><priority>0.7</priority></url>"
                    for u in ("/ideas", "/ideas?lang=en"))
    xml = ('<?xml version="1.0" encoding="UTF-8"?>'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
           f'{urls}</urlset>')
    return Response(xml, media_type="application/xml")


# ── นโยบายความเป็นส่วนตัว / ข้อกำหนดการใช้งาน (PDPA · Play Store ต้องมี) ─────────────
# อีเมลติดต่อตั้งใน Render ได้ (SUPPORT_EMAIL) — เปลี่ยนเป็น support@โดเมน ทีหลังได้โดยไม่ต้องแก้โค้ด
SUPPORT_EMAIL = os.getenv("SUPPORT_EMAIL", "thekingdiadem@gmail.com").strip()
OPERATOR_NAME = os.getenv("OPERATOR_NAME", "นิธิกร บุญสร้าง").strip()
OPERATOR_NAME_EN = os.getenv("OPERATOR_NAME_EN", "").strip() or OPERATOR_NAME

def _legal_page(name: str) -> HTMLResponse:
    from html import escape
    html = open(f"static/{name}.html", encoding="utf-8").read()
    for k, v in (("{{SUPPORT_EMAIL}}", SUPPORT_EMAIL), ("{{OPERATOR_EN}}", OPERATOR_NAME_EN), ("{{OPERATOR}}", OPERATOR_NAME)):
        html = html.replace(k, escape(v))
    return HTMLResponse(html)

@router.get("/privacy")
async def privacy_page():
    return _legal_page("privacy")

@router.get("/terms")
async def terms_page():
    return _legal_page("terms")

@router.get("/refund")
async def refund_page():
    return _legal_page("refund")

@router.get("/support")
async def support_page():
    return _legal_page("support")

# ── แอป Android แบบ TWA (Trusted Web Activity) ─────────────────────────────────
# Play Store ห่อเว็บนี้เป็นแอปได้ ถ้าโดเมนยืนยันว่าแอปนั้นเป็นของเรา (Digital Asset Links)
# ตั้งใน Render: TWA_PACKAGE (เช่น com.kingdiadem.app) + TWA_SHA256 (ลายนิ้วมือใบรับรองเซ็นแอป คั่นหลายอันด้วย ,)
# ไม่ได้ตั้ง = รายการว่าง (ยังไม่ผูกแอปไหน) — ลายนิ้วมือเป็นข้อมูลสาธารณะ ไม่ใช่ความลับ
@router.get("/.well-known/assetlinks.json")
async def asset_links():
    pkg = os.getenv("TWA_PACKAGE", "").strip()
    fps = [f.strip().upper() for f in os.getenv("TWA_SHA256", "").split(",") if f.strip()]
    if not pkg or not fps:
        return JSONResponse([])
    return JSONResponse([{"relation": ["delegate_permission/common.handle_all_urls"],
                          "target": {"namespace": "android_app", "package_name": pkg, "sha256_cert_fingerprints": fps}}])

