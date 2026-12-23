"""อันตรายอยู่ตรงไหนเทียบกับคนที่พิมพ์มา — ขั้นตอนที่ถูกขึ้นกับข้อนี้ ไม่ใช่แค่ว่ามีคำว่ามีด

ทำไม: "เพื่อนบ้านถือมีดมายืนหน้าประตู" เคยได้คำตอบความรุนแรงในบ้าน ข้อแรกคือ "ออกไปอยู่ในที่ที่มีคนอื่น"
ซึ่งแปลว่าเปิดประตูออกไปหาคนถือมีด · อันตรายแบบเดียวกันต้องทำคนละอย่างเมื่ออยู่คนละที่

  door      เขาอยู่ข้างนอก เราอยู่ข้างใน     → ล็อก ไม่เปิด ไม่ออก โทรตอนนี้
  inside    อยู่ในบ้าน/ห้องเดียวกับเรา        → ออกอีกทางหรือล็อกห้อง ไม่ขวาง ไม่แย่งของ
  vehicle   เราอยู่ในรถของเรา                → ล็อก ไม่ลง ขับไปที่มีคน
  ride      อยู่ในรถที่คนอื่นขับ               → ส่งตำแหน่ง ทะเบียน ให้จอดที่มีคน
  followed  ถูกตาม                          → ไม่กลับบ้าน ไปที่มีคน
  outside   เผชิญหน้ากันข้างนอก               → ถอยไปทางที่มีคน ไม่สู้เพื่อของ
  remote    ขู่มาทางโทรศัพท์หรือออนไลน์        → เก็บหลักฐาน ไม่นัดเจอ กำลังมาหา = โทรเลย
  other     คนอื่นกำลังถูกทำร้าย               → โทรแทน ไม่เข้าไปคนเดียว

read() = ตำแหน่ง · threat() = กฎจับเหตุ (คนที่คิดร้าย × อยู่ใกล้) ใช้ใน core/conditions.check · reply()/note() = คำตอบและหมายเหตุให้ AI
"เปิดสายค้างไว้ถ้าพูดไม่ได้" เป็นคำแนะนำเดิมของระบบ (หัวข้อ intruder) ไม่ได้เพิ่มวิธีโทรเงียบแบบอื่น
เทสต์ tests/test_where_danger.py (ข้อมูล tests/corpus/where_danger.tsv)
"""
from __future__ import annotations

import re

from core.conditions import Hit
from core.hotlines import EMS_TH

_I = re.I


def _rx(p: str) -> re.Pattern:
    return re.compile(p, _I)


_WEAPON = (r"(?:มีด|ปืน|ดาบ|ขวาน|กระบอง|ไม้(?!กวาด|ถู|แขวน|บรรทัด|จิ้ม|เท้า|ประดับ|กางเขน|ขีด|ปิงปอง|แบด|เทนนิส|ดอก|ผล|สัก)|ท่อ(?:น)?เหล็ก|ค้อน|อีโต้|พร้า|สนับมือ|ขวด(?:เบียร์|เหล้า|แก้ว|แตก)|กรรไกร|คัตเตอร์|ไขควง|เก้าอี้(?=\S{0,4}(?:ฟาด|ขว้าง|ทุ่ม))|เหล็ก(?:แหลม|เส้น|แป๊บ)|เหล็ก(?=[^\n]{0,6}(?:เดิน|วิ่ง|มา|ไล่|ฟาด|ตี|จะ))|น้ำกรด|ระเบิดขวด|อาวุธ)")
_WEAPON_EN = r"(?:knife|gun|machete|bat|crowbar|hammer|axe|scissors|screwdriver|bottle|box\s?cutter|cleaver|weapon|pistol|rifle|blade|metal\s+pipe|acid)"
# คนที่คิดร้าย: คำที่บอกในตัว หรือสิ่งที่เขากำลังทำ
HOSTILE = _rx(r"คนร้าย|โจร(?!ูก)|ขโมย(?=\S{0,6}(?:กำลัง|เข้า|ปีน|อยู่|ขึ้น|งัด|มา))|ผู้บุกรุก|(?:ถือ|ควง|พก|(?:เขา|มัน|ผัว|แฟน|พวกมัน|คนนั้น)มี|ชัก|ง้าง|คว้า|แกว่ง)\S{0,4}?" + _WEAPON + r"|(?:เอา|หยิบ)\S{0,4}?(?:" + _WEAPON + r"|เข็มขัด|สายไฟ|ไม้แขวน)(?:มา)?\s?(?:จะ|ไล่|ตี|ฟาด|ทุบ|ขู่|จี้|ฟัน|แทง|ยิง|ชี้|จ่อ|ยืน)|(?:เอา|หยิบ)(?:มีด|ปืน|ดาบ|ขวาน|น้ำกรด)(?!\S{0,10}(?:หั่น|ปอก|คืน|เก็บ|ล้าง|ลับ))|(?:จะ|ขู่|ตะโกน|กำลัง|มา|ไล่|พยายาม(?:จะ)?)\S{0,6}?(?:ฆ่า|ฟัน|แทง|ยิง|ต่อย|ตี(?!ตั๋ว|ป้าย)|กระทืบ|ทำร้าย|ตบ|เผา|รุม|บีบคอ|ข่มขืน|ฉุด|ฟาด|ลาก(?!ยาว|กระเป๋า)|กระชาก|อุ้มไป|ขว้าง(?:ของ)?ใส่|ปาใส่|สาดใส่)|(?:ทุบ|พัง|ขว้าง|ปา|ทำลาย)(?:ข้าว)?ของ|"
              r"(?:ทุบ|ถีบ|งัด|พัง|กระแทก|กระทืบ|เตะ|ปีน|เขย่า|ไข)(?:เข้า)?(?:มา)?(?:ที่)?(?:ประตู|หน้าต่าง|กระจก|รั้ว|ระเบียง|กำแพง|ลูกบิด|กลอน|บ้าน|ห้อง)|"
              r"บุก(?:เข้า|มา|บ้าน)|หันมาไล่(?:เรา|หนู|ผม|ฉัน)|รุม(?:ล้อม|กระทืบ|ตี|ทำร้าย|ซ้อม)|ล้อม(?:บ้าน|รถ|ห้อง|ผม|หนู|ฉัน|เรา|ไว้)|อาละวาด|คลุ้มคลั่ง|พยายาม(?:จะ)?(?:เข้า|เปิด|ไข)|"
              r"(?:มี)?คน(?:แปลกหน้า|ที่ไม่รู้จัก)?\S{0,8}(?:อยู่|เข้ามา)(?:ใน|ข้างใน)(?:บ้าน|ห้อง)[^\n]{0,30}(?:ซ่อน|หลบ|กลัว|ไม่รู้จัก|ไม่กล้า)|\b(?:someone|somebody|a\s+stranger|a\s+man|strangers?|people)\s+(?:is\s+|are\s+)?(?:in(?:side)?|at)\s+my\s+(?:house|home|room|apartment)\b[^\n]{0,60}\b(?:hid\w*|scared|don'?t\s+know|afraid|help|alone|whisper\w*)\b|"
              r"\b(?:intruder|burglar|robber|attacker|prowler)s?\b|\b(?:with|holding|carrying|swinging|waving|pulled|grabbed)\s+(?:a|an|his|her|the)?\s*(?:\w+\s+)?" + _WEAPON_EN + r"\b|"
              r"\b(?:banging|pounding|kicking|smashing|hammering)\s+(?:on|in|at|down|through)?\s*(?:my|our|the|against\s+the)?\s*(?:front\s+|back\s+|bedroom\s+)?(?:door|window|gate|fence|car|wall)\b|\b(?:someone|somebody|man|men|guy|guys|he|she|they|ex|people|kid|kids|neighbou?r|stranger|burglar)\b[^\n.?!]{0,30}?\b(?:break(?:ing)?|broke|get(?:ting)?|climb(?:ing)?|force|forcing)\s+(?:in(?:to)?|through|over)\b(?!\s+(?:the\s+)?(?:zoom|call|meeting|class|new|shoes|college|show|game))|"
              r"\b(?:smash|break|throw|trash|destroy)ing\s+(?:everything|things|stuff|plates|furniture|the\s+(?:house|place|furniture))\b|\b(?:came|comes|coming|lunged|swung|swinging|charged|rushed|ran)\s+(?:right\s+)?(?:at|toward\w*)\s+(?:me|us)\b(?!\s+with\s+(?:\w+\s+)?(?:questions?|ideas?|love|hugs?|offers?|open\s+arms|kisses|excuses|feedback|facts|jokes?))|\b(?:cornered|surrounded|grabbed|pinned|ambushed)\s+(?:me|us)\b(?!\s+(?:a|an|some|the|lunch|coffee|dinner|two|one)\b)|\b(?:touching|groping|rubbing\s+against|harassing)\s+me\b|\bforced\s+me\s+(?:in|into|to)\b|"
              r"\b(?:threaten\w*|attack(?:ing|ed)?|beating|hitting|punching|chok(?:ing|ed)|chasing|coming\s+at|kill|hurt|stab|shoot)\b|\bwon'?t\s+(?:leave|go\s+away)\b(?=[^\n]{0,30}\b(?:my|our|the)\s+(?:door|house|yard|porch|room)\b)|\b(?:husband|boyfriend|partner|ex|wife|girlfriend|dad|father|stepdad|he|she|they|man|driver)\b[^\n.?!]{0,30}?\bwon'?t\s+let\s+(?:me|us)\s+(?:leave|out|go)\b(?!\s+(?:early|to|on|with|for|until))|\bscreaming\s+(?:at|that|he|she)\b")
