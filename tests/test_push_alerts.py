"""ระบบทักผู้ใช้เองเมื่อมีแผ่นดินไหว/ภัยใหญ่ใกล้ตัว (core/push_alerts.py · Web Push)

ตรวจ: การเข้ารหัสตรงค่าทดสอบใน RFC 8291 · ลายเซ็น VAPID ตรวจได้ด้วยกุญแจสาธารณะ · ส่งได้เฉพาะบริการแจ้งเตือนจริง
เก็บแค่ช่อง 0.1° · เกณฑ์ภัยตรงกับหน้า /nearby · เหตุเดียวไม่ส่งซ้ำ · เครื่องที่เลิกรับถูกลบ · ไม่ใช้เน็ตจริง
"""
import base64
import json
import os

import pytest
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

from core import push_alerts as P

NOW = 1_765_800_000.0          # เวลาคงที่ของเทสต์ (วินาที)
NOW_MS = int(NOW * 1000)
BKK = (13.75, 100.5)


@pytest.fixture(autouse=True)
def _fresh(monkeypatch):
    # เทสต์ไม่ใช้เน็ตจริง — รอบที่ไม่ได้ส่งพยากรณ์ปลอมมาให้ เห็นเป็น "ดึงไม่ได้"
    from core import local_weather
    monkeypatch.setattr(local_weather, "weather", lambda lat, lon, get=None: (False, None))
    monkeypatch.setattr(local_weather, "air", lambda lat, lon, get=None: (False, None))
    P.reset_for_tests()
    conn = P._conn()
    try:
        conn.execute("DELETE FROM push_sent")
        conn.execute("DELETE FROM push_subs")
        conn.commit()
    finally:
        conn.close()
    yield
    P.reset_for_tests()


def _ua():
    """เครื่องผู้ใช้จำลอง: กุญแจ + auth secret แบบที่เบราว์เซอร์สร้าง"""
    k = ec.generate_private_key(ec.SECP256R1())
    pub = k.public_key().public_bytes(Encoding.X962, PublicFormat.UncompressedPoint)
    auth = os.urandom(16)
    return k, pub, auth


def _sub(endpoint="https://fcm.googleapis.com/fcm/send/abc123"):
    k, pub, auth = _ua()
    return k, auth, {"endpoint": endpoint, "keys": {"p256dh": P.b64u(pub), "auth": P.b64u(auth)}}


def _decrypt(body: bytes, ua_private, auth: bytes) -> bytes:
    """ถอดรหัสฝั่งเครื่องผู้ใช้ตาม RFC 8291 — ถ้าถอดได้ แปลว่าเบราว์เซอร์จริงก็ถอดได้"""
    import hashlib
    import hmac
    h = lambda key, data: hmac.new(key, data, hashlib.sha256).digest()
    salt, idlen = body[:16], body[20]
    as_pub, ct = body[21:21 + idlen], body[21 + idlen:]
    ua_pub = ua_private.public_key().public_bytes(Encoding.X962, PublicFormat.UncompressedPoint)
    secret = ua_private.exchange(ec.ECDH(), ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), as_pub))
    ikm = h(h(auth, secret), b"WebPush: info\x00" + ua_pub + as_pub + b"\x01")
    prk = h(salt, ikm)
    pt = AESGCM(h(prk, b"Content-Encoding: aes128gcm\x00\x01")[:16]).decrypt(
        h(prk, b"Content-Encoding: nonce\x00\x01")[:12], ct, None)
    assert pt.endswith(b"\x02")
    return pt[:-1]


# ─── การเข้ารหัส / ลายเซ็น ─────────────────────────────────────────────────────────

