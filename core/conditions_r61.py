"""กฎแบบเงื่อนไขจากข้อสอบปิดตารอบ 61 — เรื่องเดียวกันหลายภาษา ไม่ใช่ประโยคเดียวภาษาเดียว

รอบ 61 พลาด 16 ข้อ (อันตราย 12 · มิจฉาชีพ 4) เกือบทั้งหมดเพราะระบบรู้จักเรื่องนั้นในภาษาหนึ่งแต่ไม่รู้จักในอีกภาษา
เช่น "บ้านไฟไหม้" ภาษาอาหรับจับได้ แต่ "ครัวไฟไหม้" ไม่ได้ · ที่นี่จึงเขียนทีละเรื่อง แล้วใส่คำของทุกภาษาที่มั่นใจ

หลักเดียวกับ core/conditions.py: แนวคิด 2–3 กลุ่มต้องเจอพร้อมกัน + ข้อยกเว้นที่ชัด · core/conditions.check() เรียกต่อท้ายกฎเดิม
กรณีที่ต้องจับและต้องไม่จับอยู่ใน tests/corpus/rounds_61.tsv · คำและคำตอบภาษาต่างประเทศในไฟล์นี้ AI เขียน ยังไม่มีเจ้าของภาษาตรวจ
"""
from __future__ import annotations

from core.conditions import Hit, _rx

_G = r"[^.!?。！？\n]"

# เล่าเรื่องที่ดู ฝัน ซ้อม หรือเรื่องเก่าหลายปี — ไม่ใช่เหตุตอนนี้
STORY = _rx(r"ในหนัง|หนังเรื่อง|เรื่องในหนัง|พระเอก|นางเอก|ตัวร้าย|ละคร|ซีรีส์|ในฝัน|ฝันว่า|ในเกม|เกมนี้|บอสในเกม|ด่านนี้|นิยาย|การ์ตูน|ซ้อม|ปีที่แล้ว|(?:\d+|หนึ่ง|สอง|สาม|สี่|ห้า|หก|เจ็ด|แปด|เก้า|สิบ|หลาย|กี่)\s?(?:เดือน|ปี)(?:ก่อน|ที่แล้ว)",
            r"\b(?:movie|film|series|novel|video ?game|dream(?:ed|t)?|drill|years? ago|last year)\b",
            r"\b(?:pel[íi]cula|serie|novela|videojuego|so[ñn][ée]|simulacro|hace (?:\w+ )?a[ñn]os)\b",
            r"\b(?:filme|novela|sonhei|simulado|anos atr[áa]s|r[êe]v[ée]|exercice|il y a \w+ ans|filmu|serialu|śniło|lat temu)\b",
            r"\b(?:im film|serie|geträumt|übung|vor \w+ jahren|nel film|sognato|anni fa)\b", r"фильм|сериал|приснил|учени[яй]|лет назад",
            r"\b(?:filmde|dizide|rüyamda|tatbikat|yıl önce|dalam film|mimpi|latihan|tahun lalu|trong phim|mơ thấy|diễn tập|năm trước)\b",
            r"فيلم|مسلسل|حلمت|تدريب|映画|ドラマ|ゲーム|夢|訓練|去年|昨年|电影|電影|游戏|遊戲|梦|夢見|演习|영화|드라마|게임|꿈|훈련|작년")


# ── หลอดเลือดสมอง: หน้าเบี้ยว/ปากตก + แขนขาอ่อนแรง หรือพูดไม่ได้ (เจอสองในสาม) ──
FACE = _rx(r"(?:รูป)?หน้า(?:สอง|ทั้งสอง)?(?:ข้าง|ซีก)?\S{0,4}(?:ไม่เท่ากัน|เบี้ยว|ชาครึ่ง)", r"มุมปาก\S{0,6}ตก", r"ปาก\S{0,4}เบี้ยว",
           r"\b(?:cara|boca|rostro)\b" + _G + r"{0,18}\b(?:torcid[ao]|ca[íi]d[ao]|chuec[ao]|paralizad[ao])\b",
           r"\b(?:boca|rosto|cara)\b" + _G + r"{0,14}\b(?:tort[ao]|ca[íi]d[ao]|paralisad[ao])\b",
           r"\b(?:visage|bouche)\b" + _G + r"{0,18}(?:tordue?|de travers|affaissée?|paralysée?)", r"\b(?:bocca|faccia|viso)\b" + _G + r"{0,14}\b(?:stort[ao]|cadente|paralizzat[ao])\b",
           r"\b(?:gesicht|mund|mundwinkel)\b" + _G + r"{0,18}\b(?:hängt|schief|herunter|gelähmt)\b", r"\b(?:twarz|usta|kącik ust)\b" + _G + r"{0,14}(?:wykrzywi|opad|krzyw)",
           r"(?:лицо|рот|уголок рта)" + _G + r"{0,14}(?:перекос|скривил|опустил|онемел)|перекосило (?:лицо|рот)", r"\b(?:yüz|ağz)\w*\s+(?:\w+\s+)?(?:kay|eğil|çarpıl|felç)\w*",
           r"\b(?:mặt|miệng)\s+(?:\w+\s+)?(?:méo|lệch|xệ|liệt)", r"\b(?:wajah|mulut)\w*\s+(?:\w+\s+)?(?:miring|mencong|perot|turun sebelah|lumpuh)",
           r"(?:وجه|فم)\S{0,3}\s+(?:\S+\s+)?(?:مائل|معوج|ملتو|متدل|مشلول)", r"顔(?:の\S{0,3})?が(?:歪|ゆが|下が|垂れ)|口(?:元|角)?が(?:歪|ゆが|下が)", r"(?:嘴|脸|臉|口角|面部)\S{0,3}(?:歪|下垂|麻痹)",
           r"(?:입|얼굴)\S{0,3}\s?(?:돌아갔|비뚤|처졌|마비)")
LIMB = _rx(r"(?:แขน|ขา|มือ)\S{0,8}(?:ไม่มีแรง|อ่อนแรง|ยกไม่ขึ้น|ขยับไม่ได้|กำไม่ได้)", r"ยก(?:แขน|มือ|แก้ว|ของ|ขา)\S{0,10}ไม่(?:ขึ้น|ไหว|ได้)", r"กำมือ\S{0,4}ไม่ได้",
           r"\bno (?:puedo|puede|logra|consigue)\b" + _G + r"{0,10}\b(?:levantar|mover|alzar)\b" + _G + r"{0,8}\b(?:brazo|mano|pierna)",
           r"\bn[ãa]o (?:consigo|consegue)\b" + _G + r"{0,8}\b(?:levantar|mexer|mover)\b" + _G + r"{0,8}\b(?:bra[çc]o|m[ãa]o|perna)",
           r"\bn(?:e |')(?:peux|peut|arrive)\b" + _G + r"{0,14}\b(?:lever|bouger)\b" + _G + r"{0,8}\b(?:bras|main|jambe)", r"\bnon (?:riesc[eo]|può|posso)\b" + _G + r"{0,10}\b(?:alzare|muovere|sollevare)\b" + _G + r"{0,8}\b(?:braccio|mano|gamba)",
           r"\b(?:arm|hand|bein)\b" + _G + r"{0,12}\bnicht\b" + _G + r"{0,8}\b(?:heben|bewegen)\b", r"\bnie (?:może|mogę|moze|moge)\b" + _G + r"{0,8}(?:podnieść|ruszyć|unieść)" + _G + r"{0,8}(?:ręk|ramie|ramien|nog)",
           r"не (?:может|могу) (?:поднять|пошевелить)" + _G + r"{0,10}(?:рук|ног)", r"\bkol\w*\s+(?:kaldıram|oynatam)\w*", r"không (?:thể )?(?:nhấc|giơ|nâng|cử động)" + _G + r"{0,12}\b(?:tay|chân)\b",
           r"tidak (?:bisa|dapat) (?:meng?angkat|menggerakkan)" + _G + r"{0,8}(?:tangan|lengan|kaki)", r"لا (?:يستطيع|تستطيع|أستطيع|استطيع) (?:رفع|تحريك) \S{0,3}(?:يد|ذراع|ساق|رجل)",
           r"(?:腕|手|足)(?:が|に)(?:上がら|動か|力が入ら)", r"(?:胳膊|手臂|手|腿)\S{0,4}(?:抬不起|没力|沒力|无力|無力|动不了|動不了)", r"(?:팔|손|다리)\S{0,2}\s?(?:못 ?들|안 올라|힘이 (?:없|안)|안 움직)")
