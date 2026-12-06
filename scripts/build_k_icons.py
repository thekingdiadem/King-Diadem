"""ไอคอนแอป KING DIADEM: K ใต้ท้องฟ้าทั้งใบ (แบบแผนที่ Gaia) · ขาวดำแบบ GitHub มีทองเป็นลายเซ็น

ใช้:  python scripts/build_k_icons.py

สร้างไฟล์
- static/brand/k-sky.svg        ไอคอนแอป: พื้นดำ · K Cosmic Latte ไล่ทองที่ยอด (แสงมงกุฎ) · ท้องฟ้าทั้งใบหลัง K
- static/brand/k-sky-light.svg  รุ่นพื้นขาว: K ดำไล่ทองเข้มที่ยอด
- static/icons/*.png            192 · 512 · maskable · apple-touch (ทึบ — iOS ทำขอบโปร่งเป็นสีดำ)
- static/icons/favicon-48.png   K ดำล้วนบนพื้นขาวทึบแบบ GitHub (ย่อเล็กแล้วท้องฟ้าเป็นจุดมัว · ไฟล์ทึบตามเทสต์ test_brand_assets)

ท้องฟ้า
- ทรงรีแบบแผนที่ท้องฟ้าของยาน Gaia: แถบทางช้างเผือก · ดาวกระจาย · เมฆแมกเจลแลน 2 ก้อน
- คำนวณด้วยตัวสุ่มที่ตั้ง seed ไว้ รันกี่ครั้งก็ได้ภาพเดิมทุกพิกเซล — ไม่ได้ใช้ภาพของ ESA
- ทองมีแค่สองที่: แสงเรืองกลางทางช้างเผือก กับดาวสว่างที่สุด 5 ดวง

ตัว K = เส้นจากฟอนต์ Cinzel Black (SIL Open Font License 1.1) อ่านจาก static/brand/k-black.svg
วาด PNG ด้วย Chromium ของ Playwright แล้วแปลงด้วย Pillow · ไอคอนรุ่นก่อนยังสร้างได้จาก scripts/build_icons.py
"""
import json
import os
import random
import re
import subprocess
import tempfile

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "static")
BRAND = os.path.join(STATIC, "brand")
INK_BG = "#0b0b0f"                                  # ดำอมน้ำเงินนิดๆ ไม่ดำสนิท
LATTE, GOLD, GOLD_HI = "#fff8e7", "#f2b84b", "#ffe6a8"
CREDIT = ("<!-- KING DIADEM · {what}\n     ตัว K: เส้นจากฟอนต์ Cinzel Black (Copyright 2020 The Cinzel Project Authors · SIL Open Font License 1.1)\n"
          "     ท้องฟ้า: คำนวณจาก scripts/build_k_icons.py (แบบแผนที่ท้องฟ้า Gaia ไม่ใช่ภาพของ ESA) -->\n")


def k_path():
    svg = open(os.path.join(BRAND, "k-black.svg"), encoding="utf-8").read()
    return re.search(r' d="([^"]+)"', svg).group(1)


def sky(ink, seed=7):
    r = random.Random(seed)
    out = []
    cx, cy, A, B = 64, 64, 58, 30

    def inside(x, y):
        return ((x - cx) / A) ** 2 + ((y - cy) / B) ** 2 < 1

    def dot(x, y, rad, op):
        out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{rad:.2f}" fill="{ink}" opacity="{op:.2f}"/>')

    n = 0
    while n < 1100:                                 # แถบทางช้างเผือก: หนาแน่นกลาง บางที่ขอบ
        x = cx + r.gauss(0, 24)
        y = cy + r.gauss(0, 3.2 + abs(x - cx) * .02)
        if inside(x, y):
            dot(x, y, r.choice((.18, .22, .26, .32, .4)), r.uniform(.3, .95))
            n += 1
    n = 0
    while n < 420:                                  # ดาวทั่วฟ้า
        x, y = r.uniform(cx - A, cx + A), r.uniform(cy - B, cy + B)
        if inside(x, y):
            dot(x, y, r.choice((.16, .2, .26, .34, .5)), r.uniform(.25, .85))
            n += 1
    for mx, my, sd, k in ((95, 80, 1.6, 120), (85, 85, .9, 50)):   # เมฆแมกเจลแลนใหญ่ · เล็ก
        for _ in range(k):
            dot(mx + r.gauss(0, sd * 1.4), my + r.gauss(0, sd), .2, r.uniform(.5, 1))
    rim = f'<ellipse cx="{cx}" cy="{cy}" rx="{A}" ry="{B}" fill="none" stroke="{ink}" stroke-opacity=".28" stroke-width=".4"/>'
    band = f'<ellipse cx="{cx}" cy="{cy}" rx="{A}" ry="5" fill="{ink}" opacity=".16" filter="url(#bl)"/>'
    core = f'<ellipse cx="{cx}" cy="{cy}" rx="22" ry="4.5" fill="{GOLD}" opacity=".55" filter="url(#bl)"/>'
    sp = ""
    for x, y, k in ((22, 58, 1.0), (104, 52, 1.25), (44, 80, .8), (110, 74, .85), (30, 44, .7)):   # ดาวทอง 5 ดวง
        a, b = 2.6 * k, .45 * k
        sp += f'<circle cx="{x}" cy="{y}" r="{2.2 * k:.2f}" fill="{GOLD}" opacity=".35" filter="url(#sg)"/>'
        sp += (f'<path d="M{x} {y - a:.2f}L{x + b:.2f} {y - b:.2f}L{x + a:.2f} {y}L{x + b:.2f} {y + b:.2f}L{x} {y + a:.2f}'
               f'L{x - b:.2f} {y + b:.2f}L{x - a:.2f} {y}L{x - b:.2f} {y - b:.2f}Z" fill="{GOLD_HI}"/>')
    return rim + band + core + "".join(out) + sp