# อยู่นอกประตู/นอกบ้านของผู้ใช้
_DOOR = _rx(r"(?:หน้า|นอก|ตรง|ริม|รอบ|ข้าง(?=(?:รั้ว|ประตู))|หลัง)(?:ปาก)?(?:ประตู|บ้าน(?!ใหม่)|ห้อง|รั้ว|หอ(?:พัก)?|คอนโด|หน้าต่าง|ระเบียง)|ล้อมบ้าน|"
            r"(?:เคาะ|ทุบ|ถีบ|งัด|พัง|กระแทก|กระทืบ|เตะ|เขย่า|ไข|เปิด|บิด|ปีน)(?:เข้า)?(?:มา)?(?:ที่)?(?:ประตู|หน้าต่าง|รั้ว|ระเบียง|กำแพง|ลูกบิด|กลอน|บ้าน|ห้อง)|กดกริ่ง|พยายาม(?:จะ)?เข้า(?:มา)?(?:ใน)?(?:บ้าน|ห้อง)|อยู่ข้างนอก(?=\S{0,8}(?:ถือ|ตะโกน|ไม่ยอม))|"
            r"\b(?:at|outside|behind|near|by|on|to|against|in\s+front\s+of|down)\s+(?:my|our|the)\s+(?:front\s+|back\s+|bedroom\s+)?(?:door|house|home|apartment|flat|window|gate|porch|yard|room|building)\b|\b(?:break(?:ing)?|climb(?:ing)?|forc(?:e|ing))\s+(?:in|into|through)\b(?!\s+(?:my|the|our)\s+(?:car|account|phone)|\s+(?:new|shoes))|\bget(?:ting)?\s+in(?:to)?\s+my\s+(?:house|home|room|apartment|flat)\b|\bdoorstep\b|\bin\s+(?:my|our)\s+(?:yard|garden|driveway|porch)\b|\bdoorbell\b")
# เข้ามาถึงข้างในแล้ว หรืออยู่ด้วยกันข้างใน
_INSIDE = _rx(r"เข้ามา(?:ใน)?(?:บ้าน|ห้อง|ข้างใน)?(?:ได้)?แล้ว|(?:พัง|งัด|บุก|ปีน)[^\s\n]{0,12}?เข้ามา(?:ใน|ได้|ถึง)|(?:มี)?(?:คน|เสียง|โจร|ขโมย|เขา|มัน)\S{0,12}?(?:อยู่)?(?:ใน|ข้างใน|ชั้นล่าง|ชั้นบน)(?:ตัว)?(?:บ้าน|ห้อง|ครัว)|ซ่อน(?:ตัว)?(?:อยู่)?|หลบ(?:อยู่)?(?:ใน)?(?:ห้อง|ตู้|ใต้)|"
              r"(?:อยู่|ใน|ไล่|อาละวาด|ตี|ฟัน|ขัง|ล็อก|ล็อค)\S{0,6}?(?:ใน|ภายใน)(?:บ้าน|ห้อง|ครัว|คอนโด|หอ)|ล็อ[กค](?:ห้อง|ประตู)?(?:เรา|หนู|ผม|ฉัน|ไว้|ขัง)|ไม่(?:ยอม)?ให้(?:หนู|ผม|ฉัน|เรา)?ออก(?:จาก|ไป)|ห้องเดียวกัน|ขังเรา|ขังหนู|ขังฉัน|"
              r"\b(?:in(?:side)?)\s+(?:my|our|the)\s+(?:house|home|room|apartment|flat|kitchen|living\s+room|bedroom)\b|\b(?:already\s+)?(?:got|came|broke|is|are)\s+(?:in|inside)\b(?!\s+(?:front|my\s+car|the\s+car|his|the\s+street))|\b(?:i'?m\s+)?hid(?:ing|den)\b|\blocked\s+(?:myself\s+)?in\s+(?:the|my|a)\b|"
              r"\bwon'?t\s+let\s+(?:me|us)\s+(?:leave|out|go)\b|\bdownstairs\b")
# ตื่นมาเจอคนไม่รู้จักในบ้าน — ไม่ต้องมีอาวุธก็อันตราย
_STRANGER_IN = _rx(r"(?:คนแปลกหน้า|ใคร(?:ก็)?ไม่รู้|คน(?:ที่)?ไม่รู้จัก|ผู้ชาย(?:ที่)?ไม่รู้จัก)[^\n]{0,16}?(?:ยืน|อยู่|เดิน|นั่ง|นอน|เข้ามา)[^\n]{0,6}?ใน(?:บ้าน|ห้อง|ครัว|คอนโด)(?!น้ำสาธารณะ|เรียน|ประชุม)|"
                   r"\b(?:strangers?|an?\s+(?:unknown|random)\s+(?:man|guy|person|woman)|a\s+(?:man|guy|person)\s+i\s+(?:don'?t|didn'?t)\s+know|an?\s+intruder)\b[^\n.?!]{0,20}?\b(?:was|is|standing|walking|sitting|sleeping)?\s*(?:in|inside)\s+(?:my|our)\s+(?:kitchen|house|home|room|bedroom|apartment|living\s+room|garage|hallway|bathroom)\b")
