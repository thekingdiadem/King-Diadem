# DATABASE/db.py — KING DIADEM v2.2
# v2.2 — เพิ่ม chat_memory table สำหรับ cross-session RAG memory

import sqlite3, os, json, hashlib, hmac, re, secrets, time
from datetime import datetime, timedelta, timezone

DB_PATH = os.getenv("DB_PATH", "data/king_diadem.db")

# ── ฐานข้อมูลบนคลาวด์ (Turso · SQLite บนคลาวด์) ─────────────────────────────────
# Render แพ็กเกจฟรีไม่มีดิสก์ถาวร — ไฟล์ SQLite ในเครื่องหายทุกครั้งที่ deploy หรือเซิร์ฟเวอร์หลับแล้วตื่น
# ตั้ง TURSO_URL (libsql://...) + TURSO_TOKEN ใน Render แล้วข้อมูลไปอยู่ที่ Turso แทน ไม่หายอีก
# ไม่ตั้ง = ใช้ไฟล์ในเครื่องเหมือนเดิม · ต่อด้วย Python ล้วนผ่าน HTTPS (DATABASE/turso.py) — เดิมใช้ libsql แล้ว segfault
TURSO_URL = os.getenv("TURSO_URL", "").strip()
TURSO_TOKEN = os.getenv("TURSO_TOKEN", "").strip()


def using_cloud() -> bool:
    return bool(TURSO_URL)


def get_conn():
    if TURSO_URL:
        from DATABASE.turso import Connection
        return Connection(TURSO_URL, TURSO_TOKEN)
    if os.getenv("KD_DB_DRIVER") == "hrana-fake":          # เทสต์: เซิร์ฟเวอร์ Turso จำลอง (tests/_fake_hrana.py)
        from DATABASE.turso import Connection
        return Connection("http://fake-turso", "test")
    d = os.path.dirname(DB_PATH)
    if d:
        os.makedirs(d, exist_ok=True)
    # timeout + busy_timeout: เดิมใช้ค่าเริ่มต้น — worker หลาย thread เขียนพร้อมกันได้ "database is locked"
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 15000")
    return conn