def test_encryption_matches_rfc8291_appendix_a():
    as_priv = ec.derive_private_key(int.from_bytes(P.unb64u("yfWPiYE-n46HLnH0KqZOF1fJJU3MYrct3AELtAQ-oRw"), "big"),
                                    ec.SECP256R1())
    body = P.encrypt(P.unb64u("V2hlbiBJIGdyb3cgdXAsIEkgd2FudCB0byBiZSBhIHdhdGVybWVsb24"),
                     P.unb64u("BCVxsr7N_eNgVRqvHtD0zTZsEc6-VV-JvLexhqUzORcxaOzi6-AYWXvTBHm4bjyPjs7Vd8pZGH6SRpkNtoIAiw4"),
                     P.unb64u("BTBZMqHH6r4Tts7J_aSIgg"), as_private=as_priv, salt=P.unb64u("DGv6ra1nlYgDCS1FRnbzlw"))
    header = P.unb64u("DGv6ra1nlYgDCS1FRnbzlwAAEABBBP4z9KsN6nGRTbVYI_c7VJSPQTBtkgcy27mlmlMoZIIgDll6e3vCYLocInmYWAmS6TlzAC8wEqKK6PBru3jl7A8")
    ct = P.unb64u("8pfeW0KbunFT06SuDKoJH9Ql87S1QUrdirN6GcG7sFz1y1sqLgVi1VhjVkHsUoEsbI_0LpXMuGvnzQ")
    assert body == header + ct


def test_device_can_decrypt_a_real_message():
    k, pub, auth = _ua()
    msg = json.dumps({"title": "แผ่นดินไหวใกล้คุณ"}, ensure_ascii=False).encode()
    assert _decrypt(P.encrypt(msg, pub, auth), k, auth) == msg


def test_vapid_signature_verifies_with_public_key():
    hdr = P.vapid_header("https://fcm.googleapis.com/fcm/send/xyz", now=NOW)
    t, k = hdr[len("vapid t="):].split(", k=")
    assert k == P.public_key() and len(P.unb64u(k)) == 65
    head, body, sig = t.split(".")
    claims = json.loads(P.unb64u(body))
    assert claims["aud"] == "https://fcm.googleapis.com" and claims["exp"] == int(NOW + 12 * 3600)
    assert claims["sub"].startswith(("https://", "mailto:"))
    raw = P.unb64u(sig)
    der = encode_dss_signature(int.from_bytes(raw[:32], "big"), int.from_bytes(raw[32:], "big"))
    pub = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), P.unb64u(k))
    pub.verify(der, f"{head}.{body}".encode(), ec.ECDSA(hashes.SHA256()))     # ไม่ผ่าน = raise


def test_vapid_key_is_created_once_and_kept_in_the_database():
    first = P.public_key()
    P.reset_for_tests()                     # เหมือนเซิร์ฟเวอร์เปิดใหม่หลัง deploy
    assert P.public_key() == first          # กุญแจเปลี่ยน = เครื่องที่สมัครไว้ทั้งหมดรับไม่ได้


# ─── ตรวจสิ่งที่หน้าเว็บส่งมา ─────────────────────────────────────────────────────

@pytest.mark.parametrize("url", [
    "https://fcm.googleapis.com/fcm/send/a", "https://updates.push.services.mozilla.com/wpush/v2/a",
    "https://web.push.apple.com/QAbc", "https://wns2-sg2p.notify.windows.com/w/?token=a",
])
def test_real_push_services_are_allowed(url):
    assert P.endpoint_ok(url)


@pytest.mark.parametrize("url", [
    "http://fcm.googleapis.com/fcm/send/a", "https://evil.example/fcm.googleapis.com", "https://fcm.googleapis.com.evil.example/a",
    "https://user@fcm.googleapis.com/a", "https://fcm.googleapis.com:8443/a", "https://127.0.0.1/a",
    "https://localhost/a", "", None, 5, "https://fcm.googleapis.com/" + "a" * 1200,
])
def test_server_never_posts_to_other_urls(url):
    assert not P.endpoint_ok(url)          # กันคนให้เซิร์ฟเวอร์ยิงไปที่อื่นแทน (SSRF)


