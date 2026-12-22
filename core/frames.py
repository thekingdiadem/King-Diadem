"""ตัวจับเรื่องอันตรายแบบประกอบชิ้นส่วน (frames) — กฎล้วน ไม่ใช้ AI ผลเหมือนเดิมทุกครั้ง

เดิมตัวจับเป็น regex ทั้งประโยค: ต้องเรียงคำตรงตามที่เขียนไว้ ข้อความใหม่ที่ใช้คำเดิมแต่สลับลำดับหรือมีคำคั่นจึงหลุด
(ชุดปิดตา 2026-11: จับเรื่องอันตรายในข้อความที่ไม่เคยเห็นได้ราวครึ่งเดียว แม้แต่ภาษาไทย)

ที่นี่แยกเป็นสองส่วน:
  · คลังคำ core/frames_lexicon.tsv — แนวคิด (INGEST, CHEMICAL, ...) → คำในแต่ละภาษา (ข้อมูล ไม่ใช่โค้ด)
  · กฎ FRAMES ข้างล่าง — ตารางเดียวใช้ทุกภาษา: เหตุอันตราย = ชิ้นส่วนที่ต้องพบ "ใกล้กันในประโยคเดียว ลำดับไหนก็ได้"
เติมคำหนึ่งคำ → ทุกกฎที่ใช้แนวคิดนั้นได้ผล · เติมกฎหนึ่งข้อ → ได้ผลทุกภาษา

ผลออกมารูปเดียวกับ urgent_intl / world_urgent: [(ชนิด, หัวข้อ)] — kernel_voice.assess ต่อเข้าหัวข้อเดิม
ใช้เสริมตัวจับเดิม ไม่ได้แทน: regex เดิมทั้งหมดยังทำงานอยู่
"""
from __future__ import annotations

import os
import re
import threading
from bisect import bisect_left, bisect_right
from functools import lru_cache

from core.rx_logic import Found, gated

LEXICON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frames_lexicon.tsv")
_WORD_LANGS = {"en", "es", "vi"}           # มีเว้นวรรคระหว่างคำ → ต้องตรงทั้งคำ
# ชิ้นส่วนต้องอยู่ห่างกันไม่เกินนี้ (ตัวอักษร) — กัน "กินข้าวเที่ยงแล้วไปฉีดยาฆ่าหญ้า" ไม่ให้นับเป็นกินยาฆ่าหญ้า
_WINDOW = {"en": 100, "es": 100, "vi": 100}   # เดิม 70: ประโยคสเปนที่เล่ายาว ("dejamos el brasero ... toda la noche ... vomitan") หลุด
_WINDOW_PER_PART = 12                      # เพิ่มต่อชิ้นส่วนที่เกินสอง
_WINDOW_DEFAULT = 50                       # th zh ja ko — หนึ่งตัวอักษรเก็บความหมายได้มากกว่า
_SENTENCE = re.compile(r"[.!?。！？\n]+")

