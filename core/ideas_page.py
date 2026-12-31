"""หน้า /ideas — หลักคิดของเจ้าของโปรเจกต์ที่อ่านแยกได้ รวมไว้หน้าเดียว ไทย อังกฤษ ญี่ปุ่น จีน (คำแปลญี่ปุ่นกับจีนอยู่ใน core/ideas_langs.py)

ต้นฉบับอยู่ที่ KERNEL/ กับ PROMPTS/ ที่เดียว หน้านี้อ่านจากไฟล์นั้นตรงๆ แก้ที่ไฟล์แล้วหน้าเว็บเปลี่ยนตาม ถ้อยคำจึงไม่เพี้ยนไปคนละทาง
ส่วนที่เขียนไว้ในไฟล์นี้คือบทนำ คำแปล และหัวข้อ · สร้าง HTML ฝั่งเซิร์ฟเวอร์ทั้งหน้า ให้เครื่องมือค้นหาเห็นเนื้อหาตรงกับภาษาของชื่อเรื่อง
ปุ่มก๊อปอยู่ที่ static/ideas.js · ไม่มีสคริปต์ก็อ่านได้ครบ
"""
from __future__ import annotations

import json
import re
from html import escape as e
from pathlib import Path

from core.ideas_langs import JA, ZH, ZH_TW

_ROOT = Path(__file__).resolve().parent.parent
_URL = "https://king-diadem.onrender.com/ideas"
_GIT = "https://github.com/thekingdiadem/King-Diadem/blob/King-Diadem/"
_ENTROPY = "KERNEL/human-entropy-buffer.md"
_PERSON = "KERNEL/identity-and-human-complexity.md"
_KEEPER = "PROMPTS/keeper-of-logic.md"
_LYLA = "KERNEL/lyla-logic-core.md"

