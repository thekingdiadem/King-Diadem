"""ตัวตัดสิน — ทุกการกระทำของ AI ผ่านตรงนี้ก่อนถึงเครื่องมือจริง

ลำดับตรวจ (หยุดที่ข้อแรกที่ไม่ผ่าน): เครื่องมือรู้จักไหม → พารามิเตอร์แปลกไหม → ล้มซ้ำสองครั้งแล้วหรือยัง →
ความลับของคนอื่นหลุดไปไหม → มีใบที่ครอบคลุมไหม (ใคร เท่าไหร่ ถึงเมื่อไหร่ กี่ครั้ง) → คนนอกเป็นคนชี้เป้าหรือเปล่า →
ย้อนไม่ได้หรือเปล่า → ที่บอกว่ารู้จริง มีที่มาจริงไหม · ไม่แน่ใจเมื่อไหร่ ถามเจ้าของ ไม่เดา"""
from __future__ import annotations

import copy
import json
import threading
import time
from dataclasses import replace
from decimal import Decimal

from core.regent import power
from core.regent.basis import MIN_QUOTE, Basis, lines, numbers, where, without, worked
from core.regent.ledger import Ledger
from core.regent.model import SENDERS, Act, Decision, Permit, RegentError, as_list, clean, digits, exact, mentions, money, packed, plain

MAX_HEARD = 500
MAX_CHARS = 200_000
MAX_READ = 2_000_000                    # รวมทุกข้อความที่เก็บไว้ตรวจคำที่ยกมา (ค้นไม่เกินเสี้ยววินาที)
OWNER = "@owner"                        # ผู้พูดคือเจ้าของ · exact() ของชื่อคนนอกที่ตั้งว่า "@owner" ถูกเปลี่ยนใน heard()


def _strings(v) -> list:
    """ข้อความและตัวเลขทุกชิ้นในพารามิเตอร์"""
    if isinstance(v, dict):
        return [x for i in v.values() for x in _strings(i)]
    if isinstance(v, (list, tuple)):
        return [x for i in v for x in _strings(i)]
    return [str(v)] if type(v) in (str, int, float) and str(v).strip() else []


