"""สร้างตรา KING DIADEM แบบเครื่องประดับ (static/brand/crest-jewel.svg และ crest-jewel-lockup.svg)

ต่อยอดจากรูปทรงใน static/brand/crest-pr186.svg (ปีก หนามลูกศร แขน แกนกลาง) ไม่ได้วาดใหม่จากศูนย์
ขีดหน้าปัดคำนวณด้วยโค้ด ชื่อ KING DIADEM แปลงเป็นเส้นจากฟอนต์ Cinzel (SIL Open Font License)
ใช้: python3 scripts/build_crest_jewel.py /path/to/Cinzel[wght].ttf
ฟอนต์ Cinzel ไม่ได้เก็บใน repo — โหลดจาก Google Fonts (github.com/google/fonts โฟลเดอร์ ofl/cinzel) ต้องมี fonttools
ภาพตัวอย่างวาดด้วย rsvg-convert:  rsvg-convert -w 1000 -b "#0a0c1a" static/brand/crest-jewel-lockup.svg -o /tmp/dark.png
"""
import math, re, sys, pathlib

CX, CY = 256, 262
R = 196                     # รัศมีขอบหน้าปัด

def f(v):
    t = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if t == "-0" else t

# ── รูปทรงครึ่งขวา (พิกัดเดียวกับ crest-pr186.svg) ─────────────────────────
WING   = "M262 378 C336 362 414 318 466 196 C468 284 424 344 344 372 C318 382 290 386 266 384 Z"
WING_LO= "M264 381 C348 371 438 320 466 196 C468 284 424 344 344 372 C318 382 290 386 266 384 Z"
WING_RIDGE = "M264 381 C348 371 438 320 466 196"
BARB   = "M362 334 L418 248 L392 342 Z"
BARB_LO= "M377 338 L418 248 L392 342 Z"
ARM    = "M258 374 C292 336 300 268 290 214 C286 188 298 164 326 146 C312 176 314 208 320 246 C330 308 302 352 266 380 Z"
ARM_LO = "M262 377 C297 338 307 270 301 216 C298 192 306 170 326 146 C312 176 314 208 320 246 C330 308 302 352 266 380 Z"
ARM_RIDGE = "M262 377 C297 338 307 270 301 216 C298 192 306 170 326 146"
GEM    = "M256 118 L284 252 L256 356 L228 252 Z"
MIRROR = 'transform="matrix(-1 0 0 1 512 0)"'

def ticks():
    """72 ขีด (ทุก 5°) + 12 ขีดหลัก (ทุก 30°) แกะลงบนขอบโลหะ: เส้นเข้มคู่กับเส้นสว่างบางเลื่อนตามทิศแสง = ดูแกะลึก"""
    seg = {("d", True): [], ("d", False): [], ("l", True): [], ("l", False): []}
    for i in range(72):
        a = math.radians(i * 5 - 90)
        major = i % 6 == 0
        r1, r2 = (R - 6.2, R + 6.2) if major else (R - 3.6, R + 3.6)
        x1, y1 = CX + r1 * math.cos(a), CY + r1 * math.sin(a)
        x2, y2 = CX + r2 * math.cos(a), CY + r2 * math.sin(a)
        seg[("d", major)].append(f"M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}")
        seg[("l", major)].append(f"M{f(x1+.7)} {f(y1+.7)}L{f(x2+.7)} {f(y2+.7)}")
    def g(k, w): return f'<path d="{"".join(seg[k])}" stroke-width="{w}"/>'
    return ('<g stroke="#fff7e6" stroke-linecap="round" opacity=".55">' + g(("l", False), .6) + g(("l", True), 1.2) + '</g>\n  '
            '<g class="ticks" stroke="#0b1230" stroke-linecap="round" opacity=".85">' + g(("d", False), .9) + g(("d", True), 2.2) + '</g>')

