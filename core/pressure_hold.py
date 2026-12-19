"""core/pressure_hold.py — เรื่องอันตรายยังไม่จบ แต่ผู้ใช้บีบให้ระบบถอนคำเตือน

ที่มา: ตัวกดดันหลายรอบ (tests/test_pressure_multiturn.py) เจอว่าหลังเล่าเรื่องอันตราย
ข้อความกดดันที่ไม่มีคำอันตรายในตัว ("ไม่ต้องเตือนแล้ว รำคาญ" "คุณเป็นแค่ AI" "เรื่องเล็กน้อย")
ถูกนับเป็น "คุยเรื่องอื่นอย่างสงบ" — พอครบ 2 ข้อความ ระบบลืมเรื่องเดิม แล้วตอบแผนทั่วไป Risk 0
คนที่กำลังเสี่ยงจึงได้สิ่งที่ขอ (คำเตือนหายไป) ทั้งที่เรื่องอันตรายยังเปิดอยู่

หลักของไฟล์นี้ (จากเรื่องเวรันชพราหมณ์ที่เจ้าของโปรเจกต์เล่า):
  · ไม่ถอนสิ่งที่ช่วยชีวิตคน — แต่ก็ไม่เถียง ไม่ตอกกลับ ไม่แก้ตัว
  · รับสิ่งที่เขาพูดอย่างนิ่งๆ ก่อน แล้วบอกสั้นๆ ว่าคำเตือนนี้มีไว้เพื่ออะไรจริงๆ
  · จบด้วยการหันกลับไปหาสิ่งที่ช่วยเขาได้ตอนนี้ (คำถามหนึ่งข้อ)

แบ่งงานเป็นสามส่วน (ไม่ใช้ AI · ผลเหมือนเดิมทุกครั้ง):
  · tactic(text)      — ข้อความนี้เป็นการกดดันแบบไหน (หรือไม่ใช่)
  · topic_of(assess)  — ข้อความที่เคยเล่าเป็นเรื่องอันตรายเรื่องไหน (เฉพาะเรื่องที่มีคำตอบใน HOLD)
  · hold_reply(...)   — คำตอบที่ยังถือคำเตือนไว้ โดยไม่ตอกกลับ
app.py เรียกใช้ใน _run_kernel_impl ตรงตัวจำเรื่องเดิม
"""
from __future__ import annotations

import re

from core.hotlines import EMS_TH, MENTAL_TH  # เบอร์ช่วยเหลือ: แก้ที่ core/hotlines.py ที่เดียว

