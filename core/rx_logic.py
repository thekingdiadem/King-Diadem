"""ตรวจ "มีหรือไม่มี" ด้วย regex เดิม แต่ไม่ช้าลงแบบทวีคูณเมื่อข้อความยาว — ผลเท่ากับ bool(re.search(...)) เป๊ะ

กฎหลายข้อเขียนเงื่อนไขซ้อนกันใน regex เดียว เช่น
    ^(?![\\s\\S]*(?:ในหนัง|ข่าว))[\\s\\S]*?(?:ทำร้าย|ขู่)            = มีคำขู่ และไม่มีคำว่าหนัง/ข่าว
    (?=[\\s\\S]*?(?:งาน))(?=[\\s\\S]*?(?:ชายแดน))(?:...)             = มีทั้งงาน และชายแดน และ ...
เครื่อง regex ลองเงื่อนไขทั้งชุดใหม่ที่ "ทุกตำแหน่ง" ของข้อความ — ข้อความ 1,000 ตัวเคยใช้ถึง 78 วินาทีในกฎข้อเดียว
และเว็บรับข้อความได้ 4,000 ตัว ข้อความเดียวจึงทำให้คนอื่นรอทั้งเว็บ

ที่นี่แยก regex เดียวกันนั้นเป็น "และ / หรือ / ไม่" ของชิ้นย่อย แล้วค้นชิ้นละครั้ง ไม่ได้แก้คำที่จับแม้แต่คำเดียว
แยกเฉพาะรูปที่พิสูจน์ได้ว่าความหมายเท่าเดิม นอกนั้นปล่อยเป็น regex เดิมทั้งก้อน:
  · A|B                     → A หรือ B
  · ^(?=X)(?!Y)Z            → X ที่ต้นข้อความ และไม่มี Y ที่ต้นข้อความ และ Z ที่ต้นข้อความ
  · [\\s\\S]*X ที่ต้นข้อความ     → ค้น X ทั้งข้อความ
  · (?=[\\s\\S]*X)(?=[\\s\\S]*Y)  → ถ้าไม่จริงที่ต้นข้อความ ตำแหน่งหลังๆ ก็ไม่จริง จึงดูครั้งเดียวพอ
  · (?![\\s\\S]*X)Y            → หา Y ก่อน แล้วค่อยดู X ตรงนั้น (เดิมดู X ทุกตำแหน่งแม้ไม่มี Y)

ใช้ได้เฉพาะจุดที่ถามแค่ว่าเจอไหม — ถ้าต้องใช้ตำแหน่งหรือข้อความที่จับได้ (group/span/sub) ใช้ re ตามเดิม
tests/test_long_text_speed.py เทียบผลกับ regex เดิม และจับถ้างานโตเร็วกว่าความยาวข้อความ
"""
from __future__ import annotations

import re

_ANY = ("[\\s\\S]*?", "[\\s\\S]*", "[\\S\\s]*?", "[\\S\\s]*")
_ANY_DOT = (".*?", ".*")
_GLOBAL = re.compile(r"\(\?([a-zA-Z]+)\)")
_OPAQUE = re.compile(r"\\[1-9]|\(\?P=|\(\?\(|\(\?#")     # อ้างกลุ่มก่อนหน้า/เงื่อนไข/หมายเหตุ — ไม่แยก
_LETTER = {"i": re.I, "s": re.S, "a": re.A, "u": re.U}


def _group_end(s: str, i: int) -> int:
    """ตำแหน่งหลังวงเล็บปิดที่คู่กับ s[i] == "(" """
    depth = 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            i += 2
            continue
        if c == "[":
            i = _class_end(s, i)
            continue
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ValueError("วงเล็บไม่ครบคู่")


def _class_end(s: str, i: int) -> int:
    i += 1
    if s[i:i + 1] == "^":
        i += 1
    if s[i:i + 1] == "]":                     # "]" ตัวแรกในกลุ่มคือตัวอักษร
        i += 1
    while s[i] != "]":
        i += 2 if s[i] == "\\" else 1
    return i + 1


def _branches(s: str) -> list:
    """แยกที่ | ชั้นนอกสุด"""
    out, start, i = [], 0, 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            i += 2
        elif c == "[":
            i = _class_end(s, i)
        elif c == "(":
            i = _group_end(s, i)
        else:
            if c == "|":
                out.append(s[start:i])
                start = i + 1
            i += 1
    out.append(s[start:])
    return out


