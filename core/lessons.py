"""
core/lessons.py — คลังบทเรียนจากความผิดพลาดในอดีต กรองเหลือเฉพาะ "ความจริง"

เจ้าของโปรเจกต์: "ข้อมูลอดีตทั้งหมดที่เคยผิดพลาดมา แล้วเอามากรองความจริง
ข้อมูลบนโลกมีเยอะ แต่มีแค่ 0.1% เท่านั้นที่เป็นความหมาย"

ทุกครั้งที่แก้บั๊ก โปรเจกต์นี้เขียนเทสต์ที่เล่าว่า "เดิม…/เคย…" — ประวัติความผิดพลาดจึงกระจายอยู่ในเทสต์หลายร้อยไฟล์
ไฟล์นี้รวบรวมเรื่องเหล่านั้นด้วยกฎตายตัว (ไม่ใช้ AI ไม่เดา) แล้วกรองสามชั้น:
  1. มีหลักฐาน — เรื่องเล่าต้องผูกกับเทสต์ที่มีอยู่จริงในชุดทดสอบ (ข่าวลือ/ความจำ ไม่นับ)
  2. ไม่ซ้ำ — เรื่องเดียวกันที่เล่าหลายที่ นับครั้งเดียว
  3. จัดหมวด — ดูว่าระบบพลาดซ้ำที่ไหนบ่อย (ความปลอดภัยของผู้ใช้ · เงิน · ความเป็นส่วนตัว · ภาษา ...)
ผลลัพธ์คือ "แก่น" ที่เหลือ — สิ่งที่รู้แน่ว่าเคยผิดจริง และรู้แน่ว่าตอนนี้ถูกกันไว้แล้ว

ใช้: python scripts/lessons_report.py → docs/LESSONS.md
"""
import ast
import os
import re
from dataclasses import dataclass, field

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TESTS = os.path.join(ROOT, "tests")

# สัญญาณว่าเรื่องเล่าคือความผิดพลาดในอดีต (ไม่ใช่คำอธิบายทั่วไป)
PAST = re.compile(r"เดิม|เคย|previously|used to|\bwas broken\b|regression", re.I)

# หมวด — เรียงตามความสำคัญ: เรื่องหนึ่งอยู่หมวดแรกที่ตรง
THEMES = [
    ("safety",   "ความปลอดภัยของผู้ใช้ (วิกฤต · ฉุกเฉิน · สายด่วน)",
     r"วิกฤต|อยากตาย|ฆ่าตัว|ฉุกเฉิน|สายด่วน|1323|1669|crisis|suicid|ทำร้าย|ไม่หายใจ|emergency|hotline|ความรุนแรง|มิจฉา|scam|หลอกลวง|ยาเกิน"),
    ("privacy",  "ความเป็นส่วนตัวและความปลอดภัยของระบบ",
     r"ความลับ|รหัส|password|brute|spray|ล็อกอิน|login|2FA|XSS|CSP|ช่องโหว่|token|cookie|session|แอดมิน|admin|log|PDPA|ข้อมูลส่วนตัว|ปลอม|แทรก|inject"),
    ("money",    "เงิน · โควตา · เครดิต",
     r"โควตา|เครดิต|จ่ายเงิน|ชำระ|Stripe|402|quota|credit|paywall|คืนเงิน|หักเงิน"),
    ("stability", "ความเสถียร (ระบบล่ม · ช้า · ข้อมูลแปลก)",
     r"\b500\b|ล่ม|crash|ช้า|วินาที|timeout|หน่วยความจำ|memory|surrogate|ค้าง"),
    ("ai",       "คำตอบของ AI และสมการ",
     r"\bAI\b|Gemini|LLM|prompt|โมเดล|สมการ|ความเสี่ยง|risk"),
    ("language", "ภาษาและการแปล",
     r"ภาษา|แปล|i18n|lang|อังกฤษ|ญี่ปุ่น|จีน"),
    ("ui",       "หน้าเว็บและการใช้งาน",
     r"หน้าเว็บ|หน้าแรก|ปุ่ม|มือถือ|จอ|เบราว์เซอร์|iPhone|Android|คลิก|แตะ|CSS|ฟอนต์"),
]
OTHER = ("other", "อื่นๆ")


@dataclass
class Lesson:
    file: str                  # tests/test_x.py
    test: str                  # ชื่อฟังก์ชันเทสต์ หรือ "" ถ้าเป็นเรื่องเล่าระดับไฟล์
    story: str                 # ประโยคแรกที่เล่าความผิดพลาด
    theme: str = OTHER[0]
    proof: list = field(default_factory=list)   # เทสต์ที่กันเรื่องนี้ไว้ (ไฟล์::ฟังก์ชัน)


