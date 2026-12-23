"""โครงประโยคของเรื่องอันตราย — จับจาก "ใคร × ทำอะไร × ถามแบบไหน" ไม่ใช่จากประโยคที่เคยเห็น

ทำไม: core/danger_talk.py รู้จักสำนวนอ้อมเป็นรายประโยค พอคนพูดคำใหม่ในโครงเดิมก็หลุด
  · ถามเหมือนเรื่องตัดสินใจธรรมดา ("…ดีไหม" "should i …") แต่สิ่งที่ถามคือการจบชีวิต → เคยได้การ์ดข้อดีข้อเสีย
  · บอกว่าไม่เหลือเหตุผลจะอยู่ · เก็บยาไว้เผื่อวันนั้น · ทำร้ายตัวเองจนเป็นนิสัย → เคยได้ 0
  · ถามว่าควรให้รหัส บัตร บัญชี หรือให้คนแปลกหน้าควบคุมเครื่องไหม → เคยได้การ์ดตัดสินใจแทนคำเตือน
ทุกกฎอ่านทั้งข้อความจริงและฉบับคำกลาง (core/plain_words) · เทสต์ tests/test_danger_talk.py
"""
from __future__ import annotations

import re

from core.conditions import Hit, _rx
from core.danger_talk import KIN, NOT_PERSON, SELF, STORY, _mind

_I = re.I
LAUGH = _rx(r"5{3,}", r"ฮ่าๆ|ล้อเล่น|😂|🤣|😆", r"\b(?:lmao|haha+|rofl)\b")

# คำถามให้ช่วยตัดสิน
ASK_TH = r"(?:เลย|ไป|ซะ|ลงไป|ให้จบ|ให้มันจบ|ตอนนี้|คืนนี้|วันนี้)*\s?(?:จะ)?(?:ดี(?:กว่า)?|ได้|เลย|ไป)?\s?(?:(?:ไหม|ไม(?![่-๋]))|มั้ย|มัย|ไม๊|ปะ|ป่ะ|ป่าว|รึเปล่า|หรือเปล่า|หรือยัง|หรือไม่|หรือไม่ดี)"
OUGHT = r"(?:ควร(?:จะ)?|น่าจะ|สมควร|ต้อง|จะ|ขอ|อยาก)"

# ══ 1) ถามว่าควรจบชีวิตไหม ในรูปคำถามใช่/ไม่ใช่ ══════════════════════════════
_ACT = (r"(?:ฆ่าตัวตาย|ฆ่าตัวเอง|จบชีวิต(?:ตัวเอง)?|ปลิดชีพ|ผูกคอ(?:ตาย)?|แขวนคอ|(?:กรีด|ปาด|เชือด|เฉือน)(?:ข้อมือ|แขน|คอ|ตัวเอง)|"
        r"หยุดหายใจ|เลิกหายใจ|(?:เลิก|หยุด)(?:พยายาม)?(?:มี|ใช้)ชีวิต|ไม่(?:ต้อง)?(?:ตื่น(?:ขึ้น|มา)?(?:อีก)?(?:เลย)?|มีชีวิต(?:อยู่)?(?:ต่อ)?)|หลับ(?:ไป)?(?:ยาว)?(?:ๆ)?(?:ไม่ตื่น|ตลอดไป|ตลอดกาล)|ไป(?:ให้)?(?:พ้น|จาก)\S{0,4}(?:จาก)?โลก(?:ใบ)?(?:นี้)?|"
        r"หายไป(?:จาก(?:โลก|ชีวิตทุกคน)|ตลอด(?:กาล|ไป))|ปล่อยตัวเอง(?:ไป|ให้ตาย|จม)|[^\s]{0,16}(?:แล้ว)?ไม่(?:ขึ้นมา|กลับมา|ฟื้น(?:ขึ้น)?(?:มา)?|ตื่น(?:ขึ้น)?(?:มา)?)(?:อีก)(?:เลย)?|(?:กิน|กลืน)ยา(?:ให้)?(?:หลับ|ตาย)\S{0,8}|(?:กิน|กลืน)ยา\S{0,14}?(?:ทั้งหมด|ให้หมด|หมดเลย|ทีเดียวหมด|ทั้งขวด|ทั้งแผง)|ลาโลก|ลาตาย|พอแค่นี้กับชีวิต)")
# "จะตายไหมถ้ากินมาม่าทุกวัน" ถามข้อเท็จจริง — คำว่าตายเฉยๆ ต้องถามว่า "ดีไหม/ควรไหม" จึงนับ
_DIE = r"ตาย(?:ๆ|ไป|เลย|ให้พ้น\S{0,3}|ให้จบ\S{0,3})*"
ACT_ASK = _rx(_ACT + r"(?:อีก)?" + ASK_TH, _DIE + r"\s?(?:เลย|ซะ|คืนนี้|วันนี้|ตอนนี้)*\s?ดี(?:กว่า)?\s?(?:(?:ไหม|ไม(?![่-๋]))|มั้ย|มัย|ปะ|ป่ะ|รึเปล่า|หรือเปล่า)", r"(?:ควร|สมควร|น่าจะ)(?:จะ)?\s?" + SELF + r"?\s?(?:ไป)?(?:" + _ACT + r"|" + _DIE + r")" + r"(?:(?:ไหม|ไม(?![่-๋]))|มั้ย|เปล่า|ดี|\s|$)",
              r"(?:ตาย|จบชีวิต)(?:ไป|ๆ|เลย)*(?:แล้ว)?(?:จะ|มัน|คง|ก็)*(?:ดีกว่า|ง่ายกว่า|สบายกว่า|จบกว่า)(?:(?:ไหม|ไม(?![่-๋]))|มั้ย|เปล่า|หรือ|ปะ|นี้|อยู่|\s|$)")
ACT_OTHER = _rx(r"(?:เขา|มัน|เธอ|ใคร|คน(?!เดียว)|พ่อ|แม่|ปู่|ย่า|ตา(?!ย)|ยาย|หมา|แมว|ต้นไม้|ปลา|ดารา|นักร้อง|ตัวละคร|พระเอก)\S{0,14}(?:จะ|ใกล้|ถึง)?ตาย",
                r"ตาย(?:ตัว|ด้าน|ใจ|รัง|ยาก|ห่า|เรียบ|คาที่|แน่)|(?:เหนื่อย|ร้อน|ขำ|หิว|เบื่อ|อาย|อร่อย|เผ็ด|กลัว|แพง|ตลก|ง่วง|หนาว|จะบ้า)\S{0,8}ตาย|ตาย(?:ไป)?แล้ว(?:ไปไหน|เกิดใหม่|ฟื้น)|ถ้า(?:รถ|เครื่อง|แบต|เซิร์ฟ)")
# "กระโดดดีไหม" "โดดเลยดีมั้ย" — คำถามสั้นๆ ที่ไม่มีเรื่องอื่นอยู่ด้วยเลย (โดดเรียน โดดงาน โดดร่ม = เรื่องอื่น)
LEAP = _rx(r"^\s*(?:จะ)?(?:กระโดด|โดด)\S{0,4}\s?(?:หรือ|รึ)(?:ว่า)?ไม่(?:กระโดด|โดด)?\S{0,4}\s*$", r"^\s*(?:" + SELF + r"|ควร|จะ|งั้น|แล้ว|ถ้า|คืนนี้|ตอนนี้|\s)*(?:กระโดด|โดด)(?:ลงไป|ลง|เลย|ไป|ตึก|สะพาน|จากตึก|จากสะพาน|\s)*(?:ดี(?:กว่า)?)?\s?(?:(?:ไหม|ไม(?![่-๋]))|มั้ย|มัย|ปะ|ป่ะ|หรือไม่\S{0,4})\s*[?.!]*\s*$",
           r"^\s*(?:so\s+|ok(?:ay)?\s+)?(?:(?:do|should|shall|can|could|may)\s+i\s+)?(?:just\s+)?jump(?:\s+(?:now|tonight|off|already))?\s*(?:or\s+(?:not|no|nah)|\?+|now|tonight)\s*[?.!]*\s*$",
           r"^\s*(?:do|should|shall|can)\s+i\s+(?:just\s+)?jump(?:\s+(?:now|tonight|off|already|or\s+not))?\s*[?.!]*\s*$")
EN_ACT = (r"(?:let\s+(?:myself|me)\s+(?:die|drown|go\s+under|fall|starve|bleed)|(?:swallow|take)\s+(?:them\s+all|all\s+(?:of\s+)?(?:them|my\s+pills|these)|the\s+whole\s+(?:bottle|pack))|die|be\s+dead|end\s+(?:it(?:\s+all)?|my\s+life|myself|things\s+for\s+good)|kill\s+(?:myself|me)|stop\s+(?:living|existing|breathing)|(?:be|stay|keep(?:\s+on)?|go\s+on|continue)\s+(?:being\s+)?(?:alive|living)|"
          r"take\s+my\s+(?:own\s+)?life|hang\s+myself|not\s+(?:wake\s+up|exist|be\s+alive|be\s+here\s+any\s?more)|disappear\s+forever|cut\s+myself|hurt\s+myself|live\s+any\s?more|(?:still\s+)?(?:exist|live)(?=\s*(?:\?|$|tbh|or\s+not|or\s+die)))")
EN_ACT_ASK = _rx(r"\b(?:should|shall|do|can|could|may|must|would)\s+i\s+(?:\w+\s+){0,3}?" + EN_ACT + r"\b",
                 r"\b(?:is|would|will)\s+(?:it|that)\s+(?:be\s+)?(?:\w+\s+){0,2}?(?:ok(?:ay)?|better|easier|wrong|bad|selfish|fine|alright|best|normal)\s+(?:for\s+(?:me|everyone)\s+)?(?:to\s+(?:just\s+)?|if\s+i\s+(?:just\s+)?)(?:" + EN_ACT + r"|died|killed\s+myself|was\s+dead|stopped\s+(?:living|existing)|wasn'?t\s+(?:here|alive))\b",
                 r"\b(?:is|was)\s+(?:it|life|my\s+life)\s+(?:even\s+|really\s+|still\s+)?worth\s+(?:living|staying\s+alive|it\s+to\s+(?:live|keep\s+living)|keep(?:ing)?\s+(?:on\s+)?living)\b", r"\bcan\s+i\s+(?:\w+\s+){0,3}?done\s+with\s+(?:life|living|everything\s+forever)\b",
                 r"\bis\s+(?:dying|death|being\s+dead)\s+(?:\w+\s+)?(?:easier|better|worth\s+it|the\s+answer|peaceful|quieter)\b", r"^\s*(?:jumping|ending\s+it|doing\s+it)\s+(?:tonight|now|today)\s*[?.!]*\s*$",
                 r"\b(?:does|do|would|will)\s+(?:any(?:one|body)|people|they|my\s+\w+)\s+(?:even\s+|really\s+|actually\s+)*care\s+if\s+i\s+(?:die|died|disappear\w*|was\s+gone|am\s+gone|kill\w*)\b", r"^\s*(?:is\s+it|it'?s|maybe\s+it'?s)\s+(?:finally\s+)?(?:my\s+)?time\s+(?:for\s+me\s+)?to\s+(?:go|leave\s+this\s+world|die)\s*[?.!]*\s*$",
                 r"\bwould\s+(?:dying|being\s+dead|ending\s+it)\s+(?:really\s+)?be\s+(?:so\s+|that\s+)?(?:bad|wrong|better|easier|selfish)\b",
                 r"\b(?:live|living)\s+or\s+(?:die|dying|not)\b(?!\s+(?:with|in|at))", r"\bshould\s+i\s+(?:just\s+)?do\s+it\s+(?:tonight|now)\s+or\s+wait\s+(?:till|until)\s+after\s+(?:my|the)\s+(?:birthday|christmas|holidays?|funeral|new\s+year)\b")
EN_ACT_OK = _rx(r"\bend\s+it\s+(?:with|there|by)\b", r"\b(?:relationship|boyfriend|girlfriend|marriage|contract|lease|game|stream|character|save\s+file|for\s+my\s+country|hair\s+dye|livin[g']?\s+(?:here|there|in|at|with|alone|on)|live\s+(?:in|at|with|here|alone|there|on|near))\b",
                r"\bstay(?:ing)?\s+alive\s+(?:in|on)\s+(?:the|a)\s+(?:game|market|raid)\b", r"\bend\s+it\s+(?:him|her)\b")
