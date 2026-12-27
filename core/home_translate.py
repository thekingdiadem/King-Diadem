"""หน้าแรกฉบับแปลจริงจากเซิร์ฟเวอร์ — เนื้อหาที่ส่งไปต้องเป็นภาษาเดียวกับชื่อเรื่อง

เดิมทุกลิงก์ /?lang=xx ส่งเนื้อหาไทยชุดเดียวกัน แปลเฉพาะชื่อเรื่องกับคำอธิบาย แล้วให้เบราว์เซอร์แปลที่เหลือทีหลัง
Google อ่านแล้วเห็นหน้าไทยเหมือนกัน 57 หน้า จึงรวมเป็นหน้าเดียวและหยิบชื่อภาษาเปอร์เซียมาโชว์คนไทย (27 ธ.ค. 2569)
เกณฑ์ของ Google: หน้าต่างภาษาจะถูกนับว่าซ้ำกันก็ต่อเมื่อเนื้อหาหลักไม่ได้แปล
https://developers.google.com/search/docs/specialty/international/localized-versions

ใช้พจนานุกรมชุดเดียวกับ static/i18n.js (static/i18n/*.js) และกติกาเดียวกัน — แก้คำแปลที่เดียว ได้ทั้งสองฝั่ง
"""
import html
import re
from functools import lru_cache
from pathlib import Path

_STATIC = Path(__file__).resolve().parent.parent / "static"
_ATTRS = ("title", "placeholder", "aria-label", "alt")                     # ตรงกับ ATTRS ใน static/i18n.js
_FALLBACK = {"zh-HK": "zh-TW", "zh-TW": "zh", "en-GB": "en"}               # ตรงกับ FB ใน static/i18n.js
_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

# ── อ่านไฟล์พจนานุกรม (วัตถุ JavaScript ธรรมดา: ข้อความ คอมเมนต์ และเครื่องหมาย) ──────────
_JS = re.compile(r"""/\*.*?\*/|//[^\n]*|'((?:\\.|[^'\\])*)'|"((?:\\.|[^"\\])*)"|([\[\]{}:,])""", re.S)
_ESC = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "v": "\v", "0": "\0"}


def _unescape(s: str) -> str:
    s = re.sub(r"\\u([dD][89abAB]\w\w)\\u([dD][c-fC-F]\w\w)",
               lambda m: (bytes.fromhex(m[1]) + bytes.fromhex(m[2])).decode("utf-16-be"), s)
    return re.sub(r"\\(?:u([0-9a-fA-F]{4})|x([0-9a-fA-F]{2})|(.))",
                  lambda m: chr(int(m[1] or m[2], 16)) if m[1] or m[2] else _ESC.get(m[3], m[3]), s, flags=re.S)


def _object(src: str, start: str) -> dict:
    """วัตถุแรกหลังคำว่า start → dict · ค่าเป็นข้อความ หรือรายการข้อความ"""
    out, key, group = {}, None, None
    for m in _JS.finditer(src, src.index("{", src.index(start))):
        if m[3]:
            if m[3] == "[":
                group = []
            elif m[3] == "]":
                out[key], key, group = group, None, None
            elif m[3] == "}":
                break
        elif m[1] is not None or m[2] is not None:
            s = _unescape(m[1] if m[1] is not None else m[2])
            if group is not None:
                group.append(s)
            elif key is None:
                key = s
            else:
                out[key], key = s, None
    return out


@lru_cache(maxsize=1)
def _base() -> dict:
    """ไทย → [อังกฤษ, ญี่ปุ่น]"""
    return _object((_STATIC / "i18n" / "base.js").read_text(encoding="utf-8"), "KD_I18N_BASE =")


def _pack(lg: str) -> dict:
    f = _STATIC / "i18n" / f"{lg}.js"
    return _object(f.read_text(encoding="utf-8"), f'["{lg}"] =') if f.exists() else {}