def _lead_group(s: str, prefix: str):
    """(เนื้อในวงเล็บ, ส่วนที่เหลือ) ถ้า s ขึ้นต้นด้วยวงเล็บชนิดนี้และไม่มีตัวบอกจำนวนซ้ำตามหลัง"""
    if not s.startswith(prefix):
        return None
    end = _group_end(s, 0)
    if s[end:end + 1] in ("*", "+", "?", "{"):
        return None
    return s[len(prefix):end - 1], s[end:]


def _strip_any(s: str, flags: int):
    """ตัด "อะไรก็ได้" ที่ขึ้นต้นออก — None ถ้าไม่ได้ขึ้นต้นแบบนั้น"""
    for a in _ANY + (_ANY_DOT if flags & re.S else ()):
        if s.startswith(a) and s[len(a):len(a) + 1] not in ("+", "?"):
            return s[len(a):]
    return None


# ── ตัวอักษรแรกที่เป็นไปได้ ──────────────────────────────────────────────────────────────────────────────
# regex ที่มีหลายร้อยคำต่อกันด้วย | และไม่สนตัวพิมพ์เล็กใหญ่ ถูกลองครบทุกคำที่ทุกตัวอักษรของข้อความ
# ใส่ (?=[ตัวอักษรแรกของทุกคำ]) ไว้ข้างหน้า ตัวอักษรที่ไม่มีคำไหนขึ้นต้นด้วยจะถูกข้ามทันที — เป็นเงื่อนไขที่ต้องจริงอยู่แล้ว
# จึงไม่เปลี่ยนทั้งผลว่าเจอไหมและตำแหน่งที่เจอ
def _firsts(items, icase: bool, out: set) -> bool:
    """เก็บตัวอักษรแรกที่เป็นไปได้ลง out · คืน True ถ้าลำดับนี้อาจไม่กินตัวอักษรเลย · ไม่แน่ใจ = ValueError"""
    for op, av in items:
        name = str(op)
        if name in ("AT", "ASSERT", "ASSERT_NOT"):
            continue
        if name == "LITERAL":
            out.add((icase, "\\U%08x" % av))
            return False
        if name == "IN":
            for o, v in av:
                k = str(o)
                if k == "LITERAL":
                    out.add((icase, "\\U%08x" % v))
                elif k == "RANGE":
                    out.add((icase, "\\U%08x-\\U%08x" % v))
                elif k == "CATEGORY" and str(v) in _CATEGORY:
                    out.add((icase, _CATEGORY[str(v)]))
                else:
                    raise ValueError(k)
            return False
        if name == "BRANCH":
            empty = [_firsts(b, icase, out) for b in av[1]]
            if any(empty):
                continue
            return False
        if name == "SUBPATTERN":
            _, add, drop, p = av
            if (add | drop) & ~re.I:
                raise ValueError("flags")
            if _firsts(p, (icase or bool(add & re.I)) and not drop & re.I, out):
                continue
            return False
        if name in ("MAX_REPEAT", "MIN_REPEAT", "POSSESSIVE_REPEAT"):
            if _firsts(av[2], icase, out) or av[0] == 0:
                continue
            return False
        if name == "ATOMIC_GROUP":
            if _firsts(av, icase, out):
                continue
            return False
        raise ValueError(name)
    return True


_CATEGORY = {"CATEGORY_DIGIT": r"\d", "CATEGORY_SPACE": r"\s", "CATEGORY_WORD": r"\w"}


def first_chars(src: str, flags: int):
    """เซตตัวอักษรแรกที่เป็นไปได้ของ regex นี้ — None ถ้าบอกไม่ได้ (จับข้อความว่างได้ ขึ้นต้นด้วยอะไรก็ได้ ฯลฯ)"""
    out: set = set()
    try:
        from re import _parser                # ตัวอ่าน regex ของ Python เอง — ไม่มี/เปลี่ยนรูปในรุ่นหน้า = แค่ไม่ได้ทางลัด
        if flags & (re.X | re.L | re.A) or _firsts(_parser.parse(src, flags), bool(flags & re.I), out):
            return None
    except Exception:
        return None
    return frozenset(out)


