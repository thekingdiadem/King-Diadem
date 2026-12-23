"""แม่แบบสำรองฐานข้อมูลทุกคืน (docs/private_backup.yml) + ช่อง all-green ที่กฎล็อกสาขารอ

รันคำสั่งจริงจากไฟล์แม่แบบ ไม่ใช่สำเนาในเทสต์ — แก้แม่แบบแล้วเปิดสำเนาไม่ออก ต้องรู้ที่นี่ ไม่ใช่วันที่ข้อมูลหาย"""
import os
import re
import shutil
import sqlite3
import subprocess
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
T = (ROOT / "docs" / "private_backup.yml").read_text(encoding="utf-8")
CI = (ROOT / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")
GUIDE = (ROOT / "docs" / "KEEP_GOING.md").read_text(encoding="utf-8")
needs_shell = pytest.mark.skipif(not (shutil.which("bash") and shutil.which("openssl")), reason="ต้องมี bash และ openssl")


def _script(text, step):
    block = text.split(step, 1)[1].split("run: |\n", 1)[1]
    lines = []
    for ln in block.splitlines():
        if ln.strip() and not ln.startswith(" " * 10):
            break
        lines.append(ln)
    return textwrap.dedent("\n".join(lines))


def _bash(script, cwd, **env):
    return subprocess.run(["bash", "-e", "-c", script], cwd=cwd, capture_output=True, text=True, timeout=120,
                          env={"PATH": os.environ["PATH"], **env})


@needs_shell
def test_sealed_copy_opens_with_the_command_in_the_guide(tmp_path):
    c = sqlite3.connect(tmp_path / "plain.db")
    c.execute("CREATE TABLE users (email TEXT)")
    c.executemany("INSERT INTO users VALUES (?)", [(f"someone{i}@example.com",) for i in range(500)])
    c.commit()
    c.close()
    pw = "ยาวพอสมควร correct horse battery"
    r = _bash(_script(T, "เข้ารหัส แล้วลองเปิดกลับทันที"), tmp_path, BACKUP_PASSWORD=pw)
    assert r.returncode == 0, r.stderr
    assert sorted(p.name for p in tmp_path.iterdir()) == ["backup.db.gz.enc"]          # ไม่เหลือไฟล์ที่ยังไม่เข้ารหัส
    assert b"example.com" not in (tmp_path / "backup.db.gz.enc").read_bytes() and pw not in r.stdout + r.stderr
    opens = re.search(r"^openssl enc -d .*$", GUIDE, re.M).group(0).replace("เก็บไว้.db", "back.db")
    ok = _bash("set -o pipefail\n" + opens.replace(" -in ", " -pass env:P -in "), tmp_path, P=pw)
    assert ok.returncode == 0, ok.stderr
    assert sqlite3.connect(tmp_path / "back.db").execute("SELECT COUNT(*) FROM users").fetchone()[0] == 500
    bad = _bash("set -o pipefail\n" + opens.replace(" -in ", " -pass env:P -in "), tmp_path, P="wrong password entirely")
    assert bad.returncode != 0


@needs_shell
def test_missing_or_short_secrets_stop_the_job(tmp_path):
    dump, seal = _script(T, "ดึงสำเนา (อ่านอย่างเดียว)"), _script(T, "เข้ารหัส แล้วลองเปิดกลับทันที")
    assert _bash(dump, tmp_path, TURSO_URL="", TURSO_TOKEN="x").returncode != 0
    assert _bash(dump, tmp_path, TURSO_URL="libsql://x", TURSO_TOKEN="").returncode != 0
    (tmp_path / "plain.db").write_bytes(b"x")
    for pw in ("", "short"):
        assert _bash(seal, tmp_path, BACKUP_PASSWORD=pw).returncode != 0
    assert not (tmp_path / "backup.db.gz.enc").exists()


def test_template_never_runs_here_and_only_ships_the_sealed_file():
    for f in (ROOT / ".github" / "workflows").glob("*.y*ml"):                         # repo นี้เปิดสาธารณะ
        s = f.read_text(encoding="utf-8")
        assert "DATABASE.backup" not in s and "TURSO_TOKEN" not in s, f.name
    steps = T.split("steps:", 1)[1]
    assert steps.index("--jq .private") < steps.index("actions/checkout")              # ตรวจว่าเป็นส่วนตัวก่อนทำอะไรทั้งนั้น
    assert re.findall(r"^\s+path: (.+)$", steps, re.M) == ["backup.db.gz.enc"]
    assert int(re.search(r"retention-days: (\d+)", steps).group(1)) <= 30


def test_key_names_in_the_guide_are_the_ones_the_app_reads():
    """เคยเขียนชื่อกุญแจผิดในแผนกู้คืน — วันที่ต้องใช้จริงจะใส่กุญแจแล้วเว็บไม่เห็น"""
    code = "\n".join(p.read_text(encoding="utf-8") for d in ("core", "DATABASE") for p in (ROOT / d).rglob("*.py")) + (ROOT / "app.py").read_text(encoding="utf-8")
    names = set(re.findall(r"`([A-Z][A-Z_]{4,})`", GUIDE)) - {"BACKUP_PASSWORD"} | set(re.findall(r"secrets\.(TURSO_\w+)", T))
    assert {"TURSO_URL", "TURSO_TOKEN"} <= names
    for n in names:
        assert re.search(rf"""["']{n}["']""", code), n


@needs_shell
@pytest.mark.parametrize("results,ok", [("success success success", True), ("success failure success", False),
                                        ("success success cancelled", False), ("skipped success success", False)])
def test_all_green_is_green_only_when_everything_is(tmp_path, results, ok):
    job = CI.split("\n  all-green:\n", 1)[1]
    assert (_bash(_script(job, "RESULTS:"), tmp_path, RESULTS=results).returncode == 0) is ok


def test_all_green_waits_for_every_job():
    jobs = re.findall(r"^  ([\w-]+):$", CI.split("\njobs:\n", 1)[1], re.M)
    job = CI.split("\n  all-green:\n", 1)[1]
    needs = re.search(r"needs: \[([^\]]+)\]", job).group(1).split(", ")
    assert sorted(needs + ["all-green"]) == sorted(jobs) and "if: always()" in job


def test_drill_server_never_gets_real_keys(monkeypatch, tmp_path):
    """กุญแจจริงที่ตั้งไว้ในเครื่องต้องไม่ถึงเซิร์ฟเวอร์ที่กำลังโดนซ้อมตี — ไม่งั้นซ้อมไปโดนฐานข้อมูลจริง"""
    import importlib.util
    for k in ("TURSO_URL", "TURSO_TOKEN", "ANTHROPIC_API_KEY", "STRIPE_SECRET_KEY", "RESEND_API_KEY"):
        monkeypatch.setenv(k, "real-" + k)
    spec = importlib.util.spec_from_file_location("army_drill_env", ROOT / "scripts" / "army_drill.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert not [k for k, v in m._env(str(tmp_path)).items() if v.startswith("real-")]