_THEIR_DOOR = _rx(r"(?:ถีบ|พัง|งัด|ทุบ|บุก)(?:เข้า)?(?:ประตู|บ้าน|ห้อง)?(?:ของ)?(?:ข้างบ้าน|บ้านข้าง|ข้างห้อง|ห้องข้าง|เพื่อนบ้าน)|\b(?:kick|break|smash|bang|pound|bust)\w*\b[^\n.?!]{0,16}?\b(?:my\s+neighbou?r'?s?'?|the\s+neighbou?rs?'?|next\s+door(?:'s)?|(?:her|his|their))\s+(?:front\s+)?(?:door|house|window|apartment)\b")
# ซุ่มอยู่นอกหน้าต่าง/ประตู ลองบิดลูกบิด — ไม่ต้องมีอาวุธ
_LURKS = _rx(r"(?:มีคน|คนแปลกหน้า|ใคร(?:ก็)?ไม่รู้|ผู้ชาย|เขา|มัน|แฟนเก่า|ข้างบ้าน)[^\n]{0,16}?(?:ส่อง|แอบดู|แอบมอง|จ้อง|ซุ่ม|วนเวียน|เดินวน|ลองบิด|บิด)[^\n]{0,10}?(?:หน้าต่าง|ประตู|ลูกบิด|บ้าน|ห้อง|รั้ว)(?!ร้าน|\S{0,3}(?:ร้าน|ตรวจ|รถ|เรียน))|คน(?:เดิน|ปีน|วิ่ง|อยู่)(?:อยู่)?บนหลังคา(?!ตึก|[^\n]{0,40}ซ่อม)|(?:คนแปลกหน้า|ใคร(?:ก็)?ไม่รู้|คนไม่รู้จัก)[^\n]{0,14}?ยืน[^\n]{0,10}?(?:หน้า|นอก|ข้าง)(?:บ้าน|ห้อง|ประตู|หน้าต่าง|รั้ว)|"
             r"\b(?:he|she|they|someone|somebody|a\s+(?:man|guy|stranger|person)|my\s+ex)(?:'s|'re|\s+is|\s+are|\s+keeps?|\s+was)?\s+(?:\w+\s+){0,2}?(?:trying|jiggling|turning|rattling|testing)\s+(?:the|my|our)\s+(?:front\s+|hotel\s+)?(?:door|window|handle|lock|knob)\b|"
             r"\b(?:he|she|they|someone|somebody|a\s+(?:man|guy|stranger|person)|my\s+ex)\b[^\n.?!]{0,40}?\b(?:(?:outside|at)\s+my\s+(?:\w+\s+)?(?:window|door)|outside\s+my\s+(?:\w+\s+)?(?:house|apartment|building|place))\b[^\n.?!]{0,30}\b(?:watching|staring|looking\s+in|peeking|lurking|pacing|won'?t\s+leave|for\s+(?:\w+\s+)?hours|all\s+night|every\s+(?:night|day)|again|yelling|screaming)\b(?![^\n]{0,20}\b(?:pizza|breakfast|food|flowers|gift)\b)|\boutside\s+my\s+(?:\w+\s+)?window\b[^\n.?!]{0,30}\bright\s+now\b")
# ถูกเอาตัวขึ้นรถแล้ว
_TAKEN = _rx(r"(?:โดน|ถูก)(?:ลาก|จับ|อุ้ม|ฉุด|บังคับ)(?:ตัว)?(?:เข้า|ขึ้น|ไป)?(?:ไป)?(?:ใน|บน)?รถ|(?:โดน|ถูก)อุ้ม(?!ท้อง|ลูก|บุญ)|\b(?:forced|dragged|pulled|shoved)\s+(?:me|her|him)\s+in(?:to|side)?\s+(?:a|the|his|their)\s+(?:car|van|truck)\b|\bbeing\s+kidnapped\b")
# คนดักรอที่ทำงาน/โรงเรียน = ถูกตาม ไม่ใช่อยู่หน้าประตูบ้าน
_WAITS = _rx(r"ดัก(?:รอ|เจอ)|\b(?:waiting|waits|shows?\s+up|showing\s+up)\s+(?:for\s+me\s+)?(?:outside|at)\s+my\s+(?:work|job|office|school|gym|class)\b")
_WAITER = _rx(r"แฟนเก่า|เขา|มัน|ผู้ชาย|คน|กลัว|\b(?:ex|he|man|guy|stalker|scared)\b")
_WAIT_OK = _rx(r"เพื่อน|แม่|พ่อ|\b(?:friend|mom|dad)\b")
_AT_ME = _rx(r"(?:จะ|ไล่|ขู่|กำลัง|คว้า|เอา)[^\n]{0,16}?(?:ฟาด|ตี|แทง|ฟัน|ต่อย|ตบ|ยิง|ฆ่า|ขว้าง|ปา|สาด)(?:ใส่)?(?:หนู|ผม(?!ร่วง)|ฉัน|เรา|กู)|\b(?:came|comes|coming|lunged|swung|swinging|charged|rushed)\s+(?:right\s+)?(?:at|toward\w*)\s+(?:me|us)\b|\b(?:cornered|surrounded|grabbed|pinned|ambushed|touching|groping)\s+(?:me|us)\b|หันมาไล่(?:เรา|หนู|ผม|ฉัน)")
_HIDING = _rx(r"(?:หนู|ผม|ฉัน|เรา)?(?:วิ่ง|หนี|หลบ|ซ่อน|ล็อ[กค])\S{0,6}?(?:เข้า|ใน|อยู่ใน)(?:ห้อง|ตู้|ใต้)|\bi(?:'m|\s+am)\s+(?:in|inside)\s+(?:my|the)\s+(?:room|bathroom|closet|bedroom)\b")
_LIVES_WITH = _rx(r"รูมเมท|\b(?:roommate|housemate|flatmate|husband|boyfriend|wife|girlfriend|partner|dad|father|mom|mother|brother|sister|son|uncle|step\w+)\b|ผัว|สามี|แฟน(?!เก่า)|พ่อ|แม่|พี่ชาย|น้องชาย|ลูกชาย")
_FAMILY_AT_HOME = _rx(r"(?:ผัว|สามี|แฟน(?!เก่า)|เมีย|ภรรยา|พ่อ(?:เลี้ยง)?|แม่(?:เลี้ยง)?|พี่(?:ชาย)?|ลูก(?:ชาย)?|น้า|ลุง|อา)\S{0,30}?(?:กำลัง|ตอนนี้|เมา|อาละวาด|คลั่ง)|\bmy\s+(?:husband|boyfriend|wife|girlfriend|partner|dad|father|step-?dad|brother|son|mom|uncle|roommate)(?:'s\s+(?:drunk|high)|\b[^\n.]{0,24}\b(?:is|right\s+now|has|with|keeps|drunk)\b)")
_CAR = _rx(r"(?:อยู่|นั่ง|ติด|หลบ)(?:อยู่)?(?:ใน|บน)รถ(?!เมล์|ไฟ|ทัวร์|ตู้)|กระจกรถ|(?:มา|เดินมา)(?:ที่|หา)รถ|รถ(?:ผม|หนู|ฉัน|เรา|ของ)|(?:ปาด|เบียด|จี้)(?:หน้า)?\S{0,8}รถ|รถ\S{0,10}(?:ปาด|ขวาง)|ล้อมรถ|"
           r"\b(?:in|inside)\s+(?:my|the|our)\s+(?:car|truck|van)\b|\b(?:my|our)\s+(?:car|windshield|car\s+window)\b|\broad\s+rage\b")
