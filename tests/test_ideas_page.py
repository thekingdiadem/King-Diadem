"""หน้า /ideas — หลักคิดของเจ้าของโปรเจกต์รวมไว้หน้าเดียว ถ้อยคำต้องตรงกับต้นฉบับ และแต่ละภาษาต้องเป็นหน้าของตัวเองจริง"""
import json
import re
from html import unescape
from pathlib import Path

import pytest

from core.ideas_page import _LOCALE, _T, _axioms, _prompt, path, pick, render

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://king-diadem.onrender.com/ideas"


def _text(h):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", h[h.index("<main>"):h.index("</main>")])))


@pytest.mark.parametrize("lang", list(_T))
def test_originals_are_shown_word_for_word(lang):
    h = render(lang)
    seen = _text(h)
    for path, lines in {
        "KERNEL/human-entropy-buffer.md": ["must not require the self-destruction of its creators.", "It is the minimum respect",
                                           "H_total = H_body + H_mind + H_resource + H_device"],
        "KERNEL/identity-and-human-complexity.md": ["ไม่มีใครเป็นตัวแทนของอีกคนได้อย่างสมบูรณ์", "Similarity(A, B) ≠ Identity(A, B)"],
    }.items():
        src = (ROOT / path).read_text(encoding="utf-8")
        for line in lines:
            assert line in src and line in seen, (path, line)
    for path in ("PROMPTS/keeper-of-logic.md", "KERNEL/lyla-logic-core.md"):
        assert _prompt(path) in unescape(h), path                    # ก๊อปแล้วได้ตรงทุกบรรทัด
    assert _prompt("PROMPTS/keeper-of-logic.md").startswith("KING DIADEM The Keeper of Logic.")
    assert _prompt("KERNEL/lyla-logic-core.md").startswith("เรียกใช้งาน LYLA LOGIC CORE")


def test_translations_cover_every_axiom_and_quotes_come_from_the_source():
    assert len(_axioms()) == len(_T["th"]["p_axs"]) == 8
    src = re.sub(r"\s+", " ", (ROOT / "KERNEL/human-entropy-buffer.md").read_text(encoding="utf-8"))
    assert _T["en"]["e_quote"] in src and _T["en"]["e_p"][0] in src
    person = (ROOT / "KERNEL/identity-and-human-complexity.md").read_text(encoding="utf-8")
    assert all(p in person for lang in ("th", "en") for p in _T[lang]["p_p"])
    for lang, t in _T.items():                                       # แปลครบทุกช่อง และจำนวนข้อเท่าต้นฉบับ
        assert t.keys() == _T["th"].keys() and all(t[k] for k in t if k != "p_axs"), lang
        assert len(t["p_axs"]) == (0 if lang == "en" else 8), lang
        assert all(len(t[k]) == len(_T["th"][k]) for k in ("e_p", "e_vars", "e_oks", "e_ones", "p_eq", "p_p")), lang


@pytest.mark.parametrize("lang", list(_T))
def test_each_language_is_its_own_page_for_search(lang):
    url, locale = BASE + path(lang)[len("/ideas"):], _LOCALE[lang]
    h = render(lang)
    head = h[:h.index("</head>")]
    assert f'<html lang="{lang}">' in h and f'<link rel="canonical" href="{url}">' in head
    assert f'<meta property="og:url" content="{url}">' in head and f'content="{locale}"' in head
    for x in ("th", "en", "ja", "zh", "zh-TW", "zh-HK", "x-default"):
        assert head.count(f'<link rel="alternate" hreflang="{x}"') == 1, x
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', head, re.S).group(1))
    assert ld["inLanguage"] == lang and len(ld["hasPart"]) == 3
    for p in ld["hasPart"]:
        assert f'id="{p["url"].split("#")[1]}"' in h
    thai = len(re.findall(r"[ก-๙]", _T[lang]["title"] + _T[lang]["desc"]))
    assert (thai > 80) if lang == "th" else (thai == 0)
    assert render("<script>") == render("th")
    menu = re.search(r'<details class="langs">.*?</details>', h, re.S).group(0)
    assert set(re.findall(r'href="/ideas\?lang=([\w-]+)"', menu)) == set(_T) - {lang}          # ปุ่มเดียวไปได้ทุกภาษา


def test_language_codes_from_links_find_the_closest_version():
    want = {"zh-HK": "zh-TW", "zh-cn": "zh", "ja-JP": "ja", "ko": "en", "en-GB": "en", "th": "th", "": "th", "xx": "th"}
    assert {k: pick(k) for k in want} == want


def test_translated_pages_do_not_mix_simplified_and_traditional():
    simp, trad = json.dumps(_T["zh"], ensure_ascii=False), json.dumps(_T["zh-TW"], ensure_ascii=False)
    assert not set("們個這對體實語觀點開關") & set(simp) and not set("们个这对体实语观点开关") - set("点") & set(trad)
    assert not re.search(r"[ก-๙]", simp + trad + json.dumps(_T["ja"], ensure_ascii=False))


def test_page_is_safe_and_uses_the_shared_look():
    h = render("th")
    assert h.count("<h1>") == 1 and " onclick=" not in h
    assert not re.search(r"nithikorn|bunsrang|นิธิกร|บุญสร้าง", h, re.I)       # เจ้าของขอไม่ให้มีชื่อบนหน้าเว็บ
    assert h.index("/static/kd-look.css") > h.index("<style>")
    assert 'href="/safe"' in h                                                  # คนที่กำลังถูกทำร้ายต้องเห็นทางออกก่อน
    for key in re.findall(r'data-copy="([^"]+)"', h):
        assert f'<pre id="{key}"' in h


def test_page_and_sitemap_are_served(client):
    th, en = client.get("/ideas"), client.get("/ideas?lang=en")
    assert th.status_code == en.status_code == 200 and th.text == render("th") and en.text == render("en")
    x = client.get("/sitemap.xml").text
    for lang in _T:
        assert client.get(path(lang)).text == render(lang), lang
        assert x.count(f"{path(lang)}</loc>") == 1, lang
