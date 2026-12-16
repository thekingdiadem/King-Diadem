"""เฝ้าข้อเท็จจริงใน SECURITY/QUANTUM_READINESS.md — ถ้าวันหนึ่งมีคนเพิ่ม RSA/ECC หรือลดรอบ PBKDF2 เอกสารจะไม่ตรงกับของจริง
และกันไม่ให้มีฟังก์ชัน "QKD จำลอง" ที่คืนคำว่าปลอดภัยโดยไม่มีช่องควอนตัมจริงให้วัด (อ้างความปลอดภัยเกินจริง)"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {"tests", "__pycache__", ".git", "node_modules"}
PY = [p for p in ROOT.rglob("*.py") if not SKIP & set(p.relative_to(ROOT).parts)]


def test_no_asymmetric_crypto_in_app_code():
    """รหัสผ่าน ลายเซ็น และบันทึกของเราใช้แต่ hash/HMAC/PBKDF2 ซึ่งควอนตัมไม่ทำให้แตก — มีกุญแจ ECC ที่เดียวคือแจ้งเตือน Web Push"""
    bad = re.compile(r"^\s*(?:import|from)\s+(rsa|ecdsa|Crypto|cryptography|nacl|jwt|OpenSSL)\b", re.M)
    hits = [p.relative_to(ROOT).as_posix() for p in PY if bad.search(p.read_text(encoding="utf-8", errors="ignore"))]
    # ข้อยกเว้นเดียว: Web Push ที่มาตรฐานเบราว์เซอร์บังคับ ECC (เจ้าของอนุมัติ · อธิบายไว้ใน SECURITY/QUANTUM_READINESS.md)
    assert hits in ([], ["core/push_alerts.py"]), hits
    # เฉพาะไลบรารีที่เราเลือกใช้เอง — ส่วนท้ายไฟล์เป็นตัวที่ไลบรารีอื่นดึงมา (ล็อกไว้กันพังตอน deploy ไม่ได้เรียกใช้ตรง)
    req = (ROOT / "requirements.txt").read_text(encoding="utf-8").lower().split("# ── ไลบรารีที่ตัวข้างบนดึงมาเอง")[0]
    assert not re.search(r"^(cryptography|pyjwt|rsa|ecdsa|pynacl)\b", req, re.M)


def test_password_hashing_stays_strong():
    db = (ROOT / "DATABASE/db.py").read_text(encoding="utf-8")
    assert int(re.search(r"_PBKDF2_ROUNDS = ([\d_]+)", db).group(1).replace("_", "")) >= 600_000
    assert 'pbkdf2_hmac("sha256"' in db and "compare_digest" in db


def test_no_simulated_qkd_claims_security():
    for p in PY:
        t = p.read_text(encoding="utf-8", errors="ignore")
        assert "silent_interception" not in t and "QUANTUM_CHANNEL_PURE" not in t, p
    doc = (ROOT / "SECURITY/QUANTUM_READINESS.md").read_text(encoding="utf-8")
    assert "ไม่ได้ป้องกันอะไร" in doc and "X25519MLKEM768" in doc and "ยังไม่ได้ยืนยัน" in doc