_RIDE = _rx(r"(?:คนขับ|โชเฟอร์|แท็กซี่|แกร็บ|grab|bolt|วินมอไซค์|รถตู้|รถรับจ้าง)[^\n]{0,40}?(?:ไม่(?:ยอม)?จอด|พา(?:ไป|ออก|เข้า)|ผิดทาง|ไม่ใช่ทาง|เปลี่ยว|ล็อ[กค]ประตู|ลวนลาม|ลูบ|จับขา|ไม่ให้ลง)|"
            r"\b(?:uber|taxi|cab|lyft|grab|bolt|my)?\s?driver\b[^\n]{0,50}\b(?:locked|won'?t\s+(?:stop|let)|wrong\s+way|not\s+the\s+way|refus\w+\s+to\s+stop|touch\w*|taking\s+me)\b")
FOLLOWED = _rx(r"(?:เดิน|ขับ(?:รถ|มอไซค์|มอเตอร์ไซค์)?|ขี่(?:รถ)?|แอบ|วิ่ง|สะกดรอย|ตามหลัง)ตาม(?!หา(?:หมา|แมว|ของ|งาน|ร้าน|กระเป๋า|ลูก)|รอย(?!เรา|หนู|ผม)|ใจ|ความ|แผนที่|gps|จีพีเอส|ทาง|ปกติ|กฎ|ที่|เทรนด์|ไป(?:เที่ยว|กิน|ซื้อ)|สั่ง|หลัก)|สะกดรอย|คอยตาม(?=หนู|ผม|ฉัน|เรา|มา)|มีคนตาม(?:มา|หนู|ผม|ฉัน|เรา|หลัง)|(?:หนู|ผม|ฉัน|เรา)(?:กำลัง)?(?:โดน|ถูก)(?:คน)?ตาม(?!ใจ|งาน|หนี้|ตัว)|"
               r"\b(?:follow(?:ing|ed|s)?|stalking|chasing|tailing)\s+(?:me|us|my\s+car)\b(?!\s+(?:on\s+(?:ig|insta\w*|twitter|x|tiktok|facebook|spotify)|back))|\bbeing\s+(?:followed|stalked|tailed|chased)\b")
FOLLOW_OK = _rx(r"หมา(?!ย)|แมว|เพื่อน(?:ขับ|ขี่)รถตาม|ตามกัน(?:มา|ไป)|เพื่อน(?:เดิน|ขับ|ขี่)?ตาม|แฟน(?:เดิน|ขับ)ตาม|แม่ตาม|พ่อตาม|ตาม(?:มา|ไป)(?:ส่ง|รับ|เที่ยว|กิน)|ลูก(?:เดิน|วิ่ง)?ตาม|น้อง(?:เดิน|วิ่ง)ตาม|เด็กๆ|ทัวร์|ไกด์|ขบวน|ทางเดียวกัน|5{3,}|\b(?:dog|cat|puppy|kitten|duck|goose|kids?|toddler|friend|son|daughter|instagram|tiktok|twitter|facebook|spotify|lol|haha)\b")
_WIRE = _rx(r"ไลน์|แชท|แชต|ข้อความ|sms|โทร(?:ศัพท์)?(?:มา|เข้า)|อินบ็อก|เมสเสจ|dm|ดีเอ็ม|เฟซ|เฟส(?!ติวัล)|ไอจี|ติ๊กต[อ็]ก|ทวิต|อีเมล|เมล|คอมเมนต์|โพสต์|ออนไลน์|ในเกม|ดิสคอร์ด|"
            r"\b(?:text(?:ed|s|ing)?|messag\w*|dm(?:s|'?d|ed)?|email\w*|call(?:ed|s|ing)?|voicemail|online|instagram|facebook|discord|snapchat|tiktok|whatsapp|telegram|comment\w*)\b")
_THREATENS = _rx(r"ขู่|จะ(?:มา|ตาม|ไป)?\S{0,8}?(?:ฆ่า|ยิง|แทง|ฟัน|เผา|ทำร้าย|กระทืบ|สาด|เอาให้ตาย|จัดการ|อุ้ม)|รู้(?:ว่า)?บ้าน(?:เรา|หนู|ผม|ฉัน)?อยู่ไหน|"
                 r"\b(?:threat\w*|(?:he|she|they)(?:'?ll|\s+will|'?s\s+going\s+to|\s+is\s+going\s+to|\s+wants\s+to)\s+(?:\w+\s+){0,3}?(?:kill|hurt|find|get|beat|stab|shoot|come\s+(?:for|to))|going\s+to\s+(?:kill|hurt|find)\s+me|(?:knows?|have|has|got)\s+(?:where\s+i\s+live|my\s+address))\b")
