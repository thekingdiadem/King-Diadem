"""Stripe webhook: ล่มกลางทางแล้วส่งซ้ำต้องได้เครดิตครบครั้งเดียว · event มาไม่เรียงต้องไม่คืน premium"""
import json
import time
import uuid

import pytest
import stripe

from DATABASE.db import get_credits, get_premium_until, credit_history


@pytest.fixture
def hook(client, monkeypatch):
    ev = {}
    monkeypatch.setattr(stripe.Webhook, "construct_event", lambda payload, sig, secret: ev["e"])
    monkeypatch.setattr(stripe.Subscription, "retrieve", lambda sid: {"status": "active"})
    def post(e):
        ev["e"] = e
        # body = event จริง — webhook อ่าน event จาก JSON ที่ Stripe เซ็น (ไม่ใช่ผลของ construct_event)
        r = client.post("/webhook/stripe", content=json.dumps(e), headers={"stripe-signature": "s"})
        return r.status_code, r.json().get("status") or r.json().get("error")
    return post


def _topup(email, cs):
    return {"id": "evt_" + cs, "type": "checkout.session.completed", "data": {"object": {
        "id": cs, "payment_status": "paid", "client_reference_id": email, "currency": "thb",
        "amount_total": 5000, "metadata": {"kind": "wallet_topup", "email": email}}}}


def test_crash_after_grant_is_not_double_credited(hook, app_module, monkeypatch):
    email, cs = f"t{uuid.uuid4().hex[:8]}@x.co", "cs_" + uuid.uuid4().hex[:8]
    real_mark = app_module.mark_stripe_event
    monkeypatch.setattr(app_module, "mark_stripe_event", lambda *a: (_ for _ in ()).throw(RuntimeError("crash")))
    assert hook(_topup(email, cs))[0] == 500
    after_first = get_credits(email)
    monkeypatch.setattr(app_module, "mark_stripe_event", real_mark)
    assert hook(_topup(email, cs))[0] == 200
    assert get_credits(email) == after_first          # ส่งซ้ำหลังล่มไม่เติมซ้ำ
    assert hook(_topup(email, cs))[1] == "duplicate"


def test_crash_before_grant_retries_and_credits(hook, monkeypatch):
    email, cs = f"p{uuid.uuid4().hex[:8]}@x.co", "cs_" + uuid.uuid4().hex[:8]
    fail = {"n": 1}
    def items(sid):
        if fail["n"]:
            fail["n"] -= 1
            raise RuntimeError("network")
        return {"data": [{"price": {"id": "price_prem"}, "quantity": 1}]}
    monkeypatch.setattr(stripe.checkout.Session, "list_line_items", items)
    ev = {"id": "evt_" + cs, "type": "checkout.session.completed", "data": {"object": {
        "id": cs, "payment_status": "paid", "client_reference_id": email, "mode": "subscription",
        "customer": "cus_" + cs, "subscription": "sub_old_" + cs, "metadata": {}}}}
    assert hook(ev)[0] == 500
    assert not [h for h in credit_history(email, 50) if h.get("reason") == "stripe_plan"]
    assert hook(ev)[0] == 200
    assert hook(ev)[1] == "duplicate"
    grants = [h for h in credit_history(email, 50) if h.get("reason") == "stripe_plan"]
    assert [g["delta"] for g in grants] == [100]       # ได้ครั้งเดียว ครบ 100
    assert get_premium_until(email) > time.time()


def test_stale_invoice_after_cancel_does_not_restore_premium(hook, monkeypatch):
    email, cs = f"s{uuid.uuid4().hex[:8]}@x.co", uuid.uuid4().hex[:8]
    monkeypatch.setattr(stripe.checkout.Session, "list_line_items", lambda sid: {"data": []})
    cus, old, new = "cus_" + cs, "sub_old_" + cs, "sub_new_" + cs
    hook({"id": "evt_c" + cs, "type": "checkout.session.completed", "data": {"object": {
        "id": "cs_" + cs, "payment_status": "paid", "client_reference_id": email, "mode": "subscription",
        "customer": cus, "subscription": old, "metadata": {}}}})
    hook({"id": "evt_d" + cs, "type": "customer.subscription.deleted", "data": {"object": {"id": old, "customer": cus}}})
    assert get_premium_until(email) <= time.time() + 1
    subs = {old: {"status": "canceled", "current_period_end": int(time.time()) + 30 * 86400},
            new: {"status": "active", "items": {"data": [{"current_period_end": int(time.time()) + 30 * 86400}]}}}
    monkeypatch.setattr(stripe.Subscription, "retrieve", lambda sid: subs[sid])
    hook({"id": "evt_i_old" + cs, "type": "invoice.paid", "data": {"object": {"customer": cus, "subscription": old}}})
    assert get_premium_until(email) <= time.time() + 1          # ใบเสร็จเก่าไม่คืน premium
    hook({"id": "evt_i_new" + cs, "type": "invoice.paid", "data": {"object": {"customer": cus,
          "parent": {"subscription_details": {"subscription": new}}}}})
    assert get_premium_until(email) > time.time() + 29 * 86400  # subscription ใหม่ต่ออายุได้
    hook({"id": "evt_d2" + cs, "type": "customer.subscription.deleted", "data": {"object": {"id": old, "customer": cus}}})
    assert get_premium_until(email) > time.time() + 29 * 86400  # ยกเลิกอันเก่าทีหลังไม่ตัดอันใหม่


