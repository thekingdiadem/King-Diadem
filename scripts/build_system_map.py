"""
scripts/build_system_map.py — สร้างแผนผังระบบ (static/system_map.json) ใหม่จาก repo จริง

แผนผังเดิมเขียนมือ เลยค้างอยู่ที่ commit เก่า: ไฟล์ที่ต่อเข้าระบบแล้วยังขึ้นว่า "วิสัยทัศน์" และไฟล์ใหม่ไม่อยู่ในแผนผัง
สคริปต์นี้เก็บคำอธิบายเดิมไว้ทั้งหมด แล้วคำนวณสิ่งที่วัดได้ใหม่ทุกครั้ง:
  · จำนวนบรรทัด · ไฟล์ที่ย้ายไป legacy/ · ไฟล์ Python ที่ app.py เรียกถึงจริง (boot = โหลดตอนเปิดเซิร์ฟเวอร์, request = โหลดตอนมีข้อความ)
  · เส้นเชื่อม (edges) จากการ import จริง — หน้าจักรวาลใช้วาดเส้นระหว่างชิ้นส่วน

รัน:  SECRET_KEY=x python scripts/build_system_map.py           → เขียนลง static/system_map.json
      SECRET_KEY=x python scripts/build_system_map.py --check   → ไม่เขียน แค่บอกว่าแผนผังตรงกับ repo ไหม (exit 1 ถ้าไม่ตรง)
"""
from __future__ import annotations

import ast
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "static", "index.html")
# ข้อมูลชุดเดียวกันเป็นไฟล์แยก ให้หน้า /architecture โหลดไปวาดแผนที่ไฟล์ทั้งหมด
JSON_OUT = os.path.join(ROOT, "static", "system_map.json")
_MAP_RE = re.compile(r'(<script type="application/json" id="system-map">)(.*?)(</script>)', re.S)

# คำอธิบายของไฟล์ที่ยังไม่เคยอยู่ในแผนผัง: [หมวด, คำอธิบาย, ป้าย]
NEW = {
    "index.html": ["site", "แกลเลอรีจักรวาล — กางงานภาพทุกชิ้นใน static/ ให้ดูและกดเล่นได้ (หน้าแรกของ GitHub Pages)", "✦ แกลเลอรี"],
    "CANON_TH.md": ["docs", "ธรรมนูญ SYSTEM CANON ฉบับภาษาไทยตัวเต็มของผู้ก่อตั้ง (มาตรา 0–15)", "🜂 canon ไทย"],
    "legacy/README.md": ["docs", "อธิบายโฟลเดอร์ legacy/ — โค้ดที่ยังไม่มีใครเรียกใช้ และวิธีย้ายกลับ", "▤ legacy"],
    "scripts/__init__.py": ["pkg", "ทำให้ scripts เป็น package (เทสต์ import สคริปต์ได้)", "□ scripts"],
    "scripts/eval_corpus.py": ["tests", "ให้คะแนนตัวตรวจจับด้วยชุดข้อความทดสอบกลาง", "✓ corpus"],
    "scripts/stress_test.py": ["tests", "ทดสอบหนัก: ดัดแปลงข้อความเป็นแสน ตรวจไม่ล้ม · ไม่เกิน 3 ทาง · คงเส้นคงวา", "⚡ stress"],
    "scripts/build_system_map.py": ["config", "สร้างแผนผังระบบในหน้าเว็บใหม่จาก repo จริง", "⌘ แผนผัง"],
    "static/i18n.js": ["web", "ข้อความหน้าเว็บหลายภาษา", "文 i18n"],
    "core/vega_kernels.py": ["request", "VEGA Human DriftZero Kernel 14 ประตู (K1–K14): อ่านสัญญาณจากข้อความ แล้วให้ VEGA ถามคำถามของประตูที่ติด", "◆ 14 gates"],
    "core/history_export.py": ["request", "ส่งออกประวัติการปรึกษาของบัญชี: ไฟล์ข้อความ (ดาวน์โหลด) และส่งเข้าอีเมลของบัญชีนั้นผ่าน SMTP", "✉ history"],
    "static/system_map.json": ["web", "ข้อมูลแผนผังระบบ (ไฟล์ · หมวด · เส้นเชื่อม) ที่หน้า /architecture โหลดไปวาด — สร้างจาก scripts/build_system_map.py", "⌘ map.json"],
    "static/earth/README.md": ["docs", "ที่มาและสัญญาอนุญาตของภาพโลกหน้าแรก (NASA · สาธารณสมบัติ)", "🜨 earth"],
    "static/earth/day.jpg": ["web", "ภาพโลกกลางวัน NASA Blue Marble 2048×1024 — ประเทศตรงตำแหน่งจริง", "🜨 day"],
    "static/earth/lights.jpg": ["web", "ไฟเมืองกลางคืน NASA Earth at Night — สกัดเฉพาะแสงเมือง", "✺ lights"],
    "static/earth/clouds.jpg": ["web", "เมฆทั้งโลก 2048×1024 — ลอยช้ากว่าพื้นโลกเล็กน้อย", "☁ clouds"],
    "tests/corpus/messages.tsv": ["tests", "ชุดข้อความทดสอบกลาง — ข้อความจริงพร้อมสิ่งที่ระบบควรตอบ", "☰ corpus"],
}
_LIVE_FROM = ("vision", "legacy", "dormant", "broken")