def init_db():
    conn = get_conn()
    try:
        conn.execute("PRAGMA journal_mode = WAL")   # อ่านพร้อมเขียนได้ ไม่ล็อกทั้งไฟล์
    except sqlite3.DatabaseError:
        pass
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS credits (
            user_email TEXT PRIMARY KEY,
            amount INTEGER DEFAULT 0,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS decision_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT,
            input TEXT,
            route TEXT,
            persona TEXT,
            response TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT,
            amount_usd REAL,
            stripe_session_id TEXT,
            status TEXT DEFAULT 'pending',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS user_chat_state (
            user_email TEXT PRIMARY KEY,
            payload TEXT NOT NULL,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS chat_memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            memory_key TEXT NOT NULL,
            content TEXT NOT NULL,
            route TEXT,
            importance INTEGER DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_chat_memory_user
            ON chat_memory(user_email, importance DESC, updated_at DESC);
        CREATE INDEX IF NOT EXISTS idx_chat_memory_key
            ON chat_memory(user_email, memory_key);
        CREATE INDEX IF NOT EXISTS idx_decision_log_user
            ON decision_log(user_email, created_at DESC);
        CREATE TABLE IF NOT EXISTS waterline_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            waterline REAL NOT NULL,
            state TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_waterline_user
            ON waterline_log(user_email, id DESC);
        CREATE TABLE IF NOT EXISTS credit_ledger (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            delta INTEGER NOT NULL,
            reason TEXT,
            ref TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_credit_ledger_user
            ON credit_ledger(user_email, id DESC);
        CREATE INDEX IF NOT EXISTS idx_credit_ledger_ref
            ON credit_ledger(reason, ref);
        CREATE TABLE IF NOT EXISTS pending_charges (
            id TEXT PRIMARY KEY,
            mode TEXT NOT NULL,
            identity TEXT,
            day TEXT,
            email TEXT,
            what TEXT,
            created_at REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS usage_daily (
            identity TEXT NOT NULL,
            day TEXT NOT NULL,
            n INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (identity, day)
        );
        CREATE TABLE IF NOT EXISTS stripe_events (
            event_id TEXT PRIMARY KEY,
            event_type TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS premium (
            user_email TEXT PRIMARY KEY,
            premium_until REAL NOT NULL DEFAULT 0,
            stripe_customer TEXT,
            stripe_subscription TEXT,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS premium_usage (
            user_email TEXT PRIMARY KEY,
            sub TEXT,
            until REAL NOT NULL DEFAULT 0,
            started REAL NOT NULL DEFAULT 0,
            msgs INTEGER NOT NULL DEFAULT 0,
            images INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS stripe_subs (
            subscription TEXT PRIMARY KEY,
            user_email TEXT NOT NULL,
            customer TEXT,
            premium INTEGER NOT NULL DEFAULT 0,
            until REAL NOT NULL DEFAULT 0,
            ended INTEGER NOT NULL DEFAULT 0,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_stripe_subs_user ON stripe_subs(user_email);
        CREATE INDEX IF NOT EXISTS idx_stripe_subs_customer ON stripe_subs(customer);
        CREATE TABLE IF NOT EXISTS user_passwords (
            user_email TEXT PRIMARY KEY,
            password_hash TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS verified_emails (
            email TEXT PRIMARY KEY,
            verified_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS session_versions (
            email TEXT PRIMARY KEY,
            ver INTEGER NOT NULL DEFAULT 0
        );
        -- ตัวนับกันเดารหัสผ่าน / สมัครถี่ / rate limit — เดิมอยู่ในหน่วยความจำอย่างเดียว รีสตาร์ทแล้วกลับเป็นศูนย์
        -- เก็บแค่ 1 วันล่าสุด (throttle_add ลบของเก่าเอง)
        CREATE TABLE IF NOT EXISTS throttle_events (
            kind TEXT NOT NULL,
            k TEXT NOT NULL,
            t REAL NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_throttle_kind_t ON throttle_events (kind, t);
        -- การยืนยันสองชั้น (TOTP) — secret เข้ารหัสแล้ว (core/totp.seal) · recovery เก็บเป็น hash (JSON list)
        -- enabled = 0 คือกำลังตั้งค่า (สแกนแล้วแต่ยังไม่ได้กรอกรหัสยืนยัน) · last_step กันใช้รหัสเดิมซ้ำ
        CREATE TABLE IF NOT EXISTS metric_counts (
            day TEXT NOT NULL, name TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (day, name)
        );
        CREATE TABLE IF NOT EXISTS metric_keys (
            day TEXT NOT NULL, name TEXT NOT NULL, key TEXT NOT NULL, amount REAL NOT NULL DEFAULT 0,
            PRIMARY KEY (day, name, key)
        );
        CREATE TABLE IF NOT EXISTS user_2fa (
            email TEXT PRIMARY KEY,
            secret TEXT NOT NULL,
            enabled INTEGER NOT NULL DEFAULT 0,
            last_step INTEGER NOT NULL DEFAULT -1,
            recovery TEXT NOT NULL DEFAULT '[]',
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        -- สัญญาณการพึ่งพา (core/companion.py): นับหัวข้อหนักใจต่อวัน — who = HMAC ไม่ใช่อีเมล · ไม่มีข้อความ · เก็บ 14 วัน
        CREATE TABLE IF NOT EXISTS topic_days (
            day TEXT NOT NULL, who TEXT NOT NULL, topic TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (day, who, topic)
        );
        CREATE INDEX IF NOT EXISTS idx_topic_days_who ON topic_days (who, day);
        -- ทะเบียนการเปลี่ยนค่าที่กระทบผู้ใช้ (core/policy_registry.py) — เพิ่มอย่างเดียว ไม่แก้ ไม่ลบ
        CREATE TABLE IF NOT EXISTS policy_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts REAL NOT NULL, key TEXT NOT NULL, old TEXT NOT NULL DEFAULT '', new TEXT NOT NULL DEFAULT '',
            reason TEXT NOT NULL
        );
    """)
    conn.commit()
    try:
        n = purge_unowned_history(conn)
        if n:
            print(f"🧹 decision_log: ลบข้อความที่ไม่มีเจ้าของบัญชี {n} แถว")
    finally:
        conn.close()
    print("✅ DB initialized")


# ประวัติเป็นของเจ้าของบัญชีเท่านั้น — แถวที่ไม่มีเจ้าของ (anonymous / guest / system / ว่าง / ไม่ใช่อีเมล)
# เคยเก็บข้อความเต็มไว้โดยไม่มีใครเรียกดูหรือลบได้ · พี่ให้ล้าง (รันทุกครั้งที่เปิดเซิร์ฟเวอร์ — หลังครั้งแรกจะเป็น 0
# เพราะ log_decision ไม่เขียนแถวแบบนี้แล้ว) · แถวของผู้ใช้ที่มีบัญชีไม่ถูกแตะ
_UNOWNED_SQL = ("user_email IS NULL OR TRIM(user_email) = '' "
                "OR LOWER(TRIM(user_email)) IN ('anonymous', 'guest', 'system', 'default') "
                "OR INSTR(user_email, '@') = 0")


def purge_unowned_history(conn=None) -> int:
    own = conn is None
    conn = conn or get_conn()
    try:
        cur = conn.execute(f"DELETE FROM decision_log WHERE {_UNOWNED_SQL}")
        conn.commit()
        return cur.rowcount or 0
    finally:
        if own:
            conn.close()

# ── THROTTLE (กันเดารหัส / สมัครถี่ / rate limit) ──────────────────
_THROTTLE_KEEP = 86400          # หน้าต่างยาวสุดที่ใช้ (สมัครสำเร็จต่อวัน)
_throttle_writes = 0

def throttle_add(kind: str, keys, t: float):
    """บันทึกเหตุการณ์ (หนึ่งแถวต่อ key) · ทุก 200 ครั้งลบแถวเก่ากว่า 1 วัน"""
    global _throttle_writes
    keys = [k for k in keys if k]
    if not keys:
        return
    conn = get_conn()
    try:
        conn.executemany("INSERT INTO throttle_events (kind, k, t) VALUES (?, ?, ?)", [(kind, k, t) for k in keys])
        _throttle_writes += 1
        if _throttle_writes % 200 == 1:
            conn.execute("DELETE FROM throttle_events WHERE t < ?", (t - _THROTTLE_KEEP,))
        conn.commit()
    finally:
        conn.close()

def throttle_load(kind: str, since: float) -> list:
    """เหตุการณ์ที่ยังอยู่ในหน้าต่างเวลา — ใช้ตอนเปิดเซิร์ฟเวอร์ใหม่ [(key, t), ...]"""
    conn = get_conn()
    try:
        rows = conn.execute("SELECT k, t FROM throttle_events WHERE kind = ? AND t >= ? ORDER BY t", (kind, since)).fetchall()
        return [(r["k"], r["t"]) for r in rows]
    finally:
        conn.close()

# ── การยืนยันสองชั้น (2FA) ───────────────────────────────────────
# ── ตัวเลขธุรกิจ (แดชบอร์ดของเจ้าของ) ─────────────────────────────────────────
# เก็บแค่ "นับ" ต่อวัน ไม่เก็บข้อความ ไม่เก็บอีเมล/IP ตรงๆ — ตัวที่ต้องนับไม่ซ้ำเก็บเป็น HMAC ที่ย้อนกลับไม่ได้
def metric_inc(day: str, name: str, n: int = 1) -> None:
    conn = get_conn()
    try:
        conn.execute("INSERT INTO metric_counts (day, name, n) VALUES (?, ?, ?) "
                     "ON CONFLICT(day, name) DO UPDATE SET n = n + excluded.n", (day, name, n))
        conn.commit()
    finally:
        conn.close()

def metric_once(day: str, name: str, key: str, amount: float = 0) -> bool:
    """นับครั้งเดียวต่อ (วัน, ชื่อ, key) — คนเดิมเข้าซ้ำ / Stripe ส่ง event ซ้ำ ไม่นับเพิ่ม · คืน True ถ้าเป็นครั้งแรก"""
    conn = get_conn()
    try:
        cur = conn.execute("INSERT OR IGNORE INTO metric_keys (day, name, key, amount) VALUES (?, ?, ?, ?)",
                           (day, name, key[:64], float(amount or 0)))
        conn.commit()
        return cur.rowcount == 1
    finally:
        conn.close()

def metric_report(since_day: str, forget_before: str = None) -> dict:
    """{day: {name: n}} — ตัวนับไม่ซ้ำ = จำนวน key · รายได้ = ผลรวม amount (ชื่อขึ้นต้น purchase/renewal)
    forget_before: ลบ key (HMAC) ที่เก่ากว่านี้ทิ้ง เหลือแค่ตัวเลขรวม"""
    conn = get_conn()
    try:
        if forget_before:
            rows = conn.execute("SELECT day, name, COUNT(*) AS n, SUM(amount) AS amt FROM metric_keys WHERE day < ? "
                                "GROUP BY day, name", (forget_before,)).fetchall()
            for r in rows:      # เก่าแล้ว: แปลงเป็นตัวเลขรวม แล้วลบ key ทิ้ง
                conn.execute("INSERT OR REPLACE INTO metric_counts (day, name, n) VALUES (?, ?, ?)", (r["day"], "u:" + r["name"], r["n"]))
                if r["amt"]:
                    conn.execute("INSERT OR REPLACE INTO metric_counts (day, name, n) VALUES (?, ?, ?)", (r["day"], "baht:" + r["name"], int(round(r["amt"]))))
            conn.execute("DELETE FROM metric_keys WHERE day < ?", (forget_before,))
            conn.commit()
        out = {}
        for r in conn.execute("SELECT day, name, n FROM metric_counts WHERE day >= ?", (since_day,)):
            out.setdefault(r["day"], {})[r["name"]] = r["n"]
        for r in conn.execute("SELECT day, name, COUNT(*) AS n, SUM(amount) AS amt FROM metric_keys WHERE day >= ? "
                              "GROUP BY day, name", (since_day,)):
            d = out.setdefault(r["day"], {})
            d["u:" + r["name"]] = r["n"]
            if r["amt"]:
                d["baht:" + r["name"]] = int(round(r["amt"]))
        return out
    finally:
        conn.close()

def topic_days_add(day: str, who: str, topics: list, forget_before: str) -> dict:
    """นับหัวข้อของวันนี้ แล้วคืนประวัติของคนนี้ {day: {topic: n}} ตั้งแต่ forget_before · ลบของเก่ากว่านั้นทิ้ง"""
    conn = get_conn()
    try:
        for t in topics:
            conn.execute("INSERT INTO topic_days (day, who, topic, n) VALUES (?, ?, ?, 1) "
                         "ON CONFLICT(day, who, topic) DO UPDATE SET n = n + 1", (day, who, t))
        conn.execute("DELETE FROM topic_days WHERE day < ?", (forget_before,))
        conn.commit()
        out = {}
        for r in conn.execute("SELECT day, topic, n FROM topic_days WHERE who = ? AND day >= ?", (who, forget_before)):
            out.setdefault(r["day"], {})[r["topic"]] = r["n"]
        return out
    finally:
        conn.close()


def topic_days_mark(day: str, who: str, topic: str) -> bool:
    """ทำเครื่องหมายว่าวันนี้ชวนไปแล้ว · คืน True ถ้าเป็นครั้งแรกของวัน (worker อื่นยังไม่ได้ชวน)"""
    conn = get_conn()
    try:
        cur = conn.execute("INSERT OR IGNORE INTO topic_days (day, who, topic, n) VALUES (?, ?, ?, 1)", (day, who, topic))
        conn.commit()
        return cur.rowcount == 1
    finally:
        conn.close()


def policy_last() -> dict:
    """{key: ค่าล่าสุดในทะเบียน}"""
    conn = get_conn()
    try:
        rows = conn.execute("SELECT key, new FROM policy_log WHERE id IN (SELECT MAX(id) FROM policy_log GROUP BY key)").fetchall()
        return {r["key"]: r["new"] for r in rows}
    finally:
        conn.close()


def policy_record(changes: list, reason: str, ts: float) -> int:
    """บันทึก [(key, เดิม, ใหม่)] ด้วยเหตุผลเดียวกัน · คืนจำนวนแถวที่บันทึกจริง
    เช็กและเขียนในคำสั่งเดียว: gunicorn หลาย worker เปิดพร้อมกัน การเปลี่ยนครั้งเดียวจึงไม่ถูกบันทึกซ้ำ"""
    if not changes:
        return 0
    conn = get_conn()
    try:
        n = 0
        for key, old, new in changes:
            cur = conn.execute(
                "INSERT INTO policy_log (ts, key, old, new, reason) SELECT ?, ?, ?, ?, ? "
                "WHERE COALESCE((SELECT new FROM policy_log WHERE key = ? ORDER BY id DESC LIMIT 1), char(0)) != ?",
                (float(ts), key, old, new, reason, key, new))
            n += max(cur.rowcount, 0)
        conn.commit()
        return n
    finally:
        conn.close()


def policy_history(limit: int = 50) -> list:
    """ใหม่สุดก่อน"""
    conn = get_conn()
    try:
        rows = conn.execute("SELECT ts, key, old, new, reason FROM policy_log ORDER BY id DESC LIMIT ?",
                            (max(1, min(int(limit), 200)),)).fetchall()
        return [{"ts": r["ts"], "key": r["key"], "old": r["old"], "new": r["new"], "reason": r["reason"]} for r in rows]
    finally:
        conn.close()


def twofa_get(email: str):
    conn = get_conn()
    try:
        r = conn.execute("SELECT secret, enabled, last_step, recovery FROM user_2fa WHERE email = ?", (email,)).fetchone()
        if not r:
            return None
        return {"secret": r["secret"], "enabled": bool(r["enabled"]), "last_step": int(r["last_step"]),
                "recovery": json.loads(r["recovery"] or "[]")}
    finally:
        conn.close()

def twofa_enabled(email: str) -> bool:
    d = twofa_get(email)
    return bool(d and d["enabled"])

def twofa_set_pending(email: str, sealed_secret: str) -> bool:
    """เริ่มตั้งค่าใหม่ — ทับของที่ยังไม่ได้เปิดใช้ได้ แต่ไม่ทับของที่เปิดใช้อยู่แล้ว"""
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO user_2fa (email, secret, enabled) VALUES (?, ?, 0) "
            "ON CONFLICT(email) DO UPDATE SET secret = excluded.secret, last_step = -1, recovery = '[]', "
            "updated_at = CURRENT_TIMESTAMP WHERE user_2fa.enabled = 0", (email, sealed_secret))
        conn.commit()
        return cur.rowcount == 1
    finally:
        conn.close()

def twofa_enable(email: str, recovery_hashes: list, step: int) -> bool:
    conn = get_conn()
    try:
        cur = conn.execute("UPDATE user_2fa SET enabled = 1, last_step = ?, recovery = ?, updated_at = CURRENT_TIMESTAMP "
                           "WHERE email = ? AND enabled = 0", (step, json.dumps(recovery_hashes), email))
        conn.commit()
        return cur.rowcount == 1
    finally:
        conn.close()

def twofa_replace_recovery(email: str, recovery_hashes: list) -> bool:
    """แทนรหัสกู้คืนทั้งชุด — ชุดเก่าใช้ไม่ได้ทันที (เฉพาะบัญชีที่เปิด 2FA อยู่)"""
    conn = get_conn()
    try:
        cur = conn.execute("UPDATE user_2fa SET recovery = ?, updated_at = CURRENT_TIMESTAMP WHERE email = ? AND enabled = 1",
                           (json.dumps(recovery_hashes), email))
        conn.commit()
        return cur.rowcount == 1
    finally:
        conn.close()

def twofa_mark_step(email: str, step: int) -> bool:
    """บันทึกว่ารหัสช่วงนี้ใช้แล้ว — คืน False ถ้ามีคนใช้ช่วงนี้ (หรือใหม่กว่า) ไปก่อน กันใช้รหัสซ้ำแม้ยิงพร้อมกัน"""
    conn = get_conn()
    try:
        cur = conn.execute("UPDATE user_2fa SET last_step = ? WHERE email = ? AND last_step < ?", (step, email, step))
        conn.commit()
        return cur.rowcount == 1
    finally:
        conn.close()

def twofa_use_recovery(email: str, code_hash: str) -> bool:
    """ใช้รหัสกู้คืนหนึ่งชุด (ลบออกทันที ใช้ได้ครั้งเดียว)"""
    conn = get_conn()
    try:
        conn.execute("BEGIN IMMEDIATE")
        r = conn.execute("SELECT recovery FROM user_2fa WHERE email = ? AND enabled = 1", (email,)).fetchone()
        codes = json.loads(r["recovery"] or "[]") if r else []
        if code_hash not in codes:
            conn.rollback()
            return False
        codes.remove(code_hash)
        conn.execute("UPDATE user_2fa SET recovery = ? WHERE email = ?", (json.dumps(codes), email))
        conn.commit()
        return True
    finally:
        conn.close()

def twofa_disable(email: str):
    conn = get_conn()
    try:
        conn.execute("DELETE FROM user_2fa WHERE email = ?", (email,))
        conn.commit()
    finally:
        conn.close()

# ── ลบบัญชี (ผู้ใช้กดเอง — PDPA สิทธิ์ขอลบ · Play Store ต้องมีในแอป) ──────────────
# ลบทุกอย่างที่ผูกกับอีเมล ยกเว้น payments + credit_ledger (หลักฐานทางบัญชี/ภาษี ตามที่นโยบายบอกไว้)
# usage_daily ลบเฉพาะวันก่อนๆ: ตัวนับของวันนี้อยู่ต่อ (core/housekeeping ล้างเองใน 7 วัน) — เดิมลบแล้วสมัครใหม่ได้โควตาฟรีเต็มทุกรอบ
# และ session_versions (ถ้าลบ เลขรุ่นกลับเป็น 0 → cookie เก่าที่ถูกเพิกถอนแล้วจะกลับมาใช้ได้)
_ACCOUNT_TABLES = (("users", "email"), ("credits", "user_email"), ("decision_log", "user_email"),
                   ("user_chat_state", "user_email"), ("chat_memory", "user_email"), ("waterline_log", "user_email"),
                   ("pending_charges", "email"), ("premium", "user_email"), ("premium_usage", "user_email"), ("stripe_subs", "user_email"),
                   ("user_passwords", "user_email"), ("verified_emails", "email"), ("user_2fa", "email"),
                   ("decision_reports", "user_email"))


def delete_account(email: str) -> dict:
    """ลบข้อมูลบัญชีทั้งหมดในธุรกรรมเดียว → {ตาราง: จำนวนแถวที่ลบ} · ตารางที่ยังไม่มี (เช่น ยังไม่เคยสร้างรายงาน) ข้ามได้"""
    email = (email or "").strip().lower()
    if not email:
        return {}
    conn = get_conn()
    out = {}
    try:
        # ดูก่อนว่ามีตารางไหน — คำสั่งที่ error กลางธุรกรรมบน Turso จะยกเลิกทั้งธุรกรรม
        have = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        conn.execute("BEGIN IMMEDIATE")
        # บัญชีเก่าก่อนมีสมุดบัญชี: จดไว้ว่าเคยได้เครดิตต้อนรับแล้ว (0 เครดิต) สมัครใหม่จะได้ไม่ได้ซ้ำ
        conn.execute("INSERT INTO credit_ledger (user_email, delta, reason, ref) "
                     "SELECT ?, 0, 'grant', 'welcome' WHERE EXISTS (SELECT 1 FROM credits WHERE lower(user_email) = ?) "
                     "AND NOT EXISTS (SELECT 1 FROM credit_ledger WHERE lower(user_email) = ? AND ref = 'welcome')",
                     (email, email, email))
        out["usage_daily"] = conn.execute("DELETE FROM usage_daily WHERE lower(identity) = ? AND day < ?",
                                          (email, datetime.now(timezone(timedelta(hours=7))).strftime("%Y-%m-%d"))).rowcount
        for table, col in _ACCOUNT_TABLES:
            if table in have:
                out[table] = conn.execute(f"DELETE FROM {table} WHERE lower({col}) = ?", (email,)).rowcount   # nosec B608 — ชื่อจากค่าคงที่ข้างบน
        conn.execute("INSERT INTO session_versions (email, ver) VALUES (?, 1) "
                     "ON CONFLICT(email) DO UPDATE SET ver = ver + 1", (email,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return out


# ── PASSWORD (email login) ─────────────────────────────────────
# PBKDF2-HMAC-SHA256 จาก standard library — ไม่ต้องเพิ่ม dependency
# 600,000 รอบตามคำแนะนำของ OWASP (2023) — เดิม 200,000 · รหัสที่แฮชไว้แบบเก่าจะถูกแฮชใหม่เองตอนล็อกอินสำเร็จ
_PBKDF2_ROUNDS = 600_000

def _hash_password(password: str, salt: str = None) -> str:
    salt = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), _PBKDF2_ROUNDS)
    return f"pbkdf2_sha256${_PBKDF2_ROUNDS}${salt}${dk.hex()}"

def has_password(user_email: str) -> bool:
    conn = get_conn()
    try:
        row = conn.execute("SELECT 1 FROM user_passwords WHERE user_email = ?", (user_email,)).fetchone()
        return row is not None
    finally:
        conn.close()

def set_password(user_email: str, password: str) -> bool:
    """ตั้งรหัสผ่านครั้งแรกเท่านั้น — คืน False ถ้าอีเมลนี้มีรหัสผ่านอยู่แล้ว"""
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT OR IGNORE INTO user_passwords (user_email, password_hash) VALUES (?, ?)",
            (user_email, _hash_password(password)),
        )
        conn.commit()
        return cur.rowcount == 1
    finally:
        conn.close()

def verify_password(user_email: str, password: str) -> bool:
    conn = get_conn()
    try:
        row = conn.execute("SELECT password_hash FROM user_passwords WHERE user_email = ?", (user_email,)).fetchone()
    finally:
        conn.close()
    if not row:
        # เทียบกับ hash หลอกเพื่อให้เวลาตอบเท่ากัน ไม่บอกว่าอีเมลมีอยู่หรือไม่
        _hash_password(password or "x")
        return False
    try:
        _, rounds, salt, want = row["password_hash"].split("$")
        got = hashlib.pbkdf2_hmac("sha256", (password or "").encode(), salt.encode(), int(rounds)).hex()
        ok = hmac.compare_digest(got, want)
    except Exception:
        return False
    if ok and int(rounds) < _PBKDF2_ROUNDS:
        _rehash_password(user_email, password)
    return ok

def _rehash_password(user_email: str, password: str):
    """อัปเกรดแฮชรุ่นเก่า (รอบน้อยกว่า) ตอนรู้รหัสจริงแล้วเท่านั้น — ผู้ใช้ไม่ต้องทำอะไร · พลาดก็ไม่กระทบการล็อกอิน"""
    conn = get_conn()
    try:
        conn.execute("UPDATE user_passwords SET password_hash = ? WHERE user_email = ?", (_hash_password(password), user_email))
        conn.commit()
    except sqlite3.DatabaseError:
        pass
    finally:
        conn.close()

def session_version(user_email: str) -> int:
    """เลขรุ่นของการล็อกอิน — คุกกี้ที่เซ็นด้วยเลขเก่ากว่านี้ถือว่าออกจากระบบแล้ว"""
    conn = get_conn()
    try:
        row = conn.execute("SELECT ver FROM session_versions WHERE email = ?", (user_email,)).fetchone()
        return int(row[0]) if row else 0
    finally:
        conn.close()


def bump_session_version(user_email: str) -> int:
    """ออกจากระบบ = เพิ่มเลขรุ่น → คุกกี้ทุกใบที่ออกไปก่อนหน้า (รวมที่ถูกคัดลอกไว้) ใช้ไม่ได้ทันที"""
    conn = get_conn()
    try:
        conn.execute("INSERT INTO session_versions (email, ver) VALUES (?, 1) "
                     "ON CONFLICT(email) DO UPDATE SET ver = ver + 1", (user_email,))
        conn.commit()
        return int(conn.execute("SELECT ver FROM session_versions WHERE email = ?", (user_email,)).fetchone()[0])
    finally:
        conn.close()


def email_verified(user_email: str) -> bool:
    """อีเมลนี้เคยพิสูจน์ความเป็นเจ้าของแล้วหรือยัง (เข้าด้วย Google ที่ยืนยันอีเมล)"""
    conn = get_conn()
    try:
        return conn.execute("SELECT 1 FROM verified_emails WHERE email = ?", (user_email,)).fetchone() is not None
    finally:
        conn.close()

def claim_verified_email(user_email: str) -> bool:
    """เจ้าของอีเมลพิสูจน์ตัวแล้ว (Google) — ครั้งแรกที่พิสูจน์ ลบรหัสผ่านที่ตั้งไว้ก่อนหน้า

    การสมัครด้วยรหัสผ่านไม่ได้ยืนยันอีเมล: ใครก็สมัครด้วยอีเมลของคนอื่นไว้ก่อนได้ แล้วรอเจ้าของจริง
    เข้าด้วย Google มาใช้บัญชีเดียวกัน จากนั้นก็เข้าบัญชีนั้นด้วยรหัสผ่านที่ตัวเองตั้ง (ยึดบัญชี)
    รหัสผ่านที่ตั้งก่อนเจ้าของพิสูจน์ตัวจึงไม่น่าเชื่อถือ → ลบทิ้ง · คืน True ถ้าลบรหัสผ่านไป"""
    conn = get_conn()
    try:
        conn.execute("BEGIN IMMEDIATE")
        first = conn.execute("INSERT OR IGNORE INTO verified_emails (email) VALUES (?)", (user_email,)).rowcount == 1
        dropped = 0
        if first:
            dropped = conn.execute("DELETE FROM user_passwords WHERE user_email = ?", (user_email,)).rowcount
        conn.commit()
        return dropped > 0
    finally:
        conn.close()

def user_exists(user_email: str) -> bool:
    conn = get_conn()
    try:
        return conn.execute("SELECT 1 FROM users WHERE email = ?", (user_email,)).fetchone() is not None
    finally:
        conn.close()

# ── STRIPE: idempotency + premium ──────────────────────────────
def claim_stripe_event(event_id: str, event_type: str = "") -> bool:
    """บันทึก event id — คืน False ถ้าเคยประมวลผลแล้ว (Stripe ส่งซ้ำได้)"""
    if not event_id:
        return True
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT OR IGNORE INTO stripe_events (event_id, event_type) VALUES (?, ?)",
            (event_id, event_type),
        )
        conn.commit()
        return cur.rowcount == 1
    finally:
        conn.close()

def stripe_event_done(event_id: str) -> bool:
    """event นี้ประมวลผลสำเร็จแล้วหรือยัง (บันทึกหลังทำเสร็จเท่านั้น)"""
    if not event_id:
        return False
    conn = get_conn()
    try:
        return conn.execute("SELECT 1 FROM stripe_events WHERE event_id = ?", (event_id,)).fetchone() is not None
    finally:
        conn.close()

def mark_stripe_event(event_id: str, event_type: str = ""):
    """บันทึกว่าประมวลผลเสร็จแล้ว — เรียกหลังการให้เครดิต/premium สำเร็จ
    (เดิม claim ก่อนประมวลผล: server ดับกลางทาง → Stripe ส่งซ้ำก็ถูกมองว่าซ้ำ เงินจ่ายแล้วแต่ไม่ได้เครดิต)"""
    if not event_id:
        return
    conn = get_conn()
    try:
        conn.execute("INSERT OR IGNORE INTO stripe_events (event_id, event_type) VALUES (?, ?)",
                     (event_id, event_type))
        conn.commit()
    finally:
        conn.close()

def add_credits_once(user_email: str, amount: int, reason: str, ref: str) -> bool:
    """ให้เครดิตครั้งเดียวต่อ (reason, ref) — ยอดและ ledger อยู่ใน transaction เดียว
    ref = id ของ Stripe checkout session: event ซ้ำ/ประมวลผลซ้ำหลังล่ม ไม่เติมซ้ำ"""
    try:
        amount = int(amount)
    except (TypeError, ValueError):
        return False
    if not user_email or amount <= 0 or not ref:
        return False
    ensure_user(user_email)
    conn = get_conn()
    try:
        conn.execute("BEGIN IMMEDIATE")          # ล็อกการเขียน: สอง delivery พร้อมกันจะเรียงคิว
        if conn.execute("SELECT 1 FROM credit_ledger WHERE reason = ? AND ref = ?",
                        (reason, ref)).fetchone():
            conn.rollback()
            return False
        conn.execute(
            """INSERT INTO credits (user_email, amount) VALUES (?, ?)
               ON CONFLICT(user_email) DO UPDATE SET
                 amount = amount + excluded.amount,
                 updated_at = CURRENT_TIMESTAMP""",
            (user_email, amount))
        conn.execute("INSERT INTO credit_ledger (user_email, delta, reason, ref) VALUES (?, ?, ?, ?)",
                     (user_email, amount, reason, ref))
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def granted_for_ref(ref: str) -> tuple:
    """(อีเมล, เครดิตที่ให้ไปแล้วรวม) จากการซื้อครั้งนั้น — ใช้ตอนคืนเงิน/ถูก chargeback"""
    if not ref:
        return None, 0
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT user_email, COALESCE(SUM(delta), 0) FROM credit_ledger "
            "WHERE ref = ? AND delta > 0 AND reason IN ('topup', 'stripe_plan', 'stripe_renewal') "
            "GROUP BY user_email ORDER BY SUM(delta) DESC LIMIT 1", (ref,)).fetchone()
        return (row[0], int(row[1])) if row else (None, 0)
    finally:
        conn.close()


def reverse_credits(user_email: str, ref: str, target_total: int, reason: str = "stripe_reversal") -> int:
    """ดึงเครดิตคืนจากการซื้อ ref ให้ "รวมทั้งหมด" เท่ากับ target_total — คืนจำนวนที่หักรอบนี้

    ทำซ้ำได้ปลอดภัย: event ซ้ำไม่หักซ้ำ · คืนเงินบางส่วนหลายรอบ หักเพิ่มเฉพาะส่วนต่าง
    ยอดติดลบได้ ถ้าใช้เครดิตไปก่อนคืนเงิน — ใช้ต่อไม่ได้จนกว่าจะเติม (กันคืนเงินแล้วได้ของฟรี)
    """
    try:
        target_total = int(target_total)
    except (TypeError, ValueError):
        return 0
    if not user_email or not ref or target_total <= 0:
        return 0
    conn = get_conn()
    try:
        conn.execute("BEGIN IMMEDIATE")
        done = -int(conn.execute("SELECT COALESCE(SUM(delta), 0) FROM credit_ledger WHERE reason = ? AND ref = ?",
                                 (reason, ref)).fetchone()[0])
        take = target_total - done
        if take <= 0:
            conn.rollback()
            return 0
        conn.execute(
            """INSERT INTO credits (user_email, amount) VALUES (?, ?)
               ON CONFLICT(user_email) DO UPDATE SET
                 amount = amount + excluded.amount,
                 updated_at = CURRENT_TIMESTAMP""",
            (user_email, -take))
        conn.execute("INSERT INTO credit_ledger (user_email, delta, reason, ref) VALUES (?, ?, ?, ?)",
                     (user_email, -take, reason, ref))
        conn.commit()
        return take
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def release_stripe_event(event_id: str):
    """ยกเลิกการ claim เมื่อประมวลผลล้มเหลว เพื่อให้ Stripe retry ได้"""
    conn = get_conn()
    try:
        conn.execute("DELETE FROM stripe_events WHERE event_id = ?", (event_id,))
        conn.commit()
    finally:
        conn.close()

def set_premium_until(user_email: str, until_ts: float, customer: str = None, subscription: str = None):
    conn = get_conn()
    try:
        conn.execute("""
            INSERT INTO premium (user_email, premium_until, stripe_customer, stripe_subscription, updated_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(user_email) DO UPDATE SET
                premium_until       = excluded.premium_until,
                stripe_customer     = COALESCE(excluded.stripe_customer, premium.stripe_customer),
                stripe_subscription = COALESCE(excluded.stripe_subscription, premium.stripe_subscription),
                updated_at          = CURRENT_TIMESTAMP
        """, (user_email, float(until_ts), customer, subscription))
        conn.commit()
    finally:
        conn.close()

def get_premium_until(user_email: str) -> float:
    conn = get_conn()
    try:
        row = conn.execute("SELECT premium_until FROM premium WHERE user_email = ?", (user_email,)).fetchone()
        return float(row["premium_until"]) if row else 0.0
    finally:
        conn.close()

def premium_subscription(user_email: str):
    """subscription id ที่ผูกกับ premium ของบัญชีนี้ล่าสุด"""
    conn = get_conn()
    try:
        row = conn.execute("SELECT stripe_subscription FROM premium WHERE user_email = ?", (user_email,)).fetchone()
        return row["stripe_subscription"] if row else None
    finally:
        conn.close()

def customer_for_email(user_email: str):
    """Stripe customer ของบัญชีนี้ (ใช้เปิดหน้าจัดการสมาชิก)"""
    conn = get_conn()
    try:
        row = conn.execute("SELECT stripe_customer FROM premium WHERE user_email = ?", (user_email,)).fetchone()
        return row["stripe_customer"] if row else None
    finally:
        conn.close()

def email_for_stripe_customer(customer: str):
    if not customer:
        return None
    conn = get_conn()
    try:
        row = (conn.execute("SELECT user_email FROM premium WHERE stripe_customer = ?", (customer,)).fetchone()
               or conn.execute("SELECT user_email FROM stripe_subs WHERE customer = ?", (customer,)).fetchone())
        return row["user_email"] if row else None
    finally:
        conn.close()


# ── สมาชิกหลายตัวต่อบัญชี ─────────────────────────────────────
# ตาราง premium เก็บได้ subscription เดียว: สมัคร Basic ทับ Premium แล้วยกเลิก Basic → Premium ที่ยังจ่ายอยู่หายไปด้วย
# stripe_subs จดทุกตัว · premium เป็นผลรวม (วันหมดที่ไกลที่สุดของ Premium ที่ยังอยู่)
def get_subscription(sub_id: str):
    if not sub_id:
        return None
    conn = get_conn()
    try:
        row = conn.execute("SELECT * FROM stripe_subs WHERE subscription = ?", (sub_id,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def live_subscriptions(user_email: str) -> list:
    """subscription ที่ยังไม่จบของบัญชีนี้ รวมตัวที่จดไว้ก่อนมีตาราง stripe_subs"""
    conn = get_conn()
    try:
        em = (user_email or "").strip().lower()
        ids = [r[0] for r in conn.execute("SELECT subscription FROM stripe_subs WHERE lower(user_email) = ? AND ended = 0", (em,))]
        for r in conn.execute("SELECT stripe_subscription FROM premium WHERE lower(user_email) = ?", (em,)):
            if r[0] and r[0] not in ids and not conn.execute("SELECT 1 FROM stripe_subs WHERE subscription = ?", (r[0],)).fetchone():
                ids.append(r[0])
        return ids
    finally:
        conn.close()


def record_subscription(user_email: str, sub_id: str, customer: str = None, premium: bool = False,
                        until: float = 0, ended: bool = False) -> float:
    """จดสถานะของ subscription หนึ่งตัว แล้วคิดวันหมด Premium ของบัญชีใหม่จากทุกตัวที่ยังอยู่ (ธุรกรรมเดียว)
    → วันหมด Premium ของบัญชี · Basic ไม่แตะวันหมด Premium"""
    now = time.time()
    conn = get_conn()
    try:
        conn.execute("BEGIN IMMEDIATE")
        old = conn.execute("SELECT premium_until, stripe_customer, stripe_subscription FROM premium WHERE user_email = ?",
                           (user_email,)).fetchone()
        # Premium ที่จดไว้ก่อนมีตารางนี้ — ย้ายเข้ามาก่อน ไม่ให้หายตอนคิดผลรวม
        if old and old[2] and old[2] != sub_id and float(old[0] or 0) > now:
            conn.execute("INSERT OR IGNORE INTO stripe_subs (subscription, user_email, customer, premium, until) VALUES (?, ?, ?, 1, ?)",
                         (old[2], user_email, old[1], float(old[0])))
        conn.execute("""INSERT INTO stripe_subs (subscription, user_email, customer, premium, until, ended) VALUES (?, ?, ?, ?, ?, ?)
                        ON CONFLICT(subscription) DO UPDATE SET
                          user_email = excluded.user_email, customer = COALESCE(excluded.customer, stripe_subs.customer),
                          premium = excluded.premium, until = excluded.until, ended = excluded.ended,
                          updated_at = CURRENT_TIMESTAMP""",
                     (sub_id, user_email, customer, int(bool(premium)), float(until or 0), int(bool(ended))))
        # ตัวที่ผูกกับหน้า "จัดการสมาชิก": Premium ที่ยังอยู่ก่อน แล้วค่อยแพ็กเกจอื่นที่ยังไม่จบ
        best = conn.execute("SELECT subscription, customer, premium, until FROM stripe_subs WHERE user_email = ? AND ended = 0 "
                            "ORDER BY premium DESC, until DESC, updated_at DESC LIMIT 1", (user_email,)).fetchone()
        if best and best[2]:
            total = float(best[3])
        elif premium:
            total = min(float(until or 0), now) if ended else float(until or 0)
        else:
            total = float(old[0] or 0) if old else 0.0
        show_sub, show_cus = (best[0], best[1]) if best else (sub_id, customer)
        conn.execute("""INSERT INTO premium (user_email, premium_until, stripe_customer, stripe_subscription, updated_at)
                        VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                        ON CONFLICT(user_email) DO UPDATE SET premium_until = excluded.premium_until,
                          stripe_customer = COALESCE(excluded.stripe_customer, premium.stripe_customer),
                          stripe_subscription = COALESCE(excluded.stripe_subscription, premium.stripe_subscription),
                          updated_at = CURRENT_TIMESTAMP""", (user_email, total, show_cus, show_sub))
        conn.commit()
        return total
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

# ── CHAT MEMORY API ────────────────────────────────────────────

def save_memory(user_email: str, memory_key: str, content: str,
                route: str = "general", importance: int = 1):
    """บันทึกหรืออัปเดต memory ด้วย key

    เดิม INSERT ... ON CONFLICT DO NOTHING แต่ตารางไม่มี unique key → แทรกแถวใหม่ทุกครั้ง
    ("last_route" +1 แถวต่อทุกข้อความ) ตารางโตไม่หยุด และ memory ที่ส่งเข้า prompt ซ้ำกัน
    ตอนนี้: UPDATE ก่อน ถ้าไม่มีแถวค่อย INSERT
    """
    conn = get_conn()
    try:
        cur = conn.execute("""
            UPDATE chat_memory
            SET content=?, route=?, importance=?, updated_at=CURRENT_TIMESTAMP
            WHERE user_email=? AND memory_key=?
        """, (content, route, importance, user_email, memory_key))
        if cur.rowcount == 0:
            conn.execute("""
                INSERT INTO chat_memory (user_email, memory_key, content, route, importance, updated_at)
                VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (user_email, memory_key, content, route, importance))
        conn.commit()
    finally:
        conn.close()

def get_relevant_memory(user_email: str, limit: int = 5) -> list:
    """ดึง memory ที่สำคัญที่สุด เรียงตาม importance + recency (1 แถวต่อ key — แถวซ้ำเก่ายังอยู่ในตาราง)"""
    conn = get_conn()
    try:
        rows = conn.execute("""
            SELECT memory_key, content, route, importance, updated_at
            FROM chat_memory
            WHERE id IN (SELECT MAX(id) FROM chat_memory WHERE user_email=? GROUP BY memory_key)
            ORDER BY importance DESC, updated_at DESC
            LIMIT ?
        """, (user_email, int(limit))).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def get_recent_decisions(user_email: str, limit: int = 3) -> list:
    """ดึง decision log ล่าสุด เพื่อ context continuity"""
    conn = get_conn()
    try:
        rows = conn.execute("""
            SELECT input, route, response, created_at
            FROM decision_log
            WHERE user_email=? AND user_email != 'anonymous'
            ORDER BY created_at DESC
            LIMIT ?
        """, (user_email, limit)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

# ── ความจำข้ามแชท: ผู้ใช้ควบคุมเองได้ (ดู · ปิด · ล้าง) ──────────────────────────
# แถวเหล่านี้เป็นค่าตั้ง/ข้อมูลภายใน ไม่ใช่ "สิ่งที่รู้เกี่ยวกับผู้ใช้" — ไม่ส่งเข้า prompt และไม่แสดง
_MEM_INTERNAL = ("engine_last_turns", "last_route", "memory_reset", "memory_off",
                 "next_step", "next_step_asked", "next_step_heard")   # กตญาณ (core/katanyana) — ไม่ส่งเข้า prompt ไม่ให้ AI เปิดเรื่องเอง


def _mem_value(user_email: str, key: str):
    conn = get_conn()
    try:
        row = conn.execute("SELECT content FROM chat_memory WHERE user_email=? AND memory_key=? "
                           "ORDER BY id DESC LIMIT 1", (user_email, key)).fetchone()
        return row["content"] if row else None
    finally:
        conn.close()


def memory_enabled(user_email: str) -> bool:
    if not user_email or user_email in ("anonymous", "guest"):
        return False
    return _mem_value(user_email, "memory_off") != "1"


def set_memory_enabled(user_email: str, on: bool) -> None:
    save_memory(user_email, "memory_off", "0" if on else "1", "general", importance=0)


def list_memory(user_email: str) -> list:
    """สิ่งที่ LYLA จำไว้ (สำหรับให้ผู้ใช้ดูเอง)"""
    if not user_email or user_email in ("anonymous", "guest"):
        return []
    return [m for m in get_relevant_memory(user_email, limit=50) if m["memory_key"] not in _MEM_INTERNAL]


def clear_memory(user_email: str) -> int:
    """ลบความจำทั้งหมดของผู้ใช้ และไม่ดึงบทสนทนาก่อนหน้านี้มาใช้อีก (คงค่าเปิด/ปิดไว้)"""
    if not user_email or user_email in ("anonymous", "guest"):
        return 0
    conn = get_conn()
    try:
        cur = conn.execute("DELETE FROM chat_memory WHERE user_email=? AND memory_key != 'memory_off'", (user_email,))
        conn.execute("DELETE FROM waterline_log WHERE user_email=?", (user_email,))
        conn.commit()
        n = cur.rowcount
    finally:
        conn.close()
    from datetime import datetime, timezone
    save_memory(user_email, "memory_reset", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                "general", importance=0)
    return n


# ── waterline รายคน: ติดตามว่าช่วงนี้ผู้ใช้มั่นคงขึ้นหรือหนักลง ──────────────────────
# เก็บเฉพาะตอนผู้ใช้เล่าสถานะเอง (ไม่เก็บค่าตั้งต้น) · ผูกกับสวิตช์ความจำ · ล้างพร้อมความจำ
_WATERLINE_KEEP = 60


def record_waterline(user_email: str, waterline, state: str = "") -> bool:
    if not memory_enabled(user_email):
        return False
    try:
        wl = max(0.0, min(100.0, float(waterline)))
    except (TypeError, ValueError):
        return False
    conn = get_conn()
    try:
        conn.execute("INSERT INTO waterline_log (user_email, waterline, state) VALUES (?,?,?)",
                     (user_email, wl, str(state or "")[:40]))
        conn.execute("""DELETE FROM waterline_log WHERE user_email=? AND id NOT IN
                        (SELECT id FROM waterline_log WHERE user_email=? ORDER BY id DESC LIMIT ?)""",
                     (user_email, user_email, _WATERLINE_KEEP))
        conn.commit()
    finally:
        conn.close()
    return True


def waterline_history(user_email: str, limit: int = 20) -> dict:
    """ค่าล่าสุดก่อน · trend เทียบค่าเฉลี่ย 3 ครั้งล่าสุดกับ 3 ครั้งก่อนหน้า"""
    if not memory_enabled(user_email):
        return {"points": [], "latest": None, "trend": "unknown"}
    conn = get_conn()
    try:
        rows = conn.execute("SELECT waterline, state, created_at FROM waterline_log "
                            "WHERE user_email=? ORDER BY id DESC LIMIT ?",
                            (user_email, max(1, min(int(limit), _WATERLINE_KEEP)))).fetchall()
    finally:
        conn.close()
    points = [{"waterline": r["waterline"], "state": r["state"], "at": str(r["created_at"])} for r in rows]
    trend = "unknown"
    if len(points) >= 2:
        k = min(3, len(points) // 2)
        recent = sum(p["waterline"] for p in points[:k]) / k
        before = sum(p["waterline"] for p in points[k:2 * k]) / k
        trend = "rising" if recent - before >= 5 else "falling" if before - recent >= 5 else "steady"
    return {"points": points, "latest": points[0]["waterline"] if points else None, "trend": trend}


def waterline_window_counts(days: int = 30, limit: int = 500) -> dict:
    """ภาพรวมสาธารณะ: มีกี่คนที่ช่วงตัดสินใจกำลังแคบลง — นับจำนวนเท่านั้น ไม่มีอีเมลหรือค่ารายคน"""
    from core.choice_dynamics import waterline_windows
    conn = get_conn()
    try:
        rows = conn.execute("SELECT DISTINCT user_email FROM waterline_log "
                            "WHERE created_at >= datetime('now', ?) LIMIT ?",
                            (f"-{max(1, int(days))} days", max(1, int(limit)))).fetchall()
    finally:
        conn.close()
    counts = {"EARLY_WARNING": 0, "WATCH": 0, "STABLE": 0, "COLLAPSE": 0, "NOT_ENOUGH_DATA": 0}
    for r in rows:
        st = waterline_windows(waterline_history(r["user_email"])["points"])["status"]
        counts[st] = counts.get(st, 0) + 1
    return counts


def build_memory_context(user_email: str) -> str:
    """
    สร้าง memory context string ให้ inject เข้า prompt
    ถ้าไม่มี memory คืน empty string (ไม่บวม token)
    """
    if not memory_enabled(user_email):
        return ""

    memories = [m for m in get_relevant_memory(user_email, limit=10)
                if m["memory_key"] not in _MEM_INTERNAL][:5]
    reset_at = _mem_value(user_email, "memory_reset") or ""
    recent = [r for r in get_recent_decisions(user_email, limit=2)
              if not reset_at or str(r.get("created_at") or "") > reset_at]

    if not memories and not recent:
        return ""

    parts = []
    if memories:
        mem_lines = "\n".join(
            f"- [{m['memory_key']}] {m['content']}"
            for m in memories
        )
        parts.append("[MEMORY — สิ่งที่รู้เกี่ยวกับผู้ใช้จากแชทก่อนๆ: ใช้เพื่อเข้าใจต่อเนื่องอย่างอ่อนโยน "
                     "พูดถึงเฉพาะเมื่อผู้ใช้พูดถึงเรื่องนั้นเองในข้อความนี้ ห้ามเปิดเรื่องจากความจำเอง ห้ามสรุปเรื่องเก่าให้ฟัง ห้ามยกป้ายนี้มาพูด]\n" + mem_lines)

    # เดิมแนบ "บทสนทนาล่าสุด" เป็นข้อความดิบจากแชทอื่น ("(collapse) หนี้บัตรเครดิต 50000…") — ผู้ใช้เปิดแชทใหม่แล้วพิมพ์ "สวัสดี"
    # กลับได้คำตอบสรุปเรื่องหนี้ราวกับกำลังคุยเรื่องนั้น (หน้าจอจริง) · แชทใหม่ = เริ่มใหม่ ความจำที่ผู้ใช้เห็น/ลบได้ใน /api/memory พอแล้ว

    return "\n\n".join(parts)

def auto_extract_memory(user_email: str, user_input: str,
                        ai_response: str, route: str = "general"):
    """
    Auto-extract memory จาก conversation โดยอัตโนมัติ
    จับ pattern สำคัญแล้วบันทึก — ทำงานหลัง log_decision
    """
    if not memory_enabled(user_email):
        return

    text = str(user_input or "").lower()
    # เรื่องเปราะบาง (ทำร้ายตัวเอง/ถูกทำร้าย/วิกฤต) ไม่เก็บข้อความ — เก็บแค่ว่าเคยผ่านช่วงหนัก เพื่อถามไถ่อย่างอ่อนโยน
    topics, sensitive = [], False
    try:
        from core.kernel_voice import assess
        a = assess(str(user_input or "")[:2000])
        topics = [t for t in a.get("topics", []) if t not in ("positive", "decision")][:3]
        sensitive = bool(a.get("crisis") or a.get("relationship") or
                         set(topics) & {"warning", "overdose", "violence", "pregnancy", "addiction", "someone",
                                        "sexual_abuse", "sextortion", "stop_meds", "panic", "drunk_drive",
                                        "eating", "psychosis", "diagnosis", "legal"})
    except Exception:
        pass
    if sensitive:
        from datetime import datetime, timedelta, timezone
        _day = datetime.now(timezone(timedelta(hours=7))).strftime("%Y-%m-%d")   # วันตามเวลาไทย (เครื่องเป็น UTC)
        save_memory(user_email, "sensitive_checkin",
                    f"เคยเล่าเรื่องที่หนักมาก (เมื่อ {_day}) — ถามไถ่อย่างอ่อนโยนว่าตอนนี้เป็นอย่างไร "
                    "ไม่ต้องลงรายละเอียดเรื่องเดิม", route, importance=5)
        save_memory(user_email, "last_route", route, route, importance=1)
        return
    # กตญาณ: จำท่อน "เกิดขึ้นแล้ว" ไว้ถามครั้งเดียวในวันถัดไป (เรื่องเปราะบางออกจากฟังก์ชันไปแล้วข้างบน)
    try:
        from core.katanyana import remember as _kt_remember
        _kt_remember(user_email, str(user_input or ""), save_memory)
    except Exception as e:
        print(f"⚠ katanyana: {type(e).__name__}")
    if topics:
        th = {"debt": "หนี้", "money": "เงิน", "job": "งาน", "business": "ธุรกิจ", "relationship": "ความรัก",
              "family": "ครอบครัว", "study": "การเรียน", "lonely": "ความเหงา", "stress": "ความเครียด",
              "health": "สุขภาพ", "basic": "ปัจจัยพื้นฐาน", "grief": "การสูญเสีย", "bullying": "การถูกแกล้ง",
              "scam": "มิจฉาชีพ", "help": "ขอความช่วยเหลือ", "health_emergency": "เจ็บป่วยฉุกเฉิน",
              "first_aid": "ปฐมพยาบาล", "missing": "ตามหาคนหาย", "labor": "สิทธิแรงงาน", "housing": "ที่อยู่/ค่าเช่า",
              "caregiver": "การดูแลคนในบ้าน", "health_rights": "สิทธิรักษา"}
        save_memory(user_email, "recent_topics", "เคยคุยเรื่อง: " + " · ".join(th.get(t, t) for t in topics),
                    route, importance=2)

    # Route สำคัญ = importance สูง
    importance_map = {
        "survival": 5,
        "collapse": 5,
        "risk": 4,
        "vega": 3,
        "civil": 2,
        "general": 1,
    }
    imp = importance_map.get(route, 1)

    # บันทึกเป้าหมายหลัก
    # คำอังกฤษเป็นคำเต็ม ("plan" ไม่ติด "planet"/"explanation")
    if any(k in text for k in ["อยากทำ", "เป้าหมาย", "ตั้งใจ"]) or \
            re.search(r"(?<![a-z])(plan|project)(?![a-z])", text):
        save_memory(user_email, f"goal_{route}",
                    user_input[:200], route, importance=imp + 1)

    # บันทึกสถานการณ์ที่ยาก (เงิน/งาน) — เรื่องเปราะบางกว่านี้ไม่ถึงตรงนี้ (กรองไว้ด้านบน)
    if any(k in text for k in ["วิกฤต", "เงินหมด", "ตกงาน", "พังหมด", "เป็นหนี้", "หนี้สิน"]):
        save_memory(user_email, "crisis_context",
                    user_input[:160], route, importance=4)

    # บันทึก route ที่ใช้บ่อย
    save_memory(user_email, "last_route", route, route, importance=1)

# ══════════════════════════════════════════════════════════════
# ฟังก์ชันเดิมทั้งหมด (ไม่เปลี่ยน)
# ══════════════════════════════════════════════════════════════

def ensure_user(email: str):
    if not email or email in ("anonymous", "guest"):
        return
    conn = get_conn()
    try:
        conn.execute("INSERT OR IGNORE INTO users (email) VALUES (?)", (email,))
        # เครดิตต้อนรับครั้งเดียวต่ออีเมล ดูจากสมุดบัญชีที่ยังอยู่หลังลบบัญชี — เดิมลบแล้วสมัครใหม่ได้ 10 ทุกรอบ
        cur = conn.execute(
            "INSERT OR IGNORE INTO credits (user_email, amount) SELECT ?, CASE WHEN EXISTS "
            "(SELECT 1 FROM credit_ledger WHERE lower(user_email) = lower(?) AND ref = 'welcome') THEN 0 ELSE 10 END",
            (email, email)
        )
        # เครดิตต้อนรับเคยเข้ายอดคงเหลือโดยไม่ลงสมุดบัญชี → ยอดในสมุดน้อยกว่าของจริง 10 ทุกบัญชี
        # และหน้า wallet ที่เตรียมป้าย "เครดิตเริ่มต้น" (grant) ไว้ ขึ้นว่า "ยังไม่มีรายการ"
        # จดเฉพาะตอนเพิ่งสร้างแถวเครดิตจริง (rowcount == 1) — เรียกซ้ำ/พร้อมกันไม่จดซ้ำ
        if cur.rowcount == 1:
            conn.execute(
                "INSERT INTO credit_ledger (user_email, delta, reason, ref) SELECT ?, 10, 'grant', 'welcome' "
                "WHERE NOT EXISTS (SELECT 1 FROM credit_ledger WHERE lower(user_email) = lower(?) AND ref = 'welcome')",
                (email, email)
            )
        conn.commit()
    finally:
        conn.close()

def get_credits(user_email: str) -> int:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT amount FROM credits WHERE user_email=?", (user_email,)
        ).fetchone()
        return int(row["amount"]) if row else 0
    finally:
        conn.close()

def add_credits(user_email: str, amount: int, reason: str = "grant", ref: str = None):
    # จำนวนต้องเป็นจำนวนเต็มบวก — เดิมรับค่าลบ/ทศนิยม (credits เก็บค่าดิบ แต่ ledger ปัด int → ไม่ตรงกัน)
    try:
        amount = int(amount)
    except (TypeError, ValueError):
        return
    if not user_email or amount <= 0:
        return
    ensure_user(user_email)
    conn = get_conn()
    try:
        conn.execute(
            """INSERT INTO credits (user_email, amount) VALUES (?, ?)
               ON CONFLICT(user_email) DO UPDATE SET
                 amount = amount + excluded.amount,
                 updated_at = CURRENT_TIMESTAMP""",
            (user_email, amount)
        )
        conn.execute(
            "INSERT INTO credit_ledger (user_email, delta, reason, ref) VALUES (?, ?, ?, ?)",
            (user_email, int(amount), reason, ref),
        )
        conn.commit()
    finally:
        conn.close()

def spend_credit(user_email: str, amount: int = 1, reason: str = "run", ref: str = None) -> bool:
    """หักเครดิตแบบ atomic — คืน False ถ้าเครดิตไม่พอ (ไม่มีทางติดลบ)"""
    try:
        amount = int(amount)
    except (TypeError, ValueError):
        return False
    if not user_email or amount <= 0:
        return False
    conn = get_conn()
    try:
        cur = conn.execute(
            """UPDATE credits SET amount = amount - ?, updated_at = CURRENT_TIMESTAMP
               WHERE user_email = ? AND amount >= ?""",
            (amount, user_email, amount),
        )
        if cur.rowcount != 1:
            conn.rollback()
            return False
        conn.execute(
            "INSERT INTO credit_ledger (user_email, delta, reason, ref) VALUES (?, ?, ?, ?)",
            (user_email, -int(amount), reason, ref),
        )
        conn.commit()
        return True
    finally:
        conn.close()

def credit_history(user_email: str, limit: int = 20) -> list:
    conn = get_conn()
    try:
        rows = conn.execute(
            """SELECT delta, reason, ref, created_at FROM credit_ledger
               WHERE user_email = ? ORDER BY id DESC LIMIT ?""",
            (user_email, int(limit)),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

# ── โควตาฟรีรายวัน (นับฝั่ง server — ล้าง localStorage ก็ไม่ได้เพิ่ม) ──
def take_free_run(identity: str, day: str, limit: int) -> bool:
    if not identity or limit <= 0:
        return False
    conn = get_conn()
    try:
        conn.execute("INSERT OR IGNORE INTO usage_daily (identity, day, n) VALUES (?, ?, 0)", (identity, day))
        cur = conn.execute(
            "UPDATE usage_daily SET n = n + 1 WHERE identity = ? AND day = ? AND n < ?",
            (identity, day, int(limit)),
        )
        conn.commit()
        return cur.rowcount == 1
    finally:
        conn.close()

def give_back_free_run(identity: str, day: str):
    conn = get_conn()
    try:
        conn.execute("UPDATE usage_daily SET n = n - 1 WHERE identity = ? AND day = ? AND n > 0", (identity, day))
        conn.commit()
    finally:
        conn.close()

def free_runs_used(identity: str, day: str) -> int:
    conn = get_conn()
    try:
        row = conn.execute("SELECT n FROM usage_daily WHERE identity = ? AND day = ?", (identity, day)).fetchone()
        return int(row["n"]) if row else 0
    finally:
        conn.close()

# ── เพดาน Premium ต่อรอบบิล ─────────────────────────────────────
# นับตามรอบที่จ่าย ไม่ใช่เดือนปฏิทิน: สมัครวันที่ 25 แล้วตัวนับล้างวันที่ 1 = จ่ายรอบเดียวได้สองเท่า
# รอบใหม่เมื่อ (1) วันหมดอายุขยับไปเกิน 15 วัน = ต่ออายุ · webhook ตอนสมัครกับใบแจ้งหนี้ใบแรกให้วันหมดต่างกันไม่กี่วัน ไม่นับ
# (2) เป็นสมาชิกตัวใหม่ (ยกเลิกแล้วสมัครใหม่ = จ่ายใหม่) (3) ครบ 31 วัน เผื่อแพ็กเกจที่จ่ายยาวกว่าหนึ่งเดือน
_PREMIUM_JUMP_S = 15 * 86400
_PREMIUM_MONTH_S = 31 * 86400
_PREMIUM_COL = {"msgs": "msgs", "images": "images"}


def _premium_row(conn, user_email: str, now: float) -> tuple:
    """(วันหมดอายุ, subscription, แถวตัวนับของรอบนี้ หรือ None ถ้าขึ้นรอบใหม่แล้ว)"""
    p = conn.execute("SELECT premium_until, stripe_subscription FROM premium WHERE user_email = ?", (user_email,)).fetchone()
    until, sub = (float(p[0] or 0), p[1]) if p else (0.0, None)
    u = conn.execute("SELECT sub, until, started, msgs, images FROM premium_usage WHERE user_email = ?", (user_email,)).fetchone()
    if u and (until - float(u[1]) > _PREMIUM_JUMP_S or (sub and u[0] and sub != u[0]) or now - float(u[2]) >= _PREMIUM_MONTH_S):
        u = None
    return until, sub, u


def take_premium_use(user_email: str, kind: str, limit: int, now: float = None) -> str:
    """ใช้สิทธิ์ Premium หนึ่งครั้ง (kind = msgs | images) → เวลาเริ่มรอบ (ใช้ตอนคืน) หรือ "" ถ้าครบเพดานแล้ว"""
    col, now = _PREMIUM_COL[kind], time.time() if now is None else now
    conn = get_conn()
    try:
        conn.execute("BEGIN IMMEDIATE")
        until, sub, u = _premium_row(conn, user_email, now)
        started = float(u[2]) if u else float(now)
        if u is None:
            conn.execute("INSERT INTO premium_usage (user_email, sub, until, started, msgs, images) VALUES (?, ?, ?, ?, 0, 0) "
                         "ON CONFLICT(user_email) DO UPDATE SET sub = excluded.sub, until = excluded.until, "
                         "started = excluded.started, msgs = 0, images = 0", (user_email, sub, until, started))
        cur = conn.execute(f"UPDATE premium_usage SET {col} = {col} + 1, sub = COALESCE(?, sub) "   # nosec B608 — ชื่อจากค่าคงที่ข้างบน
                           f"WHERE user_email = ? AND {col} < ?", (sub, user_email, int(limit)))
        ok = cur.rowcount == 1
        conn.commit()
        return repr(started) if ok else ""
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def give_back_premium_use(user_email: str, kind: str, started: str):
    """คืนหนึ่งครั้ง เฉพาะเมื่อยังเป็นรอบเดียวกับตอนใช้"""
    col = _PREMIUM_COL[kind]
    conn = get_conn()
    try:
        conn.execute(f"UPDATE premium_usage SET {col} = {col} - 1 WHERE user_email = ? AND started = ? AND {col} > 0",   # nosec B608
                     (user_email, float(started or 0)))
        conn.commit()
    finally:
        conn.close()


def premium_used(user_email: str, now: float = None) -> dict:
    """ใช้ไปเท่าไรในรอบบิลนี้ → {"msgs": n, "images": n}"""
    conn = get_conn()
    try:
        u = _premium_row(conn, user_email, time.time() if now is None else now)[2]
        return {"msgs": int(u[3]), "images": int(u[4])} if u else {"msgs": 0, "images": 0}
    finally:
        conn.close()


def deduct_credits(user_email: str, amount: int) -> bool:
    """ชื่อเดิม — เดิม SELECT แล้ว UPDATE (หักซ้ำ/ติดลบได้เมื่อพร้อมกัน) และไม่ลง ledger"""
    return spend_credit(user_email, amount, reason="deduct")

def log_decision(
    user_id=None, input=None, output=None, route=None, persona=None,
    user_email=None, input_text=None, response=None,
):
    final_email = user_id or user_email or "anonymous"
    final_input = input if input is not None else (input_text or "")
    final_resp  = output if output is not None else (response or "")
    # ประวัติเป็นของเจ้าของบัญชีเท่านั้น (พี่เลือก "เก็บไว้ในไอดี") — คนที่ไม่ได้เข้าสู่ระบบไม่มีเจ้าของให้ส่งออก/ลบ
    # เดิมเก็บข้อความเต็มไว้ใต้ "anonymous" รวมกันทุกคน ซึ่งไม่มีใครเรียกดูหรือลบได้
    if not _owned(final_email):
        return

    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO decision_log (user_email,input,route,persona,response) "
            "VALUES (?,?,?,?,?)",
            (final_email, str(final_input)[:2000], route, persona, str(final_resp)[:4000])
        )
        conn.commit()
    finally:
        conn.close()

    # Auto-extract memory หลัง log
    auto_extract_memory(final_email, str(final_input), str(final_resp), route or "general")

def save_chat_state(user_email: str, payload_json: str):
    conn = get_conn()
    try:
        conn.execute(
            """INSERT INTO user_chat_state (user_email, payload, updated_at)
               VALUES (?,?,CURRENT_TIMESTAMP)
               ON CONFLICT(user_email) DO UPDATE SET
                 payload=excluded.payload, updated_at=CURRENT_TIMESTAMP""",
            (user_email, payload_json),
        )
        conn.commit()
    finally:
        conn.close()

def delete_chat_state(user_email: str):
    """ลบแชทที่เก็บไว้ในบัญชีทั้งหมด (ปุ่ม "ลบแชททั้งหมดตอนนี้")

    ปุ่มบอกผู้ใช้ว่า "ลบทุกแชทในเครื่องนี้และในบัญชี" — เดิมลบแค่ user_chat_state
    ข้อความที่พิมพ์กับคำตอบยังอยู่ใน decision_log (ดาวน์โหลดได้จาก /api/history/export)
    และความจำของ LYLA ที่สรุปจากแชทก็ยังอยู่ คนในบ้านที่หยิบมือถือไปจึงยังเปิดอ่านได้
    ตอนนี้ลบทั้งสามที่ · ค่าเปิด/ปิดความจำคงไว้ตามที่ผู้ใช้ตั้ง"""
    if not user_email or user_email in ("anonymous", "guest"):
        return
    conn = get_conn()
    try:
        conn.execute("DELETE FROM user_chat_state WHERE user_email=?", (user_email,))
        conn.execute("DELETE FROM decision_log WHERE user_email=?", (user_email,))
        conn.commit()
    finally:
        conn.close()
    clear_memory(user_email)

def load_chat_state(user_email: str):
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT payload FROM user_chat_state WHERE user_email=?",
            (user_email,),
        ).fetchone()
        return row["payload"] if row else None
    finally:
        conn.close()

def record_payment(user_email: str, amount_usd: float, session_id: str):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO payments (user_email,amount_usd,stripe_session_id,status) VALUES (?,?,?,'completed')",
            (user_email, amount_usd, session_id)
        )
        conn.commit()
    finally:
        conn.close()

def _owned(email) -> bool:
    e = str(email or "").strip().lower()
    return bool(e) and e not in ("anonymous", "guest", "system", "default") and "@" in e


def export_decision_history(user_email: str, limit: int = 1000) -> list:
    """ประวัติการปรึกษาทั้งหมดของบัญชีนี้ (เก่า → ใหม่) สำหรับส่งออกให้เจ้าของ — ไม่ใช่ของคนอื่น"""
    if not _owned(user_email):
        return []
    conn = get_conn()
    try:
        rows = conn.execute(
            """SELECT input, route, persona, response, created_at FROM (
                   SELECT input, route, persona, response, created_at, id FROM decision_log
                   WHERE user_email=? ORDER BY id DESC LIMIT ?) ORDER BY id ASC""",
            (user_email, max(1, min(int(limit), 5000)))
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def count_decision_history(user_email: str) -> int:
    if not _owned(user_email):
        return 0
    conn = get_conn()
    try:
        return int(conn.execute("SELECT COUNT(*) FROM decision_log WHERE user_email=?", (user_email,)).fetchone()[0])
    finally:
        conn.close()


def get_decision_history(user_email: str, limit: int = 20) -> list:
    conn = get_conn()
    try:
        rows = conn.execute(
            """SELECT input, route, response, created_at
               FROM decision_log WHERE user_email=?
               ORDER BY created_at DESC LIMIT ?""",
            (user_email, max(1, min(int(limit), 200)))
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()



# ── การหักที่ยังไม่ปิด (ใบเสร็จค้าง) ─────────────────────────────────────
# เดิม "ตั๋ว" ของการหักโควตา/เครดิตอยู่ในหน่วยความจำของ request เท่านั้น ถ้า worker ถูกฆ่ากลางทาง
# (gunicorn --timeout, deploy, เครื่องดับ) ผู้ใช้ถูกหักแต่ไม่ได้คำตอบและไม่ได้คืน
# ตอนนี้จดลงฐานข้อมูลก่อน แล้วลบเมื่อได้คำตอบ/คืนแล้ว — แถวที่ค้างนานคือ request ที่ตายไปแล้ว
def open_charge(ticket: dict) -> str:
    import time as _t, uuid as _u
    cid = _u.uuid4().hex
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO pending_charges (id, mode, identity, day, email, what, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (cid, ticket.get("mode"), ticket.get("identity"), ticket.get("day"),
             ticket.get("email"), ticket.get("what"), _t.time()))
        conn.commit()
    finally:
        conn.close()
    return cid


def close_charge(cid: str) -> bool:
    """ปิดใบเสร็จ — True ถ้ายังค้างอยู่ (ยังไม่ถูกเก็บคืนโดย reclaim_stale_charges)"""
    if not cid:
        return False
    conn = get_conn()
    try:
        cur = conn.execute("DELETE FROM pending_charges WHERE id = ?", (cid,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def reclaim_stale_charges(older_than_s: float = 300) -> list:
    """เอาใบเสร็จที่ค้างนานกว่า older_than_s ออก แล้วคืนให้ผู้เรียกไปคืนโควตา/เครดิต
    (request ที่ยังทำงานอยู่จบภายใน gunicorn --timeout 120 เสมอ)"""
    import time as _t
    conn = get_conn()
    try:
        conn.execute("BEGIN IMMEDIATE")
        rows = [dict(r) for r in conn.execute(
            "SELECT * FROM pending_charges WHERE created_at < ?", (_t.time() - older_than_s,))]
        if rows:
            conn.executemany("DELETE FROM pending_charges WHERE id = ?", [(r["id"],) for r in rows])
        conn.commit()
        return rows
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