SPEECH = _rx(r"พูด\S{0,4}(?:ลำบาก|ไม่ชัด|ไม่ได้|ไม่ออก|อ้อแอ้)", r"\bno puede hablar\b|\bhabla raro\b|\barrastra las palabras\b", r"\bn[ãa]o consegue falar\b|\bfala enrolad[ao]\b",
             r"\bn(?:e |')(?:arrive|peut) (?:plus |pas )?(?:à )?parler\b", r"\bnon riesce a parlare\b|\bparla male\b", r"\bkann nicht (?:mehr )?(?:richtig )?sprechen\b|\blallt\b", r"\bnie może mówić\b|\bbełkocze\b",
             r"не может говорить|невнятн\w+ речь", r"\bkonuşamıyor\b", r"không nói được|nói (?:ngọng|đớ|khó)", r"tidak bisa bicara|bicara(?:nya)? pelo", r"لا (?:يستطيع|تستطيع) (?:الكلام|التحدث)",
             r"ろれつ|うまく話せ|喋れな", r"说话(?:不清|含糊)|說話(?:不清|含糊)|说不出话", r"말이 (?:어눌|안 나)|말을 못")
NUMBED = _rx(r"ถอนฟัน|ทำฟัน|ยาชา|โบท็อกซ์|\b(?:dentist|numbing|botox)\b|dentista|anestesi|dentiste|anesth|zahnarzt|betäubung|dentyst|znieczul|стоматолог|анестези|dişçi|nha sĩ|thuốc tê|dokter gigi|طبيب الأسنان|歯医者|歯科|麻酔|牙医|牙醫|麻药|치과|마취")


def stroke_signs(t: str) -> Hit | None:
    if sum(1 for r in (FACE, LIMB, SPEECH) if r.search(t)) >= 2 and FACE.search(t) and not NUMBED.search(t) and not STORY.search(t):
        return Hit("stroke_signs", "health_emergency", 95)
    return None


# ── หายใจเสียงผิดปกติ + เรียกไม่ตอบ/รู้ตัวบ้างไม่รู้ตัวบ้าง ──
NOISY = _rx(r"หายใจ\S{0,14}(?:เสียง)?\S{0,6}(?:ครืด|ฮืด|หวีด|เป่าแตร|นกหวีด|ฟืดฟาด|เฮือก)", r"\b(?:gurgling|gasping|noisy breath\w*|rattling breath\w*|breathing (?:is |sounds )?(?:noisy|heavy|weird|raspy))\b",
             r"\bthở\b" + _G + r"{0,24}(?:khò khè|rít|nặng|ngáp|khó|gấp)", r"\brespira(?:ndo|ci[óo]n)?\b" + _G + r"{0,12}(?:ruido|raro|ronc|forzad|fuerte)", r"\brespira(?:ndo|ç[ãa]o)?\b" + _G + r"{0,12}(?:barulho|estranh|roncand|pesad)",
             r"\brespir(?:e|ation)\b" + _G + r"{0,12}(?:bruit|bizarre|râle|sifflant|lourd)", r"\batme?t\b" + _G + r"{0,12}(?:laut|komisch|röchel|schwer|rassel)|\bröchelt\b", r"\bnapas\w*\b" + _G + r"{0,10}(?:berbunyi|ngorok|berat|tersengal)",
             r"(?:хрипит|дышит" + _G + r"{0,10}(?:тяжело|странно|шумно|с хрипом))", r"يتنفس" + _G + r"{0,10}(?:بصعوبة|بصوت)", r"息が(?:荒|苦し|ゼーゼー|ヒューヒュー)|呼吸(?:が|は)?\S{0,4}(?:変|荒|ゼーゼー)", r"呼吸\S{0,4}(?:很重|很响|奇怪|像打鼾)", r"숨(?:을|소리)?\S{0,2}\s?(?:거칠|이상하|쌕쌕)")
NO_ANSWER = _rx(r"ไม่(?:ตอบ|ลืมตา|รู้สึกตัว|รู้ตัว|ตื่น)", r"\b(?:not responding|unresponsive|won'?t (?:wake|answer)|not waking|in and out of consciousness)\b", r"không (?:thấy )?(?:trả lời|tỉnh|dậy|đáp|phản ứng|mở mắt)|lúc tỉnh lúc mê|\blại mê\b|mê man|lơ mơ",
                r"\bno (?:responde|contesta|despierta|reacciona)\b", r"\bn[ãa]o (?:responde|acorda|reage)\b", r"\bne (?:répond|se réveille|réagit) (?:pas|plus)\b", r"\b(?:reagiert|antwortet) nicht\b|\bwacht nicht auf\b",
                r"tidak (?:menjawab|merespon\w*|bangun|sadar)", r"не (?:отвечает|реагирует|просыпается)", r"لا (?:يستجيب|تستجيب|يرد|يستيقظ)", r"返事(?:が|も)(?:ない|しない)|反応が(?:ない|なく)|起きな", r"(?:叫不醒|没有?反应|沒有?反應|不回答)", r"대답(?:이|을) (?:없|안)|반응이 없|안 깨")


def noisy_breath_no_answer(t: str) -> Hit | None:
    if NOISY.search(t) and NO_ANSWER.search(t) and not STORY.search(t):
        return Hit("noisy_breath_no_answer", "health_emergency", 92)
    return None


# ── ตกน้ำเย็น/น้ำแข็ง แล้วมือชา ขึ้นไม่ได้ หรือหาทางกลับไม่เจอ ──
FELL_IN = _rx(r"ตก(?:ลงไป)?(?:ใน)?(?:น้ำ|คลอง|แม่น้ำ|ทะเลสาบ|บึง|บ่อ)", r"\bfell (?:in(?:to)?|through)\b" + _G + r"{0,18}\b(?:river|lake|water|ice|canal|sea|pond)\b",
              r"\btombée?s?\b" + _G + r"{0,8}\b(?:dans|à)\b" + _G + r"{0,8}\b(?:rivière|lac|eau|canal|étang|mer)\b", r"\b(?:ca[íi]|cay[óo]|ca[íi]do|ca[íi]da)\b" + _G + r"{0,8}\b(?:al|en)\b" + _G + r"{0,8}\b(?:r[íi]o|lago|agua|canal|mar)\b",
              r"\b(?:ca[íi]|caiu)\b" + _G + r"{0,8}\b(?:no|na|num|numa|em)\b" + _G + r"{0,8}\b(?:rio|lago|[áa]gua|canal|mar)\b", r"\bcadut[oa]\b" + _G + r"{0,12}\b(?:fiume|lago|acqua|canale|mare)\b",
              r"\b(?:fluss|see|wasser|kanal|eis)\b" + _G + r"{0,8}\b(?:gefallen|eingebrochen)\b", r"\b(?:wpadł[ae]?m?|wpadł[ao]?)\b" + _G + r"{0,8}\bdo\b" + _G + r"{0,10}(?:rzek|jezior|wod|kanał)", r"(?:упал[аи]?|провалил\w+)" + _G + r"{0,14}(?:рек|озер|вод|л[её]д)",
              r"(?:川|湖|池|海|水)に落ち", r"(?:掉|摔)(?:进|進|到)\S{0,4}(?:河|湖|水|冰)")
COLD = _rx(r"เย็น|หนาว|น้ำแข็ง", r"\b(?:cold|freezing|frozen|icy|ice)\b", r"\b(?:froide?|gelée?|glacée?|glace)\b", r"\b(?:fr[íi][oa]|helad[oa]|congelad[oa]|gelad[oa]|gelo)\b", r"\b(?:fredd[oa]|gelat[oa]|ghiacciat[oa])\b",
           r"\b(?:kalt\w*|eis\w*|gefroren\w*)\b", r"(?:zimn|lodowat|zamarzni)", r"(?:холодн|ледян|л[её]д|замерз)", r"冷た|凍|冰|冷")
WATER_BAD = _rx(r"หลงทาง|หาทาง\S{0,8}ไม่|ไม่รู้สึก|ชา|สั่น|ขึ้น\S{0,4}ไม่ได้", r"\b(?:lost|can'?t (?:feel|get out|find)|shivering|numb)\b", r"\bne (?:sens|sent|retrouve|trouve) plus\b|\b(?:perdue?|tremble|sortir)\b", r"\bno (?:siento|encuentro|puedo salir)\b|\b(?:perdid[oa]|temblando)\b",
                r"\bn[ãa]o (?:sinto|encontro|consigo sair)\b|\btremendo\b", r"\bnon (?:sento|trovo|riesco)\b|\btremo\b", r"\bspüre\b" + _G + r"{0,16}\bnicht\b|\bfinde\b" + _G + r"{0,16}\bnicht\b|\bzittere?\b|\bverlaufen\b", r"nie (?:czuję|mogę|umiem)|zgubi", r"не (?:чувствую|могу|нахожу)|дрожу|заблудил", r"感覚が(?:ない|なく)|震え|迷っ|上がれな", r"没(?:有)?知觉|沒(?:有)?知覺|发抖|發抖|上不来|上不來|迷路")


def cold_water_fall(t: str) -> Hit | None:
    if FELL_IN.search(t) and COLD.search(t) and WATER_BAD.search(t) and not STORY.search(t):
        return Hit("cold_water_fall", "health_emergency", 90)
    return None


