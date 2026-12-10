"""core/vajra.py — แกนเดียวของระบบ (วัชระ · TITAN One-Line Canon)

    CHOICE > 0 : NO ACTION        ยังเหลือทางเลือก → ระบบไม่ก้าวก่าย (Silence)
    CHOICE = 0 : MUST ACT         ทางเลือกหมด → ทำเฉพาะขั้นที่คืนทางเลือก แล้วถอย (Minimal)

ที่มา: KERNEL/dhamma-that-runs.md หมวด 5.1 — โอม อา ฮุง = กาย วาจา ใจ ใช้กฎแกนข้อเดียวกันทั้งสามทาง
- ใจ (อ่าน/ประเมิน): core/titan_core.read · core/emptiness_guard (emptiness_check, kernel_check, lyla_axis_check, titan_zero_choice_condition)
- วาจา (คำตอบ): core/kernel_voice.compose ตรวจด้วย core/choice.choices_left ว่าคำตอบยังเหลือทางให้คน
- กาย (การกระทำ): core/emptiness_guard (titan_check, titan_silence_protocol, titan_minimal_intervention)
ทุกจุดเรียก has_choice() จากที่นี่ — เปลี่ยนเกณฑ์ที่เดียว ทั้งสามทางเปลี่ยนตามกัน (tests/test_vajra.py ตรวจ)

ดุจเพชร: ค่าที่อ่านไม่ได้ (None · NaN · ข้อความ) ไม่ทำให้แกนพัง และนับเป็น "ไม่เหลือทาง" เสมอ
— ปลอดภัยไว้ก่อน: ไม่แน่ใจว่ามีทาง = ต้องช่วย ไม่ใช่เงียบ
"""

MIN_CHOICE = 1      # ∀ human : O(human) ≥ 1


def choice(value) -> float:
    """อ่านจำนวนทางเลือก — อ่านไม่ได้ = 0"""
    try:
        x = float(value)
    except (TypeError, ValueError):
        return 0.0
    return x if x == x else 0.0          # NaN → 0


def has_choice(value) -> bool:
    """ยังเหลือทางเลือกอย่างน้อย 1 ทางไหม"""
    return choice(value) >= MIN_CHOICE


def must_act(value) -> bool:
    """ทางเลือกหมด → ต้องลงมือ (น้อยที่สุด)"""
    return not has_choice(value)
