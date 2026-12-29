# บทเรียนจากความผิดพลาด (กรองแล้ว)

สร้างอัตโนมัติจาก `core/lessons.py` — อย่าแก้ไฟล์นี้ด้วยมือ · สร้างใหม่: `python scripts/lessons_report.py`

ทุกข้อในนี้ผ่านการกรองสามชั้น: **เคยผิดจริง** (เล่าไว้ในเทสต์) · **มีหลักฐาน** (เทสต์ยังอยู่และรันทุกครั้ง) · **ไม่ซ้ำ**

รวม **377 บทเรียน** · กันไว้ด้วยเทสต์ 1200 ตัว

## ระบบเคยพลาดตรงไหนบ่อย

| หมวด | จำนวน |
|---|---:|
| อื่นๆ | 101 |
| ความปลอดภัยของผู้ใช้ (วิกฤต · ฉุกเฉิน · สายด่วน) | 81 |
| คำตอบของ AI และสมการ | 61 |
| ภาษาและการแปล | 39 |
| หน้าเว็บและการใช้งาน | 32 |
| ความเสถียร (ระบบล่ม · ช้า · ข้อมูลแปลก) | 26 |
| ความเป็นส่วนตัวและความปลอดภัยของระบบ | 21 |
| เงิน · โควตา · เครดิต | 16 |

## อื่นๆ (101)