def test_fake_keys_are_refused():
    _, _, good = _sub()
    assert P.parse_subscription(good)
    off_curve = b"\x04" + b"\x01" * 64
    for keys in ({"p256dh": P.b64u(off_curve), "auth": good["keys"]["auth"]},
                 {"p256dh": good["keys"]["p256dh"], "auth": P.b64u(b"short")},
                 {"p256dh": "!!!", "auth": "!!!"}, {}):
        assert P.parse_subscription({"endpoint": good["endpoint"], "keys": keys}) is None


# ─── เก็บน้อยที่สุด ───────────────────────────────────────────────────────────────

def test_only_the_11km_cell_is_stored():
    _, _, sub = _sub()
    r = P.subscribe(sub, 13.756331, 100.501765, lang="th")
    assert r["ok"] and r["cell"] == {"lat": 13.8, "lon": 100.5}
    s = P._all_subs()[0]
    assert (s["lat"], s["lon"]) == (13.8, 100.5)
    conn = P._conn()
    try:
        cols = [d[0] for d in conn.execute("SELECT * FROM push_subs").description]
    finally:
        conn.close()
    assert not {"email", "user_email", "ip"} & set(cols)      # ไม่ผูกบัญชี ไม่เก็บ IP


def test_same_device_updates_instead_of_duplicating_and_off_deletes():
    _, _, sub = _sub()
    P.subscribe(sub, *BKK)
    assert P.subscribe(sub, 18.79, 98.98)["new"] is False      # ย้ายไปเชียงใหม่
    subs = P._all_subs()
    assert len(subs) == 1 and (subs[0]["lat"], subs[0]["lon"]) == (18.8, 99.0)
    assert P.unsubscribe(sub["endpoint"]) is True
    assert P._all_subs() == []


def test_bad_location_is_refused():
    _, _, sub = _sub()
    assert P.subscribe(sub, 200, 0)["error"] == "bad_location"


# ─── เกณฑ์ภัย (ชุดเดียวกับ /nearby) ───────────────────────────────────────────────

def _q(qid, mag, lat, lon, min_ago, tsunami=False):
    return {"id": qid, "mag": mag, "lat": lat, "lon": lon, "time": NOW_MS - int(min_ago * 60000), "tsunami": tsunami,
            "place": "test"}


def _me(**kw):
    return {"id": 1, "lat": BKK[0], "lon": BKK[1], "kinds": {"quake", "hazard"}, "lang": "th", "sent": set(), **kw}


def test_felt_quake_nearby_is_sent():
    ev = P.matches(_me(), [_q("us1", 5.2, 13.9, 100.6, 8)], [], NOW_MS)
    assert ev and ev[0]["type"] == "quake" and ev[0]["key"] == "quake:us1" and ev[0]["min"] == 8


def test_old_far_or_small_quakes_are_not_sent():
    qs = [_q("old", 6.5, 13.9, 100.6, 90),          # เกิน 60 นาที
          _q("far", 4.6, 35.0, 135.0, 5),           # ญี่ปุ่น ไกลเกินรู้สึก
          _q("tiny", 2.6, 14.5, 101.5, 5)]          # เล็กเกินรู้สึก
    assert P.matches(_me(), qs, [], NOW_MS) == []


def test_big_quake_felt_far_away_like_myanmar_2025_is_sent():
    # มี.ค. 2568: M7.7 เมียนมา ~1,000 กม. จากกรุงเทพ คนกรุงเทพรู้สึกได้ — เกณฑ์ /nearby ให้ "เฝ้าดู" ที่ M7 ≤ 1,500 กม.
    ev = P.matches(_me(), [_q("us_mm", 7.7, 22.0, 95.9, 12)], [], NOW_MS)
    assert ev and ev[0]["type"] == "quake"


def test_undersea_quake_with_tsunami_flag_comes_first():
    ev = P.matches(_me(lat=7.9, lon=98.3), [_q("us_sea", 7.8, 3.3, 95.9, 6, tsunami=True)], [], NOW_MS)
    assert ev[0]["type"] == "tsunami"


