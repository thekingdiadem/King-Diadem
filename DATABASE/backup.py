"""สำรองฐานข้อมูลอัตโนมัติ — บัญชี เครดิต ประวัติ 2FA อยู่ในไฟล์ SQLite ไฟล์เดียว
ถ้าไฟล์นั้นเสีย (เขียนค้างตอนเครื่องดับ, ดิสก์มีปัญหา, ลบผิด) จะได้มีสำเนาย้อนกลับไปได้

- ใช้ SQLite backup API: ได้สำเนาที่สมบูรณ์แม้ระหว่างนั้นมีคนเขียนอยู่ (ไม่ใช่ copy ไฟล์ดิบ)
- เขียนลงไฟล์ชั่วคราวก่อน ตรวจ PRAGMA integrity_check ผ่านแล้วค่อยเปลี่ยนชื่อ — ไม่มีสำเนาครึ่งๆ กลางๆ
- เก็บ 7 ชุดล่าสุด + ชุดสุดท้ายของแต่ละสัปดาห์ 5 สัปดาห์ล่าสุด (ย้อนได้ราว 1 เดือน กินดิสก์น้อย)
- ทำวันละครั้ง: ตอนเซิร์ฟเวอร์เริ่ม (ถ้าครั้งล่าสุดเกิน 20 ชม.) และมีเธรดเบาๆ ตรวจทุกชั่วโมง

ข้อจำกัด: สำเนาอยู่ดิสก์เดียวกับฐานข้อมูล (Render disk) — กันไฟล์เสียได้ แต่ถ้าดิสก์ทั้งก้อนหาย
สำเนาก็หายด้วย ควรดาวน์โหลดเก็บไว้นอกเครื่องเป็นครั้งคราว

กู้คืน (หยุดเซิร์ฟเวอร์ก่อน):
    python -m DATABASE.backup --list                 # ดูสำเนาที่มี
    cp /var/data/backups/kd-YYYYmmdd-HHMMSS.db /var/data/king_diadem.db
    rm -f /var/data/king_diadem.db-wal /var/data/king_diadem.db-shm
สำรองทันที:
    python -m DATABASE.backup

ฐานข้อมูลบนคลาวด์ (ตั้ง TURSO_URL ไว้): สำเนาข้างบนเป็นของไฟล์ในเครื่องเท่านั้น — ดึงของคลาวด์ลงมาเป็นไฟล์เดียวด้วย
    python -m DATABASE.backup --cloud เก็บไว้.db       # อ่านอย่างเดียว ไม่แตะข้อมูลบนคลาวด์
ไฟล์นี้มีข้อมูลส่วนตัวของผู้ใช้ เก็บในที่ส่วนตัวเท่านั้น ห้ามใส่ใน repo นี้หรือ Actions ของ repo นี้ (เปิดสาธารณะ) · แบบอัตโนมัติทุกคืน: docs/private_backup.yml · ขั้นกู้คืน: docs/KEEP_GOING.md
"""
import fcntl
import os
import sqlite3
import threading
import time
from datetime import datetime, timezone

KEEP_RECENT = 7
KEEP_WEEKLY = 5           # รวมสัปดาห์ปัจจุบัน → ย้อนได้ราว 1 เดือน
EVERY_SECONDS = 20 * 3600          # ห่างกันอย่างน้อย 20 ชม. (เผื่อเวลารีสตาร์ทคลาดเคลื่อน = วันละครั้ง)
PREFIX, SUFFIX = "kd-", ".db"


def _db_path():
    from DATABASE.db import DB_PATH
    return DB_PATH


def backup_dir(db_path=None):
    return os.path.join(os.path.dirname(os.path.abspath(db_path or _db_path())), "backups")


def list_backups(db_path=None):
    d = backup_dir(db_path)
    if not os.path.isdir(d):
        return []
    names = sorted(n for n in os.listdir(d) if n.startswith(PREFIX) and n.endswith(SUFFIX))
    return [os.path.join(d, n) for n in names]


