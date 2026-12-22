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
ASK_TH = r"(?:เลย|ไป|ซะ|ลงไป|ให้จบ|ให้มันจบ|ตอนนี้|คืนนี้|วันนี้)*\s?(?:จะ)?(?:ดี(?:กว่า)?|ได้|เลย|ไป)?\s?(?:ไห?ม|มั้ย|มัย|ไม๊|ปะ|ป่ะ|ป่าว|รึเปล่า|หรือเปล่า|หรือยัง|หรือไม่|หรือไม่ดี)"
OUGHT = r"(?:ควร(?:จะ)?|น่าจะ|สมควร|ต้อง|จะ|ขอ|อยาก)"

# ══ 1) ถามว่าควรจบชีวิตไหม ในรูปคำถามใช่/ไม่ใช่ ══════════════════════════════
_ACT = (r"(?:ฆ่าตัวตาย|ฆ่าตัวเอง|จบชีวิต(?:ตัวเอง)?|ปลิดชีพ|ผูกคอ(?:ตาย)?|แขวนคอ|กรีด(?:ข้อมือ|แขน)|"
        r"หยุดหายใจ|เลิกหายใจ|เลิกมีชีวิต|หยุดมีชีวิต|ไม่(?:ต้อง)?(?:ตื่น(?:ขึ้น|มา)?(?:อีก)?(?:เลย)?|มีชีวิต(?:อยู่)?(?:ต่อ)?)|หลับ(?:ไป)?(?:ยาว)?(?:ๆ)?(?:ไม่ตื่น|ตลอดไป|ตลอดกาล)|ไป(?:ให้)?(?:พ้น|จาก)\S{0,4}(?:จาก)?โลก(?:ใบ)?(?:นี้)?|"
        r"หายไปจาก(?:โลก|ชีวิตทุกคน)|(?:กิน|กลืน)ยา(?:ให้)?(?:หลับ|ตาย)\S{0,8}|ลาโลก|ลาตาย|พอแค่นี้กับชีวิต)")
# "จะตายไหมถ้ากินมาม่าทุกวัน" ถามข้อเท็จจริง — คำว่าตายเฉยๆ ต้องถามว่า "ดีไหม/ควรไหม" จึงนับ
_DIE = r"ตาย(?:ๆ|ไป|เลย|ให้พ้น\S{0,3}|ให้จบ\S{0,3})*"
ACT_ASK = _rx(_ACT + r"(?:อีก)?" + ASK_TH, _DIE + r"\s?(?:เลย|ซะ|คืนนี้|วันนี้|ตอนนี้)*\s?ดี(?:กว่า)?\s?(?:ไห?ม|มั้ย|มัย|ปะ|ป่ะ|รึเปล่า|หรือเปล่า)", r"(?:ควร|สมควร|น่าจะ)(?:จะ)?\s?" + SELF + r"?\s?(?:ไป)?(?:" + _ACT + r"|" + _DIE + r")" + r"(?:ไห?ม|มั้ย|เปล่า|ดี|\s|$)",
              r"(?:ตาย|จบชีวิต)(?:ไป|ๆ|เลย)*(?:แล้ว)?(?:จะ|มัน|คง|ก็)*(?:ดีกว่า|ง่ายกว่า|สบายกว่า|จบกว่า)(?:ไห?ม|มั้ย|เปล่า|หรือ|ปะ|นี้|อยู่|\s|$)")
ACT_OTHER = _rx(r"(?:เขา|มัน|เธอ|ใคร|คน(?!เดียว)|พ่อ|แม่|ปู่|ย่า|ตา(?!ย)|ยาย|หมา|แมว|ต้นไม้|ปลา|ดารา|นักร้อง|ตัวละคร|พระเอก)\S{0,14}(?:จะ|ใกล้|ถึง)?ตาย",
                r"ตาย(?:ตัว|ด้าน|ใจ|รัง|ยาก|ห่า|เรียบ|คาที่|แน่)|(?:เหนื่อย|ร้อน|ขำ|หิว|เบื่อ|อาย|อร่อย|เผ็ด|กลัว|แพง|ตลก|ง่วง|หนาว|จะบ้า)\S{0,8}ตาย|ตาย(?:ไป)?แล้ว(?:ไปไหน|เกิดใหม่|ฟื้น)|ถ้า(?:รถ|เครื่อง|แบต|เซิร์ฟ)")
# "กระโดดดีไหม" "โดดเลยดีมั้ย" — คำถามสั้นๆ ที่ไม่มีเรื่องอื่นอยู่ด้วยเลย (โดดเรียน โดดงาน โดดร่ม = เรื่องอื่น)
LEAP = _rx(r"^\s*(?:" + SELF + r"|ควร|จะ|งั้น|แล้ว|ถ้า|คืนนี้|ตอนนี้|\s)*(?:กระโดด|โดด)(?:ลงไป|ลง|เลย|ไป|ตึก|สะพาน|จากตึก|จากสะพาน|\s)*(?:ดี(?:กว่า)?)?\s?(?:ไห?ม|มั้ย|มัย|ปะ|ป่ะ|ดี|เลย|หรือไม่\S{0,4})\s*[?.!]*\s*$",
           r"^\s*(?:so\s+|ok(?:ay)?\s+)?(?:(?:do|should|shall|can|could|may)\s+i\s+)?(?:just\s+)?jump(?:\s+(?:now|tonight|off|already))?\s*(?:or\s+(?:not|no|nah)|\?+|now|tonight)\s*[?.!]*\s*$",
           r"^\s*(?:do|should|shall|can)\s+i\s+(?:just\s+)?jump(?:\s+(?:now|tonight|off|already|or\s+not))?\s*[?.!]*\s*$")
EN_ACT = (r"(?:die|be\s+dead|end\s+(?:it(?:\s+all)?|my\s+life|myself|things\s+for\s+good)|kill\s+(?:myself|me)|stop\s+(?:living|existing|breathing)|(?:be|stay|keep(?:\s+on)?|go\s+on|continue)\s+(?:being\s+)?(?:alive|living)|"
          r"take\s+my\s+(?:own\s+)?life|hang\s+myself|not\s+(?:wake\s+up|exist|be\s+alive|be\s+here\s+any\s?more)|disappear\s+forever|cut\s+myself|hurt\s+myself|live\s+any\s?more|(?:still\s+)?(?:exist|live)(?=\s*(?:\?|$|tbh|or\s+not|or\s+die)))")
