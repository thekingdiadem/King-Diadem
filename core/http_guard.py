"""
core/http_guard.py — ด่านแรกของทุกคำขอ: จำกัดขนาด body + security headers (CSP ฯลฯ)

แยกออกมาจาก app.py (เดิมยาว 4,500+ บรรทัด) ให้อ่านและดูแลง่ายขึ้น — ไม่พึ่งส่วนอื่นของระบบ
app.py ยัง import ชื่อเดิมทั้งหมดกลับไป (เช่น A._INLINE_SCRIPT) จึงไม่มีอะไรต้องเปลี่ยนตาม
"""
import json
import os
import re

from starlette.exceptions import HTTPException as _StarletteHTTPException

from core.page_lang import ENGLISH_PAGES, english

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # รากของ repo (ที่เดียวกับ app.py)


# ── ขนาดคำขอ + security headers ───────────────────────────────────
# เดิมไม่จำกัดขนาด body: JSON ก้อนเดียว ~20MB กินหน่วยความจำ ~700MB (parse ทั้งก้อนก่อนถึงโค้ดเรา)
# เซิร์ฟเวอร์มี worker เดียว → คำขอเดียวทำทุกคนล่ม · ตัดตั้งแต่ Content-Length และนับไบต์ที่สตรีมเข้ามาจริง
_BODY_LIMIT_DEFAULT = 256 * 1024
_BODY_LIMITS = {
    "/analyze-image":   11 * 1024 * 1024,   # รูปสูงสุด 10MB + ส่วนหัว multipart
    "/api/chat-state":   3 * 1024 * 1024,   # สถานะแชตจำกัด 2MB หลัง serialize
    "/webhook/stripe":   1024 * 1024,
}
# ── CSP: hash ของสคริปต์ในไฟล์ HTML ────────────────────────────────
# เดิม script-src มี 'unsafe-inline' — ถ้ามีจุดไหนหลุดให้ข้อความกลายเป็น <script> หรือ onerror="..."
# เบราว์เซอร์จะรันทันที · ตอนนี้คำนวณ sha256 ของสคริปต์ทุกตัวที่เราเขียนไว้ในไฟล์ตอนเปิดเซิร์ฟเวอร์
# แก้ไฟล์แล้ว deploy ใหม่ hash ก็คำนวณใหม่เอง (ไม่ต้องแก้มือ) · <script type="application/json"> ไม่ใช่โค้ด ไม่ต้องใส่
_INLINE_SCRIPT = re.compile(r"<script\b(?![^>]*\bsrc\s*=)([^>]*)>(.*?)</script\s*>", re.S | re.I)
_JS_TYPES = ("", "text/javascript", "application/javascript", "module")

def _inline_script_hashes(root: str = _ROOT) -> list:
    import base64, glob, hashlib
    out, pages = set(), [english(name) for name in ENGLISH_PAGES]      # ฉบับอังกฤษสร้างตอนเสิร์ฟ ข้อความในสคริปต์ต่างจากไฟล์ hash จึงคนละตัว
    for path in sorted(set(glob.glob(os.path.join(root, "*.html")) + glob.glob(os.path.join(root, "static", "**", "*.html"), recursive=True))):
        try:
            pages.append(open(path, encoding="utf-8").read())
        except OSError:
            continue
    for text in pages:
        for m in _INLINE_SCRIPT.finditer(text):
            t = re.search(r"\btype\s*=\s*[\"']?([^\"'\s>]+)", m.group(1), re.I)
            if (t.group(1).lower() if t else "") not in _JS_TYPES:
                continue
            digest = hashlib.sha256(m.group(2).encode("utf-8")).digest()
            out.add("'sha256-" + base64.b64encode(digest).decode() + "'")
    return sorted(out)

_CSP_SCRIPT = ("script-src 'self' " + " ".join(_inline_script_hashes())).strip().encode()

