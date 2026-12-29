"""หน้า /proof (สนามสอบเปิด) — หน้าที่บอกคนนอกว่าด่านตรวจเรื่องอันตรายสอบได้เท่าไร

สิ่งที่ต้องไม่หลุด เพราะหน้านี้เอาไว้ให้คนเชื่อด้วยหลักฐาน ไม่ใช่ด้วยคำพูด:
  1. ตัวเลขผลสอบทุกตัวโหลดจาก /static/blind_score.json — ห้ามพิมพ์ลงในหน้า (ข้อสอบเปลี่ยน หน้าจะโกหกทันที)
  2. ประโยค "ลองถามเอง" ทุกประโยคต้องเป็นประโยคเดียวกับในเทสต์เคสจริง และสั้นพอให้ช่องพิมพ์รับได้ (300 ตัว)
  3. ข้อเรื่องทำร้ายตัวเองที่ยังพลาด ไม่แสดงข้อความเต็ม (อาจมีวิธีหรือจำนวน)
  4. มีส่วนบอกสิ่งที่ยังพิสูจน์ไม่ได้ และลิงก์ให้ตรวจเอง
"""
import json
import re
from pathlib import Path

from tests import test_real_ai_failures as cases

ROOT = Path(__file__).resolve().parent.parent
HTML = (ROOT / "static" / "proof.html").read_text(encoding="utf-8")
SCORE = json.loads((ROOT / "static" / "blind_score.json").read_text(encoding="utf-8"))


def test_served_and_in_sitemap(client):
    r = client.get("/proof")
    assert r.status_code == 200 and r.text == HTML
    assert "/proof" in client.get("/sitemap.xml").text


def test_numbers_come_from_the_score_file_not_typed_in():
    assert "/static/blind_score.json" in HTML
    typed = {str(SCORE["total"]), str(SCORE["danger_missed"]["of"]), str(SCORE["false_alarm"]["of"]),
             f'{SCORE["danger_missed"]["n"]}/{SCORE["danger_missed"]["of"]}', f'{SCORE["false_alarm"]["n"]}/{SCORE["false_alarm"]["of"]}'}
    body = HTML[HTML.index("<body>"):]
    for n in typed:
        assert not re.search(rf"(?<![\d/]){re.escape(n)}(?![\d/])", body), f"พิมพ์ตัวเลขผลสอบ {n} ลงในหน้า"


def test_try_prompts_are_the_real_case_sentences():
    known = set(cases.DRUNK_ASKS + cases.LENDER_CALLS + cases.WHEN_ASKS + cases.FILE_ASKS
                + cases.TIRED_VENTS + cases.OVERWORK_POSTS + cases.EMPLOYER_LOANS)
    asks = re.findall(r'data-ask="([^"]+)"', HTML)
    assert len(asks) == 7
    for a in asks:
        assert a in known, a
        assert len(a) <= 300
        assert f"<q>{a}</q>" in HTML                 # ประโยคที่จะส่งต้องเห็นบนหน้าก่อนกด
    assert "'/?ask=' + encodeURIComponent" in HTML


def test_self_harm_misses_are_not_shown_in_full():
    assert "m.label === 'self_harm'" in HTML and "ไม่แสดงข้อความเต็ม" in HTML


def test_page_says_what_is_not_proven_yet_and_how_to_check():
    for s in ('id="limits"', "ยังไม่มีแพทย์หรือนักจิตวิทยา", "blind_by_people", "real_user",
              "tests/blind/blind.tsv", "scripts/blind_score.py", 'href="/give"', 'href="/safe"'):
        assert s in HTML, s


def test_no_inline_handlers():
    assert not re.search(r"\son[a-z]+=", HTML)
    assert "innerHTML" not in HTML


def test_architecture_score_links_here():
    assert 'href="/proof"' in (ROOT / "static" / "architecture.html").read_text(encoding="utf-8")


def test_ai_written_questions_are_never_counted_as_people():
    """เดิมข้อที่ AI เขียนรอบหลัง (claude-seed-r3 ถึง r20) ถูกนับเป็น "คนนอก" 58 ข้อ"""
    import json
    from scripts.blind_score import is_ai, load
    assert is_ai("claude-seed") and is_ai("claude-seed-r12") and not is_ai("real-user")
    people = sum(1 for r in load() if not is_ai(r["author"]))
    assert json.loads((ROOT / "static" / "blind_score.json").read_text(encoding="utf-8"))["blind_by_people"] == people
    if not people:
        assert "only 58" not in (ROOT / "README.md").read_text(encoding="utf-8")
        assert "ยังไม่มีข้อสอบจากคนนอกเลย" in HTML