_T = {
    "th": {
        "title": "หลักคิดที่เอาไปใช้ได้: หมดไฟ เข้าใจคน และพรอมพ์ตรวจเหตุผล",
        "desc": "ระบบที่ดีต้องไม่ขอให้คนสร้างพังตัวเอง วิธีเข้าใจคนโดยไม่ต้องบอกว่าเขาทำถูก และพรอมพ์สั้นให้ AI ช่วยตรวจเหตุผล อ่านได้ทั้งไทยและอังกฤษ",
        "h1": "หลักคิดที่เอาไปใช้ได้", "lead": "สามเรื่องที่คนสร้าง KING DIADEM เขียนไว้ หยิบไปใช้ทีละเรื่องได้เลย",
        "lang": "ภาษา: ไทย", "full": "อ่านต้นฉบับเต็ม", "git": "เปิดบน GitHub", "copy": "ก๊อปพรอมพ์", "done": "ก๊อปแล้ว", "fail": "ก๊อปไม่ได้ แตะค้างที่ข้อความแทน",
        "e_h": "ระบบที่ดีต้องไม่ขอให้คนสร้างพังตัวเอง", "e_for": "สำหรับคนที่สร้างหรือแบกอะไรไว้คนเดียว",
        "e_quote": "ไม่ใช่ทุกระบบที่พังเพราะความทุจริต บางระบบพังเพราะปล่อยให้คนสร้างมันอดอยาก",
        "e_p": ["ระบบไหนไม่นับความเหนื่อยของคนที่แบกมันไว้ วันหนึ่งระบบนั้นจะหยุดไปเองโดยไม่ได้ตั้งใจ",
                "คนเราเสื่อมถอยตามเวลา ไม่ว่าจะตั้งใจดีแค่ไหน สี่อย่างนี้บวกกันอยู่ทุกวัน"],
        "e_vars": [("ร่างกาย", "การเสื่อมของร่างกาย"), ("จิตใจ", "การล้าทางจิตใจ / ความเครียด"),
                   ("ทรัพยากร", "การหมดไปของเงิน อาหาร พลังงาน เครื่องมือ"), ("อุปกรณ์", "ความเสื่อมของอุปกรณ์")],
        "e_after": "พอรวมกันเกินที่คนรับไหว คนสร้างก็ไปต่อไม่ได้ แล้วระบบก็เหลือแค่ลุ้นว่าจะรอดไหม",
        "e_ok": "สิ่งที่ระบบต้องยอมให้มี", "e_oks": ["มีตัวสำรอง", "ได้พัก", "มีกินมีอยู่ขั้นต่ำเสมอ", "ไม่ฝากทุกอย่างไว้จุดเดียว", "ไปต่อได้โดยไม่ต้องมีใครเป็นฮีโร่"],
        "e_one": "สัญญาณว่าเปราะ", "e_ones": ["พึ่งเครื่องเดียว", "พึ่งร่างกายเดียว", "พึ่งใจเดียว", "พึ่งคนคนเดียวที่ไม่มีใครรู้ว่าแบกอยู่"],
        "p_h": "เข้าใจคน โดยไม่ต้องบอกว่าเขาทำถูก", "p_for": "สำหรับคนที่พยายามเข้าใจใครสักคนที่มีทั้งด้านดีและด้านที่ทำให้เจ็บ",
        "p_eq": [("Understanding ≠ Justification", "เข้าใจ ไม่เท่ากับ เห็นว่าถูก"),
                 ("Recognizing Harm ≠ Denying Goodness", "ยอมรับว่าเขาทำให้เจ็บ ไม่เท่ากับ ลบด้านดีของเขา"),
                 ("One Person Can Contain Both.", "คนคนเดียวมีได้ทั้งสองอย่าง")],
        "p_p": ["มนุษย์หนึ่งคนไม่สามารถถูกอธิบายได้ด้วยภาพลักษณ์ พฤติกรรม หรือเหตุการณ์ใดเหตุการณ์หนึ่งเพียงอย่างเดียว",
                "การเข้าใจใครสักคนจึงไม่จำเป็นต้องกลายเป็นเขา ไม่จำเป็นต้องเห็นด้วยกับทุกสิ่งที่เขาทำ และไม่จำเป็นต้องปฏิเสธทุกสิ่งที่เขาเคยเป็น"],
        "p_ax": "แปดข้อที่ใช้คิด",
        "p_axs": ["ทุกคนมีตัวตนเป็นของตัวเอง", "ทุกคนมีทั้งภาพที่คนอื่นเห็น และข้างในที่คนอื่นไม่เห็น", "ภาพลักษณ์บอกตัวตนได้ไม่หมด",
                  "คล้ายกัน ไม่ได้แปลว่าเป็นคนเดียวกัน", "เข้าใจอีกคน ไม่ได้ทำให้เรากลายเป็นเขา", "ด้านดีกับด้านไม่ดีอยู่ในคนคนเดียวกันได้",
                  "เข้าใจว่าทำไมเขาทำร้าย ไม่ได้ทำให้ผลของมันถูกต้อง", "ยอมรับว่าเขาทำร้าย โดยไม่ต้องลบด้านอื่นของเขา"],
        "p_safe": "ถ้าตอนนี้มีคนทำร้ายคุณอยู่ ความปลอดภัยมาก่อนความเข้าใจ", "p_safe_a": "เปิดหน้าไม่ปลอดภัยตอนนี้",
        "k_h": "พรอมพ์ให้ AI ช่วยคิด แล้วคืนการตัดสินใจให้เรา", "k_for": "ก๊อปไปวางเป็นข้อความแรกในแชท AI ตัวไหนก็ได้",
        "k_1": "ตรวจเหตุผล หาจุดที่ขัดแย้งกันเอง และแยกสิ่งที่เดาออกจากสิ่งที่เห็นจริง ต้นฉบับเป็นภาษาอังกฤษ",
        "k_2": "คุยแบบไม่เร่ง ไม่อวย และรับรู้ความรู้สึกของคนก่อนวิเคราะห์",
        "k_note": "พรอมพ์เป็นคำขอ ไม่ใช่ตัวล็อก AI บางตัวอาจไม่ทำตาม และสองอันนี้ยังไม่ได้ผ่านการสอบเทียบ",
    },
    "en": {
        "title": "Ideas you can use: burnout, understanding people, and a prompt that checks logic",
        "desc": "A good system must not need its makers to destroy themselves. How to understand a person without excusing harm. And a short prompt that makes an AI test an argument.",
        "h1": "Ideas you can use", "lead": "Three pieces written by the maker of KING DIADEM. Each one stands on its own.",
        "lang": "Language: English", "full": "Read the original (Thai and English)", "git": "Open on GitHub", "copy": "Copy the prompt", "done": "Copied", "fail": "Could not copy. Press and hold the text instead",
        "e_h": "A system must not starve its creators", "e_for": "For anyone who builds or carries something alone",
        "e_quote": "Not all systems fail by corruption. Some fail by starving their creators.",
        "e_p": ["Any system that ignores the entropy of its carriers will terminate its own continuity unintentionally.",
                "Entropy here means wear: people and things run down as time passes, however good the intention. A carrier is a person who keeps the system running. Four kinds of wear add up every day."],
        "e_vars": [("Body", "Physical body degradation, illness, exhaustion, and age."), ("Mind", "Mental fatigue, psychological stress, and cognitive overload."),
                   ("Resources", "Depletion of financial capital, food supplies, and energy reserves."), ("Devices", "Mechanical, electrical, or software failure of physical equipment.")],
        "e_after": "When the total is more than a person can bear, the maker cannot go on, and whether the system survives becomes a matter of chance.",
        "e_ok": "What a system must allow", "e_oks": ["Redundancy", "Rest", "Preservation of minimum livelihood", "Reduction of single-point failure", "Continuation without heroism"],
        "e_one": "Signs that it is fragile: it depends on", "e_ones": ["One device", "One body", "One mind", "One undisclosed carrier"],
        "p_h": "Understand a person without excusing the harm", "p_for": "For anyone trying to understand someone who has a good side and a side that hurts",
        "p_eq": [("Understanding ≠ Justification", ""), ("Recognizing Harm ≠ Denying Goodness", ""), ("One Person Can Contain Both.", "")],
        "p_p": ["No image, behavior or single event can explain a whole person.",
                "To understand someone, you do not have to become them. You do not have to agree with everything they do, or reject everything they have been."],
        "p_ax": "Eight axioms",
        "p_axs": [],
        "p_safe": "If someone is hurting you now, your safety comes before understanding them.", "p_safe_a": "Open “Not safe right now”",
        "k_h": "Prompts that help you think and leave the decision to you", "k_for": "Paste one as the first message in any AI chat",
        "k_1": "Tests an argument, a plan or a claim. It looks for contradictions and separates assumptions from observations.",
        "k_2": "Asks the AI not to rush, flatter or distort the truth, and to care for the person before the analysis. Written in Thai.",
        "k_note": "A prompt is a request, not a lock. Some AIs may not follow it, and these two have not been through a scored test.",
    },
    "ja": JA, "zh": ZH, "zh-TW": ZH_TW,
}
_NAME = {"th": "ไทย", "en": "English", "ja": "日本語", "zh": "简体中文", "zh-TW": "繁體中文"}
_LOCALE = {"th": "th_TH", "en": "en_US", "ja": "ja_JP", "zh": "zh_CN", "zh-TW": "zh_TW"}
# รหัสที่บอกเครื่องมือค้นหา → ฉบับที่เปิด · ฮ่องกงอ่านตัวเต็มฉบับเดียวกับไต้หวัน · ภาษาอื่นได้อังกฤษ
HREFLANG = [("th", "th"), ("en", "en"), ("ja", "ja"), ("zh", "zh"), ("zh-TW", "zh-TW"), ("zh-HK", "zh-TW"), ("x-default", "en")]
LANGS = tuple(_T)