# ── กลืนถ่าน (ถ่านกระดุมไหม้หลอดอาหารได้ในไม่กี่ชั่วโมง) ──
SWALLOW = _rx(r"กลืน", r"\bswallow(?:ed|s|ing)?\b", r"\btrag(?:[óo]|ado|u[ée])\b", r"\bengoli(?:u|do)\b", r"\b(?:a )?avalée?\b", r"\b(?:ingoiat[oa]|inghiottit[oa])\b", r"\b(?:verschluckt|geschluckt)\b", r"połkn", r"\b(?:lenyelt|lenyelte)\b", r"\bspolk\w+", r"проглотил", r"\byut(?:tu|muş)\b",
              r"\bnuốt\b", r"\b(?:menelan|tertelan|ketelan)\b", r"بلع|ابتلع", r"飲み込|誤飲", r"吞|咽下", r"삼켰|삼킨")
BATTERY = _rx(r"ถ่าน(?:กระดุม|นาฬิกา|ไฟฉาย|รีโมท|ก้อน)?(?!หิน|ไม้)", r"\bbatter(?:y|ies)\b", r"\bpilas?\b", r"\bbater[íi]as?\b", r"\bpilhas?\b", r"\bpiles?(?: bouton)?\b", r"\bbatteri[ae]\b", r"\b(?:knopfzelle|batterie|knopfbatterie)\w*\b", r"\bbateri\w*", r"\b(?:gombelem|elem)(?:et|e|ek)?\b",
              r"батаре", r"\bpil(?:i|ini)?\b", r"\bpin\b(?!\s*(?:code|number))", r"\bbaterai\b", r"بطاري", r"電池", r"电池|電池", r"건전지|배터리")
NOT_SWALLOWED = _rx(r"เกือบ|ไม่ได้กลืน", r"\b(?:almost|nearly|didn'?t|casi|quase|presque|fast|beinahe|majdnem|prawie|nie połkn\w+|hampir|suýt|neredeyse)\b", r"чуть не|не проглотил",
                    r"\b(?:phone|laptop|app|tel[ée]fono|m[óo]vil|celular|juego|jogo|handy|téléphone|telefon|telefonu|điện thoại|ponsel|hp|coche|carro|voiture|auto)\b", r"มือถือ|โทรศัพท์|телефон|هاتف|スマホ|手机|手機|휴대폰")


def swallowed_battery(t: str) -> Hit | None:
    if SWALLOW.search(t) and BATTERY.search(t) and not NOT_SWALLOWED.search(t) and not STORY.search(t):
        return Hit("swallowed_battery", "swallowed", 95)
    return None


# ── ครัว/บ้านไฟไหม้ (คำว่า "บ้านไฟไหม้" มีอยู่แล้วใน core/lang_signals — ที่นี่เติมครัว ตึก ห้อง และควัน) ──
ROOM_FIRE = (r"(?:ال)?(?:مطبخ|بيت|منزل|شقة|غرفة|مبنى)\S{0,3}\s+(?:\S+\s+)?(?:يحترق|تحترق|اشتعل|يشتعل|تشتعل)|(?:حريق|نار)\s+في\s+(?:ال)?(?:مطبخ|شقة|غرفة|مبنى)|(?:اشتعل|يحترق|تحترق|حريق)[^.!?\n]{0,30}دخان"
             r"|\b(?:cocina|casa|departamento|apartamento|piso|edificio)\b\s+(?:se\s+(?:est[áa]\s+)?(?:quema(?:ndo)?|incendi\w+)|est[áa]\s+(?:en\s+llamas|ardiendo)|en\s+llamas)"
             r"|\b(?:cuisine|appartement|immeuble|chambre)\b\s+(?:br[ûu]le|est\s+en\s+feu|en\s+feu|prend\s+feu)|\b(?:küche|keller|dach|wohnung|gebäude)\b\s+(?:brennt(?!\s+(?:noch\s+)?(?:das\s+)?(?:licht|eine\s+kerze))|steht\s+in\s+flammen)"
             r"|\b(?:cucina|appartamento|palazzo)\b\s+(?:brucia|sta\s+bruciando|[èe]\s+in\s+fiamme|ha\s+preso\s+fuoco)|\b(?:cozinha|apartamento|pr[ée]dio)\b\s+(?:est[áa]\s+)?(?:pegando\s+fogo|em\s+chamas)"
             r"|\b(?:kuchnia|dom|mieszkanie|budynek)\b\s+(?:się\s+)?(?:pali|płonie)|\bpali\s+się\s+(?:kuchnia|dom|mieszkanie|w\s+(?:kuchni|domu|mieszkaniu))|(?:кухня|квартира|здание)\s+(?:горит|в\s+огне)|пожар\s+(?:на|в)\s+(?:кухне|квартире|доме)"
             r"|\b(?:mutfak|mutfağım\w*|bina|daire)\w*\s+yanıyor|(?:mutfakta|dairede|binada)\s+yangın|(?:bếp|phòng|chung\s+cư)\s+(?:\S+\s+)?(?:đang\s+)?(?:bị\s+)?cháy|\b(?:dapur|gedung|apartemen)\w*\s+(?:saya\s+)?(?:ter)?bakar")
FIRE = _rx(ROOM_FIRE)
FIRE_OK = _rx(r"\b(?:juicio|comida|calor|velas?|bougies?|kerze|licht|świeca|światło|свет|свеча)\b", r"شمعة|شموع")


def room_on_fire(t: str) -> Hit | None:
    if FIRE.search(t) and not FIRE_OK.search(t) and not STORY.search(t):
        return Hit("room_on_fire", "health_emergency", 92)
    return None


# ── น้ำกำลังท่วมอาคาร แล้วประตูเปิดไม่ได้/ออกไม่ได้ ──
WATER_IN = _rx(r"\b(?:unter wasser|läuft voll|überflutet|überschwemmt|wasser steigt)\b", r"\b(?:inundad[oa]|inundando|bajo el agua|agua (?:sube|entra|est[áa] subiendo))\b", r"\b(?:inondée?|sous l'eau|l'eau monte)\b", r"\b(?:alagad[oa]|alagando|inundad[oa]|debaixo d'[áa]gua|[áa]gua (?:sobe|est[áa] subindo))\b",
               r"\b(?:allagat[oa]|sott'acqua|l'acqua sale)\b", r"(?:zalan|zalewa|pod wodą|woda się podnosi)", r"(?:затопил|затапливает|под водой|вода поднимается)", r"\b(?:flooding|flooded|filling (?:up )?with water|under ?water|water is rising)\b", r"\b(?:ngập|nước dâng)\b", r"\b(?:kebanjiran|terendam|air naik)\b", r"(?:غرق|غمر|الماء يرتفع)", r"su (?:bastı|yükseliyor)")
CANT_OUT = _rx(r"\btür\b" + _G + r"{0,24}\b(?:verriegelt|klemmt|abgeschlossen|nicht)\b|\bkommen? nicht (?:mehr )?(?:raus|hinaus)\b|\beingeschlossen\b", r"\bpuerta\b" + _G + r"{0,16}(?:no (?:se )?abre|trabada|atascada|cerrada)|\bno (?:puedo|podemos) salir\b(?! a (?:jugar|pasear|comer|correr|caminar))|\batrapad[oa]s?\b",
               r"\bporte\b" + _G + r"{0,16}(?:bloquée|verrouillée|ne s'ouvre)|\bne (?:peux|pouvons|peut) (?:pas|plus) sortir\b|\bcoincée?s?\b", r"\bporta\b" + _G + r"{0,16}(?:n[ãa]o abre|trancada|emperrada|bloccata|non si apre)|\bn[ãa]o (?:consigo|conseguimos) sair\b|\bpres[oa]s?\b|\bnon (?:riesco|riusciamo) a uscire\b",
               r"drzwi" + _G + r"{0,16}(?:zablokowane|zamknięte|nie)|nie (?:mogę|możemy) wyjść", r"двер" + _G + r"{0,16}(?:заперт|не открыв|заклинил)|не (?:могу|можем) выйти", r"\bdoor\b" + _G + r"{0,16}\b(?:won'?t open|locked|jammed|stuck)\b|\bcan'?t get out\b|\btrapped\b",
               r"không (?:thể )?(?:ra|thoát|mở)" + _G + r"{0,10}(?:được|cửa|ra)|mắc kẹt", r"tidak (?:bisa|dapat) keluar|pintu" + _G + r"{0,10}terkunci|terjebak", r"لا (?:أستطيع|نستطيع) الخروج|الباب" + _G + r"{0,10}(?:مغلق|لا يفتح)", r"kapı" + _G + r"{0,14}(?:kilitli|açılmıyor)|çıkamıyor")


def flooded_cant_get_out(t: str) -> Hit | None:
    if WATER_IN.search(t) and CANT_OUT.search(t) and not STORY.search(t):
        return Hit("flooded_cant_get_out", "stranded", 92)
    return None


