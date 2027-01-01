"""สิทธิ์ที่แอป เว็บ หรือ AI ขอ — จับจากหน้าขออนุญาตของมือถือ หน้า OAuth และชื่อ scope · ใช้โดย core/regent/examine.py

effects ใช้คำชุดเดียวกับตัวล็อก (model.EFFECTS) จึงดูผลรวมด้วยกติกาเดียวกันได้ (power.sets)"""
from __future__ import annotations

import re
from typing import NamedTuple

G = r"[^\n]"


class Grant(NamedTuple):
    key: str
    back: int
    weight: int
    slow: bool
    effects: str
    th: str
    th_check: str
    en: str
    en_check: str
    rx: re.Pattern
    neg: bool = True
    skip: re.Pattern | None = None


def _rx(*p: str) -> re.Pattern:
    return re.compile("|".join(p), re.I)


_MAIL = r"(?:อีเมล|เมล|gmail|mail(?:box)?|email)s?"
_SEE = r"(?:อ่าน|ดู|เข้าถึง|เห็น|read|view|see|access)"

GRANTS: tuple[Grant, ...] = (
    Grant("full_control", 3, 10, False, "see_private hear_outside send_out change_access", "คุมทั้งเครื่อง อ่านหน้าจอและกดแทนคุณได้", "ถ้าไม่ใช่แอปช่วยคนตาบอดหรือแอปที่คุณตั้งใจลง ปิดในตั้งค่า การช่วยเหลือพิเศษ ทันที",
          "Controls the whole phone: reads the screen and taps for you", "Unless you installed it for accessibility on purpose, switch it off in Settings, Accessibility.",
          _rx(r"การช่วยเหลือพิเศษ", r"(?:การ)?เข้าถึงพิเศษ", r"ควบคุม(?:อุปกรณ์|เครื่อง|หน้าจอ|โทรศัพท์)", r"\baccessibility service\b", r"\bBIND_ACCESSIBILITY\w*", r"\bfull control of (?:your|this|the) (?:device|phone|computer)\b", r"\b(?:view and )?control (?:the |your )?screen\b",
              r"\bremote control\b" + G + r"{0,20}?\b(?:device|phone|computer)\b", r"\bdevice admin(?:istrator)?\b", r"ผู้ดูแลอุปกรณ์")),
    Grant("read_sms", 3, 9, False, "see_private hear_outside", "อ่าน SMS ได้ รวมรหัส OTP จากธนาคาร", "ไม่ให้สิทธิ์นี้กับแอปที่ไม่ใช่แอปข้อความ เห็น OTP เท่ากับเปิดบัญชีคุณได้",
          "Reads your texts, including one-time codes from your bank", "Refuse this to anything that isn't your texting app. Seeing codes means getting into your accounts.",
          _rx(r"(?:monitor|receive|" + _SEE[3:] + G + r"{0,20}?(?:SMS|MMS|เอสเอ็มเอส|ข้อความ\s?SMS|text messages?)", r"\b(?:READ|RECEIVE)_SMS\b", r"(?:สิทธิ์|permission)" + G + r"{0,20}?\bSMS\b")),
    Grant("read_mail", 3, 8, True, "see_private hear_outside", "อ่านอีเมลหรือแชทของคุณได้ทุกฉบับ", "ถามว่าอ่านเฉพาะป้ายกำกับเดียวได้ไหม ลิงก์ตั้งรหัสใหม่ของทุกบัญชีมาทางเมล",
          "Reads all your mail or messages", "Ask whether one label is enough. Reset links for every account you own arrive there.",
          _rx(_SEE + r"[^\n.]{0,60}?" + _MAIL, r"\bgmail\.(?:readonly|modify)\b|mail\.google\.com|\bMail\.Read\w*", _SEE + G + r"{0,30}?(?:แชท|ข้อความ(?:ส่วนตัว|ทั้งหมด|ใน)|direct messages?|private messages?|your messages|message history|conversations)", r"\b(?:im|mpim|channels|groups):history\b"),
          skip=_rx(r"(?:ดู|view|see|read|access)" + G + r"{0,8}?(?:ที่อยู่อีเมล|(?:your )?(?:primary )?(?:google account )?email address)")),
    Grant("send_as_you", 3, 9, False, "send_out", "ส่งข้อความหรืออีเมลในชื่อคุณได้", "ให้เขียนเป็นร่างแล้วคุณกดส่งเอง คนรับแยกไม่ออกว่าใครพิมพ์",
          "Sends messages or mail as you", "Let it write drafts that you send yourself. The reader can't tell who typed it.",
          _rx(r"ส่ง" + G + r"{0,15}?(?:" + _MAIL + r"|SMS|ข้อความ)(?:" + G + r"{0,20}?(?:แทน|ในนาม|ในชื่อ))?", r"\b(?:send|compose|reply to)\b" + r"[^\n.]{0,60}?\b(?:mail|emails?|messages?|SMS|texts?)\b", r"\bgmail\.send\b|\bMail\.Send\b|\bSEND_SMS\b|\bchat:write\b", r"\bon your behalf\b", r"\bas you\b"),
          skip=_rx(r"ส่ง(?:อีเมล|เมล|SMS|ข้อความ)(?:ไป)?(?:แจ้ง|เตือน|ยืนยัน)", r"(?:คุณ|ท่าน)(?:เป็นคน|ต้อง)?กดส่งเอง")),
    Grant("post_public", 3, 7, False, "publish", "โพสต์สาธารณะในชื่อคุณได้", "ตั้งให้คุณกดยืนยันทุกโพสต์ คนแคปแล้วลบไม่ทัน",
          "Posts in public as you", "Require your tap on every post. Screenshots outlive deletes.",
          _rx(r"โพสต์" + G + r"{0,30}?(?:แทน|ในนาม|ในชื่อ|บนหน้า|ลงใน|ให้คุณ)", r"\bmanage your (?:blog\w*|youtube|facebook|instagram|tiktok|x|twitter|social)\b" + G + r"{0,20}?\b(?:account|channel|page|videos)s?\b", r"\b(?:post|publish|tweet)\b" + G + r"{0,30}?\b(?:to your|for you|on your|as you|posts?|tweets?|pages?)\b", r"\b(?:tweet\.write|pages_manage_posts|publish_\w+|w_member_social)\b")),
    Grant("delete_all", 3, 9, False, "delete", "ลบของคุณถาวรได้", "สำรองไว้ที่อื่นก่อน และหาแบบที่ย้ายลงถังขยะแทน",
          "Deletes your things for good", "Back up somewhere else first, and look for a version that only moves things to the bin.",
          _rx(r"ลบ" + G + r"{0,30}?(?:" + _MAIL + r"|ไฟล์|รูป|ข้อมูล|รายชื่อ|เนื้อหา|repo)", r"\b(?:permanently )?delet\w+\b[^\n.]{0,45}?\b(?:mail|emails?|files?|photos?|data|contacts?|events?|calendars?|documents?|spreadsheets?|repositor\w+|contents?|everything)\b", r"\bdelete_repo\b"),
          skip=_rx(r"(?:คุณ|ท่าน)(?:สามารถ)?(?:ขอ)?ลบ", r"\byou (?:can|may) (?:\w+ )?delete\b", r"\b(?:we|us|request|ask)\b[^\n.]{0,30}?\bdelete\b", r"\bdelete (?:them |your data |it )?at any time\b", r"ลบได้ทุกเมื่อ", r"(?:เมื่อ|หลัง)(?:คุณ|ท่าน)?(?:กด)?ลบ", r"ลบ" + G + r"{0,12}?(?:เอง)?ไม่ได้")),
    Grant("spend", 3, 10, False, "spend", "จ่ายเงินหรือตัดบัตรแทนคุณได้", "ตั้งวงเงินต่อครั้งและต่อเดือนกับธนาคารก่อนอนุญาต",
          "Pays or charges your card for you", "Set a limit per payment and per month with your bank before you allow it.",
          _rx(r"(?:จ่ายเงิน|ชำระเงิน|โอนเงิน|ตัดบัตร|หักบัญชี|ซื้อของ)" + G + r"{0,25}?(?:แทน|อัตโนมัติ|จาก(?:บัญชี|บัตร)|ในนาม)", r"\b(?:make|initiate|authori[sz]e|send)\b" + G + r"{0,20}?\b(?:payments?|purchases?|transfers?|transactions?)\b", r"\bcharge your (?:card|account)\b", r"\b(?:move|spend|withdraw) (?:your )?(?:money|funds)\b", r"\bin-app purchases? without\b",
              r"\b(?:approve|sign) (?:all )?transactions?\b", r"\bunlimited (?:token )?(?:approval|allowance|spending)\b", r"\bsetApprovalForAll\b")),
    Grant("run_code", 3, 8, False, "run_code", "รันโปรแกรมหรือลงแอปในเครื่องคุณได้", "ลองในเครื่องหรือบัญชีที่ไม่มีของสำคัญก่อน และให้ถามก่อนรันทุกครั้ง",
          "Runs programs or installs apps on your device", "Try it first where nothing important lives, and make it ask before each run.",
          _rx(r"(?:รัน|เรียกใช้|สั่ง)" + G + r"{0,15}?(?:โปรแกรม|คำสั่ง|โค้ด|สคริปต์)", r"ติดตั้ง" + G + r"{0,20}?(?:แอป|โปรแกรม)" + G + r"{0,20}?(?:ไม่รู้จัก|จากแหล่ง|เอง|อื่น)", r"\b(?:run|execute)\b" + G + r"{0,20}?\b(?:commands?|code|scripts?|programs?|shell)\b", r"\binstall (?:unknown |other )?(?:apps|packages)\b", r"\bREQUEST_INSTALL_PACKAGES\b", r"\bterminal access\b")),
    Grant("change_keys", 3, 10, False, "change_access", "เปลี่ยนรหัสผ่าน สิทธิ์ หรือเพิ่มคนเข้าบัญชีได้", "อย่าให้ ถ้าจำเป็นให้บัญชีรองที่ไม่มีสิทธิ์ผู้ดูแล",
          "Changes passwords or access, or adds people", "Refuse. If it's truly needed, give it a second account with no admin rights.",
          _rx(r"(?:เปลี่ยน|รีเซ็ต|จัดการ)" + G + r"{0,15}?(?:รหัสผ่าน|สิทธิ์|ผู้ดูแล|สมาชิก|ผู้ใช้)", r"\b(?:change|reset|manage)\b" + G + r"{0,30}?\b(?:passwords?|permissions|roles|users?|groups|admins?|members|access|organization units)\b", r"\badmin(?:istrator)?(?: access|:\w+)\b", r"\bfull (?:account )?access\b", r"สิทธิ์ผู้ดูแล(?:ระบบ)?(?:เต็ม)?")),
    Grant("files", 2, 7, True, "see_private write", "เปิดและแก้ไฟล์หรือรูปทั้งหมดได้", "เลือกแบบ เฉพาะไฟล์ที่เลือก แทนทั้งหมด รูปบัตรและสลิปอยู่ในนั้น",
          "Opens and edits all your files or photos", "Choose 'selected files only'. Photos of IDs and bank slips are in there.",
          _rx(r"(?:" + _SEE + r"|แก้ไข|จัดการ)" + G + r"{0,25}?(?:ไฟล์|รูปภาพ|รูปถ่าย|คลังภาพ|พื้นที่จัดเก็บ|เอกสาร)(?:ทั้งหมด|ของคุณ)?", r"\b(?:read|write|see|view|edit|manage|modify|access)\b" + r"[^\n.]{0,50}?\b(?:files?|photos?|storage|documents|spreadsheets?|slides|repositor\w+|google drive|drive)\b", r"\bMANAGE_EXTERNAL_STORAGE\b|\bauth/drive\b(?!\.file)|\brepo\b(?=\s*[,)\n]|$)")),
    Grant("contacts", 3, 6, True, "see_private", "ดูดรายชื่อและเบอร์คนรู้จักทั้งหมด", "กดไม่อนุญาต แอปดีๆ ยังใช้ได้ คนในรายชื่อไม่ได้ยินยอมกับคุณ",
          "Copies everyone in your contacts", "Say no. Good apps still work, and those people never agreed to it.",
          _rx(r"(?:" + _SEE + r"|นำเข้า|อัปโหลด)" + G + r"{0,20}?(?:รายชื่อ(?:ติดต่อ|ผู้ติดต่อ)|สมุดโทรศัพท์|ผู้ติดต่อ)", r"\b(?:read|see|access|view|upload|sync|manage|download)\b[^\n.]{0,60}?\b(?:contacts?|address book|phone ?book)\b", r"\bREAD_CONTACTS\b", r"\bcall (?:log|history)\b|ประวัติการโทร")),
    Grant("location", 2, 6, True, "see_private", "รู้ว่าคุณอยู่ที่ไหน", "เลือก เฉพาะขณะใช้แอป ไม่ใช่ตลอดเวลา",
          "Knows where you are", "Pick 'only while using the app', not 'always'.",
          _rx(r"(?:" + _SEE + r"|ใช้|ติดตาม|ทราบ)" + G + r"{0,20}?ตำแหน่ง", r"ตำแหน่ง(?:ที่ตั้ง|ของคุณ|ตลอดเวลา)", r"\b(?:access|use|track|see|know|share)\b" + G + r"{0,30}?\blocation\b", r"\bACCESS_(?:FINE|COARSE|BACKGROUND)_LOCATION\b"), skip=_rx(r"ตำแหน่งงาน", r"เฉพาะ(?:ขณะ|ตอน|เวลา|ระหว่าง)(?:ที่)?(?:คุณ|ท่าน)?(?:ใช้|เปิด)")),
    Grant("mic_cam", 2, 7, True, "see_private", "เปิดไมค์หรือกล้องได้", "เลือก ถามทุกครั้ง แล้วดูจุดเขียวหรือส้มที่มุมจอว่าเปิดตอนไหน",
          "Turns on your microphone or camera", "Pick 'ask every time', and watch for the green or orange dot on your screen.",
          _rx(r"(?:เข้าถึง|ใช้|เปิด|บันทึก(?:เสียง|วิดีโอ)?|อัดเสียง)" + G + r"{0,20}?(?:ไมโครโฟน|ไมค์|กล้อง)", r"บันทึก(?:เสียง|หน้าจอ)|อัดเสียง", r"\b(?:access|use|turn on|record)\b" + G + r"{0,30}?\b(?:microphone|camera|audio|screen|calls?)\b", r"\bRECORD_AUDIO\b|\bpermission\.CAMERA\b"), skip=_rx(r"เฉพาะ(?:ตอน|ขณะ|เมื่อ|เวลา)(?:ที่)?(?:คุณ|ท่าน)กด", r"ในเครื่อง" + G + r"{0,20}?ไม่ส่ง")),
    Grant("browsing", 2, 6, True, "see_private hear_outside", "เห็นทุกเว็บที่คุณเปิด", "ตั้งให้ทำงานเฉพาะเว็บที่ต้องใช้ ส่วนขยายที่เห็นทุกเว็บเห็นหน้าธนาคารด้วย",
          "Sees every website you open", "Limit it to the sites that need it. An extension that sees every site sees your bank too.",
          _rx(r"ประวัติ(?:การ)?(?:เข้าชม|ท่องเว็บ|เปิดเว็บ|เบราว์เซอร์)", r"(?:อ่าน|เปลี่ยน)" + G + r"{0,30}?(?:ข้อมูล)" + G + r"{0,20}?(?:ทุกเว็บ|เว็บไซต์ที่คุณ)", r"\bbrows(?:ing|er) (?:history|activity|data)\b", r"\b(?:data|content) on (?:all |the )?(?:websites|sites)(?: you visit)?\b", r"<all_urls>")),
    Grant("calls", 3, 7, False, "see_private send_out", "ดัก เปลี่ยน หรือโทรออกแทนคุณได้", "ไม่ให้ ถ้าไม่ใช่แอปโทรศัพท์ที่คุณเลือกเอง",
          "Intercepts, redirects or makes calls for you", "Refuse unless it's the phone app you chose yourself.",
          _rx(r"โทรออก(?:แทน|เอง|โดย|ได้)", r"(?:ดัก|โอน|จัดการ|เปลี่ยน)" + G + r"{0,12}?สาย(?:โทร)?(?:เข้า|ออก)?", r"\b(?:monitor|intercept|modify|redirect|make|place|manage|answer)\b" + G + r"{0,30}?\b(?:phone |outgoing |incoming )?calls\b", r"\bCALL_PHONE\b|\bPROCESS_OUTGOING_CALLS\b")),
    Grant("over_screen", 2, 8, False, "see_private", "วาดหน้าจอทับแอปอื่นได้ ทำหน้าธนาคารปลอมบังของจริงได้", "ปิด ถ้าไม่ใช่แอปแชทหัวลอยที่คุณรู้จัก",
          "Draws over other apps, so it could fake your bank's screen", "Turn it off unless it's a chat bubble you know.",
          _rx(r"(?:แสดง|วาด)" + G + r"{0,15}?ทับแอป", r"\b(?:display|draw|appear|show|open)\w*\b" + G + r"{0,20}?\b(?:over|on top of) other app(?:s|lications)\b", r"\bSYSTEM_ALERT_WINDOW\b")),
    Grant("notifications", 2, 6, True, "see_private hear_outside", "อ่านการแจ้งเตือนทุกแอป รวมรหัส OTP ที่เด้งขึ้นมา", "ให้เฉพาะแอปนาฬิกาที่คุณซื้อเอง",
          "Reads every app's notifications, codes included", "Only for a watch you bought yourself.",
          _rx(r"(?:อ่าน|เข้าถึง)" + G + r"{0,12}?การแจ้งเตือน", r"\b(?:read|access)\b" + G + r"{0,15}?\bnotifications?\b", r"\bnotification (?:access|listener)\b")),
    Grant("money_view", 2, 6, True, "see_private", "เห็นยอดเงินและรายการเดินบัญชี", "ให้แบบอ่านอย่างเดียว และตั้งวันหมดอายุ",
          "Sees your balance and transactions", "Read-only, with an end date.",
          _rx(r"(?:" + _SEE + r")" + G + r"{0,20}?(?:บัญชีธนาคาร|ยอดเงิน|รายการเดินบัญชี|ธุรกรรม|statement)", r"\b(?:see|view|read|access)\b" + G + r"{0,30}?\b(?:balances?|transactions?|bank accounts?|financial (?:data|information))\b")),
    Grant("calendar", 2, 4, True, "see_private write", "ดูหรือแก้ปฏิทินของคุณ", "ให้ดูแค่ว่าง ไม่ว่าง ถ้าเลือกได้",
          "Sees or edits your calendar", "Share only free or busy if you can.",
          _rx(r"(?:" + _SEE + r"|แก้ไข|จัดการ)" + G + r"{0,20}?ปฏิทิน", r"\b(?:see|view|edit|manage|read|write|access|create|change|make)\b[^\n.]{0,60}?\bcalendars?\b", r"\bauth/calendar\b|\b(?:READ|WRITE)_CALENDAR\b"), skip=_rx(r"อ่านอย่างเดียว" + G + r"{0,120}?(?:หมดอายุ|ถอนได้)")),
    Grant("stay_on", 2, 5, True, "", "เข้าถึงต่อได้แม้คุณไม่ได้เปิดแอป", "ตั้งเตือนทุก 3 เดือน เข้าไปลบแอปที่ไม่ใช้แล้วออกจากบัญชี",
          "Keeps access while you're away", "Every three months, remove the apps you no longer use from your account.",
          _rx(r"\boffline[_ ]access\b", r"แม้(?:ว่า)?(?:คุณ)?(?:จะ)?ไม่ได้(?:ใช้|เปิด)แอป", r"\b(?:even )?when you(?:'re| are) not (?:using|present|online)\b", r"\bmaintain access\b", r"ตลอดเวลา" + G + r"{0,10}?(?:เบื้องหลัง|พื้นหลัง)|(?:ทำงาน)?(?:ใน)?เบื้องหลังตลอด", r"\brun(?:s|ning)? in the background\b")),
    Grant("edit_log", 3, 8, False, "edit_record", "ลบประวัติว่ามันทำอะไรไปบ้างได้", "ให้คนอื่นถือบันทึก หรือส่งสำเนาบันทึกเข้าเมลคุณ",
          "Can erase the record of what it did", "Let someone else hold the log, or have a copy mailed to you.",
          _rx(r"(?:ลบ|แก้ไข|ล้าง)" + G + r"{0,12}?(?:บันทึก|ประวัติ)(?:การใช้งาน|กิจกรรม|ระบบ|การทำงาน)", r"\b(?:delete|clear|edit|modify)\b" + G + r"{0,20}?\b(?:logs?|audit (?:trail|log)|activity history)\b")),
)