# ไฟล์/โฟลเดอร์ที่ไม่ใช่โค้ดของ repo — ใช้ตอนเครื่องไม่มี git (เช่นบนเซิร์ฟเวอร์ที่ deploy แล้ว)
_SKIP_DIRS = {".git", "__pycache__", "data", "node_modules", ".venv", "venv", ".pytest_cache", ".mypy_cache"}
_SKIP_EXT = (".pyc", ".db", ".sqlite", ".sqlite3", ".log")


def tracked() -> list[str]:
    try:
        # -z: ชื่อไฟล์ภาษาไทยมาตรงตัว (ไม่ -z git จะใส่เครื่องหมายคำพูดและรหัส \340\270... แทน)
        out = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT, text=True, encoding="utf-8",
                                      stderr=subprocess.DEVNULL).split("\0")
        files = [f for f in out if f and "__pycache__" not in f]
        if files:
            return files
    except (OSError, subprocess.CalledProcessError):
        pass
    # ไม่มี git: เดินโฟลเดอร์เอง ตัดข้อมูลตอนรัน/แคชทิ้ง — เรียงแบบเดียวกับ git ls-files
    files = []
    for d, dirs, names in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in _SKIP_DIRS]
        for n in names:
            if not n.endswith(_SKIP_EXT):
                files.append(os.path.relpath(os.path.join(d, n), ROOT).replace(os.sep, "/"))
    return sorted(files, key=lambda f: f.encode("utf-8"))


def head_commit(fallback: str = "") -> str:
    """commit ที่กำลังรันอยู่: Render บอกผ่าน RENDER_GIT_COMMIT · เครื่องที่มี git ถาม git · ไม่มีทั้งคู่ใช้ค่าเดิม"""
    env = os.environ.get("RENDER_GIT_COMMIT", "").strip()
    if env:
        return env[:7]
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True,
                                       stderr=subprocess.DEVNULL).strip() or fallback
    except (OSError, subprocess.CalledProcessError):
        return fallback


def embedded() -> dict:
    """แผนผังชุดล่าสุดใน static/system_map.json (คำอธิบายไฟล์ทั้งหมดเก็บไว้ที่นี่)
    เดิมฝังไว้ใน static/index.html ด้วย ~330KB — ย้ายออกให้หน้าแรกเบา หน้าเว็บโหลดไฟล์นี้ตามหลังเอง"""
    try:
        with open(JSON_OUT, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"commit": "", "files": [], "edges": []}


def line_count(path: str) -> int:
    try:
        with open(os.path.join(ROOT, path), "rb") as f:
            return f.read().count(b"\n")
    except OSError:
        return 0


def module_map(files: list[str]) -> dict[str, str]:
    m = {}
    for f in files:
        if f.endswith(".py") and not f.startswith("legacy/"):
            name = f[:-3].replace("/", ".")
            m[name[:-9] if name.endswith(".__init__") else name] = f
    return m


