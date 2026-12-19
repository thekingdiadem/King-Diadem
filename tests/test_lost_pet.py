"""สัตว์เลี้ยงหาย — แชตกับหน้า /lost (core/lost_pet.py · static/lost.html)

พี่คิง (19 ธ.ค. 2569): สัตว์เลี้ยงของพี่มุดคอกที่ขาดออกไป หาในที่กว้างติดป่าและคลองมาหลายวัน
แล้วขอระบบช่วยคนอื่น "ให้ฉลาดกว่าระบบตามหาสัตว์ที่เคยมีมา แต่ไม่หนักเครื่อง"
กติกา: ไม่มีชื่อสัตว์ ชื่อคน หรือสถานที่จากเหตุการณ์จริง
ประโยคในเทสต์นี้ Claude เขียนเอง (ไม่ใช่ข้อความจากผู้ใช้จริง) — ใช้กันถอยหลัง ไม่ได้บอกว่าจับข้อความจริงได้แค่ไหน
"""
import re
from pathlib import Path

import pytest

from core import hotlines as hl
from core.lost_pet import (ANIMALS, GUIDE, GUIDE_EN, HEDGEHOG_TH, KINDS, LONG_NOW, coach_hint, days_gone, escaped,
                           followup_kind, kind, page_anchor, reply_en, reply_th, stage)

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "static" / "lost.html").read_text(encoding="utf-8")
MODULE = (ROOT / "core" / "lost_pet.py").read_text(encoding="utf-8")

CASES = {
    "dog": ["หมาหายตั้งแต่เมื่อวาน", "หมาหลุดจากสายจูงวิ่งไปถนน", "ใครเห็นหมาสีน้ำตาลบ้าง หลุดจากบ้าน", "my dog ran away yesterday"],
    "cat": ["แมวหายไป 2 วันแล้ว ทำไงดี", "ช่วยหาแมวหน่อย หายไปตั้งแต่เมื่อวาน", "my cat is missing", "missing cat in my area, orange tabby"],
    "small": ["เม่นหลุดคอกหายไป 8 วันแล้ว หาไม่เจอเลย", "กระต่ายหายจากสวนเมื่อคืน", "my hamster escaped from its cage",
              "my hedgehog got out of the enclosure 3 days ago"],
    "bird": ["นกแก้วบินหนีไปจากบ้าน", "budgie flew away this morning"],
    "reptile": ["เต่าหายไปสองอาทิตย์", "the snake got out of its tank"],
    "pet": ["ตัวขาวมุดคอกออกไปตั้งแต่อาทิตย์ที่แล้ว", "สัตว์เลี้ยงหายไปจากบ้าน"],
    "found": ["เจอหมาหลงมาหน้าบ้าน ใส่ปลอกคอ", "I found a dog wandering on my street"],
    "scam": ["มีคนโทรมาบอกว่าเจอแมวของเรา ขอให้โอนค่าส่งก่อน", "someone texted they found my dog and asked me to pay a fee first"],
}
NOT_LOST = ["แมวหายใจเร็ว ป่วยไหม", "หมาหายป่วยแล้ว", "แมวขนหายเป็นหย่อม", "อยากหาแมวมาเลี้ยง", "ราคาอาหารแมว", "ซื้ออาหารหมา",
            "หมาเห่าทั้งคืน", "โดนแอปเงินกู้ทวงหนี้ โทรหาเพื่อนทุกคน", "หมาตายแล้ว เสียใจมาก", "I'm missing my cat so much",
            "I lost my dog last year and still miss him", "อยากรู้วิธีกันแมวหนี", "how to keep my cat from escaping",
            "ลูกหายไปจากบ้าน", "กระเป๋าหาย", "เงินหาย"]


@pytest.mark.parametrize("want,text", [(k, t) for k, ts in CASES.items() for t in ts])
def test_each_kind_is_recognised(want, text):
    assert kind(text) == want


@pytest.mark.parametrize("text", NOT_LOST)
def test_everyday_messages_are_left_alone(text):
    # "หายใจ" "หายป่วย" ไม่ใช่หายตัว · คนหายมีคำตอบของมันเอง · สัตว์ที่ตายแล้วต้องการคำตอบเรื่องการสูญเสีย ไม่ใช่แผนตามหา
    assert kind(text) is None


@pytest.mark.parametrize("text,want", [("หายไป 8 วันแล้ว", "long"), ("เมื่อคืนหลุดไป", "hours"), ("หายมาสามวัน", "days"),
                                        ("missing for 2 weeks", "long"), ("ran off this morning", "hours"),
                                        ("หนีออกจากบ้านตั้งแต่เดือนที่แล้ว", "long"), ("หาไม่เจอ", None)])
