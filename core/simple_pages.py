"""
core/simple_pages.py — หน้าเว็บที่แค่ส่งไฟล์ HTML ใน static/ ให้ที่ URL สั้น (ไม่ต้องรู้จักบัญชี โควตา หรือ AI)

/learn · /safe · /care · /filmed · /lost · /sky · /equations · /saturn · /universe · /proof · /power · /lock
แยกออกจาก app.py ให้ไฟล์หลักเล็กลง · app.py include router นี้ ณ ตำแหน่งเดิม — URL และเนื้อหาเหมือนเดิมทุกอย่าง
"""
from fastapi import APIRouter
from fastapi.responses import FileResponse, HTMLResponse

from core.page_lang import english, wants_english

router = APIRouter()


@router.get("/learn")
async def learn_page():
    return FileResponse("static/learn.html")


@router.get("/safe")
async def safe_page():
    """หน้าฉุกเฉินแตะเดียว (static/safe.html): โทร 191/1669/1300 · ส่งตำแหน่งให้คนที่ไว้ใจ · ที่ที่มีคนใกล้ตัว
    ตำแหน่งอยู่ในเครื่องผู้ใช้ ไปถึงแค่แอปแผนที่หรือคนที่ผู้ใช้เลือกส่ง — เซิร์ฟเวอร์ไม่รู้"""
    return FileResponse("static/safe.html")


@router.get("/care")
async def care_page():
    """ระบบทำอะไรเวลามีคนอยากทำร้ายตัวเอง (static/care.html): เบอร์อยู่บนสุด · ทำอะไร · ทำอะไรไม่ได้ · เก็บอะไรไว้
    ทุกข้อต้องตรงกับโค้ดจริง (tests/test_care_page.py) · หน้าขอความช่วยเหลือตอนถูกคุกคามคือ /safe"""
    return FileResponse("static/care.html")


@router.get("/filmed")
async def filmed_page():
    """สงสัยว่าโดนแอบถ่าย (static/filmed.html): ทำอะไรก่อน · 7 แบบที่เจอบ่อย · แจ้งที่ไหน · ขอให้ลบภาพ
    ไม่มีฟอร์ม ไม่ส่งอะไรเข้าเซิร์ฟเวอร์ · แชตส่งลิงก์ /filmed#<แบบ> (core/image_abuse.py)"""
    return FileResponse("static/filmed.html")


@router.get("/lost")
async def lost_page():
    """สัตว์เลี้ยงหาย (static/lost.html): แผนตามชนิดสัตว์และเวลาที่หาย · ออกหากลางคืน · จุดอาหารกับแป้งดูรอย
    · ระวังมิจฉาชีพ · คนเจอสัตว์หลง · กันหลุดซ้ำ · ทำใบประกาศด้วย canvas ในเครื่อง (รูปไม่ออกจากเครื่อง)
    แชตส่งลิงก์ /lost#<แบบ> (core/lost_pet.py)"""
    return FileResponse("static/lost.html")


@router.get("/sky")
async def sky_page():
    """ท้องฟ้าจริง ณ ตำแหน่งและเวลาของผู้ใช้ (static/sky.html · static/sky_view.js) — คำนวณในเครื่องผู้ใช้ทั้งหมด
    เสิร์ฟตรงที่ /sky (เดิม redirect ไป /static/sky.html) — Google เก็บ URL สั้นเป็นหน้าหลักได้"""
    return FileResponse("static/sky.html")


@router.get("/equations")
async def equations_page(lang: str = "th"):
    """สองสมการหลักเป็น HTML ล้วน — ให้ Google ค้น "Choice(t) >= 1" หรือ "Risk = Drift × Exposure" แล้วเจอเว็บเรา
    ?lang=en = ฉบับอังกฤษ (core/page_lang.py)"""
    if wants_english(lang):
        return HTMLResponse(english("equations"))
    return FileResponse("static/equations.html")


@router.get("/saturn")
async def black_saturn_page():
    """Black Saturn — ผู้ใช้อยู่ตรงกลาง วงแหวนเครื่องยนต์สว่างตามขั้นที่ระบบทำจริง ยุบเมื่อทางเลือกหมด"""
    return FileResponse("static/black_saturn.html")


@router.get("/universe")
async def universe_page():
    """หน้า The Universe (ลูกโลก ภัยพิบัติจริง ดาวจริง) ที่ URL สั้น — ลิงก์เดิม /static/king_diadem_universe.html ยังใช้ได้"""
    return FileResponse("static/king_diadem_universe.html")


@router.get("/power")
async def power_page():
    """ตรวจสัญญาก่อนเซ็น (static/power.html · static/power.js) ชื่อเดิม "อำนาจไหลไปหาใคร": วางสัญญาหรือคำขอสิทธิ์
    แล้วชี้ทีละข้อ — กฎทั้งหมดอยู่ที่ core/regent/"""
    return FileResponse("static/power.html")


@router.get("/lock")
async def lock_page():
    """สำหรับธุรกิจ (static/lock.html · static/lock.js): ลองให้อำนาจ AI ทีละอย่าง · ร้านสมมติกับตัวล็อกจริง
    · บัญชีอำนาจของเว็บเอง — เดิมอยู่ท้ายหน้า /power"""
    return FileResponse("static/lock.html")


@router.get("/proof")
async def proof_page():
    """สนามสอบเปิด (static/proof.html): ผลสอบจริงของด่านตรวจเรื่องอันตราย โหลดจาก /static/blind_score.json
    พร้อม 7 เคสจริงที่ AI ทั่วไปเคยตอบผิด (tests/test_real_ai_failures.py) และสิ่งที่ยังพิสูจน์ไม่ได้"""
    return FileResponse("static/proof.html")
