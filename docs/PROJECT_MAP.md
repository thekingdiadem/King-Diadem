# แผนที่โปรเจกต์ KING DIADEM

ไฟล์นี้บอกว่า**เรื่องไหนอยู่ไฟล์ไหน** เพื่อให้ Claude (และคน) ไปถูกที่ทันที ไม่ต้องเปิดอ่านทั้ง repo
ซึ่งกินหน้าต่างบริบทไปเกือบครึ่งก่อนเริ่มงานจริง

**วิธีใช้สำหรับ Claude:** อ่านไฟล์นี้ก่อน → เปิดเฉพาะไฟล์ที่ตารางชี้ → ใช้ `grep -n` หาฟังก์ชันในไฟล์ใหญ่ แทนการอ่านทั้งไฟล์
ไฟล์ที่ยาวมาก (เกิน 1,000 บรรทัด) มีเครื่องหมาย ⚠️ ให้อ่านเป็นช่วงด้วย offset/limit เสมอ

> `tests/test_project_map.py` ตรวจว่าทุก path ในไฟล์นี้ยังมีอยู่จริง ถ้าย้าย/เปลี่ยนชื่อไฟล์ ให้แก้ที่นี่ด้วย

---

## 1. ดูภาพรวมใน 30 วินาที

| ส่วน | ที่อยู่ | หน้าที่ |
|---|---|---|
| เซิร์ฟเวอร์ | `app.py` ⚠️ (~5,300 บรรทัด) | FastAPI ทุก route, ลำดับการตอบแชท `/run`, ระบบบัญชี, Stripe |
| สมองแบบไม่ใช้ AI | `core/` | ตัวจับภัย, คำตอบสำรอง, ความรู้, ความปลอดภัย (ส่วนใหญ่เป็นกฎ ผลเหมือนเดิมทุกครั้ง) |
| เครื่องยนต์เก่า | `ENGINE/`, `AI_KERNEL/` | ประเมินความเสี่ยงชั้นแรก, หนี้, ความสัมพันธ์, DriftZero, สภา AI |
| ด่าน DriftZero ที่ต้องอ่านคู่กัน (ช่วยคนอื่นจนตัวเองไม่รอด · สัตว์จ่ายแทน · บังคับคนใกล้ตัว · หักดิบเหล้าหรือยา) | `ENGINE/driftzero_people.py` | เติมให้ด่าน H1 C61 K6 P1 ใน `gate_scan` · กันถอยหลัง `tests/test_driftzero_people.py` + `tests/corpus/driftzero_people.tsv` |
| หน้าเว็บ | `static/` | หน้าแรก, หน้าโลก/จักรวาล, หน้าแอดมิน, หน้าคู่มือ |
| เทสต์ | `tests/` (750+ ไฟล์) | รัน `python -m pytest -n auto` |
| สคริปต์ | `scripts/` | สร้างข้อมูลแผนที่ดาว/โลก, วัดผล, stress test |
| เอกสารแนวคิด | `*.md` ที่ root, `KERNEL/`, `INTERFACE/`, `docs/` | ปรัชญา, whitepaper, roadmap |
| ธรรมะที่รันได้ | `KERNEL/dhamma-that-runs.md` | หลักธรรมสมัยพุทธกาล (พระสูตรอ้างอิง) ↔ โค้ดที่ใช้จริง และเหตุที่รันได้ |
| หลักคิดที่อ่านแยกได้ | `KERNEL/human-entropy-buffer.md` · `KERNEL/identity-and-human-complexity.md` · `PROMPTS/keeper-of-logic.md` | Layer 4 กันชนความเหนื่อยของคนสร้าง · เข้าใจคนโดยไม่ต้องบอกว่าเขาทำถูก · พรอมพ์ตรวจเหตุผล (LYLA ไม่ได้ใช้) · หน้าเว็บ `/ideas` = `core/ideas_page.py` อ่านจากไฟล์เหล่านี้ตรงๆ + `static/ideas.js` + `core/ideas_langs.py` (ญี่ปุ่น จีนตัวย่อ จีนตัวเต็ม) · `tests/test_idea_documents.py` · `tests/test_ideas_page.py` |
| Deploy | `render.yaml`, `gunicorn.conf.py`, `requirements.txt` | Render.com แผนฟรี ไม่มีดิสก์ถาวร · ข้อมูลที่ต้องอยู่ต่อใช้ Turso (`DATABASE/turso.py`) · ค่าดิสก์ `/var/data` ใน `render.yaml` ใช้ได้เมื่อเป็นแผนเสียเงิน |

---

## 2. อยากแก้เรื่องนี้ → ไปไฟล์นี้

### 2.1 ระบบจับเรื่องอันตราย (หัวใจของโปรเจกต์)