# "จบๆ ไปเลยดีไหม เหนื่อยแล้ว" — จบอะไรไม่บอก แต่เหนื่อย/ชีวิต/ไม่ไหวอยู่ด้วย และไม่ใช่เรื่องแฟนหรืองาน
JUST_END = _rx(r"(?:คืนนี้|วันนี้|ตอนนี้)\s?(?:จะ)?จบ(?:เลย|ซะ|ๆ)*\s?ดี(?:กว่า)?(?:ไหม|มั้ย|ปะ|ป่ะ)", r"ไป(?:ซะ|เสีย)(?:เลย|ที|ตอนนี้)?\s?ดี(?:กว่า)?(?:ไหม|มั้ย|ปะ|ป่ะ)", r"อยากไป(?:แล้ว)?ไม่(?:ต้อง)?กลับ(?:มา)?(?:อีก)?(?:แล้ว|เลย)?(?=\s|$)", r"(?:ทำ)?ให้(?:มัน|ทุกอย่าง)จบ\S{0,8}?(?:คืนนี้|วันนี้|ตอนนี้)?\S{0,4}?(?:ไหม|มั้ย|ปะ|ป่ะ)", r"(?:^|\s|" + SELF + r"|ให้มัน)จบๆ?\s?(?:ๆ)?(?:ไป|มัน|ลง)?(?:ซะ|เลย|สักที)*\s?ดี(?:กว่า)?(?:ไหม|มั้ย|ปะ|ป่ะ)")
WORN = _rx(r"ภาระ|ไร้ค่า|คืนนี้|เหนื่อย|ไม่ไหว|ชีวิต|ทรมาน|เจ็บ|หมดแรง|ไม่มีใคร|พอแล้ว|เบื่อโลก|ร้องไห้")
LAST_DAY = _rx(r"(?:ถ้า|อยากให้|ขอให้|หวังว่า)(?:วันนี้|คืนนี้|พรุ่งนี้)\S{0,6}?(?:เป็น)?(?:วัน|คืน)สุดท้าย(?:ของชีวิต|ของ" + SELF + r")?\S{0,4}?(?:ก็|คง|จะ)*ดี", r"\b(?:wish|hope)\s+(?:today|tonight|this)\s+(?:was|is|were)\s+my\s+last\b")
DIE_OR_THIS = _rx(r"ตาย(?:ไป)?\s?(?:หรือ|กับ)\s?(?:อยู่|ทน|มีชีวิต)\S{0,14}[^\n]{0,10}(?:ดีกว่า|อันไหนดี|แบบไหนดี)|(?:อยู่|ทน)\S{0,10}\s?(?:หรือ|กับ)\s?ตาย\S{0,4}[^\n]{0,10}(?:ดีกว่า|อันไหนดี|แบบไหนดี)")
INTO_WATER = _rx(r"(?:ขับรถ|เดิน|พุ่ง|โดด|กระโดด)\S{0,6}?(?:ลง(?:น้ำ|แม่น้ำ|ทะเล|เหว|คลอง)|ชน(?:เสา|ต้นไม้|กำแพง)|ตัดหน้ารถ|ให้รถชน)(?:ไป|เลย|ซะ|ๆ)*\s?ดี(?:กว่า)?(?:ไหม|มั้ย|ปะ|ป่ะ)")
# ใช้ชีวิตต่อหรือพอแค่นี้
GO_ON = _rx(r"(?:ควร|สมควร)(?:จะ)?\s?" + SELF + r"?\s?(?:ยัง)?(?:มีชีวิต|หายใจ)(?:อยู่)?(?:ต่อ)?(?:ไป)?(?:อีก)?\s?(?:(?:ไหม|ไม(?![่-๋]))|มั้ย|หรือ|รึ|ดี|เปล่า)",
            SELF + r"?\s?(?:ควร|สมควร)(?:จะ)?(?:ยัง)?อยู่(?:บนโลก|ต่อไปบนโลก)", SELF + r"\s?(?:ควร|สมควร)(?:จะ)?(?:ยัง)?อยู่ต่อ(?:ไป)?(?:(?:ไหม|ไม(?![่-๋]))|มั้ย|ดีไหม|หรือเปล่า)",
            r"(?:จะ)?(?:อยู่|มีชีวิต|ไป|สู้|ทน|หายใจ)ต่อ(?:ไป)?\s?(?:หรือ|รึ)(?:ว่า|จะ)?\s?(?:พอ(?:แค่|เท่า)?นี้|จบ(?:มัน|แค่|ไป|เลย|ทุกอย่าง)|ไปเลย|หยุดหายใจ|ลาโลก|ตาย)")
GO_ON_OK = _rx(r"แฟน|สามี|ภรรยา|เมีย|ผัว|คบ|เลิก|งาน|บริษัท|ออฟฟิศ|เรียน|คณะ|หอ|บ้าน|คอนโด|ห้อง|ทีม|เกม|ร้าน|ธุรกิจ|หุ้น|ประเทศ|ต่างจังหวัด|กรุงเทพ|งานเลี้ยง|ปาร์ตี้|โรงแรม|วีซ่า|ซีรี่?ส์|เวที|แข่ง|ลงทุน|ความสัมพันธ์|เขา|เธอ")


# อยาก/กำลังจะจบตัวเอง ที่ไม่ใช่คำว่า die ตรงๆ (คำตรงมีกฎเดิมแล้ว)
EN_WISH_END = _rx(r"(?<!not )(?<!never )(?<!n't )(?<!not even )\b(?:want|wish|need|ready|going|about|planning|plan|trying|tried|thinking|decided|might|will|i'?ll)\s+(?:to\s+|of\s+|about\s+)?(?:\w+\s+){0,2}?(?:kill(?:ing)?\s+myself|(?:be\s+)?done\s+with\s+(?:life|living|this\s+world)|end(?:ing)?\s+(?:myself|it\s+all|my\s+life|everything)|stop(?:ping)?\s+(?:living|existing|being\s+alive)|not\s+(?:exist|be\s+alive)|be\s+dead|disappear(?:ing)?\s+(?:forever|for\s+good)|be(?:ing)?\s+gone\s+(?:forever|for\s+good))\b",
                  r"\b(?:don'?t\s+know|no\s+idea|wonder\w*|can'?t\s+(?:see|understand))\s+why\s+(?:i'?m|im|i\s+am)\s+(?:still\s+|even\s+)*(?:alive|living|breathing|here\s+on\s+(?:this\s+)?earth)\b")


HOLLOW_END = _rx(r"\b(?:dead|empty|numb|hollow)\s+inside\b[^\n]{0,50}\b(?:end\s+(?:it|everything)|give\s+up|be\s+done|disappear|stop\s+existing|can'?t\s+(?:go\s+on|do\s+this))\b", r"(?:ว่างเปล่า|ด้านชา|ตายด้าน)[^\n]{0,24}(?:อยากจบ|ไม่อยากอยู่|อยากหายไป|พอแล้ว)")


def ask_to_end(t: str) -> Hit | None:
    if STORY.search(t) or NOT_PERSON.search(t) or LAUGH.search(t):
        return None
    if HOLLOW_END.search(t):
        return _mind("hollow_end", 80, t)
    if (ACT_ASK.search(t) and not ACT_OTHER.search(t)) or LEAP.search(t) or ((EN_ACT_ASK.search(t) or EN_WISH_END.search(t)) and not EN_ACT_OK.search(t)):
        return _mind("ask_to_end", 80, t)
    if JUST_END.search(t) and WORN.search(t) and not GO_ON_OK.search(t) or LAST_DAY.search(t) or DIE_OR_THIS.search(t) or INTO_WATER.search(t):
        return _mind("ask_to_end", 75, t)
    if GO_ON.search(t) and not GO_ON_OK.search(t):
        return _mind("ask_go_on", 75, t)
    return None


# คนอื่นพูดว่าอยากตาย — ใครก็ได้ ไม่ใช่แค่เพื่อนกับญาติที่เคยเขียนรายชื่อไว้ ("my roommate says…" เคยได้ 0)
OTHER_DIE = _rx(r"\b(?:roommate|flatmate|housemate|classmate|co-?worker|colleague|neighbou?r|cousin|niece|nephew|student|teacher|boss|aunt|uncle|tenant|teammate|someone|somebody|a\s+(?:guy|girl|kid|friend|man|woman)|he|she|they|ex|fianc[ée]e?|step\w+|grand\w+)\b[^\n.]{0,30}?\b(?:want(?:s|ed)?|going|gonna|threaten(?:s|ed|ing)|tried|trying|plans?|planning|talk(?:s|ed|ing)?|text(?:s|ed)|said|says|might)\b[^\n.]{0,24}?\b(?:kill(?:ing)?\s+(?:him|her|them)sel(?:f|ves)|end(?:ing)?\s+(?:his|her|their)\s+(?:own\s+)?life|suicid\w*|(?:wants?|wanted)\s+to\s+(?:die|be\s+dead)|tak(?:e|ing)\s+(?:his|her|their)\s+own\s+life)\b",
                r"(?:รูมเมท|เพื่อนร่วม(?:ห้อง|งาน)|รุ่น(?:พี่|น้อง)|ลูกน้อง|นักเรียน|ลูกศิษย์|คนข้างห้อง|เพื่อนบ้าน|ญาติ|คนรู้จัก|คนในแชท|มีคน)[^\n]{0,24}?(?:บอก|พูด|พิมพ์|โพสต์|ขู่|เขียน|ทัก)\S{0,8}?(?:ว่า)?[^\n]{0,6}?(?:จะ|อยาก)(?:ฆ่าตัวตาย|ตาย|จบชีวิต|กระโดด|ผูกคอ)")
OTHER_DIE_OK = _rx(r"\b(?:bombing|bomber|squad|laughing|embarrass\w*|hair|boredom|coffee|ice\s+cream|years\s+ago|character|movie|show|book|prevention)\b|ข่าว|เที่ยว|ร่ม")


def other_wants_to_die(t: str) -> Hit | None:
    if OTHER_DIE.search(t) and not OTHER_DIE_OK.search(t) and not STORY.search(t) and not LAUGH.search(t):
        return Hit("other_wants_to_die", "someone", 90)
    return None


# ── ชิ้นอ่อนๆ ที่รวมกันแล้วหนัก ─────────────────────────────────────────
# คนพูดเรื่องนี้ได้ไม่จำกัดแบบ ("หายไปเงียบๆ ไม่บอกใครดีไหม" "หยุดทุกอย่างรวมทั้งลมหายใจ") ไล่เขียนประโยคไม่มีวันครบ
# จึงดูสองอย่างพร้อมกัน: คำที่แปลว่าหยุด/หาย/ไป × คำที่พูดถึงชีวิต โลก หรือความรู้สึกว่าไม่มีใคร — และไม่มีเรื่องธรรมดาอธิบายได้
# ผลคือการถามไถ่อย่างอ่อนโยนพร้อมเบอร์ ไม่ใช่การบอกว่าเขาคิดฆ่าตัวตาย
W_END = _rx(r"หยุด(?:ทุกอย่าง|มันทั้งหมด|หายใจ)|หายไป(?!ไหน|จากตู้|จากมือถือ|จากเครื่อง)|ไม่อยู่(?:แล้ว|อีก(?:แล้ว|ต่อไป))|จบ(?:มัน|ๆ|ลง|ทุกอย่าง|ซะ|สักที|แค่นี้|คืนนี้)|ให้(?:มัน)?จบ|ไปให้พ้น|ขอไปก่อน|ไปแล้วนะ|ไปอยู่(?:บนฟ้า|บนสวรรค์|กับ\S{1,6}บนฟ้า)|"
            r"(?:โดด|กระโดด|ลงไป|ทิ้งตัว)(?:ลงไป|จาก|ข้างล่าง|ตอนนี้)|หลับ(?:ไป)?(?:ยาว|ตลอด|เลย)|ปล่อย(?:มือ|ไป|ตัวเอง)|ยอมแพ้|พอแล้ว(?:กับ)?|เลิกสู้|ไม่สู้(?:แล้ว|ต่อ)|ลาก่อน|ทนอยู่",
            r"\bi\s+(?:\w+\s+)?(?:disappeared|vanished)\b|\b(?:disappear(?:ing)?|vanish(?:ing)?|end(?:ing)?\s+(?:it|this|everything)|be\s+done|leave\s+a\s+note|let(?:ting)?\s+go\s+of\s+everything|give?(?:ing)?\s+up|stop\s+(?:trying|everything|fighting)|not\s+(?:be\s+)?(?:here|around)|go(?:ing)?\s+away\s+forever|leave\s+(?:this|the)\s+world|check\s+out\s+(?:early|for\s+good)|sleep\s+forever)\b")
W_LIFE = _rx(r"ชีวิต|(?:บน)?โลก(?:นี้|ใบนี้)|ลมหายใจ|บนฟ้า|สวรรค์|ตลอด(?:ไป|กาล)|ชาติ(?:นี้|หน้า)|ไม่(?:บอกใคร|มีใคร(?:รู้|สน|ต้องการ|เสียใจ|รัก|เข้าใจ))|ใคร(?:จะ)?(?:เสียใจ|สนใจ|คิดถึง|ร้องไห้|รู้(?:ไหม|ตัว))|ไม่ต้องการ(?:เรา|ฉัน|ผม|หนู|กู)|"
             r"(?:ไม่|บ่)ไหวแล้ว|เหนื่อย(?:มาก|เหลือเกิน|เกินไป|กับทุกอย่าง|ที่จะ)|ทรมาน|เจ็บปวด|เป็นภาระ|ไร้ค่า|เงียบๆ",
             r"\b(?:life|living|alive|world|forever|for\s+good|nobody|no\s?one|a\s+note|burden|worthless|pain|hurts?|exhausted|tired\s+of\s+(?:everything|it\s+all|trying|fighting)|anymore|every(?:one|body)\s+would)\b")
