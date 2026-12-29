"""แผงสมการขวามือ: ยังไม่ระบุสถานะ ต้องไม่โชว์ "Risk 0" จากสูตร E, R คู่กับ "Risk* 55" จากข้อความ

หน้าจอจริง: "หนี้บัตรเครดิต 50000 บาท ผ่อนไม่ไหวแล้ว" แผงขวาขึ้น Risk 0.5·0 + 0.5·0 = 0 แล้วตามด้วย Risk* 55
คนอ่านไม่รู้ว่าเชื่อตัวไหน — ทั้งที่ 0 มาจาก W ค่าเริ่มต้น ไม่ใช่สภาพจริงของผู้ใช้
"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest
from tests._front import front_page  # noqa: E402

HTML = front_page()


def _fn(name):
    i = HTML.index("function " + name + "(")
    depth, j = 0, HTML.index("{", i)
    for k in range(j, len(HTML)):
        depth += {"{": 1, "}": -1}.get(HTML[k], 0)
        if depth == 0:
            return HTML[i:k + 1]


@pytest.mark.skipif(not shutil.which("node"), reason="ต้องใช้ node")
def test_no_state_shows_only_text_risk():
    js = "\n".join(_fn(n) for n in ("esc", "num", "r1", "eqRow", "eqHTML"))
    js = "var EQ=[];function eqCatalog(){return ''};function _t(s,v){return v?s.replace(/\\{(\\w+)\\}/g,function(m,k){return v[k];}):s;};\n" + js + """
    var noState = eqHTML({inp: null, wl: 100, risk: 55, sentState: false});
    var withState = eqHTML({inp: {energy: 50, sleep_hours: 6, days_in_crisis: 0}, wl: 100, risk: 55, sentState: true});
    console.log(JSON.stringify([noState, withState]));"""
    out = subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout
    no_state, with_state = json.loads(out)
    assert "0.5·" not in no_state and "E, R" not in no_state       # ไม่มีสูตรที่ได้ 0 จากค่าเริ่มต้น
    assert "Risk*" not in no_state and "<b>55</b>" in no_state       # เหลือแถวเดียวคือความเสี่ยงจากข้อความ
    assert "0.5·" in with_state and "Risk*" in with_state            # ระบุสถานะแล้ว ยังเห็นสูตรครบเหมือนเดิม


@pytest.mark.skipif(not shutil.which("node"), reason="ต้องใช้ node")
def test_panel_speaks_plain_language_first():
    """เจ้าของโปรเจกต์: สูตร W · E, R · ⌊⌋ ทำให้คนทั่วไปเข้าถึงยาก → สรุปเป็นคำก่อน สูตรพับไว้ใน "ดูวิธีคำนวณ" """
    js = "\n".join(_fn(n) for n in ("esc", "num", "r1", "eqRow", "eqHTML", "riskWord", "ariyaHTML", "maggaHTML", "shareRowHTML", "plainHTML", "eqStrip"))
    js = "var EQ=[];function eqCatalog(){return ''};function _t(s,v){return v?s.replace(/\\{(\\w+)\\}/g,function(m,k){return v[k];}):s;};\n" + js + """
    var t = {inp: null, wl: 100, risk: 55, sentState: false};
    console.log(JSON.stringify([plainHTML(t), eqStrip(t), plainHTML({inp: null, wl: 100, risk: 90, sentState: false})]));"""
    out = subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout
    panel, strip, high = json.loads(out)
    head, more = panel.split('<details class="eq-more">')
    assert "ความเสี่ยงตอนนี้" in head and "ยังรับมือได้" in head and "คุณเลือกเองเสมอ" in head
    assert "W" not in head.replace("width", "") and "0.5" not in head and "max(" not in head   # ไม่มีสูตรก่อนกดดู
    assert "ดูวิธีคำนวณ" in more and "max(1" in more                                         # สูตรเต็มยังอยู่ครบ
    assert "W " not in strip and "Risk " not in strip and "ยังรับมือได้" in strip
    assert "ต้องดูแลด่วน" in high


@pytest.mark.skipif(not shutil.which("node"), reason="ต้องใช้ node")
def test_share_and_delete_are_in_the_panel_people_open():
    """ปุ่มแชร์เคยอยู่ในแผงที่ไม่มีใครเรียกใช้ จึงหายจากหน้าแชตตั้งแต่ 3 ต.ค. โดยไม่มีเทสต์ไหนแดง"""
    js = "\n".join(_fn(n) for n in ("esc", "num", "r1", "eqRow", "eqHTML", "riskWord", "ariyaHTML", "maggaHTML",
                                    "reportLinkHTML", "shareRowHTML", "plainHTML"))
    warn = HTML[HTML.index("var SHARE_WARN = "):].split("\n")[0]
    js = ("var EQ=[],Auth={loggedIn:false},KEYS={mine:'k',dead:false},ReportKeys={get:function(i){return KEYS[i]||'';},gone:function(i){return KEYS[i]===false;}};"
          "function eqCatalog(){return ''};function _t(s){return s;};\n" + warn + "\n" + js + """
    var t = {inp: null, wl: 100, risk: 10, sentState: false};
    var w = function(o){ return plainHTML(Object.assign({}, t, o)); };
    console.log(JSON.stringify([w({share: 'tok"<'}), w({share: 'tok', report: 'mine'}), w({report: 'other'}), w({}), w({share: 'tok', report: 'dead'}), w({report: 'dead'})]));""")
    out = subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout
    fresh, shared, other, none, again, dead = (p.split('<details class="eq-more">')[1] for p in json.loads(out))
    assert fresh.index("ใครมีลิงก์จะอ่านได้ทั้งคำถามและคำตอบนี้") < fresh.index('data-act="share"')      # คำเตือนมาก่อนปุ่ม
    assert 'data-token="tok&quot;&lt;"' in fresh and "report-del" not in fresh
    assert 'href="/report/mine"' in shared and 'data-act="report-del"' in shared and 'data-act="share"' not in shared
    assert 'href="/report/other"' in other and "report-del" not in other       # ไม่มีกุญแจและไม่ล็อกอิน = ลบไม่ได้ ไม่โชว์ปุ่ม
    assert "eq-share" not in none
    # ลบจากหน้ารายงานแล้ว แผงในแชตต้องไม่โชว์ลิงก์ที่เปิดไม่ได้ — แชร์ใหม่ได้ถ้ายังมีสิทธิ์แชร์
    assert "/report/dead" not in again and 'data-act="share"' in again
    assert "eq-share" not in dead


def test_report_page_leaves_a_mark_the_chat_panel_can_read():
    """หน้ารายงานแก้ประวัติแชทไม่ได้ จึงฝากเครื่องหมาย "ลบแล้ว" ไว้ในที่เดียวกับกุญแจ"""
    from pathlib import Path
    report = (Path(__file__).resolve().parents[1] / "static" / "report.html").read_text(encoding="utf-8")
    assert "o[rid] = false; localStorage.setItem('kd-report-keys'" in report
    assert "return this.all()[id] === false;" in HTML
