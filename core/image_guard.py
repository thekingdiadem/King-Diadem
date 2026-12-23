"""ประตูเดียวของรูปที่ผู้ใช้ส่งมา — ปิดทางที่รูปแปลกๆ จะไปถึงส่วนที่มีช่องโหว่ของ Pillow

CVE-2026-137940: รูปที่ทำขึ้นมาพิเศษทำให้ ImageMath ใน Pillow 13.0.0 ล่มทั้งโปรเซส ตอนพบยังไม่มีรุ่นแก้
เราไม่ได้ใช้ ImageMath จึงปิดไว้เลย ไม่ต้องรอรุ่นแก้:
1. ปิดโมดูล — โค้ดไหนในเว็บ (รวมไลบรารีที่เราใช้) สั่ง import จะได้ ImportError แทนที่จะรันจนล่ม
2. ถอดเฉพาะ JPEG · PNG · WebP — ดูจากไบต์จริง ไม่เชื่อชนิดไฟล์ที่เบราว์เซอร์บอก
   เดิมไฟล์ TIFF ที่บอกว่าเป็น image/jpeg ผ่านเข้ามาถอดได้

import ไฟล์นี้ก่อนตัวอื่นใน app.py · tests/test_image_guard.py ตรวจว่าประตูปิดจริง
"""
import io
import sys

BLOCKED = ("PIL.ImageMath", "PIL._imagingmath")
FORMATS = ("JPEG", "PNG", "WEBP")            # ตรงกับ _ALLOWED_IMAGE_MIME ใน app.py
MAX_PIXELS = 40_000_000                      # กันรูประเบิดหน่วยความจำ (decompression bomb)

for _name in BLOCKED:
    sys.modules[_name] = None                # Python จะไม่ยอมโหลดชื่อที่ถูกตั้งเป็น None


def open_upload(data: bytes):
    """เปิดรูปจากผู้ใช้ · ไม่ใช่ JPEG/PNG/WebP จริง = PIL.UnidentifiedImageError"""
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = MAX_PIXELS
    return Image.open(io.BytesIO(data), formats=FORMATS)
