"""ทุกไฟล์ภาพ/ฟอนต์ใน repo ต้องมีที่มาใน CREDITS.md — กันภาพที่ไม่รู้ใบอนุญาตหลุดเข้ามา"""
import re
import subprocess

MEDIA = re.compile(r"\.(png|jpe?g|webp|gif|svg|ttf|otf|woff2?|mp3|ogg|wav|mp4)$", re.I)


def _tracked():
    out = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout.split()
    return [f for f in out if MEDIA.search(f) and not f.startswith(("tests/", "node_modules/"))]


def test_every_media_file_is_credited():
    credits = open("CREDITS.md", encoding="utf-8").read()
    folders = re.findall(r"`([^`]+/)`", credits)                                # โฟลเดอร์ที่เครดิตทั้งก้อน เช่น static/sky/gaia/
    missing = [f for f in _tracked() if f"`{f}`" not in credits and not any(f.startswith(d) for d in folders)]
    assert not missing, "ใส่ที่มาและใบอนุญาตใน CREDITS.md ก่อน: " + ", ".join(missing)


def test_share_alike_sky_is_marked():
    credits = open("CREDITS.md", encoding="utf-8").read()
    assert "CC BY-SA 3.0 IGO" in credits and "ESA/Gaia/DPAC" in credits             # เงื่อนไขเผยแพร่ต่อของฟ้า Gaia