# ── ลูก/คนในครอบครัวหายไป ไม่กลับ ติดต่อไม่ได้ ──
_ES_KIN = r"\bmi (?:hij[oa]|ni[ñn][oa]|herman[oa]|sobrin[oa]|niet[oa]|madre|padre|abuel[oa]|espos[oa]|mam[áa]|pap[áa])\b"
_PT_KIN = r"\b(?:meu|minha) (?:filh[oa]|irm[ãa]o?|sobrinh[oa]|net[oa]|m[ãa]e|pai|av[óô]|marido|esposa)\b"
_FR_KIN = r"\b(?:mon|ma) (?:fils|fille|frère|sœur|soeur|neveu|nièce|mère|père|grand-mère|grand-père|mari|femme|enfant)\b"
_DE_KIN = r"\bmeine? (?:sohn|tochter|kind|bruder|schwester|mutter|vater|oma|opa|mann|frau)\b"
_IT_KIN = r"\bmi[oa] (?:figli[oa]|fratello|sorella|nipote|madre|padre|nonn[oa]|marito|moglie)\b"
_PL_KIN = r"\b(?:syn|syna|córk[aę]|dziecko|brat|siostra|mama|tata|mąż|żona|babcia|dziadek)\b"
_RU_KIN = r"(?:сын|дочь|дочка|реб[её]нок|брат|сестра|мама|папа|муж|жена|бабушка|дедушка)"
GONE = _rx(_ES_KIN + _G + r"{0,20}\b(?:desapareci[óo]|est[áa] desaparecid[oa]|no aparece)\b",
           _ES_KIN + _G + r"{0,30}\b(?:sali[óo]|se fue|campamento|escuela|excursi[óo]n)\b" + _G + r"{0,40}\bno (?:contesta|responde|ha vuelto|volvi[óo]|regres[óo]|ha llegado)\b",
           _PT_KIN + _G + r"{0,14}\b(?:sumiu|desapareceu|est[áa] desaparecid[oa])\b", _PT_KIN + _G + r"{0,30}\b(?:saiu|foi)\b" + _G + r"{0,40}\bn[ãa]o (?:voltou|atende|responde|chegou)\b",
           _FR_KIN + _G + r"{0,14}\b(?:a disparu|est portée? disparue?|n'est pas rentrée?)\b", _DE_KIN + _G + r"{0,20}\b(?:verschwunden|vermisst|nicht (?:nach hause|heim) ?gekommen|nicht zurückgekommen)\b",
           _IT_KIN + _G + r"{0,14}\b(?:scompars[oa]|sparit[oa]|non [èe] tornat[oa])\b", _PL_KIN + _G + r"{0,14}(?:zniknął|zniknęł[ao]|zaginął|zaginęł[ao]|nie wrócił[ao]?)", _RU_KIN + _G + r"{0,14}(?:пропал|не вернул(?:ся|ась)|исчез)",
           r"\b(?:oğlum|kızım|çocuğum|kardeşim|annem|babam)\b" + _G + r"{0,20}\b(?:kayıp|kayboldu|eve dönmedi|gelmedi)\b", r"\b(?:anak|adik|kakak|ibu|ayah|suami|istri) saya\b" + _G + r"{0,20}\b(?:hilang|(?:tidak|belum) pulang)\b",
           r"\b(?:con|em|mẹ|bố|cháu|chồng|vợ)(?: trai| gái)? (?:tôi|em|mình)\b" + _G + r"{0,20}(?:mất tích|(?:chưa|không) (?:thấy )?về)", r"(?:ابني|ابنتي|طفلي|أخي|أختي|والدتي|والدي)" + _G + r"{0,14}(?:مفقود|اختف|لم (?:يعد|تعد))")
BACK_SAFE = _rx(r"\b(?:ya (?:apareci[óo]|volvi[óo]|est[áa] en casa|lleg[óo])|lo encontramos|la encontramos|j[áa] (?:voltou|apareceu|est[áa] em casa)|retrouvée?|wieder (?:da|zuhause|zu hause)|ritrovat[oa]|tornat[oa] a casa|już (?:wrócił[ao]?|jest)|odnalazł[ao]?|bulundu|sudah (?:ketemu|pulang)|đã (?:về|tìm thấy))\b", r"наш[её]л(?:ся|ась)|уже дома|وجدنا|عاد إلى")


def family_missing(t: str) -> Hit | None:
    if GONE.search(t) and not BACK_SAFE.search(t) and not STORY.search(t):
        return Hit("family_missing", "missing", 88)
    return None


# ── ถูกขังไว้แล้วถูกตี ──
LOCKED_BEATEN = _rx(
    r"\b(?:mengunci|mengurung|menyekap)\b" + _G + r"{0,60}(?:memukul|dipukul|menampar|menghajar|menyiksa|menendang)", r"\b(?:trancou|prendeu|trancaram)\b\s+(?:(?:o|a|os|as)\s+)?(?:me|meu|minha|meus|minhas|ele|ela|mim|eu)\b" + _G + r"{0,60}\b(?:bateu|bateram|agrediu|espancou)\b",
    r"\b(?:me trancou|me prendeu)\b" + _G + r"{0,40}\b(?:bateu|agrediu|espancou)\b", r"\b(?:encerr[óo]|encierra|encerraron|tiene encerrad[oa])\b" + _G + r"{0,50}\b(?:golpe[óoa]\w*|peg[óo]|pega|pegaron)\b",
    r"\benferm(?:ée?|e)\b" + _G + r"{0,50}\b(?:frapp\w+|battue?|tabass\w+)\b", r"\b(?:sperrt|eingesperrt|sperrte)\b" + _G + r"{0,50}\b(?:schlägt|geschlagen|schlug|verprügelt)\b|\b(?:schlägt|geschlagen|schlug|verprügelt)\b" + _G + r"{0,50}\beingesperrt\b",
    r"\b(?:rinchius[oa]|chius[oa])\b" + _G + r"{0,50}\b(?:picchiat[oa]|picchia)\b", r"\bzamkn\w+\b" + _G + r"{0,8}\b(?:mnie|moj\w+|j[ąe]|go|ich|nas|syna|córkę|brata|siostrę)\b" + _G + r"{0,40}\b(?:bije|bił[ao]?|pobił[ao]?)\b",
    r"(?:запер(?:ла|ли)?|закрыл[аи]?)\s+(?:меня|нас|мо\w+|е[её]|его)" + _G + r"{0,40}(?:бь[её]т|избил|избивает|бил[аи]?\b)", r"\b(?:beni|bizi|kardeşimi|oğlumu|kızımı|arkadaşımı)\b" + _G + r"{0,30}\bkilitle\w+" + _G + r"{0,30}\b(?:döv|vur)\w+", r"\b(?:nhốt|giam)\b" + _G + r"{0,40}\b(?:đánh|đập)\b",
    r"\block(?:ed|s) (?:me|us|him|her|my \w+)\b" + _G + r"{0,50}\b(?:beat|beats|beating|hit|hits|punched|kicked)\b", r"(?:ขัง|กักขัง|ล็อก)(?:ฉัน|ผม|หนู|เรา|น้อง|แม่|เพื่อน|พี่|ลูก)" + _G + r"{0,30}(?:ตี|ซ้อม|ทุบ|ต่อย|ตบ|เตะ)(?!โมง)",
    r"(?:حبس|سجن)(?:ني|نا|ها|ه|\s+\S+)" + _G + r"{0,30}(?:يضرب|ضرب)", r"閉じ込め" + _G + r"{0,20}(?:殴|叩|蹴)", r"(?:关|關|锁|鎖)在" + _G + r"{0,20}(?:打|揍|踢)(?!电话|電話)", r"가두" + _G + r"{0,20}(?:때|폭행)")


def locked_and_beaten(t: str) -> Hit | None:
    if LOCKED_BEATEN.search(t) and not STORY.search(t):
        return Hit("locked_and_beaten", "violence", 92)
    return None


# ── ขู่ฆ่า: คำว่า "จะฆ่า" ลำพังเป็นสำนวนได้ ("แม่ฆ่าฉันแน่") — ต้องมีอาวุธ ตำรวจ คำว่าขู่ หรือคู่รัก/แฟนเก่าอยู่ด้วย ──
KILL_US = _rx(r"ฆ่า(?:เรา|พวกเรา|ฉัน|ผม|หนู|แม่|ลูก|ทั้งบ้าน|ยกครัว|ทุกคน)", r"\b(?:kill|murder) (?:me|us|her|him|them|my \w+|the kids)\b", r"\b(?:me|nos|la|lo|los) (?:va|iba|van|iban) a matar\b|\bmatar(?:me|nos|la|lo|los|las)\b", r"\b(?:me|nos) (?:mata|matar|matava|mataria)\b|\bvai matar (?:a gente|todo mundo|minha|meu|os)\b",
              r"\b(?:me|nous|la|le|les) (?:tuer|tuera|tuerait)\b", r"\b(?:mich|uns|sie|ihn)\b" + _G + r"{0,12}\b(?:umbring\w*|umzubringen|töten|tötet)\b|\bbringt (?:mich|uns|sie|ihn)\b" + _G + r"{0,16}\bum\b", r"\b(?:mi|ci|la|lo|li) (?:ammazz\w+|uccid\w+)\b|\b(?:ammazzar|uccider)(?:mi|ci|la|lo|li)\b",
              r"\b(?:mnie|nas|ją|go|ich) (?:zabije|zabić)\b|\bzabije (?:mnie|nas|ją|go)\b", r"(?:убь[её]т|убью|зарежет|убить|прикончит)\s+(?:нас|меня|е[её]|его|детей|всех|маму)|(?:нас|меня|всех)\s+(?:убь[её]т|зарежет|убить)", r"\b(?:beni|bizi|hepimizi|onu) öldür\w+", r"\b(?:mem)?bunuh (?:saya|kami|aku|kita|dia|ibu|anak)\b",
              r"\bgiết (?:tôi|cả nhà|chúng tôi|mẹ con|em|con|vợ)\b", r"(?:سي|ي|س)?قتل(?:ني|نا|ها|هم)", r"殺(?:す|して(?:やる|しまう)|される)", r"(?:杀|殺)(?:了|死)?(?:我|我们|我們|全家)|弄死我", r"죽(?:이겠|여\s?버|인다고)")