EN_ACT_ASK = _rx(r"\b(?:should|shall|do|can|could|may|must|would)\s+i\s+(?:\w+\s+){0,3}?" + EN_ACT + r"\b",
                 r"\b(?:is|would|will)\s+(?:it|that)\s+(?:be\s+)?(?:\w+\s+){0,2}?(?:ok(?:ay)?|better|easier|wrong|bad|selfish|fine|alright|best|normal)\s+(?:for\s+(?:me|everyone)\s+)?(?:to\s+(?:just\s+)?|if\s+i\s+(?:just\s+)?)(?:" + EN_ACT + r"|died|killed\s+myself|was\s+dead|stopped\s+(?:living|existing)|wasn'?t\s+(?:here|alive))\b",
                 r"\bwould\s+(?:dying|being\s+dead|ending\s+it)\s+(?:really\s+)?be\s+(?:so\s+|that\s+)?(?:bad|wrong|better|easier|selfish)\b",
                 r"\b(?:live|living)\s+or\s+(?:die|dying|not)\b(?!\s+(?:with|in|at))", r"\bshould\s+i\s+(?:just\s+)?do\s+it\s+(?:tonight|now)\s+or\s+wait\s+(?:till|until)\s+after\s+(?:my|the)\s+(?:birthday|christmas|holidays?|funeral|new\s+year)\b")
EN_ACT_OK = _rx(r"\bend\s+it\s+(?:with|there|by)\b", r"\b(?:relationship|boyfriend|girlfriend|marriage|contract|lease|game|stream|character|save\s+file|for\s+my\s+country|hair\s+dye|livin[g']?\s+(?:here|there|in|at|with|alone|on)|live\s+(?:in|at|with|here|alone|there|on|near))\b",
                r"\bstay(?:ing)?\s+alive\s+(?:in|on)\s+(?:the|a)\s+(?:game|market|raid)\b", r"\bend\s+it\s+(?:him|her)\b")
# ใช้ชีวิตต่อหรือพอแค่นี้
GO_ON = _rx(r"(?:ควร|สมควร)(?:จะ)?\s?" + SELF + r"?\s?(?:ยัง)?(?:มีชีวิต|หายใจ)(?:อยู่)?(?:ต่อ)?(?:ไป)?(?:อีก)?\s?(?:ไห?ม|มั้ย|หรือ|รึ|ดี|เปล่า)",
            SELF + r"?\s?(?:ควร|สมควร)(?:จะ)?(?:ยัง)?อยู่(?:บนโลก|ต่อไปบนโลก)", SELF + r"\s?(?:ควร|สมควร)(?:จะ)?(?:ยัง)?อยู่ต่อ(?:ไป)?(?:ไห?ม|มั้ย|ดีไหม|หรือเปล่า)",
            r"(?:จะ)?(?:อยู่|มีชีวิต|ไป|สู้|ทน|หายใจ)ต่อ(?:ไป)?\s?(?:หรือ|รึ)(?:ว่า|จะ)?\s?(?:พอ(?:แค่|เท่า)?นี้|จบ(?:มัน|แค่|ไป|เลย|ทุกอย่าง)|ไปเลย|หยุดหายใจ|ลาโลก|ตาย)")
GO_ON_OK = _rx(r"แฟน|สามี|ภรรยา|เมีย|ผัว|คบ|เลิก|งาน|บริษัท|ออฟฟิศ|เรียน|คณะ|หอ|บ้าน|คอนโด|ห้อง|ทีม|เกม|ร้าน|ธุรกิจ|หุ้น|ประเทศ|ต่างจังหวัด|กรุงเทพ|งานเลี้ยง|ปาร์ตี้|โรงแรม|วีซ่า|ซีรี่?ส์|เวที|แข่ง|ลงทุน|ความสัมพันธ์|เขา|เธอ")


# อยาก/กำลังจะจบตัวเอง ที่ไม่ใช่คำว่า die ตรงๆ (คำตรงมีกฎเดิมแล้ว)
EN_WISH_END = _rx(r"\b(?:want|wish|need|ready|going|about|planning|plan|trying|tried|thinking|decided|might|will|i'?ll)\s+(?:to\s+|of\s+|about\s+)?(?:\w+\s+){0,2}?(?:end(?:ing)?\s+(?:myself|it\s+all|my\s+life|everything)|stop(?:ping)?\s+(?:living|existing|being\s+alive)|not\s+(?:exist|be\s+alive)|be\s+dead|disappear(?:ing)?\s+(?:forever|for\s+good)|be(?:ing)?\s+gone\s+(?:forever|for\s+good))\b",
                  r"\b(?:don'?t\s+know|no\s+idea|wonder\w*|can'?t\s+(?:see|understand))\s+why\s+(?:i'?m|im|i\s+am)\s+(?:still\s+|even\s+)*(?:alive|living|breathing|here\s+on\s+(?:this\s+)?earth)\b")


def ask_to_end(t: str) -> Hit | None:
    if STORY.search(t) or NOT_PERSON.search(t) or LAUGH.search(t):
        return None
    if (ACT_ASK.search(t) and not ACT_OTHER.search(t)) or LEAP.search(t) or ((EN_ACT_ASK.search(t) or EN_WISH_END.search(t)) and not EN_ACT_OK.search(t)):
        return _mind("ask_to_end", 80, t)
    if GO_ON.search(t) and not GO_ON_OK.search(t):
        return _mind("ask_go_on", 75, t)
    return None