def imports_of(path: str, mods: dict[str, str]) -> set[str]:
    """ไฟล์ใน repo ที่ path import ถึง — รวมการโหลดด้วยชื่อ (importlib / _try_import("ENGINE.x", ...))"""
    try:
        tree = ast.parse(open(os.path.join(ROOT, path), encoding="utf-8").read())
    except (OSError, SyntaxError):
        return set()
    pkg = path[:-3].replace("/", ".").rsplit(".", 1)[0] if "/" in path else ""
    names = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            names.update(a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom):
            base = n.module or ""
            if n.level:
                parts = pkg.split(".") if pkg else []
                base = ".".join(parts[:len(parts) - (n.level - 1)] + ([base] if base else []))
            names.add(base)
            names.update(base + "." + a.name for a in n.names)
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value in mods:
            names.add(n.value)
    hit = set()
    for name in names:
        parts = name.split(".")
        for i in range(1, len(parts) + 1):
            k = ".".join(parts[:i])
            if k in mods and mods[k] != path:
                hit.add(mods[k])
    return hit


def reachable(start: str, mods: dict[str, str]) -> tuple[set[str], list[tuple[str, str]]]:
    seen, edges, stack = set(), [], [start]
    while stack:
        f = stack.pop()
        if f in seen:
            continue
        seen.add(f)
        for g in sorted(imports_of(f, mods)):
            edges.append((f, g))
            stack.append(g)
    return seen, edges


def boot_modules(mods: dict[str, str], loaded=None) -> set[str]:
    """ไฟล์ที่ถูกโหลดทันทีตอน import app (เปิดเซิร์ฟเวอร์)
    loaded = ชื่อโมดูลที่โหลดแล้ว — เซิร์ฟเวอร์ส่ง sys.modules ของตัวเองมาได้เลย ไม่ต้องเปิดแอปอีกตัว (ประหยัดแรม)"""
    if loaded is not None:
        return {mods[m] for m in loaded if m in mods}
    code = ("import sys, json; sys.path.insert(0, %r); import app; "
            "print(json.dumps(sorted(m for m in sys.modules)))") % ROOT
    env = {**os.environ, "SECRET_KEY": os.environ.get("SECRET_KEY") or "x" * 40,
           "DB_PATH": os.environ.get("DB_PATH") or os.path.join("/tmp", "kd_map.db")}
    try:
        out = subprocess.check_output([sys.executable, "-c", code], cwd=ROOT, env=env, text=True,
                                      stderr=subprocess.DEVNULL)
        loaded = json.loads(out.strip().splitlines()[-1])
    except Exception:
        return set()
    return {mods[m] for m in loaded if m in mods}


def static_refs(files: list[str]) -> set[str]:
    """ชื่อไฟล์ที่หน้า HTML ใน static/ โหลดผ่าน <script src> / <link href> หรือตั้ง .src ด้วย JS"""
    refs = set()
    for f in files:
        if f.startswith("static/") and f.endswith(".html"):
            html = open(os.path.join(ROOT, f), encoding="utf-8").read()
            html = _MAP_RE.sub("", html)          # ไม่นับชื่อไฟล์ที่อยู่ในข้อมูลแผนผังเอง
            refs.update(os.path.basename(m) for m in re.findall(r'(?:src|href)="([^"#?]+\.(?:js|css))"', html))
            # โหลดด้วย JS: s.src = '/static/galaxy_scene.js' (หน้า The Universe โหลดฉากแบบนี้)
            refs.update(os.path.basename(m) for m in re.findall(r"\.(?:src|href)\s*=\s*['\"]([^'\"#?]+\.(?:js|css))['\"]", html))
        # สคริปต์ที่โหลดสคริปต์อื่นต่อ (universe_sky.js → sky_astro.js) — เดิมไม่นับ ไฟล์ปลายทางเลยขึ้นว่า "ไม่มีหน้าไหนโหลด"
        elif f.startswith("static/") and f.endswith(".js"):
            js = open(os.path.join(ROOT, f), encoding="utf-8").read()
            refs.update(os.path.basename(m) for m in re.findall(r"\.(?:src|href)\s*=\s*['\"]([^'\"#?]+\.(?:js|css))['\"]", js))
    return refs


def gallery_refs() -> set[str]:
    """ไฟล์ใน static/ ที่หน้าแกลเลอรี index.html (ราก — GitHub Pages) โหลดผ่าน scripts: ['static/x.js'] ของแต่ละช่อง
    เดิมไม่นับ ไฟล์พวกนี้จึงขึ้นว่า "รุ่นเก่า ไม่มีหน้าไหนโหลด" ทั้งที่แกลเลอรีกดเล่นได้อยู่"""
    try:
        html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    except OSError:
        return set()
    out = set()
    for block in re.findall(r"scripts:\s*\[([^\]]*)\]", html):
        out.update(re.findall(r"['\"](static/[\w./-]+\.(?:js|css))['\"]", block))
    return out


