"""ตัวเลขสดหน้า "ระบบ" — นับไว้ล่วงหน้าตอนเปิดเซิร์ฟเวอร์ ไม่ให้คนแรกรอ 10+ วินาที"""
import shutil
import subprocess
from pathlib import Path

import pytest

SRC = Path("app.py").read_text(encoding="utf-8")


def test_live_map_prewarmed_in_background_on_startup():
    life = SRC[SRC.index("async def _lifespan("):SRC.index("def _prewarm_live_map(")]
    assert "_prewarm_live_map" in life and "daemon=True" in life
    assert life.index("Thread(") < life.index("yield")
    pw = SRC[SRC.index("def _prewarm_live_map("):][:300]
    assert "_build_live_map()" in pw and "except Exception" in pw
    # คนแรกหลัง deploy เคยรอ 21.6 วินาที ส่วนหนึ่งเพราะงานนับไฟล์แย่งแรงเครื่อง (22 ธ.ค.) — ต้องรอให้ว่างก่อนนับ
    assert "_fair.wait_quiet(" in pw and pw.index("wait_quiet(") < pw.index("_build_live_map()")


def test_wait_quiet_starts_over_whenever_someone_is_asking():
    from core import fair_share as F
    F.reset_for_tests()
    ticks = []

    def sleep(s):                       # มีคนถามค้างอยู่ระหว่างวินาทีที่ 10-20
        ticks.append(s)
        if len(ticks) == 2:
            assert F.enter("someone") == ""
        if len(ticks) == 4:
            F.leave("someone", 0.0)
    assert F.wait_quiet(15, 100, step_s=5, sleep=sleep) is True
    assert sum(ticks) == 30             # ว่าง 5 · มีคน 10-15 · เริ่มนับใหม่ที่ 20 แล้วว่างครบ 15
    F.reset_for_tests()


def test_wait_quiet_gives_up_so_the_count_still_happens():
    from core import fair_share as F
    F.reset_for_tests()
    assert F.enter("someone") == ""
    slept = []
    assert F.wait_quiet(15, 60, step_s=5, sleep=slept.append) is False and sum(slept) == 60
    F.reset_for_tests()


@pytest.mark.skipif(not shutil.which("node"), reason="ต้องมี node")
def test_opening_the_front_page_does_not_start_the_count():
    """หน้าแรกเคยขอ /api/system_map ทุกครั้งที่เปิด = สั่งนับไฟล์ตอนคนแรกหลังอัปเดตกำลังพิมพ์ถาม — ขอเมื่อเปิดหน้าระบบ/จักรวาลเท่านั้น"""
    js = Path("static/app.js").read_text(encoding="utf-8")
    boot = js[js.index("(async function boot(){"):]
    assert "  loadBaseMap();\n" in boot and "loadLiveMap(" not in boot
    view = js[js.index("\nfunction setView(v){"):]
    assert "if(v === 'system') buildSystem();\n  if(v === 'universe') loadLiveMap();" in view[:view.index("\n}")]
    code = """
var asked = [], sysBuilt = false, MAP = {files: []};
function sysStats(){} function renderFiles(){} function $(){ return null; } var window = {};
function fetch(u){ asked.push(u); return Promise.resolve({ok: true, json: function(){ return {files: [[u]]}; }}); }
""" + js[js.index("var mapLive = false"):js.index("function sysStats(){")] + """
(async function(){
  await loadBaseMap(); console.log(asked.join(' '), mapLive, MAP.files[0][0]);
  loadLiveMap(); loadLiveMap(); await new Promise(function(r){ setTimeout(r, 20); });
  console.log(asked.join(' '), mapLive, mapLoading, MAP.files[0][0]);
})();
"""
    out = subprocess.run(["node", "-e", code], capture_output=True, text=True, timeout=40)
    first, then = out.stdout.strip().splitlines()
    assert first == "/static/system_map.json false /static/system_map.json"
    assert then == "/static/system_map.json /api/system_map true false /api/system_map"       # ขอครั้งเดียวแม้กดซ้ำ


def test_rules_are_warmed_when_nobody_is_asking():
    """regex ของกฎคอมไพล์ตอนใช้ครั้งแรก ข้อความยาวแรกหลัง deploy จึงเคยช้ากว่าปกติ — อุ่นไว้ในเธรดแยก หลังว่างแล้ว"""
    life = SRC[SRC.index("async def _lifespan("):SRC.index("def _prewarm_live_map(")]
    assert "_prewarm_rules" in life and life.index("_prewarm_rules") < life.index("yield")
    pw = SRC[SRC.index("def _prewarm_rules("):][:500]
    assert pw.index("wait_quiet(") < pw.index("warm()") and "except Exception" in pw
    from core.kernel_voice import warm
    assert warm() is None