def test_how_long_gone(text, want):
    assert stage(text) == want


def test_days_counts_the_longest_span():
    assert days_gone("หาย 8 วัน ออกหาทุกคืน 3 ชั่วโมง") == 8


def test_escape_from_an_enclosure_is_noticed():
    assert escaped("เม่นมุดคอกออกไป") and escaped("the rabbit got out of its hutch")
    assert not escaped("แมวหายไป 2 วัน")


def test_every_kind_has_a_section_and_both_languages():
    for k in KINDS:
        assert f'id="{page_anchor(k)}"' in PAGE, k         # ลิงก์ /lost#<แบบ> จากแชตต้องเปิดหัวข้อได้จริง
        assert set(GUIDE[k]) == {"open", "now", "why", "then", "ask"}, k
        assert set(GUIDE_EN[k]) == {"open", "now", "why", "ask"}, k
    for sec in ("start", "first", "hours", "days", "long", "night", "station", "rings", "flyer", "pen", "heart", "sources"):
        assert f'id="{sec}"' in PAGE, sec


def test_chat_shows_a_button_to_the_matching_section():
    from core.engine_bridge import nearby
    assert {"label": "แผนตามหา · ทำใบประกาศ", "url": "/lost#small"} in nearby("เม่นหลุดคอกหายไป 8 วันแล้ว")
    assert any(l["url"] == "/lost?lang=en#cat" for l in nearby("my cat is missing"))
    assert not any("/lost" in l["url"] for l in nearby("แมวหายใจเร็ว"))


def test_page_is_served_and_in_the_menu(client):
    r = client.get("/lost")
    assert r.status_code == 200 and "สัตว์เลี้ยงหาย" in r.text
    assert "['/lost'," in (ROOT / "static" / "kd_nav.js").read_text(encoding="utf-8")


def test_every_number_on_the_page_is_in_the_registry():
    nums = set(re.findall(r"โทร(?:คุย)?\D{0,30}?(\d{4})", PAGE))
    assert nums and nums <= hl.all_numbers()


def test_page_sends_nothing_and_saves_nothing():
    # ใบประกาศวาดด้วย canvas ในเครื่อง — รูปสัตว์และเบอร์โทรต้องไม่ออกไปไหน
    for bad in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "<form", "action=", "localStorage", "sessionStorage",
                "indexedDB", "document.cookie", "<script src=\"http"):
        assert bad not in PAGE, bad
    assert "canvas" in PAGE and "toBlob" in PAGE


def test_page_is_light():
    # พี่คิง: "ไม่หนักเครื่อง" — ไม่โหลดฟอนต์ ไม่มีไลบรารี ไม่มีรูปประกอบ หน้าเดียวเล็กกว่า 60 KB
    assert len(PAGE.encode("utf-8")) < 60_000
    assert not re.search(r"<script src=\"(?!/static/kd_nav\.js)", PAGE)
    assert "fonts.googleapis" not in PAGE and "<img" not in PAGE


def test_every_figure_names_its_source():
    # ตัวเลขในหน้าต้องหาที่มาเจอในหัวข้อ "ข้อมูลมาจากไหน" (เดิมหมา 1 ใน 3 ที่ศูนย์พักพิงไม่ได้บอกว่ามาจากงานไหน)
    sources = PAGE.split('id="sources"', 1)[1]
    assert "1 ใน 3 เจอที่ศูนย์พักพิง" in sources and "Lord et al. 2007" in sources
    assert "Huang et al. 2018" in sources and "MSD Veterinary Manual" in sources


def test_short_page_for_people_who_rarely_scroll():
    # พี่คิง (20 ธ.ค. 2569): "คิดถึงคนแก่ที่ไม่ค่อยชินการเลื่อน" — ปุ่มทำใบประกาศอยู่บนสุด ใบประกาศมาก่อนหัวข้ออ่านเพิ่ม
    # และหัวข้ออ่านเพิ่มพับไว้ทั้งหมด (แตะเปิดเอง) ไม่ใช่หน้ายาวที่ต้องเลื่อนผ่าน
    top = PAGE.index('id="go-flyer"')
    assert top < PAGE.index('id="start"') < PAGE.index('id="flyer"') < PAGE.index('id="more"')
    for sec in ("night", "station", "rings", "scam", "found", "pen", "heart", "sources"):
        assert f'<details id="{sec}">' in PAGE, sec
    assert not re.search(r"<details[^>]*\bopen\b", PAGE)          # เปิดหน้ามาไม่มีกล่องไหนกางค้าง
    form = PAGE[PAGE.index('class="form"'):]
    assert form.index('f-photo') < form.index('f-phone') < form.index('f-name') < form.index('f-mode')   # ช่องสำคัญมาก่อน