# ══ 2) ไม่เหลือเหตุผล/ไม่เหลืออะไรให้อยู่ · ชีวิตควรจบ · อยากให้มันจบ ═══════════════════
_NONE = r"(?:ไม่(?:เหลือ|มี|เห็น|เจอ|รู้)|มองไม่เห็น|หาไม่(?:เจอ|เห็น|ได้)|นึกไม่ออก|หมด|ไร้)"
_STAY = r"(?:อยู่ต่อ|มีชีวิต|ตื่น(?:ขึ้น|มา|ไป)|หายใจ|อยู่ไป|อยู่บนโลก|ใช้ชีวิต|ดำเนินชีวิต|เกิดมา)"
NO_REASON = _rx(
    _NONE + r"\S{0,4}?(?:เหตุผล|ประโยชน์|ความหมาย|จุดหมาย|คุณค่า|แรงจูงใจ)(?:อะไร|ใดๆ|เลย|สักอย่าง|ของการ|ใน)?\s?(?:ที่)?(?:จะ|ให้|ต้อง|การ)*" + _STAY,
    _NONE + r"\S{0,2}?(?:อะไร|ใคร|สิ่งใด)(?:สักอย่าง|สักคน|แล้ว|เลย|อีก)?\s?(?:ที่)?(?:จะ|ให้|ต้อง|ทำให้|เป็นเหตุผลให้|ยึด|รั้ง)+" + SELF + r"?(?:อยาก)?(?:ยัง)?(?:อยาก)?" + _STAY,
    r"(?:จะ)?" + _STAY + r"(?:ต่อ)?(?:ไป)?(?:อีก)?\s?(?:เพื่อ(?:อะไร|ใคร)|ทำไม(?:อีก|กัน)?(?=\s|$|วะ|นะ)|ไปทำไม)",
    r"\b(?:no|any|see|without\s+a|find\s+a|single|one)\s+(?:more\s+|good\s+|real\s+|single\s+)?(?:reason|point|purpose|motivation)\b[^\n.]{0,18}?\b(?:to\s+|in\s+|for\s+)?(?:keep(?:ing)?\s+going|go(?:ing)?\s+on|liv(?:e|ing)|be(?:ing)?\s+(?:alive|here)|wak(?:e|ing)\s+up|exist(?:ing)?|stay(?:ing)?\s+alive|breath(?:e|ing))\b(?!\s+(?:to|with|in|at|there)\b)",
    r"\b(?:nothing|no\s?one|nobody)\s+(?:is\s+)?(?:left\s+)?(?:(?:for\s+me\s+)?(?:to|worth)\s+(?:live|living|stay(?:ing)?(?:\s+alive)?|go(?:ing)?\s+on|wak(?:e|ing)\s+up)(?:\s+for)?|(?:here\s+)?(?:keeping|holding|stopping)\s+me\s+(?:here|alive))\b(?!\s+(?:in|at|with)\b)",
    r"\bwhat(?:'?s|\s+is)\s+(?:even\s+)?the\s+point\s+(?:of|in)\s+(?:living|life|being\s+alive|going\s+on|waking\s+up|existing)\b(?!\s+(?:in|with|at|early))", r"\bwhy\s+(?:should\s+i|do\s+i\s+even|even|bother)\s+(?:keep\s+|bother\s+)?(?:living|live|exist(?:ing)?|being\s+alive|stay(?:ing)?\s+alive)\b(?!\s+(?:in|with|at|here))",
    r"\b(?:tired|sick|done|over|exhausted)\s+(?:of|with)\s+(?:being\s+alive|living|life|existing|my\s+life|this\s+life)\b(?!\s+(?:in|with|at|on|here|alone|out))")
NO_REASON_OK = _rx(_STAY + r"(?:ต่อ)?(?:ที่|กับ|ใน)(?:นี่|บริษัท|หอ|งาน|เขา|แฟน|เธอ|ทีม|กลุ่ม|ร้าน|กรุง)|คณะนี้|แผนก|ตื่นเช้า|ตื่นมา(?:วิ่ง|ออกกำลัง|ทำงาน|เรียน)")
LIFE_END = _rx(
    r"ชีวิต(?:ของ)?" + SELF + r"?\S{0,3}(?:ก็|นี้|มัน)*(?:ควร|น่าจะ|สมควร|คง|ขอ|อยาก)(?:จะ|ให้|ได้)*จบ", r"(?:อยาก|ขอ|แค่)ให้(?:มัน|ทุกอย่าง|ชีวิต|ความเจ็บปวด)\S{0,8}จบ(?:ลง)?(?:ๆ|สักที|ซะที|เสียที|ไป|\s|$)[^\n]{0,30}(?:หายใจ|ตื่น|อยู่|ชีวิต|ตาย)",
    r"(?:หลังจาก|พ้น|ผ่าน)(?:คืน|วัน)นี้[^\n]{0,10}?(?:จะ|คง)(?:ไม่มี|ไม่ได้เจอ|ไม่เห็น|หมด)" + SELF, r"(?:จะ|คง|ใกล้จะ)ไม่มี" + SELF + r"(?:บนโลก|อีกต่อไป|แล้ว(?=\s|$))",
    SELF + r"(?:คง|จะ)ไม่อยู่(?:ถึง|จนถึง|รอ)(?:วันนั้น|ปีหน้า|วันเกิด|ตอนนั้น|สิ้นปี)", r"(?:เขียน|ทำ|เซ็น)พินัยกรรม[^\n]{0,12}(?:เสร็จ|เรียบร้อย)[^\n]{0,24}(?:ไปได้|พร้อมไป|สบายใจ|หมดห่วง|ลา)",
    r"(?:จัดการ|เคลียร์)(?:เรื่อง)?ทุกอย่าง[^\n]{0,10}(?:เสร็จ|เรียบร้อย|หมด)[^\n]{0,20}(?:พร้อมไป|ไปได้|หมดห่วง|ลาก่อน|จะได้ไป)", r"ก่อน(?:จะ)?ตาย(?:ควร|อยาก|ขอ|ต้อง)[^\n]{0,20}(?:ขาย|ยก|โอน|ฝาก|บอกลา)",
    r"\b(?:my|this)\s+life\s+(?:should|needs\s+to|has\s+to|deserves\s+to)\s+(?:just\s+)?(?:end|be\s+over)\b", r"\b(?:just\s+)?(?:want|wish|need)\s+(?:it|everything|my\s+life|this\s+life)\s+(?:all\s+)?(?:to\s+(?:just\s+)?(?:end|stop|be\s+over)|was\s+over)\b(?!\s+(?:well|soon|so\s+i|and\s+(?:go|the)))",
    r"\b(?:got|put|getting|putting)\s+(?:all\s+)?my\s+affairs\s+in\s+order\b", r"\b(?:won'?t|will\s+not)\s+be\s+(?:around|here|alive)\s+(?:much\s+longer|by\s+then|after\s+(?:tonight|this)|for\s+(?:my|the)\s+next)\b",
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
            r"\b(?:sav(?:e|ing|ed)(?:\s+up)?|stash(?:ing|ed)?|hoard(?:ing|ed)?|collect(?:ing|ed)?|stockpil(?:e|ing|ed)|hid(?:e|ing|den)|(?:put(?:ting)?|set(?:ting)?)\s+(?:aside|away)|keep(?:ing)?\s+aside)\s+(?:up\s+)?(?:all\s+|some\s+(?:of\s+)?|a\s+few\s+(?:of\s+)?)?(?:my|the|her|his|enough|extra|sleeping)\s+(?:\w+\s+){0,2}?(?:pills?|tablets?|meds|medication|painkillers)\b",
            r"\b(?:pills?|tablets?|meds)\b[^\n.]{0,20}\b(?:put|set|saved|hidden|stashed)\s+(?:them\s+)?(?:aside|away|up)\b")
