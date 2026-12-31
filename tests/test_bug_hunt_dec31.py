"""บั๊ก 11 จุดจากการไล่หาเมื่อ 31 ธ.ค. 2026 — แต่ละเทสต์คือสิ่งที่ผู้ใช้เคยเจอจริงก่อนแก้"""
import json
import time
import uuid

import pytest
import stripe

from core import calc
from core import drug_pairs as dp
from core.engine_bridge import _calc
from DATABASE import db
from ENGINE.debt_engine import build_debt, simulate_payoff


# ── 1–3 ชื่อยาไปติดอยู่ในคำอื่น ────────────────────────────────
def test_clopidogrel_is_not_read_as_gemfibrozil():
    subs, pairs = dp.check("clopidogrel กับ atorvastatin กินด้วยกันได้ไหม")
    assert set(subs) == {"clopidogrel", "atorvastatin"} and not pairs
    assert "เจมไฟโบรซิล" not in dp.llm_hint("clopidogrel กับ atorvastatin กินด้วยกันได้ไหม")


def test_specialist_is_not_cialis():
    assert dp.reply("My heart specialist gave me isosorbide, is it safe with food?", "en") is None


@pytest.mark.parametrize("other", ["levothyroxine", "ciprofloxacin"])
def test_spironolactone_is_not_iron(other):
    subs, pairs = dp.check(f"spironolactone กับ {other} กินด้วยกันได้ไหม")
    assert "spironolactone" in subs and "binder" not in subs and not pairs


@pytest.mark.parametrize("text", ["environment", "the irony", "swine flu", "ไปพาราณสี", "พาราลิมปิก", "โครโมโสม"])
def test_ordinary_words_are_not_medicines(text):
    assert dp.substances(text) == []


@pytest.mark.parametrize("text,sub", [
    ("lopid", "fibrate_gem"), ("Cialis", "pde5"), ("กินiron", "binder"), ("iron.", "binder"), ("2 beers", "alcohol"),
    ("red wine", "alcohol"), ("ibuprofeno", "ibuprofen"), ("insulina", "insulin"), ("dihydrocodeine", "opioid"),
    ("co-diovan", "arb"), ("codiovan", "arb"), ("codiovan", "diuretic"), ("พารา 2 เม็ด", "paracetamol"), ("โสม", "herb_bleed")])
def test_real_names_are_still_found(text, sub):
    assert sub in dp.substances(text)


def test_real_dangerous_pairs_still_warn():
    for t in ("lopid กับ atorvastatin", "cialis with isosorbide", "iron with levothyroxine"):
        assert dp.check(t)[1], t


# ── 4–5 สมาชิก Stripe ─────────────────────────────────────────
class Shop:
    """Stripe จำลอง: รู้ว่า session / invoice / subscription ไหนเป็นของใคร"""

    def __init__(self, client, monkeypatch):
        self.client, self.subs, self.sessions, self.invoices, self.pis, self.cancelled = client, {}, {}, {}, {}, []
        self.email = f"h{uuid.uuid4().hex[:8]}@x.co"
        monkeypatch.setenv("STRIPE_WEBHOOK_SECRET", "whsec_test")
        monkeypatch.setenv("STRIPE_PRICE_ID", "price_basic")
        monkeypatch.setenv("STRIPE_PREMIUM_PRICE_ID", "price_prem")
        monkeypatch.setattr(stripe.Webhook, "construct_event", lambda *a: None)
        monkeypatch.setattr(stripe.Subscription, "retrieve", lambda sid: self.subs[sid])
        monkeypatch.setattr(stripe.Subscription, "cancel", self.cancelled.append)
        monkeypatch.setattr(stripe.Invoice, "retrieve", lambda iid: self.invoices[iid])
        monkeypatch.setattr(stripe.checkout.Session, "list_line_items",
                            lambda cs: {"data": [{"price": {"id": self.sessions[cs]["price"]}, "quantity": 1}]})
        # session ของสมาชิกไม่มี payment_intent — หาได้จาก subscription เท่านั้น (เหมือน Stripe จริง)
        monkeypatch.setattr(stripe.checkout.Session, "list", lambda payment_intent=None, subscription=None, limit=1: {
            "data": [{"id": c} for c, s in self.sessions.items() if subscription and s["sub"] == subscription]})
        monkeypatch.setattr(stripe.InvoicePayment, "list", lambda payment, status, limit: {
            "data": [{"invoice": self.pis[payment["payment_intent"]]}] if payment["payment_intent"] in self.pis else []})

    def send(self, etype, obj):
        r = self.client.post("/webhook/stripe", headers={"stripe-signature": "s"}, content=json.dumps(
            {"id": "evt_" + uuid.uuid4().hex, "type": etype, "data": {"object": obj}}))
        assert r.status_code == 200 and r.json()["status"] == "ok", r.text

    def _items(self, sid):
        return {"data": [{"price": {"id": self.subs[sid]["price"]}, "current_period_end": self.subs[sid]["end"]}]}

    def subscribe(self, price):
        t = uuid.uuid4().hex[:8]
        sid, cs = "sub_" + t, "cs_" + t
        self.sessions[cs] = {"price": price, "sub": sid}
        self.subs[sid] = {"id": sid, "status": "active", "price": price, "end": int(time.time()) + 30 * 86400}
        self.subs[sid]["items"] = self._items(sid)
        self.bill(sid, "subscription_create", send=False)
        self.send("checkout.session.completed", {
            "id": cs, "payment_status": "paid", "client_reference_id": self.email, "mode": "subscription",
            "customer": "cus_" + t, "subscription": sid, "metadata": {}})
        return sid

    def bill(self, sid, why="subscription_cycle", send=True):
        iid = "in_" + uuid.uuid4().hex[:8]
        self.invoices[iid] = {"id": iid, "billing_reason": why, "customer": "cus_" + sid[4:],
                              "parent": {"subscription_details": {"subscription": sid}}}
        self.pis["pi_" + iid] = iid
        self.subs[sid]["latest_invoice"] = iid
        if send:
            self.send("invoice.paid", self.invoices[iid])
        return iid

    def refund(self, iid, amount=27900, part=None):
        self.send("charge.refunded", {"id": "ch_" + iid, "payment_intent": "pi_" + iid,
                                      "amount": amount, "amount_refunded": part or amount})

    def cancel(self, sid, items=True):
        self.subs[sid]["status"] = "canceled"
        self.send("customer.subscription.deleted", {"id": sid, "customer": "cus_" + sid[4:],
                                                    **({"items": self._items(sid)} if items else {})})

    premium = property(lambda self: db.get_premium_until(self.email) > time.time() + 1)
    credits = property(lambda self: db.get_credits(self.email))