def mix(a, b, t):
    """ผสมสีสองสี — ใช้ทำจุดแวะของการไล่สี ให้เปลี่ยนแบบเนียนไม่เป็นแถบ"""
    x, y = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return "#" + "".join(f"{round(p + (q - p) * t):02x}" for p, q in zip(x, y))


def icon(ink, bg, k_top, k_mid, k_bot, what):
    s = .077                                        # K สูง ~54 จาก 128 — ใหญ่พอๆ กับสัญลักษณ์ของ GitHub/Notion บนหน้าจอ
    t = f"translate({64 - (30 + 848) / 2 * s:.2f} {64 + 700 * s / 2:.2f}) scale({s} -{s})"
    # ไล่สีในพิกัดของตัวอักษร (แกน y กลับหัว): y2 = ยอด K → สีทอง
    # ไล่สีแบบนุ่ม: หลายจุดแวะ ค่อยๆ เปลี่ยน ไม่เห็นรอยต่อ (ทอง → ทองอ่อน → ลาเต้)
    defs = (f'<linearGradient id="kg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{k_bot}"/>'
            f'<stop offset=".3" stop-color="{k_mid}"/><stop offset=".55" stop-color="{mix(k_mid, k_top, .25)}"/>'
            f'<stop offset=".78" stop-color="{mix(k_mid, k_top, .65)}"/><stop offset="1" stop-color="{k_top}"/></linearGradient>'
            f'<radialGradient id="kh" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{bg}" stop-opacity=".9"/>'
            f'<stop offset="1" stop-color="{bg}" stop-opacity="0"/></radialGradient>'
            '<filter id="sg" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="1.2"/></filter>'
            '<filter id="bl" x="-10%" y="-200%" width="120%" height="500%"><feGaussianBlur stdDeviation="3"/></filter>'
            '<filter id="ks" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.2"/></filter>')
    d = k_path()
    # เงานุ่มรอบ K แทนขอบตัดแข็ง: ท้องฟ้าค่อยๆ จางเข้าหาตัวอักษร
    k = (         f'<path transform="{t}" d="{d}" fill="{bg}" stroke="{bg}" stroke-width="28" opacity=".55" filter="url(#ks)"/>'
         f'<path transform="{t}" d="{d}" fill="url(#kg)" stroke="{bg}" stroke-width="6" paint-order="stroke"/>')
    return (CREDIT.format(what=what) + f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128"><defs>{defs}</defs>'
            f'<rect width="128" height="128" fill="{bg}"/>{sky(ink)}{k}</svg>\n')


# (ไฟล์, ขนาด, ภาพ, สัดส่วนต่อกรอบ) · maskable: Android ตัดเป็นวงกลม ท้องฟ้าต้องอยู่ในวง 80% กลาง
SIZES = [("icons/icon-512.png", 512, "k-sky.svg", 1.0), ("icons/icon-192.png", 192, "k-sky.svg", 1.0),
         ("icons/maskable-512.png", 512, "k-sky.svg", .8), ("icons/apple-touch-icon.png", 180, "k-sky.svg", 1.0),
         ("icons/favicon-48.png", 48, "k-black.svg", .92)]

JS = r"""
const {chromium} = require('playwright');
(async () => {
  const jobs = JSON.parse(process.argv[2]);
  const b = await chromium.launch();
  for (const j of jobs) {
    const p = await b.newPage({viewport: {width: j.n, height: j.n}});
    const svg = require('fs').readFileSync(j.svg, 'utf8');
    const w = Math.round(j.n * j.scale);
    await p.setContent(`<html><body style="margin:0;width:${j.n}px;height:${j.n}px;background:${j.bg};display:grid;place-items:center">` +
      `<img style="width:${w}px;height:${w}px" src="data:image/svg+xml;base64,${Buffer.from(svg).toString('base64')}"></body></html>`);
    await p.waitForTimeout(200);
    await p.screenshot({path: j.out, omitBackground: j.bg === 'transparent'});
    await p.close();
  }
  await b.close();
})();
"""


