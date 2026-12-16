"""บัญชีการเข้ารหัส (scripts/crypto_inventory.py) ต้องตรงกับโค้ดจริงเสมอ
ล้มเมื่อ: มีอัลกอริทึมใหม่ที่ยังไม่ลงบัญชี · มีของที่ Shor แตก (RSA/ECC) · มีของอ่อน (md5/random) ในโค้ดแอป
· sha1 หลุดออกไปนอก TOTP"""
from pathlib import Path

from scripts.crypto_inventory import ALGORITHMS, GROVER, SAFE, SHOR, SHOR_EXCEPTIONS, WEAK, level, report, scan

ROOT = Path(__file__).resolve().parent.parent
FOUND = scan(ROOT)


def test_finds_the_real_primitives():
    for alg in ("sha256", "hmac", "pbkdf2_hmac", "secrets", "compare_digest"):
        assert alg in FOUND, alg
    assert "DATABASE/db.py" in FOUND["pbkdf2_hmac"]


def test_every_primitive_is_registered():
    missing = {a: sorted(f) for a, f in FOUND.items() if a not in ALGORITHMS}
    assert not missing, f"ลงบัญชีใน scripts/crypto_inventory.py ALGORITHMS ก่อน: {missing}"


def test_nothing_quantum_breakable_or_weak_in_app_code():
    bad = {a: sorted(f - set(SHOR_EXCEPTIONS) if level(a) == SHOR else f)
           for a, f in FOUND.items() if level(a) in (SHOR, WEAK)}
    assert not {a: f for a, f in bad.items() if f}, bad


def test_shor_exceptions_are_few_approved_and_written_down():
    """ข้อยกเว้นมีแค่ Web Push · ทุกไฟล์ที่ยกเว้นต้องมีอยู่จริงและถูกอธิบายในเอกสารที่ผู้ใช้อ่านได้"""
    assert set(SHOR_EXCEPTIONS) == {"core/push_alerts.py"}
    doc = (ROOT / "SECURITY/QUANTUM_READINESS.md").read_text(encoding="utf-8")
    for f in SHOR_EXCEPTIONS:
        assert (ROOT / f).exists() and f"`{f}`" in doc, f


def test_exception_uses_only_what_web_push_needs():
    """ไฟล์ที่ยกเว้นใช้ได้แค่ ECC P-256 (ตามมาตรฐาน) — RSA หรือกุญแจแบบอื่นยังห้ามเหมือนเดิม"""
    shor_used = {a for a, f in FOUND.items() if level(a) == SHOR and f & set(SHOR_EXCEPTIONS)}
    assert shor_used <= {"ecc_p256"}, shor_used
    assert FOUND.get("aes_gcm", set()) <= set(SHOR_EXCEPTIONS)


def test_scanner_tells_ecc_from_rsa(tmp_path):
    (tmp_path / "p.py").write_text("from cryptography.hazmat.primitives.asymmetric import ec\n"
                                   "from cryptography.hazmat.primitives import hashes\n", encoding="utf-8")
    (tmp_path / "q.py").write_text("from cryptography.hazmat.primitives.asymmetric import rsa\n", encoding="utf-8")
    got = scan(tmp_path)
    assert got["ecc_p256"] == {"p.py"} and got["rsa"] == {"q.py"}


def test_sha1_only_inside_totp():
    assert FOUND.get("sha1", {"core/totp.py"}) == {"core/totp.py"}


def test_levels_are_known_values():
    assert {lv for lv, _ in ALGORITHMS.values()} <= {SAFE, GROVER, SHOR, WEAK}


def test_scanner_catches_planted_code(tmp_path):
    (tmp_path / "a.py").write_text("import rsa\nimport random\nimport hashlib\nhashlib.md5(b'x')\n"
                                   "hashlib.new('sha3_256')\nfrom cryptography.hazmat import x\n", encoding="utf-8")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "b.py").write_text("import rsa\n", encoding="utf-8")
    got = scan(tmp_path)
    assert {"rsa", "random", "md5", "sha3_256"} <= set(got)
    assert got["rsa"] == {"a.py"}  # tests/ ไม่นับ
    assert level("sha3_256") is None  # ของใหม่ → เทสต์ "ลงบัญชี" จะล้ม


def test_scanner_survives_broken_file(tmp_path):
    (tmp_path / "bad.py").write_text("def (:\n", encoding="utf-8")
    assert scan(tmp_path) == {}


def test_report_readable():
    r = report(ROOT)
    assert "sha256" in r and "???" not in r