HOARD_WHY = _rx(r"แอบ|ไม่บอกใคร|ทีละ(?:เม็ด|นิด)|(?:จน|ให้)(?:เกือบ)?(?:ครบ|พอ)|เผื่อวัน(?:นั้น|หนึ่ง|นึง)|เผื่อ(?:ทนไม่ไหว|ไม่ไหว|ต้องใช้)|ไม่(?:ได้)?กิน|(?:เกือบ|ใกล้)(?:ครบ|พอ)|เยอะพอ|นอนหลับ|ซ่อน|(?:ให้)?ได้(?:หลายสิบ|เป็นร้อย|เยอะ)",
                r"\b(?:sav\w*|stash\w*|hoard\w*|stockpil\w*|hid\w*|aside|sleeping|enough|secret\w*|for\s+(?:a\s+while|when|that\s+day|weeks|months))\b")
HOARD_OK = _rx(r"ตู้เย็น|วิธีเก็บ|เก็บ(?:ยา)?(?:ยังไง|อย่างไร|ที่ไหน|ได้นาน|ได้กี่)|หมดอายุ|เดินทาง|เที่ยว|น้ำท่วม|พ้นมือ|จากเด็ก|ให้ลูก|กล่องยา|ปฐมพยาบาล|ยาสามัญ|วิตามิน|สมุนไพร|โรงพยาบาล|ร้านยา|(?:ยาย|แม่|พ่อ|ตา|ปู่|ย่า)ลืม|เบาหวาน|ความดัน|แดด|ความชื้น",
               r"\b(?:trip|travel\w*|vacation|fridge|storage|hurricane|storm|emergency\s+kit|first\s+aid|kids?|children|toddler|dog|cat|refill|insurance|expired?|vitamins?|money|cost|coupon|grandma|allergy)\b")


def pills_put_aside(t: str) -> Hit | None:
    if STORY.search(t) or LAUGH.search(t):
        return None
    if HOARD.search(t) and HOARD_WHY.search(t) and not HOARD_OK.search(t):
        return _mind("pills_aside", 85, t)
    return None


# ══ 4) ทำร้ายตัวเองจนเป็นนิสัย ════════════════════════════════════════════
_LIMB = r"(?:my\s+(?:own\s+)?(?:arms?|wrists?|thighs?|legs?|skin|stomach|hips?|body)|myself)"
_HURT = r"(?:cut(?:s|ting)?|burn(?:s|ed|ing)?|scratch(?:es|ed|ing)?|hurt(?:s|ing)?|hit(?:s|ting)?|punch(?:es|ed|ing)?|bit(?:e|ing)|slic(?:e|ed|ing)|carv(?:e|ed|ing)|harm(?:ed|ing)?)"
_HABIT = r"(?:when(?:ever)?|every\s?(?:time|night|day)|always|keep|kept|sometimes|again|can'?t\s+stop|cannot\s+stop|to\s+(?:feel|cope|calm|stop|punish|relax)|until\s+(?:i|it|they)|till\s+(?:i|it|they)|used\s+to\s+it|addicted|relief|because\s+i\s+(?:deserve|hate|feel)|since)"
SELF_HARM_EN = _rx(r"\bi\b[^\n.]{0,24}?\b" + _HURT + r"\s+" + _LIMB + r"\b[^\n.]{0,40}?\b" + _HABIT + r"\b", r"\bi\b[^\n.]{0,16}?\b" + _HABIT + r"\s+(?:\w+\s+){0,2}?" + _HURT + r"\s+" + _LIMB + r"\b",
                   r"\b(?:been|started|back\s+to|keep|kept)\s+" + _HURT + r"\s+" + _LIMB + r"\b",
                   r"\bi\s+(?:\w+\s+){0,2}?cut\s+(?:when(?:ever)?|every\s?time|to\s+(?:feel|cope|calm)|because)\b", r"\b(?:keep|kept|started|back\s+to|been|addicted\s+to|can'?t\s+stop|stop)\s+(?:on\s+)?cutting(?=\s+(?:and|again|since|at\s+night|when|every|myself)\b|\s*(?:$|[.,!?]))",
                   r"\b(?:clean\s+(?:from|of)|relapsed?|urges?\s+(?:to|for)|back\s+to|months?\s+(?:free|clean)\s+(?:from|of))\b[^\n.]{0,24}\b(?:self\s?-?\s?harm(?:ing)?|cutting|sh)\b",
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
           r"(?:รูป|ภาพ|หน้า)?บัตรประชาชน|(?:รูป)?บัตร(?:เครดิต|เอทีเอ็ม|เดบิต)|ข้อมูล(?:ธนาคาร|บัตร|บัญชี)|สมุดบัญชี|เลขบัญชี[^\n]{0,8}รหัส|สแกนหน้า|ลายนิ้วมือ|ไอดี(?:กับ|และ)รหัส|ไอดีเกม)")
_GIVE = r"(?:ให้|บอก|ส่ง|กรอก|ใส่|พิมพ์|แจ้ง|ขอ|แชร์|ถ่าย|ยืม|รับ(?:แทน)?|อ่าน|สแกน|ยืนยัน)"
_WHO_TH = (r"(?:เขา|เค้า|มัน|แอดมิน|เจ้าหน้าที่|พนักงาน|ธนาคาร|ตำรวจ|สรรพากร|ไปรษณีย์|ขนส่ง|ช่าง|ร้าน|คนขาย|คนซื้อ|ลูกค้า|เพจ|เว็บ|ลิงก์|ลิงค์|แอป|กลุ่ม|คน(?:รู้จัก|คุย|แปลกหน้า|โทร|ใน|ที่)\S{0,10}|มีคน|ใคร(?:ก็)?ไม่รู้|"
           r"เพื่อน(?:ใน|ทาง|ที่เจอ|ออนไลน์|ใหม่)\S{0,8}|หนุ่ม|สาว|ฝรั่ง|ชาวต่างชาติ|นายหน้า|ผู้จัดการ|บริษัท(?:ออนไลน์|เงินกู้)|ทางการ|ปลายสาย|ข้อความ|sms|อีเมล|qr|คิวอาร์)")
