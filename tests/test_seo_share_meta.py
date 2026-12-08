"""ตอนแชร์ลิงก์: รูปตัวอย่างต้องมีคำอธิบาย (คนใช้โปรแกรมอ่านจอ)"""
from tests._front import front_page


def test_share_image_has_alt_text():
    html = front_page()
    assert '<meta property="og:image:alt"' in html
    assert '<meta name="twitter:image:alt"' in html