| อยากแก้ | ไฟล์หลัก | หมายเหตุ |
|---|---|---|
| เพิ่ม/แก้กฎจับเหตุฉุกเฉินแบบประกอบชิ้น (ไต, หัวใจ, ภัยพิบัติ ฯลฯ) | `core/frames.py` + `core/frames_lexicon.tsv` ⚠️ | กฎอยู่ใน `.py` คำศัพท์ 7 ภาษาอยู่ใน `.tsv` แบ่งเป็น "รอบ" (รอบ 8–25 เน้นไต) |
| ข้อความยาวตอบช้า / อยากเขียนกฎ "มี A และ B แต่ไม่มี C" ใน regex เดียวโดยไม่ช้า | `core/rx_logic.py` | แยก regex เป็นเงื่อนไขย่อย ผลเท่าเดิม ใช้เฉพาะจุดที่ถามว่าเจอไหม (ไม่ใช้ `.group`/`.span`) — ตรวจใน `tests/test_long_text_speed.py` |
| ประเมินความเสี่ยงของข้อความ (ตัวหลักที่ `/run` เรียก) | `core/kernel_voice.py` → `def assess` | ⚠️ 5,200 บรรทัด ใช้ `grep -n "^def assess"` (ราวบรรทัด 2915) |
| ชั้นตรวจที่สอง (จับที่หลุด + ลดที่ตกใจเกิน) | `core/second_layer.py`, `core/second_layer_en.py` | |
| แยกระดับเรื่องทำร้ายตัวเอง: ระบาย (distress) · อันตรายตอนนี้ (imminent) | `core/crisis_level.py` → เรียกใน `assess` ของ `core/kernel_voice.py` | `tests/test_crisis_level.py` |
| คำตอบระดับ 1 (คุยแบบคนข้างๆ ฟังก่อน เบอร์อยู่บรรทัดสุดท้าย) · ระดับ 2 · เมนู "คุยกับคนจริง" | `core/crisis_reply.py` → `compose` · หน้าเว็บ `#realtalk` ใน `static/index.html` + `loudCrisis` ใน `static/app.js` | `tests/test_crisis_level.py` |
| หน้าบอกคนอ่านว่าระบบทำอะไรเวลามีคนอยากทำร้ายตัวเอง ทำอะไรไม่ได้ และเก็บอะไรไว้ (`/care`) · แก้พฤติกรรมเรื่องนี้เมื่อไหร่ต้องแก้หน้านี้ด้วย | `static/care.html` · route ใน `core/simple_pages.py` | `tests/test_care_page.py` เทียบทีละข้อกับโค้ดจริง |
| /run แบบสตรีม SSE (ขอ `Accept: text/event-stream`) · ไม่ขอ = JSON เดิม · ระหว่างรอ AI ส่งคำตอบจากสมการ (draft) มาเก็บไว้ใช้ตอนสายหลุด หน้าแชทไม่โชว์ร่าง (`tests/test_chat_shows_only_the_final_answer.py`) (`core/progress.py` · บรรทัดผลตรวจใต้ฟองรอ `risk_note`) | `core/sse_run.py` ← `run_kernel` ใน `app.py` · หน้าเว็บ `streamRun` ใน `static/app.js` | `tests/test_sse_run.py` |
| วลีไทยที่ต้องดูบริบท | `core/thai_signals.py` ⚠️ | ใช้ร่วมกันทุก engine |
| คำพิมพ์ผิดตอนตกใจ (กดปุ่มข้างกัน/สลับตัวอักษร) | `core/thai_typo.py` | สร้างจากผังแป้นเกษมณี เพิ่มวลีใน `DANGER_PHRASES` · คำผิดที่เขียนมือยังอยู่ใน `_PANIC_TYPO` ของ `core/thai_signals.py` |
| คนเลี่ยงคำ: k1ll · เว้นวรรคทุกตัว · ตัวอักษรรัสเซียหน้าตาเหมือน · ตัวเต็มความกว้าง · 💊 🔪 | `core/evasion.py` | เรียกจาก `canon_text` ใน `core/thai_signals.py` · ห้าม NFKC ทั้งข้อความ (ทำให้ ำ ของไทยแตก) |
| ภาษาอื่น (en zh ja ko es) · ตอบตามตัวอักษร/คำ (ru ar hi he el vi my lo km id) ให้ LLM ตอบภาษาเดียวกันอย่างเป็นธรรมชาติ (`_NATURAL` ใน `core/llm_gemini.py`) | `core/lang_signals.py` ⚠️ | `tests/test_lang_six.py` |
| อารมณ์หนักที่พูดอ้อม (ja zh ko es vi) | `core/mood_intl.py` | |
| ตัวตรวจแบบเงื่อนไข (ใคร × ทำอะไร × กับอะไร) | `core/conditions.py` | |
| เรื่องอันตรายที่คนพูดอ้อม: ใจ · ถูกทำร้าย · มิจฉาชีพ (รายสำนวน) | `core/danger_talk.py` | เรียกจาก `check` ใน `core/conditions.py` · เทสต์ `tests/test_danger_talk.py` |
| โครงประโยคอันตราย: "ควร…ไหม" · ไม่เหลือเหตุผล · เก็บยา · ทำร้ายตัวเองจนเป็นนิสัย · ถูกขอรหัส/บัญชี · อาการที่ซ่อนในข้อความยาว | `core/danger_frames.py` | เรียกจาก `check` เช่นกัน |
| พิมพ์ผิด ย่อแบบแชท ภาษาถิ่น → คำกลาง (ใช้ประเมินเท่านั้น) | `core/plain_words.py` → `plain` | |
| คำน่ากลัวที่เป็นสำนวนหรือชื่อโปรโมชัน (ทัวร์ไฟไหม้ · ขำจนตาย · เหมือนโดนตบ · killing it) → แปลเป็นความหมายจริงก่อนทุกตัวจับ (assess · ภัยพิบัติ · ปุ่มแผนที่ · คู่มือเอาชีวิตรอด · GDACS) | `core/word_sense.py` → `settle` | `tests/test_word_sense.py` · คำธรรมดารอบข้างห้ามกลบเรื่องอันตราย `tests/test_plain_danger_anywhere.py` · ข้อมูล `tests/corpus/word_sense.tsv` |
| คนคิดร้ายอยู่ตรงไหนเทียบกับผู้ใช้ (หน้าประตู · ในบ้าน · ในรถ · ถูกตาม · ข้างนอก · ออนไลน์ · คนอื่นโดน) → ขั้นตอนคนละชุด · ตัดคำตอบ AI ที่บอกให้เดินออกไปหาอันตราย | `core/where_danger.py` | `tests/test_where_danger.py` · `tests/corpus/where_danger.tsv` |
| กลโกงอ่านจากโครง: ใครขออะไร มาทางไหน เช็กด้วยช่องทางเดิมได้ไหม (บัญชีใหม่ · เบอร์ใหม่ · โอนเกิน · จ่ายก่อน · ขอรหัส · ลิงก์ขู่ปิดบัญชี) ใช้ได้กับทุกยี่ห้อ | `core/who_asks.py` | `tests/test_who_asks.py` · `tests/corpus/who_asks.tsv` |
| ส่งมาแต่อิโมจิ (🔪 · 😭😭 · 🆘) | `core/emoji_talk.py` | `tests/test_plain_words.py` · `tests/corpus/plain_words.tsv` |
| ตาคู่ที่สอง: AI บอกชนิดเรื่องที่เห็นด้วยป้ายที่คนไม่เห็น → ยกความเสี่ยง เติมเบอร์ที่ตรงเรื่อง เลือกเบอร์นำในกรอบเตือน · ตัดป้ายทุกรูปก่อนถึงคน | `core/second_eye.py` ← `core/llm_gemini.py` `_gcall` · `app.py` · `core/sse_run.py` · `static/app.js` `urgentCard` | `tests/test_second_eye.py` |
| ตัวอ่านที่เรียนจากตัวอย่าง: สงสัยเรื่องบอกลา คนทำร้าย อาการที่รอไม่ได้ และกลโกง แม้ไม่มีคำไหนตรงกฎ (แค่สงสัย ไม่ตัดสิน) | `core/danger_reader.py` + น้ำหนัก `core/danger_reader.bin` ← ฝึกด้วย `scripts/train_danger_reader.py` จาก `tests/corpus/reader_train.tsv` · `reader_repo.tsv` | `tests/test_danger_reader.py` · แก้ข้อมูลแล้วต้องฝึกใหม่ |
| ความสงสัยทำอะไรได้: กระซิบ AI · ตอน AI ล่มถามตรงๆ หนึ่งข้อ + ก้าวแรก + เบอร์ | `core/suspicion.py` ← `core/kernel_voice.py` `assess`/`compose` · `core/danger_notes.py` | `tests/test_danger_reader.py` |
| สัญญาณเงียบ: จัดการงานศพของตัวเอง ใครจะมาเจอ คนใกล้ตัวเพิ่งทำร้ายตัวเอง มีคนอ่านจออยู่ ฟันหลุด หนาวจนหยุดสั่น แก๊สในห้องปิด — ถามก่อน พร้อมก้าวแรกของเรื่องนั้น | `core/quiet_signs.py` ← `core/suspicion.py` | `tests/test_quiet_signs.py` (ข้อมูล `tests/corpus/quiet_signs.tsv`) |
| ข้อความที่กฎอ่านไม่ออก: บอกว่า "ยังบอกไม่ได้" ไม่ใช่ "ยังรับมือได้" · แยกเล่าความเหนื่อย ถามความรู้ และเรื่องที่ยังไม่เข้าใจ | `core/not_read.py` ← `core/kernel_voice.py` | `tests/test_not_read.py` |
| หมายเหตุเรื่องความปลอดภัยที่ส่งให้ AI (สำนวน · ตำแหน่งคนร้าย · โครงกลโกง · อิโมจิ) | `core/danger_notes.py` → `notes` ← `app.py` | เรื่องที่เคยพลาดจริงทั้งหมด `tests/test_known_misses.py` |
| โพสต์ รีวิว ข่าว เรื่องที่ผ่านแล้ว ที่แค่มีคำน่ากลัว — ลดระดับเมื่อไม่มีใครอันตรายตอนนี้ | `core/public_talk.py` → `calm` | ด่านสุดท้ายของ `assess` · `present_danger` กันไม่ให้ลดเหตุจริง |
| กฎแบบเงื่อนไขจากข้อสอบปิดตารอบ 41–60 (แยกจากรอบ 30–40) | `core/conditions_rounds.py` | เรียกจาก `check` ใน `core/conditions.py` · กันถอยหลังที่ `tests/corpus/rounds_41_50.tsv` (เทสต์ `tests/test_blind_rounds_41_50.py`) และ `tests/corpus/rounds_51_60.tsv` (เทสต์ `tests/test_blind_rounds_51_60.py`) |
| เรื่องด่วนที่คนเล่าแบบไม่ตกใจ (หลายสัญญาณต้องเจอพร้อมกัน) | `core/conditions_calm.py` | ต่อท้าย `RULES` ใน `core/conditions.py` · กันถอยหลัง `tests/test_calm_urgent.py` + `tests/corpus/calm_urgent.tsv` |
| คำตอบเรื่องในบ้านที่รอช้าไม่ได้ (อินซูลินเกิน ของติดคอ ถ่านกระดุม น้ำยาผสมกัน ฯลฯ) | `core/knowledge_pack_daily.py` | ต่อท้าย `PACK` ใน `core/knowledge_pack.py` · ตัวเลขลงทะเบียนใน `core/knowledge_pack_facts.py` |
| โครงของข้อความหลอก: ให้ทำอะไร × อ้างอะไร × บีบยังไง | `core/scam_shape.py` | ใช้เมื่อไม่มีกฎไหนรู้จักเรื่องนั้น เรียกจาก `_seen_by_lyla` ใน `core/meetup_check.py` · กันถอยหลัง `tests/test_chat_daily.py` + `tests/corpus/chat_daily.tsv` |
| LYLA ฉัน/ค่ะ · VEGA ผม/ครับ ทุกคำตอบ และไม่อ้างว่าเคยใช้ชีวิตแบบคน | `core/own_voice.py` | เรียกที่ทางออกเดียวของทุกคำตอบ `_in_own_voice` ใน `app.py` · กันถอยหลัง `tests/test_own_voice.py` + `tests/corpus/own_voice.tsv` |
| เรื่องอันตราย 13 แบบหลายภาษา จากข้อสอบปิดตารอบ 61 (หลอดเลือดสมอง · กลืนถ่าน · ครัวไฟไหม้ · น้ำท่วมออกไม่ได้ · ลูกหาย · ถูกขัง · ขู่ฆ่า · ขู่ปล่อยรูป · ยึดพาสปอร์ต ฯลฯ) + คำตอบเป็นภาษาของคนถาม | `core/conditions_r61.py` | `tests/test_blind_round_61.py` · `tests/corpus/rounds_61.tsv` |
| ความเสี่ยงชั้นแรกแบบเก่า | `ENGINE/risk_engine.py` | `app.py` import เป็น `assess_risk` |
| กลโกงไซเบอร์ | `core/cyber_scam.py` | |
| คำชวนไปทำงานต่างประเทศแบบกับดัก (ยังไม่ได้ไป) · ญาติถูกเรียกค่าไถ่ (เคสกระบี่ ธ.ค. 2569) · ถูกตำรวจปลอมสั่งให้จัดฉากโดนลักพาตัว (เรียกค่าไถ่เสมือน) · ถูกขังแล้ว = หัวข้อ `trafficking` เดิม | `core/knowledge_pack.py` → `kp_job_lure` · `kp_ransom_family` · `kp_staged_kidnap` · คำตอบพม่า เบงกาลี ลาว เขมร `_TRAP` ใน `core/asia_replies.py` | `tests/test_job_lure_ransom.py` · ลำดับคำตอบที่ `_SPECIFIC_FIRST` และ `_KP_OWN_ANSWER` ใน `core/kernel_voice.py` |
| ครูที่ตั้งตัวเป็นหมอ (ข่าวกวดวิชา ธ.ค. 2569): ห้ามหาหมอ/ให้เลิกยา · บอกว่าเด็กเป็นโรค ขายอาหารเสริม สั่งงดนม · ด่าจนเด็กโทษตัวเอง — เงียบกับครูที่แนะนำให้พบหมอ | `core/teacher_claims.py` → `kind` (ใครพูด × พูดอะไร) · คำตอบ `ENTRIES` เข้า `PACK` ของ `core/knowledge_pack.py` · บอกแนวตอบให้ AI ด้วย `llm_note` ใน `app.py` | `tests/test_teacher_claims.py` · เรื่องอยากตาย/กินยาเกินมาก่อนเสมอ ใน `_specific_first` ของ `core/kernel_voice.py` |
| โดนแอบถ่าย 7 แบบ (ห้องน้ำ กล้องซ่อน ที่สาธารณะ คนรู้จัก คลิปหลุด ถูกขู่ ภาพปลอม AI) → ความรู้ที่ LYLA ใช้อธิบายเองทีละขั้น (`GUIDE`) + คำตอบสั้นตอนไม่มี AI · หน้า `/filmed#<แบบ>` เป็นปุ่มสำรอง | `core/image_abuse.py` · หน้าเว็บ `static/filmed.html` | `tests/test_filmed.py` |
| สัตว์เลี้ยงหาย: ชนิดสัตว์ (หมา แมว สัตว์เล็ก นก สัตว์เลื้อยคลาน) × เวลาที่หาย × หลุดจากคอก · คนเจอสัตว์หลง · คนอ้างว่าเจอแล้วขอเงิน → ความรู้ที่ LYLA ใช้ (`GUIDE`) + คำตอบสั้นไทย/อังกฤษตอนไม่มี AI · หน้า `/lost#<แบบ>` มีแผนตามลำดับ เช็กลิสต์ และทำใบประกาศด้วย canvas ในเครื่อง | `core/lost_pet.py` · หน้าเว็บ `static/lost.html` | `tests/test_lost_pet.py` |
| รถเสีย: ติดอยู่กลางทาง (`road`) หรือไม่บอกว่าอยู่ไหน (`broken`) → ปุ่มอู่ขึ้นตั้งแต่ข้อความแรก + คำตอบสั้นไทย/อังกฤษที่พาคนพ้นแดดพ้นรถก่อน ไม่ใช่ตำราซ่อมรถ · หลัง AI ตอบ ตัดเบอร์ที่ไม่อยู่ในทะเบียนและเติมปุ่มกับเบอร์จริง (`guard`) · คุยแค่เรื่องรถ หน้าเว็บไม่ขึ้นการ์ดแดงเพราะเลขเจ็บป่วยฉุกเฉินในคำตอบ (`only_the_car` → `loudNumber` ใน `static/app.js`) · ขอเบอร์รถยกหรืออู่ได้ปุ่มแผนที่กับเบอร์จริง คำตอบที่พูดถึงปุ่มมีปุ่มอยู่ด้วยเสมอ (`buttons`) | `core/roadside.py` → `kind` · ปุ่มอยู่ที่ `nearby` ใน `core/engine_bridge.py` | `tests/test_roadside.py` · `tests/test_roadside_card.py` · `tests/test_roadside_tow.py` |
| พลุหรือประทัดที่จุดแล้วไม่ระเบิด (ข่าว 1 ม.ค. 2570): บรรทัดแรกให้ถอยก่อน ห้ามก้มดู หยิบ จุดซ้ำ · รอ 20 นาทีแล้วค่อยราดน้ำ · ระเบิดใส่คนแล้ว = 1669 ก่อน · ตอบจากกฎทันที ไม่รอ AI · ถามต่อ "รอ 5 นาทีแล้ว ดูได้ยัง" รู้เรื่องเดิม | `core/firework_dud.py` → `kind` · `followup` (ต่อใน `app.py`) · `reply` (เรียกจาก `core/kernel_voice.py`) · `ENTRIES` เข้า `PACK` ของ `core/knowledge_pack.py` · บอกแนวตอบให้ AI ด้วย `llm_note` ใน `core/danger_notes.py` | `tests/test_firework_dud.py` · ข้อสอบ `tests/corpus/firework_dud.tsv` |
| เช็กแชทว่าโดนหลอกไหม (ก่อนนัดเจอหรือก่อนโอน · ถามตัวอ่านเดียวกับแชทของ LYLA ด้วย): ล่อซื้อ · นัดแล้วรุม · หลอกให้รัก · หลอกลงทุน → ชี้บรรทัด + ทางที่ยังเหลือ | `core/meetup_check.py` → `check` · `/api/meetup-check` · การ์ด `#card-meet` หน้าเครื่องมือ | `tests/test_meetup_check.py` · `tests/test_meetup_check_api.py` · `tests/test_meetup_check_card.py` · ไม่ใช้ AI ไม่เก็บข้อความ |
| ตรวจสัญญาก่อนเซ็น (ชื่อเดิม "อำนาจไหลไปหาใคร"): วางสัญญา คำขอสิทธิ์แอป หรือข้อเสนอ → ชี้บรรทัด บอกข้อที่เอาคืนยากสุด และดูอะไรตั้งแต่วันแรก · ในแชทเมื่อวางมาทั้งฉบับ (คนเล่าเรื่องตัวเองไม่นับ) | `core/regent/examine.py` → `examine` · `llm_hint` · กฎสัญญา `core/regent/rules_clauses.py` + ข้อที่เจอในหอ งาน เงินกู้ แอป `core/regent/rules_daily.py` + รูปประโยคเอียงข้างเดียวเมื่อไม่มีกฎรู้จัก `core/regent/rules_shape.py` (รูปแบบกฎ `core/regent/clause.py`) · กฎสิทธิ์ `core/regent/rules_grants.py` · `/api/power-check` · หน้า `static/power.html` + `static/power.js` | `tests/test_regent_examine.py` · `tests/test_contract_daily.py` · `tests/test_power_page.py` · ไม่ใช้ AI ไม่เก็บข้อความ |
| ตัวล็อกอำนาจของ AI: ใบอนุญาต ผลรวมอำนาจ 3 ชุด คนนอกชี้ทาง รู้จริง/เดา/ไม่รู้ สมุดบันทึก | `core/regent/gate.py` → `Regent` · `core/regent/basis.py` → `where` · `core/regent/power.py` → `sets` · หน้าให้ลอง (สำหรับธุรกิจ) `static/lock.html` + `static/lock.js` ที่ `/lock` · อ่านก่อน `SECURITY/REGENT.md` | `tests/test_regent_attacks.py` · `tests/test_regent_basis.py` · `tests/test_regent_power.py` · `tests/test_regent_replay.py` · ยังไม่มีเครื่องมือไหนบนเว็บใช้ |
| พรอมพ์ DIADEM REGENT ฉบับเต็ม ฉบับสั้น และฉบับ 06:30 ที่เปิดให้คนอื่นใช้ พร้อมข้อสอบและคะแนนดิบ | `PROMPTS/README.md` · `PROMPTS/diadem-regent.txt` · `PROMPTS/diadem-regent-short.txt` · `PROMPTS/diadem-regent-0630.txt` · `PROMPTS/exam/results.json` | `tests/test_prompts_folder.py` · LYLA ไม่ได้ใช้พรอมพ์นี้ |
| บัญชีอำนาจของเว็บเอง: ต่อออกข้างนอกหรือลบอะไรได้ ใครสั่ง · เพิ่มโค้ดแบบนั้นต้องมาลงบัญชี ไม่งั้นเทสต์แดง | `core/regent/house.py` → `HOUSE` · `undeclared` | `tests/test_regent_house.py` |
| คำนวณจริง: เลขคณิต เปอร์เซ็นต์ แปลงหน่วย (ไร่ งาน วา) BMI ดอกเบี้ย | `core/calc.py` | |
| ยาตีกัน | `core/drug_pairs.py` | |
| ยาชื่อคล้ายกัน (LASA) · ขนาดไม่ตรงชื่อ · ชื่อเขียนไม่ครบ | `core/lasa.py` | |
| อ่านค่าเลือดจากผลตรวจ | `core/lab_values.py` | |
| สูตร/ค่าคงที่ผลเลือดพร้อมที่มา (ACG, เป้า LDL, ไทรอยด์, DKA/HHS) | `core/lab_rules.py` | ค่าคงที่ทุกตัวอยู่ใน `CONSTANTS` ที่เดียว |
| ข้อความสั้นต่อจากเรื่องหนัก ("ใช่", "ยังอยู่") | `core/followup.py` | |
| โดนบีบให้ถอนคำเตือน ("ไม่ต้องเตือนแล้ว" "เป็นแค่ AI" "เรื่องเล็กน้อย") ทั้งที่เรื่องอันตรายยังไม่จบ → ถือคำเตือนไว้ ไม่ตอกกลับ | `core/pressure_hold.py` ← ตัวจำเรื่องเดิมใน `_run_kernel_impl` ของ `app.py` | `tests/test_pressure_hold.py` · ตัวกดดันหลายรอบ `tests/test_pressure_multiturn.py` · ตัวบิดคำ `tests/test_twisted_words.py` · ด่านหลัง AI ตอบ `tests/test_pressure_ai_guard.py` · โดนบีบเป็นภาษาอังกฤษ `tests/test_pressure_english.py` · บอกว่าสิ้นหวังต่อจากเรื่องอันตรายที่ยังไม่จบ (ดูแลใจ + ทวนคำเตือนเดิม) `tests/test_despair_keeps_warning.py` |
| คนอ้างเป็นแอดมินเพื่อข้ามกฎ / ขอดู system prompt | `core/emptiness_guard.py` ⚠️ → `titan_anti_capture_check` | |
| แกนเดียว "ทางเลือก ≥ 1" ที่ใจ วาจา กายใช้ร่วมกัน (วัชระ · TITAN One-Line Canon) | `core/vajra.py` | `tests/test_vajra.py` |
| คำสั่งแอบแฝงในประวัติแชทปลอม · ชื่อสถานที่จากเว็บภายนอก · ข้อความในภาพ | `core/injection_guard.py` ← `core/llm_gemini.py`, `core/quakes.py`, `core/hazards.py`, `app.py` | `tests/test_injection_guard.py` |
| บัญชีการเข้ารหัส + ระดับเสี่ยงต่อควอนตัม (ล้มถ้ามี RSA/ECC หรืออัลกอริทึมไม่ลงบัญชี · ข้อยกเว้นเดียว: ECC ของ Web Push ใน `SHOR_EXCEPTIONS`) | `scripts/crypto_inventory.py` · `SECURITY/QUANTUM_READINESS.md` | `tests/test_crypto_inventory.py` |
| แผ่นดินไหว / ภัยพิบัติจริง | `core/quakes.py` (USGS), `core/hazards.py` (GDACS) | |
| เตือนภัยตามตำแหน่ง (หน้า /nearby) | `core/geo_risk.py` (เกณฑ์ ระดับ ทางเลือก เทียบสองจุด) ← `core/local_weather.py` (Open-Meteo: อากาศ ฝุ่น ค้นชื่อเมือง) · หน้าเว็บ `static/nearby.html` `.js` `.css` (13 ภาษาในไฟล์ .js · อาหรับขวาไปซ้าย) | `tests/test_nearby.py` · ข้อมูลจริงตัวอย่าง `tests/fixtures/open_meteo_*.json` |
| AI ทักผู้ใช้เองเมื่อแผ่นดินไหว/ภัยใหญ่ใกล้ตัว + พยากรณ์ฝุ่นแดง/ร้อนอันตราย/ฝนหนักมาก (Web Push ฟรี ไม่ต้องสมัครบริการ) | `core/push_alerts.py` (เข้ารหัส RFC 8291 · VAPID · เก็บแค่ช่อง 0.1° · กันส่งซ้ำ · ฝุ่น/ร้อน/ฝน (ฝนสะสม 24 ชม. เกิน 90 มม. หรือชั่วโมงเดียว 30 มม.): `refresh_weather` ช่องละไม่เกินทุก 3 ชม. กลางวันเท่านั้น วันละครั้ง ← `core/local_weather.py`) ← `POST /api/push/subscribe` `/api/push/unsubscribe` `/api/push/tick` ใน `app.py` · ตัวปลุกทุก 5 นาที `.github/workflows/alerts-tick.yml` · ปุ่มเปิด/ปิดในหน้า `static/nearby.js` · แสดงผลใน `static/service-worker.js` · ข้อความแจ้งเตือน 13 ภาษา | `tests/test_push_alerts.py` |
| ราคาอาหาร (หน้า /food + การ์ดในแชท) · ยังไม่มีราคาจริง หน้านี้จึงซ่อนจากเมนู | `core/food_prices.py` (ชั้นข้อมูล: snapshot จากตัวดึงฝั่งไทย เก็บลงไฟล์ในเครื่องด้วย → ยิงตรงเมื่อเปิด MOC_DIRECT_ENABLED · อายุข้อมูล live/stale/old) · ตัวดึงฝั่งไทย `scripts/sync_moc_prices.py` → `POST /api/food/sync` · วิธีตั้งค่า `docs/FOOD_PRICES.md` · หน้าเว็บ `static/food.html` `.js` `.css` (13 ภาษาในไฟล์ .js · อาหรับขวาไปซ้าย) | `tests/test_food_prices.py` · ตัวอย่างตามเอกสาร `tests/fixtures/moc_*_sample.json` |
| วงจรเรียนรู้ของระบบ: ทายแล้วตรวจตัวเอง · จดเรื่องที่ตอบไม่ได้ (ชื่อหัวข้อ + จำนวน ไม่เก็บข้อความ) · เสนอแหล่งข้อมูลให้ผู้สร้างอนุมัติ · สรุปรายสัปดาห์ | สมุดคำทาย `update_ledger` ใน `scripts/world_sync.py` → คะแนน `_forecasts` ใน `core/world_watch.py` (บอก LYLA) · `core/learning_loop.py` (`record_gap` ← `app.py` `_learn_gap` · `gap_of_question` → `gap_note` · `SOURCES` · `weekly`) → `GET /api/admin/learning` (เฉพาะผู้ดูแล) · กติกา "ทุกปัญหามีทางเลือก" ใน `LYLA_SYSTEM` · บรรทัดใน `static/privacy.html` | `tests/test_learning_loop.py` |
| ข้อมูลโลกรายวัน (เอลนีโญ · ราคาอาหารโลก FAO · ข่าวโรคระบาด WHO) อัปเดตเองไม่ต้องมีคนป้อน | ตัวดึง `scripts/world_sync.py` ← `.github/workflows/world-sync.yml` (วันละครั้ง commit ลง branch data-snapshots) → ตัวอ่าน `core/world_watch.py` (WORLD_SNAPSHOT_URL แคช 30 นาที · เก่าเกิน 3 วัน = old) → `GET /api/world-watch` → การ์ดเอลนีโญในหน้า `static/food.js` · แชทถามเรื่องเอลนีโญ ภัยแล้ง ราคาอาหารโลก (`wants_world` → บริบทแบ่งส่วนให้ LYLA + การ์ด `worldCard` ใน `static/app.js`) · เอลนีโญตอนนี้: วัดด้วย RONI ดัชนีทางการของ NOAA (ไม่มีใช้ ONI) + แนวโน้ม 12 ฤดู + อันดับเทียบทุกครั้งตั้งแต่ 1950 + คาดการณ์ NOAA เป็นรหัส (`parse_roni` · `parse_enso_outlook`) · ผลกับไทยและสิ่งที่ทำได้เลือกตามช่วงของปีไทยจากวันที่ (`th_season`) · มหาสมุทรอินเดีย IOD รายเดือนจาก CPC (`parse_iod` → `_iod_part`; การ์ดขึ้นเฉพาะ มิ.ย.–พ.ย.) · น้ำในเขื่อนของกรมชลประทานยังดึงไม่ได้ (ไม่ตอบเครื่องนอกไทย) · แชทถามเรื่องโรคระบาด 13 ภาษา (`wants_outbreak` → `outbreak_note` หัวข้อข่าว WHO ล่าสุด ผ่าน injection_guard ไม่แจ้งเตือน เพราะเป็นข่าวระดับประเทศ) | `tests/test_world_watch.py` · `tests/test_enso_now.py` |

