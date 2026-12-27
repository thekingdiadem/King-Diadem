"""
core/guides_world.py — คู่มือที่เป็น HTML ล้วน และข้อมูลโลกสาธารณะ (ไม่ต้องรู้จักบัญชี โควตา หรือ AI)

/survival · /ideas · /pregnancy · /api/survival · /api/hazards · /api/quakes · /api/choice-lab
แยกออกจาก app.py ให้ไฟล์หลักเล็กลง · app.py include router นี้ ณ ตำแหน่งเดิม — URL และเนื้อหาเหมือนเดิมทุกอย่าง
"""
from fastapi import APIRouter
from starlette.concurrency import run_in_threadpool

router = APIRouter()

# ── คู่มือเอาชีวิตรอดฉบับเต็ม (core/survival_guide.py) — HTML จากเซิร์ฟเวอร์ ไม่มีสคริปต์ เปิดได้แม้เน็ตช้า
_SURVIVAL_HTML: dict = {}


@router.get("/survival")
async def survival_page(lang: str = "th"):
    from fastapi.responses import HTMLResponse
    from core.survival_page import render
    lang = "en" if lang == "en" else "th"
    if lang not in _SURVIVAL_HTML:
        _SURVIVAL_HTML[lang] = render(lang)
    return HTMLResponse(_SURVIVAL_HTML[lang], headers={"Cache-Control": "public, max-age=3600"})


_IDEAS_HTML: dict = {}


@router.get("/ideas")
async def ideas_page(lang: str = "th"):
    """หลักคิดของเจ้าของโปรเจกต์ที่อ่านแยกได้ (core/ideas_page.py) — เนื้อหาอ่านจาก KERNEL/ กับ PROMPTS/"""
    from fastapi.responses import HTMLResponse
    from core.ideas_page import render
    lang = "en" if lang == "en" else "th"
    if lang not in _IDEAS_HTML:
        _IDEAS_HTML[lang] = render(lang)
    return HTMLResponse(_IDEAS_HTML[lang], headers={"Cache-Control": "public, max-age=3600"})


_PREGNANCY_HTML: dict = {}


@router.get("/pregnancy")
async def pregnancy_page():
    """คู่มือคุณแม่ตั้งครรภ์ (core/pregnancy_page.py) — HTML ล้วน ไม่มีสคริปต์ เปิดได้แม้เน็ตช้า"""
    from fastapi.responses import HTMLResponse
    from core.pregnancy_page import render
    if "th" not in _PREGNANCY_HTML:
        _PREGNANCY_HTML["th"] = render()
    return HTMLResponse(_PREGNANCY_HTML["th"], headers={"Cache-Control": "public, max-age=3600"})


@router.get("/api/survival")
async def survival_api(lang: str = "th"):
    from core.survival_guide import public
    return public("en" if lang == "en" else "th")


# ── แผ่นดินไหวล่าสุด (USGS) — สาธารณะ แคช 5 นาที ใช้กับลูกโลก/การ์ดในแชทได้
@router.get("/api/hazards")
async def hazards_recent():
    """พายุ น้ำท่วม ภูเขาไฟ ภัยแล้ง ไฟป่า ทั่วโลก (GDACS) — สาธารณะ แคช 10 นาที"""
    from core import hazards
    return await run_in_threadpool(hazards.recent)


@router.get("/api/quakes")
async def quakes_recent(scope: str = ""):
    """scope=map → จุดบนลูกโลก 7 วัน (ใกล้ไทย M3.5+ · ทั่วโลก M5.5+) · ค่าเริ่ม = สรุป 24 ชม. แบบที่แชทใช้"""
    from core import quakes
    if scope == "map":
        return await run_in_threadpool(quakes.map_points)
    return await run_in_threadpool(quakes.recent)


@router.get("/api/choice-lab")
async def choice_lab_api(on: str = ""):
    """ลองกดทางออกแล้วดู R = (D × E × T) / C ขยับ (หน้า Universe) — คำนวณด้วยสมการจริง ไม่ใช้ AI ไม่เก็บข้อมูล"""
    from AI.freedom_signal import choice_lab
    return choice_lab([x for x in on.split(",")[:8] if x])


# ── รูปแบบการระบาด (ENGINE/outbreak_pattern.py) — ใส่ตัวเลขแล้วเห็นว่าอีกกี่วันโรงพยาบาลจะเต็ม และต้องทำอะไรในระยะนั้น
# คำนวณล้วน ไม่ใช้ AI ไม่เก็บอะไร · ค่าที่ผิดรูปหรือเกินขอบเขตได้ ok=false บอกว่าขาดอะไร (ไม่เดาแทน)
@router.get("/api/outbreak")
async def outbreak(cases: str = "", doubling: str = "", capacity: str = "", severe: str = "", days: int = 30):
    from ENGINE.outbreak_pattern import assess, project
    out = assess(cases, doubling, capacity, severe)
    if out.get("ok"):
        out["curve"] = project(cases, doubling, days)
    return out
