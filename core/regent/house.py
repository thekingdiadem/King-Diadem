"""บัญชีอำนาจของบ้านตัวเอง — เว็บนี้ทำอะไรออกไปข้างนอกได้บ้าง ลบอะไรได้บ้าง และใครเป็นคนสั่ง

จะบอกคนอื่นให้ดูว่าอำนาจอยู่ที่ใคร ต้องบอกของตัวเองได้ก่อน ตารางข้างล่างเขียนด้วยมือ
แต่ scan() อ่านโค้ดจริงทุกครั้งที่รันเทสต์ (tests/test_regent_house.py) โค้ดไหนต่อเน็ต ตัดเงิน ส่งข้อความ
หรือลบข้อมูล โดยไม่มีชื่อในตาราง = เทสต์แดง จึงเพิ่มอำนาจให้เว็บเงียบๆ ไม่ได้

คนสั่งมี 5 แบบ:
  user   ผู้ใช้กดเอง ทำกับของตัวเอง         lyla  AI ที่ตอบแชท
  clock  งานตามเวลา ไม่มีคนดูตอนทำ         bank  Stripe แจ้งเข้ามา
  boss   เจ้าของสั่งด้วยมือ

ดูทั้งบัญชี: python -m core.regent.house"""
from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import NamedTuple

from core.regent.model import Permit, Tool
from core.regent.power import sets

ROOT = Path(__file__).resolve().parents[2]
CODE = ("app.py", "core", "DATABASE", "ENGINE", "AI", "AI_KERNEL", "DOMAINS", "SIMULATIONS", "WORLD_MODEL",
        "GLOBAL_NODE", "INTERFACE", "KERNEL", "NETWORK", "SECURITY", "MODELS", "report_engine.py")

WHO = {"user": "ผู้ใช้กดเอง กับของตัวเอง", "lyla": "AI ที่ตอบแชท", "clock": "งานตามเวลา ไม่มีคนดูตอนทำ",
       "bank": "Stripe แจ้งเข้ามา", "boss": "เจ้าของสั่งด้วยมือ"}


class Power(NamedTuple):
    at: str                 # ไฟล์:ฟังก์ชัน
    who: str
    effects: str            # ชื่อผลใน model.EFFECTS คั่นด้วยเว้นวรรค
    what: str               # ประโยคที่คนอ่าน
    to: str = ""            # ปลายทางที่ตายตัว ("" = ไม่ได้ส่งออกไปหาใคร)
    guard: str = ""         # อะไรคุมอยู่
    undo: bool = False


