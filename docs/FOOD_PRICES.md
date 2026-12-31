# ราคาอาหาร (/food) — ตั้งค่าให้ได้ราคาจริงบน Render

## ตอนนี้ซ่อนไว้ก่อน (18 ธ.ค. 2569)
ยังไม่มีเครื่องในไทยส่งราคามา หน้านี้เลยว่าง เจ้าของโปรเจกต์เลือกซ่อนทางเข้าไว้ก่อน หน้า `/food` และ API ยังทำงานตามเดิม
เอากลับเมื่อมีราคาจริงแล้ว 4 จุด:
1. ปุ่มในแท็บเครื่องมือ: `static/index.html` การ์ด `card-guides` ใส่กลับต่อจาก `/nearby`
   `<a class="tool-tile" href="/food"><svg class="kd-i" width="22" height="22" aria-hidden="true"><use href="/static/icons/kd.svg#bag"/></svg><b>ราคาอาหาร</b><span>ราคาข้าว ไข่ หมู ผัก เทียบ 30 วันก่อน</span></a>`
2. เมนูกลาง: `static/kd_nav.js` กลุ่มเครื่องมือ ใส่ `['/food', 'ราคาอาหาร', 'Food prices'],` ต่อจาก `/nearby` (ต้องเรียงเหมือนข้อ 1)
3. ลิงก์ "ราคาของกินในไทย" ท้าย `worldCard` ใน `static/app.js`
4. sitemap: `core/site_pages.py` ใส่ `("/food", "0.7", "daily")` กลับใน `SITEMAP_PAGES` และเอา `"food"` ออกจาก `HIDDEN` ใน `tests/test_seo_every_page.py`
แล้วแก้ `test_empty_food_page_is_hidden_until_prices_arrive` ใน `tests/test_no_duplicates.py` ให้เป็นเทสต์ว่าเปิดอยู่

## ทำไมต้องมีตัวดึงฝั่งไทย
`dataapi.moc.go.th` (กรมการค้าภายใน) ไม่ตอบเครื่องที่อยู่นอกไทย ส่วน Render (และ GitHub Actions ปกติ) อยู่นอกไทย
ถ้าให้ Render ยิงเองทุกครั้งที่มีคนถาม ผู้ใช้จะได้แค่ "ตอนนี้ดึงไม่ได้" หลังรอหมดเวลา
จึงให้เครื่องในไทยดึงวันละ 1–2 รอบ แล้วส่ง snapshot ของจริงมาให้ ระบบไม่แต่งตัวเลขเองในทุกกรณี

## ลำดับที่เซิร์ฟเวอร์ใช้ (`core/food_prices.basket`)
1. snapshot ล่าสุด — มาจาก `POST /api/food/sync` หรือดึงจาก `MOC_SNAPSHOT_URL` (แคช 30 นาที · ดึงไม่ได้พัก 10 นาที)
   เก็บทั้งในหน่วยความจำและไฟล์ `food_prices_snapshot.json` บนเซิร์ฟเวอร์ (`core/paths.py`) · เริ่ม process ใหม่แล้วอ่านไฟล์กลับครั้งเดียว · ไฟล์เพี้ยน = ไม่ใช้
   Render แผนฟรีไม่มีดิสก์ถาวร ไฟล์นี้จึงหายเมื่อ deploy หรือเครื่องรีสตาร์ต ถ้าอยากให้อยู่ต่อใช้ `MOC_SNAPSHOT_URL`
2. ยิงตรงกรมฯ — เฉพาะเมื่อ `MOC_DIRECT_ENABLED=true` และ snapshot เก่ากว่า 3 วัน (ล้มแล้วพัก 60 นาที)
3. ไม่มีอะไรเลย → `unavailable` บอกผู้ใช้ตรงๆ และเขียนเหตุผลลง log ชั่วโมงละครั้ง (`⚠ food_prices unavailable: ...` ไม่มีค่าลับ)

อายุข้อมูล (นับจากวันที่ของราคา): 0–3 วัน ปกติ (เผื่อเสาร์–อาทิตย์/วันหยุด) · 4–10 วัน `stale` มีป้ายเตือน ·
เกิน 10 วัน `old` แสดงเป็นราคาย้อนหลัง และ LYLA ถูกสั่งไม่ให้ฟันธงว่าวันนี้ถูกหรือแพง

## ตั้งค่าบน Render
- `FOOD_SYNC_TOKEN` — สุ่มยาวๆ เช่น `python -c "import secrets;print(secrets.token_urlsafe(32))"` (ไม่ตั้ง = ปิดช่องรับ)
- `MOC_DIRECT_ENABLED` — ปล่อยว่าง
- `MOC_SNAPSHOT_URL` — ไม่บังคับ (ใช้เมื่อเก็บไฟล์ไว้ใน branch `data-snapshots`)

## ตั้งเวลาบนเครื่องในไทย (วันละ 2 รอบ 10:30 และ 15:30)
```
FOOD_SYNC_TOKEN=<รหัสเดียวกับบน Render> \
python scripts/sync_moc_prices.py --push https://king-diadem.onrender.com/api/food/sync --out food_prices_snapshot.json
```
- macOS: launchd · Windows: Task Scheduler · Linux: cron (`30 10,15 * * *`)
- ออก 0 = สำเร็จ · 1 = ดึงไม่ได้/ข้อมูลไม่ผ่าน (ไฟล์เดิมไม่ถูกแตะ ไม่ส่ง) · 2 = ส่งเข้าเซิร์ฟเวอร์ไม่สำเร็จ
- ได้น้อยกว่าครึ่งตะกร้า = ไม่บันทึกรอบนั้น
- ใบรับรอง SSL ของเว็บรัฐไม่ครบ: ใส่ `--ca-bundle <ไฟล์ครบสาย>` — สคริปต์ไม่ปิดการตรวจ SSL
- gunicorn เปลี่ยน worker: ระบบอ่าน snapshot ล่าสุดจากไฟล์กลับมาเอง · deploy หรือรีสตาร์ตบน Render แผนฟรี: ไฟล์หาย ต้องรอตัวดึงรอบถัดไป หรือดึงจาก `MOC_SNAPSHOT_URL`

## เก็บไฟล์ใน branch แยก (ทางเลือก)
commit `food_prices_snapshot.json` ขึ้น branch `data-snapshots` (ไม่ใช่ branch ที่ Render deploy จะได้ไม่ build ใหม่ทุกวัน)
แล้วตั้ง `MOC_SNAPSHOT_URL=https://raw.githubusercontent.com/<owner>/<repo>/data-snapshots/food_prices_snapshot.json`
(ถ้า repo เป็น private ต้องใช้ที่เก็บไฟล์อื่นที่อ่านได้สาธารณะ)

## รูปแบบ snapshot (schema_version 1)
```json
{"schema_version": 1, "source": "moc_gis_retail", "fetched_at": "2026-12-10T10:30:00+07:00",
 "latest_price_date": "2026-12-09", "items_complete": true,
 "items": {"egg": {"name_th": "ไข่ไก่ เบอร์ 3", "name_en": "Chicken eggs", "unit_th": "บาท/ฟอง",
   "current_price": 4.1, "low": 3.9, "high": 4.3, "change_pct": 2.5, "trend": "steady",
   "since": "2026-11-09", "as_of_date": "2026-12-09"}}}
```
key ของ items ต้องอยู่ใน `BASKET_KEYS` · ช่องที่เพี้ยนถูกทิ้งทั้งแถว · snapshot ที่เพี้ยนทั้งไฟล์ถูกปฏิเสธโดยไม่ทับของดีตัวเดิม
