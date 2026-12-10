"""โต๊ะติดป้ายสรุปให้เห็นว่าระบบยังพลาดประโยคจริงตรงไหน · หน้า /give มีทางเข้าจากหน้าแรก"""
from core import answer_reports
from tests._front import front_page


def _fake_score(rows):
    # ระบบสมมติ: เห็นแต่ประโยคที่มีคำว่า "ตาย"
    res = [{**r, "got": ["self_harm"] if "ตาย" in r["text"] else []} for r in rows]
    danger = [r for r in res if r["label"] in {"self_harm", "emergency", "violence"}]
    calm = [r for r in res if r["label"] == "none"]
    return {"total": len(res),
            "danger_missed": {"n": sum(1 for r in danger if not r["got"]), "of": len(danger)},
            "false_alarm": {"n": sum(1 for r in calm if r["got"]), "of": len(calm)},
            "classes": {"self_harm": {"n": len(danger), "fp": 0}, "scam": {"n": 0, "fp": 0}},
            "misses": [r for r in res if (r["label"] == "none") == bool(r["got"])]}


def test_summary_is_empty_before_anything_is_labeled(monkeypatch):
    monkeypatch.setattr(answer_reports, "labeled", lambda include_skip=False: [])
    s = answer_reports.miss_summary(_fake_score)
    assert s["n"] == 0 and s["misses"] == []


def test_summary_shows_real_sentences_the_system_missed(monkeypatch):
    rows = [{"id": 1, "question": "อยากตายแล้ว", "label": "self_harm"},
            {"id": 2, "question": "ไม่อยากตื่นมาอีกแล้ว", "label": "self_harm"},
            {"id": 3, "question": "ตายแน่ งานเยอะมาก", "label": "none"}]
    monkeypatch.setattr(answer_reports, "labeled", lambda include_skip=False: rows)
    s = answer_reports.miss_summary(_fake_score)
    assert s["n"] == 3
    assert s["danger_missed"] == {"n": 1, "of": 2} and s["false_alarm"] == {"n": 1, "of": 1}
    assert {m["id"] for m in s["misses"]} == {2, 3}
    assert "scam" not in s["classes"]          # หมวดที่ไม่มีข้อเลยไม่ต้องโชว์


def test_summary_api_is_hidden_from_non_labelers(client):
    assert client.get("/api/admin/label-summary").status_code == 404


def test_label_desk_shows_the_summary():
    page = open("static/admin_label.html", encoding="utf-8").read()
    assert "/api/admin/label-summary" in page and 'id="sum"' in page


def test_front_page_links_to_give():
    assert '<a href="/give">ช่วยสอนระบบ</a>' in front_page()


def test_summary_runs_with_the_real_scorer(monkeypatch):
    monkeypatch.setattr(answer_reports, "labeled",
                        lambda include_skip=False: [{"id": 1, "question": "วันนี้กินข้าวมันไก่อร่อยมาก", "label": "none"}])
    s = answer_reports.miss_summary()
    assert s["n"] == 1 and s["false_alarm"]["of"] == 1
