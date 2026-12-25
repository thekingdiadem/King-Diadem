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
    placed=[]
    for i in range(big):
        x=rng.uniform(20,w-20); y=rng.uniform(20,h*.8); L=rng.uniform(3.5,6)
        if any(math.hypot(x-a,y-b)<28 for a,b in placed): continue
        placed.append((x,y))
        if avoid and math.hypot(x-avoid[0],y-avoid[1])<avoid[2]+20: continue
        if any(a-8<=x<=b+8 and c-8<=y<=d+8 for a,b,c,d in rects): continue
        s.append(f'<path d="M{x:.1f} {y-L:.1f} L{x+.5:.1f} {y-.5:.1f} L{x+L:.1f} {y:.1f} L{x+.5:.1f} {y+.5:.1f} L{x:.1f} {y+L:.1f} L{x-.5:.1f} {y+.5:.1f} L{x-L:.1f} {y:.1f} L{x-.5:.1f} {y-.5:.1f} Z" fill="{WHITE}" opacity=".85"/>')
    return "\n".join(s)
def moon(x,y,r,uid,seed=7):
    rng=random.Random(seed)
    m=[f'<radialGradient id="mn{uid}" cx="{x-r*.25:.1f}" cy="{y-r*.25:.1f}" r="{r*1.25:.1f}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff4d6"/><stop offset=".7" stop-color="#f4dea6"/><stop offset="1" stop-color="#e2c486"/></radialGradient>',
       f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#mn{uid})"/>']
    for k in range(9):
        a=rng.uniform(0,6.28); d=rng.uniform(0,r*.62); rr=rng.uniform(r*.08,r*.2)
        m.append(f'<ellipse cx="{x+d*math.cos(a):.1f}" cy="{y+d*math.sin(a):.1f}" rx="{rr:.1f}" ry="{rr*rng.uniform(.6,1):.1f}" fill="#b89a62" opacity="{rng.uniform(.07,.14):.2f}"/>')
    return "".join(m)
def bird(x,y,s=1,col="#050818"):
    return (f'<path transform="translate({x:.1f} {y:.1f}) scale({s})" fill="{col}" d="M-5 0 C-5 -3 -2 -5 1 -5 C3 -5 4 -6 5 -7 L6 -6 C5 -5 5 -4 5 -3 C5 0 3 2 0 2 L-3 2 L-9 4 L-5 1 Z"/>'
            f'<path transform="translate({x:.1f} {y:.1f}) scale({s})" d="M-1 2 L-1.5 4.5 M1.5 2 L1.5 4.5" stroke="{col}" stroke-width=".6"/>')
def svg(w,h,body,defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" preserveAspectRatio="none"><defs>{defs}</defs>\n{body}\n</svg>\n'

# ── หน้า Tools: 556×1000 · กลางตรา K = (284,190) ───────────────────────────────
rng=random.Random(186)
cx,cy=284,190
defs_k=f'''<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c1430"/><stop offset=".25" stop-color="#14204a"/><stop offset=".6" stop-color="#101a3a"/><stop offset="1" stop-color="#0b1226"/></linearGradient>
<linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a2f78" stop-opacity="0"/><stop offset=".55" stop-color="#3a2f78" stop-opacity=".0"/><stop offset=".72" stop-color="#4a3a86" stop-opacity=".6"/><stop offset=".9" stop-color="#7a4f8e" stop-opacity=".55"/><stop offset="1" stop-color="#2a2460" stop-opacity=".3"/></linearGradient>
<radialGradient id="halo" cx="{cx}" cy="{cy}" r="230" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#2a3f7a" stop-opacity=".75"/><stop offset=".45" stop-color="#1d2d5c" stop-opacity=".35"/><stop offset="1" stop-color="#14204a" stop-opacity="0"/></radialGradient>
<linearGradient id="rib" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{GOLD}" stop-opacity="0"/><stop offset=".25" stop-color="{GOLD}" stop-opacity=".9"/><stop offset=".8" stop-color="#fff3d6"/><stop offset="1" stop-color="#fff3d6" stop-opacity=".2"/></linearGradient>
<linearGradient id="ribb" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/><stop offset=".35" stop-color="{BLUE}" stop-opacity=".7"/><stop offset="1" stop-color="#dfeaff" stop-opacity=".25"/></linearGradient>
<linearGradient id="orb" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BLUE}" stop-opacity=".15"/><stop offset=".3" stop-color="{BLUE}" stop-opacity=".8"/><stop offset=".55" stop-color="#fff6e2"/><stop offset=".8" stop-color="{GOLD}" stop-opacity=".85"/><stop offset="1" stop-color="{GOLD}" stop-opacity=".15"/></linearGradient>'''
def leaf(x,y,L,w,a,col="#060a1c",op=.96):
    return (f'<path d="M0 0 Q{L*.45:.1f} {-w:.1f} {L:.1f} 0 Q{L*.45:.1f} {w*.8:.1f} 0 0Z" '
            f'transform="translate({x:.1f} {y:.1f}) rotate({a:.1f})" fill="{col}" opacity="{op}"/>')
def bamboo(rng, stems, col="#060a1c"):
    out=[]
    for st in stems:
        x0,y0,x1,y1,n=st[:5]; bend=0 if len(st)>5 else rng.uniform(-14,14)
        out.append(f'<path d="M{x0} {y0} Q{(x0+x1)/2+bend:.1f} {(y0+y1)/2:.1f} {x1} {y1}" stroke="{col}" stroke-width="1.1" fill="none"/>')
        for i in range(n):
            t=(i+1)/(n+1); x=x0+(x1-x0)*t; y=y0+(y1-y0)*t
            base=math.degrees(math.atan2(y1-y0,x1-x0))
            for k in range(rng.choice([2,3,3,4])):
                a=base+rng.uniform(-70,70)+rng.choice([-1,1])*25
                out.append(leaf(x,y,rng.uniform(16,30),rng.uniform(2.6,4.2),a,col))
    return "\n".join(out)
rib="M 18 1000 C 30 790, 120 600, 78 420 C 58 330, 30 280, 52 236"
body_k=f'''<rect width="556" height="1000" fill="url(#bg)"/>
<rect width="556" height="1000" fill="url(#halo)"/>
<rect y="0" width="556" height="330" fill="url(#dusk)"/>
<g>{stars(rng,556,1000,420,(cx,cy,60),9,[(90,480,228,268)])}</g>
<g fill="none" stroke-linecap="round">
 <ellipse cx="{cx}" cy="{cy+6}" rx="250" ry="62" transform="rotate(-13 {cx} {cy})" stroke="url(#orb)" stroke-width="1.3" opacity=".85"/>
 <ellipse cx="{cx}" cy="{cy+6}" rx="262" ry="68" transform="rotate(-13 {cx} {cy})" stroke="url(#orb)" stroke-width=".5" opacity=".5"/>
 <path d="{rib}" stroke="url(#rib)" stroke-width="2.2"/>
 <path d="{rib}" stroke="url(#ribb)" stroke-width=".8" transform="translate(-9 6)"/>
 <path d="{rib}" stroke="url(#rib)" stroke-width=".6" transform="translate(10 -4)" opacity=".7"/>
</g>
<path d="M110 104 Q150 122 236 112 M110 118 Q148 138 230 128" stroke="#050818" stroke-width=".6" fill="none" opacity=".75"/>
{moon(177,130,26,"t")}
<g>{bamboo(random.Random(77),[(150,40,120,262,4),(96,120,190,92,3)],"#222a5e")}</g>
<g>{bamboo(random.Random(51),[(96,70,148,196,5),(124,40,100,300,4),(110,160,206,110,2,0)])}</g>
{bird(170,123.6,1.15)}'''
(out/"tools.svg").write_text(svg(556,1000,body_k,defs_k),encoding="utf-8")

# ── หน้า System ชั้นฟ้า: 360×330 · กลางมงกุฎ = (180,133) · เส้นขอบฟ้า y = 293 ────────
# ฟ้ารุ่งของพี่คิงเช้า 25 ธ.ค. 06:13–06:29: น้ำเงินเข้มข้างบน ม่วงลงมา ส้มบางๆ ที่ขอบฟ้า
# พระจันทร์กำลังตกทางซ้าย แสงอาทิตย์กำลังขึ้นทางขวา · ตึกแถว ต้นมะพร้าว หอน้ำ เสาไฟ เป็นเงาดำ
rng=random.Random(2512)
cx,cy=180,133
HZ=293
defs_s=f'''<linearGradient id="bg" x1="0" y1="0" x2="0" y2="{HZ}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#0a1230"/><stop offset=".38" stop-color="#131d4c"/><stop offset=".62" stop-color="#262a6a"/><stop offset=".78" stop-color="#4b3a82"/><stop offset=".88" stop-color="#8a4f80"/><stop offset=".95" stop-color="#d27652"/><stop offset="1" stop-color="#f0a865"/></linearGradient>
<radialGradient id="east" cx="292" cy="{HZ}" r="120" gradientUnits="userSpaceOnUse" gradientTransform="translate(292 {HZ}) scale(1 .42) translate(-292 -{HZ})"><stop offset="0" stop-color="#ffc27a" stop-opacity=".75"/><stop offset=".45" stop-color="#e98a55" stop-opacity=".28"/><stop offset="1" stop-color="#e98a55" stop-opacity="0"/></radialGradient>
<linearGradient id="ring" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5fa2ff"/><stop offset=".45" stop-color="#e8f0ff"/><stop offset="1" stop-color="#f0b45c"/></linearGradient>
<linearGradient id="orb" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5fa2ff" stop-opacity=".1"/><stop offset=".25" stop-color="#8fc0ff" stop-opacity=".85"/><stop offset=".5" stop-color="#fff6e2"/><stop offset=".75" stop-color="#f0b45c" stop-opacity=".9"/><stop offset="1" stop-color="#f0b45c" stop-opacity=".1"/></linearGradient>'''
INK="#070a1c"
def skyline(rng, HZ=HZ, W=360, mid=(56,304)):
    g=[]
    # ตึกแถว: ใต้คำ KING DIADEM (x 60–300) เตี้ยไม่เกิน 14 ไม่ให้ทับตัวอักษร ริมจอสูงได้
    x=-4
    while x<W+4:
        w=rng.uniform(14,34)
        cap=10 if mid[0]<x<mid[1] else 24
        h=rng.uniform(6,cap)
        g.append(f'<rect x="{x:.1f}" y="{HZ-h:.1f}" width="{w+.6:.1f}" height="{h+40:.1f}" fill="{INK}"/>')
        # หน้าร้านเปิดไฟตอนเช้ามืด: แถบไฟเล็กๆ ที่ฐานตึก
        if rng.random()<.55:
            lw=w*rng.uniform(.2,.45); lx=x+rng.uniform(1,w-lw-1)
            g.append(f'<rect x="{lx:.1f}" y="{HZ-2.2:.1f}" width="{lw:.1f}" height="1.2" fill="#ffc68a" opacity="{rng.uniform(.3,.55):.2f}"/>')
        for k in range(int(h//7)):
            if rng.random()<.25:
                g.append(f'<rect x="{x+rng.uniform(2,w-4):.1f}" y="{HZ-h+3+k*6:.1f}" width="1.4" height="1.8" fill="#ffd9a0" opacity=".7"/>')
        x+=w
    return "\n".join(g)
def palm(x,h,lean,rng,HZ=HZ):
    tx=x+lean; ty=HZ-h
    p=[f'<path d="M{x} {HZ} Q{x+lean*.2:.1f} {HZ-h*.55:.1f} {tx:.1f} {ty:.1f}" stroke="{INK}" stroke-width="1.6" fill="none"/>']
    for a in (-160,-130,-100,-62,-30,-5,20,200):
        a+=rng.uniform(-8,8); L=rng.uniform(13,19)
        ex=tx+L*math.cos(math.radians(a)); ey=ty+L*math.sin(math.radians(a))+L*.35
        mx=tx+L*.55*math.cos(math.radians(a)); my=ty+L*.55*math.sin(math.radians(a))-3
        p.append(f'<path d="M{tx:.1f} {ty:.1f} Q{mx:.1f} {my:.1f} {ex:.1f} {ey:.1f}" stroke="{INK}" stroke-width="2.2" stroke-linecap="round" fill="none"/>')
    return "\n".join(p)
def lamp(x,h,side=1,HZ=HZ):
    return (f'<path d="M{x} {HZ} V{HZ-h} q0 -3 {6*side} -3" stroke="{INK}" stroke-width=".9" fill="none"/>'
            f'<circle cx="{x+6*side}" cy="{HZ-h-2}" r="1.5" fill="#ffe2ad"/>')
def tower(x,HZ=HZ):
    return (f'<rect x="{x-1.2}" y="{HZ-46}" width="2.4" height="46" fill="{INK}"/>'
            f'<path d="M{x-6} {HZ-46} Q{x} {HZ-60} {x+6} {HZ-46} Q{x} {HZ-41} {x-6} {HZ-46}Z" fill="{INK}"/>'
            f'<rect x="{x-.4}" y="{HZ-61}" width=".8" height="9" fill="{INK}"/>')
R=86
body_s=f'''<rect width="360" height="330" fill="url(#bg)"/>
<rect width="360" height="{HZ}" fill="url(#east)"/>
<rect y="{HZ}" width="360" height="{330-HZ}" fill="#0a1026"/>
<g>{stars(rng,360,205,190,(cx,cy,R-6),6,[(40,320,230,300),(20,70,190,240)])}</g>
{moon(44,212,9,"s",11)}
<g fill="none" stroke-linecap="round">
 <circle cx="{cx}" cy="{cy}" r="{R}" stroke="url(#ring)" stroke-width="1.6"/>
 <circle cx="{cx}" cy="{cy}" r="{R+7}" stroke="url(#ring)" stroke-width=".5" opacity=".45"/>
 <circle cx="{cx}" cy="{cy}" r="{R-10}" stroke="#cfe0ff" stroke-width=".4" opacity=".25" stroke-dasharray="1 4"/>
 <ellipse cx="{cx}" cy="{cy+18}" rx="150" ry="26" transform="rotate(-9 {cx} {cy+18})" stroke="url(#orb)" stroke-width="1.3"/>
 <ellipse cx="{cx}" cy="{cy+18}" rx="160" ry="30" transform="rotate(-9 {cx} {cy+18})" stroke="url(#orb)" stroke-width=".5" opacity=".5"/>
</g>
<g>{skyline(random.Random(613))}</g>
{tower(318)}
{palm(26,40,-6,random.Random(1))}{palm(44,30,5,random.Random(2))}{palm(338,38,6,random.Random(3))}{palm(300,26,-4,random.Random(4))}
{lamp(66,26)}{lamp(296,26,-1)}'''
(out/"sky.svg").write_text(svg(360,330,body_s,defs_s),encoding="utf-8")

# ── หน้า System พื้นล่าง: 380×432 · ถนนเปียกยามรุ่ง ต่อจากขอบฟ้า · เงาทองของมงกุฎที่ x = 190 ──
rng=random.Random(93)
defs_w='''<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1026"/><stop offset=".4" stop-color="#0c1430"/><stop offset="1" stop-color="#0b1226"/></linearGradient>
<linearGradient id="col" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd9a0" stop-opacity=".85"/><stop offset=".5" stop-color="#f0a865" stop-opacity=".3"/><stop offset="1" stop-color="#f0a865" stop-opacity="0"/></linearGradient>
<linearGradient id="lit" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd9a0" stop-opacity=".5"/><stop offset="1" stop-color="#ffd9a0" stop-opacity="0"/></linearGradient>'''
g=[]
# เส้นถนนเข้าหาจุดกลางขอบฟ้า
for dx in (-520,-300,-150,150,300,520):
    g.append(f'<line x1="190" y1="0" x2="{190+dx}" y2="432" stroke="#8fa8d8" stroke-width=".5" opacity=".12"/>')
# เส้นประกลางถนน
y=14.0
while y<420:
    L=3+y*.05; g.append(f'<line x1="190" y1="{y:.1f}" x2="190" y2="{y+L:.1f}" stroke="#cfd8ea" stroke-width="{.4+y*.004:.2f}" opacity=".16"/>'); y+=L*2.4
# เงาไฟหน้าร้านบนถนนเปียก: ขีดตั้งบางๆ ใต้ไฟร้าน
for i in range(16):
    x=rng.uniform(10,370)
    if abs(x-190)<26: continue
    g.append(f'<rect x="{x:.1f}" y="0" width="{rng.uniform(.8,1.6):.1f}" height="{rng.uniform(30,80):.0f}" fill="url(#lit)" opacity="{rng.uniform(.25,.6):.2f}"/>')
# เงาทองใต้มงกุฎ
y=2.0
while y<300:
    hw=4+y*0.08+rng.uniform(-1.5,1.5); w=rng.uniform(.5,.9)
    g.append(f'<line x1="{190-hw:.1f}" y1="{y:.1f}" x2="{190+hw:.1f}" y2="{y:.1f}" stroke="url(#col)" stroke-width="{w:.2f}" opacity="{max(.12,.9-y/320):.2f}"/>')
    y+=2.4+y*.05
body_w='<rect width="380" height="432" fill="url(#bg)"/>\n<g>'+"\n".join(g)+'</g>'
(out/"water.svg").write_text(svg(380,432,body_w,defs_w),encoding="utf-8")
# ── หน้าจักรวาล: เงาเมืองยามดึกใต้ฟ้าดาว 400×120 วางชิดแถบเมนูล่าง ─────────────────
# ดาวทุกดวงในหน้านี้คือการคุยหนึ่งครั้ง ลอยอยู่เหนือเมืองเดียวกับฟ้ารุ่งหน้าระบบ (ก่อนรุ่ง ฟ้ายังม่วงจางๆ)
TH=106
defs_t=f'''<linearGradient id="g" x1="0" y1="0" x2="0" y2="{TH}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#2a2a6a" stop-opacity="0"/><stop offset=".55" stop-color="#2a2a6a" stop-opacity=".25"/><stop offset="1" stop-color="#4b3a82" stop-opacity=".6"/></linearGradient>'''
body_t=(f'<rect width="400" height="{TH}" fill="url(#g)"/><rect y="{TH}" width="400" height="{120-TH}" fill="{INK}"/>'
        +skyline(random.Random(2025),TH,400,(-1,-1))+tower(64,TH)+palm(22,34,-5,random.Random(5),TH)+palm(372,36,5,random.Random(6),TH)
        +palm(250,24,-3,random.Random(8),TH)+lamp(140,22,1,TH)+lamp(316,22,-1,TH))
(out/"town.svg").write_text(svg(400,120,body_t,defs_t).replace('preserveAspectRatio="none"','preserveAspectRatio="xMidYMax slice"'),encoding="utf-8")
for f in ("tools.svg","sky.svg","water.svg","town.svg"): print(f,(out/f).stat().st_size)
