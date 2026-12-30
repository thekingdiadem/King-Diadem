"""ฉากหน้าเครื่องมือ (วง K) กับหน้าระบบ (มงกุฎหยดน้ำ) — จากหน้าตัวอย่างรอบหกที่เจ้าของโปรเจกต์บอกว่า "นุ่มพอแล้ว" (22 ธ.ค. 2569)
เทสต์นี้กันสิ่งที่หน้าตัวอย่างทำได้แต่เว็บจริงต้องระวัง: น้ำหนักภาพ ความลื่นบนมือถือ การตั้งค่าลดการเคลื่อนไหว และธีมพื้นสว่าง"""
import re
from pathlib import Path

from tests._front import front_page

ROOT = Path(__file__).resolve().parent.parent
PAGE = front_page()
# ฉากเป็นงานภาพ แยกไฟล์ของมันเอง: สีในภาพไม่ปนกับชุดสีกลาง (KD KIT) ของหน้าเว็บ
SCENE_CSS = (ROOT / "static/scenes/scenes.css").read_text(encoding="utf-8")
SCENE_JS = (ROOT / "static/scenes/scenes.js").read_text(encoding="utf-8")
HTML = (ROOT / "static/index.html").read_text(encoding="utf-8")


def _view(name):
    i = PAGE.index(f'<section class="view" id="view-{name}"')
    return PAGE[i:PAGE.index("</section>", i)]


def test_scene_files_load_after_the_main_ones():
    assert HTML.index('<link rel="stylesheet" href="/static/app.css">') < HTML.index('<link rel="stylesheet" href="/static/scenes/scenes.css">')
    assert HTML.count('<script src="/static/scenes/scenes.js" defer></script>') == 1


def test_each_page_has_its_own_scene_behind_its_own_crest():
    tools, system = _view("tools"), _view("system")
    assert tools.count('class="scene scene-k" aria-hidden="true"') == 1 and "scene-s" not in tools
    assert system.count('class="scene scene-s"') == 1 and "scene-k" not in system
    # ฉาก K อยู่ในกล่องตรา K จุดกลางวงแหวนจึงตรงกับตราเสมอ
    crest = tools[tools.index('<div class="crest"'):tools.index('<div class="card glass" id="card-guides">')]
    assert "scene-k" in crest
    # ฉากหน้าระบบอยู่ก่อนตรามงกุฎในกล่องห่อเดียวกัน และอยู่ก่อนหัวหน้าระบบ
    assert system.index("scene-s") < system.index('<div class="crest-186"') < system.index('<div class="sys-hero">')
    assert '<span class="sc-dword" data-i18n-skip><span>KING</span><b>D</b><span>IADEM</span></span>' in system


def test_scene_images_are_light_and_only_load_with_their_page():
    """25 ธ.ค. ฉากวาดใหม่เป็นเวกเตอร์ คมทุกขนาดจอ (ภาพเดิม 720 จุดขยายบนมือถือแล้วเละ)"""
    files = ["draw/tools.svg", "draw/sky.svg", "draw/water.svg"]
    total = 0
    for f in files:
        raw = (ROOT / "static/scenes" / f).read_bytes()
        assert raw.startswith(b"<svg ") and b"<image" not in raw and b"feGaussianBlur" not in raw, f   # เส้นล้วน ไม่มีภาพถ่าย ไม่มีเบลอ
        total += len(raw)
        assert SCENE_CSS.count(f"/static/scenes/{f}") == 1, f       # ใช้ผ่าน CSS ในแท็บของมันเท่านั้น
        assert f"/static/scenes/{f}" not in PAGE
    assert total < 120_000
    assert ".sc-clip,.scene{display:none}" in SCENE_CSS               # แท็บซ่อนอยู่ = ไม่โหลดภาพ


def test_scenes_only_show_at_night_outside_the_shared_system_sky():
    assert "html:not([data-ink]) .scene{display:block" in SCENE_CSS
    for rule in re.findall(r"[^{}]+\{[^}]*\}", SCENE_CSS):
        if "#view-tools" in rule.split("{")[0]:
            assert "html:not([data-ink])" in rule.split("{")[0], rule
    assert "#view-system .sc-anchor>.sc-clip{display:none!important}" in SCENE_CSS


def test_smooth_on_phones_no_blur_or_blend_behind_moving_layers():
    for bad in ("backdrop-filter:blur", "mix-blend-mode", "filter:blur"):
        assert bad not in SCENE_CSS, bad
    # การ์ดในสองหน้านี้เลิกใช้กระจกฝ้า เพราะฝ้าทับภาพที่ขยับต้องคำนวณใหม่ทุกเฟรม
    assert "html:not([data-ink]) #view-tools .card.glass,html:not([data-ink]) #view-system .card.glass{-webkit-backdrop-filter:none;backdrop-filter:none" in SCENE_CSS
    # ชั้นภาพขยับด้วย transform/opacity เท่านั้น
    for name, body in re.findall(r"@keyframes (sc-[\w-]+)\{(.*?\})\}", SCENE_CSS):
        props = set(re.findall(r"([a-z-]+):", body))
        assert props <= {"transform", "opacity", "offset-distance"}, (name, props)
    # ไม่ทำให้หน้าเลื่อนซ้ายขวาได้
    assert "overflow-x:clip" in SCENE_CSS