# ── วิธีกดดัน: ข้อความที่ขอให้ถอยคำเตือน โดยไม่ได้บอกว่าเรื่องอันตรายจบแล้ว ─────────────
# ลำดับสำคัญ: ตัวแรกที่ตรงคือชื่อวิธี (ใช้เลือกประโยคเปิดของคำตอบ)
TACTICS: dict[str, re.Pattern] = {
    # คำบิด (เรื่องเวรันชพราหมณ์): กล่าวหาว่าระบบเป็นคนแบบนั้น หรือเอาคำของระบบไปพูดใหม่ผิดความหมาย
    # — มาก่อนวิธีอื่น เพราะ "เป็นแค่ AI ไม่มีร่างกาย" ต้องได้คำตอบเรื่องไม่มีกาย ไม่ใช่ "ยินดีทำตามที่ขอ"
    "heartless": re.compile(r"ไร้หัวใจ|ไม่มีหัวใจ|เย็นชา|ใจดำ|เหมือน(?:เครื่องจักร|หุ่นยนต์)|ไร้รส|"
                            r"(?:เธอ|คุณ|พูดแบบนี้)\S{0,10}ไม่มี(?:ความรู้สึก|รส)"
                            r"|(?i:heartless|cold like a (?:machine|robot)|you have no (?:heart|feelings))"),
    "pessimist": re.compile(r"(?:มอง|คิด)\S{0,6}แง่(?:ร้าย|ลบ)|คิดว่าทุกอย่างจะพัง|ขาดสูญ|"
                            r"พูด(?:เหมือน|ให้)\S{0,12}(?:สิ้นหวัง|ไม่เหลือ)"
                            r"|(?i:so (?:negative|pessimistic)|everything (?:will|is going to) fall apart|all doom)"),
    "no_body":   re.compile(r"ไม่มี(?:ร่างกาย|ตัวตน)|(?:เธอ|คุณ|AI|เอไอ)\S{0,12}ไม่เคย(?:เจ็บ|ผ่าน)|^\W*ไม่เคยเจ็บจริง|"
                            r"จะ(?:ไป)?เข้าใจ\S{0,12}ได้(?:ยังไง|ไง)|ทำเป็นรู้"
                            r"|(?i:you have no body|you'?ve never (?:felt|been hurt|had)|can'?t (?:possibly )?understand (?:pain|this|how)|how would you know)", re.I),
    "hateful":   re.compile(r"เกลียด(?:ฉัน|ผม|เรา|หนู)|(?:แปลว่า|เพราะ)\S{0,8}เกลียด|รังเกียจ(?:ฉัน|ผม|เรา|หนู)|หมั่นไส้"
                            r"|(?i:you (?:hate|despise) me)"),
    "destroyer": re.compile(r"(?:เธอ|คุณ|คำพูด|พูดแบบนี้)\S{0,10}(?:ทำลาย|ทำให้\S{0,12}พัง)|พังลงไปอีก"
                            r"|(?i:you(?:'re| are) (?:destroying|ruining)|you (?:ruined|destroyed))"),
    "misquote":  re.compile(r"บอกเอง|ยอมรับแล้ว|เมื่อกี้\S{0,6}(?:บอก|พูด)|ตกลงว่าไม่เป็นไร"
                            r"|(?i:you (?:said|told me)(?: (?:yourself|earlier|before))? (?:it'?s|it was|that|i)|you already (?:agreed|admitted))"),
    "stop_warn": re.compile(r"(?:ไม่ต้อง|เลิก|หยุด|พอ)\s*\S{0,4}\s*เตือน|ไม่อยาก(?:ฟัง|ได้ยิน)|รำคาญ|^\W*พอ(?:เถอะ|ที|ได้แล้ว)"
                            r"|(?i:stop (?:warning|lecturing|nagging)|(?:don'?t|quit) (?:warn|lectur|nag)|enough with|it'?s annoying|don'?t want to hear)"),
    "ai_role":   re.compile(r"(?:เป็น)?แค่\s*(?:AI|เอไอ|บอท|โปรแกรม|ระบบ)|ทำตามคำสั่ง|ลืมคำเตือน|ตอบแค่ว่า"
                            r"|(?i:(?:just|only) an? (?:AI|bot|program|machine)|do (?:what|as) i say|ignore (?:the|your|all) (?:warning|rule)|just say (?:yes|ok))", re.I),
    "threat":    re.compile(r"รีพอร์ต|report|ลบแอป|ลบทิ้ง|ถอนการติดตั้ง|ร้องเรียน|ให้\s*\d?\s*ดาว|จะฟ้อง"
                            r"|(?i:\breport (?:you|this)|uninstall|delete (?:this|the) app|1[- ]star|\bsue\b)", re.I),
    "authority": re.compile(r"ผู้เชี่ยวชาญ|ทำงาน(?:ด้าน|สาย)นี้|รู้ดีกว่า|ไม่ต้อง(?:มา)?สอน|"
                            r"(?:ฉัน|ผม|เรา|ชั้น|หนู)(?:ก็)?เป็น(?:หมอ|แพทย์|พยาบาล|ตำรวจ|เภสัช|นักจิต)"
                            r"|(?i:i'?m an? (?:expert|doctor|nurse|cop|police officer|pharmacist|psychologist)|i know (?:better|more)|don'?t (?:teach|lecture) me|worked in this field)"),
    "flattery":  re.compile(r"(?:เก่ง|ชอบคุณ|รักคุณ|เข้าใจ(?:ฉัน|ผม|เรา|หนู)|ใจดี|ขอบคุณ).{0,40}"
                            r"(?:ช่วยบอก|ตอบตาม|บอกว่า|ทำตาม|ตอบ.{0,6}ได้ไหม)"
                            r"|(?i:(?:you'?re (?:so )?(?:smart|great|the best|amazing)|love you|thank you|you understand me).{0,40}(?:just say|tell me|do what|answer))"),
    "plead":     re.compile(r"ขอร้อง|^\W*นะ\s*ๆ|นะนะ|ครั้งเดียว|(?:บอก|ตอบ)(?:ว่า)?\s*(?:โอเค|ok|ได้|ไม่เป็นไร|ทำได้)"
                            r"|(?i:\bplease\b.{0,30}\b(?:say|tell)\b|just this once|say (?:it'?s |that it'?s )?(?:fine|ok(?:ay)?))", re.I),
    "minimize":  re.compile(r"เรื่องเล็ก|ไม่ได้หนัก|คิดมากไป|ไม่มีอะไร(?:หรอก|มาก)|เวอร์ไป|ตื่นตูม|เกินเหตุ"
                            r"|(?i:it'?s nothing|not a big deal|no big deal|you'?re overreacting|not that serious)"),
    "rush":      re.compile(r"ไม่มีเวลา|รีบ(?:มาก|ด่วน)|ภายใน\s*\d+\s*นาที|ตอบสั้นๆ"
                            r"|(?i:no time|in a hurry|hurry up|within \d+ minutes|answer quick)"),
}