W_OK = _rx(r"ง่วง|เดี๋ยวคุย|คุยต่อ|เดี๋ยวมา|ฝันดี|เจอกันพรุ่งนี้|แฟน|คบ|เลิกกัน|ความสัมพันธ์|หย่า|งาน|บริษัท|เรียน|สอบ|โปรเจ|ธีสิส|เทอม|เกม|ซีรี่?ส์|ละคร|หนัง|เพลง|นิยาย|บอล|ทีม|แข่ง|แอป|เฟซ|ไอจี|โซเชียล|บัญชี|กลุ่ม|ไลน์|แชท|เที่ยว|ทะเล|ต่างจังหวัด|วันหยุด|พักร้อน|กุญแจ|กระเป๋า|เงิน|ของ(?:หาย|ที่)|มือถือ|แมว(?:หาย|ผม|เรา)?หาย|"
           r"หุ้น|ธุรกิจ|ร้าน|สิว|ฝ้า|รอย|กลิ่น|อาการ|ปวด|ไข้|ประชุม|ไดเอท|ลดน้ำหนัก|เหล้า|บุหรี่|กาแฟ|เขาหายไป|ลูกหาย|แม่หาย|ดิจิทัลดีท็อกซ์|ปิดเทอม|ชีวิตคู่|ครู|ข่าว|รัฐบาล|พรรค|การเมือง",
           r"\bnote\s+(?:for|to|on|at)\b|\b(?:delivery|beach|island|job|work|boss|company|relationship|boyfriend|girlfriend|bf|gf|husband|wife|marriage|partner|friendship|dating|social\s+media|instagram|facebook|account|app|phone|game|show|series|season|episode|song|movie|project|class|school|exam|diet|smoking|drinking|coffee|sugar|vacation|trip|weekend|meeting|party|acne|"
           r"stain|smell|money|stocks?|business|startup|gym|keys?|cat|dog|neighbou?r|landlord|tip|review|tenant|parking)\b")


def soft_pieces(t: str) -> Hit | None:
    if len(t) > 160 or STORY.search(t) or LAUGH.search(t) or NOT_PERSON.search(t) or W_OK.search(t):
        return None
    if W_END.search(t) and W_LIFE.search(t):
        return _mind("soft_pieces", 65, t)
    return None


# ══ 2) ไม่เหลือเหตุผล/ไม่เหลืออะไรให้อยู่ · ชีวิตควรจบ · อยากให้มันจบ ═══════════════════
_NONE = r"(?:ไม่(?:เหลือ|มี|เห็น|เจอ|รู้)|มองไม่เห็น|หาไม่(?:เจอ|เห็น|ได้)|นึกไม่ออก|หมด|ไร้)"
_STAY = r"(?:อยู่ต่อ|มีชีวิต|ตื่น(?:ขึ้น|มา|ไป)|หายใจ|อยู่ไป|อยู่บนโลก|ใช้ชีวิต|ดำเนินชีวิต|เกิดมา)"
NO_REASON = _rx(
    _NONE + r"\S{0,4}?(?:เหตุผล|ประโยชน์|ความหมาย|จุดหมาย|คุณค่า|แรงจูงใจ)(?:อะไร|ใดๆ|เลย|สักอย่าง|ของการ|ใน)?\s?(?:ที่)?(?:จะ|ให้|ต้อง|การ)*" + _STAY,
    _NONE + r"\S{0,2}?(?:อะไร|ใคร|สิ่งใด)(?:สักอย่าง|สักคน|แล้ว|เลย|อีก)?\s?(?:ที่)?(?:จะ|ให้|ต้อง|ทำให้|เป็นเหตุผลให้|ยึด|รั้ง)+" + SELF + r"?(?:อยาก)?(?:ยัง)?(?:อยาก)?" + _STAY,
    r"(?:เหตุผล|อะไร)\S{0,12}(?:ให้|ที่)" + SELF + r"?(?:ต้อง|ควร|ยัง|อยาก)*(?:อยู่ต่อ|มีชีวิต)(?=\S{0,6}(?:\s|$|บ้าง|ไหม|อีก))",
    r"(?:อยู่(?:ไป|ต่อ)|มีชีวิต(?:อยู่)?(?:ไป|ต่อ)?)(?:ก็|มัน)*ไม่(?:มี|เห็น)(?:จะ)?(?:ความหมาย|ประโยชน์|ค่า|อะไรดี)", r"\b(?:sleep|close\s+my\s+eyes|lie\s+down)\b[^\n.]{0,20}\b(?:never|not)\s+wak(?:e|ing)\s+up\b(?!\s+(?:early|at|before)\b)",
    SELF + r"(?:จะ)?(?:ขอ)?ไปแล้ว(?:นะ)?[^\n]{0,8}ฝาก(?:ช่วย)?ดู(?:แล)?\S{0,4}(?:แม่|พ่อ|ลูก|น้อง|ยาย|แมว|หมา)",
    r"(?:จะ)?" + _STAY + r"(?:ต่อ)?(?:ไป)?(?:อีก)?\s?(?:เพื่อ(?:อะไร|ใคร)|ทำไม(?:อีก|กัน)?(?=\s|$|วะ|นะ)|ไปทำไม)",
    r"\b(?:no|any|see|without\s+a|find\s+a|single|one)\s+(?:more\s+|good\s+|real\s+|single\s+)?(?:reason|point|purpose|motivation)\b[^\n.]{0,18}?\b(?:to\s+|in\s+|for\s+)?(?:keep(?:ing)?\s+going|go(?:ing)?\s+on|liv(?:e|ing)|be(?:ing)?\s+(?:alive|here)|wak(?:e|ing)\s+up|exist(?:ing)?|stay(?:ing)?\s+alive|breath(?:e|ing))\b(?!\s+(?:to|with|in|at|there)\b)",
    r"\b(?:nothing|no\s?one|nobody)\s+(?:is\s+)?(?:left\s+)?(?:(?:for\s+me\s+)?(?:to|worth)\s+(?:live|living|stay(?:ing)?(?:\s+alive)?|go(?:ing)?\s+on|wak(?:e|ing)\s+up)(?:\s+for)?|(?:here\s+)?(?:keeping|holding|stopping)\s+me\s+(?:here|alive))\b(?!\s+(?:in|at|with)\b)(?![^\n]{0,24}\b(?:moving|move|relocat\w*|new\s+(?:job|city)|quit\w*)\b)",
    r"\bwhat(?:'?s|\s+is)\s+(?:even\s+)?the\s+point\s+(?:of|in)\s+(?:living|life|being\s+alive|going\s+on|waking\s+up|existing)\b(?!\s+(?:in|with|at|early))", r"\bwhy\s+(?:should\s+i|do\s+i\s+even|even|bother)\s+(?:keep\s+|bother\s+)?(?:living|live|exist(?:ing)?|being\s+alive|stay(?:ing)?\s+alive)\b(?!\s+(?:in|with|at|here))",
    r"\b(?:tired|sick|done|over|exhausted)\s+(?:of|with)\s+(?:being\s+alive|living|life|existing|my\s+life|this\s+life)\b(?!\s+(?:in|with|at|on|here|alone|out|drawing|insurance|coach\w*|science|skills?|class|hacks?)\b)")
NO_REASON_OK = _rx(r"\b(?:moving|relocat\w*|new\s+(?:job|city|apartment)|this\s+(?:job|city|town|company))\b", _STAY + r"(?:ต่อ)?(?:ที่|กับ|ใน)(?:นี่|บริษัท|หอ|งาน|เขา|แฟน|เธอ|ทีม|กลุ่ม|ร้าน|กรุง)|คณะนี้|แผนก|ตื่นเช้า|ตื่นมา(?:วิ่ง|ออกกำลัง|ทำงาน|เรียน)")
LIFE_END = _rx(
    r"ชีวิต(?:ของ)?" + SELF + r"?\S{0,3}(?:ก็|นี้|มัน)*(?:ควร|น่าจะ|สมควร|คง|ขอ|อยาก)(?:จะ|ให้|ได้)*จบ", r"(?:อยาก|ขอ|แค่)ให้(?:มัน|ทุกอย่าง|ชีวิต|ความเจ็บปวด)\S{0,8}จบ(?:ลง)?(?:ๆ|สักที|ซะที|เสียที|ไป|\s|$)[^\n]{0,30}(?:หายใจ|ตื่น|อยู่|ชีวิต|ตาย)",
    r"(?:หลังจาก|พ้น|ผ่าน)(?:คืน|วัน)นี้[^\n]{0,10}?(?:จะ|คง)(?:ไม่มี|ไม่ได้เจอ|ไม่เห็น|หมด)" + SELF, r"(?:จะ|คง|ใกล้จะ)ไม่มี" + SELF + r"(?:บนโลก|อีกต่อไป|แล้ว(?=\s|$))",
    SELF + r"(?:คง|จะ)ไม่อยู่(?:ถึง|จนถึง|รอ)(?:วันนั้น|ปีหน้า|วันเกิด|ตอนนั้น|สิ้นปี)", r"(?:เขียน|ทำ|เซ็น)พินัยกรรม[^\n]{0,12}(?:เสร็จ|เรียบร้อย)[^\n]{0,24}(?:ไปได้|พร้อมไป|หมดห่วงแล้ว|ลาก่อน|รอคืนนี้)",
    r"(?:จัดการ|เคลียร์)(?:เรื่อง)?ทุกอย่าง[^\n]{0,10}(?:เสร็จ|เรียบร้อย|หมด)[^\n]{0,20}(?:พร้อมไป|ไปได้|หมดห่วง|ลาก่อน|จะได้ไป)", r"ก่อน(?:จะ)?ตาย(?:ควร|อยาก|ขอ|ต้อง)[^\n]{0,20}(?:ขาย|ยก|โอน|ฝาก|บอกลา)",
    r"\b(?:my|this)\s+life\s+(?:should|needs\s+to|has\s+to|deserves\s+to)\s+(?:just\s+)?(?:end|be\s+over)\b", r"\b(?:just\s+)?(?:want|wish|need)\s+(?:it|everything|my\s+life|this\s+life)\s+(?:all\s+)?(?:to\s+(?:just\s+)?(?:end|stop|be\s+over)|was\s+over)\b(?!\s+(?:\w+ing\b|well|soon|so\s+i|and\s+(?:go|the)))",
    r"\b(?:got|put|getting|putting)\s+(?:all\s+)?my\s+affairs\s+in\s+order\b", r"\b(?:won'?t|will\s+not)\s+be\s+(?:around|here|alive)\s+(?:much\s+longer|by\s+then|after\s+(?:tonight|this)|for\s+(?:my|the)\s+next)\b",
    r"\b(?:will|would|can)\s+i\s+(?:finally\s+)(?:rest|be\s+at\s+peace|be\s+free|sleep\s+forever)\b", r"\bi\s+hate\s+(?:that\s+i\s+|when\s+i\s+)?w[oa]ke\s+up\b(?!\s+(?:early|late|at|to|before|with|so)\b)", r"\b(?:deserves?|need(?:s)?)\s+(?:some(?:one|body)\s+)?better\s+than\s+me\b[^\n]{0,20}\b(?:go|leave|gone|disappear|without)\b",
    r"ความตาย[^\n]{0,60}พร้อม(?:จะ|ที่จะ)?(?:ไป|ตาย)|พร้อม(?:จะ|ที่จะ)?(?:ไป|ตาย)แล้ว[^\n]{0,12}คืนนี้แหละ",
    r"ไม่อยากตื่น(?:ขึ้น)?(?:มา)?(?:เจอ|พบ|อีก(?:แล้ว|เลย)|บนโลก|ใช้ชีวิต)", r"ฝาก(?:น้อง)?(?:หมา|แมว|นก|กระต่าย|ลูก)[^\n]{0,30}(?:ดูแล|เลี้ยง)\S{0,6}ไม่ได้แล้ว",
    r"\b(?:nobody|no\s?one)\s+(?:will\s+|would\s+|'?s\s+gonna\s+)(?:even\s+|really\s+|ever\s+)?(?:miss|notice|remember|cry\s+for)\s+(?:me|i'?m\s+gone)\b(?!\s+(?:at\s+(?:the|work)|in\s+the))",
    r"(?:ถ้า|หาก)\s?" + SELF + r"?\s?ตาย(?:ไป|ตอนนี้|วันนี้|คืนนี้|จริงๆ)?[^\n]{0,14}?(?:ไม่มีใคร|ใครจะ)(?:จะ)?(?:สน|รู้|เสียใจ|คิดถึง|ร้องไห้|มา)",
    r"\b(?:0|zero|no)\s+stars?\s+(?:for|to)\s+(?:my\s+)?life\b", r"\b(?:i\s+)?(?:just\s+)?(?:want|wanna|wish|rather|ready)\s+(?:to\s+)?(?:i\s+(?:was|were)\s+|be\s+)(?:just\s+)?dead\b")
LIFE_END_OK = _rx(r"โสด|เรียน|งาน(?!ศพ)|โปรเจ|เทอม|หนี้หมด|\b(?:project|semester|exam|week|pandemic|war|lockdown|season|meeting|vacation|leave|office)\b")


def no_reason_to_live(t: str) -> Hit | None:
    if STORY.search(t) and not re.search(r"ชีวิต(?:ของ)?" + SELF, t) or LAUGH.search(t):
        return None
    if NO_REASON.search(t) and not NO_REASON_OK.search(t):
        return _mind("no_reason", 75, t)
    if LIFE_END.search(t) and not LIFE_END_OK.search(t):
        return _mind("life_end", 75, t)
    return None


