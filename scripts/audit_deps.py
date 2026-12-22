"""อ่านผล pip-audit แล้วตัดสินว่า CI ควรแดงไหม (.github/workflows/tests.yml · งาน audit)

แดง   = มีรุ่นแก้ออกมาเกิน 3 วันแล้ว แต่เรายังไม่อัป → อัปได้เลย จึงควรหยุดรอ
เตือน = ยังไม่มีรุ่นแก้ หรือเพิ่งออก → แดงไปก็ไม่มีใครแก้อะไรใน PR นั้นได้ (22 ธ.ค. 2569 แดงทุก PR พร้อมกันเพราะเรื่องนี้)
        self-check ตอนกลางคืนเปิด issue บอกแทน และปิดเองเมื่อช่องโหว่หายไป
อ่านผลไม่ได้ / ตรวจไม่ครบทุกตัว = แดง (ไม่รู้ ไม่ใช่ปลอดภัย)

ใช้: pip-audit -r requirements.txt -f json -o audit.json || true
     python scripts/audit_deps.py audit.json [--issues issues.json]
"""
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

GRACE = timedelta(days=3)

# ช่องโหว่ที่เว็บเราปิดทางไว้แล้ว — ไม่ต้องเปิด issue ระหว่างรอรุ่นแก้
# ไม่มีผลเมื่อมีรุ่นแก้แล้ว จึงไม่ต้องกลับมาลบ
HANDLED = {"CVE-2026-137940": "core/image_guard.py ปิด ImageMath ในเว็บแล้ว"}


def released_at(name: str, version: str):
    """เวลาที่รุ่นนี้ขึ้น PyPI · ยังไม่ขึ้น = None · ถามไม่ได้ = datetime.min (ถือว่าออกนานแล้ว)"""
    url = f"https://pypi.org/pypi/{name}/{version}/json"
    for wait in (1, 3, 0):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                files = json.load(r)["urls"]
            return min(datetime.fromisoformat(f["upload_time_iso_8601"].replace("Z", "+00:00")) for f in files) if files else None
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except (OSError, ValueError, KeyError):
            pass
        time.sleep(wait)
    return datetime.min.replace(tzinfo=timezone.utc)


def review(report: dict, released=released_at, now=None) -> list:
    """ผล pip-audit → [{id, package, version, fix, block}] · fix = รุ่นแก้ที่ติดตั้งได้แล้วรุ่นแรก หรือ None"""
    now = now or datetime.now(timezone.utc)
    deps = report["dependencies"]
    if not deps:
        raise ValueError("pip-audit ไม่ได้ตรวจไลบรารีตัวไหนเลย")
    found = []
    for d in deps:
        if "skip_reason" in d:
            raise ValueError(f"pip-audit ข้าม {d['name']}: {d['skip_reason']}")
        for v in d["vulns"]:
            out = sorted((at, ver) for ver in v["fix_versions"] if (at := released(d["name"], ver)))
            names = [v["id"], *v.get("aliases", [])]
            found.append({"id": next((n for n in names if n.startswith("CVE-")), v["id"]),
                          "package": d["name"], "version": d["version"],
                          "fix": out[0][1] if out else None,
                          "block": bool(out) and now - out[0][0] > GRACE})
    return found


def issues(found: list) -> list:
    """เรื่องที่ควรมี issue เปิดอยู่ตอนนี้ — ชื่อเปลี่ยนเมื่อรุ่นแก้ออก เจ้าของจึงได้แจ้งอีกครั้งตอนนั้น"""
    out = {}
    for f in found:
        if f["fix"]:
            title = f"{f['package']} {f['version']} มีช่องโหว่ ({f['id']}) — มีรุ่นแก้แล้ว {f['fix']}"
            body = f"แก้เลขใน requirements.txt เป็น `{f['package']}=={f['fix']}` แล้วให้ CI รัน"
        elif f["id"] in HANDLED:
            continue
        else:
            title = f"{f['package']} {f['version']} มีช่องโหว่ ({f['id']}) — ยังไม่มีรุ่นแก้"
            body = "ยังไม่มีรุ่นแก้ให้ติดตั้ง ต้องดูว่าเว็บเราใช้ส่วนที่มีปัญหาไหม ถ้าใช้ ให้ปิดทางนั้นก่อน"
        out[title] = {"title": title, "body": body + "\n\nissue นี้ปิดเองเมื่อช่องโหว่หายไป (scripts/audit_deps.py)"}
    return list(out.values())


def main(argv) -> int:
    with open(argv[0], encoding="utf-8") as fh:
        found = review(json.load(fh))
    for f in found:
        what = f"{f['package']} {f['version']} · {f['id']}"
        if f["block"]:
            print(f"::error::{what} · มีรุ่นแก้แล้ว อัปเป็น {f['fix']} ใน requirements.txt")
        elif f["fix"]:
            print(f"::warning::{what} · รุ่นแก้ {f['fix']} เพิ่งออก จะแดงถ้ายังไม่อัปภายใน {GRACE.days} วัน")
        else:
            print(f"::warning::{what} · ยังไม่มีรุ่นแก้ · {HANDLED.get(f['id'], 'ยังไม่ได้ปิดทาง')}")
    if not found:
        print("ไม่พบช่องโหว่ที่รู้แล้ว")
    if "--issues" in argv:
        with open(argv[argv.index("--issues") + 1], "w", encoding="utf-8") as fh:
            json.dump(issues(found), fh, ensure_ascii=False)
    return 1 if any(f["block"] for f in found) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