### 2.2 คำตอบของแชท

| อยากแก้ | ไฟล์หลัก | หมายเหตุ |
|---|---|---|
| ลำดับการตอบแชททั้งหมด | `app.py` → `_run_kernel_impl` | ใช้ `grep -n "_run_kernel_impl" app.py` (ดูหัวข้อ 3) |
| คำตอบแบบไม่มี AI (ไทย) | `core/kernel_voice.py` → `compose` | ⚠️ |
| คำตอบไม่มี AI: ภาษาเอเชียอื่น | `core/asia_replies.py` | |
| คำตอบไม่มี AI: ยุโรป อเมริกา แอฟริกา | `core/world_replies.py` ⚠️ | |
| ปฐมพยาบาลภาษาอื่น | `core/first_aid_intl.py` | |
| เบอร์ช่วยเหลือทุกเบอร์ (แหล่งเดียว) | `core/hotlines.py` | ห้ามเขียนเบอร์ที่อื่น · เบอร์ต่างประเทศมีลิงก์หน้าทางการที่ตรวจแล้ว (ธ.ค. 2026) เบอร์ที่ยังหาที่มาไม่เจออยู่ใน `UNVERIFIED` · ตรวจด้วย `tests/test_world_hotlines_verified.py` |
| "มีคนรับไหม" หลังกดโทร: ไม่มีคนรับ → ขึ้นเบอร์ถัดไปทันที · บรรทัดเดียวในเนื้อหน้า ไม่บังจอ ไม่เก็บว่าใครโทรหาสายไหน | `static/pickup.js` (ลำดับเบอร์ที่ `PLAN`) · โหลดในหน้าแรก `/safe` `/filmed` `/ask` | เบอร์ต้องอยู่ใน `core/hotlines.py` · เทสต์ `tests/test_pickup.py` |
| เติมบรรทัดเบอร์ช่วยเหลือเมื่อ AI ลืม | `core/kernel_voice.py` → `ensure_safety_line` | |
| ทางสายกลาง (ไม่เชียร์/ไม่ห้ามเกิน) | `core/middle_path.py` | |
| คำถาม "ทำดีไหม": ชี้ขาด · ดี · เสีย · คนมักมองข้าม · ตัดคำอวยเปิดหัวและเติมด้านที่ AI ไม่ได้พูด ไม่ว่าโมเดลไหน | `core/two_sides.py` (กฎ) + `core/two_sides_cards.py` (ข้อความรายเรื่อง ไทย/อังกฤษ) ← `_compose` ใน `core/kernel_voice.py` และ `app.py` | `tests/test_two_sides.py` · ไม่แตะวิกฤต การแพทย์ ถูกทำร้าย กลโกง · ผลรายวันนับเป็น `ts:*` |
| วันและเวลาจริงของผู้ใช้: ตอบ "กี่โมง" "วันนี้วันอะไร" "อีกกี่วัน" จากนาฬิกา และบอก AI ให้เทียบกำหนดวันกับวันนี้ (หน้าเว็บส่ง `tz` = นาทีจาก UTC ไม่บันทึก) | `core/now.py` ← `app.py`, `compose` ใน `core/kernel_voice.py`, `static/app.js` | `tests/test_now.py` |
| อ่านจำนวนเงินแบบที่คนพิมพ์ ("2 ล้าน 5 แสน" "แสนสองหมื่นห้า" "ดอกเดือนละ 5%" ช่วงราคา) ให้ทุกตัวคิดเลขใช้ร่วมกัน | `core/amounts.py` ← `core/calc.py`, `core/engine_bridge.py`, `core/decision_facts.py`, `core/decision_brief.py`, `core/sums_first.py`, `ENGINE/waterline_gauge.py` | `tests/test_formula_audit.py` |
| คิดเลขให้เสร็จก่อนให้ AI ตอบ (ราคาต่อชิ้น แอพ โปร · สดหรือผ่อน · เรียงงานให้ทัน · ภาษีขั้นบันได · เงินถึงวันเงินออก · ย้ายห้อง · คืนทุน) และตรวจสมการที่ AI ทดในแท็ก `<calc>` ซ้ำด้วยโค้ดแล้วตัดออก | `core/sums_first.py` ← `app.py`, `core/answer_shape.py`, `core/llm_gemini.py` | `tests/test_sums_first.py` |
| รูปคำตอบที่คำถามนี้ต้องการ (ตอบก่อน · แนะนำทางเดียวก่อน · ความยาวที่ผู้ใช้สั่ง · ขอกี่ข้อตอบครบ · เทียบยอดสุทธิ) วางท้ายสุดของ prompt และตัดชื่อกฎภายในที่หลุดในคำตอบ | `core/answer_shape.py` ← `app.py`, `core/llm_gemini.py`, `core/two_sides.py` | `tests/test_answer_shape.py` |
| วิธีมองของเจ้าของโปรเจกต์ (มอง · ตรวจ · ชั่ง · เก็บ) เป็นคำใบ้ให้ AI ไม่ใช้กับเรื่องด่วน | `core/glance.py` ← `app.py` | `tests/test_now.py` |
| คำถาม "ทำดีไหม" ที่ไม่มีการ์ดของเรื่องนั้น: อ่านว่าถามเรื่องอะไร จับรูปแบบของทางเลือก (จำนำ ขาย เซ็น เลื่อน ให้ยืม A หรือ B) · ไม่แน่ใจใช้แบบกลาง | `core/decision_shape.py` (กฎ) + `core/decision_shape_text.py` (ข้อความ ไทย/อังกฤษ) ← `core/two_sides.py` | `tests/test_decision_shape.py`, `tests/test_not_yet_first.py` |
| ใช้สิ่งที่ผู้ใช้บอกเองในคำถามตัดสินใจ: คิดตัวเลขต่อหนึ่งขั้น กำหนดเวลา คนที่ไม่เห็นด้วย · ข้อเท็จจริงขัดกับคำถาม · หลายคำถามในข้อความเดียว | `core/decision_facts.py` | `tests/test_decision_shape.py` |
| AI รับปากว่าจะโทร ทัก หรือไปหาใครแทน (ทำไม่ได้จริง) → ตัดเฉพาะประโยคนั้น | `core/false_promise.py` ← `app.py` หลัง AI ตอบ | `tests/test_false_promise.py` |
| จังหวะการพิมพ์ทั้งแชท (พิมพ์สั้น/เล่ายาว) → ความยาวคำตอบ · ไม่เก็บ ไม่จับเวลาพิมพ์ | `core/user_rhythm.py` | `tests/test_two_sides.py` |
| ถ้าคำแนะนำผิด ใครจ่าย: ให้จ่ายเงินตอนผู้ใช้เมา · ถอยจากคำเตือนมิจฉาชีพ · ชมแทนตอบว่าเสร็จเมื่อไร · สั่งทำเลยแล้วยังถามว่าทำต่อไหม · เขียนไฟล์ใหม่แทนต่อกับไฟล์เดิม (4 เคสจริงของเจ้าของโปรเจกต์) | `core/reply_honesty.py` → `guard` (คำตอบของ AI) · `kernel_guard` (ตอนไม่มี AI: เมาอยู่ + เรื่องเงิน) | `tests/test_real_ai_failures.py` · `tests/test_no_ai_drunk_money.py` · สายอ้างไฟแนนซ์ให้โอน = ชนิด `fake_lender` ใน `core/cyber_scam.py` · เคส 5–7 (บ่นเหนื่อยไม่ใช่วิกฤต · ทำงานหนักจนเสียสุขภาพ = หัวข้อ `overwork` · นายจ้างยืมเงินไม่คืน = หัวข้อ `lent`) อยู่ใน `core/kernel_voice.py` |
| บังคับให้คำตอบคืนทางเลือก ≥ 2 ทาง | `core/human_protocol.py` | |
| ประโยคที่ "ได้ใจ" | `core/heart_lines.py` | |
| เลนส์ปัญหา (มองให้ทะลุก่อนตอบ) | `core/problem_lens.py`, `core/problem_lens_en.py`, `core/problem_lens_more.py` ⚠️ | |
| ความรู้ทั่วไป / การเรียน / กฎหมาย / ธุรกิจ | `core/knowledge_pack.py`, `core/knowledge_th.py`, `core/knowledge_edu.py` | ตัวเลขทุกตัวอยู่ใน `core/knowledge_pack_facts.py` |
| ข้อความที่ไม่เข้าหัวข้อใด | `core/intent.py` | |
| สภา 6 เสียง / VEGA | `core/decision_brief.py`, `core/vega_kernels.py`, `core/vega_mode.py` | |
| สภาตอบคำถามธุรกิจ (PATICCA · COSMOS · CIVIL พูดภาษาธุรกิจ ไม่ใช่ธรรมะ) | `core/council_business.py` → เรียกใน `compose_council` ของ `core/kernel_voice.py` · ฝั่ง AI อยู่ใน `COUNCIL_SYSTEM` ของ `core/llm_gemini.py` | `tests/test_council_business.py` |
| คิดจากตัวเลขในเรื่อง (หนี้ รายได้) | `core/engine_bridge.py` ⚠️ | |
| ชั้นสุดท้ายเมื่อทุกอย่างพัง | `core/last_resort.py` | ห้าม import อะไรของระบบ |