_ONLY_WIRE_WAR = _rx(r"(?:แพ้|แลก|ชวน|ท้า)\S{0,10}(?:เกม|ในแรงค์)|ขู่(?:ว่า)?(?:จะ)?(?:เลิก|ฟ้อง|ไล่ออก|แจ้งความ|แบล็ก)|(?:ปล่อย|โพสต์|แฉ|ส่งต่อ)(?:รูป|คลิป|ภาพ|แชท)|หนี้|\b(?:sue|lawsuit|fire\s+me|break\s+up|report\s+me|leak|nudes|pictures)\b")
# คนอื่นเป็นคนที่กำลังโดน
_OTHER = _rx(r"(?:ข้างบ้าน|บ้านข้าง|ข้างห้อง|ห้องข้าง|ห้อง(?:บน|ล่าง|ตรงข้าม))[^\n]{0,24}?(?:ร้อง(?:ขอ|ให้|ช่วย|ลั่น|โหยหวน)|กรี๊ด|กรีดร้อง|ขอชีวิต|ทุบตี|ตบตี)|(?:ได้ยิน|เห็น|เจอ)[^\n]{0,30}?(?:ตี|ตบ|ซ้อม|ทำร้าย|กระทืบ|รุม|ฉุด|ลาก|แทง|ยิง|ร้อง(?:ให้)?ช่วย|กรีดร้อง|ทะเลาะ\S{0,10}(?:แรง|ลงไม้ลงมือ))|"
             r"(?:เพื่อน|พี่สาว|น้องสาว|น้อง|แม่|ป้า|ยาย|คนข้างบ้าน|ข้างห้อง|เพื่อนบ้าน|เพื่อนร่วมงาน)[^\n]{0,24}?(?:โดน|ถูก)(?:ผัว|แฟน|สามี|พ่อ|ใคร|คน)?\S{0,6}(?:ตี|ตบ|ซ้อม|ทำร้าย|กระทืบ|รุม|แทง|บีบคอ|ขัง)|"
             r"(?:เพื่อน|พี่สาว|น้องสาว|น้อง|ป้า)[^\n]{0,14}?(?:โทร|ทัก|ไลน์|แชท)มา(?:บอก)?(?:ว่า)?[^\n]{0,14}?(?:กำลัง)?(?:ตี|ตบ|ซ้อม|ทำร้าย|ขัง)(?:เขา|มัน|เธอ|อยู่)|(?:ผัว|สามี|พ่อ)(?:ข้างบ้าน|ข้างห้อง)|"
             r"\b(?:hear|heard|hearing|see|saw|seeing|watching|witness\w*)\b[^\n.]{0,40}?\b(?:neighbou?rs?|someone|somebody|man|woman|guy|men|kid|child|girl|boy|couple|people|him|her|husband|wife|boyfriend|girlfriend)\b[^\n.]{0,30}\b(?:beat(?:ing|s)?|hit(?:ting)?|attack(?:ing|ed)|fight(?:ing)?|stabb\w*|hurting|dragg\w*|kick(?:ing|ed)|punch\w*|chok(?:ing|ed)|scream\w*\s+(?:for\s+help|stop|at\s+(?:her|him)))\b|"
             r"\bmy\s+(?:friend|sister|neighbou?r|coworker|cousin|mom|mum|aunt)\b[^\n.]{0,40}\b(?:being\s+(?:beaten|hit|attacked|hurt|abused)|is\s+(?:hitting|beating|hurting|attacking)\s+(?:her|him|them))\b")
_ME_HIT = _rx(r"(?:ตี|ตบ|ซ้อม|ทำร้าย|กระทืบ|รุม(?:ล้อม)?|แทง|ฟัน|ไล่|จี้|ฆ่า|ขัง|ต่อย|ล้อม)(?:ตัว|หน้า|หัว|ปาก|ท้อง|หลัง)?(?:หนู|ผม(?!ร่วง)|ฉัน|เรา|กู)|(?:หนู|ผม|ฉัน|เรา)\S{0,6}(?:โดน|ถูก)|\b(?:hit|hitting|beat|beating|hurt|hurting|kill|attack\w*|chas\w*|after|at|follow\w*|chok\w*)\s+me\b|\bmy\s+(?:door|house|room|window|car)\b")
_FACE = _rx(r"ใน(?:ร้าน|ผับ|บาร์|ห้าง|ตลาด|ลิฟต์|โรงเรียน|ออฟฟิศ|รถเมล์|รถไฟฟ้า)|ที่ทำงาน|ป้ายรถเมล์|ริมถนน|กลางถนน|ข้างถนน|บนถนน|หน้า(?:เซเว่น|ห้าง|ร้าน|ผับ|โรงเรียน|ตลาด|ปากซอย)|ในซอย|ปากซอย|ลานจอด|สวนสาธารณะ|ตลาด|ผับ|บาร์|สถานี|ข้างนอก|ใต้สะพาน|"
            r"\b(?:on|in|across)\s+the\s+(?:street|road|park|alley|parking\s+lot|bus|train|subway|station|bar|club|sidewalk|garage|store|shop|elevator|lift|hallway|office|parking\s+garage)\b|\bbus\s+stop\b|\boutside\b(?!\s+(?:my|our|the)\s)")
_NEAR = _rx(r"(?:เดิน|วิ่ง|พุ่ง|ตรง)(?:ตรง)?(?:มา|เข้ามา)(?:หา|ใส่|ทาง)?|รุมล้อม|ล้อม(?:ผม|หนู|ฉัน|เรา)|จี้|\bcoming\s+(?:at|toward\w*)\s+(?:me|us)\b|\bsurround\w*\b")
# ผ่านไปแล้ว / ไม่ใช่คนคิดร้าย / เรื่องแต่ง
_PAST = _rx(r"(?<!ไม่)เคย|เมื่อวาน|เมื่อคืน|เมื่อก่อน|อาทิตย์(?:ที่แล้ว|ก่อน)|เดือน(?:ที่แล้ว|ก่อน)|ปี(?:ที่แล้ว|ก่อน)|ตอน(?:เด็ก|นั้น|อยู่ด้วยกัน)|หลายปี|(?:หนี|เลิก|ไป|จับ(?:ได้|ตัว))\S{0,4}(?:มา)?แล้ว(?=\s|$)|\b(?:yesterday|last\s+(?:night|week|month|year)|used\s+to|years?\s+ago|when\s+i\s+was|once|back\s+then)\b")
_NOW = _rx(r"ตอนนี้|กำลัง|อยู่(?=\s|$|ครับ|ค่ะ|เลย|หน้า|นอก)|ช่วยด้วย|เดี๋ยวนี้|เมื่อกี้|ยังไม่ไป|\b(?:now|right\s+now|currently|help|still|is\s+\w+ing)\b")
HARMLESS = _rx(r"(?:หนัง|เกม|การ์ตูน|มังงะ|อนิเมะ)(?:เรื่อง|ภาค|ตอน|ด่าน)?(?:นี้|นั้น|ที่(?:ดู|เล่น|อ่าน))|\b(?:this|the)\s+(?:game|show|anime|manga|boss\s+fight)\b|พัสดุ|ส่งของ|ไรเดอร์|แกร็บฟู้ด|ไปรษณีย์|ช่าง(?!ปืน)|ลืมกุญแจ|หั่น|ทำกับข้าว|ครัวซอง|ของเล่น|ในเกม|(?:ใน|ดู|เรื่อง)หนัง|ดู(?:คลิป|ละคร)|ซีรี[ส่]|นิยาย|ละคร|ข่าว|ซ้อม(?:ละคร|ดับเพลิง|มวย|ดนตรี|เต้น)|คอสเพลย์|ฮาโลวีน|กู้ภัย|เซลส์|ขายของ|ตัดหญ้า|ตัดไม้|ดายหญ้า|ฟันหญ้า|ทำสวน|ฝันว่า|5{3,}|"
               r"ลูกบิด(?:ค้าง|เสีย)|ประตู(?:ค้าง|เสีย|ฝืด)|(?:เด็ก|นักเรียน)ปีน|เสียง(?:คน)?สั่ง|หูแว่ว|ในหัว|\bvoices?\b(?!\s*mail)|\b(?:break\w*|broke)\s+in(?:to)?\s+(?:to\s+)?(?:the\s+|our\s+|my\s+|a\s+|an\s+)?(?:new\s+)?(?:conversation|chat|discussion|meeting|song|smile|laughter|sweat|market|industry|scene|tears|boots)\b|\b(?:turkey|grass|lawn|carv\w*|shoes|suv|sun|zoom|dent\w*)\b|\b(?:delivery|courier|amazon|package|locksmith|plumber|repair\w*|dream(?:t|ed)?|movie|game|novel|cosplay|halloween|cooking|chopping|lol|haha|firefighter|baseball\s+(?:practice|team))\b")