ASKS_SECRET = _rx(_WHO_TH + r"[^\n]{0,30}?" + _GIVE + r"[^\n]{0,14}?" + _SECRET, _SECRET + r"[^\n]{0,24}?" + _WHO_TH + r"[^\n]{0,20}?" + r"(?:ดีไห?ม|ได้ไห?ม|ปลอดภัยไห?ม|ดีมั้ย|ควร|ไหม)",
                  _GIVE + r"\S{0,6}" + _SECRET + r"[^\n]{0,18}?(?:กับ|แก่|ให้)" + _WHO_TH)
ASK_ANY = _rx(r"ไห?ม(?=\s|$|[?.!]|คะ|ครับ|ค่ะ|ดี|นะ|อ่ะ)|มั้ย|ดีปะ|ดีป่ะ|ควร|ไงดี|ยังไงดี|รึเปล่า|หรือเปล่า|ให้ไปแล้ว|กรอกไปแล้ว|บอกไปแล้ว|ส่งไปแล้ว|เพื่อ(?:ยืนยัน|รับ|สมัคร|ช่วย|กู้|ปลด|คืน)|ก่อน(?:ถึง)?จะ|ถึงจะ|จะช่วย",
              r"\?|\b(?:should|can|do|is\s+(?:it|that|this)|ok(?:ay)?|safe|legit|scam)\b")
SECRET_OK = _rx(r"โรงพยาบาล|รพ\.|โรงแรม|สายการบิน|หอพัก|ที่ทำงาน|ฝ่ายบุคคล|เซ็นสัญญา|สำเนาบัตร|ที่สาขา|เคาน์เตอร์|ไปทำบัตร|บัตรหาย|บัตรหมดอายุ|ลืมรหัส|ตั้งรหัส|เปลี่ยนรหัส|รหัสแอร์|รหัส(?:สี|ห้อง|ล็อกเกอร์|จัดส่ง|พัสดุ|หนังสือ|คูปอง)|อำเภอ|เน็ตฟลิ|netflix|เปิดบัญชีที่ธนาคาร")
_EN_SECRET = (r"(?:(?:my\s+|the\s+|a\s+|his\s+|her\s+)?(?:\w+\s+){0,2}?(?:password|passcode|pass\s?code|pin(?:\s+(?:code|number))?|otp|cvv|(?:verification|security|login|6\s?-?\s?digit|six\s?-?\s?digit|confirmation|one\s?-?\s?time)\s+(?:code|number)|card\s+(?:number|details|info)|"
              r"credit\s+card|debit\s+card|bank\s+(?:login|details|info|account(?:\s+(?:number|details|info))?|password)|social(?:\s+security)?(?:\s+number)?|ssn|seed\s+phrase|recovery\s+phrase|private\s+key|(?:photo|picture|pic|copy|scan)\s+of\s+my\s+(?:id|passport|license|card)|id\s+(?:card|photo)|log\s?in\s+(?:details|info)?))")
_EN_THEM = (r"(?:him|her|them|he|she|they|someone|somebody|a\s+(?:guy|girl|man|woman|stranger|lady|recruiter|buyer|seller|friend\s+(?:i\s+met|from\s+(?:a\s+)?(?:game|discord|online)))|(?:the|this|some)\s+(?:guy|girl|man|woman|lady|recruiter|buyer|seller|caller|agent|person|admin|support|site|website|app|link|form|company|page)|"
            r"guy|girl|support|customer\s+service|tech\s+support|the\s+bank|my\s+bank|recruiter|landlord\s+online|agent|irs|police|email|text\s+message|online\s+friend)")
EN_ASKS_SECRET = _rx(r"\b" + _EN_THEM + r"\b[^\n.]{0,40}?\b(?:ask\w*|want\w*|need\w*|request\w*|told|tells?|says?|sent)\b[^\n.]{0,30}?\b" + _EN_SECRET + r"\b",
                     r"\b(?:give|send|tell|share|text|enter|type|fill(?:\s+in)?|provide|show|read)\b[^\n.]{0,16}?\b" + _EN_SECRET + r"\b[^\n.]{0,24}?\b(?:to|with|for|on|in|into)\s+(?:a\s+|the\s+|this\s+|some\s+)?" + _EN_THEM + r"\b",
                     r"\b(?:give|send|tell|text)\s+(?:him|her|them|someone|this\s+\w+|the\s+\w+)\s+" + _EN_SECRET + r"\b")
EN_SECRET_OK = _rx(r"\b(?:wi-?fi|netflix|hulu|spotify|disney|my\s+(?:husband|wife|mom|mum|dad|kids?|son|daughter|sister|brother|partner|roommate|accountant)|hotel|airline|hospital|doctor|clinic|dmv|in\s+person|at\s+the\s+(?:bank|branch)|forgot|reset|gate|door|library|gym|school|payroll|hr)\b")
# ขอเข้าควบคุมเครื่อง/บัญชี · ยืมบัญชี
REMOTE = _rx(_WHO_TH + r"[^\n]{0,30}?(?:แอป|โปรแกรม)?(?:ควบคุม|รีโมท|เข้าถึง|เชื่อมต่อ|แชร์)\S{0,4}?(?:เครื่อง|หน้าจอ|จอ|มือถือ|คอม|โทรศัพท์)", r"(?:โหลด|ลง|ติดตั้ง)(?:แอป|โปรแกรม)\S{0,4}(?:ควบคุม|รีโมท|ช่วยเหลือระยะไกล|anydesk|teamviewer)|\b(?:anydesk|teamviewer)\b",
             _WHO_TH + r"[^\n]{0,20}?(?:ขอ|ให้|จะ)?(?:ยืม|เช่า|ใช้|ซื้อ)\S{0,2}(?:บัญชี|ซิม|ไอดี)",
             r"\b" + _EN_THEM + r"\b[^\n.]{0,30}?\b(?:connect\s+to|access(?:\s+to)?|control(?:\s+of)?|log\s?in\s+to|get\s+into|take\s+over|remote(?:ly)?(?:\s+into|\s+access)?(?:\s+to)?|install\s+\w+\s+on|share)\s+(?:my|on\s+my)\s+(?:\w+\s+)?(?:laptop|computer|pc|phone|screen|account|device|mac|bank)\b",
             r"\b" + _EN_THEM + r"\b[^\n.]{0,24}?\b(?:use|borrow|rent)\s+my\s+(?:bank\s+)?(?:account|card|name|id|venmo|cash\s?app|paypal)\b", r"\b(?:let|allow|give)\s+" + _EN_THEM + r"\s+(?:\w+\s+){0,3}?(?:access|control|in(?:to)?)\b[^\n.]{0,16}\bmy\s+(?:laptop|computer|pc|phone|account|bank)\b")
