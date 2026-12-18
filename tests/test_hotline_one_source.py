"""เบอร์ช่วยเหลือ: แก้ที่ core/hotlines.py ที่เดียว แล้วทั้งระบบเปลี่ยนตาม

เดิม 1669 และ 1323 ถูกพิมพ์ซ้ำเองในคำตอบ คำสั่งถึง AI และตัวตรวจคำตอบราว 40 ไฟล์
ถ้าวันหนึ่งเบอร์เปลี่ยน ต้องไล่แก้หลายร้อยจุด พลาดจุดเดียวผู้ใช้ได้เบอร์เก่า
และที่อันตรายกว่า: ตัวตรวจคำตอบ (เช่น "คำตอบนี้มีเบอร์ช่วยเหลือแล้วหรือยัง") จะมองไม่เห็นเบอร์ใหม่

เทสต์นี้มีสองชั้น
1. อ่านโค้ดทุกไฟล์: ห้ามพิมพ์เลขเองในข้อความ ต้อง import EMS_TH / MENTAL_TH จาก core/hotlines.py
2. ลองเปลี่ยนเลขในทะเบียนจริง (ใน process แยก) แล้วดูว่าคำตอบและตัวตรวจเปลี่ยนตามทั้งหมด
"""
from __future__ import annotations

import ast
import io
import re
import subprocess
import sys
import textwrap
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# เลขที่เฝ้าอยู่ → ชื่อค่าคงที่ใน core/hotlines.py (เพิ่มเบอร์อื่นได้ที่นี่เมื่อย้ายเสร็จ)
TRACKED = {"1669": "EMS_TH", "1323": "MENTAL_TH"}
NUM = re.compile(r"(?<![\d-])(" + "|".join(TRACKED) + r")(?!\d)")

# regex ที่อ่าน "สิ่งที่ผู้ใช้พิมพ์" เก็บเลขเดิมไว้โดยตั้งใจ: คนยังพิมพ์ "1669 โทรไม่ติด" แม้วันหนึ่งเบอร์จะเปลี่ยน
# นับเป็นจำนวน raw string ต่อไฟล์ — เพิ่ม regex แบบนี้ใหม่ต้องมาแก้ตัวเลขที่นี่พร้อมเหตุผล
INPUT_PATTERNS = {
    "core/kernel_voice.py": 2,   # _SOS และ line_busy: "1669 โทรไม่ติด"
    "core/lang_signals.py": 1,   # ข้อความสั้นมาก "1669" เดี่ยวๆ = ขอความช่วยเหลือ
    "core/lessons.py": 1,        # จัดหมวดบทเรียนของโปรเจกต์ (ข้อความภายใน)
}
SKIP_DIRS = {"tests", "node_modules", "android", "venv", ".venv"}
# ไฟล์ที่ต้องมีสำเนาเลขของตัวเองโดยตั้งใจ — test_deliberate_copies_match_the_registry ตรวจว่ายังตรงกับทะเบียน
DELIBERATE_COPIES = {
    "core/last_resort.py",   # ด่านสุดท้ายเมื่อทุกอย่างพัง ห้าม import อะไรของระบบ (tests/test_last_resort.py)
}


def _py_files():
    for p in sorted(ROOT.rglob("*.py")):
        rel = p.relative_to(ROOT)
        if rel.parts[0] in SKIP_DIRS or any(part.startswith(".") for part in rel.parts):
            continue
        if rel.as_posix() == "core/hotlines.py" or rel.as_posix() in DELIBERATE_COPIES:
            continue
        yield p, rel.as_posix()


def _docstring_lines(tree) -> set[int]:
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and n.body:
            b = n.body[0]
            if isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant) and isinstance(b.value.value, str):
                out.add(b.lineno)
    return out


def _hardcoded(src: str):
    """(บรรทัด, เป็น raw string ไหม, ตัวอย่าง) ของทุกข้อความในโค้ดที่พิมพ์เลขเอง · ข้ามคอมเมนต์และ docstring"""
    docs = _docstring_lines(ast.parse(src))
    string_types = {tokenize.STRING, getattr(tokenize, "FSTRING_MIDDLE", tokenize.STRING)}
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        if t.type not in string_types or not NUM.search(t.string):
            continue
        if t.type == tokenize.STRING:
            prefix = re.match(r"[A-Za-z]*", t.string).group().lower()
            if t.start[0] in docs and t.string[len(prefix):].startswith(('"""', "'''")):
                continue
            yield t.start[0], "r" in prefix, t.string
        else:
            yield t.start[0], False, t.string


