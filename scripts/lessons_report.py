"""สร้าง docs/LESSONS.md — บทเรียนจากความผิดพลาดในอดีตที่กรองแล้ว (core/lessons.py)

รัน: python scripts/lessons_report.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from core.lessons import mine, report, summary, theme_label  # noqa: E402


def main():
    lessons = mine()
    out = os.path.join(ROOT, "docs", "LESSONS.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write(report(lessons))
    print(f"✓ {len(lessons)} บทเรียน → docs/LESSONS.md")
    for key, n in summary(lessons).items():
        print(f"  {n:4d}  {theme_label(key)}")


if __name__ == "__main__":
    main()
