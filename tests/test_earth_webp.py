"""ภาพพื้นโลกหน้าแรกใช้ WebP (เล็กกว่า JPEG ราว 40%) และถอยไปใช้ JPEG เดิมเมื่อเบราว์เซอร์ไม่รู้จัก WebP"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JS = (ROOT / "static" / "app.js").read_text(encoding="utf-8")


def test_webp_files_exist_and_are_smaller():
    for name in ("day", "day_4k", "lights"):
        webp, jpg = ROOT / f"static/earth/{name}.webp", ROOT / f"static/earth/{name}.jpg"
        assert webp.exists() and jpg.exists()              # เก็บ JPEG ไว้เป็นทางสำรอง
        assert webp.stat().st_size < jpg.stat().st_size * 0.7


def test_globe_loads_webp_with_jpeg_fallback():
    assert "'/static/earth/day.webp', '/static/earth/lights.webp'" in JS
    assert "'/static/earth/day_4k.webp'" in JS
    assert JS.count("src.replace(/\\.webp$/, '.jpg')") == 2
