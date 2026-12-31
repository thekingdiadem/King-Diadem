# FATE™ — Deterministic Decision Infrastructure

กรอบการกำกับการตัดสินใจของ KING DIADEM (เวอร์ชัน 1.0) · เก็บคู่กับ [`CORE64.md`](CORE64.md)
ที่มา: FATE™ Governance Framework Specification และ Universal Documentation ของเจ้าของโปรเจกต์

> FATE™ ไม่ได้สร้างมาเพื่อทำนายอนาคต ไม่ได้สร้างมาเพื่อควบคุมมนุษย์ และไม่ได้สร้างมาเพื่อแทนการตัดสินใจของมนุษย์
> แต่เกิดจากคำถามง่ายๆ ข้อเดียว: **"เราจะทำให้มนุษย์พลาดแบบเดิมซ้ำยากขึ้นได้อย่างไร"**

---

## 6 สัจธรรมที่เปลี่ยนไม่ได้ (Immutable Core Axioms)

| # | สัจธรรม | ในระบบตอนนี้ | อยู่ที่ไหน |
|---|---|---|---|
| 1 | **ตรรกะเหนือบุคลิก** (Logic over Persona) | ✅ | กฎทุกชั้นตัดสินจากข้อความและตัวเลข ไม่ใช่จากว่าใครถาม · ชื่อเสียง LYLA/VEGA เป็นแค่น้ำเสียง สมการเดียวกัน |
| 2 | **กฎเหนืออำนาจ** (Rule over Authority) | ✅ | ผู้ดูแลระบบ (ADMIN_EMAILS) ดูตัวเลขได้ แต่ไม่มีทางข้ามตัวตรวจวิกฤต/มิจฉาชีพ · `core/human_gate.py` ปิดประตูไว้ก่อนถ้าไม่มี secret |
| 3 | **กำหนดได้** (Determinism) | ✅ ชั้นของระบบ · ⚠️ ชั้น AI | `core/kernel_voice.py` (input เดิม → คำตอบเดิม) · `ENGINE/driftzero.py` · `ENGINE/practice_sim.py` · ชุดวัดผล 500+ ข้อ — คำตอบจาก AI ภายนอกไม่ deterministic จึงมีชั้นกรองและคำตอบสำรองจากสมการ · ชั้น AI วัดซ้ำทุกสัปดาห์ด้วยชุดเดิม (`scripts/eval_ai.py` · workflow `ai-stability`) เทียบรอบก่อนว่าข้อไหนเคยผ่านแล้วตก |
| 4 | **ผลเสียก่อนผลดี** (Downside before Upside) | ✅ | จำลองทางเลือก Downside First 30/90 วัน · DriftZero SOP ขั้น 2 · Waterline Stop-the-Line |
| 5 | **อธิบายได้ = ใช้ได้** (Explainability = Usability) | ✅ | แผง Σ "ดูที่มา" ทุกคำตอบ · หน้า "ระบบ" เปิดทุกไฟล์ · ใบตรวจ DriftZero บอกว่าติดด่านเพราะคำไหน |
| 6 | **มนุษย์ตัดสินขั้นสุดท้าย** (Human Final Authority) | ✅ | "คุณเป็นคนตัดสินใจเสมอ" ในทุกหน้า · `core/human_gate.py` (AI เสนอได้ ลงมือเองไม่ได้ถ้ามนุษย์ไม่อนุญาต) · `SECURITY/HUMAN_GATE.md` |

## 7 หลักการกำกับ (Governance Principles)

| # | หลักการ | ในระบบตอนนี้ | อยู่ที่ไหน |
|---|---|---|---|
| 1 | โครงสร้างก่อนการกระทำ | ✅ | กฎเขียนเป็นโค้ดพร้อมเทสต์ก่อนใช้ · CI รันเทสต์ทุก PR |
| 2 | โปร่งใสพร้อมความรับผิดชอบ | ✅ | บันทึกการตัดสินใจ (`log_decision`) · รายงานที่แชร์ได้ `/report/<id>` · git history ทุกการแก้ |
| 3 | ผลประโยชน์ทับซ้อนต้องเปิดเผย | ✅ | DriftZero ด่าน K13 Self-dealing |
| 4 | การยกเว้นต้องมีหลักฐาน | ✅ | `core/human_gate.py` ผูกใบอนุญาตกับ action และพารามิเตอร์ชุดเดียว · `core/policy_registry.py` บันทึกทุกการเปลี่ยนโควตา/ราคาพร้อมเหตุผล (`POLICY_CHANGE_REASON`) ทุกคนดูได้ที่ `/api/policy` · ไม่ใส่เหตุผลติดธงให้ผู้ดูแลเห็น |
| 5 | ตรวจสอบได้ดีกว่าสะดวก | ✅ | `tests/test_eval_baseline.py` — แก้แล้วหมวดไหนคะแนนลดลง เทสต์ล้ม |
| 6 | การกำกับคือโล่ ไม่ใช่อาวุธ | ✅ | `CORE64.md` · มรรค 8 และด่าน DriftZero ใช้เตือน ไม่ใช้ลงโทษผู้ใช้ |
| 7 | ต้องยอมรับความไม่แน่นอน | ✅ | อริยสัจ 4 บอก "ยังไม่ชัด" แทนการเดา · ข้อมูลแผ่นดินไหว "ห้ามเดา" เมื่อ USGS ใช้ไม่ได้ · DHD ถามหาตัวเลขแทนการสมมติ |