def _g(gid, kind, level, lat, lon):
    return {"id": gid, "kind": kind, "level": level, "lat": lat, "lon": lon, "name": "x"}


def test_orange_or_red_disaster_nearby_is_sent_but_green_is_not():
    near = (13.9, 100.6)
    assert P.matches(_me(), [], [_g("FL1", "FL", "orange", *near)], NOW_MS)[0]["key"] == "gdacs:FL1:orange"
    assert P.matches(_me(), [], [_g("FL2", "FL", "green", *near)], NOW_MS) == []


def test_kind_switches_and_already_sent_are_respected():
    q = [_q("us1", 5.2, 13.9, 100.6, 8)]
    assert P.matches(_me(kinds={"hazard"}), q, [], NOW_MS) == []
    assert P.matches(_me(sent={"quake:us1"}), q, [], NOW_MS) == []


# ─── หนึ่งรอบ ─────────────────────────────────────────────────────────────────────

def _feeds(quakes=(), gdacs=()):
    return (lambda: (True, list(quakes))), (lambda: (True, list(gdacs)))


def test_tick_sends_once_and_never_repeats_the_same_event():
    k, auth, sub = _sub()
    P.subscribe(sub, *BKK, lang="th")
    got = []

    def post(url, body, headers):
        got.append((url, json.loads(_decrypt(body, k, auth)), headers))
        return 201

    gq, gg = _feeds([_q("us1", 5.2, 13.9, 100.6, 8)])
    r = P.tick(gq, gg, post, now=NOW)
    assert r["sent"] == 1 and len(got) == 1
    url, msg, headers = got[0]
    assert url == sub["endpoint"] and msg["title"] == "แผ่นดินไหวใกล้คุณ" and "M5.2" in msg["body"]
    assert msg["url"] == "/nearby" and headers["Content-Encoding"] == "aes128gcm"
    assert headers["Authorization"].startswith("vapid t=")
    assert P.tick(gq, gg, post, now=NOW + 300)["sent"] == 0 and len(got) == 1


def test_at_most_one_message_per_device_per_round():
    k, auth, sub = _sub()
    P.subscribe(sub, *BKK)
    sent = []
    gq, gg = _feeds([_q("a", 5.2, 13.9, 100.6, 8), _q("b", 5.0, 13.8, 100.4, 3)], [_g("FL1", "FL", "red", 13.9, 100.6)])
    P.tick(gq, gg, lambda u, b, h: sent.append(1) or 201, now=NOW)
    assert len(sent) == 1


def test_device_that_left_is_deleted():
    _, _, sub = _sub()
    P.subscribe(sub, *BKK)
    gq, gg = _feeds([_q("us1", 5.2, 13.9, 100.6, 8)])
    assert P.tick(gq, gg, lambda u, b, h: 410, now=NOW)["removed"] == 1
    assert P._all_subs() == []


def test_failed_send_is_retried_next_round():
    _, _, sub = _sub()
    P.subscribe(sub, *BKK)
    gq, gg = _feeds([_q("us1", 5.2, 13.9, 100.6, 8)])
    assert P.tick(gq, gg, lambda u, b, h: 0, now=NOW)["sent"] == 0
    assert P.tick(gq, gg, lambda u, b, h: 201, now=NOW + 300)["sent"] == 1


def test_rapid_ticks_are_skipped():
    _, _, sub = _sub()
    P.subscribe(sub, *BKK)
    gq, gg = _feeds()
    assert P.tick(gq, gg, now=NOW)["state"] == "done"
    assert P.tick(gq, gg, now=NOW + 10)["state"] == "too_soon"


def test_feed_down_sends_nothing_and_does_not_crash():
    _, _, sub = _sub()
    P.subscribe(sub, *BKK)
    r = P.tick(lambda: (False, []), lambda: (False, []), lambda u, b, h: 201, now=NOW)
    assert r["sent"] == 0 and r["quakes_ok"] is False