def build():
    with open(os.path.join(BRAND, "k-sky.svg"), "w", encoding="utf-8") as f:
        f.write(icon("#ffffff", INK_BG, GOLD, LATTE, LATTE, "ไอคอนแอป: K Cosmic Latte ไล่ทองที่ยอด ใต้ท้องฟ้าทั้งใบ"))
    with open(os.path.join(BRAND, "k-sky-light.svg"), "w", encoding="utf-8") as f:
        f.write(icon(INK_BG, "#ffffff", "#b07408", INK_BG, INK_BG, "รุ่นพื้นขาว: K ดำไล่ทองเข้มที่ยอด"))
    tmp = tempfile.mkdtemp()
    jobs = [{"n": n, "svg": os.path.join(BRAND, svg), "scale": s, "out": os.path.join(tmp, f"{i}.png"),
             "bg": "#ffffff" if "favicon" in out else INK_BG}
            for i, (out, n, svg, s) in enumerate(SIZES)]
    script = os.path.join(tmp, "render.js")
    with open(script, "w", encoding="utf-8") as f:
        f.write(JS)
    subprocess.run(["node", script, json.dumps(jobs)], check=True, cwd=tmp)
    for (out, *_), j in zip(SIZES, jobs):
        im = Image.open(j["out"])
        im.convert("RGB").save(os.path.join(STATIC, out), optimize=True)


if __name__ == "__main__":
    build()
    for out, *_ in SIZES:
        path = os.path.join(STATIC, out)
        im = Image.open(path)
        print(out, im.size, im.mode, os.path.getsize(path) // 1024, "KB")


# ── ภาพแชร์ลิงก์ og.jpg + โลโก้หน้าล็อกอิน logo.png (ชุดเดียวกับไอคอนแอป) ──
# og.jpg ใช้ฟอนต์ Cinzel SemiBold (OFL · scripts/fonts/) สำหรับคำว่า KING DIADEM — สร้างพร้อมไอคอนทุกครั้ง
OG_HTML = """<html><head><style>
@font-face{font-family:C;src:url(data:font/ttf;base64,%(font)s)}
body{margin:0;width:1200px;height:630px;background:#0b0b0f;display:flex;align-items:center;gap:56px;padding:0 90px;box-sizing:border-box;overflow:hidden}
.mark{width:400px;height:400px;flex:none;border-radius:88px;overflow:hidden;box-shadow:0 0 0 1px #ffffff14,0 30px 90px #f2b84b1f}
.mark img{width:100%%;height:100%%}
h1{font:600 64px C;letter-spacing:.14em;margin:0;background:linear-gradient(90deg,#fff8e7 40%%,#f2c873);-webkit-background-clip:text;color:transparent}
p{font:500 17px C;letter-spacing:.32em;color:#f2c873;margin:22px 0 0;text-transform:uppercase}
hr{width:72px;border:0;border-top:1px solid #f2c87366;margin:26px 0 0}
</style></head><body><div class="mark"><img src="data:image/svg+xml;base64,%(svg)s"></div>
<div><h1>KING<br>DIADEM</h1><p>The Universe that<br>Restores Choice</p><hr></div></body></html>"""

JS_PAGE = r"""
const {chromium} = require('playwright');
(async () => {
  const [html, out, w, h, transparent] = JSON.parse(process.argv[2]);
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: w, height: h}});
  await p.setContent(require('fs').readFileSync(html, 'utf8'));
  await p.waitForTimeout(400);
  await p.screenshot({path: out, omitBackground: transparent});
  await b.close();
})();
"""


def _page(html, w, h, transparent=False):
    import base64  # noqa: F401
    tmp = tempfile.mkdtemp()
    hp, out, js = (os.path.join(tmp, n) for n in ("p.html", "o.png", "r.js"))
    open(hp, "w", encoding="utf-8").write(html)
    open(js, "w", encoding="utf-8").write(JS_PAGE)
    subprocess.run(["node", js, json.dumps([hp, out, w, h, transparent])], check=True, cwd=tmp)
    return Image.open(out)


def build_logo():
    """logo.png 256 พื้นโปร่ง: ไอคอนแอปตัดมุมมน (มุมโปร่งตามเทสต์ test_brand_css)"""
    import base64
    svg = base64.b64encode(open(os.path.join(BRAND, "k-sky.svg"), "rb").read()).decode()
    html = ('<html><body style="margin:0;background:transparent"><img style="width:256px;height:256px;border-radius:58px;display:block" '
            f'src="data:image/svg+xml;base64,{svg}"></body></html>')
    _page(html, 256, 256, True).convert("RGBA").save(os.path.join(STATIC, "logo.png"), optimize=True)


def build_og(font):
    import base64
    svg = base64.b64encode(open(os.path.join(BRAND, "k-sky.svg"), "rb").read()).decode()
    f = base64.b64encode(open(font, "rb").read()).decode()
    _page(OG_HTML % {"font": f, "svg": svg}, 1200, 630).convert("RGB").save(
        os.path.join(STATIC, "og.jpg"), quality=90, optimize=True, progressive=True)


if __name__ == "__main__":
    import sys
    build_logo()
    font = sys.argv[sys.argv.index("--og") + 1] if "--og" in sys.argv else os.path.join(ROOT, "scripts", "fonts", "Cinzel-SemiBold.ttf")
    build_og(font)
