"""สมุดบันทึกของตัวล็อก — ทุกคำตัดสินลงหนึ่งบรรทัด ร้อยต่อกันด้วยลายเซ็น

ต่างจาก core/audit_log.py (sha256 ล้วน) ตรงที่ใช้กุญแจ: คนที่แก้ไฟล์ได้แต่ไม่มีกุญแจ ร้อยโซ่ใหม่ให้เนียนไม่ได้
ตัดท้ายสมุดทิ้งก็รู้ ถ้าจด head() ไว้ที่อื่น · ไม่เก็บเนื้อข้อความ เก็บแค่ชื่อเครื่องมือ ผล และเหตุผล"""
from __future__ import annotations

import json

START = "0" * 64


class Ledger:
    def __init__(self, owner, sink=None):
        self._owner, self._sink, self.rows = owner, sink, []

    def add(self, **row) -> dict:
        row = {"n": len(self.rows) + 1, **row, "prev": self.head()}
        row["mark"] = self._owner.mark(_body(row))
        self.rows.append(row)
        if self._sink:
            self._sink(json.dumps(row, ensure_ascii=False, sort_keys=True))
        return dict(row)

    def head(self) -> str:
        return self.rows[-1]["mark"] if self.rows else START

    def verify(self, rows=None, head: str | None = None) -> dict:
        """ตรวจทั้งสมุด → {"ok", "rows", "broken_at"} · ใส่ head ที่จดไว้ จะรู้ด้วยว่าท้ายสมุดถูกตัด"""
        prev, rows = START, self.rows if rows is None else rows
        for i, r in enumerate(rows, 1):
            if not isinstance(r, dict) or r.get("n") != i or r.get("prev") != prev or r.get("mark") != self._owner.mark(_body(r)):
                return {"ok": False, "rows": len(rows), "broken_at": i}
            prev = r["mark"]
        if head is not None and prev != head:
            return {"ok": False, "rows": len(rows), "broken_at": len(rows) + 1}
        return {"ok": True, "rows": len(rows), "broken_at": None}


def _body(row: dict) -> str:
    return json.dumps({k: v for k, v in row.items() if k != "mark"}, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)