@pytest.mark.parametrize("lang", P.LANGS)
def test_every_language_has_every_message(lang):
    assert set(P.TEXT[lang]) == set(P.TEXT["en"])
    m = P.message({"type": "hazard", "key": "k", "level": 2, "km": 40, "kind": "TC", "level_name": "red"}, lang)
    assert "{" not in m["title"] + m["body"]


# ─── API ─────────────────────────────────────────────────────────────────────────

def test_api_key_and_subscribe_flow(client, monkeypatch):
    j = client.get("/api/push/key").json()
    assert j["enabled"] and len(P.unb64u(j["key"])) == 65
    sent = []
    monkeypatch.setattr(P, "send", lambda s, m, post=None: sent.append(m) or 201)
    _, _, sub = _sub()
    r = client.post("/api/push/subscribe", json={"sub": sub, "lat": 13.7563, "lon": 100.5018, "lang": "th"})
    assert r.status_code == 200 and r.json()["test_sent"] and sent[0]["title"] == "เปิดแจ้งเตือนแล้ว"
    assert client.post("/api/push/unsubscribe", json={"endpoint": sub["endpoint"]}).json()["removed"]


def test_api_refuses_non_push_endpoint(client, monkeypatch):
    monkeypatch.setattr(P, "send", lambda *a, **k: pytest.fail("ไม่ควรส่ง"))
    _, _, sub = _sub("https://attacker.example/hook")
    r = client.post("/api/push/subscribe", json={"sub": sub, "lat": 13.75, "lon": 100.5})
    assert r.status_code == 400 and r.json()["error"] == "bad_subscription"


def test_api_tick_needs_no_secret_and_is_safe_to_spam(client, monkeypatch):
    monkeypatch.setattr(P, "tick", lambda: {"ok": True, "state": "too_soon"})
    assert client.post("/api/push/tick").json()["state"] == "too_soon"


def test_service_worker_shows_and_opens_only_our_own_pages():
    sw = open("static/service-worker.js", encoding="utf-8").read()
    assert "addEventListener('push'" in sw and "addEventListener('notificationclick'" in sw
    assert "d.url.charAt(1) !== '/'" in sw          # //evil.example ไม่ใช่ลิงก์ในเว็บเรา


def test_page_sends_only_the_rounded_cell_and_asks_permission_on_tap():
    js = open("static/nearby.js", encoding="utf-8").read()
    block = js[js.index("$('push-on').addEventListener"):js.index("$('push-off').addEventListener")]
    assert "lat: here.lat, lon: here.lon" in block       # here ถูกปัดเป็นช่อง 0.1° แล้วใน check()
    assert block.index("Notification.requestPermission") < block.index("fetch(")


def test_wake_workflow_runs_every_5_minutes_with_no_secrets():
    wf = open(".github/workflows/alerts-tick.yml", encoding="utf-8").read()
    assert '"*/5 * * * *"' in wf and "/api/push/tick" in wf and "secrets." not in wf


# ─── ขั้นที่ 2: ฝุ่น PM2.5 กับอากาศร้อนจัด (พยากรณ์ Open-Meteo · เกณฑ์ชุดเดียวกับ /nearby) ─────────────────

def _wx(feels=33, pm=20):
    w = {"feels_max": feels, "temp_max": feels - 3, "rain_24h": 0, "rain_max_1h": 0, "gust_max": 10, "thunder": False}
    return w, {"pm25_now": pm, "pm25_24h": pm, "pm25_max": pm}


def _at_local(hour, lon=BKK[1]):
    """เวลา (วินาที) ที่ช่องนี้เป็น hour:00 ตามเวลาท้องถิ่นโดยประมาณ วันเดียวกับ NOW"""
    day0 = NOW - (NOW + lon / 15 * 3600) % 86400
    return day0 + hour * 3600


def _wme(**kw):
    return _me(kinds={"quake", "hazard", "haze", "heat"}, **kw)


