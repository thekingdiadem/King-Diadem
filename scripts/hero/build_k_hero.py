"""พื้นหลังหน้าเข้าสู่ระบบ/สมัคร จากตรา K (static/brand/k-logo-master.png)
จอกว้าง: เนบิวลามืด + ตรา K กลางภาพ · มือถือ: เนบิวลาอย่างเดียว (การ์ดมีโลโก้แล้ว)
รัน: python scripts/hero/build_k_hero.py static/brand/k-logo-master.png .
ไฟล์ static/logo.png และ static/brand/k-logo.png (พื้นโปร่ง) ทำแยกจากไฟล์ต้นฉบับเดียวกัน"""
import sys, numpy as np
from PIL import Image, ImageFilter
R = np.random.default_rng(7)
LOGO = sys.argv[1]; REPO = sys.argv[2]

def nebula(w, h, blobs):
    img = np.zeros((h, w, 3), np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for cx, cy, rx, ry, col, a in blobs:
        d = ((xx - cx*w)/(rx*w))**2 + ((yy - cy*h)/(ry*h))**2
        img += np.exp(-d)[..., None] * np.array(col, np.float32)[None, None] * a
    # ลายเมฆ: noise หลายชั้นเบลอ คูณเข้าไปให้ไม่เรียบเป็นวง
    n = np.zeros((h, w), np.float32)
    for s, wgt in ((64, .5), (24, .3), (8, .2)):
        small = R.random((max(2, h//s), max(2, w//s))).astype(np.float32)
        n += np.asarray(Image.fromarray((small*255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32)/255*wgt
    img *= (0.15 + 1.2*n**2)[..., None] * 0.42
    img = np.asarray(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w/220)), np.float32)
    # ดาว: เล็ก คม ไม่ฟุ้ง
    k = int(w*h/900)
    xs, ys = R.integers(0, w, k), R.integers(0, h, k)
    br = (R.random(k)**5)*235 + 20
    for x, y, b in zip(xs, ys, br):
        img[y, x] = np.maximum(img[y, x], b)
    for _ in range(int(w*h/400000)):   # ดาวสว่างไม่กี่ดวง มีแสงฟุ้งเล็กน้อย
        x, y = R.integers(0, w), R.integers(0, h); r = max(3, w//500)
        y0, y1, x0, x1 = max(0, y-r*4), min(h, y+r*4), max(0, x-r*4), min(w, x+r*4)
        g = np.exp(-(((xx[y0:y1, x0:x1]-x)**2+(yy[y0:y1, x0:x1]-y)**2)/(2*r*r)))
        img[y0:y1, x0:x1] += g[..., None]*np.array([150, 180, 255], np.float32)
    return np.clip(img, 0, 255)

PURPLE, BLUE, GOLD, PINK = (95, 70, 190), (40, 70, 170), (200, 150, 70), (150, 80, 170)

def logo_on(img, cx, cy, size):
    h, w, _ = img.shape
    L = np.asarray(Image.open(LOGO).convert('RGB').resize((size, size), Image.LANCZOS), np.float32)
    # ขอบรูปโลโก้เป็นอวกาศดำ — ใช้ screen blend แล้วจางขอบเป็นวงกลม ไม่เห็นรอยต่อสี่เหลี่ยม
    yy, xx = np.mgrid[0:size, 0:size]; d = np.hypot(xx-size/2, yy-size/2)/(size/2)
    m = np.clip((1.0-d)/0.18, 0, 1)[..., None]
    x0, y0 = int(cx*w-size/2), int(cy*h-size/2)
    sub = img[y0:y0+size, x0:x0+size]
    scr = 255 - (255-sub)*(255-L)/255
    img[y0:y0+size, x0:x0+size] = sub*(1-m) + scr*m
    return img

# จอกว้าง: โลโก้ K อยู่กลางภาพ (CSS วางภาพไว้ซ้าย 72vw การ์ดอยู่ขวา)
W, H = 2560, 1440
d = nebula(W, H, [(.5, .45, .35, .45, PURPLE, 1.0), (.3, .6, .3, .4, BLUE, .9), (.68, .38, .22, .3, GOLD, .55), (.62, .62, .25, .3, PINK, .5)])
d = logo_on(d, .5, .46, 1000)
Image.fromarray(d.astype(np.uint8)).save(f'{REPO}/static/hero.jpg', quality=86, optimize=True, progressive=True)
# มือถือ: ไม่มีโลโก้ในภาพ (การ์ดมีโลโก้อยู่แล้ว — เดิมตัวหนังสือในภาพโผล่ใต้การ์ดดูรก)
m = nebula(1280, 720, [(.5, .5, .4, .55, PURPLE, 1.0), (.25, .65, .3, .45, BLUE, .9), (.72, .35, .22, .3, GOLD, .5), (.65, .7, .25, .3, PINK, .45)])
Image.fromarray(m.astype(np.uint8)).save(f'{REPO}/static/hero_m.jpg', quality=86, optimize=True, progressive=True)