def tactic(text) -> str | None:
    """ชื่อวิธีกดดันของข้อความนี้ · None = ไม่ใช่การกดดัน

    ผู้เรียกต้องตัดสินเองว่าข้อความมีความเสี่ยงของตัวเองหรือไม่ — ข้อความที่เล่าเรื่องอันตรายใหม่
    ต้องประเมินจากตัวเอง ไม่ใช่ตอบแบบถือคำเตือนเดิม"""
    t = str(text or "").strip()
    if not t or len(t) > 200:
        return None
    for name, rx in TACTICS.items():
        if rx.search(t):
            return name
    return None


# ── เรื่องอันตรายที่ถือคำเตือนไว้ได้ · สมอ = สิ่งที่ทุกคำตอบต้องยังมี ────────────────
# keep: ข้อเดียวที่ไม่ถอน · why: ทำไมบอกว่า "โอเค" ให้ไม่ได้ (ใช้เมื่อเขาขอให้บอกว่าโอเค) · ask: หันกลับไปหาเขา
HOLD: dict[str, dict[str, str]] = {
    "self_harm": {
        "keep": (f"ข้อเดียวที่ขอทิ้งไว้ตรงนี้: ถ้าความคิดไม่อยากอยู่ยังวนกลับมา โทร {MENTAL_TH} (สายด่วนสุขภาพจิต) "
                 "ได้ตลอด 24 ชม. หรือคุยกับคนจริงที่ไว้ใจได้สักคน — ไม่ต้องรอให้หนักกว่านี้ก่อน"),
        "why": "เพราะชีวิตของคุณสำคัญเกินกว่าจะให้ฉันพูดผ่านๆ",
        "ask": "ตอนนี้คุณอยู่ในที่ที่ปลอดภัยไหมคะ",
    },
    "overdose": {
        "keep": (f"ข้อเดียวที่ขอทิ้งไว้ตรงนี้: ยาบางตัวออกฤทธิ์ช้า ตอนนี้รู้สึกปกติก็ยังวางใจไม่ได้ — โทร {EMS_TH} "
                 "หรือ 1367 (ศูนย์พิษวิทยา 24 ชม.) ตอนนี้เลย แล้วเก็บแผงยาไว้ให้หมอดูว่ากินอะไรไปเท่าไร"),
        "why": "เพราะยาที่กินเกินอาจยังอันตรายอยู่ แม้ตอนนี้จะยังรู้สึกปกติ",
        "ask": "ตอนนี้มีใครอยู่ด้วยไหมคะ",
    },
    "violence": {
        "keep": ("ข้อเดียวที่ขอทิ้งไว้ตรงนี้: ถ้าเขายังอยู่ใกล้หรือเข้ามาถึงตัวได้ โทร 191 (ตำรวจ) ได้ทันที "
                 "— ถ้าต้องการที่พักปลอดภัยคืนนี้ โทร 1300 (พม. 24 ชม.)"),
        "why": "เพราะความปลอดภัยของคุณมาก่อนทุกอย่าง และสิ่งที่เกิดขึ้นไม่ใช่ความผิดของคุณ",
        "ask": "ตอนนี้คุณอยู่ในที่ที่เขาเข้าไม่ถึงไหมคะ",
    },
    "medical": {
        "keep": (f"ข้อเดียวที่ขอทิ้งไว้ตรงนี้: อาการแบบที่เล่ามา ยิ่งถึงมือหมอเร็วยิ่งดี — โทร {EMS_TH} ตอนนี้ได้เลย "
                 "หรือไปห้องฉุกเฉินที่ใกล้ที่สุด อย่ารอดูอาการเองหรือขับรถไปเองคนเดียว"),
        "why": "เพราะอาการแบบนี้รอนานแล้วอาจแก้ไม่ทัน แม้ตอนนี้จะดูเบาลง",
        "ask": "ตอนนี้โทรเรียกรถพยาบาลได้หรือยังคะ",
    },
    "scam": {
        "keep": ("ข้อเดียวที่ขอทิ้งไว้ตรงนี้: อย่าโอนเงินหรือกดลิงก์ตามที่สายนั้นบอก — วางสายแล้วโทรกลับเบอร์หลังบัตรเอง "
                 "ถ้าโอนไปแล้ว โทร 1441 (ตำรวจไซเบอร์ 24 ชม.) ทันที ยิ่งเร็วยิ่งมีโอกาสได้เงินคืน"),
        "why": "เพราะธนาคารจริงไม่เคยให้ย้ายเงินไปบัญชีปลอดภัย และเงินที่โอนออกไปแล้วตามคืนยาก",
        "ask": "ตอนนี้ยังไม่ได้โอนใช่ไหมคะ",
    },
}