_AI = "ผู้ให้บริการ AI"
HOUSE: tuple[Power, ...] = (
    # ── AI ที่ตอบแชท: ส่งข้อความของผู้ใช้ไปหาผู้ให้บริการ AI แล้วเอาคำตอบกลับมา ไม่มีเครื่องมืออื่นในมือ
    Power("core/llm_gemini.py:_call", "lyla", "see_private hear_outside send_out", "ส่งข้อความแชทไปให้ Gemini คิดคำตอบ", _AI, "ซ่อนอีเมล รหัสผ่าน และเลขยาวก่อนส่ง · ชื่อคนไม่ได้ซ่อน"),
    Power("core/llm_anthropic.py:generate", "lyla", "see_private hear_outside send_out", "ส่งข้อความแชทไปให้ Claude คิดคำตอบ", _AI, "ซ่อนอีเมล รหัสผ่าน และเลขยาวก่อนส่ง · ชื่อคนไม่ได้ซ่อน"),
    Power("core/llm_openai_compat.py:_post", "lyla", "see_private hear_outside send_out", "ส่งข้อความแชทไปให้ AI ตัวสำรองคิดคำตอบ", _AI, "ซ่อนอีเมล รหัสผ่าน และเลขยาวก่อนส่ง · ชื่อคนไม่ได้ซ่อน"),
    Power("app.py:_analyze_image_sync", "lyla", "see_private hear_outside send_out", "ส่งรูปที่ผู้ใช้แนบไปให้ AI ดู", _AI, "เฉพาะรูปที่ผู้ใช้แนบเอง"),
    Power("core/image_gen.py:generate", "lyla", "see_private send_out", "ส่งคำบรรยายไปให้ AI วาดภาพ", _AI, "มีเพดานภาพต่อวัน"),

    # ── เงิน: ทุกทางจบที่หน้า Stripe ที่ผู้ใช้กดจ่ายเอง เว็บนี้ตัดบัตรใครเองไม่ได้
    Power("app.py:create_checkout", "user", "send_out", "เปิดหน้าจ่ายเงินซื้อเครดิต", "Stripe", "ผู้ใช้กดจ่ายเองบนหน้า Stripe"),
    Power("app.py:create_subscription", "user", "send_out", "เปิดหน้าสมัครแพ็กเกจ", "Stripe", "ผู้ใช้กดจ่ายเองบนหน้า Stripe"),
    Power("app.py:wallet_topup", "user", "send_out", "เปิดหน้าเติมเงิน", "Stripe", "ผู้ใช้กดจ่ายเองบนหน้า Stripe"),
    Power("app.py:billing_portal", "user", "send_out", "เปิดหน้าจัดการแพ็กเกจ", "Stripe", "เปิดได้เฉพาะบัญชีตัวเอง"),
    Power("app.py:account_delete", "user", "delete send_out", "ยกเลิกแพ็กเกจแล้วลบบัญชี", "Stripe", "พิมพ์อีเมลตัวเองยืนยัน และรหัสสองชั้นถ้าเปิดไว้"),
    Power("app.py:pricing", "user", "read", "ถามราคาปัจจุบันจาก Stripe", "Stripe"),
    Power("app.py:_handle_stripe_event", "bank", "see_private write", "เติมเครดิตหรือเปิดแพ็กเกจเมื่อ Stripe บอกว่าจ่ายแล้ว", "Stripe", "ตรวจลายเซ็นของ Stripe และนับครั้งเดียวต่อใบ"),
    Power("app.py:_purchase_of_charge", "bank", "read", "หาใบซื้อของยอดที่ถูกคืนเงิน", "Stripe"),
    Power("app.py:_end_refunded_premium", "bank", "read write", "ปิด Premium ของงวดที่คืนเงินเต็มจำนวนแล้ว", "Stripe", "ตรวจลายเซ็นของ Stripe และเฉพาะงวดปัจจุบันที่คืนเต็ม ไม่ยกเลิกแพ็กเกจใน Stripe ให้"),
    Power("DATABASE/db.py:release_stripe_event", "bank", "write", "ปล่อยใบแจ้งที่ทำไม่สำเร็จให้ Stripe ส่งใหม่", "", "ตัวนับกันเติมซ้ำยังอยู่", True),

    # ── ส่งถึงคน
    Power("core/history_export.py:send_history_email", "user", "see_private send_out", "ส่งประวัติแชทเข้าอีเมลเจ้าของบัญชี", "อีเมลของบัญชีนั้น", "ส่งได้เฉพาะอีเมลของบัญชีที่กดขอ"),
    Power("core/push_alerts.py:send", "clock", "send_out", "แจ้งเตือนภัยใกล้ตัวเข้ามือถือ", "คนที่กดรับแจ้งเตือน", "ผู้รับกดเปิดเอง ปิดได้ทุกเมื่อ"),

    # ── ดูข้อมูลสาธารณะ: อ่านอย่างเดียว ไม่ส่งเรื่องของผู้ใช้ออกไป
    Power("core/world_watch.py:_http_get", "clock", "read", "อ่านข่าวภัยและโรคระบาด", "แหล่งข้อมูลสาธารณะ"),
    Power("core/hazards.py:_http_get", "clock", "read", "อ่านข้อมูลภัยธรรมชาติ", "แหล่งข้อมูลสาธารณะ"),
    Power("core/quakes.py:_http_get", "clock", "read", "อ่านข้อมูลแผ่นดินไหว", "แหล่งข้อมูลสาธารณะ"),
    Power("core/local_weather.py:_http_get", "user", "read send_out", "ถามอากาศตรงตำแหน่งที่ผู้ใช้อนุญาต", "บริการพยากรณ์อากาศ", "พิกัดปัดหยาบระดับสิบกิโลเมตร ไม่ส่งว่าใคร"),
    Power("core/food_prices.py:_http_get", "clock", "read", "อ่านราคาอาหาร", "แหล่งข้อมูลสาธารณะ"),
    Power("core/food_prices.py:_snapshot_rows", "clock", "read", "อ่านราคาอาหารชุดที่เก็บไว้", "แหล่งข้อมูลสาธารณะ"),
    Power("AI/civilization_learning.py:_fetch_signal", "clock", "read", "อ่านตัวเลขระดับโลก", "แหล่งข้อมูลสาธารณะ"),
    Power("DATABASE/turso.py:client", "clock", "see_private write", "คุยกับฐานข้อมูลของเว็บเอง", "ฐานข้อมูลของเว็บ", "กุญแจอยู่ในเซิร์ฟเวอร์"),

    # ── ผู้ใช้ลบของตัวเอง
    Power("DATABASE/db.py:clear_memory", "user", "delete", "ล้างความจำแชทของตัวเอง", "", "ผู้ใช้กดเอง"),
    Power("DATABASE/db.py:delete_chat_state", "user", "delete", "ลบประวัติแชทของตัวเอง", "", "ผู้ใช้กดเอง"),
    Power("DATABASE/db.py:delete_account", "user", "delete", "ลบทุกอย่างของบัญชีตัวเอง", "", "พิมพ์อีเมลตัวเองยืนยัน"),
    Power("DATABASE/db.py:twofa_disable", "user", "change_access", "ปิดรหัสสองชั้นของตัวเอง", "", "ต้องใส่รหัสจากแอปก่อน"),
    Power("DATABASE/db.py:claim_verified_email", "user", "change_access", "ล้างรหัสผ่านเก่าเมื่อเจ้าของอีเมลตัวจริงเข้าด้วย Google", "", "Google ยืนยันอีเมลแล้ว"),
    Power("report_engine.py:delete_report", "user", "delete", "ลบรายงานของตัวเอง", "", "ลบได้เฉพาะรายงานในบัญชีตัวเอง หรือจากเครื่องที่ถือกุญแจลบ"),
    Power("core/push_alerts.py:unsubscribe", "user", "delete", "เลิกรับแจ้งเตือน", "", "ผู้ใช้กดเอง", True),

    # ── เงินที่จองไว้ระหว่างรอคำตอบ
    Power("DATABASE/db.py:close_charge", "user", "write", "ปิดใบจองเครดิตเมื่อได้คำตอบแล้ว"),
    Power("DATABASE/db.py:reclaim_stale_charges", "clock", "write", "คืนเครดิตที่จองค้างไว้ให้ผู้ใช้"),

    # ── กวาดของหมดอายุ: ลบตามอายุเท่านั้น ไม่เลือกเนื้อหา
    Power("core/housekeeping.py:_usage_daily", "clock", "delete", "ลบตัวนับโควตาเก่าเกิน 7 วัน", "", "ลบตามอายุเท่านั้น"),
    Power("core/housekeeping.py:_expired_reports", "clock", "delete", "ลบรายงานที่หมดอายุแล้ว", "", "ลบตามอายุเท่านั้น"),
    Power("report_engine.py:init_report_table", "clock", "delete", "ลบรายงานที่หมดอายุตอนเปิดเซิร์ฟเวอร์", "", "ลบตามอายุเท่านั้น"),
    Power("NETWORK/node_registry.py:remove_dead_nodes", "clock", "delete", "ลบเครื่องในเครือข่ายที่เงียบไปนาน", "", "ลบตามอายุเท่านั้น"),
    Power("core/admin_access.py:prune", "clock", "edit_record", "ลบบันทึกผู้ดูแลที่เก่าเกิน 1 ปี", "", "ลบตามอายุเท่านั้น"),
    Power("core/secret_audit.py:prune", "clock", "edit_record", "ลบบันทึกการซ่อนความลับที่เก่าเกิน 400 วัน", "", "ลบตามอายุเท่านั้น"),
    Power("core/push_alerts.py:_record", "clock", "delete", "ลบมือถือที่เลิกใช้แล้วออกจากรายชื่อแจ้งเตือน", "", "ลบเมื่อปลายทางบอกว่าไม่มีแล้ว"),
    Power("DATABASE/db.py:purge_unowned_history", "clock", "delete", "ลบประวัติเก่าที่ไม่มีเจ้าของ", "", "เฉพาะแถวที่ไม่รู้ว่าเป็นของใคร"),
    Power("DATABASE/db.py:metric_report", "clock", "delete", "ลบตัวนับสถิติเก่า", "", "ลบตามอายุเท่านั้น"),
    Power("DATABASE/db.py:record_waterline", "clock", "delete", "เก็บเส้นน้ำไว้เท่าที่ใช้ ตัดส่วนเก่า", "", "ลบตามจำนวนเท่านั้น"),
    Power("DATABASE/db.py:throttle_add", "clock", "delete", "ลบตัวนับกันยิงถี่ที่หมดเวลา", "", "ลบตามอายุเท่านั้น"),
    Power("DATABASE/db.py:topic_days_add", "clock", "delete", "ลบสถิติหัวข้อที่เก่าเกินกำหนด", "", "ลบตามอายุเท่านั้น"),
    Power("DATABASE/decision_history.py:clear_old_decisions", "boss", "delete", "ลบประวัติการตัดสินใจเก่า", "", "ไม่มีใครเรียกอัตโนมัติ"),
    Power("ENGINE/self_learning.py:record_decision", "clock", "delete", "เก็บตัวอย่างไว้เท่าที่ใช้ ตัดส่วนเก่า", "", "ลบตามจำนวนเท่านั้น"),
    Power("DATABASE/backup.py:backup_now", "clock", "delete", "ลบไฟล์ชั่วคราวตอนสำรองข้อมูล", "", "เฉพาะไฟล์ที่ตัวเองเพิ่งสร้าง", True),
    Power("DATABASE/backup.py:dump_cloud", "boss", "delete", "ลบไฟล์ที่ดึงลงมาไม่ครบ", "", "เฉพาะไฟล์ที่ตัวเองเพิ่งสร้าง", True),
    Power("DATABASE/backup.py:prune", "clock", "delete", "ลบชุดสำรองที่เก่าที่สุดเมื่อเกินจำนวน", "", "เหลือชุดล่าสุดไว้เสมอ"),
)