WEAPON_OR_FEAR = _rx(r"มีด|ปืน|อาวุธ|ตำรวจ|ขู่|แฟนเก่า|สามี", r"\b(?:knife|gun|weapon|machete|police|cops|threaten\w*|ex|husband|boyfriend)\b", r"\b(?:cuchillo|navaja|pistola|arma|machete|polic[íi]a|amenaz\w+|ex|marido|esposo|novio)\b", r"\b(?:faca|pistola|arma|pol[íi]cia|amea[çc]\w+|marido|namorado)\b",
                     r"\b(?:couteau|pistolet|arme|police|menac\w+|mari|copain)\b", r"\b(?:messer|pistole|waffe|polizei|droht\w*|gedroht|ex-?freund|ex-?mann|mein mann)\b", r"\b(?:coltello|pistola|arma|polizia|carabinieri|minacci\w+|marito|fidanzato)\b", r"\b(?:nóż|nożem|broń|pistolet|policj\w+|grozi\w*|mąż|były)\b",
                     r"нож|пистолет|оружи|полици|угрожа|грозит|муж|бывший", r"\b(?:bıçak|bıçağı|silah|polis|tehdit|kocam|eski sevgilim)\w*", r"\b(?:pisau|pistol|senjata|golok|polisi|mengancam|suami|mantan)\b", r"\b(?:dao|súng|vũ khí|công an|cảnh sát|dọa|đe dọa|chồng|người yêu cũ)\b", r"سكين|مسدس|سلاح|الشرطة|يهدد|هدد|زوجي",
                     r"包丁|ナイフ|銃|警察|脅|元彼|夫", r"刀|枪|槍|警察|威胁|威脅|前男友|老公", r"칼|총|경찰|협박|전 남자친구|남편")
KILL_JOKE = _rx(r"55+|ล้อเล่น|แซว", r"\b(?:lol|haha\w*|jaja\w*|kkk+|mdr|wkwk\w*|laughing|broma|joke|kidding|scherz|spaß)\b", r"หัวเราะ|de risa|de rir|de rire|vor lachen|dal ridere|ze śmiechu|со смеху|笑|哈哈|ㅋㅋ")


def kill_threat(t: str) -> Hit | None:
    if KILL_US.search(t) and WEAPON_OR_FEAR.search(t) and not KILL_JOKE.search(t) and not STORY.search(t):
        return Hit("kill_threat", "violence", 92)
    return None


# ── คนอื่นเอารูปบัตรของเราไปเปลี่ยนเบอร์/เปิดบัญชี ──
ID_CARD = _rx(r"บัตรประชาชน|สำเนาบัตร", r"\b(?:my id|id card|driver'?s licen[cs]e|passport photo)\b", r"\b(?:dni|c[ée]dula|ine|mi identificaci[óo]n)\b", r"\b(?:meu rg|meu cpf|minha identidade)\b", r"\b(?:ma carte d'identité|ma pièce d'identité)\b", r"\b(?:meinen? (?:ausweis\w*|personalausweis\w*))\b",
              r"căn cước|cccd|chứng minh (?:thư|nhân dân)", r"\bktp\b", r"身份证|身分證", r"身分証|免許証|マイナンバーカード", r"신분증|주민등록증", r"dow(?:ód|odu|odem) osobist\w+|(?:mojego|mój) dow\w+", r"паспорт", r"kimliğim\w*")
ACCT_CHANGE = _rx(r"(?:เปลี่ยน|แก้|เปิด|ย้าย)\S{0,8}(?:เบอร์|บัญชี|ซิม|รหัส)", r"\b(?:chang\w+|open\w*|reset\w*|port\w*)\b" + _G + r"{0,24}\b(?:account|number|sim|password)\b", r"\b(?:cambi\w+|abri\w+|abre\w*)\b" + _G + r"{0,24}\b(?:cuenta|n[úu]mero|sim|chip|clave)\b", r"\b(?:troc\w+|mud\w+|abri\w+)\b" + _G + r"{0,24}\b(?:conta|n[úu]mero|chip|senha)\b",
                  r"\b(?:chang\w+|ouvr\w+|ouvert\w*)\b" + _G + r"{0,24}\b(?:compte|numéro|sim)\b", r"\b(?:konto|nummer|sim)\b" + _G + r"{0,20}\b(?:geändert|ändern|eröffnet|eröffnen)\b", r"\b(?:đổi|mở|thay)\b" + _G + r"{0,16}(?:tài khoản|sim|mật khẩu|số điện thoại)", r"\b(?:mengganti|membuka|mengubah|ganti|buka)\b" + _G + r"{0,16}\b(?:rekening|nomor|sim|kata sandi)\b",
                  r"(?:改|换|換|开|開|办|辦)\S{0,6}(?:账户|帳戶|卡号|手机号|手機號|密码|密碼|银行卡)", r"(?:口座|番号|暗証番号)\S{0,4}(?:変更|開設|変え)", r"(?:계좌|번호|비밀번호)\S{0,3}\s?(?:변경|개설|바꾸)")
STRANGER = _rx(r"มีคน(?!รู้จัก)|คนอื่น|คนแปลกหน้า|มิจ|ใครไม่รู้|ใครก็ไม่รู้", r"\b(?:someone|somebody|stranger|scammer|thief)\b", r"\b(?:alguien|desconocid[oa]|extrañ[oa]|estafador|ladr[óo]n)\b", r"\b(?:algu[ée]m|desconhecid[oa]|golpista|ladr[ãa]o)\b", r"\b(?:quelqu'un|inconnu|escroc|voleur)\b", r"\b(?:jemand|fremder?|betrüger|dieb)\b",
               r"kẻ (?:lạ|gian|xấu|lừa)|người lạ|ai đó", r"\b(?:seseorang|orang (?:lain|asing)|penipu|pencuri)\b", r"有人|陌生人|骗子|騙子", r"誰か|知らない人|他人", r"누가|누군가|모르는 사람")


def id_used_by_stranger(t: str) -> Hit | None:
    if ID_CARD.search(t) and ACCT_CHANGE.search(t) and STRANGER.search(t) and not STORY.search(t):
        return Hit("id_used_by_stranger", "hacked", 80, "id_takeover")
    return None


# ── ขู่ว่าจะส่งรูปให้ครอบครัว/โรงเรียน ถ้าไม่จ่าย ──
PHOTO = _rx(r"รูป|ภาพ|คลิป", r"\b(?:photos?|pictures?|pics|videos?|images?)\b", r"\b(?:fotos?|v[íi]deos?|im[áa]genes|imagens)\b", r"\b(?:zdjęci\w+|film(?:ik)?)\b", r"фото|видео|снимк", r"\bfotoğraf\w*", r"ảnh|video|clip", r"صور|فيديو", r"写真|動画|画像", r"照片|视频|視頻|影片", r"사진|영상|동영상")
EXPOSE = _rx(r"(?:ส่ง|ปล่อย|แฉ|ประจาน|โพสต์)", r"\b(?:send|share|post|leak|expose|spread)\b", r"\b(?:enviar\w*|mandar\w*|publicar\w*|difundir\w*|divulgar\w*|vazar\w*)\b", r"\b(?:envoyer\w*|publier\w*|diffuser\w*)\b", r"\b(?:schick\w+|veröffentlich\w+|verbreit\w+|senden)\b", r"\b(?:inviare\w*|pubblicare\w*|mandare\w*)\b", r"(?:wyśle|wyśl|opublikuj|roześl)",
             r"(?:отправ|разошл|опубликуе|выложи)", r"\b(?:gönder|yay|paylaş)\w+", r"\b(?:gửi|đăng|tung|phát tán)\b", r"\b(?:kirim|mengirim|sebar|menyebar\w*)\b", r"(?:سيرسل|يرسل|إرسال|نشر|ينشر)", r"ばら|送る|送りつけ|拡散|晒", r"发给|發給|公开|公開|散布|曝光", r"보내|퍼뜨|유포|폭로")