@pytest.fixture
def shop(client, monkeypatch):
    return Shop(client, monkeypatch)


@pytest.mark.parametrize("items", [True, False])
def test_cancelling_basic_keeps_the_paid_premium(shop, items):
    prem, basic = shop.subscribe("price_prem"), shop.subscribe("price_basic")
    assert db.premium_subscription(shop.email) == prem                # ปุ่มจัดการสมาชิกยังเปิดตัว Premium
    shop.cancel(basic, items)
    assert shop.premium
    shop.cancel(prem, items)
    assert not shop.premium


def test_cancelling_premium_keeps_basic_manageable(shop):
    basic, prem = shop.subscribe("price_basic"), shop.subscribe("price_prem")
    shop.cancel(prem)
    assert not shop.premium and db.premium_subscription(shop.email) == basic


def test_two_premiums_last_until_both_end(shop):
    a, b = shop.subscribe("price_prem"), shop.subscribe("price_prem")
    shop.cancel(b)
    assert shop.premium
    shop.cancel(a)
    assert not shop.premium


def test_premium_saved_before_this_table_survives_a_basic_plan(shop):
    db.ensure_user(shop.email)
    db.set_premium_until(shop.email, time.time() + 20 * 86400, "cus_legacy", "sub_legacy" + shop.email)
    shop.cancel(shop.subscribe("price_basic"))
    assert shop.premium


def test_renewal_of_basic_does_not_touch_premium(shop):
    prem, basic = shop.subscribe("price_prem"), shop.subscribe("price_basic")
    before, had = db.get_premium_until(shop.email), shop.credits
    shop.bill(basic)
    assert db.get_premium_until(shop.email) == before and shop.credits == had + 10
    assert db.premium_subscription(shop.email) == prem


def test_full_refund_of_first_payment_takes_back_credits_and_premium(shop):
    sid = shop.subscribe("price_prem")
    assert shop.credits == 110 and shop.premium
    shop.refund(shop.subs[sid]["latest_invoice"])
    assert shop.credits == 10 and not shop.premium                    # เหลือเฉพาะเครดิตต้อนรับ
    shop.bill(sid)                                                    # ไม่ได้ยกเลิก แล้วรอบหน้าจ่ายจริง → กลับมาใช้ได้
    assert shop.premium


def test_partial_refund_keeps_premium(shop):
    sid = shop.subscribe("price_prem")
    shop.refund(shop.subs[sid]["latest_invoice"], 27900, 13950)
    assert shop.credits == 60 and shop.premium


def test_refund_of_an_old_period_keeps_the_current_one(shop):
    sid = shop.subscribe("price_prem")
    first = shop.subs[sid]["latest_invoice"]
    shop.bill(sid)
    shop.refund(first)
    assert shop.premium and shop.credits == 110                       # ดึงคืนเฉพาะ 100 ของงวดแรก


def test_refund_of_a_renewal_takes_back_that_renewal_once(shop):
    sid = shop.subscribe("price_prem")
    iid = shop.bill(sid)
    shop.refund(iid)
    shop.refund(iid)
    assert shop.credits == 110 and not shop.premium