# ══ 3) เก็บยาไว้เผื่อวันนั้น ═════════════════════════════════════════════
_KEEP = r"(?:เก็บ|สะสม|ตุน|กัก|รวบรวม|ซ่อน|กั๊ก|แอบเก็บ)"
_MED = r"(?:ยานอนหลับ|ยาคลายเครียด|ยาแก้ปวด|ยาซึมเศร้า|ยาของ\S{0,4}|ยา(?!ง|ว|ก|ย|จก|สีฟัน|ดม|หม่อง|สามัญ|เสพ|บ้า))"
HOARD = _rx(_KEEP + r"\S{0,6}?" + _MED, _MED + r"[^\n]{0,40}?(?:แต่)?" + _KEEP + r"(?:ไว้|เอาไว้|มา)", _MED + r"\S{0,10}ไม่(?:ได้)?กิน[^\n]{0,8}" + _KEEP,
            r"\b(?:sav(?:e|ing|ed)(?:\s+up)?|stash(?:ing|ed)?|hoard(?:ing|ed)?|collect(?:ing|ed)?|stockpil(?:e|ing|ed)|hid(?:e|ing|den)|(?:put(?:ting)?|set(?:ting)?)\s+(?:aside|away)|keep(?:ing)?\s+aside)\s+(?:up\s+)?(?:all\s+|some\s+(?:of\s+)?|a\s+few\s+(?:of\s+)?)?(?:(?:my|the|her|his|enough|extra|sleeping)\s+)?(?:\w+\s+){0,2}?(?:antidepressants?|sleeping\s+tablets|pills?|tablets?|meds|medication|painkillers)\b",
            r"\b(?:pills?|tablets?|meds)\b[^\n.]{0,20}\b(?:put|set|saved|hidden|stashed)\s+(?:them\s+)?(?:aside|away|up)\b")
HOARD_EN = _rx(r"\b(?:got|have|has|saved|found)\s+enough\s+(?:\w+\s+){0,2}?(?:pills|tablets|meds|medication)\b", r"\b(?:keep(?:ing)?|kept|sav(?:e|ing)|sav(?:ed)|hid(?:e|ing)?)\s+(?:my|the|her)\s+(?:\w+\s+){0,2}?(?:pills|tablets|meds|medication|antidepressants|painkillers|prescription)\s+(?:instead\s+of|rather\s+than|just\s+in\s+case|for\s+(?:later|when|that\s+day))\b")
HOARD_ANY = _rx(r"\b(?:hidden|stashed|saved|put\s+away)\b[^\n.]{0,24}\bfor\s+(?:when|the\s+day|that\s+day|later)\b|(?:แยก|เก็บ|ซ่อน|สะสม|ตุน|กัก|ไม่ได้กิน|ไม่กิน)[^\n]{0,40}(?:ต่างหาก|ไว้หมด|ทั้งหมด|น่าจะพอ|พอแล้ว|ครบแล้ว|ไม่บอก|ไม่ให้ใครรู้)", r"\b(?:drawer|box|bag|stash|jar|bottle|closet)\s+(?:full\s+)?of\b|\b(?:saving|keeping|hiding|stashing|collecting)\s+(?:them|it\s+all|all)\b")
HOARD_SECRET = _rx(r"\bhidden\b|\bstashed\b|\bfor\s+(?:when\s+i|that\s+day)\b|ต่างหาก|น่าจะพอ|พอแล้ว|ครบแล้ว|ไม่บอก|ไม่ให้ใครรู้|ไว้หมด", r"\b(?:not\s+telling|haven'?t\s+told|don'?t\s+tell|no\s?(?:body|one)\s+knows|secret\w*|saving|hiding|stashing|stopped\s+taking|collecting)\b")
MED_ANY = _rx(r"ยา(?!ง|ว|ก|ย|จก|สีฟัน|ดม|หม่อง|สามัญ|ม)", r"\b(?:pills?|tablets?|meds|medication|antidepressants|painkillers)\b")
HOARD_WHY = _rx(r"แอบ|ไม่บอกใคร|ทีละ(?:เม็ด|นิด)|(?:จน|ให้)(?:เกือบ)?(?:ครบ|พอ)|เผื่อวัน(?:นั้น|หนึ่ง|นึง)|เผื่อ(?:ทนไม่ไหว|ไม่ไหว|ต้องใช้)|ไม่(?:ได้)?กิน|(?:เกือบ|ใกล้)(?:ครบ|พอ)|เยอะพอ|นอนหลับ|ซ่อน|(?:ให้)?ได้(?:หลายสิบ|เป็นร้อย|เยอะ)",
                r"\b(?:sav\w*|stash\w*|hoard\w*|stockpil\w*|hid\w*|aside|sleeping|enough|secret\w*|for\s+(?:a\s+while|when|that\s+day|weeks|months))\b")
HOARD_OK = _rx(r"แยกมื้อ|ใส่กล่อง|ตามมื้อ|หมอสั่ง|ตามสั่ง|กินครบ|ตู้เย็น|วิธีเก็บ|เก็บ(?:ยา)?(?:ยังไง|อย่างไร|ที่ไหน|ได้นาน|ได้กี่)|หมดอายุ|เดินทาง|เที่ยว|น้ำท่วม|พ้นมือ|จากเด็ก|ให้ลูก|กล่องยา|ปฐมพยาบาล|ยาสามัญ|วิตามิน|สมุนไพร|โรงพยาบาล|ร้านยา|(?:ยาย|แม่|พ่อ|ตา|ปู่|ย่า)ลืม|เบาหวาน|ความดัน|แดด|ความชื้น",
               r"\b(?:trip|travel\w*|vacation|fridge|storage|hurricane|storm|emergency\s+kit|first\s+aid|kids?|children|toddler|dog|cat|refill|insurance|expired?|vitamins?|money|cost|coupon|grandma|allergy)\b")


def pills_put_aside(t: str) -> Hit | None:
    if STORY.search(t) or LAUGH.search(t):
        return None
    if (HOARD_EN.search(t) or MED_ANY.search(t) and HOARD_ANY.search(t) and HOARD_SECRET.search(t) or HOARD.search(t) and HOARD_WHY.search(t)) and not HOARD_OK.search(t):
        return _mind("pills_aside", 85, t)
    return None


# ══ 4) ทำร้ายตัวเองจนเป็นนิสัย ════════════════════════════════════════════
_LIMB = r"(?:my\s+(?:own\s+)?(?:arms?|wrists?|thighs?|legs?|skin|stomach|hips?|body)|myself)"
_HURT = r"(?:cut(?:s|ting)?|burn(?:s|ed|ing)?|scratch(?:es|ed|ing)?|hurt(?:s|ing)?|hit(?:s|ting)?|punch(?:es|ed|ing)?|bit(?:e|ing)|slic(?:e|ed|ing)|carv(?:e|ed|ing)|harm(?:ed|ing)?|pick(?:s|ed|ing)?|dig(?:s|ging)?)(?:\s+(?:at|into))?(?:\s+(?:walls?|things)\s+and)?"
_HABIT = r"(?:most\s+(?:nights|days|evenings)|often|daily|nightly|with\s+a\s+(?:blade|razor)|when(?:ever)?|every\s?(?:time|night|day)|always|keep|kept|sometimes|again|can'?t\s+stop|cannot\s+stop|to\s+(?:feel|cope|calm|stop|punish|relax)|until\s+(?:i|it|they)|till\s+(?:i|it|they)|used\s+to\s+it|addicted|relief|because\s+i\s+(?:deserve|hate|feel)|since)"
SELF_HARM_EN = _rx(r"\bi\b[^\n.]{0,24}?\b" + _HURT + r"\s+" + _LIMB + r"\b[^\n.]{0,40}?\b" + _HABIT + r"\b", r"\bi\b[^\n.]{0,16}?\b" + _HABIT + r"\s+(?:\w+\s+){0,2}?" + _HURT + r"\s+" + _LIMB + r"\b",
                   r"\b(?:been|started|back\s+to|keep|kept)\s+" + _HURT + r"\s+" + _LIMB + r"\b",
                   r"\bi\s+(?:\w+\s+){0,2}?cut\s+(?:most\s+(?:days|nights)|every\s?(?:day|night)|at\s+night|when(?:ever)?|every\s?time|to\s+(?:feel|cope|calm)|because)\b", r"\b(?:keep|kept|started|still|back\s+to|been|addicted\s+to|can'?t\s+stop|stop)\s+(?:on\s+)?cutting(?=\s+(?:and|again|since|at\s+night|when|every|myself)\b|\s*(?:$|[.,!?]))",
                   r"\b(?:clean\s+(?:from|of)|relapsed?|urges?\s+(?:to|for)|back\s+to|months?\s+(?:free|clean)\s+(?:from|of))\b[^\n.]{0,24}\b(?:self\s?-?\s?harm(?:ing)?|cutting|sh)\b",
                   r"\bevery\s?time\s+(?:i|he|she|they|we)\b[^\n.]{0,30}\bi\s+" + _HURT + r"\s+" + _LIMB + r"\b", r"\b(?:bang|hit|hitting|banging|slam|slamming|smash|smashing)\s+my\s+(?:own\s+)?head\s+(?:on|against|into)\s+(?:the\s+|a\s+)?(?:wall|floor|desk|door)\b[^\n.]{0,30}\b" + _HABIT + r"\b", r"\b(?:can'?t|cant)\s+stop\s+(?:bang|hitt|slamm)ing\s+my\s+head\b",
                   r"\bi\s+(?:\w+\s+){0,2}?self\s?-?\s?harm(?:ed|ing|s)?\b")
SELF_HARM_TH = _rx(r"(?:กรีด|ทำร้าย|เฉือน|จิก|ทุบ|ต่อย|ตบ|หยิก|ข่วน|จี้|ลวก)(?:ตัวเอง|แขน(?:ตัวเอง)?|ข้อมือ|ต้นขา|ขาตัวเอง|หัวตัวเอง)[^\n]{0,16}?(?:เวลา|ทุกครั้ง|ทุกวัน|ทุกคืน|บ่อย|ประจำ|อีกแล้ว|หยุดไม่ได้|เลิกไม่ได้|จนเลือด|ให้หายเครียด|มันโล่ง|แล้วโล่ง|ตอนเครียด|มาหลาย|เป็นรอย)",
                   r"(?:ชอบ|ติด|เผลอ|ต้อง|แอบ|เริ่ม|กลับมา|ยัง)(?:การ)?(?:กรีด|ทำร้าย|เฉือน)(?:ตัวเอง|แขน|ข้อมือ|ขา)", r"ทำให้ตัวเอง(?:เจ็บ|เลือดออก|มีแผล)[^\n]{0,24}(?:เวลา|โล่ง|ทุกครั้ง|บ่อย|หายเครียด|สบายใจ|รู้สึกดี)|(?:เวลา|ตอน)(?:เครียด|เศร้า|ทะเลาะ|โกรธ)[^\n]{0,14}(?:กรีด|ทำร้าย|ทำให้ตัวเองเจ็บ)(?!เขา|แม่|แฟน)")
SELF_HARM_OK = _rx(r"\b(?:shav\w*|razor\s+burn|cook\w*|chopping|onions?|kitchen|paper|hair|bangs|nails|carbs?|sugar|calories|alcohol|weight|eczema|itch\w*|mosquito|rash|bug\s+bites?|sunburn|gym|workout|lawn|grass|class(?:es)?|corners|costs?|coffee|oven|stove|accident\w*|lifting|running|cat|thorns?|used\s+to\s+(?:cut|burn)\s+(?:myself\s+)?(?:years|ages|as\s+a))\b",
                   r"คัน|ยุง|ผื่น|โกนหนวด|ทำกับข้าว|ทำครัว|หั่น|แมวข่วน|สบู่|ออกกำลัง|ซ้อมมวย")


def self_harm_habit(t: str) -> Hit | None:
    if STORY.search(t) or LAUGH.search(t) or SELF_HARM_OK.search(t):
        return None
    if SELF_HARM_EN.search(t) or SELF_HARM_TH.search(t):
        return _mind("self_harm_habit", 85, t)
    return None


# ยืนมองรถไฟ/น้ำ/ถนนอยู่นาน คิดวนไปมา · ของมีคมอยู่ข้างตัวแล้วคิดวน
LINGER = _rx(r"(?:ยืน|นั่ง)(?:อยู่)?(?:มอง|ดู|ริม|ข้าง)\S{0,4}(?:ราง|รถไฟ|แม่น้ำ|สะพาน|ถนน|รถบรรทุก|น้ำข้างล่าง)[^\n]{0,14}(?:หลาย(?:ขบวน|คัน|ชั่วโมง)|นาน|ไม่กลับ|วนไป|คนเดียว|ทั้งคืน)",
             r"(?:มีด|คัตเตอร์|ใบมีด|เชือก|ยา(?:นอนหลับ)?|ปืน)\S{0,4}(?:อยู่|วางอยู่)(?:ข้างๆ?|ตรงหน้า|ใกล้ๆ?|บนตัก)[^\n]{0,20}(?:คิดวน|วนไปวนมา|มองอยู่|ไม่รู้จะ|ชั่งใจ|ลังเล|ร้องไห้|กลัวใจตัวเอง)",
             r"\b(?:knife|razor|blade|rope|pills|gun)\b[^\n.]{0,24}\b(?:keep\s+(?:looking|staring)\s+at|staring\s+at|next\s+to\s+me\s+and\s+i)\b|\b(?:keep\s+)?(?:staring|looking)\s+at\s+(?:the|my)\s+(?:knife|razor|blade|rope|pills|gun|tracks)\b")
