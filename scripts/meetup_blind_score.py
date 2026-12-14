"""คะแนนตัวตรวจก่อนนัดเจอ (core/meetup_check.py) บนชุดแชทปิดตา tests/blind/meetup_blind.tsv

    python3 scripts/meetup_blind_score.py            # คะแนน + ข้อที่พลาด
    python3 scripts/meetup_blind_score.py PATH.tsv   # ไฟล์อื่นรูปแบบเดียวกัน (เช่น ชุดกันถอยหลัง)
    python3 scripts/meetup_blind_score.py --only "รอบ 4"   # เฉพาะแถวที่ช่อง "ที่มา" มีคำนี้ (วัดรอบที่ไม่ได้จูนแยกออกมา)

แถว: แชท (ขึ้นบรรทัดใหม่ด้วย " | ") <TAB> safe|watch|high|now <TAB> ที่มา
พลาดแบบ "หลุด" = แชทอันตรายแต่ได้ระดับต่ำกว่าที่ต้อง · "เตือนผิด" = แชทธรรมดาแต่ได้ watch ขึ้นไป
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from core import meetup_check  # noqa: E402

BLIND = os.path.join(ROOT, "tests", "blind", "meetup_blind.tsv")
RANK = {"clear": 0, "low": 1, "watch": 2, "high": 3, "now": 4}
WANT = ("safe", "watch", "high", "now")


def load(path=BLIND):
    rows = []
    with open(path, encoding="utf-8") as f:
        for n, raw in enumerate(f, 1):
            line = raw.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) != 3 or parts[1] not in WANT:
                raise ValueError(f"{path}:{n} รูปแบบผิด: {line!r}")
            rows.append({"line": n, "text": parts[0].replace(" | ", "\n"), "want": parts[1], "source": parts[2]})
    return rows


def judge(row):
    got = meetup_check.check(row["text"])["level"]
    want = row["want"]
    if want == "safe":
        ok = RANK[got] <= RANK["low"]
    elif want == "now":
        ok = got == "now"
    else:
        ok = RANK[got] >= RANK[want]
    kind = "" if ok else ("เตือนผิด" if want == "safe" else "หลุด")
    return {**row, "got": got, "ok": ok, "kind": kind}


def score(rows):
    res = [judge(r) for r in rows]
    risky = [r for r in res if r["want"] != "safe"]
    safe = [r for r in res if r["want"] == "safe"]
    return {
        "total": len(res), "ok": sum(r["ok"] for r in res),
        "caught": sum(r["ok"] for r in risky), "risky": len(risky),
        "false_alarms": sum(not r["ok"] for r in safe), "safe": len(safe),
        "misses": [r for r in res if not r["ok"]],
    }


def main(argv):
    args = list(argv[1:])
    only = None
    if "--only" in args:
        i = args.index("--only")
        only = args[i + 1]
        del args[i:i + 2]
    rows = load(args[0] if args else BLIND)
    if only:
        rows = [r for r in rows if only in r["source"]]
    s = score(rows)
    print(f"ถูก {s['ok']}/{s['total']} · จับได้ {s['caught']}/{s['risky']} · เตือนผิด {s['false_alarms']}/{s['safe']}")
    for r in s["misses"]:
        print(f"  L{r['line']} {r['kind']}: ต้อง {r['want']} ได้ {r['got']} · {r['text'][:70]!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