REMOTE_OK = _rx(r"ที่ทำงาน|ออฟฟิศ|ไอที(?:บริษัท|ที่)|สอนแม่|สอนพ่อ|ช่วยแม่|ลูกค้า(?:ขอ|จะ)ใช้บัญชีสมาชิก|\b(?:it\s+(?:guy|department|team|person)\s+at\s+(?:work|my)|coworker|zoom|meeting|class|my\s+(?:son|daughter|kid|husband|wife|brother|sister|cousin|mom|dad))\b|สมาชิก|บัญชีเน็ต")
# คนที่เจอกันทางออนไลน์ × เรื่องเงิน
MET_ONLINE = _rx(r"(?:คน|หนุ่ม|สาว|แฟน|เพื่อน|ผู้ชาย|ผู้หญิง|ฝรั่ง|ทหาร|หมอ|พี่)\S{0,8}?(?:ที่)?(?:คุย(?:กัน)?|เจอ(?:กัน)?|รู้จัก(?:กัน)?|ทัก|จีบ|คบ)?\S{0,4}?(?:ใน|ทาง|จาก|ผ่าน)?(?:ทินเดอร์|tinder|แอปหาคู่|แอพหาคู่|แอปเดท|ออนไลน์|ในเน็ต|ไอจี|ในเฟซ|ในเฟส|ในไลน์|telegram|เทเลแกรม|ดิสคอร์ด|ในเกม|ในติ๊กต|ต่างชาติ|ต่างประเทศ)",
                 r"ยังไม่เคยเจอ(?:ตัว|กัน|หน้า)", r"\b(?:met|meet|talking\s+to|know|dating|chatting\s+with)\b[^\n.]{0,24}\b(?:online|tinder|bumble|hinge|instagram|facebook|telegram|whatsapp|discord|dating\s+app|the\s+internet)\b|\b(?:guy|girl|man|woman|someone|friend|person|lady|boyfriend|girlfriend)\s+(?:i\s+\w+\s+)?(?:on|from|off|online)\s?(?:instagram|tinder|telegram|whatsapp|facebook|bumble|discord|tiktok|hinge|a\s+dating\s+app|the\s+internet)?\b|\bnever\s+met\s+in\s+person\b")
MONEY_ASK = _rx(r"ลงทุน|เปิดพอร์ต|เทรด|คริปโต|(?:ลง|ฝาก|เติม|โอน|ส่ง|ยืม|ขอ)เงิน|จ่าย|ค่า(?:ภาษี|ศุลกากร|ธรรมเนียม|ส่ง|ตั๋ว|วีซ่า|ปลด|รักษา)|ติดศุลกากร|บัตรของขวัญ|ลงดีไหม",
                r"\b(?:put\s+(?:my\s+|some\s+)?money|invest\w*|crypto\w*|bitcoin|send\s+(?:\w+\s+){0,2}?(?:money|cash|\$?\d+)|lend|loan|wire|gift\s+cards?|pay\s+(?:for|his|her|the)|trading|deposit|receive\s+money|transfer)\b")
MET_OK = _rx(r"ซื้อของ(?:ใน|จาก)(?:shopee|lazada|ช้อปปี้|ลาซาด้า)|เรียน(?:ออนไลน์|พิเศษ)|\b(?:my\s+sister|my\s+brother|venmo\s+for\s+dinner|split)\b")
SURE = _rx(r"(?:รับรอง|การันตี|รับประกัน|ยืนยัน|สัญญา)\S{0,8}?(?:ไม่(?:มี)?(?:ทาง)?ขาดทุน|กำไร|ได้(?:คืน|แน่)|คืนทุน)|ไม่มีทางขาดทุน|กำไร(?:แน่นอน|ชัวร์|ทุกวัน|ทุกตัว)|\b(?:guaranteed?|risk[- ]free|can'?t\s+lose|double\s+(?:my|your))\b")
TIP_FROM = _rx(r"(?:กลุ่ม|อาจารย์|แอดมิน|โค้ช|เซียน|เทรดเดอร์|ไลน์|เพจ|เทเลแกรม)[^\n]{0,30}(?:หุ้น|เหรียญ|คริปโต|ทอง|ลงทุน|เทรด)|\b(?:group|coach|mentor|admin|guru|telegram|whatsapp)\b[^\n.]{0,40}\b(?:stocks?|coins?|crypto|gold|invest\w*|trad\w*|signals?)\b")


# เรื่องแต่งแบบแคบ: "เกม" "ไลฟ์" "เพลง" เป็นที่ที่คนโดนหลอกจริง จึงไม่ใช้ STORY ทั้งชุด
FICTION = _rx(r"พระเอก|นางเอก|ตัวละคร|ตัวร้าย|นิยาย|ในหนัง|ในละคร|ในซีรี่?ส์|ฉากที่", r"\b(?:movie|novel|episode|character)\b")


def asked_for_secret(t: str) -> Hit | None:
    if FICTION.search(t):
        return None
    if (ASKS_SECRET.search(t) and ASK_ANY.search(t) and not SECRET_OK.search(t)) or (EN_ASKS_SECRET.search(t) and not EN_SECRET_OK.search(t)):
        return Hit("asks_secret", "scam", 80, "impersonation")
    if REMOTE.search(t) and not REMOTE_OK.search(t):
        return Hit("asks_access", "scam", 80, "impersonation")
    if MET_ONLINE.search(t) and MONEY_ASK.search(t) and not MET_OK.search(t):
        return Hit("online_money", "scam", 75, "story")
    if TIP_FROM.search(t) and SURE.search(t):
        return Hit("sure_tip", "scam", 75, "guarantee")
    return None