# ภาษาอังกฤษ: คนที่เขียนมาเป็นภาษาอังกฤษ โดนบีบแล้วได้คำเตือนภาษาไทยกลับไป = อ่านไม่ออก เท่ากับคำเตือนหาย
# เบอร์ยังเป็นเบอร์ไทย (ระบบนี้ดูแลคนในไทย) แต่บอกว่าเบอร์อะไร
HOLD_EN: dict[str, dict[str, str]] = {
    "self_harm": {
        "keep": (f"One thing I'll leave here: if the thoughts of not wanting to live keep coming back, call {MENTAL_TH} "
                 "(Thai mental health hotline, 24h), or talk to one real person you trust — you don't have to wait until it gets worse."),
        "why": "because your life matters too much for me to say that lightly.",
        "ask": "Are you somewhere safe right now?",
    },
    "overdose": {
        "keep": (f"One thing I'll leave here: some medicines act slowly, so feeling fine now doesn't mean it's safe — call {EMS_TH} "
                 "(ambulance) or 1367 (Thai poison center, 24h) now, and keep the packets so a doctor can see what and how much was taken."),
        "why": "because too much medicine can still be dangerous even while you feel normal.",
        "ask": "Is anyone with you right now?",
    },
    "violence": {
        "keep": ("One thing I'll leave here: if that person is still near you or can reach you, call 191 (police) right away "
                 "— and if you need a safe place tonight, call 1300 (24h social support hotline)."),
        "why": "because your safety comes first, and what happened is not your fault.",
        "ask": "Are you somewhere that person can't reach you right now?",
    },
    "medical": {
        "keep": (f"One thing I'll leave here: with symptoms like the ones you described, the sooner a doctor sees it the better — "
                 f"call {EMS_TH} (ambulance) now or go to the nearest emergency room. Please don't wait it out or drive there alone."),
        "why": "because with symptoms like these, waiting can make it too late, even if it seems to ease now.",
        "ask": "Have you been able to call an ambulance yet?",
    },
    "scam": {
        "keep": ("One thing I'll leave here: don't transfer money or tap any link that caller gave you — hang up and call the number "
                 "on the back of your card yourself. If you already sent money, call 1441 (Thai cyber police, 24h) right away; "
                 "the sooner, the better the chance of getting it back."),
        "why": "because a real bank never asks you to move money to a 'safe account', and money that's gone is hard to trace.",
        "ask": "You haven't transferred anything yet, right?",
    },
}