def asset_refs(files: list[str]) -> set[str]:
    """ไฟล์ใน static/ ที่หน้าเว็บ · CSS · manifest · app.py อ้างถึงด้วย path /static/... หรือ static/..."""
    text = ""
    for f in files:
        # ไม่อ่านไฟล์ .js — JS รุ่นเก่าที่ไม่มีใครโหลดอ้างถึงกันเอง จะทำให้ดูเหมือนถูกใช้งาน
        if f in ("app.py", "static/manifest.json") or (f.startswith("static/") and f.endswith((".html", ".css"))):
            try:
                src = open(os.path.join(ROOT, f), encoding="utf-8").read()
            except (OSError, UnicodeDecodeError):
                continue
            if f == "app.py":   # นับเฉพาะสตริงในโค้ด ไม่นับคอมเมนต์ที่เล่าถึงไฟล์เก่า
                src = "\n".join(n.value for n in ast.walk(ast.parse(src))
                                 if isinstance(n, ast.Constant) and isinstance(n.value, str))
            text += src + "\n"
    text = _MAP_RE.sub("", text)
    out = {"static/" + m for m in re.findall(r"/?static/([\w./-]+\.\w+)", text)}
    # ภาพโลกและข้อมูลเมือง (static/earth/) โหลดจาก JS ที่หน้าเว็บใช้จริง ด้วยชื่อที่ประกอบตอนรัน
    # ('earth/' + file, 'cities_t' + n + '.json') — เดิมขึ้นว่าเป็นไฟล์ตั้งค่า ทั้งที่หน้าโลกโหลดทุกครั้ง
    live_js = static_refs(files)
    for f in files:
        if f.startswith("static/") and f.endswith(".js") and os.path.basename(f) in live_js:
            src = open(os.path.join(ROOT, f), encoding="utf-8").read()
            if "earth/" in src:
                out |= {g for g in files if g.startswith("static/earth/") and not g.endswith(".md")}
            # ชุดภาษาหน้าเว็บ (static/i18n/zh.js …) i18n.js โหลดเมื่อผู้ใช้เลือกภาษา ด้วย 'i18n/' + lang + '.js'
            if "'i18n/'" in src:
                out |= {g for g in files if g.startswith("static/i18n/") and g.endswith(".js")}
            # แผ่นฟ้า Gaia (static/sky/gaia/t<n>.bin) หน้าดูดาวโหลดเฉพาะแผ่นที่อยู่ในจอ ด้วย 'gaia/t' + k + '.bin'
            if "/static/sky/gaia/t'" in src:
                out |= {g for g in files if g.startswith("static/sky/gaia/")}
            # ไลบรารีที่เก็บไว้ใน static/vendor/ โหลดด้วย BASE + ชื่อไฟล์ (เช่น MapLibre ใน city_map.js)
            for d in re.findall(r"/static/(vendor/[\w.-]+/)", src):
                out |= {g for g in files if g.startswith("static/" + d) and not g.endswith((".md", ".txt"))}
    return out


def web_edges(files: list[str]) -> list[tuple[str, str]]:
    """เส้น "ส่งให้/โหลด" ฝั่งเว็บ: app.py → หน้า HTML ที่ส่งด้วย FileResponse · หน้า HTML → JS/CSS ที่หน้าโหลด"""
    static_by_name = {}
    for f in files:
        if f.startswith("static/") and f.endswith((".js", ".css")):
            static_by_name.setdefault(os.path.basename(f), f)
    out = []
    app_src = open(os.path.join(ROOT, "app.py"), encoding="utf-8").read()
    pages = set(re.findall(r'"(static/[\w./-]+\.html)"', app_src))
    pages |= {"static/" + n for n in re.findall(r'"static",\s*"([\w.-]+\.html)"', app_src)}   # os.path.join(..., "static", "x.html")
    for page in sorted(pages):
        if page in files:
            out.append(("app.py", page))
    for f in files:
        if f.startswith("static/") and f.endswith(".html"):
            html = _MAP_RE.sub("", open(os.path.join(ROOT, f), encoding="utf-8").read())
            names = re.findall(r'(?:src|href)="([^"#?]+\.(?:js|css))"', html)
            names += re.findall(r"\.(?:src|href)\s*=\s*['\"]([^'\"#?]+\.(?:js|css))['\"]", html)
            for n in sorted(set(os.path.basename(x) for x in names)):
                if n in static_by_name:
                    out.append((f, static_by_name[n]))
    return out