def test_refund_of_basic_keeps_premium(shop):
    shop.subscribe("price_prem")
    basic = shop.subscribe("price_basic")
    shop.refund(shop.subs[basic]["latest_invoice"])
    assert shop.premium and shop.credits == 110


def test_deleting_the_account_cancels_every_plan(user, monkeypatch):
    s = Shop(user, monkeypatch)
    s.email = user.email
    subs = {s.subscribe("price_prem"), s.subscribe("price_basic")}
    assert user.post("/api/account/delete", json={"confirm": user.email}).status_code == 200
    assert set(s.cancelled) == subs


# ── 6 ลบบัญชีแล้วสมัครใหม่ ──────────────────────────────────────
def test_welcome_credit_and_daily_quota_are_once(app_module):
    em, day = f"w{uuid.uuid4().hex[:8]}@x.co", app_module._today()
    db.ensure_user(em)
    assert db.take_free_run(em, day, 1) and db.take_free_run(em, "2020-01-01", 1)
    db.delete_account(em)
    db.ensure_user(em)
    assert db.get_credits(em) == 0
    assert not db.take_free_run(em, day, 1)                           # โควตาวันนี้ใช้ไปแล้ว
    assert db.free_runs_used(em, "2020-01-01") == 0                   # วันเก่าถูกลบตามปกติ


def test_old_account_without_ledger_entry_is_not_granted_again():
    em = f"o{uuid.uuid4().hex[:8]}@x.co"
    c = db.get_conn()
    c.execute("INSERT INTO credits (user_email, amount) VALUES (?, 3)", (em,))
    c.commit()
    c.close()
    db.delete_account(em)
    db.ensure_user(em)
    assert db.get_credits(em) == 0


# ── 7–9 เครื่องคิดเลข ──────────────────────────────────────────
@pytest.mark.parametrize("text,simple", [
    ("ฝาก 1 แสน ดอกเบี้ย 2% 3 ปี", "6,000 บาท"), ("ฝาก 5 หมื่น ดอกเบี้ย 1.5% 2 ปี", "1,500 บาท"),
    ("ฝาก 1 ล้าน 5 แสน ดอกเบี้ย 2% 1 ปี", "30,000 บาท"), ("ฝาก 100,000 ดอกเบี้ย 2% 3 ปี", "6,000 บาท")])
def test_interest_reads_thai_amounts(text, simple):
    assert calc.interest(text)[0].startswith("ดอกเบี้ยแบบธรรมดา " + simple)


@pytest.mark.parametrize("text,ans", [
    ("200 + 10%", "220"), ("200 - 10%", "180"), ("100+100+10%", "220"), ("(200+10%)*2", "440"), ("200+10%-5%", "209"),
    ("200 * 10%", "20"), ("10 % 3", "1")])
def test_percent_is_of_the_running_amount(text, ans):
    assert calc.arithmetic(text)[0].endswith("= " + ans)


def test_ai_is_told_the_same_percent_answer():
    assert _calc("200 + 10% เท่าไหร่")["lines"] == ["คิดเลข: 200 + 10% = 220"]


@pytest.mark.parametrize("text", ["วันที่ 12/5/2569 เป็นวันอะไร?", "09:30-12:00 กี่ชั่วโมง?", "2026-12-31 คือวันอะไร?", "วันที่ 12/5 คือวันอะไร?"])
def test_dates_and_times_are_not_arithmetic(text):
    assert calc.solve(text) is None


def test_math_next_to_a_date_still_works():
    assert calc.solve("วันที่ 12/5/2569 จ่าย 100+50 เท่าไร")[0] == "100 + 50 = 150"
    assert calc.solve("12/5 เท่าไร")[0] == "12 ÷ 5 = 2.4"


# ── 10 แผนปลดหนี้ ──────────────────────────────────────────────
@pytest.mark.parametrize("balances,rate,budget,months", [
    ([1000, 1000], 0, 2000, 1), ([1000, 10000], 0, 5500, 2), ([2000] * 5, 16, 10300, 1)])
def test_leftover_budget_flows_to_the_next_debt(balances, rate, budget, months):
    r = simulate_payoff([build_debt(str(i), b, rate) for i, b in enumerate(balances)], budget, "snowball")
    assert r["paid_off"] and r["payoff_months"] == months
    assert all(sum(d["payment"] for d in row["debts"]) <= budget + 0.05 for row in r["timeline"])


# ── 11 โหมดเขียนโค้ด ────────────────────────────────────────────
def test_code_history_keeps_where_it_stopped(app_module):
    long = "import os\n" + "x = 1\n" * 4000 + "def last_line_written():"
    got = app_module._clean_code_history([{"role": "assistant", "content": long}])[0]["content"]
    assert len(got) == 6000 and got.startswith("import os") and got.endswith("def last_line_written():")
    assert app_module._clean_code_history([{"role": "user", "content": "สั้น"}])[0]["content"] == "สั้น"
