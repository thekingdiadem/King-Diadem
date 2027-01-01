"""รูปแบบของกฎหนึ่งข้อ (Clause) ที่ rules_clauses.py และ rules_daily.py ใช้ร่วมกัน"""
from __future__ import annotations

import re
from typing import NamedTuple


class Clause(NamedTuple):
    key: str
    back: int
    weight: int
    slow: bool
    actor: str
    th: str
    th_check: str
    en: str
    en_check: str
    rx: re.Pattern
    neg: bool = True                 # มีคำปฏิเสธนำหน้าแล้วไม่นับ
    skip: re.Pattern | None = None