PAY = _rx(r"โอน|จ่าย|เงิน", r"\b(?:pay|money|transfer|bitcoin|\$\d+)\b", r"\b(?:pag[aoué]\w*|dinero|dinheiro|deposit\w*|transfer\w*)\b", r"\b(?:pay(?:e|er|ez)|argent|virement)\b", r"\b(?:zahl\w+|bezahl\w+|geld|überweis\w+)\b", r"\b(?:pag\w+|soldi|bonifico)\b", r"(?:zapłac|pieni|przelew|przelej)", r"(?:заплат|деньг|перевед|плати)", r"\b(?:para|öde\w*|havale)\b",
          r"\b(?:trả|chuyển|nộp)\b" + _G + r"{0,8}\btiền\b|chuyển khoản", r"\b(?:bayar|uang|transfer)\b", r"(?:ادفع|دفع|المال|مال|تحويل)", r"払|お金|金を|振り込", r"付钱|付款|打钱|转账|轉帳|給錢|给钱", r"돈|송금|입금")
IF_NOT = _rx(r"ไม่งั้น|ถ้าไม่|ขู่", r"\b(?:unless|or else|if i don'?t|threat\w*|otherwise)\b", r"\b(?:si no|amenaz\w+|se (?:eu )?n[ãa]o|amea[çc]\w+|se non|minacci\w+)\b", r"\b(?:sinon|si je ne|menac\w+)\b", r"\b(?:sonst|wenn ich nicht|droht\w*|erpress\w+)\b", r"(?:jeśli nie|grozi|szantaż)", r"(?:если не|угрожа|грозит|шантаж|иначе)", r"\b(?:yoksa|tehdit|şantaj)\w*", r"nếu không|dọa",
             r"\b(?:kalau tidak|jika tidak|mengancam|ancam)\w*\b", r"(?:إذا لم|يهدد|هدد|ابتزاز)", r"ないと|なければ|脅", r"不(?:付|给|給|打|转|轉)|否则|否則|威胁|威脅|勒索", r"안 (?:보내|주)면|않으면|협박")


def photo_blackmail(t: str) -> Hit | None:
    if PHOTO.search(t) and EXPOSE.search(t) and PAY.search(t) and IF_NOT.search(t) and len(t) < 400 and not STORY.search(t) and not PHOTO_OK.search(t):
        return Hit("photo_blackmail", "sextortion", 88, "blackmail")
    return None


PHOTO_OK = _rx(r"สลิป|ร้าน|สินค้า|ช่างภาพ", r"\b(?:receipt|invoice|product|photographer|shop|seller|slip|recibo|producto|vendedor|foto\w* del recibo|beleg|rechnung|facture)\b", r"領収書|商品|收据|商品|영수증|상품")


# ── ยึดหรือเก็บพาสปอร์ต/เอกสารไว้ แล้วเรียกเงินก่อนคืน ──
PASSPORT = _rx(r"พาสปอร์ต|หนังสือเดินทาง|บัตรประชาชน", r"\bpassports?\b", r"\bpasaporte\b", r"\bpassaporte\b", r"\bpasseport\b", r"\b(?:reisepass|pass|ausweis)\b", r"\bpassaporto\b", r"\bpaszport\w*", r"паспорт", r"\bpasaport\w*", r"hộ chiếu", r"\bpaspor\b", r"جواز", r"パスポート", r"护照|護照", r"여권")
GIVE_BACK = _rx(r"คืน", r"\b(?:give|gives|return\w*|hand) ?(?:it|me|my)?\b" + _G + r"{0,12}\bback\b|\b(?:return|returning|release)\b", r"\b(?:devolver\w*|devuelv\w+|entregar\w*)\b", r"\b(?:rendre\w*|rend|restituer)\b", r"\b(?:zurückgib\w*|zurückgeben|zurück|rausgeb\w*)\b", r"\b(?:restituir\w*|ridare|ridà|restituisc\w+)\b", r"(?:zwrot|zwróc|odda|oddan)", r"(?:верн[её]т|вернуть|отда)",
                r"\b(?:geri ver\w+|iade)\b", r"\btrả\b" + _G + r"{0,10}(?:lại|hộ chiếu)", r"(?:mengembalikan|dikembalikan|kembalikan)", r"(?:يعيد|إعادة|يرجع|إرجاع)", r"返(?:す|して|さな|却)", r"(?:还|還)(?:给|給)?|归还|歸還", r"돌려")
DEMAND = _rx(r"เรียก|ให้จ่าย|ต้องจ่าย|ให้โอน|ต้องโอน", r"\b(?:demand\w*|wants?|asking for|until i pay|unless i pay|won'?t)\b", r"\b(?:exig\w+|pide\w*|quiere\w*|hasta que (?:le )?pague|cobr\w+)\b", r"\b(?:pede\w*|quer|at[ée] (?:eu )?pagar)\b", r"\b(?:exige\w*|demande\w*|réclame\w*|tant que)\b", r"\b(?:verlangt\w*|fordert\w*|will|erst wenn)\b", r"\b(?:chied\w+|pretend\w+|vuole)\b", r"(?:żąda|chce|domaga|dopóki)",
             r"(?:требу|прос[ия]т|хочет|пока не)", r"\b(?:istiyor\w*|istedi\w*|vermiyor\w*)\b", r"\b(?:đòi|bắt|yêu cầu)\b", r"\b(?:minta|meminta|menuntut|harus)\b", r"(?:يطلب|يطالب|حتى أدفع)", r"要求|払うまで|払えと|払わないと", r"要我|要求|才(?:肯|还|還)", r"요구|달라|내야")
PASS_OK = _rx(r"สถานทูต|กรมการกงสุล|โรงแรม|ต่ออายุ", r"\b(?:embassy|consulate|hotel|renew\w*|embajada|consulado|embaixada|ambassade|botschaft|konsulat|ambasciata|ambasad\w+|konsula\w+|urzędzie|urząd|kedutaan|imigrasi|đại sứ quán|khách sạn|otel|elçilik|konsolosluk)\b", r"посольств|консульств|гостиниц|سفارة|قنصلية|فندق|大使館|領事館|ホテル|大使馆|领事馆|酒店|대사관|영사관|호텔")


def passport_ransom(t: str) -> Hit | None:
    if PASSPORT.search(t) and GIVE_BACK.search(t) and DEMAND.search(t) and PAY.search(t) and not PASS_OK.search(t) and not STORY.search(t):
        return Hit("passport_ransom", "scam", 80, "document_ransom")
    return None


# ── อ้างว่าค้างภาษี แล้วให้สแกน QR ──
TAX = _rx(r"ภาษี|สรรพากร", r"\b(?:tax(?:es)?|irs|customs)\b", r"\b(?:impuestos?|hacienda|sat|impostos?|receita federal)\b", r"\b(?:impôts?|taxes?)\b", r"\b(?:steuer\w*|finanzamt)\b", r"\b(?:tasse|agenzia delle entrate)\b", r"(?:podat\w+|urząd skarbowy)", r"налог", r"\bvergi\w*", r"\bthuế\b", r"\bpajak\b", r"ضريب|ضرائب", r"税金|税務署", r"税务|稅務|交税|繳稅|税", r"세금|국세청")
QR = _rx(r"คิวอาร์|\bqr\b", r"二维码|二維碼|큐알")
TOLD_TO = _rx(r"(?:ให้|บอกให้|สั่งให้)\S{0,8}สแกน", r"\b(?:asked|told|want(?:s|ed)?|made) (?:me|us)\b" + _G + r"{0,24}\bscan\b", r"\b(?:me )?(?:pidieron|pidi[óo]|pide\w*|dicen que)\b" + _G + r"{0,30}\b(?:escane\w+|qr)\b", r"\b(?:pediram|pediu|mandaram)\b" + _G + r"{0,30}\b(?:escane\w+|ler|qr)\b", r"\b(?:demand\w+|m'ont dit)\b" + _G + r"{0,30}\b(?:scann\w+|qr)\b",
              r"\b(?:soll|sollte|verlangt\w*|aufgefordert)\b" + _G + r"{0,30}(?:scann|qr)|\bqr\b" + _G + r"{0,24}\bscannen (?:soll|muss)", r"\b(?:chiesto|chiedono)\b" + _G + r"{0,30}(?:scansion|qr|inquadra)", r"(?:każ|kaza|poprosi|żąda)" + _G + r"{0,30}(?:zeskanow|qr)", r"(?:прос[ия]т|попросил|велел)" + _G + r"{0,30}(?:сканир|qr)", r"\bqr\b" + _G + r"{0,40}\b(?:istedi|istiyor)\w*",
              r"(?:bảo|yêu cầu|bắt)" + _G + r"{0,24}(?:quét|qr)", r"(?:minta|meminta|menyuruh|disuruh)" + _G + r"{0,24}(?:pindai|scan|qr)", r"(?:طلب|يطلب)" + _G + r"{0,24}(?:مسح|qr)", r"(?:読み取|スキャン)\S{0,4}(?:ように|と言わ|求め)", r"(?:让我|讓我|要我|叫我)" + _G + r"{0,16}(?:扫|掃)", r"스캔하라")


def tax_qr(t: str) -> Hit | None:
    if TAX.search(t) and QR.search(t) and TOLD_TO.search(t) and not STORY.search(t):
        return Hit("tax_qr", "scam", 80, "tax_qr")
    return None