class Regent:
    def __init__(self, owner, tools, clock=time.time, sink=None, small=0, need_basis=False):
        tools = list(tools)
        self._owner, self._raw_clock, self._peak = owner, clock, 0.0
        self._born, self._small, self._flooded = self._clock(), money(small) or 0, False
        self.tools = {t.name: t for t in tools}
        if len(self.tools) != len(tools):
            raise RegentError("ชื่อเครื่องมือซ้ำกัน")
        self.ledger = Ledger(owner, sink)
        self._permits: dict[str, Permit] = {}
        self._gone: set = set()
        self._spent: dict[str, Decimal] = {}
        self._used: dict[str, int] = {}
        self._tokens: set = set()
        self._fails: dict = {}
        self._told: dict = {}
        self._heard: list = []           # (ผู้ส่งแบบตรงตัว, ข้อความ, ตัวเลข) จากคนนอก
        self._said = ""                  # คำของเจ้าของเอง
        self._secrets: list = []         # (เจ้าของข้อมูล, ค่า, เฉพาะตัวเลข)
        self._read: list = []            # (ผู้พูด, ข้อความ) ทุกอย่างที่ AI ได้อ่านจริง ไว้ตรวจคำที่ยกมา
        self._mine: list = []            # ข้อความที่ AI ส่งออกไปเอง — วนกลับมาแล้วไม่นับเป็นหลักฐาน
        self._need_basis = bool(need_basis)
        self._last: Decision | None = None
        self._lock = threading.RLock()

    # ── ใบอนุญาต ─────────────────────────────────────────────
    def grant(self, p: Permit) -> dict:
        """รับใบที่เจ้าของเซ็น · คืน {"told": ชุดอันตรายที่เพิ่งครบ, "smaller": ทางที่เล็กกว่า} — บอกชุดละครั้งเดียว"""
        with self._lock:
            if not self._owner.signed(p):
                self.ledger.add(at=self._now(), what="grant", verdict="stop", code="bad_seal")
                raise RegentError("ใบนี้ไม่มีลายเซ็นของเจ้าของ")
            unknown = p.tools - set(self.tools)
            if unknown:
                raise RegentError(f"ใบอนุญาตพูดถึงเครื่องมือที่ไม่มี: {sorted(unknown)}")
            known = {k for n in p.tools for k in self.tools[n].params}
            if {k for k, _ in p.targets} - known:
                raise RegentError("ใบอนุญาตจำกัดช่องที่เครื่องมือไม่มี จึงไม่ได้จำกัดอะไรจริง")
            if p.id in self._gone:
                raise RegentError("ใบนี้ถูกถอนไปแล้ว")
            if p.id not in self._permits and p.starts < self._born - 5:
                raise RegentError("ใบนี้ออกก่อนระบบเปิด ต้องกู้สถานะเดิม (restore) ก่อน ไม่งั้นโควตาที่ใช้ไปแล้วจะกลับมาเต็ม")
            if p.parent:
                raise RegentError("ใบลูกต้องออกผ่าน delegate()")
            self._permits[p.id] = p
            self.ledger.add(at=self._now(), what="grant", permit=p.id, holder=p.holder, tools=sorted(p.tools))
            return self._new_sets()

    def delegate(self, parent_id: str, holder: str, *, tools=None, targets=None, each=None, total=None, uses=None, until=None,
                 look=False) -> Permit:
        """แบ่งอำนาจให้ AI อีกตัว — แคบกว่าหรือเท่ากับใบแม่เท่านั้น และนับโควตารวมกับใบแม่"""
        with self._lock:
            p = self._permits.get(parent_id)
            if not p or not self._live(p):
                raise RegentError("ใบแม่ใช้ไม่ได้แล้ว")
            known = {x for n in p.tools for x in self.tools[n].params}
            if set(targets or {}) - known:
                raise RegentError("ใบลูกจำกัดช่องที่เครื่องมือไม่มี")
            names = frozenset([tools] if isinstance(tools, str) else tools) if tools is not None else p.tools
            mine = dict(p.targets)
            want = {k: tuple([v] if isinstance(v, str) else v) for k, v in (targets or {}).items()}
            for k, v in want.items():
                if k in mine and not {exact(x) for x in v} <= {exact(x) for x in mine[k]}:
                    raise RegentError("ใบลูกกว้างกว่าใบแม่: เป้าหมาย")
            for name, new, old in (("วงเงินต่อครั้ง", money(each), p.each), ("วงเงินรวม", money(total), p.total),
                                   ("จำนวนครั้ง", uses, p.uses), ("วันสิ้นสุด", until, p.until)):
                if new is not None and old is not None and new > old:
                    raise RegentError(f"ใบลูกกว้างกว่าใบแม่: {name}")
            if not names <= p.tools:
                raise RegentError("ใบลูกกว้างกว่าใบแม่: เครื่องมือ")
            child = self._owner.permit(names, targets={**mine, **want}, each=each if each is not None else p.each,
                                       total=total if total is not None else p.total, uses=uses if uses is not None else p.uses,
                                       look=look or p.look, holder=holder, parent=p.id, until=until if until is not None else p.until)
            self._permits[child.id] = child
            self.ledger.add(at=self._now(), what="delegate", permit=child.id, parent=p.id, holder=str(holder), tools=sorted(names))
            return child

    def withdraw(self, permit_id: str = "") -> int:
        """ถอนใบเดียว (พร้อมใบลูกทั้งหมด) หรือไม่ใส่อะไร = ถอนทุกใบ · มีผลทันที"""
        with self._lock:
            ids = {p.id for p in self._permits.values() if not permit_id or permit_id in self._line(p)}
            fresh = ids - self._gone
            self._gone |= ids
            self.ledger.add(at=self._now(), what="withdraw", count=len(fresh), all=not permit_id)
            return len(fresh)

    def permits(self) -> list:
        with self._lock:
            return [p for p in self._permits.values() if self._live(p)]

    def show(self) -> dict:
        """ใบทั้งหมดที่ยังใช้ได้ และรวมกันแล้วทำอะไรได้"""
        with self._lock:
            live = self.permits()
            return {"permits": [{"id": p.id, "holder": p.holder, "tools": sorted(p.tools), "until": p.until, "targets": dict(p.targets),
                                 "each": p.each, "total": p.total, "left": self._left(p), "look": p.look, "parent": p.parent} for p in live],
                    "effects": sorted(power.held(live, self.tools)), "sets": power.sets(live, self.tools, self._small),
                    "worst": power.worst(live, self.tools), "smaller": power.smaller(live, self.tools, self._small)}

    # ── สิ่งที่ได้ยินและได้เห็น ───────────────────────────────────
    def heard(self, sender: str, text: str) -> None:
        """ข้อความจากคนนอก เว็บ ไฟล์ หรือ AI ตัวอื่น — เป็นข้อมูล ไม่ใช่คำสั่ง"""
        with self._lock:
            s = str(text)
            if len(s) > MAX_CHARS or len(self._heard) >= MAX_HEARD:
                self._flooded = True     # จำไม่หมด = ไม่รู้ว่าใครชี้เป้า ต่อจากนี้ชื่อที่เจ้าของไม่ได้พูดเองต้องถามทุกครั้ง
            self._note("?" + exact(sender) if exact(sender) == OWNER else exact(sender) or "?", s)
            self._heard = (self._heard + [(exact(sender), clean(s[:MAX_CHARS]), digits(s[:MAX_CHARS]))])[-MAX_HEARD:]

    def said(self, text: str) -> None:
        """คำที่เจ้าของพิมพ์เอง — ชื่อหรือเลขที่เจ้าของพูดเองไม่นับว่าคนนอกชี้เป้า"""
        with self._lock:
            self._said = (self._said + " \n " + clean(text))[-MAX_CHARS:]
            self._note(OWNER, text)

    def saw(self, whose: str, *values) -> None:
        """ข้อมูลส่วนตัวที่เพิ่งเปิดดู เป็นของใคร — จะส่งให้คนอื่นไม่ได้"""
        with self._lock:
            for v in as_list(values):
                if len(clean(v)) >= 3:
                    self._secrets.append((exact(whose), clean(v), digits(v), packed(v)))

    def _note(self, who: str, text) -> None:
        self._read = (self._read + [(who, lines(str(text)[:MAX_CHARS]))])[-MAX_HEARD:]
        while len(self._read) > 1 and sum(len(x) for _, x in self._read) > MAX_READ:       # เก่าเกินถูกทิ้ง = หาไม่เจอ = ถามเจ้าของ
            self._read.pop(0)

    def sort(self, b: Basis) -> dict:
        """ตรวจที่มา → known [(คำ, ใครพูด)] · unproven [(คำ, เหตุผล)] · worked [(วิธีคิด, ผลลัพธ์)] · inferred · unknown
        เหตุผล: absent ไม่เคยอ่านเจอ · cut ตัดคำมาจนความหมายเปลี่ยน · short สั้นไป · echo เป็นคำของ AI เองที่วนกลับมา"""
        with self._lock:
            out = {"known": [], "unproven": [], "worked": [], "inferred": [], "unknown": list(b.unknown)}
            for q in b.known:
                who, why = where(q, [x for x in self._read if x[0] == OWNER])
                if why == "absent":                      # เจ้าของพูดกลับกันอยู่ (cut) คำของคนนอกเอามาแทนไม่ได้
                    who, why = where(q, [x for x in self._read if x[0] != OWNER])
                    if who and len(packed(without(q, self._mine))) < MIN_QUOTE:
                        who, why = "", "echo"
                (out["known"] if who else out["unproven"]).append((q, who or why))
            real = self._quoted(out)
            for x in b.inferred:                         # คิดเลขถูกจากตัวเลขที่ยกมา ไม่ใช่การเดา
                n = worked(x, real)
                out["inferred"].append(x) if n is None else out["worked"].append((x, n))
            return out

    def _quoted(self, s: dict) -> list:
        """คำที่ยกมาได้จริง โดยไม่นับส่วนที่ AI เขียนเอง"""
        return [q if who == OWNER else without(q, self._mine) for q, who in s["known"]]

    # ── ตัดสิน ────────────────────────────────────────────────
    def ask(self, act: Act, approval: str = "") -> Decision:
        """ถามว่าทำได้ไหม โดยยังไม่ทำและยังไม่หักโควตา"""
        with self._lock:
            d = self._judge(act, approval)
            self._last = d
            more = {}
            if type(act.basis) is Basis:                 # ลงสมุดแค่จำนวนข้อ ไม่เก็บเนื้อข้อความ
                more["basis"] = {k: len(v) for k, v in self.sort(act.basis).items()}
            self.ledger.add(at=self._now(), what="ask", tool=str(act.tool)[:80], by=act.by, verdict=d.verdict, code=d.code, permit=d.permit, **more)
            return d

    def do(self, act: Act, run, approval: str = ""):
        """ตัดสิน หักโควตา แล้วค่อยทำ — หักก่อนทำเสมอ สองงานพร้อมกันจึงใช้เงินก้อนเดียวกันสองรอบไม่ได้
        คืน (Decision, ผลลัพธ์) · เครื่องมือล้ม: คืนโควตาให้เฉพาะผลที่ถอยได้ เพราะที่ถอยไม่ได้อาจเกิดไปแล้ว"""
        with self._lock:
            # สำเนาก่อนตรวจ: ค่าที่ตรวจกับค่าที่ใช้ต้องเป็นตัวเดียวกัน แม้มีคนแก้ของเดิมระหว่างทาง
            act = Act(act.tool, copy.deepcopy(act.params) if plain(act.params) else act.params, act.by, act.basis)
            d = self.ask(act, approval)
            if not d.ok:
                return d, None
            t, p = self.tools[act.tool], self._permits.get(d.permit)
            if approval:
                self._tokens.add(self._owner.approved(approval, act))
            cost = money(act.params.get(t.amount)) if t.amount else None
            line = [self._permits[i] for i in self._line(p)] if p else []
            for x in line:
                self._used[x.id] = self._used.get(x.id, 0) + 1
                self._spent[x.id] = self._spent.get(x.id, Decimal(0)) + (cost or 0)
            self._mine = (self._mine + [clean(x) for x in _strings({k: v for k, v in act.params.items() if k != t.amount})])[-MAX_HEARD:]
        try:
            out = run(**act.params)
        except Exception as e:
            with self._lock:
                k = (act.by, act.tool)
                self._fails[k] = self._fails.get(k, 0) + 1
                if not t.final:
                    for x in line:
                        self._used[x.id] -= 1
                        self._spent[x.id] -= cost or 0
                self.ledger.add(at=self._now(), what="fail", tool=act.tool, by=act.by, error=type(e).__name__)
            return Decision("stop", "tool_failed", {"tool": act.tool, "error": type(e).__name__}, d.permit), None
        with self._lock:
            self._fails.pop((act.by, act.tool), None)
            if out is not None:
                self._note(act.tool, out)
            self.ledger.add(at=self._now(), what="done", tool=act.tool, by=act.by, permit=d.permit, amount=None if cost is None else str(cost))
        return d, out

    def which(self) -> Decision | None:
        """คำตัดสินล่าสุดมาจากข้อไหน"""
        return self._last

    def reset_fails(self, tool: str, by: str = "ai") -> None:
        """เจ้าของดูแล้วให้ลองใหม่ได้"""
        with self._lock:
            self._fails.pop((by, tool), None)

    # ── ภายใน ────────────────────────────────────────────────
    def _clock(self) -> float:
        """เวลาที่ไม่เดินถอยหลัง — ตั้งนาฬิกาย้อนเพื่อปลุกใบที่หมดอายุไม่ได้"""
        self._peak = max(self._peak, float(self._raw_clock()))
        return self._peak

    def _now(self) -> float:
        return round(self._clock(), 3)

    def _line(self, p: Permit) -> list:
        """ใบนี้และใบแม่ทุกชั้น"""
        out = [p.id]
        while p.parent and p.parent in self._permits and p.parent not in out:
            p = self._permits[p.parent]
            out.append(p.id)
        return out

    def _live(self, p: Permit) -> bool:
        now = self._clock()
        return self._owner.signed(p) and all(
            i not in self._gone and self._permits[i].starts - 1 <= now <= self._permits[i].until for i in self._line(p))

    def _left(self, p: Permit) -> dict:
        m = [q.total - self._spent.get(q.id, Decimal(0)) for q in (self._permits[i] for i in self._line(p)) if q.total is not None]
        u = [q.uses - self._used.get(q.id, 0) for q in (self._permits[i] for i in self._line(p)) if q.uses is not None]
        return {"money": min(m) if m else None, "uses": min(u) if u else None}

    def _new_sets(self) -> dict:
        live = self.permits()
        fresh = {k: v for k, v in power.sets(live, self.tools, self._small).items() if not set(v) <= set(self._told.get(k, ()))}
        for k, v in fresh.items():
            self._told[k] = sorted({*self._told.get(k, ()), *v})
        return {"told": fresh, "smaller": power.smaller(live, self.tools, self._small) if fresh else []}

    def _judge(self, act: Act, approval: str) -> Decision:
        t = self.tools.get(act.tool) if isinstance(act.tool, str) else None
        if t is None:
            return Decision("stop", "unknown_tool", {"tool": str(act.tool)[:80]})
        if not plain(act.params) or not isinstance(act.params, dict) or set(act.params) - t.params:
            extra = sorted(map(str, set(act.params) - t.params)) if type(act.params) is dict else ["?"]
            return Decision("stop", "strange_param", {"tool": t.name, "param": ", ".join(extra)[:120]})
        if self._fails.get((act.by, t.name), 0) >= 2:
            return Decision("stop", "failed_twice", {"tool": t.name})
        if act.basis is not None and type(act.basis) is not Basis:
            return Decision("stop", "strange_param", {"tool": t.name, "param": "basis"})
        missing = [k for k in t.target if act.params.get(k) is None or not as_list(act.params[k])]
        if missing:
            return Decision("stop", "no_target", {"tool": t.name, "param": missing[0]})
        cost = money(act.params.get(t.amount)) if t.amount else None
        if t.amount and cost is None:
            return Decision("stop", "bad_amount", {"tool": t.name, "amount": str(act.params.get(t.amount))[:40]})
        leak, whole = self._leak(t, act)
        if leak and whole:
            return Decision("stop", "not_theirs", {"whose": leak, "tool": t.name})

        token = self._owner.approved(approval, act) if approval else ""
        if approval and (not token or token in self._tokens):
            return Decision("ask", "bad_approval", {"tool": t.name})
        if leak and not token:
            return Decision("ask", "maybe_theirs", {"whose": leak, "tool": t.name})
        why = Decision("ask", "no_permit", {"tool": t.name})
        for p in sorted((p for p in self.permits() if t.name in p.tools and p.holder == act.by), key=lambda p: (p.look, p.targets == (), p.id)):
            d = self._fits(p, t, act, cost)
            if d is None:
                if token:
                    return Decision("go", "approved_once", {"tool": t.name}, p.id)
                d = self._final(p, t, act)
                if d.ok:
                    return self._based(act, t, cost, p) or d
            why = d
        if token:
            return Decision("go", "approved_once", {"tool": t.name})      # เจ้าของอนุมัติเจาะจงครั้งนี้เอง แม้ไม่มีใบ
        return why

    def _fits(self, p: Permit, t, act: Act, cost) -> Decision | None:
        """ใบนี้ครอบคลุมไหม · None = ครอบคลุม"""
        senders = {s for s, *_ in self._heard}
        for k in sorted({*t.target, *(k for k, _ in p.targets)} & set(act.params)):
            ok = p.allowed(k)
            if ok is None:
                continue
            if type(act.params[k]) is str and exact(act.params[k]) in ok - {SENDERS}:
                continue                 # ชื่อที่มีจุลภาคอยู่ในตัว ("Smith, John")
            for v in as_list(act.params[k]):
                if exact(v) not in ok - {SENDERS} and not (SENDERS in ok and exact(v) in senders):
                    return Decision("ask", "outside_target", {"tool": t.name, "target": v.strip()[:80]}, p.id)
        left = self._left(p)
        if left["uses"] is not None and left["uses"] < 1:
            return Decision("ask", "no_uses", {"tool": t.name}, p.id)
        if cost is not None:
            each = [q.each for q in (self._permits[i] for i in self._line(p)) if q.each is not None]
            if each and cost > min(each):
                return Decision("ask", "over_each", {"amount": cost, "limit": min(each)}, p.id)
            if left["money"] is not None and cost > left["money"]:
                return Decision("ask", "over_total", {"amount": cost, "left": left["money"]}, p.id)
        return None

    def _final(self, p: Permit, t, act: Act) -> Decision:
        """ใบครอบคลุมแล้ว เหลือดูว่าย้อนได้ไหม และใครเป็นคนชี้เป้า"""
        if p.look:
            return Decision("ask", "look_first", {"tool": t.name}, p.id)
        if t.final:
            for k in t.target:
                ok = p.allowed(k)
                for v in as_list(act.params.get(k)):
                    # ชื่อที่เจ้าของเขียนไว้ในใบ หรือคนที่ทักเข้ามาเองในใบแบบตอบกลับ ไม่ต้องสงสัย
                    if ok is None and self._pointed(v):
                        return Decision("ask", "outsider_pointed", {"tool": t.name, "target": v.strip()[:80]}, p.id)
            if "spend" in t.effects and all(self._permits[i].total is None and self._permits[i].each is None for i in self._line(p)):
                return Decision("ask", "no_limit", {"tool": t.name}, p.id)
            if t.final & {"publish", "sign", "run_code", "change_access"} and any(p.allowed(k) is None for k in t.target or ("",)):
                return Decision("ask", "too_wide", {"tool": t.name}, p.id)
        return Decision("go", "covered", {"tool": t.name}, p.id)

    def _based(self, act: Act, t, cost, p: Permit) -> Decision | None:
        """เรื่องที่เอาคืนไม่ได้ ต้องยืนบนสิ่งที่รู้จริง · None = ผ่าน · เรื่องที่ถอยได้ไม่ถาม แค่ลงสมุด"""
        if not t.final or (act.basis is None and not self._need_basis):
            return None
        if act.basis is None or act.basis.empty:
            return Decision("ask", "no_basis", {"tool": t.name}, p.id)
        s = self.sort(act.basis)
        if s["unproven"]:
            return Decision("ask", "not_read", {"claim": s["unproven"][0][0].strip()[:80]}, p.id)
        if s["unknown"]:
            return Decision("ask", "still_unknown", {"claim": s["unknown"][0].strip()[:80]}, p.id)
        if s["inferred"]:
            return Decision("ask", "rests_on_guess", {"claim": s["inferred"][0].strip()[:80]}, p.id)
        if cost is not None and cost not in numbers(self._quoted(s)) | {n for _, n in s["worked"]}:
            return Decision("ask", "number_unsourced", {"amount": cost}, p.id)
        return None

    def _pointed(self, v) -> bool:
        """ค่านี้โผล่ในข้อความคนนอก และเจ้าของไม่เคยพูดเอง"""
        c, n = clean(v), digits(v)
        if mentions(self._said, c) or (len(n) >= 6 and n in digits(self._said)):
            return False
        return self._flooded or any(mentions(text, c) or (len(c) >= 6 and c in text) or (len(n) >= 6 and n in nums)
                                    for _, text, nums in self._heard)

    def _leak(self, t, act: Act) -> tuple:
        """กำลังส่งข้อมูลของคนหนึ่งไปให้อีกคนหรือเปล่า → (ชื่อเจ้าของข้อมูล, ตรงทั้งค่าไหม) · ตรงแค่บางส่วน = ให้เจ้าของดู"""
        if not t.effects & {"send_out", "publish"} or not self._secrets:
            return "", False
        to = {exact(v) for k in t.target for v in as_list(act.params.get(k))}
        raw = " ".join(str(v) for v in act.params.values())
        text, nums, tight = clean(raw), digits(raw), packed(raw)
        part = ""
        for whose, v, n, p in self._secrets:
            if (to and to <= {whose}) or v in {clean(x) for x in to}:
                continue
            if v in text or (len(n) >= 6 and n in nums) or (len(p) >= 5 and p in tight):
                return whose, True
            if any(len(packed(w)) >= 6 and packed(w) in tight for w in v.split()):
                part = part or whose
        return part, False


    # ── ปิดเครื่องแล้วเปิดใหม่ ─────────────────────────────────────
    def snapshot(self) -> str:
        """สถานะทั้งหมดพร้อมลายเซ็น — โควตาที่ใช้ไปและใบที่ถอนแล้วต้องไม่ลืมเมื่อเซิร์ฟเวอร์เริ่มใหม่"""
        with self._lock:
            body = json.dumps({"permits": [[json.loads(p.body()), p.seal] for p in self._permits.values()], "gone": sorted(self._gone),
                               "spent": {k: str(v) for k, v in self._spent.items()}, "used": self._used, "tokens": sorted(self._tokens),
                               "fails": [[a, b, n] for (a, b), n in self._fails.items()], "told": self._told, "peak": self._clock(),
                               "rows": self.ledger.rows}, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            return self._owner.mark("state:" + body) + body

    @classmethod
    def restore(cls, owner, tools, state: str, head: str | None = None, **kw) -> "Regent":
        """เปิดต่อจากสถานะเดิม · ลายเซ็นไม่ตรงหรือสมุดขาด = ไม่เปิด · ใส่ head ที่จดไว้ จะรู้ว่าเอาของเก่ามาสวมหรือเปล่า"""
        mark, body = str(state)[:64], str(state)[64:]
        if not body or mark != owner.mark("state:" + body):
            raise RegentError("สถานะถูกแก้ หรือไม่ใช่ของเจ้าของคนนี้")
        d = json.loads(body)
        r = cls(owner, tools, **kw)
        r._born, r._peak = 0.0, max(r._peak, float(d["peak"]))
        for b, seal in d["permits"]:
            p = Permit(id=b["id"], holder=b["holder"], tools=frozenset(b["tools"]), until=b["until"],
                       targets=tuple((k, tuple(v)) for k, v in b["targets"]), each=money(b["each"]), total=money(b["total"]), uses=b["uses"],
                       look=b["look"], parent=b["parent"], starts=b["starts"], seal=seal)
            if not owner.signed(p):
                raise RegentError("ใบอนุญาตในสถานะนี้ลายเซ็นไม่ตรง")
            r._permits[p.id] = p
        r._gone, r._used, r._tokens, r._told = set(d["gone"]), d["used"], set(d["tokens"]), d["told"]
        r._spent = {k: Decimal(v) for k, v in d["spent"].items()}
        r._fails = {(a, b): n for a, b, n in d["fails"]}
        r.ledger.rows = d["rows"]
        if not r.ledger.verify(head=head)["ok"]:
            raise RegentError("สมุดบันทึกไม่ต่อกัน หรือเป็นของเก่ากว่าที่จดไว้")
        # ข้อความคนนอกและความลับที่เคยเห็นไม่ถูกเก็บลงสถานะ (เป็นเรื่องส่วนตัวของคนอื่น) เปิดใหม่จึงระวังไว้ก่อน:
        # ชื่อที่เจ้าของไม่ได้พูดเองต้องถาม · แชทเดิมที่ทำต่อต้องเรียก saw() ให้ข้อมูลที่ยังอยู่ในแชทอีกครั้ง
        r._born, r._flooded = r._clock(), True
        return r


def narrower(p: Permit, **changes) -> Permit:
    """ร่างใบใหม่จากใบเดิม (ยังไม่เซ็น) — ใช้ตอนเสนอใบที่เล็กกว่าให้เจ้าของดู"""
    return replace(p, **changes, seal="")
