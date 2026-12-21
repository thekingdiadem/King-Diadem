"""เว็บจริงบน Render ต้องรัน Python รุ่นเดียวกับที่ CI รันเทสต์

ถ้าไม่บอก Render มันจะใช้รุ่นตั้งต้นของมันเอง (ธ.ค. 2569 = 3.14) ซึ่ง CI ไม่เคยตรวจ
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _ci_versions():
    found = set()
    for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
        found |= set(re.findall(r'python-version:\s*"?([0-9.]+)"?', wf.read_text(encoding="utf-8")))
    return found


def test_render_python_version_file_exists_and_matches_ci():
    pv = (ROOT / ".python-version").read_text(encoding="utf-8").strip()
    ci = _ci_versions()
    assert ci, "ไม่เจอ python-version ใน .github/workflows"
    assert pv in ci, f".python-version = {pv} แต่ CI รันเทสต์บน {sorted(ci)} — แก้ให้ตรงกัน"


def test_render_yaml_python_version_matches_file():
    pv = (ROOT / ".python-version").read_text(encoding="utf-8").strip()
    m = re.search(r'PYTHON_VERSION\s*\n\s*value:\s*"([0-9.]+)"', (ROOT / "render.yaml").read_text(encoding="utf-8"))
    assert m, "render.yaml ไม่มี PYTHON_VERSION"
    assert m.group(1) == pv, f"render.yaml บอก {m.group(1)} แต่ .python-version บอก {pv}"
