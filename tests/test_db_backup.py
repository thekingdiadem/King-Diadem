"""สำรองฐานข้อมูลอัตโนมัติ (DATABASE/backup.py)

บัญชี เครดิต ประวัติ และ 2FA อยู่ใน SQLite ไฟล์เดียว — ไฟล์เสียเมื่อไรต้องย้อนกลับได้
"""
import os
import sqlite3
from datetime import datetime, timezone

import pytest

from DATABASE import backup as B


def _db(tmp_path):
    p = tmp_path / "kd.db"
    c = sqlite3.connect(p)
    c.execute("CREATE TABLE users (email TEXT, credits INTEGER)")
    c.execute("INSERT INTO users VALUES ('a@b.com', 42)")
    c.commit()
    c.close()
    return str(p)


def test_backup_is_a_complete_readable_copy(tmp_path):
    db = _db(tmp_path)
    out = B.backup_now(db)
    assert out and os.path.dirname(out) == str(tmp_path / "backups")
    c = sqlite3.connect(out)
    assert c.execute("SELECT credits FROM users WHERE email='a@b.com'").fetchone()[0] == 42
    assert c.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    c.close()
    assert not [n for n in os.listdir(tmp_path / "backups") if n.endswith(".tmp")]


def test_copy_is_consistent_while_someone_is_writing(tmp_path):
    """มีคนเขียนค้างอยู่ (transaction ยังไม่ commit) — สำเนาต้องเป็นสถานะที่ commit แล้วเท่านั้น"""
    db = _db(tmp_path)
    w = sqlite3.connect(db)
    w.execute("PRAGMA journal_mode=WAL")
    w.execute("BEGIN")
    w.execute("UPDATE users SET credits = 0")
    out = B.backup_now(db)
    w.rollback()
    w.close()
    assert sqlite3.connect(out).execute("SELECT credits FROM users").fetchone()[0] == 42


def test_once_a_day_not_every_restart(tmp_path):
    db = _db(tmp_path)
    t = 1_800_000_000
    assert B.backup_if_due(db, now=t)
    assert B.backup_if_due(db, now=t + 3600) is None              # รีสตาร์ทบ่อย ไม่สำรองซ้ำ
    assert B.backup_if_due(db, now=t + 21 * 3600)                 # ครบวันแล้วสำรองใหม่


def test_explicit_epoch_time_and_same_second_backups_keep_both_snapshots(tmp_path):
    db = _db(tmp_path)
    first = B.backup_now(db, now=0)
    conn = sqlite3.connect(db)
    conn.execute("UPDATE users SET credits = 99")
    conn.commit()
    conn.close()

    second = B.backup_now(db, now=0)

    assert first != second
    assert os.path.basename(first) == "kd-19700101-000000.db"
    assert os.path.getmtime(first) == os.path.getmtime(second) == 0
    assert sqlite3.connect(first).execute("SELECT credits FROM users").fetchone()[0] == 42
    assert sqlite3.connect(second).execute("SELECT credits FROM users").fetchone()[0] == 99
    assert B.last_backup_age(db, now=0) == 0


def test_prune_preserves_an_in_progress_temporary_snapshot(tmp_path):
    import fcntl

    db = _db(tmp_path)
    d = B.backup_dir(db)
    os.makedirs(d)
    path = os.path.join(d, "kd-in-progress.db.tmp")
    with open(path, "wb") as f:
        f.write(b"snapshot in progress")
    fd = os.open(path, os.O_RDONLY)
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    try:
        B.prune(db)
        assert os.path.exists(path)
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
    B.prune(db)
    assert not os.path.exists(path)


def test_keeps_a_week_of_dailies_and_a_month_of_weeklies(tmp_path):
    db = _db(tmp_path)
    day = 86400
    t0 = 1_800_000_000
    for i in range(40):
        B.backup_now(db, now=t0 + i * day)
    kept = B.list_backups(db)
    stamps = [datetime.strptime(os.path.basename(f)[3:-3], "%Y%m%d-%H%M%S").replace(tzinfo=timezone.utc) for f in kept]
    assert len(kept) <= B.KEEP_RECENT + B.KEEP_WEEKLY
    assert (stamps[-1] - stamps[0]).days >= 21                     # ย้อนได้หลายสัปดาห์
    assert (stamps[-1] - stamps[-7]).days == 6                     # 7 วันล่าสุดครบทุกวัน


