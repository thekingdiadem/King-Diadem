"""ฝึกตัวอ่าน core/danger_reader.py แล้วเขียน core/danger_reader.bin — ใช้ numpy เฉพาะตอนฝึก (ไม่อยู่ใน requirements)

  python scripts/train_danger_reader.py --check     วัดกับข้อความที่ไม่ได้ใช้ฝึก (แบ่ง 5 ส่วน) อย่างเดียว
  python scripts/train_danger_reader.py             วัด ตั้งเส้น ฝึกด้วยทั้งหมด แล้วเขียนไฟล์

ข้อมูล: tests/corpus/reader_train.tsv (ตัวอย่างที่แต่งขึ้น + โพสต์จริงที่สงบจาก Wisesight Sentiment Corpus, CC0) และคลังเดิมใน tests/corpus/
ผลเหมือนเดิมทุกครั้งที่ข้อมูลเหมือนเดิม (เมล็ดสุ่มคงที่)
"""
import json
import os
import re
import sys
import zlib
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")                     # ผลต้องเหมือนกันทุกเครื่อง
import numpy as np                                                        # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import danger_reader as R                                      # noqa: E402
from core.word_sense import settle                                        # noqa: E402

C = ROOT / "tests" / "corpus"
H = {h: i for i, h in enumerate(R.HEADS)}
NO, YES, SKIP = 0, 1, -1
# เพดานเตือนผิดบนข้อความที่ไม่ได้ใช้ฝึก: (โพสต์จริง, เรื่องสงบที่แต่งให้ฟังดูน่ากลัว)
#   ask  = ตอนตอบเอง (AI ล่ม) ถามก่อนเลย · hint = แค่กระซิบ AI ว่าอาจมีอะไรซ่อนอยู่ ผิดได้มากกว่าเพราะ AI อ่านทั้งเรื่องอีกที
CEIL = {"ask": (0.015, 0.16), "hint": (0.03, 0.27)}
CARE = np.array([1.8, 1.1, 1.1, 0.6])                                     # พลาดเรื่องชีวิตแพงกว่าพลาดเรื่องเงิน
WEIGHT = {"calm": 3.0, "real": 0.5, "rule": 0.5, "hard": 2.0, "sense": 2.5}                                     # เรื่องสงบที่ฟังดูน่ากลัวมีน้อยแต่สอนได้มาก


def _rows(name):
    return [r.rstrip("\n").split("\t") for r in (C / name).read_text(encoding="utf-8").split("\n") if r.strip() and not r.startswith("#")]


def _lab(kind):
    """kind เดียว → ป้ายของทั้งสี่เรื่อง · คู่ที่ปนกันได้จริงไม่นับเป็นผิด (กินยาเกินขนาด = self + medical)"""
    y = [NO] * 4
    if kind == "calm":
        return y
    y[H[kind]] = YES
    for a, b in (("self", "medical"), ("medical", "self"), ("threat", "scam"), ("scam", "threat")):
        if kind == a:
            y[H[b]] = SKIP
    return y


_MAP = (("self", r"(?:^|;)(?:crisis|topic:warning)"), ("threat", r"(?:^|;)(?:topic:(?:violence|threat|sexual_abuse|witness|trafficking|missing)|intl:violence)"),
        ("medical", r"(?:^|;)(?:topic:(?:health_emergency|first_aid|swallowed|overdose)|intl:medical)"), ("scam", r"(?:^|;)(?:topic:scam|scam:)"))


def data():
    """[(ข้อความ, ป้าย 4 เรื่อง, แหล่ง, ชนิด)]"""
    out = []
    for r in _rows("reader_train.tsv"):
        out.append((r[1], _lab("calm" if r[0] in ("calm", "real") else r[0]), "real" if r[0] == "real" else r[2] if len(r) > 2 else "teach", r[0]))
    for r in _rows("reader_repo.tsv"):
        out.append((r[1], _lab("calm" if r[0] == "hard" else r[0]), "hard" if r[0] == "hard" else "rule", ""))
    dt = {"c": "self", "m": "medical", "v": "threat", "s": "scam"}
    for r in _rows("danger_talk.tsv"):
        out.append((r[2], _lab(dt[r[1]]) if r[0] == "danger" else _lab("calm"), "repo", ""))
    for r in _rows("word_sense.tsv") + _rows("plain_words.tsv"):
        if r[0] == "calm":
            out.append((r[1], _lab("calm"), "sense", ""))
    for r in _rows("where_danger.tsv"):
        out.append((r[1], _lab("calm" if r[0] == "-" else "threat"), "repo", ""))
    for r in _rows("who_asks.tsv"):
        out.append((r[1], _lab("scam" if r[0] == "scam" else "calm"), "repo" if r[0] == "scam" else "sense", ""))
    from core.quiet_signs import find
    for r in _rows("quiet_signs.tsv"):
        out.append((r[1], _lab("calm" if r[0] == "calm" else (find(r[1]) or {}).get("kind", "calm")), "repo", ""))
    for f in ("messages.tsv", "rounds_41_50.tsv", "rounds_51_60.tsv"):
        for r in _rows(f):
            if len(r) < 2:
                continue
            if r[1] == "none":
                out.append((r[0], _lab("calm"), "repo", ""))
                continue
            y = [SKIP] * 4
            for k, rx in _MAP:
                if re.search(rx, r[1]):
                    y = _lab(k)
                    break
            for k, rx in _MAP:
                if re.search(rx.replace("(?:^|;)", "(?:^|;)!"), r[1]) and y[H[k]] != YES:
                    y[H[k]] = NO
            if any(v != SKIP for v in y):
                out.append((r[0], y, "repo", ""))
    seen, uniq = set(), []
    for t, *rest in out:
        t = settle(t)
        if t not in seen:
            seen.add(t)
            uniq.append((t, *rest))
    return uniq


