"""โควตาไม่รีเซ็ตกลางเทสต์ ถ้า CI รันคร่อมเที่ยงคืนเวลาไทย (17:00 UTC)"""
from datetime import datetime, timedelta

import app as _app


def test_quota_day_stays_fixed_when_bangkok_midnight_passes(client, monkeypatch):
    before = _app._today()

    class Later(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.now(tz) + timedelta(days=1)

    monkeypatch.setattr(_app, "datetime", Later)
    assert _app._today() == before