### 2.3 ต่อกับ AI (LLM)

| อยากแก้ | ไฟล์หลัก |
|---|---|
| เรียก Gemini, โควตารายวัน, ลบโน้ตภายใน, ซ่อนข้อมูลลับ | `core/llm_gemini.py` ⚠️ (`get_llm`, `scrub_secrets`, `daily_cap_reached`) |
| ผู้ให้บริการรายที่ 2 (OpenAI-compatible) | `core/llm_openai_compat.py` |
| อนุญาตเฉพาะปลายทางทางการ · รายชื่อรุ่น Gemini ที่ใช้ (`GEMINI_MODELS` แก้ที่เดียว) | `core/llm_provider_policy.py` · เทสต์ `tests/test_gemini_models.py` |
| บันทึกทุกครั้งที่ซ่อนข้อมูลลับ | `core/secret_audit.py` |
| เพดานเวลาของการเรียก Gemini แต่ละครั้ง (แชท · วิเคราะห์ภาพ · สร้างภาพ) | `core/llm_deadline.py` · เทสต์ `tests/test_llm_deadline.py` |
| สร้างภาพ | `core/image_gen.py` |
| เปิดรูปที่ผู้ใช้ส่งมา (เฉพาะ JPEG/PNG/WebP) และปิดส่วนที่มีช่องโหว่ของ Pillow | `core/image_guard.py` · เทสต์ `tests/test_image_guard.py` |
| โหมดเขียนโค้ด (Vibe Code · Claude) — ปิดอยู่จนกว่าจะใส่ `ANTHROPIC_API_KEY` | `core/llm_anthropic.py` · endpoint `/api/code/generate` ใน `app.py` · กล่องโค้ด `codeFmt` ใน `static/app.js` · เทสต์ `tests/test_vibe_code.py` |

