"""วันถือกำเนิด KING DIADEM (23.12.2025): ขึ้นเฉพาะ 22–24 ธันวาคมตามเวลาไทย · ไม่รบกวน · เคารพการลดการเคลื่อนไหว"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
JS = (ROOT / "static/anniversary.js").read_text(encoding="utf-8")


def test_loaded_on_universe_and_chat():
    for page in ("static/king_diadem_universe.html", "static/index.html"):
        assert '<script src="/static/anniversary.js" defer></script>' in (ROOT / page).read_text(encoding="utf-8")


def test_wording_and_calm_mode():
    assert "ปีที่ KING DIADEM ถือกำเนิด" in JS and "เปิดตัว" not in JS
    assert "prefers-reduced-motion: reduce" in JS and "if (reduced) return;" in JS
    assert "timeZone: 'Asia/Bangkok'" in JS


@pytest.mark.skipif(not shutil.which("node"), reason="ต้องมี node")
def test_window_is_only_22_to_24_december_after_birth_year():
    code = ("global.window={};global.location={search:''};global.matchMedia=()=>({matches:true});"
            # ช่วง 22–24 ธ.ค. สคริปต์จะสร้าง style จริง ต้องมี document ปลอมที่ครบพอ ไม่งั้นเทสต์ล้มเฉพาะช่วงวันนั้น
            "global.document={documentElement:{classList:{contains:()=>false}},createElement:()=>({}),"
            "head:{appendChild:()=>{}},readyState:'loading',addEventListener:()=>{}};" + JS +
            ";const f=window.KD_anniversary.inWindow;console.log(JSON.stringify(["
            "f({y:2026,m:12,d:21}),f({y:2026,m:12,d:22}),f({y:2026,m:12,d:23}),f({y:2026,m:12,d:24}),"
            "f({y:2026,m:12,d:25}),f({y:2025,m:12,d:23}),f({y:2027,m:12,d:23})]))")
    out = subprocess.run(["node", "-e", code], capture_output=True, text=True, timeout=20).stdout.strip().splitlines()[-1]
    assert json.loads(out) == [False, True, True, True, False, False, True]