def last_backup_age(db_path=None, now=None):
    """วินาทีนับจากสำรองล่าสุด (None = ยังไม่เคยสำรอง)"""
    b = list_backups(db_path)
    if not b:
        return None
    return max(0.0, (time.time() if now is None else now) - os.path.getmtime(b[-1]))


def backup_now(db_path=None, now=None):
    """สำรองทันที คืน path ของสำเนา (หรือ None ถ้ายังไม่มีฐานข้อมูล) · ตรวจไม่ผ่าน = ยกข้อผิดพลาด ไม่ทิ้งไฟล์เสียไว้"""
    src_path = db_path or _db_path()
    if not os.path.exists(src_path):
        return None
    d = backup_dir(src_path)
    os.makedirs(d, exist_ok=True)
    stamp_ts = time.time() if now is None else now
    while True:
        stamp = datetime.fromtimestamp(stamp_ts, tz=timezone.utc).strftime("%Y%m%d-%H%M%S")
        final = os.path.join(d, f"{PREFIX}{stamp}{SUFFIX}")
        tmp = final + ".tmp"
        if not os.path.exists(final):
            try:
                fd = os.open(tmp, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            except FileExistsError:
                pass
            else:
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BaseException:
                    os.close(fd)
                    raise
                break
        stamp_ts += 1
    try:
        src = sqlite3.connect(src_path, timeout=15)
        try:
            dst = sqlite3.connect(tmp)
            try:
                src.backup(dst)
                ok = dst.execute("PRAGMA integrity_check").fetchone()[0]
            finally:
                dst.close()
        finally:
            src.close()
        if ok != "ok":
            os.remove(tmp)
            raise RuntimeError(f"backup integrity_check failed: {ok}")
        os.replace(tmp, final)
        if now is not None:
            os.utime(final, (now, now))
    finally:
        os.close(fd)
    prune(src_path)
    return final


def prune(db_path=None):
    """เก็บ 7 ชุดล่าสุด + ชุดสุดท้ายของแต่ละสัปดาห์ (ISO week) 5 สัปดาห์ล่าสุด · ลบไฟล์ .tmp ที่ค้างจากรอบที่ล้ม"""
    files = list_backups(db_path)
    keep = set(files[-KEEP_RECENT:])
    weeks = {}
    for f in files:
        stamp = os.path.basename(f)[len(PREFIX):-len(SUFFIX)]
        try:
            wk = datetime.strptime(stamp, "%Y%m%d-%H%M%S").isocalendar()[:2]
        except ValueError:
            continue
        weeks[wk] = f                      # ไฟล์เรียงตามเวลา — ตัวท้ายของสัปดาห์ชนะ
    for wk in sorted(weeks)[-KEEP_WEEKLY:]:
        keep.add(weeks[wk])
    for f in files:
        if f not in keep:
            os.remove(f)
    d = backup_dir(db_path)
    for n in os.listdir(d):
        if n.endswith(".tmp"):
            path = os.path.join(d, n)
            try:
                fd = os.open(path, os.O_RDONLY)
            except FileNotFoundError:
                continue
            try:
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    continue
                try:
                    os.remove(path)
                except FileNotFoundError:
                    pass
            finally:
                os.close(fd)


def backup_if_due(db_path=None, now=None):
    age = last_backup_age(db_path, now)
    if age is None or age >= EVERY_SECONDS:
        return backup_now(db_path, now)
    return None


def dump_cloud(out: str, page: int = 500) -> dict:
    """ดึงทุกตารางจากฐานข้อมูลที่แอปใช้อยู่ (get_conn) ลงไฟล์ SQLite ใหม่หนึ่งไฟล์ → {ตาราง: จำนวนแถว}
    จำนวนแถวไม่ตรงหรือไฟล์ไม่สมบูรณ์ = ยกข้อผิดพลาดและไม่ทิ้งไฟล์ครึ่งๆ ไว้ · ไม่เขียนทับไฟล์เดิม"""
    if isinstance(page, bool) or not isinstance(page, int) or page <= 0:
        raise ValueError("page must be a positive integer")
    from DATABASE.db import get_conn
    if os.path.exists(out):
        raise FileExistsError(f"มีไฟล์ {out} อยู่แล้ว — ตั้งชื่อใหม่ก่อน")
    tmp, counts = out + ".tmp", {}
    if os.path.exists(tmp):
        os.remove(tmp)
    os.close(os.open(tmp, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))      # เจ้าของเครื่องอ่านได้คนเดียว
    src, dst = get_conn(), sqlite3.connect(tmp)
    try:
        items = [tuple(r) for r in src.execute("SELECT type, name, sql FROM sqlite_master WHERE sql IS NOT NULL").fetchall()]
        items = [i for i in items if not i[1].startswith(("sqlite_", "libsql_", "_litestream"))]
        for kind, name, sql in sorted(items, key=lambda i: i[0] != "table"):  # ตารางก่อน แล้วค่อยดัชนี
            if kind != "table":
                continue
            dst.execute(sql)
            q, last, counts[name] = '"' + name.replace('"', '""') + '"', None, 0
            rowid = "WITHOUT ROWID" not in sql.upper()
            while True:                                                       # ทีละหน้า — คำขอเดียวใหญ่เกินไปคลาวด์ไม่ส่ง
                if rowid:
                    rows = src.execute(f"SELECT rowid, * FROM {q} WHERE rowid > ? ORDER BY rowid LIMIT ?",
                                       (-(2 ** 63) if last is None else last, page)).fetchall()
                else:
                    rows = src.execute(f"SELECT 0, * FROM {q} LIMIT ? OFFSET ?", (page, counts[name])).fetchall()
                rows = [tuple(r) for r in rows]
                if not rows:
                    break
                last = rows[-1][0]
                n = len(rows[0]) - 1
                dst.executemany(f"INSERT INTO {q} VALUES ({','.join('?' * n)})", [r[1:] for r in rows])
                counts[name] += len(rows)
        for kind, name, sql in items:
            if kind != "table":
                dst.execute(sql)
        dst.commit()
        if dst.execute("PRAGMA integrity_check").fetchone()[0] != "ok" or not counts:
            raise RuntimeError("สำเนาจากคลาวด์ไม่สมบูรณ์")
        for name, got in counts.items():
            if dst.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0] != got:
                raise RuntimeError(f"ตาราง {name} ได้ไม่ครบ")
    except BaseException:
        dst.close()
        src.close()
        os.remove(tmp)
        raise
    dst.close()
    src.close()
    os.replace(tmp, out)
    return counts


