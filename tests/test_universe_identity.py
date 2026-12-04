"""หน้าจักรวาล: ทุกดวงมีสีของตัวเอง และเลื่อนลงไม่กระตุก

เดิมดาว 6 ดวง การ์ด LYLA/VEGA กองยาน และตัวเลขสถิติใช้ทองเดียวกันหมด ไม่มีใครเด่น
และการ์ดใช้ backdrop-filter เบลอฟ้าที่ขยับทุกเฟรม — มือถือเฟรมร่วงตอนเลื่อน
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "static/king_diadem_universe.html").read_text(encoding="utf-8")
SKY = (ROOT / "static/universe_sky.js").read_text(encoding="utf-8")


def test_each_star_has_its_own_color():
    used = set(re.findall(r'data-c="(\w+)"', PAGE))
    assert {"general", "risk", "survival", "collapse", "civil", "vega", "lyla", "king"} <= used
    colors = {c: re.search(rf'\[data-c="{c}"\]\{{--c:(#[0-9a-f]{{6}})\}}', PAGE).group(1) for c in used}
    assert len(set(colors.values())) == len(colors)                    # ไม่มีสองดวงสีซ้ำกัน


def test_cards_do_not_blur_the_moving_sky():
    assert ".card,.axiom-item,.planet-card,.sim-box,.cl-box{-webkit-backdrop-filter:none!important;backdrop-filter:none!important}" in PAGE
    assert ".section,.reveal{filter:none!important" in PAGE


def test_star_glow_is_cached_not_rebuilt_every_frame():
    draw = SKY[SKY.index("function drawRealSky"):SKY.index("function realStarAt")]
    assert "createRadialGradient" not in draw and "glow(c)" in draw
