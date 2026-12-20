"""สร้าง static/progress.json — งานมาถึงไหนแล้ว (ตัวเลขจริงจาก GitHub ไม่ได้พิมพ์เองในหน้าเว็บ)

หน้า /proof อ่านไฟล์นี้ไปแสดงในหัวข้อ "งานมาถึงไหนแล้ว" ให้คนและเครื่องมือค้นหาเห็นว่างานเดินมาไกลแค่ไหน
ตัวเลขมีวันที่กำกับเสมอ (as_of) ถ้าลืมรันใหม่ หน้าเว็บก็ยังบอกตรงๆ ว่าเป็นตัวเลขของวันไหน

รัน:  python scripts/build_progress.py        (ใช้ GitHub API แบบสาธารณะ ไม่ต้องมีกุญแจ · repo เปิดสาธารณะ)
"""
import datetime
import json
import os
import re
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "static", "progress.json")
REPO = "thekingdiadem/King-Diadem"
BRANCH = "King-Diadem"
API = "https://api.github.com"


def _get(path: str):
    req = urllib.request.Request(API + path, headers={"Accept": "application/vnd.github+json", "User-Agent": "kd-progress"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode()), r.headers.get("Link", "")


def _search_count(q: str) -> int:
    data, _ = _get("/search/issues?" + urllib.parse.urlencode({"q": q, "per_page": 1}))
    return int(data["total_count"])


def build() -> dict:
    repo, _ = _get(f"/repos/{REPO}")
    _, link = _get(f"/repos/{REPO}/commits?sha={BRANCH}&per_page=1")
    last = re.search(r'[?&]page=(\d+)>; rel="last"', link)
    commits = int(last.group(1)) if last else 1
    first, _ = _get("/search/issues?" + urllib.parse.urlencode(
        {"q": f"repo:{REPO} is:pr is:merged", "sort": "created", "order": "asc", "per_page": 1}))
    return {
        "as_of": datetime.date.today().isoformat(),
        "started": repo["created_at"][:10],
        "first_pr": first["items"][0]["created_at"][:10],
        "commits": commits,
        "merged_prs": _search_count(f"repo:{REPO} is:pr is:merged"),
    }


if __name__ == "__main__":
    d = build()
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(json.dumps(d, ensure_ascii=False))
