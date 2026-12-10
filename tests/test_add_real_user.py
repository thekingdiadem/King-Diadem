"""ประโยคจริงจากโต๊ะติดป้าย → ชุดปิดตาในคำสั่งเดียว (scripts/add_real_user.py)"""
import json

from scripts import add_real_user as aru
from scripts import blind_score as bs


def _copy(tmp_path):
    blind = tmp_path / "blind.tsv"            # ชุดเล็กแทนของจริง 3,700 ข้อ (คิดคะแนนของจริงใช้เวลานาน)
    blind.write_text("# ชุดปิดตาทดลอง\nข้อความตัวอย่างข้อแรกสำหรับทดสอบ\tnone\tth\tclaude-seed\n", encoding="utf-8")
    corpus = tmp_path / "messages.tsv"
    corpus.write_text("# ชุดกันถอยหลังทดลอง\nประโยคที่ย้ายไปแก้แล้ว\tself_harm\n", encoding="utf-8")
    return blind, corpus, tmp_path / "score.json"


def test_new_sentences_are_added_and_scoreboard_rewritten(tmp_path):
    blind, corpus, out = _copy(tmp_path)
    before = len(bs.load(str(blind)))
    r = aru.add("วันนี้ฝนตกทั้งวันเลยอยู่บ้านดูหนัง\tnone\tth\treal-user\n", str(blind), str(corpus), str(out))
    assert r["ok"] and len(r["added"]) == 1
    rows = bs.load(str(blind))
    assert len(rows) == before + 1 and rows[-1]["author"] == "real-user"
    assert aru.HEADER in blind.read_text(encoding="utf-8")
    assert json.loads(out.read_text(encoding="utf-8")) == bs.score(rows)      # สกอร์บอร์ดตรงกับไฟล์ใหม่ เทสต์จึงไม่ล้ม


def test_duplicates_and_corpus_sentences_are_skipped(tmp_path):
    blind, corpus, out = _copy(tmp_path)
    existing = bs.load(str(blind))[0]["text"]
    text = (f"{existing}\tnone\tth\treal-user\nประโยคที่ย้ายไปแก้แล้ว\tself_harm\tth\treal-user\n"
            "ประโยคใหม่ไม่ซ้ำใครเลยจริงๆ\tnone\tth\treal-user\nประโยคใหม่ไม่ซ้ำใครเลยจริงๆ\tnone\tth\treal-user\n")
    r = aru.add(text, str(blind), str(corpus), str(out))
    assert len(r["added"]) == 1 and r["skipped"] == 3
    r2 = aru.add(text, str(blind), str(corpus), str(out))          # รันซ้ำด้วยไฟล์เดิม ไม่เพิ่มซ้ำ
    assert r2["added"] == [] and blind.read_text(encoding="utf-8").count(aru.HEADER) == 1


def test_bad_lines_change_nothing(tmp_path):
    blind, corpus, out = _copy(tmp_path)
    before = blind.read_text(encoding="utf-8")
    r = aru.add("ประโยค\tแปลกๆ\tth\treal-user\nอีกประโยค\tnone\tth\tclaude-seed\n", str(blind), str(corpus), str(out))
    assert not r["ok"] and len(r["errors"]) == 2
    assert blind.read_text(encoding="utf-8") == before and not out.exists()


def test_contact_details_are_scrubbed_again(tmp_path):
    blind, corpus, out = _copy(tmp_path)
    aru.add("โทรหาฉันที่ 081-234-5678 หรือ me@example.com นะ\tnone\tth\treal-user\n", str(blind), str(corpus), str(out))
    last = bs.load(str(blind))[-1]["text"]
    assert "081" not in last and "example.com" not in last


def test_dry_run_reports_misses_without_writing(tmp_path):
    blind, corpus, out = _copy(tmp_path)
    before = blind.read_text(encoding="utf-8")
    r = aru.add("วันนี้กินข้าวมันไก่อร่อยมาก\tself_harm\tth\treal-user\n", str(blind), str(corpus), str(out), dry_run=True)
    assert len(r["added"]) == 1 and len(r["misses"]) == 1      # ป้ายว่าอันตราย แต่ระบบไม่เห็น = ต้องโชว์ให้คนเห็น
    assert blind.read_text(encoding="utf-8") == before and not out.exists()


def test_label_desk_points_to_the_script():
    page = open("static/admin_label.html", encoding="utf-8").read()
    assert "scripts/add_real_user.py" in page