def test_no_database_yet_means_nothing_to_back_up(tmp_path):
    assert B.backup_now(str(tmp_path / "missing.db")) is None


def test_health_reports_backup_age(client):
    assert "db_backup_hours" in client.get("/health").json()


def _live_db(tmp_path, monkeypatch):
    import DATABASE.db as D
    p = str(tmp_path / "live.db")
    c = sqlite3.connect(p)
    c.executescript("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT UNIQUE, credits INTEGER, pic BLOB, w REAL);"
                    "CREATE TABLE kv (k TEXT PRIMARY KEY, v TEXT) WITHOUT ROWID; CREATE INDEX by_credit ON users(credits);")
    c.executemany("INSERT INTO users VALUES (?,?,?,?,?)", [(i * 3, f"u{i}@b.com", i, bytes([i % 256, 0]), i / 7) for i in range(1, 1204)])
    c.executemany("INSERT INTO kv VALUES (?,?)", [(f"k{i}", None if i % 2 else "ค่า") for i in range(700)])
    c.commit()
    c.close()
    monkeypatch.setattr(D, "get_conn", lambda: sqlite3.connect(p))
    return p


def test_cloud_dump_is_the_same_data_and_opens_as_a_normal_file(tmp_path, monkeypatch):
    live, out = _live_db(tmp_path, monkeypatch), str(tmp_path / "copy.db")
    assert B.dump_cloud(out) == {"users": 1203, "kv": 700}
    a, b = sqlite3.connect(live), sqlite3.connect(out)
    for q in ("SELECT * FROM users ORDER BY id", "SELECT * FROM kv ORDER BY k", "SELECT name FROM sqlite_master WHERE sql IS NOT NULL ORDER BY name"):
        assert a.execute(q).fetchall() == b.execute(q).fetchall()
    assert os.stat(out).st_mode & 0o077 == 0                       # มีข้อมูลส่วนตัว — คนอื่นในเครื่องอ่านไม่ได้
    import pytest
    with pytest.raises(FileExistsError):
        B.dump_cloud(out)


@pytest.mark.parametrize("page", [0, -1, True, 1.5])
def test_cloud_dump_rejects_nonpositive_page_without_creating_output(tmp_path, page):
    out = str(tmp_path / "copy.db")
    with pytest.raises(ValueError, match="positive integer"):
        B.dump_cloud(out, page=page)
    assert not os.path.exists(out)


def test_broken_cloud_dump_leaves_no_half_file(tmp_path, monkeypatch):
    import DATABASE.db as D
    import pytest
    p = _live_db(tmp_path, monkeypatch)

    class Dies:
        def __init__(self):
            self.c, self.n = sqlite3.connect(p), 0

        def execute(self, *a):
            self.n += 1
            if self.n == 4:
                raise sqlite3.OperationalError("Turso unreachable")
            return self.c.execute(*a)

        def close(self):
            self.c.close()
    monkeypatch.setattr(D, "get_conn", Dies)
    with pytest.raises(sqlite3.OperationalError):
        B.dump_cloud(str(tmp_path / "x.db"))
    assert not [n for n in os.listdir(tmp_path) if n.startswith("x.db")]


def test_restore_drill_accounts_work_from_the_cloud_copy(tmp_path):
    """ซ้อมกู้คืนจริง: สมัครในฐานข้อมูลที่แอปใช้ → ดึงสำเนา → เปิดแอปใหม่บนสำเนา → รหัสผ่านเดิมยังใช้ได้"""
    import subprocess
    import sys
    import uuid

    from DATABASE.db import ensure_user, set_password
    email = f"r{uuid.uuid4().hex[:8]}@test.co"
    ensure_user(email)
    assert set_password(email, "secret12")
    out = str(tmp_path / "copy.db")
    assert B.dump_cloud(out)["users"] >= 1
    env = {k: v for k, v in os.environ.items() if k != "KD_DB_DRIVER"} | {"DB_PATH": out}
    code = f"from DATABASE.db import verify_password as v; import sys; sys.exit(0 if v({email!r}, 'secret12') and not v({email!r}, 'wrong') else 3)"
    assert subprocess.run([sys.executable, "-c", code], env=env, cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))), timeout=60).returncode == 0