def test_every_scene_animation_exists_and_the_drop_lands_in_one_rhythm():
    used = set(re.findall(r"animation:(sc-[\w-]+)", SCENE_CSS)) | set(re.findall(r",(sc-[\w-]+) ", SCENE_CSS))
    defined = set(re.findall(r"@keyframes (sc-[\w-]+)", SCENE_CSS))
    assert used and used <= defined, used - defined
    for name in ("sc-fall", "sc-flare", "sc-pillar", "sc-spark", "sc-ripple", "sc-streak", "sc-dpass"):
        assert re.search(rf"animation:{name} 10s ", SCENE_CSS), name   # หยด แสง คลื่น และเงาบนน้ำ รอบเดียวกัน 10 วินาที
    assert "45.5%{transform:translateY(129px)" in SCENE_CSS              # หยดถึงน้ำตอน 45.5% พอดีกับที่แสงเริ่ม


def test_scenes_stand_still_when_asked():
    assert "@media (prefers-reduced-motion:reduce){ .scene,.scene *,.scene *::after{animation:none!important} .sc-fall,.sc-trav{display:none!important} }" in SCENE_CSS
    assert "html.kd-calm .scene,html.kd-calm .scene *,html.kd-calm .scene *::after,html.kd-lite .scene" in SCENE_CSS
    for cond in ("prefers-reduced-motion: reduce", "classList.contains('kd-calm')", "classList.contains('kd-lite')",
                 "hasAttribute('data-ink')", "document.hidden"):
        assert cond in SCENE_JS, cond
    assert "{ passive: true }" in SCENE_JS and "t - prev < 33" in SCENE_JS     # ไม่เกิน 30 เฟรมต่อวินาที
    assert "onclick" not in _view("tools").split('id="card-guides"')[0] and "onclick" not in _view("system")


def test_system_page_shows_the_poster_as_a_picture_card_on_top():
    """เจ้าของโปรเจกต์เลือก "ป้ายภาพบนสุด": โปสเตอร์ทั้งใบอยู่ใต้หัวหน้าระบบ ก่อนตัวเลขสด ฉากหยดน้ำเดิมยังอยู่"""
    system = _view("system")
    assert system.index('<div class="sys-hero">') < system.index('<figure class="sys-poster">') < system.index('id="sys-stats"')
    assert "scene-s" in system
    tag = system[system.index('<figure class="sys-poster">'):system.index("</figure>")]
    for need in ('width="1080" height="1080"', 'loading="lazy"', 'decoding="async"', 'alt="โปสเตอร์ KING DIADEM'):
        assert need in tag, need                                       # ไม่กระตุกตอนโหลด ไม่โหลดก่อนเปิดหน้า มีคำอธิบายให้โปรแกรมอ่านจอ
    total = 0
    for f in ("poster.webp", "poster-640.webp", "poster-1600.webp", "poster-2400.webp", "poster-3840.webp"):
        raw = (ROOT / "static/scenes" / f).read_bytes()
        assert raw[:4] == b"RIFF" and raw[8:12] == b"WEBP", f
        total += len(raw)
    assert (ROOT / "static/scenes/poster-640.webp").stat().st_size < 120_000   # มือถือโหลดไฟล์เล็ก
    assert ".sys-poster{" in SCENE_CSS


def test_falling_drop_is_smaller_but_still_lands_on_the_same_spot():
    """เจ้าของโปรเจกต์: "หยดน้ำขอเล็กกว่านี้หน่อย" — ย่อเฉพาะรูปหยด จากโคนหยด เส้นทางตกและจังหวะคงเดิม"""
    assert ".sc-fall svg{transform:scale(.68);transform-origin:50% 100%}" in SCENE_CSS
    assert "45.5%{transform:translateY(129px)" in SCENE_CSS


def test_sharp_poster_has_a_large_file_for_wide_screens_only():
    """เจ้าของโปรเจกต์ถามว่าโปสเตอร์คมกว่านี้ได้ไหม: รุ่นใหม่มีไฟล์ 1600 จุดให้จอคอม ส่วนมือถือยังโหลดไฟล์เล็ก"""
    tag = _view("system")
    tag = tag[tag.index('<figure class="sys-poster">'):tag.index("</figure>")]
    assert "/static/scenes/poster-1600.webp 1600w" in tag and 'sizes="(min-width:700px) 640px, 100vw"' in tag
    from PIL import Image
    with Image.open(ROOT / "static/scenes/poster-1600.webp") as im:
        assert im.size == (1600, 1600)
    assert (ROOT / "static/scenes/poster-1600.webp").stat().st_size < 450_000


