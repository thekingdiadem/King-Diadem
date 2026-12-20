"""เปิดเรื่องหน้าแรกฟีลเพลง It's Time (เจ้าของโปรเจกต์ขอ 20 ธ.ค. 2569: หน้าเว็บต้องคมและลื่นเท่าวิดีโอเปิดตัว)
เริ่มเงียบ (จอดำ ดาวทีละดวง) → ค่อยไต่ (ลูกโลกโผล่ สายแสงทองกับแสงจันทร์วาดตัวเอง) → ยิ่งใหญ่แบบสงบ (วงแสงคลายออก รุ่งสางสีคอสมิกลาเต้ขึ้นจากขอบล่าง)
คม: ไม่เบลอ ไม่ยืดตัวอักษร ไม่ขยาย canvas · ลื่น: transform/opacity/เส้น SVG · ข้ามได้ · ลดการเคลื่อนไหว = ไม่เล่น"""
import re
from tests._front import front_page

PAGE = front_page()
HEAD = PAGE[:PAGE.index("</head>")]
CSS = PAGE[PAGE.index("<style>"):PAGE.index("</style>")]
OPEN = CSS[CSS.index("/* ── เปิดเรื่อง (ครั้งเดียวต่อแท็บ)"):CSS.index("@keyframes kd-in-l{")]


def test_quiet_then_build_then_big():
    # เงียบ: ดาวทีละดวงบนจอดำ · ไต่: สายแสงสองเส้น · ยิ่งใหญ่: วงแสงแตกออกพร้อมแสงวาบ ม่านดำหายตอนนั้นพอดี
    assert PAGE.count('<g class="lb-stars"') == 1 and "animation:kd-star" in OPEN
    assert '<g class="lb-rib a"' in PAGE and '<g class="lb-rib b"' in PAGE
    assert "animation:kd-comet 1.15s" in OPEN and "animation:kd-draw .6s" in OPEN
    # จุดสูงสุดเป็นรุ่งสางที่สงบ (เจ้าของโปรเจกต์): วงแสงคลายออกช้าๆ + แสงคอสมิกลาเต้ขึ้นจากขอบล่าง ไม่ใช่แสงวาบระเบิดกลางจอ
    assert "animation:kd-release 1.4s cubic-bezier(.22,1,.36,1) 2.7s both" in OPEN
    assert "#lb .lb-dawn{" in OPEN and "radial-gradient(closest-side,#fff8e7," in OPEN
    assert "animation:kd-sunrise 1.8s cubic-bezier(.22,1,.36,1) 2.55s both" in OPEN and 2.55 + 1.8 <= 4.4
    assert "kd-flash{" not in OPEN and "kd-burst" not in OPEN
    assert "@keyframes kd-dawn{0%,26%{opacity:1}62%{opacity:.5}78%{opacity:.42}100%{opacity:0}}" in OPEN
    assert "#lb .lb-veil{position:absolute;inset:0;background:#000;animation:kd-dawn 3.5s linear both}" in OPEN


def test_ribbons_hand_off_to_the_ring_where_they_end():
    """สายแสงจบที่ (-96,0) กับ (96,0) = จุดเริ่มของครึ่งวงแสงแต่ละข้าง — เส้นต่อกันไม่ขาด"""
    a = re.search(r'class="lb-rib a"[^>]*><path class="rb-w" d="([^"]+)"', PAGE).group(1)
    b = re.search(r'class="lb-rib b"[^>]*><path class="rb-w" d="([^"]+)"', PAGE).group(1)
    assert a.endswith("-96 0") and b.endswith(" 96 0")
    assert 'class="rg a" d="M-96 0A96 96 0 0 1 96 0"' in PAGE and 'class="rg b" d="M96 0A96 96 0 0 1-96 0"' in PAGE


def test_opening_stays_sharp():
    """ไม่มี filter:blur · ไม่ยืดช่องไฟตัวอักษร · ไม่ขยาย canvas เต็มจอ (ภาพที่ถูกยืดจะนุ่มและหนักเครื่อง)"""
    assert "blur(" not in OPEN and "letter-spacing:1" not in OPEN
    assert not re.search(r"@keyframes kd-word\{[^}]*letter-spacing", OPEN)
    assert "html.opening #cosmos" not in CSS
    assert "will-change" not in OPEN
    # ชื่อแบรนด์ยังเป็นฟอนต์โลโก้ (Orbitron ที่เดียวของหน้า) เปิดจากกลางออกด้วย clip-path
    assert 'font:600 clamp(15px,4.4vw,24px)/1 "Orbitron"' in OPEN and "clip-path:inset(0 50% -40px 50%)" in OPEN
    # ขอบล่างของกรอบตัดเผื่อไว้ 40px ไม่งั้นเส้นแสงใต้ชื่อ (b::after) ถูกตัดหายไปด้วย
    assert "clip-path:inset(0 0 -40px 0)}100%" in OPEN


def test_skippable_and_calm():
    assert "localStorage.getItem('kd-calm') === '1'" in HEAD                       # โหมดสงบในเมนู = ไม่เล่นเหมือนลดการเคลื่อนไหว
    assert "matchMedia('(prefers-reduced-motion: reduce)').matches" in HEAD
    assert "addEventListener('pointerdown', end, { once:true, capture:true });" in HEAD
    assert "setTimeout(end, 4400);" in HEAD
    assert "html.opening #lb{display:block;position:fixed;inset:0;z-index:97;pointer-events:none;" in OPEN


def test_controls_arrive_after_the_climax():
    """ส่วนควบคุมขึ้นหลังวงแสงแตก และจบก่อนสคริปต์เอา html.opening ออก (4.4 วิ) — ไม่กระตุกตอนจบ"""
    for sel, start in (("#topbar", 2.95), ("#composer", 3.1), ("#tabbar", 3.2)):
        m = re.search(r"html\.opening " + re.escape(sel) + r"\{animation:kd-in-[ud] 1\.1s var\(--ease\) ([\d.]+)s both\}", OPEN)
        assert m and float(m.group(1)) == start and start + 1.1 <= 4.4


def test_no_film_grain_over_text_on_phones():
    assert "@media (hover:none),(pointer:coarse){ body::after{content:none} }" in CSS


def test_new_messages_title_and_dialogs_do_not_blur():
    for k in ("kd-focus", "kd-title-calm", "kd-dlg"):
        body = re.search(r"@keyframes " + k + r"\{(.*?)\}\}", CSS).group(1)
        assert "blur" not in body, k
