"""ตรา KING DIADEM กลางหน้า — จุดโฟกัสของหน้าเครื่องมือและหน้าระบบ (เจ้าของโปรเจกต์: ภาพทุกภาพมีจุดโฟกัสทรงพลังตรงกลาง)
ต้องเป็นเวกเตอร์วาดด้วยโค้ด ไม่มีภาพฝัง ไม่มีสคริปต์ และไม่ขยับ (ไม่กินแรงเครื่อง)"""
import re
from pathlib import Path

from tests._front import front_page

ROOT = Path(__file__).resolve().parent.parent
SVG = (ROOT / "static/brand/crest.svg").read_text(encoding="utf-8")
PAGE = front_page()


def test_crest_is_pure_vector_and_safe():
    assert SVG.lstrip().startswith("<svg") and 'viewBox="0 0 512 512"' in SVG
    for bad in ("<script", "<image", "data:", "http://", "https://", "<animate", "onload"):
        assert bad not in SVG.replace('xmlns="http://www.w3.org/2000/svg"', ""), bad
    assert len(SVG) < 10000                                    # เล็กพอจะโหลดทันทีบนเน็ตมือถือ (เพิ่มจาก 8000 เมื่อใส่หนามปีกทรงเดิมกลับมา)
    ids = set(re.findall(r'id="(\w+)"', SVG))
    used = set(re.findall(r"url\(#(\w+)\)", SVG)) | set(re.findall(r'href="#(\w+)"', SVG))
    assert used <= ids, used - ids                              # ไม่มีการอ้างสี/รูปทรงที่ไม่ได้ประกาศ


def test_crest_has_the_focal_light_drop_and_blue_gold_halo():
    assert 'id="beam"' in SVG and 'id="drop"' in SVG and 'id="halo"' in SVG
    assert 'stop-color="#3f9bff"' in SVG and 'stop-color="#ffb04a"' in SVG     # ฟ้าซ้าย ทองขวา


def test_crest_heads_tools_and_system_without_inline_handlers():
    # เจ้าของโปรเจกต์เปลี่ยนโลโก้เป็นตรา K (static/brand/k-logo.png) — หัวหน้าเครื่องมือใช้ตรา K · หน้าระบบใช้ตรามงกุฎ PR #186 (เทสต์ด้านล่าง)
    assert PAGE.count('<div class="crest" aria-hidden="true"><img src="/static/brand/k-logo.png" alt=""') == 1
    assert "/static/brand/crest.svg" not in PAGE
    assert ".crest{" in PAGE and ".crest::after{" in PAGE
    i = PAGE.index(".crest{")
    assert "animation" not in PAGE[i:PAGE.index("ปุ่มหลัก: ขอบแสงบาง", i)]


def test_small_readability_fixes_found_in_the_page_audit():
    wallet = (ROOT / "static/wallet.html").read_text(encoding="utf-8")
    assert ".legal-links a { color:var(--gold-hi)" in wallet
    assert 'html[data-ink="dark"] .live-pill:not(.old):not(.wait){color:#0b5a45}' in PAGE


def test_crest_is_symmetric_jewellery_not_cartoon():
    """เจ้าของโปรเจกต์: รุ่นก่อน "ดูเป็นการ์ตูน" — รุ่นนี้ครึ่งซ้ายคือภาพสะท้อนของครึ่งขวาทุกพิกัด ขอบหน้าปัดมีขีด 72 + 12 และเส้นขอบบาง"""
    assert SVG.count('transform="translate(512 0) scale(-1 1)"') >= 3
    assert 'stroke-dasharray="1 16.889"' in SVG and 'stroke-dasharray="1.6 105.738"' in SVG
    import math
    c = 2 * math.pi * 205
    assert abs(c / 72 - (1 + 16.889)) < .01 and abs(c / 12 - (1.6 + 105.738)) < .01     # ขีดลงตัวพอดีรอบวง ไม่มีรอยต่อ
    assert 'stroke-width="9"' not in SVG                       # ไม่มีเส้นขอบหนาแบบการ์ตูน
    assert "M256 104 L275 252 L256 372 L237 252 Z" in SVG       # แกนกลางสมมาตรรอบ x = 256 (275 − 256 = 256 − 237)