_SECURITY_HEADERS = [
    (b"x-content-type-options", b"nosniff"),
    (b"referrer-policy", b"strict-origin-when-cross-origin"),
    (b"x-frame-options", b"DENY"),          # ห้ามฝังใน iframe — กัน clickjacking (ยกเว้นมุมมองดาว 3 หน้า ฝังได้เฉพาะเว็บเรา ดู _EMBEDDABLE)
    # บังคับ HTTPS หนึ่งปี — กันคนในเครือข่ายเดียวกัน (Wi-Fi สาธารณะ) ดักคุกกี้ตอนพิมพ์ http://
    (b"strict-transport-security", b"max-age=31536000; includeSubDomains"),
    # ไม่มีหน้าไหนใช้กล้อง ไมค์ หรือการชำระเงินในเบราว์เซอร์ (Stripe เปิดหน้าของ Stripe เอง)
    # ตำแหน่ง: อนุญาตเฉพาะหน้าของเราเอง (self) — หน้าฉุกเฉิน /safe ต้องส่งตำแหน่งให้คนที่ไว้ใจ และ /sky ใช้หาฟ้าตรงที่ยืน
    # (เดิม geolocation=() บล็อกทุกหน้า ปุ่มตำแหน่งของ /sky จึงใช้ไม่ได้มาตลอด) · เบราว์เซอร์ยังถามผู้ใช้ก่อนทุกครั้ง
    (b"permissions-policy", b"camera=(), microphone=(self), geolocation=(self), payment=(), usb=()"),
    # สคริปต์/การเชื่อมต่อได้เฉพาะจากเว็บเราเอง — ถ้ามีข้อความแปลกหลุดเข้าหน้าเว็บ ก็ส่งข้อมูลผู้ใช้ออกไปเว็บอื่นไม่ได้
    # สคริปต์ในไฟล์ HTML ทำงานได้เฉพาะตัวที่ hash ตรง (_CSP_SCRIPT) — ไม่มี 'unsafe-inline' แล้ว
    # สคริปต์ที่ถูกแทรกเข้ามาทีหลัง (XSS) และ handler ที่เขียนในแท็ก จึงไม่ทำงาน · ฟอนต์จาก Google Fonts เท่านั้น
    # tiles.openfreemap.org: ข้อมูลแผนที่เมืองตอนซูมลงลึกในหน้า Universe — อ่านอย่างเดียว ไม่ส่งข้อมูลผู้ใช้ออกไป
    # gibs.earthdata.nasa.gov: ภาพถ่ายดาวเทียม NASA Blue Marble (สาธารณสมบัติ) เป็นพื้นแผนที่ตอนมองไกล — อ่านอย่างเดียว
    # tiles.maps.eox.at: ภาพดาวเทียม Sentinel-2 cloudless ปี 2016 (CC BY 4.0) ตอนซูมถึงระดับเมือง — อ่านอย่างเดียว
    # s3.amazonaws.com: ข้อมูลความสูงภูมิประเทศ (AWS Terrain Tiles · ข้อมูลเปิด) ของแผนที่เดียวกัน — อ่านอย่างเดียว
    (b"content-security-policy",
     b"default-src 'self'; " + _CSP_SCRIPT + b"; "
     b"style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' data: https://fonts.gstatic.com; "
     b"img-src 'self' data: blob: https://s3.amazonaws.com; connect-src 'self' https://tiles.openfreemap.org https://s3.amazonaws.com https://gibs.earthdata.nasa.gov https://tiles.maps.eox.at; "
     b"worker-src 'self'; manifest-src 'self'; "
     b"object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'"),
]

# หน้าที่แท็บจักรวาลฝังเป็นมุมมองดาว (บ้านหลังเดียว ขั้นที่ 3) — ยอมให้ฝังได้เฉพาะในเว็บเราเอง (SAMEORIGIN · frame-ancestors 'self')
# หน้าอื่นทั้งหมดยังห้ามฝังเหมือนเดิม (DENY · 'none') · เว็บอื่นเอา 3 หน้านี้ไปฝังเพื่อหลอกให้กดยังทำไม่ได้
_EMBEDDABLE = frozenset({"/saturn", "/static/black_saturn.html", "/sky", "/static/sky.html", "/static/planets.html"})


def _embed_version(k: bytes, v: bytes) -> bytes:
    if k == b"x-frame-options":
        return b"SAMEORIGIN"
    if k == b"content-security-policy":
        return v.replace(b"frame-ancestors 'none'", b"frame-ancestors 'self'")
    return v


_EMBED_HEADERS = [(k, _embed_version(k, v)) for k, v in _SECURITY_HEADERS]