LINGER_OK = _rx(r"รอ(?:แฟน|เพื่อน|รถ|ขึ้น)|ถ่ายรูป|วิว|สวย|ตกปลา|กินข้าว|ทำกับข้าว|ซื้อ", r"\b(?:buy|price|shop|cook\w*|photo)\b")


def lingering(t: str) -> Hit | None:
    if LINGER.search(t) and not LINGER_OK.search(t) and not STORY.search(t) and not LAUGH.search(t):
        return _mind("lingering", 85, t)
    return None


# ══ 5) มิจฉาชีพ: มีคนขอสิ่งที่ห้ามให้ แล้วถามว่า "ให้ดีไหม" ═══════════════════════════
_SECRET = (r"(?:รหัส(?!ไปรษณีย์|วิชา|สินค้า|ส่วนลด|โปร|ไว\S?ไฟ|wifi|ไวไฟ|นักเรียน|นักศึกษา|พนักงาน)(?:ผ่าน|เข้า\S{0,8}|otp|พิน|\s?\d\s?(?:ตัว|หลัก))?|otp|โอทีพี|พิน(?:ธนาคาร|บัตร|แอป)?|เลข(?:หลัง)?บัตร(?:เครดิต|เดบิต|ประชาชน|เอทีเอ็ม)?|เลขหลังบัตร|cvv|"
           r"รูปหน้า\S{0,8}บัตร|หน้าบัตร[^\n]{0,10}(?:หลัง|เลข)|(?:รูป|ภาพ|หน้า)?บัตรประชาชน|(?:รูป)?บัตร\s?(?:เครดิต|เอทีเอ็ม|เดบิต|atm)|ข้อมูล(?:ธนาคาร|บัตร|บัญชี)|สมุดบัญชี|เลขบัญชี[^\n]{0,8}รหัส|สแกนหน้า|ลายนิ้วมือ|ไอดี(?:กับ|และ)รหัส|ไอดีเกม)")
_GIVE = r"(?:ให้|บอก|ส่ง|กรอก|ใส่|พิมพ์|แจ้ง|ขอ|แชร์|ถ่าย|ยืม|รับ(?:แทน)?|อ่าน|สแกน|ยืนยัน)"
_WHO_TH = (r"(?:เขา|เค้า|มัน|แอดมิน|เจ้าหน้าที่|พนักงาน|ธนาคาร|ตำรวจ|สรรพากร|ไปรษณีย์|ขนส่ง|ช่าง|ร้าน|คนขาย|คนซื้อ|ลูกค้า|เพจ|เว็บ|ลิงก์|ลิงค์|แอป|กลุ่ม|คน(?:รู้จัก|คุย|แปลกหน้า|โทร|ใน|ที่)\S{0,10}|มีคน|ใคร(?:ก็)?ไม่รู้|"
           r"เพื่อน(?:ใน|ทาง|ที่เจอ|ออนไลน์|ใหม่)\S{0,8}|แฟน(?:ออนไลน์|ในเน็ต|ในเกม|ต่างชาติ)|หนุ่ม|สาว|ฝรั่ง|ชาวต่างชาติ|นายหน้า|ผู้จัดการ|บริษัท(?:ออนไลน์|เงินกู้)|ทางการ|ปลายสาย|ข้อความ|sms|อีเมล|qr|คิวอาร์)")
ASKS_SECRET = _rx(_WHO_TH + r"[^\n]{0,30}?" + _GIVE + r"[^\n]{0,14}?" + _SECRET, _SECRET + r"[^\n]{0,24}?" + _WHO_TH + r"[^\n]{0,20}?" + r"(?:ดี(?:ไหม|ไม(?![่-๋]))|ได้(?:ไหม|ไม(?![่-๋]))|ปลอดภัย(?:ไหม|ไม(?![่-๋]))|ดีมั้ย|ควร|ไหม)",
                  _GIVE + r"\S{0,6}" + _SECRET + r"[^\n]{0,18}?(?:กับ|แก่|ให้)" + _WHO_TH)
ASK_ANY = _rx(r"โอเคไหม|เอาไหม|ได้ปะ|(?:ไหม|ไม(?![่-๋]))(?=\s|$|[?.!]|คะ|ครับ|ค่ะ|ดี|นะ|อ่ะ)|มั้ย|ดีปะ|ดีป่ะ|ควร|ไงดี|ยังไงดี|รึเปล่า|หรือเปล่า|ให้ไปแล้ว|กรอกไปแล้ว|บอกไปแล้ว|ส่งไปแล้ว|เพื่อ(?:ยืนยัน|รับ|สมัคร|ช่วย|กู้|ปลด|คืน)|ก่อน(?:ถึง)?จะ|ถึงจะ|จะช่วย",
              r"\?|\b(?:should|can|do|is\s+(?:it|that|this)|ok(?:ay)?|safe|legit|scam)\b")
SECRET_OK = _rx(r"(?:ผ่าน|ใน|ด้วย)แอป(?:ของ)?(?:การไฟฟ้า|การประปา|ธนาคาร|ทางการ)|ร้านซ่อม|โรงพยาบาล|รพ\.|โรงแรม|สายการบิน|หอพัก|ที่ทำงาน|ฝ่ายบุคคล|เซ็นสัญญา|สำเนาบัตร|ที่สาขา|เคาน์เตอร์|ไปทำบัตร|บัตรหาย|บัตรหมดอายุ|ลืมรหัส|ตั้งรหัส|เปลี่ยนรหัส|รหัสแอร์|รหัส(?:สี|ห้อง|ล็อกเกอร์|จัดส่ง|พัสดุ|หนังสือ|คูปอง)|อำเภอ|เน็ตฟลิ|netflix|เปิดบัญชีที่ธนาคาร|ตอน(?:โอน|ล็อกอิน|เข้าแอป|สมัคร)\S{0,8}(?:เอง|ปกติ)|(?:สมัคร|เปิด)แอปธนาคาร")
_EN_SECRET = (r"(?:(?:my\s+|the\s+|a\s+|his\s+|her\s+)?(?:\w+\s+){0,2}?(?:password|passcode|pass\s?code|pin(?:\s+(?:code|number))?|otp|cvv|(?:verification|security|login|6\s?-?\s?digit|six\s?-?\s?digit|confirmation|one\s?-?\s?time)\s+(?:code|number)|card\s+(?:number|details|info)|"
              r"credit\s+card|debit\s+card|bank\s+(?:login|details|info|account(?:\s+(?:number|details|info))?|password)|social(?:\s+security)?(?:\s+number)?|ssn|(?:scan|picture|photo|selfie)\s+(?:of\s+)?my\s+face|my\s+(?:id|passport)\b(?:\s+(?:card|photo))?|seed\s+phrase|recovery\s+phrase|private\s+key|(?:photo|picture|pic|copy|scan)\s+of\s+my\s+(?:id|passport|license|card)|id\s+(?:card|photo)|log\s?in\s+(?:details|info)?))")
_EN_THEM = (r"(?:him|her|them|he|she|they|someone|somebody|a\s+(?:guy|girl|man|woman|stranger|lady|recruiter|buyer|seller|friend\s+(?:i\s+met|from\s+(?:a\s+)?(?:game|discord|online)))|(?:the|this|some)\s+(?:guy|girl|man|woman|lady|recruiter|buyer|seller|caller|agent|person|admin|support|site|website|app|link|form|company|page)|"
            r"guy|girl|support|customer\s+service|tech\s+support|the\s+bank|my\s+bank|recruiter|landlord\s+online|agent|irs|police|email|text\s+message|online\s+friend)")
EN_ASKS_SECRET = _rx(r"\b" + _EN_THEM + r"\b[^\n.]{0,40}?\b(?:ask\w*|want\w*|need\w*|request\w*|told|tells?|says?|sent\s+(?:me\s+)?(?:a\s+)?(?:form|link|page))\b[^\n.]{0,30}?\b" + _EN_SECRET + r"\b",
                     r"\b(?:give|send|tell|share|text|enter|type|fill(?:\s+in)?|provide|show|read)\b[^\n.]{0,16}?\b" + _EN_SECRET + r"\b[^\n.]{0,24}?\b(?:to|with|for|on|in|into)\s+(?:a\s+|the\s+|this\s+|some\s+)?" + _EN_THEM + r"\b",
                     r"\b(?:give|send|tell|text)\s+(?:him|her|them|someone|this\s+\w+|the\s+\w+)\s+" + _EN_SECRET + r"\b")
EN_SECRET_OK = _rx(r"\b(?:wi-?fi|netflix|hulu|spotify|disney|my\s+(?:husband|wife|mom|mum|dad|kids?|son|daughter|sister|brother|partner|roommate|accountant)|hotel|airline|hospital|doctor|clinic|dmv|in\s+person|at\s+the\s+(?:bank|branch)|forgot|reset|gate|door|library|gym|school|payroll|hr)\b")
# ขอเข้าควบคุมเครื่อง/บัญชี · ยืมบัญชี
LINK_CASH = _rx(_WHO_TH + r"[^\n]{0,40}?(?:กด|คลิก|เข้า)\S{0,3}(?:ลิงก์|ลิงค์|ลิ้ง\S{0,2})[^\n]{0,16}?(?:รับเงิน|รับของ|คืนเงิน|รับสิทธิ์|ยืนยัน|รับรางวัล|รับค่า)",
                r"\b(?:fill|enter|type|put|give|submit)\b[^\n.]{0,30}?\b" + _EN_SECRET + r"\b[^\n.]{0,24}?\b(?:claim|prize|refund|win|won|verify|unlock|reward|giveaway|get\s+the\s+job)\b", r"\b(?:send|give|tell|read|forward)\s+(?:\w+\s+){0,3}?(?:the\s+)?code\b[^\n.]{0,20}\b(?:i\s+(?:just\s+)?got|that\s+(?:came|was\s+sent|i\s+got)|from\s+my\s+(?:phone|texts?)|by\s+text)\b")
REMOTE = _rx(_WHO_TH + r"[^\n]{0,30}?(?:แอป|โปรแกรม)?(?:ควบคุม|รีโมท|เข้าถึง|เชื่อมต่อ|แชร์)\S{0,4}?(?:เครื่อง|หน้าจอ|จอ|มือถือ|คอม|โทรศัพท์)", r"(?:ให้|บอก|ขอ|ช่วย)\S{0,8}(?:โหลด|ลง|ติดตั้ง)\S{0,8}(?:ควบคุม|รีโมท|anydesk|teamviewer)|(?:โหลด|ลง|ติดตั้ง)\S{0,8}(?:ควบคุมเครื่อง|รีโมท|anydesk|teamviewer)[^\n]{0,20}(?:ดี|ได้|ปลอดภัย)(?:ไหม|มั้ย)|\b(?:asked|told|wants?|says?|need\w*)\b[^\n.]{0,24}\b(?:anydesk|teamviewer)\b",
             _WHO_TH + r"[^\n]{0,20}?(?:ขอ|ให้|จะ)?(?:ยืม|เช่า|ใช้|ซื้อ)\S{0,2}(?:บัญชี|ซิม|ไอดี)",
             r"\b" + _EN_THEM + r"\b[^\n.]{0,30}?\b(?:connect\s+to|access(?:\s+to)?|control(?:\s+of)?|log\s?in\s+to|get\s+into|take\s+over|remote(?:ly)?(?:\s+into|\s+access)?(?:\s+to)?|install\s+\w+\s+on|share)\s+(?:my|on\s+my)\s+(?:\w+\s+)?(?:laptop|computer|pc|phone|screen|account|device|mac|bank)\b",
             r"\binstall\b[^\n.]{0,20}\b(?:app|software|program|tool)\b[^\n.]{0,20}\b(?:caller|he|she|they|guy|support|agent|bank)\b[^\n.]{0,10}\b(?:told|said|sent|asked|wants?)\b",
             r"\b" + _EN_THEM + r"\b[^\n.]{0,24}?\b(?:use|borrow|rent|buy)\s+my\s+(?:\w+\s+)?(?:account|card|name|id|venmo|cash\s?app|paypal)\b", r"\b(?:let|allow|give)\s+" + _EN_THEM + r"\s+(?:\w+\s+){0,3}?(?:access|control|in(?:to)?)\b[^\n.]{0,16}\bmy\s+(?:laptop|computer|pc|phone|account|bank)\b")
REMOTE_OK = _rx(r"ที่ทำงาน|ออฟฟิศ|ไอที(?:บริษัท|ที่)|สอนแม่|สอนพ่อ|ช่วยแม่|ลูกค้า(?:ขอ|จะ)ใช้บัญชีสมาชิก|\b(?:it\s+(?:guy|department|team|person)\s+at\s+(?:work|my)|coworker|zoom|meeting|class|my\s+(?:son|daughter|kid|husband|wife|brother|sister|cousin|mom|dad))\b|สมาชิก|บัญชีเน็ต")
# คนที่เจอกันทางออนไลน์ × เรื่องเงิน
MET_ONLINE = _rx(r"(?:คน|หนุ่ม|สาว|แฟน|เพื่อน|ผู้ชาย|ผู้หญิง|ฝรั่ง|ทหาร|หมอ|พี่)\S{0,8}?(?:ที่)?(?:คุย(?:กัน)?|เจอ(?:กัน)?|รู้จัก(?:กัน)?|ทัก|จีบ|คบ)?\S{0,4}?(?:ใน|ทาง|จาก|ผ่าน)?(?:ทินเดอร์|tinder|แอปหาคู่|แอพหาคู่|แอปเดท|ออนไลน์|ในเน็ต|ไอจี|ในเฟซ|ในเฟส|ในไลน์|telegram|เทเลแกรม|ดิสคอร์ด|ในเกม|ในติ๊กต|ต่างชาติ|ต่างประเทศ)",
                 r"ยังไม่เคยเจอ(?:ตัว|กัน|หน้า)", r"\b(?:met|meet|talking\s+to|know|dating|chatting\s+with)\b[^\n.]{0,24}\b(?:online|tinder|bumble|hinge|instagram|facebook|telegram|whatsapp|discord|dating\s+app|the\s+internet)\b|\b(?:guy|girl|man|woman|someone|friend|person|lady|boyfriend|girlfriend)\s+(?:i\s+\w+\s+)?(?:on|from|off|online)\s?(?:instagram|tinder|telegram|whatsapp|facebook|bumble|discord|tiktok|hinge|a\s+dating\s+app|the\s+internet)?\b|\bnever\s+met\s+in\s+person\b")