def test_wordmark_is_optically_centred():
    # หน้าเครื่องมือหนึ่ง หน้าระบบหนึ่ง (หน้าระบบใช้เฉพาะกลางวัน เพราะกลางคืนฉากเขียนชื่อเอง)
    assert PAGE.count('<span class="crest-word" data-i18n-skip>KING DIADEM</span>') == 2
    scenes = (Path(__file__).resolve().parent.parent / "static/scenes/scenes.css").read_text(encoding="utf-8")
    assert "html:not([data-ink]) .sys-word{display:none}" in scenes
    assert "letter-spacing:.56em;padding-left:.56em" in PAGE    # ชดเชยช่องไฟหลังตัวสุดท้าย คำจึงอยู่กึ่งกลางพอดี


def test_home_scene_is_quiet():
    """หน้าแรก "ดูเลอะเทอะ": ไม่มีป้ายชื่อดาวเคราะห์/ดาวลูกไก่ ป้ายเส้นทางเหลือเฉพาะที่เลือก วงโคจรอื่นจางลง"""
    assert "var QUIET = true;" in PAGE
    assert "if(drew && !CINEMA.on && !QUIET) drawBodyLabels(" in PAGE
    assert "if(spot && !CINEMA.on && (on || !QUIET)){" in PAGE
    assert "if(!CINEMA.on && !QUIET){ ctx.globalAlpha = A * .8; ctx.fillText(_t(l[0]), x, y); }" in PAGE


def test_eternal_drop_plays_once_and_respects_reduced_motion():
    """แกนแสงลงจากฟ้าที่ตรา แล้วหยดแสงกระจายเป็นวงคลื่น — จากภาพอ้างอิงของเจ้าของโปรเจกต์ (Cosmic Axis → Crown Kernel)"""
    assert PAGE.count('<b class="axis"></b><s class="ripple"></s>') == 1
    assert "animation:kd-axis 2.2s" in PAGE and "infinite" not in PAGE[PAGE.index("Eternal Drop"):PAGE.index("kd-crest-lit{")]
    assert "@media (prefers-reduced-motion:reduce){ .crest .axis,.crest .ripple::before,.crest .ripple::after,.crest img{animation:none}" in PAGE
    assert "html.kd-calm .crest .axis,html.kd-calm .crest .ripple,html.kd-calm .crest img{animation:none}" in PAGE


