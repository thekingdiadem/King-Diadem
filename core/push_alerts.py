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
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

ENABLED = os.getenv("PUSH_ALERTS", "on").strip().lower() not in ("off", "0", "false", "no")
CONTACT = os.getenv("PUSH_CONTACT", "https://king-diadem.onrender.com").strip()   # RFC 8292: mailto: หรือ https:
KINDS = ("quake", "hazard")
LANGS = ("th", "en", "ja", "zh", "ko", "es", "vi")
QUAKE_MAX_MIN = 60          # แผ่นดินไหวเก่ากว่านี้ไม่แจ้ง (ผู้ใช้รู้แล้ว หรือไม่ได้รู้สึก)
TICK_MIN_GAP = 60           # รอบปลุกถี่กว่านี้ข้ามไป (ใครยิง /api/push/tick รัวๆ ก็แค่ได้คำตอบ "เร็วไป")
MAX_SUBS = 20000            # กันฐานข้อมูลถูกยัดแถวขยะ
SENT_KEEP_DAYS = 14
SEND_TIMEOUT = 6.0
TTL_SEC = 3600              # บริการแจ้งเตือนเก็บข้อความไว้รอเครื่องเปิดได้ไม่เกิน 1 ชม. — เก่ากว่านั้นไม่มีประโยชน์
RECORD_SIZE = 4096

# บริการแจ้งเตือนของเบราว์เซอร์หลัก (Chrome/Edge/Samsung/Opera ใช้ FCM · Firefox · Safari/iPhone · Windows)
PUSH_HOSTS = ("fcm.googleapis.com", "android.googleapis.com", "updates.push.services.mozilla.com",
              "web.push.apple.com")
PUSH_HOST_SUFFIXES = (".push.apple.com", ".notify.windows.com", ".push.services.mozilla.com")

_lock = threading.Lock()
_state = {"last_tick": 0.0, "key": None}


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
             "kinds": set(str(r[6]).split(",")), "lang": r[7], "sent": sent.get(r[0], set())} for r in rows]


# ─── ข้อความ (แม่แบบตายตัว 7 ภาษา) ─────────────────────────────────────────────────

