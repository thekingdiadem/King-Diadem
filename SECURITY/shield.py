"""
SECURITY/shield.py — โล่แบบแบน "เงื่อนไข" ไม่ใช่แบน "คำ"

เจ้าของโปรเจกต์: "แพลตฟอร์มส่วนมากแบนคำ แต่ไม่แบนเงื่อนไข คนโกงเลยลอยนวล · แฮกเกอร์หาได้นับล้านรูปแบบในเสี้ยววิ
เราไม่ต้องสร้างรูปแบบมากกว่าเพื่อชนะ แต่ทำให้รูปแบบแฮ็กไม่ได้แต่แรก · บังคับให้ฝั่งนั้นต้องสร้างรูปแบบไม่จำกัดแทนเรา
ทำให้รูปแบบกับการไม่มีรูปแบบเป็นของเดียวกัน · ต่อให้คอมแรงระดับแสง มาที่นี่ก็ช้าเหมือนเต่าคลาน"

ทำยังไง:
1. รู้จักตัวเอง ไม่ไล่จดศัตรู (positive model) — เราจดแค่ "รูปร่างของเรา": เส้นทางที่มีจริงและ method ที่รับจริง
   (อ่านจากแอปเองตอนเปิด ไม่ต้องดูแลรายการมือ) สิ่งที่อยู่นอกรูปร่างนี้ จะเป็นช่องโหว่แบบที่ 1 หรือแบบที่ 1,000,000
   ก็ตกถังเดียวกัน — เราไม่ต้องรู้จักมันเลย
2. ไม่มีสัญญาณให้เรียนรู้ — สิ่งที่อยู่นอกรูปร่างได้คำตอบหน้าตาเดียวกันทุกครั้ง (404 ข้อความเดียว ไม่บอกว่าเพราะอะไร)
   ยิงล้านแบบก็ได้คำตอบเดียวกันล้านครั้ง ไม่มีอะไรบอกว่า "ใกล้แล้ว" (ทางเข้าจริงของผู้ใช้ไม่ถูกแตะ)
3. แบนเงื่อนไข ไม่แบนคำ — นับ "พฤติกรรม" ไม่ใช่เนื้อหา: เคาะประตูที่ไม่มีอยู่จริง · รหัสผ่าน/สิทธิ์ผิดซ้ำ · ส่งข้อมูลรูปร่างผิด
   · ใช้ method ผิด · คนจริงแทบไม่ทำแบบนี้ติดกันหลายครั้ง แต่เครื่องสแกนต้องทำ (มันไม่มีทางอื่นจะหาช่อง)
   คะแนนจางลงเองตามเวลา (ครึ่งชีวิต 10 นาที) — ไม่มีใครถูกตราหน้าถาวร
4. เต่าคลาน (tarpit) — เกินเกณฑ์แล้ว ทุกคำขอจาก IP นั้นถูกหน่วงแบบทวีคูณ (สูงสุด 15 วิ) และทำได้ทีละคำขอ
   ยิงขนานไม่ได้ · คอมเร็วแค่ไหนก็ได้แค่ไม่กี่คำขอต่อนาที · ฝั่งเราไม่เปลืองแรง (asyncio.sleep ไม่กิน CPU/thread)
   ถ้าถูกหน่วงพร้อมกันเกิน 200 คำขอ ตอบ 429 ทันที (ไม่ให้การหน่วงกลายเป็นช่องให้ถล่มเรา)

5. เวลาเป็นเอกภาพ — คำตอบที่ถูกปฏิเสธทุกแบบ (404 ของโล่ · 401/403/404/405 ของแอป) ใช้เวลาเท่ากัน (EVEN_S)
   เดิมทางที่ไม่มีจริงตอบเร็วกว่าทางที่มีจริงแต่ไม่มีสิทธิ์ คนจับเวลาเก่งยังพอแยกออก · ตอนนี้ทุกประตูที่ปิดดังเท่ากัน
   คำขอที่สำเร็จและทางแชทวิกฤตไม่ถูกแตะ — ช้าลงเฉพาะคนที่กำลังเคาะประตูผิด

6. จำจังหวะการเดิน ไม่ใช่แค่ที่อยู่ — เครื่องสแกนเปลี่ยน IP ได้เป็นพัน แต่ "ท่าเดิน" ของมันเหมือนเดิม
   (ชื่อโปรแกรม ภาษา การบีบอัด และลำดับหัวข้อที่ส่งมา) โล่จำท่าเดินนี้ด้วย คะแนนจางลงเองเหมือนกัน
   ท่าเดินใช้หน่วงเฉพาะตอน "เคาะประตูที่ไม่มีจริง" เท่านั้น — คนจริงที่บังเอิญใช้เบราว์เซอร์รุ่นเดียวกับเครื่องสแกน
   เข้าทางที่มีจริงได้ตามปกติ ไม่มีใครเดือดร้อนเพราะหน้าตาคล้ายคนอื่น

7. ประตูลวงที่หมุนเวียน — ทุกวันมีเส้นทางลวงชุดใหม่ สร้างจากกุญแจลับของเรา (HMAC กับ SECRET_KEY) วางไว้ใน robots.txt
   ที่เดียว — คนจริงไม่เคยเปิด เบราว์เซอร์ไม่เคยเดินไป มีแต่เครื่องสแกนที่อ่าน "ห้ามเข้า" แล้วพุ่งเข้าไป
   เหยียบเมื่อไหร่ = เต่าทันที ทั้ง IP และท่าเดิน · คำตอบหน้าตาและเวลาเหมือนทุกประตู ไม่รู้ด้วยซ้ำว่าเหยียบกับดัก
   ข้ามวันประตูเก่าหมดอายุ (เก็บของเมื่อวานไว้อีกวันเผื่อคนข้ามเที่ยงคืน) — สิ่งที่เขาเรียนรู้ไปเมื่อกี้กลายเป็นของเก่า
   เราไม่ต้องสร้างกับดักใหม่เอง เวลาเป็นคนหมุนให้

8. ถังน้ำต่อคน — คำขอที่ถูกต้องทุกอย่างแต่มารัวผิดมนุษย์ (เอเจนต์ฝูงใหญ่) หยุดที่ประตู ไม่ถึงแอป
   เปิดหน้าเว็บปกติใช้ราว 40 คำขอ ถังใส่ได้ FLOOD_BURST และเติม FLOOD_RATE ต่อวินาที คนใช้มือถือ IP เดียวกันหลายคนยังพอ
   ทางแชทมีถังแยก ล้นเมื่อไรคำตอบ 429 ยังมีเบอร์ฉุกเฉินครบ — คนจริงที่ติดอยู่ใน IP เดียวกับฝูงยังได้เบอร์

ความเมตตาที่ตั้งใจใส่ไว้ (คนจริงต้องไม่เดือดร้อน):
- ไม่บล็อกถาวร ไม่ตัดใครออก — แค่ช้าลง · คนไทยหลายคนใช้ IP มือถือร่วมกัน (CGNAT) ห้ามให้คนหนึ่งทำอีกคนเข้าไม่ได้
- ทางแชท (/run ฯลฯ) ไม่ถูกหน่วงเลย — คนในวิกฤตต้องได้เบอร์ทันที เส้นนี้มี rate limit ของตัวเองอยู่แล้ว
- คำขอที่สำเร็จ (2xx) ลดคะแนนลง — คนจริงใช้เว็บจริง สแกนเนอร์ไม่ค่อยได้ 2xx
- ไฟล์ static ที่ไม่มี (ลิงก์เก่า) นับเบามาก

ข้อจำกัดที่ต้องบอกตรงๆ: ไม่มีระบบไหน "แฮ็กไม่ได้" 100% — โล่นี้ทำให้การหาช่อง "แพงและมืด" มาก
แต่ช่องที่อยู่ในรูปร่างของเราเอง (บั๊กในเส้นทางที่มีจริง) ยังต้องปิดด้วยเทสต์และการตรวจโค้ดเหมือนเดิม
"""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import math
import re
import time
from collections import OrderedDict