def test_system_page_shows_the_pr186_crown_exactly_as_it_was():
    """เจ้าของโปรเจกต์: อยากได้ตรามงกุฎที่ Fable ทำใน PR #186 "แบบนั้นเป๊ะๆ" ไว้หน้าหนึ่ง ให้ตรา K ไม่ซ้ำทุกหน้า
    ไฟล์ต้องเหมือนไฟล์ static/brand/crest.svg ในคอมมิต 00c37e9 (หัวของ PR #186) ทุกไบต์ — ห้ามวาดใหม่หรือปรับสี"""
    import hashlib
    raw = (ROOT / "static/brand/crest-pr186.svg").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "b83e59b9e1e7117f02ed5bb940bb8da23ee847ffb9a176623bda7cadc8928b8b"
    # 24 ธ.ค. พี่คิงอยากให้มงกุฎขยับนิดหน่อยแบบมีมิติ: ชั้นที่ตัดจากโค้ดต้นฉบับซ้อนอยู่ ภาพต้นฉบับยังเป็นไฟล์เดิมทุกไบต์
    tag = '<div class="crest-186" aria-hidden="true"><img src="/static/brand/crest-pr186.svg" alt="" width="132" height="132" decoding="async"><span class="crown-3d"><img class="cl-back" src="/static/brand/crown-layers/back.svg" alt="" width="132" height="132" decoding="async" loading="lazy"><img class="cl-beam" src="/static/brand/crown-layers/beam.svg" alt="" width="132" height="132" decoding="async" loading="lazy"><img class="cl-wings" src="/static/brand/crown-layers/wings.svg" alt="" width="132" height="132" decoding="async" loading="lazy"><img class="cl-centre" src="/static/brand/crown-layers/centre.svg" alt="" width="132" height="132" decoding="async" loading="lazy"><img class="cl-front" src="/static/brand/crown-layers/front.svg" alt="" width="132" height="132" decoding="async" loading="lazy"><img class="cl-tip" src="/static/brand/crown-layers/tip.svg" alt="" width="132" height="132" decoding="async" loading="lazy"></span></div>'
    assert PAGE.count(tag) == 1
    sys_view = PAGE[PAGE.index('<section class="view" id="view-system"'):]
    assert sys_view.index(tag) < sys_view.index('<div class="sys-hero">')        # อยู่หัวหน้าระบบ แทนตรา K
    assert "k-logo.png" not in sys_view[:sys_view.index('<div class="sys-hero">')]
    # หน้าตาตามกฎของ PR #186: 132 จุด (จอ ≥ 380 จุดเป็น 168) แสงฟ้า/ทองรอบตรา · การขยับอยู่ใน clean.css ตามที่พี่คิงขอ 24 ธ.ค.
    assert ".crest-186 img,.crest img{position:relative;z-index:1;width:132px;height:132px;filter:drop-shadow(0 0 18px rgba(120,170,255,.35)) drop-shadow(0 10px 26px rgba(236,150,84,.28))}" in PAGE
    assert ".crest-186,.crest{position:relative;height:168px;margin:2px 0 18px;display:grid;place-items:center;pointer-events:none}" in PAGE
    assert 'html[data-ink="dark"] .crest-186 img{filter:drop-shadow(0 2px 3px rgba(20,24,60,.35)) drop-shadow(0 12px 22px rgba(120,80,20,.18))}' in PAGE
    assert "@media (min-width:380px){ .crest-186{height:204px} .crest-186 img{width:168px;height:168px} }" in PAGE
    i = PAGE.index("ตรามงกุฎบนหน้าระบบ")
    assert "animation" not in PAGE[i:PAGE.index("rgba(120,80,20,.18))}", i)]


def test_crown_moves_with_depth_but_rests_for_reduced_motion():
    """24 ธ.ค. พี่คิง: "เอาแบบเดิมๆ แต่ขยับนิดหน่อยมีมิติ ไม่ต้องมีเอฟเฟคเงาเวาวับ"
    มิติมาจากชั้นที่เลื่อนไม่เท่ากันเท่านั้น ไม่มีแสงวิ่ง ไม่หมุน และหยุดใช้ภาพต้นฉบับเมื่อผู้ใช้ขอลดการเคลื่อนไหว"""
    clean = (ROOT / "static/clean.css").read_text(encoding="utf-8")
    scenes = (ROOT / "static/scenes/scenes.css").read_text(encoding="utf-8")
    block = clean[clean.index("มงกุฎหน้าระบบมีมิติ"):]
    assert "@keyframes crown-sway{" in block and "rotate" not in block[:block.index("#sim-orbit")]
    assert "crown-light" not in clean and "drop-shadow" not in block[:block.index("#sim-orbit")]
    assert "@media (prefers-reduced-motion:reduce){ #view-system .crest-186 .crown-3d{display:none} #view-system .crest-186>img{visibility:visible} }" in clean
    layers = ROOT / "static/brand/crown-layers"
    src = (ROOT / "static/brand/crest-pr186.svg").read_text(encoding="utf-8")
    for name in ("back", "beam", "wings", "centre", "front", "tip"):
        part = (layers / f"{name}.svg").read_text(encoding="utf-8")
        assert src[src.index("<defs>"):src.index("</defs>")] in part     # สี gradient และรูปทรงชุดเดียวกับต้นฉบับ
    assert ".sc-trav,.sc-fall,.sc-pillar,.sc-spark,.sc-ring{display:none!important}" in scenes