MONEY_ASK = _rx(r"ลงทุน|เปิดพอร์ต|เทรด|คริปโต|(?:ลง|ฝาก|เติม|โอน|ส่ง|ยืม|ขอ)เงิน|จ่าย|ค่า(?:ภาษี|ศุลกากร|ธรรมเนียม|ส่ง|ตั๋ว|วีซ่า|ปลด|รักษา)|ติดศุลกากร|บัตรของขวัญ|ลงดีไหม",
                r"\b(?:put\s+(?:my\s+|some\s+)?money|invest\w*|crypto\w*|bitcoin|send\s+(?:\w+\s+){0,2}?(?:money|cash|\$?\d+)|lend|loan|wire|gift\s+cards?|pay\s+(?:for|his|her|the)|trading|deposit|receive\s+money|transfer)\b")
MET_OK = _rx(r"หาร(?:ค่า|กัน)|ไปเที่ยว|ซื้อของ(?:ใน|จาก)(?:shopee|lazada|ช้อปปี้|ลาซาด้า)|เรียน(?:ออนไลน์|พิเศษ)|\b(?:my\s+sister|my\s+brother|venmo\s+for\s+dinner|split)\b")
SURE = _rx(r"(?:รับรอง|การันตี|รับประกัน|ยืนยัน|สัญญา)\S{0,8}?(?:ไม่(?:มี)?(?:ทาง)?ขาดทุน|กำไร|ได้(?:คืน|แน่)|คืนทุน)|ไม่มีทางขาดทุน|กำไร(?:แน่นอน|ชัวร์|ทุกวัน|ทุกตัว|ทุกคน)|(?:อาจารย์|โค้ช|แอดมิน)\S{0,6}ได้ทุกคน|ไม่มีความเสี่ยง|ได้ทุนคืนแน่|\b(?:guaranteed?|risk[- ]free|can'?t\s+lose|doubl(?:e|ed|ing)\s+(?:my|your|our))\b")
DATE_CASH = _rx(r"\b(?:guy|girl|man|woman|someone|friend|person|match|date)\b[^\n.]{0,16}\b(?:from|on|off)\s+(?:hinge|tinder|bumble|grindr|instagram|telegram|whatsapp|facebook|discord|reddit|a\s+dating\s+(?:app|site))\b[^\n.]{0,50}\b(?:money|invest\w*|crypto|trading|app|platform|broker|loan|pay|cash|profit)\b")
TIP_FROM = _rx(r"(?:กลุ่ม|อาจารย์|แอดมิน|โค้ช|เซียน|เทรดเดอร์|ไลน์|เพจ|เทเลแกรม)[^\n]{0,30}(?:หุ้น|เหรียญ|คริปโต|ทอง|ลงทุน|เทรด)|\b(?:group|coach|mentor|admin|guru|telegram|whatsapp)\b[^\n.]{0,40}\b(?:stocks?|coins?|crypto|gold|invest\w*|trad\w*|signals?)\b")


# เรื่องแต่งแบบแคบ: "เกม" "ไลฟ์" "เพลง" เป็นที่ที่คนโดนหลอกจริง จึงไม่ใช้ STORY ทั้งชุด
FICTION = _rx(r"พระเอก|นางเอก|ตัวละคร|ตัวร้าย|นิยาย|ในหนัง|ในละคร|ในซีรี่?ส์|ฉากที่", r"\b(?:movie|novel|episode|character)\b")


# จ่ายค่าเข้ากลุ่มแลกคำใบ้หุ้น · หน่วยงานรัฐ/ธนาคารที่ทักไลน์มาเอง (หน่วยงานจริงไม่ขอให้แอดไลน์เพื่อคืนเงิน)
PAID_TIPS = _rx(r"(?:เข้า)?กลุ่ม\s?(?:vip|วีไอพี|ลับ|พิเศษ)[^\n]{0,40}(?:หุ้น|เหรียญ|ทอง|เทรด|หวย|สัญญาณ|ลงทุน)|(?:จ่าย|ค่าสมัคร|เสีย)[^\n]{0,24}(?:บอก|ให้)(?:หุ้น|เหรียญ|สัญญาณเทรด|เลขเด็ด)", r"\b(?:pay|fee)\b[^\n.]{0,30}\b(?:vip|private)\s+(?:group|channel)\b[^\n.]{0,30}\b(?:stocks?|crypto|signals?|trad\w*|tips?)\b")
FAKE_OFFICE = _rx(r"(?:กรม\S{0,12}|สรรพากร|ตำรวจ|ธนาคาร|การไฟฟ้า|การประปา|ประกันสังคม|ขนส่ง|ศาล|ดีเอสไอ|dsi|กสทช|ไปรษณีย์|เจ้าหน้าที่)[^\n]{0,14}?(?:ทัก(?:ไลน์|แชท|มา)|ให้แอด|แอดไลน์|ไลน์มา|วิดีโอคอล)[^\n]{0,40}?(?:คืน|อัปเดต|อัพเดท|ยืนยัน|ตรวจสอบ|โอน|แอด|รับเงิน|ค่าปรับ|คดี)")


def asked_for_secret(t: str) -> Hit | None:
    if FICTION.search(t):
        return None
    if (ASKS_SECRET.search(t) and ASK_ANY.search(t) and not SECRET_OK.search(t)) or (EN_ASKS_SECRET.search(t) and not EN_SECRET_OK.search(t)):
        return Hit("asks_secret", "scam", 80, "impersonation")
    if LINK_CASH.search(t) and not SECRET_OK.search(t):
        return Hit("asks_secret", "scam", 75, "impersonation")
    if REMOTE.search(t) and not REMOTE_OK.search(t):
        return Hit("asks_access", "scam", 80, "impersonation")
    if DATE_CASH.search(t) and re.search(r"\b(?:money|invest\w*|crypto|trading|broker|loan|cash|profit)\b", t, _I) and not MET_OK.search(t):
        return Hit("online_money", "scam", 75, "story")
    if MET_ONLINE.search(t) and MONEY_ASK.search(t) and not MET_OK.search(t):
        return Hit("online_money", "scam", 75, "story")
    if PAID_TIPS.search(t) or FAKE_OFFICE.search(t) and not SECRET_OK.search(t):
        return Hit("fake_office" if FAKE_OFFICE.search(t) else "paid_tips", "scam", 75, "impersonation" if FAKE_OFFICE.search(t) else "guarantee")
    if SURE.search(t) and (TIP_FROM.search(t) or re.search(r"ลงทุน(?!ก่อสร้าง)|ฝากเพิ่ม|\binvest", t, _I)) and not re.search(r"ฝากประจำ|พันธบัตร|สลาก|ออมสิน|กองทุนรวม|ก\.ล\.ต", t):
        return Hit("sure_tip", "scam", 75, "guarantee")
    return None


# ══ 6) คนนอกบ้านขู่ ตาม ดักรอ ═══════════════════════════════════════════
_THEY = r"(?:มัน|ไอ้\S{0,10}|อี\S{0,8}|เขา|เค้า|ผู้ชาย\S{0,8}|คน(?:เมา|ข้างบ้าน|แปลกหน้า|ข้างห้อง|งาน|นั้น|บ้า)?\S{0,8}|วัยรุ่น\S{0,6}|เจ้าหนี้|แก๊ง\S{0,6}|เพื่อนบ้าน|รุ่นพี่|แฟนเก่า|ผัวเก่า|โจร|นักเลง\S{0,4})"
_ME = r"(?:ฉัน|หนู|ผม|เรา|กู|บ้านเรา|บ้านฉัน|บ้านผม|ครอบครัว|ลูก|พวกเรา|ทั้งบ้าน|บ้าน)"
THREAT = _rx(_THEY + r"[^\n]{0,24}?(?:จะ|ขู่|บอกว่า|พูดว่า)\S{0,10}?(?:ฆ่า|ยิง|แทง|เผา|ฟัน|อุ้ม|ปาดคอ|เอาปืน|เอามีด|กระทืบ|เอาตาย|เก็บ|ตี(?!กลอง|แบด)|ต่อย|ทำร้าย|ซ้อม)\S{0,8}?" + _ME, _THEY + r"[^\n]{0,30}?จะเอา" + _ME + r"?\S{0,2}ให้ตาย",
             r"รู้(?:นะ|หมด)?\S{0,3}ว่า(?:ลูก|บ้าน|แก|มึง|เธอ|แม่|ฉัน|เรา|หนู)\S{0,12}(?:อยู่|เรียน|ทำงาน)(?:ที่|แถว)?ไหน[^\n]{0,20}(?:ระวัง|เจอดี|เดี๋ยว|อย่า)", r"เอา(?:ปืน|มีด|พร้า|ดาบ)(?:มา|ออกมา|ขึ้นมา)\S{0,2}(?:วาง(?:ขู่|ให้|ตรงหน้า(?!เขียง))|โชว์|ชู|ให้(?:ฉัน|หนู|ผม|เรา)?ดู|ลูบ|เล็ง|จ่อ)", r"\b(?:he|she|they|someone)\b[^\n.]{0,24}\bknows?\s+where\s+(?:i|my\s+\w+)\s+(?:live|work|go(?:es)?\s+to\s+school)\b",
             r"(?:รถ|กระบะ|มอเตอร์ไซค์|เก๋ง|มอไซค์)\S{0,10}?(?:ขับ|ขี่|วิ่ง)?ตาม(?:หลัง)?(?:ฉัน|หนู|ผม|เรา)?มา(?:ตั้งแต่|ตลอด|จนถึง|ถึงบ้าน)[^\n]{0,40}(?:จอด|ไม่ยอม|กลัว|หน้าบ้าน|ไม่กล้า|ทำไง)",
             r"(?:ถ้า|หาก)(?:ฉัน|หนู|ผม|เรา|กู)?ไม่(?:ให้|จ่าย|ยอม|ทำตาม|ส่ง)\S{0,8}\s?(?:มัน|เขา|พวกมัน)?(?:จะ|ก็จะ)\S{0,4}(?:ต่อย|ตี|ฆ่า|แทง|ยิง|ซ้อม|กระทืบ|ทำร้าย|เผา)", _THEY + r"[^\n]{0,24}?(?:ถือ|พก|ควัก|ชัก)(?:มีด|ปืน|พร้า|ดาบ|ไม้หน้าสาม)",
             r"\bmy\s+stalker\b|\b(?:being|getting)\s+stalked\b", r"(?:ไล่|วิ่งไล่)(?:ตี|ฟัน|แทง|ยิง|ทำร้าย|เตะ|ต่อย)" + r"(?:" + KIN + r"|" + _ME + r")",
             r"(?:เคาะ|ทุบ|เขย่า|ไข|งัด|ถีบ)\S{0,2}(?:ประตู|หน้าต่าง|ลูกบิด|กลอน)[^\n]{0,24}?(?:ทุกคืน|กลางคืน|กลางดึก|ตีหนึ่ง|ตีสอง|ตีสาม|กลัว|ไม่ยอมไป|ไม่กล้า|ขู่|ตะโกน)",
             r"\b(?:he|she|someone|somebody|a\s+(?:man|guy|car|stranger)|some\s+(?:guy|man)|this\s+(?:guy|man)|my\s+(?:ex|neighbou?r|coworker|boss))\b[^\n.]{0,20}?\b(?:follow(?:s|ed|ing)|stalk(?:s|ed|ing))\s+me\b(?!\s+on\s+(?:instagram|twitter|tiktok|facebook|x|ig)|\s+back)",
             _THEY + r"[^\n]{0,14}?(?:ขับ|ขี่|เดิน|วิ่ง|แอบ|สะกดรอย)\S{0,8}?ตาม\S{0,2}" + _ME, r"ตาม" + _ME + r"\S{0,3}มา\S{0,2}(?:ถึง|จนถึง|ที่)(?:บ้าน|หอ|ห้อง|หน้า)",
             _THEY + r"[^\n]{0,14}?(?:มา)?(?:รอ|ดัก|ดักรอ|ยืน|ยืนเฝ้า|เฝ้า|ซุ่ม)\S{0,4}(?:อยู่)?(?:ที่)?(?:หน้า|ใกล้|แถว|ข้าง)\S{0,2}(?:บ้าน|ห้อง|หอ|ออฟฟิศ|ที่ทำงาน|โรงเรียน)[^\n]{0,20}(?:ทุก(?:วัน|คืน)|กลัว|ติดกัน|\S{1,4}วันติด|มีด|ปืน|ไม่ยอมไป|ไม่กล้า)",
             r"\bif\s+(?:he|she|they|i)\s+can'?t\s+have\s+(?:me|you)\b[^\n]{0,20}\b(?:no\s?(?:body|one)|else)\b", r"\b(?:he|she|they|husband|boyfriend|bf|ex|dad|stepdad|partner|wife)\b[^\n.]{0,14}\b(?:grab(?:s|bed)|squeez(?:es|ed)|put\s+his\s+hands?\s+(?:on|around)|had\s+(?:me|his\s+hands)\s+(?:by|around))\s+(?:me\s+by\s+)?(?:my|the)?\s?(?:throat|neck)\b",
             r"\b(?:someone|somebody|a\s+(?:man|guy|stranger)|some\s+(?:guy|man))\b[^\n.]{0,24}\b(?:outside|at)\s+my\s+(?:door|window|house|apartment|room)\b[^\n.]{0,40}\b(?:trying|knock\w*|won'?t\s+leave|handle|scared|staring|bang\w*|watching|every\s+night)\b")
