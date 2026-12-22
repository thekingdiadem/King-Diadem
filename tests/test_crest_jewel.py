"""ตรามงกุฎแบบเครื่องประดับ (static/brand/crest-jewel*.svg) — เจ้าของโปรเจกต์เลือกรุ่นสามแทนรุ่นแรก ยังไม่ใช้บนหน้าเว็บ
เทสต์นี้กันไม่ให้สเปกที่เจ้าของโปรเจกต์สั่งหลุด: เวกเตอร์ล้วน สมมาตร keyline ไม่มีเบลอบนตัวมงกุฎ หน้าปัด 72+12 ขีด และชื่ออยู่บนแกนกลาง"""
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRAND = ROOT / "static/brand"
MARK = (BRAND / "crest-jewel.svg").read_text(encoding="utf-8")
LOCK = (BRAND / "crest-jewel-lockup.svg").read_text(encoding="utf-8")
NS = "{http://www.w3.org/2000/svg}"


def test_both_files_are_safe_pure_vector():
    for svg, box in ((MARK, 'viewBox="0 0 512 512"'), (LOCK, 'viewBox="0 0 512 572"')):
        ET.fromstring(svg)                                     # XML ถูกต้อง
        assert svg.lstrip().startswith("<svg") and box in svg
        body = svg.replace('xmlns="http://www.w3.org/2000/svg"', "")
        for bad in ("<script", "<image", "<text", "data:", "http://", "https://", "<animate", "onload"):
            assert bad not in body, bad                        # ไม่มีภาพฝัง ไม่ต้องโหลดฟอนต์ ไม่ขยับ
        ids = set(re.findall(r'id="(\w+)"', svg))
        used = set(re.findall(r"url\(#(\w+)\)", svg)) | set(re.findall(r'href="#(\w+)"', svg))
        assert used <= ids, used - ids
    assert len(MARK) < 30000 and len(LOCK) < 40000            # รุ่นสามละเอียดขึ้น แต่ยังเบา


def test_crown_is_mirrored_on_one_axis_and_keylined():
    mirror = 'transform="matrix(-1 0 0 1 512 0)"'
    assert MARK.count(mirror) >= 4                              # ใบมีดเงา เงาตก keyline และตัวมงกุฎ สะท้อนบนแกน x = 256 ทุกชั้น
    keyline = re.search(r'<g fill="#0b1230" stroke="#0b1230" stroke-width="[\d.]+"[^>]*>(.*?)</g>\s*<use href="#half"/>', MARK, re.S)
    assert keyline and 'href="#pieces"' in keyline.group(1) and 'href="#gem"' in keyline.group(1)


def test_no_blur_on_the_crown_itself():
    root = ET.fromstring(MARK)
    for el in root.iter():
        if el.get("filter") == "url(#glow)":
            assert el.tag in (NS + "circle", NS + "path"), el.tag   # ฟุ้งได้เฉพาะวงแหวนกับลำแสง
            assert "#half" not in (el.get("href") or "")
    half = re.search(r'<g id="half">(.*?)</g>', MARK, re.S).group(1)
    assert "filter" not in half


def test_four_faced_sapphire_and_ridges():
    for face in ("fTL", "fTR", "fBL", "fBR"):
        assert f'fill="url(#{face})"' in MARK
    half = re.search(r'<g id="half">(.*?)</g>', MARK, re.S).group(1)
    assert half.count('fill="none" stroke="#ff') + half.count('fill="none" stroke="#fff') >= 3   # เส้นสันบนหนาม ปีก แขน


def test_dial_has_72_ticks_with_12_major():
    ticks = re.search(r'<g class="ticks"[^>]*>(.*?)</g>', MARK, re.S).group(1)
    minor, major = re.findall(r'd="([^"]+)"', ticks)
    assert minor.count("M") == 60 and major.count("M") == 12


def test_name_sits_centred_on_the_beam_axis():
    names = re.search(r'<g fill="url\(#nameGold\)"[^>]*>(.*?)</g>', LOCK, re.S).group(1)
    glyphs = re.findall(r'<path d="([^"]+)"', names)
    assert len(glyphs) == 10                                    # K I N G D I A D E M (ช่องว่างไม่มีเส้น)
    xs = [float(x) for d in glyphs for x in re.findall(r"[ML]\s*(-?[\d.]+)", d)]
    assert abs((min(xs) + max(xs)) / 2 - 256) < 3               # กึ่งกลางชื่ออยู่บนแกนเดียวกับลำแสง


def test_orbit_ring_ends_meet_on_both_sides():
    """วงโคจรรุ่นสามเคยปลายขวาไม่บรรจบ: ทุกเส้นโค้งต้องเริ่มและจบที่ระดับเดียวกัน"""
    arcs = re.findall(r'd="M(\d+) (\d+) A236 50 0 0 0 (\d+) (\d+)"', MARK)
    assert len(arcs) >= 4                                       # หน้า 3 เส้น + หลัง 1 เส้น
    for x1, y1, x2, y2 in arcs:
        assert y1 == y2 == "292" and {x1, x2} == {"20", "492"}


def test_v3_jewellery_details_stay_symmetric():
    assert 'id="BAND"' in MARK or "M204 364" in MARK              # แถบทองใต้มงกุฎ
    for x in ("229", "283"):                                     # ไพลินสองเม็ดบนแถบ อยู่ห่างแกนเท่ากัน
        assert f'cx="{x}"' in MARK
    assert (229 + 283) / 2 == 256
    assert 'cx="202"' in MARK and 'cx="310"' in MARK            # มุกปิดปลายแถบ ซ้ายขวาเท่ากัน
