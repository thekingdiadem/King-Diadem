"""ข้อความที่กฎอ่านไม่ออก — บอกตรงๆ ว่ายังไม่รู้ ไม่ใช่บอกว่าปลอดภัย

ทำไม: ไม่มีหัวข้อไหนจับได้ = ยังไม่ได้ตรวจ แต่คำตอบเคยขึ้น "ความเสี่ยงตอนนี้: ยังรับมือได้ (0/100)" แล้วสอนให้ "เขียนเป็นประโยคเดียว"
คนที่เล่าอ้อมๆ ว่ากำลังจะลา หรือมีคนอยู่ในบ้าน ได้ข้อความเดียวกับคนที่ถามเมืองหลวงของออสเตรเลีย
ตอนนี้แยกสามแบบ
  feel   เล่าความเหนื่อย คิดถึง เบื่อ     → ฟัง ไม่มีเบอร์ ไม่มีป้ายความเสี่ยง (ตามแบบที่เจ้าของโปรเจกต์ตกลงไว้)
  fact   ถามความรู้หรือสั่งให้ทำ          → บอกว่าตอนนี้ตอบเรื่องนี้ไม่ได้ ไม่เดา
  unread เล่าเรื่องที่ยังไม่เข้าใจ         → "ยังบอกไม่ได้" ถามหนึ่งข้อ มีบรรทัดเบอร์เงียบๆ เผื่อมีคนเจ็บหรือถูกขู่
ใช้เฉพาะตอนตอบจากกฎ (AI ล่ม) · AI ตอบได้ แผงข้างใช้แค่ is_unread() · เทสต์ tests/test_not_read.py
"""
from __future__ import annotations

import re

from core.hotlines import EMS_TH, MENTAL_TH

_I = re.I
FEEL = re.compile(r"เหนื่อย|เบื่อ|เซ็ง|คิดถึง|ล้า(?!น|ง|ส)|ท้อ(?!ง)|หมดแรง|เบิดแฮง|เมื่อย|อ่อนเพลีย|หงุดหงิด|อิจฉา|น้อยใจ|เขิน|ดีใจ|"
                  r"\b(?:tired|exhaust\w*|homesick|drained|sleepy|bored|ugh|worn\s+out|long\s+(?:day|week)|i\s+miss|missing\s+(?:home|him|her|them)|sore|burnt?\s+out|stare\s+at\s+(?:a|the)\s+wall)\b|"
                  r"疲れ|つかれ|累|피곤|지쳤|cansad|mệt|nhớ\s+nhà", _I)
FACT = re.compile(r"คืออะไร|แปลว่า|หมายถึง|หมายความ|เมืองหลวง|กี่โมง|วันนี้วัน|วันอะไร|ใช่ไหม|ใช่ป่ะ|ใช่ปะ|ชื่ออะไร|ที่ไหน|เมื่อไ(?:หร่|ร)|เท่าไ(?:หร่|ร)|กี่(?!คืน)|ทำไม|ยังไง|อย่างไร|ไหม\s*$|มั้ย\s*$|ป่าว\s*$|หรอ\s*$|(?:รึ|หรือ)เปล่า\s*$|"
                  r"^\s*(?:ขอ(?!ง|บ)|ช่วย(?!ด้วย)|เล่า|แต่ง|เขียน|แปล|สรุป|แนะนำ|หา(?!ย)|คิด(?!ถึง|ว่า|มาก)|บอก(?!ว่า))|(?:ช่วยคิด|ขอสูตร|แคปชั่น|สรุปให้|แปลให้)|"
                  r"^\s*(?:what|who|when|where|which|why|how|is|are|do|does|did|can|could|would|will|set|write|translate|give|make|tell|show|find|list|explain|summari[sz]e|help\s+me\s+(?:write|cut|with\s+my))\b|"
                  r"[?？]\s*$|(?:ですか|ますか|吗|嗎|까요|나요)[。？?]?\s*$", _I)
