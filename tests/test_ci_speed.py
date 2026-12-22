"""CI เคยช้าจนเกือบครึ่งชั่วโมง เพราะรัน pytest สองรอบต่อกันแบบแกนเดียว แล้วค่อย sweep
ตอนนี้แยกเป็นงานคู่ขนาน (pytest 3 ส่วน × 2 ฐานข้อมูล, sweep 2 ส่วน) และแต่ละเครื่องใช้ทุกแกน (-n auto) — เทสต์นี้กันไม่ให้ใครเผลอย้อนกลับ
(อ่านเป็นข้อความธรรมดา ไม่ใช้ yaml เพราะเครื่อง CI ไม่ได้ติดตั้งไว้)

เทสต์ที่วัดความเร็วใช้ time.process_time() (เวลา CPU ของตัวเอง) แทนนาฬิกาจริง
เพราะตอนรันหลายแกนพร้อมกัน นาฬิกาจริงจะนับเวลาที่รอเทสต์อื่นใช้ CPU ด้วย"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CI = (ROOT / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")


def test_pytest_uses_all_cores_and_both_databases():
    assert "-n auto" in CI
    assert "db: [local, hrana-fake]" in CI
    assert "pytest-xdist" in (ROOT / "requirements-dev.txt").read_text(encoding="utf-8")


def test_sweep_runs_in_its_own_parallel_job():
    sweep = CI.split("\n  sweep:\n", 1)[1].split("\n  audit:\n", 1)[0]
    audit = CI.split("\n  audit:\n", 1)[1]
    assert "sweep_all.py --shard" in sweep
    assert "blind_score.py" in audit and "pip-audit" in audit   # แยกเครื่อง ไม่ต้องรอ sweep
    assert "needs:" not in CI.split("\n  all-green:\n", 1)[0]   # งานตรวจทุกงานเริ่มพร้อมกัน — มีแต่ช่องสรุป all-green ที่รอดูผล


def test_speed_tests_measure_cpu_time_not_wall_clock():
    """ทุกไฟล์เทสต์ ไม่ใช่เฉพาะที่เคยล้ม: 14 · 18 · 22 ธ.ค. 2569 CI แดง 3 ครั้งเพราะเทสต์ที่เหลือยังจับเวลาด้วยนาฬิกา
    อยากรู้ว่า "ไม่ได้รอ" ให้ดูว่างานที่ค้างเสร็จหรือยัง แทนการจับเวลา (ดู _hang_on ใน test_food_prices.py)"""
    clock = re.compile(r"perf_counter|time\.monotonic|assert [^\n]*time\.time\(\) - \w+ *<")
    me = Path(__file__).name
    bad = [p.name for p in sorted((ROOT / "tests").glob("*.py")) if p.name != me and clock.search(p.read_text(encoding="utf-8"))]
    assert not bad, f"ใช้ time.process_time() หรือดูว่างานที่ค้างเสร็จหรือยัง แทนนาฬิกา: {bad}"
