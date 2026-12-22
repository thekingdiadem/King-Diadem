"""เส้นเชื่อมในแผนผัง (scripts/build_system_map.ref_edges) ค้นเร็วขึ้นได้ แต่ต้องได้เส้นเท่าเดิม

เดิมค้นชื่อทุกไฟล์ในเนื้อทุกไฟล์ กินแรงเครื่อง 13 วินาที และบนเซิร์ฟเวอร์จริงนานเกือบ 2 นาที
ตอนนี้ดูก่อนว่าคำในชื่อไฟล์โผล่ในข้อความไหม แล้วค่อยค้นด้วยกฎเดิม"""
import os
import re

from scripts import build_system_map as sm

FILES = {
    "app.py": "x = 'static/a.js'  # core/one.py",
    "core/one.py": "",
    "core/two-b.py": "",
    "docs/A.md": "ดู core/one.py และ two-b.py ส่วน xone.py กับ one.pyc ไม่ใช่ไฟล์นี้",
    "docs/B.md": "my-core/one.pyx · core/two-b.py-old · same.txt",
    "docs/ก ข.md": "อ่านต่อที่ docs/แผน งาน.md",
    "docs/แผน งาน.md": "`docs/A.md` .env.example",
    ".env.example": "",
    "a/same.txt": "",
    "b/same.txt": "a/same.txt",
    "static/a.js": "load('b.css'); import '../core/README.md'",
    "static/b.css": "",
    "core/README.md": "README.md",
    "tool.sh": 'python - <<E\nROOT / "core" / "one.py"\nE',
}


def _slow(files, mods, live):
    """วิธีเดิม: ทุกไฟล์คูณทุกไฟล์"""
    names = [os.path.basename(f) for f in files]
    out = set()
    for src in files:
        if not src.endswith(sm._TEXT_EXT):
            continue
        txt = sm._JOIN_RE.sub("/", open(os.path.join(sm.ROOT, src), encoding="utf-8").read())
        web = sm._web(src) or (src in live and src.endswith(".py"))
        for tgt in files:
            b = os.path.basename(tgt)
            hit = re.search(r"(?<![\w-])" + re.escape(tgt) + r"(?![\w-])", txt)
            if not hit and names.count(b) == 1 and b not in sm._GENERIC:
                hit = re.search(r"(?<![\w.-])" + re.escape(b) + r"(?![\w-])", txt)
            if hit and tgt != src:
                out.add((src, tgt, 1 if web and (tgt.startswith("static/") or sm._web(tgt)) and not src.endswith(".md") else 2))
    return out


def test_fast_search_finds_exactly_the_same_edges(tmp_path, monkeypatch):
    for f, text in FILES.items():
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / f).write_text(text, encoding="utf-8")
    monkeypatch.setattr(sm, "ROOT", str(tmp_path))
    files = sorted(FILES)
    got = sm.ref_edges(files, sm.module_map(files), {"app.py"})
    assert got == _slow(files, {}, {"app.py"})
    pairs = {(a, b) for a, b, _ in got}
    assert {("docs/A.md", "core/one.py"), ("docs/A.md", "core/two-b.py"), ("docs/ก ข.md", "docs/แผน งาน.md"),
            ("tool.sh", "core/one.py"), ("docs/แผน งาน.md", ".env.example"), ("b/same.txt", "a/same.txt")} <= pairs
    assert not [p for p in pairs if p[0] == "docs/B.md"]


def test_only_files_whose_words_appear_are_searched():
    """กันถอยกลับไปค้นทุกไฟล์คูณทุกไฟล์: คำที่เลือกเป็นตัวแทนต้องไม่ซ้ำกันจนต้องค้นเกือบทั้ง repo"""
    files = sm.tracked()
    by, bare = sm._by_word(files)
    assert sum(len(v) for v in by.values()) + len(bare) == len(files)
    assert not bare and sum(1 for v in by.values() if len(v) == 1) > len(files) * 0.6