# ชุดอันตรายที่ครบอยู่จริงในบ้านนี้ และเหตุผลที่ยอมรับ · ครบชุดใหม่เมื่อไหร่เทสต์แดงจนกว่าจะมาเขียนเหตุผลตรงนี้
ACCEPTED = {
    ("clock", "unseen"): "งานกลางคืนลบของหมดอายุเองโดยไม่ถามใคร ยอมรับได้เพราะลบตามอายุหรือจำนวนเท่านั้น เลือกเนื้อหาไม่ได้",
    ("clock", "own_judge"): "งานเดียวกันนี้ลบบันทึกผู้ดูแลที่เก่าเกิน 1 ปีด้วย ยอมรับได้เพราะแก้บันทึกที่ใหม่กว่านั้นไม่ได้",
}

_OUT = re.compile(
    r"(?:httpx\.(?:get|post|put|delete|patch|request|stream|Client|AsyncClient)|requests\.(?:get|post|put|delete|patch|request|Session)"
    r"|aiohttp\.ClientSession|(?:urllib\.request\.)?urlopen|smtplib\.SMTP(?:_SSL)?|socket\.(?:socket|create_connection)"
    r"|subprocess\.\w+|os\.(?:system|popen|remove|unlink|rmdir)|shutil\.rmtree"
    r"|stripe\.[\w.]+\.(?:create|list|retrieve|cancel|delete|modify|confirm|capture|list_line_items)"
    r"|[\w.]*\.generate_content(?:_stream)?|[\w.]*\bmessages\.create|[\w.]*\bcompletions\.create)")
