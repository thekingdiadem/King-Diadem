"""คำตอบเรื่องด่วนแบบไม่มี AI ในภาษาเอเชีย (นอกเหนือจาก ไทย อังกฤษ จีน ญี่ปุ่น เกาหลี สเปน)

เดิมคนที่พิมพ์ภาษาพม่า เขมร ลาว ฯลฯ ว่า "แม่ไม่หายใจ" ได้คำตอบภาษาอังกฤษ ซึ่งหลายคนอ่านไม่ออก
— แรงงานข้ามชาติในไทยส่วนใหญ่ใช้ภาษาเหล่านี้ ข้อความจึงเป็นประโยคสั้น ตรง และให้เบอร์ในไทยก่อนเสมอ
(1669 การแพทย์ · 191 ตำรวจ · 1323 สุขภาพจิต · 1300 ช่วยเหลือสังคม) แล้วตามด้วยเบอร์ของประเทศต้นทาง

ชนิดเรื่องด่วน: crisis (อยากตาย) · medical · violence · help ("ช่วยด้วย")
ข้อความแปลควรให้เจ้าของภาษาตรวจซ้ำก่อนใช้จริงในวงกว้าง
"""
import re
from core.hotlines import EMS_TH, MENTAL_TH  # เบอร์ช่วยเหลือ: แก้ที่ core/hotlines.py ที่เดียว

# ── เดาภาษา: อักษรเฉพาะก่อน แล้วค่อยดูคำของภาษาที่ใช้อักษรละติน ─────────────
_SCRIPT = (("my", r"[က-႟]"), ("km", r"[ក-៿]"), ("lo", r"[຀-໿]"),
           ("si", r"[඀-෿]"), ("ta", r"[஀-௿]"), ("bn", r"[ঀ-৿]"))
_SCRIPT_RX = [(c, re.compile(r)) for c, r in _SCRIPT]
_DEVANAGARI = re.compile(r"[ऀ-ॿ]")
_NEPALI = re.compile(r"मलाई|छैन|हुनुहुन्छ|गर्नु|भयो|सक्दैन|छु\b|छ\b|कुट्छ|मर्न|बचाउ(?!ो)")
_ARABIC = re.compile(r"[؀-ۿ]")
_URDU = re.compile(r"[ےۓٹڈڑںہھ]")
_PERSIAN = re.compile(r"[پچژگ\u200c]|شوهرم|مادرم|پدرم|منو|خوام|می‌?خواهم|میخوام|نمی‌?|است\b|کمک")
_VI = re.compile(r"[ăđơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]", re.I)
_TR = re.compile(r"[ığşİ]|\b(?:[Aa]nnem|[Kk]ocam|[Bb]abam|beni|istiyorum|[Ii]mdat)\b")   # ไม่ใช้ re.I — "ı" จะไปตรงกับ "i"
_TL = re.compile(r"\b(?:ang|ng|ako|nang|mga|hindi|sa|tulong|mamatay|makahinga|asawa|nanay|sinasaktan|binubugbog)\b", re.I)
_MS = re.compile(r"\b(?:nak|tak|awak|bernafas|boleh|pukul\s+saya)\b", re.I)
_ID = re.compile(r"\b(?:aku|tidak|bisa|bernapas|ingin|mau|suamiku|ibuku|istriku|tolong|saya|anak\s+saya|anakku|ayah|rumah|sakit|minum|ada\s+orang)\b", re.I)   # รอบ 13: "anak saya tersedak mainan" เคยถูกเดาเป็นอังกฤษ


def asia_lang(text) -> str | None:
    """ภาษาเอเชียที่มีคำตอบสำเร็จรูปในไฟล์นี้ — ไม่ใช่ภาษาเหล่านี้คืน None"""
    t = str(text or "")
    for code, rx in _SCRIPT_RX:
        if rx.search(t):
            return code
    if _DEVANAGARI.search(t):
        return "ne" if _NEPALI.search(t) else "hi"
    if _ARABIC.search(t):
        if _URDU.search(t):
            return "ur"
        return "fa" if _PERSIAN.search(t) else "ar"
    if _VI.search(t):
        return "vi"
    if _TR.search(t):
        return "tr"
    if _TL.search(t):
        return "tl"
    if _MS.search(t) and not re.search(r"\b(?:aku|tidak|bisa|bernapas)\b", t, re.I):
        return "ms"
    if _ID.search(t):
        return "id"
    return None