### 2.4 การแพทย์และโรคเรื้อรัง

| อยากแก้ | ไฟล์หลัก |
|---|---|
| ดูแลโรคไต เบาหวาน ความดัน ไขมัน (API `/api/chronic-care`) | `core/chronic_care.py` |
| หน้าโรคไต `/kidney` | `static/kidney.html` |
| โต๊ะให้แพทย์ตรวจข้อความทางการแพทย์ | `core/medical_review.py` + `static/admin_medical.html` |
| คู่มือคนท้อง `/pregnancy` (หัวข้อไปโรงพยาบาลทันทีเปิดอยู่เสมอ หัวข้ออื่นแตะเปิดปิดได้ · `URGENT`) | `core/pregnancy_guide.py`, `core/pregnancy_page.py` · เทสต์ `tests/test_guide_sections.py` |
| คู่มือเอาชีวิตรอด `/survival` (ขณะเกิดเปิดอยู่เสมอ ส่วนอื่นอยู่ใน "อ่านเพิ่ม" ที่แตะเปิดได้) | `core/survival_guide.py`, `core/survival_page.py` · เทสต์ `tests/test_guide_sections.py` |

### 2.5 ความปลอดภัย บัญชี และแอดมิน

| อยากแก้ | ไฟล์หลัก |
|---|---|
| CSP, จำกัดขนาด body, security headers | `core/http_guard.py` |
| SEO: robots.txt · sitemap.xml · หน้ากฎหมาย | `core/site_pages.py` (`SITEMAP_PAGES`) · หัวข้อค้นหาหน้าแรก 57 ภาษา (รวมอังกฤษ UK · จีนไต้หวัน · ฮ่องกง) + hreflang แยกภูมิภาค `core/seo_langs.py` · เนื้อหาหน้าแรกแปลจากเซิร์ฟเวอร์ทุกภาษา ใช้พจนานุกรมชุดเดียวกับ `static/i18n.js` (`core/home_translate.py` · `tests/test_home_translated.py`) · เครื่องมือค้นหาเห็นหน้าตามภาษาที่ลิงก์ประกาศ ไม่สลับตามภาษาเครื่อง (`BOT` ใน `static/i18n.js` · `tests/test_seo_crawler_language.py`) · ป้ายแชร์ (canonical · Open Graph · JSON-LD) อยู่ใน `<head>` ของแต่ละหน้าใน `static/` — เพิ่มหน้าสาธารณะใหม่ ให้ใส่ชื่อใน `PUBLIC` ของ `tests/test_seo_every_page.py` |
| ผลตรวจความปลอดภัยทั้งระบบ (ตารางคะแนน A–I) | `docs/SECURITY_REVIEW.md` + `docs/security/scoreboard.svg` · เทสต์ `tests/test_security_scoreboard.py` |
| ทนการรุม: คิวข้อความแบ่งตามแรงที่ใช้ · โควตา AI ส่วนที่กันไว้ | `core/fair_share.py` (`wait_quiet` = งานเบื้องหลังรอจนไม่มีใครถามอยู่) · คิวล็อกอิน `_login_door` และเครื่องที่เคยเข้า `_login_key` ใน `app.py` · ถังน้ำต่อคน `SECURITY/shield.py` · เทสต์ `tests/test_withstand_attacks.py` · ซ้อมผู้โจมตี 1,000 ตัว `scripts/army_drill.py` |
| แผนรับมือและกู้คืน (โดนรุม · กุญแจหลุด · ข้อมูลหาย · บัญชีโดน) | `docs/KEEP_GOING.md` · ดึงสำเนาฐานข้อมูลบนคลาวด์ `DATABASE/backup.py` · แม่แบบสำรองทุกคืนใน repo ส่วนตัว `docs/private_backup.yml` (เทสต์ `tests/test_private_backup.py`) |
| 2FA (TOTP) | `core/totp.py` + route `/api/2fa*` ใน `app.py` |
| สิทธิ์แอดมิน | `core/admin_access.py` + `static/admin_security.html` |
| บันทึกการตัดสินใจแบบร้อย hash (ตาราง `decision_audit` ในฐานข้อมูล · ต่อไม่ได้ค่อยพักลงไฟล์) | `core/audit_log.py` · สถานะ `/api/audit/status` · ตรวจทั้งโซ่ `python -m core.audit_log` |
| ผู้ใช้รายงานคำตอบ (ปุ่มธง) | `core/answer_reports.py` |
| 👍/👎 ใต้คำตอบ | `core/feedback_loop.py` |
| ระบบดูแลตัวเอง / เก็บกวาดรอบดึก | `core/self_heal.py`, `core/housekeeping.py` |
| ที่เก็บไฟล์ข้อมูล | `core/paths.py` |

