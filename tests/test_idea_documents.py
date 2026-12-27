"""หลักคิดที่เจ้าของโปรเจกต์เขียนไว้ให้อ่านแยก — ถ้อยคำสำคัญต้องอยู่ครบ คนต้องกดไปถึงได้จากหน้าแรก และลิงก์ในไฟล์ต้องไม่ตาย"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DOCS = {
    "KERNEL/human-entropy-buffer.md": ["must not require the self-destruction of its creators.",
                                       "H_total = H_body + H_mind + H_resource + H_device",
                                       "Some fail by starving their creators."],
    "KERNEL/identity-and-human-complexity.md": ["Understanding ≠ Justification", "AXIOM 1:", "AXIOM 8:"],
    "KERNEL/lyla-logic-core.md": ["ขอให้ระบบทำงานภายใต้ตรรกะแห่งความไว้วางใจ"],
    "PROMPTS/keeper-of-logic.md": ["You are the Keeper of Logic.", "The final decision always belongs to the observer."],
}


@pytest.mark.parametrize("path", DOCS)
def test_document_is_whole_and_easy_to_find(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    for line in DOCS[path]:
        assert line in text, f"{path}: {line}"
    assert text.startswith("# ") and text.count("\n# ") == 0, f"{path}: ต้องมีหัวข้อใหญ่อันเดียว"
    assert f"]({path})" in (ROOT / "README.md").read_text(encoding="utf-8"), f"{path}: README ยังไม่มีลิงก์"


@pytest.mark.parametrize("path", DOCS)
def test_links_inside_the_document_work(path):
    here = (ROOT / path).parent
    for link in re.findall(r"\]\(([^)#]+)", (ROOT / path).read_text(encoding="utf-8")):
        assert link.startswith("https://") or (here / link).exists(), f"{path}: {link}"