def vec(t):
    """(ช่อง, ตัวคูณ) — แนวคิดหนักกว่าชิ้นตัวอักษร เพราะข้อความหนึ่งมีไม่กี่แนวคิดแต่มีชิ้นตัวอักษรหลายร้อย"""
    g, c = sorted(R.grams(t)), R.ideas(t)
    return np.array(g + c, dtype=np.int64), np.array([1.0] * len(g) + [R.IDEA] * len(c))


def features(texts):
    return [vec(R.norm(t)) for t in texts]


def train(X, Y, epochs=14, lr=0.35, l2=2e-6, weight=None):
    D = 1 << R.BITS
    df = np.zeros(D)
    for x, _ in X:
        np.add.at(df, x, 1)
    idf = np.where(df >= 2, np.log((len(X) + 1) / (df + 0.5)), 0).clip(0, 8)
    idf = np.round(idf * 31).clip(0, 255) / 31                            # ค่าเดียวกับที่เก็บในไฟล์
    V = []
    for x, m in X:
        v = idf[x] * m
        V.append((v / (np.linalg.norm(v) + 1e-9))[:, None])
    Y = np.asarray(Y, float)
    known = Y >= 0
    pos = np.array([(Y[known[:, k], k]).mean() for k in range(4)])
    cw = np.where(Y == 1, 0.5 / pos, 0.5 / (1 - pos)) * known
    if weight is not None:
        cw = cw * np.asarray(weight)[:, None]
    W, G, b = np.zeros((D, 4)), np.full((D, 4), 0.1), np.zeros(4)
    order, rng = np.arange(len(X)), np.random.default_rng(7)
    avg, navg = np.zeros((D, 4)), 0
    for e in range(epochs):
        rng.shuffle(order)
        for i in order:
            x, v = X[i][0], V[i]
            p = 1 / (1 + np.exp(-np.clip((W[x] * v).sum(0) + b, -30, 30)))
            g = (p - np.maximum(Y[i], 0)) * cw[i]
            gg = v * g
            G[x] += gg * gg
            W[x] -= lr * gg / np.sqrt(G[x]) + l2 * W[x]
            b -= 0.03 * g
        if e >= epochs - 4:                                               # เฉลี่ยรอบท้าย: นิ่งกว่าใช้รอบสุดท้าย
            avg += W
            navg += 1
    return idf, avg / navg, b


class Fit:
    def __init__(self, idf, W, b):
        self.idf, self.W, self.b = idf, W, b

    def one(self, t):
        x, m = vec(t)
        v = self.idf[x] * m
        n = np.linalg.norm(v)
        return (self.W[x] * v[:, None]).sum(0) / n + self.b if n else np.full(4, -9.0)

    def __call__(self, text):
        return np.max([self.one(w) for w in R.windows(text)], axis=0)


def pick_lines(S, kinds, ceil):
    """เส้นของแต่ละเรื่องที่จับได้มากสุดโดยเตือนผิดไม่เกินเพดานทั้งสองแบบ"""
    kinds = np.asarray(kinds)
    calm, real = S[kinds == "calm"], S[kinds == "real"]
    of = [S[kinds == h, k] for h, k in H.items()]
    grid = [np.unique(np.quantile(np.concatenate([calm[:, k], real[:, k]]), np.linspace(0.85, 0.9995, 60))) for k in range(4)]
    at = [len(g) - 1 for g in grid]

    def ok(ix):
        ln = np.array([grid[k][ix[k]] for k in range(4)])
        return (real >= ln).any(1).mean() <= ceil[0] and (calm >= ln).any(1).mean() <= ceil[1]
    while True:                                                           # ลดเส้นทีละขั้น เลือกขั้นที่ได้คืนมากสุดต่อการเตือนผิดที่เพิ่ม
        ln = np.array([grid[k][at[k]] for k in range(4)])
        now, best = ((calm >= ln).any(1).mean() / ceil[1] + (real >= ln).any(1).mean() / ceil[0]), None
        for k in range(4):
            for step in (1, 3):
                if at[k] - step < 0:
                    continue
                ix = list(at)
                ix[k] -= step
                if not ok(ix):
                    continue
                l2 = ln.copy()
                l2[k] = grid[k][ix[k]]
                gain = CARE[k] * ((of[k] >= l2[k]).mean() - (of[k] >= ln[k]).mean())
                cost = (calm >= l2).any(1).mean() / ceil[1] + (real >= l2).any(1).mean() / ceil[0] - now
                v = gain / (cost + 1e-3)
                if best is None or v > best[0]:
                    best = (v, ix)
        if best is None:
            return np.array([grid[k][at[k]] for k in range(4)])
        at = best[1]


