"""ตัวเลขสดหน้า "ระบบ" — นับไว้ล่วงหน้าตอนเปิดเซิร์ฟเวอร์ ไม่ให้คนแรกรอ 10+ วินาที"""
from pathlib import Path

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
