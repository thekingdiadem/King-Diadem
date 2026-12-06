"""ไอคอนแอป K ไร้กรอบ: ตราใหญ่ k-orbit.svg (เสี้ยววงโคจร) · ตราเล็ก k-mark.svg (favicon) · รุ่นพื้นสว่าง"""
import os
import re

from PIL import Image

BRAND = "static/brand"


def _svg(name):
    with open(os.path.join(BRAND, name), encoding="utf-8") as f:
        return f.read()


def test_marks_are_pure_vector_and_credit_the_font():
    for n in ("k-orbit.svg", "k-mark.svg", "k-orbit-light.svg", "k-mark-light.svg"):
        s = _svg(n)
        assert "<image" not in s and "<script" not in s and "<text" not in s, n   # K เป็นเส้น ไม่พึ่งฟอนต์ ไม่ฝังภาพ
        assert "Cinzel" in s and "Open Font License" in s, n                      # เครดิตฟอนต์ตามใบอนุญาต
        assert len(s) < 8_000, n


def test_big_mark_has_orbit_small_mark_does_not():
    assert 'stroke="url(#arc)"' in _svg("k-orbit.svg")
    assert "url(#arc)" not in _svg("k-mark.svg")                                  # ขีดจางๆ ที่ 16–48px ทำให้รก
    for n in ("k-orbit.svg", "k-mark.svg"):                                        # แสงสองดวง ฟ้า + ทอง ตามภาพแบรนด์
        assert 'fill="url(#gl)"' in _svg(n) and 'fill="url(#bl)"' in _svg(n)


def test_light_variant_is_dark_enough_on_white():
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
        return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
    stops = re.findall(r'stop-color="(#[0-9a-f]{6})"', _svg("k-mark-light.svg").split('id="kg"')[1].split("</linearGradient>")[0])
    assert len(stops) == 3
    for c in stops:
        assert (1.05) / (lum(c) + .05) >= 3, c                                     # ตัว K บนพื้นขาว ≥ 3:1 (เกณฑ์กราฟิก)


def test_icons_are_built_opaque_at_their_sizes():
    for f, n in (("icon-512.png", 512), ("icon-192.png", 192), ("maskable-512.png", 512),
                 ("apple-touch-icon.png", 180), ("favicon-48.png", 48)):
        im = Image.open(os.path.join("static/icons", f))
        assert im.size == (n, n) and im.mode == "RGB", f                          # iOS ไม่รองรับไอคอนโปร่งใส
        assert os.path.getsize(os.path.join("static/icons", f)) < 1_000_000, f
    big = Image.open("static/icons/icon-512.png")
    assert max(big.getpixel((4, 4))) < 30                                          # มุมเป็นพื้นอวกาศเข้ม ไม่มีกรอบสว่าง


def test_offline_cache_was_bumped_for_new_icons():
    with open("static/service-worker.js", encoding="utf-8") as f:
        assert "var CACHE = 'kd-v20';" in f.read()