def _plan_event(email, cs, price):
    return {"id": "evt_" + cs, "type": "checkout.session.completed", "data": {"object": {
        "id": cs, "payment_status": "paid", "client_reference_id": email, "mode": "subscription",
        "customer": "cus_" + cs, "subscription": "sub_" + cs, "metadata": {}}}}, price


def test_basic_plan_gives_credits_not_unlimited_premium(hook, monkeypatch):
    """เดิมแพ็กเกจพื้นฐาน (+10 เครดิต) ได้ Premium ไม่จำกัดไปด้วย — Premium ต้องมาจากราคา Premium เท่านั้น"""
    monkeypatch.setenv("STRIPE_PRICE_ID", "price_basic")
    monkeypatch.setenv("STRIPE_PREMIUM_PRICE_ID", "price_prem")
    email, cs = f"b{uuid.uuid4().hex[:8]}@x.co", "cs_" + uuid.uuid4().hex[:8]
    monkeypatch.setattr(stripe.checkout.Session, "list_line_items",
                        lambda sid: {"data": [{"price": {"id": "price_basic"}, "quantity": 1}]})
    ev, _ = _plan_event(email, cs, "price_basic")
    assert hook(ev)[0] == 200
    assert [h["delta"] for h in credit_history(email, 50) if h.get("reason") == "stripe_plan"] == [10]
    assert (get_premium_until(email) or 0) < time.time()


def test_basic_renewal_adds_credits_each_cycle(hook, monkeypatch):
    monkeypatch.setenv("STRIPE_PRICE_ID", "price_basic")
    monkeypatch.setenv("STRIPE_PREMIUM_PRICE_ID", "price_prem")
    email = f"r{uuid.uuid4().hex[:8]}@x.co"
    monkeypatch.setattr(stripe.Subscription, "retrieve", lambda sid: {
        "status": "active", "current_period_end": int(time.time()) + 30 * 86400,
        "items": {"data": [{"price": {"id": "price_basic"}}]}})
    inv = {"id": "evt_inv_" + email, "type": "invoice.paid", "data": {"object": {
        "id": "in_" + email, "customer": "cus_none", "customer_email": email,
        "subscription": "sub_x", "billing_reason": "subscription_cycle"}}}
    assert hook(inv)[0] == 200
    assert [h["delta"] for h in credit_history(email, 50) if h.get("reason") == "stripe_renewal"] == [10]
    assert (get_premium_until(email) or 0) < time.time()


def test_checkout_requires_login(client):
    """เดิมรับอีเมลที่พิมพ์มาเอง — เครดิตไปลงอีเมลใครก็ได้"""
    r = client.post("/create-checkout-session", json={"plan": "basic", "email": "someone@else.co"})
    assert r.status_code == 401


def test_promptpay_credits_after_async_success(hook):
    """PromptPay: completed มาแบบ unpaid (ยังไม่สแกน) ต้องไม่เติม · async_payment_succeeded แล้วค่อยเติม"""
    email, cs = f"q{uuid.uuid4().hex[:8]}@x.co", "cs_" + uuid.uuid4().hex[:8]
    ev = _topup(email, cs); ev["data"]["object"]["payment_status"] = "unpaid"
    topups = lambda: [h["delta"] for h in credit_history(email, 50) if h.get("reason") == "topup"]
    assert hook(ev)[0] == 200 and topups() == []
    ok = _topup(email, cs); ok["id"] = "evt_async_" + cs; ok["type"] = "checkout.session.async_payment_succeeded"
    assert hook(ok)[0] == 200 and topups() == [50]


def test_billing_portal_needs_login_and_pricing_safe_without_key(client):
    assert client.post("/billing-portal").status_code == 401
    assert client.get("/pricing").json()["premium"] is None


def test_retried_checkout_after_cancel_does_not_restore_premium(hook, monkeypatch):
    """checkout.session.completed ที่ส่งซ้ำหลังลูกค้ายกเลิกแล้ว ต้องไม่ให้ premium 34 วัน"""
    email, cs = f"c{uuid.uuid4().hex[:8]}@x.co", "cs_" + uuid.uuid4().hex[:8]
    monkeypatch.setattr(stripe.checkout.Session, "list_line_items", lambda sid: {"data": []})
    monkeypatch.setattr(stripe.Subscription, "retrieve", lambda sid: {"status": "canceled"})
    ev, _ = _plan_event(email, cs, None)
    assert hook(ev)[0] == 200
    assert (get_premium_until(email) or 0) < time.time()