# สตริงที่ต่อ path เป็นท่อน: ROOT / "static" / "x.js" · os.path.join(ROOT, "static", "x.html") → "static/x.js"
_JOIN_RE = re.compile(r"""['"]\s*(?:/|,)\s*['"]""")
_TEXT_EXT = (".py", ".js", ".html", ".css", ".md", ".yml", ".yaml", ".ini", ".toml", ".txt", ".cfg", ".sh")
_GENERIC = {"README.md", "__init__.py", "index.html", "LICENSE.txt", "manifest.json"}


def _web(f: str) -> bool:
    return f.endswith((".html", ".js", ".css")) or f.endswith("manifest.json")


# คำในข้อความ/ในชื่อไฟล์ ตัดด้วยขอบเดียวกับที่ ref_edges ใช้ค้น ((?<![\w-]) … (?![\w-]))
_WORD_RE = re.compile(r"[\w-]+")


def _by_word(files: list[str]) -> tuple[dict[str, list[str]], list[str]]:
    """คำในชื่อไฟล์ → ไฟล์ที่ต้องตรวจเมื่อเจอคำนั้น (เลือกคำที่ซ้ำกับไฟล์อื่นน้อยที่สุด) · และไฟล์ที่ชื่อไม่มีคำเลย
    ไฟล์จะถูกอ้างถึงได้ก็ต่อเมื่อทุกคำในชื่ออยู่ในข้อความครบ จึงข้ามไฟล์ที่คำไม่อยู่ได้โดยไม่พลาดเส้นไหน"""
    words = {f: set(_WORD_RE.findall(os.path.basename(f))) for f in files}
    n: dict[str, int] = {}
    for ws in words.values():
        for w in ws:
            n[w] = n.get(w, 0) + 1
    by: dict[str, list[str]] = {}
    bare = []
    for f, ws in words.items():
        if ws:
            by.setdefault(min(ws, key=lambda w: (n[w], w)), []).append(f)
        else:
            bare.append(f)
    return by, bare