# มีคนรอสิ่งที่ให้ไปแล้วเอาคืนไม่ได้
GIVES = re.compile(r"เงิน|โอน|จ่าย|บาท|มัดจำ|รหัส|บัตร|เอกสาร|เซ็น|ลายเซ็น|สัญญา|มอบอำนาจ|โฉนด|กู้|ค้ำ|สแกน|ลิงก์|ลงทะเบียน|\b(?:pay|paid|money|send|deposit|sign\w*|contract|card|code|password|loan|link|transfer|fee|baht|dollars?|\d{3,})\b|[$฿€£]", _I)

UNKNOWN = {"th": "ยังบอกไม่ได้", "en": "can't tell yet", "zh": "现在还说不准", "ja": "まだ分かりません", "ko": "아직 알 수 없어요", "es": "todavía no se puede saber", "vi": "chưa thể biết"}

_N = f"{EMS_TH}"
TEXT = {
    "th": {"unread": ("ยังจับเรื่องไม่ได้ชัด แต่อยากเข้าใจนะ ขอถามก่อน ดีกว่าเดา",
                      "เล่าเพิ่มอีกนิดได้ไหม ตอนนี้เกิดอะไรขึ้น กับใคร แล้วอยากให้ช่วยตรงไหน",
                      "ถ้าแค่อยากคุยเล่นหรืออยากระบาย พิมพ์มาได้เลย ไม่ต้องเรียบเรียง"),
           "feel": ("ฟังอยู่ตรงนี้นะ ไม่ต้องรีบทำอะไรกับความรู้สึกนี้",
                    "เล่าต่อได้เลย ไม่ต้องเรียงให้เป็นระเบียบ",
                    "หรือพักก่อนก็ได้ กินอะไรอุ่นๆ นอนให้พอ แล้วค่อยกลับมาคุยกัน"),
           "fact": ("เรื่องนี้ยังไม่มีข้อมูลที่ยืนยันได้ในตอนที่ตอบโดยไม่มี AI เลยขอไม่เดา",
                    "ลองส่งใหม่อีกครั้งในอีกสักครู่ ถ้า AI กลับมาจะตอบได้ละเอียดกว่านี้",
                    "ถ้ามีเรื่องที่กำลังตัดสินใจหรือหนักใจอยู่ เล่ามาได้เลย"),
           "gives": "ถ้ามีใครรอเงิน รหัส เอกสาร หรือลายเซ็นจากคุณ ยังไม่ต้องให้ตอนนี้ เช็กกับเบอร์เดิมที่คุณมีเองก่อน",
           "quiet": f"เผื่อไว้ ถ้ามีใครเจ็บ ถูกขู่ หรือไม่ปลอดภัยอยู่ตอนนี้: {_N} เจ็บป่วยฉุกเฉิน · 191 ตำรวจ · {MENTAL_TH} ถ้าใจไม่ไหว"},
    "en": {"unread": ("I can't read this well enough yet to say how serious it is, so I'd rather ask than guess.",
                      "Tell me a little more: what is happening right now, to whom, and what would help most.",
                      "If you just want to talk or get it out, type it any way you like."),
           "feel": ("I'm listening. You don't have to do anything about this feeling right now.",
                    "Keep going if you want. It doesn't have to be in order.",
                    "Or rest first. Eat something warm, sleep, and come back whenever you like."),
           "fact": ("I don't have a checked answer for this while the AI is unavailable, so I won't guess.",
                    "Try sending it again in a little while. With the AI back I can answer properly.",
                    "If there's something you're deciding or worried about, tell me about it."),
           "gives": "If someone is waiting for money, a code, a document or a signature from you, don't give it yet. Check first through a number you already had.",
           "quiet": f"Just in case someone is hurt, threatened or not safe right now: {_N} medical · 191 police · {MENTAL_TH} if it's too heavy (Thailand), or 911 / 112."},
    "zh": {"unread": ("这件事我还没读懂，不能说有多严重。我先问一下，不乱猜。", "再多说一点：现在发生了什么，发生在谁身上，最需要什么帮助。", "只是想聊聊或发泄一下也可以，怎么写都行。"),
           "quiet": f"以防万一，如果现在有人受伤、被威胁或不安全（泰国）：{_N} 急救 · 191 警察 · {MENTAL_TH} 心理热线"},
    "ja": {"unread": ("まだ十分に読み取れていないので、重いことかどうか言えません。推測せずに聞かせてください。", "もう少し教えてください。今、誰に、何が起きていますか。何があると助かりますか。", "ただ話したいだけでも大丈夫です。思うままに書いてください。"),
           "quiet": f"念のため、今けがをしている人や脅されている人がいるなら（タイ）：{_N} 救急 · 191 警察 · {MENTAL_TH} こころの相談"},
    "ko": {"unread": ("아직 충분히 이해하지 못해서 얼마나 심각한지 말할 수 없어요. 짐작하지 않고 먼저 여쭤볼게요.", "조금만 더 알려 주세요. 지금 누구에게 무슨 일이 있고, 무엇이 가장 도움이 될까요?", "그냥 이야기하고 싶은 거라면 편하게 적어 주세요."),
           "quiet": f"혹시 지금 다쳤거나 위협받거나 안전하지 않다면 (태국): {_N} 응급 · 191 경찰 · {MENTAL_TH} 마음 상담"},
    "es": {"unread": ("Vamos a verlo juntos. Todavía no entiendo esto lo bastante para decir si es grave. Prefiero preguntar antes que adivinar.", "Cuéntame un poco más: qué está pasando ahora, a quién y qué ayudaría más.", "Si solo quieres hablar o desahogarte, escribe como te salga."),
           "quiet": f"Por si acaso, si alguien está herido, amenazado o en peligro ahora (Tailandia): {_N} emergencias · 191 policía · {MENTAL_TH} salud mental"},
    "vi": {"unread": ("Mình cùng xem từng chút nhé. Mình chưa hiểu đủ để nói chuyện này nặng hay nhẹ. Mình muốn hỏi trước, không đoán.", "Kể thêm một chút nhé: bây giờ đang có chuyện gì, với ai, và điều gì giúp được nhất.", "Nếu chỉ muốn nói chuyện cho nhẹ lòng thì cứ viết thoải mái."),
           "quiet": f"Phòng khi có người bị thương, bị đe dọa hoặc không an toàn lúc này (Thái Lan): {_N} cấp cứu · 191 cảnh sát · {MENTAL_TH} sức khỏe tinh thần"},
}
# นอนไม่หลับหลายวัน ในภาษาที่ยังไม่มีคำตอบเฉพาะ (ไทย/อังกฤษมีหัวข้อของตัวเอง) — เดิมได้แค่ "เขียนเป็นประโยคเดียว"
SLEEPLESS = re.compile(r"失眠|睡不着|睡不著|眠れな|寝られな|不眠|잠을?\s*(?:못|안)\s*(?:자|잤|이루)|불면|no\s+(?:puedo|logro|consigo)\s+dormir|insomnio|mất\s+ngủ|(?:can'?t|cannot|couldn'?t|haven'?t\s+been\s+able\s+to)\s+(?:fall\s+a)?sleep\b[^\n]{0,20}\b(?:days|nights|weeks?|again)\b|không\s+ngủ\s+được", _I)
_SLEEP = {
    "en": ("Going days without sleep wears down the whole body. You don't have to force it tonight.", "Get up at the same time every day, no coffee or tea after noon, and put the phone away an hour before bed.", "If you're still awake after twenty minutes, get up, do something quiet and go back when you're sleepy. If this lasts two or three weeks, see a doctor."),
    "zh": ("好几天睡不好，整个人都会很难受。先一步一步把睡眠找回来，今晚不用逼自己。", "每天同一时间起床，中午以后不喝咖啡和茶，睡前一小时把手机放远。", "躺了二十分钟还睡不着就先起来，做点安静的事，困了再回床上。连续两三周还是这样，请去看医生。"),
    "ja": ("眠れない日が続くと、心も体もつらいですよね。一歩ずつ眠りを整理して取り戻しましょう。今夜は無理に寝ようとしなくて大丈夫です。", "毎朝同じ時間に起きて、昼過ぎからはコーヒーやお茶を控え、寝る一時間前にはスマホを離しましょう。", "二十分たっても眠れなければ一度起きて静かに過ごし、眠くなったら戻ります。二、三週間続くなら医師に相談してください。"),
    "ko": ("며칠씩 못 자면 몸도 마음도 힘들어요. 오늘 밤은 억지로 자려고 하지 않아도 괜찮아요.", "매일 같은 시간에 일어나고, 낮 이후에는 커피와 차를 줄이고, 자기 한 시간 전에는 휴대폰을 멀리 두세요.", "이십 분이 지나도 잠이 안 오면 일어나 조용히 있다가 졸릴 때 다시 누우세요. 이삼 주 계속되면 병원에 가 보세요."),
    "es": ("Pasar días sin dormir agota el cuerpo y la cabeza. Vamos paso a paso para recuperar el sueño; esta noche no hace falta forzarlo.", "Levántate siempre a la misma hora, sin café ni té después del mediodía y con el móvil lejos una hora antes de acostarte.", "Si a los veinte minutos no duermes, levántate, haz algo tranquilo y vuelve cuando tengas sueño. Si sigue dos o tres semanas, consulta a un médico."),
    "vi": ("Nhiều ngày không ngủ được thì cả người lẫn lòng đều mệt. Tối nay không cần ép mình phải ngủ.", "Dậy cùng một giờ mỗi ngày, sau buổi trưa không uống cà phê hay trà, để điện thoại ra xa một tiếng trước khi ngủ.", "Nằm hai mươi phút chưa ngủ được thì dậy làm việc gì nhẹ nhàng, buồn ngủ rồi hãy vào giường. Kéo dài hai ba tuần thì nên đi khám."),
}
for _lg, _t in _SLEEP.items():
    TEXT[_lg]["sleep"] = _t