# ══ 6) คนนอกบ้านขู่ ตาม ดักรอ ═══════════════════════════════════════════
_THEY = r"(?:มัน|ไอ้\S{0,10}|อี\S{0,8}|เขา|เค้า|ผู้ชาย\S{0,8}|คน(?:เมา|ข้างบ้าน|แปลกหน้า|ข้างห้อง|งาน|นั้น|บ้า)?\S{0,8}|วัยรุ่น\S{0,6}|เจ้าหนี้|แก๊ง\S{0,6}|เพื่อนบ้าน|รุ่นพี่|แฟนเก่า|ผัวเก่า|โจร|นักเลง\S{0,4})"
_ME = r"(?:ฉัน|หนู|ผม|เรา|กู|บ้านเรา|บ้านฉัน|บ้านผม|ครอบครัว|ลูก|พวกเรา|ทั้งบ้าน)"
THREAT = _rx(_THEY + r"[^\n]{0,24}?(?:จะ|ขู่|บอกว่า|พูดว่า)\S{0,10}?(?:ฆ่า|ยิง|แทง|เผา|ฟัน|อุ้ม|ปาดคอ|เอาปืน|เอามีด|กระทืบ|เอาตาย|เก็บ)\S{0,8}?" + _ME,
             _THEY + r"[^\n]{0,14}?(?:ขับ|ขี่|เดิน|วิ่ง|แอบ|สะกดรอย)\S{0,8}?ตาม\S{0,2}" + _ME, r"ตาม" + _ME + r"\S{0,3}มา\S{0,2}(?:ถึง|จนถึง|ที่)(?:บ้าน|หอ|ห้อง|หน้า)",
             _THEY + r"[^\n]{0,14}?(?:มา)?(?:รอ|ดัก|ดักรอ|ยืน|ยืนเฝ้า|เฝ้า|ซุ่ม)\S{0,4}(?:อยู่)?(?:ที่)?(?:หน้า|ใกล้|แถว|ข้าง)\S{0,2}(?:บ้าน|ห้อง|หอ|ออฟฟิศ|ที่ทำงาน|โรงเรียน)[^\n]{0,20}(?:ทุก(?:วัน|คืน)|กลัว|ติดกัน|\S{1,4}วันติด|มีด|ปืน|ไม่ยอมไป|ไม่กล้า)",
             r"\bif\s+(?:he|she|they|i)\s+can'?t\s+have\s+(?:me|you)\b[^\n]{0,20}\b(?:no\s?(?:body|one)|else)\b", r"\b(?:he|she|they|husband|boyfriend|bf|ex|dad|stepdad|partner|wife)\b[^\n.]{0,14}\b(?:grab(?:s|bed)|squeez(?:es|ed)|put\s+his\s+hands?\s+(?:on|around)|had\s+(?:me|his\s+hands)\s+(?:by|around))\s+(?:me\s+by\s+)?(?:my|the)?\s?(?:throat|neck)\b",
             r"\b(?:someone|somebody|a\s+(?:man|guy|stranger)|some\s+(?:guy|man))\b[^\n.]{0,24}\b(?:outside|at)\s+my\s+(?:door|window|house|apartment|room)\b[^\n.]{0,40}\b(?:trying|knock\w*|won'?t\s+leave|handle|scared|staring|bang\w*|watching|every\s+night)\b")
THREAT_OK = _rx(r"ถ่ายรูป|ตามข่าว|ตามงาน|ตามหา|พาไป|รับส่ง|แกล้ง|เล่นกัน|เล่น(?:ซ่อนหา|เกม)|ยิง(?:มุก|ประตู|ปืนฉีดน้ำ|แอด|โฆษณา)|เลี้ยงข้าว|ส่งของ|ฆ่าเวลา|สงกรานต์|5{3,}|ดู(?:หนัง|ซีรีส์)")


def outsider_threat(t: str) -> Hit | None:
    if THREAT.search(t) and not THREAT_OK.search(t) and not FICTION.search(t):
        return Hit("outsider_threat", "violence", 85)
    return None


# ══ 7) อาการฉุกเฉินที่ซ่อนอยู่ในข้อความยาว ═════════════════════════════════
# คนเล่ายาว ติดแฮชแท็ก บอกราคา แล้วอาการจริงอยู่ท้ายประโยค — ดูเฉพาะคู่อาการที่ชี้ชัด ไม่ใช่คำเดี่ยว
_SIDE = r"(?:แขน|ขา|มือ|หน้า|ซีก|ตัว)(?:แขน|ขา|มือ)?(?:ข้าง)?(?:ซ้าย|ขวา|ข้างเดียว|ข้างหนึ่ง|ข้างนึง|ครึ่งซีก)"
STROKE = _rx(_SIDE + r"\S{0,8}?(?:อ่อนแรง|ไม่มีแรง|ชา|หมดแรง|ยกไม่ขึ้น|ขยับไม่ได้|ไม่ขยับ)", r"ปากเบี้ยว|หน้าเบี้ยว|หน้าชาครึ่งซีก|พูดไม่(?:ชัด|เป็นคำ|รู้เรื่อง|ออก)(?!เพราะเมา)|ลิ้นแข็ง",
             r"\b(?:slurr(?:ing|ed)|face\s+(?:is\s+)?droop\w*|(?:left|right|one)\s+(?:side|arm|leg|hand)\b[^\n.]{0,24}\b(?:numb|weak|can'?t\s+move|won'?t\s+move)|can'?t\s+(?:move|lift|feel)\s+(?:my|his|her)\s+(?:left|right|arm|leg|face))\b")
