"""
core/fair_share.py — คนเดียว (หรือเอเจนต์ฝูงเดียว) ใช้แรงเซิร์ฟเวอร์เกินส่วนของตัวเองไม่ได้

ที่มา: นับ "จำนวนครั้ง" อย่างเดียวไม่พอ เพราะข้อความแต่ละข้อความหนักไม่เท่ากัน
เซิร์ฟเวอร์มีเครื่องเดียว ใครใช้ CPU หมด ทุกคนรอ รวมถึงคนที่กำลังวิกฤต

กติกา (ไม่ดูว่าเป็นคนหรือ AI ดูแค่แรงที่ใช้ — ฝั่งโน้นฉลาดแค่ไหนก็ใช้ได้เท่าส่วนของตัวเอง):
1. คิวเดียว ทำพร้อมกันไม่กี่ข้อความ — คนที่เพิ่งใช้น้อยและข้อความสั้นได้คิวก่อน ("ช่วยด้วย" ไม่ต้องรอข้อความยาวของฝูง)
   ข้อความยาวใช้ช่องพร้อมกันได้ไม่เกินครึ่ง คนเดียวก็ไม่เกินครึ่ง · ระหว่างรอ AI ตอบ คืนช่องให้คนอื่น (waiting)
2. งบ CPU ต่อคนต่อนาที — วัดเวลาที่ใช้จริง ไม่เดาจากเนื้อหา
3. จำนวนข้อความที่ค้างอยู่ ต่อคน และรวมทั้งระบบ — มากี่ที่อยู่ก็ได้ ระบบยังเหลือเธรดไว้ให้หน้าอื่น
4. โควตา AI ของวัน: กันส่วนหนึ่งไว้ให้คนที่ยืนยันตัวแล้ว — ฝูงที่ไม่ล็อกอินใช้ของทุกคนจนหมดไม่ได้

เกินส่วน ≠ ถูกตัดทิ้ง: ยังได้เบอร์ฉุกเฉินในภาษาของตัวเองทันที (core/last_resort) ซึ่งแทบไม่ใช้แรงเลย
ตัวนับอยู่ในหน่วยความจำ (เซิร์ฟเวอร์รัน 1 worker) ไม่เก็บข้อความ ไม่ลงฐานข้อมูล
"""
from __future__ import annotations

import os
import threading
import time
from contextlib import contextmanager


def _num(name: str, default: float) -> float:
    try:
        return max(0.0, float(os.getenv(name, default)))
    except ValueError:
        return default


WINDOW_S = 60.0
CPU_PER_MIN = _num("KD_CPU_PER_MIN", 12)            # วินาที CPU ต่อคนต่อนาที (ข้อความสั้นทั่วไปใช้ ~0.1–0.4)
PER_PERSON = int(_num("KD_RUN_PER_PERSON", 8))      # ข้อความที่ค้างอยู่ของคนเดียว (IP มือถือใช้ร่วมกันหลายคน จึงไม่ตั้งต่ำ)
TOTAL = int(_num("KD_RUN_TOTAL", 40))               # รวมทุกคน — น้อยกว่าเธรดทั้งหมด (KD_THREADS 120) มาก เหลือไว้ให้หน้าอื่นและฐานข้อมูล
# คิดพร้อมกันกี่ข้อความ (ไม่นับที่รอ AI) — Python ใช้ CPU ได้ทีละเธรด เพิ่มแล้วไม่เร็วขึ้น มีแต่ทำให้คำขอสั้นๆ ของคนอื่นรอนาน
# ซ้อม 1,000 ตัวรุม (scripts/army_drill.py): 4 ช่อง คำขอหมดเวลา 657 ครั้ง · 2 ช่อง 1 ครั้ง
ACTIVE = max(2, int(_num("KD_RUN_ACTIVE", 2)))
WAIT_S = _num("KD_RUN_WAIT_S", 20)                  # รอคิวได้นานสุด แล้วตอบทางลัด (มีเบอร์ฉุกเฉิน) ดีกว่าค้างเงียบ
LONG_CHARS = 400                                    # ยาวกว่านี้นับเป็นข้อความยาว
RESERVED = min(0.9, _num("KD_AI_RESERVED", 0.3))    # สัดส่วนโควตา AI ของวันที่กันไว้ให้คนที่ยืนยันตัวแล้ว
MAX_KEYS = 20000

_lock = threading.Lock()
_tls = threading.local()
_cpu: dict = {}          # คน → [(เวลา, วินาที CPU), ...]
_busy: dict = {}         # คน → จำนวนที่ค้างอยู่
_total = 0
_active: list = []       # _Turn ที่กำลังคิด
_queue: list = []        # _Turn ที่รอคิว
_seq = 0
_shed = {"cpu": 0, "person": 0, "total": 0, "wait": 0}


class _Turn:
    __slots__ = ("who", "long", "rank", "go")

    def __init__(self, who: str, long: bool, rank: tuple):
        self.who, self.long, self.rank, self.go = who, long, rank, threading.Event()


def _used(who: str, now: float) -> float:
    rows = [r for r in _cpu.get(who, ()) if now - r[0] < WINDOW_S]
    if rows:
        _cpu[who] = rows
    else:
        _cpu.pop(who, None)
    return sum(r[1] for r in rows)


def _dispatch() -> None:
    """ปล่อยคิว (ต้องถือ _lock) — เรียงตาม rank · ข้อความยาวและคนเดียวกันใช้ได้ไม่เกินครึ่งของช่อง"""
    half = ACTIVE // 2
    for t in sorted(_queue, key=lambda t: t.rank):
        if len(_active) >= ACTIVE:
            return
        if (t.long and sum(a.long for a in _active) >= half) or sum(a.who == t.who for a in _active) >= half:
            continue
        _queue.remove(t)
        _active.append(t)
        t.go.set()


