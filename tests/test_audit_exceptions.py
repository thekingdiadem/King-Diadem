"""ข้อยกเว้นใน pip-audit ต้องมีเหตุผลและหมดอายุ — ไม่ใช่ปิดเสียงเตือนแล้วลืม

22 ธ.ค. 2569: CVE-2026-137940 ใน Pillow 13.0.0 ทำให้โปรแกรมล่มได้ เฉพาะตอนใช้ ImageMath หาร/เอาเศษกับ -1
เว็บเราไม่ได้เรียก ImageMath และตอนนั้นยังไม่มีรุ่นที่แก้แล้ว จึงยกเว้นข้อนี้ข้อเดียวไว้ก่อน"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FLOWS = {p.name: p.read_text(encoding="utf-8") for p in (ROOT / ".github" / "workflows").glob("*.yml")}
PILLOW = re.search(r"^Pillow==(\S+)", (ROOT / "requirements.txt").read_text(encoding="utf-8"), re.M).group(1)


def test_only_the_known_pillow_issue_is_ignored_and_only_on_13_0_0():
    allowed = {"CVE-2026-137940"} if PILLOW == "13.0.0" else set()
    assert "pip-audit -r requirements.txt" in FLOWS["tests.yml"]     # self-check.yml เรียก tests.yml ทุกคืน
    for flow in FLOWS.values():
        ignored = set(re.findall(r"--ignore-vuln[ =](\S+)", flow))
        assert ignored <= allowed, f"Pillow เป็น {PILLOW} แล้ว ลบ --ignore-vuln ออกจาก workflow ได้เลย: {ignored - allowed}"


def test_the_crashing_part_of_pillow_is_never_used():
    here = Path(__file__).name
    users = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*.py")
             if p.name != here and "ImageMath" in p.read_text(encoding="utf-8", errors="ignore")]
    assert not users, f"ไฟล์นี้ใช้ ImageMath ซึ่ง Pillow 13.0.0 ล่มได้: {users}"