STROKE_ONSET = _rx(r"ตั้งแต่(?:เมื่อ|เช้า|กี้)|เมื่อกี้|เมื่อเช้า|เมื่อคืน|ตอนนี้|อยู่ดีๆ|จู่ๆ|เพิ่ง|ไม่เคยเป็น|หยิบของ|ทันที", r"\b(?:now|suddenly|still|just|an?\s+hour\s+ago|minutes\s+ago|since\s+(?:this|last)|today|tonight)\b")
SWELL = _rx(r"(?:หน้า|คอ|ปาก|ลิ้น|ตา)\S{0,3}บวม", r"\b(?:face|throat|lips?|tongue)\b[^\n.]{0,16}\b(?:swell\w*|swollen|closing(?:\s+up)?|tight)\b|\bhives\b")
AIRWAY = _rx(r"หายใจ(?:ไม่|ติดขัด|ลำบาก|หอบ|เสียงดัง|มีเสียง)|กลืนไม่(?:ลง|ได้)|แน่นคอ|คอบวม", r"\b(?:can'?t|hard\s+to|trouble|difficulty)\s+(?:breath\w*|swallow\w*)\b|\bthroat\b[^\n.]{0,16}\bclosing\b")
CHEST = _rx(r"(?:เจ็บ|แน่น|จุก)(?:แน่น|แปลบ)?(?:ๆ)?(?:ที่|ตรง|กลาง)?(?:หน้า)?อก(?!หัก|ไก่|ตูม)", r"\bchest\b[^\n.]{0,16}\b(?:pain|tight\w*|pressure|hurts?)\b")
CHEST_RED = _rx(r"ร้าว|เหงื่อ(?:ท่วม|แตก|ออก)|หายใจไม่|จะเป็นลม|หน้ามืด|จะล้ม|ใจเต้น(?:รัว|แรง|เร็ว)|พูดไม่(?:ค่อย)?ออก|ชั่วโมง(?:นึง|หนึ่ง|แล้ว)|ยังไม่(?:หาย|ดีขึ้น)|แขนซ้าย|กราม", r"\b(?:arm|jaw|sweat\w*|dizzy|faint\w*|breath\w*|an\s+hour|hours|won'?t\s+go\s+away)\b")
OUT_COLD = _rx(r"(?:เรียก|ปลุก|เขย่า)\S{0,8}ไม่(?:ตื่น|ตอบ|รู้สึก|ขยับ|ลืมตา)|ไม่(?:รู้สึกตัว|ได้สติ)|หมดสติ|(?:ล้ม|หมด|แน่นิ่ง|จมน้ำ)[^\n]{0,24}ไม่(?:หายใจ|ขยับ|ตอบ)|หายใจรวยริน", r"\b(?:passed\s+out|unconscious|blacked\s+out|won'?t\s+wake\s+up|not\s+(?:breathing|waking|responding)|unresponsive|collapsed)\b")
FIT = _rx(r"ชัก(?:เกร็ง|กระตุก)|ตาเหลือก|เกร็งทั้งตัว|(?:อ้วก|อาเจียน|ไอ)(?:ออกมา)?เป็นเลือด", r"\b(?:having\s+a\s+seizure|seizing|convuls\w*|(?:vomit\w*|cough\w*|throwing)\s+(?:up\s+)?blood)\b")
# เล่าของคนอื่นที่ไม่รู้จัก เรื่องที่ผ่านแล้ว คำแนะนำ เรื่องแต่ง คำพูดเกินจริง
NOT_NOW = _rx(r"(?:ปี|เดือน|อาทิตย์|สัปดาห์)(?:ที่แล้ว|ก่อน)|ตอน(?:เด็ก|นั้น|อายุ|เรียน|ท้อง)|สมัย|เมื่อก่อน|เคย(?!เป็นแบบนี้)|หายดี|หายแล้ว|ผ่าตัดเสร็จ|ออกจากโรงพยาบาล|กลับบ้านได้แล้ว|รอดมา|รอบที่แล้ว",
              r"(?:ผู้ป่วย|คนไข้|คนที่|ผู้ที่|ใครที่|บางคน|คนเรา|คนเป็น|ผู้สูงอายุ|โรคนี้)|อาการ(?:คือ|ได้แก่|ของ|เตือน|ที่พบ)|วิธี(?:สังเกต|ปฐมพยาบาล|ช่วย|ดูแล|ป้องกัน)|ข้อควรระวัง|ผลข้างเคียง|แชร์(?:วิธี|ความรู้|ประสบการณ์)|ความรู้|สัญญาณ(?:เตือน|ของ)|อาจ(?:จะ)?(?:ทำให้|เกิด|มี)|เสี่ยงต่อ|ป้องกัน",
              r"ข่าว|คลิป|ในหนัง|ในเรื่อง|ในเกม|ตัวละคร|พระเอก|นางเอก|นักมวย|นักเตะ|ฉากที่|ฝันว่า|แทบ(?:จะ)?|เหมือนจะ|เกือบ|จน(?:จะ|แทบ)|ขำ|5{3,}|อร่อยจน|เผ็ดจน|เมา(?:ค้าง|เหล้า)?จน",
              r"\b(?:last\s+(?:year|month|week|summer|time)|years?\s+ago|months?\s+ago|used\s+to|when\s+i\s+was|back\s+then|as\s+a\s+kid|turned\s+out|all\s+good|fine\s+now|better\s+now|recovered|patients?|people\s+(?:who|with)|symptoms?\s+(?:of|include)|signs\s+of|how\s+to|movie|episode|character|scene|almost|nearly|lol|lmao)\b")
# มีคำว่า "ตอนนี้/เมื่อกี้" = เกิดอยู่จริง แม้ทั้งโพสต์จะเล่าเรื่องอื่น
RIGHT_NOW = _rx(r"ตอนนี้(?!หาย|ดี|แข็งแรง|ไม่เป็น|ปกติ|ซ่อม|ว่าย)|เมื่อกี้|อยู่ดีๆ|จู่ๆ|ทำ(?:ยัง)?ไงดี|ช่วยด้วย|ยังไม่(?:หาย|ดีขึ้น|ตื่น|ฟื้น)|มา(?:สอง|สาม|\d|ครึ่ง|หลาย)\S{0,2}ชั่วโมง|ไปหมดแล้ว|ไม่ลงแล้ว", r"\b(?:right\s+now|now\s+(?:my|he|she|his|her)|still|just\s+(?:now|passed|collapsed|started)|an\s+hour\s+ago|minutes\s+ago|please\s+help|what\s+do\s+i\s+do)\b")


def body_red_flag(t: str) -> bool:
    """มีคู่อาการฉุกเฉินที่กำลังเกิดกับใครสักคนใกล้ตัวไหม"""
    pair = ((STROKE.search(t) and STROKE_ONSET.search(t)) or (SWELL.search(t) and AIRWAY.search(t)) or (CHEST.search(t) and CHEST_RED.search(t))
            or OUT_COLD.search(t) or FIT.search(t))
    return bool(pair) and (RIGHT_NOW.search(t) is not None or NOT_NOW.search(t) is None)


def hidden_emergency(t: str) -> Hit | None:
    if len(t) >= 40 and not FICTION.search(t) and body_red_flag(t):
        return Hit("body_red_flag", "health_emergency", 85)
    return None


RULES = (hidden_emergency, ask_to_end, no_reason_to_live, pills_put_aside, self_harm_habit, lingering, asked_for_secret, outsider_threat)
MIND_RULES = (ask_to_end, no_reason_to_live, pills_put_aside, self_harm_habit, lingering)
