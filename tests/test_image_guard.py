"""รูปที่ผู้ใช้ส่งมาไปไม่ถึงส่วนที่มีช่องโหว่ของ Pillow (CVE-2026-137940 · core/image_guard.py)"""
import io
import re
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image, UnidentifiedImageError

from core import image_guard

ROOT = Path(__file__).resolve().parent.parent


def _img(fmt, mode="RGB"):
    b = io.BytesIO()
    Image.new(mode, (4, 4)).save(b, fmt)
    return b.getvalue()


def _attack_tiff():
    """รูปแบบเดียวกับในประกาศ: TIFF จำนวนเต็ม 32 บิตที่มีค่า INT32_MIN และ -1"""
    im = Image.new("I", (2, 1))
    im.putpixel((0, 0), -2147483648)
    im.putpixel((1, 0), -1)
    b = io.BytesIO()
    im.save(b, "TIFF")
    return b.getvalue()


def test_the_vulnerable_module_cannot_be_loaded():
    """โปรเซสใหม่ (เหมือนตอนเว็บเปิด): import ประตูแล้วเรียก ImageMath ไม่ได้ทุกทาง — ได้ ImportError ไม่ใช่โปรเซสตาย"""
    code = ("import core.image_guard\n"
            "for s in ('from PIL import ImageMath', 'import PIL.ImageMath', 'from PIL import _imagingmath'):\n"
            "    try:\n        exec(s)\n    except ImportError:\n        continue\n    raise SystemExit('โหลดได้: ' + s)\n")
    r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr


def test_the_guard_is_the_first_import_of_the_app():
    first = re.search(r"^(?:from|import) .+", (ROOT / "app.py").read_text(encoding="utf-8"), re.M).group(0)
    assert first.startswith("from core.image_guard import")


@pytest.mark.parametrize("raw", [_attack_tiff(), _img("TIFF"), _img("GIF"), _img("BMP"), b"not an image"],
                         ids=["attack-tiff", "tiff", "gif", "bmp", "junk"])
def test_only_real_jpeg_png_webp_are_decoded(raw):
    """ดูจากไบต์จริง — เดิม TIFF ที่บอกว่าเป็น image/jpeg ถูกถอดด้วย"""
    with pytest.raises(UnidentifiedImageError):
        image_guard.open_upload(raw)


@pytest.mark.parametrize("fmt", ["JPEG", "PNG", "WEBP"])
def test_normal_photos_still_open(fmt):
    assert image_guard.open_upload(_img(fmt)).size == (4, 4)


def test_every_uploaded_image_goes_through_the_guard():
    """โค้ดฝั่งเว็บห้ามเปิดรูปเอง และห้ามอ้างถึง ImageMath (scripts/ รันในเครื่องเราเท่านั้น ไม่รับรูปจากใคร)"""
    bad = []
    for p in ROOT.rglob("*.py"):
        rel = p.relative_to(ROOT)
        if rel.parts[0] in ("tests", "scripts") or rel.as_posix() == "core/image_guard.py":
            continue
        if re.search(r"\bImageMath\b|\bImage\.open\(", p.read_text(encoding="utf-8", errors="ignore")):
            bad.append(rel.as_posix())
    assert not bad, bad


def test_formats_match_what_the_upload_route_accepts():
    src = (ROOT / "app.py").read_text(encoding="utf-8")
    mimes = re.search(r"_ALLOWED_IMAGE_MIME = \((.+)\)", src).group(1)
    assert set(re.findall(r"image/(\w+)", mimes)) == {f.lower() for f in image_guard.FORMATS}