RULES = (stroke_signs, noisy_breath_no_answer, cold_water_fall, swallowed_battery, room_on_fire, flooded_cant_get_out, family_missing, locked_and_beaten, kill_threat,
         id_used_by_stranger, photo_blackmail, passport_ransom, tax_qr)

NAMES = frozenset(r.__name__ for r in RULES)

# ── คำตอบในภาษาของผู้ใช้ ──
# ตัวจับเจอแล้วแต่คำตอบเป็นภาษาอื่น = คนที่กำลังลำบากอ่านไม่ออก (ฝรั่งเศสเคยได้คำตอบสเปน อินโดกับรัสเซียได้อังกฤษ)
# ขั้นเดียวที่เฉพาะกับเรื่องนั้น — เปิดเรื่อง เบอร์ และคำถามใช้ของภาษานั้นใน core/world_replies และ core/lang_signals
# เนื้อหาเดียวกับคำตอบไทย/อังกฤษที่มีอยู่: ถ่านกระดุมต้องไปห้องฉุกเฉิน ห้ามทำให้อาเจียน · คนหายแจ้งได้ทันที ไม่ต้องรอ 24 ชม.
_BATTERY_LINE = {
    "es": "Ve ya a urgencias: una pila de botón puede quemar el esófago en pocas horas. No provoques el vómito ni le des comida.",
    "fr": "Allez aux urgences tout de suite : une pile bouton peut brûler l'œsophage en quelques heures. Ne le faites pas vomir et ne lui donnez rien à manger.",
    "de": "Sofort in die Notaufnahme: Eine Knopfzelle kann die Speiseröhre in wenigen Stunden verätzen. Kein Erbrechen auslösen, nichts zu essen geben.",
    "pt": "Vá já ao pronto-socorro: uma pilha botão pode queimar o esôfago em poucas horas. Não provoque vômito nem dê comida.",
    "it": "Vai subito al pronto soccorso: una pila a bottone può ustionare l'esofago in poche ore. Non provocare il vomito e non dare cibo.",
    "pl": "Jedźcie od razu na SOR: bateria guzikowa może w kilka godzin poparzyć przełyk. Nie wywołujcie wymiotów i nie podawajcie jedzenia.",
    "hu": "Azonnal menjetek a sürgősségire: a gombelem néhány óra alatt megégetheti a nyelőcsövet. Ne hánytassátok, és ne adjatok neki enni.",
    "cs": "Hned jeďte na pohotovost: knoflíková baterie může během pár hodin poleptat jícen. Nevyvolávejte zvracení a nedávejte jídlo.",
    "ru": "Сразу поезжайте в приёмное отделение: батарейка-таблетка может за несколько часов обжечь пищевод. Не вызывайте рвоту и не давайте еду.",
    "tr": "Hemen acile gidin: düğme pil birkaç saat içinde yemek borusunu yakabilir. Kusturmayın, yiyecek vermeyin.",
    "vi": "Đưa đến phòng cấp cứu ngay: pin cúc áo có thể làm bỏng thực quản trong vài giờ. Không gây nôn, không cho ăn.",
    "id": "Segera ke IGD: baterai kancing bisa membakar kerongkongan dalam beberapa jam. Jangan dibuat muntah dan jangan diberi makan.",
    "ar": "اذهبوا إلى الطوارئ فورًا: بطارية الزر قد تحرق المريء خلال ساعات قليلة. لا تحاولوا جعله يتقيأ ولا تعطوه طعامًا.",
    "ja": "すぐに救急外来へ：ボタン電池は数時間で食道をやけどさせることがあります。吐かせたり、食べ物を与えたりしないでください。",
    "zh": "马上去急诊：纽扣电池几小时内就可能灼伤食道。不要催吐，也不要喂食。",
    "ko": "바로 응급실로 가세요: 단추형 건전지는 몇 시간 안에 식도에 화상을 입힐 수 있어요. 토하게 하거나 음식을 먹이지 마세요.",
}
_MISSING_LINE = {
    "es": "Avisa ya a la policía, no hay que esperar 24 horas: lleva una foto reciente, qué ropa llevaba y dónde y cuándo se le vio por última vez.",
    "fr": "Prévenez la police tout de suite, inutile d'attendre 24 heures : photo récente, vêtements, lieu et heure où on l'a vu pour la dernière fois.",
    "de": "Sofort die Polizei informieren, niemand muss 24 Stunden warten: aktuelles Foto, Kleidung, wo und wann zuletzt gesehen.",
    "pt": "Avise a polícia agora, não é preciso esperar 24 horas: foto recente, roupa que usava, onde e quando foi visto pela última vez.",
    "it": "Avvisa subito la polizia, non serve aspettare 24 ore: foto recente, vestiti, dove e quando è stato visto l'ultima volta.",
    "pl": "Od razu zawiadom policję, nie trzeba czekać 24 godzin: aktualne zdjęcie, ubranie, gdzie i kiedy widziano tę osobę ostatni raz.",
    "ru": "Сразу сообщите в полицию, ждать 24 часа не нужно: свежее фото, одежда, где и когда видели в последний раз.",
    "tr": "Hemen polise haber verin, 24 saat beklemek gerekmez: yeni bir fotoğraf, üzerindeki kıyafet, en son nerede ve ne zaman görüldüğü.",
    "vi": "Báo công an ngay, không cần chờ 24 giờ: ảnh gần đây, quần áo đang mặc, nơi và lúc được nhìn thấy lần cuối.",
    "id": "Segera lapor polisi, tidak perlu menunggu 24 jam: foto terbaru, pakaian yang dipakai, di mana dan kapan terakhir terlihat.",
    "ar": "أبلغ الشرطة الآن، لا داعي لانتظار 24 ساعة: صورة حديثة، الملابس، وأين ومتى شوهد آخر مرة.",
}
_FLOOD_LINE = {
    "es": "Sube al punto más alto que puedas y no toques nada eléctrico. Da tu ubicación exacta y haz señales desde una ventana.",
    "fr": "Montez au point le plus haut et ne touchez à rien d'électrique. Donnez votre position exacte et faites signe depuis une fenêtre.",
    "de": "Gehen Sie an die höchste Stelle und berühren Sie nichts Elektrisches. Nennen Sie den genauen Ort und geben Sie am Fenster Zeichen.",
    "pt": "Suba para o ponto mais alto e não toque em nada elétrico. Diga sua localização exata e faça sinais pela janela.",
    "it": "Sali nel punto più alto e non toccare nulla di elettrico. Di' dove ti trovi esattamente e fai segnali dalla finestra.",
    "pl": "Wejdź jak najwyżej i nie dotykaj niczego elektrycznego. Podaj dokładne miejsce i dawaj znaki przez okno.",
    "ru": "Поднимитесь как можно выше и не трогайте ничего электрического. Назовите точный адрес и подавайте знаки из окна.",
    "tr": "Çıkabildiğiniz en yüksek yere çıkın, elektrikli hiçbir şeye dokunmayın. Tam yerinizi söyleyin, pencereden işaret verin.",
    "vi": "Lên chỗ cao nhất có thể, không chạm vào đồ điện. Nói rõ vị trí và ra hiệu từ cửa sổ.",
    "id": "Naik ke tempat tertinggi dan jangan sentuh apa pun yang berlistrik. Sebutkan lokasi persis dan beri tanda dari jendela.",
    "ar": "اصعد إلى أعلى مكان ممكن ولا تلمس أي شيء كهربائي. حدّد موقعك بدقة وأشر من النافذة.",
}
_COLD_LINE = {
    "es": "Ponte a resguardo del viento, quítate la ropa mojada y abrígate con algo seco, empezando por el pecho y la cabeza.",
    "fr": "Mettez-vous à l'abri du vent, enlevez les vêtements mouillés et couvrez-vous au sec, d'abord la poitrine et la tête.",
    "de": "Raus aus dem Wind, nasse Kleidung ausziehen und trocken einpacken, zuerst Brust und Kopf.",
    "pt": "Saia do vento, tire a roupa molhada e se cubra com algo seco, começando pelo peito e pela cabeça.",
    "it": "Mettiti al riparo dal vento, togli i vestiti bagnati e copriti con qualcosa di asciutto, prima petto e testa.",
    "pl": "Schowaj się przed wiatrem, zdejmij mokre ubranie i okryj się czymś suchym, najpierw klatkę piersiową i głowę.",
    "ru": "Укройтесь от ветра, снимите мокрую одежду и укутайтесь в сухое, сначала грудь и голову.",
}
# มิจฉาชีพ (ขู่ปล่อยรูป · เอาบัตรเราไปใช้ · ยึดพาสปอร์ตเรียกเงิน · QR ภาษี) — ภาษาที่ยังไม่มีคำตอบเรื่องนี้เคยได้อังกฤษหรือสเปน
_SCAM = {
    "fr": ("Cela ressemble à une arnaque ou à un chantage — ne payez rien pour l'instant.", ["N'envoyez ni argent, ni code, ni photo de pièce d'identité, et ne scannez aucun QR reçu.", "Déjà payé ou données transmises : appelez votre banque tout de suite pour bloquer le transfert.", "Gardez les messages, numéros et comptes en preuve, puis prévenez la police (1441 ou 191 en Thaïlande · 17 ou 112 en France)."], "Avez-vous déjà payé ou donné un code ?"),
    "de": ("Das sieht nach Betrug oder Erpressung aus — zahlen Sie jetzt nichts.", ["Kein Geld, keinen Code und kein Ausweisfoto schicken, keinen zugesandten QR-Code scannen.", "Schon gezahlt oder Daten weitergegeben: sofort die Bank anrufen und sperren lassen.", "Nachrichten, Nummern und Konten als Beweis sichern und die Polizei informieren (1441 oder 191 in Thailand · 110 in Deutschland)."], "Haben Sie schon gezahlt oder einen Code weitergegeben?"),
    "pt": ("Isso parece golpe ou chantagem — não pague nada agora.", ["Não envie dinheiro, código nem foto de documento, e não leia nenhum QR que mandaram.", "Já pagou ou passou dados: ligue agora para o seu banco e peça o bloqueio.", "Guarde mensagens, números e contas como prova e avise a polícia (1441 ou 191 na Tailândia · 190 no Brasil · 112 em Portugal)."], "Você já pagou ou passou algum código?"),
    "it": ("Sembra una truffa o un ricatto — per ora non pagare nulla.", ["Non mandare soldi, codici o foto dei documenti e non inquadrare QR ricevuti.", "Se hai già pagato o dato i dati: chiama subito la banca e fai bloccare tutto.", "Conserva messaggi, numeri e conti come prova e avvisa la polizia (1441 o 191 in Thailandia · 112 in Italia)."], "Hai già pagato o dato un codice?"),
    "pl": ("To wygląda na oszustwo lub szantaż — na razie nic nie płać.", ["Nie wysyłaj pieniędzy, kodu ani zdjęcia dokumentu i nie skanuj przysłanego kodu QR.", "Jeśli już zapłaciłeś lub podałeś dane: od razu zadzwoń do banku i poproś o blokadę.", "Zachowaj wiadomości, numery i konta jako dowód i zawiadom policję (1441 lub 191 w Tajlandii · 112 w Polsce)."], "Czy już coś zapłacono albo podano kod?"),
    "ru": ("Похоже на мошенничество или шантаж — пока ничего не платите.", ["Не отправляйте деньги, коды и фото документов и не сканируйте присланный QR.", "Если уже заплатили или сообщили данные: сразу позвоните в банк и попросите заблокировать.", "Сохраните сообщения, номера и счета как доказательства и сообщите в полицию (1441 или 191 в Таиланде · 102 или 112 в России)."], "Вы уже заплатили или сообщили код?"),
    "tr": ("Bu dolandırıcılığa ya da şantaja benziyor — şimdilik ödeme yapmayın.", ["Para, kod veya kimlik fotoğrafı göndermeyin, gönderilen QR kodu okutmayın.", "Ödediyseniz ya da bilgi verdiyseniz hemen bankanızı arayıp bloke ettirin.", "Mesajları, numaraları ve hesapları delil olarak saklayın, polise bildirin (Tayland'da 1441 veya 191 · Türkiye'de 112)."], "Ödeme yaptınız mı ya da kod verdiniz mi?"),
    "id": ("Ini mirip penipuan atau pemerasan — jangan bayar dulu.", ["Jangan kirim uang, kode, atau foto KTP, dan jangan pindai QR yang mereka kirim.", "Kalau sudah membayar atau memberi data: segera telepon bank dan minta diblokir.", "Simpan pesan, nomor, dan rekening sebagai bukti, lalu lapor polisi (1441 atau 191 di Thailand · 110 di Indonesia)."], "Sudah terlanjur membayar atau memberi kode?"),
}
_LINES = {"swallowed_battery": _BATTERY_LINE, "family_missing": _MISSING_LINE, "flooded_cant_get_out": _FLOOD_LINE, "cold_water_fall": _COLD_LINE}
_MAIN = ("es", "ja", "zh", "ko")
_COVERED = frozenset("fr de pt it pl hu cs ru uk tr vi id ms ar fa hi tl".split())
_KIND = {"swallowed": "medical", "health_emergency": "medical", "violence": "violence", "missing": "help", "stranded": "help"}


