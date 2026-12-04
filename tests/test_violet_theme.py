"""ธีมราตรีม่วง (data-theme="violet") — เจ้าของโปรเจกต์อยากให้แอปสวยแบบภาพถ่ายฟ้ากลางคืนโทนม่วง

"เย็นทรงพลัง ประมาณเย็น 70% ร้อน 30%" และ "พระอาทิตย์คู่พระจันทร์จะดูเละเทะ"
→ ฟ้า ทางช้างเผือก ตัวอักษรรองเป็นม่วงคราม (เย็น) · พระอาทิตย์ ไฟเมือง ปุ่มหลักยังเป็นทอง (ร้อน) · ไม่มีพระจันทร์ซ้อน
ดาว ฝุ่น ทางช้างเผือกยังอยู่ · ลูกโลกยังเป็นสีจริง · ตัวอักษรคมกว่าพื้นเกิน 7:1 เกณฑ์เดียวกับธีมอื่น
"""
import re

from tests._front import front_page

PAGE = front_page()
BLOCK = PAGE[PAGE.index('html[data-theme="violet"]{'):]
BLOCK = BLOCK[:BLOCK.index("}")]


def _lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def _cr(a, b):
    a, b = sorted([_lum(a), _lum(b)], reverse=True)
    return (a + .05) / (b + .05)


def test_violet_is_a_dark_theme_that_keeps_the_stars():
    head = PAGE[:PAGE.index("</head>")]
    assert "violet: '#1b1438'" in head
    assert "sky: t === 'violet' ? .22 : 1" in head          # ธีมอื่นยังเป็นพื้นสีล้วนเหมือนเดิม (1)
    assert "gl.uniform1f(u.uLight, tv ? (tv.sky != null ? tv.sky : 1) : 0);" in PAGE
    assert _lum("#1b1438") < .45                            # ตัวอักษรสว่าง (ink light)


def test_text_stays_sharp_on_the_violet_night():
    for name in ("--ink-2", "--ink-3", "--lyla", "--vega"):
        color = re.search(name + r":(#[0-9a-f]{6})", BLOCK).group(1)
        assert _cr(color, "#1b1438") >= 7, (name, color)
    assert _cr("#f1ede4", "#1b1438") >= 7                     # ตัวอักษรหลักงาช้าง


def test_cool_seventy_warm_thirty():
    """เย็น: ม่วงคราม · ร้อน: ทองแชมเปญชุดเดิมของปุ่มหลัก (ธีมนี้ไม่ทับ --gold / --champ)"""
    assert "--gold:" not in BLOCK and "--champ:" not in BLOCK
    assert "rgba(236,190,120,.26)" in BLOCK                   # ขอบกระจกมีประกายอุ่นอีกด้าน


def test_no_moon_competing_with_the_sun():
    assert '<div class="moon">' not in PAGE and "#nightsky .moon" not in PAGE


def test_tint_and_horizon_are_decoration_only():
    assert '<div id="nightsky" aria-hidden="true">' in PAGE and '<div id="nighttint" aria-hidden="true">' in PAGE
    assert "#nighttint,#nightsky{display:none}" in PAGE                                # ธีมอื่นไม่เห็น
    for sel in ('html[data-theme="violet"] #nightsky{display:block;position:fixed;inset:0;z-index:1;pointer-events:none',
                'html[data-theme="violet"] #nighttint{display:block;position:fixed;inset:0;z-index:1;pointer-events:none'):
        assert sel in PAGE                                    # อยู่ใต้หน้าแอป (z-index 2) กดทะลุได้


def test_earth_keeps_its_real_colors():
    """ชั้นย้อมม่วงต้องเว้นช่องตรงลูกโลก ทั้งจอมือถือและจอคอม (จอคอมเลื่อนตามแถบข้าง)"""
    assert "mix-blend-mode:color" in PAGE
    assert "transparent 0 var(--er,40vmin)" in PAGE
    assert "--ex:calc(50% + var(--sb-w) / 2)" in PAGE


def test_universe_view_keeps_its_own_sky():
    assert ('html[data-theme="violet"] body[data-view="universe"] #nighttint,'
            'html[data-theme="violet"] body[data-view="universe"] #nightsky{display:none}') in PAGE


def test_menu_offers_the_violet_theme_in_every_full_language():
    assert re.search(r'data-theme-pick="violet"><i class="sw"[^>]*></i>ราตรีม่วง</button>', PAGE)
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent / "static"
    assert "'ราตรีม่วง': ['Violet night', '紫の夜']" in (root / "i18n.js").read_text(encoding="utf-8")
    for lg in ("zh", "ko", "es", "vi"):
        assert '"ราตรีม่วง": "' in (root / "i18n" / f"{lg}.js").read_text(encoding="utf-8"), lg
