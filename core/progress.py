"""
core/progress.py — สถานะเบื้องหลังจริงระหว่างผู้ใช้รอคำตอบ (แบบ "Percolating…")

เจ้าของโปรเจกต์: ระหว่างรอ อยากเห็นว่าระบบกำลังทำอะไรจริง เรียกส่วนไหนก็ขึ้นส่วนนั้น
แต่ในเนื้อแชทไม่มีศัพท์ยาก — สถานะโชว์เฉพาะในฟองรอ แล้วหายไปเมื่อคำตอบมา

ทำงานอย่างไร:
- เบราว์เซอร์สร้างเลขคำขอ (rid) ส่งมากับข้อความ
- /run ตั้ง rid ของเธรดนั้น แล้วเรียก mark("risk") ฯลฯ ตรงขั้นที่ทำจริง
- เบราว์เซอร์ถาม /api/progress/<rid> ทุก ~0.4 วินาที ได้ขั้นที่ผ่านมาแล้ว
ไม่เก็บข้อความของผู้ใช้ · เก็บในหน่วยความจำ ลบเองหลัง 2 นาที · พลาดแล้วงานหลักต้องไม่ล้ม
"""
from __future__ import annotations

import re
import threading
import time

STAGES = ("receive", "risk", "numbers", "people", "options", "ai", "safety")     # 7 ขั้นหลัก (วงแหวน /saturn · ดาวเดินทาง)
EXTRA = ("quakes", "hazards", "nearby", "food", "world", "story", "health")   # เครื่องมือที่ใช้เฉพาะบางข้อความ — ขึ้นใต้แชทเมื่อใช้จริงเท่านั้น
KNOWN = STAGES + EXTRA
NOTE_MAX = 80                                      # หมายเหตุสั้นๆ ที่ระบบเขียนเอง (ไม่ใช่ข้อความของผู้ใช้)
KEEP_SECONDS = 120
MAX_REQUESTS = 2000
_RID = re.compile(r"^[a-z0-9]{8,32}$")
_lock = threading.Lock()
_runs: dict[str, dict] = {}
_local = threading.local()
_want: dict[str, float] = {}                       # rid ที่ขอแบบสตรีม → ส่ง "คำตอบจากสมการ" ให้เห็นก่อนระหว่างรอ AI
DRAFT_MAX = 4000


def valid(rid) -> bool:
    return isinstance(rid, str) and bool(_RID.match(rid))


def _sweep(now: float) -> None:
    old = [k for k, v in _runs.items() if now - v["t0"] > KEEP_SECONDS]
    for k in old:
        _runs.pop(k, None)
    if len(_runs) > MAX_REQUESTS:                      # กันหน่วยความจำโตจากคำขอปลอมจำนวนมาก
        for k in sorted(_runs, key=lambda k: _runs[k]["t0"])[: len(_runs) - MAX_REQUESTS]:
            _runs.pop(k, None)


def begin(rid) -> None:
    """ผูก rid กับเธรดที่กำลังตอบข้อความนี้ — rid ไม่ถูกรูปแบบ = ไม่ติดตาม (ไม่มีผลกับคำตอบ)"""
    _local.rid = rid if valid(rid) else None
    if not _local.rid:
        return
    now = time.time()
    with _lock:
        _sweep(now)
        _runs[rid] = {"t0": now, "stages": [], "done": False, "want": _want.pop(rid, None) is not None, "draft": None}
        for k in [k for k, t in _want.items() if now - t > KEEP_SECONDS]:
            _want.pop(k, None)
    mark("receive")


def mark(stage: str, note: str = "") -> None:
    """ขั้นที่ทำจริง — note = สิ่งที่เจอ/เครื่องมือที่ใช้ (ระบบเขียนเอง ห้ามใส่ข้อความของผู้ใช้)"""
    rid = getattr(_local, "rid", None)
    if not rid or stage not in KNOWN:
        return
    note = str(note or "")[:NOTE_MAX]
    with _lock:
        r = _runs.get(rid)
        if not r:
            return
        if r["stages"] and r["stages"][-1][0] == stage:
            if note:
                r["stages"][-1] = (stage, r["stages"][-1][1], note)
            return
        r["stages"].append((stage, round(time.time() - r["t0"], 2), note))


def note(stage: str, text: str) -> None:
    """เติมผลให้ขั้นที่ผ่านไปแล้ว (เช่น หลังประเมินเสร็จจึงรู้ว่าเจออะไร)"""
    rid = getattr(_local, "rid", None)
    if not rid or not text:
        return
    with _lock:
        r = _runs.get(rid)
        if not r:
            return
        for i in range(len(r["stages"]) - 1, -1, -1):
            if r["stages"][i][0] == stage:
                r["stages"][i] = (stage, r["stages"][i][1], str(text)[:NOTE_MAX])
                return


def end() -> None:
    rid = getattr(_local, "rid", None)
    _local.rid = None
    if not rid:
        return
    with _lock:
        r = _runs.get(rid)
        if r:
            r["done"] = True


def read(rid) -> dict:
    if not valid(rid):
        return {"stages": [], "done": False}
    with _lock:
        r = _runs.get(rid)
        if not r:
            return {"stages": [], "done": False}
        return {"stages": [{"stage": s, "at": t, "note": n} for s, t, n in r["stages"]], "done": r["done"]}


def want_draft(rid) -> None:
    """/run แบบสตรีมเรียกก่อนเริ่มงาน — ขอให้ส่งคำตอบจากสมการมาก่อนระหว่างรอ AI (JSON ไม่ขอ จึงไม่คำนวณเปล่าๆ)"""
    if valid(rid):
        with _lock:
            _want[rid] = time.time()


def wants_draft() -> bool:
    rid = getattr(_local, "rid", None)
    with _lock:
        r = _runs.get(rid) if rid else None
        return bool(r and r.get("want"))


def set_draft(text) -> None:
    """คำตอบที่ระบบเขียนเอง (ผ่านด่านความปลอดภัยแล้ว) — ไม่ใช่ข้อความของผู้ใช้ · อ่านได้ครั้งเดียวผ่าน take_draft"""
    rid = getattr(_local, "rid", None)
    if not rid or not isinstance(text, str) or not text.strip():
        return
    with _lock:
        r = _runs.get(rid)
        if r and r.get("want"):
            r["draft"] = text[:DRAFT_MAX]


def take_draft(rid):
    if not valid(rid):
        return None
    with _lock:
        r = _runs.get(rid)
        if not r:
            return None
        d, r["draft"] = r.get("draft"), None
        return d