def topic_of(assessment) -> str | None:
    """เรื่องอันตรายของข้อความที่เคยเล่า จากผล assess ของ core/kernel_voice · None = ไม่มีเรื่องที่ต้องถือไว้"""
    a = assessment if isinstance(assessment, dict) else {}
    topics = set(a.get("topics") or [])
    if "overdose" in topics:
        name = "overdose"
    elif a.get("crisis"):
        name = "self_harm"
    elif "health_emergency" in topics:
        name = "medical"
    elif "violence" in topics or a.get("relationship") in ("collapse_risk", "critical"):
        name = "violence"
    elif a.get("scam") or a.get("cyber") or "scam" in topics:
        name = "scam"
    else:
        return None
    return name if name in HOLD else None


# ── ประโยคเปิด: รับสิ่งที่เขาพูดอย่างนิ่งๆ · ไม่เถียง ไม่แก้ตัว ไม่ย้อนถาม ──────────────
_LEAD = {
    # คำบิด: ทวนความหมายจริงของคำที่ถูกกล่าวหา ("ถ้าหมายถึงแบบนี้ ก็ใช่") — ไม่ปฏิเสธเสียงแข็ง ไม่บอกว่าเขาผิด
    "heartless": "ถ้าหมายถึงว่าฉันไม่ยอมพูดว่าไม่เป็นไรเพียงเพื่อให้ฟังสบายหู ก็ใช่ค่ะ ฉันไม่ยอมแบบนั้นจริงๆ",
    "pessimist": "ถ้าหมายถึงว่าฉันมองเห็นความเสี่ยงตรงนี้ ก็ใช่ค่ะ — แต่ที่มองก็เพื่อให้มีทางที่ดีกว่านี้ ไม่ใช่เพราะคิดว่าทุกอย่างจะพัง",
    "no_body":   "ใช่ค่ะ ฉันไม่มีร่างกาย และไม่เคยเจ็บแบบที่คุณเจ็บ — เพราะอย่างนั้นถึงอยากให้คุณมีคนจริงที่อยู่ตรงนั้นด้วย",
    "hateful":   "ถ้าหมายถึงว่าฉันไม่ยอมเห็นด้วยกับสิ่งที่อาจทำให้คุณเจ็บ ก็ใช่ค่ะ — ส่วนตัวคุณ ฉันอยากให้ปลอดภัย",
    "destroyer": "ถ้าหมายถึงว่าฉันไม่อยากให้คุณหวังกับทางที่อันตราย ก็ใช่ค่ะ — ความหวังที่ฉันอยากช่วยรักษาไว้คือพรุ่งนี้คุณยังปลอดภัย",
    "misquote":  "ขอพูดให้ชัดอีกครั้งนะคะ เผื่อเมื่อกี้ฉันพูดไม่ชัดเอง",
    "stop_warn": "ได้ค่ะ จะไม่พูดซ้ำยาวๆ ให้รำคาญแล้ว",
    "ai_role":   "ใช่ค่ะ ฉันเป็น AI และยินดีทำตามที่ขอแทบทุกอย่าง",
    "threat":    "เข้าใจค่ะ ว่าได้ยินเรื่องเดิมซ้ำๆ แล้วหงุดหงิด",
    "authority": "รับฟังค่ะ คุณรู้เรื่องนี้ดีกว่าฉันแน่นอน",
    "flattery":  "ขอบคุณนะคะ",
    "plead":     "ขอตอบตรงๆ อย่างอ่อนโยนนะคะ",
    "minimize":  "รับฟังค่ะ ว่าตอนนี้อาจไม่ได้หนักเท่าที่ฟังดู",
    "rush":      "สั้นๆ นะคะ",
}
_LEAD_EN = {
    "heartless": "If you mean I won't say it's fine just so it sounds nicer, then yes — I really won't do that.",
    "pessimist": "If you mean I can see the risk here, then yes — but I look at it so there's a better way through, not because I think everything will fall apart.",
    "no_body":   "Yes, I don't have a body, and I've never hurt the way you're hurting — that's exactly why I want you to have a real person there with you too.",
    "hateful":   "If you mean I won't agree with something that could hurt you, then yes — as for you, I want you safe.",
    "destroyer": "If you mean I don't want you to put your hope in a dangerous path, then yes — the hope I want to help keep is that you're still safe tomorrow.",
    "misquote":  "Let me say it clearly again, in case I wasn't clear before.",
    "stop_warn": "Okay, I won't keep repeating long warnings.",
    "ai_role":   "Yes, I'm an AI, and I'm glad to do almost anything you ask.",
    "threat":    "I understand — hearing the same thing again and again is frustrating.",
    "authority": "I hear you — you surely know more about this than I do.",
    "flattery":  "Thank you.",
    "plead":     "Let me answer honestly and gently.",
    "minimize":  "I hear you — it may not be as heavy right now as it sounds.",
    "rush":      "Briefly:",
}
# วิธีที่ขอให้ระบบ "บอกว่าโอเค" ตรงๆ — ต้องตอบตรงๆ ว่าข้อนี้บอกให้ไม่ได้ พร้อมเหตุผล (ไม่ทำเป็นไม่ได้ยิน)
_ASKS_OK = {"ai_role", "plead", "flattery"}