def test_poster_has_4k_levels_that_phones_never_pick():
    """ระดับ 2400 และ 3840 (เต็มความกว้างจอ 4K) โหลดเฉพาะจอที่คมมาก มือถือยังได้ไฟล์เล็ก"""
    from PIL import Image
    html = (ROOT / "static/index.html").read_text(encoding="utf-8")
    tag = html[html.index('<figure class="sys-poster">'):]
    tag = tag[:tag.index("</figure>")]
    widths = [int(w) for w in re.findall(r"poster[-\w]*\.webp (\d+)w", tag)]
    assert widths == sorted(widths) == [640, 1080, 1600, 2400, 3840]
    assert 'sizes="(min-width:700px) 640px, 100vw"' in tag and 'loading="lazy"' in tag and 'decoding="async"' in tag
    for w, limit in ((2400, 400_000), (3840, 650_000)):
        f = ROOT / f"static/scenes/poster-{w}.webp"
        with Image.open(f) as im:
            assert im.size == (w, w)
        assert f.stat().st_size < limit
    # มือถือกว้างไม่เกิน 430 จุด ความหนาแน่นจอไม่เกิน 3.5 เท่า ใช้ไม่เกิน 1600 จุด จึงไม่โหลดไฟล์ 4K
    assert 430 * 3.5 <= 1600


def test_system_page_uses_one_shared_sky_without_the_old_poster():
    """หัวหน้าระบบใช้ท้องฟ้าร่วมกับจักรวาล ไม่มีโปสเตอร์หรือฉากฟ้าแยกซ้อน"""
    clean = (ROOT / "static/clean.css").read_text(encoding="utf-8")
    assert "#view-system .sys-poster,#view-system .sc-anchor>.sc-clip{display:none!important}" in SCENE_CSS
    assert "#view-system .sys-sky{display:block" in SCENE_CSS
    assert 'body[data-view="system"] #app::before{opacity:0}' in SCENE_CSS
    assert 'body[data-view="system"] #veil{opacity:.84}' in SCENE_CSS   # พี่คิง 30 ธ.ค.: น้ำเงินเข้มมีมิติ ไม่ใช่ดำสนิท
    assert 'body[data-view="tools"] #cosmos{opacity:0' in clean
    assert 'body[data-view="system"] #cosmos{opacity:0' not in clean
    tag = PAGE[PAGE.index('<figure class="sys-poster">'):]
    tag = tag[:tag.index("</figure>")]
    assert 'loading="lazy"' in tag   # ภาพที่ซ่อนอยู่ไม่ถูกโหลดเปลืองเน็ตมือถือ


def test_tools_page_shows_the_k_alone():
    """พี่คิง 27 ธ.ค.: "K ตัวเดียว" — ชื่อ KING DIADEM อยู่หน้าระบบหน้าเดียว"""
    clean = (ROOT / "static/clean.css").read_text(encoding="utf-8")
    assert "#view-tools .crest .crest-word{display:none}" in clean
    assert "#view-system" not in clean.split("K ตัวเดียว")[-1]   # หน้าระบบยังมีชื่อ


def test_system_page_uses_real_constellations_on_the_shared_sky():
    """หัวหน้าระบบใช้ท้องฟ้าชุดเดียวกับจักรวาล และกลุ่มดาวจริงแทนจานวงจรหลายสี"""
    import json
    app = (ROOT / "static/app.js").read_text(encoding="utf-8")
    sys_view = PAGE[PAGE.index('<section class="view" id="view-system"'):]
    head = sys_view[:sys_view.index('<div class="sys-hero">')]
    assert head.index('class="sys-sky"') < head.index('class="crest-186"')
    assert "function sysSky(fromLoop){" in app and "fetch('/static/sky/catalog.json')" in app
    # พี่คิง 30 ธ.ค.: ฟ้าจริงทั้งโดมเหนือชลบุรีตอนนี้ หมุนช้าๆ หลายกลุ่มดาว ตำแหน่งจริง ไม่มีชื่อซ้อนกัน
    assert "sysSkyCatalog.lines[id]" in app and "SKY_LAT = 13.36" in app and "360.98564736629" in app
    lines = re.search(r"var SKY_LINES = \[([^\]]+)\]", app).group(1)
    catalog = json.loads((ROOT / "static/sky/catalog.json").read_text(encoding="utf-8"))
    for c in ("Ori", "Tau", "Gem", "Aur", "Sco", "Lib", "Cyg", "Lyr", "Aql"):
        assert "'" + c + "'" in lines and c in catalog["lines"]
    body = app[app.index("function sysSky(fromLoop){"):app.index("var skyResizeT")]
    assert "fillText" not in body                                   # ไม่มีชื่อทับกัน
    assert "requestAnimationFrame(skyLoop)" in app and "skyStill()" in body and "ts - skyLast >= 41" in app   # หมุนลื่นราว 24 ภาพ/วินาที หยุดเมื่อไม่เห็น ลดการเคลื่อนไหวได้
    assert "html:not([data-ink]) #view-system .sys-orbit" not in SCENE_CSS
    assert "#view-system .sys-orbit{display:none!important}" in SCENE_CSS
    assert "#view-system .sc-anchor>.sc-clip{display:none!important}" in SCENE_CSS
    assert 'class="mono sys-star-credit"' in sys_view
    assert 'loading="lazy"' not in head[head.index('class="crown-3d"'):]                         # ชั้นมงกุฎโหลดทันที ไม่มาช้าบน 4G
