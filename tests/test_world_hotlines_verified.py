"""เบอร์สายด่วนต่างประเทศในคำตอบ — ตรวจกับเว็บทางการ 18 ธ.ค. 2026
เจ้าของโปรเจกต์: "เช็คเบอร์ฉุกเฉินทั่วโลกด้วยขอเบอร์จริงแท้ที่โทรได้"
· สโลวาเกีย: เดิมให้ 0800 500 333 ซึ่งเป็นสายของโรมาเนีย ที่ถูกคือ Nezábudka 0800 800 566 (justice.gov.sk)
· ยูเครน: Lifeline Ukraine 7333 เว็บขององค์กรเองขึ้นว่าหยุดรับสาย เปลี่ยนเป็น La Strada (la-strada.org.ua)
· รัสเซีย: 8-800-2000-122 เป็นสายสำหรับเด็ก วัยรุ่น และพ่อแม่ ต้องบอกตรงๆ
· สวีเดน: Kvinnofridslinjen มีเบอร์ใหม่ 116 016 ตั้งแต่ 28 เม.ย. 2025 เบอร์เดิมยังโทรได้
"""
import re
from pathlib import Path

from core import hotlines as hl

ROOT = Path(__file__).resolve().parent.parent
TEXT = (ROOT / "core/world_replies.py").read_text(encoding="utf-8")

# ป้ายประเทศในคำตอบ → รหัสในทะเบียน · เบอร์ทุกเบอร์หลังป้ายต้องอยู่ในทะเบียนของประเทศนั้น (หรือ 112 ทั่วยุโรป)
LABELS = {
    "Slovensko:": "SK", "Україна:": "UA", "Россия:": "RU", "Sverige:": "SE", "En France :": "FR",
    "Deutschland: TelefonSeelsorge": "DE", "Hilfetelefon DE:": "DE", "Italia: numero": "IT",
    "Brasil: CVV": "BR", "Brasil: Central": "BR", "no Brasil:": "BR", "Nederland:": "NL",
    "België:": "BE", "in Italia:": "IT", "România: linia": "RO", "România: 112 · Alianța Română de Prevenție a Suicidului": "RO",
    "Монголд:": "MN", "Қазақстанда:": "KZ", "O'zbekistonda:": "UZ", "Հայաստան՝": "AM", "Srbija 194": "RS",
}
NUM = re.compile(r"(?<![\w.])\d[\d -]*\d(?!\d)")
STOP = ("findahelpline", " · AT:", "Österreich", "Europe", "BiH", "Portugal", "België", " o 112", "noodnummer", "(24", "(doar")


def _norm(n):
    return re.sub(r"[\s-]", "", n)


def _numbers_after(label):
    out = []
    for line in TEXT.splitlines():
        i = line.find(label)
        if i >= 0:
            tail = line[i + len(label):]
            for stop in STOP:
                tail = tail.split(stop)[0]
            out += [_norm(m.group(0)) for m in NUM.finditer(tail)]
    return out


def test_every_labelled_number_is_in_its_country_registry():
    for label, cc in LABELS.items():
        nums = _numbers_after(label)
        assert nums, f"ไม่พบป้าย {label} ในคำตอบ"
        allowed = {_norm(l.number) for l in hl.REGISTRY[cc]} | {"112"}
        assert set(nums) <= allowed, (label, sorted(set(nums) - allowed))


def test_slovakia_no_longer_gets_romanias_number():
    sk = [l for l in TEXT.splitlines() if "Slovensko:" in l]
    assert sk and all("0800 500 333" not in l for l in sk)
    assert any("0800 800 566" in l for l in sk)


def test_paused_ukraine_line_is_gone_and_a_working_one_given():
    assert "7333" not in TEXT
    ua = next(l for l in TEXT.splitlines() if "Україна:" in l)
    assert "0 800 500 335" in ua and "116 123" in ua


def test_russia_line_says_it_is_for_children():
    ru = next(l for l in TEXT.splitlines() if "Россия:" in l)
    assert "детский" in ru and "8-800-2000-122" in ru
    assert hl.REGISTRY["RU"][0].kind == "child"


def test_sweden_women_line_has_new_number():
    se = next(l for l in TEXT.splitlines() if "Kvinnofridslinjen" in l)
    assert "116 016" in se and "020-50 50 50" in se


def test_new_entries_link_the_page_that_was_read():
    for cc in ("SK", "UA", "RU", "SE", "FR", "AT", "MN", "KZ", "UZ", "AM", "RS", "BA"):
        for ln in hl.REGISTRY[cc]:
            assert ln.source.startswith("https://"), (cc, ln)
            assert ln.verified is False      # ตรวจกับเว็บแล้ว แต่ยังไม่มีใครโทรทดสอบ


def test_unverified_numbers_are_listed_not_hidden():
    """19 ธ.ค. 2026: ARPS ของโรมาเนียยืนยันกับเว็บของสายเอง (antisuicid.ro) แล้ว ไม่เหลือเบอร์ที่ยังไม่ยืนยัน"""
    assert hl.UNVERIFIED == {}


def test_romania_arps_tells_its_limited_hours():
    """เว็บของสายเองบอกว่ารับสายเฉพาะศุกร์–อาทิตย์ 19:00–07:00 — คนที่โทรวันธรรมดาต้องรู้ก่อน จะได้โทร 112 แทน"""
    ro = next(l for l in TEXT.splitlines() if "0800 801 200" in l)
    assert "vineri–duminică, 19:00–07:00" in ro and "112" in ro
    ln = next(l for l in hl.REGISTRY["RO"] if l.number == "0800 801 200")
    assert "19:00–07:00" in ln.th and "19:00–07:00" in ln.en and ln.source.startswith("https://www.antisuicid.ro")


def test_dec19_numbers_have_official_pages():
    for cc, num in (("RO", "0800 500 333"), ("BR", "188"), ("BR", "180"), ("BR", "193"), ("NL", "113"),
                    ("NL", "0800-0113"), ("NL", "0800-2000"), ("BE", "1813"), ("IT", "115")):
        ln = next(l for l in hl.REGISTRY[cc] if l.number == num)
        assert ln.source.startswith("https://"), (cc, num)