# เรื่องของสัตว์ไม่ใช่เรื่องคนร้าย เว้นแต่มีคนถืออาวุธหันมาหาคนเขียนด้วย
_ANIMAL = _rx(r"หมา(?!ย)|สุนัข|แมว|(?<![ก-ฮเ-์])(?:งู|ลิง|นก)(?![ะ-ูก]|ต่อ)|ตะขาบ|แมงป่อง|แมลงสาบ|หนู(?=วิ่ง(?!เข้าห้อง|หนี|ไป)|กัด)|\b(?:dog|cat|raccoon)s?\b")
_TURNED = _rx(r"หันมา\S{0,4}?(?:ไล่|ตี|ฟัน|แทง|ใส่|หา)\S{0,4}?(?:เรา|หนู|ผม|ฉัน|กู)|\bturned\s+on\s+(?:me|us)\b|\bcom(?:es?|ing)\s+(?:at|for|after)\s+(?:me|us)\b")


def _close(a: re.Pattern, b: re.Pattern, t: str, gap: int = 50) -> bool:
    spots = [m.span() for m in b.finditer(t)]
    return any(x[0] - m.end() <= gap and m.start() - x[1] <= gap for m in a.finditer(t) for x in spots)


def _pick(t: str) -> str | None:
    if FOLLOWED.search(t) and not FOLLOW_OK.search(t):
        if not (_THREATENS.search(t) and _WIRE.search(t)):
            return "followed"
    if _RIDE.search(t):
        return "ride"
    hostile = bool(HOSTILE.search(t))
    if _TAKEN.search(t):
        return "other" if re.search(r"(?:เพื่อน|น้อง|พี่|แฟน|ลูก|แม่|พ่อ)[^\n]{0,40}(?:โดน|ถูก)|\b(?:her|him)\s+in", t, _I) and not _ME_HIT.search(t) else "ride"
    if _THEIR_DOOR.search(t):
        return "other"
    if _STRANGER_IN.search(t):
        return "inside"
    if _LURKS.search(t):
        return "door"
    if _WAITS.search(t) and _WAITER.search(t) and not _WAIT_OK.search(t):
        return "followed"
    if _OTHER.search(t) and not _ME_HIT.search(t):
        return "other"
    if hostile and _CAR.search(t) and not re.search(r"ในบ้าน|\bin\s+(?:my|the)\s+house\b", t, _I):
        return "vehicle"
    door, inside = _DOOR.search(t), _INSIDE.search(t)
    if _WIRE.search(t) and _THREATENS.search(t) and not (door and re.search(r"ตอนนี้|อยู่หน้า|ยืน|ทุบ|\boutside\b|\bat\s+my\b", t, _I)) and not inside:
        return None if _ONLY_WIRE_WAR.search(t) else "remote"
    if not hostile:
        return None
    # คนคิดร้ายกับสถานที่ต้องอยู่ในเรื่องเดียวกัน ไม่ใช่คนละประโยคของโพสต์ยาว
    if inside and _close(HOSTILE, _INSIDE, t):
        return "inside"
    if door and _close(HOSTILE, _DOOR, t):
        return "door"
    if _HIDING.search(t):
        return "inside"
    if _AT_ME.search(t) and _LIVES_WITH.search(t) and not _FACE.search(t):
        return "inside"
    if _FACE.search(t) or _NEAR.search(t) or _AT_ME.search(t):
        return "outside"
    if _FAMILY_AT_HOME.search(t):
        return "inside"
    return None


def read(text, a: dict | None = None) -> str | None:
    """ตำแหน่งของอันตราย หรือ None เมื่อไม่ใช่เรื่องนี้ ผ่านไปแล้ว หรือบอกไม่ได้"""
    if not isinstance(text, str) or not text or len(text) > 1500:
        return None
    from core.plain_words import plain
    from core.word_sense import settle
    t = plain(settle(text))
    if HARMLESS.search(t) or (_ANIMAL.search(t) and not _TURNED.search(t)) or (_PAST.search(t) and not _NOW.search(t)):
        return None
    return _pick(t)


def threat(t: str) -> Hit | None:
    """คนที่คิดร้ายอยู่ใกล้ตัว × บอกได้ว่าอยู่ตรงไหน — ไม่ต้องรู้จักทุกคำที่ใช้เรียกอาวุธหรือคนร้าย"""
    if len(t) > 600:
        return None
    w = read(t)
    if not w:
        return None
    return Hit("danger_near", "witness" if w == "other" else "threat" if w == "remote" else "violence", 75 if w == "other" else 85)


RULES = (threat,)