def test_basic_plan_stores_customer_for_portal(hook, monkeypatch):
    from DATABASE.db import customer_for_email
    monkeypatch.setenv("STRIPE_PRICE_ID", "price_basic")
    monkeypatch.setenv("STRIPE_PREMIUM_PRICE_ID", "price_prem")
    email, cs = f"d{uuid.uuid4().hex[:8]}@x.co", "cs_" + uuid.uuid4().hex[:8]
    monkeypatch.setattr(stripe.checkout.Session, "list_line_items",
                        lambda sid: {"data": [{"price": {"id": "price_basic"}, "quantity": 1}]})
    ev, _ = _plan_event(email, cs, "price_basic")
    assert hook(ev)[0] == 200
    assert customer_for_email(email) == "cus_" + cs


def test_subscription_and_topup_inputs(client):
    assert client.post("/create-subscription").status_code == 401
    r = client.post("/wallet/topup", content=b'{"amount": 1e999}', headers={"Content-Type": "application/json"})
    assert r.status_code in (400, 401)          # เดิม 1e999 → OverflowError → 500


# ── คืนเงิน / chargeback — เดิมไม่มี: เติมเครดิตแล้วขอคืนเงิน เครดิตยังอยู่ครบ ─────────────────────
def _charge_event(evt, etype, pi, amount, refunded):
    return {"id": evt, "type": etype, "data": {"object": {
        "id": "ch_" + evt, "payment_intent": pi, "amount": amount, "amount_refunded": refunded, "currency": "thb"}}}


@pytest.fixture
def paid_topup(hook, monkeypatch):
    """เติม ฿50 สำเร็จ แล้วผูก payment_intent → checkout session ให้ Stripe mock หาเจอ"""
    email, cs = f"r{uuid.uuid4().hex[:8]}@x.co", "cs_" + uuid.uuid4().hex[:8]
    pi = "pi_" + cs
    monkeypatch.setattr(stripe.checkout.Session, "list",
                        lambda payment_intent, limit: {"data": [{"id": cs}] if payment_intent == pi else []})
    from DATABASE.db import ensure_user
    ensure_user(email)                                  # เครดิตฟรีตอนสมัคร 10 ไม่นับเป็นของที่ซื้อ
    before = get_credits(email)
    assert hook(_topup(email, cs))[0] == 200
    granted = get_credits(email) - before
    assert granted > 0
    return email, cs, pi, granted


def test_full_refund_takes_back_the_credits(hook, paid_topup):
    email, cs, pi, granted = paid_topup
    start = get_credits(email)
    assert hook(_charge_event("evt_rf_" + cs, "charge.refunded", pi, 5000, 5000))[0] == 200
    assert get_credits(email) == start - granted


def test_partial_refunds_take_back_only_the_refunded_share(hook, paid_topup):
    email, cs, pi, granted = paid_topup
    start = get_credits(email)
    hook(_charge_event("evt_p1_" + cs, "charge.refunded", pi, 5000, 2500))     # คืนครึ่ง
    assert get_credits(email) == start - granted // 2
    hook(_charge_event("evt_p2_" + cs, "charge.refunded", pi, 5000, 5000))     # คืนส่วนที่เหลือ (ยอดสะสม)
    assert get_credits(email) == start - granted
    hook(_charge_event("evt_p3_" + cs, "charge.refunded", pi, 5000, 5000))     # event ซ้ำ id ใหม่ ไม่หักเกิน
    assert get_credits(email) == start - granted


def test_chargeback_takes_back_everything_even_if_already_spent(hook, paid_topup, monkeypatch):
    email, cs, pi, granted = paid_topup
    from DATABASE.db import spend_credit
    start = get_credits(email)
    spend_credit(email, start)                                                  # ใช้หมดก่อนแล้วค่อยโต้แย้งกับธนาคาร
    monkeypatch.setattr(stripe.Charge, "retrieve",
                        lambda cid: {"id": cid, "payment_intent": pi, "amount": 5000})
    ev = {"id": "evt_dp_" + cs, "type": "charge.dispute.created",
          "data": {"object": {"id": "dp_" + cs, "charge": "ch_" + cs, "amount": 5000}}}
    assert hook(ev)[0] == 200
    assert get_credits(email) == -granted                                       # ติดลบ — ใช้ต่อไม่ได้จนกว่าจะเติม


def test_refund_of_a_purchase_that_gave_no_credits_is_ignored(hook, monkeypatch):
    monkeypatch.setattr(stripe.checkout.Session, "list", lambda payment_intent, limit: {"data": []})
    monkeypatch.setattr(stripe.InvoicePayment, "list", lambda **k: {"data": []})
    assert hook(_charge_event("evt_none_" + uuid.uuid4().hex[:6], "charge.refunded", "pi_x", 5000, 5000))[0] == 200
