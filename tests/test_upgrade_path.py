"""ทางไปหน้าจ่ายเงินต้องไม่ขาดกลางทาง

เดิมคนที่ยังไม่ล็อกอินกด Premium เจอแค่ "เข้าสู่ระบบก่อนสมัคร Premium นะคะ" แล้วจบ ไม่มีทางไปต่อ
และล็อกอินเสร็จ (รวมทั้งผ่าน Google) ก็กลับหน้าแรกเฉยๆ ต้องหาปุ่มสมัคร/หน้าเติมเครดิตเองอีกรอบ
"""
from pathlib import Path

from tests._front import front_page

ROOT = Path(__file__).resolve().parent.parent


def test_premium_without_login_leads_to_login_and_back():
    js = front_page()
    assert "if(e.status === 401){ afterLogin('upgrade');" in js and "location.href = '/static/login.html'" in js
    assert "if(next === 'upgrade' && !Auth.premium) openUpgrade('after_login');" in js


def test_after_login_only_trusts_known_fresh_targets():
    js = front_page()
    body = js[js.index("function takeAfterLogin"):js.index("function openUpgrade")]
    assert "/^(upgrade|wallet)$/" in body and "1800000" in body and "removeItem('kd-after-login')" in body


def test_wallet_login_link_returns_to_wallet():
    w = (ROOT / "static/wallet.html").read_text(encoding="utf-8")
    assert "w: 'wallet'" in w


def test_upgrade_dialog_says_what_you_get_and_crisis_stays_free():
    html = (ROOT / "static/index.html").read_text(encoding="utf-8")
    i = html.index('id="dlg-up"'); dlg = html[i:html.index("</dialog>", i)]
    assert "ข้อความ</h2>" not in dlg and "เรื่องด่วนตอบฟรีเสมอ" in dlg


def test_subscription_requires_login(client):
    r = client.post("/create-subscription", json={})
    assert r.status_code == 401


def test_premium_card_always_in_menu_but_respectful():
    """เดิมปุ่มอัปเกรดขึ้นเฉพาะตอนฟรีเหลือ ≤5 คนส่วนใหญ่ไม่รู้ว่ามี Premium — ตอนนี้อยู่ในเมนูข้างเสมอ
    แต่ซ่อนเมื่อเป็น Premium แล้ว · ในแอป Android (data-buy) · ตอนคุยเรื่องหนัก"""
    html = (ROOT / "static/index.html").read_text(encoding="utf-8")
    css = (ROOT / "static/app.css").read_text(encoding="utf-8")
    js = front_page()
    assert 'id="up-card" data-buy' in html
    assert "uc.classList.toggle('hide', !!Auth.premium)" in js and "$('#up-card').addEventListener('click', function(){ openUpgrade('card'); });" in js
    assert "body.kd-gentle .up-card{display:none!important}" in css


def test_health_reports_whether_a_price_is_set_without_leaking_it(client):
    j = client.get("/health").json()
    assert "stripe_price" in j and isinstance(j["stripe_price"], bool)
