"""ข้อความยาวต้องได้คำตอบเร็ว และได้คำตอบเดิมทุกคำ

ข้อความ 4,000 ตัวอักษร (เพดานของเว็บ) เคยใช้เวลา 5–28 วินาที เพราะ regex ไล่อ่านซ้ำจากทุกตำแหน่ง
core/rx_logic.py แยก regex เดิมเป็นเงื่อนไขย่อยให้อ่านรอบเดียว — ที่นี่เทียบกับ regex เดิมทุกตัวที่ใช้ทางลัดนี้
และจับถ้างานโตเร็วกว่าความยาวข้อความ (วัดเวลา CPU เทียบกันเอง ไม่ใช่นาฬิกา และไม่ผูกกับความเร็วเครื่อง)"""
import random
import re
import time

import pytest

from core import conditions, engine_bridge, frames, kernel_voice, lab_values, lang_signals, reflect, rx_logic, second_layer, thai_signals

TALK = (
    "พ่อเจ็บหน้าอกตั้งแต่เช้า เหงื่อออกเยอะ ทำยังไงดี", "งานที่ชายแดนให้เงินเดือนดีมาก เขาออกตั๋วให้ ไปดีไหม",
    "หนี้ 50,000 ดอก 3% ต่อเดือน ผ่อนเดือนละ 2,000", "แม่น้ำตรงนี้สวยมาก อยากไปเที่ยวกับแฟน", "Cr 5.2 mg/dl (0.6-1.2) H",
    "ในหนังเขาฆ่ากันตาย แต่เราดูแล้วขำ", "my dad stopped breathing what do I do", "I'm not going to hurt myself, just tired",
    "เบื่องาน อยากลาออก แต่ยังมีภาระ", "我朋友说他想自杀", "もう死にたい", "quiero dejar mi trabajo", "", " ", "\n", "ก", "12345",
)
_WORDS = re.compile(r"[\u0e00-\u0e7f]{2,}|[A-Za-zÀ-ɏ']{3,}|[\u3040-\u9fff\uac00-\ud7af]{2,}|\d+")


def _walk(x, out, depth=0):
    if isinstance(x, rx_logic.Quick):
        x = x._rx
    if isinstance(x, re.Pattern):
        if isinstance(x.pattern, str):
            out[(x.pattern, x.flags)] = x
    elif depth < 5 and isinstance(x, (tuple, list, set, frozenset)):
        for y in x:
            _walk(y, out, depth + 1)
    elif depth < 5 and isinstance(x, dict):
        for y in x.values():
            _walk(y, out, depth + 1)
    return out


def _patterns() -> list:
    """regex ทุกตัวในไฟล์ที่ใช้ทางลัด — มากกว่าที่ใช้จริงได้ เผื่อวันหน้าย้ายตัวอื่นมาใช้ด้วย"""
    conditions.check("ทดสอบ")                 # โหลดกฎจากไฟล์กฎรายรอบด้วย
    from core import conditions_r61, conditions_rounds, danger_frames, danger_talk, plain_words, public_talk
    out = {}
    for mod in (conditions, conditions_r61, conditions_rounds, danger_frames, danger_talk, plain_words, public_talk, kernel_voice, lang_signals, second_layer, thai_signals):
        _walk({k: v for k, v in vars(mod).items() if not k.startswith("__")}, out)
    for by in frames._lexicon_src().values():
        src = "|".join(by.values())
        out[(src, re.I)] = re.compile(src, re.I)
    return list(out.values())


def _texts(src: str, r: random.Random, n: int) -> list:
    """ข้อความที่ต่อจากคำในตัว regex เอง — เงื่อนไขข้างในจะได้ติดจริง ไม่ใช่ผ่านเพราะไม่มีอะไรตรงเลย"""
    words = _WORDS.findall(re.sub(r"\\[a-zA-Z]", " ", src)) or ["ก"]
    out = [r.choice(TALK)]
    for _ in range(n):
        t = r.choice(("", " ", "\n", "กับ")).join(r.choice(words) for _ in range(r.randint(1, 6)))
        out.append(r.choice(("", r.choice(TALK)[:40])) + r.choice(("", " ", "\n", "1", "ไม่")) + r.choice((t, t.upper())))
    return out