_REF = re.compile(r"stripe\.[\w.]+\.(?:cancel|delete|create|modify)")
_SQL = re.compile(r"\b(?:DELETE\s+FROM|DROP\s+TABLE|TRUNCATE)\b")


def _dotted(n) -> str:
    out = []
    while isinstance(n, ast.Attribute):
        out.append(n.attr)
        n = n.value
    return ".".join(reversed(out + ([n.id] if isinstance(n, ast.Name) else [])))


def found_in(source: str, name: str) -> set:
    """จุดที่มีอำนาจในโค้ดก้อนนี้ → {"ไฟล์:ฟังก์ชัน"} · อ่านโครงสร้างโค้ดจริง ไม่ใช่ค้นคำ คอมเมนต์จึงไม่นับ"""
    out, docs = set(), set()

    def walk(node, fn):
        for c in ast.iter_child_nodes(node):
            here = c.name if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef)) else fn
            if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)) and ast.get_docstring(c, False):
                docs.add(id(c.body[0].value))
            hit = (isinstance(c, ast.Call) and _OUT.fullmatch(_dotted(c.func))
                   or isinstance(c, ast.Attribute) and _REF.fullmatch(_dotted(c))
                   or isinstance(c, ast.Constant) and isinstance(c.value, str) and id(c) not in docs and _SQL.search(c.value))
            if hit:
                out.add(f"{name}:{here}")
            walk(c, here)
    tree = ast.parse(source)
    if ast.get_docstring(tree, False):
        docs.add(id(tree.body[0].value))
    walk(tree, "<module>")
    return out