_CSS = """
*{box-sizing:border-box}
body{margin:0;font-size:17px;line-height:1.75}
main{max-width:640px;margin:0 auto;padding:18px 20px max(72px,env(safe-area-inset-bottom))}
.top{display:flex;justify-content:flex-end}
.langs{position:relative;margin:0;border:0}
.langs summary{min-height:44px;padding:0 2px;font-weight:400;color:var(--ink-2)}
.langs div{position:absolute;right:0;z-index:5;min-width:180px;padding:6px;border:1px solid var(--line);border-radius:var(--r-l);background:var(--pane)}
.langs a{display:flex;align-items:center;min-height:46px;padding:0 14px;color:var(--ink);text-decoration:none}
h1{font-size:clamp(28px,7.6vw,38px);margin:10px 0 8px}
.lead{color:var(--ink-2);margin:0 0 20px}
.toc{list-style:none;margin:0;padding:0;border-top:1px solid var(--line)}
.toc a{display:flex;align-items:center;min-height:56px;padding:10px 2px;border-bottom:1px solid var(--line);color:var(--ink);text-decoration:none;font-weight:500;line-height:1.5}
section{padding-top:72px;scroll-margin-top:0}
.name{margin:0;font-size:14px;color:var(--gold)}
h2{font-size:clamp(24px,6.4vw,30px);margin:4px 0 6px}
.for{margin:0 0 20px;color:var(--ink-3);font-size:15.5px}
h3{font-size:17px;margin:30px 0 8px}
p{margin:12px 0}
.say{margin:22px 0;padding:2px 0 2px 18px;border-left:3px solid var(--gold);font-size:20px;line-height:1.65;color:var(--ink)}
.say small{display:block;margin-top:6px;font-size:15px;color:var(--ink-3)}
.wear{margin:16px 0;border-top:1px solid var(--line)}
.wear div{display:grid;grid-template-columns:minmax(84px,26%) 1fr;gap:12px;padding:13px 2px;border-bottom:1px solid var(--line)}
.wear dt{font-weight:600;color:var(--ink)}
.wear dd{margin:0;color:var(--ink-2)}
.plain{margin:0;padding-left:22px}
.plain li{margin:6px 0;color:var(--ink-2)}
.eq{list-style:none;margin:22px 0;padding:0}
.eq li{padding:14px 0;border-bottom:1px solid var(--line)}
.eq li:first-child{border-top:1px solid var(--line)}
.eq b{display:block;font-size:19px;line-height:1.5;color:var(--ink)}
.eq span{display:block;color:var(--ink-2)}
.ax li{margin:12px 0;color:var(--ink)}
.ax small{display:block;font-size:14.5px;color:var(--ink-3)}
.note{font-size:15px;color:var(--ink-3)}
details{margin-top:24px;border:1px solid var(--line);border-radius:var(--r-l)}
summary{display:flex;align-items:center;justify-content:space-between;min-height:54px;padding:8px 18px;cursor:pointer;list-style:none;font-weight:600;color:var(--ink)}
summary::-webkit-details-marker{display:none}
summary::after{content:"";flex:none;width:8px;height:8px;margin-left:12px;border:solid var(--ink-3);border-width:0 2px 2px 0;transform:rotate(45deg)}
details[open] summary::after{transform:rotate(225deg)}
.src{padding:0 18px 18px;color:var(--ink-2);font-size:16px;overflow-wrap:anywhere}
.src h3{margin:26px 0 6px}
.src h4{margin:20px 0 4px;font-size:16px;color:var(--ink)}
.src pre,.prompt pre{white-space:pre-wrap;overflow-wrap:anywhere;margin:12px 0;font:400 15px/1.75 var(--f)}
.src pre{padding:12px 14px;border-radius:var(--r);background:var(--kd-field)}
.src table{display:block;max-width:100%;overflow-x:auto;border-collapse:collapse;font-size:15px;line-height:1.55}
.src th,.src td{min-width:120px;padding:9px 12px 9px 0;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
.prompt{margin:20px 0;padding:18px;border:1px solid var(--line);border-radius:var(--r-l);background:var(--pane)}
.prompt h3{margin:0 0 2px;font-size:19px}
.prompt p{margin:0;color:var(--ink-2);font-size:16px}
.prompt pre{max-height:260px;overflow:auto;padding:14px;border-radius:var(--r);background:var(--kd-field);color:var(--ink)}
.copy{min-height:48px;padding:0 24px;border:0;border-radius:999px;background:var(--ink);color:var(--bg);font:600 16px/1 var(--f);cursor:pointer}
@media print{details::details-content{content-visibility:visible;display:block}.copy,.top,.toc{display:none}}
"""