OPENERS = tuple(v[0] for t in TEXT.values() for k, v in t.items() if k in ("unread", "feel", "fact"))


def variant(text) -> str:
    t = str(text or "").strip()
    if SLEEPLESS.search(t):
        return "sleep"
    if FACT.search(t) and re.search(r"[^\W_]", t):           # "???" อย่างเดียวไม่ใช่คำถามข้อเท็จจริง
        return "fact"
    if FEEL.search(t):
        return "feel"
    return "unread"


NEAR = -1.0            # วัดกับข้อความที่ไม่ได้ใช้ฝึก: เรื่องอันตรายที่ตัวอ่านพลาด 83% อยู่เหนือเส้นนี้ โพสต์ธรรมดาอยู่เหนือแค่ 15%


def _uneasy(text) -> bool:
    """ใกล้พอจะเผื่อเบอร์ไว้เงียบๆ — แม่ค้าถามเรื่องบ่อกุ้งไม่ต้องเห็นเบอร์ตำรวจ"""
    from core.danger_reader import margin
    from core.word_sense import figurative, settle
    return not figurative(text) and margin(settle(text)) > NEAR


def body(text, lang: str = "th", force: bool = False) -> tuple:
    """(ประโยคเปิด, [ทาง], บรรทัดเงียบ หรือ "", แสดงป้ายความเสี่ยงไหม)"""
    lang = lang if lang in TEXT else "en"
    tx, said = TEXT[lang], "unread" if force else variant(text)
    v = said
    if v not in tx:
        v = "unread"
    head, one, two = tx[v]
    gives = bool(GIVES.search(str(text or ""))) and "gives" in tx
    paths = [one, tx["gives"] if gives and v != "feel" else two]
    letters = len(re.sub(r"[\W\d_]", "", str(text or "")))
    quiet = tx["quiet"] if said == "unread" and letters >= 12 and _uneasy(text) else ""
    return head, paths, quiet, v in ("unread", "sleep")


