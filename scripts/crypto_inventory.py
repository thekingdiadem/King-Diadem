"""บัญชีการเข้ารหัสทั้งหมดในโค้ด และระดับความเสี่ยงต่อคอมพิวเตอร์ควอนตัม

ไม่ต้องมีเครื่องควอนตัม — ไฟล์นี้แค่ "รู้ตัว" ว่าระบบใช้อัลกอริทึมอะไรอยู่ที่ไหน
`scan()` อ่านโค้ดด้วย ast (ไม่รันโค้ด) แล้วหาการเรียก hashlib / hmac / secrets / random
เทสต์ `tests/test_crypto_inventory.py` จะล้มถ้ามีอัลกอริทึมใหม่ที่ยังไม่ได้ลงบัญชีไว้ที่นี่
หรือถ้ามีอัลกอริทึมที่ Shor ถอดได้ (RSA / ECC / DH) โผล่เข้ามา

ระดับ:
  SAFE   — ควอนตัมไม่ได้ช่วยผู้โจมตีอย่างมีนัย (สุ่มจากระบบปฏิบัติการ, เทียบค่าแบบเวลาคงที่)
  GROVER — Grover เร่งได้แค่รากที่สอง: 256 บิตเหลือ ~128 บิต ยังแข็งพอ ไม่ต้องเปลี่ยน
  SHOR   — แตกได้ทั้งหมดเมื่อมีควอนตัมขนาดใหญ่ ต้องย้ายไป ML-KEM / ML-DSA (NIST FIPS 203/204)
  WEAK   — อ่อนอยู่แล้วแม้ไม่มีควอนตัม ห้ามใช้กับงานความปลอดภัย
"""
from __future__ import annotations

import ast
from pathlib import Path

SAFE, GROVER, SHOR, WEAK = "SAFE", "GROVER", "SHOR", "WEAK"

# อัลกอริทึม → (ระดับ, เหตุผลสั้น)
ALGORITHMS: dict[str, tuple[str, str]] = {
    "sha256": (GROVER, "ทนการชนกัน ~128 บิตหลังควอนตัม (BHT) — พอ"),
    "sha512": (GROVER, "เผื่อเหลือ"),
    "blake2b": (GROVER, "ผลลัพธ์ยาวพอ ทนเท่า SHA-512"),
    "sha1": (GROVER, "ใช้เฉพาะใน HMAC ของ TOTP ตามมาตรฐาน RFC 6238 — HMAC-SHA1 ยังไม่แตก แต่ห้ามใช้ sha1 ตรงๆ"),
    "pbkdf2_hmac": (GROVER, "รหัสผ่าน 600,000 รอบ — Grover ลดได้แค่รากที่สอง"),
    "hmac": (GROVER, "กุญแจ 256 บิตเหลือ ~128 บิต — พอ"),
    "compare_digest": (SAFE, "เทียบเวลาคงที่ ไม่เกี่ยวกับควอนตัม"),
    "secrets": (SAFE, "สุ่มจากระบบปฏิบัติการ"),
    "md5": (WEAK, "ชนกันได้แล้ววันนี้"),
    "random": (WEAK, "ทำนายได้ ห้ามใช้ทำโทเคน/รหัส"),
    "rsa": (SHOR, "Shor แตก — ย้ายไป ML-DSA / ML-KEM"),
    "ecdsa": (SHOR, "Shor แตก — ย้ายไป ML-DSA"),
    "ed25519": (SHOR, "Shor แตก — ย้ายไป ML-DSA"),
    "x25519": (SHOR, "Shor แตก — ใช้ X25519MLKEM768 แบบผสม"),
    "dh": (SHOR, "Shor แตก — ใช้ ML-KEM"),
    "ecc_p256": (SHOR, "Shor แตก — ใช้ได้ที่เดียวคือ Web Push ที่มาตรฐานเบราว์เซอร์บังคับ (ดู SHOR_EXCEPTIONS)"),
    "aes_gcm": (GROVER, "AES-128-GCM ตาม RFC 8291 — Grover เหลือ ~64 บิต ใช้ล็อกแค่ข้อความเตือนภัยที่ไม่ใช่ความลับ"),
}

# ไฟล์ที่ได้รับอนุญาตให้ใช้กุญแจที่ Shor แตก — เจ้าของโปรเจกต์อนุมัติทีละไฟล์ และต้องเขียนเหตุผลไว้ใน SECURITY/QUANTUM_READINESS.md
SHOR_EXCEPTIONS: dict[str, str] = {
    "core/push_alerts.py": "Web Push (RFC 8291 · RFC 8292) บังคับ ECDH P-256 + ES256 — ไม่มีทางอื่นให้เบราว์เซอร์รับแจ้งเตือนตอนปิดแอป · "
                           "เจ้าของอนุมัติ 16 ธ.ค. 2569 · ใช้ล็อกแค่ข้อความเตือนภัย ไม่แตะรหัสผ่าน ลายเซ็น หรือบันทึกตรวจสอบ",
}