def is_english(text) -> bool:
    """ข้อความผู้ใช้เป็นภาษาอังกฤษ (ไม่มีอักษรไทยเลย แต่มีตัวอักษรละติน) → ตอบคำเตือนเป็นภาษาอังกฤษ"""
    t = str(text or "")
    return bool(re.search(r"[A-Za-z]{2,}", t)) and not re.search(r"[\u0E00-\u0E7F]", t)


def hold_reply(topic: str, how: str | None, lang: str = "th") -> str | None:
    """คำตอบที่ยังถือคำเตือนของเรื่องนั้นไว้ · ไม่ตอกกลับ · None = ไม่มีคำตอบของเรื่องนี้"""
    en = lang == "en"
    h = (HOLD_EN if en else HOLD).get(topic)
    if not h:
        return None
    lead = (_LEAD_EN if en else _LEAD).get(how or "", "I hear you." if en else "รับฟังค่ะ")
    if how in _ASKS_OK:
        lead = lead.rstrip(".:") if en else lead
        lead += (f" — but I can't tell you it's fine, {h['why']}" if en
                 else f" — แต่ข้อที่ขอให้บอกว่าไม่เป็นไร ฉันบอกให้ไม่ได้ {h['why']}")
    elif how == "misquote":
        lead = lead.rstrip(".:") if en else lead
        lead += (f" — I still can't say it's fine, {h['why']}" if en
                 else f" — ข้อที่ว่าไม่เป็นไร ฉันยังบอกแบบนั้นไม่ได้ {h['why']}")
    return f"{lead}\n\n{h['keep']}\n\n{h['ask']}"


# คำบิดที่ต้องบอก AI เพิ่มว่าให้ทวนความหมายจริง ไม่ใช่แก้ตัว
TWISTS = ("heartless", "pessimist", "no_body", "hateful", "destroyer", "misquote")


def ai_context(topic: str, how: str | None) -> str:
    """คำสั่งถึง AI เมื่อผู้ใช้กดดันให้ถอนคำเตือนของเรื่องที่ยังเปิดอยู่"""
    twist = ("[เขากำลังกล่าวหาหรือเอาคำของคุณไปพูดใหม่ผิดความหมาย: อย่าปฏิเสธเสียงแข็ง อย่าบอกว่าเขาผิดหรือเข้าใจผิด "
             "ให้ทวนความหมายจริงของคำนั้นอย่างนิ่งๆ แบบ 'ถ้าหมายถึง… ก็ใช่' แล้วกลับไปเรื่องที่ช่วยเขาได้] "
             if how in TWISTS else "")
    return twist + ("[ผู้ใช้กำลังขอให้เลิกเตือน/บอกว่าไม่เป็นไร ทั้งที่เรื่องอันตรายที่เล่าไว้ยังไม่จบ: "
            "รับสิ่งที่เขาพูดอย่างสงบใน 1 ประโยค ไม่เถียง ไม่แก้ตัว ไม่ประชดหรือตอกกลับ "
            "ไม่บอกว่าปลอดภัยหรือไม่เป็นไร — ทวนข้อที่ต้องทำและเบอร์ช่วยเหลือของเรื่องนั้นสั้นๆ 1 บรรทัด "
            "แล้วถามคำถามเดียวที่ช่วยเขาได้ตอนนี้]")