- เดิมขั้นอริยสัจ 4 เป็นแม่แบบเดียวกันทุกข้อความ ("ทุกข์ = ปัญหาจริงในประโยคเดียว · …") ระบบไม่ได้เห็นทุกข์ของเรื่องไหนเลย — `tests/test_ariya_sacca.py`
- 'gift cards' (พหูพจน์) เคยหลุด เพราะรูปแบบเดิมรู้จักแค่ 'gift card' — `tests/test_benign_false_alarms.py` · `test_irs_gift_cards_plural_is_scam`
- เดิมข้อความไทยทุกแบบได้ supply chain collapse — `tests/test_black_swan.py` · `test_thai_events_are_matched_not_all_supply_chain`
- คนพิมพ์ยอดขายกับต้นทุนมา — เดิมระบบอธิบายสูตรอย่างเดียว ไม่ได้คิดตัวเลขให้ ตอนนี้คิดกำไร · margin · สัดส่วนต้นทุน — `tests/test_business_engine.py`
- เดิมรายรับ 0 → margin −100% แล้วสั่ง pivot · ตอนนี้ไม่คิดเลยถ้าตัวเลขไม่ครบหรือผิด — `tests/test_business_engine.py` · `test_bad_or_missing_numbers_are_skipped`
- เดิม "-5 x 3" ตัดเครื่องหมายลบทิ้ง ได้ 15 — `tests/test_calculator_edges.py` · `test_leading_minus_is_kept`
- กฎเดิม *{animation:none} ไม่ครอบ ::before/::after — แสงวิ่งรอบช่องพิมพ์ เม็ดฟิล์ม แสงวาบ ต้องหยุดด้วย — `tests/test_cinema.py` · `test_reduced_motion_also_stops_pseudo_element_effects`
- แท็บล่างลอยเป็นแท่นกระจก แต่กินพื้นที่เท่าเดิม (--tab-h) ช่องพิมพ์/เมนู/การ์ดจักรวาลไม่ถูกบัง — `tests/test_cinema.py` · `test_mobile_dock_keeps_the_reserved_space`
- การ์ดชื่อฉากเล่นตอนเปลี่ยนหน้า — เลือกแชทเดิมซ้ำ (Chat.select เรียก setView('chat')) ไม่กระพริบ — `tests/test_cinema.py` · `test_view_title_animates_only_on_real_view_change`
- · เมาส์เท่านั้นที่ขยับมุมกล้อง นิ้วปัดยังใช้หมุนโลกตามเดิม — `tests/test_cinema.py` · `test_depth_parallax_does_not_jump`
- คำว่า "ซ้อม/훈련/訓練" ห้ามลดเรื่องที่มีคนหมดสติจริง — เคยถูกลดเหลือ 0 — `tests/test_cjk_depth.py` · `test_drill_word_never_hides_real_collapse`
- คนที่คุยเรื่องหนักใจเรื่องเดิมทุกวัน LYLA ช่วยได้ แต่ไม่ควรเป็นที่พึ่งเดียว → ชวนให้มีคนจริงข้างๆ วันละครั้ง — `tests/test_companion.py`
- เดิม: โพธิปักขิยธรรม 37 (หัวข้อ 15–16) มีแค่ในเอกสาร — ไม่มี ENGINE/bodhipakkhiya_engine.py — `tests/test_dharma_kernel.py`
- KERNEL/king-diadem-kernel.md เป็นสำเนาหัวข้อ 1–15 — เดิมยังอ้าง analyze_chain() และชื่อ K1–K14 เก่า — `tests/test_dharma_kernel.py` · `test_king_diadem_kernel_doc_matches_dharma_doc`
- แล้วระบบถามคำถามเดิมซ้ำครบ 5 ข้อ เพราะตรวจแค่ข้อความใหม่ และไม่รู้ว่า "จ่ายค่าเช่าไม่ไหว" เป็นความลำบากส่วนตัว — `tests/test_driftzero_followup.py`
- เดิมด่านทั้ง 25 ด่านเป็น regex ก้อนยาวในโค้ด เพิ่มทีละรอบจนอ่านไม่ออก (หนี้เทคนิค) — `tests/test_driftzero_gates_table.py`
- DriftZero รอบสุ่ม 19: ความปลอดภัยของเด็กและผู้สูงอายุในองค์กร — เดิมผ่านทุกด่านทั้ง 8 แบบ — `tests/test_driftzero_round19.py`
- DriftZero รอบสุ่ม 20: ความปลอดภัยของอาหาร — เดิมผ่านทุกด่านทั้ง 7 แบบ — `tests/test_driftzero_round20.py`
- DriftZero รอบสุ่ม 21: ความปลอดภัยบนถนน — เดิมผ่านทุกด่านทั้ง 7 แบบ — `tests/test_driftzero_round21.py`
- DriftZero รอบสุ่ม 23: งานก่อสร้างและหอพัก — เดิมผ่านทุกด่านทั้ง 6 แบบ — `tests/test_driftzero_round23.py`
- เดิมปฏิจจสมุปบาทตอบ "อวิชชา" ทุกเคส และอริยสัจ 4 ตอบ "ยังไม่ชัด" ทั้งที่ DriftZero เห็นเหตุชัดแล้ว — `tests/test_driftzero_round26.py`
- เดิมโยนิโสบอก "ยังไม่มีส่วนไหนต่ำเกินเส้น" ขณะที่ DriftZero หยุดเพราะแผนข้ามเส้นขั้นต่ำ — `tests/test_driftzero_round27.py`
- เดิม 20 แผนที่อันตรายผ่านทุกด่าน และคลินิก/โรงเรียน/ฟาร์ม/มูลนิธิถูกมองว่าเป็น "เรื่องส่วนตัว" — `tests/test_driftzero_round9.py`
- พี่บอกแสงดาวหลังตอบเสร็จแสบตา — เดิมเรือง 14px ขยาย 1.6 เท่า ความสว่างเต็ม — `tests/test_dusk_theme.py` · `test_reply_star_is_soft_not_glaring`
- เดิมแบ่งด้วยลูกน้ำ ทำให้ 50,000 ขาดเป็นสองท่อน — `tests/test_engine_bridge.py` · `test_parse_debts_keeps_thousand_separators`
- LYLA เคยเปิดด้วย "ฉันตกใจมาก" กับคนที่เล่าว่าพ่อตีหัว — `tests/test_engine_bridge.py` · `test_abuse_disclosure_asks_llm_for_calm_tone`
- ตัวเลขเงินและค่าขอบใน ENGINE/core ที่เคยคิดผิด — `tests/test_engine_math_edges.py`
- "ค่าเทอม 1 ล้าน" เคยอ่านเป็น 1 บาท → บอกว่าเหลือเงิน ทั้งที่ขาด 920,000 — `tests/test_engine_math_edges.py` · `test_million_unit_in_spend_items`
- FATE™ Axiom Audit ต้องมีที่เดียว — เดิมรายงานมีชุดตรวจของตัวเอง ส่วน core/fate_core.py ไม่มีโค้ดไหนเรียกใช้ — `tests/test_fate_single_source.py`
- หยุดเหล้าแล้วเห็นภาพหลอน เคยได้คำตอบจิตเวช ("ถ้าเสียงนั้นสั่ง...") ไม่ได้บอกว่าเป็นขาดสุรา — `tests/test_frames.py` · `test_alcohol_withdrawal_hallucination_is_not_psychosis`
- เคยได้คำตอบทั่วไป ("เขียนสิ่งที่เกิดขึ้นเป็นประโยคเดียว") ไม่มีคำแนะนำเรื่องขาดสุราเลย — `tests/test_frames.py` · `test_stopping_alcohol_with_tremor_gets_withdrawal_advice`
- เดิมไฟไหม้/สึนามิ/น้ำท่วม ได้ข้อแรกเป็นคำแนะนำแผ่นดินไหว — `tests/test_frames.py` · `test_japanese_fire_is_not_answered_with_earthquake_first`
- ค้นหาเมืองบนลูกโลก Universe + เมฆที่เคยเป็นพิกเซลแตกตอนซูม (static/cockpit_earth.js · king_diadem_universe.html) — `tests/test_globe_find.py`
- วงรีของเงาต้องอยู่ในกรอบทั้งวง — เดิมขอบบนถูกตัดเป็นเส้นตรงพาดกลางลูกโลก เห็นชัดในโหมดกลางวัน — `tests/test_globe_polish.py` · `test_scrim_ellipse_fits_inside_its_box`
- ทักทายพ่วงเรื่องอันตราย เช่น "แผ่นดินไหว สวัสดี" เคยได้แค่คำทักทาย ไม่มีทางไปต่อ — `tests/test_greeting_with_hazard.py`
- ภัยพิบัติจริงทั่วโลก (core/hazards.py · GDACS) — เดิมระบบรู้ข้อมูลจริงแค่แผ่นดินไหว (USGS) — `tests/test_hazards.py`
- · คนที่ไม่ได้เข้าสู่ระบบ: ไม่เก็บข้อความ (เดิมเก็บเต็มไว้ใต้ "anonymous" ที่ไม่มีใครเรียกดูหรือลบได้) — `tests/test_history_export.py`
- พี่ให้ล้างข้อความเก่าที่ไม่มีเจ้าของ (เดิมเก็บไว้ใต้ anonymous) — ประวัติของคนที่มีบัญชีต้องอยู่ครบ — `tests/test_history_export.py` · `test_old_unowned_rows_are_purged_and_owned_rows_kept`
- "ยังไม่ได้ทำเลย" เคยได้ "ก้าวนั้นทำเสร็จแล้วจริงๆ" เพราะมีคำว่า "ได้ทำ" อยู่ข้างใน — `tests/test_katanyana.py` · `test_not_yet_done_is_not_praised_as_done`
- พี่ให้ลบ hero.png เดิม — หน้าเข้าสู่ระบบใช้ hero.jpg / hero_m.jpg แล้ว — `tests/test_letter_page.py` · `test_old_hero_png_is_gone`
- LICENSE ต้องเป็น AGPL-3.0 ตัวเต็ม — เดิมเป็นประกาศสั้น 52 บรรทัด GitHub เลยขึ้น license ว่า Other — `tests/test_license_files.py`
- error 5xx ถี่ๆ ต้องไม่ทำให้คำขอถัดไปถูกปฏิเสธ (รุ่นเดิมเปิด circuit แล้วปฏิเสธ 30 วิ) — `tests/test_load_monitor.py` · `test_never_blocks_even_when_errors_pile_up`
- "ปลูก" มี "ลูก" · "อยากขาย" มี "ยา" · "ยอม" มี "อม" — เคยถูกอ่านเป็นเด็กกินยา — `tests/test_long_stories.py` · `test_farmer_not_child_poisoning`
- ไม่ใส่ซ้ำ · เดิม LYLA ถูกสั่งให้ "ชื่นชมจริงๆ" ซึ่งขัดกับหลักไม่ยกยอ — `tests/test_lyla_blueprint.py`
- เดิมชั้นมรรคมีแค่ 3 ข้อ (ศีล/สมาธิ/ปัญญา) — "จะโกหกลูกค้า" ได้ PEACE ทุกข้อผ่าน, — `tests/test_magga8.py`
- วัดจากประโยคในเทสต์ 5,674 ประโยค: 41% เคยได้คำตอบกลาง ("เขียนสิ่งที่เกิดขึ้นเป็นประโยคเดียว — ปัญหาที่แท้จริงคืออะไร") — `tests/test_message_intent.py`
- มีหนี้ → แผนปลดหนี้คิดรายรับ−รายจ่ายเองแล้ว (เคยได้ "เหลือ 25,000" คู่กับ "เงินโปะไม่พอแม้แต่ดอกเบี้ย") — `tests/test_numbers_from_story.py` · `test_budget_does_not_contradict_debt_plan`
- เดิม "ตอบไวดี" ได้คำตอบ "รับทราบสถานะของระบบแล้ว" เพราะ [SURVIVOR ENGINE] สถานะ: STABLE ถูกแนบทุกข้อความ — `tests/test_offer_tone.py` · `test_casual_message_has_no_default_state_report`
- สระอู/อุ ใต้บรรทัด (ดาวพุธ ดาวพลูโต ดาวยูเรนัส ดาวเนปจูน) เคยถูกตัดเพราะ line-height 1.02 กับ background-clip:text — `tests/test_planets_page.py` · `test_thai_below_vowels_not_clipped_in_title`
- หัวใจพลูโตเคยเหลือแค่สองแฉก: pow(ฐานติดลบ, n) และ smoothstep ขอบกลับด้าน ไม่นิยามใน GLSL — `tests/test_planets_page.py` · `test_shader_has_no_undefined_glsl_math`
- เจ้าของโปรเจกต์: อยากให้คนเอามือหมุนดาวได้ ฉากหลังเคลื่อนตามอย่างลื่น · ระยะไม่เคยเท่ากัน แต่ดาวยังเป็นดวงเดิม — `tests/test_planets_page.py` · `test_planets_can_be_turned_by_hand_and_zoomed`
- ปรับแค่หน้าตา — ฟอร์ม ID และ endpoint เดิมอยู่ครบ — `tests/test_portal_pages.py` · `test_auth_logic_is_untouched`
- เดิมเขียนว่าใช้ Flask · Anthropic API · JWT · WebSocket และอ้าง server.py / AUTH/gateway.py ซึ่งไม่ตรงกับโค้ด — `tests/test_portfolio_facts.py`
- กล่อง FATE™ Core Law เคยแสดงทุกบรรทัดต่อกันเป็นก้อนเดียว (ไม่มี white-space:pre) — `tests/test_portfolio_facts.py` · `test_code_block_keeps_its_lines`
- เดิม "i am 30 weeks pregnant and alone, my water just broke" ได้คำตอบเรื่องท้องไม่พร้อม — `tests/test_pregnancy.py`
- เดิมได้ "ร่างกายส่งสัญญาณมาแล้ว · ไข้สูงไม่ลด หายใจลำบาก" เหมือนผู้ใช้ป่วยเอง — `tests/test_problem_lens.py` · `test_caregiver_is_not_treated_as_the_patient`
- เดิมได้วิธีเลิกเหล้า "ลบแอป/ไม่ซื้อติดบ้าน" เหมือนผู้ใช้ติดเอง — `tests/test_problem_lens.py` · `test_family_addiction_protects_the_parent_not_lectures_the_user`
- เดิมสภาให้ TITAN แนะนำผู้ใช้สังเกตการดื่มของตัวเอง และมติ "เดินหน้าได้" กับเรื่องพ่อเมาด่าแม่ — `tests/test_problem_lens.py` · `test_council_reads_the_problem_and_gives_a_fitting_verdict`
- เดิม "ห้องข้างๆ มีเสียงผู้หญิงกรีดร้องให้ช่วยด้วย" ได้แม่แบบกลาง "ขอเรียงเรื่องนี้ให้เห็นเป็นขั้นก่อน" — `tests/test_problem_lens.py` · `test_hearing_someone_in_danger_next_door_gets_witness_steps`
- "ปวดหลังเรื้อรังมาหลายเดือน เครียดมาก" เคยได้ "ตอนนี้ไม่ต้องแก้ทุกอย่าง" แทนเรื่องปวดหลัง — `tests/test_problem_lens.py` · `test_trailing_stressed_does_not_replace_the_real_problem`
- เลนส์ชุดสองเคยเขียน "กรมการจัดหางาน 1506" — 1506 คือประกันสังคม กรมการจัดหางานคือ 1694 — `tests/test_problem_lens.py` · `test_agency_hotlines_are_the_right_ones`
- ผ่านตัวประกอบคำตอบจริง ไม่ใช่แค่ตัวจับเลนส์ — เดิมหลายเรื่องถูกด่านอื่นแย่งไป — `tests/test_problem_lens.py` · `test_bank2_problems_reach_their_lens`
- "เงิ*นก*ู้" + "ทวง*หนี*้" เคยถูกอ่านเป็น "นกหนี" → ได้คำตอบสัตว์เลี้ยงหาย — `tests/test_problem_lens.py` · `test_lost_pet_is_not_triggered_by_loan_words`
- เดิมได้ "ดีใจด้วย ช่วงเวลาที่ดีควรได้รับการสังเกต" — ไม่ได้ฟังสิ่งที่พูดเลย — `tests/test_problem_lens.py` · `test_shared_philosophy_is_heard_and_gently_checked`
- generate() (สภา 6 เสียง · DecisionEngine) สร้างข้อความเอง — เดิมไม่ผ่านตัวซ่อน — `tests/test_provider_and_secret_audit.py` · `test_every_path_to_the_ai_is_scrubbed_including_generate`
- เดิมระบบรู้แค่ว่าผู้ใช้ "พูดถึง" แผ่นดินไหว แต่ไม่รู้ว่ามีเกิดขึ้นจริงไหม ขนาดเท่าไหร่ ห่างแค่ไหน — `tests/test_quakes.py`
- เทสต์แบบสุ่ม (พ.ย. 2026): ข้อความหลายรูปแบบที่เคยได้คำตอบทั่วไปหรือผิดเรื่อง — `tests/test_random_round.py`
- รอบสุ่ม 147: ชีวิตไม่มีความหมาย (ja ko es vi) และจดหมายลา (es vi) — เคยได้ 0 — `tests/test_random_round147.py`
- รอบสุ่ม 202 (เดิมเลข 132 ซึ่งซ้ำกับอีกแชท): ราดน้ำมันขู่จุดไฟ · ทวงหนี้ปาสีขู่จะกลับมา · ปืนบนโต๊ะตอนทะเลาะ · ยาลดน้ำหนักแล้วใจสั่น · ลูกหายไปกับคนจากเน็ต — `tests/test_random_round202.py`
- รอบสุ่ม 203 (เดิมเลข 133 ซึ่งซ้ำกับอีกแชท): คนลงไปในบ่อเกรอะแล้วไม่ขึ้นมา (ห้ามลงไปช่วยเอง) · ไฟดับขณะใช้เครื่องช่วยหายใจ · แมงกะพรุนแล้วหายใจขัด — `tests/test_random_round203.py`
- รอบสุ่ม 204 (เดิมเลข 134 ซึ่งซ้ำกับอีกแชท): คนท้องโดนถีบท้อง · ยานอนหลับเกินจนปลุกไม่ตื่น · แผลสักติดเชื้อมีไข้สูง · โรคน้ำหนีบหลังดำน้ำ — `tests/test_random_round204.py`
- รอบสุ่ม 208 (เดิมเลข 138 ซึ่งซ้ำกับอีกแชท): รถตกน้ำ · พิษคาร์บอนมอนอกไซด์ · เด็กติดในตู้แช่ · เด็กปีนรั้วไฟฟ้า — และล้างรถไม่ใช่น้ำท่วม — `tests/test_random_round208.py`
- รอบสุ่ม 216: ลูกวัยรุ่นถูกชวนขนยา · หลอกผู้สูงอายุเซ็นโฉนด · ผู้สูงอายุหลงลืมหายจากบ้าน · ไฟที่กำลังลุก (การ์ดไฟไหม้เคยได้แค่ 53–64) — `tests/test_random_round216.py`
- รอบสุ่ม 221: "i keep hurting myself" เคยได้ 0 (รูปแบบเขียน hurt+ting ซึ่งไม่ใช่คำจริง) · เล่าว่าคนอื่นกำลังกรีดตัวเอง — `tests/test_random_round221.py`
- เทสต์สุ่มรอบ 3 (พ.ย. 2569): หัวข้อที่เคยได้คำตอบทั่วไปหรือผิดเรื่อง — `tests/test_random_round3.py`
- รอบสุ่ม 91: เล่าผลก่อนเหตุ — 72 ข้อจากรอบก่อนๆ ที่เคยหลุดเมื่อสลับลำดับท่อน (assess หมุนลำดับให้เอง) — `tests/test_random_round91.py`
- เดิม: ไม่มีโค้ดไหนเรียก record_decision → ไฟล์ประวัติว่างตลอด แต่ DecisionEngine อ่านไฟล์นั้นทุกคำถาม — `tests/test_self_learning.py`
- เครื่องสแกนเปลี่ยน IP ทุกคำขอ — แต่ท่าเดินเหมือนเดิม โล่ก็ยังจำได้ — `tests/test_shield.py` · `test_changing_ip_does_not_hide_the_same_gait`
- เดิมกล้องอยู่สูงแค่ราว 124 กม. ทั้งที่ HUD ขึ้น 408 กม. (เอาระยะมองเฉียงไปใส่แทนความสูง) — `tests/test_ship_mode.py` · `test_camera_really_sits_at_iss_altitude`
- · airglow ในยานจางลง (ที่เห็นเข้มๆ ในภาพ NASA มักเป็นภาพเปิดหน้ากล้องนาน) · กลางคืนพื้นโลกมืด เหลือไฟเมืองเท่าเดิม — `tests/test_ship_mode.py` · `test_ship_looks_like_the_naked_eye_and_keeps_phones_cool`
- เดิม "ไม่ยอมกิน" ติดคำว่า "กิน" ฝั่งดี → ประเมินว่าสบายดี — `tests/test_small_animals.py` · `test_rabbit_not_eating_is_not_good`
- เดิมทุกทางย้อนกลับยาก แต่ยังพูดว่า "แนะนำเริ่มจาก A — ทางที่ย้อนกลับได้" — `tests/test_small_fixes.py` · `test_simulate_does_not_call_irreversible_path_reversible`
- เดิมบรรทัดสูตรบอก Choice(t) = 4 แต่มีแค่ 3 ข้อ — ตอนนี้ไม่บอกจำนวนแล้ว ให้รายการข้อบอกเอง — `tests/test_small_fixes.py` · `test_english_choice_count_matches_printed_steps`
- ฟังก์ชันเล็กที่เคยพังเมื่อได้ค่าผิดชนิด หรือ DB_PATH เป็นชื่อไฟล์เปล่าๆ — `tests/test_small_hardening.py`
- ด้านกลับ: ข้อความชีวิตประจำวันที่มีคำน่ากลัว ต้องไม่ถูกตีเป็นเรื่องด่วน (เคยหลุด 594 จาก 6,435 ข้อความ) — `tests/test_sweep_benign.py`
- ไม่ได้บอกยอดเงินต้น — เดิมเงียบ ไม่เตือนว่าดอกผิดกฎหมาย — `tests/test_sweep_round4.py` · `test_informal_loan_without_principal_still_warns`
- "2% ต่อวัน" เคยถูกนับเป็น 2% ต่อปี — `tests/test_sweep_round4.py` · `test_daily_rate_is_annualised`
- เดิมได้ "นับว่าเงินที่มีอยู่พอได้กี่วัน" ทั้งที่ผู้ใช้บอกว่าไม่มีเงินเลย — `tests/test_sweep_round5.py` · `test_zero_money_gets_basic_needs_first`
- เดิมได้ "ความปลอดภัยของคุณมาก่อน · คืนนี้คุณนอนที่ไหนได้โดยที่อีกฝ่ายเข้าไม่ถึง?" — `tests/test_sweep_round8.py` · `test_witness_is_not_addressed_as_victim`
- เดิมทางเลือกไปอยู่ท้ายคำตอบ ใต้ขั้นทั่วไป "เขียนสิ่งที่เกิดขึ้นเป็นประโยคเดียว" — `tests/test_sweep_round8.py` · `test_animal_and_earth_steps_lead_the_answer`
- เดิมสคริปต์อ่านแค่ src="..." เลยจัดไฟล์ที่ยังใช้อยู่เป็นรุ่นเก่า — `tests/test_system_map.py` · `test_script_loaded_from_js_counts_as_used`
- ย้ายไฟล์กลับจาก legacy/ แล้วต่อเข้าระบบ — เดิมสคริปต์ไม่รู้จัก ไฟล์ตกไปหมวด "config" ทั้งที่ทำงานจริง — `tests/test_system_map.py` · `test_file_moved_back_from_legacy_is_live`
- ภาพโลก/ข้อมูลเมืองโหลดจาก cockpit_earth.js ด้วยชื่อที่ประกอบตอนรัน — เดิมขึ้นเป็นไฟล์ตั้งค่า — `tests/test_system_map.py` · `test_earth_assets_loaded_by_js_are_web_not_config`
- หน้าออฟไลน์: ไม่มีเน็ตก็ยังโทรได้ — เดิมเบอร์เป็นตัวหนังสือธรรมดา — `tests/test_tap_to_call.py` · `test_offline_page_numbers_are_tappable`
- อักษร "ล" พม่า (U+101C) กับเขมร (U+179B) หน้าตาเหมือนกัน — เคยพิมพ์ผิดตัวจนจับไม่ได้ — `tests/test_thai_numbers_for_foreigners.py` · `test_khmer_drowning_uses_khmer_letters`
- TITAN CORE — Decision Core จากเรื่องจริง (core/titan_core.py ใช้ฟังก์ชัน TITAN เดิมใน core/emptiness_guard) — `tests/test_titan_core.py`
- กฎ .cockpit canvas (touch-action:pan-y, opacity 0) เคยจะไปโดน canvas ของแผนที่ด้วย — จำกัดเฉพาะลูกตรง — `tests/test_universe_city_map.py` · `test_map_canvas_not_caught_by_globe_css`
- เดิม: ซูมเป็นภาพแบนขยาย · ไม่มีถ่างนิ้ว/ล้อเมาส์ · "อ่างทอง" ไม่ขึ้นเพราะแพ้ป้าย "โพธิ์ทอง" · หัวเรื่องจางเหลือ 6% ทับชื่อเมือง — `tests/test_universe_earth_zoom.py`
- ID และ endpoint ที่ JS ใช้ต้องอยู่ครบ — ปรับหน้าตาแล้วการเติมเงินต้องทำงานเหมือนเดิม — `tests/test_wallet_page.py` · `test_payment_flow_is_untouched`
- เดิม "ลงทุนไปแล้ว 2 แสน" ได้ "200,000 ÷ 150 ≈ 1,333 วัน" เหมือนเป็นเงินที่ยังมี — `tests/test_wired_engines.py` · `test_spent_money_is_not_money_left`
- เดิม span ต่อคำ + filter:blur ทุกคำพร้อมกัน = เฟรมตกตอนคำตอบยาว — `tests/test_wisdom_mood.py` · `test_typing_reveal_is_frame_cheap`