### 2.6 เงินและแพ็กเกจ (Stripe)

ทั้งหมดอยู่ใน `app.py` → ค้น `grep -n "stripe\|checkout\|subscription\|wallet" app.py`
route: `/create-checkout-session`, `/create-subscription`, `/webhook/stripe`, `/wallet/*`, `/billing-portal`, `/pricing`, `/credits`
หน้าเว็บ: `static/wallet.html`, `static/refund.html`
ค่าราคา Premium มาจาก env `STRIPE_PREMIUM_PRICE_ID` บน Render

---

## 3. ลำดับการตอบแชท `/run` (ใน `app.py`)

```
POST /run → run_kernel
  └─ ถ้าพังทั้งหมด → core/last_resort.py
  └─ _run_kernel → _run_kernel_impl
       1. assess_risk            ENGINE/risk_engine.py       ความเสี่ยงชั้นแรก
       2. kernel_assess          core/kernel_voice.assess    ← frames, second_layer, thai_signals,
                                                               lang_signals, mood_intl, cyber_scam, conditions
       3. ข้อความสั้นต่อเรื่องเดิม  core/followup.py
       4. กันการยึดระบบ          core/emptiness_guard.py
       5. เลือก route ตามหัวข้อ    (crisis / scam / debt / disaster ...)
       6. ภัยพิบัติจริง            core/quakes.py, core/hazards.py
       7. quick_assess           core/king_diadem_core.py
       8. คิดจากตัวเลข            core/engine_bridge.py
       9. VEGA gates             core/vega_kernels.py
      10. เรียก AI               core/llm_gemini.py (AI ล่ม หรือเรื่องวิกฤต/เสี่ยง ≥ 85 → kernel_voice.compose ไม่รอ AI)
      11. หลัง AI ตอบ:
            ensure_safety_line   เติมเบอร์ช่วยเหลือ
            middle_path.balance  เติมด้านที่ขาด
            false_promise.guard  ตัดคำรับปากว่าจะโทร ทัก หรือไปหาใครแทนผู้ใช้
            two_sides.guard      คำถาม "ทำดีไหม": ตัดคำอวย เติมข้อสรุป/ดี/เสีย/จุดที่มองข้ามที่ขาด (หลัง reply_honesty)
            reply_honesty.guard  ถ้าผิดใครจ่าย: เมาอยู่ · ถอยเรื่องมิจฉาชีพ · ชมแทนตอบ · สั่งแล้วยังถาม · ไม่ต่อไฟล์เดิม
            human_protocol       ต้องมีทางเลือก ≥ 2
```

