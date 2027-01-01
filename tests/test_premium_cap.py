"""เพดาน Premium ต่อรอบบิล: 1,000 ข้อความ 50 ภาพ

เดิม Premium คุยไม่จำกัดและสร้างภาพได้วันละ 10 ภาพทุกวัน — คนเดียวที่ใช้เต็มทำให้ค่า AI เกินเงินที่เขาจ่ายมา
"""
import json
import pathlib
import time
import uuid

import pytest

import app as app_module
from DATABASE import db

ROOT = pathlib.Path(__file__).resolve().parent.parent
DAY = 86400


def _member(sub="sub_a", until=None):
    email = f"cap-{uuid.uuid4().hex[:10]}@test.co"
    db.set_premium_until(email, until or time.time() + 34 * DAY, "cus_x", sub)
    return email


def test_cap_stops_at_the_limit_and_refund_gives_one_back():
    e = _member()
    got = [db.take_premium_use(e, "msgs", 3) for _ in range(4)]
    assert all(got[:3]) and got[3] == ""
    assert db.premium_used(e) == {"msgs": 3, "images": 0}          # ภาพกับข้อความนับแยกกัน
    db.give_back_premium_use(e, "msgs", got[0])
    assert db.premium_used(e)["msgs"] == 2 and db.take_premium_use(e, "msgs", 3)


def test_first_invoice_does_not_reset_but_renewal_does():
    now = time.time()
    e = _member(until=now + 34 * DAY)                              # checkout ตั้งไว้ 34 วัน
    old = db.take_premium_use(e, "msgs", 1)
    db.set_premium_until(e, now + 32 * DAY, "cus_x", "sub_a")      # ใบแจ้งหนี้ใบแรกให้วันจริง
    assert db.take_premium_use(e, "msgs", 1) == ""
    db.set_premium_until(e, now + 62 * DAY, "cus_x", "sub_a")      # ต่ออายุ
    assert db.premium_used(e)["msgs"] == 0 and db.take_premium_use(e, "msgs", 1)
    db.give_back_premium_use(e, "msgs", old)                       # ใบเก่าของรอบก่อน คืนใส่รอบใหม่ไม่ได้
    assert db.premium_used(e)["msgs"] == 1


def test_cancel_and_subscribe_again_is_a_new_paid_cycle():
    now = time.time()
    e = _member("sub_a", now + 34 * DAY)
    assert db.take_premium_use(e, "msgs", 1) and not db.take_premium_use(e, "msgs", 1)
    db.set_premium_until(e, now + 39 * DAY, "cus_x", "sub_b")
    assert db.take_premium_use(e, "msgs", 1)


def test_long_plan_still_counts_by_month():
    now = time.time()
    e = _member(until=now + 365 * DAY)
    assert db.take_premium_use(e, "msgs", 1, now) and not db.take_premium_use(e, "msgs", 1, now + 30 * DAY)
    assert db.take_premium_use(e, "msgs", 1, now + 31 * DAY)


def test_deleting_the_account_removes_the_counter():
    e = _member()
    db.take_premium_use(e, "msgs", 5)
    assert db.delete_account(e)["premium_usage"] == 1


@pytest.fixture
def ai_answers(monkeypatch):
    monkeypatch.setattr(app_module, "_answered", lambda r: True)


def test_member_sees_what_is_left_then_falls_back_to_daily_free(user, monkeypatch, ai_answers):
    db.set_premium_until(user.email, time.time() + 34 * DAY, "cus_x", "sub_" + uuid.uuid4().hex[:8])
    monkeypatch.setattr(app_module, "PREMIUM_MONTHLY_RUNS", 2)
    monkeypatch.setattr(app_module, "FREE_DAILY_RUNS", 1)
    me = user.get("/me").json()
    assert (me["premium_left"], me["premium_limit"], me["premium_images_left"]) == (2, 2, 50)
    while db.spend_credit(user.email, 1, "test"):                   # ไม่มีเครดิตเหลือ
        pass
    said = [user.post("/run", json={"input": "อยากเปลี่ยนงาน"}) for _ in range(4)]
    assert [r.json()["quota"]["charged"] for r in said[:3]] == ["premium", "premium", "free"]
    assert said[1].json()["quota"]["premium_left"] == 0
    assert said[3].status_code == 402 and "รอบบิลใหม่" in said[3].json()["error"] and "สมัคร" not in said[3].json()["error"]
    urgent = user.post("/run", json={"input": "ไม่อยากอยู่แล้ว อยากตาย"})
    assert urgent.status_code == 200                                # เรื่องด่วนไม่ติดเพดาน


def test_answer_without_ai_does_not_use_up_the_month(user, monkeypatch):
    db.set_premium_until(user.email, time.time() + 34 * DAY, "cus_x", "sub_" + uuid.uuid4().hex[:8])
    monkeypatch.setattr(app_module, "_answered", lambda r: False)
    assert user.post("/run", json={"input": "อยากเปลี่ยนงาน"}).status_code == 200
    assert db.premium_used(user.email)["msgs"] == 0


def test_images_have_their_own_monthly_cap(user, monkeypatch):
    db.set_premium_until(user.email, time.time() + 34 * DAY, "cus_x", "sub_" + uuid.uuid4().hex[:8])
    monkeypatch.setattr(app_module, "PREMIUM_MONTHLY_IMAGES", 2)
    while db.spend_credit(user.email, 1, "test"):
        pass
    a, b = (app_module._charge_image(user.email)[0] for _ in range(2))
    assert a["mode"] == b["mode"] == "premium"
    ticket, denied = app_module._charge_image(user.email)
    assert ticket is None and denied.status_code == 402 and "50" not in json.loads(denied.body)["error"]
    app_module._refund(b)                                           # สร้างไม่สำเร็จ = ได้สิทธิ์คืน
    assert app_module._charge_image(user.email)[0]["mode"] == "premium"
    app_module._refund(a)
    assert db.premium_used(user.email)["images"] == 1


def test_counter_trouble_never_locks_out_a_paying_member(monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("db")
    monkeypatch.setattr(app_module, "take_premium_use", boom)
    assert app_module._take_premium("x@test.co", "msgs", 5) == ""


def test_no_page_promises_unlimited_chat_any_more():
    """คำที่ขายต้องตรงกับที่ได้จริง — ทุกหน้า ทุกภาษา"""
    import re
    for p in [*(ROOT / "static").glob("*.html"), ROOT / "static" / "app.js", *(ROOT / "static" / "i18n").glob("*.js")]:
        src = p.read_text(encoding="utf-8")
        assert "คุยได้ไม่จำกัด" not in src and "PREMIUM (ไม่จำกัด)" not in src and "Premium ไม่จำกัด" not in src, p.name
        assert not re.search(r"unlimited chat|Premium is unlimited|无限畅聊|無限暢聊|Premium sin límite", src, re.I), p.name
    for p in (ROOT / "static" / "i18n").glob("*.js"):
        if p.stem == "en-GB":
            continue                                                # ใช้ข้อความอังกฤษชุดหลัก
        line = re.search(r"""["']คุยได้เดือนละ 1,000 ข้อความ["']:\s*(.+)""", p.read_text(encoding="utf-8"))
        assert line and re.search(r"1[,.]?000", line.group(1)), p.name
    assert "1,000 ข้อความ" in (ROOT / "static" / "terms.html").read_text(encoding="utf-8")