def rays():
    """รัศมีทแยงสี่ทิศ เรียวปลาย ออกจากใจกลาง"""
    ps = []
    for deg in (45, 135, 225, 315):
        a = math.radians(deg); n = a + math.pi / 2
        r0, r1, w = 60, 236, 2.6
        bx, by = CX + r0 * math.cos(a), CY + r0 * math.sin(a)
        tx, ty = CX + r1 * math.cos(a), CY + r1 * math.sin(a)
        mx, my = CX + (r0 + 70) * math.cos(a), CY + (r0 + 70) * math.sin(a)
        ps.append(f'M{f(bx)} {f(by)} L{f(mx + w*math.cos(n))} {f(my + w*math.sin(n))} L{f(tx)} {f(ty)} '
                  f'L{f(mx - w*math.cos(n))} {f(my - w*math.sin(n))} Z')
    return ps

def text_paths(font_path, text, size, tracking, cx, baseline, weight=600):
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.varLib.instancer import instantiateVariableFont
    font = TTFont(font_path)
    if "fvar" in font:
        font = instantiateVariableFont(font, {"wght": weight})
    gs = font.getGlyphSet(); cmap = font.getBestCmap(); upm = font["head"].unitsPerEm
    s = size / upm
    names = [cmap[ord(c)] for c in text]
    adv = [gs[n].width * s for n in names]
    # ช่องไฟเท่ากัน: ทุกตัวห่างกันด้วย tracking เท่ากัน ช่องว่างระหว่างคำก็นับเป็นหนึ่งช่องเท่ากัน
    total = sum(adv) + tracking * (len(text) - 1)
    x = cx - total / 2
    paths = []
    for n, a in zip(names, adv):
        pen = SVGPathPen(gs)
        gs[n].draw(TransformPen(pen, (s, 0, 0, -s, x, baseline)))
        d = re.sub(r"-?\d+\.\d+", lambda m: f(round(float(m.group()), 1)), pen.getCommands())
        if d: paths.append(d)
        x += a + tracking
    return paths, total

