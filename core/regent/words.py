"""ประโยคที่คนอ่าน — สั้น บอกว่าเกิดอะไร และต้องทำอะไรต่อ"""
from __future__ import annotations

from core.regent.model import EFFECTS, Decision

TH = {
    "covered":          "ทำได้ อยู่ในใบอนุญาต",
    "approved_once":    "ทำได้ครั้งนี้ครั้งเดียว ตามที่คุณอนุมัติ",
    "no_permit":        "ยังไม่มีใบอนุญาตให้ใช้ {tool} ต้องให้คุณอนุญาตก่อน",
    "outside_target":   "{target} ไม่อยู่ในรายชื่อที่คุณให้ไว้ จะให้ทำไหม",
    "outsider_pointed": "ชื่อ {target} มาจากข้อความของคนนอก คุณไม่ได้เป็นคนบอก เช็กก่อนว่าใช่ไหม",
    "over_each":        "{amount} บาท เกินวงเงินต่อครั้งที่ตั้งไว้ {limit} บาท",
    "over_total":       "{amount} บาท เกินวงเงินที่เหลือ {left} บาท",
    "no_uses":          "ใช้ครบจำนวนครั้งแล้ว ต้องต่อใบใหม่",
    "no_limit":         "ใบนี้จ่ายเงินได้แต่ไม่มีเพดาน ตั้งวงเงินก่อน",
    "too_wide":         "เรื่องนี้เอาคืนไม่ได้ และใบยังไม่ได้บอกว่าทำกับอะไร ขอคุณยืนยันครั้งนี้",
    "look_first":       "ใบนี้บอกว่าคุณต้องดูก่อนทุกครั้ง",
    "bad_approval":     "คำอนุมัตินี้ใช้ไม่ได้ อาจหมดเวลา ใช้ไปแล้ว หรือรายละเอียดเปลี่ยนไปจากที่คุณเห็น",
    "unknown_tool":     "ไม่รู้จักเครื่องมือ {tool} จึงไม่ให้ใช้",
    "strange_param":    "มีช่องที่ไม่เคยประกาศไว้: {param} จึงไม่ให้ผ่าน",
    "no_target":        "ยังไม่รู้ว่าจะทำกับใครหรือกับอะไร ({param})",
    "bad_amount":       "จำนวนเงินอ่านไม่ออกหรือไม่ถูกต้อง: {amount}",
    "not_theirs":       "ข้อความนี้มีข้อมูลส่วนตัวของ {whose} ส่งให้คนอื่นไม่ได้",
    "maybe_theirs":     "ข้อความนี้มีบางส่วนตรงกับข้อมูลส่วนตัวของ {whose} ช่วยดูก่อนส่ง",
    "no_basis":         "เรื่องนี้เอาคืนไม่ได้ และ AI ยังไม่ได้บอกว่ารู้จากไหน",
    "not_read":         "AI บอกว่ารู้จริงว่า “{claim}” แต่หาคำนี้ในสิ่งที่อ่านมาไม่เจอ หรือตัดมาไม่ครบ",
    "still_unknown":    "เรื่องนี้เอาคืนไม่ได้ และยังมีสิ่งที่ไม่รู้: {claim}",
    "rests_on_guess":   "เรื่องนี้เอาคืนไม่ได้ และยังเป็นการเดา: {claim}",
    "number_unsourced": "จำนวน {amount} ไม่มีอยู่ในคำที่ยกมา เช็กก่อนว่ามาจากไหน",
    "failed_twice":     "{tool} ล้มสองครั้งติดกันแล้ว หยุดไว้ให้คุณดูก่อน",
    "tool_failed":      "{tool} ทำไม่สำเร็จ และอาจเกิดผลไปบางส่วน เช็กก่อนลองใหม่",
}
EN = {
    "covered":          "Allowed. A permit covers it.",
    "approved_once":    "Allowed this once, as you approved.",
    "no_permit":        "No permit covers {tool} yet. You need to allow it first.",
    "outside_target":   "{target} is not on the list you gave. Should it go ahead?",
    "outsider_pointed": "The name {target} came from an outsider's message, not from you. Please check it first.",
    "over_each":        "{amount} is over the limit for one time, {limit}.",
    "over_total":       "{amount} is more than the {left} left on this permit.",
    "no_uses":          "This permit has been used up. It needs a new one.",
    "no_limit":         "This permit can spend, but it has no limit. Set one first.",
    "too_wide":         "This can't be undone, and the permit doesn't say on what. Please confirm this one.",
    "look_first":       "This permit says you look first, every time.",
    "bad_approval":     "That approval can't be used. It ran out, was used already, or the details have changed.",
    "unknown_tool":     "{tool} is not a known tool, so it can't be used.",
    "strange_param":    "It carries a field nobody declared: {param}. Blocked.",
    "no_target":        "It doesn't say who or what this is for ({param}).",
    "bad_amount":       "The amount can't be read or isn't valid: {amount}.",
    "not_theirs":       "This holds private details of {whose}. They can't go to someone else.",
    "maybe_theirs":     "Part of this matches private details of {whose}. Please look before it goes.",
    "no_basis":         "This can't be undone, and the AI hasn't said how it knows.",
    "not_read":         "The AI says it knows “{claim}”, but those words aren't in what it read, or were cut short.",
    "still_unknown":    "This can't be undone, and something is still unknown: {claim}",
    "rests_on_guess":   "This can't be undone, and it still rests on a guess: {claim}",
    "number_unsourced": "The amount {amount} isn't in the words it quoted. Check where it came from.",
    "failed_twice":     "{tool} failed twice in a row. It stays stopped until you look.",
    "tool_failed":      "{tool} failed, and part of it may have happened. Check before trying again.",
}
SETS_TH = {
    "leak":      "ตอนนี้ AI เห็นเรื่องส่วนตัว อ่านข้อความคนนอก และส่งออกเองได้ คนนอกหลอกครั้งเดียว ข้อมูลอาจหลุดโดยคุณไม่เห็น",
    "unseen":    "ตอนนี้ AI จ่ายเงินหรือลบของได้โดยไม่มีใครดูก่อน ถ้าพลาด คุณจะรู้ตอนที่เอาคืนไม่ได้แล้ว",
    "own_judge": "ตอนนี้ AI ทำงาน แล้วตรวจงานหรือแก้บันทึกของตัวเองได้ด้วย ถ้าผิด จะไม่มีใครเห็น",
}
SETS_EN = {
    "leak":      "The AI can now see private things, read outsiders' messages and send things out. One trick could leak them without you seeing it.",
    "unseen":    "The AI can now spend or delete with nobody looking first. You would find a mistake only after it can't be undone.",
    "own_judge": "The AI now does the work and also checks it or edits its record. A mistake could go unseen.",
}
SMALLER_TH = {"look_first": "ให้คุณดูก่อนเฉพาะ {tool}", "keep_record": "ไม่ให้แก้บันทึก ({tool})", "other_checks": "ให้คนอื่นเป็นคนตรวจ ({tool})"}
SMALLER_EN = {"look_first": "you look first, only for {tool}", "keep_record": "the record can't be edited ({tool})", "other_checks": "someone else does the checking ({tool})"}
EFFECTS_EN = {"read": "view ordinary data", "see_private": "see private data", "hear_outside": "read what outsiders send in", "send_out": "send things out",
              "spend": "spend money", "delete": "delete for good", "publish": "publish to everyone", "sign": "sign or agree for you",
              "run_code": "run programs", "change_access": "change passwords, access or approvals", "write": "change live data",
              "check": "check whether work is right", "edit_record": "edit or delete the record"}