from core.hotlines import EMS_TH, MENTAL_TH

HALF_LIFE_S = 600.0
THRESHOLD = 8.0
MAX_DELAY_S = 15.0
EVEN_S = 0.4          # เวลาเป็นเอกภาพ: คำตอบที่ถูกปฏิเสธทุกแบบ ออกไม่เร็วกว่านี้ — จับเวลาแล้วแยกไม่ออกว่าเจออะไร
MAX_TRAPPED = 200
MAX_IPS = 20000
FLOOD_BURST, FLOOD_RATE = 600.0, 20.0          # ทุกหน้า: คำขอที่มาทีเดียวได้ · เติมต่อวินาที
CHAT_BURST, CHAT_RATE = 60.0, 1.0              # /run /decision /simulate (แอปจำกัด 20 ครั้ง/นาทีอยู่แล้ว ชั้นนี้กันไม่ให้ถึงแอป)
CHAT_PATHS = ("/run", "/decision", "/simulate")
_FLOOD_MSG = ("ส่งมาถี่มากในช่วงสั้นๆ ค่ะ พักหนึ่งนาทีแล้วลองใหม่นะคะ — ถ้าเป็นเรื่องด่วน โทรได้เลยไม่ต้องรอ: " + EMS_TH + " เจ็บป่วยฉุกเฉิน · 191 ตำรวจ · "
              + MENTAL_TH + " สายด่วนสุขภาพจิต (24 ชม.) · 1300 ศูนย์ช่วยเหลือสังคม | Too many requests. If this is urgent, call now: "
              "Thailand " + EMS_TH + " / 191 / " + MENTAL_TH + ", elsewhere your local emergency number or findahelpline.com")
