"""ให้ระบบทักผู้ใช้เองเมื่อเกิดแผ่นดินไหวหรือภัยใหญ่ใกล้ตัว (Web Push) — ขั้นที่ 1 ของแผนแจ้งเตือน

ทำไม: หน้า /nearby เช็กภัยได้เฉพาะตอนผู้ใช้เปิดหน้าไว้ ปิดหน้าแล้วระบบไม่มีทางบอกใครได้เลย
ตอนนี้ผู้ใช้กด "เปิดแจ้งเตือน" ครั้งเดียว ระบบเทียบภัยใหม่กับช่องตำแหน่งของเขาทุกไม่กี่นาที แล้วส่งแจ้งเตือนเข้าเครื่อง

ข้อจำกัดที่ต้องบอกผู้ใช้ตรงๆ (หน้าเว็บบอกไว้แล้ว):
  · แผ่นดินไหวแจ้ง "หลังเกิด" ไม่ใช่เตือนล่วงหน้า — USGS ได้ข้อมูลหลังแรงสั่นเป็นนาที บวกรอบปลุกอีกไม่กี่นาที
  · Render แพ็กเกจฟรีหลับ ตัวปลุกคือ GitHub Actions ทุก 5 นาที (.github/workflows/alerts-tick.yml) ซึ่งช้าได้บางรอบ
  · iPhone ต้อง iOS 16.4 ขึ้นไป และเพิ่มเว็บไว้ที่หน้าโฮมก่อน

หลัก:
  1. ใช้เกณฑ์ภัยชุดเดียวกับหน้า /nearby (core/geo_risk.from_quakes / from_gdacs) — ไม่ตั้งเกณฑ์ใหม่แยก
     แผ่นดินไหว: แจ้งเมื่อถึงระดับ "เฝ้าดู" ขึ้นไป (คือระยะที่คนรู้สึกได้) และเกิดไม่เกิน 60 นาที
     พายุ น้ำท่วม ไฟป่า ภูเขาไฟ (GDACS): แจ้งเมื่อถึงระดับ "ระวัง" ขึ้นไปเท่านั้น ไม่ส่งระดับเขียวให้รำคาญ
  2. เก็บน้อยที่สุด: ช่อง 0.1° (~11 กม.) + ที่อยู่สำหรับส่ง (endpoint ของ Google/Apple/Mozilla) + ภาษา
     ไม่ผูกกับบัญชีหรืออีเมล ไม่เก็บพิกัดละเอียด · กดปิดเมื่อไหร่ลบแถวทิ้งทันที · เครื่องเลิกรับ (404/410) ลบเอง
  3. ส่งเหตุเดียวกันซ้ำไม่ได้ (push_sent) · รอบละไม่เกิน 1 ข้อความต่อเครื่อง ไม่ถล่มเครื่องผู้ใช้
  4. ส่งได้เฉพาะ endpoint ของบริการแจ้งเตือนจริง (PUSH_HOSTS) — กันคนส่ง URL อื่นมาให้เซิร์ฟเวอร์ยิงแทน (SSRF)
  5. ไม่ต้องตั้งค่าอะไรเพิ่ม: กุญแจ VAPID สร้างเองครั้งแรกแล้วเก็บในฐานข้อมูล (Turso อยู่ข้าม deploy)
     ตั้ง VAPID_PRIVATE_KEY เองก็ได้ · PUSH_ALERTS=off ปิดทั้งระบบ
  6. ข้อความแจ้งเตือนเป็นแม่แบบตายตัว (ไม่ใช้ AI) ผลเหมือนเดิมทุกครั้งเมื่อข้อมูลเข้าเหมือนเดิม — ทดสอบได้

ขั้นที่ 2: ฝุ่น PM2.5 กับอากาศร้อนจัด (พยากรณ์ 24 ชม. ข้างหน้าจาก Open-Meteo · ฟรี ไม่ต้องมี key)
  · เกณฑ์ชุดเดียวกับหน้า /nearby (core/geo_risk.from_air / from_weather) แต่ส่งเฉพาะระดับ "ระวัง" ขึ้นไป
      ฝุ่น: PM2.5 เฉลี่ย 24 ชม. เกิน 75 µg/m³ (ระดับแดงของกรมควบคุมมลพิษ) — ระดับส้ม (> 37.5) ไม่ส่ง
            เพราะหน้าแล้งภาคเหนือและกรุงเทพฯ เกินส้มเกือบทุกวัน ถ้าส่งทุกวันคนจะปิดแจ้งเตือนทิ้งทั้งหมด
      ร้อน: อุณหภูมิที่ร่างกายรู้สึก 42°C ขึ้นไป (ช่วง "อันตราย" ของกรมอุตุนิยมวิทยา)
  · เช็กแต่ละช่องตำแหน่งไม่เกินทุก 3 ชม. (WEATHER_EVERY) · รอบละไม่เกิน WEATHER_MAX_CELLS ช่อง ช่องที่รอนานสุดก่อน
  · ส่งเฉพาะกลางวันตามเวลาท้องถิ่นโดยประมาณจากลองจิจูด (07–21 น.) — เป็นพยากรณ์ ไม่เร่งด่วนถึงขั้นปลุกตอนตี 3
  · วันละครั้งต่อชนิดต่อเครื่อง (ตามวันท้องถิ่น) · ส่งซ้ำได้อีกครั้งเฉพาะเมื่อระดับขึ้นเป็น "อันตราย"
  · ภัยที่เกิดแล้ว (แผ่นดินไหว สึนามิ ภัยจาก GDACS) มาก่อนพยากรณ์เสมอ ไม่ว่าระดับไหน
  · ผู้ที่เปิดแจ้งเตือนก่อนขั้นนี้ยังได้แค่แผ่นดินไหว/ภัยใหญ่ตามที่ตกลงไว้ — กด "ใช้ตำแหน่งนี้แทน" อีกครั้งจึงได้ฝุ่นและร้อนด้วย

การเข้ารหัสตาม RFC 8291 (aes128gcm) + ลายเซ็น VAPID ตาม RFC 8292 เขียนเองด้วย cryptography ที่มีอยู่แล้ว
ไม่เพิ่มไลบรารีใหม่ (pywebpush ดึง aiohttp requests http-ece py-vapid มาด้วย — build บน Render ฟรีช้าลง)
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import struct
import threading
import time
from concurrent.futures import ThreadPoolExecutor, wait
from urllib.parse import urlsplit

ENABLED = os.getenv("PUSH_ALERTS", "on").strip().lower() not in ("off", "0", "false", "no")
CONTACT = os.getenv("PUSH_CONTACT", "https://king-diadem.onrender.com").strip()   # RFC 8292: mailto: หรือ https:
KINDS = ("quake", "hazard", "haze", "heat", "rain")
EVENT_KINDS = ("quake", "hazard")           # เกิดแล้ว — ส่งทันที
FORECAST_KINDS = ("haze", "heat", "rain")   # พยากรณ์ — ส่งกลางวัน วันละครั้ง
LANGS = ("th", "en", "ja", "zh", "ko", "es", "vi", "my", "lo", "km", "hi", "id", "ar")
QUAKE_MAX_MIN = 60          # แผ่นดินไหวเก่ากว่านี้ไม่แจ้ง (ผู้ใช้รู้แล้ว หรือไม่ได้รู้สึก)
TICK_MIN_GAP = 60           # รอบปลุกถี่กว่านี้ข้ามไป (ใครยิง /api/push/tick รัวๆ ก็แค่ได้คำตอบ "เร็วไป")
MAX_SUBS = 20000            # กันฐานข้อมูลถูกยัดแถวขยะ
SENT_KEEP_DAYS = 14
SEND_TIMEOUT = 6.0
TTL_SEC = 3600              # บริการแจ้งเตือนเก็บข้อความไว้รอเครื่องเปิดได้ไม่เกิน 1 ชม. — เก่ากว่านั้นไม่มีประโยชน์
RECORD_SIZE = 4096
WEATHER_EVERY = 3 * 3600    # ช่องเดียวกันเช็กพยากรณ์ไม่ถี่กว่านี้ (แหล่งข้อมูลฟรี ใช้ให้พอดี)
WEATHER_RETRY = 15 * 60     # ดึงไม่ได้ ลองใหม่เร็วกว่านั้น
WEATHER_MAX_CELLS = 100     # รอบละไม่เกินนี้ (ช่องละ 2 คำขอ) — ช่องที่เหลือรอรอบถัดไป
WEATHER_BUDGET = 40.0       # วินาที — ตัวปลุกบน GitHub รอได้ 150 วินาที ส่วนที่เหลือเก็บไว้ส่งข้อความ
DAY_HOURS = (7, 21)         # ส่งพยากรณ์เฉพาะ 07:00–20:59 ตามเวลาท้องถิ่นโดยประมาณ

# บริการแจ้งเตือนของเบราว์เซอร์หลัก (Chrome/Edge/Samsung/Opera ใช้ FCM · Firefox · Safari/iPhone · Windows)
PUSH_HOSTS = ("fcm.googleapis.com", "android.googleapis.com", "updates.push.services.mozilla.com",
              "web.push.apple.com")
PUSH_HOST_SUFFIXES = (".push.apple.com", ".notify.windows.com", ".push.services.mozilla.com")

_lock = threading.Lock()
_state = {"last_tick": 0.0, "key": None}
_wdata: dict = {}           # ช่อง → (เวลาเช็ก, อากาศ, ฝุ่น) · อยู่ในหน่วยความจำเท่านั้น ไม่ลงฐานข้อมูล


# ─── base64url ──────────────────────────────────────────────────────────────────

def b64u(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def unb64u(s: str) -> bytes:
    s = str(s or "").strip()
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


# ─── RFC 8291: เข้ารหัสข้อความให้อ่านได้เฉพาะเครื่องผู้รับ ─────────────────────────────

def _hmac(key: bytes, data: bytes) -> bytes:
    return hmac.new(key, data, hashlib.sha256).digest()


def encrypt(payload: bytes, ua_public: bytes, auth_secret: bytes, as_private=None, salt: bytes | None = None) -> bytes:
    """คืน body แบบ aes128gcm (ส่วนหัว 86 ไบต์ + ข้อความเข้ารหัส) · as_private / salt ใส่ได้เพื่อทดสอบกับค่าใน RFC"""
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

    if len(ua_public) != 65 or ua_public[0] != 4 or len(auth_secret) != 16:
        raise ValueError("bad_keys")
    as_private = as_private or ec.generate_private_key(ec.SECP256R1())
    as_public = as_private.public_key().public_bytes(Encoding.X962, PublicFormat.UncompressedPoint)
    ua_key = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), ua_public)
    ecdh_secret = as_private.exchange(ec.ECDH(), ua_key)
    salt = salt if salt is not None else os.urandom(16)

    prk_key = _hmac(auth_secret, ecdh_secret)
    ikm = _hmac(prk_key, b"WebPush: info\x00" + ua_public + as_public + b"\x01")
    prk = _hmac(salt, ikm)
    cek = _hmac(prk, b"Content-Encoding: aes128gcm\x00\x01")[:16]
    nonce = _hmac(prk, b"Content-Encoding: nonce\x00\x01")[:12]
    if len(payload) > RECORD_SIZE - 16 - 1 - 86:
        raise ValueError("too_long")
    ct = AESGCM(cek).encrypt(nonce, payload + b"\x02", None)
    return salt + struct.pack(">IB", RECORD_SIZE, len(as_public)) + as_public + ct


# ─── RFC 8292: ลายเซ็น VAPID (บอกบริการแจ้งเตือนว่าข้อความมาจากเซิร์ฟเวอร์เราจริง) ────────────────

def _load_key():
    """กุญแจ VAPID: env VAPID_PRIVATE_KEY (32 ไบต์ base64url) → ฐานข้อมูล → สร้างใหม่แล้วเก็บ"""
    from cryptography.hazmat.primitives.asymmetric import ec
    with _lock:
        if _state["key"] is not None:
            return _state["key"]
        raw = os.getenv("VAPID_PRIVATE_KEY", "").strip()
        if not raw:
            raw = _db_get_key()
            if not raw:
                k = ec.generate_private_key(ec.SECP256R1())
                raw = b64u(k.private_numbers().private_value.to_bytes(32, "big"))
                raw = _db_put_key(raw)            # สองเครื่องสร้างพร้อมกัน → ใช้ของที่ลงฐานข้อมูลก่อน
        key = ec.derive_private_key(int.from_bytes(unb64u(raw), "big"), ec.SECP256R1())
        _state["key"] = key
        return key


def public_key() -> str:
    """applicationServerKey ที่หน้าเว็บใช้ตอนสมัคร (65 ไบต์ base64url)"""
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    return b64u(_load_key().public_key().public_bytes(Encoding.X962, PublicFormat.UncompressedPoint))


def vapid_header(endpoint: str, now: float | None = None) -> str:
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
    u = urlsplit(endpoint)
    claims = {"aud": f"{u.scheme}://{u.netloc}", "exp": int((now or time.time()) + 12 * 3600), "sub": CONTACT}
    head = b64u(json.dumps({"typ": "JWT", "alg": "ES256"}, separators=(",", ":")).encode())
    body = b64u(json.dumps(claims, separators=(",", ":")).encode())
    signing = f"{head}.{body}".encode()
    r, s = decode_dss_signature(_load_key().sign(signing, ec.ECDSA(hashes.SHA256())))
    sig = b64u(r.to_bytes(32, "big") + s.to_bytes(32, "big"))
    return f"vapid t={head}.{body}.{sig}, k={public_key()}"


# ─── ตรวจสิ่งที่หน้าเว็บส่งมา ───────────────────────────────────────────────────────

def endpoint_ok(endpoint) -> bool:
    if not isinstance(endpoint, str) or len(endpoint) > 1000:
        return False
    try:
        u = urlsplit(endpoint)
    except ValueError:
        return False
    host = (u.hostname or "").lower()
    if u.scheme != "https" or u.port not in (None, 443) or u.username or u.password:
        return False
    return host in PUSH_HOSTS or any(host.endswith(s) for s in PUSH_HOST_SUFFIXES)


def parse_subscription(sub) -> dict | None:
    """PushSubscription.toJSON() → {endpoint, p256dh, auth} หรือ None ถ้าไม่ใช่ของจริง"""
    if not isinstance(sub, dict) or not endpoint_ok(sub.get("endpoint")):
        return None
    keys = sub.get("keys") if isinstance(sub.get("keys"), dict) else {}
    try:
        p, a = unb64u(keys.get("p256dh")), unb64u(keys.get("auth"))
    except (ValueError, TypeError):
        return None
    if len(p) != 65 or p[0] != 4 or len(a) != 16:
        return None
    try:
        from cryptography.hazmat.primitives.asymmetric import ec
        ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), p)   # จุดต้องอยู่บนเส้นโค้งจริง
    except ValueError:
        return None
    return {"endpoint": sub["endpoint"], "p256dh": b64u(p), "auth": b64u(a)}


# ─── ฐานข้อมูล ───────────────────────────────────────────────────────────────────

_SCHEMA = """
CREATE TABLE IF NOT EXISTS push_subs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    endpoint TEXT UNIQUE NOT NULL,
    p256dh TEXT NOT NULL,
    auth TEXT NOT NULL,
    lat REAL NOT NULL,
    lon REAL NOT NULL,
    kinds TEXT NOT NULL,
    lang TEXT NOT NULL,
    created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS push_sent (
    sub_id INTEGER NOT NULL,
    event_key TEXT NOT NULL,
    sent_at INTEGER NOT NULL,
    PRIMARY KEY (sub_id, event_key)
);
CREATE TABLE IF NOT EXISTS push_keys (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    private_key TEXT NOT NULL
);
"""
_ready = {"ok": False}


def _conn():
    from DATABASE.db import get_conn
    conn = get_conn()
    if not _ready["ok"]:
        conn.executescript(_SCHEMA)
        conn.commit()
        _ready["ok"] = True
    return conn


def _db_get_key() -> str:
    conn = _conn()
    try:
        r = conn.execute("SELECT private_key FROM push_keys WHERE id = 1").fetchone()
        return r[0] if r else ""
    finally:
        conn.close()


def _db_put_key(raw: str) -> str:
    conn = _conn()
    try:
        conn.execute("INSERT OR IGNORE INTO push_keys (id, private_key) VALUES (1, ?)", (raw,))
        conn.commit()
        return conn.execute("SELECT private_key FROM push_keys WHERE id = 1").fetchone()[0]
    finally:
        conn.close()


def subscribe(sub, lat, lon, kinds=None, lang: str = "th") -> dict:
    from core.geo_risk import cell
    s = parse_subscription(sub)
    if not s:
        return {"ok": False, "error": "bad_subscription"}
    c = cell(lat, lon)
    if not c:
        return {"ok": False, "error": "bad_location"}
    ks = [k for k in KINDS if k in (kinds if isinstance(kinds, (list, tuple)) else KINDS)] or list(KINDS)
    lang = lang if lang in LANGS else "en"
    conn = _conn()
    try:
        exists = conn.execute("SELECT id FROM push_subs WHERE endpoint = ?", (s["endpoint"],)).fetchone()
        if not exists and conn.execute("SELECT COUNT(*) FROM push_subs").fetchone()[0] >= MAX_SUBS:
            return {"ok": False, "error": "full"}
        conn.execute(
            "INSERT INTO push_subs (endpoint, p256dh, auth, lat, lon, kinds, lang, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(endpoint) DO UPDATE SET "
            "p256dh = excluded.p256dh, auth = excluded.auth, lat = excluded.lat, lon = excluded.lon, "
            "kinds = excluded.kinds, lang = excluded.lang",
            (s["endpoint"], s["p256dh"], s["auth"], c[0], c[1], ",".join(ks), lang, int(time.time())))
        conn.commit()
    finally:
        conn.close()
    return {"ok": True, "cell": {"lat": c[0], "lon": c[1]}, "kinds": ks, "new": not exists}


def unsubscribe(endpoint) -> bool:
    if not isinstance(endpoint, str) or len(endpoint) > 1000:
        return False
    conn = _conn()
    try:
        r = conn.execute("SELECT id FROM push_subs WHERE endpoint = ?", (endpoint,)).fetchone()
        if not r:
            return False
        conn.execute("DELETE FROM push_sent WHERE sub_id = ?", (r[0],))
        conn.execute("DELETE FROM push_subs WHERE id = ?", (r[0],))
        conn.commit()
        return True
    finally:
        conn.close()


def _all_subs() -> list:
    conn = _conn()
    try:
        rows = conn.execute("SELECT id, endpoint, p256dh, auth, lat, lon, kinds, lang FROM push_subs").fetchall()
        sent = {}
        for r in conn.execute("SELECT sub_id, event_key FROM push_sent").fetchall():
            sent.setdefault(r[0], set()).add(r[1])
    finally:
        conn.close()
    return [{"id": r[0], "endpoint": r[1], "p256dh": r[2], "auth": r[3], "lat": float(r[4]), "lon": float(r[5]),
             "kinds": _kinds(r[6]), "lang": r[7], "sent": sent.get(r[0], set())} for r in rows]


def _kinds(stored) -> set:
    """ชนิดที่เครื่องนี้รับ · เครื่องที่สมัครก่อนมีเตือนฝน (รับครบทุกชนิดที่มีตอนนั้น) ได้ฝนด้วย
    หน้า /nearby ไม่ให้เลือกชนิด ทุกคนจึงรับครบ — ไม่ต้องให้ใครกดสมัครใหม่"""
    ks = set(str(stored).split(","))
    if {"quake", "hazard", "haze", "heat"} <= ks:
        ks.add("rain")
    return ks


# ─── ข้อความ (แม่แบบตายตัว 13 ภาษา) ─────────────────────────────────────────────────

TEXT = {
    "th": {"quake_t": "แผ่นดินไหวใกล้คุณ", "quake_b": "ขนาด M{mag} ห่างราว {km} กม. เมื่อ {min} นาทีก่อน · แตะดูว่าควรทำอะไร",
           "tsunami_t": "แผ่นดินไหวใหญ่ในทะเล อาจเกิดสึนามิ", "tsunami_b": "ห่างราว {km} กม. · ถ้าอยู่ริมทะเล ติดตามประกาศของหน่วยงานและแตะดูทางที่ยังทำได้",
           "hazard_t": "{kind}ใกล้คุณ", "hazard_b": "GDACS เตือนระดับ{level} ห่างราว {km} กม. · แตะดูว่าควรทำอะไร",
           "ok_t": "เปิดแจ้งเตือนแล้ว", "ok_b": "ถ้ามีแผ่นดินไหว ภัยใหญ่ ฝุ่น อากาศร้อน หรือฝนหนักถึงขั้นอันตรายใกล้ช่องตำแหน่งนี้ ระบบจะทักคุณ",
           "haze_t": "ฝุ่น PM2.5 สูงแถวคุณ", "haze_b": "พยากรณ์ค่าเฉลี่ย 24 ชม. ราว {v} µg/m³ มีผลต่อสุขภาพ · แตะดูวิธีลดฝุ่นที่เข้าตัว",
           "heat_t": "อากาศร้อนจัดแถวคุณ", "heat_b": "อุณหภูมิที่ร่างกายรู้สึกอาจถึง {v}°C ใน 24 ชม. ข้างหน้า · แตะดูวิธีป้องกันฮีตสโตรก",
           "rain_t": "ฝนหนักมากแถวคุณ", "rain_b": "พยากรณ์ฝนสะสมราว {v} มม. ใน 24 ชม. ข้างหน้า อาจเกิดน้ำท่วม · แตะดูวิธีเตรียมตัว",
           "rainf_b": "อาจมีฝนตกหนักถึง {v} มม. ในชั่วโมงเดียว น้ำอาจท่วมฉับพลัน · แตะดูวิธีเตรียมตัว",
           "orange": "ส้ม", "red": "แดง",
           "TC": "พายุ", "FL": "น้ำท่วม", "WF": "ไฟป่า", "VO": "ภูเขาไฟ", "DR": "ภัยแล้ง"},
    "en": {"quake_t": "Earthquake near you", "quake_b": "M{mag}, about {km} km away, {min} min ago · Tap to see what to do",
           "tsunami_t": "Large undersea quake, tsunami possible", "tsunami_b": "About {km} km away · If you are on the coast, follow official notices and tap for options",
           "hazard_t": "{kind} near you", "hazard_b": "GDACS {level} alert, about {km} km away · Tap to see what to do",
           "ok_t": "Alerts are on", "ok_b": "If an earthquake, major disaster, dangerous dust, extreme heat or very heavy rain is near this area, you'll get a message",
           "haze_t": "High PM2.5 near you", "haze_b": "24-hour average forecast about {v} µg/m³, unhealthy · Tap for ways to protect yourself",
           "heat_t": "Extreme heat near you", "heat_b": "Feels-like temperature may reach {v}°C in the next 24 hours · Tap for ways to prevent heatstroke",
           "rain_t": "Very heavy rain near you", "rain_b": "About {v} mm of rain forecast in the next 24 hours, flooding possible · Tap to see how to prepare",
           "rainf_b": "Up to {v} mm of rain in a single hour forecast, flash flooding possible · Tap to see how to prepare",
           "orange": "orange", "red": "red",
           "TC": "Storm", "FL": "Flood", "WF": "Wildfire", "VO": "Volcano", "DR": "Drought"},
    "ja": {"quake_t": "近くで地震", "quake_b": "M{mag}・約{km}km・{min}分前 · タップして対応を確認",
           "tsunami_t": "海域で大きな地震 津波の可能性", "tsunami_b": "約{km}km · 沿岸にいる場合は公的な情報に従い、タップして選択肢を確認",
           "hazard_t": "近くで{kind}", "hazard_b": "GDACS {level}警報・約{km}km · タップして対応を確認",
           "ok_t": "通知をオンにしました", "ok_b": "この地域の近くで地震、大きな災害、危険なPM2.5、猛暑や非常に激しい雨があればお知らせします",
           "haze_t": "近くでPM2.5が高い", "haze_b": "今後24時間の平均予測 約{v}µg/m³、健康に影響 · タップして対策を確認",
           "heat_t": "近くで危険な暑さ", "heat_b": "今後24時間で体感温度が{v}°Cに達するおそれ · タップして熱中症対策を確認",
           "rain_t": "近くで非常に激しい雨", "rain_b": "今後24時間の雨量予測 約{v}mm、浸水のおそれ · タップして備えを確認",
           "rainf_b": "1時間に最大{v}mmの雨の予測、急な浸水のおそれ · タップして備えを確認",
           "orange": "オレンジ", "red": "赤",
           "TC": "台風", "FL": "洪水", "WF": "山火事", "VO": "火山", "DR": "干ばつ"},
    "zh": {"quake_t": "附近发生地震", "quake_b": "M{mag}，约{km}公里，{min}分钟前 · 点击查看应对方法",
           "tsunami_t": "海域强震，可能引发海啸", "tsunami_b": "约{km}公里 · 若在海边，请关注官方通知并点击查看选项",
           "hazard_t": "附近有{kind}", "hazard_b": "GDACS {level}色预警，约{km}公里 · 点击查看应对方法",
           "ok_t": "已开启提醒", "ok_b": "此区域附近出现地震、重大灾害、有害PM2.5、极端高温或特大暴雨时会通知你",
           "haze_t": "附近PM2.5偏高", "haze_b": "未来24小时平均预测约{v}微克/立方米，对健康有害 · 点击查看防护方法",
           "heat_t": "附近极端高温", "heat_b": "未来24小时体感温度可能达到{v}°C · 点击查看预防中暑的方法",
           "rain_t": "附近有特大暴雨", "rain_b": "预计未来24小时降雨约{v}毫米，可能发生洪涝 · 点击查看如何准备",
           "rainf_b": "预计一小时内降雨可达{v}毫米，可能突发洪水 · 点击查看如何准备",
           "orange": "橙", "red": "红",
           "TC": "风暴", "FL": "洪水", "WF": "山火", "VO": "火山", "DR": "干旱"},
    "ko": {"quake_t": "근처에서 지진", "quake_b": "M{mag}, 약 {km}km, {min}분 전 · 눌러서 대처 방법 보기",
           "tsunami_t": "해역 강진, 쓰나미 가능성", "tsunami_b": "약 {km}km · 해안에 있다면 공식 안내를 따르고 눌러서 선택지 보기",
           "hazard_t": "근처에 {kind}", "hazard_b": "GDACS {level} 경보, 약 {km}km · 눌러서 대처 방법 보기",
           "ok_t": "알림을 켰습니다", "ok_b": "이 지역 근처에 지진, 큰 재난, 위험한 미세먼지, 극심한 더위나 매우 강한 비가 있으면 알려 드립니다",
           "haze_t": "근처 초미세먼지 높음", "haze_b": "향후 24시간 평균 예보 약 {v}µg/m³, 건강에 해로움 · 눌러서 대처 방법 보기",
           "heat_t": "근처 극심한 더위", "heat_b": "향후 24시간 체감온도가 {v}°C까지 오를 수 있음 · 눌러서 열사병 예방법 보기",
           "rain_t": "근처에 매우 강한 비", "rain_b": "향후 24시간 강수량 약 {v}mm 예보, 침수 가능성 · 눌러서 대비 방법 보기",
           "rainf_b": "한 시간에 최대 {v}mm의 비 예보, 갑작스러운 침수 가능성 · 눌러서 대비 방법 보기",
           "orange": "주황", "red": "빨강",
           "TC": "폭풍", "FL": "홍수", "WF": "산불", "VO": "화산", "DR": "가뭄"},
    "es": {"quake_t": "Sismo cerca de ti", "quake_b": "M{mag}, a unos {km} km, hace {min} min · Toca para ver qué hacer",
           "tsunami_t": "Sismo fuerte en el mar, posible tsunami", "tsunami_b": "A unos {km} km · Si estás en la costa, sigue los avisos oficiales y toca para ver opciones",
           "hazard_t": "{kind} cerca de ti", "hazard_b": "Alerta {level} de GDACS, a unos {km} km · Toca para ver qué hacer",
           "ok_t": "Avisos activados", "ok_b": "Si hay un sismo, un desastre grave, polvo peligroso, calor extremo o lluvia muy intensa cerca de esta zona, te avisaremos",
           "haze_t": "PM2.5 alto cerca de ti", "haze_b": "Promedio previsto de 24 h: unos {v} µg/m³, dañino para la salud · Toca para ver cómo protegerte",
           "heat_t": "Calor extremo cerca de ti", "heat_b": "La sensación térmica puede llegar a {v}°C en las próximas 24 horas · Toca para ver cómo evitar un golpe de calor",
           "rain_t": "Lluvia muy intensa cerca de ti", "rain_b": "Se pronostican unos {v} mm de lluvia en las próximas 24 horas, posibles inundaciones · Toca para ver cómo prepararte",
           "rainf_b": "Se pronostican hasta {v} mm de lluvia en una sola hora, posibles inundaciones repentinas · Toca para ver cómo prepararte",
           "orange": "naranja", "red": "roja",
           "TC": "Tormenta", "FL": "Inundación", "WF": "Incendio forestal", "VO": "Volcán", "DR": "Sequía"},
    "vi": {"quake_t": "Động đất gần bạn", "quake_b": "M{mag}, cách khoảng {km} km, {min} phút trước · Chạm để xem nên làm gì",
           "tsunami_t": "Động đất lớn trên biển, có thể có sóng thần", "tsunami_b": "Cách khoảng {km} km · Nếu bạn ở ven biển, hãy theo thông báo chính thức và chạm để xem lựa chọn",
           "hazard_t": "{kind} gần bạn", "hazard_b": "GDACS cảnh báo mức {level}, cách khoảng {km} km · Chạm để xem nên làm gì",
           "ok_t": "Đã bật thông báo", "ok_b": "Nếu có động đất, thiên tai lớn, bụi mịn nguy hại, nắng nóng gay gắt hoặc mưa rất lớn gần khu vực này, bạn sẽ nhận được tin",
           "haze_t": "Bụi mịn PM2.5 cao gần bạn", "haze_b": "Dự báo trung bình 24 giờ khoảng {v} µg/m³, có hại cho sức khỏe · Chạm để xem cách bảo vệ",
           "heat_t": "Nắng nóng gay gắt gần bạn", "heat_b": "Nhiệt độ cảm nhận có thể lên {v}°C trong 24 giờ tới · Chạm để xem cách phòng say nắng",
           "rain_t": "Mưa rất lớn gần bạn", "rain_b": "Dự báo lượng mưa khoảng {v} mm trong 24 giờ tới, có thể ngập lụt · Chạm để xem cách chuẩn bị",
           "rainf_b": "Dự báo mưa tới {v} mm chỉ trong một giờ, có thể ngập úng đột ngột · Chạm để xem cách chuẩn bị",
           "orange": "cam", "red": "đỏ",
           "TC": "Bão", "FL": "Lũ lụt", "WF": "Cháy rừng", "VO": "Núi lửa", "DR": "Hạn hán"},
    "my": {"quake_t": "သင့်အနီးတွင် ငလျင်", "quake_b": "M{mag}၊ {km} ကီလိုမီတာခန့် အကွာ၊ {min} မိနစ်က · ဘာလုပ်ရမလဲ ကြည့်ရန် နှိပ်ပါ",
           "tsunami_t": "ပင်လယ်တွင် ငလျင်ပြင်း၊ ဆူနာမီ ဖြစ်နိုင်", "tsunami_b": "{km} ကီလိုမီတာခန့် အကွာ · ကမ်းခြေတွင် ရှိပါက တရားဝင် ကြေညာချက်များကို လိုက်နာပြီး ရွေးချယ်စရာများ ကြည့်ရန် နှိပ်ပါ",
           "hazard_t": "သင့်အနီးတွင် {kind}", "hazard_b": "GDACS {level} သတိပေးချက်၊ {km} ကီလိုမီတာခန့် အကွာ · ဘာလုပ်ရမလဲ ကြည့်ရန် နှိပ်ပါ",
           "ok_t": "သတိပေးချက် ဖွင့်ပြီးပါပြီ", "ok_b": "ဤဒေသအနီးတွင် ငလျင်၊ ဘေးအန္တရာယ်ကြီး၊ အန္တရာယ်ရှိသော ဖုန်မှုန့်၊ အလွန်ပူပြင်းမှု သို့မဟုတ် မိုးအလွန်သည်းထန်မှု ရှိပါက အသိပေးပါမည်",
           "haze_t": "သင့်အနီးတွင် PM2.5 မြင့်နေသည်", "haze_b": "24 နာရီ ပျမ်းမျှ ခန့်မှန်းချက် {v} µg/m³ ခန့်၊ ကျန်းမာရေးကို ထိခိုက်စေသည် · ကာကွယ်နည်းများ ကြည့်ရန် နှိပ်ပါ",
           "heat_t": "သင့်အနီးတွင် အလွန်ပူပြင်းမှု", "heat_b": "နောက် 24 နာရီအတွင်း ခံစားရသော အပူချိန် {v}°C အထိ ရောက်နိုင်သည် · အပူလျှပ်ခြင်း ကာကွယ်နည်း ကြည့်ရန် နှိပ်ပါ",
           "rain_t": "သင့်အနီးတွင် မိုးအလွန်သည်းထန်မည်", "rain_b": "နောက် 24 နာရီအတွင်း မိုးရေ {v} မီလီမီတာ ခန့် ရွာမည်ဟု ခန့်မှန်းထားသည်၊ ရေကြီးနိုင်သည် · ပြင်ဆင်နည်း ကြည့်ရန် နှိပ်ပါ",
           "rainf_b": "တစ်နာရီအတွင်း မိုးရေ {v} မီလီမီတာ အထိ ရွာနိုင်သည်၊ ရုတ်တရက် ရေကြီးနိုင်သည် · ပြင်ဆင်နည်း ကြည့်ရန် နှိပ်ပါ",
           "orange": "လိမ္မော်ရောင်", "red": "အနီရောင်",
           "TC": "မုန်တိုင်း", "FL": "ရေကြီးမှု", "WF": "တောမီး", "VO": "မီးတောင်", "DR": "မိုးခေါင်မှု"},
    "lo": {"quake_t": "ແຜ່ນດິນໄຫວໃກ້ທ່ານ", "quake_b": "M{mag}, ຫ່າງປະມານ {km} ກມ, {min} ນາທີກ່ອນ · ແຕະເພື່ອເບິ່ງວ່າຄວນເຮັດແນວໃດ",
           "tsunami_t": "ແຜ່ນດິນໄຫວແຮງໃນທະເລ, ອາດມີສຶນາມິ", "tsunami_b": "ຫ່າງປະມານ {km} ກມ · ຖ້າທ່ານຢູ່ແຄມທະເລ ໃຫ້ຕິດຕາມປະກາດທາງການ ແລະ ແຕະເພື່ອເບິ່ງທາງເລືອກ",
           "hazard_t": "{kind}ໃກ້ທ່ານ", "hazard_b": "ການເຕືອນລະດັບ{level}ຈາກ GDACS, ຫ່າງປະມານ {km} ກມ · ແຕະເພື່ອເບິ່ງວ່າຄວນເຮັດແນວໃດ",
           "ok_t": "ເປີດການແຈ້ງເຕືອນແລ້ວ", "ok_b": "ຖ້າມີແຜ່ນດິນໄຫວ, ໄພພິບັດໃຫຍ່, ຝຸ່ນອັນຕະລາຍ, ອາກາດຮ້ອນຈັດ ຫຼື ຝົນຕົກໜັກຫຼາຍ ໃກ້ພື້ນທີ່ນີ້ ທ່ານຈະໄດ້ຮັບຂໍ້ຄວາມ",
           "haze_t": "ຝຸ່ນ PM2.5 ສູງໃກ້ທ່ານ", "haze_b": "ຄາດການສະເລ່ຍ 24 ຊົ່ວໂມງ ປະມານ {v} µg/m³, ເປັນອັນຕະລາຍຕໍ່ສຸຂະພາບ · ແຕະເພື່ອເບິ່ງວິທີປ້ອງກັນຕົວ",
           "heat_t": "ອາກາດຮ້ອນຈັດໃກ້ທ່ານ", "heat_b": "ອຸນຫະພູມທີ່ຮູ້ສຶກອາດສູງເຖິງ {v}°C ໃນ 24 ຊົ່ວໂມງຂ້າງໜ້າ · ແຕະເພື່ອເບິ່ງວິທີປ້ອງກັນລົມແດດ",
           "rain_t": "ຝົນຕົກໜັກຫຼາຍໃກ້ທ່ານ", "rain_b": "ຄາດວ່າຝົນຈະຕົກປະມານ {v} ມມ ໃນ 24 ຊົ່ວໂມງຂ້າງໜ້າ, ອາດເກີດນ້ຳຖ້ວມ · ແຕະເພື່ອເບິ່ງວິທີກຽມຕົວ",
           "rainf_b": "ອາດມີຝົນຕົກໜັກເຖິງ {v} ມມ ໃນຊົ່ວໂມງດຽວ, ນ້ຳອາດຖ້ວມຢ່າງກະທັນຫັນ · ແຕະເພື່ອເບິ່ງວິທີກຽມຕົວ",
           "orange": "ສີສົ້ມ", "red": "ສີແດງ",
           "TC": "ພາຍຸ", "FL": "ນ້ຳຖ້ວມ", "WF": "ໄຟໄໝ້ປ່າ", "VO": "ພູເຂົາໄຟ", "DR": "ໄພແຫ້ງແລ້ງ"},
    "km": {"quake_t": "រញ្ជួយដីនៅជិតអ្នក", "quake_b": "M{mag} ចម្ងាយប្រហែល {km} គ.ម. កាលពី {min} នាទីមុន · ចុចដើម្បីមើលអ្វីដែលត្រូវធ្វើ",
           "tsunami_t": "រញ្ជួយដីខ្លាំងក្នុងសមុទ្រ អាចមានរលកស៊ូណាមិ", "tsunami_b": "ចម្ងាយប្រហែល {km} គ.ម. · បើអ្នកនៅតាមឆ្នេរ សូមធ្វើតាមសេចក្តីជូនដំណឹងផ្លូវការ ហើយចុចដើម្បីមើលជម្រើស",
           "hazard_t": "{kind}នៅជិតអ្នក", "hazard_b": "ការព្រមានកម្រិត{level}ពី GDACS ចម្ងាយប្រហែល {km} គ.ម. · ចុចដើម្បីមើលអ្វីដែលត្រូវធ្វើ",
           "ok_t": "បានបើកការជូនដំណឹងហើយ", "ok_b": "បើមានរញ្ជួយដី គ្រោះមហន្តរាយធំ ធូលីគ្រោះថ្នាក់ កំដៅខ្លាំង ឬភ្លៀងធ្លាក់ខ្លាំងណាស់ នៅជិតតំបន់នេះ អ្នកនឹងទទួលបានសារ",
           "haze_t": "PM2.5 ខ្ពស់នៅជិតអ្នក", "haze_b": "មធ្យម 24 ម៉ោងដែលបានព្យាករ ប្រហែល {v} µg/m³ ប៉ះពាល់ដល់សុខភាព · ចុចដើម្បីមើលវិធីការពារខ្លួន",
           "heat_t": "កំដៅខ្លាំងនៅជិតអ្នក", "heat_b": "សីតុណ្ហភាពដែលមានអារម្មណ៍អាចឡើងដល់ {v}°C ក្នុង 24 ម៉ោងខាងមុខ · ចុចដើម្បីមើលវិធីការពារការដាច់ខ្យល់ដោយកំដៅ",
           "rain_t": "ភ្លៀងធ្លាក់ខ្លាំងណាស់នៅជិតអ្នក", "rain_b": "ព្យាករថាមានភ្លៀងប្រហែល {v} មម ក្នុង 24 ម៉ោងខាងមុខ អាចមានទឹកជំនន់ · ចុចដើម្បីមើលវិធីត្រៀមខ្លួន",
           "rainf_b": "អាចមានភ្លៀងរហូតដល់ {v} មម ក្នុងមួយម៉ោង អាចមានទឹកជំនន់ភ្លាមៗ · ចុចដើម្បីមើលវិធីត្រៀមខ្លួន",
           "orange": "ពណ៌ទឹកក្រូច", "red": "ពណ៌ក្រហម",
           "TC": "ព្យុះ", "FL": "ទឹកជំនន់", "WF": "ភ្លើងឆេះព្រៃ", "VO": "ភ្នំភ្លើង", "DR": "គ្រោះរាំងស្ងួត"},
    "hi": {"quake_t": "आपके पास भूकंप", "quake_b": "M{mag}, लगभग {km} किमी दूर, {min} मिनट पहले · क्या करें, यह देखने के लिए टैप करें",
           "tsunami_t": "समुद्र में बड़ा भूकंप, सुनामी संभव", "tsunami_b": "लगभग {km} किमी दूर · अगर आप तट पर हैं तो सरकारी सूचनाओं का पालन करें और विकल्प देखने के लिए टैप करें",
           "hazard_t": "आपके पास {kind}", "hazard_b": "GDACS की {level} चेतावनी, लगभग {km} किमी दूर · क्या करें, यह देखने के लिए टैप करें",
           "ok_t": "अलर्ट चालू हैं", "ok_b": "इस इलाके के पास भूकंप, बड़ी आपदा, खतरनाक धूल, भीषण गर्मी या बहुत भारी बारिश होने पर आपको संदेश मिलेगा",
           "haze_t": "आपके पास PM2.5 ज़्यादा है", "haze_b": "अगले 24 घंटे का औसत अनुमान लगभग {v} µg/m³, सेहत के लिए हानिकारक · बचाव के तरीके देखने के लिए टैप करें",
           "heat_t": "आपके पास भीषण गर्मी", "heat_b": "अगले 24 घंटों में महसूस होने वाला तापमान {v}°C तक पहुँच सकता है · लू से बचने के तरीके देखने के लिए टैप करें",
           "rain_t": "आपके पास बहुत भारी बारिश", "rain_b": "अगले 24 घंटों में लगभग {v} मिमी बारिश का अनुमान, बाढ़ आ सकती है · तैयारी के तरीके देखने के लिए टैप करें",
           "rainf_b": "एक ही घंटे में {v} मिमी तक बारिश का अनुमान, अचानक बाढ़ आ सकती है · तैयारी के तरीके देखने के लिए टैप करें",
           "orange": "नारंगी", "red": "लाल",
           "TC": "तूफ़ान", "FL": "बाढ़", "WF": "जंगल की आग", "VO": "ज्वालामुखी", "DR": "सूखा"},
    "id": {"quake_t": "Gempa di dekat Anda", "quake_b": "M{mag}, sekitar {km} km, {min} menit lalu · Ketuk untuk melihat yang perlu dilakukan",
           "tsunami_t": "Gempa kuat di laut, mungkin terjadi tsunami", "tsunami_b": "Sekitar {km} km · Jika Anda di pantai, ikuti pengumuman resmi dan ketuk untuk melihat pilihan",
           "hazard_t": "{kind} di dekat Anda", "hazard_b": "Peringatan {level} dari GDACS, sekitar {km} km · Ketuk untuk melihat yang perlu dilakukan",
           "ok_t": "Notifikasi aktif", "ok_b": "Jika ada gempa, bencana besar, debu berbahaya, panas ekstrem, atau hujan sangat lebat di dekat area ini, Anda akan diberi tahu",
           "haze_t": "PM2.5 tinggi di dekat Anda", "haze_b": "Rata-rata 24 jam diperkirakan sekitar {v} µg/m³, tidak sehat · Ketuk untuk melihat cara melindungi diri",
           "heat_t": "Panas ekstrem di dekat Anda", "heat_b": "Suhu terasa bisa mencapai {v}°C dalam 24 jam ke depan · Ketuk untuk melihat cara mencegah sengatan panas",
           "rain_t": "Hujan sangat lebat di dekat Anda", "rain_b": "Diperkirakan hujan sekitar {v} mm dalam 24 jam ke depan, bisa banjir · Ketuk untuk melihat cara bersiap",
           "rainf_b": "Diperkirakan hujan hingga {v} mm dalam satu jam, bisa banjir mendadak · Ketuk untuk melihat cara bersiap",
           "orange": "oranye", "red": "merah",
           "TC": "Badai", "FL": "Banjir", "WF": "Kebakaran hutan", "VO": "Gunung api", "DR": "Kekeringan"},
    "ar": {"quake_t": "زلزال قريب منك", "quake_b": "بقوة {mag}، على بعد نحو {km} كم، قبل {min} دقيقة · اضغط لمعرفة ما يجب فعله",
           "tsunami_t": "زلزال قوي في البحر، تسونامي محتمل", "tsunami_b": "على بعد نحو {km} كم · إن كنت على الساحل فاتبع التعليمات الرسمية واضغط لرؤية الخيارات",
           "hazard_t": "{kind} قريب منك", "hazard_b": "تنبيه {level} من GDACS، على بعد نحو {km} كم · اضغط لمعرفة ما يجب فعله",
           "ok_t": "تم تشغيل التنبيهات", "ok_b": "إذا وقع زلزال أو كارثة كبيرة أو غبار خطير أو حرّ شديد أو أمطار غزيرة جدًا قرب هذه المنطقة فستصلك رسالة",
           "haze_t": "ارتفاع PM2.5 قريب منك", "haze_b": "المتوسط المتوقع خلال 24 ساعة نحو {v} ميكروغرام/م³، ضار بالصحة · اضغط لمعرفة طرق الحماية",
           "heat_t": "حرّ شديد قريب منك", "heat_b": "قد تصل الحرارة المحسوسة إلى {v}°C خلال الـ24 ساعة القادمة · اضغط لمعرفة طرق الوقاية من ضربة الشمس",
           "rain_t": "أمطار غزيرة جدًا قريبة منك", "rain_b": "يُتوقع هطول نحو {v} مم من المطر خلال الـ24 ساعة القادمة، وقد تحدث فيضانات · اضغط لمعرفة كيف تستعد",
           "rainf_b": "يُتوقع هطول ما يصل إلى {v} مم من المطر في ساعة واحدة، وقد تحدث سيول مفاجئة · اضغط لمعرفة كيف تستعد",
           "orange": "برتقالي", "red": "أحمر",
           "TC": "عاصفة", "FL": "فيضان", "WF": "حريق غابات", "VO": "بركان", "DR": "جفاف"},
}


def _fmt(lang: str, key: str, **kw) -> str:
    s = TEXT.get(lang, TEXT["en"]).get(key) or TEXT["en"][key]
    for k, v in kw.items():
        s = s.replace("{" + k + "}", str(v))
    return s


def message(ev: dict, lang: str) -> dict:
    """เหตุที่ตรงกับผู้ใช้ → {title, body, url, tag}"""
    T = TEXT.get(lang, TEXT["en"])
    url = "/nearby"
    if ev["type"] == "tsunami":
        return {"title": T["tsunami_t"], "body": _fmt(lang, "tsunami_b", km=ev["km"]), "url": url, "tag": ev["key"]}
    if ev["type"] == "quake":
        return {"title": T["quake_t"], "body": _fmt(lang, "quake_b", mag=f"{ev['mag']:.1f}", km=ev["km"], min=ev["min"]),
                "url": url, "tag": ev["key"]}
    if ev["type"] in FORECAST_KINDS:
        t = ev["type"]
        # แท็กแยกตามวันและระดับ — แท็กซ้ำจะถูกแทนที่แบบเงียบ คนจะไม่รู้ว่าระดับขึ้นเป็นอันตราย
        body = "rainf_b" if t == "rain" and ev.get("flash") else f"{t}_b"   # ฝนหนักในชั่วโมงเดียว บอกเป็นมม./ชม.
        return {"title": T[f"{t}_t"], "body": _fmt(lang, body, v=ev["value"]), "url": url, "tag": ev["key"]}
    kind = T.get(ev["kind"]) or TEXT["en"].get(ev["kind"], "")
    return {"title": _fmt(lang, "hazard_t", kind=kind),
            "body": _fmt(lang, "hazard_b", level=T.get(ev["level_name"], ev["level_name"]), km=ev["km"]), "url": url,
            "tag": ev["key"]}


def confirm_message(lang: str) -> dict:
    T = TEXT.get(lang, TEXT["en"])
    return {"title": T["ok_t"], "body": T["ok_b"], "url": "/nearby", "tag": "kd-push-on"}


# ─── จับคู่ภัยกับผู้ใช้ (เกณฑ์เดียวกับ /nearby) ─────────────────────────────────────────

def _local(lon: float, now: float) -> time.struct_time:
    """เวลาท้องถิ่นโดยประมาณจากลองจิจูด (15° = 1 ชม.) — ไม่รู้เขตเวลาจริงของผู้ใช้และไม่ต้องรู้
    คลาดได้ราวหนึ่งชั่วโมง (เช่น จีนทั้งประเทศใช้เวลาปักกิ่ง) พอสำหรับแยกกลางวันกับกลางคืน"""
    return time.gmtime(now + float(lon) / 15.0 * 3600)


def daytime(lon: float, now: float) -> bool:
    return DAY_HOURS[0] <= _local(lon, now).tm_hour < DAY_HOURS[1]


def _already(sent: set, kind: str, day: str, level: int) -> bool:
    """วันนี้เคยส่งชนิดนี้ที่ระดับเท่านี้หรือสูงกว่าแล้วไหม"""
    pre = f"{kind}:{day}:"
    for k in sent:
        if k.startswith(pre):
            try:
                if int(k[len(pre):]) >= level:
                    return True
            except ValueError:
                continue
    return False


def forecast_matches(sub: dict, now: float, data=None) -> list:
    """ฝุ่น ร้อน และฝนหนักจากพยากรณ์ของช่องนี้ → เหตุที่ควรแจ้ง (ระดับ "ระวัง" ขึ้นไป กลางวัน วันละครั้งต่อระดับ)"""
    from core import geo_risk
    kinds = sub["kinds"] & set(FORECAST_KINDS)
    if not kinds or not daytime(sub["lon"], now):
        return []
    row = data if data is not None else _wdata.get((sub["lat"], sub["lon"]))
    if not row:
        return []
    _, w, a = row
    hits = []
    if "haze" in kinds:
        hits += [("haze", h) for h in geo_risk.from_air(a)]
    if "heat" in kinds:
        hits += [("heat", h) for h in geo_risk.from_weather(w) if h["hazard"] == "heat"]
    if "rain" in kinds:
        # ระดับ "ระวัง" ขึ้นไปเท่านั้น: ฝนสะสม 24 ชม. เกิน 90 มม. หรือชั่วโมงเดียว 30 มม. ขึ้นไป (core/geo_risk.py)
        for h in geo_risk.from_weather(w):
            if h["hazard"] == "rain":
                if h.get("flash") and (h.get("value") or 0) <= geo_risk.RAIN_24H[0][0]:
                    h = {**h, "value": (w or {}).get("rain_max_1h"), "flash": True}
                else:
                    h = {**h, "flash": False}
                hits.append(("rain", h))
    day = time.strftime("%Y-%m-%d", _local(sub["lon"], now))
    out = []
    for kind, h in hits:
        if h["level"] < geo_risk.WARN or _already(sub["sent"], kind, day, h["level"]):
            continue
        v = h["value"]
        out.append({"type": kind, "key": f"{kind}:{day}:{h['level']}", "level": h["level"], "km": 0,
                    "value": round(v) if isinstance(v, (int, float)) else v, "flash": bool(h.get("flash"))})
    return out


def matches(sub: dict, quakes: list, gdacs: list, now_ms: int, weather: bool = False) -> list:
    """เหตุที่ควรแจ้งเครื่องนี้ · ภัยที่เกิดแล้วมาก่อนพยากรณ์ แล้วหนักก่อน ใกล้ก่อน · ตัดเหตุที่เคยส่งแล้วออก
    weather=True รวมฝุ่น/ร้อนจากพยากรณ์ที่ดึงไว้ในรอบนี้ (_wdata) ด้วย"""
    from core import geo_risk
    out = []
    if "quake" in sub["kinds"]:
        for q in quakes or []:
            try:
                age_min = (now_ms - int(q["time"])) / 60000
            except (KeyError, TypeError, ValueError):
                continue
            if not (0 <= age_min <= QUAKE_MAX_MIN) or not q.get("id"):
                continue
            for h in geo_risk.from_quakes([q], sub["lat"], sub["lon"], now_ms):
                typ = "tsunami" if h["hazard"] == "tsunami" else "quake"
                out.append({"type": typ, "key": f"{typ}:{q['id']}", "level": h["level"], "km": h["km"],
                            "mag": float(q["mag"]), "min": max(1, int(round(age_min)))})
    if "hazard" in sub["kinds"]:
        for g in gdacs or []:
            if not g.get("id"):
                continue
            for h in geo_risk.from_gdacs([g], sub["lat"], sub["lon"]):
                if h["level"] < geo_risk.WARN:
                    continue
                # ระดับขึ้นจากส้มเป็นแดง = เหตุใหม่ที่ควรรู้อีกครั้ง
                out.append({"type": "hazard", "key": f"gdacs:{g['id']}:{g['level']}", "level": h["level"],
                            "km": h["km"], "kind": g["kind"], "level_name": g["level"]})
    rank = {"tsunami": 0, "quake": 1, "hazard": 2, "haze": 3, "heat": 3, "rain": 3}
    out = [e for e in out if e["key"] not in sub["sent"]]
    if weather:
        out += forecast_matches(sub, now_ms / 1000)
    return sorted(out, key=lambda e: (e["type"] in FORECAST_KINDS, -e["level"], rank[e["type"]], e["km"]))


def refresh_weather(subs: list, now: float, get_weather=None, get_air=None) -> int:
    """ดึงพยากรณ์อากาศ + ฝุ่นของช่องที่ถึงรอบ (กลางวัน · ไม่ได้เช็กมา 3 ชม. · รอนานสุดก่อน) คืนจำนวนช่องที่ดึง
    ทุกเครื่องในช่องเดียวกันใช้ผลเดียวกัน · ส่งออกไปแค่ช่อง 0.1° (core/local_weather.py)"""
    from core import local_weather
    cells = {(s["lat"], s["lon"]) for s in subs if s["kinds"] & set(FORECAST_KINDS)}
    for c in [c for c in _wdata if c not in cells]:            # เครื่องในช่องนั้นปิดไปแล้ว ไม่เก็บไว้
        del _wdata[c]
    due = sorted((_wdata.get(c, (0.0,))[0], c) for c in cells
                 if daytime(c[1], now) and now - _wdata.get(c, (0.0,))[0] >= WEATHER_EVERY)
    due = [c for _, c in due[:WEATHER_MAX_CELLS]]
    if not due:
        return 0

    def one(c):
        ok_w, w = (get_weather or local_weather.weather)(*c)
        ok_a, a = (get_air or local_weather.air)(*c)
        return c, (w if ok_w else None), (a if ok_a else None)

    pool = ThreadPoolExecutor(max_workers=8)
    futs = [pool.submit(one, c) for c in due]
    done, _ = wait(futs, timeout=WEATHER_BUDGET)
    pool.shutdown(wait=False, cancel_futures=True)              # ช่องที่ยังไม่เสร็จ รอรอบถัดไป
    n = 0
    for f in done:
        try:
            c, w, a = f.result()
        except Exception as e:
            print(f"⚠ push weather: {type(e).__name__}")
            continue
        # ดึงไม่ได้ทั้งคู่ → ลองใหม่ใน 15 นาที ไม่ต้องรอ 3 ชม.
        at = now if (w or a) else now - WEATHER_EVERY + WEATHER_RETRY
        _wdata[c] = (at, w, a)
        n += 1
    return n


# ─── ส่ง ──────────────────────────────────────────────────────────────────────

def send(sub: dict, msg: dict, post=None) -> int:
    """ส่งหนึ่งข้อความ คืนรหัส HTTP (0 = ส่งไม่ถึง) · post ใส่ได้เพื่อทดสอบ"""
    if not endpoint_ok(sub.get("endpoint")):
        return 0
    body = encrypt(json.dumps(msg, ensure_ascii=False).encode(), unb64u(sub["p256dh"]), unb64u(sub["auth"]))
    headers = {"Content-Encoding": "aes128gcm", "Content-Type": "application/octet-stream", "TTL": str(TTL_SEC),
               "Urgency": "high", "Authorization": vapid_header(sub["endpoint"])}
    try:
        if post is None:
            import httpx
            r = httpx.post(sub["endpoint"], content=body, headers=headers, timeout=SEND_TIMEOUT, follow_redirects=False)
            return r.status_code
        return int(post(sub["endpoint"], body, headers))
    except Exception as e:
        print(f"⚠ push send: {type(e).__name__}")
        return 0


def send_confirm(sub_json, lang: str, post=None) -> int:
    s = parse_subscription(sub_json)
    return send(s, confirm_message(lang), post) if s else 0


def _record(sent: list, gone: list) -> None:
    if not sent and not gone:
        return
    now = int(time.time())
    conn = _conn()
    try:
        for sub_id, key in sent:
            conn.execute("INSERT OR IGNORE INTO push_sent (sub_id, event_key, sent_at) VALUES (?, ?, ?)", (sub_id, key, now))
        for sub_id in gone:
            conn.execute("DELETE FROM push_sent WHERE sub_id = ?", (sub_id,))
            conn.execute("DELETE FROM push_subs WHERE id = ?", (sub_id,))
        conn.execute("DELETE FROM push_sent WHERE sent_at < ?", (now - SENT_KEEP_DAYS * 86400,))
        conn.commit()
    finally:
        conn.close()


def tick(get_quakes=None, get_gdacs=None, post=None, now: float | None = None, force: bool = False,
         get_weather=None, get_air=None) -> dict:
    """หนึ่งรอบ: ดึงภัยล่าสุด + พยากรณ์ของช่องที่ถึงรอบ → เทียบกับทุกเครื่องที่สมัคร → ส่งเครื่องละไม่เกิน 1 ข้อความ"""
    if not ENABLED:
        return {"ok": False, "state": "off"}
    now = now if now is not None else time.time()
    with _lock:
        if not force and now - _state["last_tick"] < TICK_MIN_GAP:
            return {"ok": True, "state": "too_soon"}
        _state["last_tick"] = now
    subs = _all_subs()
    if not subs:
        return {"ok": True, "state": "no_subs", "subs": 0, "sent": 0}
    from core import hazards, quakes
    q_ok, qs = (get_quakes or quakes.fetch)()
    g_ok, gs = (get_gdacs or hazards.fetch)()
    try:
        w_cells = refresh_weather(subs, now, get_weather, get_air)
    except Exception as e:                                       # พยากรณ์พัง ไม่ทำให้แผ่นดินไหวไม่ถูกส่ง
        print(f"⚠ push weather: {type(e).__name__}")
        w_cells = 0
    now_ms = int(now * 1000)
    jobs = []
    for s in subs:
        evs = matches(s, qs if q_ok else [], gs if g_ok else [], now_ms, weather=True)
        if evs:
            jobs.append((s, evs[0]))
    sent, gone = [], []

    def run(job):
        s, ev = job
        code = send(s, message(ev, s["lang"]), post)
        return s, ev, code

    with ThreadPoolExecutor(max_workers=8) as pool:
        for s, ev, code in pool.map(run, jobs):
            if 200 <= code < 300:
                sent.append((s["id"], ev["key"]))
            elif code in (404, 410):              # เครื่องเลิกรับแล้ว (ถอนการติดตั้ง/ปิดสิทธิ์) — ลบทิ้ง ไม่เก็บไว้เปล่าๆ
                gone.append(s["id"])
    _record(sent, gone)
    return {"ok": True, "state": "done", "subs": len(subs), "matched": len(jobs), "sent": len(sent),
            "removed": len(gone), "quakes_ok": q_ok, "gdacs_ok": g_ok, "weather_cells": w_cells}


def reset_for_tests():
    with _lock:
        _state.update(last_tick=0.0, key=None)
    _wdata.clear()
    _ready["ok"] = False
