"""
scripts/sync_moc_prices.py — ตัวดึงราคาอาหารฝั่งไทย: ดึงจากกรมการค้าภายในแล้วส่ง snapshot ของจริงให้ King Diadem

ทำไมต้องมี: Render อยู่นอกไทย และ dataapi.moc.go.th ไม่ตอบ IP นอกไทย — ให้เครื่องที่ต่อเน็ตไทย
(เครื่องพี่คิง หรือ self-hosted runner ในไทย) รันวันละ 1–2 รอบ เช่น 10:30 และ 15:30

สคริปต์นี้:
  1. ยิงตรงไปกรมฯ (gis-products + gis-product-prices ย้อนหลัง 35 วัน) ด้วยโค้ดเดียวกับเซิร์ฟเวอร์ (core/food_prices.py)
  2. ตรวจก่อนบันทึก: ต้องได้อย่างน้อยครึ่งตะกร้า ราคาเป็นบวก — ไม่ผ่าน = ไม่เขียนทับไฟล์ดีตัวเดิม ไม่ส่ง
  3. เขียน snapshot ลงไฟล์ (--out) — จะ commit ขึ้น branch data-snapshots แล้วตั้ง MOC_SNAPSHOT_URL ชี้ raw ไฟล์ก็ได้
  4. ถ้าใส่ --push URL และมี FOOD_SYNC_TOKEN → POST เข้า /api/food/sync ให้เซิร์ฟเวอร์ใช้ทันที

รัน:
  python scripts/sync_moc_prices.py --out food_prices_snapshot.json
  FOOD_SYNC_TOKEN=... python scripts/sync_moc_prices.py --push https://king-diadem.onrender.com/api/food/sync
  เว็บรัฐส่งใบรับรอง SSL ไม่ครบ: เพิ่ม --ca-bundle /path/to/moc-chain.pem (ไม่ปิดการตรวจ SSL)

ออก 0 = สำเร็จ · 1 = ดึงไม่ได้/ข้อมูลไม่ผ่าน (ไฟล์เดิมไม่ถูกแตะ) · 2 = ส่งเข้าเซิร์ฟเวอร์ไม่สำเร็จ
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from core import food_prices as fp  # noqa: E402

BKK = timezone(timedelta(hours=7))
MIN_SHARE = 0.5      # ได้น้อยกว่าครึ่งตะกร้า = รอบนี้ไม่น่าเชื่อ ไม่บันทึก


def make_get(ca_bundle: str | None, timeout: float):
    def get(url, params):
        import httpx
        r = httpx.get(url, params=params, timeout=timeout, verify=ca_bundle or True,
                      headers={"User-Agent": "KING-DIADEM-sync/1.0", "Accept": "application/json"})
        r.raise_for_status()
        return r.json()
    return get


def collect(get, today=None) -> dict | None:
    """ดึงจริง → snapshot · ไม่ผ่านเกณฑ์ → None"""
    fp.clear_cache()
    r = fp.direct_basket(get=get, today=today, deadline=90.0)
    if r["state"] not in ("live", "partial"):
        return None
    wanted = fp._store.wanted or set(fp.BASKET_KEYS)
    if len(r["items"]) < max(1, int(len(wanted) * MIN_SHARE + 0.999)):
        return None
    if any(not (x["price"] > 0) for x in r["items"]):
        return None
    snap = fp.to_snapshot(r, datetime.now(BKK).isoformat(timespec="seconds"))
    fp.from_snapshot(snap)                 # ตรวจด้วยตัวเดียวกับที่เซิร์ฟเวอร์ใช้รับ
    return snap


def write_atomic(path: str, snap: dict) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(snap, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def push(url: str, token: str, snap: dict, post=None) -> bool:
    import httpx
    send = post or (lambda u, **k: httpx.post(u, timeout=20, **k))
    try:
        r = send(url, content=json.dumps(snap, ensure_ascii=False).encode(),
                 headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
        return r.status_code == 200
    except Exception as e:
        print(f"⚠ push: {type(e).__name__}")
        return False


def main(argv=None, get=None, post=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out", help="เขียน snapshot ลงไฟล์นี้")
    ap.add_argument("--push", help="URL ของ /api/food/sync (ต้องมี FOOD_SYNC_TOKEN ใน env)")
    ap.add_argument("--ca-bundle", help="ไฟล์ใบรับรองครบสายของ dataapi.moc.go.th")
    ap.add_argument("--timeout", type=float, default=20.0)
    a = ap.parse_args(argv)
    if not a.out and not a.push:
        ap.error("ใส่ --out หรือ --push อย่างน้อยหนึ่งอย่าง")
    token = os.getenv("FOOD_SYNC_TOKEN", "")
    if a.push and not token:
        ap.error("--push ต้องตั้ง FOOD_SYNC_TOKEN")
    snap = collect(get or make_get(a.ca_bundle, a.timeout))
    if snap is None:
        print("✗ ดึงราคาไม่ได้ หรือข้อมูลไม่ผ่านการตรวจ — ไม่แตะไฟล์เดิม ไม่ส่ง")
        return 1
    print(f"✓ ได้ {len(snap['items'])} รายการ ราคา ณ {snap['latest_price_date']}")
    if a.out:
        write_atomic(a.out, snap)
        print(f"  เขียน {a.out}")
    if a.push:
        if not push(a.push, token, snap, post):
            print("✗ ส่งเข้าเซิร์ฟเวอร์ไม่สำเร็จ")
            return 2
        print("  ส่งเข้าเซิร์ฟเวอร์แล้ว")
    return 0


if __name__ == "__main__":
    sys.exit(main())