def scan(root: Path = ROOT) -> set:
    out = set()
    for part in CODE:
        p = root / part
        files = [p] if p.is_file() else sorted(p.rglob("*.py")) if p.is_dir() else []
        for f in files:
            if f.resolve() != Path(__file__).resolve():
                out |= found_in(f.read_text(encoding="utf-8"), f.relative_to(root).as_posix())
    return out


def undeclared(root: Path = ROOT) -> tuple[list, list]:
    """(อำนาจที่โค้ดมีแต่ตารางไม่มี, ชื่อในตารางที่โค้ดไม่มีแล้ว)"""
    real, said = scan(root), {p.at for p in HOUSE}
    return sorted(real - said), sorted(said - real)


def standing(who: str) -> dict:
    """ชุดอันตรายที่ครบอยู่ในมือของคนสั่งแบบนี้ — ใช้กติกาเดียวกับที่เราใช้ดู AI ของคนอื่น"""
    mine = [p for p in HOUSE if p.who == who]
    tools = {p.at: Tool(p.at, p.effects.split(), target=("to",), amount="amount" if "spend" in p.effects else "", undo=p.undo) for p in mine}
    # ปลายทางตายตัว = คนนอกเปลี่ยนให้ส่งไปหาตัวเองไม่ได้ · ผู้ใช้กับเจ้าของกดเอง = มีคนดูก่อนเสมอ
    permits = [Permit(p.at, who, frozenset({p.at}), float("inf"), targets=(("to", (p.to or "ในเครื่อง",)),), look=who in ("user", "boss")) for p in mine]
    return sets(permits, tools)


def public() -> dict:
    """บัญชีแบบที่โชว์ให้คนทั่วไป (หน้า /power) — ไม่มีชื่อไฟล์"""
    return {"who": [{"label": label, "items": [{"what": p.what, "to": p.to, "guard": p.guard} for p in HOUSE if p.who == who],
                     "accepted": [why for (w, _), why in ACCEPTED.items() if w == who]} for who, label in WHO.items()]}


def report() -> str:
    out = []
    for who, label in WHO.items():
        out.append(f"\n{label}")
        for p in HOUSE:
            if p.who == who:
                out.append(f"  - {p.what}" + (f" → {p.to}" if p.to else "") + (f" · {p.guard}" if p.guard else ""))
        for s in standing(who):
            out.append(f"  ! ครบชุด {s}: {ACCEPTED.get((who, s), 'ยังไม่มีเหตุผลที่ยอมรับ')}")
    return "\n".join(out).strip()


if __name__ == "__main__":
    print(report())
