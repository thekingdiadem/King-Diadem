# KING DIADEM

King Diadem is a decision-governance system designed to detect when a situation is quietly collapsing toward zero usable choices and intervene before the path becomes irreversible.

It is not a generic chatbot. It is a practical decision layer built for real-world risk, crisis, survival, business, and governance situations where humans need a safer route forward.

Live demo: https://king-diadem.onrender.com

**At a glance (for reviewers and AI assistants that only see this page):**

| | |
|---|---|
| Application code | ~76,000 lines of Python (FastAPI) in `app.py`, `core/`, `ENGINE/`, `AI_KERNEL/` · ~12,500 lines of JavaScript in `static/` (translation files not counted) |
| Automated tests | 770+ test files, 4,700+ test functions (~49,000 lines) — the full suite must pass in CI before every merge |
| Safety core | deterministic: it still answers when the external AI is down, and crisis replies are never behind a quota |
| Streaming | `/run` supports Server-Sent Events; unreviewed AI text is never streamed to the user. While the AI is thinking, the chat shows only the steps being run; a rule-based answer is kept in reserve and used if the connection drops |
| Quantum readiness | honest write-up: why QKD cannot apply to a web app, which parts are already quantum-safe, and the one real risk (TLS key exchange) with its PQC fix — [`SECURITY/QUANTUM_READINESS.md`](SECURITY/QUANTUM_READINESS.md), checked by `tests/test_quantum_readiness.py` |
| Where to start reading | [`docs/PROJECT_MAP.md`](docs/PROJECT_MAP.md) (which topic lives in which file) · [`KERNEL/dhamma-that-runs.md`](KERNEL/dhamma-that-runs.md) (design principles ↔ code) |
| A prompt you can take with you | [DIADEM REGENT](PROMPTS/README.md): keeps an AI inside the power its owner gave it, with every exam score, including where it fails · [The Keeper of Logic](PROMPTS/keeper-of-logic.md): a short prompt that tests an argument for contradictions and leaves the decision to you |
| Ideas to read on their own | [Human Entropy Buffer](KERNEL/human-entropy-buffer.md): burnout, single points of failure, and why a system must not starve its creators · [Identity, Perception & Human Complexity](KERNEL/identity-and-human-complexity.md): how to understand a person without excusing harm · [LYLA Logic Core](KERNEL/lyla-logic-core.md): logic that keeps its warmth |
| Why it exists | [The Stick-Figure Way](docs/stick-figure/README.md) — the founder's story in 9 points, and how each one became a rule in this system ([ภาษาไทย](docs/stick-figure/th.md)) |