TEXT = {
    "th": {"quake_t": "แผ่นดินไหวใกล้คุณ", "quake_b": "ขนาด M{mag} ห่างราว {km} กม. เมื่อ {min} นาทีก่อน · แตะดูว่าควรทำอะไร",
           "tsunami_t": "แผ่นดินไหวใหญ่ในทะเล อาจเกิดสึนามิ", "tsunami_b": "ห่างราว {km} กม. · ถ้าอยู่ริมทะเล ติดตามประกาศของหน่วยงานและแตะดูทางที่ยังทำได้",
           "hazard_t": "{kind}ใกล้คุณ", "hazard_b": "GDACS เตือนระดับ{level} ห่างราว {km} กม. · แตะดูว่าควรทำอะไร",
           "ok_t": "เปิดแจ้งเตือนแล้ว", "ok_b": "ถ้ามีแผ่นดินไหวหรือภัยใหญ่ใกล้ช่องตำแหน่งนี้ ระบบจะทักคุณ",
           "orange": "ส้ม", "red": "แดง",
           "TC": "พายุ", "FL": "น้ำท่วม", "WF": "ไฟป่า", "VO": "ภูเขาไฟ", "DR": "ภัยแล้ง"},
    "en": {"quake_t": "Earthquake near you", "quake_b": "M{mag}, about {km} km away, {min} min ago · Tap to see what to do",
           "tsunami_t": "Large undersea quake, tsunami possible", "tsunami_b": "About {km} km away · If you are on the coast, follow official notices and tap for options",
           "hazard_t": "{kind} near you", "hazard_b": "GDACS {level} alert, about {km} km away · Tap to see what to do",
           "ok_t": "Alerts are on", "ok_b": "If an earthquake or major disaster happens near this area, you'll get a message",
           "orange": "orange", "red": "red",
           "TC": "Storm", "FL": "Flood", "WF": "Wildfire", "VO": "Volcano", "DR": "Drought"},
    "ja": {"quake_t": "近くで地震", "quake_b": "M{mag}・約{km}km・{min}分前 · タップして対応を確認",
           "tsunami_t": "海域で大きな地震 津波の可能性", "tsunami_b": "約{km}km · 沿岸にいる場合は公的な情報に従い、タップして選択肢を確認",
           "hazard_t": "近くで{kind}", "hazard_b": "GDACS {level}警報・約{km}km · タップして対応を確認",
           "ok_t": "通知をオンにしました", "ok_b": "この地域の近くで地震や大きな災害があればお知らせします",
           "orange": "オレンジ", "red": "赤",
           "TC": "台風", "FL": "洪水", "WF": "山火事", "VO": "火山", "DR": "干ばつ"},
    "zh": {"quake_t": "附近发生地震", "quake_b": "M{mag}，约{km}公里，{min}分钟前 · 点击查看应对方法",
           "tsunami_t": "海域强震，可能引发海啸", "tsunami_b": "约{km}公里 · 若在海边，请关注官方通知并点击查看选项",
           "hazard_t": "附近有{kind}", "hazard_b": "GDACS {level}色预警，约{km}公里 · 点击查看应对方法",
           "ok_t": "已开启提醒", "ok_b": "此区域附近发生地震或重大灾害时会通知你",
           "orange": "橙", "red": "红",
           "TC": "风暴", "FL": "洪水", "WF": "山火", "VO": "火山", "DR": "干旱"},
    "ko": {"quake_t": "근처에서 지진", "quake_b": "M{mag}, 약 {km}km, {min}분 전 · 눌러서 대처 방법 보기",
           "tsunami_t": "해역 강진, 쓰나미 가능성", "tsunami_b": "약 {km}km · 해안에 있다면 공식 안내를 따르고 눌러서 선택지 보기",
           "hazard_t": "근처에 {kind}", "hazard_b": "GDACS {level} 경보, 약 {km}km · 눌러서 대처 방법 보기",
           "ok_t": "알림을 켰습니다", "ok_b": "이 지역 근처에 지진이나 큰 재난이 생기면 알려 드립니다",
           "orange": "주황", "red": "빨강",
           "TC": "폭풍", "FL": "홍수", "WF": "산불", "VO": "화산", "DR": "가뭄"},
    "es": {"quake_t": "Sismo cerca de ti", "quake_b": "M{mag}, a unos {km} km, hace {min} min · Toca para ver qué hacer",
           "tsunami_t": "Sismo fuerte en el mar, posible tsunami", "tsunami_b": "A unos {km} km · Si estás en la costa, sigue los avisos oficiales y toca para ver opciones",
           "hazard_t": "{kind} cerca de ti", "hazard_b": "Alerta {level} de GDACS, a unos {km} km · Toca para ver qué hacer",
           "ok_t": "Avisos activados", "ok_b": "Si ocurre un sismo o un desastre grave cerca de esta zona, te avisaremos",
           "orange": "naranja", "red": "roja",
           "TC": "Tormenta", "FL": "Inundación", "WF": "Incendio forestal", "VO": "Volcán", "DR": "Sequía"},
    "vi": {"quake_t": "Động đất gần bạn", "quake_b": "M{mag}, cách khoảng {km} km, {min} phút trước · Chạm để xem nên làm gì",
           "tsunami_t": "Động đất lớn trên biển, có thể có sóng thần", "tsunami_b": "Cách khoảng {km} km · Nếu bạn ở ven biển, hãy theo thông báo chính thức và chạm để xem lựa chọn",
           "hazard_t": "{kind} gần bạn", "hazard_b": "GDACS cảnh báo mức {level}, cách khoảng {km} km · Chạm để xem nên làm gì",
           "ok_t": "Đã bật thông báo", "ok_b": "Nếu có động đất hoặc thiên tai lớn gần khu vực này, bạn sẽ nhận được tin",
           "orange": "cam", "red": "đỏ",
           "TC": "Bão", "FL": "Lũ lụt", "WF": "Cháy rừng", "VO": "Núi lửa", "DR": "Hạn hán"},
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
    kind = T.get(ev["kind"]) or TEXT["en"].get(ev["kind"], "")
    return {"title": _fmt(lang, "hazard_t", kind=kind),
            "body": _fmt(lang, "hazard_b", level=T.get(ev["level_name"], ev["level_name"]), km=ev["km"]), "url": url,
            "tag": ev["key"]}


def confirm_message(lang: str) -> dict:
    T = TEXT.get(lang, TEXT["en"])
    return {"title": T["ok_t"], "body": T["ok_b"], "url": "/nearby", "tag": "kd-push-on"}


# ─── จับคู่ภัยกับผู้ใช้ (เกณฑ์เดียวกับ /nearby) ─────────────────────────────────────────

def matches(sub: dict, quakes: list, gdacs: list, now_ms: int) -> list:
    """เหตุที่ควรแจ้งเครื่องนี้ เรียงหนักก่อนแล้วใกล้ก่อน · ตัดเหตุที่เคยส่งแล้วออก"""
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
    rank = {"tsunami": 0, "quake": 1, "hazard": 2}
    out = [e for e in out if e["key"] not in sub["sent"]]
    return sorted(out, key=lambda e: (-e["level"], rank[e["type"]], e["km"]))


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


def tick(get_quakes=None, get_gdacs=None, post=None, now: float | None = None, force: bool = False) -> dict:
    """หนึ่งรอบ: ดึงภัยล่าสุด → เทียบกับทุกเครื่องที่สมัคร → ส่งเครื่องละไม่เกิน 1 ข้อความ"""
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
    now_ms = int(now * 1000)
    jobs = []
    for s in subs:
        evs = matches(s, qs if q_ok else [], gs if g_ok else [], now_ms)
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
            "removed": len(gone), "quakes_ok": q_ok, "gdacs_ok": g_ok}


def reset_for_tests():
    with _lock:
        _state.update(last_tick=0.0, key=None)
    _ready["ok"] = False