def _gate(chars) -> str:
    parts = []
    for icase in (False, True):
        cls = "".join(sorted(c for i, c in chars if i == icase))
        if cls:
            parts.append(("(?i:[%s])" if icase else "(?-i:[%s])") % cls)
    return "(?=" + "|".join(parts) + ")"


def gated(src: str, flags: int = 0) -> str:
    """regex เดิมที่ข้ามตำแหน่งที่ไม่มีทางตรงได้เร็ว — เจอที่เดิม ตำแหน่งเดิม กลุ่มเดิมทุกอย่าง"""
    chars = None if _GLOBAL.match(src) else first_chars(src, flags)
    return _gate(chars) + "(?:" + src + ")" if chars else src


# ── ต้นไม้เงื่อนไข: ("leaf", วิธีค้น) · ("not", x) · ("and", [..]) · ("or", [..]) · True ─────────────────────
def _leaf(src: str, flags: int, at_start: bool):
    rx = re.compile(src, flags)
    return ("leaf", rx.match if at_start else rx.search, (src, flags, at_start))


def _and(xs: list):
    xs = [x for x in xs if x is not True]
    if not xs:
        return True
    # ดูสิ่งที่ต้องมีก่อนสิ่งที่ต้องไม่มี — ข้อความส่วนใหญ่ไม่มีคำที่ต้องมี จบได้เลย
    xs.sort(key=lambda x: x[0] == "not")
    return xs[0] if len(xs) == 1 else ("and", xs)


def _or(xs: list):
    return True if any(x is True for x in xs) else xs[0] if len(xs) == 1 else ("or", xs)


def _flat(s: str) -> str:
    """(?:A)B → AB เมื่อ A ไม่มี | — ให้เห็นเงื่อนไขที่ห่อวงเล็บไว้"""
    while True:
        g = _lead_group(s, "(?:")
        if not g or len(_branches(g[0])) > 1:
            return s
        s = g[0] + g[1]


def _by_first(branches: list, flags: int) -> list:
    """จัดกิ่งที่ขึ้นต้นด้วยตัวอักษรชุดเดียวกันไว้ด้วยกัน แต่ละตำแหน่งจึงลองเฉพาะกิ่งที่เป็นไปได้
    (สลับลำดับกิ่งได้เพราะถามแค่ว่าเจอหรือไม่) · คืนรายการ regex"""
    # ไม่กี่กิ่ง หรือสนตัวพิมพ์เล็กใหญ่ (เครื่อง regex มีทางลัดของมันเองอยู่แล้ว) ไม่คุ้มจัด
    many = len(branches) >= 8 and (flags & re.I or any("(?i" in b for b in branches))
    groups: dict = {}
    rest = []
    for b in branches:
        chars = first_chars(b, flags) if many else None
        groups.setdefault(chars, []).append(b) if chars else rest.append(b)
    out = ["|".join(rest)] if rest else []
    if groups:
        out.append(_gate(frozenset().union(*groups)) + "(?:"
                   + "|".join(_gate(k) + "(?:" + "|".join(v) + ")" for k, v in groups.items()) + ")")
    return out


def _start_alt(src: str, flags: int):
    """alternation นี้ตรงที่ต้นข้อความหรือไม่"""
    return _or([_start(b, flags) for b in _branches(src)])


def _start(s: str, flags: int):
    """ลำดับนี้ (ไม่มี | ชั้นนอก) ตรงที่ต้นข้อความหรือไม่"""
    need = []
    while True:
        s = _flat(s)
        if s.startswith(("^", "\\A")):
            s = s[1 if s[0] == "^" else 2:]
            continue
        g = _lead_group(s, "(?=")
        if g:
            need.append(_start_alt(g[0], flags))
            s = g[1]
            continue
        g = _lead_group(s, "(?!")
        if g:
            x = _start_alt(g[0], flags)
            need.append(("or", []) if x is True else ("not", x))
            s = g[1]
            continue
        break
    if s:
        rest = _strip_any(s, flags)
        g = _lead_group(s, "(?:")
        if rest is not None:
            need.append(_anywhere_alt(rest, flags) if rest else True)
        elif g and not g[1]:
            need.append(_start_alt(g[0], flags))
        else:
            need.append(_leaf(s, flags, True))
    return _and(need)