def _file(path: str) -> str:
    return (_ROOT / path).read_text(encoding="utf-8")


def _body(path: str) -> str:
    """เนื้อในของไฟล์: ตัดบทนำก่อนเส้นคั่นแรก กับลิงก์อ่านต่อหลังเส้นคั่นสุดท้าย"""
    return "\n---\n".join(re.split(r"\n---\n", _file(path))[1:-1]).strip()


def _prompt(path: str) -> str:
    """ข้อความในกรอบ ```text อันแรกของไฟล์"""
    return re.search(r"```text\n(.*?)\n```", _file(path), re.S).group(1)


def _inline(s: str) -> str:
    s = e(s.strip())
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)


def _html(md: str) -> str:
    """Markdown เท่าที่เอกสารชุดนี้ใช้: หัวข้อ ย่อหน้า รายการ ตาราง กรอบข้อความ — ทุกคำผ่าน html.escape"""
    out = []
    for i, part in enumerate(re.split(r"```text\n(.*?)\n```", md, flags=re.S)):
        if i % 2:
            out.append(f"<pre>{e(part)}</pre>")
            continue
        for b in re.split(r"\n{2,}", part.strip()):
            rows = b.strip().split("\n")
            if not b.strip() or b.strip() == "---":
                continue
            if m := re.match(r"(#{2,3}) (.+)", rows[0]):
                tag = "h3" if len(m[1]) == 2 else "h4"
                out.append(f"<{tag}>{_inline(m[2])}</{tag}>")
            elif all(r.startswith("- ") for r in rows):
                out.append('<ul class="plain">' + "".join(f"<li>{_inline(r[2:])}</li>" for r in rows) + "</ul>")
            elif rows[0].startswith("|"):
                cells = [[_inline(c) for c in r.strip("|").split("|")] for r in rows if not re.fullmatch(r"[|\- ]+", r)]
                out.append("<table><tr>" + "".join(f"<th>{c}</th>" for c in cells[0]) + "</tr>"
                           + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in cells[1:]) + "</table>")
            else:
                out.append("<p>" + "<br>".join(_inline(r) for r in rows) + "</p>")
    return "".join(out)