def _take(who: str, size: int, front: bool, wait_s: float):
    """รอช่องคิด → _Turn หรือ None เมื่อรอนานเกิน"""
    global _seq
    with _lock:
        _seq += 1
        # ใช้ไปแล้วเท่าไร + ข้อความนี้น่าจะใช้เท่าไร (~1.5 มิลลิวินาทีต่อตัวอักษร) — น้อยได้ก่อน
        t = _Turn(who, size > LONG_CHARS, (0 if front else 1, _used(who, time.monotonic()) + size * 0.0015, _seq))
        _queue.append(t)
        _dispatch()
    if t.go.wait(wait_s):
        return t
    with _lock:
        if t.go.is_set():                            # ได้คิวพอดีตอนหมดเวลา
            return t
        _queue.remove(t)
        return None


def _give(t) -> None:
    with _lock:
        if t in _active:
            _active.remove(t)
        _dispatch()


def enter(who: str, size: int = 0) -> str:
    """ลงชื่อเข้าระบบ → "" = ได้ (ต้องเรียก leave คู่กันเสมอ) · ไม่ได้ = เหตุผล "cpu" | "person" | "total" """
    global _total
    now = time.monotonic()
    with _lock:
        # ข้อความยาวเข้าได้แค่สามในสี่ของที่ทั้งหมด — ที่เหลือเป็นของข้อความสั้น ฝูงที่ยิงข้อความยาวจึงปิดทางคนพิมพ์ "ช่วยด้วย" ไม่ได้
        why = ("total" if _total >= (TOTAL * 3 // 4 if size > LONG_CHARS else TOTAL) else
               "person" if _busy.get(who, 0) >= PER_PERSON else
               "cpu" if _used(who, now) >= CPU_PER_MIN else "")
        if why:
            _shed[why] += 1
            return why
        _busy[who] = _busy.get(who, 0) + 1
        _total += 1
    return ""


def leave(who: str, cpu_s: float) -> None:
    global _total
    now = time.monotonic()
    with _lock:
        _total = max(0, _total - 1)
        n = _busy.get(who, 1) - 1
        if n > 0:
            _busy[who] = n
        else:
            _busy.pop(who, None)
        _cpu.setdefault(who, []).append((now, max(0.0, cpu_s)))
        if len(_cpu) > MAX_KEYS:                     # ฝูงที่เปลี่ยนที่อยู่ไปเรื่อยๆ ต้องไม่ทำให้หน่วยความจำโต
            for k in [k for k, v in _cpu.items() if now - v[-1][0] >= WINDOW_S] or list(_cpu)[:MAX_KEYS // 10]:
                _cpu.pop(k, None)


@contextmanager
def slot(who: str, size: int = 0):
    """with slot(คน, ความยาวข้อความ) as why: — why ว่าง = ทำต่อได้ · ไม่ว่าง = เกินส่วน ให้ตอบทางลัด"""
    why = enter(who, size)
    if why:
        yield why
        return
    t0 = time.thread_time()          # CPU ของเธรดนี้เท่านั้น — รอ AI หรือรอเครือข่ายไม่นับ
    try:
        turn = _take(who, size, False, WAIT_S)
        if turn is None:
            with _lock:
                _shed["wait"] += 1
            yield "wait"
            return
        _tls.turn = turn
        try:
            yield ""
        finally:
            _give(_tls.turn)
            _tls.turn = None
    finally:
        leave(who, time.thread_time() - t0)


@contextmanager
def waiting():
    """ครอบช่วงที่รอ AI ตอบ: คืนช่องคิดให้คนอื่น แล้วกลับเข้าหัวคิวเมื่อได้คำตอบ · นอก slot = ไม่ทำอะไร"""
    turn = getattr(_tls, "turn", None)
    if turn is None:
        yield
        return
    _give(turn)
    try:
        yield
    finally:
        back = _take(turn.who, 0, True, 60)
        if back is not None:                         # รอเกิน 60 วินาทีไม่ควรเกิด — ถ้าเกิด ทำต่อเลย ไม่ทิ้งคำตอบที่ได้มาแล้ว
            _tls.turn = back


def ai_left_for_guests(billed: int, cap: int) -> bool:
    """คนที่ยังไม่ยืนยันตัวใช้ AI ได้ถึง (1 − RESERVED) ของเพดานวัน · cap 0 = ไม่ได้ตั้งเพดาน"""
    return cap <= 0 or billed < int(cap * (1 - RESERVED))


def wait_quiet(quiet_s: float, max_s: float, step_s: float = 5.0, sleep=time.sleep) -> bool:
    """งานเบื้องหลังที่กิน CPU รอตรงนี้ก่อน: ไม่มีข้อความค้างอยู่ติดต่อกัน quiet_s วินาทีค่อยเริ่ม
    True = ว่างแล้ว · False = รอครบ max_s แล้วยังไม่ว่าง (ผู้เรียกทำต่อได้ ไม่ค้างตลอดไป)"""
    quiet = waited = 0.0
    while quiet < quiet_s:
        if waited >= max_s:
            return False
        sleep(step_s)
        waited += step_s
        with _lock:
            quiet = 0.0 if _total else quiet + step_s
    return True


def stats() -> dict:
    with _lock:
        return {"running": _total, "thinking": len(_active), "waiting": len(_queue), "limit": TOTAL, "shed": dict(_shed)}


def reset_for_tests() -> None:
    global _total
    with _lock:
        _cpu.clear(); _busy.clear(); _active.clear(); _queue.clear()
        _total = 0
        _shed.update(cpu=0, person=0, total=0, wait=0)