def test_no_file_types_the_hotline_numbers_itself():
    bad, raw_count = [], {}
    for path, rel in _py_files():
        for line, is_raw, text in _hardcoded(path.read_text(encoding="utf-8")):
            if is_raw:
                raw_count[rel] = raw_count.get(rel, 0) + 1
            else:
                n = NUM.search(text).group(1)
                bad.append(f"{rel}:{line}  พิมพ์ {n} เอง → ใช้ {{{TRACKED[n]}}} (from core.hotlines import {TRACKED[n]})")
    for rel, n in raw_count.items():
        if n != INPUT_PATTERNS.get(rel, 0):
            bad.append(f"{rel}: regex ที่มีเลขเอง {n} ชุด (อนุญาต {INPUT_PATTERNS.get(rel, 0)}) — "
                       f"ถ้าอ่านคำตอบของระบบ ใช้ fr\"...{{{'EMS_TH'}}}...\" · ถ้าอ่านสิ่งที่ผู้ใช้พิมพ์ เพิ่มใน INPUT_PATTERNS พร้อมเหตุผล")
    for rel, n in INPUT_PATTERNS.items():
        if rel not in raw_count:
            bad.append(f"{rel}: INPUT_PATTERNS บอกว่ามี {n} ชุด แต่ไม่เจอแล้ว — ลบออกจากรายการ")
    assert not bad, "เบอร์ช่วยเหลือต้องมาจาก core/hotlines.py ที่เดียว:\n" + "\n".join(bad)


def test_registry_constants_are_the_registry_entries():
    from core import hotlines as hl
    assert hl.th(hl.EMS_TH).kind == "emergency"
    assert hl.th(hl.MENTAL_TH).kind == "mental"


def test_deliberate_copies_match_the_registry():
    """เปลี่ยนเลขในทะเบียนแล้ว ไฟล์ที่ถือสำเนาเองต้องแก้ตาม — เทสต์นี้ชี้ให้เห็นทันที"""
    from core import hotlines as hl
    for rel in DELIBERATE_COPIES:
        src = (ROOT / rel).read_text(encoding="utf-8")
        for name in TRACKED.values():
            value = getattr(hl, name)
            assert re.search(rf"(?<!\d){re.escape(value)}(?!\d)", src), \
                f"{rel} ยังไม่มีเบอร์ {value} ({name}) ตามทะเบียน — แก้เลขในไฟล์นี้ด้วยมือ (ไฟล์นี้ห้าม import)"


def test_changing_the_number_in_one_place_changes_the_whole_system():
    """ลองเปลี่ยนเลขในทะเบียนเป็น 9669 / 9323 แล้วดูว่าคำตอบ คำสั่งถึง AI และตัวตรวจ ตามไปหมด"""
    script = textwrap.dedent(r'''
        import re, sys, types
        ROOT = sys.argv[1]
        sys.path.insert(0, ROOT)
        import core
        src = open(ROOT + "/core/hotlines.py", encoding="utf-8").read()
        for old, new in (('EMS_TH = "1669"', 'EMS_TH = "9669"'), ('MENTAL_TH = "1323"', 'MENTAL_TH = "9323"')):
            assert src.count(old) == 1, old
            src = src.replace(old, new)
        mod = types.ModuleType("core.hotlines")
        mod.__file__ = ROOT + "/core/hotlines.py"
        sys.modules["core.hotlines"] = mod
        exec(compile(src, mod.__file__, "exec"), mod.__dict__)
        core.hotlines = mod

        from core.kernel_voice import compose, _ANY_NUMBER, HOTLINE_EMS, HOTLINE_MENTAL
        from core.choice import _HELP
        from core.llm_gemini import _KEEP_PARA
        old = re.compile(r"(?<!\d)(?:1669|1323)(?!\d)")
        seen = ""
        # "1669 โทรไม่ติด": ผู้ใช้พิมพ์เลขเดิม ระบบยังจับได้ และตอบด้วยเลขใหม่
        for msg in ["มีดอยู่ในมือ จะกรีดแล้ว", "พ่อหมดสติ ไม่หายใจ", "I have the pills in my hand", "1669 โทรไม่ติด"]:
            reply = compose(msg)
            assert not old.search(reply), (msg, old.findall(reply), reply[:300])
            seen += reply
        assert "9669" in seen and "9323" in seen, seen[:500]
        assert (HOTLINE_EMS, HOTLINE_MENTAL) == ("9669", "9323")
        for rx in (_ANY_NUMBER, _HELP, _KEEP_PARA):
            assert rx.search("โทร 9323") and rx.search("โทร 9669"), rx.pattern[:80]
        print("ok")
    ''')
    r = subprocess.run([sys.executable, "-c", script, str(ROOT)], capture_output=True, text=True, timeout=300, cwd=ROOT)
    assert r.returncode == 0 and "ok" in r.stdout, r.stderr[-3000:]