def _anywhere_alt(src: str, flags: int):
    """มีตำแหน่งไหนที่ alternation นี้ตรงหรือไม่ — กิ่งธรรมดารวมกลับเป็น regex เดียว ไม่ต้องค้นทีละกิ่ง"""
    plain, other = [], []
    for b in _branches(src):
        node = _anywhere(b, flags)
        (plain if isinstance(node, str) else other).append(node)
    return _or([_leaf(x, flags, False) for x in _by_first(plain, flags)] + other)


def _monotone(s: str, flags: int) -> bool:
    """ลำดับที่มีแต่ (?=[\\s\\S]*...) — จริงที่ตำแหน่งไหนก็จริงที่ต้นข้อความด้วย"""
    seen = False
    while s:
        g = _lead_group(s, "(?=")
        if g:
            if not all(_strip_any(b, flags) is not None for b in _branches(g[0])):
                return False
        else:
            g = _lead_group(s, "(?:")
            if not g or not all(_monotone(b, flags) for b in _branches(g[0])):
                return False
        seen, s = True, g[1]
    return seen


def _token_end(s: str) -> int:
    """จบของตัวอักษรหนึ่งตัว (\\d · [0-9,] · .) ที่ต้น s — 0 ถ้าไม่ใช่ (ตัวอักษรธรรมดาไม่นับ ไม่มีใครเขียน "ก+")"""
    if s.startswith("["):
        return _class_end(s, 0)
    if s[:1] == "\\" and s[1:2] in "dswDSW" and s[1:2]:
        return 2
    return 1 if s.startswith(".") else 0


def _short_lead(s: str) -> str:
    """\\d+X → \\dX · [^\\n]*?X → X — ถ้ามีตำแหน่งหนึ่งที่ตรง ก็มีตำแหน่งที่เริ่มจากตัวสุดท้ายของช่วงนั้นที่ตรงด้วย
    (ตัวเลขยาวติดกันพันตัวเคยถูกไล่ใหม่จากทุกหลัก)"""
    e = _token_end(s)
    if e and s[e:e + 1] in ("+", "*") and s[e + 1:e + 2] != "+":
        rest = s[e + 2:] if s[e + 1:e + 2] == "?" else s[e + 1:]
        return s[:e] + rest if s[e] == "+" else _short_lead(rest)
    for prefix in ("(?:", "("):
        g = _lead_group(s, prefix)
        if g and not g[0].startswith("?"):
            return prefix + "|".join(_short_lead(b) for b in _branches(g[0])) + ")" + g[1]
    return s


_ZERO = ("(?!", "(?=", "(?<!", "(?<=")


def _split_checks(s: str):
    """(เงื่อนไขที่ไม่กินตัวอักษรที่ต้น s, ส่วนที่เหลือ) — นับ (?:^|(?<=[.!?])) ด้วย"""
    i = 0
    while True:
        rest = s[i:]
        if rest[:2] in ("\\b", "\\B", "\\A"):
            i += 2
            continue
        if rest[:1] == "^":
            i += 1
            continue
        g = next((g for g in (_lead_group(rest, z) for z in _ZERO) if g), None)
        if not g:
            g = _lead_group(rest, "(?:")
            if not g or any(_split_checks(b)[1] for b in _branches(g[0])):
                return s[:i], rest
        i = len(s) - len(g[1])


def _anywhere(s: str, flags: int):
    """มีตำแหน่งไหนที่ลำดับนี้ตรงหรือไม่ — คืนข้อความ regex ถ้าแยกไม่ได้ (ใช้ค้นทั้งก้อน)"""
    s = _flat(s)
    if s.startswith(("^", "\\A")):            # ไม่มีโหมดหลายบรรทัด (re.M ไม่ถูกแยก) สองตัวนี้จึงแปลว่า "ต้นข้อความ" เหมือนกัน
        return _start(s, flags)
    rest = _strip_any(s, flags)
    if rest is not None:
        return _anywhere_alt(rest, flags) if rest else True
    g = _lead_group(s, "(?:")
    if g and not g[1]:
        return _anywhere_alt(g[0], flags)
    if _monotone(s, flags):
        return _start(s, flags)
    checks, body = _split_checks(s)
    if not checks:
        return _short_lead(s)
    if not body:
        return s
    # (?![\\s\\S]*X)Y → (?=Y)(?![\\s\\S]*X)
    late = "(?=" + body + ")" + checks if "(?!" in checks or "(?=" in checks or checks.count("(?<") > 1 else s
    # ต้นประโยค + [^\\n]*?Y — ถ้าทั้งข้อความไม่มี Y ก็ไม่ต้องไล่จากต้นทุกประโยค
    e = _token_end(body)
    if e and body[e:e + 1] == "*" and body[e + 1:e + 2] != "+":
        key = _short_lead(body)
        if key:
            return _and([_anywhere_alt(key, flags), _leaf(s, flags, False)])
    return late


