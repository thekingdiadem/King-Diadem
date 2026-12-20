"""แบ่งไฟล์เทสต์เป็นหลายชุดให้ CI รันพร้อมกัน (.github/workflows/tests.yml)

ตั้ง KD_SHARD=K/N (K เริ่มที่ 1) แล้ว pytest จะรันเฉพาะไฟล์ที่ตกอยู่ในชุดที่ K จากทั้งหมด N ชุด
ไม่ตั้ง = รันทุกไฟล์เหมือนเดิม (เครื่องพี่ / Claude รันปกติ ไม่ต้องรู้เรื่องนี้)

แบ่งทีละไฟล์ (ไม่ใช่ทีละเทสต์) เพราะ fixture ระดับไฟล์จะได้ไม่ต้องเตรียมซ้ำหลายเครื่อง
น้ำหนักของแต่ละไฟล์ = เวลาที่วัดจาก CI จริงใน tests/ci_durations.json (วินาที)
ไฟล์ใหม่ที่ยังไม่มีในนั้น = จำนวนเทสต์ × เวลาเฉลี่ยต่อเทสต์
แล้วจัดแบบ "ไฟล์หนักสุดก่อน ใส่ชุดที่เบาที่สุดตอนนั้น" — ทุกไฟล์ลงชุดเดียวเสมอ ไม่มีไฟล์ไหนหล่นหาย
(tests/test_ci_shards.py ตรวจไว้)
"""
import json
from pathlib import Path

DURATIONS = Path(__file__).with_name("ci_durations.json")
DEFAULT_PER_TEST = 0.05   # วินาทีต่อเทสต์ เมื่อยังไม่เคยวัดไฟล์นั้น


def parse(spec: str):
    """'2/3' → (2, 3) · ว่าง/ผิดรูป = None (รันทุกไฟล์)"""
    try:
        k, n = (int(x) for x in (spec or "").strip().split("/"))
    except ValueError:
        return None
    if n < 1 or not 1 <= k <= n:
        raise ValueError(f"KD_SHARD={spec!r} ต้องเป็น K/N โดย 1 ≤ K ≤ N")
    return k, n


def _known() -> dict:
    try:
        return {k: float(v) for k, v in json.loads(DURATIONS.read_text(encoding="utf-8")).items()}
    except (OSError, ValueError):
        return {}


def weights(counts: dict) -> dict:
    """counts = {ไฟล์: จำนวนเทสต์} → {ไฟล์: วินาทีโดยประมาณ}"""
    known = _known()
    return {f: known.get(f, c * DEFAULT_PER_TEST) for f, c in counts.items()}


def assign(file_weights: dict, n: int) -> dict:
    """{ไฟล์: น้ำหนัก} → {ไฟล์: เลขชุด 1..n} · ผลเหมือนเดิมทุกครั้ง (เรียงชื่อไฟล์เมื่อหนักเท่ากัน)"""
    load = [0.0] * n
    out = {}
    for f in sorted(file_weights, key=lambda f: (-file_weights[f], f)):
        i = min(range(n), key=lambda j: (load[j], j))
        load[i] += file_weights[f]
        out[f] = i + 1
    return out


def file_of(nodeid: str) -> str:
    return nodeid.split("::", 1)[0]


def select(items, k: int, n: int):
    """แยกรายการเทสต์ของ pytest เป็น (ที่รันในชุดนี้, ที่ข้าม)"""
    counts = {}
    for it in items:
        f = file_of(it.nodeid)
        counts[f] = counts.get(f, 0) + 1
    where = assign(weights(counts), n)
    keep = [it for it in items if where[file_of(it.nodeid)] == k]
    drop = [it for it in items if where[file_of(it.nodeid)] != k]
    return keep, drop