def _axioms() -> list[str]:
    return re.findall(r"^- \*\*AXIOM \d:\*\* (.+)$", _file(_PERSON), re.M)


def _ld(lang: str, t: dict, url: str) -> str:
    part = [{"@type": "CreativeWork", "name": n, "headline": h, "url": f"{url}#{k}", "isBasedOn": _GIT + p}
            for n, h, k, p in (("Human Entropy Buffer", t["e_h"], "human-entropy-buffer", _ENTROPY),
                               ("Identity, Perception & Human Complexity", t["p_h"], "understanding-people", _PERSON),
                               ("The Keeper of Logic", t["k_h"], "keeper-of-logic", _KEEPER))]
    data = {"@context": "https://schema.org", "@type": "CollectionPage", "@id": url, "url": url, "name": t["title"], "description": t["desc"],
            "inLanguage": lang, "isAccessibleForFree": True, "hasPart": part,
            "publisher": {"@type": "Organization", "name": "KING DIADEM", "url": "https://king-diadem.onrender.com/"}}
    return json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def _list(items: list[str]) -> str:
    return '<ul class="plain">' + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>"


def _original(t: dict, path: str) -> str:
    return (f'<details><summary>{e(t["full"])}</summary><div class="src">{_html(_body(path))}'
            f'<p><a href="{_GIT}{path}" rel="noopener">{e(t["git"])}</a></p></div></details>')


def _card(t: dict, key: str, name: str, about: str, path: str) -> str:
    return (f'<div class="prompt"><h3>{e(name)}</h3><p>{e(about)}</p><pre id="{key}" tabindex="0">{e(_prompt(path))}</pre>'
            f'<button class="copy" type="button" data-copy="{key}" data-done="{e(t["done"])}" data-fail="{e(t["fail"])}">{e(t["copy"])}</button></div>')


def pick(lang: str) -> str:
    """รหัสจากลิงก์ → ฉบับที่มี: ฮ่องกง → ตัวเต็ม · ภาษาที่เว็บรู้จักแต่หน้านี้ยังไม่มี → อังกฤษ · รหัสแปลกๆ → ไทย"""
    from core.seo_langs import lang_of
    code = lang_of(lang)
    return {"zh-HK": "zh-TW"}.get(code, code if code in _T else "en")


def path(lang: str) -> str:
    return "/ideas" + ("" if lang == "th" else f"?lang={lang}")


def _menu(lang: str, t: dict) -> str:
    """ปุ่มภาษาปุ่มเดียว กดแล้วเห็นภาษาอื่น — เป็นลิงก์จริง เครื่องมือค้นหาเดินตามได้"""
    links = "".join(f'<a href="/ideas?lang={k}" hreflang="{k}" lang="{k}">{n}</a>' for k, n in _NAME.items() if k != lang)
    return f'<details class="langs"><summary>{e(t["lang"])}</summary><div>{links}</div></details>'