_FLOOD_CHAT = json.dumps({"error": _FLOOD_MSG}, ensure_ascii=False).encode()
_FLOOD_PLAIN = b'{"detail":"Too Many Requests"}'
NO_DELAY = ("/run", "/decision", "/simulate", "/health", "/api/crisis")
WEIGHT = {404: 1.0, 405: 1.0, 401: 2.0, 403: 2.0, 400: 0.5, 413: 1.0, 422: 0.5}
_UNIFORM = json.dumps({"detail": "Not Found"}, separators=(",", ":")).encode()   # ตรงกับ 404 ของแอปทุกไบต์ — แยกไม่ออกว่าเจอโล่หรือเจอแอป


class _Ledger:
    def __init__(self):
        self.d: "OrderedDict[str, list]" = OrderedDict()   # ip → [score, t, busy]

    def get(self, ip: str, now: float) -> list:
        e = self.d.get(ip)
        if e is None:
            e = self.d[ip] = [0.0, now, 0]
            while len(self.d) > MAX_IPS:
                self.d.popitem(last=False)
        else:
            e[0] *= math.pow(.5, (now - e[1]) / HALF_LIFE_S)
            e[1] = now
            self.d.move_to_end(ip)
        return e


class _Buckets:
    """ถังโทเคนต่อคน: ใช้หนึ่งต่อคำขอ เติมเองตามเวลา · จำกัดจำนวนถัง (ฝูงเปลี่ยนที่อยู่ไม่ทำให้หน่วยความจำโต)"""
    def __init__(self):
        self.d: "OrderedDict[str, list]" = OrderedDict()    # key → [โทเคนที่เหลือ, เวลา]

    def take(self, key: str, burst: float, rate: float, now: float) -> bool:
        b = self.d.get(key)
        if b is None:
            b = self.d[key] = [burst, now]
            while len(self.d) > MAX_IPS:
                self.d.popitem(last=False)
        else:
            b[0] = min(burst, b[0] + (now - b[1]) * rate)
            b[1] = now
            self.d.move_to_end(key)
        if b[0] < 1.0:
            return False
        b[0] -= 1.0
        return True


