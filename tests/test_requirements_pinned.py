"""ไลบรารีที่ fastapi ดึงมาเองต้องล็อกเวอร์ชันด้วย — 5 ธ.ค. 2569 opentelemetry-api 1.46.0 ออกใหม่
fastapi เรียก get_logger() แบบเก่า ทุกคำขอตอบ 500 (เว็บล่ม /health ล่ม CI ล้มทั้งหมด) ทั้งที่ fastapi ล็อกไว้แล้ว"""
from pathlib import Path


def _pins():
    pins = {}
    for line in Path("requirements.txt").read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if "==" in line:
            name, ver = line.split("==", 1)
            pins[name.strip().lower()] = ver.strip()
    return pins


def test_opentelemetry_api_is_pinned_to_a_version_fastapi_can_call():
    assert _pins().get("opentelemetry-api") == "1.45.3"


def test_installed_opentelemetry_accepts_fastapi_call():
    """เรียกแบบเดียวกับ fastapi/telemetry/_asgi.py — ถ้าอัปเกรดแล้วรูปแบบเปลี่ยน เทสต์นี้ล้มก่อนถึงผู้ใช้"""
    from opentelemetry import _logs
    _logs.get_logger("fastapi", "0", None, schema_url="https://opentelemetry.io/schemas/1.11.0")


def test_every_installed_dependency_of_a_pinned_package_is_pinned_too():
    """ไลบรารีที่ตัวที่ล็อกไว้ดึงมาเอง (บนเครื่องนี้) ต้องอยู่ใน requirements.txt ด้วย — ไม่งั้นวันที่ออกรุ่นใหม่ เว็บพังตอน deploy"""
    import importlib.metadata as m
    from packaging.requirements import Requirement
    pins = {n.replace("_", "-") for n in _pins()}
    seen, todo = set(), list(pins)
    while todo:
        try:
            reqs = m.requires(todo.pop()) or []
        except m.PackageNotFoundError:
            continue
        for r in reqs:
            req = Requirement(r)
            if req.marker and not req.marker.evaluate({"extra": ""}):
                continue                            # เฉพาะ Windows / Python เก่า / extra ที่ไม่ได้ใช้
            name = req.name.lower().replace("_", "-")
            if name not in seen:
                seen.add(name)
                todo.append(name)
    assert sorted(seen - pins) == []
