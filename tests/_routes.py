"""รายการเส้นทางทั้งหมดของแอป รวมที่อยู่ใน router ย่อย (app.include_router)

FastAPI รุ่นที่ใช้ (0.143) ไม่กางเส้นทางของ include_router ลง app.routes แต่เก็บเป็นก้อน _IncludedRouter
เทสต์ที่วนดู app.routes ตรงๆ จะมองไม่เห็นเส้นทางที่แยกไปอยู่ core/site_pages.py ฯลฯ — ใช้ all_routes() แทน
"""


def all_routes(app):
    out = []
    for r in app.routes:
        inner = getattr(r, "original_router", None)
        if inner is not None:
            out.extend(all_routes(inner))
        else:
            out.append(r)
    return out