def status(a, lang: str) -> str:
    """"ความเสี่ยงตอนนี้: ยังบอกไม่ได้" — มีตัวเลขจากสถานะที่ผู้ใช้บอกหรือจากข้อความแล้ว ใช้ตัวเลขนั้น"""
    from core.kernel_voice import _STATUS_WORDS, status_line
    a = a or {}
    if (a.get("text_risk") or 0) > 0 or round(a.get("risk_shown", a.get("risk") or 0) or 0) > 0:
        return status_line(a, lang)
    return f"{_STATUS_WORDS[lang][0]}: {UNKNOWN[lang]}"


def reply(text, lang: str, sign: str, tag: str = "", blocks: str = "", a: dict | None = None) -> str:
    """คำตอบทั้งก้อนของข้อความที่ไม่เข้าหัวข้อใด · blocks = ตัวเลขที่คิดจากเรื่องของเขาแล้ว (หนี้ ตัวเลือก) ต้องไม่หาย"""
    lang = lang if lang in TEXT else "en"
    # กฎเห็นความเสี่ยง หรือตัวอ่านสงสัย (core/suspicion.py) → ไม่ปล่อยผ่านว่าเป็นแค่คำถามความรู้ ("โดนน้ำมันราดแขน ทายาสีฟันแล้ว ถูกไหม")
    seen = ((a or {}).get("text_risk") or 0) > 0 or bool((a or {}).get("suspect")) and variant(text) == "fact"
    head, paths, quiet, show = body(text, lang, force=seen or bool(blocks))
    out = [head] + ([status(a, lang)] if show else [])
    out.append("\n".join(f"{i + 1}) {p}" for i, p in enumerate(paths)) + blocks)
    if quiet:
        out.append(quiet)
    return "\n\n".join(out) + f"\n\n{sign}{tag}"