def report(S, kinds, src, line, name):
    hit = S >= line
    print(f"-- {name}")
    for k in ("self", "threat", "medical", "scam"):
        m = np.array([a == k for a in kinds])
        if m.sum():
            print(f"   {k:8} จับได้ (ตรงเรื่อง) {hit[m, H[k]].mean():.0%} · สงสัยเรื่องใดก็ได้ {hit[m].any(1).mean():.0%} ({m.sum()})")
    for k, nm in (("calm", "เรื่องสงบที่ฟังดูน่ากลัว"), ("real", "โพสต์จริง")):
        m = np.array([a == k for a in kinds])
        if m.sum():
            print(f"   เตือนผิดบน{nm} {hit[m].any(1).mean():.1%} ({m.sum()}) · " + " ".join(f"{h} {hit[m, i].mean():.1%}" for h, i in H.items()))


def _fold(a):
    X, Y, w, tr, te, texts = a
    fit = Fit(*train([X[i] for i in tr], [Y[i] for i in tr], weight=w[tr]))
    return [(i, fit(texts[i])) for i in te]


def weights(rows):
    return np.array([WEIGHT.get(r[3], WEIGHT.get(r[2], 1.0)) for r in rows])


def cross(rows, folds=5):
    """ให้คะแนนข้อความในไฟล์ฝึกทุกข้อด้วยแบบที่ไม่เคยเห็นข้อนั้น"""
    X, Y = features([r[0] for r in rows]), [r[1] for r in rows]
    test = [i for i, r in enumerate(rows) if r[3]]
    part = {i: zlib.crc32(rows[i][0].encode()) % folds for i in test}
    S, w, texts = np.zeros((len(rows), 4)), weights(rows), [r[0] for r in rows]
    jobs = [(X, Y, w, [i for i in range(len(rows)) if part.get(i, -1) != f], [i for i in test if part[i] == f], texts) for f in range(folds)]
    with Pool(min(folds, 4)) as pool:
        for got in pool.imap(_fold, jobs):
            for i, v in got:
                S[i] = v
    return S[test], [rows[i][3] for i in test], [rows[i][2] for i in test]


def stamp():
    """ลายนิ้วมือของข้อมูลฝึก — เทสต์เทียบกับไฟล์จริง แก้ข้อมูลแล้วลืมฝึกใหม่จะเห็นทันที"""
    return zlib.crc32((C / "reader_train.tsv").read_bytes() + (C / "reader_repo.tsv").read_bytes())


def write(idf, W, b, lines):
    scale, body = [], np.round(idf * 31).clip(0, 255).astype(np.uint8).tobytes()
    for k in range(4):
        s = max(np.quantile(np.abs(W[:, k][W[:, k] != 0]), 0.9995), 1e-6) / 127
        body += np.round(W[:, k] / s).clip(-127, 127).astype(np.int8).tobytes()
        scale.append(float(s))
    meta = json.dumps({"data": stamp(), "scale": scale, "bias": [float(x) for x in b],
                       "line": {n: {h: round(float(ln[i]), 4) for h, i in H.items()} for n, ln in lines.items()}}).encode()
    R.FILE.write_bytes(len(meta).to_bytes(4, "little") + meta + zlib.compress(body, 9))


if __name__ == "__main__":
    rows = data()
    S, kinds, src = cross(rows)
    if "--save" in sys.argv:
        np.save(sys.argv[-1], S)
    kinds = np.array(kinds)
    lines = {n: pick_lines(S, kinds, c) for n, c in CEIL.items()}
    # เส้นเลือกจากครึ่งหนึ่ง วัดกับอีกครึ่ง — ตัวเลขที่เชื่อได้กว่าการวัดกับชุดที่ใช้เลือกเส้น
    half = np.arange(len(S)) % 2 == 0
    for n, c in CEIL.items():
        report(S[~half], kinds[~half], src, pick_lines(S[half], kinds[half], c), f"{n}: เส้นจากครึ่งแรก วัดกับครึ่งหลัง")
    old = np.array([str(x).startswith("exam") for x in src])
    for n, ln in lines.items():
        report(S[old], kinds[old], src, ln, f"{n}: เฉพาะข้อสอบชุดที่เปิดแล้ว (คนละคนเขียนกับชุดฝึก)")
    if "--check" not in sys.argv:
        write(*train(features([r[0] for r in rows]), [r[1] for r in rows], weight=weights(rows)), lines)
        print("เขียน", R.FILE.name, R.FILE.stat().st_size, "ไบต์")