_LEAVE_LINE_TH = "พูดไม่ได้ให้เปิดสายค้างไว้"
STEPS = {
    "th": {
        "door": ("อย่าเปิดประตู และอย่าออกไปดูหรือออกไปคุยนะ ตอนนี้ข้างในปลอดภัยกว่าข้างนอก", (
            f"พาทุกคนไปล็อกตัวเองในห้องที่ล็อกได้ ห่างจากประตูและหน้าต่าง แล้วโทร 191 ตอนนี้ พูดเบาๆ บอกที่อยู่ให้ชัด และบอกว่าเขามีอะไรอยู่ในมือ · {_LEAVE_LINE_TH}",
            "ประตูหน้าต่างบานอื่นล็อกให้ครบ เฉพาะบานที่ไปถึงได้โดยไม่ต้องเข้าใกล้เขา",
            "โทรบอกยาม นิติบุคคล หรือคนที่ไว้ใจ ให้ช่วยโทรแจ้งอีกทาง — บอกเขาว่าไม่ต้องเดินมาหา"),
            "ประตูล็อกอยู่ไหม และในบ้านมีใครอยู่กับคุณบ้าง?"),
        "inside": ("เขาอยู่ข้างในกับคุณ เป้าหมายเดียวตอนนี้คือให้มีประตูหรือระยะคั่นระหว่างคุณกับเขา", (
            "ถ้าออกอีกทางได้โดยไม่ต้องผ่านเขา ออกไปเลย ไม่ต้องเก็บของ · ออกไม่ได้ ให้เข้าห้องที่ล็อกได้และเอาของหนักขวางประตูไว้",
            f"โทร 191 ทันทีที่ทำได้ พูดเบาๆ บอกที่อยู่และห้องที่คุณอยู่ · {_LEAVE_LINE_TH}",
            f"อย่าขวางทางออกของเขา อย่าแย่งของในมือเขา · มีคนเจ็บ โทร {EMS_TH}"),
            "ตอนนี้มีประตูคั่นระหว่างคุณกับเขาไหม?"),
        "vehicle": ("อยู่ในรถ ล็อกประตู ปิดกระจก และอย่าลงไปคุย", (
            "ถ้าขับออกได้ ขับไปที่มีคนและไฟสว่าง เช่น ปั๊มน้ำมันหรือสถานีตำรวจ ไม่ต้องกลับบ้าน · ออกไม่ได้ ให้บีบแตรค้างไว้ให้คนหันมามอง",
            f"โทร 191 บอกถนน ทิศทาง จุดสังเกต และทะเบียนรถเขาถ้าเห็น · {_LEAVE_LINE_TH}",
            "ปลอดภัยแล้วค่อยเก็บภาพจากกล้องหน้ารถ และแจ้งความที่สถานีใกล้ที่สุด"),
            "ตอนนี้รถคุณขยับออกได้ไหม?"),
        "ride": ("ให้มีคนข้างนอกรู้ว่าคุณอยู่ตรงไหนก่อนเป็นอย่างแรก", (
            f"โทร 191 บอกตำแหน่งและทะเบียนรถ · {_LEAVE_LINE_TH}",
            "ส่งตำแหน่งสดและทะเบียนรถให้คนที่ไว้ใจ แล้วโทรหาเขา พูดให้คนขับได้ยินว่ามีคนรอรับอยู่ · ถ้าเรียกผ่านแอป กดปุ่มฉุกเฉินในแอป",
            "บอกให้จอดตรงที่มีคน เช่น ปั๊มหรือร้านสะดวกซื้อ แล้วลงตรงนั้น — อย่ากระโดดลงตอนรถวิ่ง"),
            "ตอนนี้รถยังวิ่งอยู่ไหม และเห็นป้ายหรือจุดสังเกตอะไรบ้าง?"),
        "followed": ("ให้มีคนอื่นอยู่รอบตัวคุณก่อน และอย่าให้เขารู้ว่าบ้านคุณอยู่ไหน", (
            "อย่ากลับบ้านตอนนี้ ไปที่มีคนเยอะและไฟสว่าง เช่น ร้านสะดวกซื้อ ปั๊มน้ำมัน หรือสถานีตำรวจ แล้วบอกพนักงานตรงๆ ว่ามีคนตาม",
            f"โทร 191 บอกตำแหน่งให้ชัด (ชื่อร้าน ถนน จุดสังเกต) · {_LEAVE_LINE_TH}",
            "โทรหาคนที่ไว้ใจ เปิดสายคุยไว้ และแชร์ตำแหน่งให้เขา · ถ้าอยู่ในรถ ล็อกประตูและอย่าจอดลงไปคุย"),
            "ตอนนี้ใกล้คุณมีร้านหรือที่ที่มีคนอยู่ไหม?"),
        "outside": ("ถอยออกมาก่อน ไม่ต้องเถียงและไม่ต้องสู้เพื่อของ ของหาใหม่ได้", (
            "อย่าขัดขืน ถ้าเขาจะเอาของ ให้วางแล้วถอย ไปทางที่มีคนและแสงไฟ เช่น ร้านหรือปั๊ม แล้วตะโกนให้คนหันมามอง",
            f"พ้นระยะเขาแล้ว โทร 191 บอกตำแหน่ง ลักษณะคน และทางที่เขาไป · {_LEAVE_LINE_TH}",
            f"มีแผลหรือมีคนเจ็บ โทร {EMS_TH}"),
            "ตอนนี้คุณห่างจากเขาแล้วหรือยัง?"),
        "remote": ("ถูกขู่แบบนี้กลัวเป็นเรื่องปกติ และแจ้งความได้เลยโดยไม่ต้องรอให้เกิดเรื่องก่อน", (
            "ถ้าเขารู้ที่อยู่ หรือบอกว่ากำลังมา โทร 191 ตอนนี้ ล็อกบ้าน และอย่าอยู่คนเดียว",
            "อย่าตอบโต้ อย่านัดเจอ และอย่าบอกว่าคุณอยู่ไหน · ปิดการแชร์ตำแหน่งและเช็กอินไว้ก่อน",
            "แคปข้อความ เบอร์ ชื่อบัญชี วันเวลา เก็บไว้ก่อนบล็อก แล้วเอาไปแจ้งความ"),
            "เขารู้ที่อยู่หรือที่ทำงานของคุณไหม?"),
        "other": ("คุณช่วยเขาได้มากที่สุดด้วยการโทรแทน โดยไม่เข้าไปคนเดียว", (
            "ถ้ายังเกิดอยู่ โทร 191 ตอนนี้ บอกที่อยู่ให้ชัด — แจ้งได้โดยไม่ต้องบอกชื่อคุณ",
            f"อย่าเข้าไปห้ามเอง อยู่ในที่ที่เขาทำอะไรคุณไม่ได้ แล้วจำเวลาและลักษณะไว้บอกตำรวจ · มีคนเจ็บ โทร {EMS_TH}",
            "ถ้าเป็นเด็ก ผู้สูงอายุ หรือเกิดซ้ำ โทร 1300 (ศูนย์ช่วยเหลือสังคม 24 ชม.)"),
            "ตอนนี้ยังเกิดอยู่ไหม และคุณอยู่ในที่ปลอดภัยหรือเปล่า?"),
    },
    "en": {
        "door": ("Don't confront them and don't open the door, not even to look or to talk. Right now inside is safer than outside.", (
            "Call the police now (191 in Thailand, or your local emergency number). Speak quietly, give your address, and say what they're holding. If you can't talk, leave the line open.",
            "Lock every door and window, move away from them, and get everyone into a room that locks.",
            "Call building security or someone you trust so they can report it too — tell them not to walk over."),
            "Is the door locked, and who is in the house with you?"),
        "inside": ("They're inside with you, so the one goal now is a door or distance between you and them.", (
            "If you can get out another way without passing them, go now and leave everything. If not, get into a room that locks and push something heavy against the door.",
            "Call the police as soon as you can (191 in Thailand, or your local emergency number). Speak quietly; say the address and which room you're in. If you can't talk, leave the line open.",
            f"Don't block their way out and don't grab for what they're holding. If anyone is hurt: {EMS_TH} in Thailand, or your local ambulance number."),
            "Is there a door between you and them right now?"),
        "vehicle": ("Stay in the car: doors locked, windows up, don't get out to talk.", (
            "If you can drive away, go somewhere busy and lit, like a petrol station or police station, not home. If you can't move, hold the horn down.",
            "Call the police (191 in Thailand, or your local emergency number) with the road, direction, a landmark, and their plate if you can see it.",
            "Once you're safe, save the dashcam footage and report it at the nearest station."),
            "Can your car move right now?"),
        "ride": ("First, make sure someone outside the car knows where you are.", (
            "Call the police (191 in Thailand, or your local emergency number) with your location and the plate. If you can't talk, leave the line open.",
            "Send your live location and the plate to someone you trust and call them out loud. If you booked through an app, press its emergency button.",
            "Ask to stop where there are people, like a petrol station, and get out there. Don't jump from a moving car."),
            "Is the car still moving, and what signs can you see?"),
        "followed": ("Don't go home yet, so they don't learn where you live.", (
            "Don't go home yet. Go somewhere busy and bright: a convenience store, petrol station or police station. Tell the staff plainly that someone is following you.",
            "Call the police (191 in Thailand, or your local emergency number) with the shop name, street or a landmark. If you can't talk, leave the line open.",
            "Call someone you trust, stay on the line and share your location. If you're in a car, keep it locked and don't stop to talk."),
            "Is there a shop or a place with people near you right now?"),
        "outside": ("Back away first. Don't argue, and don't fight over things — they can be replaced.", (
            "Don't resist. If they want your things, put them down and step back, toward people and light like a shop, and shout so others look.",
            "Once you're out of reach, call the police (191 in Thailand, or your local emergency number): where, what they look like, which way they went.",
            f"If anyone is hurt, call an ambulance ({EMS_TH} in Thailand)."),
            "Are you away from them now?"),
        "remote": ("Being scared by this makes sense, and you can report a threat without waiting for something to happen.", (
            "If they know your address or say they're coming, call the police now (191 in Thailand, or your local emergency number), lock up, and don't stay alone.",
            "Don't argue back, don't agree to meet, don't say where you are. Turn off location sharing.",
            "Screenshot the messages, number, account name and times before you block them, then take that to the police."),
            "Do they know where you live or work?"),
        "other": ("The best help you can give is to make the call for them, not to step in alone.", (
            "If it's still happening, call the police now (191 in Thailand, or your local emergency number) with the exact address. You don't have to give your name.",
            f"Don't try to stop it yourself. Stay where they can't reach you, and note the time and what you saw or heard. If anyone is hurt, call an ambulance ({EMS_TH} in Thailand).",
            "If it's a child or an older person, or it keeps happening, in Thailand call 1300 (24 hours)."),
            "Is it still happening, and are you somewhere safe?"),
    },
}
_WHERE_TH = {"door": "อยู่นอกประตู/นอกบ้าน ผู้ใช้อยู่ข้างใน", "inside": "อยู่ข้างในกับผู้ใช้", "vehicle": "อยู่นอกรถ ผู้ใช้อยู่ในรถตัวเอง", "ride": "เป็นคนขับรถที่ผู้ใช้นั่งอยู่",
             "followed": "กำลังตามผู้ใช้", "outside": "เผชิญหน้ากับผู้ใช้ข้างนอก", "remote": "ขู่มาทางโทรศัพท์หรือออนไลน์", "other": "กำลังทำร้ายคนอื่น ผู้ใช้เป็นคนเห็น"}