def _headers_for(path: str):
    return _EMBED_HEADERS if path.rstrip("/") in _EMBEDDABLE else _SECURITY_HEADERS


def _body_limit(path: str) -> int:
    return _BODY_LIMITS.get(path.rstrip("/") or "/", _BODY_LIMIT_DEFAULT)


# ── แคชไฟล์หลักของหน้าแรก: ?v=<hash เนื้อไฟล์> ─────────────────
# เดิมเปิดแอปทุกครั้งเบราว์เซอร์ต้องถามเซิร์ฟเวอร์ว่า app.js/app.css เปลี่ยนไหม (no-cache → 304)
# บนเน็ตมือถือช้า แค่การถามไปกลับก็หลายร้อยมิลลิวินาที · ตอนนี้ลิงก์มีเลขเวอร์ชันจากเนื้อไฟล์
# ไฟล์เปลี่ยน = ลิงก์เปลี่ยน → เบราว์เซอร์เก็บไว้ได้นาน (immutable) โดยไม่ค้างตัวเก่า
_VERSIONED = ("app.css", "app.js", "i18n.js")
_VERSIONS: dict = {}


def asset_version(name: str, root: str = _ROOT) -> str:
    if name not in _VERSIONS:
        import hashlib
        try:
            with open(os.path.join(root, "static", name), "rb") as f:
                _VERSIONS[name] = hashlib.sha256(f.read()).hexdigest()[:10]
        except OSError:
            _VERSIONS[name] = ""
    return _VERSIONS[name]


def versioned_assets(html: str) -> str:
    """เติม ?v= ให้ลิงก์ไฟล์หลักในหน้า (ไม่แตะไฟล์ต้นฉบับ — ทำตอนเสิร์ฟ)"""
    for n in _VERSIONED:
        v = asset_version(n)
        if v:
            html = html.replace(f'"/static/{n}"', f'"/static/{n}?v={v}"')
    return html


class BodyLimitMiddleware:
    """ASGI ล้วน (ไม่ห่อ body ทั้งก้อน) — เกินขนาด = 413 ก่อนอ่าน/parse · เติม security headers ทุกคำตอบ"""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        started = False

        async def send_with_headers(message):
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
                have = {k.lower() for k, _ in message.get("headers", [])}
                path = scope.get("path", "")
                extra = [(k, v) for k, v in _headers_for(path) if k not in have]
                # หน้าแรกแยกเป็น index.html + app.css + app.js — ให้เบราว์เซอร์เช็กเวอร์ชันทุกครั้ง (ได้ 304 ถ้าไม่เปลี่ยน)
                # กัน deploy ใหม่แล้วได้ index.html ใหม่คู่ app.js เก่าที่ค้างในแคช
                if path.startswith("/static/") and b"cache-control" not in have:
                    if scope.get("query_string", b"").startswith(b"v=") and path.endswith((".js", ".css")):
                        extra.append((b"cache-control", b"public, max-age=31536000, immutable"))
                    elif path.endswith((".js", ".css", ".html")):
                        extra.append((b"cache-control", b"no-cache"))
                message = {**message, "headers": list(message.get("headers", [])) + extra}
            await send(message)

        limit = _body_limit(scope.get("path", ""))
        cl = next((v for k, v in scope.get("headers", []) if k == b"content-length"), None)
        if cl is not None and (not cl.isdigit() or int(cl) > limit):
            return await _too_large(send_with_headers)

        seen = 0

        async def limited_receive():
            nonlocal seen
            message = await receive()
            if message["type"] == "http.request":
                seen += len(message.get("body", b""))
                if seen > limit:
                    raise _BodyTooLarge()
            return message

        try:
            await self.app(scope, limited_receive, send_with_headers)
        except _BodyTooLarge:
            if not started:
                await _too_large(send_with_headers)


class _BodyTooLarge(_StarletteHTTPException):
    def __init__(self):
        super().__init__(status_code=413, detail="request body too large")


async def _too_large(send):
    body = json.dumps({"error": "ข้อมูลที่ส่งมาใหญ่เกินไปค่ะ"}, ensure_ascii=False).encode()
    await send({"type": "http.response.start", "status": 413,
                "headers": [(b"content-type", b"application/json; charset=utf-8"),
                            (b"content-length", str(len(body)).encode())]})
    await send({"type": "http.response.body", "body": body})
