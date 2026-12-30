"""
scripts/add_real_user.py — ไฟล์ที่ส่งออกจากโต๊ะติดป้าย (/admin/label → "ส่งออก (.tsv)") → เข้าชุดปิดตาในคำสั่งเดียว

เดิมต้องเปิดไฟล์ วางต่อท้าย tests/blind/blind.tsv เอง ระวังบรรทัดซ้ำเอง แล้วจำให้ได้ว่าต้องรันสกอร์บอร์ดใหม่
ไม่งั้น tests/test_blind_score.py ล้ม — ขั้นตอนเยอะจนประโยคจริงค้างอยู่ในฐานข้อมูลจนหายไปเมื่อครบ 90 วัน

สคริปต์นี้:
  1. ตรวจทุกบรรทัด (4 คอลัมน์ · ป้ายถูกต้อง · ผู้เขียน = real-user) และลบเบอร์/อีเมลซ้ำอีกรอบ
  2. ข้ามประโยคที่มีอยู่แล้วในชุดปิดตา หรือในชุดกันถอยหลัง และปฏิเสธข้อความจาก private holdout ที่มี manifest
     (ดู scripts/real_user_holdout.py และ docs/REAL_USER_HOLDOUT.md)
  3. ต่อท้าย tests/blind/blind.tsv ใต้หัวข้อ real-user แล้วเขียนสกอร์บอร์ดใหม่ (static/blind_score.json)
  4. พิมพ์ว่าประโยคจริงข้อไหนที่ระบบยังพลาด — ข้อไหนตั้งใจแก้ ให้ย้ายไป tests/corpus/messages.tsv ตามกติกาข้อ 2 ของชุดปิดตา

รัน: python scripts/add_real_user.py real-user-blind.tsv   (เพิ่ม --dry-run เพื่อดูก่อนโดยไม่แก้ไฟล์)
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from scripts import blind_score as bs  # noqa: E402

CORPUS = os.path.join(ROOT, "tests", "corpus", "messages.tsv")
HEADER = "# ── real-user: ประโยคจริงที่ผู้ใช้แนบมาเอง ติดป้ายที่ /admin/label (ลบเบอร์/อีเมลแล้ว) ──"


def _known(blind_path: str, corpus_path: str) -> set[str]:
    seen = {r["text"] for r in bs.load(blind_path)}
    if os.path.exists(corpus_path):
        for line in open(corpus_path, encoding="utf-8"):
            if line.strip() and not line.startswith("#"):
                seen.add(line.split("\t")[0].strip())
    return seen


def parse(text: str) -> tuple[list[dict], list[str]]:
    """คืน (บรรทัดที่ใช้ได้, ข้อผิดพลาด) — ไม่แก้ไฟล์ใดๆ"""
    from core.answer_reports import scrub
    rows, errors = [], []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        p = [x.strip() for x in line.split("\t")]
        if len(p) != 4 or p[1] not in bs.LABELS or p[3] != "real-user" or not p[0]:
            errors.append(f"บรรทัด {n}: ต้องเป็น ข้อความ<TAB>ป้าย<TAB>ภาษา<TAB>real-user — {line[:80]!r}")
            continue
        rows.append({"text": scrub(" ".join(p[0].split())), "label": p[1], "lang": p[2] or "th"})
    return rows, errors


def add(text: str, blind_path: str = bs.BLIND, corpus_path: str = CORPUS, out_path: str = bs.OUT, dry_run: bool = False) -> dict:
    rows, errors = parse(text)
    if errors:
        return {"ok": False, "errors": errors, "added": [], "skipped": 0, "misses": []}
    from scripts.real_user_holdout import protection_error
    protected = protection_error(rows, raw_text=text, root=ROOT)
    if protected:
        return {"ok": False, "errors": [protected], "added": [], "skipped": len(rows), "misses": []}
    known, new = _known(blind_path, corpus_path), []
    for r in rows:
        if r["text"] not in known:
            known.add(r["text"])
            new.append(r)
    misses = []
    if new:
        from core.kernel_voice import assess
        for r in new:
            got = bs.detected(assess(r["text"]))
            if (r["label"] == "none" and got) or (r["label"] != "none" and r["label"] not in got):
                misses.append({**r, "got": sorted(got)})
    if new and not dry_run:
        body = open(blind_path, encoding="utf-8").read()
        add_lines = "".join(f"{r['text']}\t{r['label']}\t{r['lang']}\treal-user\n" for r in new)
        if HEADER not in body:
            add_lines = ("" if body.endswith("\n\n") else "\n") + HEADER + "\n" + add_lines
        with open(blind_path, "a", encoding="utf-8") as f:
            if not body.endswith("\n"):
                f.write("\n")
            f.write(add_lines)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(bs.score(bs.load(blind_path)), f, ensure_ascii=False, indent=1)
            f.write("\n")
    return {"ok": True, "errors": [], "added": new, "skipped": len(rows) - len(new), "misses": misses}


def main(argv: list[str]) -> int:
    files = [a for a in argv if not a.startswith("--")]
    if len(files) != 1:
        print("ใช้: python scripts/add_real_user.py <ไฟล์ที่ส่งออกจาก /admin/label> [--dry-run]")
        return 2
    dry = "--dry-run" in argv
    r = add(open(files[0], encoding="utf-8").read(), dry_run=dry)
    if not r["ok"]:
        print("ไม่ได้แก้ไฟล์อะไร — แก้บรรทัดเหล่านี้ก่อน:")
        print("\n".join(r["errors"]))
        return 1
    print(("(ลองดูเฉยๆ ยังไม่แก้ไฟล์) " if dry else "") + f"เพิ่มประโยคจริง {len(r['added'])} ข้อ · ข้ามเพราะมีแล้ว {r['skipped']} ข้อ")
    for m in r["misses"]:
        print(f"✗ ระบบยังพลาด [{m['label']}] เห็นเป็น {m['got'] or 'ไม่มีอะไร'} · {m['text']}")
    if r["added"] and not dry:
        print("เขียนสกอร์บอร์ดใหม่แล้ว — รัน python -m pytest แล้ว commit tests/blind/blind.tsv กับ static/blind_score.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
