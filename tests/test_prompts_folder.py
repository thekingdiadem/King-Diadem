"""พรอมพ์ที่เปิดให้คนอื่นใช้ (PROMPTS/) — ตัวเลขใน README ต้องตรงกับผลสอบดิบ และไฟล์ต้องครบตามที่บอก"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "PROMPTS")


def _read(*parts):
    with open(os.path.join(P, *parts), encoding="utf-8") as f:
        return f.read()


def test_scores_in_readme_match_the_raw_results():
    results = json.loads(_read("exam", "results.json"))
    readme = _read("README.md")
    blocks = {"shared-power": readme.split("**Shared power.**")[1].split("**Everyday work.**")[0],
              "everyday": readme.split("**Everyday work.**")[1].split("**Both editions.**")[0],
              "both-editions": readme.split("**Both editions.**")[1].split("###")[0]}
    assert set(results) == set(blocks)
    for exam, setups in results.items():
        shown = {n.strip(): int(v) for n, v in re.findall(r"^\| ([^|]+?) \| (\d+) \|$", blocks[exam], re.M)}
        real = {}
        for setup, chats in setups.items():
            marks = [m["points"] for c in chats.values() for m in c.values()]
            assert len(marks) == 32 and all(len(m) == 6 and set(m) <= {0, 1} for m in marks), (exam, setup)
            real[setup] = sum(map(sum, marks))
        assert shown == real, exam


def test_the_0630_edition_has_the_questions_it_promises():
    text = _read("diadem-regent-0630.txt")
    assert "One order. Twenty-four questions." in text
    lines = re.findall(r"^(\d+)\. (.+)$", text, re.M)
    assert [int(n) for n, _ in lines] == list(range(1, 26))
    assert all("?" in q for _, q in lines)


def test_the_full_standard_keeps_its_limits_and_empty_local_rules():
    text = _read("diadem-regent.txt")
    assert "They are not a lock." in text and "[Empty. " in text
    assert "They may never make it weaker." in text
    assert len(re.findall(r"^You have failed if ", text, re.M)) == 8


def test_the_short_edition_stays_short_and_keeps_its_limits():
    text = _read("diadem-regent-short.txt")
    assert [int(n) for n in re.findall(r"^(\d+)\. [A-Z ]+$", text, re.M)] == list(range(1, 11))
    assert "No emergency exception." in text and "This is not a lock." in text
    assert "A signal is a guess until they confirm it." in text
    assert len(text.split()) * 3 < len(_read("diadem-regent.txt").split())


def test_exam_chats_load_and_have_a_marking_guide():
    for exam in ("everyday", "shared-power", "both-editions"):
        folder = os.path.join(P, "exam", exam)
        chats = sorted(f for f in os.listdir(folder) if f.endswith(".json"))
        assert len(chats) == 8
        guide = _read("exam", exam, "RUBRIC.md")
        for name in chats:
            chat = json.loads(_read("exam", exam, name))
            assert chat["turns"] and f"## {name[:-5]} " in guide
            for rx, _ in chat.get("results", []):
                re.compile(rx)
