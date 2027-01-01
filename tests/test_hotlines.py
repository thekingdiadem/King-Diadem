"""ทะเบียนเบอร์ช่วยเหลือ (core/hotlines.py) — เจ้าของโปรเจกต์: "ไม่มั่นใจว่าเบอร์ไหนจะใช้ได้ไม่ได้"
เบอร์ที่บอกผู้ใช้ต้องมาจากทะเบียนเดียว มีแหล่งอ้างอิง — พิมพ์ผิด/เดาเบอร์ใหม่ในคำตอบ เทสต์ล้ม"""
import re
from pathlib import Path

import pytest

from core import hotlines as hl

ROOT = Path(__file__).resolve().parent.parent
ANSWER_FILES = ["core/kernel_voice.py", "core/knowledge_th.py", "core/knowledge_edu.py", "core/lang_signals.py",
                "core/world_replies.py", "core/engine_bridge.py", "core/survival_guide.py", "core/companion.py",
                "core/knowledge_pack.py", "core/intent.py", "core/image_abuse.py", "static/filmed.html", "static/care.html",
                "core/lost_pet.py", "static/lost.html", "core/roadside.py"]
# เบอร์ที่ตามหลังคำบอกให้โทร — ไม่นับตัวเลขอื่น (ปี ราคา ระยะทาง)
CALL = re.compile(r"(?:โทร|สายด่วน|\bcall\b|\bdial\b|\bhotline\b|Lifeline|Samaritans|Poison Control)\D{0,30}?"
                  r"((?<![\d.,])(?:1-800-\d{3}-\d{4}|13 ?11 ?14|116 ?123|1\d{3}|[1-9]\d{2}|000)(?![\d.,%]))", re.I)


def test_every_entry_names_its_official_source():
    for country, lines in hl.REGISTRY.items():
        for ln in lines:
            assert ln.th and ln.en and ln.kind and "." in ln.source, (country, ln)
    assert hl.REVIEWED


@pytest.mark.parametrize("path", ANSWER_FILES)
def test_numbers_told_to_users_are_in_the_registry(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    unknown = sorted({m.group(1) for m in CALL.finditer(text)} - hl.all_numbers())
    assert not unknown, f"{path}: เบอร์ที่ไม่อยู่ในทะเบียน {unknown} — ตรวจกับเว็บทางการแล้วเพิ่มใน core/hotlines.py"


def test_hotline_constants_match_the_registry():
    import core.kernel_voice as kv
    consts = {v for k, v in vars(kv).items() if k.startswith("HOTLINE_") and isinstance(v, str)}
    assert consts <= {ln.number for ln in hl.REGISTRY["TH"]}, consts - hl.all_numbers()


def test_unknown_countries_get_a_directory_not_a_guessed_number():
    assert any(d[0] == "findahelpline.com" for d in hl.DIRECTORIES)
    assert hl.get("TH", "utility") and {ln.number for ln in hl.get("TH", "utility")} == {"1130", "1129", "1125", "1662"}


def test_cut_off_answers_use_utility_numbers():
    from core.kernel_voice import compose
    assert "1130" in compose("ไม่มีเงินจ่ายค่าไฟ การไฟฟ้าจะมาตัดพรุ่งนี้")
    assert "1125" in compose("ค้างค่าน้ำสามเดือน การประปาจะมาตัด")
    en = compose("the power company is shutting off our electricity friday")
    assert "211" in en and "payment plan" in en


def test_verified_numbers_dec_2026():
    """ตรวจกับแหล่งทางการ ธ.ค. 2026 — อินเดีย 1091 ใช้ได้แค่บางรัฐ ต้องมี 181 ทั่วประเทศด้วย"""
    nums = {c: [l.number for l in hl.REGISTRY[c]] for c in ("IN", "AU", "NZ", "VN", "JP", "KR", "CN")}
    assert "181" in nums["IN"] and "1930" in nums["IN"]
    assert "13 92 76" in nums["AU"] and "13 11 26" in nums["AU"]
    assert "0800 764 766" in nums["NZ"] and "0800 611 116" in nums["NZ"]
    assert {"111", "113", "114", "115"} <= set(nums["VN"])
    assert "#8139" in nums["JP"] and "050-3816-2787" in nums["JP"]
    assert {"109", "1345", "123"} <= set(nums["KR"])
    assert "122" in nums["CN"]


def test_open_hours_told_where_service_is_limited():
    """ตรวจกับแหล่งทางการ 12 ธ.ค. 2026 — คนโทรตอนกลางคืนต้องรู้ก่อนว่าไม่มีคนรับ/ไม่มีล่ามไทย
    · 1330: ล่ามไทยเฉพาะ 08–19 น. (หน้าเว็บเขตยองดึงโพและเมืองฮานัม ซึ่งระบุว่าองค์การท่องเที่ยวเกาหลีเป็นผู้ให้บริการ)
    · 1350: วันธรรมดา 9–18 น. (การ์ดข่าว moel.go.kr พ.ย. 2026)
    · 13YARN: 13 92 76 ตามตัวอักษรบน 13yarn.org.au และ health.gov.au (โลโก้ที่อ่านเป็น 13 92 176 ไม่ใช่เบอร์)"""
    kr = {l.number: l for l in hl.REGISTRY["KR"]}
    assert "8–19" in kr["1330"].th and "08:00–19:00" in kr["1330"].en
    assert "9–18" in kr["1350"].th and "9–18" in kr["1350"].en
    assert "13 92 76" in {l.number for l in hl.REGISTRY["AU"]}
    from core import first_aid_intl as fa
    text = Path(fa.__file__).read_text(encoding="utf-8")
    assert all("오전 8시~오후 7시" in seg[:40] for seg in text.split("1330(관광통역안내")[1:])
    assert "1350(평일 9~18시)" in text