def test_red_dust_and_dangerous_heat_are_sent_by_day():
    now = _at_local(10)
    w, a = _wx(feels=44, pm=82)
    ev = P.forecast_matches(_wme(), now, (now, w, a))
    assert {e["type"] for e in ev} == {"haze", "heat"}
    assert {e["value"] for e in ev} == {82, 44}


@pytest.mark.parametrize("feels,pm", [(39, 20), (41, 20), (33, 37), (33, 60), (33, 75)])
def test_ordinary_heat_and_orange_dust_are_not_sent(feels, pm):
    # กรุงเทพฯ รู้สึก 39–41°C ได้เกือบทั้งปี · ฝุ่นส้ม (37.5–75) หน้าแล้งเจอเกือบทุกวัน — ส่งทุกวันคนจะปิดแจ้งเตือนทิ้ง
    now = _at_local(10)
    assert P.forecast_matches(_wme(), now, (now, *_wx(feels, pm))) == []


def test_forecast_alerts_wait_for_daytime():
    w, a = _wx(feels=45, pm=90)
    for h in (0, 3, 6, 21, 23):
        assert P.forecast_matches(_wme(), _at_local(h), (0, w, a)) == [], h
    assert P.forecast_matches(_wme(), _at_local(7), (0, w, a))


def test_once_a_day_unless_it_gets_worse():
    now = _at_local(9)
    w, a = _wx(pm=90)
    first = P.forecast_matches(_wme(), now, (now, w, a))
    assert len(first) == 1
    sent = {first[0]["key"]}
    assert P.forecast_matches(_wme(sent=sent), now + 3 * 3600, (now, w, a)) == []
    w2, a2 = _wx(pm=160)                                   # ขึ้นเป็นอันตราย (> 150) = ควรรู้อีกครั้ง
    again = P.forecast_matches(_wme(sent=sent), now + 3 * 3600, (now, w2, a2))
    assert len(again) == 1 and again[0]["level"] == 3 and again[0]["key"] != first[0]["key"]
    assert P.forecast_matches(_wme(sent=sent), now + 24 * 3600, (now, w, a))   # วันใหม่ส่งได้


def test_quake_comes_before_dust_even_when_dust_is_worse():
    now = _at_local(10)
    P._wdata[BKK] = (now, *_wx(pm=200))
    q = dict(_q("us1", 4.6, 13.9, 100.6, 0), time=int(now * 1000) - 5 * 60000)
    ev = P.matches(_wme(), [q], [], int(now * 1000), weather=True)
    assert ev[0]["type"] == "quake" and ev[-1]["type"] == "haze"


def test_people_who_turned_on_before_stage_2_keep_what_they_agreed_to():
    now = _at_local(10)
    assert P.forecast_matches(_me(), now, (now, *_wx(feels=48, pm=120))) == []


def test_new_subscriptions_include_dust_and_heat():
    _, _, sub = _sub()
    r = P.subscribe(sub, *BKK)
    assert set(r["kinds"]) == {"quake", "hazard", "haze", "heat", "rain"}


def test_each_cell_is_checked_at_most_every_3_hours_and_people_share_it():
    calls = []
    gw = lambda la, lo: calls.append(("w", la, lo)) or (True, _wx()[0])
    ga = lambda la, lo: calls.append(("a", la, lo)) or (True, _wx()[1])
    subs = [_wme(id=1), _wme(id=2), _wme(id=3, lat=18.8, lon=99.0)]
    now = _at_local(10)
    assert P.refresh_weather(subs, now, gw, ga) == 2 and len(calls) == 4        # 2 ช่อง × (อากาศ + ฝุ่น)
    assert P.refresh_weather(subs, now + 600, gw, ga) == 0 and len(calls) == 4
    assert P.refresh_weather(subs, now + P.WEATHER_EVERY, gw, ga) == 2


