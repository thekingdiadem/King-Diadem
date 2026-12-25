# วาดฉากบนสุดหน้า Tools และหน้า System ใหม่เป็นเวกเตอร์ (คมทุกขนาดจอ) — ไม่มีเบลอ ไม่มีภาพถ่าย
import random, math, sys, pathlib
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
GOLD="#e2c58a"; GOLD2="#cdb98f"; BLUE="#8fc0ff"; BLUE2="#a3b8cb"; WHITE="#f3f6ff"
def stars(rng, w, h, n, avoid=None, big=0, rects=()):
    s=[]
    for i in range(n):
        x=rng.uniform(0,w); y=rng.uniform(0,h)
        if avoid and math.hypot(x-avoid[0],y-avoid[1])<avoid[2]: continue
        if any(a<=x<=b and c<=y<=d for a,b,c,d in rects): continue
        r=rng.choice([.35,.45,.5,.6,.7,.8,.95,1.1]) ; c=rng.choices([WHITE,"#cfe0ff","#ffe9c4",BLUE2],[6,3,2,1])[0]
        o=rng.uniform(.35,.95)
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" opacity="{o:.2f}"/>')
    for i in range(big):
        x=rng.uniform(20,w-20); y=rng.uniform(20,h*.8); L=rng.uniform(3.5,6)
        if avoid and math.hypot(x-avoid[0],y-avoid[1])<avoid[2]+20: continue
        if any(a-8<=x<=b+8 and c-8<=y<=d+8 for a,b,c,d in rects): continue
        s.append(f'<path d="M{x:.1f} {y-L:.1f} L{x+.5:.1f} {y-.5:.1f} L{x+L:.1f} {y:.1f} L{x+.5:.1f} {y+.5:.1f} L{x:.1f} {y+L:.1f} L{x-.5:.1f} {y+.5:.1f} L{x-L:.1f} {y:.1f} L{x-.5:.1f} {y-.5:.1f} Z" fill="{WHITE}" opacity=".85"/>')
    return "\n".join(s)