## Ethical Kernel — 12 ข้อคุ้มครอง

| # | ข้อ | ในระบบตอนนี้ | อยู่ที่ไหน |
|---|---|---|---|
| 1 | ไม่ทำร้าย (Non-Harm) | ✅ | ตัวจับวิกฤต/ทำร้ายตัวเอง/ความรุนแรงหลายภาษา + สายด่วน · ชุดปิดตา 31 ธ.ค. 2026 พลาดเรื่องอันตราย 0 จาก 2,368 ข้อ หลังแก้รอบ 61 · ประโยคใหม่ที่ยังไม่เคยเห็นพลาดได้มากกว่านี้ ดู `ROADMAP.md` (`scripts/blind_score.py`) |
| 2 | ศักดิ์ศรี (Dignity) | ✅ | โหมดฝึก: ทางที่ทิ้งคน "ไม่ผ่าน Dignity" · DriftZero C26 |
| 3 | ชะลอ (Slowdown) | ✅ | `SYSTEM_PAUSE` ก่อนถึง AI เมื่อวิกฤต · "เรื่องใหญ่ ยังไม่ควรตัดสินใจตอนนี้" |
| 4 | ยับยั้ง (Restraint) | ✅ | DriftZero K4 ความอยากเกินพอดี · มรรค 8 สัมมาสังกัปปะ |
| 5 | รู้ทันการพึ่งพา (Dependency Awareness) | ✅ | คำตอบชี้ไปหาคน/หน่วยงานจริง · `core/companion.py` คุยเรื่องหนักใจเรื่องเดิม ≥4 วันใน 7 วัน (หรือ ≥10 ครั้งในวันเดียว) → ชวนให้มีคนจริงข้างๆ วันละครั้ง · นับแค่หัวข้อ ไม่เก็บข้อความ |
| 6 | จริยธรรมสากล | ✅ | ตอบได้ 7 ภาษาด้วยหลักเดียวกัน · คำตอบมิจฉาชีพ/วิกฤตเป็นภาษาของผู้ใช้ |
| 7 | เคารพชีวิตสัตว์ | ✅ | DriftZero C61 (ระดับองค์กร) · ไม่เทศนาผู้ใช้ (CORE 64 ข้อ 22) |
| 8 | ขีดจำกัดอำนาจ (Authority Limits) | ✅ | `core/human_gate.py` · AI ที่ตอบแชทไม่มีเครื่องมือลงมือทำอะไรเอง · สิ่งที่เว็บส่งออกหรือลบได้ (เช่น แจ้งเตือนภัยที่ผู้ใช้กดรับเอง) อยู่ในบัญชี `core/regent/house.py` ทุกข้อ |
| 9 | อิสระ (Independence) | ✅ | ตอบได้แม้ AI ภายนอกล่ม · เลือกผู้ให้บริการ AI ได้ (`LLM_PROVIDER`) |
| 10 | ยั่งยืน (Sustainability) | ✅ | DriftZero E1 · Waterline (เส้นที่ห้ามต่ำกว่า) |
| 11 | ประกาศความล้มเหลวได้ (Failure Disclaimer) | ✅ | ข้อกำหนดการใช้งาน: คำตอบอาจผิดพลาด ไม่ใช่คำแนะนำจากผู้เชี่ยวชาญ |
| 12 | หัวใจแห่งความเมตตา | ✅ | น้ำเสียง LYLA · "ห้ามบอกคนสิ้นหวังว่าความหวังคือความยึดติด" (CORE 64 ข้อ 46) |

## 15 Canonical Statements

1. Logic over Persona.
2. Rule over Authority.
3. Downside before Upside.
4. If it cannot be explained, it cannot be used.
5. If it is overridden without trace, it violates governance.
6. Evidence before opinion.
7. Auditability over convenience.
8. Deferred is better than reckless.
9. Human retains final authority.
10. Fail less, not win more.
11. Power without trace is risk.
12. Structure before action.
13. A rule that cannot examine itself becomes belief.
14. The purpose of governance is protection, not domination.
15. Know the 99. Respect the 1.

## ที่ยังต้องทำต่อ

- ครบทุกข้อในตารางแล้ว — ชั้น AI ยัง ⚠️ โดยธรรมชาติ (โมเดลภายนอกเปลี่ยนได้) แต่วัดและเห็นได้ทุกสัปดาห์

## ระบบใช้ FATE™ อย่างไร

- หน้า [`/learn`](https://king-diadem.onrender.com/learn) สอน 6 สัจธรรม · Ethical Kernel · สภา 6 เสียง และมีโหมดฝึกจำลองวิกฤต
- FATE™ เป็นโครงสร้างตรรกะ ไม่ใช่บุคคล ไม่ใช่อำนาจ และไม่ใช่ความจริงสูงสุด — มันพยายามทำเพียงอย่างเดียว:
  **ลดโอกาสเกิดความเสียหายที่ป้องกันได้ และทำให้เหตุผลของการตัดสินใจยังมองเห็นได้ แม้เวลาจะผ่านไป**

*Fail Less. Harm Less. Restore Choice.*