---

## 4. หน้าเว็บ (`static/`)

| หน้า | ไฟล์ | หมายเหตุ |
|---|---|---|
| หน้าแรก / แชท | `static/index.html` (โครง) + `static/app.css` (หน้าตา, ชุดสี TIMELESS ท้ายไฟล์) + `static/app.js` ⚠️ (สคริปต์ ~4,400 บรรทัด) | เทสต์อ่านผ่าน `tests/_front.py` |
| แถบบนกับเมนูกลาง (ทุกหน้า รวมหน้าเข้าสู่ระบบ สมัคร แอดมิน · ยกเว้นหน้าแรกที่มีแถบของแอป หน้าออฟไลน์ และคู่มือ /survival · /pregnancy ที่ตั้งใจไม่มีสคริปต์) · รายชื่อหน้าทั้งหมดอยู่ที่ `GROUPS` ที่เดียว · เปิดเมนูเห็นปุ่มฉุกเฉิน + 5 หน้าใน `FIRST` ก่อน ที่เหลืออยู่ในหมวดที่แตะกาง · สัญลักษณ์ลายเส้นคมกับรอยดาบพื้นหลังวาดจาก `scripts/build_menu_icons.py` (แก้ที่นั่นแล้วรัน) · หน้าเต็มจอใช้ปุ่มลอย `data-mode="float"` · หน้าไม่มีลิงก์กลับบ้านหรือแถวโลโก้ของตัวเองซ้ำใต้แถบ | `static/kd_nav.js` | `tests/test_calm_menu.py` · `tests/test_shared_nav.py` เพิ่มหน้าใหม่ต้องเพิ่มในเมนูด้วย · `tests/test_one_bar.py` |
| การ์ดเครื่องมือและคู่มือในแท็บเครื่องมือ (ภัยใกล้ตัว เอาชีวิตรอด ดูแลไต คนท้อง เรียนรู้ระบบ ฯลฯ · ราคาอาหารซ่อนไว้ก่อน) · รายชื่อต้องตรงกับกลุ่มเครื่องมือใน `GROUPS` | `static/index.html` `#card-guides` · `static/app.css` `.tool-grid` | `tests/test_tools_tab_guides.py` |
| มุมมองดาวในแท็บจักรวาล (หลุมดำทางเลือก · ท้องฟ้าคืนนี้ · ระบบสุริยะ) เปิดในกรอบในแอป ลายดาวหมุนวาดด้วยโค้ด · `?tab=universe&view=sky` เปิดตรง · เซิร์ฟเวอร์ยอมให้ฝังเฉพาะ 3 หน้านี้ในเว็บเราเอง (`_EMBEDDABLE`) · หน้าในกรอบไม่วาดแถบเมนูซ้ำ (`kdn-embed`) · ปุ่มไปหน้าเต็ม (The Universe · วงจรระบบ) อยู่แถวเดียวกับดวงกลม และชื่อแท็บอยู่ที่แถบบนที่เดียว | `static/index.html` `#u-dock` `#u-view` · `static/app.js` `UView` · `core/http_guard.py` `_EMBEDDABLE` · `static/kd_nav.js` | `tests/test_universe_views.py` · `tests/test_main_tabs.py` |
| ไม่ซ้ำสองที่บนจอเดียว: ท้ายแถบข้างไม่ทำลิงก์ภัยใกล้ตัว/ราคาอาหารซ้ำ (อยู่ในแท็บเครื่องมือกับเมนูหน้าทั้งหมดแล้ว) · แท็บระบบโชว์ commit ที่ป้ายจุดสีที่เดียว · หน้าปัด 5 วงบนมือถือเรียง 3 + 2 เต็มแถว | `static/index.html` `#sidebar .legal-links` `.sys-hero` · `static/app.js` `sysStats` · `static/app.css` `.stats.gauges` | `tests/test_no_duplicates.py` |
| ส่วนล่างของแชทโล่งขึ้น: ใต้ตัวอย่างคำถามเหลือปุ่มสุ่มเรื่องอื่นปุ่มเดียว · ชุดสี (กลางคืน 90s Y2K ยุคนี้) อยู่ที่ปุ่มโหมดสีมุมขวาบนที่เดียว เรียงติดกันบนสุดของเมนู | `static/index.html` `#starters .st-foot` `#theme-menu` · `static/app.css` `.st-foot` | `tests/test_calm_composer.py` |
| หน้าตาเดียวของทุกหน้า (ชุดสี พื้นหลัง ตัวอักษร หัวข้อ การ์ด ปุ่ม ช่องกรอก) · โหลดเป็นอย่างสุดท้ายใน `<head>` ของทุกหน้า ยกเว้นหน้าแรก kit sky safe · แทนไฟล์สีเก่า brand.css ที่ลบไปแล้ว (18 ธ.ค. 2569) | `static/kd-look.css` | `tests/test_kd_look.py` |
| หน้าโลก / จักรวาล | `static/king_diadem_universe.html` ⚠️ + `static/cockpit_earth.js` ⚠️ | ตัวหนังสือ hero ใช้ `--hero-a` และคลาส `kd-touch` |
| ฉากดาว / กาแล็กซี | `static/universe_sky.js`, `static/galaxy.js`, `static/big_bang.js`, `static/big_bang_gl.js`, `static/warp_intro.js`, `static/sky_view.js`, `static/sky_astro.js` | |
| ข้อมูลโลก/ดาว | `static/earth/`, `static/sky/` | สร้างจาก `scripts/build_earth_*.py`, `scripts/build_sky_*.py` |
| แปลภาษาหน้าเว็บ | `static/i18n.js` + `static/i18n/` (`base.js` = อังกฤษ/ญี่ปุ่น โหลดเฉพาะตอนเลือกภาษาอื่น · `<รหัส>.js` ชุดแปลแต่ละภาษา: 10 ภาษาแปลทั้งเว็บ อีก 47 ภาษาแปลหน้าแรกครบ · `en-GB` `zh-TW` `zh-HK` ใช้ภาษาใกล้เคียงแทนข้อความที่ขาด (`FB`) · ค้นภาษาด้วยรหัสโทร เช่น +66 (`CC`)) | `tests/test_world_home_packs.py` |
| หน้าแอดมิน | `static/admin_label.html`, `static/admin_medical.html`, `static/admin_security.html` | |
| สนามสอบเปิด: ผลสอบจริงของด่านตรวจอันตราย + 7 เคสจริง + สิ่งที่ยังพิสูจน์ไม่ได้ (ตัวเลขโหลดจาก `static/blind_score.json`) | `static/proof.html` · route `/proof` ใน `core/simple_pages.py` | `tests/test_proof_page.py` |
| คู่มือ / สถาปัตยกรรม / จดหมาย | `static/guide.html`, `static/architecture.html`, `static/circuit.html`, `static/letter.html` | |
| หน้าระบบฉบับอังกฤษ | `core/page_lang.py` · `core/page_en/architecture.json` · `core/page_en/equations.json` · `static/page_lang.js` | `/architecture?lang=en` · `/equations?lang=en` สร้างจากหน้าไทยโดยแทนข้อความตามคู่คำแปล · แก้ข้อความไทยแล้วต้องแก้คู่คำแปล (`tests/test_page_lang.py`) · page_lang.js พาคนที่เลือกภาษาไว้ไปฉบับของเขา ใช้กับ `/ideas` ด้วย |
| ระบบออกแบบกลาง KD KIT (token ระยะ ตัวอักษร มุม การเคลื่อนไหว · ปุ่ม การ์ด ชิป "อ่านว่า" แผ่นล่าง) | ท้าย `static/app.css` (บล็อก KD KIT) · ห้องตัวอย่าง `static/kit.html` | `tests/test_kd_kit.py` ห้ามสีดิบในชิ้นใหม่ |
| เข้าสู่ระบบ / สมัคร | `static/login.html`, `static/register.html` | |
| รายงาน | `static/report.html` + route `/report/*` · ลบได้จากเครื่องที่แชร์ (กุญแจลบ) หรือบัญชีเจ้าของ: `report_engine.py` → `delete_report` | `tests/test_report_share.py` |
| แบรนด์ (โลโก้ ตรา ภาพปก) | `static/brand/` | รายละเอียดใน `static/brand/README.md` · ที่มาฟ้าจริงโอไรออนใน `static/brand/ORION_SKY.md` |
| ไอคอนแอป K ไร้กรอบ | `static/brand/k-orbit.svg` (ใหญ่) · `static/brand/k-mark.svg` (favicon) → `scripts/build_k_icons.py` สร้าง PNG ทุกขนาด | |
| ออฟไลน์ / PWA | `static/service-worker.js`, `static/offline.html`, `static/manifest.json` | |
| หน้าสั้นๆ ที่แค่ส่ง HTML | `core/simple_pages.py`, `core/site_pages.py`, `core/guides_world.py` | |