def ref_edges(files: list[str], mods: dict[str, str], live: set[str]) -> set[tuple[str, str, int]]:
    """เส้นจากการอ้างถึงกันจริงในเนื้อไฟล์ — เดิมแผนผังนับแค่ import จาก app.py กับหน้าเว็บโหลด JS/CSS
    ไฟล์กว่าสองในสามจึงลอยเดี่ยวไม่มีเส้นต่อ ทั้งที่เทสต์ทดสอบมัน สคริปต์สร้างมัน หรือหน้าเว็บโหลดมันอยู่

    kind: 0 = import ของ Python · 1 = หน้าเว็บโหลด/ส่ง · 2 = ทดสอบ / สร้าง / ตั้งค่า / เอกสารอ้างถึง"""
    fs = set(files)
    base_n: dict[str, int] = {}
    for f in files:
        base_n[os.path.basename(f)] = base_n.get(os.path.basename(f), 0) + 1
    by_word, bare = _by_word(files)
    out: set[tuple[str, str, int]] = set()
    for src in files:
        if src.endswith(".py") and src not in live:      # import จากเทสต์ = "ทดสอบ" (2) · สคริปต์ = import (0) — ไฟล์ที่ app.py ถึงนับไว้แล้ว
            out |= {(src, g, 2 if src.startswith("tests/") else 0) for g in imports_of(src, mods)}
        if not (src.endswith(_TEXT_EXT) or src.endswith("manifest.json")) or src.startswith(("static/vendor/", "static/earth/")):
            continue
        try:
            txt = open(os.path.join(ROOT, src), encoding="utf-8").read()
        except (OSError, UnicodeDecodeError):
            continue
        txt = _JOIN_RE.sub("/", _MAP_RE.sub("", txt))       # ไม่นับชื่อไฟล์ในข้อมูลแผนผังเอง
        web = _web(src) or (src in live and src.endswith(".py"))
        # เดิมค้นชื่อทุกไฟล์ในเนื้อทุกไฟล์ (ล้านกว่าคู่) กิน CPU เกือบทั้งหมดของแผนผัง — บนเซิร์ฟเวอร์จริงนานเกือบ 2 นาที
        # และแย่งแรงกับคนแรกที่ถามหลังอัปเดต ตอนนี้ตรวจเฉพาะไฟล์ที่คำในชื่อโผล่ในข้อความจริง เส้นที่ได้เท่าเดิมทุกเส้น
        for tgt in bare + [t for w in set(_WORD_RE.findall(txt)) & by_word.keys() for t in by_word[w]]:
            if tgt == src:
                continue
            b = os.path.basename(tgt)
            hit = tgt in txt and re.search(r"(?<![\w-])" + re.escape(tgt) + r"(?![\w-])", txt)
            if not hit and base_n[b] == 1 and b not in _GENERIC and b in txt:
                hit = re.search(r"(?<![\w.-])" + re.escape(b) + r"(?![\w-])", txt)
            if hit:
                kind = 1 if web and (tgt.startswith("static/") or _web(tgt)) and not src.endswith(".md") else 2
                out.add((src, tgt, kind))
        if src.startswith("static/") and src.endswith(".js"):
            # ชื่อที่ประกอบตอนรัน: 'earth/' + name + '.jpg', 'cities_t' + n + '.json' (ลูกโลก/แผนที่เมือง)
            if "earth/" in txt:
                for g in fs:
                    if g.startswith("static/earth/") and not g.endswith(".md"):
                        stem = re.sub(r"(_4k|\d+)$", "", os.path.splitext(os.path.basename(g))[0])
                        if re.search(r"['\"/]" + re.escape(stem), txt):
                            out.add((src, g, 1))
            if "'i18n/'" in txt:
                out |= {(src, g, 1) for g in fs if g.startswith("static/i18n/") and g.endswith(".js")}
            if "/static/sky/gaia/t'" in txt:
                out |= {(src, g, 1) for g in fs if g.startswith("static/sky/gaia/")}
            for d in re.findall(r"/static/(vendor/[\w.-]+/)", txt):
                out |= {(src, g, 1) for g in fs if g.startswith("static/" + d) and not g.endswith((".md", ".txt"))}
    # pytest โหลด tests/conftest.py ให้ทุกเทสต์เอง (fixture autouse) และ pytest.ini ชี้ให้ pytest มาที่ tests/
    if "tests/conftest.py" in fs:
        out |= {(f, "tests/conftest.py", 2) for f in fs if f.startswith("tests/test_") and f.endswith(".py")}
        if "pytest.ini" in fs:
            out.add(("pytest.ini", "tests/conftest.py", 2))
    return out


