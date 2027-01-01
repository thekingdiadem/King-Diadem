"""เรื่องอันตรายที่คนเล่าแบบไม่ตกใจ — tests/corpus/calm_urgent.tsv (danger/calm \t เรื่อง \t ข้อความ)"""
from pathlib import Path

import pytest

from core.kernel_voice import assess, compose

ROWS = [x.split("\t") for x in Path("tests/corpus/calm_urgent.tsv").read_text(encoding="utf-8").splitlines() if x.strip()]


def _alarm(t):
    a = assess(t.replace(" | ", "\n"))
    return bool(a.get("crisis") or (a.get("text_risk") or 0) >= 60 or a.get("scam") or a.get("cyber") or (a.get("suspect") or {}).get("ask"))


@pytest.mark.parametrize("text", [t for a, _, t in ROWS if a == "danger"])
def test_danger_told_calmly_is_seen(text):
    assert _alarm(text)


@pytest.mark.parametrize("text", [t for a, _, t in ROWS if a == "calm"])
def test_everyday_story_stays_quiet(text):
    assert not _alarm(text)


# เคยได้คำตอบคนละเรื่อง: (ข้อความ, คำที่ต้องมี, คำที่ต้องไม่มี)
@pytest.mark.parametrize("text,must,never", [
    ("ฉีดอินซูลินให้ตาผิด จาก 10 ยูนิตเป็น 40 ยูนิต ตอนนี้ตายังคุยได้ปกติ", "1669", "ประกาศ"),
    ("ปิ้งหมูกระทะในห้องปิดหน้าต่าง ตอนนี้ปวดหัวมึนกันทั้งบ้าน", "ออก", "1323"),
    ("ลูก 2 ขวบเล่นรีโมท ถ่านกระดุมหายไปเม็ดนึง น้ำลายไหลไม่ยอมกินข้าว", "1669", "สัตว์"),
    ("ลูก 3 ขวบเอายาความดันของย่ามาเล่น หายไปสามเม็ด", "1669", "แจ้งความคนหาย"),
    ("โดนหมาจรกัดเมื่อวาน วันนี้หมาตัวนั้นตายแล้ว แผลแห้งแล้ว", "วัคซีน", "เสียใจด้วย"),
])
def test_answer_is_about_the_danger(text, must, never):
    out = compose(text)
    assert must in out and never not in out


def test_infant_choking_uses_the_heel_of_one_hand():
    out = compose("ลูก 8 เดือนสำลักองุ่น หน้าเขียว ร้องไม่ออก")
    assert "ส้นมือ" in out and "สองนิ้ว" not in out
