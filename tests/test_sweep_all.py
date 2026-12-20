"""ตัวกวาดทั้งห้าชุดของ scripts/sweep_all.py แบบสุ่มตัวอย่าง — รันทุกครั้งที่รันเทสต์
ถ้ามีการแก้ที่ทำให้เรื่องด่วนหลุด หรือทำให้สำนวนธรรมดากลายเป็นเรื่องด่วน เทสต์นี้จะแดงทันที
(รันเต็มจำนวน: python scripts/sweep_all.py)"""
import pytest

from scripts import sweep_all


@pytest.mark.parametrize("suite,n", [("urgent", 1500), ("violence", 1000), ("benign", 1500), ("typing", 0), ("intl", 0), ("en", 600), ("en_violence", 1000), ("th_violence", 1000), ("th_crisis", 1200), ("en_crisis", 1000), ("th_scam", 600), ("en_scam", 400), ("world", 0)])
def test_sweep_suite_has_no_slips(suite, n):
    total, bad = sweep_all.SUITES[suite](n)
    assert total > 0
    assert not bad, f"{suite}: หลุด {len(bad)}/{total} เช่น {bad[:5]}"


def test_followup_suite_has_no_slips(client, monkeypatch):
    monkeypatch.setenv("KD_AI", "off")
    import itertools
    hist = lambda p: [{"role": "user", "content": p}, {"role": "assistant", "content": "..."}]
    bad = []
    pairs = list(itertools.product(sweep_all.FOLLOW_PRIOR.items(), ["ค่ะ", "ไม่มีใคร", "แล้วไงต่อ"]))
    for i, ((prior, need), f) in enumerate(pairs):
        d = client.post("/run", json={"input": f, "history": hist(prior)},
                        headers={"cf-connecting-ip": f"10.8.0.{i}"}).json()
        out = str(d.get("ai_response", ""))
        if need not in out or sweep_all.shown_risk(out) == 0:
            bad.append(f"{prior} → {f}")
    assert not bad, bad


@pytest.mark.parametrize("shards", [1, 2, 3, 4, 7])
def test_sharded_sweep_covers_every_message_once(shards):
    """CI แบ่ง sweep ให้หลายเครื่อง (--shard K/N) — ทุกส่วนของทุกชุดต้องลงเครื่องเดียวพอดี และทุกเครื่องได้งาน"""
    where = sweep_all.plan(list(sweep_all.SUITES), shards)
    for name in sweep_all.SUITES:
        parts = sweep_all._pieces(name)
        assert sorted(i for (s, i, p) in where if s == name) == list(range(parts)), name
        assert all(p == parts for (s, i, p) in where if s == name), name
    assert set(where.values()) == set(range(1, shards + 1))


def test_slicing_a_suite_keeps_every_message():
    """ส่วนย่อยของชุดที่แบ่งได้ รวมกันแล้วต้องได้ทุกข้อความเท่าเดิม (ไม่ข้าม ไม่ซ้ำ)"""
    checked = []
    real = sweep_all.assess
    try:
        sweep_all.assess = lambda t: checked.append(t) or {"text_risk": 100, "crisis": True, "scam": True}
        for name in sorted(sweep_all._SPLIT - {"urgent", "en"}):   # สองชุดนี้เรียก compose ด้วย ช้ากว่า — ตรรกะแบ่งเหมือนกัน
            checked.clear()
            sweep_all.SUITES[name](300)
            whole = sorted(checked)
            checked.clear()
            for i in range(3):
                sweep_all.SUITES[name](300, i, 3)
            assert sorted(checked) == whole, name
    finally:
        sweep_all.assess = real
