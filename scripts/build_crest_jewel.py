"""สร้างตรา KING DIADEM แบบเครื่องประดับ (static/brand/crest-jewel.svg และ crest-jewel-lockup.svg)

รุ่นสาม (เจ้าของโปรเจกต์เลือกแทนรุ่นแรก 22 ธ.ค. 2569): ใบมีดซ้อนสามชั้นแบบขนนก มุกปลายแขน แถบทองฝังไพลิน
เพชรกลางแถบ หน้าปัดเคลือบพร้อมลายกิโยเช่ เพชรเม็ดเล็ก 12 เม็ดบนวงแหวน และวงโคจรที่ปลายบรรจบกันสนิท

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


# ---------- รุ่นสาม ----------
MIRROR = 'transform="matrix(-1 0 0 1 512 0)"'
ROOT = (262, 380)
def blade_tf(scale, rot):
    return f'translate({ROOT[0]} {ROOT[1]}) rotate({rot}) scale({scale}) translate({-ROOT[0]} {-ROOT[1]})'
BLADES = [("C", .72, 27), ("B", .87, 14)]      # ขนนกชั้นใน (วาดก่อน อยู่หลังใบหลัก)

def polar(r, deg):
    a = math.radians(deg - 90); return CX + r * math.cos(a), CY + r * math.sin(a)

def ticks():
    seg = {k: [] for k in ("dm", "dM", "lm", "lM")}
    for i in range(72):
        major = i % 6 == 0
        r1, r2 = (R - 6.2, R + 6.2) if major else (R - 3.6, R + 3.6)
        x1, y1 = polar(r1, i * 5); x2, y2 = polar(r2, i * 5)
        seg["dM" if major else "dm"].append(f"M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}")
        seg["lM" if major else "lm"].append(f"M{f(x1+.7)} {f(y1+.7)}L{f(x2+.7)} {f(y2+.7)}")
    p = lambda k, w: f'<path d="{"".join(seg[k])}" stroke-width="{w}"/>'
    return ('<g stroke="#fff7e6" stroke-linecap="round" opacity=".55">' + p("lm", .6) + p("lM", 1.2) + '</g>'
            '<g class="ticks" stroke="#0b1230" stroke-linecap="round" opacity=".85">' + p("dm", .9) + p("dM", 2.2) + '</g>')

def markers():
    """เพชรเม็ดเล็ก 12 เม็ดบนวงแหวนสี ตรงขีดหลัก (ฝั่งซ้ายฟ้า ขวาทอง ตามวงแหวน)"""
    out = []
    rr = R - 14
    for i in range(12):
        deg = i * 30
        cx, cy = polar(rr, deg)
        a = math.radians(deg - 90); u = (math.cos(a), math.sin(a)); n = (-u[1], u[0])
        L, W = 6.5, 3.4
        pts = [(cx + u[0]*L, cy + u[1]*L), (cx + n[0]*W, cy + n[1]*W), (cx - u[0]*L, cy - u[1]*L), (cx - n[0]*W, cy - n[1]*W)]
        d = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts) + " Z"
        side = "mkB" if cx < CX - 1 else ("mkG" if cx > CX + 1 else "mkW")
        out.append(f'<path d="{d}" fill="url(#{side})" stroke="#0b1230" stroke-width="1" stroke-linejoin="round"/>')
        # สันกลางเพชร
        out.append(f'<path d="M{f(pts[0][0])} {f(pts[0][1])} L{f(pts[2][0])} {f(pts[2][1])}" stroke="#ffffff" stroke-width=".5" opacity=".8"/>')
    return "".join(out)

def guilloche():
    rings = "".join(f'<circle cx="{CX}" cy="{CY}" r="{r}"/>' for r in range(34, 176, 7))
    rays = []
    for i in range(96):
        x1, y1 = polar(40, i * 3.75); x2, y2 = polar(174, i * 3.75)
        rays.append(f"M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}")
    return (f'<g fill="none" stroke="#a9bce6" stroke-width=".45" opacity=".10">{rings}</g>'
            f'<path d="{"".join(rays)}" stroke="#a9bce6" stroke-width=".35" opacity=".06"/>')

def rays():
    ps = []
    for deg in (45, 135, 225, 315):
        a = math.radians(deg); n = a + math.pi / 2
        r0, r1, w = 60, 236, 2.6
        bx, by = CX + r0*math.cos(a), CY + r0*math.sin(a)
        tx, ty = CX + r1*math.cos(a), CY + r1*math.sin(a)
        mx, my = CX + (r0+70)*math.cos(a), CY + (r0+70)*math.sin(a)
        ps.append(f'M{f(bx)} {f(by)} L{f(mx+w*math.cos(n))} {f(my+w*math.sin(n))} L{f(tx)} {f(ty)} L{f(mx-w*math.cos(n))} {f(my-w*math.sin(n))} Z')
    return ps

def sparkle(x, y, s, stroke=True):
    d = (f"M{f(x)} {f(y-s)} L{f(x+s*.16)} {f(y-s*.16)} L{f(x+s)} {f(y)} L{f(x+s*.16)} {f(y+s*.16)} "
         f"L{f(x)} {f(y+s)} L{f(x-s*.16)} {f(y+s*.16)} L{f(x-s)} {f(y)} L{f(x-s*.16)} {f(y-s*.16)} Z")
    return f'<path d="{d}" fill="#ffffff"' + (' stroke="#0b1230" stroke-width=".6"' if stroke else '') + '/>'

# แถบมงกุฎ (diadem band) โค้งรับฐาน ฝังอัญมณี
BAND = "M204 364 C225 377 241 381 256 381 C271 381 287 377 308 364 L312 377 C290 392 272 397 256 397 C240 397 222 392 200 377 Z"
BAND_LO = "M201 374 C223 389 240 393.5 256 393.5 C272 393.5 289 389 311 374 L312 377 C290 392 272 397 256 397 C240 397 222 392 200 377 Z"

def build(font):
    p = []; A = p.append
    A('<defs>')
    G = A
    G('<linearGradient id="plat" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".45" stop-color="#d9e2f5"/><stop offset="1" stop-color="#8496c9"/></linearGradient>')
    G('<linearGradient id="platLo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#c4d0ee"/><stop offset=".55" stop-color="#7589c1"/><stop offset="1" stop-color="#34478a"/></linearGradient>')
    G('<linearGradient id="platB" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e6edfb"/><stop offset=".5" stop-color="#a9b9e2"/><stop offset="1" stop-color="#5a6ca8"/></linearGradient>')
    G('<linearGradient id="platBLo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#94a6d6"/><stop offset=".6" stop-color="#4e62a0"/><stop offset="1" stop-color="#243670"/></linearGradient>')
    G('<linearGradient id="platC" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#b8c6ea"/><stop offset=".5" stop-color="#6d81bd"/><stop offset="1" stop-color="#2f4283"/></linearGradient>')
    G('<linearGradient id="platCLo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6c80bb"/><stop offset=".6" stop-color="#34488a"/><stop offset="1" stop-color="#16255a"/></linearGradient>')
    G('<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffaea"/><stop offset=".35" stop-color="#f1d9a2"/><stop offset=".75" stop-color="#d2a660"/><stop offset="1" stop-color="#a8762f"/></linearGradient>')
    G('<linearGradient id="goldLo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e3be78"/><stop offset=".6" stop-color="#b8853c"/><stop offset="1" stop-color="#7d5420"/></linearGradient>')
    G('<linearGradient id="band" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6dc"/><stop offset=".5" stop-color="#e2bf7c"/><stop offset="1" stop-color="#9a6c2a"/></linearGradient>')
    G('<linearGradient id="fTL" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4faff"/><stop offset="1" stop-color="#8ccaff"/></linearGradient>')
    G('<linearGradient id="fTR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9dcff"/><stop offset="1" stop-color="#3f86e6"/></linearGradient>')
    G('<linearGradient id="fBL" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#66aaf6"/><stop offset="1" stop-color="#2459cf"/></linearGradient>')
    G('<linearGradient id="fBR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f69d8"/><stop offset="1" stop-color="#0f2a78"/></linearGradient>')
    G('<linearGradient id="halo" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3f9bff"/><stop offset=".5" stop-color="#e4ecff"/><stop offset="1" stop-color="#ffb04a"/></linearGradient>')
    G('<linearGradient id="bezel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6f9ff"/><stop offset=".28" stop-color="#8ea0cc"/><stop offset=".5" stop-color="#2d3a66"/><stop offset=".72" stop-color="#c9a764"/><stop offset="1" stop-color="#fff1cf"/></linearGradient>')
    G('<linearGradient id="bezelDk" x1="1" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#e8eefc"/><stop offset=".3" stop-color="#7a8cbc"/><stop offset=".55" stop-color="#1e2850"/><stop offset=".78" stop-color="#a88848"/><stop offset="1" stop-color="#f3e2b8"/></linearGradient>')
    G('<linearGradient id="bezelIn" x1="1" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#f6f9ff" stop-opacity=".9"/><stop offset=".5" stop-color="#2d3a66" stop-opacity=".2"/><stop offset="1" stop-color="#fff1cf" stop-opacity=".8"/></linearGradient>')
    G('<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9fd2ff" stop-opacity="0"/><stop offset=".25" stop-color="#cfe9ff" stop-opacity=".85"/><stop offset=".55" stop-color="#ffffff"/><stop offset=".85" stop-color="#ffe2b0" stop-opacity=".9"/><stop offset="1" stop-color="#ffb04a" stop-opacity="0"/></linearGradient>')
    G('<linearGradient id="back" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2a3a78"/><stop offset="1" stop-color="#0c1434"/></linearGradient>')
    G('<linearGradient id="mkB" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e9f4ff"/><stop offset="1" stop-color="#2f6fe0"/></linearGradient>')
    G('<linearGradient id="mkG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff4d8"/><stop offset="1" stop-color="#c98a2e"/></linearGradient>')
    G('<linearGradient id="mkW" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#9fb4e6"/></linearGradient>')
    G('<radialGradient id="pearl" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#ffffff"/><stop offset=".45" stop-color="#e7eefb"/><stop offset="1" stop-color="#8fa2cf"/></radialGradient>')
    G('<radialGradient id="cabB" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#e6f3ff"/><stop offset=".35" stop-color="#5aa2f5"/><stop offset="1" stop-color="#0f2a78"/></radialGradient>')
    G('<radialGradient id="cabW" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#ffffff"/><stop offset=".5" stop-color="#fff1d6"/><stop offset="1" stop-color="#c79a4f"/></radialGradient>')
    G('<radialGradient id="drop"><stop offset="0" stop-color="#ffffff"/><stop offset=".3" stop-color="#ffe9c4" stop-opacity=".9"/><stop offset="1" stop-color="#ff9a3a" stop-opacity="0"/></radialGradient>')
    G('<radialGradient id="flare"><stop offset="0" stop-color="#ffffff"/><stop offset=".25" stop-color="#d7ecff" stop-opacity=".9"/><stop offset="1" stop-color="#5aa8ff" stop-opacity="0"/></radialGradient>')
    G('<radialGradient id="rayg" cx="256" cy="262" r="236" gradientUnits="userSpaceOnUse"><stop offset=".2" stop-color="#e9f1ff" stop-opacity=".95"/><stop offset=".7" stop-color="#ffd38a" stop-opacity=".5"/><stop offset="1" stop-color="#ffb04a" stop-opacity="0"/></radialGradient>')
    G('<radialGradient id="dial" cx="236" cy="230" r="200" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#22336f"/><stop offset=".55" stop-color="#142050"/><stop offset="1" stop-color="#0a1130"/></radialGradient>')
    G('<filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4"/></filter>')
    G('<filter id="shadow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>')
    G(f'<path id="wing" d="{WING}"/><path id="barb" d="{BARB}"/><path id="arm" d="{ARM}"/><path id="gem" d="{GEM}"/><path id="band" d="{BAND}"/>')
    # ชิ้นทั้งหมดของครึ่งขวา (ใช้ทำ keyline และเงาตก)
    G('<g id="pieces">' + "".join(f'<use href="#wing" transform="{blade_tf(s, r)}"/>' for _, s, r in BLADES) +
      '<use href="#wing"/><use href="#barb"/><use href="#arm"/><circle cx="323" cy="149" r="6.6"/></g>')
    # ขนนกชั้นใน: หน้ารับแสง หน้าเงา สัน
    for k, s, r in BLADES:
        G(f'<g id="blade{k}" transform="{blade_tf(s, r)}">'
          f'<use href="#wing" fill="url(#plat{k})"/><path d="{WING_LO}" fill="url(#plat{k}Lo)"/>'
          f'<path d="{WING_RIDGE}" fill="none" stroke="#f4f8ff" stroke-width="{1.2/s:.2f}" stroke-linecap="round" opacity=".85"/></g>')
    G('<g id="half">'
      + "".join(f'<use href="#blade{k}"/>' for k, _, _ in BLADES) +
      '<use href="#barb" fill="url(#plat)"/>'
      f'<path d="{BARB_LO}" fill="url(#platLo)"/>'
      '<path d="M377 338 L418 248" fill="none" stroke="#ffffff" stroke-width="1" stroke-linecap="round" opacity=".9"/>'
      '<use href="#wing" fill="url(#plat)"/>'
      f'<path d="{WING_LO}" fill="url(#platLo)"/>'
      f'<path d="{WING_RIDGE}" fill="none" stroke="#ffffff" stroke-width="1.3" stroke-linecap="round" opacity=".95"/>'
      # เส้นแกะบนใบหลัก ขนานขอบบน
      '<path d="M300 371 C360 356 420 316 452 240" fill="none" stroke="#0b1230" stroke-width=".7" opacity=".35"/>'
      '<use href="#arm" fill="url(#gold)"/>'
      f'<path d="{ARM_LO}" fill="url(#goldLo)"/>'
      f'<path d="{ARM_RIDGE}" fill="none" stroke="#fffdf3" stroke-width="1.3" stroke-linecap="round" opacity=".95"/>'
      # ลายแกะบนแขน (เส้นเข้มบางคู่เส้นสว่าง)
      '<path d="M[REDACTED-PAN] C[REDACTED-PAN] C296 191 302 176 314 164" fill="none" stroke="#7d5420" stroke-width=".8" opacity=".55"/>'
      '<path d="M[REDACTED-PAN] C[REDACTED-PAN] C297 191 303 176 315 164" fill="none" stroke="#fffaea" stroke-width=".5" opacity=".6"/>'
      # ไข่มุกที่ปลายแขน
      '<circle cx="323" cy="149" r="5.4" fill="url(#pearl)"/>'
      '</g>')
    G('</defs>')

    # ── หน้าปัด ─────────────────────────────────────────────────────────
    A('<!-- พื้นหน้าปัด + ลายกิโยเช่ละเอียด -->')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R-8}" fill="url(#dial)"/>')
    A(guilloche())
    A('<g fill="url(#rayg)">' + "".join(f'<path d="{d}"/>' for d in rays()) + '</g>')
    A(f'<path d="M{CX-178} {CY}H{CX+178}" stroke="#cfdcf5" stroke-width=".6" opacity=".35"/>')
    A('<!-- ขอบโลหะนูน: ขอบหยัก ร่องเข้ม สองหน้าตัดแสง 72 ขีด + 12 ขีดหลัก -->')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R+9.5}" fill="none" stroke="#0b1230" stroke-width="4" opacity=".7"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R+9.5}" fill="none" stroke="url(#bezel)" stroke-width="2.6" stroke-dasharray="1.7933 1.7933" stroke-dashoffset="0.8967"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke="#070b1f" stroke-width="17" opacity=".55"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R+3}" fill="none" stroke="url(#bezel)" stroke-width="6.5"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R-3}" fill="none" stroke="url(#bezelDk)" stroke-width="6.5"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke="#0b1230" stroke-width=".7" opacity=".6"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R-5.5}" fill="none" stroke="url(#bezelIn)" stroke-width="1.6"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R+6.3}" fill="none" stroke="#ffffff" stroke-width=".8" opacity=".75"/>')
    A(ticks())
    A('<!-- วงแหวนสี ฟ้าซ้ายไล่ทองขวา + เพชรเม็ดเล็ก 12 เม็ด -->')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R-14}" fill="none" stroke="url(#halo)" stroke-width="5" opacity=".55" filter="url(#glow)"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R-14}" fill="none" stroke="url(#halo)" stroke-width="2.2"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R-14}" fill="none" stroke="#ffffff" stroke-width=".6" opacity=".6"/>')
    A(f'<circle cx="{CX}" cy="{CY}" r="{R-19}" fill="none" stroke="url(#halo)" stroke-width=".5" opacity=".5" stroke-dasharray="1.9859 2.9789" stroke-dashoffset="0.9930"/>')
    A(markers())
    A('<path d="M492 292 A236 50 0 0 0 20 292" fill="none" stroke="url(#halo)" stroke-width="1.6" opacity=".7"/>')
    A('<!-- ลำแสง -->')
    A('<path d="M256 0 L262 262 L256 410 L250 262 Z" fill="url(#beam)" opacity=".9" filter="url(#glow)"/>')
    A('<path d="M256 6 L257.3 262 L256 398 L254.7 262 Z" fill="url(#beam)"/>')
    # ── ชั้นหลัง เงา keyline มงกุฎ ────────────────────────────────────
    back = '<use href="#wing" transform="translate(256 381) scale(1.1) rotate(-7) translate(-256 -381)"/>'
    A('<g fill="url(#back)" stroke="#9fb3e6" stroke-width=".9" stroke-opacity=".55" opacity=".8">' + back + f'<g {MIRROR}>{back}</g></g>')
    A(f'<g fill="#02040e" opacity=".5" transform="translate(0 11)" filter="url(#shadow)"><use href="#pieces"/><g {MIRROR}><use href="#pieces"/></g><use href="#gem"/><use href="#band"/></g>')
    A(f'<g fill="#0b1230" stroke="#0b1230" stroke-width="5.5" stroke-linejoin="round"><use href="#pieces"/><g {MIRROR}><use href="#pieces"/></g><use href="#gem"/><use href="#band"/></g>')
    A(f'<use href="#half"/><g {MIRROR}><use href="#half"/></g>')
    A('<!-- ไพลิน 4 หน้า + เส้นเหลี่ยมภายใน + ขาจับทอง -->')
    A('<path d="M256 118 L228 252 L256 244 Z" fill="url(#fTL)"/><path d="M256 118 L284 252 L256 244 Z" fill="url(#fTR)"/>')
    A('<path d="M228 252 L256 356 L256 244 Z" fill="url(#fBL)"/><path d="M284 252 L256 356 L256 244 Z" fill="url(#fBR)"/>')
    A('<path d="M256 118 L256 356 M228 252 L256 244 L284 252" fill="none" stroke="#f4faff" stroke-width=".9" opacity=".85"/>')
    A('<path d="M256 150 L238 250 M256 150 L274 250 M240 256 L256 330 L272 256" fill="none" stroke="#ffffff" stroke-width=".55" opacity=".45"/>')
    A('<path d="M256 124 L236 248" stroke="#ffffff" stroke-width="1.1" stroke-linecap="round" opacity=".7"/>')
    A('<path d="M245 200 L251 170 L256 196 Z" fill="#ffffff" opacity=".35"/>')
    A('<radialGradient id="gemIn" cx="256" cy="236" r="70" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#e8f6ff" stop-opacity=".55"/><stop offset="1" stop-color="#2f6fe0" stop-opacity="0"/></radialGradient>')
    A('<use href="#gem" fill="url(#gemIn)"/>')
    A(sparkle(244, 186, 6.5, False))
    A('<use href="#gem" fill="none" stroke="url(#gold)" stroke-width="3" stroke-linejoin="round"/>')
    A('<!-- แถบมงกุฎฝังอัญมณี: รับฐานมงกุฎ หยดแสงห้อยอยู่ใต้แถบ -->')
    A('<use href="#band" fill="url(#band)"/>')
    A(f'<path d="{BAND_LO}" fill="url(#goldLo)" opacity=".85"/>')
    A('<path d="M206 366.5 C226 379 241 383.5 256 383.5 C271 383.5 286 379 306 366.5" fill="none" stroke="#fffaea" stroke-width="1" opacity=".9"/>')
    A('<path d="M203 375 C224 389 240 394 256 394 C272 394 288 389 309 375" fill="none" stroke="#6b4716" stroke-width=".8" opacity=".6"/>')
    # ไพลินหลังเต่าสองเม็ดในตัวเรือนทอง
    for x in (229, 283):
        y = 387 - abs(x - 256) * .17
        A(f'<circle cx="{x}" cy="{f(y)}" r="6.4" fill="url(#gold)" stroke="#0b1230" stroke-width=".9"/><circle cx="{x}" cy="{f(y)}" r="4.6" fill="url(#cabB)"/><circle cx="{x-1.5}" cy="{f(y-1.6)}" r="1.2" fill="#ffffff" opacity=".9"/>')
    # ไข่มุกปิดปลายแถบ
    for x, y in ((202, 371), (310, 371)):
        A(f'<circle cx="{x}" cy="{y}" r="5" fill="url(#pearl)" stroke="#0b1230" stroke-width=".9"/>')
    # เพชรเม็ดกลางบนแกน (ใหญ่ขึ้น อ่านออกบนมือถือ)
    A('<path d="M245 389 L256 374 L267 389 L256 406 Z" fill="url(#mkW)" stroke="#0b1230" stroke-width="1.1" stroke-linejoin="round"/>')
    A('<path d="M245 389 L256 384 L267 389 M256 374 L256 406" fill="none" stroke="#ffffff" stroke-width=".7" opacity=".85"/>')
    A('<path d="M249 388 L256 378 L256 384 Z" fill="#ffffff" opacity=".7"/>')
    A('<path d="M20 292 A236 50 0 0 0 492 292" fill="none" stroke="#0b1230" stroke-width="5" opacity=".35"/>')
    A('<path d="M20 292 A236 50 0 0 0 492 292" fill="none" stroke="url(#halo)" stroke-width="4.5" opacity=".5" filter="url(#glow)"/>')
    A('<path d="M20 292 A236 50 0 0 0 492 292" fill="none" stroke="url(#halo)" stroke-width="2"/>')
    A('<!-- ประกาย -->')
    A('<circle cx="256" cy="104" r="22" fill="url(#flare)"/>')
    A(sparkle(256, 104, 24))
    for x in (466, 46):
        A(f'<circle cx="{x}" cy="196" r="9" fill="url(#flare)"/>' + sparkle(x, 196, 8, False))
    A('<!-- หยดแสงห้อยใต้แถบ แผ่วงคลื่นทอง/ฟ้า -->')
    for rx, ry, op, w, dash in ((24, 4.6, .9, 1.3, ""), (42, 8, .6, 1, ""), (62, 11.5, .35, .8, "")):
        A(f'<ellipse cx="256" cy="443" rx="{rx}" ry="{ry}" fill="none" stroke="url(#halo)" stroke-width="{w}" opacity="{op}"{dash}/>')
    A('<circle cx="256" cy="428" r="26" fill="url(#drop)"/>')
    A('<path d="M256 405 L256 410" stroke="url(#gold)" stroke-width="1.6"/>')
    A('<path d="M256 409 C260.5 421 266 428 266 435 A10 10 0 0 1 246 435 C246 428 251.5 421 256 409 Z" fill="#ffffff" stroke="#b9842f" stroke-width="1.2"/>')
    A('<ellipse cx="252.4" cy="432" rx="2.2" ry="4.2" fill="#ffe6c0" opacity=".9"/>')
    body = "\n  ".join(p)
    mark = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" role="img" aria-label="KING DIADEM">\n  ' + body + '\n</svg>\n')
    glyphs, w = text_paths(font, "KING DIADEM", 34, 9.5, 256, 548)
    name = ('<g fill="url(#nameGold)" stroke="#0b1230" stroke-width="1.1" stroke-linejoin="round" paint-order="stroke">'
            + "".join(f'<path d="{d}"/>' for d in glyphs) + '</g>')
    rule = ('<g><linearGradient id="ruleG" x1="110" y1="0" x2="402" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#3f9bff" stop-opacity=".2"/><stop offset=".42" stop-color="#cfe0ff"/><stop offset=".58" stop-color="#ffe2b0"/><stop offset="1" stop-color="#ffb04a" stop-opacity=".2"/></linearGradient><path d="M110 506 H240 M272 506 H402" stroke="url(#ruleG)" stroke-width="1.1"/>'
            '<path d="M256 499 L263 506 L256 513 L249 506 Z" fill="url(#mkW)" stroke="#0b1230" stroke-width=".8"/>'
            '<circle cx="110" cy="506" r="1.6" fill="#3f9bff"/><circle cx="402" cy="506" r="1.6" fill="#ffb04a"/></g>')
    lock = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 572" role="img" aria-label="KING DIADEM">\n  '
            '<defs><linearGradient id="nameGold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6dc"/><stop offset=".55" stop-color="#e9cd8f"/><stop offset="1" stop-color="#b88a3e"/></linearGradient></defs>\n  '
            + body + "\n  " + rule + "\n  " + name + '\n</svg>\n')
    return mark, lock

if __name__ == "__main__":
    font = sys.argv[1]
    out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "static/brand")
    mark, lock = build(font)
    (out / "crest-jewel.svg").write_text(mark, encoding="utf-8")
    (out / "crest-jewel-lockup.svg").write_text(lock, encoding="utf-8")
    print(len(mark), len(lock))