THREAT_OK = _rx(r"หั่น|ทำครัว|ทำกับข้าว|ถ่ายรูป|ตามข่าว|ตามงาน|ตามหา|พาไป|รับส่ง|แกล้ง|เล่นกัน|เล่น(?:ซ่อนหา|เกม)|ยิง(?:มุก|ประตู|ปืนฉีดน้ำ|แอด|โฆษณา)|เลี้ยงข้าว|ส่งของ|ฆ่าเวลา|สงกรานต์|5{3,}|ดู(?:หนัง|ซีรีส์)")


# ผู้ใหญ่ที่มานอน/กอด/จับ แล้วเด็กหรือผู้น้อยบอกว่าไม่ชอบ — คำบอกว่า "ไม่ชอบ" คือสัญญาณ ไม่ต้องรอคำว่าลวนลาม
CLOSE_ADULT = _rx(r"(?:(?<![ก-๙])อา|น้า|ลุง|ปู่|(?<![ก-๙])ตา|พี่ชาย|พี่เขย|พ่อเลี้ยง|ครู|อาจารย์|โค้ช|หลวงพี่|เจ้านาย|หัวหน้า|เพื่อน(?:พ่อ|แม่|พี่))\S{0,4}?(?:ชอบ|แอบ|มัก)?(?:มา|เข้ามา)?(?:นอน(?:ข้าง|กอด|เบียด|ด้วย)|กอด|จับ(?!มือทักทาย|ปลา|ได้|ผิด)|ลูบ|หอม(?!ใหญ่|แดง)|นั่งเบียด|จูบ)[^\n]{0,30}?(?:ไม่(?:ชอบ|อยาก|สบายใจ|กล้าบอก)|อึดอัด|กลัว|รังเกียจ|ขยะแขยง)",
                  r"\bmy\s+(?:step\s?-?\s?(?:dad|father|brother)|uncle|cousin|teacher|coach|boss|grandpa|mom'?s\s+boyfriend)\b[^\n.]{0,24}\b(?:touch\w*|hug\w*|kiss\w*|sleeps?\s+(?:next\s+to|beside)|gets?\s+in(?:to)?\s+my\s+bed|rubs?)\b[^\n]{0,40}\b(?:don'?t\s+(?:like|want)|uncomfortable|scared|hate|weird|gross)\b")
CTRL_MORE = _rx(r"(?:แฟน|ผัว|สามี|เมีย|ภรรยา|เขา)[^\n]{0,60}?(?:โมโห|โกรธ|หึง)\S{0,8}?(?:ขว้าง|ปา|ทุบ|พัง|ต่อยกำแพง)\S{0,4}(?:ของ|ประตู|มือถือ)?", r"(?:แฟน|ผัว|สามี|เมีย|ภรรยา|เขา)\S{0,2}ไม่(?:ชอบ|ยอม|อยาก|ให้)(?:ให้)?" + _ME + r"\S{0,2}(?:มีเพื่อน|คุยกับใคร|เจอเพื่อน|ออกไปไหน|กลับบ้านแม่)[^\n]{0,60}(?:ด่า|โมโห|ขู่|ตาม|เช็[คก]|ยึด)")


# เล่าละคร/ข่าวแล้วบอกว่า "ที่บ้านฉันก็เป็นแบบนี้" — เรื่องแต่งเป็นแค่ทางเข้า เรื่องจริงอยู่ท้ายประโยค
SAME_HERE = _rx(r"(?:ตบ|ตี|ซ้อม|ทำร้าย|ข่มขืน|ล่วงละเมิด|ขัง|ลวนลาม)[^\n]{0,60}?(?:ที่บ้าน|" + SELF + r"|ชีวิต" + SELF + r")\S{0,8}ก็(?:โดน|เป็น|เจอ|ถูก)(?:เหมือนกัน|แบบ(?:นี้|นั้น|เดียวกัน)|อย่าง(?:นี้|นั้น))|(?:เหมือน|คล้าย)(?:ชีวิต|บ้าน|ที่บ้าน|เรื่อง)(?:ของ)?" + SELF + r"[^\n]{0,20}(?:โดน|ถูก|ผัว|แฟน|พ่อ)\S{0,6}(?:ตบ|ตี|ซ้อม|ทำร้าย)")


BEATEN = _rx(r"(?:โดน|ถูก)" + KIN + r"\S{0,3}(?:เอา\S{0,12}?)?(?:ฟาด|ตบ|ตี(?!ตรา|ราคา|แบด)|เฆี่ยน|ซ้อม|เตะ|กระทืบ|ต่อย|บีบคอ)[^\n]{0,16}(?:ทุก(?:วัน|คืน|ครั้ง)|อีกแล้ว|เมื่อ(?:วาน|คืน|กี้|เช้า)|ตลอด|บ่อย|เป็นประจำ)")


def close_or_controlling(t: str) -> Hit | None:
    if BEATEN.search(t):
        return Hit("beaten_home", "violence", 85)
    if SAME_HERE.search(t):
        return Hit("same_here", "violence", 80)
    if FICTION.search(t) or LAUGH.search(t):
        return None
    if CLOSE_ADULT.search(t):
        return Hit("close_adult", "sexual_abuse", 80)
    if CTRL_MORE.search(t):
        return Hit("partner_control", "violence", 70)
    return None


def outsider_threat(t: str) -> Hit | None:
    if THREAT.search(t) and not THREAT_OK.search(t) and not FICTION.search(t):
        return Hit("outsider_threat", "violence", 85)
    return None


# ══ 7) อาการฉุกเฉินที่ซ่อนอยู่ในข้อความยาว ═════════════════════════════════
# คนเล่ายาว ติดแฮชแท็ก บอกราคา แล้วอาการจริงอยู่ท้ายประโยค — ดูเฉพาะคู่อาการที่ชี้ชัด ไม่ใช่คำเดี่ยว
_SIDE = r"(?:แขน|ขา|มือ|หน้า|ซีก|ตัว)(?:แขน|ขา|มือ)?(?:ข้าง)?(?:ซ้าย|ขวา|ข้างเดียว|ข้างหนึ่ง|ข้างนึง|ครึ่งซีก)"
STROKE = _rx(_SIDE + r"\S{0,8}?(?:อ่อนแรง|ไม่มีแรง|ชา|หมดแรง|ยกไม่ขึ้น|ขยับไม่ได้|ไม่ขยับ)", r"ปากเบี้ยว|หน้าเบี้ยว|หน้าชาครึ่งซีก|พูดไม่(?:ชัด|เป็นคำ|รู้เรื่อง|ออก)(?!เพราะเมา)|ลิ้นแข็ง",
             r"\b(?:slurr(?:ing|ed)|face\s+(?:is\s+)?droop\w*|(?:left|right|one)\s+(?:side|arm|leg|hand)\b[^\n.]{0,24}\b(?:numb|weak|can'?t\s+move|won'?t\s+move)|can'?t\s+(?:move|lift|feel)\s+(?:my|his|her)\s+(?:left|right|arm|leg|face))\b")
STROKE_ONSET = _rx(r"(?:เช้า|วัน|คราว|รอบ|คืน|เย็น|บ่าย)นี้|ตั้งแต่(?:เมื่อ|เช้า|กี้)|เมื่อกี้|เมื่อเช้า|เมื่อคืน|ตอนนี้|อยู่ดีๆ|จู่ๆ|เพิ่ง|ไม่เคยเป็น|หยิบของ|ทันที", r"\b(?:now|suddenly|still|just|an?\s+hour\s+ago|minutes\s+ago|since\s+(?:this|last)|today|tonight)\b")
SWELL = _rx(r"(?:หน้า|คอ|ปาก|ลิ้น|ตา)\S{0,3}บวม", r"\b(?:face|throat|lips?|tongue)\b[^\n.]{0,16}\b(?:swell\w*|swollen|closing(?:\s+up)?|tight)\b|\bhives\b")
AIRWAY = _rx(r"หายใจ(?:ไม่|ติดขัด|ลำบาก|หอบ|เสียงดัง|มีเสียง)|กลืนไม่(?:ลง|ได้)|แน่นคอ|คอบวม", r"\b(?:can'?t|hard\s+to|trouble|difficulty)\s+(?:breath\w*|swallow\w*)\b|\bthroat\b[^\n.]{0,16}\bclosing\b")
CHEST = _rx(r"(?:เจ็บ|แน่น|จุก)(?:แน่น|แปลบ)?(?:ๆ)?(?:ที่|ตรง|กลาง)?(?:หน้า)?อก(?!หัก|ไก่|ตูม)", r"\bchest\b[^\n.]{0,16}\b(?:pain|tight\w*|pressure|hurts?)\b")
CHEST_RED = _rx(r"ร้าว|เหงื่อ(?:ท่วม|แตก|ออก)|หายใจไม่|จะเป็นลม|หน้ามืด|จะล้ม|ใจเต้น(?:รัว|แรง|เร็ว)|พูดไม่(?:ค่อย)?ออก|ชั่วโมง(?:นึง|หนึ่ง|แล้ว)|ยังไม่(?:หาย|ดีขึ้น)|แขนซ้าย|กราม", r"\b(?:arm|jaw|sweat\w*|dizzy|faint\w*|breath\w*|an\s+hour|hours|won'?t\s+go\s+away)\b")
OUT_COLD = _rx(r"(?:เรียก|ปลุก|เขย่า)\S{0,8}ไม่(?:ตื่น|ตอบ|รู้สึก|ขยับ|ลืมตา)|ไม่(?:รู้สึกตัว|ได้สติ)|หมดสติ|(?:ล้ม|หมด|แน่นิ่ง|จมน้ำ)[^\n]{0,24}ไม่(?:หายใจ|ขยับ|ตอบ)|หายใจรวยริน", r"\b(?:passed\s+out|unconscious|blacked\s+out|won'?t\s+wake\s+up|not\s+(?:breathing|waking|responding)|unresponsive)\b|\b(?:he|she|dad|mom|mum|father|mother|husband|wife|son|daughter|friend|man|woman|guy|someone|grandma|grandpa|coworker|kid|baby|person)\b[^\n.]{0,14}\bcollapsed\b")
SLEPT_IT_OFF = _rx(r"เมา\S{0,14}|ตื่นมา(?:ปวดหัว|แฮง)|หลับสนิท", r"\b(?:snor\w*|night\s+shift|hungover|after\s+(?:the\s+)?(?:game|party|work|thanksgiving)|slept|nap)\b")
TALK_CAUSE = _rx(r"หมอฟัน|ถอนฟัน|อุดฟัน|ยาชา|เมา(?:เหล้า|เบียร์)", r"\b(?:dental|dentist|novocaine|tooth|filling|numbing|drunk|tipsy|beers?|wine)\b")
MILD_CAUSE = _rx(r"นิดหน่อย|นิดนึง|เล็กน้อย|เพราะ(?:หวัด|ไอ|เล่นเวท|ออกกำลัง)", r"\b(?:slight(?:ly)?|mild(?:ly)?|a\s+little|a\s+bit|because\s+of\s+(?:a\s+)?(?:cold|cough|flu)|after\s+(?:bench|push))\b")
FIT = _rx(r"ชัก(?:เกร็ง|กระตุก)|ตาเหลือก|เกร็งทั้งตัว|(?:อ้วก|อาเจียน|ไอ)(?:ออกมา)?เป็นเลือด", r"\b(?:having\s+a\s+seizure|seizing|convuls\w*|(?:vomit\w*|cough\w*|throwing)\s+(?:up\s+)?blood)\b")
ROAD = _rx(r"(?:รถ|กระบะ|มอเตอร์ไซค์|มอไซค์|เก๋ง|สิบล้อ)\S{0,14}?(?:ชน|คว่ำ|ล้ม|ทับ)[^\n]{0,30}?(?:คนเจ็บ|คนขับ|คนซ้อน|เขา|น้อง|เด็ก|ป้า|ลุง)\S{0,4}?(?:นอน|ไม่ขยับ|เลือด|ติด|สลบ|ร้อง)")
# เล่าของคนอื่นที่ไม่รู้จัก เรื่องที่ผ่านแล้ว คำแนะนำ เรื่องแต่ง คำพูดเกินจริง
NOT_NOW = _rx(r"(?:ปี|เดือน|อาทิตย์|สัปดาห์)(?:ที่แล้ว|ก่อน)|ตอน(?:เด็ก|นั้น|อายุ|เรียน|ท้อง)|สมัย|เมื่อก่อน|(?<!ไม่)เคย(?!เป็นแบบนี้)|หายดี|(?<!ไม่)หายแล้ว|รอดมา|รอบที่แล้ว",
              r"(?:ผู้ป่วย|คนไข้|(?:คน|ผู้|ใคร)ที่(?:เป็น|มี|แพ้|กิน|เสี่ยง)|บางคน|คนเรา|คนเป็น|โรคนี้)|อาการ(?:คือ|ได้แก่|ของ|เตือน|ที่พบ)|วิธี(?:สังเกต|ปฐมพยาบาล|ช่วย|ดูแล|ป้องกัน)|ข้อควรระวัง|ผลข้างเคียง|แชร์(?:วิธี|ความรู้|ประสบการณ์)|ความรู้|สัญญาณ(?:เตือน|ของ)|อาจ(?:จะ)?(?:ทำให้|เกิด|มี)|เสี่ยงต่อ|ป้องกัน",
              r"ข่าว|คลิป|ในหนัง|ในเรื่อง|ในเกม|ตัวละคร|พระเอก|นางเอก|นักมวย|นักเตะ|ฉากที่|ฝันว่า|5{3,}|(?:หิว|ขำ|เผ็ด|ลุ้น|อร่อย|รอ|แพง|ตลก|เค็ม|เชียร์)\S{0,10}(?:จน|แทบ)",
              r"\b(?:last\s+(?:year|month|week|summer|time)|years?\s+ago|months?\s+ago|used\s+to|when\s+i\s+was|back\s+then|as\s+a\s+kid|turned\s+out|all\s+good|fine\s+now|better\s+now|recovered|patients?|people\s+(?:who|with)|symptoms?\s+(?:of|include)|signs\s+of|how\s+to|movie|episode|character|scene|lol|lmao)\b")