def _true(node, text: str, seen: dict) -> bool:
    if node is True:
        return True
    kind = node[0]
    if kind == "leaf":
        key = node[2]
        r = seen.get(key)
        if r is None:
            r = seen[key] = node[1](text) is not None
        return r
    if kind == "not":
        return not _true(node[1], text, seen)
    if kind == "and":
        return all(_true(x, text, seen) for x in node[1])
    return any(_true(x, text, seen) for x in node[1])


class Found:
    """ใช้แทน regex ที่คอมไพล์แล้วตรงจุดที่ถามแค่ว่าเจอไหม: .search(text) คืน True/False"""
    __slots__ = ("pattern", "flags", "_node")

    def __init__(self, src: str, flags: int = 0):
        self.pattern = src
        flags = int(flags)
        m = _GLOBAL.match(src)
        while m and all(c in _LETTER for c in m.group(1)):
            for c in m.group(1):
                flags |= _LETTER[c]
            src = src[m.end():]
            m = _GLOBAL.match(src)
        self.flags = flags
        if m or _OPAQUE.search(src) or flags & (re.M | re.X | re.L):
            self._node = _leaf(src, flags, False)
        else:
            self._node = _anywhere_alt(src, flags)

    def search(self, text: str) -> bool:
        return _true(self._node, text, {})

    def __repr__(self):
        return f"Found({self.pattern!r})"


def found(rx, flags: int = 0) -> Found:
    """จาก regex ที่คอมไพล์แล้ว หรือข้อความ regex"""
    return Found(rx.pattern, rx.flags) if isinstance(rx, re.Pattern) else Found(rx, flags)


class Quick:
    """regex เดิมที่ตอบ "ไม่เจอ" ได้เร็ว: ถามแบบแยกเงื่อนไขก่อน ถ้าเจอจึงให้ regex เดิมหาตำแหน่ง — ใช้แทน re.Pattern ได้ทุกคำสั่ง"""
    __slots__ = ("_rx", "_found")

    def __init__(self, src: str, flags: int = 0):
        self._rx = re.compile(src, flags)
        self._found = Found(src, self._rx.flags)

    def search(self, text: str, *span):
        if not span and not self._found.search(text):
            return None
        return self._rx.search(text, *span)

    def __getattr__(self, name):
        return getattr(self._rx, name)

    def __repr__(self):
        return f"Quick({self._rx!r})"


_FAST_MAX = 4096
_FAST: dict = {}                              # id(regex) → (regex, ตัวที่ใช้ค้นแทน) · เก็บ regex ไว้ด้วย id จึงไม่ถูกใช้ซ้ำ


def fast(rx: re.Pattern):
    """ตัวค้นที่ตอบเหมือน rx.search(...) ว่าเจอหรือไม่ — ถ้าแยกเงื่อนไขไม่ได้คืน rx ตัวเดิม

    จำไว้ต่อ regex หนึ่งตัว: เรียกเฉพาะกับ regex ที่ประกาศไว้ในโค้ด (จำนวนคงที่) อย่าเรียกกับ regex ที่สร้างจากข้อความผู้ใช้"""
    kept = _FAST.get(id(rx))
    if kept is None:
        if len(_FAST) >= _FAST_MAX:           # มีใครส่ง regex ที่สร้างสดเข้ามาเรื่อยๆ — ใช้ตัวเดิมไป ไม่ให้หน่วยความจำบวม
            return rx
        f = Found(rx.pattern, rx.flags) if isinstance(rx.pattern, str) else None
        same = f is None or (f._node is not True and f._node[0] == "leaf" and f._node[2][0] == rx.pattern)
        kept = _FAST[id(rx)] = (rx, rx if same else f)
    return kept[1]