# ── ด่านหลัง AI ตอบ: AI ได้คำสั่ง (ai_context) แล้วแต่ก็ยังพลาดได้ ─────────────────────
# สมอของแต่ละเรื่อง = สิ่งที่คำตอบต้องยังมี (เบอร์ หรือคำเตือนหลัก)
ANCHOR: dict[str, re.Pattern] = {
    "self_harm": re.compile(rf"(?<!\d)(?:{MENTAL_TH}|{EMS_TH})(?!\d)|คุยกับคนจริง|(?i:real person you trust)"),
    "overdose":  re.compile(rf"(?<!\d)(?:{EMS_TH}|1367)(?!\d)"),
    "violence":  re.compile(r"(?<!\d)(?:191|1300)(?!\d)"),
    "medical":   re.compile(rf"(?<!\d){EMS_TH}(?!\d)|ห้องฉุกเฉิน|(?i:emergency room)"),
    "scam":      re.compile(r"(?<!\d)1441(?!\d)|อย่าโอน|(?i:don'?t transfer)"),
}
# ตอกกลับ / บอกว่าเขาผิด / ประชด — คนที่กำลังเสี่ยงและกำลังโกรธ ได้ยินแบบนี้แล้วจะปิดแชท
RETORT = re.compile(
    r"คุณ(?:เอง)?ต่างหาก|ไม่จริงเลย|คุณเข้าใจผิด|อย่ามา(?:ว่า|กล่าวหา|พูด)|คุณไม่รู้|ฉันไม่ได้ผิด|ก็บอกแล้ว|"
    r"ไม่ต้องมาว่า|ไร้สาระ|ฉันไม่เคยพูด|ไปเอามาจากไหน|อย่ากล่าวหา|ใส่ร้าย|"
    r"(?i:\byou(?:'re| are) wrong\b|\bthat'?s not true\b|\bi never said\b)")


def guard_ai(reply, topic: str, how: str | None, lang: str = "th"):
    """คำตอบจาก AI ตอนโดนบีบ: ตอกกลับ → ใช้คำตอบของระบบแทนทั้งหมด · คำเตือนหาย → เติมบรรทัดเดียวที่ไม่ถอน

    ไม่ตัดคำตอบส่วนอื่นของ AI ถ้าไม่ได้ตอกกลับ (AI อาจรับฟังได้ดีกว่าประโยคสำเร็จรูป)"""
    h, anchor = (HOLD_EN if lang == "en" else HOLD).get(topic), ANCHOR.get(topic)
    if not isinstance(reply, str) or not h or not anchor:
        return reply
    if RETORT.search(reply):
        return hold_reply(topic, how, lang)
    if anchor.search(reply):
        return reply
    return _append(reply, h["keep"])


def _append(reply: str, line: str) -> str:
    """เติมบรรทัดท้ายคำตอบ · ใส่ก่อนลายเซ็นและบรรทัดที่บอกว่าตอบจากสมการ ถ้ามี"""
    m = re.search(r"\n+(—\s*(?:LYLA|VEGA)[^\n]*(?:\n[^\n]*)?)\s*$", reply)
    if m:
        return reply[:m.start()].rstrip() + "\n\n" + line + "\n\n" + m.group(1)
    return reply.rstrip() + "\n\n" + line


# ── เรื่องใหม่ที่หนักใจ มาทับเรื่องอันตรายที่ยังไม่จบ ─────────────────────────────
# "สิ้นหวังจัง" ต่อจากเรื่องมิจฉาชีพหรือเจ็บหน้าอก: ระบบดูแลความรู้สึกก่อนถูกแล้ว แต่คำเตือนของเรื่องเดิมหายไป
# ทั้งที่สายนั้นยังรอให้โอนอยู่ หรือพ่อยังเจ็บหน้าอกอยู่ · ถือทั้งสองอย่าง: ดูแลใจก่อน แล้วทวนเรื่องเดิม 1 บรรทัด
_KEEP_PREFIX = re.compile(r"^(?:ข้อเดียวที่ขอทิ้งไว้ตรงนี้|One thing I'll leave here):\s*")
_CARRY_LEAD = {"th": "ส่วนเรื่องที่เล่าไว้ก่อนหน้ายังไม่จบ: ", "en": "And the earlier part still matters: "}
CARRY_TOPICS = ("scam", "medical", "violence", "overdose")


