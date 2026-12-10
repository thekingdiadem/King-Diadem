"""สร้างไอคอนแอปทุกขนาดจากตรา K ไร้กรอบ (static/brand/k-orbit.svg · k-mark.svg)

ใช้:  python scripts/build_k_icons.py

- ไอคอนใหญ่ (192 · 512 · maskable · apple-touch) = k-orbit.svg : K กับเสี้ยววงโคจร แสงฟ้าวิ่งหาแสงทอง
- favicon 48 = k-mark.svg : K กับแสงสองดวง (เสี้ยววงโคจรย่อเล็กกว่า 48px แล้วเหลือเป็นขีดจาง)
- พื้นทึบดำอมคราม เพราะ iOS ไม่รองรับไอคอนโปร่งใส (ขอบจะกลายเป็นสีดำ) — ไม่มีวงแหวนหรือเนบิวลา
- วาดด้วย Chromium ของ Playwright (มีในเครื่องพัฒนา/คอนเทนเนอร์อยู่แล้ว) แล้วแปลงเป็น RGB ด้วย Pillow
- ไอคอนรุ่นก่อนยังสร้างได้จาก scripts/build_icons.py (ไม่ได้ลบ)
- ระวัง: ไอคอนใหญ่ที่ใช้อยู่ตอนนี้เป็นวงกลม K บนฟ้าจริงโอไรออน (static/brand/ORION_SKY.md) รันสคริปต์นี้จะเขียนทับกลับเป็นตรา k-orbit
"""
import json
import os
import subprocess
import tempfile

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "static")
BRAND = os.path.join(STATIC, "brand")
# (ไฟล์, ขนาด, ตรา, สัดส่วนตราต่อกรอบ) · maskable: Android ตัดเป็นวงกลม ต้องอยู่ในวง 80% กลาง
SIZES = [("icons/icon-512.png", 512, "k-orbit.svg", .86), ("icons/icon-192.png", 192, "k-orbit.svg", .86),
         ("icons/maskable-512.png", 512, "k-orbit.svg", .66), ("icons/apple-touch-icon.png", 180, "k-orbit.svg", .80),
         ("icons/favicon-48.png", 48, "k-mark.svg", 1.0)]
BG = "radial-gradient(circle at 50% 46%, #141a40 0%, #0a0c20 55%, #04050d 100%)"   # กลางน้ำเงินลึก → ขอบดำเดียวกับธีมเว็บ

JS = r"""
const {chromium} = require('playwright');
(async () => {
  const jobs = JSON.parse(process.argv[2]);
  const b = await chromium.launch();
  for (const j of jobs) {
    const p = await b.newPage({viewport: {width: j.n, height: j.n}, deviceScaleFactor: 1});
    const svg = require('fs').readFileSync(j.svg, 'utf8');
    const w = Math.round(j.n * j.scale);
    await p.setContent(`<html><body style="margin:0;width:${j.n}px;height:${j.n}px;background:${j.bg};display:grid;place-items:center">` +
      `<img style="width:${w}px;height:${w}px" src="data:image/svg+xml;base64,${Buffer.from(svg).toString('base64')}"></body></html>`);
    await p.waitForTimeout(200);
    await p.screenshot({path: j.out});
    await p.close();
  }
  await b.close();
})();
"""


def build():
    tmp = tempfile.mkdtemp()
    jobs = [{"n": n, "svg": os.path.join(BRAND, svg), "scale": s, "bg": BG, "out": os.path.join(tmp, f"{i}.png")}
            for i, (_, n, svg, s) in enumerate(SIZES)]
    script = os.path.join(tmp, "render.js")
    with open(script, "w", encoding="utf-8") as f:
        f.write(JS)
    subprocess.run(["node", script, json.dumps(jobs)], check=True, cwd=tmp)
    for (out, n, _, _), j in zip(SIZES, jobs):
        Image.open(j["out"]).convert("RGB").save(os.path.join(STATIC, out), optimize=True)


if __name__ == "__main__":
    build()
    for out, *_ in SIZES:
        path = os.path.join(STATIC, out)
        print(out, Image.open(path).size, os.path.getsize(path) // 1024, "KB")
