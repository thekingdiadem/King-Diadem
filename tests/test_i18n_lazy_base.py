"""คนใช้ภาษาไทยไม่ต้องโหลดพจนานุกรมอังกฤษ/ญี่ปุ่น — แยกไป static/i18n/base.js โหลดเฉพาะตอนเลือกภาษาอื่น"""
from pathlib import Path

STATIC = Path(__file__).resolve().parent.parent / "static"
CORE = (STATIC / "i18n.js").read_text(encoding="utf-8")
BASE = (STATIC / "i18n" / "base.js").read_text(encoding="utf-8")


def test_core_is_small_and_has_no_dictionary():
    assert len(CORE.encode()) < 30_000
    assert "'แชทใหม่': [" not in CORE


def test_base_holds_dictionary():
    assert BASE.lstrip().startswith("/*") and "window.KD_I18N_BASE = {" in BASE
    assert "'แชทใหม่': ['New chat', '新しいチャット']" in BASE


def test_core_loads_base_before_other_languages():
    assert "fetchJs('base'" in CORE and "learnBase()" in CORE
    assert "if (!ready(lang)) { load(lang" in CORE
