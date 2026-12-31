"""บันทึกการตัดสินใจแบบเขียนต่อท้ายอย่างเดียว + ร้อยด้วย hash (Decision Audit Trail)

ตอบข้อ 8 ของ Compliance Mapping (ISO/IEC 42001 A.6.2.8 · EU AI Act Art. 12/19):
- เก็บในตาราง `decision_audit` ของฐานข้อมูล (Turso บนเว็บจริง) — เดิมเป็นไฟล์ข้าง DB_PATH
  แต่แผนฟรีของ Render ไม่มีดิสก์ถาวร บันทึกจึงเริ่มใหม่ทุกครั้งที่ deploy และเก็บครบ 6 เดือนไม่ได้
- เขียนต่อท้ายอย่างเดียว ในเธรดแยก (ผู้ใช้ไม่ต้องรอ) · ต่อฐานข้อมูลไม่ได้ = พักไว้ในไฟล์ `audit-YYYY-MM.jsonl` แทนการทิ้ง
- แต่ละแถวมี `prev` = hash ของแถวก่อนหน้า และ `h` = sha256(prev + เนื้อแถว)
  ถ้ามีคนแก้หรือลบแถวกลางทาง `verify_db()` / `verify()` จะบอกแถวแรกที่โซ่ขาด
  (ข้อจำกัด: ลบแถวท้ายสุดออกไปเฉยๆ โซ่ที่เหลือยังต่อกันอยู่ — ต้องเทียบกับจำนวนแถวที่จดไว้ครั้งก่อน)
- ไม่เก็บข้อความของผู้ใช้หรืออีเมล — เก็บเฉพาะเส้นทาง แหล่งคำตอบ คะแนนความเสี่ยง และหัวข้อ
- ไม่ลบเอง: ระยะเก็บขั้นต่ำ 6 เดือน (RETENTION_MONTHS) — `prunable()` แค่บอกว่าไฟล์ไหนเก่าพอจะย้ายไปเก็บถาวรได้

ตรวจทั้งโซ่: python -m core.audit_log
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import queue
import sqlite3
import threading
import time

from core.paths import data_dir

RETENTION_MONTHS = 6
GENESIS = "0" * 64
_ALLOWED = ("route", "source", "W", "risk", "topics", "kind", "model", "rule")
_lock = threading.Lock()
_last: dict[str, str] = {}          # ไฟล์ → hash ล่าสุด (ไม่ต้องอ่านไฟล์ทั้งไฟล์ทุกครั้ง)


def _file(ts: float | None = None, root: str | None = None) -> str:
    stamp = time.time() if ts is None else ts
    return os.path.join(root or data_dir(), time.strftime("audit-%Y-%m.jsonl", time.gmtime(stamp)))


def _digest(prev: str, body: dict) -> str:
    raw = prev + json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _tail_hash(path: str) -> str:
    if path in _last:
        return _last[path]
    h = GENESIS
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    h = json.loads(line).get("h", h)
    except (OSError, ValueError):
        pass
    return h


def record(event: dict, root: str | None = None) -> dict:
    """เพิ่ม 1 รายการ — รับเฉพาะฟิลด์ที่อนุญาต (กันข้อความผู้ใช้หลุดเข้ามาโดยไม่ตั้งใจ)
    ปกติเข้าคิวแล้วเขียนลงฐานข้อมูลในเธรดแยก · ระบุ root = เขียนลงไฟล์ในโฟลเดอร์นั้นทันที"""
    body = {k: event[k] for k in _ALLOWED if k in event}
    if isinstance(body.get("topics"), list):
        body["topics"] = [str(t)[:40] for t in body["topics"][:5]]
    body["t"] = int(time.time())
    if root is None:
        _enqueue(body)
        return body
    return _to_file(body, root)


def _to_file(body: dict, root: str | None = None) -> dict:
    path = _file(body["t"], root)
    with _lock:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        prev = _tail_hash(path)
        body["prev"] = prev
        body["h"] = _digest(prev, {k: v for k, v in body.items() if k != "h"})
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(body, ensure_ascii=False, sort_keys=True) + "\n")
        _last[path] = body["h"]
    return body


def verify(path: str) -> dict:
    """ตรวจโซ่ทั้งไฟล์ → {"ok", "rows", "broken_at"} · broken_at = เลขบรรทัดแรกที่ถูกแก้/ลบ/สลับ"""
    prev, n = GENESIS, 0
    try:
        with open(path, encoding="utf-8") as f:
            for n, line in enumerate((l for l in f if l.strip()), 1):
                row = json.loads(line)
                h = row.pop("h", "")
                if row.get("prev") != prev or _digest(prev, row) != h:
                    return {"ok": False, "rows": n, "broken_at": n}
                prev = h
    except (OSError, ValueError):
        return {"ok": False, "rows": n, "broken_at": n + 1}
    return {"ok": True, "rows": n, "broken_at": None}


# ── ฐานข้อมูล (Turso บนเว็บจริง · SQLite ในเครื่อง) ─────────────────────────────────
_q: "queue.Queue[dict]" = queue.Queue(maxsize=10000)
_writer: threading.Thread | None = None
_pending = 0                        # ยังไม่ลงฐานข้อมูล: อยู่ในคิว + ตัวเขียนหยิบไปแล้วแต่ยังเขียนไม่เสร็จ
_done = threading.Condition()
_chain_lock = threading.Lock()
RECENT = 2000                       # หน้าสถานะตรวจแค่ท้ายโซ่ — ตรวจทั้งโซ่ทุกครั้งที่มีคนเปิดจะกินโควตาอ่านของ Turso
_CACHE_S = 600
_cache: dict = {"at": 0.0, "value": None}


def _enqueue(body: dict) -> None:
    global _pending, _writer
    with _done:
        _pending += 1
    try:
        _q.put_nowait(body)
    except queue.Full:              # ฐานข้อมูลค้างนานจนคิวเต็ม — ลงไฟล์ไว้ก่อน ไม่ทิ้ง
        _settle(1)
        _to_file(body)
        return
    with _lock:
        if _writer is None or not _writer.is_alive():
            _writer = threading.Thread(target=_loop, name="decision-audit", daemon=True)
            _writer.start()


def _settle(n: int) -> None:
    global _pending
    with _done:
        _pending = max(0, _pending - n)
        _done.notify_all()


def _save(batch: list) -> None:
    try:
        for wait in (0.5, 2, None):                 # อีกเซิร์ฟเวอร์กำลังเขียนอยู่ หรือเน็ตสะดุด — ลองใหม่ก่อนพักลงไฟล์
            try:
                _write_db(batch)
                break
            except sqlite3.OperationalError:
                if wait is None:
                    raise
                time.sleep(wait)
    except Exception as e:  # noqa: BLE001 — ฐานข้อมูลล่มต้องไม่ทำให้บันทึกหาย
        print(f"⚠ audit log → file: {type(e).__name__}")
        for body in batch:
            _to_file(body)
    finally:
        _settle(len(batch))


def _loop() -> None:
    while True:
        batch = [_q.get()]
        time.sleep(1)                               # รวมรายการ 1 วินาทีเป็นชุดเดียว (Turso ผ่าน HTTPS)
        while len(batch) < 500:
            try:
                batch.append(_q.get_nowait())
            except queue.Empty:
                break
        _save(batch)


def flush(timeout: float = 5.0) -> None:
    """เขียนที่ค้างในคิวให้หมด — ก่อนปิดเซิร์ฟเวอร์ ก่อนตรวจ และในเทสต์"""
    batch = []
    while True:
        try:
            batch.append(_q.get_nowait())
        except queue.Empty:
            break
    if batch:
        _save(batch)
    with _done:
        _done.wait_for(lambda: _pending == 0, timeout=timeout)


def _conn():
    from DATABASE.db import get_conn
    return get_conn()


def _ensure(conn) -> None:
    global _ready
    if _ready:
        return
    conn.execute("CREATE TABLE IF NOT EXISTS decision_audit (id INTEGER PRIMARY KEY AUTOINCREMENT, t INTEGER NOT NULL, "
                 "body TEXT NOT NULL, prev TEXT NOT NULL UNIQUE, h TEXT NOT NULL)")
    conn.commit()
    _ready = True


_ready = False


def _write_db(batch: list) -> None:
    """ต่อท้ายโซ่ด้วย INSERT คำสั่งเดียว — ไม่เปิด transaction ค้างข้ามเน็ต ซึ่งจะล็อกการเขียนของผู้ใช้คนอื่น (เครดิต แชท) ไปด้วย
    prev ห้ามซ้ำ: ตอน deploy เซิร์ฟเวอร์เก่ากับใหม่เขียนพร้อมกันได้ ถ้าอ่านแถวท้ายเดียวกัน ตัวที่ช้ากว่าจะเขียนไม่ผ่านแล้วอ่านใหม่ โซ่จึงไม่แตกกิ่ง"""
    global _ready
    with _chain_lock:
        conn = _conn()
        try:
            _ensure(conn)
            for i in range(50):
                row = conn.execute("SELECT h FROM decision_audit ORDER BY id DESC LIMIT 1").fetchone()
                prev, args = row[0] if row else GENESIS, []
                for body in batch:
                    h = _digest(prev, body)
                    args += [body["t"], json.dumps(body, ensure_ascii=False, sort_keys=True), prev, h]
                    prev = h
                try:
                    conn.execute("INSERT INTO decision_audit (t, body, prev, h) VALUES " + ", ".join(["(?, ?, ?, ?)"] * len(batch)), args)
                    conn.commit()
                    return
                except sqlite3.IntegrityError:
                    conn.rollback()
                    time.sleep(0.01 * (i % 5 + 1))
            raise sqlite3.OperationalError("audit chain busy")
        except Exception:
            _ready = False
            conn.rollback()
            raise
        finally:
            conn.close()


def verify_db(last: int | None = None, page: int = 2000) -> dict:
    """ตรวจโซ่ในฐานข้อมูล → {ok, rows, checked, broken_at, since} · last = ตรวจแค่กี่แถวท้าย (ไม่ระบุ = ทั้งโซ่)"""
    flush()
    conn = _conn()
    try:
        _ensure(conn)
        first = conn.execute("SELECT id, t FROM decision_audit ORDER BY id LIMIT 1").fetchone()
        if not first:
            return {"ok": True, "rows": 0, "checked": 0, "broken_at": None, "since": None}
        end = conn.execute("SELECT id FROM decision_audit ORDER BY id DESC LIMIT 1").fetchone()[0]
        at = max(first[0], end - last + 1) if last else first[0]
        out = {"ok": True, "rows": end - first[0] + 1, "checked": 0, "broken_at": None, "since": time.strftime("%Y-%m-%d", time.gmtime(first[1]))}
        prev = None if at > first[0] else GENESIS             # ตรวจแค่ท้าย: เชื่อ prev ของแถวแรกที่อ่าน แล้วไล่ต่อจากนั้น
        while True:
            rows = conn.execute("SELECT id, body, prev, h FROM decision_audit WHERE id >= ? ORDER BY id LIMIT ?", (at, page)).fetchall()
            for r in rows:
                if (prev is not None and r[2] != prev) or not _same(r[2], r[1], r[3]):
                    return {**out, "ok": False, "broken_at": r[0]}
                prev = r[3]
                out["checked"] += 1
            if len(rows) < page:
                return out
            at = rows[-1][0] + 1
    finally:
        conn.close()


def _same(prev: str, raw: str, h: str) -> bool:
    try:
        return _digest(prev, json.loads(raw)) == h
    except ValueError:
        return False


def status(root: str | None = None) -> dict:
    """สรุปสำหรับ /health หรือผู้ตรวจ: จำนวนแถวและโซ่ครบหรือไม่ (ไม่คืนเนื้อหา)
    database = แถวท้าย RECENT แถว จำผลไว้ 10 นาที · files = ที่พักไว้ตอนต่อฐานข้อมูลไม่ได้"""
    files = sorted(glob.glob(os.path.join(root or data_dir(), "audit-*.jsonl")))
    out = [{"file": os.path.basename(p), **verify(p)} for p in files]
    st = {"retention_months": RETENTION_MONTHS, "files": out, "ok": all(f["ok"] for f in out)}
    if root is None:
        if _cache["value"] is None or time.time() - _cache["at"] > _CACHE_S:
            try:
                _cache.update(at=time.time(), value=verify_db(last=RECENT))
            except Exception as e:  # noqa: BLE001 — ต่อฐานข้อมูลไม่ได้ = บอกว่ายังตรวจไม่ได้ ไม่ใช่บอกว่าผ่าน
                return {**st, "database": {"ok": False, "error": type(e).__name__}, "ok": False}
        from DATABASE.db import using_cloud
        st["database"] = {**_cache["value"], "survives_deploy": using_cloud()}      # False = ยังเป็นไฟล์ในเครื่อง หายเมื่อ deploy
        st["ok"] = st["ok"] and _cache["value"]["ok"]
    return st


def prunable(root: str | None = None, now: float | None = None) -> list[str]:
    """ไฟล์ที่เก่ากว่าระยะเก็บขั้นต่ำ — ระบบไม่ลบเอง ให้คนย้ายไปเก็บถาวรก่อน"""
    t = time.gmtime(time.time() if now is None else now)
    cutoff = (t.tm_year * 12 + t.tm_mon - 1) - RETENTION_MONTHS
    keep = []
    for p in sorted(glob.glob(os.path.join(root or data_dir(), "audit-*.jsonl"))):
        y, m = os.path.basename(p)[6:13].split("-")
        if int(y) * 12 + int(m) - 1 < cutoff:
            keep.append(os.path.basename(p))
    return keep


if __name__ == "__main__":          # ผู้ตรวจ: ไล่ทั้งโซ่ตั้งแต่แถวแรก
    _r = verify_db()
    print(json.dumps(_r, ensure_ascii=False))
    raise SystemExit(0 if _r["ok"] else 1)