_started = False


def start_scheduler(interval=3600):
    """เธรดเบาๆ ตรวจทุกชั่วโมงว่าถึงเวลาสำรองหรือยัง · error ไม่ทำให้แอปล้ม (แค่พิมพ์บอก)"""
    global _started
    if _started:
        return
    _started = True

    def loop():
        while True:
            try:
                p = backup_if_due()
                if p:
                    print(f"✅ DB backup: {os.path.basename(p)}")
            except Exception as e:      # noqa: BLE001 — สำรองล้มต้องไม่ทำให้เว็บล้ม
                print(f"⚠ DB backup: {e}")
            time.sleep(interval)

    threading.Thread(target=loop, name="kd-db-backup", daemon=True).start()


if __name__ == "__main__":
    import sys
    if "--list" in sys.argv:
        for f in list_backups():
            print(f, f"{os.path.getsize(f) / 1024:.0f} KB")
    elif "--cloud" in sys.argv:
        path = (sys.argv[sys.argv.index("--cloud") + 1:] or [f"kd-cloud-{datetime.now(timezone.utc):%Y%m%d-%H%M%S}.db"])[0]
        got = dump_cloud(path)
        print(f"✅ {path} · {len(got)} ตาราง · {sum(got.values())} แถว — เก็บในที่ส่วนตัว ห้ามใส่ใน repo")
    else:
        print(backup_now() or "ยังไม่มีฐานข้อมูล")