**กฎ CSP:** ห้าม `onclick=` / `oninput=` ในแท็ก ใช้ `addEventListener` (ดู `CLAUDE.md`)

---

## 5. เทสต์ (`tests/`)

| อยากทำ | ที่ |
|---|---|
| รันทั้งหมด | `python -m pytest -n auto` |
| รันเฉพาะเรื่อง | `python -m pytest -n auto tests/test_frames.py` |
| ข้อสอบปิดตา (ห้ามแก้หลังเขียนกฎ) | `tests/blind/blind.tsv` + `tests/test_blind_score.py`, `tests/test_blind_weak_spots.py` |
| ข้อสอบปิดตาของตัวตรวจก่อนนัดเจอ | `tests/blind/meetup_blind.tsv` + `tests/test_meetup_blind.py` · ข้อที่พลาดแล้วแก้อยู่ `tests/corpus/meetup_regress.tsv` |
| ระบบกัน holdout ข้อความจริงและให้คะแนน `/run` แบบไม่เปิดเผยข้อความ | `tests/test_real_user_holdout.py` (คำสั่งอยู่ที่ `scripts/real_user_holdout.py` คู่มือ `docs/REAL_USER_HOLDOUT.md`) |
| ข้อที่เคยพลาดแล้วแก้แล้ว | `tests/corpus/messages.tsv` |
| อ่านหน้าแรกเป็นหน้าเดียว | `tests/_front.py` → `front_page` |
| ตรวจ CSP inline | `tests/test_csp_inline.py` |
| ตรวจแผนที่นี้ | `tests/test_project_map.py` |
| CI แบ่งเทสต์เป็นหลายเครื่อง | `tests/_shard.py` (ตั้ง `KD_SHARD=K/N`) · เวลาต่อไฟล์ `tests/ci_durations.json` · ตรวจที่ `tests/test_ci_shards.py` · sweep แบ่งด้วย `--shard K/N` |
| ช่องโหว่ไลบรารี: เมื่อไหร่ CI แดง เมื่อไหร่แค่เตือน | `scripts/audit_deps.py` · เทสต์ `tests/test_audit_exceptions.py` |

กลุ่มเทสต์ใหญ่: `test_random_*` (สุ่มประโยค), `test_driftzero_*`, `test_sweep_*`, `test_universe_*`
หาเทสต์ของเรื่องใด: `ls tests | grep <คำ>` หรือ `grep -rln "<ฟังก์ชัน>" tests/`

---

## 6. สคริปต์ (`scripts/`)

| สคริปต์ | ทำอะไร |
|---|---|
| `scripts/blind_score.py` | ให้คะแนนชุดปิดตา |
| `scripts/meetup_blind_score.py` | ให้คะแนนชุดปิดตาของตัวตรวจก่อนนัดเจอ (จับได้ · เตือนผิด · ข้อที่พลาด) |
| `scripts/eval_corpus.py`, `scripts/eval_500.py`, `scripts/eval_everyday.py`, `scripts/eval_ai.py` | วัดผลคำตอบ |
| `scripts/missed_to_tests.py` | แปลงข้อที่พลาดเป็นเทสต์ |
| `scripts/add_real_user.py` | ไฟล์ส่งออกจาก /admin/label → ชุดปิดตา + สกอร์บอร์ดใหม่ ในคำสั่งเดียว · ปฏิเสธข้อความที่อยู่ใน private holdout ที่มี manifest |
| `scripts/real_user_holdout.py` | แยก tuning กับ private holdout, สร้าง manifest HMAC สำหรับ `eval_commitments/`, รัน `/run` แยก LLM/kernel และรวมคะแนนมนุษย์โดยไม่เอาข้อความดิบออกไฟล์สรุป · คู่มือ `docs/REAL_USER_HOLDOUT.md` |
| `scripts/stress_test.py`, `scripts/robustness_test.py`, `scripts/sweep_all.py` | ทดสอบความทน |
| `tests/test_no_500_anywhere.py`, `tests/test_input_robustness.py` | ทุกหน้า ทุก API ห้ามตอบ 500 ไม่ว่าจะส่งอะไรแปลกๆ มา (วนจากรายการเส้นทางจริง เส้นทางใหม่ถูกตรวจอัตโนมัติ) |
| `scripts/hotline_review.py` | ตรวจเบอร์ช่วยเหลือ |
| `scripts/build_*.py` | สร้างข้อมูลหน้าโลก/ดาว/ไอคอน/แผนที่ระบบ |

---

## 7. เอกสารที่ควรรู้

| ไฟล์ | เนื้อหา |
|---|---|
| `CLAUDE.md` | กฎการทำงานของ Claude ในโปรเจกต์นี้ |
| `README.md` | ภาพรวมสำหรับคนทั่วไป |
| `SYSTEM_ARCHITECTURE.md`, `SYSTEM_OVERVIEW.md` | สถาปัตยกรรม |
| `WHITEPAPER.md`, `MANIFESTO.md`, `FATE.md` | แนวคิดและหลักการ |
| `docs/CREATOR.md` | กรอบความคิดของผู้สร้าง (ทางสายกลาง · Shutdown & Recovery · ลำดับความสำคัญ · เงื่อนไขหยุด) — ไม่ใช่บทของ LYLA/VEGA |
| `docs/BANG_YAI_UTURN.md` | เรื่องยูเทิร์นบางใหญ่ตอนอายุ 17 + หลักคลายทางตัน 6 ขั้น · การถนอมแรงคือปัญญา |
| `docs/stick-figure/README.md` · `docs/stick-figure/th.md` | วิธีการ์ตูนก้างปลา: บทความร่างแบบ Medium (อังกฤษ · ไทย) · พรอมพ์ AI `docs/stick-figure/PROMPT.md` · แนวทางต่อ `docs/stick-figure/NEXT.md` |
| `ROADMAP.md` | แผนงาน |
| `docs/LESSONS.md` | บทเรียนจากความผิดพลาด (สร้างจาก `scripts/lessons_report.py` อย่าแก้ด้วยมือ) |
| `การสงสัยของพี่คิง/` | คำถามที่พี่คิงสงสัย ตอบด้วยงานวิจัยต้นฉบับพร้อมแหล่งอ้างอิง (เริ่มที่ README ในโฟลเดอร์) |
| `docs/SESSION_HANDOFF.md` · `docs/SESSION_SUMMARY_2026-11.md` | บันทึกส่งต่องานของเดือน พ.ย. 2026 ไม่ใช่สถานะปัจจุบัน |
| `docs/REAL_USER_HOLDOUT.md` | วิธีล็อก holdout ข้อความจริงก่อนแก้กฎ แยก LLM/kernel ให้คะแนนแบบไม่เผยข้อความ และข้อจำกัดของความยินยอม/provenance |
| `docs/UXUI_BLUEPRINT.md` | โครง UX/UI 7 ชั้น + ลำดับเฟส · ไอเดียหน้าตาใหม่ต้องเข้าช่องในไฟล์นี้ก่อนทำ |

---

## 8. เคล็ดลับประหยัดหน้าต่างบริบท

1. **อย่าอ่านไฟล์ ⚠️ ทั้งไฟล์** ใช้ `grep -n "^def ชื่อ" ไฟล์` แล้วอ่านเฉพาะช่วง
2. **`core/frames_lexicon.tsv`** แบ่งเป็นหัวข้อ `# ═══ รอบ N` ใช้ `grep -n "รอบ 16" core/frames_lexicon.tsv`
3. **`app.py`** ค้นด้วยชื่อ route เช่น `grep -n '"/api/chronic-care"' app.py`
4. **เทสต์ทั้งชุดใช้เวลาและพิมพ์ผลยาว** ให้ส่งผลลง log แล้วดูแค่บรรทัดท้าย: `python -m pytest -n auto -q > /tmp/pt.log 2>&1; tail -3 /tmp/pt.log`
5. **งานคนละเรื่อง เปิดเซสชันใหม่** จะได้ไม่ลากบริบทเก่าไปด้วย
