"""อ่านไฟล์ข้อมูลเทสต์แบบสองช่อง (ผลที่ต้องได้<แท็บ>ข้อความ) จาก tests/corpus/"""
from pathlib import Path


def rows(name: str) -> list:
    text = (Path(__file__).parent / "corpus" / name).read_text(encoding="utf-8")
    return [tuple(x.split("\t", 1)) for x in text.splitlines() if x.strip() and not x.startswith("#")]