def gait_of(scope) -> str:
    """ท่าเดิน: สิ่งที่ไม่เปลี่ยนตาม IP — ชื่อโปรแกรม ภาษา การบีบอัด และลำดับชื่อหัวข้อ"""
    hs = list(scope.get("headers") or ())
    d = dict(hs)
    names = b",".join(k.lower() for k, _ in hs if k.lower() not in (b"host", b"content-length", b"cookie", b"x-forwarded-for", b"x-real-ip"))
    raw = b"|".join((d.get(b"user-agent", b"-"), d.get(b"accept-language", b"-"), d.get(b"accept-encoding", b"-"), names))
    return "g:" + hashlib.blake2b(raw, digest_size=8).hexdigest()


MIRAGE_PERIOD_S = 86400
MIRAGE_COUNT = 3
_MIRAGE_WORDS = ("admin", "backup", "internal", "staging", "private", "old", "api-v0", "debug", "config", "export")


def mirages(secret: bytes, wall: float, back: int = 1) -> list:
    """ประตูลวงของช่วงเวลานี้ (และช่วงก่อนหน้า back ช่วง) — คำนวณจากกุญแจลับ คนนอกเดาล่วงหน้าไม่ได้"""
    w = int(wall // MIRAGE_PERIOD_S)
    out = []
    for k in range(w - back, w + 1):
        for i in range(MIRAGE_COUNT):
            h = hmac.new(secret, f"{k}:{i}".encode(), hashlib.sha256).hexdigest()
            out.append(f"/{_MIRAGE_WORDS[int(h[:2], 16) % len(_MIRAGE_WORDS)]}-{h[2:10]}/")
    return out


def delay_for(score: float) -> float:
    if score < THRESHOLD:
        return 0.0
    return min(MAX_DELAY_S, 0.5 * 2 ** ((score - THRESHOLD) / 2))


def shape_of(app) -> list:
    """รูปร่างของเรา: (regex เส้นทาง, methods) อ่านจากแอปเอง"""
    out = []
    todo = list(getattr(app, "routes", []))
    while todo:
        r = todo.pop(0)
        rx = getattr(r, "path_regex", None)
        if rx is None:
            # FastAPI รุ่นใหม่เก็บ router ที่ include_router ไว้เป็นก้อนเดียว (_IncludedRouter) ไม่มี path_regex
            # เดิมข้ามทั้งก้อน → robots.txt · sitemap.xml · /privacy … กลายเป็น "นอกรูปร่าง"
            # Google ขอ sitemap ได้ 404 ตั้งแต่ ธ.ค. 2569 (Search Console: ดึงข้อมูลไม่ได้) — แตกก้อนออกมาอ่านทีละเส้นทาง
            sub = getattr(r, "effective_candidates", None)
            if callable(sub):
                sub = sub()
            if sub is None:
                sub = getattr(getattr(r, "original_router", None), "routes", None)
            todo.extend(sub or [])
            continue
        ms = getattr(r, "methods", None)
        out.append((rx, set(ms) if ms else None))
    return out


class ShieldMiddleware:
    def __init__(self, app, ip_of=None, shape_from=None, clock=time.monotonic, sleep=asyncio.sleep,
                 secret=None, wall=time.time):
        self.app, self.ip_of, self.shape_from = app, ip_of, shape_from
        self.secret = secret.encode() if isinstance(secret, str) else secret
        self.wall = wall
        self.clock, self.sleep = clock, sleep
        self.book, self.gait, self.trapped, self._shape = _Ledger(), _Ledger(), 0, None
        self.water, self.flooded = _Buckets(), 0

    def _known(self, path: str, method: str) -> bool:
        if path.startswith("/static/"):
            return True                        # ไฟล์ static: StaticFiles ตัดสินเอง (ลิงก์เก่านับเบา)
        if self._shape is None and self.shape_from is not None:
            self._shape = shape_of(self.shape_from())
        # เส้นทางที่มีจริงแต่ method ผิด ปล่อยให้แอปตอบ 405 ตามมาตรฐาน (นับคะแนนตอนตอบกลับ)
        return any(rx.match(path) for rx, _ in self._shape or ())

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            return await self.app(scope, receive, send)
        try:
            ip = self.ip_of(scope) if self.ip_of else (scope.get("client") or ("?",))[0]
        except Exception:  # noqa: BLE001
            ip = "?"
        path, method = scope.get("path", ""), scope.get("method", "GET")
        start = self.clock()
        chat = path in CHAT_PATHS
        if not (self.water.take("c|" + ip, CHAT_BURST, CHAT_RATE, start) if chat
                else self.water.take(ip, FLOOD_BURST, FLOOD_RATE, start)):
            self.flooded += 1
            return await _plain(send, 429, _FLOOD_CHAT if chat else _FLOOD_PLAIN)
        e = self.book.get(ip, start)
        browser = method == "GET" and b"text/html" in dict(scope.get("headers") or ()).get(b"accept", b"")
        even = not path.startswith(NO_DELAY) and not browser   # คนเปิดลิงก์เสียด้วยเบราว์เซอร์ได้หน้า 404 สวยๆ ทันที

        async def _evenly():
            if even:
                pad = EVEN_S - (self.clock() - start)
                if pad > 0:
                    await self.sleep(pad)

        shaped = self._shape is not None or self.shape_from is not None
        outside = shaped and not self._known(path, method)
        g = self.gait.get(gait_of(scope), start) if outside else None
        wait = 0.0 if path.startswith(NO_DELAY) else max(delay_for(e[0]), delay_for(g[0]) if g else 0.0)
        if wait:
            if self.trapped >= MAX_TRAPPED or e[2] >= 1:
                e[0] += .5
                return await _plain(send, 429, b'{"detail":"Too Many Requests"}')
            self.trapped += 1
            e[2] += 1
            try:
                await self.sleep(wait)
            finally:
                self.trapped -= 1
                e[2] -= 1

        if self.secret and method == "GET" and path == "/robots.txt" and outside:
            now_doors = mirages(self.secret, self.wall(), back=0)
            body = ("User-agent: *\n" + "".join(f"Disallow: {d}\n" for d in now_doors)).encode()
            return await _plain(send, 200, body, b"text/plain; charset=utf-8")

        if self.secret and outside and any(path.startswith(d) for d in mirages(self.secret, self.wall())):
            e[0] += THRESHOLD + 4                # เหยียบประตูลวง = เต่าทันที
            g[0] += THRESHOLD + 4
            await _evenly()
            return await _plain(send, 404, _UNIFORM)

        if outside:
            e[0] += WEIGHT[404]
            g[0] += WEIGHT[404]
            if not browser:
                await _evenly()
                return await _plain(send, 404, _UNIFORM)  # นอกรูปร่าง = คำตอบเดียวกันเสมอ
            # คนเปิดลิงก์ผิดด้วยเบราว์เซอร์ ยังได้หน้า 404 สวยๆ ตามเดิม (แต่นับคะแนนเหมือนกัน)

        code = {"c": 500}

        async def _send(m):
            if m.get("type") == "http.response.start":
                code["c"] = int(m.get("status", 500))
                if code["c"] in WEIGHT:
                    await _evenly()            # ประตูที่ปิด ไม่ว่าเพราะอะไร ดังเท่ากัน
            await send(m)

        await self.app(scope, receive, _send)
        c = code["c"]
        if 200 <= c < 300:
            e[0] = max(0.0, e[0] - .5)
        else:
            w = WEIGHT.get(c, 0.0)
            e[0] += w * (.25 if path.startswith("/static/") else 1)

    def stats(self) -> dict:
        now = self.clock()
        slow = sum(1 for ip in list(self.book.d) if delay_for(self.book.get(ip, now)[0]) > 0)
        return {"watched_ips": len(self.book.d), "slowed_ips": slow, "trapped_now": self.trapped, "flood_stopped": self.flooded}


async def _plain(send, status: int, body: bytes, ctype: bytes = b"application/json"):
    await send({"type": "http.response.start", "status": status,
                "headers": [(b"content-type", ctype), (b"content-length", str(len(body)).encode())]})
    await send({"type": "http.response.body", "body": body})