def dictionary(lg: str) -> dict:
    """ไทย → ภาษา lg สำหรับข้อความของหน้าเว็บ · ข้อความที่ชุดภาษายังไม่มีใช้ภาษาใกล้เคียง แล้วจึงอังกฤษ (เหมือน i18n.js)"""
    base = _base()
    if lg == "ja":
        return {th: v[1] for th, v in base.items()}
    out = {th: v[0] for th, v in base.items()}
    chain = []
    while lg:
        chain.append(lg)
        lg = _FALLBACK.get(lg)
    for code in reversed(chain):
        out.update({th: v for th, v in _pack(code).items() if th in base})
    return out


def _native_name(lg: str) -> str:
    """ชื่อภาษาบนปุ่มเลือกภาษา (NAMES ใน static/i18n.js)"""
    src = (_STATIC / "i18n.js").read_text(encoding="utf-8")
    m = re.search(rf'[{{ ]"?{re.escape(lg)}"?: \["([^"]+)"', src[src.index("var NAMES = {"):])
    return m[1] if m else lg


# ── แปลหน้า: ข้อความระหว่างแท็ก + แอตทริบิวต์ ไม่แตะสคริปต์ สไตล์ และส่วนที่ i18n.js เว้นไว้ ──────────
_TOKEN = re.compile(r"<!--.*?-->|<(script|style)\b.*?</\1\s*>|<(/?)([a-zA-Z][\w:-]*)((?:[^<>\"']|\"[^\"]*\"|'[^']*')*)>", re.S)
_ATTR = re.compile(rf"(\s(?:{'|'.join(_ATTRS)})=)(\"[^\"]*\"|'[^']*')")
_SKIP = re.compile(r"""\sdata-i18n-skip\b|\sid=["']sim-out["']|\sclass=["'](?:[^"']*\s)?(?:m|bubble)(?:\s[^"']*)?["']""")


def _swap(raw: str, words: dict, attr: bool = False) -> str:
    key = html.unescape(raw).strip()
    new = words.get(key) if key else None
    if new is None:
        return raw
    text = html.unescape(raw)
    i = text.index(key)
    return html.escape(text[:i] + new + text[i + len(key):], quote=attr)


def translate_body(page: str, lg: str) -> str:
    """เนื้อหาใน <body> ของ static/index.html เป็นภาษา lg (ไทย = ต้นฉบับ คืนหน้าเดิม)"""
    if lg == "th":
        return page
    return _translated(page, lg)


@lru_cache(maxsize=64)                                                     # 57 ภาษา แปลครั้งเดียวต่อหน้าหนึ่งรุ่น
def _translated(page: str, lg: str) -> str:
    words, cut = dictionary(lg), page.index("<body")
    words = {**{v[0]: words[th] for th, v in _base().items()}, **words}    # คำที่ต้นฉบับเขียนเป็นอังกฤษอยู่แล้ว ("Fear") ก็แปลด้วย
    out, pos, skip, depth = [page[:cut]], cut, None, 0                     # skip = แท็กที่กำลังเว้น · depth = ซ้อนกี่ชั้น
    for m in _TOKEN.finditer(page, cut):
        text = page[pos:m.start()]
        out.append(text if skip else _swap(text, words))
        tag, pos = m[0], m.end()
        name = (m[3] or "").lower()
        if name and not m[2] and not skip:
            if name not in _VOID and not tag.endswith("/>") and _SKIP.search(m[4]):
                skip, depth = name, 1
            elif not _SKIP.search(m[4]):
                tag = _ATTR.sub(lambda a: a[1] + '"' + _swap(a[2][1:-1], words, True) + '"', tag)
        elif name and name == skip and not tag.endswith("/>"):
            depth += -1 if m[2] else 1
            skip = skip if depth else None
        out.append(tag)
    out.append(page[pos:])
    done = "".join(out)
    return re.sub(r'(id="lang-name"[^>]*>)[^<]*', lambda m: m[1] + html.escape(_native_name(lg)), done, count=1)