# โมดูลที่หมายถึงกุญแจสาธารณะ (Shor แตก) ถ้าถูก import
_SHOR_MODULES = {"rsa": "rsa", "ecdsa": "ecdsa", "Crypto": "rsa", "cryptography": "rsa",
                 "nacl": "ed25519", "jwt": "rsa", "jose": "rsa", "OpenSSL": "rsa"}

SKIP_DIRS = {"tests", "scripts", "__pycache__", ".git", "node_modules", ".venv", "venv"}


def _cryptography_alg(module: str) -> str:
    """ไลบรารี cryptography: แยกตามโมดูลย่อยที่ import จริง · ตัวที่ไม่รู้จักนับเป็น rsa ไว้ก่อน (ปลอดภัยไว้ก่อน)"""
    if ".asymmetric.ec" in module or module.endswith(".asymmetric.utils"):
        return "ecc_p256"
    if module.endswith(".ciphers.aead"):
        return "aes_gcm"
    if module.endswith((".primitives.hashes", ".primitives.serialization")):
        return ""                                   # ตัวช่วยแปลงรูปแบบ / sha256 ไม่ใช่กุญแจ
    if module.endswith(".asymmetric"):
        return "ecc_p256"                           # from ...asymmetric import ec
    return "rsa"


def _hits_in(tree: ast.AST) -> set[str]:
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                top = a.name.split(".")[0]
                if top == "random":
                    found.add("random")
                elif top in _SHOR_MODULES:
                    found.add(_SHOR_MODULES[top])
        elif isinstance(node, ast.ImportFrom) and node.module:
            top = node.module.split(".")[0]
            if top == "random":
                found.add("random")
            elif top == "cryptography":
                alg = _cryptography_alg(node.module)
                names = {a.name for a in node.names}
                if alg == "ecc_p256" and node.module.endswith(".asymmetric") and names - {"ec"}:
                    alg = "rsa"                     # asymmetric อื่นที่ไม่ใช่ ec (rsa, ed25519, x25519 ...)
                if node.module.endswith(".hazmat.primitives") and names <= {"hashes", "serialization"}:
                    alg = ""
                if alg:
                    found.add(alg)
            elif top in _SHOR_MODULES:
                found.add(_SHOR_MODULES[top])
        elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            mod, attr = node.value.id, node.attr
            if mod == "hashlib":
                if attr == "new":
                    continue  # ชื่ออัลกอริทึมอยู่ในอาร์กิวเมนต์ — ดูข้างล่าง
                found.add(attr)
            elif mod in ("hmac", "_h") and attr == "new":
                found.add("hmac")
            elif mod in ("hmac", "_h") and attr == "compare_digest":
                found.add("compare_digest")
            elif mod == "secrets":
                found.add("secrets")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) \
                and isinstance(node.func.value, ast.Name) and node.func.value.id == "hashlib" \
                and node.func.attr in ("new", "pbkdf2_hmac") and node.args \
                and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
            found.add(node.args[0].value.lower().replace("-", ""))
    return found


def scan(root: str | Path = ".") -> dict[str, set[str]]:
    """คืน {อัลกอริทึม: {ไฟล์ที่ใช้}} สำหรับโค้ดแอป (ไม่รวม tests/ และ scripts/)"""
    root = Path(root).resolve()
    out: dict[str, set[str]] = {}
    for p in sorted(root.rglob("*.py")):
        rel = p.relative_to(root)
        if SKIP_DIRS & set(rel.parts):
            continue
        try:
            tree = ast.parse(p.read_text(encoding="utf-8", errors="ignore"))
        except SyntaxError:
            continue
        for alg in _hits_in(tree):
            out.setdefault(alg, set()).add(rel.as_posix())
    return out


def level(alg: str) -> str | None:
    hit = ALGORITHMS.get(alg)
    return hit[0] if hit else None


def report(root: str | Path = ".") -> str:
    """ตารางอ่านง่าย — `python -m scripts.crypto_inventory`"""
    rows = []
    for alg, files in sorted(scan(root).items()):
        lv, why = ALGORITHMS.get(alg, ("???", "ยังไม่ได้ลงบัญชี"))
        rows.append(f"{lv:7} {alg:15} {why}\n        ใช้ที่: {', '.join(sorted(files))}")
    return "\n".join(rows)


if __name__ == "__main__":  # pragma: no cover
    print(report(Path(__file__).resolve().parent.parent))