def svg(w,h,body,defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" preserveAspectRatio="none"><defs>{defs}</defs>\n{body}\n</svg>\n'

# ── หน้า Tools: 556×1000 · กลางตรา K = (284,190) ───────────────────────────────
rng=random.Random(186)
cx,cy=284,190
defs_k=f'''<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c1430"/><stop offset=".25" stop-color="#14204a"/><stop offset=".6" stop-color="#101a3a"/><stop offset="1" stop-color="#0b1226"/></linearGradient>
<radialGradient id="halo" cx="{cx}" cy="{cy}" r="230" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#2a3f7a" stop-opacity=".75"/><stop offset=".45" stop-color="#1d2d5c" stop-opacity=".35"/><stop offset="1" stop-color="#14204a" stop-opacity="0"/></radialGradient>
<linearGradient id="rib" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{GOLD}" stop-opacity="0"/><stop offset=".25" stop-color="{GOLD}" stop-opacity=".9"/><stop offset=".8" stop-color="#fff3d6"/><stop offset="1" stop-color="#fff3d6" stop-opacity=".2"/></linearGradient>
<linearGradient id="ribb" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/><stop offset=".35" stop-color="{BLUE}" stop-opacity=".7"/><stop offset="1" stop-color="#dfeaff" stop-opacity=".25"/></linearGradient>
<linearGradient id="orb" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BLUE}" stop-opacity=".15"/><stop offset=".3" stop-color="{BLUE}" stop-opacity=".8"/><stop offset=".55" stop-color="#fff6e2"/><stop offset=".8" stop-color="{GOLD}" stop-opacity=".85"/><stop offset="1" stop-color="{GOLD}" stop-opacity=".15"/></linearGradient>'''
rib="M 18 1000 C 30 790, 120 600, 78 420 C 58 330, 30 280, 52 236"
body_k=f'''<rect width="556" height="1000" fill="url(#bg)"/>
<rect width="556" height="1000" fill="url(#halo)"/>
<g>{stars(rng,556,1000,420,(cx,cy,60),9,[(90,480,228,268)])}</g>
<g fill="none" stroke-linecap="round">
 <ellipse cx="{cx}" cy="{cy+6}" rx="250" ry="62" transform="rotate(-13 {cx} {cy})" stroke="url(#orb)" stroke-width="1.3" opacity=".85"/>
 <ellipse cx="{cx}" cy="{cy+6}" rx="262" ry="68" transform="rotate(-13 {cx} {cy})" stroke="url(#orb)" stroke-width=".5" opacity=".5"/>
 <path d="{rib}" stroke="url(#rib)" stroke-width="2.2"/>
 <path d="{rib}" stroke="url(#ribb)" stroke-width=".8" transform="translate(-9 6)"/>
 <path d="{rib}" stroke="url(#rib)" stroke-width=".6" transform="translate(10 -4)" opacity=".7"/>
</g>'''
(out/"tools.svg").write_text(svg(556,1000,body_k,defs_k),encoding="utf-8")

# ── หน้า System ชั้นฟ้า: 360×330 · กลางมงกุฎ = (180,133) · เส้นขอบฟ้า y = 293 ────────
rng=random.Random(2512)
cx,cy=180,133
defs_s=f'''<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1330"/><stop offset=".55" stop-color="#142252"/><stop offset=".88" stop-color="#1b2d63"/><stop offset="1" stop-color="#22366f"/></linearGradient>
<radialGradient id="dawn" cx="180" cy="300" r="190" gradientUnits="userSpaceOnUse" gradientTransform="translate(0 300) scale(1 .35) translate(0 -300)"><stop offset="0" stop-color="#f0c98a" stop-opacity=".55"/><stop offset=".35" stop-color="#c88a6a" stop-opacity=".22"/><stop offset="1" stop-color="#22366f" stop-opacity="0"/></radialGradient>
<linearGradient id="ring" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5fa2ff"/><stop offset=".45" stop-color="#e8f0ff"/><stop offset="1" stop-color="#f0b45c"/></linearGradient>
<linearGradient id="orb" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5fa2ff" stop-opacity=".1"/><stop offset=".25" stop-color="#8fc0ff" stop-opacity=".85"/><stop offset=".5" stop-color="#fff6e2"/><stop offset=".75" stop-color="#f0b45c" stop-opacity=".9"/><stop offset="1" stop-color="#f0b45c" stop-opacity=".1"/></linearGradient>
<linearGradient id="hz" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8fc0ff" stop-opacity="0"/><stop offset=".5" stop-color="#fff3d6"/><stop offset="1" stop-color="#8fc0ff" stop-opacity="0"/></linearGradient>'''
R=86
body_s=f'''<rect width="360" height="330" fill="url(#bg)"/>
<rect width="360" height="330" fill="url(#dawn)"/>
<g>{stars(rng,360,280,230,(cx,cy,R-6),7,[(40,320,250,300)])}</g>
<g fill="none" stroke-linecap="round">
 <circle cx="{cx}" cy="{cy}" r="{R}" stroke="url(#ring)" stroke-width="1.6"/>
 <circle cx="{cx}" cy="{cy}" r="{R+7}" stroke="url(#ring)" stroke-width=".5" opacity=".45"/>
 <circle cx="{cx}" cy="{cy}" r="{R-10}" stroke="#cfe0ff" stroke-width=".4" opacity=".25" stroke-dasharray="1 4"/>
 <ellipse cx="{cx}" cy="{cy+18}" rx="150" ry="26" transform="rotate(-9 {cx} {cy+18})" stroke="url(#orb)" stroke-width="1.3"/>
 <ellipse cx="{cx}" cy="{cy+18}" rx="160" ry="30" transform="rotate(-9 {cx} {cy+18})" stroke="url(#orb)" stroke-width=".5" opacity=".5"/>
 <line x1="0" y1="293" x2="360" y2="293" stroke="url(#hz)" stroke-width=".9"/>
</g>'''
(out/"sky.svg").write_text(svg(360,330,body_s,defs_s),encoding="utf-8")

# ── หน้า System ผิวน้ำ: 380×432 · ขอบฟ้าอยู่ด้านบน · เงาแสงใต้มงกุฎที่ x = 190 ──────────
rng=random.Random(93)
defs_w='''<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b2d63"/><stop offset=".3" stop-color="#121e45"/><stop offset="1" stop-color="#0b1226"/></linearGradient>
<linearGradient id="col" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3d6" stop-opacity=".9"/><stop offset=".5" stop-color="#f0c98a" stop-opacity=".35"/><stop offset="1" stop-color="#f0c98a" stop-opacity="0"/></linearGradient>'''
lines=[]
y=4.0
while y<420:
    gap=2.2+y*0.06
    w=rng.uniform(.4,.8); half=rng.uniform(150,190)*(0.7+0.3*min(1,y/200))
    op=max(.05,.32-y*.0006)
    c=rng.choice(["#8fc0ff","#cfe0ff","#a3b8cb"])
    lines.append(f'<line x1="{190-half:.1f}" y1="{y:.1f}" x2="{190+half:.1f}" y2="{y:.1f}" stroke="{c}" stroke-width="{w:.2f}" opacity="{op:.2f}"/>')
    # เงาแสงทองใต้มงกุฎ: ขีดสั้นตรงกลาง กว้างขึ้นเมื่อใกล้ผู้ดู
    hw=6+y*0.09+rng.uniform(-2,2)
    lines.append(f'<line x1="{190-hw:.1f}" y1="{y:.1f}" x2="{190+hw:.1f}" y2="{y:.1f}" stroke="url(#col)" stroke-width="{w+.5:.2f}" opacity="{max(.15,.95-y/360):.2f}"/>')
    y+=gap
rings=[f'<ellipse cx="190" cy="{40+i*26}" rx="{50+i*34}" ry="{6+i*4.2}" fill="none" stroke="#e2c58a" stroke-width=".5" opacity="{max(.06,.32-i*.05):.2f}"/>' for i in range(6)]
body_w='<rect width="380" height="432" fill="url(#bg)"/>\n<g>'+"\n".join(lines)+'</g>\n<g>'+"\n".join(rings)+'</g>'
(out/"water.svg").write_text(svg(380,432,body_w,defs_w),encoding="utf-8")
for f in ("tools.svg","sky.svg","water.svg"): print(f,(out/f).stat().st_size)