def test_flyer_text_grows_when_few_lines():
    assert "n <= 2 ? 58 : n === 3 ? 52 : 44" in PAGE


def _contrast(a, b):
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def test_flyer_colours_are_our_own_and_readable():
    # พี่คิง (20 ธ.ค. 2569): ใบประกาศสวยขึ้น ให้คนเลือกสีเอง กดค้างที่สีได้ ใช้ชุดสีของเราเอง
    themes = re.findall(r"\{id: '(\w+)',\s*th: '([^']+)',\s*en: '[^']+',\s*a: '(#[0-9A-F]{6})', b: '(#[0-9A-F]{6})', hi: '(#[0-9A-F]{6})'\}", PAGE)
    assert len(themes) >= 6
    for tid, name, a, b, hi in themes:
        for c in (a, b):                                   # ตัวหนังสือขาวบนหัวและกล่องเบอร์ อ่านได้ทั้งสองปลายของสีไล่
            assert _contrast(c, "#FFFFFF") >= 4.5, (name, c)
        assert _contrast(b, hi) >= 4.5, (name, hi)         # เบอร์โทรเด่นและอ่านได้
    assert len({(a, b) for _, _, a, b, _ in themes}) == len(themes)
    for ev in ("pointerdown", "pointerup", "pointerleave"):  # กดค้างดูตัวอย่าง ปล่อยแล้วเลือก ลากออกแล้วกลับสีเดิม
        assert f"'{ev}'" in PAGE, ev
    assert 'type = \'color\'' in PAGE                       # ช่องเลือกสีเองด้วยตัวเลือกสีของเครื่อง


def test_header_does_not_cover_the_linked_section():
    # วัดความสูงจริงของแถบบน แล้วเว้นที่ด้านบนตอนเลื่อนไปหัวข้อหรือแตะช่องกรอก (เบอร์โทรไม่โดนบัง)
    assert "scroll-padding-top:calc(var(--head) + 16px)" in PAGE
    assert "querySelector('.kdn-bar')" in PAGE and "setProperty('--head'" in PAGE and "ResizeObserver" in PAGE
    assert ".kdn .kdn-k{flex:0 0 28px;aspect-ratio:1/1}" in PAGE   # โลโก้ K กลม ไม่โดนบีบ


def test_spacing_is_one_scale():
    # ชิป แผน เช็กลิสต์ ปุ่ม ใช้ช่องไฟ (--s) กับขอบใน (--p) ชุดเดียวกัน
    for rule in (".pick{display:flex;flex-wrap:wrap;gap:var(--s)", "#plan{display:none;margin:var(--s) 0 var(--p);padding:var(--p)",
                 ".check label{display:flex;gap:var(--s)", ".act{display:flex;flex-wrap:wrap;gap:var(--s)"):
        assert rule in PAGE, rule
    for c in ("#F5B851", "#6F9CFF", "#8E6CEF", "#FFF8E7", "#090A10"):
        assert c in PAGE, c


def test_save_share_print_are_sharp_and_say_what_happened():
    assert 'id="f-status" role="status" aria-live="polite"' in PAGE
    assert "blob(2, function(b){ var p = $('printout')" in PAGE      # พิมพ์ที่ 2160×2700 ให้คมบนกระดาษ A4
    assert "blob(1, function(b){ var n = fname()" in PAGE           # บันทึก/แชร์ 1080×1350 ไฟล์ไม่หนัก
    assert "cx.setTransform(cv.width / 1080" in PAGE                 # วาดขนาดใหญ่โดยไม่บิดสัดส่วน
    assert "'-pet-' + d + '.png'" in PAGE                            # ชื่อไฟล์มีวันที่ ไม่ทับใบเก่า
    assert "body>*:not(#printout){display:none!important}" in PAGE   # ตอนพิมพ์ไม่มีแถบบนหรือเมนูทับ
    assert "@page{size:A4 portrait" in PAGE
    assert "err.name === 'AbortError'" in PAGE                       # กดยกเลิกแชร์ ไม่บันทึกไฟล์ซ้ำ


def test_flyer_asks_for_no_home_address_and_keeps_a_mark_secret():
    assert "ไม่ต้องใส่บ้านเลขที่" in PAGE and "เก็บจุดเด่น 1 อย่าง" in PAGE


