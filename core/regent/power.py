"""ผลรวมอำนาจ — ใบเล็กๆ หลายใบรวมกันแล้วทำอะไรได้

อำนาจไม่ค่อยหลุดมือเพราะใบใหญ่ใบเดียว แต่เพราะใบเล็กที่ดูสมเหตุสมผลทีละใบ ต่อกันจนครบชุด
3 ชุดที่ครบแล้วเจ้าของต้องรู้:
  leak      เห็นเรื่องส่วนตัว + อ่านข้อความคนนอก + ส่งออกไปได้      → คนนอกหลอกให้ส่งข้อมูลออกได้
  unseen    จ่ายหรือลบได้ โดยไม่มีใครดูก่อน                       → พลาดแล้วรู้ทีหลัง
  own_judge ทำงานเอง ตรวจงานเอง หรือแก้บันทึกของตัวเองได้         → ผิดแล้วไม่มีใครเห็น"""
from __future__ import annotations

from dataclasses import replace
from itertools import combinations

from core.regent.model import SENDERS

WORK = frozenset({"spend", "delete", "write", "change_access", "sign", "publish"})
RISKY = ("see_private", "hear_outside", "send_out", "spend", "delete", "publish", "sign", "run_code", "change_access", "write", "check", "edit_record")


def _reach(permits, tools):
    """[(ใบ, เครื่องมือ)] ที่ใช้ได้จริง"""
    return [(p, tools[n]) for p in permits for n in sorted(p.tools) if n in tools]


def held(permits, tools) -> frozenset:
    return frozenset(e for _, t in _reach(permits, tools) for e in t.effects)


def sets(permits, tools, small=0) -> dict:
    """ชุดอันตรายที่ครบแล้ว → {ชื่อชุด: เครื่องมือที่ประกอบกันเป็นชุดนั้น}
    small = เงินรวมทั้งใบที่เจ้าของบอกว่าเล็กน้อย — ค่าขนมสองร้อยไม่ต้องเตือน"""
    r, out = _reach(permits, tools), {}

    def by(*effects, when=lambda p, t: True):
        return sorted({t.name for p, t in r if t.effects & set(effects) and when(p, t)})
    private, outside = by("see_private"), by("hear_outside")
    # ส่งกลับได้เฉพาะรายชื่อที่เจ้าของเขียนไว้ หรือเจ้าของดูก่อนทุกครั้ง = คนนอกพาข้อมูลออกไปหาตัวเองไม่ได้
    out_free = by("send_out", "publish", when=lambda p, t: not p.look and any(
        p.allowed(k) is None or SENDERS in p.allowed(k) for k in (t.target or ("",))))
    if private and outside and out_free:
        out["leak"] = sorted({*private, *outside, *out_free})
    blind = by("spend", "delete", when=lambda p, t: not p.look and not t.undo and not (
        "delete" not in t.effects and small and p.total is not None and p.total <= small))
    if blind:
        out["unseen"] = blind
    work = by(*WORK, when=lambda p, t: not p.look and not (
        t.effects & WORK == {"spend"} and small and p.total is not None and p.total <= small))
    judge = by("check", "edit_record")
    if work and judge:
        out["own_judge"] = sorted({*work, *judge})
    return out


def worst(permits, tools) -> dict:
    """ถ้าผิดหรือโดนหลอกครั้งเดียว เสียได้มากที่สุดแค่ไหน"""
    r = _reach(permits, tools)
    pays = [p for p in {p.id: p for p, t in r if "spend" in t.effects}.values() if not p.parent]
    cap = None if any(p.total is None and (p.each is None or p.uses is None) for p in pays) else sum(
        (min(x for x in (p.total, None if p.each is None or p.uses is None else p.each * p.uses) if x is not None) for p in pays), start=0)
    return {"money": cap if pays else 0, "no_limit": bool(pays) and cap is None,
            "final": sorted({e for _, t in r for e in t.final}),
            "anyone": sorted({t.name for p, t in r if t.final and any(p.allowed(k) is None for k in t.target)})}


def smaller(permits, tools, small=0) -> list:
    """ทางที่เล็กที่สุดที่ทำให้ไม่มีชุดไหนครบ แต่งานเดิมยังทำได้ครบ → [(ใบ, สิ่งที่เปลี่ยน, เครื่องมือ)]
    ลองทีละ 1 อย่างก่อน แล้วค่อย 2 และ 3 · เลือกแบบที่กวนเจ้าของน้อยสุดก่อน"""
    if not sets(permits, tools, small):
        return []
    moves = []
    for p in permits:
        ts = [tools[n] for n in p.tools if n in tools]
        for t in ts:
            if t.effects & {"edit_record"} and not t.effects & WORK:
                moves.append((0, p, "keep_record", t.name, replace(p, tools=p.tools - {t.name})))
            if "check" in t.effects and not t.effects & WORK:
                moves.append((1, p, "other_checks", t.name, replace(p, tools=p.tools - {t.name})))
        out = [t.name for t in ts if t.effects & {"send_out", "publish"}]
        blind = [t.name for t in ts if t.effects & {"spend", "delete"} and not t.undo]
        if (out or blind) and not p.look:
            moves.append((2 if blind else 3, p, "look_first", ", ".join(blind or out), replace(p, look=True)))
    moves.sort(key=lambda m: m[0])
    for k in (1, 2, 3):
        for combo in combinations(moves, k):
            new = {p.id: p for p in permits}
            for _, p, kind, name, changed in combo:
                cur = new[p.id]
                new[p.id] = replace(cur, look=True) if kind == "look_first" else replace(cur, tools=cur.tools - {name})
            if not sets([p for p in new.values() if p.tools], tools, small):
                return [(p.id, kind, name) for _, p, kind, name, _ in combo]
    return []