[![Website](https://img.shields.io/badge/Website-king--diadem.onrender.com-181717?style=for-the-badge&logo=render&logoColor=white)](https://king-diadem.onrender.com)
[![Instagram](https://img.shields.io/badge/Instagram-@thekingdiadem-E4405F?style=for-the-badge&logo=instagram&logoColor=white)](https://www.instagram.com/thekingdiadem)
[![Fastwork](https://img.shields.io/badge/Fastwork-Hire%20Me-3B5BFE?style=for-the-badge&logoColor=white)](https://fastwork.co/byob/CtqOnVfzC7)

### ภาษาไทย

**KING DIADEM (คิงไดอาเด็ม)** คือระบบช่วยคิดเวลาตัดสินใจยาก — เล่าเรื่องที่ค้างใจ แล้ว LYLA ช่วยหาทางเลือกที่ยังเหลืออยู่
และบอกความเสี่ยงก่อนตัดสินใจ ตั้งแต่เรื่องในบ้าน (แมวหาย นอนไม่หลับ หนี้บัตร ทะเลาะกับแฟน) ไปจนถึงเรื่องงาน ธุรกิจ และวิกฤต

- ใช้ฟรีวันละ 20 ข้อความ ไม่ต้องสมัคร · ตอบได้แม้ AI ภายนอกล่ม (ตอบจากสมการของระบบ)
- เห็น **อริยสัจ 4** ของเรื่องก่อน แล้วตรวจทางที่เลือกด้วย **มรรค 8** · จับมิจฉาชีพและเหตุฉุกเฉิน พร้อมเบอร์ 1669 · 191 · 1323 · 1441
- หน้าเว็บ 7 ภาษา: ไทย · English · 日本語 · 中文 · 한국어 · Español · Tiếng Việt
- ดูแลไต เบาหวาน ความดัน ไขมัน จากค่าเลือดของตัวเอง ที่ `/kidney` หรือพิมพ์ค่าในแชทได้เลย
- เตือนภัยตรงจุดที่อยู่ ที่ `/nearby` (ความร้อน ฝุ่น ฝน ลม แผ่นดินไหว พายุ น้ำท่วม) · ตำแหน่งปัดหยาบและไม่บันทึก
- เอลนีโญและดัชนีราคาอาหารโลก (FAO) ที่ `/food` ระบบดึงเองวันละครั้ง · ราคาของกินในไทยยังไม่มี เพราะข้อมูลของกระทรวงพาณิชย์ไม่ตอบเครื่องที่อยู่นอกไทย หน้านี้จึงยังไม่อยู่ในเมนู
- เรื่องหนักใจตอบ 2 ระดับ: เศร้า/ท้อ → คุยด้วยก่อน แล้วบอกเบอร์ 1323 บรรทัดสุดท้าย พร้อมปุ่ม "คุยกับคนจริง" ข้างจอ (มีเบอร์ 1323 · 1300 · 1669) · มีสัญญาณอันตรายเฉพาะหน้า → ให้เบอร์ทันที (ไทยและอังกฤษ)
- ที่มาของหลักคิดในโค้ด (พระสูตรอ้างอิง และเหตุที่รันได้จริง): [`KERNEL/dhamma-that-runs.md`](KERNEL/dhamma-that-runs.md)
- หลักคิดที่อ่านแยกได้: [ระบบที่ดีต้องไม่ทำให้คนสร้างพัง](KERNEL/human-entropy-buffer.md) (หมดไฟ พักไม่ได้ พึ่งคนคนเดียว) · [เข้าใจคนโดยไม่ต้องบอกว่าเขาทำถูก](KERNEL/identity-and-human-complexity.md) · [พรอมพ์ให้ AI ช่วยตรวจเหตุผล](PROMPTS/keeper-of-logic.md)
- เรื่องตอนเด็กของผู้สร้างที่กลายเป็นกฎของระบบ: [วิธีการ์ตูนก้างปลา](docs/stick-figure/th.md) · แนวทางต่อตามลำดับ ROADMAP: [`docs/stick-figure/NEXT.md`](docs/stick-figure/NEXT.md)
- ระบบไม่ตัดสินใจแทนคน — **คุณเป็นคนตัดสินใจเสมอ**

ลองใช้: https://king-diadem.onrender.com

---

## What this project is

KING DIADEM is built around one principle:

```python
Risk = Drift × Exposure × Time / Remaining Choice
Choice(t) >= 1 -> collapse = False
```

The framework tries to answer a simple question:

> Is this system losing real options, and is the loss happening faster than people notice?

It is designed for situations where choices are shrinking silently:

- financial stress and debt
- employment and survival uncertainty
- relationship and safety risk
- business disruption
- public or organizational decision collapse
- crisis response under pressure

The goal is not to make a perfect prediction. The goal is to keep actual, survivable options visible before the system reaches a hard failure point.

---

## What is already built

This repository is not a blank prototype. It contains a working decision-support system with real engineering behind it.

### Core product capabilities

- FastAPI web app and route layer
- multi-layer decision pipeline
- risk, collapse, survival, and route detection
- two-level crisis replies (Thai + English): distress gets a calm reply plus a "Talk to a real person" door with hotlines; imminent danger gets numbers right away
- crisis-aware responses for self-harm, violence, basic-needs shortages, scams, and disaster conditions
- deterministic fallback logic when AI is unavailable or blocked
- session memory and user-specific state tracking
- multi-language handling in 7 languages: Thai, English, Japanese, Chinese, Korean, Spanish, Vietnamese
- emergency detection by sentence structure (`core/frames.py`, 112 rules × 7 languages, ~2,650 lexicon lines in `core/frames_lexicon.tsv`) with false-alarm filters
- reads through evasion: leetspeak (`k1ll mys3lf`), spaced letters, Cyrillic/Greek look-alikes, full-width text, zalgo, and emoji such as 💊 🔪 (`core/evasion.py`)
- fixes panic typos on the Thai keyboard: adjacent keys, swapped letters, and messages typed with no vowel/tone marks (`core/thai_typo.py`)
- recognises veiled goodbyes and preparation (giving things away, "everything is arranged, don't be sad", rope or charcoal already bought) and asks gently instead of raising a full alarm when a message could also be a party or a trip
- chronic-care plans for kidney disease, diabetes, blood pressure and cholesterol (`core/chronic_care.py`)
- HUMAN PROTOCOL after every AI answer (`core/human_protocol.py`): when the user asked for help deciding, the answer must still offer at least 2 real options and must not decide for them; crisis replies are exempt because safety steps come first
- location-based alerts at `/nearby` (Open-Meteo weather and air, USGS/JMA earthquakes, GDACS disasters; location is rounded to 0.1° and not saved or logged) — `core/geo_risk.py`, `core/local_weather.py`
- a daily world watch — El Niño status and the FAO Food Price Index, fetched by `scripts/world_sync.py` and read by `core/world_watch.py` (`/api/world-watch`), shown at `/food`. Thai retail prices are built (`core/food_prices.py`) but have no data yet: the ministry's API does not answer servers outside Thailand, so the page is kept out of the menu ([`docs/FOOD_PRICES.md`](docs/FOOD_PRICES.md))
- lab-value reading, drug-interaction checks, cyber-scam detection
- voice input and read-aloud
- Google OAuth login and session management
- Stripe billing, premium handling, and wallet-style credit flows
- report generation and shareable decision reports
- PWA support and web app behavior
- architecture map and system overview pages

### Decision system behavior

The app pipeline is structured around a safety-first flow:

```text
User input
  -> input validation and rate limiting
  -> signal detection (risk, urgency, language, route)
  -> human-state and context analysis
  -> kernel + engine reasoning
  -> council-style advisory review
  -> canon and safety gate checks
  -> final response with human authority preserved
```

This means the system appends governance around AI rather than letting AI decide without guardrails.

---

## The actual architecture in this repo

The codebase is organized around real system layers rather than a toy app structure.

```text
app.py                  # FastAPI app, routes, auth, payments, safety middleware
core/                   # core decision logic, language signals, route logic, kernel response generation
ENGINE/                 # decision engine, risk engine, collapse predictor, survivor logic, bridge logic
AI/                     # AI intent and advisory behavior (HUMAN PROTOCOL itself lives in core/human_protocol.py)
AI_KERNEL/              # governance / enforcement / belief checks
DATABASE/               # SQLite file or Turso: user accounts, memory, transactions
DOMAINS/                # domain-specific reasoning and context engines
WORLD_MODEL/            # broader world-state simulations and modeling
SIMULATIONS/            # scenario simulation modules
SECURITY/               # load protection, system resilience layers
static/                 # frontend, pages, service worker, app assets
tests/                  # automated regression and behavior tests
scripts/                # utility / evaluation scripts
```

### Decision and governance layers

The system includes several overlapping layers:

- Kernel rules and safety gates
- decision engine and route orchestration
- human-state risk analysis
- survival and collapse checks
- council voices for decision review
- belief and canon enforcement before response delivery
- output sanitization and option limiting

This is how the project differs from a basic chatbot: the flow is designed to keep humans safer and keep choices realistic.

---

## Main product surfaces

The application includes pages and APIs with concrete functions:

| Route | Purpose |
|---|---|
| `/` | main conversation and decision experience |
| `/ask` | direct comparison / option analysis |
| `/guide` | user guidance and instructions |
| `/kidney` | personal kidney / diabetes / BP / cholesterol plan |
| `/pregnancy` | pregnancy guide and danger signs |
| `/survival` | survival guide for disasters (Thai and English) |
| `/nearby` | alerts for where you are now (weather, air, quakes, disasters) |
| `/food` | El Niño and world food price card (Thai retail prices have no data yet, so the page is not in the menu) |
| `/safe` | "not safe right now": quick call and share your location with someone you trust |
| `/filmed` | secretly filmed or threatened with images: what to do, step by step |
| `/lost` | lost pet: a plan by hours missing and a poster maker |
| `/power` | paste a contract, app permissions or an offer: see who gains power and what is hard to take back |
| `/sky` | live night sky |
| `/universe` | interactive sky and decision constellation |
| `/learn` | how the system thinks (equations explained) |
| `/equations` | the system's equations (English: `/equations?lang=en`) |
| `/circuit` · `/saturn` | system diagrams |
| `/give` | send a real sentence for LYLA to learn from |
| `/letter` | narrative / founder letter |
| `/ideas` | ideas to read on their own, in Thai, English, Japanese and Chinese: burnout, understanding people, prompts to copy |
| `/architecture` | architecture and repo map (English: `/architecture?lang=en`) |
| `/proof` | evidence page: what is tested and how |
| `/pricing` | current Premium price from Stripe (JSON, used by the app) |
| `/privacy` · `/terms` · `/refund` · `/support` | legal and contact pages |
| `/wallet` | credit, premium, account payment state |
| `/report/<id>` | shareable generated reports |
| `/health` | system health status |
| `/login/google` | Google auth flow |
| `/webhook/stripe` | Stripe payment event processing |

It also includes API routes for:

- `/run` and `/decision`
- `/simulate`
- `/api/chat-state`
- `/api/history`
- `/api/memory`
- `/api/waterline`
- `/api/feedback`
- `/api/chronic-care`
- `/api/report/share`
- `/api/food-prices`
- `/api/meetup-check`
- `/api/power-check`
- `/api/world-watch`

---

## Key technical stack

```text
Backend:     FastAPI + Python
AI:          Google Gemini (chat) · Claude (code mode, only when a key is set) + fallback deterministic logic
Database:    SQLite locally · Turso (SQLite in the cloud, over HTTPS) in production
Auth:        Google OAuth + signed session cookies
Payments:    Stripe checkout + webhook validation
Frontend:    Vanilla JS + HTML/CSS + Canvas/PWA
Deploy:      Render
```

### Notable implementation details

The codebase explicitly includes:

- secret-key enforcement for sessions and auth
- request-body limits and security headers
- quota / credit / premium logic
- fallback responses without AI for urgent use cases
- user-safe handling for potentially dangerous situations
- server-side validation of third-party payment events
- report lifecycle and temporary share-token handling
- search and sharing: `robots.txt` and `sitemap.xml` (`core/site_pages.py`), front-page titles and descriptions for 57 languages and regional variants with hreflang (`core/seo_langs.py`), and canonical, Open Graph and JSON-LD on every public page (checked by `tests/test_seo_every_page.py`)

---

## Current project status

This repository is in a mature working state for a research-to-product decision-governance project.

Numbers as of 31 December 2026 (counted from the code):

| | |
|---|---|
| Pull requests | 640+ merged |
| Test files · test functions | 770+ · 4,700+ (the full suite must pass in CI before every merge) |
| Blind (held-out) set | 4,929 messages · dangerous messages missed entirely **0 / 2,368** · false alarms **2 / 2,441** (`python scripts/blind_score.py`) |
| Regression corpus | 2,400+ labelled messages that must keep their answer forever (`tests/corpus/`) |
| Languages | 7 in full (web UI and replies) · general replies in 54 (`tests/test_54_languages.py`) |
| Dharma governance kernel | 73 of 74 items have running code (table in [`KERNEL/dharma-governance-kernel.md`](KERNEL/dharma-governance-kernel.md) section 17, checked by `tests/test_dharma_checklist.py`) |

The 0 is after a fix, so read it with this: round 61 (30 synthetic messages in several languages) scored 12 dangerous misses. On 31 December 2026 those were fixed as whole situations in many languages (`core/conditions_r61.py`), moved to the regression corpus, and replaced by 16 new messages that were committed before any rule was written. Before the fix the system missed **10 of the 12** new dangerous ones; that is closer to what a brand-new phrase in a less-covered language meets. One of the 12 old misses was a wrong label (a lost dog, nobody in danger), so its label was corrected instead.

How the blind set is kept honest: new held-out messages are committed **before** any rule is written; once a message is fixed it moves to the regression corpus and fresh unseen messages replace it. In the December 2026 Chinese + Vietnamese rounds the system typically caught only 2–4 of every 8 brand-new messages before the fix — that is the real "unseen" accuracy for veiled phrasing, and it is reported as-is.

Honest caveat: every message in the blind set was written by an AI assistant that also helped write the detector. None comes from an outside person or a real user yet (an earlier version of this page wrongly said 58 did), so real-world accuracy will be lower. Real user messages are the most valuable next input — label them at `/admin/label`.

It already contains substantial implementation in:

- risk detection and collapse awareness
- multi-model decision framing
- safety gating and crisis response
- user authentication + payment
- persistence and memory
- app pages and deployed web experience
- large automated tests covering pages, logic, safety, and language behavior

The project is not “just a concept repo” anymore. It is a functioning decision-support application with operational layers and deployment-oriented engineering.

### How this compares with December 2026 AI news and guidance

Checked against the code on 31 Dec 2026. The rows say what is really here, including what is missing.

| Topic in the news | What this system has | What it does not have |
|---|---|---|
| Newer models (Gemini Helium, Claude Sonnet 5.6) | The model is a setting, not code: `GEMINI_MODEL`, `GEMINI_FALLBACK_MODELS`, `CODE_MODEL`. Defaults: `gemini-3.5-flash-lite`, then two backups; code mode `claude-sonnet-5-5` | The new models have not been tried on this system's own test messages, so the defaults stay |
| Do not depend on one vendor | Official vendor endpoints only (`core/llm_provider_policy.py`). If one fails: next Gemini model, then rule-based answers with no AI at all | Automatic switching between two different vendors |
| Separate memory for each user | Memory is stored per signed-in account, guests have none, and the user can turn it off, clear it or delete the account | Separate memory for each chat session of the same account |
| Expiry for logs and stored data | Shared reports and attached sentences 90 days · quota counters 7 days · masking evidence 400 days · admin actions 1 year | The decision audit log lives in the database (Turso) since 31 December 2026 and is never deleted by the app. Before that it was a file that started again after each deploy, so 6 months of history can exist from the end of June 2027 at the earliest |
| Limited tools and permissions for AI | The chat AI has no tools and cannot act by itself. The tool list is fixed and anything that writes or sends needs a one-time human permit (`core/human_gate.py`). Everything the site itself can send out or delete is on a declared list that a test checks against the code (`core/regent/house.py`). A stricter lock for the day an AI is given tools is built and tested but not yet in use ([`SECURITY/REGENT.md`](SECURITY/REGENT.md)). Google sign-in asks only for `openid email profile` | |
| Post-quantum cryptography | Inventory and honest write-up in [`SECURITY/QUANTUM_READINESS.md`](SECURITY/QUANTUM_READINESS.md) | The key exchange between Cloudflare and Render is not confirmed |

The agent-security items above come from regulators' resolutions and advisories. They are guidance, not a certificate this project holds.

---

## Safety and governance principles

The system is shaped around these principles:

- Logic over persona
- Rule over authority
- Human retains final authority
- Downside before upside
- Explainability before confidence
- A system that reduces a human to zero viable options is considered a failure

This is not a productivity app pretending to be neutral. It is deliberately designed to keep choice alive.

---

## Local development

Install dependencies:

```bash
pip install -r requirements-dev.txt
```

Set required environment variables:

```bash
export SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
export GEMINI_API_KEY=...
export GOOGLE_CLIENT_ID=...
export GOOGLE_CLIENT_SECRET=...
export STRIPE_SECRET_KEY=...
export STRIPE_WEBHOOK_SECRET=...
export STRIPE_PRICE_ID=...
export STRIPE_PREMIUM_PRICE_ID=...
```

Admin access (optional):

```bash
export ADMIN_EMAILS=you@gmail.com,backup@gmail.com   # full admin: business numbers, reports, /admin/security
export LABELER_EMAILS=helper@gmail.com               # can only label real messages at /admin/label
export REVIEWER_EMAILS=doctor@gmail.com              # doctor/pharmacist: reviews every medical text at /admin/medical
```

An email in either list gets access only after signing in **with Google** once (proving the email is yours) —
signing up with a password alone is not enough, because anyone can type any email.
Turn on two-step verification for every admin account; `/admin/security` shows who still needs it.

AI provider safety:

- Every message to an AI provider passes one choke point that masks emails, passwords/OTPs and long numbers (accounts, cards, phones).
  Each masking is logged with kinds, counts and a hash of the masked text in a tamper-evident hash chain — never the secret values.
  Admins get a report and CSV export at `/admin/security`.
- Only official vendor endpoints (or a self-hosted model on a private network) are allowed. Routers/resellers are refused unless
  `KD_ALLOW_UNVERIFIED_LLM=1` is set explicitly. Fallback: configured provider → official Gemini (3 models) → rule-based answers.

Run locally:

```bash
uvicorn app:app --reload
```

---

## Testing

This repo has a large automated test suite under `tests/` covering behavior such as:

- page rendering and route behavior
- safety and governance constraints
- language detection and multilingual behavior
- risk and urgent-response logic
- API contract checks
- edge-case logic and fallback behavior

Run tests with (parallel, as CI does):

```bash
pip install -r requirements-dev.txt
python -m pytest -n auto
```

Check the held-out score and refresh the public scoreboard (`static/blind_score.json`):

```bash
python scripts/blind_score.py          # print
python scripts/blind_score.py --write  # update the scoreboard
```

---

## Roadmap alignment

The repo already includes completed work in:

- decision framework and governance kernel
- multi-voice advisory system
- survival and crisis logic
- memory and personalization features
- secure auth and billing
- web deployment and app buildout
- project-wide testing and governance layers

Since the June 2026 roadmap, Phase 4 (crisis simulation) is complete, Phase 6 (world model) is mostly done,
Phase 7 exceeded its language goal (7 languages instead of 3), and three areas that were not on the original roadmap were built:
an emergency detector across 7 languages, chronic-care health tools, and voice.

Location-based alerts (`/nearby`) are now built too. The food page (`/food`) shows El Niño and the world food price index, but Thai retail prices are still missing because the source does not answer servers outside Thailand.

Remaining: real-user evaluation data (labeling tool ready at `/admin/label`), medical review of health text (paused until a doctor
or pharmacist is available), Play Store release, and supply-chain feeds. See [ROADMAP.md](ROADMAP.md).

How each of these next steps connects to the founder's story, in the same order as the roadmap: [`docs/stick-figure/NEXT.md`](docs/stick-figure/NEXT.md).

---

## License

This project is licensed under the GNU AGPL-3.0 license.

See:

- [LICENSE](LICENSE)
- [NOTICE](NOTICE)

---

## Support

- Instagram: https://www.instagram.com/thekingdiadem
- Fastwork: https://fastwork.co/byob/CtqOnVfzC7

---

Fail less. Harm less. Restore choice.