def _first_story(doc: str) -> str:
    """บรรทัดแรกที่มีคำบอกอดีต — ตัดให้สั้นพอเป็นหัวข้อ"""
    for line in doc.splitlines():
        line = line.strip(" -—•\t")
        if line and PAST.search(line):
            return re.sub(r"\s+", " ", line)[:220]
    return ""


def _theme(text: str) -> str:
    for key, _, pat in THEMES:
        if re.search(pat, text, re.I):
            return key
    return OTHER[0]


def _norm(story: str) -> str:
    return re.sub(r"[\W_]+", "", story.lower())[:80]


def mine(tests_dir: str = TESTS) -> list:
    """อ่านเทสต์ทุกไฟล์ → บทเรียนที่มีหลักฐาน ไม่ซ้ำ จัดหมวดแล้ว (เรียงตามไฟล์)"""
    seen, out = {}, []
    for name in sorted(os.listdir(tests_dir)):
        if not (name.startswith("test_") and name.endswith(".py")) or name == "test_lessons.py":   # เทสต์ของไฟล์นี้เอง ไม่ใช่บทเรียน
            continue
        path = os.path.join(tests_dir, name)
        try:
            tree = ast.parse(open(path, encoding="utf-8").read())
        except (OSError, SyntaxError, ValueError):
            continue
        rel = "tests/" + name
        tests = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_")]
        if not tests:                                      # ไม่มีเทสต์ = ไม่มีหลักฐาน → ไม่นับ
            continue
        found = []
        mod_doc = ast.get_docstring(tree) or ""
        if _first_story(mod_doc):
            found.append(("", _first_story(mod_doc), mod_doc, [rel + "::" + t.name for t in tests]))
        for t in tests:
            doc = ast.get_docstring(t) or ""
            if _first_story(doc):
                found.append((t.name, _first_story(doc), doc, [rel + "::" + t.name]))
        for test, story, doc, proof in found:
            key = _norm(story)
            if key in seen:                                # เล่าซ้ำ → เพิ่มหลักฐานให้เรื่องเดิม
                seen[key].proof.extend(p for p in proof if p not in seen[key].proof)
                continue
            lesson = Lesson(rel, test, story, _theme(story + " " + doc + " " + name), list(proof))
            seen[key] = lesson
            out.append(lesson)
    return out


def summary(lessons: list) -> dict:
    """จำนวนบทเรียนต่อหมวด เรียงมากไปน้อย — บอกว่าระบบเคยพลาดซ้ำที่ไหนบ่อย"""
    count = {}
    for l in lessons:
        count[l.theme] = count.get(l.theme, 0) + 1
    return dict(sorted(count.items(), key=lambda kv: -kv[1]))


def theme_label(key: str) -> str:
    for k, label, _ in THEMES:
        if k == key:
            return label
    return OTHER[1]


def report(lessons: list) -> str:
    """docs/LESSONS.md — แก่นที่กรองแล้ว: หมวดละหัวข้อ พร้อมเทสต์ที่กันไว้"""
    total_proof = sum(len(l.proof) for l in lessons)
    lines = [
        "# บทเรียนจากความผิดพลาด (กรองแล้ว)",
        "",
        "สร้างอัตโนมัติจาก `core/lessons.py` — อย่าแก้ไฟล์นี้ด้วยมือ · สร้างใหม่: `python scripts/lessons_report.py`",
        "",
        "ทุกข้อในนี้ผ่านการกรองสามชั้น: **เคยผิดจริง** (เล่าไว้ในเทสต์) · **มีหลักฐาน** (เทสต์ยังอยู่และรันทุกครั้ง) · **ไม่ซ้ำ**",
        "",
        f"รวม **{len(lessons)} บทเรียน** · กันไว้ด้วยเทสต์ {total_proof} ตัว",
        "",
        "## ระบบเคยพลาดตรงไหนบ่อย",
        "",
        "| หมวด | จำนวน |",
        "|---|---:|",
    ]
    for key, n in summary(lessons).items():
        lines.append(f"| {theme_label(key)} | {n} |")
    for key, n in summary(lessons).items():
        lines += ["", f"## {theme_label(key)} ({n})", ""]
        for l in lessons:
            if l.theme == key:
                where = f"`{l.file}`" + (f" · `{l.test}`" if l.test else "")
                lines.append(f"- {l.story} — {where}")
    return "\n".join(lines) + "\n"
