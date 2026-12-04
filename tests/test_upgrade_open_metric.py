"""นับว่าคนเปิดหน้าสมัคร Premium จากตรงไหน — ตัวเลขรวมรายวันเท่านั้น และรับเฉพาะที่มาที่รู้จัก"""
from DATABASE.db import metric_report
from tests._front import front_page


def _count(app_module, name):
    day = app_module._today()
    return metric_report(day, day).get(day, {}).get(name, 0)


def test_known_source_is_counted(client, app_module):
    before = _count(app_module, "upgrade_open:card")
    assert client.post("/api/upgrade-open", json={"from": "card"}).json() == {"ok": True}
    assert _count(app_module, "upgrade_open:card") == before + 1


def test_unknown_source_is_not_stored(client, app_module):
    client.post("/api/upgrade-open", json={"from": "<script>"})
    client.post("/api/upgrade-open", json={"from": "a@b.co"})
    day = app_module._today()
    assert not any(k.startswith("upgrade_open:") and k[13:] not in app_module._UPGRADE_SOURCES
                   for k in metric_report(day, day).get(day, {}))


def test_every_entry_point_says_where_it_came_from():
    page = front_page()
    for src in ("card", "pill", "paywall", "after_login"):
        assert f"openUpgrade('{src}')" in page, src
    assert "openUpgrade()" not in page