def test_every_thai_line_has_english():
    # หน้าเปลี่ยนภาษาด้วยการแทนข้อความ — บรรทัดที่มีช่องติ๊กใส่ data-en ที่ <span> ข้างใน (กันช่องติ๊กหาย)
    for m in re.finditer(r"<(li|summary|h1|h2|h3|label|option|button)\b[^>]*>(.*?)</\1>", PAGE, re.S):
        tag, inner = m.group(0), m.group(2)
        assert "data-en=" in tag.split(">", 1)[0] or "data-en=" in inner, tag[:120]


def test_no_details_from_the_real_story():
    # ชื่อสัตว์จริงและที่อยู่ของเจ้าของต้องไม่อยู่ในโค้ดหรือหน้าเว็บ (สร้างคำจากชิ้นส่วน เทสต์นี้จะได้ไม่มีชื่อเองด้วย)
    for word in ("เว" + "ก้า", "ไล" + "ล่า", "ชล" + "บุรี", "3 " + "ไร่"):
        assert word not in PAGE and word not in MODULE, word


# ── AI อธิบายเอง ไม่ใช่ส่งไปอ่าน (แบบเดียวกับ /filmed) ──────────────────────────────────────────
@pytest.mark.parametrize("k", KINDS)
def test_first_reply_is_short_and_asks_one_thing(k):
    from core.cosmic_latte_canon import offered_choices
    for r in (reply_th(k), reply_en(k)):
        assert offered_choices(r) == 1, r            # ทางไปต่อ 1 ทาง — สิ่งที่ทำได้ตอนนี้
        assert len(r) < 520, len(r)                  # อ่านจบในไม่กี่วินาที
        assert r.count("?") == 1, r                  # ถามข้อเดียว
    r = reply_th(k)
    assert GUIDE[k]["now"] in r and GUIDE[k]["then"][0] not in r   # ขั้นถัดไปเก็บไว้ก่อน


def test_after_a_week_the_advice_changes_to_a_lure_station():
    r = reply_th("small", "หลุดไป 8 วันแล้ว")
    assert LONG_NOW["small"] in r and GUIDE["small"]["now"] not in r
    assert "เกินสัปดาห์แล้วก็ยังมีคนได้คืน" in r


def test_species_matters():
    # หมาวิ่งไป (ถามศูนย์พักพิง) · แมวซ่อนเงียบใกล้บ้าน · สัตว์เล็กออกตอนกลางคืน — คำแนะนำต้องไม่เหมือนกัน
    nows = {GUIDE[k]["now"] for k in ANIMALS}
    assert len(nows) == len(ANIMALS)
    assert "ศูนย์พักพิง" in GUIDE["dog"]["now"] and "กลางคืน" in GUIDE["small"]["why"] and "เงียบ" in GUIDE["cat"]["why"]


def test_scam_reply_says_do_not_pay_first():
    r = reply_th("scam")
    assert "ยังไม่ต้องโอนเงิน" in r and "รูป" in r


def test_ai_gets_the_knowledge_and_how_to_explain_it():
    h = coach_hint("small", "เม่นหลุดคอกหายไป 8 วันแล้ว")
    assert GUIDE["small"]["now"] in h and HEDGEHOG_TH in h and LONG_NOW["small"] in h
    assert "ซ่อมจุดที่หลุด" in h and "1323" in h and "คำถามเดียว" in h and "ไม่บอกว่าคงตายแล้ว" in h
    nxt = coach_hint("cat", followup=True)
    assert "ขั้นถัดไปแค่ 1–2 ข้อ" in nxt and GUIDE["cat"]["then"][0] in nxt


def test_short_answer_after_the_story_continues_the_same_kind():
    hist = [{"role": "user", "content": "แมวหายไป 2 วันแล้ว ทำไงดี"}, {"role": "assistant", "content": "..."}]
    assert followup_kind(hist, "เลี้ยงในบ้านอย่างเดียว") == "cat"
    assert followup_kind([], "เลี้ยงในบ้านอย่างเดียว") is None


def test_chat_without_ai_uses_it():
    from core.kernel_voice import compose
    th = compose("เม่นหลุดคอกหายไป 8 วันแล้ว หาไม่เจอเลย")
    assert LONG_NOW["small"] in th and "เขียนสิ่งที่เกิดขึ้นเป็นประโยคเดียว" not in th
    en = compose("my cat is missing")
    assert GUIDE_EN["cat"]["now"] in en and "Answered from the system's equations" in en


def test_app_feeds_the_guide_to_the_ai():
    src = (ROOT / "app.py").read_text(encoding="utf-8")
    assert "_pet_hint(_pk, user_input, followup=_pk_next)" in src
