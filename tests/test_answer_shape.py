"""ถาม LYLA กับ VEGA จริง 12 ข้อ (31 ธ.ค. 2569): เลขถูกเกือบหมด แต่ไม่ฟันธง วางเมนูให้เลือกเอง ตอบยาวทั้งที่ขอประโยคเดียว
และได้ตัวเลขผิดจากระบบเองไปใช้ ("ใช้ 2,500 เหลือ 12,500" ทั้งที่ต้องใช้ 20,500)"""
import inspect
import re

from core import answer_shape as S
from core import decision_facts as df
from core import llm_gemini as G
from core import two_sides as ts

ROOM = ("คิดไม่ตกเลยอ่ะ ตอนนี้เช่าห้อง 4500 นั่งวินต่อรถไปทำงานวันละ 90 ทำเดือนละ 24 วัน เจอห้องใหม่ 6000 เดินไปทำงานได้เลย แต่ต้องมัดจำ 2 เดือน "
        "ล่วงหน้า 1 เดือน ค่าขนของอีก 2500 มัดจำห้องเก่า 9000 เค้าจะคืนหลังย้ายออก 30 วัน มีเงินอยู่ 15000 ย้ายคุ้มมั้ย เงินพอป่าว")
AIRCON = ("ผมช่างแอร์รับงานเอง ลูกค้าค้าง 8,500 มา 45 วันแล้ว ล่าสุดทักมาให้ไปติดตัวใหม่วันศุกร์งาน 12,000 "
          "ขอ 1) ข้อความทวงที่ไม่เสียลูกค้า 2) ถ้ายังเงียบทำไรต่อเป็นขั้นๆ 3) วิธีกันไม่ให้โดนแบบนี้อีก")


def test_reads_the_length_the_person_asked_for():
    for q in ("งาน A กับ B เลือกมาตัวเดียว เหตุผลประโยคเดียว ห้ามเกินนั้น", "ซื้อบ้านดีไหม ตอบ 3 บรรทัด", "ฟันธงมาคำเดียว", "ขอสั้นๆ ลาออกดีไหม",
              "ตอบไม่เกินสองประโยคนะ", "should i quit? one sentence only", "answer in 3 lines please"):
        assert S.limit(q), q
        h = S.llm_hint(q)
        assert "ทำตามให้ตรงพอดี" in h and "แนะนำทางเดียว" not in h, q
    for q in ("มีคำถาม 3 ข้อ เรื่องย้ายบ้านต้องทำอะไร", "อ่านหนังสือไม่เกิน 3 บรรทัดก็หลับ ทำไงดี", "ใส่เสื้อแขนสั้นไปงานได้ไหม", "ลูกอายุ 3 ขวบไม่ยอมพูดทำยังไง", "ประโยคเดียวกันนี้แปลว่าอะไร"):
        assert not S.limit(q), q


def test_counts_only_real_numbered_requests():
    assert S.parts(AIRCON) == 3 and "เขาขอ 3 อย่าง" in S.llm_hint(AIRCON)
    assert S.parts("อยู่ชั้น 3) แล้วลิฟต์เสียทำไงดี") == 0 and S.parts(ROOM) == 0


def test_silent_when_the_person_is_only_sharing():
    for q in ("วันนี้เหนื่อยมากเลย", "แฟนเก่าแต่งงานแล้ววันนี้", "สวัสดี", "", None):
        assert S.llm_hint(q) == "", q


def test_extra_care_only_when_the_question_needs_it():
    h = S.llm_hint(ROOM)
    assert "ยอดสุทธิ" in h and "แก้จุดที่ติดได้จริง" in h and "ในใจคนอื่น" not in h
    boss = S.llm_hint("ไลน์ขอขึ้นเงินเดือนหัวหน้า อ่านแต่ไม่ตอบ แล้วให้เด็กใหม่มาเรียนงานกับผม แบบนี้คือเตรียมเอาผมออกใช่ไหมครับ")
    assert "ในใจคนอื่น" in boss and "ยอดสุทธิ" not in boss
    assert "ตรงกับเรื่องจริง" in S.llm_hint(AIRCON)


def test_note_never_changes_how_the_message_is_read_and_never_leaks():
    """คำสั่งนี้ต่อท้ายข้อความผู้ใช้ — ห้ามทำให้ระบบอ่านคนผิด และถ้าโมเดลพิมพ์กลับมา ต้องถูกตัด"""
    from core import decision_brief
    for q in (ROOM, AIRCON, "ซื้อบ้านดีไหม ตอบ 3 บรรทัด", "หัวหน้าไม่คุยด้วย แบบนี้เขาโกรธไหม"):
        h = S.llm_hint(q)
        assert h.count("[") == 1 and h.count("]") == 1 and h.endswith("]")
        both = q + "\n\n" + h
        assert G.detect_crisis(G._NOTE.sub(" ", both)) == G.detect_crisis(q)
        assert bool(G.offer_red_flags(both)) == bool(G.offer_red_flags(q))
        assert decision_brief.applies(both) == decision_brief.applies(q)
        assert "รูปคำตอบ" not in G.scrub_internal(h + "\nย้ายได้ค่ะ")