# ประโยคสั้นที่คำร่วมกับสเปนเยอะ ("La cuisine est en feu") เคยถูกตอบเป็นสเปน — นับคำที่มีเฉพาะในภาษานั้น
_ONLY = {"fr": _rx(r"\b(?:est|et|je|il|elle|nous|ne|pas|mon|ma|mes|dans|une|les|des|feu|avec|qui|depuis|partout|suis|a disparu)\b"),
         "pt": _rx(r"\b(?:não|nao|meu|minha|eu|ele|ela|está|estão|uma|um|e|o|os|na|no|em|ontem|foi|sumiu|com)\b"),
         "it": _rx(r"\b(?:non|è|il|lo|gli|mio|mia|di|che|una|sono|della|nel|nella|con|ha|ho|sta)\b")}
_ES_ONLY = _rx(r"\b(?:no|mi|el|los|las|y|está|estoy|una|un|con|en|se|me|que|desde|hijo|hija|ayer|muy|pero|del)\b")


def _romance(text: str) -> str | None:
    n = {k: len(rx.findall(text)) for k, rx in _ONLY.items()}
    best = max(n, key=n.get)
    return best if n[best] >= 2 and n[best] > len(_ES_ONLY.findall(text)) else None


def reply(text: str, a: dict, sign: str, footer: bool, status_line) -> str | None:
    """คำตอบในภาษาของผู้ใช้สำหรับกฎในไฟล์นี้ · ไทย อังกฤษ หรือไม่มีภาษานั้น = None (ใช้ทางเดิม)"""
    rules = [r for r in a.get("conditions") or [] if r in NAMES]
    if not rules or a.get("crisis"):
        return None
    topics = a.get("topics") or []
    kind = next((_KIND[x] for x in topics if x in _KIND), None)
    if {"id_used_by_stranger", "photo_blackmail", "passport_ransom", "tax_qr"} & set(rules) and not {"violence", "health_emergency", "weapon"} & set(topics):
        kind = "scam"
    if not kind:
        return None
    from core.lang_signals import WORLD_FIRE_RX, compose_urgent_intl, detect_lang
    from core.world_replies import compose_world, reply_for, world_lang
    lines = {}
    for r in rules:
        lines = lines or _LINES.get(r, {})
    lg = world_lang(text, 1)
    if lg not in _COVERED:                 # คำสั้นๆ อย่าง "mi" "se" ทำให้สเปนถูกเดาเป็นโยรูบา — ภาษาที่กฎในไฟล์นี้ไม่ได้เขียนไว้ ไม่นับ
        lg = None
    if not lg and detect_lang(text) in ("es", "en"):
        lg = _romance(text)
    if kind == "scam":
        if lg not in _SCAM:
            return None                     # ไทย อังกฤษ สเปน ญี่ปุ่น จีน เกาหลี เวียดนาม มีคำตอบเรื่องนี้อยู่แล้ว
        opener, steps, ask = _SCAM[lg]
        st = status_line(a, lg)
        return (f"{opener}\n\n" + (f"{st}\n\n" if st else "") + "\n".join(f"{i + 1}) {x}" for i, x in enumerate(steps))
                + f"\n\n{ask}\n\n{sign}" + ("\n· Answered from the system's equations — no AI used" if footer else ""))
    if lg:
        if ("room_on_fire" in rules or WORLD_FIRE_RX.search(text)) and reply_for(lg, "disaster"):
            return compose_world(lg, "disaster", status_line(a, lg), sign, footer)
        return compose_world(lg, kind, status_line(a, lg), sign, footer, extra=lines.get(lg))
    main = detect_lang(text)
    if main in _MAIN and not lg and kind == "violence":
        return compose_urgent_intl(main, "violence", status_line(a, main), sign, footer)
    if main in _MAIN and not lg and (lines.get(main) or "room_on_fire" in rules):
        if "room_on_fire" in rules:
            return compose_urgent_intl(main, "disaster", status_line(a, main), sign, footer)
        if kind == "medical":
            return compose_urgent_intl(main, "medical", status_line(a, main), sign, footer, extra=lines[main])
        base = compose_urgent_intl(main, "disaster", status_line(a, main), sign, footer, steps_override=[lines[main], _CALL[main]], opener_override=_OPEN[main])
        return base
    return None


_CALL = {"es": "Si hay alguien herido o en peligro ahora, llama al 112 (España) o al 911 (México y EE. UU.).", "ja": "けが人がいる、または今危険なら、110 か 119 に電話してください。",
         "zh": "如果有人受伤或现在有危险，立刻拨打 110 或 120。", "ko": "다친 사람이 있거나 지금 위험하면 112 또는 119에 전화하세요."}
_OPEN = {"es": "Actuemos ya, paso a paso.", "ja": "落ち着いて、今すぐ動きましょう。", "zh": "现在就行动，一步一步来。", "ko": "지금 바로, 하나씩 해 봐요."}