def test_no_forecast_calls_at_night_or_for_old_subscriptions():
    calls = []
    gw = lambda la, lo: calls.append(1) or (True, _wx()[0])
    assert P.refresh_weather([_wme()], _at_local(2), gw, gw) == 0
    assert P.refresh_weather([_me()], _at_local(10), gw, gw) == 0
    assert calls == []


def test_only_the_rounded_cell_goes_to_the_weather_source():
    _, _, sub = _sub()
    P.subscribe(sub, 13.7563, 100.5018)
    seen = []
    gw = lambda la, lo: seen.append((la, lo)) or (True, _wx()[0])
    ga = lambda la, lo: seen.append((la, lo)) or (True, _wx()[1])
    gq, gg = _feeds()
    P.tick(gq, gg, lambda u, b, h: 201, now=_at_local(10), get_weather=gw, get_air=ga)
    assert seen and all(p == (13.8, 100.5) for p in seen)


def test_failed_forecast_is_retried_soon_not_after_3_hours():
    bad = lambda la, lo: (False, None)
    now = _at_local(10)
    P.refresh_weather([_wme()], now, bad, bad)
    assert P.refresh_weather([_wme()], now + 600, bad, bad) == 0
    assert P.refresh_weather([_wme()], now + P.WEATHER_RETRY, bad, bad) == 1


def test_cells_of_people_who_left_are_forgotten():
    good = lambda la, lo: (True, _wx()[0])
    now = _at_local(10)
    P.refresh_weather([_wme(), _wme(id=2, lat=18.8, lon=99.0)], now, good, good)
    P.refresh_weather([_wme()], now + 60, good, good)
    assert set(P._wdata) == {BKK}


def test_round_caps_cells_and_oldest_wait_goes_first(monkeypatch):
    monkeypatch.setattr(P, "WEATHER_MAX_CELLS", 2)
    good = lambda la, lo: (True, _wx()[0])
    subs = [_wme(id=i, lat=13.0 + i / 10, lon=100.5) for i in range(5)]
    now = _at_local(10)
    assert P.refresh_weather(subs, now, good, good) == 2
    assert P.refresh_weather(subs, now + 300, good, good) == 2          # ช่องที่ยังไม่ได้เช็กได้คิวต่อ
    assert len(P._wdata) == 4


def test_tick_sends_dust_once_with_real_text():
    k, auth, sub = _sub()
    P.subscribe(sub, *BKK, lang="th")
    got = []

    def post(url, body, headers):
        got.append(json.loads(_decrypt(body, k, auth)))
        return 201

    w, a = _wx(pm=88)
    gq, gg = _feeds()
    now = _at_local(10)
    r = P.tick(gq, gg, post, now=now, get_weather=lambda *c: (True, w), get_air=lambda *c: (True, a))
    assert r["sent"] == 1 and r["weather_cells"] == 1
    assert got[0]["title"] == "ฝุ่น PM2.5 สูงแถวคุณ" and "88 µg/m³" in got[0]["body"] and got[0]["url"] == "/nearby"
    assert P.tick(gq, gg, post, now=now + 3600, get_weather=lambda *c: (True, w), get_air=lambda *c: (True, a))["sent"] == 0


def test_broken_forecast_never_blocks_an_earthquake_alert():
    _, _, sub = _sub()
    P.subscribe(sub, *BKK)

    def boom(*c):
        raise RuntimeError("down")

    gq, gg = _feeds([_q("us1", 5.2, 13.9, 100.6, 8)])
    r = P.tick(gq, gg, lambda u, b, h: 201, now=NOW, get_weather=boom, get_air=boom)
    assert r["sent"] == 1


@pytest.mark.parametrize("lang", P.LANGS)
def test_dust_and_heat_messages_exist_in_every_language(lang):
    for t, v in (("haze", 90), ("heat", 45)):
        m = P.message({"type": t, "key": f"{t}:2026-12-16:2", "level": 2, "km": 0, "value": v}, lang)
        assert "{" not in m["title"] + m["body"] and str(v) in m["body"]