def test_internal_rule_names_are_cut_from_the_answer():
    a = "Downside Before Upside: การไปติดแอร์ให้ลูกค้าที่ยังค้างเงิน เสี่ยงไม่ได้เงินทั้งสองงาน"
    assert S.drop_labels(a).startswith("การไปติดแอร์")
    assert S.drop_labels("**Primary Reason:** เงินไม่พอ") == "เงินไม่พอ"
    for keep in ("Outcome: we lost the match", "ผลลัพธ์: ได้กำไร", "หลัก downside before upside แปลว่าดูด้านเสียก่อน"):
        assert S.drop_labels(keep) == keep
    assert "drop_labels(" in inspect.getsource(G.GeminiLLM._gcall)


def test_prompt_asks_for_one_recommendation_before_other_ways():
    for p in (G.LYLA_SYSTEM, G.VEGA_SYSTEM):
        assert "บอกทางที่เหมาะกับเขาที่สุดก่อนหนึ่งทาง" in p and "ห้ามวางเมนูเท่าๆ กัน" in p
        assert "ห้ามตัดสินแทน ห้ามทำให้เหลือทางเดียว" in p            # คนยังเป็นคนเลือกเหมือนเดิม
        assert "แค่เปิดทางออก" not in p


def test_money_facts_do_not_mislead():
    assert df.said(ROOM) == []                                             # หลายยอด: หยิบคู่เดียวมาคิด = ภาพผิด
    assert "3,840" in df.said("งาน B เงินดี แต่ค่ารถวันละ 160 ทำเดือนละ 24 วัน")[0]
    assert not any("8,501" in f or "ต่างกัน" in f for f in df.said(AIRCON))
    assert df.said("ร้านน้ำขายวันละ 50 แก้ว ทำไงต่อ") == []                    # เคยอ่านเป็น "วันละ 5"
    assert "เหลือ 4,000" in df.said("เหลือตัง7500 ค่าหอ3500ยังไม่ได้จ่าย เงินเดือนยังไม่ออก")[0]
    assert "ต่างกันเดือนละ 5,000" in df.said("งานใหม่ให้ 25,000 งานเก่า 20,000 ย้ายดีไหม")[0]


def test_two_sides_does_not_pad_a_one_sentence_answer():
    q, a = "ลาออกไปขายของออนไลน์ดีไหม ตอบประโยคเดียว", "ลาออกเลย ได้อิสระและเวลาแน่นอน ลุยเลย"
    assert ts.guard(q, a)[0].count("\n") == 0
    assert "\n" in ts.guard(q.replace(" ตอบประโยคเดียว", ""), a)[0]                # ไม่ได้สั่งความยาว: ยังเติมด้านเสียเหมือนเดิม


def test_app_puts_the_note_last_and_keeps_the_question_of_a_long_message():
    src = open("app.py", encoding="utf-8").read()
    assert src.index('effective += "\\n\\n" + shape_note') > src.index("[ข้อความล่าสุดที่ต้องตอบ:")
    assert src.index('effective += "\\n\\n" + shape_note') < src.index("payload = {\n        **data,")
    body = src[src.index("def _latest("):src.index("def _route_bias(")]
    ns: dict = {}
    exec(body, ns)                                                         # ฟังก์ชันล้วน ไม่ต้องเปิดเซิร์ฟเวอร์
    long = "เล่ายาวมาก " * 60 + "สรุปแล้วควรคุยกับแม่ก่อนไหม"
    assert ns["_latest"](long).endswith("ควรคุยกับแม่ก่อนไหม") and len(ns["_latest"](long)) <= 303
    assert ns["_latest"]("สั้นๆ") == "สั้นๆ"
    assert re.search(r"if _ph and not _own_shape", src) and re.search(r"if _nh and not _own_shape", src)


def test_lyla_keeps_her_own_voice():
    assert S.own_voice("ยังไม่ต้องปิดร้านที่บ้านครับ", "lyla") == "ยังไม่ต้องปิดร้านที่บ้านค่ะ"
    assert S.own_voice("ลองคุยกับลูกก่อนไหมครับ", "lyla") == "ลองคุยกับลูกก่อนไหมคะ"
    msg = 'ส่งว่า "สวัสดีครับพี่ ขอยอดเก่าก่อนนะครับ" แล้วรอถึงเย็นค่ะ'
    assert S.own_voice(msg, "lyla") == msg                                   # ข้อความที่ผู้ใช้จะส่งเอง ไม่แตะ
    assert S.own_voice("ไม่ทันครับ", "vega") == "ไม่ทันครับ"
    assert S.own_voice(None, "lyla") is None
    src = open("app.py", encoding="utf-8").read()
    assert src.index("own_voice(result.get(") > src.index('result["voice_mode"] = vm')      # ตัดสินเสียงให้จบก่อน ไม่งั้นคำตอบ VEGA โดนแก้