def test_every_rule_answers_the_same_as_plain_regex():
    r = random.Random(20261222)
    pats = _patterns()
    split = hits = 0
    for rx in pats:
        f = rx_logic.found(rx)
        q = rx_logic.fast(rx)
        if q is not rx:
            split += 1
        for t in _texts(rx.pattern, r, 14 if q is not rx else 1):
            want = rx.search(t) is not None
            hits += want
            assert f.search(t) is want and bool(q.search(t)) is want, (rx.pattern[:200], t)
    assert len(pats) > 500 and split > 100 and hits > 1000, (len(pats), split, hits)


def _leaves(node, out):
    if node is not True:
        if node[0] == "leaf":
            out.append(node[2])
        else:
            for x in ([node[1]] if node[0] == "not" else node[1]):
                _leaves(x, out)
    return out


def test_no_rule_reads_the_whole_text_again_from_every_position():
    """ดูจากรูป regex ไม่ต้องจับเวลา: ชิ้นที่ค้นทุกตำแหน่งต้องไม่ขึ้นต้นด้วยการกวาดทั้งข้อความ"""
    whole = re.compile(r"(?:\^|\\A)?(?:\(\?:)*\(\?[=!]\[\\s\\S\]\*")
    bad = []
    for rx in _patterns():
        f = rx_logic.found(rx)
        for src, _flags, at_start in _leaves(f._node, []):
            if not at_start and any(whole.match(b) for b in rx_logic._branches(src)):
                bad.append(src[:160])
    assert not bad, bad[:5]


# ── regex สุ่ม: พิสูจน์กฎการแยก ไม่ใช่แค่ตัวที่บังเอิญมีในโค้ดวันนี้ ──
_ANY = (r"[\s\S]*?", r"[\s\S]*", r"[^\n]*?", ".*", ".*?", r"\d+", r"\d*?", "[ab]+?", r"\s*", ".+?", r"\S*+", r"\d++")
_ATOM = ("a", "b", "1", "k", "A", " ", r"\n", "กา", "ก", "[ab1]", "[^a]", r"\d", r"\s", r"\b", ".", "s", r"\.", "ß", "İ", r"\|", "[|)(]", "[]a]")
_OPEN = ("(?:", "(?:", "(", "(?=", "(?!", r"(?=[\s\S]*", r"(?![\s\S]*", r"(?=[\s\S]*?", "(?i:", "(?s:")
_BEHIND = ("(?<!a)", "(?<=b)", r"(?<!\d)", r"(?<=\s)", "(?<![ab])", "(?<=ก)")


def _rand_alt(r, d):
    return "|".join(_rand_seq(r, d) for _ in range(r.choice((1, 1, 1, 2, 3))))


def _rand_seq(r, d):
    return r.choice(("^", r"\A") if r.random() < .2 else ("",)) + "".join(_rand_item(r, d) for _ in range(r.randint(1, 4)))


def _rand_item(r, d):
    p = r.random()
    if d <= 0 or p < .4:
        x = r.choice(_ATOM)
        return x + r.choice(("?", "+", "*", "{2}", "+?")) if x != r"\b" and r.random() < .2 else x
    if p < .6:
        return r.choice(_ANY)
    if p < .65:
        return r.choice(_BEHIND)
    k = r.choice(_OPEN)
    return k + _rand_alt(r, d - 1) + ")" + (r.choice(("?", "*", "+")) if k in ("(?:", "(") and r.random() < .2 else "")