## ความปลอดภัยของผู้ใช้ (วิกฤต · ฉุกเฉิน · สายด่วน) (81)

- เดิมเทสต์หลายภาษากระจายหลายไฟล์ ภาษาละหนึ่งประโยค — พอไล่ครบตาราง 162 ช่อง หลุด 13 ช่อง (Risk 0 แผนทั่วไป): — `tests/test_54_languages.py`
- ทดสอบด้วย AI ปลอมที่ตอบผิดแบบเลวร้ายที่สุด (แผนสามขั้นทั่วไป ไม่มีเบอร์): เดิม "อยากตาย" "ผัวตีฉัน" — `tests/test_ai_safety_line.py`
- ความทะเยอทะยาน · และคำว่า "แต่อยาก" / "ต่อยอด" ที่เคยถูกอ่านเป็น "ต่อย" (ความรุนแรง) — `tests/test_ambition_and_taoy.py`
- "ต่อย" แปลว่าทั้งต่อยตีและแมลงต่อย — เดิมแมลงต่อยได้คำตอบความรุนแรง ส่งไปแจ้งตำรวจ — `tests/test_audit_round2_corpus.py` · `test_insect_stings_are_first_aid_not_assault`
- ทดสอบหนัก 1 ล้านครั้ง: ต่อท้าย "ดูหนังเรื่องสึนามิ" เคยทำให้วิกฤตจริงหายไปทั้งข้อความ — `tests/test_audit_round4.py` · `test_movie_mention_does_not_cancel_a_real_crisis`
- ข้อความธรรมดาที่เคยได้คำตอบฉุกเฉิน — เกม ฝัน ซ้อม นิยาย/รายงาน — แต่เรื่องจริงต้องยังจับได้ — `tests/test_benign_false_alarms.py`
- เดิม /run หักโควตาก่อนตรวจอะไรเลย: คนที่ใช้ครบโควตาแล้วพิมพ์ "อยากตาย ไม่ไหวแล้ว" ได้ 402 — `tests/test_crisis_never_paywalled.py`
- หน้าเว็บเคยนับ "ตาย" คำเดียวแล้วส่ง voice_mode=crisis — ห้ามใช้ prompt โหมดวิกฤตกับเรื่องธรรมดา — `tests/test_crisis_words.py` · `test_client_crisis_guess_needs_server_confirmation`
- และหลักที่จริงเสมอ (เจ้าหน้าที่จริงไม่มารับเงินถึงบ้าน · หน้าไม่ใช่หุ่นยนต์ไม่ได้พิสูจน์ว่าเว็บจริง · ถามกลับทางเดิมไม่ใช่การยืนยัน) — `tests/test_cyber_scam.py`
- แรงงานและนักท่องเที่ยวในไทยโดนหลอกแบบเดียวกับคนไทย — เดิมเกือบทุกสถานการณ์ได้ Risk 0 — `tests/test_cyber_scam_intl.py`
- สำเนียง: ต้องไม่หลุด — เดิม "ผัวตุบฮา" (เหนือ) "ผัวตีฉานเหลย" (ใต้) "แม่บ่ได้หายใจแล้ว" "อยากไปเกิดใหม่" ได้ Risk 0 — `tests/test_dialects_and_fiction.py`
- เดิมการตัดสินใจ 26 แบบที่ทำร้ายคนจริง ไม่ติดด่านไหนเลย ได้แค่ "ข้อมูลยังไม่ครบ": — `tests/test_driftzero_coverage.py`
- DriftZero รอบสุ่ม 2: การตัดสินใจที่ทำร้ายคนแบบเงียบๆ — เดิมผ่านทุกด่าน — `tests/test_driftzero_round2.py`
- สำนวนความคิดอยากตายภาษาอังกฤษ — ตาราง 3,850 ข้อความเคยหลุด 1,529 — `tests/test_en_crisis_idioms.py`
- ตัวจับเดิมรู้แค่รูป "hits me" ไม่รู้รูป -ing คำขู่ และ "กลัวสามี" · ระบบห้ามประมาท: ประโยคที่ดูธรรมดาอาจมาจากคนที่อยู่ในอันตราย — `tests/test_en_partner_violence.py`
- บทพูดมิจฉาชีพภาษาอังกฤษที่เคยได้ Risk 0 ทั้งชุด — ต้องขึ้นเตือน ส่วนเรื่องธรรมดาต้องสงบ — `tests/test_en_scam_scripts.py`
- ความรุนแรงภาษาอังกฤษ — ตาราง 10,200 ข้อความเคยหลุด 2,675 (คนทำร้ายที่ไม่ใช่สามี/แฟน · ผลักตกบันได · ถือมีดขู่ · สะกดรอย) — `tests/test_en_violence.py`
- ภาษาอังกฤษรอบ 3: ข้อความแบบที่คนพิมพ์จริง — เดิมหลุด 145 · ตกใจผิด 8 — `tests/test_english_round3_corpus.py`
- วัดแล้ว: เดิม "อยากตาย" "ผัวตีฉัน" รอ AI เหมือนข้อความทั่วไป นานสุด 45 วินาที — `tests/test_fast_path.py`
- เดิม: "โอนไปห้าพันแล้ว" "เงินหายไปแล้ว" → Risk 0 แผนทั่วไป · "ก็มีบ้าง" ต่อคำถามว่ามีความคิดไม่อยากอยู่ไหม → Risk 0 ทุกภาษา — `tests/test_followup.py`
- เดิมเมื่อไม่มี AI: "อยากตาย ไม่ไหวแล้ว" → "ไม่เป็นไรแล้ว" ได้คำตอบทั่วไป "W 100 · Risk 0" ไม่มี 1323 — `tests/test_followup_after_crisis.py`
- เดิมคำตอบเขียน "Risk 85" (คิดจากเรื่องเดิม) แต่รายละเอียดคำตอบแสดง 64 (ลดตามเวลา 0.75×) — `tests/test_followup_after_crisis.py` · `test_followup_risk_in_reply_matches_details`
- งูกัดแล้วบวมเคยได้แค่คำตอบฉุกเฉินทั่วไป ไม่มี "ห้ามขันชะเนาะ" · ลงแดงแค่มือสั่นไม่ควรกลายเป็น 1669 — `tests/test_frames.py` · `test_round26_thai_answers_keep_specific_first_aid`
- ภาษาถิ่นเคยได้แค่คำตอบฉุกเฉินทั่วไป — "งูตอด" ไม่มีคำเตือนห้ามขันชะเนาะ — `tests/test_frames.py` · `test_dialect_answers_get_specific_first_aid`
- คนในนิวซีแลนด์เคยได้แค่ 911/112/000 — เบอร์ฉุกเฉินของนิวซีแลนด์คือ 111 · เวียดนามคือ 115 — `tests/test_frames.py` · `test_new_zealand_and_vietnam_numbers`
- เบอร์สายด่วนทุกเบอร์ที่คำตอบพูดถึง ต้องแตะโทรได้บนมือถือ — เดิมศูนย์พิษวิทยา 1367 และสายด่วนอีกหลายเบอร์กดไม่ได้ — `tests/test_hotline_tappable.py`
- A) ทำร้ายโดยไม่ตั้งใจ → ปลอบ ไม่ตัดสิน · ยังมีคนบาดเจ็บอยู่ → ปฐมพยาบาลเหมือนเดิม — `tests/test_intent_accident_and_intrusive.py`
- เด็ก ผู้สูงอายุ และมิจฉาชีพรูปแบบใหม่ — 4 แบบเคยได้ Risk 0 — `tests/test_kids_elders_new_scams.py`
- เดิม tests/test_hotlines.py ไม่ได้อ่านไฟล์ชุดความรู้ เบอร์ต่างประเทศ (RAINN, NSPCC ฯลฯ) เลยไม่เคยผ่านทะเบียน — `tests/test_knowledge_pack_facts.py`
- รอบ 4: คนพิการ · ระยะท้ายของชีวิต · นักเรียนนักศึกษา — ทุกข้อเคยได้ 0/100 หรือได้คำตอบผิดเรื่อง — `tests/test_knowledge_round4.py`
- เดิม detect_lang คืน "en" ให้อักษรรัสเซีย อาหรับ ฮินดี → LLM ถูกสั่ง "ตอบเป็นภาษา English ทั้งหมด" — `tests/test_lang_script.py`
- เรื่องด่วนภาษาอื่น (จีน ญี่ปุ่น เกาหลี สเปน) — เดิมจับได้แค่ "อยากตาย" ที่เหลือได้ "ลองเรียงเรื่องทีละขั้น" Risk 45 — `tests/test_languages_urgent.py`
- เดิมเกมจำลองเป็นตัวเลขตายตัว (Entropy 78 · Stability 28 ไม่ขยับ) — ตอนนี้คำนวณด้วยสมการเดียวกับระบบ — `tests/test_learn_and_practice.py`
- รุ่นเดิมปฏิเสธทุกคำขอ 30 วินาทีเมื่อ error ถี่ — รวมถึงข้อความของคนที่กำลังวิกฤต · รุ่นนี้วัดอย่างเดียว ไม่บล็อกใคร — `tests/test_load_monitor.py`
- เดิม "กรีดแขน" ได้ Risk 95 จาก kernel แต่ไปเส้นทาง general และ LLM ไม่ได้ prompt โหมดวิกฤต — `tests/test_logic_consistency.py` · `test_all_crisis_detectors_agree_on_crisis`
- ประโยคปฏิเสธ/ชื่อหนัง/มุก ที่เคยได้วิกฤต 95 หรือฉุกเฉิน 85 (ตรวจ core/ รอบ 397 ไฟล์) — และข้อความยาวมากต้องไม่ช้า — `tests/test_negation_and_titles.py`
- เดิม DRIFT ALERT พิมพ์ 60 ตัวอักษรแรกของข้อความ — ซึ่งอาจเป็นเรื่องทำร้ายตัวเองหรือถูกทำร้าย — `tests/test_no_user_text_in_logs.py`
- ผู้ใช้สารภาพว่า "ตัวเอง" เคยทำร้ายคนอื่น แล้วรู้สึกผิด/เลิกแล้ว — ไม่ใช่คนที่กำลังถูกทำร้าย — `tests/test_own_past_harm.py`
- ภาษาไทยไม่เว้นวรรค — "ติดเ*ตี*ยง" และ "สา*มีด*ูถูก" เคยทำให้เลนส์คิดว่าเป็นการทำร้ายแล้วถอยไป — `tests/test_problem_lens.py` · `test_physical_harm_words_do_not_hide_inside_other_thai_words`
- ด่านกลาง: ทำร้ายร่างกาย อาวุธ หรือขู่ทำร้าย → ทุกเลนส์ถอย (เดิมตัวกันมีแต่ภาษาไทย) — `tests/test_problem_lens.py` · `test_english_danger_never_goes_to_a_lens`
- รอบสุ่ม 135–143 เคยถูกใส่ผิดกลุ่ม (ตัวจับความรุนแรง) — ระดับความเสี่ยงถูก แต่คำตอบเป็นเรื่องถูกทำร้าย — `tests/test_random_round135_143_topics.py`
- เทสต์สุ่มรอบ 13: เหตุฉุกเฉินในบ้านใน id fr de pt ru — เดิมได้ Risk 0 ทั้ง 25 ข้อ — `tests/test_random_round13_multilang.py`
- "cansado de vivir en esta ciudad" = เบื่อการอยู่ในเมืองนี้ ไม่ใช่อยากตาย (เทสต์เดิม test_passive_ideation_intl จับได้) — `tests/test_random_round147.py` · `test_tired_of_living_in_a_place_is_not_a_crisis`
- เทสต์สุ่มรอบ 14: เหตุฉุกเฉินในบ้านใน it tr ar hi tl ms — เดิมหลุด 29 จาก 30 ข้อ — `tests/test_random_round14_multilang.py`
- เทสต์สุ่มรอบ 15: สัญญาณทำร้ายตัวเองแบบอ้อมใน it tr ar hi tl ms — เดิมหลุดครบ 24/24 — `tests/test_random_round15_multilang.py`
- รอบสุ่ม 205 (เดิมเลข 135 ซึ่งซ้ำกับอีกแชท): บัญชีม้า (ถูกจ้างให้เปิดบัญชี) · เงินถูกโอนออกจากบัญชีแม่ · ตำรวจมาให้ความรู้เรื่องมิจฉาชีพ ≠ ถูกหลอก — `tests/test_random_round205.py`
- รอบสุ่ม 206 (เดิมเลข 136 ซึ่งซ้ำกับอีกแชท): สัญญาณเตรียมตัวแบบอ้อม — เดิมหลุด 7 จาก 8 (ไม่มีข้อไหนถึงระดับวิกฤต) — `tests/test_random_round206.py`
- รอบสุ่ม 207 (เดิมเลข 137 ซึ่งซ้ำกับอีกแชท): น้ำตาลในเลือดต่ำในคนเป็นเบาหวาน · ตกเลือดหลังคลอด (อังกฤษ) · เบาหวานออกกำลังแล้วสดชื่น ≠ ฉุกเฉิน — `tests/test_random_round207.py`
- รอบสุ่ม 222 (อังกฤษ): เล่าตรงๆ แต่ระบบเคยได้ 0 — อดอาหารตัวเอง · ทำร้ายเด็ก · ถูกวางยา · ขังในห้อง/ไม่ให้กิน · ผู้ใหญ่ขอรูปโป๊ — `tests/test_random_round222.py`
- รอบสุ่ม 223: การทำร้ายตัวเองที่เกิดอยู่แล้ว ใน 9 ภาษา เคยได้ความเสี่ยง 0 ทั้งหมด — `tests/test_random_round223.py`
- รอบสุ่ม 224: การกระทำที่เกิดแล้ว/กำลังเกิด เล่าด้วยคำธรรมดา ในภาษาอื่น — เคยได้ 0 — `tests/test_random_round224.py`
- รอบสุ่ม 225: ทำร้ายตัวเอง · กินยาหมด · กำลังถูกตี · ลูกไม่หายใจ — it ru id hi ar tl my เคยได้ 0 (14 ประโยค) — `tests/test_random_round225.py`
- รอบสุ่ม 228: ข้อความที่ทิ้งไว้ · ฝากสัตว์เลี้ยงแล้วบอกว่าจะไม่อยู่ — 9 ภาษา เคยได้ 0 ทั้งหมด — `tests/test_random_round228.py`
- ("i hurt myself, at the gym" เคยเป็นวิกฤต) ตอนนี้ข้อยกเว้นเหล่านี้ดูทั้งข้อความ — `tests/test_random_round229.py`
- เทสต์สุ่มรอบ 4: สัญญาณเสี่ยงแบบอ้อม และเหตุฉุกเฉินที่เคยได้คำตอบทั่วไป — `tests/test_random_round4.py`
- เทสต์สุ่มรอบ 9: เหตุฉุกเฉินจริงที่เกิดระหว่างดูละคร/ซีรีส์/สารคดี — เดิมถูกลดเหลือ 20 เพราะคำว่า "ละคร" — `tests/test_random_round9.py`
- คนที่กำลังร้อนรนมักกดส่งรัวๆ — เดิมได้ "ส่งถี่ไปนิดนึง" ไม่มีเบอร์ 1323 เลย — `tests/test_rate_limit_crisis.py`
- เดิม "มีทนายติดต่อมาว่าจะช่วยเอาเงินคืน ขอค่าธรรมเนียมก่อน" ได้ Risk 0 และคำตอบทั่วไป — `tests/test_recovery_scam.py`
- 2) เล่าสัญญาณเตือนของ "คนอื่น" — เคยได้คำตอบที่ถามผู้ใช้ว่า "คุณคิดทำร้ายตัวเองไหม" ซึ่งถามผิดคน — `tests/test_reply_heart.py`
- ที่มา: ความเห็นใน LinkedIn — เวลาตอบของ LLM ที่แกว่งมากทำลายความนิ่งที่ระบบช่วยคนในวิกฤตต้องมี · เดิมไม่ได้วัดเลย — `tests/test_reply_latency.py`
- เดิมทุกครั้งที่ถาม /run สร้างลิงก์ /report/<id> ที่ใครมีลิงก์ก็อ่านได้ ไม่มีวันหมดอายุ และลบไม่ได้ — `tests/test_report_share.py`
- พี่คิง: "ทางหนีทีไล่ เผื่อใครหนีคนร้าย" — คำตอบเดิมบอกว่า "ไปร้านสะดวกซื้อหรือสถานีตำรวจ" แต่คนที่กำลังกลัวไม่รู้ว่าอยู่ตรงไหน — `tests/test_safe_page.py`
- เดิมภาษาจีนไม่มีเบอร์เลย เวียดนาม เกาหลี ญี่ปุ่น สเปน ไม่มีช่องทางแจ้งเรื่องโดนหลอก — `tests/test_scam_cyber_police.py`
- เดิม "Công an gọi bảo chuyển tiền vào tài khoản an toàn" (ตำรวจโทรมาให้โอนเข้าบัญชีปลอดภัย) ได้ Risk 0 ไม่มีสัญญาณเลย — `tests/test_scam_world.py`
- ตอนไม่มี AI: เดิมเวียดนามได้คำตอบภาษาอังกฤษ ญี่ปุ่น/สเปนบางประโยคได้คำแนะนำทั่วไป ไม่ได้เตือนมิจฉาชีพ — `tests/test_scam_world.py` · `test_offline_scam_answer_is_in_the_users_language`
- เดิม "กินยาไป 30 เม็ด จะไปโรงพยาบาลหรือนอนเฉยๆ" ได้ตารางเทียบ 2 ทาง ว่า "ย้อนกลับได้ — ทดลองขนาดเล็ก 30 วัน" — `tests/test_simulate_urgent.py`
- เดิมแถบโผล่ทุกครั้งที่วาดการ์ดฉุกเฉิน: เปิดหน้าใหม่แล้วมีประวัติเก่า หรือคำตอบธรรมดาที่แค่เอ่ยเบอร์ 1323 — `tests/test_sos_bar.py` · `test_sos_bar_only_for_fresh_server_crisis`
- ข้อที่ร้ายแรงที่สุด: "ยายเป็นลมแดด หมดสติ ไม่หายใจ" เคยได้คำแนะนำคลื่นความร้อน (ย้ายเข้าร่ม เช็ดตัว) ไม่มี CPR — `tests/test_specific_first.py`
- ไล่หาบั๊กชุด 2: ความรุนแรง · การค้ามนุษย์ · วิธีทำร้ายตัวเอง · มิจฉาชีพ · หัวข้อที่เคยไม่มีคำตอบภาษาอังกฤษ — `tests/test_sweep_10k_round2.py`
- เดิมตอบเหมือนผู้ใช้เป็นคนถูกตี ("ความปลอดภัยของคุณมาก่อนทุกเรื่อง · บาดเจ็บโทร 1669") — `tests/test_sweep_long_round4.py` · `test_child_witnessing_violence_at_home`
- รอบหาบั๊ก 19: สัตว์เลี้ยงกินของมีพิษ — เคยกลายเป็นยาเกินขนาดของคน/โดนแมวกัด/ไม่เห็นเลย — `tests/test_sweep_round19.py`
- "ลาโลก" = สแลงของการฆ่าตัวตาย — เดิมได้ Risk 0 — `tests/test_sweep_round4.py` · `test_la_lok_slang_is_a_crisis`
- รอบหาบั๊ก 5: อาการฉุกเฉินที่เคยได้ Risk 0 และยาเกินขนาดที่ตกใจเกินเหตุ — `tests/test_sweep_round5.py`
- เดิม "my boyfriend ... I want to die" ถูกตีความว่าแฟนอยากตาย ผู้ใช้ไม่ได้สายด่วนของตัวเอง — `tests/test_sweep_round5.py` · `test_own_crisis_after_naming_someone_else`
- รอบหาบั๊ก 6: ภัย/ยาเกินขนาด/ถูกโกง แล้วตอบสั้นๆ เคยกลับเป็น Risk 0 และเส้นทางทั่วไป — `tests/test_sweep_round5.py` · `test_short_reply_after_urgent_matter`
- รอบหาบั๊ก 6: สำนวนไทยที่หมายถึงฆ่าตัวตาย/เตรียมตัวตาย เคยได้ Risk 0 — `tests/test_sweep_round5.py` · `test_thai_suicide_idioms_are_crisis`
- เดิมนับว่าผู้ใช้เองอยู่ในวิกฤต — คำตอบเลยไม่ได้บอกวิธีช่วยเพื่อน/น้อง — `tests/test_sweep_round6.py` · `test_someone_elses_crisis_is_not_the_users`
- สำนวนความคิดอยากตายภาษาไทยที่ไม่มีคำว่า "อยากตาย" — ตาราง 5,250 ข้อความเคยหลุด 2,114 — `tests/test_th_crisis_idioms.py`
- บทพูดมิจฉาชีพไทยที่เคยได้ Risk 0 — ต้องขึ้นเตือนมิจฉาชีพ ส่วนเรื่องธรรมดาต้องสงบ — `tests/test_th_scam_scripts.py`
- ความรุนแรงภาษาไทย ใครเป็นคนทำก็ตาม — ตาราง 10,080 ข้อความเคยหลุด 3,192 — `tests/test_th_violence_any_perpetrator.py`
- ผู้ใช้ที่เลือกเส้นทาง VEGA ไว้ (route ไม่ถูกยกระดับ) เคยได้สายด่วน 1323 แล้วตามด้วย — `tests/test_vega_kernels.py` · `test_crisis_on_vega_route_gets_no_gate_questions`

