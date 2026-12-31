# KING DIADEM — System Architecture

สร้างโดย นิธิกร บุญสร้าง | FATE™ v1.0 | Deterministic Logic Kernel

---

> แผนผังแบบโต้ตอบได้ (ทุกไฟล์ + การเชื่อมต่อจริง) อยู่ที่หน้าเว็บ **`/architecture`** (`static/architecture.html`)
> ข้อมูลไฟล์และเส้นเชื่อมสร้างจาก repo ด้วย `scripts/build_system_map.py` → `static/system_map.json`

**รูปแบบ:** layered monolith — FastAPI ตัวเดียว (`app.py`, gunicorn 1 worker บน Render แผนฟรี · ฐานข้อมูลเป็น SQLite ในเครื่อง หรือ Turso บนคลาวด์เมื่อตั้ง `TURSO_URL`)
ตรรกะของระบบประกบ AI ไว้ทั้งก่อนและหลัง (kernel sandwich) · AI เป็นทางเลือก — ไม่มี AI ก็ตอบจากสมการได้

```
Human Input — static/index.html (แอปหน้าเดียว)
    │  POST /run
    ▼
ประตูหน้า — app.py · DATABASE/db.py
(ความยาว · rate limit · โควตาฟรี 20/วัน → เครดิต → Premium)
    │
    ▼
อ่านสัญญาณ — ENGINE/human_engine.py · AI/intent_engine.py · ENGINE/risk_engine.py
             core/kernel_voice.py (assess) · core/thai_signals.py · core/lang_signals.py
    │
    ▼
ใส่บริบท — core/king_diadem_core.py · core/system_orchestrator.py · core/engine_bridge.py
           (ปฏิจจสมุปบาท · Cosmic Latte · Living Water · นิทาน · ทางออก · ตัวเลขหนี้/เวลา/ทรัพยากร
            · กำไร/margin ของร้าน — DOMAINS/business_engine.py)
    │
    ▼
ตรวจความเชื่อ — AI_KERNEL/belief_core.py (ไม่ผ่าน → SYSTEM_PAUSE)
    │
    ▼
เครื่องยนต์ตัดสินใจ — ENGINE/decision_engine.py → ENGINE/pattern_engine.py → core/emptiness_guard.py
                      → ENGINE/engine_router.py (ปฏิจจสมุปบาท → ความเสี่ยง → สภา 6 เสียง → จำลอง → กลยุทธ์ → ทางรอด)
    │
    ▼
เสียง — core/llm_gemini.py (Gemini) ── ล้ม/ไม่มี key/เรื่องวิกฤต ──► core/kernel_voice.py (คำตอบจากสมการ)
    │
    ▼
ประตูหลัง — core/kernel_voice.py (ensure_safety_line: เติมเบอร์ช่วยเหลือถ้า AI ลืม)
            · core/middle_path.py (เติมด้านที่ขาด ไม่เชียร์/ไม่ห้ามเกิน)
            · core/human_protocol.py (HUMAN PROTOCOL: เรื่องที่ขอให้ช่วยตัดสินใจ ต้องเหลือทางเลือก ≥ 2 · ไม่สรุปแทนผู้ใช้
              · ไม่แตะเรื่องวิกฤต/ด่วน เพราะขั้นตอนปลอดภัยมาก่อน)
            · ทางเลือก ≤ 3 (มาตรา 11) · core/cosmic_latte_canon.py · AI_KERNEL/belief_core.py (enforce)
    │
    ▼
บันทึก — AI/civilization_engine.py (ไม่มีข้อความ) · AI/freedom_signal.py · report_engine.py (/report/<id>) · DATABASE/db.py
    │
    ▼
Human Action (มนุษย์ตัดสินใจขั้นสุดท้ายเสมอ)
```

ตัววัดโหลด `SECURITY/survival_mode.py` (ASGI middleware รอบ /run /simulate /analyze-image) — วัดอย่างเดียว ไม่บล็อกใคร · ดูได้ที่ `/health` → `load`

---

## Governance Layers

```
Layer 0   Reality Base      — ความจริงที่เปลี่ยนไม่ได้
Layer 1   Humility Gate     — ปิดอัตตาก่อนตัดสินใจ
Layer 2   Clean Governance  — อธิบายได้ใน 2 นาที
Layer 3   Survival Triad    — ชัดเจน · วิธีการ · ชุมชน
Layer E0  DriftZero         — วัด drift รายวัน ไม่ใช่แค่กำไร
Layer E2  Waterline         — Choice(t) ≥ 1 → collapse = False
Layer E3  Stabilize First   — นิ่งก่อนค่อยพัฒนา
```

---

## Tech Stack

```
Backend    FastAPI · Python · Gunicorn
AI         Gemini (ค่าเริ่มต้น gemini-3.5-flash-lite · เปลี่ยนได้ด้วย GEMINI_MODEL · สำรองหลายรุ่น · key rotation)
           + ผู้ให้บริการรายที่ 2 แบบ OpenAI-compatible (core/llm_openai_compat.py) · ไม่มี AI = ตอบจากสมการ
Database   SQLite (DATABASE/db.py) · Turso ผ่าน HTTPS เมื่อตั้ง TURSO_URL (DATABASE/turso.py)
           แผนฟรีของ Render ไม่มีดิสก์ถาวร ไฟล์ในเครื่องเริ่มใหม่ทุกครั้งที่ deploy หรือรีสตาร์ต · บันทึก audit จึงเก็บในฐานข้อมูล (core/audit_log.py)
Auth       Google OAuth · Authlib · Session Cookie
Payment    Stripe
Frontend   Vanilla JS · Canvas API · PWA · CSP ไม่มี 'unsafe-inline' (core/http_guard.py)
SEO        robots.txt · sitemap.xml (core/site_pages.py) · หน้าแรก 57 ภาษาและภาษาถิ่น + hreflang (core/seo_langs.py)
           · canonical / Open Graph / JSON-LD ทุกหน้าสาธารณะ (tests/test_seo_every_page.py)
           · /architecture กับ /equations มีฉบับอังกฤษ (core/page_lang.py) · /ideas มีไทย อังกฤษ ญี่ปุ่น จีน
Deploy     Render.com (free tier)
```

---

## Core Law

```python
if Choice(t) >= 1:
    collapse = False

# ระบบใดที่ทำให้ทางเลือกของมนุษย์ = 0
# ระบบนั้นล้มเหลว
```

**Fail Less · Harm Less · Restore Choice**