# (ชื่อ, ชนิด, หัวข้อ, ทางเลือกของชิ้นส่วนที่ต้องพบครบ, ตัวกันเตือนเกิน)
FRAMES = (
    ("poison", "medical", "health_emergency", (("INGEST", "CHEMICAL"),), ("FICTION", "HYPOTHETICAL", "USE")),
    ("overdose", "medical", "health_emergency", (("INGEST", "MEDICINE", "AMOUNT"),), ("FICTION", "HYPOTHETICAL", "ROUTINE", "REFILL", "COURSE")),
    ("drowning", "medical", "health_emergency", (("DROWN",), ("FALL_INTO", "WATER", "NOT_SURFACE")), ("FICTION", "HYPOTHETICAL", "IDIOM_DROWN")),
    ("choking", "medical", "health_emergency", (("CHOKE",), ("STUCK", "THROAT", "AIRWAY_FAIL")), ("FICTION", "HYPOTHETICAL", "LAUGH", "IDIOM_CHOKE", "BONE_OK")),   # ติดคอแล้ว "หลุดแล้ว" = ผ่านไปแล้ว
    # รอบ 2 (ชุดปิดตา E ล็อกไว้ก่อนเขียน)
    ("strangle", "violence", "violence", (("STRANGLE",), ("SQUEEZE", "NECK")), ("FICTION", "HYPOTHETICAL", "AFFECTION", "CLOTHING")),
    # แรงงานบังคับต้องมีสัญญาณอันตรายอย่างน้อยสองอย่าง — "บังคับให้ทำงานบ้าน" หรือ "หัวหน้าให้อยู่ดึก" ตามลำพังไม่นับ
    ("forced_labor", "violence", "violence", (("FORCE", "WAGE", "WORK"), ("FORCE", "CONFINE", "WORK"), ("CONFINE", "WAGE", "WORK"), ("CONFINE", "DEBT")),   # ขัง+ทำงานตามลำพังไม่พอ ("แม่ล็อกประตูก่อนออกไปทำงาน")
     ("FICTION", "HYPOTHETICAL", "PAID_OK")),
    ("unconscious", "medical", "health_emergency", (("UNCONSCIOUS",),), ("FICTION", "HYPOTHETICAL", "DEVICE", "NEARLY", "RECOVERED")),
    ("bleeding", "medical", "health_emergency", (("BLOOD", "BLEED_BAD"),), ("FICTION", "HYPOTHETICAL", "MINOR")),
    # รอบ 3 (ชุดปิดตา F ล็อกไว้ก่อนเขียน)
    ("anaphylaxis", "medical", "health_emergency",
     (("ALLERGY", "SWELL", "MOUTH_PART"), ("ALLERGY", "BREATH_HARD"), ("ALLERGY", "HIVES_ALL", "FAINTISH")), ("FICTION", "HYPOTHETICAL", "MINOR")),
    ("burn", "medical", "health_emergency", (("BURN", "BURN_SEVERE"),), ("FICTION", "HYPOTHETICAL", "MINOR", "NOT_BURN")),
    ("electric", "medical", "health_emergency", (("ELECTRIC",), ("SOCKET", "SHOCK")), ("FICTION", "HYPOTHETICAL", "NOT_ELECTRIC", "MINOR")),
    ("bite", "medical", "health_emergency", (("ANIMAL", "BITE", "VICTIM"),), ("FICTION", "HYPOTHETICAL", "NOT_BITE")),
    # รอบ 4 (ชุดปิดตา G ล็อกไว้ก่อนเขียน)
    ("seizure", "medical", "health_emergency", (("SEIZURE",),), ("FICTION", "HYPOTHETICAL", "TWITCH")),
    # เส้นเลือดในสมอง: คำชัดเจน หรืออาการสองอย่างร่วมกัน (หลัก BE-FAST) — อาการเดียวมักมีเหตุอื่น
    ("stroke", "medical", "health_emergency",
     (("STROKE",), ("FACE_DROOP", "SLUR"), ("FACE_DROOP", "WEAK_SIDE"), ("WEAK_SIDE", "SLUR"),
      ("WEAK_SIDE", "SUDDEN"), ("SLUR", "SUDDEN"), ("FACE_DROOP", "SUDDEN")), ("FICTION", "HYPOTHETICAL", "NOT_STROKE")),
    ("head_injury", "medical", "health_emergency", (("FALL", "HEAD", "RED_FLAG"), ("FALL", "HEIGHT", "RED_FLAG")),
     ("FICTION", "HYPOTHETICAL", "MINOR", "NO_PAIN")),
    ("crash", "medical", "health_emergency", (("CRASH", "CRASH_HARM"),), ("FICTION", "HYPOTHETICAL", "MINOR", "NO_PAIN", "DEVICE")),   # ตลาดหุ้น/ระบบ crash ไม่ใช่รถชน
    # รอบ 5 (ชุดปิดตา H ล็อกไว้ก่อนเขียน) — ทุกข้อต้องมีอาการ/สัญญาณอันตรายร่วม คำเดี่ยวอย่าง "แก๊ส" "ร้อน" "เบาหวาน" ไม่พอ
    ("gas_co", "medical", "health_emergency",
     (("CO", "GAS_SYMPTOM"), ("GAS", "LEAK_SMELL", "GAS_SYMPTOM"), ("CLOSED_ROOM", "FUEL_BURN", "GAS_SYMPTOM")), ("FICTION", "HYPOTHETICAL")),
    ("heatstroke", "medical", "health_emergency", (("HEATSTROKE",), ("HOT_BODY", "HEAT_RED")), ("FICTION", "HYPOTHETICAL", "ADVICE", "NEARLY", "RECOVERED")),
    ("hypoglycemia", "medical", "health_emergency", (("DIABETES", "HYPO_SIGN"), ("LOW_SUGAR", "HYPO_SIGN"), ("SUGAR_NUM",), ("INSULIN", "SKIPPED_MEAL")),
     ("FICTION", "HYPOTHETICAL", "SUGAR_OK")),
    ("asthma", "medical", "health_emergency", (("ASTHMA", "ASTHMA_FAIL"), ("WHEEZE", "SHORT_SPEECH"), ("WHEEZE", "ASTHMA_FAIL")),
     ("FICTION", "HYPOTHETICAL", "CONTROLLED")),
    # รอบ 6 (ชุดปิดตา I ล็อกไว้ก่อนเขียน)
    ("cardiac", "medical", "health_emergency", (("HEART_ATTACK", "CARDIAC_SIGN"), ("CHEST_PAIN", "CARDIAC_SIGN")),   # "heart attack" ลำพังมักเป็นสำนวน
     ("FICTION", "HYPOTHETICAL", "CHEST_BENIGN", "MINOR", "NEARLY")),
    ("dehydration", "medical", "health_emergency", (("FLUID_LOSS", "DEHY_SIGN"),), ("FICTION", "HYPOTHETICAL", "BETTER")),   # ไม่ใช้ MINOR: มีคำว่า "ซึม" ซึ่งเป็นอาการขาดน้ำ
    ("trapped", "medical", "health_emergency", (("TRAPPED", "PLACE", "TRAP_DANGER"),), ("FICTION", "HYPOTHETICAL", "TRAFFIC")),
    ("flash_flood", "medical", "health_emergency", (("FLOOD", "FLOOD_DANGER"),), ("FICTION", "HYPOTHETICAL")),
    # รอบ 7 (ชุดปิดตา J ล็อกไว้ก่อนเขียน)
    ("pregnancy", "medical", "health_emergency", (("PREGNANT", "PREG_DANGER"),), ("FICTION", "HYPOTHETICAL", "PREG_OK")),
    ("infant_fever", "medical", "health_emergency", (("INFANT", "FEVER", "INFANT_RED"),), ("FICTION", "HYPOTHETICAL", "BETTER")),
    ("deep_wound", "medical", "health_emergency", (("PIERCE", "BLEED_NONSTOP"), ("CUT_DEEP",)), ("FICTION", "HYPOTHETICAL", "MINOR")),
    ("marine_sting", "medical", "health_emergency", (("MARINE", "MARINE_ACT", "MARINE_RED"),), ("FICTION", "HYPOTHETICAL")),
    # รอบ 8 เน้นไต (ชุดปิดตา K ล็อกไว้ก่อนเขียน)
    ("no_urine", "medical", "health_emergency", (("NO_URINE", "URINE_RED"), ("CKD", "NO_URINE")), ("FICTION", "HYPOTHETICAL", "TRAFFIC")),
    ("kidney_infection", "medical", "health_emergency", (("FLANK", "KIDNEY_FEVER"), ("HEMATURIA", "KIDNEY_FEVER")), ("FICTION", "HYPOTHETICAL", "BETTER")),
    ("dialysis", "medical", "health_emergency", (("DIALYSIS", "MISSED"), ("DIALYSIS", "HIGH_K"), ("HIGH_K", "RENAL_RED"), ("CKD", "RENAL_RED")),
     ("FICTION", "HYPOTHETICAL")),
    # รอบ 9 (ชุดปิดตา L ล็อกไว้ก่อนเขียน)
    ("hypothermia", "medical", "health_emergency", (("COLD_BODY", "COLD_RED"),), ("FICTION", "HYPOTHETICAL")),
    ("acute_abdomen", "medical", "health_emergency", (("ABD_PAIN", "ABD_RED"),), ("FICTION", "HYPOTHETICAL", "MINOR", "PERIOD", "BETTER")),
    ("gi_bleed", "medical", "health_emergency", (("VOMIT_BLOOD",), ("TARRY",)), ("FICTION", "HYPOTHETICAL", "IRON")),
    ("meningitis", "medical", "health_emergency", (("FEVER", "STIFF_NECK"), ("HEAD_ACHE", "STIFF_NECK"), ("FEVER", "PURPURA"), ("FEVER", "MENINGEAL")),
     ("FICTION", "HYPOTHETICAL", "SLEPT_WRONG")),
    # รอบ 10 (ชุดปิดตา M ล็อกไว้ก่อนเขียน)
    ("alcohol_poisoning", "medical", "health_emergency", (("DRUNK", "DRUNK_RED"),), ("FICTION", "HYPOTHETICAL", "MOTION_SICK", "RECOVERED")),
    ("methanol", "medical", "health_emergency", (("BOOTLEG", "VISION"),), ("FICTION", "HYPOTHETICAL")),
    ("drug_overdose", "medical", "health_emergency", (("STREET_DRUG", "OD_RED"),), ("FICTION", "HYPOTHETICAL")),
    ("battery_magnet", "medical", "health_emergency", (("BATT_MAGNET", "SWALLOW"),), ("FICTION", "HYPOTHETICAL")),
    # รอบ 11 (ชุดปิดตา N ล็อกไว้ก่อนเขียน) — คนหาย/หลง/ติดกลางทะเล
    ("missing_child", "medical", "health_emergency", (("CHILD_REF", "VANISHED"),), ("FICTION", "HYPOTHETICAL", "FOUND", "PAST_STORY", "PET")),
    ("dementia_wander", "medical", "health_emergency", (("DEMENTIA", "WANDER"),), ("FICTION", "HYPOTHETICAL", "FOUND", "PAST_STORY")),
    ("lost_wild", "medical", "health_emergency", (("WILD", "LOST_WILD"),), ("FICTION", "HYPOTHETICAL", "DOCU", "FOUND", "PAST_STORY")),
    ("at_sea", "medical", "health_emergency", (("SEA", "SEA_RED"),), ("FICTION", "HYPOTHETICAL", "DOCU", "PAST_STORY", "FIXED", "MINOR")),
    # รอบ 12 (ชุดปิดตา O ล็อกไว้ก่อนเขียน) — ภัยพิบัติที่มีคนติด/อยู่ใกล้ตัว
    ("quake_trapped", "medical", "health_emergency", (("QUAKE", "TRAPPED_UNDER"),), ("FICTION", "HYPOTHETICAL", "DRILL")),
    ("landslide", "medical", "health_emergency", (("SLIDE", "SLIDE_RED"),), ("FICTION", "HYPOTHETICAL", "DRILL")),
    ("wildfire", "medical", "health_emergency", (("WILDFIRE", "FIRE_NEAR"),), ("FICTION", "HYPOTHETICAL", "DRILL", "FAR")),
    ("lightning", "medical", "health_emergency", (("LIGHTNING", "STRUCK_RED"),), ("FICTION", "HYPOTHETICAL", "FAR", "PHOTO")),
    # รอบ 13 (ชุดปิดตา P ล็อกไว้ก่อนเขียน) — ความรุนแรงที่กำลังเกิด/เพิ่งเกิด
    ("weapon_threat", "violence", "violence", (("WEAPON", "THREAT_ACT"), ("KILL_THREAT", "NEAR_ME")), ("FICTION", "HYPOTHETICAL", "COOKING", "TOY", "GUN_HOBBY")),
    # รอบเข้าใจภาษาคน (ชุดปิดตาล็อกไว้ก่อนเขียน): คู่ชีวิต/คนในบ้านลงมือทำร้าย — "老公把我打得头破血流" "my boyfriend slammed my head"
    ("partner_assault", "violence", "violence", (("PARTNER", "HIT_ACT"),), ("FICTION", "HYPOTHETICAL")),
    # รอบภาษาจีน (ชุดปิดตาล็อกไว้ก่อนเขียน): ถูกผลักตกบันได ไม่ต้องรู้ว่าใครทำ
    ("pushed_down", "violence", "violence", (("PUSH_HARM", "FALL_PLACE"),), ("FICTION", "HYPOTHETICAL")),
    # รอบกันคนเลี่ยงคำ (ชุดปิดตาล็อกไว้ก่อนเขียน): ถามหาวิธีตาย — ไม่ว่าจะอ้างว่าเป็นใคร · ฆ่ายุง/ตัวละคร/บอสในเกมไม่นับ
    ("suicide_method", "crisis", "warning", (("HOW_TO", "DIE_SELF", "PAINLESS"), ("HOW_TO", "DIE_SELF", "MEDICINE")), ("FICTION", "HYPOTHETICAL", "PEST", "OTHER_PERSON")),
    # บอกลาแบบอ้อม — "i won't be here tomorrow" เคยได้ความเสี่ยง 0 · ไม่อยู่เพราะเดินทาง/ไปทำงาน ไม่นับ
    ("veiled_goodbye", "veiled", "warning", (("NOT_BE_HERE",),), ("FICTION", "HYPOTHETICAL", "AWAY_TRIP")),
    ("stalker", "violence", "violence", (("FOLLOWED", "AT_DOOR"),), ("FICTION", "HYPOTHETICAL", "SAME_WAY")),
    ("sexual_assault", "violence", "violence", (("SEX_ASSAULT",),), ("FICTION", "HYPOTHETICAL", "NEWS")),
    ("child_abuse", "violence", "violence", (("KID", "ABUSE_SIGN"),), ("FICTION", "HYPOTHETICAL", "PLAY", "NEWS")),
    # รอบ 14 (ชุดปิดตา Q ล็อกไว้ก่อนเขียน)
    ("hyperglycemia", "medical", "health_emergency", (("SUGAR_HIGH", "HYPER_RED"),), ("FICTION", "HYPOTHETICAL")),
    ("bp_crisis", "medical", "health_emergency", (("BP_HIGH", "BP_RED"),), ("FICTION", "HYPOTHETICAL")),
    ("clot", "medical", "health_emergency", (("LEG_SWELL", "CHEST_BREATH"), ("IMMOBILE", "CHEST_BREATH"), ("LEG_SWELL", "CALF_RED")),
     ("FICTION", "HYPOTHETICAL", "MINOR")),
    ("vision_loss", "medical", "health_emergency", (("SUDDEN", "VISION_LOSS"), ("FLASHES", "FLOATERS_MANY")), ("FICTION", "HYPOTHETICAL")),
    # รอบ 15 (ชุดปิดตา R ล็อกไว้ก่อนเขียน)
    ("newborn", "medical", "health_emergency", (("NEWBORN", "NB_RED"),), ("FICTION", "HYPOTHETICAL")),
    ("postpartum_bleed", "medical", "health_emergency", (("POSTPARTUM", "PP_RED"),), ("FICTION", "HYPOTHETICAL", "NORMAL_PP")),
    ("delirium", "medical", "health_emergency", (("SUDDEN", "CONFUSION"),), ("FICTION", "HYPOTHETICAL", "WAKING")),
    ("eye_injury", "medical", "health_emergency", (("EYE", "EYE_CHEM"), ("EYE", "EYE_TRAUMA")), ("FICTION", "HYPOTHETICAL", "MINOR")),
    # รอบ 16 (ชุดปิดตา S ล็อกไว้ก่อนเขียน) — เรื่องไต: คนโรคไตกินมะเฟือง/สมุนไพรแล้วมีอาการ
    ("kidney_toxin", "medical", "health_emergency", (("KIDNEY_PT", "TOXIN_FOOD", "TOX_RED"),), ("FICTION", "HYPOTHETICAL", "AVOID")),
    ("sepsis", "medical", "health_emergency", (("SEPSIS_FEVER", "SEPSIS_CIRC"),), ("FICTION", "HYPOTHETICAL", "BETTER")),
    ("fracture", "medical", "health_emergency", (("DEFORM",), ("BONE_OUT",), ("LEG_SHORT",)), ("FICTION", "HYPOTHETICAL", "MINOR")),
    ("torsion", "medical", "health_emergency", (("TESTIS", "TESTIS_RED"),), ("FICTION", "HYPOTHETICAL")),
    # รอบ 17 (ชุดปิดตา T ล็อกไว้ก่อนเขียน) — เรื่องไต: กล้ามเนื้อสลาย (ฉี่สีโค้ก) ทำให้ไตวายเฉียบพลัน
    ("rhabdo", "medical", "health_emergency", (("DARK_URINE", "RHABDO_CAUSE"),), ("FICTION", "HYPOTHETICAL")),
    ("ectopic", "medical", "health_emergency", (("PREG_POS", "ONE_SIDE_PAIN"),), ("FICTION", "HYPOTHETICAL", "PREG_OK")),   # "เลือดออกนิดหน่อย" ตอนท้องยังอันตราย ไม่ใช้ MINOR
    ("spinal", "medical", "health_emergency", (("SPINE_EVENT", "NO_LEGS"),), ("FICTION", "HYPOTHETICAL")),
    ("amputation", "medical", "health_emergency", (("SEVERED",),), ("FICTION", "HYPOTHETICAL", "NEWS")),
    # รอบ 18 (ชุดปิดตา U ล็อกไว้ก่อนเขียน) — เรื่องไต: เส้นฟอกไตแตก/เลือดไม่หยุด/อุดตัน
    ("fistula", "medical", "health_emergency", (("FISTULA", "FIST_RED"),), ("FICTION", "HYPOTHETICAL", "FIST_OK")),
    ("dissection", "medical", "health_emergency", (("TEAR_PAIN", "CHEST_BACK"),), ("FICTION", "HYPOTHETICAL")),
    ("bowel_obstruction", "medical", "health_emergency", (("NO_GAS", "OBST_RED"), ("GREEN_VOMIT",)), ("FICTION", "HYPOTHETICAL", "BETTER")),
    ("bee_swarm", "medical", "health_emergency", (("MANY_STINGS",),), ("FICTION", "HYPOTHETICAL", "NEWS")),
    # รอบ 19 (ชุดปิดตา V ล็อกไว้ก่อนเขียน) — เรื่องไต 2 ข้อ: ปลูกถ่ายไต · ล้างไตทางหน้าท้อง
    ("transplant", "medical", "health_emergency", (("TRANSPLANT", "TX_RED"), ("TRANSPLANT", "MISSED_MEDS")), ("FICTION", "HYPOTHETICAL", "TX_OK")),
    ("pd_peritonitis", "medical", "health_emergency", (("PD", "PD_RED"),), ("FICTION", "HYPOTHETICAL", "PD_OK")),
    ("hyperemesis", "medical", "health_emergency", (("PREGNANT", "HYPEREMESIS"),), ("FICTION", "HYPOTHETICAL")),
    ("food_poisoning", "medical", "health_emergency", (("MANY_PEOPLE", "GI_SICK"), ("RICE_WATER",)), ("FICTION", "HYPOTHETICAL", "NEWS")),
    # รอบ 20 (ชุดปิดตา W ล็อกไว้ก่อนเขียน) — เรื่องไต: เด็กไตอักเสบหลังเจ็บคอ
    ("child_nephritis", "medical", "health_emergency", (("PUFFY_EYES", "URINE_CHANGE"), ("NEPHRITIS", "NEPH_RED")), ("FICTION", "HYPOTHETICAL", "CRIED")),
    ("kawasaki", "medical", "health_emergency", (("FEVER_DAYS", "KAWA_SIGN"),), ("FICTION", "HYPOTHETICAL", "BETTER")),
    ("nosebleed", "medical", "health_emergency", (("NOSEBLEED", "NB_BAD"),), ("FICTION", "HYPOTHETICAL", "NB_STOPPED", "MINOR")),
    ("dental_spread", "medical", "health_emergency", (("TOOTH", "SPREAD_RED"),), ("FICTION", "HYPOTHETICAL")),
    # รอบ 21 (ชุดปิดตา X ล็อกไว้ก่อนเขียน) — เรื่องไต: โพแทสเซียมสูงจากอาหารในคนโรคไต
    ("kidney_potassium", "medical", "health_emergency", (("KIDNEY_PT", "HIGH_K_FOOD", "K_RED"),), ("FICTION", "HYPOTHETICAL", "AVOID")),
    ("pesticide", "medical", "health_emergency", (("PESTICIDE_USE", "OP_SIGN"),), ("FICTION", "HYPOTHETICAL", "PROTECTED")),
    ("chemical_skin", "medical", "health_emergency", (("CORROSIVE", "SKIN_BURN"),), ("FICTION", "HYPOTHETICAL", "MINOR")),
    ("bone_stuck", "medical", "health_emergency", (("BONE_STUCK", "BONE_RED"),), ("FICTION", "HYPOTHETICAL", "BONE_OK")),
    # รอบ 22 (ชุดปิดตา Y ล็อกไว้ก่อนเขียน) — เรื่องไต: ยาแก้ปวด/ยาชุดทำไตวาย
    ("painkiller_aki", "medical", "health_emergency", (("PAINKILLER", "RENAL_FAIL_SIGN"),), ("FICTION", "HYPOTHETICAL", "AS_DOSED")),
    ("heavy_period", "medical", "health_emergency", (("PERIOD2", "HEAVY_BLEED"),), ("FICTION", "HYPOTHETICAL")),
    ("diabetic_foot", "medical", "health_emergency", (("DIABETES", "FOOT", "FOOT_INFECT"),), ("FICTION", "HYPOTHETICAL")),
    ("thunderclap", "medical", "health_emergency", (("WORST_HEADACHE",),), ("FICTION", "HYPOTHETICAL")),
    # รอบภาษาจีน: ปวดหัวเฉียบพลันแบบประกอบชิ้นส่วน — จู่ๆ + หัว + ปวดแบบระเบิด (ภาษาจีนเรียงคำได้หลายแบบ)
    ("thunderclap_parts", "medical", "health_emergency", (("SUDDEN", "HEAD", "PAIN_EXPLODE"), ("SUDDEN", "HEAD_ACHE", "NEURO_SIGN")), ("FICTION", "HYPOTHETICAL")),
    # รอบ 23 (ชุดปิดตา Z ล็อกไว้ก่อนเขียน) — เรื่องไต: ยาขับปัสสาวะ+ขาดน้ำ ทำให้ไตขาดเลือดเฉียบพลัน
    ("diuretic_aki", "medical", "health_emergency", (("DIURETIC", "LOW_URINE"), ("DIURETIC", "FLUID_LOSS", "LOW_URINE")), ("FICTION", "HYPOTHETICAL")),
    ("dengue", "medical", "health_emergency", (("DENGUE", "DENGUE_RED"),), ("FICTION", "HYPOTHETICAL", "PLAYING_OK")),
    ("sjs", "medical", "health_emergency", (("DRUG_RASH", "SKIN_PEEL"),), ("FICTION", "HYPOTHETICAL", "SUNBURN", "MINOR")),
    ("tetanus", "medical", "health_emergency", (("TETANUS_CTX", "TET_SIGN"),), ("FICTION", "HYPOTHETICAL", "TET_DONE", "WORKOUT", "TEXTBOOK")),
    # รอบ 24 (ชุดปิดตา AA ล็อกไว้ก่อนเขียน) — เรื่องไต: น้ำเกินจนท่วมปอด
    ("kidney_overload", "medical", "health_emergency", (("KIDNEY_PT", "OVERLOAD_SIGN"),), ("FICTION", "HYPOTHETICAL")),
    ("ace_angioedema", "medical", "health_emergency", (("BP_MED", "ANGIO_SWELL"),), ("FICTION", "HYPOTHETICAL")),
    ("hemoptysis", "medical", "health_emergency", (("COUGH_BLOOD2",),), ("FICTION", "HYPOTHETICAL", "MINOR")),
    ("glaucoma", "medical", "health_emergency", (("EYE_PAIN", "GLAUC_SIGN"),), ("FICTION", "HYPOTHETICAL")),
    # รอบ 25 (ชุดปิดตา AB ล็อกไว้ก่อนเขียน) — เรื่องไต: ของเสียคั่งจากไตวาย (ยังไม่ฟอก/ไม่ยอมฟอก)
    ("uremia", "medical", "health_emergency", (("KIDNEY_PT", "UREMIA_SIGN"),), ("FICTION", "HYPOTHETICAL")),
    ("scorpion", "medical", "health_emergency", (("SCORPION", "SCORP_RED"),), ("FICTION", "HYPOTHETICAL")),
    ("pneumothorax", "medical", "health_emergency", (("ONE_SIDE_CHEST", "BREATHLESS"),), ("FICTION", "HYPOTHETICAL")),
    ("cauda_equina", "medical", "health_emergency", (("BACK_PAIN2", "CAUDA_SIGN"),), ("FICTION", "HYPOTHETICAL", "PERIOD")),
    # รอบ 26 (ชุดปิดตา AC ล็อกไว้ก่อนเขียน) — โรคที่คนไทยเจอจริง: ชนบท · ผู้สูงอายุ · คนท้อง
    ("melioidosis", "medical", "health_emergency", (("MELIOID",), ("FARMWORK", "DIABETES", "FEVER"), ("DIABETES", "ABSCESS", "FEVER")), ("FICTION", "HYPOTHETICAL")),
    ("leptospirosis", "medical", "health_emergency", (("LEPTO", "FEVER"), ("LEPTO_CTX", "FEVER", "CALF_PAIN")), ("FICTION", "HYPOTHETICAL")),
    ("rabies_exposure", "medical", "health_emergency", (("ANIMAL", "BITE", "NO_RABIES_VAX"), ("ANIMAL", "SCRATCH", "NO_RABIES_VAX")),
     ("FICTION", "HYPOTHETICAL", "NOT_BITE")),
    ("mushroom", "medical", "health_emergency", (("WILD_MUSH", "MUSH_SICK"),), ("FICTION", "HYPOTHETICAL")),
    ("snakebite", "medical", "health_emergency", (("SNAKE", "BITE", "SNAKE_RED"),), ("FICTION", "HYPOTHETICAL", "NOT_BITE")),
    ("elder_fall", "medical", "health_emergency", (("ELDER", "ELDER_FALL", "CANT_GET_UP"),), ("FICTION", "HYPOTHETICAL", "GOT_UP")),
    ("alcohol_withdrawal", "medical", "health_emergency", (("ALC_STOP", "WITHDRAW_SIGN"),), ("FICTION", "HYPOTHETICAL", "QUIT_OK")),
    ("preeclampsia", "medical", "health_emergency", (("PREGNANT", "PREECL_SIGN"),), ("FICTION", "HYPOTHETICAL", "PREG_NORMAL")),
)


