"""ลายเซ็นของเจ้าของ — ใบอนุญาตและการอนุมัติเกิดได้ที่นี่ที่เดียว

Owner อยู่ฝั่งคน (หลังล็อกอินและยืนยันตัว) ห้ามสร้างหรือเรียกจากทางที่รับข้อความจาก AI
กุญแจแยกตามงาน (ใบอนุญาต · อนุมัติครั้งเดียว · สมุด) เอาลายเซ็นของงานหนึ่งไปใช้กับอีกงานไม่ได้"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import time

from core.regent.model import MAX_DAYS, Act, Permit, RegentError, money

APPROVE_S = 120


def _mac(secret: bytes, job: str, body: str) -> str:
    key = hmac.new(secret, b"regent:" + job.encode(), hashlib.sha256).digest()
    return hmac.new(key, body.encode("utf-8"), hashlib.sha256).hexdigest()


def _limit(v, name):
    if v is None:
        return None
    d = money(v)
    if d is None:
        raise RegentError(f"{name} ต้องเป็นจำนวนเงินมากกว่า 0")
    return d


class Owner:
    """ตัวแทนของเจ้าของในโค้ด — ถือกุญแจ ออกใบ อนุมัติ และตรวจลายเซ็น"""

    def __init__(self, secret, clock=time.time):
        s = secret.encode("utf-8") if isinstance(secret, str) else bytes(secret or b"")
        if len(s) < 16:
            raise RegentError("กุญแจสั้นเกินไป (ต้อง 16 ตัวขึ้นไป) — ประตูปิดไว้ก่อน")
        self._s, self._clock = s, clock

    def __repr__(self):                 # กันกุญแจหลุดลง log
        return "Owner(•)"

    def permit(self, tools, *, days: float = 1, targets: dict | None = None, each=None, total=None, uses: int | None = None,
               look: bool = False, holder: str = "ai", parent: str = "", until: float | None = None) -> Permit:
        now = self._clock()
        end = now + float(days) * 86400 if until is None else float(until)
        names = frozenset([tools] if isinstance(tools, str) else tools)
        if not names:
            raise RegentError("ใบอนุญาตต้องบอกว่าทำอะไรได้")
        if not now < end <= now + MAX_DAYS * 86400 + 1:
            raise RegentError(f"ใบอนุญาตต้องมีวันสิ้นสุด ไม่เกิน {MAX_DAYS} วัน")
        if uses is not None and (isinstance(uses, bool) or int(uses) < 1):
            raise RegentError("จำนวนครั้งต้องเป็น 1 ขึ้นไป")
        t = tuple(sorted((k, tuple([v] if isinstance(v, str) else v)) for k, v in (targets or {}).items()))
        if any(not v for _, v in t):
            raise RegentError("ระบุเป้าหมายแล้วต้องมีอย่างน้อย 1 ค่า")
        p = Permit(id=secrets.token_hex(8), holder=str(holder), tools=names, until=end, targets=t, each=_limit(each, "วงเงินต่อครั้ง"),
                   total=_limit(total, "วงเงินรวม"), uses=None if uses is None else int(uses), look=bool(look), parent=parent, starts=now)
        return self.sign(p)

    def sign(self, p: Permit) -> Permit:
        return Permit(**{**{f: getattr(p, f) for f in p.__dataclass_fields__}, "seal": _mac(self._s, "permit", p.body())})

    def signed(self, p: Permit) -> bool:
        return isinstance(p, Permit) and hmac.compare_digest(p.seal or "", _mac(self._s, "permit", p.body()))

    def approve(self, act: Act, seconds: int = APPROVE_S) -> str:
        """อนุมัติการกระทำนี้ครั้งเดียว ผูกกับทุกพารามิเตอร์ · เปลี่ยนแม้ตัวเดียวใช้ไม่ได้"""
        end, n = int(self._clock()) + max(1, min(int(seconds), 600)), secrets.token_hex(8)
        return f"{end}.{n}.{_mac(self._s, 'approve', f'{end}.{n}.{act.body()}')}"

    def approved(self, token, act: Act) -> str:
        """คืนรหัสของใบอนุมัติถ้าใช้ได้ · ใช้ไม่ได้คืนค่าว่าง (การใช้ซ้ำ gate.py เป็นคนกัน)"""
        try:
            end, n, mac = str(token).split(".")
            good = hmac.compare_digest(mac, _mac(self._s, "approve", f"{end}.{n}.{act.body()}")) and int(end) >= self._clock()
        except (ValueError, TypeError):
            return ""
        return n if good else ""

    def mark(self, body: str) -> str:
        return _mac(self._s, "ledger", body)