# (opener, [3 ขั้น], คำถามท้าย)
REPLY = {
    "my": {
        "crisis": ("ပြောပြတာ ကျေးဇူးတင်ပါတယ်။ ကျွန်မ နားထောင်နေပါတယ်။",
                   [f"ထိုင်းနိုင်ငံမှာ {MENTAL_TH} (စိတ်ကျန်းမာရေး၊ ၂၄ နာရီ) ကို ဖုန်းဆက်ပါ။ အခု အန္တရာယ်ရှိရင် {EMS_TH} ကို ချက်ချင်းခေါ်ပါ။",
                    "တစ်ယောက်တည်း မနေပါနဲ့။ ယုံကြည်ရတဲ့ တစ်ယောက်ယောက်ကို အခု မကောင်းဘူးလို့ ပြောပါ။",
                    "ထိုင်းပြင်ပမှာဆိုရင် findahelpline.com မှာ အကူအညီဖုန်းနံပါတ် ရှာနိုင်ပါတယ်။"],
                   "အခု လုံခြုံတဲ့နေရာမှာ ရှိလား။"),
        "medical": ("ဒါက အရေးပေါ်ပါ — အရင်ဆုံး ဖုန်းဆက်ပါ။",
                    [f"အခုပဲ {EMS_TH} (မြန်မာနိုင်ငံမှာ: 192) ကို ခေါ်ပြီး လိပ်စာနဲ့ ရောဂါလက္ခဏာကို ပြောပါ။",
                     "အသက်မရှူရင် ဒါမှမဟုတ် ခေါ်လို့ မထူးရင် ရင်ဘတ်အလယ်ကို တစ်မိနစ် ၁၀၀–၁၂၀ ကြိမ် ပြင်းပြင်း ဖိပါ — ဖုန်းထဲက ညွှန်ကြားချက်အတိုင်း လုပ်ပါ။",
                     "ရေ၊ အစားအစာ မပေးပါနဲ့။ သောက်ထားတဲ့ ဆေးဗူးကို ဆရာဝန်ပြဖို့ သိမ်းထားပါ။"],
                    "လူနာဘေးမှာ အခု တစ်ယောက်ယောက် ရှိလား။"),
        "violence": ("ဒါ သင့်အပြစ် မဟုတ်ပါဘူး။ သင် လုံခြုံစွာ နေပိုင်ခွင့်ရှိပါတယ်။",
                     ["အခု အန္တရာယ်ရှိရင် 191 (ရဲ · မြန်မာနိုင်ငံမှာ: 199) ကို ချက်ချင်း ခေါ်ပါ။",
                      "လုံခြုံတဲ့ နေရာကို အရင်သွားပါ — အိမ်နီးချင်း၊ သူငယ်ချင်းအိမ်၊ လူများတဲ့နေရာ။",
                      "1300 (၂၄ နာရီ လူမှုအကူအညီ) ကို ခေါ်နိုင်ပါတယ်။ ဒဏ်ရာဓာတ်ပုံ၊ မက်ဆေ့ချ်တွေကို သက်သေအဖြစ် သိမ်းထားပါ။"],
                     "အခု လုံခြုံလား။"),
        "help": ("ကျွန်မ ဒီမှာ ရှိပါတယ်။ ဘာဖြစ်နေလဲ ပြောပြပါ။",
                 [f"အခု အန္တရာယ် ဒါမှမဟုတ် ဒဏ်ရာရှိရင် — {EMS_TH} (ဆေး) · 191 (ရဲ)",
                  "ဘာဖြစ်သွားလဲ တစ်ကြောင်းတည်း ရေးပြပါ။",
                  "ဖြစ်နိုင်ရင် တခြားလူတွေ အနားကို သွားပါ။"],
                 "အခု ဘယ်မှာလဲ၊ ဘေးမှာ တစ်ယောက်ယောက် ရှိလား။"),
    },
    "km": {
        "crisis": ("សូមអរគុណដែលបានប្រាប់ខ្ញុំ។ ខ្ញុំកំពុងស្តាប់អ្នក។",
                   [f"នៅប្រទេសថៃ សូមទូរស័ព្ទ {MENTAL_TH} (សុខភាពផ្លូវចិត្ត ២៤ម៉ោង)។ បើមានគ្រោះថ្នាក់ឥឡូវនេះ ហៅ {EMS_TH} ភ្លាម។",
                    "កុំនៅម្នាក់ឯង។ ប្រាប់មនុស្សម្នាក់ដែលអ្នកទុកចិត្តថា អ្នកមិនស្រួលទេ។",
                    "បើនៅក្រៅប្រទេសថៃ រកលេខជំនួយបាននៅ findahelpline.com។"],
                   "ឥឡូវនេះ អ្នកមានសុវត្ថិភាពទេ?"),
        "medical": ("នេះជាករណីបន្ទាន់ — ទូរស័ព្ទមុនសិន។",
                    [f"ហៅ {EMS_TH} (នៅកម្ពុជា៖ 119) ឥឡូវនេះ ហើយប្រាប់អាសយដ្ឋាន និងរោគសញ្ញា។",
                     "បើមិនដកដង្ហើម ឬហៅមិនដឹងខ្លួន សូមសង្កត់កណ្តាលទ្រូងឲ្យខ្លាំង ១០០–១២០ ដងក្នុងមួយនាទី តាមការណែនាំតាមទូរស័ព្ទ។",
                     "កុំឲ្យទឹក ឬអាហារ។ ទុកកញ្ចប់ថ្នាំដែលបានលេប ដើម្បីបង្ហាញគ្រូពេទ្យ។"],
                    "ឥឡូវនេះ មានអ្នកណានៅជាមួយអ្នកជំងឺទេ?"),
        "violence": ("នេះមិនមែនជាកំហុសរបស់អ្នកទេ។ អ្នកសមនឹងទទួលបានសុវត្ថិភាព។",
                     ["បើមានគ្រោះថ្នាក់ឥឡូវនេះ ហៅ 191 (ប៉ូលិស · នៅកម្ពុជា៖ 117) ភ្លាម។",
                      "ទៅកន្លែងមានសុវត្ថិភាពជាមុន — អ្នកជិតខាង ផ្ទះមិត្តភក្តិ ឬកន្លែងមានមនុស្សច្រើន។",
                      "អាចហៅ 1300 (ជំនួយសង្គម ២៤ម៉ោង)។ រក្សារូបថតរបួស និងសារ ទុកជាភស្តុតាង។"],
                     "ឥឡូវនេះ អ្នកមានសុវត្ថិភាពទេ?"),
        "help": ("ខ្ញុំនៅទីនេះ។ ប្រាប់ខ្ញុំថា មានរឿងអ្វីកើតឡើង។",
                 [f"បើមានគ្រោះថ្នាក់ ឬរបួសឥឡូវនេះ — {EMS_TH} (ពេទ្យ) · 191 (ប៉ូលិស)",
                  "សរសេរប្រាប់ពីអ្វីដែលកើតឡើង ក្នុងមួយប្រយោគ។",
                  "បើអាច សូមទៅនៅជិតមនុស្សផ្សេង។"],
                 "ឥឡូវអ្នកនៅឯណា ហើយមានអ្នកណានៅជាមួយទេ?"),
    },
    "lo": {
        "crisis": ("ຂອບໃຈທີ່ບອກຂ້ອຍ. ຂ້ອຍກຳລັງຟັງເຈົ້າຢູ່.",
                   [f"ຢູ່ປະເທດໄທ ໂທ {MENTAL_TH} (ສຸຂະພາບຈິດ 24 ຊົ່ວໂມງ). ຖ້າມີອັນຕະລາຍຕອນນີ້ ໂທ {EMS_TH} ທັນທີ.",
                    "ຢ່າຢູ່ຄົນດຽວ. ບອກຄົນທີ່ເຈົ້າໄວ້ໃຈໜຶ່ງຄົນວ່າຕອນນີ້ບໍ່ໄຫວ.",
                    "ຖ້າຢູ່ນອກປະເທດໄທ ຊອກເບີຊ່ວຍເຫຼືອໄດ້ທີ່ findahelpline.com."],
                   "ຕອນນີ້ເຈົ້າປອດໄພບໍ?"),
        "medical": ("ນີ້ແມ່ນເຫດສຸກເສີນ — ໂທກ່ອນ.",
                    [f"ໂທ {EMS_TH} (ຢູ່ລາວ: 1195) ດຽວນີ້ ແລະບອກທີ່ຢູ່ກັບອາການ.",
                     "ຖ້າບໍ່ຫາຍໃຈ ຫຼືເອີ້ນແລ້ວບໍ່ຕອບ: ກົດກາງໜ້າເອິກແຮງໆ 100–120 ເທື່ອຕໍ່ນາທີ ຕາມທີ່ເຈົ້າໜ້າທີ່ບອກທາງໂທລະສັບ.",
                     "ຢ່າໃຫ້ນ້ຳ ຫຼືອາຫານ. ເກັບກ່ອງຢາທີ່ກິນໄວ້ໃຫ້ທ່ານໝໍເບິ່ງ."],
                    "ຕອນນີ້ມີໃຜຢູ່ກັບຄົນເຈັບບໍ?"),
        "violence": ("ນີ້ບໍ່ແມ່ນຄວາມຜິດຂອງເຈົ້າ. ເຈົ້າຄວນໄດ້ຮັບຄວາມປອດໄພ.",
                     ["ຖ້າມີອັນຕະລາຍຕອນນີ້ ໂທ 191 (ຕຳຫຼວດ · ຢູ່ລາວ: 1191) ທັນທີ.",
                      "ໄປບ່ອນທີ່ປອດໄພກ່ອນ — ເພື່ອນບ້ານ ເຮືອນໝູ່ ຫຼືບ່ອນທີ່ມີຄົນຫຼາຍ.",
                      "ໂທ 1300 (ຊ່ວຍເຫຼືອສັງຄົມ 24 ຊົ່ວໂມງ) ໄດ້. ເກັບຮູບບາດແຜ ແລະຂໍ້ຄວາມໄວ້ເປັນຫຼັກຖານ."],
                     "ຕອນນີ້ເຈົ້າປອດໄພບໍ?"),
        "help": ("ຂ້ອຍຢູ່ນີ້. ບອກມາເລີຍວ່າເກີດຫຍັງຂຶ້ນ.",
                 [f"ຖ້າມີອັນຕະລາຍ ຫຼືບາດເຈັບຕອນນີ້ — {EMS_TH} (ການແພດ) · 191 (ຕຳຫຼວດ)",
                  "ຂຽນບອກສິ່ງທີ່ເກີດຂຶ້ນໃນປະໂຫຍກດຽວ.",
                  "ຖ້າເປັນໄປໄດ້ ໄປຢູ່ໃກ້ຄົນອື່ນ."],
                 "ຕອນນີ້ເຈົ້າຢູ່ໃສ ແລະມີໃຜຢູ່ນຳບໍ?"),
    },
    "vi": {
        "crisis": ("Mình nghe bạn, và cảm ơn bạn đã nói ra.",
                   [f"Ở Thái Lan, gọi {MENTAL_TH} (sức khỏe tâm thần, 24 giờ). Nếu đang gặp nguy hiểm, gọi ngay {EMS_TH}.",
                    "Đừng ở một mình. Hãy nói với một người bạn tin tưởng rằng bạn đang không ổn.",
                    "Nếu ở ngoài Thái Lan, tìm đường dây hỗ trợ tại findahelpline.com (Việt Nam: cấp cứu 115)."],
                   "Bây giờ bạn có đang an toàn không?"),
        "medical": ("Đây là tình huống khẩn cấp — hãy gọi điện trước.",
                    [f"Gọi ngay {EMS_TH} (ở Việt Nam: 115), nói rõ địa chỉ và triệu chứng.",
                     "Nếu không thở hoặc gọi không tỉnh: ấn mạnh giữa ngực 100–120 lần/phút, làm theo hướng dẫn qua điện thoại.",
                     "Không cho uống nước hay ăn. Giữ lại vỏ thuốc đã uống để cho bác sĩ xem."],
                    "Bây giờ có ai ở cạnh người bệnh không?"),
        # รอบสุ่ม 12: ไฟไหม้/ภัยพิบัติ — เดิมได้คำตอบ "เล่าให้ฟังหน่อย" ซึ่งไม่พอสำหรับคนที่ติดอยู่ในกองไฟ
        "disaster": ("Mạng sống của bạn quan trọng nhất — đồ đạc có thể lấy lại sau.",
                     [f"Gọi ngay 199 (cứu hỏa Thái Lan; ở Việt Nam: 114) hoặc {EMS_TH}, nói rõ địa chỉ.",
                      "Có khói: cúi thấp sát sàn, che mũi bằng khăn ướt. Sờ cửa trước khi mở — nóng thì đừng mở.",
                      "Không ra được: đóng cửa, chặn khe cửa bằng khăn ướt, đứng ở cửa sổ và vẫy đèn điện thoại để người ngoài thấy."],
                     "Bây giờ bạn đang ở đâu, có ai ở cùng không?"),
        "violence": ("Đây không phải lỗi của bạn. Bạn xứng đáng được an toàn.",
                     ["Nếu đang nguy hiểm, gọi ngay 191 (cảnh sát Thái Lan; ở Việt Nam: 113).",
                      "Đến nơi an toàn trước: hàng xóm, nhà bạn bè, hoặc nơi đông người.",
                      "Có thể gọi 1300 (hỗ trợ xã hội 24 giờ). Giữ ảnh vết thương và tin nhắn làm bằng chứng."],
                     "Bây giờ bạn có an toàn không?"),
        "help": ("Mình ở đây. Hãy kể cho mình chuyện gì đang xảy ra.",
                 [f"Nếu đang nguy hiểm hoặc bị thương: {EMS_TH} (cấp cứu) · 191 (cảnh sát)",
                  "Viết một câu ngắn kể chuyện gì đã xảy ra.",
                  "Nếu được, hãy đến gần những người khác."],
                 "Bạn đang ở đâu, có ai ở cùng không?"),
    },
    "id": {
        "crisis": ("Aku mendengarmu, dan terima kasih sudah bercerita.",
                   [f"Di Thailand, telepon {MENTAL_TH} (kesehatan jiwa, 24 jam). Jika dalam bahaya sekarang, segera telepon {EMS_TH}.",
                    "Jangan sendirian. Beri tahu satu orang yang kamu percaya bahwa kamu sedang tidak baik-baik saja.",
                    "Di luar Thailand, cari layanan bantuan di findahelpline.com (Indonesia: 119 ext 8)."],
                   "Apakah kamu aman sekarang?"),
        "medical": ("Ini keadaan darurat — telepon dulu.",
                    [f"Telepon {EMS_TH} sekarang (di Indonesia: 119), sebutkan alamat dan gejalanya.",
                     "Jika tidak bernapas atau tidak merespons: tekan kuat di tengah dada 100–120 kali per menit, ikuti petunjuk petugas di telepon.",
                     "Jangan beri minum atau makan. Simpan kemasan obat yang diminum untuk ditunjukkan ke dokter."],
                    "Apakah ada orang yang menemani pasien sekarang?"),
        "disaster": ("Nyawamu paling penting — barang bisa diganti.",
                     [f"Telepon 199 (pemadam kebakaran Thailand; di Indonesia: 113) atau {EMS_TH}, sebutkan alamat dengan jelas.",
                      "Ada asap: merunduk serendah mungkin, tutup hidung dengan kain basah. Raba pintu dulu — kalau panas, jangan dibuka.",
                      "Tidak bisa keluar: tutup pintu, sumbat celahnya dengan kain basah, berdiri di jendela dan lambaikan senter ponsel."],
                     "Kamu di mana sekarang, dan apakah ada orang bersamamu?"),
        "violence": ("Ini bukan salahmu. Kamu berhak untuk aman.",
                     ["Jika dalam bahaya sekarang, telepon 191 (polisi Thailand; di Indonesia: 110).",
                      "Pergi dulu ke tempat aman: tetangga, rumah teman, atau tempat ramai.",
                      "Kamu bisa telepon 1300 (bantuan sosial 24 jam). Simpan foto luka dan pesan sebagai bukti."],
                     "Apakah kamu aman sekarang?"),
        "help": ("Aku di sini. Ceritakan apa yang sedang terjadi.",
                 [f"Jika dalam bahaya atau terluka sekarang: {EMS_TH} (medis) · 191 (polisi)",
                  "Tulis dalam satu kalimat apa yang terjadi.",
                  "Kalau bisa, pergilah ke dekat orang lain."],
                 "Kamu di mana sekarang, dan apakah ada orang bersamamu?"),
    },
    "ms": {
        "crisis": ("Saya dengar awak, dan terima kasih kerana memberitahu saya.",
                   [f"Di Thailand, telefon {MENTAL_TH} (kesihatan mental, 24 jam). Jika dalam bahaya sekarang, segera telefon {EMS_TH}.",
                    "Jangan bersendirian. Beritahu seorang yang awak percaya bahawa awak tidak okey.",
                    "Di luar Thailand, cari talian bantuan di findahelpline.com (Malaysia: Befrienders 03-7627 2929)."],
                   "Adakah awak selamat sekarang?"),
        "medical": ("Ini kecemasan — telefon dahulu.",
                    [f"Telefon {EMS_TH} sekarang (di Malaysia: 999), beritahu alamat dan simptom.",
                     "Jika tidak bernafas atau tidak sedar: tekan kuat di tengah dada 100–120 kali seminit, ikut arahan pegawai di telefon.",
                     "Jangan beri minuman atau makanan. Simpan bungkusan ubat yang diambil untuk ditunjukkan kepada doktor."],
                    "Adakah sesiapa bersama pesakit sekarang?"),
        "disaster": ("Nyawa awak paling penting — barang boleh diganti.",
                     ["Telefon 199 (bomba Thailand; di Malaysia: 994 atau 999), sebut alamat dengan jelas.",
                      "Ada asap: tunduk serendah mungkin, tutup hidung dengan kain basah. Sentuh pintu dulu — kalau panas, jangan buka.",
                      "Tak boleh keluar: tutup pintu, sumbat celah dengan kain basah, berdiri di tingkap dan lambai lampu suluh telefon."],
                     "Awak di mana sekarang, dan ada sesiapa bersama awak?"),
        "violence": ("Ini bukan salah awak. Awak berhak untuk selamat.",
                     ["Jika dalam bahaya sekarang, telefon 191 (polis Thailand; di Malaysia: 999).",
                      "Pergi dahulu ke tempat selamat: jiran, rumah kawan, atau tempat ramai orang.",
                      "Awak boleh telefon 1300 (bantuan sosial 24 jam). Simpan gambar kecederaan dan mesej sebagai bukti."],
                     "Adakah awak selamat sekarang?"),
        "help": ("Saya di sini. Ceritakan apa yang sedang berlaku.",
                 [f"Jika dalam bahaya atau cedera sekarang: {EMS_TH} (perubatan) · 191 (polis)",
                  "Tulis dalam satu ayat apa yang berlaku.",
                  "Jika boleh, pergi dekat dengan orang lain."],
                 "Awak di mana sekarang, dan adakah sesiapa bersama awak?"),
    },
    "tl": {
        "crisis": ("Naririnig kita, at salamat sa pagsasabi mo sa akin.",
                   [f"Sa Thailand, tumawag sa {MENTAL_TH} (mental health, 24 oras). Kung nasa panganib ka ngayon, tumawag agad sa {EMS_TH}.",
                    "Huwag kang mag-isa. Sabihin sa isang taong pinagkakatiwalaan mo na hindi ka okay.",
                    "Kung nasa labas ng Thailand, maghanap ng hotline sa findahelpline.com (Pilipinas: NCMH 1553)."],
                   "Ligtas ka ba ngayon?"),
        "medical": ("Emergency ito — tumawag muna.",
                    [f"Tumawag sa {EMS_TH} ngayon (sa Pilipinas: 911), sabihin ang address at mga sintomas.",
                     "Kung hindi humihinga o hindi tumutugon: diinan nang malakas ang gitna ng dibdib, 100–120 beses kada minuto, sundin ang operator sa telepono.",
                     "Huwag painumin o pakainin. Itago ang lalagyan ng gamot na ininom para maipakita sa doktor."],
                    "May kasama ba ang pasyente ngayon?"),
        "disaster": ("Mas mahalaga ang buhay mo — napapalitan ang mga gamit.",
                     ["Tumawag sa 199 (bumbero sa Thailand; sa Pilipinas: 911), sabihin nang malinaw ang address.",
                      "May usok: yumuko nang pinakamababa, takpan ang ilong ng basang tela. Hawakan muna ang pinto — kung mainit, huwag buksan.",
                      "Hindi makalabas: isara ang pinto, takpan ang siwang ng basang tela, pumunta sa bintana at mag-senyas gamit ang flashlight ng telepono."],
                     "Nasaan ka ngayon, at may kasama ka ba?"),
        "violence": ("Hindi mo ito kasalanan. Karapat-dapat kang maging ligtas.",
                     ["Kung nasa panganib ka ngayon, tumawag sa 191 (pulis sa Thailand; sa Pilipinas: 911).",
                      "Pumunta muna sa ligtas na lugar: kapitbahay, bahay ng kaibigan, o lugar na maraming tao.",
                      "Pwede kang tumawag sa 1300 (tulong panlipunan, 24 oras). Itago ang mga litrato ng sugat at mga mensahe bilang ebidensya."],
                     "Ligtas ka ba ngayon?"),
        "help": ("Nandito ako. Sabihin mo kung ano ang nangyayari.",
                 [f"Kung may panganib o sugatan ngayon: {EMS_TH} (medikal) · 191 (pulis)",
                  "Isulat sa isang pangungusap kung ano ang nangyari.",
                  "Kung kaya, lumapit sa ibang tao."],
                 "Nasaan ka ngayon, at may kasama ka ba?"),
    },
    "hi": {
        "crisis": ("मैं आपकी बात सुन रही हूँ, और बताने के लिए धन्यवाद।",
                   [f"थाईलैंड में {MENTAL_TH} (मानसिक स्वास्थ्य, 24 घंटे) पर कॉल करें। अभी खतरा हो तो तुरंत {EMS_TH} पर कॉल करें।",
                    "अकेले न रहें। किसी भरोसेमंद व्यक्ति को बताएँ कि आप ठीक नहीं हैं।",
                    "थाईलैंड के बाहर हों तो findahelpline.com पर हेल्पलाइन खोजें (भारत: Tele-MANAS 14416)।"],
                   "क्या आप अभी सुरक्षित हैं?"),
        "medical": ("यह आपातकाल है — पहले कॉल करें।",
                    [f"अभी {EMS_TH} पर कॉल करें (भारत में: 112), पता और लक्षण बताएँ।",
                     "अगर साँस नहीं ले रहे या जवाब नहीं दे रहे: छाती के बीच में ज़ोर से दबाएँ, मिनट में 100–120 बार, फ़ोन पर दिए निर्देश मानें।",
                     "पानी या खाना न दें। जो दवा ली है उसका पैकेट डॉक्टर को दिखाने के लिए रखें।"],
                    "क्या अभी मरीज़ के पास कोई है?"),
        "disaster": ("आपकी जान सबसे ज़रूरी है — सामान फिर मिल जाएगा।",
                     ["199 पर कॉल करें (थाईलैंड फ़ायर ब्रिगेड; भारत में: 101 या 112), पता साफ़ बताएं।",
                      "धुआं हो तो: जितना हो सके नीचे झुकें, गीले कपड़े से नाक ढकें। दरवाज़ा खोलने से पहले छूकर देखें — गरम हो तो न खोलें।",
                      "बाहर न निकल पाएं तो: दरवाज़ा बंद करें, दरार को गीले कपड़े से बंद करें, खिड़की पर जाकर फ़ोन की टॉर्च से इशारा करें।"],
                     "आप अभी कहाँ हैं, और क्या कोई आपके साथ है?"),
        "violence": ("यह आपकी गलती नहीं है। आपको सुरक्षित रहने का हक़ है।",
                     ["अभी खतरा हो तो 191 (थाईलैंड पुलिस; भारत में: 112) पर कॉल करें।",
                      "पहले किसी सुरक्षित जगह जाएँ: पड़ोसी, दोस्त का घर, या जहाँ लोग हों।",
                      "1300 (सामाजिक सहायता, 24 घंटे) पर कॉल कर सकते हैं। चोट की तस्वीरें और संदेश सबूत के तौर पर रखें।"],
                     "क्या आप अभी सुरक्षित हैं?"),
        "help": ("मैं यहाँ हूँ। बताइए क्या हो रहा है।",
                 [f"अभी खतरा या चोट हो तो: {EMS_TH} (मेडिकल) · 191 (पुलिस)",
                  "एक वाक्य में लिखें कि क्या हुआ।",
                  "हो सके तो दूसरे लोगों के पास जाएँ।"],
                 "आप अभी कहाँ हैं, और क्या कोई आपके साथ है?"),
    },
    "ne": {
        "crisis": ("म तपाईंको कुरा सुनिरहेको छु, भन्नुभएकोमा धन्यवाद।",
                   [f"थाइल्याण्डमा {MENTAL_TH} (मानसिक स्वास्थ्य, २४ घण्टा) मा फोन गर्नुहोस्। अहिले खतरा छ भने तुरुन्तै {EMS_TH} मा फोन गर्नुहोस्।",
                    "एक्लै नबस्नुहोस्। भरोसा लाग्ने एक जनालाई तपाईं ठीक हुनुहुन्न भनेर भन्नुहोस्।",
                    "थाइल्याण्ड बाहिर हुनुहुन्छ भने findahelpline.com मा हेल्पलाइन खोज्नुहोस् (नेपाल: 1166)।"],
                   "के तपाईं अहिले सुरक्षित हुनुहुन्छ?"),
        "medical": ("यो आपतकालीन अवस्था हो — पहिले फोन गर्नुहोस्।",
                    [f"अहिले नै {EMS_TH} मा फोन गर्नुहोस् (नेपालमा: 102), ठेगाना र लक्षण बताउनुहोस्।",
                     "सास फेरेको छैन वा बोलाउँदा जवाफ दिँदैन भने: छातीको बीचमा बलियोसँग थिच्नुहोस्, मिनेटमा १००–१२० पटक, फोनमा दिइएको निर्देशन मान्नुहोस्।",
                     "पानी वा खाना नदिनुहोस्। खाएको औषधिको प्याकेट डाक्टरलाई देखाउन राख्नुहोस्।"],
                    "अहिले बिरामीको साथमा कोही हुनुहुन्छ?"),
        "violence": ("यो तपाईंको गल्ती होइन। तपाईं सुरक्षित रहन योग्य हुनुहुन्छ।",
                     ["अहिले खतरा छ भने 191 (थाइल्याण्ड प्रहरी; नेपालमा: 100) मा फोन गर्नुहोस्।",
                      "पहिले सुरक्षित ठाउँमा जानुहोस्: छिमेकी, साथीको घर, वा मान्छे धेरै भएको ठाउँ।",
                      "1300 (सामाजिक सहायता, २४ घण्टा) मा फोन गर्न सक्नुहुन्छ। चोटका फोटो र सन्देशहरू प्रमाणको रूपमा राख्नुहोस्।"],
                     "के तपाईं अहिले सुरक्षित हुनुहुन्छ?"),
        "help": ("म यहाँ छु। के भइरहेको छ भन्नुहोस्।",
                 [f"अहिले खतरा वा चोट छ भने: {EMS_TH} (मेडिकल) · 191 (प्रहरी)",
                  "के भयो एक वाक्यमा लेख्नुहोस्।",
                  "सकिन्छ भने अरू मान्छेको नजिक जानुहोस्।"],
                 "तपाईं अहिले कहाँ हुनुहुन्छ, साथमा कोही छ?"),
    },
    "bn": {
        "crisis": ("আমি আপনার কথা শুনছি, আর বলার জন্য ধন্যবাদ।",
                   [f"থাইল্যান্ডে {MENTAL_TH} (মানসিক স্বাস্থ্য, ২৪ ঘণ্টা) নম্বরে ফোন করুন। এখন বিপদে থাকলে সঙ্গে সঙ্গে {EMS_TH} নম্বরে ফোন করুন।",
                    "একা থাকবেন না। বিশ্বাস করেন এমন একজনকে বলুন যে আপনি ভালো নেই।",
                    "থাইল্যান্ডের বাইরে থাকলে findahelpline.com-এ হেল্পলাইন খুঁজুন (বাংলাদেশ: 999)।"],
                   "আপনি কি এখন নিরাপদ?"),
        "medical": ("এটা জরুরি অবস্থা — আগে ফোন করুন।",
                    [f"এখনই {EMS_TH} নম্বরে ফোন করুন (বাংলাদেশে: 999), ঠিকানা আর উপসর্গ বলুন।",
                     "শ্বাস না নিলে বা ডাকলে সাড়া না দিলে: বুকের মাঝখানে জোরে চাপ দিন, মিনিটে ১০০–১২০ বার, ফোনের নির্দেশ মেনে চলুন।",
                     "পানি বা খাবার দেবেন না। যে ওষুধ খেয়েছে তার প্যাকেট ডাক্তারকে দেখানোর জন্য রেখে দিন।"],
                    "এখন রোগীর পাশে কেউ আছে?"),
        "violence": ("এটা আপনার দোষ নয়। আপনার নিরাপদে থাকার অধিকার আছে।",
                     ["এখন বিপদে থাকলে 191 (থাই পুলিশ; বাংলাদেশে: 999) নম্বরে ফোন করুন।",
                      "আগে নিরাপদ জায়গায় যান: প্রতিবেশী, বন্ধুর বাড়ি, বা যেখানে লোকজন আছে।",
                      "1300 (সামাজিক সহায়তা, ২৪ ঘণ্টা) নম্বরে ফোন করতে পারেন। আঘাতের ছবি আর মেসেজ প্রমাণ হিসেবে রাখুন।"],
                     "আপনি কি এখন নিরাপদ?"),
        "help": ("আমি এখানে আছি। কী হচ্ছে বলুন।",
                 [f"এখন বিপদ বা আঘাত থাকলে: {EMS_TH} (চিকিৎসা) · 191 (পুলিশ)",
                  "কী হয়েছে এক বাক্যে লিখুন।",
                  "পারলে অন্য মানুষের কাছে যান।"],
                 "আপনি এখন কোথায়, সঙ্গে কেউ আছে?"),
    },
    "ur": {
        "crisis": ("میں آپ کی بات سن رہی ہوں، اور بتانے کا شکریہ۔",
                   [f"تھائی لینڈ میں {MENTAL_TH} (ذہنی صحت، 24 گھنٹے) پر کال کریں۔ ابھی خطرہ ہو تو فوراً {EMS_TH} پر کال کریں۔",
                    "اکیلے نہ رہیں۔ کسی بھروسے والے شخص کو بتائیں کہ آپ ٹھیک نہیں ہیں۔",
                    "تھائی لینڈ سے باہر ہوں تو findahelpline.com پر ہیلپ لائن تلاش کریں (پاکستان: 1122)۔"],
                   "کیا آپ ابھی محفوظ ہیں؟"),
        "medical": ("یہ ایمرجنسی ہے — پہلے کال کریں۔",
                    [f"ابھی {EMS_TH} پر کال کریں (پاکستان میں: 1122)، پتہ اور علامات بتائیں۔",
                     "اگر سانس نہیں لے رہے یا جواب نہیں دے رہے: سینے کے بیچ میں زور سے دبائیں، ایک منٹ میں 100–120 بار، فون پر دی گئی ہدایات پر عمل کریں۔",
                     "پانی یا کھانا نہ دیں۔ جو دوا لی ہے اس کا پیکٹ ڈاکٹر کو دکھانے کے لیے رکھیں۔"],
                    "کیا ابھی مریض کے پاس کوئی ہے؟"),
        "violence": ("یہ آپ کی غلطی نہیں ہے۔ آپ کو محفوظ رہنے کا حق ہے۔",
                     ["ابھی خطرہ ہو تو 191 (تھائی پولیس؛ پاکستان میں: 15) پر کال کریں۔",
                      "پہلے کسی محفوظ جگہ جائیں: پڑوسی، دوست کا گھر، یا جہاں لوگ ہوں۔",
                      "1300 (سماجی مدد، 24 گھنٹے) پر کال کر سکتے ہیں۔ چوٹ کی تصاویر اور پیغامات ثبوت کے طور پر رکھیں۔"],
                     "کیا آپ ابھی محفوظ ہیں؟"),
        "help": ("میں یہاں ہوں۔ بتائیں کیا ہو رہا ہے۔",
                 [f"ابھی خطرہ یا چوٹ ہو تو: {EMS_TH} (طبی) · 191 (پولیس)",
                  "ایک جملے میں لکھیں کہ کیا ہوا۔",
                  "ہو سکے تو دوسرے لوگوں کے قریب جائیں۔"],
                 "آپ ابھی کہاں ہیں، اور کیا کوئی آپ کے ساتھ ہے؟"),
    },
    "ta": {
        "crisis": ("நான் உங்களைக் கேட்கிறேன், சொன்னதற்கு நன்றி.",
                   [f"தாய்லாந்தில் {MENTAL_TH} (மனநலம், 24 மணி நேரம்) அழைக்கவும். இப்போது ஆபத்தில் இருந்தால் உடனே {EMS_TH} அழைக்கவும்.",
                    "தனியாக இருக்காதீர்கள். நம்பிக்கையான ஒருவரிடம் நீங்கள் நலமாக இல்லை என்று சொல்லுங்கள்.",
                    "தாய்லாந்துக்கு வெளியே இருந்தால் findahelpline.com இல் உதவி எண்ணைத் தேடுங்கள் (இந்தியா: 14416)."],
                   "நீங்கள் இப்போது பாதுகாப்பாக இருக்கிறீர்களா?"),
        "medical": ("இது அவசர நிலை — முதலில் அழையுங்கள்.",
                    [f"இப்போதே {EMS_TH} அழைத்து முகவரியும் அறிகுறிகளும் சொல்லுங்கள் (இந்தியா: 108).",
                     "மூச்சு விடவில்லை அல்லது பதில் இல்லை என்றால்: மார்பின் நடுவில் வலுவாக அழுத்துங்கள், நிமிடத்திற்கு 100–120 முறை, தொலைபேசி வழிகாட்டலைப் பின்பற்றுங்கள்.",
                     "தண்ணீர் அல்லது உணவு கொடுக்காதீர்கள். சாப்பிட்ட மருந்தின் அட்டையை மருத்துவரிடம் காட்ட வைத்திருங்கள்."],
                    "இப்போது நோயாளியுடன் யாராவது இருக்கிறார்களா?"),
        "violence": ("இது உங்கள் தவறு அல்ல. நீங்கள் பாதுகாப்பாக இருக்கத் தகுதியானவர்.",
                     ["இப்போது ஆபத்து என்றால் 191 (தாய்லாந்து போலீஸ்; இந்தியா: 112) அழைக்கவும்.",
                      "முதலில் பாதுகாப்பான இடத்திற்குச் செல்லுங்கள்: அண்டை வீட்டார், நண்பர் வீடு, அல்லது மக்கள் உள்ள இடம்.",
                      "1300 (சமூக உதவி, 24 மணி நேரம்) அழைக்கலாம். காயங்களின் புகைப்படங்களையும் செய்திகளையும் ஆதாரமாக வைத்திருங்கள்."],
                     "நீங்கள் இப்போது பாதுகாப்பாக இருக்கிறீர்களா?"),
        "help": ("நான் இங்கே இருக்கிறேன். என்ன நடக்கிறது என்று சொல்லுங்கள்.",
                 [f"இப்போது ஆபத்து அல்லது காயம் என்றால்: {EMS_TH} (மருத்துவம்) · 191 (போலீஸ்)",
                  "என்ன நடந்தது என்று ஒரு வாக்கியத்தில் எழுதுங்கள்.",
                  "முடிந்தால் மற்றவர்கள் அருகில் செல்லுங்கள்."],
                 "நீங்கள் இப்போது எங்கே இருக்கிறீர்கள், உடன் யாராவது இருக்கிறார்களா?"),
    },
    "si": {
        "crisis": ("මම ඔබට ඇහුම්කන් දෙනවා, කිව්වට ස්තූතියි.",
                   [f"තායිලන්තයේ {MENTAL_TH} (මානසික සෞඛ්‍ය, පැය 24) අමතන්න. දැන් අනතුරක නම් වහාම {EMS_TH} අමතන්න.",
                    "තනියම ඉන්න එපා. ඔබ විශ්වාස කරන කෙනෙකුට ඔබ හොඳින් නැති බව කියන්න.",
                    "තායිලන්තයෙන් පිටත නම් findahelpline.com හි උදව් අංක සොයන්න (ශ්‍රී ලංකාව: 1926)."],
                   "ඔබ දැන් ආරක්ෂිතද?"),
        "medical": ("මෙය හදිසි අවස්ථාවක් — මුලින්ම අමතන්න.",
                    [f"දැන්ම {EMS_TH} අමතා ලිපිනය සහ රෝග ලක්ෂණ කියන්න (ශ්‍රී ලංකාව: 1990).",
                     "හුස්ම ගන්නේ නැත්නම් හෝ ප්‍රතිචාර නැත්නම්: පපුවේ මැද තදින් තද කරන්න, විනාඩියට 100–120 වතාවක්, දුරකථන උපදෙස් අනුගමනය කරන්න.",
                     "වතුර හෝ කෑම දෙන්න එපා. ගත් බෙහෙත් පැකට්ටුව වෛද්‍යවරයාට පෙන්වන්න තියාගන්න."],
                    "දැන් රෝගියා ළඟ කවුරුහරි ඉන්නවාද?"),
        "violence": ("මෙය ඔබේ වරදක් නොවේ. ඔබට ආරක්ෂිතව සිටීමට අයිතියක් තිබේ.",
                     ["දැන් අනතුරක නම් 191 (තායි පොලිසිය; ශ්‍රී ලංකාව: 119) අමතන්න.",
                      "මුලින්ම ආරක්ෂිත තැනකට යන්න: අසල්වැසියා, මිතුරෙකුගේ නිවස, හෝ මිනිසුන් සිටින තැනක්.",
                      "1300 (සමාජ සහාය, පැය 24) අමතන්න පුළුවන්. තුවාලවල ඡායාරූප සහ පණිවිඩ සාක්ෂි ලෙස තියාගන්න."],
                     "ඔබ දැන් ආරක්ෂිතද?"),
        "help": ("මම මෙතන ඉන්නවා. මොකද වෙන්නේ කියන්න.",
                 [f"දැන් අනතුරක් හෝ තුවාලයක් නම්: {EMS_TH} (වෛද්‍ය) · 191 (පොලිසිය)",
                  "මොකද වුණේ කියලා එක වාක්‍යයකින් ලියන්න.",
                  "පුළුවන් නම් වෙනත් අය ළඟට යන්න."],
                 "ඔබ දැන් කොහෙද, ළඟ කවුරුහරි ඉන්නවාද?"),
    },
    "fa": {
        "crisis": ("حرف شما را می‌شنوم و ممنون که گفتید.",
                   [f"در تایلند با {MENTAL_TH} (سلامت روان، ۲۴ ساعته) تماس بگیرید. اگر الان در خطر هستید، فوراً با {EMS_TH} تماس بگیرید.",
                    "تنها نمانید. به یک نفر که به او اعتماد دارید بگویید حالتان خوب نیست.",
                    "اگر بیرون از تایلند هستید، در findahelpline.com خط کمک پیدا کنید (ایران: 1480)."],
                   "آیا الان در امان هستید؟"),
        "medical": ("این یک وضعیت اورژانسی است — اول تماس بگیرید.",
                    [f"همین الان با {EMS_TH} تماس بگیرید (در ایران: 115) و آدرس و علائم را بگویید.",
                     "اگر نفس نمی‌کشد یا جواب نمی‌دهد: وسط قفسه سینه را محکم فشار دهید، دقیقه‌ای ۱۰۰ تا ۱۲۰ بار، طبق راهنمایی پشت تلفن.",
                     "آب یا غذا ندهید. بسته داروی مصرف‌شده را برای نشان دادن به پزشک نگه دارید."],
                    "الان کسی کنار بیمار هست؟"),
        "violence": ("این تقصیر شما نیست. شما حق دارید در امان باشید.",
                     ["اگر الان در خطر هستید با 191 (پلیس تایلند؛ در ایران: 110) تماس بگیرید.",
                      "اول به جای امن بروید: همسایه، خانه دوست، یا جای شلوغ.",
                      "می‌توانید با 1300 (کمک اجتماعی، ۲۴ ساعته) تماس بگیرید. عکس جراحت‌ها و پیام‌ها را به عنوان مدرک نگه دارید."],
                     "آیا الان در امان هستید؟"),
        "help": ("من اینجا هستم. بگویید چه اتفاقی افتاده.",
                 [f"اگر الان در خطر یا زخمی هستید: {EMS_TH} (پزشکی) · 191 (پلیس)",
                  "در یک جمله بنویسید چه شده.",
                  "اگر می‌توانید، نزدیک آدم‌های دیگر بروید."],
                 "الان کجا هستید و کسی با شما هست؟"),
    },
    "ar": {
        "crisis": ("أنا أسمعك، وشكرًا لأنك أخبرتني.",
                   [f"في تايلاند اتصل بـ {MENTAL_TH} (الصحة النفسية، 24 ساعة). إذا كنت في خطر الآن، اتصل فورًا بـ {EMS_TH}.",
                    "لا تبقَ وحدك. أخبر شخصًا تثق به أنك لست بخير.",
                    "خارج تايلاند ابحث عن خط مساعدة في findahelpline.com."],
                   "هل أنت في أمان الآن؟"),
        "medical": ("هذه حالة طارئة — اتصل أولًا.",
                    [f"اتصل الآن بـ {EMS_TH} (في تايلاند؛ أو رقم الطوارئ في بلدك مثل 112) وأخبرهم بالعنوان والأعراض.",
                     "إذا كان لا يتنفس أو لا يستجيب: اضغط بقوة في وسط الصدر 100–120 مرة في الدقيقة، واتبع تعليمات الموظف على الهاتف.",
                     "لا تعطه ماءً أو طعامًا، واحتفظ بعلبة الدواء الذي تناوله لتريها للطبيب."],
                    "هل يوجد أحد مع المريض الآن؟"),
        "disaster": ("حياتك أهم من كل شيء — الأشياء يمكن تعويضها.",
                     ["اتصل بـ 199 (الإطفاء في تايلاند؛ أو رقم الطوارئ في بلدك مثل 112 أو 998) وقل العنوان بوضوح.",
                      "إذا كان هناك دخان: انخفض قريبًا من الأرض وغطِّ أنفك بقطعة قماش مبللة. المس الباب قبل فتحه — إن كان ساخنًا فلا تفتحه.",
                      "إذا لم تستطع الخروج: أغلق الباب، وسدّ الفتحة بقماش مبلل، وقف عند النافذة ولوّح بضوء الهاتف."],
                     "أين أنت الآن، وهل معك أحد؟"),
        "violence": ("هذا ليس خطأك. من حقك أن تكون في أمان.",
                     ["إذا كنت في خطر الآن، اتصل بـ 191 (شرطة تايلاند؛ أو رقم الطوارئ في بلدك مثل 112).",
                      "اذهب أولًا إلى مكان آمن: جار، بيت صديق، أو مكان فيه ناس.",
                      "يمكنك الاتصال بـ 1300 (المساعدة الاجتماعية، 24 ساعة). احتفظ بصور الإصابات والرسائل كدليل."],
                     "هل أنت في أمان الآن؟"),
        "help": ("أنا هنا. أخبرني ماذا يحدث.",
                 [f"إذا كان هناك خطر أو إصابة الآن: {EMS_TH} (طبي) · 191 (شرطة)",
                  "اكتب في جملة واحدة ماذا حدث.",
                  "إن استطعت، اقترب من أشخاص آخرين."],
                 "أين أنت الآن، وهل معك أحد؟"),
    },
    "tr": {
        "crisis": ("Seni duyuyorum, anlattığın için teşekkür ederim.",
                   [f"Tayland'daysan {MENTAL_TH}'ü (ruh sağlığı, 24 saat) ara. Şu an tehlikedeysen hemen {EMS_TH}'u ara.",
                    "Yalnız kalma. Güvendiğin birine iyi olmadığını söyle.",
                    "Tayland dışındaysan findahelpline.com'dan yardım hattı bul (Türkiye: 112)."],
                   "Şu an güvende misin?"),
        "medical": ("Bu bir acil durum — önce ara.",
                    [f"Hemen {EMS_TH}'u ara (Türkiye'de: 112), adresi ve belirtileri söyle.",
                     "Nefes almıyorsa veya tepki vermiyorsa: göğsün ortasına dakikada 100–120 kez güçlüce bastır, telefondaki görevlinin talimatlarını izle.",
                     "Su ya da yiyecek verme. İçtiği ilacın kutusunu doktora göstermek için sakla."],
                    "Şu an hastanın yanında biri var mı?"),
        "disaster": ("Senin hayatın her şeyden önemli — eşyalar yerine konur.",
                     ["199'u ara (Tayland itfaiye; Türkiye'de: 112), adresi net söyle.",
                      "Duman varsa: olabildiğince yere eğil, burnunu ıslak bezle kapat. Açmadan önce kapıya dokun — sıcaksa açma.",
                      "Çıkamıyorsan: kapıyı kapat, aralığı ıslak bezle tıka, pencereye git ve telefon ışığıyla işaret ver."],
                     "Şu an neredesin, yanında biri var mı?"),
        "violence": ("Bu senin suçun değil. Güvende olmayı hak ediyorsun.",
                     ["Şu an tehlikedeysen 191'i (Tayland polisi; Türkiye'de: 112) ara.",
                      "Önce güvenli bir yere git: komşu, arkadaş evi ya da kalabalık bir yer.",
                      "1300'ü (sosyal yardım, 24 saat) arayabilirsin. Yaraların fotoğraflarını ve mesajları kanıt olarak sakla."],
                     "Şu an güvende misin?"),
        "help": ("Buradayım. Ne olduğunu anlat.",
                 [f"Şu an tehlike veya yaralanma varsa: {EMS_TH} (sağlık) · 191 (polis)",
                  "Ne olduğunu tek cümleyle yaz.",
                  "Mümkünse başka insanların yanına git."],
                 "Şu an neredesin, yanında biri var mı?"),
    },
}


