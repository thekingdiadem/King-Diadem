"""ทั้งรอบ Premium ผ่าน webhook ที่เซ็นจริง: สมัคร → /me เห็น premium → Stripe ส่งซ้ำ → ยกเลิก → /me กลับเป็นปกติ

เทสต์อื่นตรวจทีละ event · ไฟล์นี้ตรวจว่าสิ่งที่ผู้ใช้เห็นในหน้าเว็บ (/me → การ์ด Premium ซ่อน/โชว์) ตรงกับที่จ่ายจริงตลอดรอบ
"""
import uuid

import stripe

from tests.test_stripe_real_objects import SECRET, _obj, _signed_post


def test_subscribe_then_cancel_is_reflected_in_me(user, monkeypatch):
    monkeypatch.setenv("STRIPE_WEBHOOK_SECRET", SECRET)
    monkeypatch.setenv("STRIPE_PREMIUM_PRICE_ID", "price_prem")
    monkeypatch.setattr(stripe.checkout.Session, "list_line_items",
                        lambda sid: _obj({"object": "list", "data": [{"price": {"id": "price_prem"}, "quantity": 1}]}))
    monkeypatch.setattr(stripe.Subscription, "retrieve", lambda sid: _obj({"id": sid, "status": "active"}))

    assert user.get("/me").json()["premium"] is False      # ก่อนจ่าย: การ์ด Premium ยังโชว์

    tag = uuid.uuid4().hex[:10]
    cus, sub = "cus_" + tag, "sub_" + tag
    paid = {"id": "evt_cs_" + tag, "object": "event", "type": "checkout.session.completed", "data": {"object": {
        "id": "cs_" + tag, "object": "checkout.session", "payment_status": "paid", "mode": "subscription",
        "client_reference_id": user.email, "customer": cus, "subscription": sub}}}
    assert _signed_post(user, paid).status_code == 200
    me = user.get("/me").json()
    assert me["premium"] is True                            # จ่ายแล้ว: การ์ดซ่อน ปุ่มเครดิตบอกข้อความที่เหลือ
    credits = me["credits"]

    r = _signed_post(user, paid)                            # Stripe ส่ง event เดิมซ้ำ
    assert r.status_code == 200 and r.json()["status"] == "duplicate"
    assert user.get("/me").json()["credits"] == credits     # ไม่ได้เครดิตซ้ำ

    cancel = {"id": "evt_del_" + tag, "object": "event", "type": "customer.subscription.deleted",
              "data": {"object": {"id": sub, "object": "subscription", "customer": cus}}}
    assert _signed_post(user, cancel).status_code == 200
    assert user.get("/me").json()["premium"] is False       # ยกเลิกแล้ว: กลับเป็นผู้ใช้ปกติ การ์ดโชว์อีกครั้ง
