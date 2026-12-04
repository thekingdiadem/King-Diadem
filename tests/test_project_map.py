"""แผนที่โปรเจกต์ (docs/PROJECT_MAP.md) ต้องชี้ไปที่ไฟล์ที่มีอยู่จริง

ถ้ามีคนย้ายหรือเปลี่ยนชื่อไฟล์แล้วลืมแก้แผนที่ Claude จะเดินไปผิดที่และเสียบริบทเปล่าๆ
เทสต์นี้จะล้มพร้อมบอกว่า path ไหนหายไป
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "docs" / "PROJECT_MAP.md"
_PATH = re.compile(r"`((?:core|static|tests|scripts|ENGINE|AI_KERNEL|docs)/[^`*\s]*|[A-Za-z_]+\.(?:py|md|yaml))`")


def _paths():
    return sorted(set(_PATH.findall(MAP.read_text(encoding="utf-8"))))


def test_map_exists_and_linked_from_claude_md():
    assert MAP.exists()
    assert "docs/PROJECT_MAP.md" in (ROOT / "CLAUDE.md").read_text(encoding="utf-8")


def test_map_mentions_enough_paths():
    assert len(_paths()) >= 80


def test_every_path_in_map_exists():
    missing = [p for p in _paths() if not (ROOT / p.rstrip("/")).exists()]
    assert not missing, "docs/PROJECT_MAP.md ชี้ไปไฟล์ที่ไม่มีแล้ว: " + ", ".join(missing)


def test_functions_named_in_map_exist():
    for path, name in [("core/kernel_voice.py", "assess"), ("core/kernel_voice.py", "compose"),
                       ("core/kernel_voice.py", "ensure_safety_line"), ("core/llm_gemini.py", "get_llm"),
                       ("core/llm_gemini.py", "scrub_secrets"), ("core/emptiness_guard.py", "titan_anti_capture_check"),
                       ("app.py", "_run_kernel_impl")]:
        assert re.search(rf"^def {name}\(", (ROOT / path).read_text(encoding="utf-8"), re.M), f"{path}: {name}"
