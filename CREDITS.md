# ที่มาและใบอนุญาตของภาพ ฟอนต์ และข้อมูล

ทุกไฟล์ภาพ/ฟอนต์ใน repo ต้องมีบรรทัดในไฟล์นี้ — `tests/test_credits.py` ตรวจไว้
เพิ่มไฟล์ใหม่เมื่อไหร่ ให้เขียนที่มากับใบอนุญาตด้วย ถ้าไม่รู้ที่มา อย่าใส่เข้า repo

สถานะ: **ของเรา** = สร้างจากสคริปต์หรือโค้ดใน repo · **เปิด** = ใบอนุญาตเปิด ใช้ได้ตามเงื่อนไข

## แบรนด์ (ใช้เชิงพาณิชย์ได้)

| ไฟล์ | สถานะ | ที่มา |
|---|---|---|
| `static/brand/k-sky.svg` · `static/brand/k-sky-light.svg` · `static/brand/k-black.svg` | ของเรา | `scripts/build_k_icons.py` · ท้องฟ้าคำนวณจากตัวสุ่ม seed คงที่ · K เป็นเส้นจากฟอนต์ Cinzel (OFL) |
| `static/brand/k-orbit.svg` · `static/brand/k-orbit-light.svg` · `static/brand/k-mark.svg` · `static/brand/k-mark-light.svg` | ของเรา | ไอคอนรุ่นก่อน · เวกเตอร์เขียนมือ + เส้นจาก Cinzel (OFL) |
| `static/icons/icon-192.png` · `static/icons/icon-512.png` · `static/icons/maskable-512.png` · `static/icons/apple-touch-icon.png` · `static/icons/favicon-48.png` | ของเรา | `scripts/build_k_icons.py` |
| `static/og.jpg` · `static/logo.png` | ของเรา | `scripts/build_k_icons.py` |
| `static/icons/kd.svg` · `static/icons/pumpkin.svg` | ของเรา | ไอคอนเวกเตอร์เขียนในโปรเจกต์ |
| `static/brand/crest.svg` · `static/brand/crest-min.svg` · `static/logo.svg` | ของเรา | เวกเตอร์เขียนในโปรเจกต์ |
| `static/brand/key-visual.jpg` · `static/brand/linkedin-cover.jpg` · `static/brand/post-4x5.jpg` | ของเรา | เรนเดอร์จากฉาก HTML/SVG ในโปรเจกต์ (`scripts/hero/`) |
| `static/hero.jpg` · `static/hero_m.jpg` | ของเรา | `scripts/hero/build_k_hero.py` · เนบิวลาคำนวณจาก noise + ตรา K จาก `k-logo-master.png` |
| `static/screenshots/wide.jpg` · `static/screenshots/narrow.jpg` | ของเรา | ภาพหน้าจอแอปเอง |
| `static/brand/k-logo-master.png` · `static/brand/k-logo.png` | ของเรา | ตรา K ในวงแหวนฟ้า-ทอง · เจ้าของโปรเจกต์สร้างร่วมกับ Claude (Anthropic) รุ่น Opus 5.5 และ Fable 5.2 ด้วยโค้ดวาดภาพ (SVG/สคริปต์) ฟอนต์ Cinzel (OFL) · ตามเงื่อนไขของ Anthropic ผลงานที่ได้เป็นของผู้ใช้ |
| `static/brand/logo-master.png` · `static/brand/crest-master.png` · `static/brand/crest-min-master.png` | ของเรา | ตรารุ่นก่อน · เจ้าของโปรเจกต์สร้างร่วมกับ Claude (Anthropic) รุ่น Opus 5.5 และ Fable 5.2 (ประวัติ git ก่อน PR #308 ถูกรวมไว้) |

## ลำดับที่มาของตรา (ตรรกะของพี่คิง · สร้างร่วมกับ Claude)

พี่คิง (เจ้าของโปรเจกต์) เป็นคนกำหนดทิศทาง เลือกแบบ และตัดสินใจทุกขั้น ส่วน Claude (Anthropic รุ่น Opus 5.5 และ Fable 5.2)
เขียนโค้ด SVG/สคริปต์วาดตามที่พี่สั่ง ทุก commit ในสายนี้มีบรรทัด `Co-Authored-By: Claude` และลิงก์เซสชันกำกับไว้

| ขั้น | PR / commit | ตรรกะที่พี่วางไว้ |
|---|---|---|
| โลโก้แรก | `b8318d4` (2026-05) | พี่อัปโหลดเองผ่านแอปลบพื้นหลัง — ถูกแทนที่แล้ว ไม่มีในแอปปัจจุบัน |
| มงกุฎเวกเตอร์ | #95 | ชื่อแบรนด์ = มงกุฎ (Diadem) |
| ดาวในวงแหวน | #139 | จักรวาลที่คืนทางเลือก |
| ตราเป็นจุดโฟกัส | #185 | ตรากลางหน้า |
| แนวเครื่องประดับ | #187 · #189 | "ไม่การ์ตูน" · ลึกลับ + มีอำนาจ |
| K ฟอนต์ทอง Cinzel | #317 · #321 | K ตัวเดียวแทนชื่อ · เลือกแทน K คมดาบ |
| ชุดเนบิวลา | `cb74cda` · #336 | ฟ้า M45 → Cosmic Latte → ทอง M42 · แสงฟ้ากับแสงทองไขว้กัน |
| ตรา K ในวงแหวนฟ้า-ทอง | #340 · #341 (`f836d86`) | `k-logo-master.png` — ตราในหน้าแรก/ล็อกอินรุ่นที่แล้ว |
| K ไร้กรอบใต้ท้องฟ้า | #374 | ไร้กรอบแบบ GitHub · ขาวดำมีทองเป็นลายเซ็น · K ลาเต้ไล่ทองที่ยอด (แสงมงกุฎ) |

## ฟอนต์

| ไฟล์ / แหล่ง | ใบอนุญาต |
|---|---|
| `scripts/fonts/Cinzel-SemiBold.ttf` | SIL OFL 1.1 · Copyright 2020 The Cinzel Project Authors · ใบอนุญาตเต็มที่ `scripts/fonts/Cinzel-OFL.txt` · ใช้ในโลโก้และงานขายได้ ห้ามขายไฟล์ฟอนต์เดี่ยวๆ |
| Google Fonts ในหน้าเว็บ (Cinzel · DM Mono · Noto Sans Thai Looped · Noto Serif Thai · Cormorant Garamond) | SIL OFL 1.1 ทั้งหมด · โหลดจาก fonts.googleapis.com ไม่ได้เก็บไฟล์ไว้ |

## ข้อมูลดาราศาสตร์และโลก (ต้องแสดงเครดิต)

| ไฟล์ | สถานะ | ที่มา · เงื่อนไข |
|---|---|---|
| `static/sky/allsky.jpg` · `static/sky/gaia/` | เปิด | ESA/Gaia/DPAC, Gaia DR3 · **CC BY-SA 3.0 IGO** — ต้องแสดง "Star data: ESA/Gaia/DPAC (CC BY-SA 3.0 IGO)" และงานดัดแปลงต้องใช้ใบอนุญาตเดียวกัน → ห้ามนำไปทำโลโก้หรือภาพที่จะจดเป็นเครื่องหมายการค้า · รายละเอียด `static/sky/ALLSKY.md` |
| `static/earth/day.jpg` · `static/earth/day_4k.jpg` · `static/earth/lights.jpg` · `static/earth/lights_4k.jpg` · `static/earth/lights_8k.jpg` · `static/earth/clouds.jpg` · `static/earth/clouds_4k.jpg` · `static/earth/water.png` | เปิด | NASA Blue/Black Marble (สาธารณสมบัติในสหรัฐฯ) ผ่าน `three-globe` / `globe.gl` (MIT) · ห้ามใช้โลโก้ NASA หรือสื่อว่า NASA รับรอง · รายละเอียด `static/earth/README.md` |
| ชื่อเมือง `static/earth/*.json` | เปิด | GeoNames (CC BY 4.0) ผ่าน `all-the-cities` (MIT) |
| ตำแหน่งดาวสว่าง | เปิด | Hipparcos/HYG ผ่าน d3-celestial (BSD-3) |

## ข้อควรรู้ทางกฎหมาย (ไม่ใช่คำปรึกษาจากทนาย)

- ชื่อ "KING DIADEM" ยังไม่ได้ตรวจเครื่องหมายการค้า — ก่อนขายจริงควรค้นที่กรมทรัพย์สินทางปัญญาและพิจารณาจดเอง
- โค้ดของโปรเจกต์ใช้ใบอนุญาตตาม `LICENSE` (AGPL-3.0)
- กฎหมายและเงื่อนไขของผู้ให้บริการเปลี่ยนได้ ควรทบทวนไฟล์นี้ก่อนออกรุ่นใหญ่
