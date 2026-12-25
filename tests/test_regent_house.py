"""บัญชีอำนาจของเว็บเอง (core/regent/house.py) — โค้ดทำอะไรได้มากกว่าที่ประกาศไว้ไม่ได้"""
from core.regent import house
from core.regent.model import EFFECTS


def test_code_holds_no_power_that_is_not_declared():
    extra, gone = house.undeclared()
    assert not extra, f"โค้ดต่อออกข้างนอกหรือลบข้อมูลได้โดยไม่มีในบัญชี — เพิ่มใน HOUSE พร้อมบอกว่าใครสั่งและอะไรคุมอยู่: {extra}"
    assert not gone, f"ในบัญชีมีชื่อที่โค้ดไม่มีแล้ว — เอาออกจาก HOUSE: {gone}"


def test_new_dangerous_set_needs_a_written_reason():
    now = {(who, s) for who in house.WHO for s in house.standing(who)}
    assert now == set(house.ACCEPTED), "ชุดอันตรายที่ครบอยู่เปลี่ยนไป ต้องลดอำนาจ หรือเขียนเหตุผลใน ACCEPTED"


def test_chat_ai_cannot_spend_delete_or_choose_where_data_goes():
    lyla = [p for p in house.HOUSE if p.who == "lyla"]
    assert lyla and all(p.to == house._AI for p in lyla)
    assert not {e for p in lyla for e in p.effects.split()} & {"spend", "delete", "publish", "sign", "run_code", "change_access", "write"}


def test_every_line_can_be_read_by_a_person():
    assert len({p.at for p in house.HOUSE}) == len(house.HOUSE)
    for p in house.HOUSE:
        assert p.who in house.WHO and set(p.effects.split()) <= set(EFFECTS) and p.what
        if p.who in ("clock", "lyla") and set(p.effects.split()) & {"send_out", "delete", "edit_record"}:
            assert p.guard, f"{p.at}: ไม่มีคนดูตอนทำ ต้องบอกว่าอะไรคุมอยู่"
    text = house.report()
    assert all(label in text for label in house.WHO.values())


def test_scanner_sees_the_ways_out():
    see = lambda body: house.found_in(f"import httpx, os, stripe\ndef f(c, client):\n    {body}\n", "x.py")   # noqa: E731
    for body in ("httpx.post('u')", "os.remove('a')", "stripe.Refund.create(amount=1)", "stripe.checkout.Session.create()",
                 "run(stripe.Subscription.cancel, 1)", "c.execute('DELETE FROM users')", "c.execute(f'DELETE FROM {1}')",
                 "client.models.generate_content()", "client.beta.messages.create()", "subprocess.run(['x'])"):
        assert see(body) == {"x.py:f"}, body


def test_scanner_does_not_count_talk_about_power():
    assert house.found_in('"""httpx.post DELETE FROM users"""\ndef f():\n    "DELETE FROM users"\n    # os.remove(1)\n    return g.get(1)\n', "x.py") == set()
