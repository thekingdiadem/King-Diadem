"""คลังบทเรียนจากความผิดพลาด (core/lessons.py) — กรองเหลือเฉพาะเรื่องที่เคยผิดจริงและมีเทสต์กันไว้

เจ้าของโปรเจกต์: "ข้อมูลอดีตทั้งหมดที่เคยผิดพลาดมา แล้วเอามากรองความจริง — มีแค่ 0.1% ที่เป็นความหมาย"
"""
import os

from core import lessons as L

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_every_lesson_has_proof_that_really_exists():
    """ชั้นกรองที่ 1: เรื่องเล่าที่ไม่มีเทสต์จริงรองรับ ไม่นับเป็นความจริง"""
    got = L.mine()
    assert len(got) > 100
    for les in got:
        assert les.proof, les
        for p in les.proof:
            f, fn = p.split("::")
            src = open(os.path.join(ROOT, f), encoding="utf-8").read()
            assert f"def {fn}(" in src, p


def test_same_story_told_twice_counts_once(tmp_path):
    """ชั้นกรองที่ 2: เล่าซ้ำหลายไฟล์ = บทเรียนเดียว แต่หลักฐานรวมกัน"""
    for n in ("a", "b"):
        (tmp_path / f"test_{n}.py").write_text(
            f'def test_{n}():\n    """เดิมคนพิมพ์อยากตายได้ 402 ไม่มีเบอร์"""\n', encoding="utf-8")
    got = L.mine(str(tmp_path))
    assert len(got) == 1 and len(got[0].proof) == 2


def test_stories_without_a_test_or_not_about_the_past_are_filtered_out(tmp_path):
    (tmp_path / "test_nodef.py").write_text('"""เดิมพัง แต่ไม่มีเทสต์"""\nX = 1\n', encoding="utf-8")
    (tmp_path / "test_plain.py").write_text('def test_x():\n    """ตรวจว่าบวกเลขถูก"""\n', encoding="utf-8")
    assert L.mine(str(tmp_path)) == []


def test_crisis_mistakes_land_in_the_safety_theme(tmp_path):
    """ชั้นกรองที่ 3: จัดหมวด — เรื่องคนที่อยากตายต้องอยู่หมวดความปลอดภัยของผู้ใช้ ไม่หลงไปหมวดเงิน"""
    (tmp_path / "test_c.py").write_text(
        'def test_c():\n    """เดิมโควตาหมดแล้วพิมพ์อยากตายได้หน้าจ่ายเงิน 402"""\n', encoding="utf-8")
    assert L.mine(str(tmp_path))[0].theme == "safety"


def test_this_sessions_fixes_are_in_the_ledger():
    stories = " ".join(les.file for les in L.mine())
    assert "tests/test_long_urgent_message.py" in stories and "tests/test_rate_limit_crisis.py" in stories


def test_report_is_markdown_with_counts():
    got = L.mine()
    md = L.report(got)
    assert md.startswith("# บทเรียนจากความผิดพลาด") and f"**{len(got)} บทเรียน**" in md
    assert "| ความปลอดภัยของผู้ใช้" in md