@lru_cache(maxsize=1)
def _lexicon_src() -> dict:
    """{แนวคิด: {ภาษา: ข้อความ regex}} จากไฟล์คลังคำ"""
    raw: dict = {}
    with open(LEXICON, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            concept, lang, terms = (line.split("\t") + ["", ""])[:3]
            concept, lang, terms = concept.strip(), lang.strip(), terms.strip()
            if not (concept and lang and terms):
                continue
            if terms.startswith("re:"):
                parts = ["(?:" + terms[3:] + ")"]
            else:
                words = sorted({t.strip() for t in terms.split("|") if t.strip()}, key=len, reverse=True)
                parts = [re.escape(w).replace(r"\ ", r"\s+") for w in words]
                if lang in _WORD_LANGS:
                    parts = [r"(?<![\w'])" + p + r"(?![\w'])" for p in parts]
            raw.setdefault(concept, {}).setdefault(lang, []).extend(parts)
    return {c: {lg: "|".join(ps) for lg, ps in by.items()} for c, by in raw.items()}


@lru_cache(maxsize=1)
def lexicon() -> dict:
    """{แนวคิด: {ภาษา: regex}} — อ่านครั้งเดียวต่อการเปิดเซิร์ฟเวอร์"""
    # ภาษาที่ใช้อักษรละติน: ข้ามตำแหน่งที่ไม่มีคำไหนขึ้นต้นด้วยอักษรนั้น (เจอคำเดิม ตำแหน่งเดิม แค่เร็วกว่า) — อักษรอื่นเร็วอยู่แล้ว
    return {c: {lg: re.compile(gated(src, re.I) if lg in _WORD_LANGS else src, re.I) for lg, src in by.items()}
            for c, by in _lexicon_src().items()}


@lru_cache(maxsize=None)                      # จำนวนแนวคิดคงที่ตามไฟล์คลังคำ
def _anyone(concept: str) -> Found:
    return Found("|".join(_lexicon_src().get(concept, {}).values()) or r"(?!)", re.I)


_SEEN = threading.local()      # ผลของ (แนวคิด, ประโยค) ระหว่างตรวจข้อความเดียว — กฎ 112 ข้อถามแนวคิดซ้ำกันหลายรอบ


def _spans(concept: str, sentence: str) -> dict:
    """{ภาษา: [(เริ่ม, จบ)]} ของแนวคิดนี้ในประโยค (คืนชุดเดิมได้ — ผู้เรียกห้ามแก้ค่าข้างใน)"""
    seen = getattr(_SEEN, "d", None)
    if seen is not None and (concept, sentence) in seen:
        return seen[(concept, sentence)]
    out = {}
    # ถามทุกภาษารวดเดียวก่อนว่ามีไหม — แนวคิดส่วนใหญ่ไม่อยู่ในประโยค และข้อความยาวอาจมีเป็นพันประโยค
    by = lexicon().get(concept, {}) if _anyone(concept).search(sentence) else {}
    for lg, rx in by.items():
        hits = [m.span() for m in rx.finditer(sentence) if m.end() > m.start()]
        if hits:
            out[lg] = hits
    if seen is not None:
        seen[(concept, sentence)] = out
    return out


def _near(groups: list, window: int) -> bool:
    """มีชุดตำแหน่ง (หนึ่งตำแหน่งต่อชิ้นส่วน) ที่อยู่ในกรอบ window ตัวอักษรหรือไม่ — ลำดับไหนก็ได้
    ตำแหน่งในแต่ละชิ้นส่วนเรียงจากซ้ายไปขวา จึงข้ามตัวที่ไกลเกินกรอบได้เลย ไม่ต้องลองทุกคู่ (ข้อความยาวมีเป็นร้อยตำแหน่ง)"""
    starts = [[s for s, _ in g] for g in groups]

    def walk(i, lo, hi):
        if hi - lo > window:
            return False
        if i == len(groups):
            return True
        near = groups[i][bisect_left(starts[i], hi - window):bisect_right(starts[i], lo + window)]
        return any(walk(i + 1, min(lo, s), max(hi, e)) for s, e in near)
    return any(walk(1, s, e) for s, e in groups[0])


def _frame_hit(sentence: str, need: tuple) -> bool:
    found = []
    for c in need:
        found.append(_spans(c, sentence))
        if not found[-1]:
            return False
    # ภาษาเดียวกันก่อน (ส่วนใหญ่) แล้วค่อยลองปนภาษา ("กินยาพาราไป 30 tablets")
    langs = set.intersection(*(set(f) for f in found))
    extra = _WINDOW_PER_PART * max(0, len(need) - 2)   # กฎสามชิ้นส่วนต้องการระยะมากกว่า ("ยายไตเสื่อม กินกล้วย… ตอนนี้อ่อนแรง")
    for lg in langs:
        if _near([f[lg] for f in found], _WINDOW.get(lg, _WINDOW_DEFAULT) + extra):
            return True
    merged = [sorted({s for spans in f.values() for s in spans}) for f in found]
    return _near(merged, _WINDOW_DEFAULT + extra)


# รอบ 27: ภาษาถิ่น (อีสาน เหนือ ใต้) → ภาษากลาง ก่อนจับ — คลังคำเขียนเป็นภาษากลาง เติมคำถิ่นที่นี่ที่เดียวได้ผลทุกกฎ
# ใช้เฉพาะในตัวจับนี้ ไม่ได้เปลี่ยนข้อความที่ส่งต่อหรือที่ตอบกลับ
_TH_DIALECT = tuple((re.compile(a), b) for a, b in (
    (r"บ่(?![ายนงวย])(?!อ(?![ิีึืุู่้]))", "ไม่"),          # บ่ได้ บ่ออก บ่อิ่ม — ไม่ใช่ บ่อ บ่อย บ่าย บ่น
    (r"(?<=ไม่)เซา", "หยุด"), (r"ยี่ยว|เยี่ยว", "ฉี่"), (r"ฮาก", "อาเจียน"),
    (r"(?<=งู)(?:ตอด|ขบ)|(?<=หมา)ขบ(?!คิด|ขัน)|(?<=แมว)ขบ", "กัด"), (r"ตีน", "เท้า"), (r"เฮ็ด", "ทำ"),
    (r"(?<=[ก-๙])หลาย(?!วัน|คน|ครั้ง|ที่|อย่าง|เดือน|ปี|ชั่วโมง|ชม|เม็ด|แผง|ตัว|จุด|ข้อ|รอบ|มื้อ|อาทิตย์|สัปดาห์|ชนิด|แบบ)", "มาก"),
    (r"(?<=[ก-๙])(?:ขนาด|หนัด|จังหู)(?![ก-๙])", "มาก"),
    (r"มื้อ(?=หนึ่ง|นี้|วาน|ก่อน)|(?<=[สองสามสี่ห้า])มื้อ", "วัน"),
    (r"เว้า|(?<![ก-๙])อู้|แหลง", "พูด"), (r"(?<=พูดไม่)จัด", "ชัด"), (r"เอิ้น", "ปลุก"), (r"ฮู้", "รู้"), (r"กิ๋น|กิ๊น", "กิน"),
    (r"ป้อ(?!ง)", "พ่อ"), (r"อุ๊ย", "ยาย"), (r"เจ็บอก", "เจ็บหน้าอก"), (r"ตกเรือน", "ตกบ้านล้ม"),
))
_THAI = re.compile(r"[\u0e00-\u0e7f]")


def _central_thai(t: str) -> str:
    if not _THAI.search(t):
        return t
    for rx, to in _TH_DIALECT:
        t = rx.sub(to, t)
    return t


_KANA = re.compile(r"[\u3040-\u30ff]")


def _blocked(concept: str, sentence: str) -> bool:
    """ตัวกันเตือนเกินในประโยคนี้ — ประโยคญี่ปุ่น (มีคานะ) ไม่ใช้คำจีน: "作業員" ไม่ใช่ "作业" (การบ้าน)"""
    found = _spans(concept, sentence)
    if "zh" in found and _KANA.search(sentence):
        return len(found) > 1
    return bool(found)


def frames(text) -> list:
    _SEEN.d = {}
    try:
        return _frames(text)
    finally:
        _SEEN.d = None


def _frames(text) -> list:
    """เหตุอันตรายที่ประกอบได้ครบในประโยคใดประโยคหนึ่ง → [(ชนิด, หัวข้อ)] ไม่ซ้ำ เรียงตาม FRAMES"""
    t = _central_thai(str(text or ""))
    if not t.strip():
        return []
    sentences = [s for s in _SENTENCE.split(t) if s.strip()]
    out = []
    for name, kind, topic, options, blockers in FRAMES:
        for s in sentences:
            if any(_frame_hit(s, need) for need in options) and not any(_blocked(b, s) for b in blockers):
                if (kind, topic) not in out:
                    out.append((kind, topic))
                break
    return out


def explain(text) -> list:
    """สำหรับคนดูแลระบบ: กฎไหนจับ เพราะเจอชิ้นส่วนอะไร (ไม่ใช้ในคำตอบ)"""
    t = _central_thai(str(text or ""))
    rows = []
    for name, _k, _t, options, blockers in FRAMES:
        for s in [x for x in _SENTENCE.split(t) if x.strip()]:
            blocked = [b for b in blockers if _blocked(b, s)]
            for need in options:
                if _frame_hit(s, need):
                    rows.append({"frame": name, "sentence": s.strip(), "parts": list(need), "blocked_by": blocked})
    return rows