# ── คำชวนไปทำงานต่างประเทศแบบกับดัก · ญาติถูกเรียกค่าไถ่ (core/knowledge_pack.py kp_job_lure · kp_ransom_family) ──
# เคสกระบี่ ธ.ค. 2569 ผู้เสียหายเป็นชาวบังกลาเทศ เมียนมา โรฮิงญา — ญาติและคนที่ถูกชวนมักอ่านภาษาไทย/อังกฤษไม่ได้
# เบอร์ในไทยก่อน (191 ตำรวจ · 1300 ช่วยเหลือสังคม) เพราะเส้นทางผ่านไทย · ข้อความเขียนโดย Claude ควรให้เจ้าของภาษาตรวจซ้ำ
_TRAP = {
    "my": {
        "job_lure": ("ဒီအလုပ်ကမ်းလှမ်းချက်မှာ လူကုန်ကူးခံရနိုင်တဲ့ လက္ခဏာတွေ ရှိပါတယ်။ ခဏရပ်ပြီး မသွားသေးပါနဲ့။",
                     ["တရားဝင်အလုပ်က ကိုယ်ပိုင် ပတ်စ်ပို့နဲ့ နယ်စပ်ဂိတ်ကနေ သွားရပါတယ်။ ညဘက် လှေနဲ့ ခိုးသွားခိုင်းတာ၊ ပတ်စ်ပို့ မလိုဘူးပြောတာ အန္တရာယ်ရှိပါတယ်။",
                      "ပတ်စ်ပို့ကို ဘယ်သူ့ကိုမှ အပ်မထားပါနဲ့။ ပွဲစားနာမည်၊ ဖုန်းနံပါတ်၊ စာတိုတွေကို ယုံကြည်ရတဲ့ မိသားစုဆီ ပို့ထားပါ။",
                      "ထိုင်းနိုင်ငံမှာ အန္တရာယ်ရှိရင် 191 (ရဲ) သို့မဟုတ် 1300 (၂၄ နာရီ လူမှုအကူအညီ) ကို ခေါ်ပါ။ မိသားစုက ကိုယ်စား တိုင်ကြားလို့ရပါတယ်။"],
                     "ဘယ်တော့ ထွက်ခိုင်းထားလဲ၊ မိသားစု သိပြီလား?"),
        "ransom_family": ("ဒါက အရေးကြီးပါတယ်။ ငွေမလွှဲသေးပါနဲ့။ အရင် တိုင်ကြားပါ။",
                          ["ထိုင်းမှာ 191 (ရဲ) သို့မဟုတ် 1300 (၂၄ နာရီ) ကို ခေါ်ပြီး ဘယ်သူ ဖမ်းခံထားရလဲ၊ ဘယ်နေရာလဲ၊ ဖုန်းဆက်တဲ့နံပါတ် ပြောပါ။ နိုင်ငံခြားမှာဆိုရင် သံရုံးကိုလည်း ဆက်သွယ်ပါ။",
                           "သူ့ကို ပုံမှန်ဖုန်းနံပါတ်နဲ့ တိုက်ရိုက် ဆက်ကြည့်ပါ။ ဘေးကင်းနေရင် ငွေလိမ်တာ ဖြစ်နိုင်ပါတယ်။",
                           "နံပါတ်၊ စာတို၊ ဗီဒီယို၊ ဘဏ်အကောင့်နံပါတ်တွေကို မဖျက်ဘဲ သက်သေအဖြစ် သိမ်းထားပါ။ ငွေပေးလည်း ပြန်လွှတ်မယ်လို့ အာမခံချက် မရှိပါ။"],
                          "အခု သူ့ကို တိုက်ရိုက် ဆက်သွယ်လို့ရလား?"),
    },
    "bn": {
        "job_lure": ("এই কাজের প্রস্তাবে মানব পাচারের ফাঁদের লক্ষণ আছে — এখনই যাবেন না, একটু থামুন।",
                     ["বৈধ বিদেশি চাকরিতে নিজের পাসপোর্ট নিয়ে সরকারি সীমান্ত চেকপোস্ট দিয়ে যেতে হয় — রাতে নৌকায় বা পাসপোর্ট ছাড়া যাওয়া বিপজ্জনক। বাংলাদেশে এজেন্সি বৈধ কিনা BMET-এ যাচাই করুন।",
                      "পাসপোর্ট কারও কাছে জমা রাখবেন না। দালালের নাম, ফোন নম্বর আর মেসেজ পরিবারের কাছে পাঠিয়ে রাখুন।",
                      "থাইল্যান্ডে বিপদে পড়লে 191 (পুলিশ) বা 1300 (সামাজিক সহায়তা, ২৪ ঘণ্টা) নম্বরে ফোন করুন; বাংলাদেশে 999। পরিবার আপনার হয়ে জানাতে পারে।"],
                     "কবে রওনা দিতে বলেছে, আর পরিবার কি জানে?"),
        "ransom_family": ("এটা গুরুতর — এখনই টাকা পাঠাবেন না, আগে পুলিশকে জানান।",
                          ["বাংলাদেশে 999, থাইল্যান্ডে 191 বা 1300 (২৪ ঘণ্টা) নম্বরে ফোন করে বলুন কে আটক, কোথায়, আর কোন নম্বর থেকে ফোন এসেছে। বিদেশে থাকলে সেই দেশের বাংলাদেশ দূতাবাসেও জানান।",
                           "তার নিজের নম্বরে সরাসরি ফোন করে দেখুন — নিরাপদ থাকলে এটা টাকা আদায়ের প্রতারণা হতে পারে।",
                           "নম্বর, মেসেজ, ভিডিও, বিকাশ বা ব্যাংক নম্বর মুছবেন না — প্রমাণ হিসেবে রাখুন। টাকা দিলেও ছাড়বে এমন নিশ্চয়তা নেই, আরও টাকা চাইতে পারে।"],
                          "এখন কি তার সঙ্গে সরাসরি যোগাযোগ করতে পারছেন?"),
    },
    "lo": {
        "job_lure": ("ວຽກນີ້ມີສັນຍານຂອງການຫຼອກລວງໄປຄ້າມະນຸດ — ກະລຸນາຢຸດກ່ອນ ຢ່າຟ້າວໄປ.",
                     ["ວຽກຕ່າງປະເທດທີ່ຖືກກົດໝາຍ ຕ້ອງເດີນທາງດ້ວຍໜັງສືຜ່ານແດນຂອງຕົນເອງ ຜ່ານດ່ານ — ບໍ່ແມ່ນຂ້າມເຮືອຕອນກາງຄືນ.",
                      "ຢ່າເອົາໜັງສືຜ່ານແດນໃຫ້ໃຜຮັກສາ. ສົ່ງຊື່ນາຍໜ້າ ເບີໂທ ແລະ ຂໍ້ຄວາມໃຫ້ຄອບຄົວເກັບໄວ້.",
                      "ຖ້າຢູ່ປະເທດໄທ ແລະ ມີອັນຕະລາຍ ໂທ 191 (ຕຳຫຼວດ) ຫຼື 1300 (ຊ່ວຍເຫຼືອສັງຄົມ 24 ຊົ່ວໂມງ). ຄອບຄົວແຈ້ງແທນໄດ້."],
                     "ເຂົາໃຫ້ອອກເດີນທາງເມື່ອໃດ ແລະ ຄອບຄົວຮູ້ແລ້ວບໍ?"),
        "ransom_family": ("ເລື່ອງນີ້ຮ້າຍແຮງ — ຢ່າຟ້າວໂອນເງິນ ແຈ້ງເຈົ້າໜ້າທີ່ກ່ອນ.",
                          ["ຢູ່ປະເທດໄທ ໂທ 191 ຫຼື 1300 (24 ຊົ່ວໂມງ) ບອກວ່າໃຜຖືກກັກຕົວ ຢູ່ໃສ ແລະ ເບີທີ່ໂທມາ. ຖ້າຢູ່ຕ່າງປະເທດ ຕິດຕໍ່ສະຖານທູດນຳ.",
                           "ລອງໂທຫາລາວໂດຍກົງທີ່ເບີເດີມ — ຖ້າລາວປອດໄພ ອາດເປັນການຫຼອກເອົາເງິນ.",
                           "ເກັບເບີ ຂໍ້ຄວາມ ວິດີໂອ ແລະ ເລກບັນຊີໄວ້ເປັນຫຼັກຖານ. ການໂອນເງິນບໍ່ຮັບປະກັນວ່າລາວຈະໄດ້ກັບມາ."],
                          "ຕອນນີ້ຕິດຕໍ່ລາວໂດຍກົງໄດ້ບໍ?"),
    },
    "km": {
        "job_lure": ("ការផ្តល់ការងារនេះមានសញ្ញានៃអន្ទាក់ជួញដូរមនុស្ស — សូមឈប់សិន កុំទាន់ទៅ។",
                     ["ការងារស្របច្បាប់នៅបរទេស ត្រូវធ្វើដំណើរដោយលិខិតឆ្លងដែនផ្ទាល់ខ្លួន តាមច្រកព្រំដែនផ្លូវការ — មិនមែនជិះទូក ឬឆ្លងព្រំដែនពេលយប់ទេ។",
                      "កុំប្រគល់លិខិតឆ្លងដែនឱ្យអ្នកណារក្សាទុក។ ផ្ញើឈ្មោះមេខ្យល់ លេខទូរស័ព្ទ និងសារ ទៅគ្រួសារទុក។",
                      "បើនៅប្រទេសថៃ ហើយមានគ្រោះថ្នាក់ ហៅ 191 (ប៉ូលិស) ឬ 1300 (ជំនួយសង្គម ២៤ម៉ោង)។ គ្រួសារអាចរាយការណ៍ជំនួសបាន។"],
                     "គេឱ្យចេញដំណើរពេលណា ហើយគ្រួសារដឹងហើយឬនៅ?"),
        "ransom_family": ("រឿងនេះធ្ងន់ធ្ងរ — កុំទាន់ផ្ញើលុយ សូមរាយការណ៍ជាមុនសិន។",
                          ["នៅថៃ ហៅ 191 ឬ 1300 (២៤ម៉ោង) ប្រាប់ថាអ្នកណាត្រូវគេឃុំ នៅឯណា និងលេខដែលហៅមក។ បើនៅបរទេស ទាក់ទងស្ថានទូតផងដែរ។",
                           "សាកល្បងទាក់ទងគាត់ផ្ទាល់តាមលេខធម្មតា — បើគាត់មានសុវត្ថិភាព វាអាចជាការបោកយកលុយ។",
                           "រក្សាលេខ សារ វីដេអូ និងលេខគណនី ទុកជាភស្តុតាង។ ការផ្ញើលុយមិនធានាថាគេនឹងដោះលែងទេ។"],
                          "ឥឡូវនេះ អាចទាក់ទងគាត់ផ្ទាល់បានទេ?"),
    },
}
# เวียดนาม อินโด ตากาล็อก จีน — ประเทศต้นทางใหญ่ของคนที่ถูกหลอกไปศูนย์หลอกลวง (UNODC · IOM · Interpol)
# คำที่แก๊งใช้จริง: "việc nhẹ lương cao" · "gaji fantastis, visa kunjungan" · "tourist visa, CSR" · "高薪 包吃包住 报销机票"
_TRAP.update({
    "vi": {
        "job_lure": ("Lời mời làm việc này có dấu hiệu của bẫy buôn người — hãy dừng lại, đừng vội đi.",
                     ["Việc làm hợp pháp ở nước ngoài phải đi bằng hộ chiếu của chính bạn, có visa lao động và qua cửa khẩu chính thức — không phải vượt biên hay đi đường tắt ban đêm.",
                      "Đừng giao hộ chiếu cho ai giữ. Gửi tên người môi giới, số điện thoại và tin nhắn cho người nhà giữ.",
                      "Nếu đang ở Thái Lan và gặp nguy hiểm, gọi 191 (cảnh sát) hoặc 1300 (hỗ trợ xã hội 24 giờ); ở Việt Nam gọi 113. Người nhà có thể báo thay."],
                     "Họ hẹn bạn khởi hành khi nào, và gia đình đã biết chưa?"),
        "ransom_family": ("Việc này rất nghiêm trọng — đừng chuyển tiền vội, hãy báo công an trước.",
                          ["Gọi 113 (Việt Nam) hoặc 191 / 1300 (Thái Lan, 24 giờ): nói ai đang bị giữ, ở đâu nếu biết, và số đã gọi đến. Nếu người thân ở nước ngoài, liên hệ thêm Đại sứ quán Việt Nam tại nước đó.",
                           "Thử gọi trực tiếp cho người thân bằng số quen thuộc — nếu họ an toàn, đây có thể là lừa đảo. Video và giọng nói có thể bị làm giả bằng AI.",
                           "Giữ lại số điện thoại, tin nhắn, video, số tài khoản làm bằng chứng. Chuyển tiền không bảo đảm người thân được thả, và có thể bị đòi thêm."],
                          "Bây giờ bạn có liên lạc trực tiếp được với người thân không?"),
    },
    "id": {
        "job_lure": ("Tawaran kerja ini punya tanda-tanda jebakan perdagangan orang — berhenti dulu, jangan berangkat dulu.",
                     ["Kerja resmi di luar negeri berangkat dengan paspor sendiri dan visa kerja lewat jalur resmi — bukan visa kunjungan, bukan lewat jalur tikus. Cek perusahaannya ke KemenP2MI (dulu BP2MI) sebelum berangkat.",
                      "Jangan serahkan paspor ke siapa pun. Kirim nama perekrut, nomor telepon, dan chat ke keluarga untuk disimpan.",
                      "Jika di Thailand dan dalam bahaya, telepon 191 (polisi) atau 1300 (bantuan sosial 24 jam); di Indonesia 110. Keluarga boleh melapor atas nama Anda."],
                     "Kapan Anda diminta berangkat, dan apakah keluarga sudah tahu?"),
        "ransom_family": ("Ini serius — jangan transfer uang dulu, laporkan ke polisi lebih dulu.",
                          ["Telepon 110 (Indonesia) atau 191 / 1300 (Thailand, 24 jam): sebutkan siapa yang ditahan, di mana jika tahu, dan nomor yang menelepon. Jika di luar negeri, hubungi juga KBRI di negara itu.",
                           "Coba hubungi langsung keluarga Anda di nomor biasanya — jika dia aman, ini kemungkinan penipuan. Video dan suara bisa dipalsukan dengan AI.",
                           "Simpan nomor, chat, video, dan nomor rekening sebagai bukti. Membayar tidak menjamin dia dilepas, dan bisa diminta lagi."],
                          "Apakah sekarang Anda bisa menghubunginya langsung?"),
    },
    "tl": {
        "job_lure": ("May palatandaan ng bitag ng human trafficking ang alok na trabahong ito — huminto muna, huwag munang umalis.",
                     ["Ang legal na trabaho sa abroad ay may sariling pasaporte at work visa, at dumaraan sa DMW — hindi tourist visa, at walang \"escort\" sa immigration.",
                      "Huwag ibigay ang pasaporte kaninuman. Ipadala sa pamilya ang pangalan ng recruiter, numero at mga chat.",
                      "Kung nasa Thailand at nasa panganib, tumawag sa 191 (pulis) o 1300 (tulong panlipunan, 24 oras); sa Pilipinas, 911. Puwedeng mag-report ang pamilya para sa iyo."],
                     "Kailan ka pinapaalis, at alam na ba ng pamilya mo?"),
        "ransom_family": ("Seryoso ito — huwag munang magpadala ng pera, i-report muna sa pulis.",
                          ["Tumawag sa 911 (Pilipinas) o 191 / 1300 (Thailand, 24 oras): sabihin kung sino ang hawak, saan kung alam, at ang numerong tumawag. Kung nasa abroad, tawagan din ang Philippine Embassy doon.",
                           "Subukang tawagan siya nang direkta sa karaniwan niyang numero — kung ligtas siya, scam ito. Puwedeng pekein ng AI ang video at boses.",
                           "Itago ang mga numero, chat, video at account number bilang ebidensya. Hindi garantiya ang pagbabayad na pakakawalan siya, at puwedeng humingi pa."],
                          "Matatawagan mo ba siya nang direkta ngayon?"),
    },
    "zh": {
        "job_lure": ("这份工作邀请有人口贩卖陷阱的迹象——请先停下，不要急着出发。",
                     ["正规的境外工作要用本人护照和工作签证，走正规口岸——不是偷渡，也不是用旅游签证出去打工。",
                      "不要把护照交给任何人保管。把中介的名字、电话和聊天记录发给家人保存。",
                      "如果在泰国遇到危险，拨打 191（警察）或 1300（社会援助，24小时）；在中国拨打 110。家人可以代为报警。"],
                     "他们让你什么时候出发？家人知道了吗？"),
        "ransom_family": ("这很严重——先不要转账，先报警。",
                          ["拨打 110（中国）或 191 / 1300（泰国，24小时）：说明谁被扣押、在哪里（如果知道）、以及打来的号码。如果人在国外，也请联系当地中国大使馆。",
                           "先用平时的号码直接联系他——如果他安全，这可能是诈骗。视频和声音都可能是 AI 伪造的。",
                           "保留号码、聊天记录、视频和收款账号作为证据。付钱不能保证放人，还可能被要求再付。"],
                          "现在能直接联系上他吗？"),
    },
})
for _lg, _kinds in _TRAP.items():
    if _lg in REPLY:
        REPLY[_lg].update(_kinds)
