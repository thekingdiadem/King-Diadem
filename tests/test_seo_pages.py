"""หน้าที่อยากให้คนค้นเจอ ต้องมีป้ายบอก Google ครบ — หน้าส่วนตัว (เข้าสู่ระบบ/กระเป๋าเงิน) ต้องไม่ถูกเก็บเข้าผลค้นหา"""
import re
from pathlib import Path

STATIC = Path(__file__).resolve().parent.parent / "static"

# หน้าสาธารณะที่ต้องมี title + description + canonical + og:title
PUBLIC = ["index.html", "kidney.html", "ask.html", "guide.html", "safe.html", "care.html", "filmed.html", "lost.html", "give.html", "circuit.html",
          "support.html", "privacy.html", "terms.html", "refund.html"]
# หน้าส่วนตัว — ห้ามให้ค้นเจอ
PRIVATE = ["login.html", "register.html", "wallet.html", "offline.html", "admin_label.html", "notfound.html"]


def _head(name):
    return (STATIC / name).read_text(encoding="utf-8")


def test_public_pages_have_search_tags():
    for name in PUBLIC:
        h = _head(name)
        assert re.search(r"<title>[^<]{5,}</title>", h), f"{name}: ไม่มี <title>"
        assert 'name="description"' in h, f"{name}: ไม่มี meta description"
        assert 'og:title' in h, f"{name}: ไม่มี og:title (แชร์ลิงก์แล้วไม่มีหัวข้อ)"


def test_kidney_page_is_findable():
    h = _head("kidney.html")
    assert 'rel="canonical" href="https://king-diadem.onrender.com/kidney"' in h
    assert "ไม่ใช่การวินิจฉัย" in h          # คำอธิบายต้องไม่เคลมเกินจริง
    from core.site_pages import SITEMAP_PAGES
    assert "/kidney" in [p for p, _, _ in SITEMAP_PAGES]


def test_private_pages_are_noindex():
    for name in PRIVATE:
        assert "noindex" in _head(name), f"{name}: หน้าส่วนตัวต้องมี noindex"