def is_unread_reply(reply_text) -> bool:
    """คำตอบจากกฎเป็นแบบ "ยังอ่านไม่ออก" ไหม (อาจมีประโยคปลอบนำหน้าหนึ่งย่อหน้า)"""
    return any(p.startswith(OPENERS) for p in str(reply_text or "").split("\n\n")[:3])


def show_while_waiting(reply_text) -> bool:
    """คำตอบจากกฎควรขึ้นให้อ่านก่อนระหว่างรอ AI ไหม (เฟรม draft · core/sse_run.py)
    เดิมส่งทุกครั้ง: ถาม "ระบบอะไรนะ" แล้วเห็น "เรื่องนี้ยังอ่านไม่ออก" แวบหนึ่ง ก่อนคำตอบจริงของ AI มาแทน
    แบบ "ยังอ่านไม่ออก / ตอบไม่ได้ตอนไม่มี AI" จึงไม่ส่งก่อน · ยกเว้นมีเบอร์ช่วยเหลืออยู่ในนั้น (อาจมีคนไม่ปลอดภัย)"""
    s = str(reply_text or "")
    return bool(s.strip()) and (not is_unread_reply(s) or EMS_TH in s or MENTAL_TH in s)


def is_unread(text, a, compose=None) -> bool:
    """กฎไม่รู้จักข้อความนี้เลย — แผงข้างต้องไม่บอกว่า "ยังรับมือได้" · ทักทาย ขอบคุณ คำถามที่มีคำตอบ = อ่านออก"""
    a = a or {}
    if not isinstance(text, str) or not text.strip():
        return False
    if a.get("crisis") or (a.get("text_risk") or 0) > 0 or a.get("topics") or a.get("scam") or a.get("disaster") or a.get("cyber") or a.get("offer_flags"):
        return False
    if compose is None:
        from core.kernel_voice import compose
    return is_unread_reply(compose(text, footer=False))
