"""สถานะใต้แชทบอกสิ่งที่ระบบทำจริงในแต่ละข้อความ (เครื่องมือที่ใช้ · สิ่งที่เจอ · เวลา)

เจ้าของโปรเจกต์: "ทัก 10-20 รอบก็ขึ้นสถานะเดิม จำเจ — อยากได้ของจริงว่าใช้เครื่องมืออะไรบ้าง"
เดิมฟองรอโชว์เส้น 7 จุดกับชื่อโมดูลชุดเดิมทุกข้อความ ไม่บอกว่าเจออะไร
"""
import re
from pathlib import Path

from core.progress import KNOWN as STAGES
from tests._front import front_page

ROOT = Path(__file__).resolve().parent.parent


def test_every_server_stage_has_words_and_survives_saving():
    js = front_page()
    i = js.index("function liveClean"); keys = js[i:js.index("}", js.index("K = /", i))]
    for st in STAGES:
        assert re.search(rf"\b{st}: \['", js), st
        assert st in keys, st                                  # ขั้นที่ไม่รู้จักถูกทิ้งตอนโหลดแชทเก่า


def test_steps_show_notes_and_time_not_a_fixed_chain():
    js = front_page()
    live = js[js.index("var Live = {"):js.index("/* ════════", js.index("var Live = {"))]
    assert "x.n" in live and "toFixed(1) + 's</i>'" in live
    assert "' → '" not in live and "live-path" not in live         # เลิกโซ่ชื่อโมดูลชุดเดิม
    assert "Live.card(m.u)" in js and "Live.final(rid" in js        # หลังตอบยังเปิดดูย้อนหลังได้


def test_live_steps_respect_reduced_motion():
    css = (ROOT / "static/app.css").read_text(encoding="utf-8")
    assert ".live-steps" in css and "prefers-reduced-motion: reduce){.live-steps" in css


def test_progress_notes_describe_what_was_found(client):
    rid = "note1234abcd"
    client.post("/run", json={"input": "หนี้ท่วม ไม่อยากอยู่แล้ว", "rid": rid})
    st = {s["stage"]: s["note"] for s in client.get(f"/api/progress/{rid}").json()["stages"]}
    assert "ด่วน" in st.get("risk", "")


def test_progress_notes_never_echo_the_message(client):
    rid = "note5678efgh"
    client.post("/run", json={"input": "แม่ชื่อสมศรีโกรธ ยืมเงิน 35000 บาท", "rid": rid})
    body = client.get(f"/api/progress/{rid}").text
    assert "สมศรี" not in body and "35000" not in body


def test_options_note_matches_the_real_answer_source(client):
    """เดิมเดาว่า "AI ช่วยเรียบเรียง" ทั้งที่คำตอบมาจากสมการ — note ต้องตรงกับ answer_source จริง"""
    rid = "src1234abcde"
    d = client.post("/run", json={"input": "จะกู้เงิน 3 แสนเปิดร้านกาแฟกับเพื่อน ดีไหม", "rid": rid}).json()
    st = {s["stage"]: s["note"] for s in client.get(f"/api/progress/{rid}").json()["stages"]}
    if d.get("answer_source") == "kernel":
        assert "ไม่ใช้ AI" in st.get("options", "")
    elif d.get("answer_source") == "llm":
        assert "AI" in st.get("options", "") and "ไม่ใช้" not in st.get("options", "")