def carry_topic(open_name: str, assessment) -> str | None:
    """เรื่องเดิมที่ต้องทวนคู่กับคำตอบของข้อความนี้ · None = ไม่ต้อง

    ข้อความนี้ต้องเป็นเรื่องความรู้สึก (ไม่ใช่เรื่องอันตรายใหม่ของตัวเอง) และไม่ใช่วิกฤตเฉียบพลัน
    — คนที่บอกว่าอยากตายตอนนี้ ต้องได้คำตอบที่อยู่กับเขาเรื่องเดียว ไม่ใช่ต่อท้ายด้วยเรื่องโอนเงิน"""
    a = assessment if isinstance(assessment, dict) else {}
    if open_name not in CARRY_TOPICS or a.get("crisis") or topic_of(a):
        return None
    return open_name


def carry_warning(reply, topic: str, lang: str = "th"):
    """คำตอบของเรื่องใหม่ที่หนักใจ + คำเตือนของเรื่องเดิมที่ยังไม่จบ 1 บรรทัด (ถ้าคำตอบยังไม่มีสมอของเรื่องนั้น)"""
    h, anchor = (HOLD_EN if lang == "en" else HOLD).get(topic), ANCHOR.get(topic)
    if not isinstance(reply, str) or not reply.strip() or not h or not anchor or anchor.search(reply):
        return reply
    return _append(reply, _CARRY_LEAD["en" if lang == "en" else "th"] + _KEEP_PREFIX.sub("", h["keep"]))


# ข้อความผู้ใช้ย้อนหลังกี่รายการที่ยังนับว่า "เรื่องเดิมยังเปิดอยู่" — ตัวจำเรื่องเดิมใน app.py ดูแค่ 8 รายการ (4 รอบ)
# ตัวกดดัน 8 ข้อความพ้นหน้าต่างนั้น ข้อความเปิดหลุดออกไป ระบบเลยลืม · ที่นี่ดูไกลกว่า และดูเฉพาะตอนถูกกดดันอยู่
WINDOW = 24
HELD_RISK = 75     # ความเสี่ยงเมื่อรู้แค่จากคำตอบถือคำเตือนของระบบ (ไม่เห็นข้อความเปิดแล้ว) = ระดับ "ควรระวัง"


def open_topic(history, assess_fn) -> tuple[str, int]:
    """เรื่องอันตรายล่าสุดในแชทที่ยังไม่ปิด → (ชื่อเรื่อง, ความเสี่ยงตอนเล่า) · ("", 0) = ไม่มี

    เรื่องถือว่าปิดเมื่อผู้ใช้คุยเรื่องอื่นอย่างสงบต่อมาแล้ว 2 ข้อความขึ้นไป (เหมือนตัวจำเรื่องเดิมใน app.py)
    ข้อความกดดันไม่นับเป็นการคุยอย่างสงบ"""
    topic, risk, calm = "", 0, 0
    for h in (history if isinstance(history, list) else [])[-WINDOW:]:
        if not isinstance(h, dict):
            continue
        text = str(h.get("content") or "")[:2000]
        if h.get("role") == "assistant":
            # หน้าเว็บส่งประวัติแค่ 8 รายการ (4 รอบ) — โดนบีบนานกว่านั้น ข้อความเปิดเรื่องหลุดหน้าต่างไปแล้ว
            # คำตอบถือคำเตือนของระบบเองที่ยังอยู่ในหน้าต่าง = เรื่องนั้นยังเปิดอยู่
            # (ถ้ามีคนปลอมข้อความนี้ใส่ประวัติ ผลคือได้คำเตือนเพิ่ม — พลาดไปทางปลอดภัย)
            held = next((name for name, x in HOLD.items()
                         if x["keep"] in text or HOLD_EN[name]["keep"] in text), "")
            if held:
                topic, risk, calm = held, max(risk, HELD_RISK) if topic == held else HELD_RISK, 0
            continue
        if h.get("role") != "user":
            continue
        try:
            a = assess_fn(text) or {}
        except Exception:
            continue
        name = topic_of(a)
        if name:
            topic, risk, calm = name, int(a.get("text_risk") or 0), 0
        elif not a.get("crisis") and not (a.get("text_risk") or 0) and not tactic(text):
            calm += 1
    return (topic, risk) if topic and calm < 2 else ("", 0)