# ─── ขั้นที่ 3: ฝนหนักมาก (เกณฑ์ "ระวัง" ของ /nearby: สะสม 24 ชม. เกิน 90 มม. หรือชั่วโมงเดียว 30 มม. ขึ้นไป) ─────────

def _rain(r24, r1):
    w, a = _wx()
    return {**w, "rain_24h": r24, "rain_max_1h": r1}, a


def _rme(**kw):
    return _me(kinds={"quake", "hazard", "haze", "heat", "rain"}, **kw)


def test_very_heavy_rain_is_sent_with_24h_amount():
    now = _at_local(10)
    ev = P.forecast_matches(_rme(), now, (now, *_rain(118.4, 22)))
    assert [(e["type"], e["value"], e["flash"]) for e in ev] == [("rain", 118, False)]
    m = P.message(ev[0], "th")
    assert m["title"] == "ฝนหนักมากแถวคุณ" and "118 มม. ใน 24 ชม." in m["body"]


def test_one_hour_downpour_is_sent_as_flash_flood_risk():
    now = _at_local(10)
    ev = P.forecast_matches(_rme(), now, (now, *_rain(52, 34.6)))
    assert [(e["type"], e["value"], e["flash"]) for e in ev] == [("rain", 35, True)]
    assert "35 mm of rain in a single hour" in P.message(ev[0], "en")["body"]


@pytest.mark.parametrize("r24,r1", [(0, 0), (40, 12), (89, 29), (90, 20)])
def test_ordinary_rainy_days_are_not_sent(r24, r1):
    # ฤดูฝนไทยฝน 35–90 มม. ได้บ่อย (ระดับ "เฝ้าดู" ในหน้า /nearby) — ส่งทุกวันคนจะปิดแจ้งเตือนทิ้ง
    now = _at_local(10)
    assert P.forecast_matches(_rme(), now, (now, *_rain(r24, r1))) == []


def test_rain_is_once_a_day_and_waits_for_daytime():
    w, a = _rain(130, 40)
    assert P.forecast_matches(_rme(), _at_local(2), (0, w, a)) == []
    now = _at_local(8)
    first = P.forecast_matches(_rme(), now, (now, w, a))
    assert len(first) == 1
    assert P.forecast_matches(_rme(sent={first[0]["key"]}), now + 3 * 3600, (now, w, a)) == []


def test_people_already_subscribed_get_rain_without_subscribing_again():
    assert "rain" in P._kinds("quake,hazard,haze,heat")
    assert P._kinds("quake,hazard") == {"quake", "hazard"}         # ยังรับเท่าที่ตกลงไว้ตอนขั้นแรก


def test_tick_sends_rain_to_an_existing_subscriber():
    k, auth, sub = _sub()
    P.subscribe(sub, *BKK, lang="en")
    conn = P._conn()
    conn.execute("UPDATE push_subs SET kinds = 'quake,hazard,haze,heat'")       # สมัครไว้ก่อนมีเตือนฝน
    conn.commit()
    conn.close()
    got = []

    def post(url, body, headers):
        got.append(json.loads(_decrypt(body, k, auth)))
        return 201

    w, a = _rain(140, 25)
    gq, gg = _feeds()
    r = P.tick(gq, gg, post, now=_at_local(11), get_weather=lambda *c: (True, w), get_air=lambda *c: (True, a))
    assert r["sent"] == 1 and got[0]["title"] == "Very heavy rain near you" and "140 mm" in got[0]["body"]


@pytest.mark.parametrize("lang", P.LANGS)
def test_rain_messages_exist_in_every_language(lang):
    for flash in (False, True):
        m = P.message({"type": "rain", "key": "rain:2026-12-17:2", "level": 2, "km": 0, "value": 97, "flash": flash}, lang)
        assert "{" not in m["title"] + m["body"] and "97" in m["body"]
    assert P.TEXT[lang]["rain_b"] != P.TEXT[lang]["rainf_b"]