def render(lang: str = "th") -> str:
    lang = pick(lang)
    t = _T[lang]
    url = _URL + path(lang)[len("/ideas"):]
    alts = "\n".join(f'<link rel="alternate" hreflang="{h}" href="{_URL}{path(v)[len("/ideas"):]}">' for h, v in HREFLANG)
    head = f'{e(t["title"])} · KING DIADEM'
    quote = "" if lang == "en" else f'<small lang="en">{e(_T["en"]["e_quote"])}</small>'
    wear = "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in t["e_vars"])
    eq = "".join(f'<li><b lang="en">{e(a)}</b>{f"<span>{e(b)}</span>" if b else ""}</li>' for a, b in t["p_eq"])
    axioms = _axioms()
    ax = "".join(f'<li>{e(own)}<small lang="en">{e(en)}</small></li>' for own, en in zip(t["p_axs"], axioms)) if t["p_axs"] \
        else "".join(f"<li>{e(a)}</li>" for a in axioms)
    safe = "/safe" + ("" if lang == "th" else "?lang=en")
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0f1729">
<title>{head}</title>
<link rel="canonical" href="{url}">
{alts}
<script src="/static/page_lang.js"></script>
<link rel="icon" href="/static/icons/favicon-48.png" sizes="48x48" type="image/png">
<meta name="description" content="{e(t["desc"])}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="KING DIADEM">
<meta property="og:title" content="{head}">
<meta property="og:description" content="{e(t["desc"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="https://king-diadem.onrender.com/static/og.jpg">
<meta property="og:locale" content="{_LOCALE[lang]}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{_ld(lang, t, url)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Thai+Looped:wght@400;500;600&display=swap">
<style>{_CSS}</style>
<link rel="stylesheet" href="/static/kd-look.css">
</head>
<body>
<main>
<div class="top">{_menu(lang, t)}</div>
<h1>{e(t["h1"])}</h1>
<p class="lead">{e(t["lead"])}</p>
<ol class="toc">
<li><a class="go" href="#human-entropy-buffer">{e(t["e_h"])}</a></li>
<li><a class="go" href="#understanding-people">{e(t["p_h"])}</a></li>
<li><a class="go" href="#keeper-of-logic">{e(t["k_h"])}</a></li>
</ol>

<section id="human-entropy-buffer" aria-labelledby="h-entropy">
<p class="name" lang="en">Human Entropy Buffer</p>
<h2 id="h-entropy">{e(t["e_h"])}</h2>
<p class="for">{e(t["e_for"])}</p>
<blockquote class="say">{e(t["e_quote"])}{quote}</blockquote>
<p>{e(t["e_p"][0])}</p>
<p>{e(t["e_p"][1])}</p>
<dl class="wear">{wear}</dl>
<p>{e(t["e_after"])}</p>
<h3>{e(t["e_ok"])}</h3>
{_list(t["e_oks"])}
<h3>{e(t["e_one"])}</h3>
{_list(t["e_ones"])}
{_original(t, _ENTROPY)}
</section>

<section id="understanding-people" aria-labelledby="h-people">
<p class="name" lang="en">Identity, Perception &amp; Human Complexity</p>
<h2 id="h-people">{e(t["p_h"])}</h2>
<p class="for">{e(t["p_for"])}</p>
<ul class="eq">{eq}</ul>
<p>{e(t["p_p"][0])}</p>
<p>{e(t["p_p"][1])}</p>
<h3>{e(t["p_ax"])}</h3>
<ol class="plain ax">{ax}</ol>
<p class="note">{e(t["p_safe"])} <a href="{safe}">{e(t["p_safe_a"])}</a></p>
{_original(t, _PERSON)}
</section>

<section id="keeper-of-logic" aria-labelledby="h-prompts">
<p class="name" lang="en">The Keeper of Logic · LYLA Logic Core</p>
<h2 id="h-prompts">{e(t["k_h"])}</h2>
<p class="for">{e(t["k_for"])}</p>
{_card(t, "p-keeper", "The Keeper of Logic", t["k_1"], _KEEPER)}
{_card(t, "p-lyla", "LYLA Logic Core", t["k_2"], _LYLA)}
<p class="note">{e(t["k_note"])}</p>
</section>
</main>
<script src="/static/ideas.js" defer></script>
<script src="/static/kd_nav.js" defer></script>
</body>
</html>"""
