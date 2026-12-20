"""CI แบ่งเทสต์เป็นหลายชุดให้รันพร้อมกัน (tests/_shard.py + KD_SHARD ใน .github/workflows/tests.yml)

สิ่งที่ห้ามพลาด: ไฟล์เทสต์ไหนตกหล่นไม่ได้รันเลย หรือรันซ้ำสองเครื่อง — เทสต์นี้ตรวจกับไฟล์จริงทุกไฟล์"""
import re
from pathlib import Path

import pytest

from tests import _shard

ROOT = Path(__file__).resolve().parent.parent
CI = (ROOT / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")
FILES = sorted(f"tests/{p.name}" for p in (ROOT / "tests").glob("test_*.py"))


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 8])
def test_every_test_file_lands_in_exactly_one_shard(n):
    where = _shard.assign(_shard.weights({f: 10 for f in FILES}), n)
    assert sorted(where) == FILES
    assert set(where.values()) == set(range(1, n + 1))      # ทุกเครื่องได้งาน


def test_split_is_the_same_every_time():
    w = _shard.weights({f: 10 for f in FILES})
    assert _shard.assign(w, 4) == _shard.assign(dict(reversed(list(w.items()))), 4)


def test_select_keeps_and_drops_whole_files():
    class It:
        def __init__(self, nodeid):
            self.nodeid = nodeid
    items = [It(f"{f}::t{i}") for f in FILES[:40] for i in range(3)]
    seen = []
    for k in (1, 2, 3):
        keep, drop = _shard.select(items, k, 3)
        assert len(keep) + len(drop) == len(items)
        seen += [it.nodeid for it in keep]
        assert {_shard.file_of(i.nodeid) for i in keep}.isdisjoint({_shard.file_of(i.nodeid) for i in drop})
    assert sorted(seen) == sorted(it.nodeid for it in items)


def test_shard_spec():
    assert _shard.parse("") is None and _shard.parse("2/3") == (2, 3)
    with pytest.raises(ValueError):
        _shard.parse("4/3")


def test_workflow_runs_every_pytest_shard():
    """matrix ต้องมีครบทุกเลขชุด 1..N และส่ง KD_SHARD=เลขชุด/N — ลืมชุดไหน = เทสต์กลุ่มนั้นไม่เคยรัน"""
    shards = re.search(r"shard: \[([0-9, ]+)\]", CI.split("\n  pytest:\n", 1)[1]).group(1)
    nums = [int(x) for x in shards.split(",")]
    n = len(nums)
    assert nums == list(range(1, n + 1)) and n >= 2
    assert f"KD_SHARD: ${{{{ matrix.shard }}}}/{n}" in CI


def test_workflow_runs_every_sweep_shard():
    sweep = CI.split("\n  sweep:\n", 1)[1].split("\n  audit:\n", 1)[0]
    nums = [int(x) for x in re.search(r"shard: \[([0-9, ]+)\]", sweep).group(1).split(",")]
    assert nums == list(range(1, len(nums) + 1))
    assert f"--shard ${{{{ matrix.shard }}}}/{len(nums)}" in sweep


def test_durations_file_names_real_test_files():
    """ไฟล์เวลาที่วัดไว้ต้องชี้ไฟล์ที่ยังมีอยู่ (ไฟล์ที่ถูกลบ/ย้าย ลบออกจาก tests/ci_durations.json ด้วย)"""
    known = _shard._known()
    assert known, "tests/ci_durations.json ว่างหรืออ่านไม่ได้"
    stale = sorted(set(known) - set(FILES))
    assert not stale, stale
