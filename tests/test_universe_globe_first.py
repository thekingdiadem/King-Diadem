"""หน้า The Universe: เข้ามาแล้วต้องเห็นลูกโลกก่อน (พี่คิง) — เดิมเห็นแต่ดาวราว 5 วินาที
เพราะภาพโลกเริ่มโหลดหลังสคริปต์ และฉากกระโดดหน้าผาเริ่มจากอวกาศไกล"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = (ROOT / "static" / "king_diadem_universe.html").read_text(encoding="utf-8")
JS = (ROOT / "static" / "cockpit_earth.js").read_text(encoding="utf-8")
BB = (ROOT / "static" / "big_bang_gl.js").read_text(encoding="utf-8")


def test_earth_images_preloaded_in_head():
    head = HTML[:HTML.index("</head>")]
    for f in ("lights.webp", "day.webp", "clouds.jpg"):
        assert f'<link rel="preload" as="image" href="/static/earth/{f}"' in head, f


def test_same_files_used_by_globe_and_big_bang_with_jpeg_fallback():
    assert "load(0, 'lights.webp', firstDone); load(1, 'day.webp', firstDone); load(2, 'clouds.jpg', firstDone);" in JS
    assert "file = file.replace(/\\.webp$/, '.jpg')" in JS
    assert "['day.webp', 'clouds.jpg', 'lights.webp']" in BB


def test_dive_starts_near_the_horizon():
    assert "var DIVE = { on: false, t0: 0, dur: 3200, from: .9, lat0: 0 };" in JS
    assert "opacity:0;transition:opacity 0.8s ease}" in HTML