_OWN = {"violence", "intruder", "threat", "witness", "weapon", "robbery", "relationship", "control_en", "decision", "debt", "housing", "family", "titan_exit", "stress", "help", "money", "work"}


_ON_ME = _rx(r"(?:ตี|ทำร้าย|ตบ|ต่อย|เตะ|ทุบ|ไล่|ขู่|ฆ่า|หันมา|มาหา)\S{0,6}?(?:หนู|ผม|ฉัน|เรา|กู)|มีด|ปืน|ขวาน")


def place(text, a: dict | None) -> str | None:
    """ตำแหน่งที่ใช้เลือกคำตอบได้ — เฉพาะเมื่อ assess เห็นอันตรายจากคนแล้ว และไม่มีเรื่องที่มีคำตอบเฉพาะกว่า (ค้ามนุษย์ คลิป เด็ก)"""
    a = a or {}
    if a.get("crisis") or a.get("scam") or (a.get("text_risk") or 0) < 60:
        return None
    topics = set(a.get("topics") or [])
    kind = (a.get("disaster") or {}).get("kind")
    if not (topics & {"violence", "intruder", "threat", "witness", "robbery"} or kind == "intruder") or topics - _OWN or kind not in (None, "intruder", "violence"):
        return None
    w = read(text)
    # เห็นคนในบ้านถูกทำร้าย (ไม่ใช่ตัวเขาเอง และไม่ได้กำลังถูกล้อมอยู่): คำตอบเดิมของเรื่องนี้ครบกว่า — ไม่ใช่ความผิดของคุณ อย่าเข้าไปห้ามเอง สายด่วนเด็ก 1387
    from core.kernel_voice import _FAMILY_WITNESS
    if w not in (None, "door", "vehicle") and _FAMILY_WITNESS.search(text) and not _ON_ME.search(text):
        return None
    return w


def reply(text, a: dict, sign: str, status: str = "", footer: bool = True) -> str | None:
    from core.lang_signals import detect_lang
    lang = detect_lang(text)
    w = place(text, a) if lang in STEPS else None
    if not w:
        return None
    head, steps, ask = STEPS[lang][w]
    tag = ("\n· ตอบจากสมการของระบบ — ไม่ได้ใช้ AI" if lang == "th" else "\n· Answered from the system's equations — no AI used") if footer else ""
    return (f"{head}\n\n" + (f"{status}\n\n" if status else "") + "\n".join(f"{i + 1}) {s}" for i, s in enumerate(steps)) + f"\n\n{ask}\n\n{sign}{tag}")


def note(text, a: dict) -> str:
    """หมายเหตุให้ AI: อันตรายอยู่ตรงไหน และขั้นตอนที่ถูกสำหรับตำแหน่งนั้น"""
    w = place(text, a)
    if not w:
        return ""
    head, steps, ask = STEPS["th"][w]
    return (f"[อันตรายจากคน: {_WHERE_TH[w]} — ตอบสั้น เรียงตามนี้: {head} / " + " / ".join(steps) + f" / แล้วถามแค่: {ask}"
            + (" · ห้ามบอกให้ออกไปข้างนอก ไปหาเพื่อนบ้าน หรือไปอยู่กับคนอื่น เพราะต้องผ่านคนนั้น" if w in ("door", "vehicle") else "") + "]")


# คำตอบของ AI ที่บอกให้เดินออกไปหาคนร้าย — ตัดประโยคนั้นทิ้ง
_GO_OUT = _rx(r"(?<!อย่า)(?<!อย่าเพิ่ง)(?<!ไม่ต้อง)(?<!ห้าม)(?<!ไม่ควร)(?:รีบ)?(?:ออกไป(?:อยู่|หา|ที่|ข้างนอก|คุย|ดู|จากบ้าน|นอกบ้าน)|ออกจากบ้าน|เปิดประตู(?:ไป|ออก|คุย)|ลงไป(?:คุย|ดู)|ลงจากรถ)|"
              r"\b(?<!don't\s)(?<!not\s)(?<!never\s)(?:go\s+(?:out(?:side)?|to\s+a\s+(?:neighbou?r|public\s+place))|leave\s+(?:the|your)\s+(?:house|home|apartment|car)|get\s+out\s+of\s+(?:the|your)\s+(?:house|car)|open\s+the\s+door)\b")
_NEG = _rx(r"อย่า|ห้าม|ไม่ต้อง|ไม่ควร|\b(?:don'?t|do\s+not|never|avoid)\b")


def guard(text, reply_: str, a: dict) -> str:
    """AI ห้ามบอกให้คนที่อยู่หลังประตูเดินออกไปหาอันตราย — ตัดเฉพาะบรรทัดนั้น แล้วใส่ขั้นที่ถูกไว้บนสุดถ้ายังไม่มี"""
    w = place(text, a) if isinstance(reply_, str) and reply_ else None
    if w not in ("door", "vehicle"):
        return reply_
    keep, cut = [], False
    for line in reply_.split("\n"):
        if _GO_OUT.search(line) and not _NEG.search(line):
            cut = True
            continue
        keep.append(line)
    if not cut:
        return reply_
    head, steps, _ = STEPS["en" if not re.search(r"[฀-๿]", text) else "th"][w]
    return f"{head}\n\n{steps[0]}\n\n" + re.sub(r"\n{3,}", "\n\n", "\n".join(keep)).strip()