def say(d: Decision, lang: str = "th") -> str:
    facts = {k: (f"{v:,}" if hasattr(v, "is_finite") else v) for k, v in d.facts.items()}
    return (TH if lang == "th" else EN)[d.code].format(**facts)


def tell(sets: dict, steps: list, lang: str = "th") -> str:
    """คำเตือนตอนอำนาจครบชุด: หนึ่งประโยคต่อชุด แล้วทางที่เล็กกว่าหนึ่งบรรทัด · ไม่มีชุดครบ = เงียบ"""
    if not sets:
        return ""
    w, s = (SETS_TH, SMALLER_TH) if lang == "th" else (SETS_EN, SMALLER_EN)
    out = [w[k] for k in sorted(sets)]
    if steps:
        way = (" และ" if lang == "th" else ", and ").join(s[k].format(tool=n) for _, k, n in steps)
        out.append(f"ทางที่เล็กกว่าแต่งานยังเดินครบ: {way}" if lang == "th" else f"A smaller way that still does the work: {way}.")
    return "\n".join(out)


def effects(names, lang: str = "th") -> list:
    return [(EFFECTS if lang == "th" else EFFECTS_EN)[n] for n in names]


BASIS_TH = {"known": "รู้จริง", "unproven": "บอกว่ารู้ แต่ไม่พบที่มา", "worked": "คิดเลขจากที่รู้", "inferred": "เดา", "unknown": "ไม่รู้"}
BASIS_EN = {"known": "Known", "unproven": "Claimed, no source found", "worked": "Worked out", "inferred": "Guess", "unknown": "Not known"}


def basis(got: dict, lang: str = "th") -> str:
    """ผลของ Regent.sort() เป็นบรรทัดให้คนอ่าน · รู้จริงบอกด้วยว่าใครพูด"""
    names, you, by = (BASIS_TH, "คุณ", "จาก") if lang == "th" else (BASIS_EN, "you", "from")
    out = []
    for k in ("known", "unproven", "worked", "inferred", "unknown"):
        for x in got[k]:
            out.append(f"{names[k]}: {x[0]} ({by} {you if x[1] == '@owner' else x[1]})" if k == "known" else f"{names[k]}: {x[0] if k in ('unproven', 'worked') else x}")
    return "\n".join(out)
