"""พี่คิง 30 ธ.ค.: "ก่อนตอบจะมีความคิด AI ด้วย ข้อนี้พี่แก้ไปหลายครั้งมาก"
ต้นเหตุ: สตรีม /run ส่งคำตอบร่างจากสมการ (event draft) มาก่อน แล้วหน้าเว็บโชว์มันเหมือนคำตอบจริง
จากนั้นคำตอบของ AI มาแทนที่ด้วยถ้อยคำอื่น คนอ่านจึงเห็นสองคำตอบ · ร่างยังเก็บไว้ใช้ตอนสายหลุดเท่านั้น
เรื่องด่วน (สายด่วน คำเตือน) ไปทาง fast path ที่ตอบทันที ไม่ผ่านร่างนี้"""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
JS = (ROOT / "static" / "app.js").read_text(encoding="utf-8")
APP = (ROOT / "app.py").read_text(encoding="utf-8")


def test_draft_is_kept_but_never_shown_while_waiting():
    line = next(ln for ln in JS.splitlines() if "ev === 'draft'" in ln)
    assert "show()" not in line and "draft = " in line
    assert "if(!text && draft) text = draft;" in JS            # สายหลุด: ยังได้คำตอบจากสมการ


def test_danger_still_answers_at_once_without_the_draft():
    i = APP.index("fast_path = bool(kernel_compose) and (")
    assert '"crisis", "danger"' in APP[i:i + 400]
    assert "if not fast_path and kernel_compose and _progress.wants_draft():" in APP


def test_steps_show_people_words_not_file_names():
    assert "'ln mono'" not in JS and "Live.STEP[x.k][1]" not in JS
    for code in ("engine_bridge · ", "person_reading · ", "decision engine · "):
        assert code not in APP
    assert "function liveNote(" in JS


NODE = shutil.which("node")


@pytest.mark.skipif(not NODE, reason="ไม่มี node")
def test_single_asterisks_and_inline_steps_render_cleanly():
    src = "\n".join(re.search(p, JS, re.S).group(0) for p in (
        r"function esc\(.*?\n", r"function fmt\(t\).*?\n", r"function splitSteps\(ln\)\{.*?\n\}", r"function fmtReply\(t\)\{.*?\n\}"))
    probe = src + r"""
var a = fmtReply('*ได้อะไร:* ใจเย็นลง 1) แยกเรื่อง 2. คุยตรงๆ 3) จดไว้');
console.log(JSON.stringify(a));"""
    out = subprocess.run([NODE, "-e", probe], capture_output=True, text=True, timeout=30).stdout
    assert "<strong>ได้อะไร:</strong>" in out and "*" not in out
    assert out.count("<li>") == 3 and '<ol class=\\"steps\\">' in out