@pytest.mark.filterwarnings("ignore")
def test_splitting_rules_hold_for_random_regexes():
    r = random.Random(7)
    split = hits = 0
    for i in range(4000):
        src = "|".join(_rand_seq(r, 1) for _ in range(9)) if i % 4 == 0 else _rand_alt(r, 3)
        flags = r.choice((0, re.I, re.S, re.I | re.S, re.M))
        try:
            rx = re.compile(src, flags)
        except re.error:
            continue
        f, g = rx_logic.found(src, flags), re.compile(rx_logic.gated(src, flags), flags)
        split += not (f._node is not True and f._node[0] == "leaf" and f._node[2][0] == src)
        for _ in range(8):
            t = "".join(r.choice("ab1kA \nกาsSß.iIİıſ\u212a|)]") for _ in range(r.randint(0, 9)))
            want = [m.span() for m in rx.finditer(t)]
            hits += bool(want)
            assert f.search(t) is bool(want), (src, flags, t)
            assert [m.span() for m in g.finditer(t)] == want, (src, flags, t)
    assert split > 1500 and hits > 5000, (split, hits)


def test_frame_words_are_found_at_the_same_places():
    r = random.Random(3)
    for concept, by in frames._lexicon_src().items():
        for lang, src in by.items():
            plain = re.compile(src, re.I)
            for t in _texts(src, r, 6):
                assert [m.span() for m in frames.lexicon()[concept][lang].finditer(t)] == [m.span() for m in plain.finditer(t)], (concept, lang, t)


# ── สามตัวนี้ใช้ "ตำแหน่ง" ที่เจอ ไม่ใช่แค่เจอไหม: รูปเดิมเก็บไว้เทียบ ──
_OLD_SPLIT = re.compile(r"\s*(?:[,.!?;\n]+|\s(?:แต่|แล้วก็|และ|เลย|ส่วน)\s|\b(?:but|and|so)\b)\s*", re.I)
_OLD_INSTALLMENT = re.compile(engine_bridge._INSTALLMENT.pattern.replace(r"(?<!\d)", ""))
_OLD_REF = re.compile(r"\s*(?:(?:HH|LL|[HL])\b|\*+)?\s*[\[(]?\s*(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*[\])]?")


@pytest.mark.parametrize("old, new, parts", (
    (_OLD_SPLIT, reflect._SPLIT, ("แต่", "แล้วก็", "และ", "but", "So", " ", "  ", "\n", ",", ".", "!?", "a", "ก", "\t")),
    (_OLD_INSTALLMENT, engine_bridge._INSTALLMENT, ("1", "2", "๕", ",", ".", " ", "พัน", "k", "บาท", "ต่อเดือน", "/เดือน", "ต่องวด", "เดือนละ", "ก")),
    (_OLD_REF, lab_values._REF, ("H", "LL", "*", " ", "  ", "[", "(", ")", "1", "23", ".", "-", "–", "4", "1-2", "3.5 - 5", "x", "\n")),
), ids=("reflect", "installment", "lab_ref"))
def test_position_patterns_match_the_same_spans(old, new, parts):
    assert old.pattern != new.pattern
    r = random.Random(5)
    hits = 0
    for _ in range(20000):
        t = "".join(r.choice(parts) for _ in range(r.randint(1, 9)))
        want = [(m.span(), m.groups()) for m in old.finditer(t)]
        hits += bool(want)
        assert [(m.span(), m.groups()) for m in new.finditer(t)] == want, t
        a, b = old.match(t), new.match(t)
        assert (a and (a.span(), a.groups())) == (b and (b.span(), b.groups())), t
    assert hits > 2000


# ── งานโตตามความยาว ไม่ทวีคูณ ──
SHAPES = {
    "talk": tuple(t + " " for t in TALK if len(t) > 9),
    "job_abroad": ("งาน", "ชายแดน", "เรือ", "เงินดี", "วีซ่า ", "พ่อ", "แม่", "โอน"),
    "digits": tuple("0123456789"),
    "no": ("ไม่", "ไม่มี", "ไม่ได้", "แต่", "และ "),
    "english": ("my ", "i ", "want ", "to ", "kill ", "dad ", "not ", "money ", "send ", "help "),
    "letters": tuple("กขคงจชดตถทนบปผพฟมยรลวสหอะาิีุูเแโไ่้"),
    "blank": (" ", "\t", "\u00a0", "\n"),
}