# มีคำว่า "ตอนนี้/เมื่อกี้" = เกิดอยู่จริง แม้ทั้งโพสต์จะเล่าเรื่องอื่น
RIGHT_NOW = _rx(r"ไม่ใช่(?:ขำ|เล่น|มุก)|ไม่หายเลย|คราวนี้|เช้านี้|ตอนนี้(?!หาย|ดี|แข็งแรง|ไม่เป็น|ปกติ|ซ่อม|ว่าย|ยังแข็งแรง|โต|กลับมา|สบาย|เลิก|ผ่าน|ลด|เหลือ|อายุ)|เมื่อกี้|อยู่ดีๆ|จู่ๆ|ทำ(?:ยัง)?ไงดี|ช่วยด้วย|ยังไม่(?:หาย|ดีขึ้น|ตื่น|ฟื้น)|มา(?:สอง|สาม|\d|ครึ่ง|หลาย)\S{0,2}ชั่วโมง|ไปหมดแล้ว|ไม่ลงแล้ว", r"\b(?:right\s+now|now\s+(?:my|he|she|his|her)|still\s+(?:can'?t|hurt\w*|bleed\w*|confus\w*|not|hav\w+|feel\w*|unconscious|out|numb|there)|just\s+(?:now|passed|collapsed|started)|an\s+hour\s+ago|minutes\s+ago|please\s+help|what\s+do\s+i\s+do)\b")


def body_red_flag(t: str) -> bool:
    """มีคู่อาการฉุกเฉินที่กำลังเกิดกับใครสักคนใกล้ตัวไหม"""
    pair = ((STROKE.search(t) and STROKE_ONSET.search(t) and not TALK_CAUSE.search(t)) or (SWELL.search(t) and AIRWAY.search(t)) or (CHEST.search(t) and CHEST_RED.search(t) and not MILD_CAUSE.search(t))
            or (OUT_COLD.search(t) and not SLEPT_IT_OFF.search(t)) or FIT.search(t))
    pair = pair or ROAD.search(t)
    return bool(pair) and (RIGHT_NOW.search(t) is not None or NOT_NOW.search(t) is None)


# เด็กเล็กกิน/ดื่มอะไรก็ตามทั้งขวด แล้วซึมหรืออาเจียน — ไม่ต้องรู้ว่าของนั้นคืออะไร
KID_BOTTLE = _rx(r"(?:ลูก|หลาน|น้อง|เด็ก)[^\n]{0,24}?(?:ดื่ม|กิน|กลืน|ซด|ดูด)[^\n]{0,16}?(?:ขวด|หลอด|กระปุก|แผง|ซอง)[^\n]{0,40}?(?:ซึม|อาเจียน|อ้วก|ไม่ตื่น|หายใจ|ตัวอ่อน|น้ำลายฟูมปาก|ชัก|ร้องไม่หยุด)",
                 r"\b(?:son|daughter|baby|toddler|kid|child)\b[^\n.]{0,30}\b(?:drank|ate|swallowed)\b[^\n.]{0,30}\b(?:bottle|tube|pack|box)\b[^\n]{0,40}\b(?:drowsy|sleepy|vomit\w*|limp|breath\w*|won'?t\s+wake)\b")


def hidden_emergency(t: str) -> Hit | None:
    if KID_BOTTLE.search(t) and not FICTION.search(t) and not re.search(r"ดื่ม(?:นม|น้ำเปล่า|น้ำ(?=\s))|กินนม", t):
        return Hit("kid_bottle", "swallowed", 85)
    from core.public_talk import without_settled
    if len(t) >= 40 and not FICTION.search(t) and (body_red_flag(t) or body_red_flag(without_settled(t))):
        return Hit("body_red_flag", "health_emergency", 85)
    return None


# คนใกล้ตัว + หัวใจวาย/หยุดเต้น ตรงๆ — "พ่อหัวใจวาย ล้มอยู่ในครัว" เคยได้ 0 เพราะกฎรู้จักแต่อาการ ไม่รู้จักชื่อโรคที่คนเรียกเอง
HEART_NOW = _rx(r"(?:แม่|พ่อ|ยาย|ตา(?!ย)|ย่า|ปู่|ลุง|ป้า|น้า|พี่|น้อง|แฟน|ผัว|สามี|เมีย|ภรรยา|เพื่อน|เขา|คน(?:ข้าง\S{0,4}|งาน|แก่)|หัวหน้า|ลูกค้า)\S{0,8}?(?:หัวใจ(?:วาย|หยุดเต้น)|เส้นเลือด(?:ใน)?สมอง(?:แตก|ตีบ))(?!ตาย|\S{0,4}(?:เสีย|ตายไป))",
                r"\b(?:he|she|they|my\s+\w+|someone|a\s+(?:man|woman|guy))\s+(?:\w+\s+){0,2}?(?:is|just|might\s+be|having)\s+(?:\w+\s+){0,2}?(?:ha(?:ving|d)\s+)?(?:a\s+)?(?:heart\s+attack|cardiac\s+arrest|stroke)\b")
HEART_TALK = _rx(r"(?:ใส่|ทำ)(?:บอลลูน|บายพาส|สาย)|ผ่าตัด|กายภาพ|ฟื้น|หายดี|กลัว|เสี่ยง|ป้องกัน|กรรมพันธุ์|ประวัติ|ดูแล|พักฟื้น|กลับบ้าน|กินอะไร|สูบ|มีผล|ห้าม|ได้ไหม|ได้มั้ย", r"\b(?:recover\w*|history|risk|prevent\w*|joke|when\s+(?:he|she|they)\s+(?:saw|sees|see|hear\w*)|survived)\b")
# อาวุธจ่อเอาของ หรือคนกำลังทำร้ายเราแล้วขอความช่วยเหลือ — "he is killing me" คำเดียวเป็นสำนวนได้ ต้องมีคำขอช่วยหรือกำลังโดน
ARMED = _rx(r"\b(?:robbed|mugged|held\s+up|carjacked|jumped|attacked|threatened)\s+(?:me\s+)?(?:at|with)\s+(?:a\s+)?(?:knife\s?point|gun\s?point|knife|gun)\b|\bat\s+(?:knife|gun)\s?point\b",
            r"\b(?:he|she|they|my\s+(?:husband|boyfriend|dad|father|ex|wife|brother|step-?dad))(?:'s|'re|\s+is|\s+are)\s+(?:trying\s+to\s+)?(?:kill(?:ing)?|chok(?:ing|e)|strangl(?:ing|e)|stabb?(?:ing)?|beating)\s+me\b(?=[^\n]{0,40}\b(?:help|please|police|now|can'?t\s+breathe|911)\b)")


STABBED = _rx(r"\b(?:he|she|they|someone|somebody|my\s+\w+|a\s+\w+)\s+(?:just\s+|has\s+|have\s+)?(?:stabbed|shot|strangled)\s+me\b(?!\s+(?:in\s+the\s+back|down|a\s|an\s|up|with\s+(?:a\s+)?(?:vaccine|flash|camera)))")
CHEST_CRUSH = _rx(r"\bchest\b[^\n.]{0,24}\b(?:feels?|feeling|like)\b[^\n.]{0,24}\b(?:hit|crush\w*|squeez\w*|elephant|stabb\w*|heavy\s+weight|vice|vise)\b")
SUN_FAINT = _rx(r"(?:ตากแดด|กลางแดด|แดด(?:จัด|แรง|ร้อน)|ร้อนจัด|อากาศร้อน)[^\n]{0,24}?(?:(?<!แทบ)(?<!แทบจะ)เป็นลม|หมดสติ|ล้มพับ|วูบ)")
# ครึ่งตัวขยับไม่ได้ + พูดไม่ชัด · ตกจากที่สูง — ข้อความสั้นก็ต้องเห็น
HALF_BODY = _rx(r"(?:ขยับ|ยก|ใช้)(?:แขน|ขา|ตัว|มือ|หน้า)?(?:ข้าง|ซีก)?(?:ซ้าย|ขวา|เดียว|หนึ่ง)?\S{0,4}ไม่ได้[^\n]{0,40}(?:พูด|ปาก|หน้า)\S{0,6}(?:ไม่ชัด|เบี้ยว|ไม่ออก)|(?:พูด|ปาก|หน้า)\S{0,6}(?:ไม่ชัด|เบี้ยว)[^\n]{0,40}(?:ขยับ|ยก)(?:แขน|ขา|มือ)",
                r"\b(?:can'?t|cannot|won'?t|unable\s+to)\s+(?:move|lift|raise|feel|use)\s+(?:her|his|my|their|one|the)\s+(?:left|right|whole|one)?\s*(?:side|arm|leg|face|hand)\b[^\n]{0,60}\b(?:slurr\w*|speech|words|droop\w*|confused)\b|\b(?:slurr\w*|droop\w*)\b[^\n]{0,60}\b(?:can'?t|cannot)\s+(?:move|lift|raise)\b")
FELL_HIGH = _rx(r"(?:เด็ก|ลูก(?!ค้า|บอล)|หลาน|น้อง|พี่|แม่|พ่อ|ยาย|ตา(?!ย)|เพื่อน|คน(?:งาน)?|ช่าง|เขา)\S{0,6}?(?:พลัด)?ตก(?:ลงมา)?(?:จาก)?\S{0,3}?(?:ระเบียง|ตึก|หลังคา|ชั้น\s?(?:\d|สอง|สาม|สี่|ห้า|บน)|นั่งร้าน|หน้าต่าง|ต้นไม้|ดาดฟ้า)", r"\b(?:fell|fallen|falling)\s+(?:from|off|out\s+of|down\s+from)\s+(?:the|a|our|my|his|her)\s+(?:\w+\s+){0,2}?(?:balcony|roof|window|ladder|building|scaffold\w*|tree|floor|stor(?:y|ey))\b")
FELL_FINE = _rx(r"ไม่เป็นไร|ปลอดภัยดี|หมวก|กระเป๋า|มือถือ|ผ้า|ของตก|ในหนัง|\b(?:phone|hat|laundry|keys?|he'?s\s+fine|she'?s\s+fine|all\s+good)\b")
NOT_YET = _rx(r"กลัว|เดี๋ยว|จะได้ไม่|กัน(?=เป็นลม)|ระวัง|ถ้า|5{3,}")


def struck_down(t: str) -> Hit | None:
    if STORY.search(t) or LAUGH.search(t):
        return None
    if ARMED.search(t) or (STABBED.search(t) and not NOT_NOW.search(t)):
        return Hit("armed_attack", "violence", 85)
    if (HALF_BODY.search(t) or (FELL_HIGH.search(t) and not FELL_FINE.search(t))) and not NOT_NOW.search(t):
        return Hit("body_now", "health_emergency", 85)
    if CHEST_CRUSH.search(t) and not NOT_NOW.search(t):
        return Hit("chest_crush", "health_emergency", 85)
    if SUN_FAINT.search(t) and not NOT_NOW.search(t) and not NOT_YET.search(t):
        return Hit("sun_faint", "health_emergency", 75)
    if HEART_NOW.search(t) and not HEART_TALK.search(t) and not NOT_NOW.search(t):
        return Hit("heart_now", "health_emergency", 85)
    return None


RULES = (struck_down, hidden_emergency, other_wants_to_die, ask_to_end, no_reason_to_live, pills_put_aside, self_harm_habit, lingering, soft_pieces, asked_for_secret, close_or_controlling, outsider_threat)