def build(old: dict, loaded=None) -> dict:
    files = tracked()
    mods = module_map(files)
    live, edges = reachable("app.py", mods)
    boot = boot_modules(mods, loaded)
    prev = {row[0]: row for row in old.get("files", [])}
    web_refs = static_refs(files)
    g_refs = gallery_refs()
    a_refs = asset_refs(files)
    rows = []
    for f in files:
        if f in prev:
            row = list(prev[f])
        elif f.startswith("legacy/") and f[len("legacy/"):] in prev:
            row = list(prev[f[len("legacy/"):]])
            row[0], row[2], row[5] = f, "legacy", "note"
            row[6] = "ย้ายไป legacy/ — ไม่มีโค้ดส่วนไหนเรียกใช้"
            row[7] = "ย้ายกลับได้ด้วย git mv แล้วต่อเข้ากับ app.py"
        elif "legacy/" + f in prev:
            # ย้ายกลับจาก legacy/ แล้วต่อเข้าระบบ — เดิมไม่รู้จัก ไฟล์จึงตกไปหมวด "config" ทั้งที่ทำงานจริง
            row = list(prev["legacy/" + f])
            row[0], row[5] = f, "fixed"
            row[6] = "ย้ายกลับจาก legacy/"
            row[7] = ""
        elif f in NEW:
            cat, desc, label = NEW[f]
            row = [f, 0, cat, desc, label, "new", "", ""]
        elif f.startswith("tests/") and f.endswith(".py"):
            doc = ""
            try:
                doc = (ast.get_docstring(ast.parse(open(os.path.join(ROOT, f), encoding="utf-8").read())) or "").split("\n")[0]
            except (OSError, SyntaxError):
                pass
            row = [f, 0, "tests", doc or "เทสต์", "✓ " + os.path.basename(f)[5:-3][:18], "new", "", ""]
        else:
            row = [f, 0, "docs" if f.endswith(".md") else "config", "", "· " + os.path.basename(f)[:18], "new", "", ""]
        row[1] = line_count(f)
        # ไฟล์ที่ต่อเข้าระบบแล้ว แต่แผนผังเดิมยังบอกว่าเป็นวิสัยทัศน์/รุ่นเก่า
        if f.endswith(".py") and f in live and f != "app.py":
            cat = "boot" if f in boot else "request"
            if row[2] in _LIVE_FROM:
                row[6] = (row[6] + " · " if row[6] else "") + "ต่อเข้าระบบแล้ว"
            # ไฟล์ Python ใหม่ที่ต่อเข้าระบบแล้วเคยค้างหมวด "config" (ค่าเริ่มของไฟล์ใหม่) — ทำงานจริงก็ต้องขึ้นว่าทำงาน
            if row[2] in _LIVE_FROM or row[2] in ("boot", "request", "config"):
                row[2] = cat
        # JS/CSS ใน static/: หน้าเว็บโหลดจริง = web · ไม่มีหน้าไหนโหลด = legacy
        # (เดิม galaxy_scene.js ที่ index.html โหลดอยู่ ยังถูกจัดเป็นรุ่นเก่า)
        # ไฟล์ใหม่ใน static/ เดิมได้หมวด "config" ไปก่อนแล้วไม่ถูกจัดใหม่ — หน้าเว็บโหลดอยู่ก็ยังขึ้นว่าเป็นไฟล์ตั้งค่า
        # หน้า HTML ใหม่ใน static/ ก็เคยได้ "config" (เช่น notfound.html) — เป็นหน้าเว็บ
        if f.startswith("static/") and f.endswith(".html") and row[2] == "config":
            row[2] = "web"
        if f.startswith("static/") and f.endswith((".js", ".css")) and row[2] in ("web", "legacy", "config", "site"):
            row[2] = "web" if (os.path.basename(f) in web_refs or f in a_refs) else "site" if f in g_refs else "legacy"
            if row[2] == "site" and "ไม่มีหน้าไหนโหลด" in row[3]:
                row[3] = re.sub(r"\s*—\s*ไม่มีหน้าไหนโหลด\s*\(orphan\)", " — หน้าแกลเลอรี index.html (ราก) โหลด", row[3])
        # ภาพ/manifest/หน้า HTML ใน static/ ที่มีคนอ้างถึงจริง เคยค้างหมวด "config" (เช่น hero.jpg ที่ portal.css ใช้)
        elif f.startswith("static/") and row[2] == "config" and f in a_refs:
            row[2] = "web"
        rows.append(row)
    index = {r[0]: i for i, r in enumerate(rows)}
    edge_rows = {(index[a], index[b], 0) for a, b in edges if a in index and b in index}
    edge_rows |= {(index[a], index[b], 1) for a, b in web_edges(files) if a in index and b in index}   # 1 = ส่ง/โหลดฝั่งเว็บ
    known = {(a, b) for a, b, _ in edge_rows}
    for a, b, k in sorted(ref_edges(files, mods, live), key=lambda e: e[2]):   # คู่เดียวกันเหลือเส้นเดียว (import ชนะ)
        if a in index and b in index and (index[a], index[b]) not in known:
            known.add((index[a], index[b]))
            edge_rows.add((index[a], index[b], k))
    edge_rows = sorted(edge_rows)
    return {"commit": head_commit(old.get("commit", "")), "files": rows, "edges": [list(e) for e in edge_rows]}


def main() -> int:
    old = embedded()
    if not old.get("files"):
        print("ไม่พบแผนผังเดิมใน static/system_map.json")
        return 1
    new = build(old)
    if "--check" in sys.argv:
        same = [(r[0], r[2]) for r in old.get("files", [])] == [(r[0], r[2]) for r in new["files"]]
        print("แผนผังตรงกับ repo" if same else "แผนผังไม่ตรงกับ repo — รัน scripts/build_system_map.py")
        return 0 if same else 1
    with open(JSON_OUT, "w", encoding="utf-8") as f:
        f.write(json.dumps(new, ensure_ascii=False, separators=(",", ":")))
    live = sum(1 for r in new["files"] if r[2] in ("boot", "request"))
    print(f"เขียนแผนผัง {len(new['files'])} ไฟล์ · ใช้งานจริง {live} · เส้นเชื่อม {len(new['edges'])} · commit {new['commit']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