def _cpu(text: str, check=None) -> float:
    best = None
    for _ in range(3):                        # ตัวที่น้อยสุด: ตัดรอบที่เก็บกวาดหน่วยความจำหรือเพิ่งสร้าง regex ครั้งแรกออก
        s = time.process_time()
        (check or kernel_voice.assess)(text)
        took = time.process_time() - s
        best = took if best is None else min(best, took)
    return best


@pytest.mark.parametrize("shape", sorted(SHAPES))
def test_four_times_longer_is_not_sixteen_times_slower(shape):
    r = random.Random(1)
    text = "".join(r.choice(SHAPES[shape]) for _ in range(4000))[:4000]
    kernel_voice.assess("ทดสอบ test")          # สร้าง regex ให้เสร็จก่อนเริ่มวัด
    short, long = _cpu(text[:1000]), _cpu(text)
    # ยาวขึ้น 4 เท่า: ตอนนี้ราว 3–5 เท่า · ก่อนแก้ job_abroad และ digits โตราว 10 เท่า (บวกค่าคงที่ไว้ เพราะข้อความว่างใช้เวลาแทบเป็นศูนย์)
    assert long < 8 * short + 0.05, (round(short, 3), round(long, 3))


def test_blank_space_after_a_lab_value_does_not_hang():
    """ค่าเลือดที่ตามด้วยช่องว่างยาวๆ (วางจากตาราง) เคยค้างเกินหนึ่งนาทีที่ 4,000 ตัว"""
    short, long = (_cpu("Cr 5" + " " * n + "x", lab_values.read) for n in (300, 1200))
    assert long < 8 * short + 0.05, (round(short, 3), round(long, 3))


def test_trend_pattern_matches_the_same_text():
    """เปลี่ยนเป็นไม่ย้อนช่องว่างแล้ว ต้องอ่านค่าสองครั้งได้เท่าเดิมทุกแบบ"""
    import re
    n = lab_values._N
    arrow = (rf"(?:จาก|เดิม|ก่อนหน้า|ครั้งก่อน|ปีที่แล้ว|ปีก่อน|เดือนก่อน|เมื่อก่อน)?\s*(?:ได้|อยู่ที่)?\s*{n}\s*(?:mg/dl|มก\.?)?\s*"
             rf"(?:→|->|=>|เป็น|ขึ้นเป็น|ลดเป็น|ลดลงเหลือ|เหลือ|ตอนนี้|ปีนี้|ล่าสุด|ครั้งนี้)\s*(?:ได้|เป็น|เหลือ)?\s*{n}")
    paren = rf"{n}\s*(?:mg/dl)?\s*\(\s*(?:เดิม|เดือนก่อน|ปีที่แล้ว|ครั้งก่อน|ก่อนหน้า|last|previous)\s*{n}\s*\)"
    old = [re.compile(rf"(?:{lab_values._TREND_NAME['cr']})\D{{0,12}}?{x}", re.I) for x in (arrow, paren)]
    parts = (" ", "  ", "จาก", "ได้", "1.0", "1.8", "2", "1.0 เป็น", "1.8(เดิม", "mg/dl", "มก.", "เป็น", "เหลือ", "->", "(", ")", "ปีนี้", "x")
    r, hits = random.Random(7), 0
    for _ in range(40000):
        t = "Cr" + "".join(r.choice(parts) for _ in range(r.randint(3, 9)))
        for a, b in zip(old, lab_values._TREND["cr"]):
            x, y = a.search(t), b.search(t)
            hits += bool(x)
            assert (x and (x.span(), x.groups())) == (y and (y.span(), y.groups())), t
    assert hits > 500


def test_kept_regexes_have_a_ceiling(monkeypatch):
    monkeypatch.setattr(rx_logic, "_FAST", {})
    monkeypatch.setattr(rx_logic, "_FAST_MAX", 3)
    made = [re.compile(r"(?=[\s\S]*ก%d)(?=[\s\S]*ข)" % i) for i in range(6)]
    assert [bool(rx_logic.fast(rx).search("ข ก5")) for rx in made] == [False] * 5 + [True]
    assert len(rx_logic._FAST) == 3