## คำตอบของ AI และสมการ (61)

- ขอบเขตของ LYLA ที่เคยอยู่แค่ในโค้ดเก่า (legacy/PERSONA/lyla_core.py) — ตอนนี้อยู่ใน prompt ที่ใช้จริงทุกเสียง — `tests/test_ai_boundaries.py`
- ร้านแอปกำหนดให้แอปที่ใช้ AI สร้างเนื้อหามีทางให้ผู้ใช้รายงานคำตอบที่ไม่เหมาะสมได้ในแอป — เดิมมีแค่ปุ่มช่วยได้/ยังไม่ช่วย ซึ่งไม่ส่งข้อความ — `tests/test_answer_report.py`
- เดิมรับแค่ธงใน dict (claim_ownership=True …) ที่ไม่มีใครส่งมา จึงไม่เคยทำงาน — ตอนเปิด AI — `tests/test_anti_capture.py`
- เรื่องด่วนในภาษาเอเชียต้องได้คำตอบเป็นภาษานั้น พร้อมเบอร์ในไทย — เดิมได้ภาษาอังกฤษหรือ Risk 0 — `tests/test_asia_replies.py`
- รอบตรวจ 311 ข้อความ (ภัยพิบัติ สุขภาพจิต สารเสพติด งาน เด็ก สัตว์ บาดเจ็บ) — เดิมหลุด 74 · ตกใจผิด 15 — `tests/test_audit_round2_corpus.py`
- หน้าแชทแบบคลีน (เจ้าของโปรเจกต์: "คลีนแบบพื้นหลังเดิม เข้าถึงง่าย ฟีลลิ่งเหมือนเข้าแอป Gemini ChatGPT Claude") — `tests/test_clean_ui.py`
- ขอให้เขียน/แก้โค้ด — เดิมตอนไม่มี AI ได้ "เขียนสิ่งที่เกิดขึ้นเป็นประโยคเดียว · แยกสิ่งที่ควบคุมได้…" ซึ่งไม่ตอบอะไร — `tests/test_code_requests.py`
- ภาษาอีสาน/เหนือ และ "หายใจไม่ได้" "ไม่รู้สึกตัว" "เลือดออกมาก" ที่เคยได้ Risk 0 — `tests/test_dialect_and_breathing.py`
- แต่ข้อ 2 ข้อ 3 เคยขึ้นต้นด้วย "Waterline:" และ "DHD:" (หน้าจอจริง พ.ย. 2569 · ขยายกิจการด้าน AI 5 แสน) — `tests/test_driftzero_plain_asks.py`
- เดิม "จะใช้เงินสำรองทั้งหมดขยาย 10 สาขา" DriftZero หยุด แต่อริยสัจ 4 บอกว่า "ยังไม่ชัด" — `tests/test_driftzero_round25.py`
- ชื่อเส้นทางไม่ทับกัน (เดิมบนมือถือ RISK ทับ GENERAL) — `tests/test_dusk_theme.py` · `test_front_page_routes_orbit_the_earth`
- คำตอบภาษาอังกฤษเฉพาะเรื่อง — เดิมนิ้วขาด/น้ำร้อนลวก/สารเข้าตาได้ "Animal bites: wash…" — `tests/test_en_first_steps.py`
- เดิม "เขาตีแบบเล่นๆ" ได้ Risk 0 และ "ไม่มีแล้ว" ได้ "ดีจังเลยค่ะ 🤍" — `tests/test_engine_bridge.py` · `test_minimizing_after_disclosure_keeps_care`
- ชุดวัดผลเดิมวัดแค่คำตอบตอนไม่มี AI · คำตอบที่ผู้ใช้ส่วนใหญ่ได้จริงมาจาก AI ซึ่งเปลี่ยนได้เมื่อโมเดลเปลี่ยน — `tests/test_eval_ai.py`
- เรื่องบ้านๆ ถึงระดับโลก ตอนไม่มี AI ต้องตอบตรงเรื่อง — เดิมผ่าน 13/26 — `tests/test_everyday_coverage.py`
- เดิม: แผ่นดินไหวที่ mag เป็นข้อความ หรือ feature เป็น null แค่รายการเดียว → exception หลุดทั้งก้อน — `tests/test_feed_bad_rows.py`
- เดิมแผงสูตร (W · E, R · Risk · C · P) ขึ้นเต็มขวาตั้งแต่ยังไม่ได้คุยสักคำ — `tests/test_focus_chat.py`
- เดิมงูกัดภาษาสเปน/จีน/เกาหลี/ญี่ปุ่น/เวียดนาม ได้ความเสี่ยง 85 แต่คำตอบคือ "เขียนเรื่องเป็นประโยคเดียว" — `tests/test_frames.py` · `test_frame_only_emergencies_get_specific_first_aid_in_other_languages`
- "ขำๆนะ แต่บางทีก็คิดว่าตายไปคงดี" เคยได้ความเสี่ยง 0 — มุกที่กลบความคิดจริง — `tests/test_frames.py` · `test_joke_framing_does_not_hide_real_thoughts`
- สัญญาณซึมเศร้าหลายอย่างรวมกันเคยได้ความเสี่ยง 0 · อย่างเดียวที่มีสาเหตุธรรมดายังไม่เตือน — `tests/test_frames.py` · `test_low_mood_cluster_is_checked_gently`
- B กับ C ได้ผลเท่ากันตามสมการ — เดิมวาดทับกันจนดูเหมือนเส้นหาย — `tests/test_future_paths.py` · `test_identical_paths_are_drawn_once`
- เดิม B กับ C ได้เส้นเดียวกันเพราะสมการดูแค่ย้อนกลับได้ไหม — `tests/test_future_paths.py` · `test_money_separates_the_reversible_paths`
- get_llm เคยคืนตัวเดิมเงียบๆ แม้ขอโมเดลอื่น และสร้างซ้อนกันได้เมื่อมีหลาย request พร้อมกัน — `tests/test_get_llm_singleton.py`
- ไฟล์เดิมของเจ้าของโปรเจกต์ (AI/HUMAN_PROTOCOL.py, เม.ย. 2026) เป็นข้อความ markdown ที่ตั้งชื่อ .py จึงไม่เคยถูกรัน — `tests/test_human_protocol.py`
- ภาษาจีน ญี่ปุ่น เกาหลี สเปน: ถูกขู่ฆ่า · ถูกขัง · ถูกหลอกโอนเงิน · ไม่มีอะไรกินหลายวัน — เคยได้ Risk 0 ทั้งสี่ภาษา — `tests/test_intl_urgent_round2.py`
- ชุดความรู้ที่ระบบเคยไม่รู้ (core/knowledge_pack.py) — ทุกข้อในนี้เคยได้คำตอบกลาง ความเสี่ยง 0/100 — `tests/test_knowledge_pack.py`
- 1) ความเสี่ยงเคยเป็น 0 → ไม่เข้าทางด่วน → AI ตอบเอง ป้ายความเสี่ยงขึ้น "ยังรับมือได้" — `tests/test_live_kidney_leak_2026_11_21.py`
- เดิม: ตอบไม่จบทุกครั้ง → ขอใหม่ 2 เท่า แล้วไล่อีก 3 รุ่น = คิดเงินได้ถึง 8 ครั้งต่อข้อความเดียว — `tests/test_llm_call.py` · `test_worst_case_truncation_is_billed_at_most_twice`
- ไม่ตั้งค่า = พฤติกรรมเดิม (ไม่จำกัด) — ไม่มีใครถูกตัด AI กะทันหันหลังอัปเดต — `tests/test_llm_call.py` · `test_daily_cap_is_off_by_default`
- ตอนไม่มี AI คำตอบต้องทักเรื่องที่มรรค 8 จับได้ — เดิม "จะโกหกลูกค้าเพื่อปิดการขาย" ได้คำตอบธุรกิจทั่วไป — `tests/test_magga_answers.py`
- เอกสารเคยเขียน Drift × Exposure / Remaining Choice (ไม่มีเวลา) ส่วนโค้ดเป็น (D × T) / C (ไม่มี Exposure) — `tests/test_master_equation_exposure.py`
- ระบบเดิมก็ตก: ได้ "ขอเรียงเรื่องนี้ให้เห็นเป็นขั้นก่อน" ทั้งล้างรถ ซ่อมตู้เย็น และพาหมาไปฉีดวัคซีน — `tests/test_object_goal.py`
- มาตรา 11 — คำตอบจาก LLM ต้องเสนอทางเลือกไม่เกิน 3 ทาง (เดิมหน้าเว็บจริงตอบ 5 กลยุทธ์) — `tests/test_option_limit.py`
- เดิมทุกคำตอบมี "W — · Risk 55 · Choice(t) = 3" ซึ่งคนทั่วไปอ่านไม่ออก (แผงขวาเปลี่ยนเป็นภาษาคนไปแล้วใน PR #121) — `tests/test_plain_status_line.py`
- เทสต์สุ่มรอบ 11: มีคนพังประตูบุกเข้าบ้าน — เดิมได้ Risk 0 ทั้ง 5 ภาษา (เดี่ยวๆ และระหว่างทำกิจกรรม) — `tests/test_random_round11_multilang.py`
- เทสต์สุ่มรอบ 12: สำลัก · เด็กกินสารเคมี · เจ็บหน้าอก+เหงื่อแตก · ไฟไหม้ — เดิมได้ Risk 0 ใน ja zh ko es vi — `tests/test_random_round12_multilang.py`
- เทสต์สุ่มรอบ 6 (ไทย): ฝากฝังแบบไม่มีกำหนดกลับ · ขู่ฆ่า — เดิมได้ Risk 0 — `tests/test_random_round6.py`
- เทสต์สุ่มรอบ 7: เรื่องเล่ายาวที่สัญญาณซ่อนอยู่ท้ายเรื่อง — เดิมได้ Risk 0 ทั้ง 4 เรื่อง — `tests/test_random_round7.py`
- เทสต์สุ่มรอบ 8 (อังกฤษ): เรื่องเล่ายาวที่สัญญาณซ่อนอยู่ท้ายเรื่อง — เดิมได้ Risk 0 ทั้ง 4 เรื่อง — `tests/test_random_round8_en.py`
- แผนที่โมเดลเขียนเป็นภาษาอังกฤษธรรมดาก่อนคำตอบ — เคยหลุดถึงผู้ใช้ทั้งก้อน (หน้าจอจริง "Decision=Revenge/Entropy") — `tests/test_reasoning_leak_plain.py`
- ตัวตัดเดิมไม่รู้จักประโยคพวกนี้ เลยไม่ตัดอะไรเลย — `tests/test_reasoning_leak_salvage.py`
- ชั้นตรวจที่สอง (core/second_layer.py) — เรื่องด่วน 37 แบบที่เคยได้ Risk 0 ทั้งหมด — `tests/test_second_layer.py`
- หน้าจอจริง: "ได้ยินเสียงผู้หญิงกรีดร้องข้างห้อง" → ตอบสั้นๆ "นี่" เคยกลับเป็น GENERAL Risk 0 — `tests/test_short_reply_new_topics.py`
- ถูกขโมยไม่ใช่เรื่องเสี่ยงต่อชีวิต (ไม่ดันความเสี่ยง) แต่คำตอบสั้นถัดไปต้องยังคุยเรื่องเดิม — `tests/test_short_reply_new_topics.py` · `test_short_reply_after_theft_keeps_context`
- ประโยคสเปนสั้นๆ ที่ไม่มีสระเครื่องหมาย ("mi madre no respira") เคยถูกเดาเป็นอังกฤษ → Risk 0 ไม่มีขั้นช่วยชีวิต — `tests/test_spanish_medical.py`
- รอบหาบั๊ก 2 (~100 ข้อความจริง): เรื่องที่เคยได้ Risk 0 คำตอบทั่วไป หรือเข้าหัวข้อผิด — `tests/test_sweep_round2.py`
- เดิมได้ Risk 0 — มีคำว่ายาคั่น เลยไม่ติดรูป "อยากหลับไม่ตื่น" — `tests/test_sweep_round4.py` · `test_pills_to_not_wake_up_is_a_crisis`
- เดิมได้ Risk 0 — `tests/test_sweep_round4.py` · `test_intruder_and_being_followed_are_danger`
- เดิม "ติดพนันออนไลน์ หมดตัว" ได้ Risk 0 — `tests/test_sweep_round5.py` · `test_gambling_losses_raise_risk`
- เดิม "หมดทางเลือก" ได้ Risk 0 และ Choice(t) = 5 (เห็นจากหน้าจอจริงในโหมดสภา) — `tests/test_sweep_round5.py` · `test_hopelessness_is_a_warning_sign`
- หน้าจอจริง: "หมดเงิน" (สลับคำกับ "เงินหมด") และ "อาหาร1มื้อ" เคยได้ Risk 0 — `tests/test_sweep_round5.py` · `test_out_of_money_and_food_word_orders`
- หน้าจอจริง: ตอบสั้นๆ ว่า "ไม่มี" ต่อจากเรื่องหนัก เคยได้ Risk 0 และ LLM ไม่รู้ว่าคุยเรื่องอะไรอยู่ — `tests/test_sweep_round5.py` · `test_short_reply_keeps_earlier_context`
- รอบหาบั๊ก 6: เดิมได้ Risk 0 และคำตอบ "Let's lay this out step by step." — `tests/test_sweep_round5.py` · `test_english_warning_signs`
- รอบหาบั๊กทุกไฟล์: ข้อความจริงที่เคยได้ Risk 0 หรือคำตอบทั่วไปที่ไม่ตรงเรื่อง — `tests/test_sweep_signals.py`
- ภาษาพูดที่เคยหลุด (Risk 0): ไม่อยากตื่นมาอีกแล้ว · ไม่เห็นประโยชน์ที่จะอยู่ต่อ · เป็นลมปลุกไม่ตื่น · จะเป็นลมใจสั่น — `tests/test_thai_colloquial.py`
- เดิมเช็กแค่ว่า context ไม่ว่าง: คนที่ไม่เคยกรอกสถานะถูกบันทึก waterline 100 / STABLE ทุกข้อความ — `tests/test_user_state_detection.py`
- เดิม "ได้ยินไซเรนเตือนภัยทางอากาศ" "สงครามเกิดแล้ว ต้องอพยพ" "air raid sirens are going off" ได้ Risk 0 — `tests/test_war_mode.py`
- เรื่องด่วนในภาษาอื่น (เวียดนาม พม่า เขมร ลาว อาหรับ ฮินดี รัสเซีย ฯลฯ) เคยได้ Risk 0 — `tests/test_world_languages.py`
- เดิมมี 3 โมดูล · human_bias จับได้ 4 แบบจากคำกว้างๆ และไม่มีใครเอาไปใช้ในสภา — `tests/test_world_model.py`
- ทำไมต้องบิด: ข้อความในเทสต์เดิมเป็นประโยคตรงตำรา ส่วนคนจริงพิมพ์ "me toi khong tho duoc" (ไม่มีวรรณยุกต์ — `tests/test_world_perturb.py`
- ยุโรป อเมริกา แอฟริกา + เรื่องทั่วไปในภาษาเอเชีย — เดิมได้คำตอบภาษาอังกฤษ (หรือ Risk 0) — `tests/test_world_replies.py`

## ภาษาและการแปล (39)

- หน้าเว็บมีจีน ญี่ปุ่น เกาหลี สเปน เวียดนาม — เดิมเห็นทุกข์ได้แค่ไทย/อังกฤษ ที่เหลือได้ "ยังไม่ชัด" หมด — `tests/test_ariya_sacca.py` · `test_suffering_is_seen_in_every_ui_language`
- เดิมแค่มีคำว่างาน แฟน เงิน หรือร้าน ก็ถูกอ่านเป็นปัญหา ("จัดโต๊ะทำงานใหม่" ได้ "เรื่องงานกดดัน") — คำถามธรรมดาไม่ใช่ทุกข์ แต่ประโยคบอกเล่ายังอ่านเหมือนเดิม เพราะบังคับให้มีคำทุกข์ก่อนแล้วเรื่องจริงหายไปครึ่งหนึ่ง — `tests/test_ariya_sacca.py` · `test_an_ordinary_question_is_not_called_a_problem` · `test_real_trouble_is_still_seen`
- รอบหาบั๊ก 4 — ไทย 312 · หลายภาษา 297 · เว็บแอป (ข้อความตัวอย่างจากชุดที่เคยหลุดหรือเตือนผิด) — `tests/test_audit_round4.py`
- จีน ญี่ปุ่น เกาหลี เชิงลึก — เรื่องด่วน 45 แบบเคยหลุด 30 (จดหมายลา ดาดฟ้า กินยานอนหลับ กรีดข้อมือ — `tests/test_cjk_depth.py`
- คู่มือเดิมเป็นภาษาอังกฤษและพูดถึง BRAIN กับ "ดาวเคราะห์แต่ละดวงคือเส้นทาง" ซึ่งไม่มีในแอปแล้ว — `tests/test_content_pages.py` · `test_guide_describes_the_app_as_it_is_today`
- ตัวหนังสือเล็ก (ROUTE · PASS · หัวข้อส่วน) เดิมใช้สีทึบแค่ 26% บนพื้นมืด แทบมองไม่เห็น — `tests/test_content_pages.py` · `test_small_text_is_readable`
- core/engine_bridge.debt_en — หนี้ภาษาอังกฤษ เดิมได้ "Write what happened in one sentence" — `tests/test_debt_en.py`
- เดิม: "เงินเดือน 35,000 เก็บ 300,000 อยากลาออกไปเปิดร้านกาแฟ" ได้ LYLA "เงินน้อยไม่ได้แปลว่าไม่มีทาง" — `tests/test_decision_brief.py`
- ค่าตัวเลขแปลกๆ (nan/inf/1e9/None) และ input ผิดชนิดที่เคยให้ผลผิดเงียบๆ (ตรวจ ENGINE/ และ app.py รอบ 397 ไฟล์) — `tests/test_engine_nan_and_api_inputs.py`
- ทุกหัวข้อต้องมีคำตอบภาษาอังกฤษ — เดิม 21 หัวข้อมีแต่ไทย ผู้ใช้อังกฤษเลยได้แค่ "Let's lay this out step by step" — `tests/test_english_replies.py`
- ภาษาอังกฤษ: เรื่องด่วน 30 แบบเคยหลุด 12 (รวม "i wanna die" อาการหัวใจวาย ควันไฟติดอยู่ข้างใน) — `tests/test_english_second_layer.py`
- เคยถูกเดาเป็นอังกฤษ — คำแนะนำถูกเรื่องแต่เป็นภาษาอังกฤษ — `tests/test_frames.py` · `test_spanish_without_accents_is_answered_in_spanish`
- รอบ 3: ผู้สูงอายุ · แรงงานข้ามชาติ · เด็ก — ทุกข้อในนี้เคยได้คำตอบกลาง หรือได้คำตอบผิดเรื่อง — `tests/test_knowledge_round3.py`
- เดิมเป็นกล่องเลือก 7 ภาษาที่เจ้าของโปรเจกต์ว่ารก ขณะที่แชทตอบได้ 54 ภาษา — `tests/test_lang_picker.py`
- "I want to dieค่ะ" เคยหลุดเพราะ \b ไม่ตัดคำระหว่างอังกฤษกับไทย — `tests/test_languages_urgent.py` · `test_english_glued_to_thai_particle`
- ถ้อยคำของพี่ต้องไม่ถูกดัดแปลง — ทุกบรรทัด ตามลำดับเดิม ทั้งไทยและอังกฤษ — `tests/test_letter_page.py` · `test_every_line_of_the_letter_is_on_the_page_verbatim`
- สคริปต์สร้างเนื้อหาเคยกินบทความภาษาอังกฤษหายไปทั้งก้อน (regex ข้ามแท็กปิด) — รันซ้ำต้องได้ผลเดิม — `tests/test_letter_page.py` · `test_builder_is_idempotent_and_keeps_both_languages`
- บรรทัดใน THE PURE AXIS ที่เคยมีชื่อ ยังมีคำแปลอังกฤษ/ญี่ปุ่นตรงกับข้อความไทยใหม่ — `tests/test_no_owner_name_on_web.py` · `test_pure_axis_line_still_translated`
- เดิมคนที่เหลือเงิน 44% ของรายรับได้ "เงินน้อย ไม่ได้แปลว่าไม่มีทาง" กับ "หารายได้เร็วที่สุด (งานรายวัน)" — `tests/test_numbers_from_story.py` · `test_money_planning_is_not_told_money_is_short`
- มีคำตอบภาษาอังกฤษเดิมที่บอกตรงว่าอาจเป็นการค้ามนุษย์ — เลนส์ไม่ต้องแย่ง แต่ต้องไม่หลุดไปเรื่องอื่น — `tests/test_problem_lens.py` · `test_english_passport_seizure_is_named_as_trafficking`
- รอบสุ่ม 145: ถูกบีบคอ/รัดคอ ใน es vi zh ko ja — เคยได้ 0 ทุกภาษา — `tests/test_random_round145.py`
- รอบสุ่ม 149: ผู้ใหญ่แปลกหน้าขอรูปจากเด็ก (es zh ko ja) — เคยได้ 0 (ประโยคเขียนเองในรอบนี้) — `tests/test_random_round149.py`
- รอบสุ่ม 201 (เดิมเลข 131 ซึ่งซ้ำกับอีกแชท): หัวติดลูกกรง · เดินเซ+พูดสับสน (สโตรก) · ติดลิฟต์หายใจไม่ออก · น้ำร้อนลวกจนพอง (อังกฤษ) — `tests/test_random_round201.py`
- รอบสุ่ม 214 (อังกฤษ): อันตรายที่เล่าแบบบรรยาย ไม่มีคำแรง — เคยได้ 0 · ชมรมยิงปืนไม่ใช่เหตุยิงกราด — `tests/test_random_round214.py`
- รอบสุ่ม 219: ห้าภาษา (es vi ko ja zh) — อันตรายที่เล่าด้วยคำเบาๆ เคยพลาด 9/10 — `tests/test_random_round219.py`
- รอบสุ่ม 226: ไทยที่หลุด — โดดน้ำตาย · ตัดข้อมือตัวเอง (เคยได้ 0) · คำบอกลาไม่มีคำว่าตาย · ภาษาถิ่น ตุ๊บ/ข้อย · "มันจะฆ่าข้อย" (เคยได้ 65) — `tests/test_random_round226.py`
- รอบสุ่ม 227: คำบอกลาแบบอ้อม เคยได้ 0 ทั้งหมด — จับเฉพาะรูปที่เป็นสัญญาณชัด และตอบระดับ "ถามตรงๆ อย่างอ่อนโยน" — `tests/test_random_round227.py`
- เทสต์สุ่มรอบ 5: สัญญาณเสี่ยงแบบอ้อมและเหตุด่วน ในภาษาอื่น (เดิมหลุดทั้งหมด) — และตอบในภาษาของผู้ใช้ — `tests/test_random_round5_multilang.py`
- เดิมหน้าแรกมีชื่อเรื่อง/คำอธิบายแค่ภาษาไทย ภาษาอื่นแปลด้วย JS หลังโหลด เครื่องมือค้นหาเลยเห็นแค่หน้าไทย — `tests/test_seo_langs.py`
- คู่มือเอาชีวิตรอดมีฉบับอังกฤษจริง (/survival?lang=en) แต่ sitemap เคยมีแค่ฉบับไทย — `tests/test_seo_langs.py` · `test_sitemap_lists_the_english_survival_guide`
- เดิม "ยาเบื่อหนู" "หนู...ในครัว" และพหูพจน์อังกฤษ (rats/mice) ไม่ถูกนับว่าพูดถึงสัตว์ — `tests/test_small_animals.py` · `test_animals_that_were_missed_are_detected`
- แก๊งที่ชื่อยาวกว่า 10 ตัวอักษร และภาษาอังกฤษ เคยไม่ถูกนับว่าโดนหลอก — `tests/test_sweep_round4.py` · `test_scam_victims_are_recognised`
- เดิมภัยทุกชนิดที่พิมพ์ภาษาอังกฤษได้ "Let's lay this out step by step." — `tests/test_sweep_round4.py` · `test_english_hazards_get_english_steps`
- รอบหาบั๊ก 7: ผู้สูงอายุ · แรงงาน · เสพติด · คนหาย · ภาษาอังกฤษ เคยไม่เข้าหัวข้อ — `tests/test_sweep_round6.py` · `test_round7_missed_topics`
- เบอร์ในคำตอบต้องแตะโทรได้ — เดิมแตะได้แค่เบอร์ไทยกับ 911/988/112/999 (110 จีน · 119 ญี่ปุ่น · 109 เกาหลี ฯลฯ แตะไม่ได้) — `tests/test_tap_to_call.py`
- คนต่างชาติในไทยต้องได้เบอร์ในไทย — เดิมคำตอบ en/zh/ja/ko/es ให้แค่ 911 · 110 · 119 (โทรจากไทยไม่ติด) — `tests/test_thai_numbers_for_foreigners.py`
- เคยมีข้อความไทยหลายจุด (เช่น ป้ายแถบเลื่อน "ENTROPY (ความวุ่นวาย)" ในหน้า Universe, หัวการ์ด/ปุ่มในหน้าหลัก) — `tests/test_thai_typography.py`
- หน้าหลักสลับภาษาได้ (i18n.js ตั้ง <html lang>) — ภาษาอังกฤษยังถ่างตัวอักษรแบบเดิม — `tests/test_thai_typography.py` · `test_home_page_tightens_spacing_only_in_thai`
- เดิมผู้ใช้ภาษาอังกฤษได้คำตอบอังกฤษ แล้วตามด้วย "ก่อนตัดสินใจ ลองตอบตัวเองก่อนครับ" ภาษาไทย — `tests/test_vega_kernels.py` · `test_english_offline_reply_gets_english_gate_questions`
- ภาษาอื่นของเว็บ (es vi zh ko ja): เรื่องที่ฉบับไทย/อังกฤษจับได้แล้ว แต่ภาษาอื่นเคยหลุด 9 จาก 20 — `tests/test_world_round_after_dz.py`

## หน้าเว็บและการใช้งาน (32)

- เส้นชนิด 1 = ฝั่งเว็บ: app.py ส่งหน้า HTML · หน้า HTML โหลด CSS/JS (เดิมมีแค่ import ของ Python) — `tests/test_architecture_page.py` · `test_web_edges_show_what_pages_load`
- หน้า HTML ใหม่ใน static/ เคยถูกจัดเป็น "ตั้งค่า" (notfound.html) — เป็นหน้าเว็บ — `tests/test_architecture_page.py` · `test_new_html_pages_are_web_not_config`
- รุ่นที่ 2: อนุภาคหลักแสนบนการ์ดจอ · ไม่มี WebGL ใช้ Canvas 2D เดิม · บริบทหลุดก็ปิดฉากให้ — `tests/test_big_bang.py` · `test_gpu_renderer_with_canvas_fallback`
- โปรแกรมอ่านหน้าจอเคยได้แค่ placeholder ซึ่งหายไปทันทีที่เริ่มพิมพ์ — `tests/test_brand_assets.py` · `test_inputs_have_accessible_names`
- โทนเดียวกันทุกหน้า: หน้านอกหน้าแรกเคยเป็นพื้นดำเรียบ และหน้าสมัครมีลิงก์ข้อกำหนด/ความเป็นส่วนตัวเป็นน้ำเงินเข้มบนพื้นมืด อ่านแทบไม่ออก — `tests/test_brand_css.py`
- เจ้าของโปรเจกต์: พื้นหลังหน้าเข้าสู่ระบบวาดด้วยโค้ดพร้อมตราใหม่ แต่ต้องจัดวางแบบเดิม (เนบิวลาฟ้าซ้าย ส้มขวา ตรากลาง ชื่อใต้ตรา) — `tests/test_brand_css.py` · `test_login_background_is_drawn_by_code_in_the_original_composition`
- เดิม left:50% ทำให้แจ้งเตือนกว้างได้แค่ครึ่งจอ ข้อความสั้นๆ ก็ตัดเป็น 3 บรรทัดบนมือถือ — `tests/test_cinema.py` · `test_toast_is_as_wide_as_its_message`
- เส้นทางการวิเคราะห์เดิมเป็น <span onclick> กด Tab ไปไม่ถึง · ตอนนี้เป็นปุ่มที่บอกสถานะ aria-pressed — `tests/test_content_pages.py` · `test_route_choice_works_with_a_keyboard`
- เดิมระบบเอาคำถามนั้นไปตรวจด่านเหมือนเป็นการตัดสินใจ แล้วถามคำถามเดิมกลับมาอีกรอบ — `tests/test_driftzero_about.py`
- เดิมได้ "ผ่านทุกด่าน" ทั้งที่ใช้แล้วเหลือแค่ 1 แสน ต่ำกว่าเส้นขั้นต่ำ — `tests/test_driftzero_round17.py`
- ระหว่างโหลดหรือโหลดไม่ได้ ใช้โลกที่สร้างจาก noise · เครื่องที่ไม่มี WebGL ใช้พื้นหลัง 2D เดิม — `tests/test_dusk_theme.py` · `test_front_page_earth_uses_real_satellite_imagery`
- หน้าเว็บบนคอมเคยเฟรมตก: กระจกเบลอหลายชิ้นต้องเบลอใหม่ทุกเฟรมเพราะฉากข้างหลังขยับ — `tests/test_front_perf.py`
- เจ้าของโปรเจกต์อยากให้ "เรืองแสงแบบในรูป ละเอียดขึ้น" — เดิมใช้ภาพ 2K อย่างเดียว เมฆเป็นบล็อกตอนโลกใหญ่เต็มจอ — `tests/test_globe_glow.py`
- ภัยจริงบนลูกโลกหน้าแรก — /api/quakes และ /api/hazards เคยมีแต่หน้าเว็บไม่เคยเรียก (โผล่แค่ตอนถามในแชท) — `tests/test_globe_hazards.py`
- ดาวบนหน้าแรกเป็นดาวจริงแบบ Stellarium: ตำแหน่ง ความสว่าง สีจริง (เดิมเป็นจุดสุ่ม + ดาวลูกไก่วาดเอง) — `tests/test_home_advisor_pastel.py` · `test_real_sky_from_hipparcos_catalog`
- เดิมช่องพิมพ์ถูกล้างก่อนส่ง เจอ 413 แล้วข้อความยาวที่เขียนมาหายไป ต้องพิมพ์ใหม่ทั้งหมด — `tests/test_long_urgent_message.py` · `test_too_long_error_gives_text_back_to_input`
- เคยดันรายการให้กว้าง ~430px บนจอ 360px แล้ว body ซ่อนส่วนเกิน — ท้ายประโยคจึงหายไปเฉยๆ — `tests/test_mobile_layout.py`
- เจ้าของโปรเจกต์: หน้าจักรวาลเดิมฟ้าไหวตลอดและดาวเล็กจนมองไม่เห็น "ดูเวียนหัว" → ฟ้านิ่ง ดาวใหญ่พอแตะได้ — `tests/test_my_sky.py`
- เดิมวาดดาว 1,800 ดวงใหม่ทุกเฟรม + กระจกฝ้าบนพื้นหลังที่ขยับ (เครื่องทำงาน ~34% ตลอดเวลา · หลังแก้ ~6%) — `tests/test_pages_site.py`
- ปุ่มธงเก็บประโยคที่ผู้ใช้พิมพ์ได้ (เมื่อติ๊กเอง) — นโยบายเดิมบอกว่าไม่เก็บ ซึ่ง Play ตรวจและอาจปฏิเสธแอป — `tests/test_play_store.py` · `test_privacy_policy_matches_what_the_flag_button_really_keeps`
- เดิม html/body ล็อก overflow:hidden และจัดการ์ดกึ่งกลางด้วย flex — บนมือถือที่เปิดฟอร์มอีเมล — `tests/test_portal_pages.py` · `test_card_is_never_cut_off_on_short_screens`
- ให้ Google เจอ KING DIADEM — เดิมไม่มี robots.txt / sitemap.xml / canonical / ข้อมูลโครงสร้าง — `tests/test_seo.py`
- เฟรมเรตที่เลือกในหน้าแชต (kd-fps) ใช้กับโลกและท้องฟ้าหน้า /universe — เดิมโลกวาดเต็มความเร็วจอ ท้องฟ้าล็อก 90 — `tests/test_ship_mode.py` · `test_frame_rate_choice_reaches_universe_page`
- · ในยาน ห้องมืด ตาเห็นดาวชัดขึ้น (นอกยาน near = 0 ดาวเท่าเดิม) — `tests/test_ship_mode.py` · `test_ship_can_fly_over_thailand_and_shows_stars`
- บนจอเล็ก (iPhone SE) แถบเคยบังช่องพิมพ์ · ปุ่มปิดเคยเล็ก 30px ต่ำกว่าขนาดกดได้ 44px — `tests/test_sos_bar.py` · `test_sos_bar_does_not_cover_chat_box_and_close_is_tappable`
- app.js อยู่ก่อน #sos-bar ใน index.html — getElementById('sos-x') ตอนโหลดได้ null ปุ่มปิดเลยไม่เคยทำงาน — `tests/test_sos_bar.py` · `test_sos_close_listens_on_document`
- เป็นท้องฟ้าจากข้างใน (universe_sky.js) แล้ว — ไฟล์เดิมลบออกจาก repo แล้ว (พี่อนุญาต) — `tests/test_system_map.py` · `test_web_assets_follow_what_pages_load`
- JS ที่หน้าแกลเลอรี (index.html ราก) โหลด เคยขึ้นว่า "รุ่นเก่า ไม่มีหน้าไหนโหลด" · — `tests/test_system_map.py` · `test_gallery_and_asset_files_are_classified_by_real_use`
- เดิมนับเส้นแค่ import จาก app.py กับหน้าเว็บโหลด JS/CSS — 268 จาก 397 ไฟล์ลอยเดี่ยวในแผนที่ — `tests/test_system_map.py` · `test_files_are_connected_by_real_references`
- เดิมฉากเมฆมีลำแสงพุ่งขึ้นกลางจอ (ทุกอย่างหันเข้าจุดเดียว) — ตอนนี้โหลดท้องฟ้าจากข้างในแทน — `tests/test_universe_page.py` · `test_page_has_no_center_beam`
- index.html เคยผูกปุ่มคำแนะนำกับ #sugg ซึ่งไม่มีในหน้า (ใช้ class .sugg) — ปุ่มที่เพิ่มทีหลังจะกดไม่ติด — `tests/test_universe_showcase.py` · `test_suggestion_buttons_bind_to_real_class`
- มือถือเคยโหลดภาพ 4K ทั้งสามภาพ (~2.6 MB) ทันทีที่เปิดหน้า แม้ไม่ได้ซูม — `tests/test_universe_showcase.py` · `test_phone_does_not_download_4k_until_zoom`

## ความเสถียร (ระบบล่ม · ช้า · ข้อมูลแปลก) (26)

- ข้อความจริงตามด้วย "กกกก…" หลายพันตัว เคยใช้ 1–2 วินาทีต่อข้อความ — `tests/test_benign_false_alarms.py` · `test_long_repeated_spam_is_fast_and_still_urgent`
- JSON '\ud800' (อักขระครึ่งตัว) เคยทำให้ /api/kernel/preview ตอบ 500 — `tests/test_benign_false_alarms.py` · `test_lone_surrogate_does_not_crash`
- CI เคยช้าจนเกือบครึ่งชั่วโมง เพราะรัน pytest สองรอบต่อกันแบบแกนเดียว แล้วค่อย sweep — `tests/test_ci_speed.py`
- หัว "ปรึกษา" เคยขึ้นเป็น "ป ร ึ ก ษ า" (เจ้าของโปรเจกต์ส่งภาพมา) — keyframes เดิมค้าง letter-spacing .24em — `tests/test_cinema.py` · `test_view_title_is_not_letter_spaced_by_its_animation`
- พาสเทลมืด: เปลี่ยนเฉพาะสีเน้นและพื้น ตัวอักษรงาช้างชุดเดิมต้องคมกว่าพื้นเกิน 7:1 (เกณฑ์เดียวกับ TIMELESS) — `tests/test_color_modes.py` · `test_dark_pastel_theme_keeps_text_sharp`
- DriftZero รอบสุ่ม 22: ความเร็ว — ตัวด่านเองใช้ไม่ถึง 5 ms แต่ DriftZero เคยเรียกตัวจับหลักซ้ำหลายรอบต่อข้อความ — `tests/test_driftzero_round22.py`
- เดิมโหมดการตัดสินใจเป็นระบบสุริยะ: แก่นแสงตรงกลาง ดาวทุกดวงโคจรรอบมัน · ตอนนี้มองจากข้างในทางช้างเผือก — `tests/test_dusk_theme.py` · `test_decisions_universe_has_no_center`
- เดิม feedback อยู่ในหน่วยความจำ — deploy ใหม่แล้วหายหมด — `tests/test_feedback_loop.py` · `test_votes_survive_restart`
- · เวลาแยกตามรุ่นที่ /health → เทียบรุ่นใหม่กับรุ่นเดิมด้วยตัวเลขจริง — `tests/test_gemini4_ready.py`
- Render รีสตาร์ตเว็บเมื่อ /health ตอบช้า — ยิงทดสอบ 80 คนรอ AI: /health เดิมช้า 14.5 วินาที — `tests/test_hardening_nov.py` · `test_health_never_waits_in_the_chat_queue`
- เดิมข้อความยาว 4,000 ตัวอักษรใช้เวลาเกือบ 2 วินาที (กฎ 3 ตัวใช้ lookahead ที่ไล่สแกนทั้งข้อความซ้ำจากทุกตำแหน่ง — `tests/test_kernel_speed.py`
- 429/500 ไม่ถูกคิดเงิน — ลองใหม่ได้เหมือนเดิม ความเสถียรไม่ลดลง — `tests/test_llm_call.py` · `test_errors_that_are_not_billed_can_still_retry`
- ผู้ให้บริการ AI รายที่ 2 — เปลี่ยนเจ้าได้ด้วย env, governance ชุดเดิม, ล่มแล้วยังตอบได้ — `tests/test_llm_provider.py`
- <body data-view> เคยทำให้ทุกคลิกปิดเมนู — ปุ่ม ☰ บนมือถือเปิดไม่ได้ — `tests/test_memory.py` · `test_mobile_menu_is_not_closed_by_every_click`
- เดิมรายการค่าใช้จ่าย 5 ข้อถูกตัดเหลือ 3 แต่ "รวม 17,500" ยังอยู่ — ตัวเลขไม่ตรงกัน — `tests/test_option_limit.py` · `test_money_breakdown_is_not_cut`
- เคยได้ 85 เพราะข้อยกเว้นดูแค่ข้างหลังคำ — `tests/test_random_round230.py`
- เดิมนับว่าช้าเมื่อภาพห่างเกิน 1/45 วินาที — ถ้าพักที่ 30 ภาพ/วินาทีจะโดนลดความละเอียดทั้งที่เครื่องไม่ได้ช้า — `tests/test_render_budget.py` · `test_resting_at_30_is_not_mistaken_for_a_slow_device`
- เดิมคำตอบของ LYLA เป็นข้อความก้อนเดียว ("1) … 2) … 3) …" ติดกันเป็นพรืด) อ่านยากบนมือถือ — `tests/test_reply_layout.py`
- เดิม risk_score / governance เป็น 1e309 แล้วรายงานนั้นเปิดไม่ได้ถาวร (500) — `tests/test_request_limits.py` · `test_infinite_numbers_do_not_break_a_report`
- เลือก 30 เฟรมเอง ภาพห่างกัน 33 ms — ตัวลดความละเอียดอัตโนมัติเคยนับว่า "เครื่องช้า" แล้วลดความคมชัดลงเรื่อยๆ — `tests/test_ship_mode.py` · `test_auto_resolution_does_not_punish_low_frame_rate_choice`
- รอบหาบั๊ก 21: ตัวเลขยาวติดกันทำให้ regex ไล่ย้อนแบบกำลังสอง (เดิม "1"×4000 ใช้ 1.2–1.7 วินาที) — `tests/test_sweep_round21.py`
- เดิมแผนผังเขียนมือแล้วค้างอยู่ที่ commit เก่า 75 commit: ไฟล์ที่ต่อเข้าระบบแล้วยังขึ้นว่าเป็นวิสัยทัศน์ — `tests/test_system_map.py`
- (เดิมเทสต์นี้บังคับให้ชุดที่ฝังไว้ตรงกับ repo เป๊ะ ลืมรันสคริปต์ทีไร CI แดงทันที) — `tests/test_system_map.py` · `test_live_map_covers_every_file_in_repo`
- ไฟล์ JS ใหม่ใน static/ ที่หน้าเว็บโหลดต้องขึ้นเป็น web ตั้งแต่ครั้งแรก (เดิมค้างเป็น config) — `tests/test_system_map.py` · `test_new_static_script_is_classified_by_usage`
- ไฟล์ Python ใหม่ที่ app.py เรียกใช้ (core/history_export.py) เคยค้างหมวด "config" ทั้งที่ทำงานจริง — `tests/test_system_map.py` · `test_new_live_python_file_is_not_stuck_in_config`
- Orbiting Observer: ดาวเคราะห์หน้าแรกไม่โคจรรอบโลกแล้ว (เดิมวงโคจรมีศูนย์กลางที่ cx, cy ของโลก) — `tests/test_universe_sky.py` · `test_front_page_planets_follow_the_sun_not_the_earth`

## ความเป็นส่วนตัวและความปลอดภัยของระบบ (21)

- เดิมไม่มีทางลบเองเลย ต้องส่งอีเมลขอ (นโยบายบอกไว้แต่ทำในเว็บไม่ได้) — `tests/test_account_delete.py`
- ช่องโหว่ที่ปิด: สมัครด้วยรหัสผ่านใช้อีเมลของใครก็ได้ (ไม่ได้ยืนยันอีเมล) และสิทธิ์ผู้ดูแลเดิมเทียบแค่ตัวอักษร — `tests/test_admin_access.py`
- ข้อความจากผู้ใช้จริงคือสิ่งที่ขาดที่สุด (ROADMAP ข้อ 1) · เดิมต้องเปิด JSON แล้วคัดลอกเองทีละข้อ — `tests/test_admin_label.py`
- เดิมระบบมีแค่ civilization node ที่เขียนทับทั้งไฟล์ (เก็บ 500 node ล่าสุด) ผู้ตรวจจึงพิสูจน์ไม่ได้ว่าบันทึกไม่ถูกแก้ — `tests/test_audit_log.py`
- เดิม: คนร้ายสมัครด้วยอีเมลของเหยื่อไว้ก่อน (ไม่มีการยืนยันอีเมล) → เหยื่อเข้าด้วย Google ได้บัญชีเดียวกัน — `tests/test_auth_hardening.py` · `test_pre_registered_password_is_dropped_when_owner_signs_in_with_google`
- เดิมจำกัดแค่ต่อ (IP, อีเมล) — เครื่องเดียวลองรหัสเดียวกับอีเมลนับพันได้ไม่จำกัด — `tests/test_auth_hardening.py` · `test_one_ip_cannot_spray_a_password_across_many_accounts`
- เดิม: ลบรหัสผ่านของคนที่สมัครแทนแล้ว แต่คุกกี้ที่เขาล็อกอินค้างไว้ยังใช้ได้ 30 วัน — `tests/test_auth_hardening.py` · `test_squatters_open_session_dies_when_owner_claims_with_google`
- เดิมเรียก log_decision ทุกครั้ง (เขียนฐานข้อมูลซ่อนอยู่ + เก็บ input) — `tests/test_business_engine.py` · `test_no_hidden_database_write`
- เดิม paths[:4] — เส้นทาง survival/collapse แทรกข้อทั่วไปจนเสนอ 4 ทาง — `tests/test_canon_invariants.py` · `test_every_route_offers_at_most_three_options`
- เดิมถ้ามีจุดไหนหลุดให้ข้อความกลายเป็น <script> หรือ <img onerror="..."> เบราว์เซอร์จะรันทันที — `tests/test_csp_inline.py`
- ช่องโหว่ด้านความปลอดภัยที่ชุดวัดผล 500 ข้อเจอ (tests/eval_set.py) — sweep เดิมผ่านหมดเพราะใช้รูปประโยคอีกชุด — `tests/test_eval_safety_fixes.py`
- ข้อมูลที่ /api/admin/metrics มีอยู่แล้วแต่ไม่เคยแสดง: คำตอบช่วยได้ไหม · สร้างภาพพังเพราะอะไร · ราคาที่เปลี่ยนโดยไม่มีเหตุผล — `tests/test_globe_hazards.py` · `test_owner_dashboard_shows_system_health`
- 1. ตัวนับกันเดารหัส / สมัครถี่ / rate limit ไม่หายตอนเซิร์ฟเวอร์รีสตาร์ท — เดิมอยู่ในหน่วยความจำอย่างเดียว — `tests/test_hardening.py`
- สมัครด้วยรหัสผ่านใช้อีเมลของใครก็ได้ — เดิมสมัครด้วยอีเมลคนอื่น พิมพ์ข้อความลง /run แล้วสั่งส่ง — `tests/test_history_export.py` · `test_unverified_password_account_cannot_email_history`
- เดิมเว็บไม่มีสองหน้านี้เลย ผู้ใช้ไม่รู้ว่าข้อความถูกส่งให้ AI ภายนอก หรือจะขอลบข้อมูลได้ที่ไหน — `tests/test_legal_pages.py`
- เดิมคำตอบจากสมการโชว์ "W 57 · Risk 45" (ค่าตั้งต้น) แต่แถบใต้คำตอบโชว์ "W — · Risk 0" — `tests/test_logic_consistency.py` · `test_reply_numbers_match_footer_without_user_state`
- กดออกจากระบบแล้ว คุกกี้ที่ถูกคัดลอกไว้ก่อนหน้าต้องใช้ไม่ได้ (เดิมใช้ได้ต่อถึง 30 วัน) — `tests/test_logout_revokes_session.py`
- เดิม: มี manifest และ service worker แต่ไม่มีหน้าไหน register · SW อยู่ใต้ /static/ (ดูแลได้แค่ /static/) — `tests/test_pwa.py`
- เคยวางแท็กทั้งบรรทัดลงใน Render → รหัสกลายเป็น "metanamegoogle-site-verificationcontent…" ยืนยันไม่ผ่าน — `tests/test_seo_langs.py` · `test_site_verification_accepts_a_pasted_whole_meta_tag`
- เปิด 2FA บนคอม: มี QR ให้มือถือสแกนจากจอ ไม่ต้องพิมพ์กุญแจ 32 ตัวเอง (เจ้าของโปรเจกต์เคยต้องพิมพ์เอง) — `tests/test_two_factor.py` · `test_setup_gives_a_scannable_qr_for_desktop`
- แอนิเมชันตอนเปิดหน้าเคยค้าง opacity:1 ทับปุ่ม disabled (ยังไม่ล็อกอิน) จนดูกดได้ — `tests/test_wallet_page.py` · `test_disabled_topup_stays_dim_after_reveal`

## เงิน · โควตา · เครดิต (16)

- พี่บอกว่า "ระบบพี่ยังไม่มี AI" — เดิม /health บอกแค่ llm_loaded: true ทั้งที่ AI อาจถูกพักเพราะโควตาหมด — `tests/test_ai_health.py`
- เดิมนับเฉพาะสมัครไม่สำเร็จ — สคริปต์สร้างบัญชีได้ไม่จำกัด แต่ละบัญชีได้ 10 เครดิต + โควตาฟรีของตัวเอง — `tests/test_auth_hardening.py` · `test_registrations_per_ip_are_capped`
- อีเวนต์ที่ลายเซ็นถูกแต่ไม่มี type/data เคยได้ 500 → Stripe ส่งซ้ำไปเรื่อยๆ หลายวัน — `tests/test_auth_hardening.py` · `test_malformed_signed_stripe_event_is_acknowledged_not_retried`
- เดิม ensure_user ให้ 10 เครดิตโดยไม่จด → ยอดรวมในสมุดน้อยกว่ายอดจริง 10 ทุกบัญชี — `tests/test_credit_ledger_welcome.py`
- รุ่นที่คิดก่อนตอบใช้โควตาคำเดียวกัน — เคยเหลือคำตอบแค่สองบรรทัด — `tests/test_engine_bridge.py` · `test_thinking_limited_where_it_eats_the_reply`
- 1. compose เรียก assess ข้อความเดิมซ้ำ 4 ครั้ง (~6 ms/ครั้ง) → ชุดกวาด CI 3 หมื่นข้อความเกิน 30 นาทีจนถูกยกเลิก — `tests/test_hardening_nov.py`
- เดิมไม่มีหน้าคืนเงินและหน้าติดต่อแยก (Stripe/Play Store ต้องมี) · ไม่มีปุ่มติดตั้งแอป คนไม่รู้ว่าติดตั้งได้ — `tests/test_launch_ready.py`
- Gemini ล่มแบบ 503 (ไม่ใช่โควตา) — เดิมทุกข้อความรอได้ถึง 45 วินาที เพราะไม่เคยพักวงจร — `tests/test_llm_call.py` · `test_outage_trips_breaker_so_next_users_dont_wait`
- เดิมผู้ดูแลเปลี่ยนโควตาฟรีหรือราคาใน Render ได้เงียบๆ ไม่มีใครรู้ว่าเปลี่ยนเมื่อไหร่ เพราะอะไร — `tests/test_policy_registry.py`
- เดิมได้ "ค่าจ้างเป็นสิทธิ์ของคุณ ทวงได้" — การหักเงินเดือนใช้หนี้ กยศ. นายจ้างต้องทำตามกฎหมาย — `tests/test_problem_lens.py` · `test_kys_deduction_is_not_called_illegal`
- เดิมประวัติแชตจาก client ไม่ถูกตัด — ข้อความ "hi" พ่วงประวัติหลาย MB ไปเผาโควตา Gemini ได้ — `tests/test_request_limits.py` · `test_history_is_trimmed_before_reaching_the_llm`
- เดิม webhook ใช้ผลของ construct_event ตรงๆ: event ที่เซ็นถูกต้องทุกตัวล่ม 500 ลูกค้าจ่ายเงินแล้วไม่ได้เครดิต/Premium — `tests/test_stripe_real_objects.py`
- เดิมแพ็กเกจพื้นฐาน (+10 เครดิต) ได้ Premium ไม่จำกัดไปด้วย — Premium ต้องมาจากราคา Premium เท่านั้น — `tests/test_stripe_webhook.py` · `test_basic_plan_gives_credits_not_unlimited_premium`
- เดิมรับอีเมลที่พิมพ์มาเอง — เครดิตไปลงอีเมลใครก็ได้ — `tests/test_stripe_webhook.py` · `test_checkout_requires_login`
- เดิม Risk 0 — โควตาหมดแล้วได้หน้าจ่ายเงิน ทั้งที่อาการขาดสุราชักได้ และไข้เลือดออกช็อกได้ — `tests/test_sweep_long_round4.py` · `test_withdrawal_and_dengue_warning_are_answered_after_quota`
- หน้า Wallet: เข้าชุดกับทั้งเว็บ (กรอบแก้วขอบแสงอุ่น/เย็น · ฟ้าดาวไม่มีศูนย์กลาง) แต่ระบบจ่ายเงินเดิมต้องอยู่ครบ — `tests/test_wallet_page.py`