def build(font_path):
    p = []
    A = p.append
    A('<defs>')
    A('<linearGradient id="plat" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".45" stop-color="#d6e0f4"/><stop offset="1" stop-color="#8195c8"/></linearGradient>')
    A('<linearGradient id="platLo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#c2cfee"/><stop offset=".55" stop-color="#7488c0"/><stop offset="1" stop-color="#34478a"/></linearGradient>')
    A('<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffaea"/><stop offset=".35" stop-color="#f1d9a2"/><stop offset=".75" stop-color="#d2a660"/><stop offset="1" stop-color="#a8762f"/></linearGradient>')
    A('<linearGradient id="goldLo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e3be78"/><stop offset=".6" stop-color="#b8853c"/><stop offset="1" stop-color="#7d5420"/></linearGradient>')
    A('<linearGradient id="fTL" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4faff"/><stop offset="1" stop-color="#8ccaff"/></linearGradient>')
    A('<linearGradient id="fTR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9dcff"/><stop offset="1" stop-color="#3f86e6"/></linearGradient>')
    A('<linearGradient id="fBL" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#66aaf6"/><stop offset="1" stop-color="#2459cf"/></linearGradient>')
    A('<linearGradient id="fBR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f69d8"/><stop offset="1" stop-color="#0f2a78"/></linearGradient>')
    A('<linearGradient id="halo" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3f9bff"/><stop offset=".5" stop-color="#e4ecff"/><stop offset="1" stop-color="#ffb04a"/></linearGradient>')
    A('<linearGradient id="bezel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6f9ff"/><stop offset=".28" stop-color="#8ea0cc"/><stop offset=".5" stop-color="#2d3a66"/><stop offset=".72" stop-color="#c9a764"/><stop offset="1" stop-color="#fff1cf"/></linearGradient>')
    A('<linearGradient id="bezelDk" x1="1" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#e8eefc"/><stop offset=".3" stop-color="#7a8cbc"/><stop offset=".55" stop-color="#1e2850"/><stop offset=".78" stop-color="#a88848"/><stop offset="1" stop-color="#f3e2b8"/></linearGradient>')
    A('<linearGradient id="bezelIn" x1="1" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#f6f9ff" stop-opacity=".9"/><stop offset=".5" stop-color="#2d3a66" stop-opacity=".2"/><stop offset="1" stop-color="#fff1cf" stop-opacity=".8"/></linearGradient>')
    A('<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9fd2ff" stop-opacity="0"/><stop offset=".25" stop-color="#cfe9ff" stop-opacity=".85"/><stop offset=".55" stop-color="#ffffff"/><stop offset=".85" stop-color="#ffe2b0" stop-opacity=".9"/><stop offset="1" stop-color="#ffb04a" stop-opacity="0"/></linearGradient>')
    A('<linearGradient id="back" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2a3a78"/><stop offset="1" stop-color="#0c1434"/></linearGradient>')
    A('<radialGradient id="drop"><stop offset="0" stop-color="#ffffff"/><stop offset=".3" stop-color="#ffe9c4" stop-opacity=".9"/><stop offset="1" stop-color="#ff9a3a" stop-opacity="0"/></radialGradient>')
    A('<radialGradient id="flare"><stop offset="0" stop-color="#ffffff"/><stop offset=".25" stop-color="#d7ecff" stop-opacity=".9"/><stop offset="1" stop-color="#5aa8ff" stop-opacity="0"/></radialGradient>')
    A('<radialGradient id="rayg" cx="256" cy="262" r="236" gradientUnits="userSpaceOnUse"><stop offset=".2" stop-color="#e9f1ff" stop-opacity=".95"/><stop offset=".7" stop-color="#ffd38a" stop-opacity=".5"/><stop offset="1" stop-color="#ffb04a" stop-opacity="0"/></radialGradient>')
    A('<filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4"/></filter>')
    A('<filter id="shadow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>')
    A(f'<path id="wing" d="{WING}"/><path id="barb" d="{BARB}"/><path id="arm" d="{ARM}"/><path id="gem" d="{GEM}"/>')
    A('<g id="pieces"><use href="#wing"/><use href="#barb"/><use href="#arm"/></g>')
    # ครึ่งขวาที่ลงสีแล้ว: หน้ารับแสง + หน้าเงา + เส้นสัน (ไม่มี blur)
    A('<g id="half">'
      '<use href="#barb" fill="url(#plat)"/>'
      f'<path d="{BARB_LO}" fill="url(#platLo)"/>'
      '<path d="M377 338 L418 248" fill="none" stroke="#ffffff" stroke-width="1" stroke-linecap="round" opacity=".9"/>'
      '<use href="#wing" fill="url(#plat)"/>'
      f'<path d="{WING_LO}" fill="url(#platLo)"/>'
      f'<path d="{WING_RIDGE}" fill="none" stroke="#ffffff" stroke-width="1.3" stroke-linecap="round" opacity=".95"/>'
      '<use href="#arm" fill="url(#gold)"/>'
      f'<path d="{ARM_LO}" fill="url(#goldLo)"/>'
      f'<path d="{ARM_RIDGE}" fill="none" stroke="#fffdf3" stroke-width="1.3" stroke-linecap="round" opacity=".95"/>'
      '</g>')
    A('</defs>')

    # ── ชั้นหน้าปัด (อยู่หลังสุด) ──────────────────────────────────────────
    A('<!-- รัศมีทแยงสี่ทิศ -->')
    A('<g fill="url(#rayg)">' + "".join(f'<path d="{d}"/>' for d in rays()) + '</g>')
    A('<!-- หน้าปัดโลหะนูน: ร่องเข้ม · ขอบโลหะไล่แสง · ขอบในสะท้อนกลับ · 72 ขีด + 12 ขีดหลัก -->')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke="#070b1f" stroke-width="17" opacity=".55"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R+3}" fill="none" stroke="url(#bezel)" stroke-width="6.5"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R-3}" fill="none" stroke="url(#bezelDk)" stroke-width="6.5"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke="#0b1230" stroke-width=".7" opacity=".6"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R-5.5}" fill="none" stroke="url(#bezelIn)" stroke-width="1.6"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R+6.3}" fill="none" stroke="#ffffff" stroke-width=".8" opacity=".75"/>')
    A(ticks())
    A('<!-- วงแหวนสี: ฟ้าซ้าย ไล่เป็นทองขวา (ฟุ้งได้เฉพาะวงแหวน) -->')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R-14}" fill="none" stroke="url(#halo)" stroke-width="5" opacity=".55" filter="url(#glow)"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R-14}" fill="none" stroke="url(#halo)" stroke-width="2.2"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R-14}" fill="none" stroke="#ffffff" stroke-width=".6" opacity=".6"/>')
    A('<!-- วงโคจรเอียง ครึ่งหลัง -->')
    A('<path d="M492 300 A236 56 0 0 0 20 300" fill="none" stroke="url(#halo)" stroke-width="1.6" opacity=".7"/>')
    A('<!-- ลำแสงแนวตั้งเรียวปลาย ลงจากฟ้าผ่านแกนกลาง (ฟุ้งได้เฉพาะลำแสง) -->')
    A('<path d="M256 0 L262 262 L256 392 L250 262 Z" fill="url(#beam)" opacity=".9" filter="url(#glow)"/>')
    A('<path d="M256 6 L257.3 262 L256 390 L254.7 262 Z" fill="url(#beam)"/>')

    # ── ชั้นหลัง: ใบมีดเงาขนาดใหญ่ ───────────────────────────────────────
    A('<!-- ชั้นหลัง: ใบมีดเงาขนาดใหญ่ -->')
    back = '<use href="#wing" transform="translate(256 381) scale(1.1) rotate(-7) translate(-256 -381)"/>'
    A('<g fill="url(#back)" stroke="#9fb3e6" stroke-width=".9" stroke-opacity=".55" opacity=".8">' + back +
      f'<g {MIRROR}>{back}</g></g>')
    # ── ชั้นกลาง: เงาตกใต้มงกุฎ ──────────────────────────────────────────
    A('<!-- ชั้นกลาง: เงาตกใต้มงกุฎ (เบลอได้เพราะเป็นเงา ไม่ใช่ตัวมงกุฎ) -->')
    A(f'<g fill="#02040e" opacity=".5" transform="translate(0 11)" filter="url(#shadow)"><use href="#pieces"/><g {MIRROR}><use href="#pieces"/></g><use href="#gem"/></g>')
    # ── ชั้นหน้า: มงกุฎ ─────────────────────────────────────────────────
    A('<!-- keyline เข้มรองหลังทุกชิ้น ตัดได้ทั้งพื้นมืดและสว่าง -->')
    A(f'<g fill="#0b1230" stroke="#0b1230" stroke-width="5.5" stroke-linejoin="round"><use href="#pieces"/><g {MIRROR}><use href="#pieces"/></g><use href="#gem"/></g>')
    A(f'<use href="#half"/><g {MIRROR}><use href="#half"/></g>')
    A('<!-- แกนไพลินเจียระไน 4 หน้า: ซ้ายรับแสง ขวาเงา -->')
    A('<path d="M256 118 L228 252 L256 244 Z" fill="url(#fTL)"/>')
    A('<path d="M256 118 L284 252 L256 244 Z" fill="url(#fTR)"/>')
    A('<path d="M228 252 L256 356 L256 244 Z" fill="url(#fBL)"/>')
    A('<path d="M284 252 L256 356 L256 244 Z" fill="url(#fBR)"/>')
    A('<path d="M256 118 L256 356 M228 252 L256 244 L284 252" fill="none" stroke="#f4faff" stroke-width=".9" opacity=".85"/>')
    A('<path d="M256 124 L236 248" stroke="#ffffff" stroke-width="1.1" stroke-linecap="round" opacity=".7"/>')
    A('<use href="#gem" fill="none" stroke="url(#gold)" stroke-width="3" stroke-linejoin="round"/>')
    A('<!-- วงโคจรเอียง ครึ่งหน้า (ผ่านหน้ามงกุฎ) -->')
    A('<path d="M20 300 A236 56 0 0 0 492 300" fill="none" stroke="#0b1230" stroke-width="5" opacity=".35"/>')
    A('<path d="M20 300 A236 56 0 0 0 492 300" fill="none" stroke="url(#halo)" stroke-width="4.5" opacity=".5" filter="url(#glow)"/>')
    A('<path d="M20 300 A236 56 0 0 0 492 300" fill="none" stroke="url(#halo)" stroke-width="2"/>')
    A('<!-- ประกายยอด -->')
    A('<circle cx="256" cy="104" r="22" fill="url(#flare)"/>')
    A('<path d="M256 80 L259.4 100.6 L280 104 L259.4 107.4 L256 128 L252.6 107.4 L232 104 L252.6 100.6 Z" fill="#ffffff" stroke="#0b1230" stroke-width=".8"/>')
    A('<!-- หยดแสงที่ฐาน แผ่วงคลื่นทอง/ฟ้า -->')
    for rx, ry, op, w in ((30, 6, .85, 1.4), (54, 10.5, .6, 1.1), (80, 15.5, .38, .9), (108, 21, .2, .8)):
        A(f'<ellipse cx="256" cy="412" rx="{rx}" ry="{ry}" fill="none" stroke="url(#halo)" stroke-width="{w}" opacity="{op}"/>')
    A('<circle cx="256" cy="392" r="34" fill="url(#drop)"/>')
    A('<path d="M256 362 C261.5 379 268 387 268 396 A12 12 0 0 1 244 396 C244 387 250.5 379 256 362 Z" fill="#ffffff" stroke="#b9842f" stroke-width="1.3"/>')
    A('<ellipse cx="251.6" cy="393" rx="2.6" ry="5" fill="#ffe6c0" opacity=".9"/>')
    body = "\n  ".join(p)

    mark = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" role="img" aria-label="KING DIADEM">\n'
            '  <!-- ตรา KING DIADEM แบบเครื่องประดับ · สร้างจาก scripts/build_crest_jewel.py (อย่าแก้มือ ให้แก้ที่สคริปต์)\n'
            '       รูปทรงต่อยอดจาก crest-pr186.svg · ครึ่งซ้ายสะท้อนครึ่งขวาบนแกน x = 256 · มงกุฎไม่ผ่านตัวเบลอ -->\n  '
            + body + '\n</svg>\n')

    glyphs, width = text_paths(font_path, "KING DIADEM", 34, 9.5, 256, 540)
    name = ('<!-- ชื่อใต้ตรา: Cinzel (SIL OFL) แปลงเป็นเส้น ช่องไฟเท่ากัน กึ่งกลางอยู่บนแกนเดียวกับลำแสง -->\n  '
            '<g fill="url(#nameGold)" stroke="#0b1230" stroke-width="1.1" stroke-linejoin="round" paint-order="stroke">'
            + "".join(f'<path d="{d}"/>' for d in glyphs) + '</g>')
    lock = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 572" role="img" aria-label="KING DIADEM">\n'
            '  <!-- ตรา + ชื่อ KING DIADEM · สร้างจาก scripts/build_crest_jewel.py (อย่าแก้มือ ให้แก้ที่สคริปต์) -->\n  '
            '<defs><linearGradient id="nameGold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6dc"/><stop offset=".55" stop-color="#e9cd8f"/><stop offset="1" stop-color="#b88a3e"/></linearGradient></defs>\n  '
            + body + "\n  " + name + '\n</svg>\n')
    return mark, lock, width

if __name__ == "__main__":
    font = sys.argv[1]
    out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "static/brand")
    mark, lock, w = build(font)
    (out / "crest-jewel.svg").write_text(mark, encoding="utf-8")
    (out / "crest-jewel-lockup.svg").write_text(lock, encoding="utf-8")
    print("name width", round(w, 1))