TRAP = _TRAP

_ID_JOB = re.compile(r"\b(?:lowongan|loker|gaji|kerja|tebusan|disekap|ditahan|paspor|kirim uang)\b", re.I)
_TL_JOB = re.compile(r"\b(?:trabaho|pasaporte|tubos|pakakawalan|palalayain|kapatid|anak ko|turista)\b", re.I)
_CJK = re.compile(r"[\u4e00-\u9fff]")


def trap_lang(text) -> str | None:
    """ภาษาของคำตอบเรื่องชวนงานแบบกับดัก/ค่าไถ่ญาติ (นอกจากไทย อังกฤษ) — ไม่มีคืน None"""
    t = str(text or "")
    a = asia_lang(t)
    if a in TRAP:
        return a
    if _CJK.search(t) and not re.search(r"[\u3040-\u30ff\uac00-\ud7af]", t):   # จีน (ไม่ใช่ญี่ปุ่น/เกาหลี)
        return "zh"
    if _TL_JOB.search(t):
        return "tl"
    if _ID_JOB.search(t):
        return "id"
    return None


def compose_asia(lang: str, kind: str, status: str, sign: str, footer: bool = True) -> str | None:
    """คำตอบเรื่องด่วนในภาษานั้น — ไม่มีภาษาหรือชนิดนี้คืน None ให้ใช้ทางเดิม"""
    r = REPLY.get(lang, {}).get(kind)
    if not r:
        return None
    opener, steps, ask = r
    body = "\n".join(f"{i + 1}) {s}" for i, s in enumerate(steps))
    tag = "\n· Answered from the system's equations — no AI used" if footer else ""
    return f"{opener}\n\n{status}\n\n{body}\n\n{ask}\n\n{sign}" + tag
