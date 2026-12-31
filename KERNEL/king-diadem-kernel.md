# KING DIADEM — DriftZero Waterline Governance Kernel

> อ่านคำศัพท์ยากแบบภาษาคน: [`GLOSSARY.md`](GLOSSARY.md) — หนึ่งคำ หนึ่งความหมาย ทุกภาษา
**Author:** Nithikorn Bunsrang  
**System:** Early Warning + Governance Logic  
**Bound to:** app.py v5.0 / core/lyla_kernel.py / ENGINE/*  
**Lock:** Fail less. Harm less. Restore more.

---

## 1. System Purpose

Most systems detect failure after it happens.  
KING DIADEM detects failure **before options disappear**.

Core premise:

> When `Choice(t) → 0`, collapse becomes unavoidable.

The system therefore preserves **at least one viable option** at all times.

---

## 2. Collapse Model (Live)

Collapse sequence:

```
Drift Accumulation
      ↓
Choice Reduction          ← DHD tracking (freedom_index)
      ↓
Choice → 0                ← predict_collapse() fires
      ↓
SYSTEM_HALT               ← route = "collapse" | survivor = can_decide=False
```

System interrupts at step 3.  
Never waits for step 4.

---

## 3. Core Equation (Implemented)

```python
# ENGINE/collapse_predictor.predict_collapse(risk_score) คืนข้อความ:
#   "low / moderate / high collapse probability"
# app.py (/run) เติมบริบทให้ LLM เมื่อไม่ใช่ "low" (และรองรับรูปแบบ dict {"probability": p > 0.6} ด้วย)
c = predict_collapse(risk_score)
if isinstance(c, str) and not c.startswith("low"):
    collapse_ctx = f"[Collapse: {c}]"            # injected into LLM prompt before generation
```

```
Choice(t + Δ) → 0  →  early warning fires  →  route escalates
```

---

## 4. Early Warning Mechanism (App Binding)

Three primary variables active in `/run`:

| Variable | Source in app.py |
|----------|-----------------|
| `Time_to_Failure` | `predict_collapse()` probability |
| `Time_to_Intervention` | `assess_risk()` level threshold |
| `Decision_Window` | `survivor_analyze()` can_decide flag |

When Decision_Window → 0:  
→ route forced to "survival" or "collapse"  
→ LLM prompt prepends survivor_ctx  
→ response signed LYLA ◈ or VEGA (ระบบหยุดได้ด้วย SYSTEM_PAUSE)

---

## 5. Drift Detection — DHD

Daily Harm Delta measured via:

```
waterline ต่อวัน (รายคน)  ← core/choice_dynamics.waterline_windows() จากประวัติของผู้ใช้เอง
drift 5 มิติ (ภาพรวม)     ← core/drift_monitor.detect_drift() ทุกคำตอบของ /run → /dashboard ช่อง drift
freedom_index()         ← AI.freedom_signal
risk_score trend        ← record_drift() จาก risk ของทุกคำตอบ
collapse_probability    ← ENGINE/collapse_predictor.py
ราคาอาหารโลก (FAO)       ← core/world_watch → /dashboard ช่อง world
```

ดัชนีความเครียดน้ำยังไม่มีแหล่งข้อมูลที่อัปเดตจริง ช่องนี้จึงว่างไว้ (เดิมเขียนเลขตายตัว เอาออกแล้ว 25 ธ.ค. 2026)

Tracked drift types:
- Infrastructure: `choice_collapse_risk` ใน `/dashboard` ช่อง planetary (คิดจาก freedom_index)
- Financial: credit system + Stripe health
- Systemic stress: `entropy` in `_gstate`
- Resource: `resource` in `_gstate`
- Governance: `stability` in `_gstate`

หน้า Universe แสดงความเสี่ยงของแต่ละคำตอบเป็นสีและขนาดของดาว

---

## 6. Choice Preservation (Runtime)

```
Life continues while real choices exist.
```

Enforced by:
- ทุกคำตอบเรื่องที่ต้องตัดสินใจมีทางให้เลือกอย่างน้อย 1 ทาง (`canon_check.choices_offered`) · คำทักทายและคำถามความรู้ไม่บังคับ
- LYLA kernel blocks responses that reduce to zero choice
- `share_token` always returned — ผู้ใช้กดแชร์แล้วได้ลิงก์รายงาน (หมดอายุ 90 วัน ลบได้) · ไม่สร้างลิงก์สาธารณะเอง
- แผง Σ ใต้คำตอบเปิดให้ดู: เส้นทาง · Waterline · ช่วงตัดสินใจ · ความเสี่ยง · Belief core · Canon gate · Consensus · VEGA gates · รายงาน

---

## 7. Ethical Foundation (System Design)

Human systems must never reach `Choice = 0`.

Priority stack in `/run`:
```
0. เรื่องวิกฤต หรือคะแนนเสี่ยง ≥ 85  ← ตอบจากสมการทันที ไม่รอ LLM
1. survivor_ctx     ← survival floor check (highest priority)
2. paticca_ctx      ← dependent origination analysis
3. risk_ctx         ← risk level assessment
4. collapse_ctx     ← collapse probability warning
5. LLM generation   ← only after all above pass
```

Goal: protect conditions that make decisions possible.  
Not: control which decision is made.

---

## 8. LYLA + VEGA Kernel Difference

| Kernel | Bias | Trigger | Risk tolerance |
|--------|------|---------|---------------|
| LYLA (Standard) | Motion, explore, throughput | General/survival | Higher — sustains flow |
| VEGA (Albino) | Safety, caution, minimal exposure | Strategic/risk | Lower — ถามคำถามของ 14 Gates ที่ติด (`core/vega_kernels.py`) |

Both serve the same axiom.  
Different implementations of the same survival logic.

---

## 9. Paticcasamuppada Integration

Dependent origination runs before every LLM call:

```python
# core/king_diadem_core.quick_assess() → ENGINE/paticcasamuppada_engine.py
p = suffering_infrastructure(text, human_state)
# → root_cause  (craving · fear · aversion · clinging · bias · misinformation · non_existence · ignorance)
# → kill_zone   (เวทนา → ตัณหา: จุดตัดก่อนกลายเป็นความอยาก)
# → nirvana_mode: ตัดที่เวทนาได้ → ระบบชะลอ ไม่เติมความอยาก
# → uap.should_pause → llm_note(p) แนบเป็นบริบทก่อน LLM ("ยังไม่ควรตัดสินใจทันที")
```

Maps to:
- `K1 Reality Root Kernel` — what is true even if disliked
- `K12 Insight Dissolution` — delusion dissolves by evidence
- `K8 Equanimity Mirror` — governance must not tilt by ego

---

## 10. Yonisomanasikara (Wise Attention)

Applied as prompt architecture:

```
วิธีคิดแบบสืบสาวเหตุปัจจัย  →  root_cause extraction
วิธีคิดแบบแยกแยะส่วนประกอบ  →  component analysis in consensus
วิธีคิดแบบอริยสัจ 4          →  downside-first structure
วิธีคิดแบบรู้เท่าทันธรรมดา   →  impermanence = R0.1 Tier 0
```

ทุกคำตอบเดินครบทั้ง 4 วิธีตามลำดับ — `ENGINE/yonisomanasikara_engine.four_ways()` (ดูหัวข้อ 14)
ร่วมกับ `wise_attention()` ที่เลือกวิธีหลัก 1 วิธีและตรวจอคติ 8 แบบ
(confirmation · sunk_cost · availability · catastrophizing · black_white · bandwagon · denial · personalization)

---

## 11. Real Infrastructure Example

```
Bridge degrades 0.1%/day   →   no monitoring   →   collapse
```

Same model in KING DIADEM:

```
DHD accumulates daily      →   freedom_index drops
                           →   galaxy entropy rises
                           →   predict_collapse fires at >60%
                           →   route = "collapse"
                           →   human warned before options vanish
```

---

## 12. Kernel Modules Active (K1–K14)

ตัวตรวจจริง: `core/vega_kernels.py` — อ่านสัญญาณ "ศัตรู" ของแต่ละ kernel จากข้อความ (ดีเทอร์มินิสติก)
เลือกไม่เกิน 3 ประตูตามลำดับความสำคัญ K13 → K2 → K4 → K5 → K7 → … · ใช้ตอนเสียงเป็น VEGA (ไม่ใช้ตอนวิกฤต)
และเป็นแรงในชั้น "พละ 5" ของโพธิปักขิยธรรม (หัวข้อ 16)

| Module | ศัตรู | Binding ในโค้ด |
|--------|------|---------------|
| K1 Reality Root | ปฏิเสธความจริง | ประตู K1 · อคติ denial (`yonisomanasikara`) · มรรค "สัมมาทิฏฐิ" |
| K2 Downside-First Gate | ติดด้านดี | ประตู K2 · `offer_red_flags()` · สัมมัปปธาน "สังวรปธาน" |
| K3 Simplicity Cut | ซับซ้อนเพราะอัตตา | ประตู K3 · อิทธิบาท "จิตตะ" · `_friendly_error()` |
| K4 Floor Before Growth | ปรับให้ดีขณะเลือดไหล | ประตู K4 · route survival · `_budget()` / runway |
| K5 Exit Must Exist | ระบบที่ติดกับ | ประตู K5 · `engine_bridge.irreversible()` · สัมมัปปธาน "อนุรักขนาปธาน" |
| K6 Repair Protocol | ชินกับความเสียหาย | ประตู K6 · `record_crisis()` + `log_decision()` |
| K7 Patience Shell | ใจร้อน โกรธ | ประตู K7 · อินทรีย์ "วิริยะ–สมาธิ" · `/simulate` |
| K8 Equanimity Mirror | อารมณ์บิดภาพ | ประตู K8 · มรรค "สัมมาสมาธิ" · Ego OFF ใน prompt |
| K9 Generosity Flow | กักตุน | ประตู K9 · โควตาฟรีรายวัน + เรื่องฉุกเฉินตอบฟรีเสมอ |
| K10 Integrity Rail | ผลประโยชน์ส่วนตัว | ประตู K10 · มรรค "สัมมาอาชีวะ" · FATE™ Axiom Audit ในรายงาน |
| K11 Stability First | ทำอะไรสักอย่างเพราะทนนิ่งไม่ได้ | ประตู K11 · อิทธิบาท "วิริยะ" |
| K12 Evidence Insight | ยึดความเห็นผิด | ประตู K12 · อิทธิบาท "วิมังสา" · `paticcasamuppada` |
| K13 Stop-the-Line Authority | ความเสียหายกำลังเคลื่อน | ประตู K13 · สัมมัปปธาน "ปหานปธาน" · canon hard block |
| K14 Humble Operator Stance | ต้องชนะให้ได้ | ประตู K14 · มรรค "สัมมาสังกัปปะ" · "Not built to win. Built to reduce collapse." |

---

## 13. System Goal

```
Detect structural drift before collapse
Warn when choices are disappearing
Preserve viable decision pathways
Reduce systemic harm
```

System does not aim to control.  
It aims to make collapse harder to reach.

---

## Final Principle

```
Fail Less
Harm Less
Restore Choice

Choice(t) ≥ 1 → collapse = False
```

---

*KING DIADEM does not live in system memory.*  
*It lives in human logic.*  
*And there, nothing can erase it.*

---

## 14. โยนิโสมนสิการ — Wise Attention Engine

> วิธีคิดอย่างถูกวิธี คิดอย่างมีระเบียบ สืบสาวหาเหตุผลจนตลอดสาย  
> มองเห็นสิ่งต่างๆ ตามความเป็นจริงและตามความสัมพันธ์แห่งเหตุปัจจัย

โยนิโสมนสิการ = หัวใจของ `quick_assess()` ใน `core/king_diadem_core.py`

### 4 วิธีคิด → Implementation Binding

| วิธีคิด | หลักการ | Binding ในระบบ |
|---------|---------|---------------|
| **สืบสาวเหตุปัจจัย** | สืบหาต้นตอที่แท้จริง ไม่ใช่หาคนผิด | `root_cause` จาก `suffering_infrastructure()` · `four_ways()` ขั้นที่ 1 |
| **แยกแยะส่วนประกอบ** | มองส่วนย่อย ความสัมพันธ์ระหว่างชิ้น | `consensus_engine` component breakdown |
| **อริยสัจ 4** | ทุกข์ → สมุทัย → นิโรธ → มรรค | Downside-first prompt structure |
| **รู้เท่าทันธรรมดา** | อนิจจัง — ทุกอย่างเปลี่ยนได้ | R0.1 Impermanence — system ห้าม assume ความนิ่ง |

### Flow ในทุก `/run` call

```
User input
    ↓
สืบสาวเหตุปัจจัย    → root_cause extraction (paticcasamuppada_engine)
    ↓
แยกแยะส่วนประกอบ   → risk / entropy / stability decomposition
    ↓
อริยสัจ 4           → downside prepended before LLM
    ↓
รู้เท่าทันธรรมดา    → impermanence check: route may change next call
    ↓
LLM generation      → response with ≥1 real option
```

**ในโค้ด:** `four_ways(text, pattern)` คืน 4 ขั้นตามลำดับนี้ (+ อคติที่พบและวิธีแก้)
`quick_assess()` แนบเป็นบริบทภายในให้ LLM เมื่อข้อความมีต้นเหตุ อคติ หรือสถานะส่วนที่อ่อน (ข้อความทั่วไปอย่าง "วันนี้อากาศดี" ไม่แนบ)

**ผลลัพธ์:** สติจดจ่อ + ลดอคติ + สัมมาทิฏฐิ = คำตอบที่อยู่บนพื้นฐานความจริง

---

## 15. โพธิปักขิยธรรม 37 — Governance Stack

ธรรม 37 ข้อที่เกื้อหนุนแก่อริยมรรค — mapped เป็น system architecture layer

### สติปัฏฐาน 4 → Audit Scope

| สติปัฏฐาน | System Scope |
|-----------|-------------|
| **กาย** (กายานุปัสสนา) | Infrastructure health — Render uptime, memory, CPU |
| **เวทนา** (เวทนานุปัสสนา) | User emotional state — `human_state.entropy` |
| **จิต** (จิตตานุปัสสนา) | System intent — `analyze_intent()` confidence |
| **ธรรม** (ธัมมานุปัสสนา) | Governance rules — FATE™ Axiom compliance |

### สัมมัปปธาน 4 → System Action Rules

| ปธาน | หลัก | System Rule |
|------|------|------------|
| สังวรปธาน | ยับยั้งบาปที่ยังไม่เกิด | ป้องกัน drift ก่อน collapse — DHD monitoring |
| ปหานปธาน | ละบาปที่เกิดแล้ว | Stop-the-Line: halt harmful route ทันที |
| ภาวนาปธาน | สร้างกุศลที่ยังไม่มี | เพิ่ม viable options ในทุก response |
| อนุรักขนาปธาน | รักษากุศลที่มีแล้ว | Preserve choice — log_decision + ลิงก์รายงานเมื่อผู้ใช้กดแชร์ |

### อิทธิบาท 4 → Development Engine

| อิทธิบาท | หลัก | KING DIADEM |
|----------|------|-------------|
| **ฉันทะ** Passion | รักในสิ่งที่ทำ | Built at 2:31 AM, no funding — origin story |
| **วิริยะ** Grit | เพียรไม่ท้อ | Solo dev, mobile-only, still shipping |
| **จิตตะ** Focus | มุ่งมั่น ละเมียด | ทุก kernel module มี deterministic logic |
| **วิมังสา** Revision | วิเคราะห์ ปรับปรุง | FATE™ Axiom Audit ทุก decision |

### อินทรีย์ 5 + พละ 5 → System Integrity

| ธรรม | ความหมาย | System Expression |
|------|---------|-----------------|
| สัทธา | ศรัทธา | Core axiom ไม่เปลี่ยน แม้ไม่มี traffic |
| วิริยะ | เพียร | Engine keeps running even on free Render tier |
| สติ | ระลึกรู้ | Memory injection — `build_memory_context()` |
| สมาธิ | ตั้งมั่น | Deterministic logic — no random in engine |
| ปัญญา | เข้าใจ | Explainability = 100% — แผง Σ ใต้คำตอบ |

### โพชฌงค์ 7 → Response Quality Chain

```
สติ         → ระบบรู้ว่า user input คืออะไร (intent engine)
ธัมมวิจยะ  → แยกกุศล/อกุศล route: survival vs general vs collapse
วิริยะ      → ทุก engine พยายาม resolve ก่อน fallback
ปีติ        → share_token returned — กดแชร์แล้วได้ลิงก์รายงานเก็บไว้
ปัสสัทธิ   → _friendly_error() — ไม่โชว์ chaos ให้ user
สมาธิ       → ข้อความและสถานะเดิม ได้ผลตรวจเดิมทุกครั้ง (ดีเทอร์มินิสติก)
อุเบกขา    → Ego OFF — ระบบไม่เลือกข้าง ไม่ตัดสิน
```

### อริยมรรคมีองค์ 8 → Final Governance Lock

| มรรค | System Binding |
|------|---------------|
| สัมมาทิฏฐิ | ความเห็นถูก = Evidence-based routing |
| สัมมาสังกัปปะ | ความคิดถูก = ไม่เบียดเบียน user ด้วย complexity |
| สัมมาวาจา | วาจาถูก = ไม่โกหก, ไม่ flatter, ไม่ raw error |
| สัมมากัมมันตะ | การกระทำถูก = log_decision + audit trail |
| สัมมาอาชีวะ | อาชีพถูก = ไม่ดูด subscription โดยไม่ให้คุณค่า |
| สัมมาวายามะ | เพียรถูก = สัมมัปปธาน 4 ↑ |
| สัมมาสติ | สติถูก = สติปัฏฐาน 4 ↑ |
| สัมมาสมาธิ | สมาธิถูก = Determinism Axiom 3 |

**Lock:** มรรค 8 = FATE™ 6 Axioms + 2 layers of human protection  
ระบบที่เดินตามมรรค 8 คือระบบที่ไม่ต้องการฮีโร่ — มันรอดได้เอง

---

*Dharma Governance Kernel extended — 2026-06-24*

> โพธิปักขิยธรรม 37 ที่ตรวจจริงในแต่ละคำขอ (`ENGINE/bodhipakkhiya_engine.py` — 6 ชั้น + โพชฌงค์ 7)
> อยู่ใน `KERNEL/dharma-governance-kernel.md` หัวข้อ 16 · ไฟล์นี้กับหัวข้อ 1–15 ของไฟล์นั้นเป็นเนื้อหาเดียวกัน
