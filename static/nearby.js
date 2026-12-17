/* หน้า /nearby — ภัยใกล้ตัว (core/geo_risk.py)
 * ตำแหน่ง: ขอจากเบราว์เซอร์เมื่อผู้ใช้กดปุ่มเท่านั้น · ปัดเป็น 0.1° ที่นี่ก่อนส่ง (เซิร์ฟเวอร์ปัดซ้ำอีกชั้น) · ไม่เก็บใน localStorage
 * ภาษา: ใช้ค่าเดียวกับหน้าแรก (localStorage 'kd_lang') · คำแปลอยู่ในไฟล์นี้ทั้งหมด 13 ภาษา · อาหรับเขียนขวาไปซ้าย (dir=rtl)
 * CSP: ไม่มี onclick ใน HTML — ผูกด้วย addEventListener ทั้งหมด */
(function () {
  'use strict';
  var LANGS = ['th', 'en', 'ja', 'zh', 'ko', 'es', 'vi', 'my', 'lo', 'km', 'hi', 'id', 'ar'];

  var T = {
    th: {
      back: '← KING DIADEM', title: 'ภัยใกล้ตัว', lead: 'เช็กความร้อน ฝุ่น ฝนหนัก ลมแรง แผ่นดินไหว พายุ และน้ำท่วม ตรงจุดที่คุณอยู่หรือกำลังจะไป',
      use_gps: 'ใช้ตำแหน่งตอนนี้', or: 'หรือ', search_ph: 'พิมพ์ชื่อเมือง เช่น เชียงใหม่', search: 'ค้นหา',
      privacy: 'ตำแหน่งถูกปัดเป็นช่องราว 11 กม. ก่อนส่ง ไม่บันทึก ไม่ต้องล็อกอิน',
      choices_h: 'ทางที่ยังทำได้', hotlines_h: 'เบอร์ฉุกเฉิน', trip_h: 'กำลังจะเดินทาง?',
      trip_lead: 'พิมพ์ปลายทาง แล้วดูว่าที่นั่นมีภัยที่ที่นี่ไม่มีไหม', trip_ph: 'ปลายทาง เช่น ภูเก็ต',
      watch: 'เช็กซ้ำให้ทุก 15 นาทีระหว่างเปิดหน้านี้ไว้',
      watch_note: 'ถ้าระดับภัยสูงขึ้น หน้าจะแจ้งเตือน (ต้องเปิดหน้านี้ไว้ ระบบไม่ส่งแจ้งเตือนตอนปิดหน้า)',
      push_h: 'ให้ระบบทักเมื่อมีภัยใกล้คุณ', push_lead: 'มีแผ่นดินไหวที่รู้สึกได้ หรือพายุ น้ำท่วม ไฟป่า ระดับส้มหรือแดงใกล้ช่องตำแหน่งนี้ ระบบจะส่งแจ้งเตือนเข้าเครื่อง แม้ปิดหน้านี้แล้ว · ถ้าพยากรณ์ว่าฝุ่น PM2.5 ถึงระดับแดง ร้อนจัดจนอันตราย หรือฝนหนักมาก จะเตือนตอนกลางวัน วันละครั้ง', push_on: 'เปิดแจ้งเตือน', push_update: 'ใช้ตำแหน่งนี้แทน', push_off: 'ปิดแจ้งเตือน', push_note: 'แผ่นดินไหวแจ้งหลังเกิดแล้ว ไม่ใช่เตือนล่วงหน้า และอาจช้าหลายนาที · เก็บแค่ช่องตำแหน่งราว 11 กม. ไม่ผูกบัญชี กดปิดแล้วลบทันที', push_ios: 'บน iPhone: กดแชร์ แล้ว "เพิ่มไปยังหน้าจอโฮม" เปิดจากไอคอนนั้น แล้วกลับมาหน้านี้ (ต้อง iOS 16.4 ขึ้นไป)', push_unsupported: 'เบราว์เซอร์นี้ยังรับแจ้งเตือนจากเว็บไม่ได้', push_denied: 'เครื่องยังไม่อนุญาตให้แจ้งเตือน เปิดได้ในการตั้งค่าของเบราว์เซอร์', push_done: 'เปิดแล้ว ส่งข้อความทดสอบเข้าเครื่องแล้ว', push_done_quiet: 'เปิดแล้ว แต่ข้อความทดสอบยังไม่ถึงเครื่อง ลองกดใหม่อีกครั้ง', push_offed: 'ปิดแล้ว ลบช่องตำแหน่งออกจากระบบแล้ว', push_unavailable: 'ตอนนี้ระบบแจ้งเตือนปิดอยู่',
      about_h: 'ข้อมูลมาจากไหน',
      src_weather: 'ความร้อน ฝน ลม ฟ้าคะนอง ฝุ่น PM2.5: พยากรณ์ 24 ชม. จาก Open-Meteo',
      src_quake: 'แผ่นดินไหว: USGS (และชินโดะจาก JMA ในญี่ปุ่น) ย้อนหลัง 24 ชม.',
      src_gdacs: 'พายุ น้ำท่วม ไฟป่า ภูเขาไฟ ภัยแล้ง: GDACS (UN OCHA และคณะกรรมาธิการยุโรป)',
      src_rules: 'เกณฑ์: ดัชนีความร้อนของกรมอุตุนิยมวิทยา · PM2.5 เฉลี่ย 24 ชม. ของกรมควบคุมมลพิษ · ระยะของแผ่นดินไหวและพายุเป็นค่าประมาณแบบระวังไว้ก่อน',
      src_official: 'ประกาศของหน่วยงานในพื้นที่สำคัญกว่าหน้านี้เสมอ',
      locating: 'กำลังหาตำแหน่ง…', checking: 'กำลังเช็กภัย…', searching: 'กำลังค้นหา…',
      no_gps: 'เบราว์เซอร์นี้หาตำแหน่งไม่ได้ — พิมพ์ชื่อเมืองแทนได้เลย',
      gps_denied: 'ไม่ได้รับอนุญาตให้ใช้ตำแหน่ง — พิมพ์ชื่อเมืองแทนได้เลย',
      no_place: 'ไม่พบชื่อนี้ ลองพิมพ์ชื่อจังหวัดหรือเมืองใหญ่', failed: 'ตอนนี้เช็กไม่ได้ ลองใหม่อีกครั้งนะคะ',
      busy: 'มีคนเช็กถี่เกินไป รอสักครู่แล้วลองใหม่นะคะ',
      lv_none: 'ไม่พบภัย', lv_watch: 'เฝ้าดู', lv_warn: 'ระวัง', lv_danger: 'อันตราย', lv_unknown: 'ยังไม่รู้',
      st_clear: 'ไม่พบประกาศหรือค่าที่เกินเกณฑ์ ในข้อมูลที่ตรวจทุกแหล่ง',
      st_clear_partial: 'ไม่พบภัยในข้อมูลที่ดึงได้ แต่บางแหล่งดึงไม่ได้ จึงยังบอกไม่ได้ว่าปลอดภัย',
      st_unknown: 'ดึงข้อมูลไม่ได้เลยตอนนี้ จึงบอกไม่ได้ว่ามีภัยหรือไม่ — ติดตามประกาศในพื้นที่',
      st_watch: 'มีเรื่องที่ควรรู้ไว้ ยังไม่ถึงขั้นต้องเปลี่ยนแผน', st_warn: 'มีภัยที่ควรระวัง ลองดูทางเลือกด้านล่าง',
      st_danger: 'มีภัยระดับอันตรายใกล้จุดนี้ ทำตามประกาศของหน่วยงานในพื้นที่ก่อน',
      missing: 'ดึงไม่ได้ตอนนี้: ', src_weather_s: 'สภาพอากาศ', src_air_s: 'ค่าฝุ่น', src_quakes_s: 'แผ่นดินไหว', src_gdacs_s: 'ภัยพิบัติ (GDACS)',
      area: 'บริเวณ', checked: 'เช็กเมื่อ',
      hz_heat: 'ความร้อนจัด', hz_haze: 'ฝุ่น PM2.5', hz_rain: 'ฝนหนัก', hz_wind: 'ลมแรง', hz_thunder: 'พายุฝนฟ้าคะนอง',
      hz_quake: 'แผ่นดินไหว', hz_tsunami: 'สึนามิ', hz_storm: 'พายุหมุนเขตร้อน', hz_flood: 'น้ำท่วม', hz_wildfire: 'ไฟป่า',
      hz_volcano: 'ภูเขาไฟ', hz_drought: 'ภัยแล้ง',
      m_feels: 'รู้สึกถึง {v}°C ในช่วง 24 ชม.', m_pm: 'เฉลี่ย 24 ชม. {v} µg/m³', m_rain: 'ฝนรวม {v} มม. ใน 24 ชม.', m_flash: ' · มีช่วงตกหนักมาก อาจท่วมฉับพลัน',
      m_gust: 'ลมกระโชกถึง {v} กม./ชม.', m_thunder: 'พยากรณ์มีพายุฝนฟ้าคะนองใน 24 ชม.', m_quake: 'ขนาด {v} ห่าง {km} กม. เมื่อ {h} ชม. ก่อน',
      m_tsunami: 'มีสัญญาณสึนามิจากแผ่นดินไหวห่าง {km} กม. — มีผลเฉพาะคนที่อยู่ริมทะเล', m_far: 'ห่าง {km} กม.', m_alert: 'ระดับเตือน GDACS: ',
      al_green: 'เขียว', al_orange: 'ส้ม', al_red: 'แดง', guide_en: '(คำแนะนำเป็นภาษาอังกฤษ)',
      c_go_ahead: 'ไปตามแผนได้ แต่ถ้าเห็นอะไรผิดปกติ หยุดก่อนแล้วเช็กใหม่', c_recheck: 'เช็กซ้ำก่อนออกจากที่พัก สภาพอากาศเปลี่ยนได้ภายในไม่กี่ชั่วโมง',
      c_go_with_care: 'ไปได้ แต่เตรียมของตามคำแนะนำในแต่ละภัย', c_prepare_kit: 'เตรียมน้ำ ยาประจำตัว ไฟฉาย แบตสำรอง ไว้ใกล้ตัว',
      c_delay_travel: 'เลื่อนการเดินทางหรือกิจกรรมกลางแจ้งออกไปก่อน — เลื่อนแล้วกลับมาทำทีหลังได้เสมอ',
      c_tell_someone: 'บอกคนที่ไว้ใจว่าคุณอยู่ไหนและจะกลับเมื่อไหร่', c_follow_officials: 'ทำตามประกาศของหน่วยงานในพื้นที่ก่อนเสมอ',
      c_move_safe: 'ถ้าอยู่ในจุดเสี่ยง ย้ายไปที่ปลอดภัยกว่าเมื่อทำได้อย่างปลอดภัย',
      hl_disaster: 'ปภ. (ภัยพิบัติ)', hl_medical: 'เจ็บป่วยฉุกเฉิน', hl_police: 'ตำรวจ', hl_intl: 'เบอร์ฉุกเฉินสากล (มือถือ)',
      t_no_alerts: 'ไม่พบภัยที่ปลายทาง', t_go_prepared: 'ไปได้ แต่ที่ปลายทางมีเรื่องที่ควรรู้ไว้',
      t_both_risky: 'ทั้งที่นี่และปลายทางมีภัยระดับระวัง', t_delay_if_you_can: 'ปลายทางมีภัยมากกว่าที่นี่ ถ้าเลื่อนได้ เลื่อนก่อนดีกว่า',
      t_dont_go_now: 'ปลายทางมีภัยระดับอันตราย ยังไม่ควรไปตอนนี้', t_dest_unknown: 'ยังดึงข้อมูลปลายทางได้ไม่ครบ จึงบอกไม่ได้ว่าไปได้',
      t_check_failed: 'เช็กเส้นทางไม่ได้ตอนนี้', t_km: 'ระยะทางตรงราว {km} กม.', t_new: 'ภัยที่ปลายทางแต่ที่นี่ไม่มี: ',
      trip_first: 'เช็กตำแหน่งตอนนี้ก่อน แล้วค่อยใส่ปลายทาง',
      notify_title: 'ภัยใกล้ตัว: ระดับสูงขึ้น', notify_body: 'ตอนนี้อยู่ที่ระดับ {lv} — เปิดดูทางเลือก'
    },
    en: {
      back: '← KING DIADEM', title: 'Hazards near you', lead: 'Check heat, PM2.5 haze, heavy rain, strong wind, earthquakes, storms and floods where you are or where you are going',
      use_gps: 'Use my location', or: 'or', search_ph: 'Type a city, e.g. Chiang Mai', search: 'Search',
      privacy: 'Your location is rounded to a ~11 km grid before it is sent. Nothing is saved. No login needed.',
      choices_h: 'What you can still do', hotlines_h: 'Emergency numbers', trip_h: 'Travelling?',
      trip_lead: 'Type your destination to see hazards there that you do not have here', trip_ph: 'Destination, e.g. Phuket',
      watch: 'Re-check every 15 minutes while this page is open',
      watch_note: 'If the level rises, the page alerts you (the page must stay open — no alerts are sent when it is closed)',
      push_h: 'Get a message when danger is near', push_lead: 'If a felt earthquake, or an orange or red storm, flood or wildfire alert happens near this area, you get a notification, even with this page closed · If the forecast shows red-level PM2.5, dangerous heat or very heavy rain, you get one daytime alert per day', push_on: 'Turn on alerts', push_update: 'Use this location instead', push_off: 'Turn off alerts', push_note: 'Earthquake alerts come after it happens, not as an early warning, and may be several minutes late · Only an ~11 km area is kept, with no account; turning off deletes it', push_ios: 'On iPhone: tap Share, then "Add to Home Screen", open from that icon and come back here (iOS 16.4 or later)', push_unsupported: 'This browser cannot receive web notifications yet', push_denied: 'Notifications are blocked; you can allow them in your browser settings', push_done: 'Alerts on. A test message was sent to this device', push_done_quiet: 'Alerts on, but the test message did not reach this device. Please try again', push_offed: 'Alerts off. Your area was deleted', push_unavailable: 'Alerts are switched off right now',
      about_h: 'Where the data comes from',
      src_weather: 'Heat, rain, wind, thunderstorms, PM2.5: 24-hour forecast from Open-Meteo',
      src_quake: 'Earthquakes: USGS (plus JMA shindo in Japan), last 24 hours',
      src_gdacs: 'Storms, floods, wildfires, volcanoes, drought: GDACS (UN OCHA and the European Commission)',
      src_rules: 'Thresholds: Thai Meteorological Department heat index · Thai Pollution Control Department 24-hour PM2.5 · earthquake and storm distances are cautious estimates',
      src_official: 'Local official warnings always come before this page',
      locating: 'Finding your location…', checking: 'Checking hazards…', searching: 'Searching…',
      no_gps: 'This browser cannot find your location — type a city instead',
      gps_denied: 'Location permission was not given — type a city instead',
      no_place: 'No match. Try a province or a larger city.', failed: 'Could not check right now. Please try again.',
      busy: 'Too many checks right now. Please wait a moment and try again.',
      lv_none: 'No alerts', lv_watch: 'Watch', lv_warn: 'Caution', lv_danger: 'Danger', lv_unknown: 'Unknown',
      st_clear: 'No warnings or readings above thresholds in any source checked',
      st_clear_partial: 'Nothing found in the data we could get, but some sources failed — so we cannot say it is safe',
      st_unknown: 'No data could be fetched right now, so we cannot say whether there is a hazard — follow local announcements',
      st_watch: 'Something worth knowing, not yet a reason to change plans', st_warn: 'There is a hazard to be careful of — see your options below',
      st_danger: 'A dangerous hazard is near this place — follow local officials first',
      missing: 'Could not fetch: ', src_weather_s: 'weather', src_air_s: 'air quality', src_quakes_s: 'earthquakes', src_gdacs_s: 'disasters (GDACS)',
      area: 'Area', checked: 'Checked at',
      hz_heat: 'Extreme heat', hz_haze: 'PM2.5 haze', hz_rain: 'Heavy rain', hz_wind: 'Strong wind', hz_thunder: 'Thunderstorms',
      hz_quake: 'Earthquake', hz_tsunami: 'Tsunami', hz_storm: 'Tropical cyclone', hz_flood: 'Flood', hz_wildfire: 'Wildfire',
      hz_volcano: 'Volcano', hz_drought: 'Drought',
      m_feels: 'Feels like up to {v}°C in the next 24 h', m_pm: '24-hour average {v} µg/m³', m_rain: '{v} mm of rain in 24 h', m_flash: ' · includes very intense bursts, flash flooding possible',
      m_gust: 'Gusts up to {v} km/h', m_thunder: 'Thunderstorms forecast within 24 h', m_quake: 'Magnitude {v}, {km} km away, {h} h ago',
      m_tsunami: 'Tsunami flag on a quake {km} km away — matters only if you are on the coast', m_far: '{km} km away', m_alert: 'GDACS alert: ',
      al_green: 'green', al_orange: 'orange', al_red: 'red', guide_en: '',
      c_go_ahead: 'Go ahead with your plans, but stop and re-check if something looks wrong', c_recheck: 'Re-check before you leave — weather can change within hours',
      c_go_with_care: 'You can go, but pack what each hazard below suggests', c_prepare_kit: 'Keep water, your medicines, a torch and a power bank close',
      c_delay_travel: 'Postpone the trip or outdoor plans — you can always do it later',
      c_tell_someone: 'Tell someone you trust where you are and when you will be back', c_follow_officials: 'Follow local official instructions first',
      c_move_safe: 'If you are in a risky spot, move somewhere safer when it is safe to do so',
      hl_disaster: 'Thai disaster hotline', hl_medical: 'Medical emergency', hl_police: 'Police', hl_intl: 'International emergency (mobile)',
      t_no_alerts: 'No hazards found at the destination', t_go_prepared: 'You can go, but there is something to know at the destination',
      t_both_risky: 'Both here and the destination have caution-level hazards', t_delay_if_you_can: 'The destination is riskier than here — postpone if you can',
      t_dont_go_now: 'Dangerous hazard at the destination — do not go now', t_dest_unknown: 'Destination data is incomplete, so we cannot say it is fine to go',
      t_check_failed: 'Could not check the trip right now', t_km: 'About {km} km in a straight line', t_new: 'At the destination but not here: ',
      trip_first: 'Check where you are first, then add the destination',
      notify_title: 'Hazards near you: level went up', notify_body: 'Now at {lv} — open to see your options'
    }
  };

  // ภาษาอื่น: แปลจากภาษาอังกฤษ (ควรให้เจ้าของภาษาตรวจ) · คำที่ไม่ได้แปลจะใช้ภาษาอังกฤษแทนเอง
  T.ja = {
    trip_first: "まず現在地を確認してから行き先を入力してください",
    src_weather: "暑さ・雨・風・雷雨・PM2.5：Open-Meteoの24時間予報",
    src_quake: "地震：USGS（日本はJMAの震度も）過去24時間",
    src_gdacs: "台風・洪水・山火事・火山・干ばつ：GDACS（国連OCHAと欧州委員会）",
    src_rules: "基準：タイ気象局の暑さ指数・タイ公害管理局のPM2.5 24時間平均・地震と台風の距離は安全側の目安",
    src_official: "地元当局の発表がこのページより常に優先です",
    src_weather_s: "天気",
    src_air_s: "大気",
    src_quakes_s: "地震",
    src_gdacs_s: "災害（GDACS）",
    m_flash: "・非常に強い雨の時間あり、急な浸水の恐れ",
    m_tsunami: "{km}km先の地震に津波の情報 — 海岸にいる場合のみ関係します",
    m_alert: "GDACS警報：",
    al_green: "緑",
    al_orange: "橙",
    al_red: "赤",
    guide_en: "（助言は英語です）",
    hl_disaster: "タイ防災ホットライン",
    hl_medical: "救急",
    hl_police: "警察",
    hl_intl: "国際緊急番号（携帯）",
    t_check_failed: "今は経路を確認できません",
    title: '身近な危険', lead: 'いる場所・行き先の暑さ、PM2.5、大雨、強風、地震、台風、洪水を確認', use_gps: '現在地を使う', or: 'または',
    search_ph: '都市名を入力（例：チェンマイ）', search: '検索', privacy: '位置は約11kmの区画に丸めてから送信します。保存しません。ログイン不要。',
    choices_h: 'まだできること', hotlines_h: '緊急電話', trip_h: '出かけますか？', trip_lead: '行き先を入力すると、ここにはない危険を表示します', trip_ph: '行き先（例：プーケット）',
    watch: 'このページを開いている間、15分ごとに再確認', watch_note: '危険度が上がると通知します（ページを開いている間のみ）', about_h: 'データの出典',
    push_h: '近くで危険があれば通知', push_lead: 'この地域の近くで体に感じる地震や、オレンジ・赤の台風・洪水・山火事警報があれば、ページを閉じていても通知します · PM2.5が赤レベル、危険な暑さ、または非常に激しい雨の予報なら、日中に1日1回お知らせします', push_on: '通知をオン', push_update: 'この場所に変更', push_off: '通知をオフ', push_note: '地震は発生後のお知らせで、事前の警報ではありません。数分遅れることがあります · 保存するのは約11kmの区画だけ、アカウント不要、オフにすると削除', push_ios: 'iPhoneでは：共有→「ホーム画面に追加」、そのアイコンから開いてこのページへ（iOS 16.4以降）', push_unsupported: 'このブラウザはまだWeb通知に対応していません', push_denied: '通知がブロックされています。ブラウザの設定で許可できます', push_done: 'オンにしました。テスト通知を送りました', push_done_quiet: 'オンにしましたが、テスト通知が届きませんでした。もう一度お試しください', push_offed: 'オフにしました。区画を削除しました', push_unavailable: '現在、通知機能は停止中です',
    locating: '位置を確認中…', checking: '確認中…', searching: '検索中…', no_gps: 'このブラウザでは位置がわかりません。都市名を入力してください',
    gps_denied: '位置情報が許可されていません。都市名を入力してください', no_place: '見つかりません。県名や大きな都市名で試してください', failed: '今は確認できません。もう一度お試しください',
    busy: 'アクセスが多すぎます。少し待ってからお試しください',
    lv_none: '危険なし', lv_watch: '注意', lv_warn: '警戒', lv_danger: '危険', lv_unknown: '不明',
    st_clear: '確認したすべての情報源で警報や基準超過はありません', st_clear_partial: '取得できたデータでは見つかりませんが、一部取得できなかったため安全とは言えません',
    st_unknown: '今はデータを取得できず、危険の有無がわかりません。地元の発表に従ってください', st_watch: '知っておくべきことがありますが、予定を変えるほどではありません',
    st_warn: '注意すべき危険があります。下の選択肢を見てください', st_danger: 'この近くに危険があります。まず地元当局の指示に従ってください',
    missing: '取得できなかった情報: ', area: '区画', checked: '確認時刻',
    hz_heat: '猛暑', hz_haze: 'PM2.5', hz_rain: '大雨', hz_wind: '強風', hz_thunder: '雷雨', hz_quake: '地震', hz_tsunami: '津波', hz_storm: '熱帯低気圧',
    hz_flood: '洪水', hz_wildfire: '山火事', hz_volcano: '火山', hz_drought: '干ばつ',
    m_feels: '24時間で体感{v}°Cまで', m_pm: '24時間平均 {v} µg/m³', m_rain: '24時間で{v}mmの雨', m_gust: '最大瞬間風速 {v} km/h', m_thunder: '24時間以内に雷雨の予報',
    m_quake: 'M{v}、{km}km先、{h}時間前', m_far: '{km}km先', t_km: '直線距離 約{km}km',
    c_go_ahead: '予定どおりで大丈夫。異変があれば止まって再確認を', c_recheck: '出発前に再確認を。天気は数時間で変わります', c_go_with_care: '行けますが、各危険の助言に沿って準備を',
    c_prepare_kit: '水、常備薬、懐中電灯、モバイルバッテリーを手元に', c_delay_travel: '移動や屋外の予定を延期する — 後からいつでもできます',
    c_tell_someone: '信頼できる人に居場所と戻る時間を伝える', c_follow_officials: 'まず地元当局の指示に従う', c_move_safe: '危険な場所にいるなら、安全に動けるときにより安全な場所へ',
    t_no_alerts: '行き先に危険は見つかりません', t_go_prepared: '行けますが、行き先に知っておくべきことがあります', t_both_risky: 'ここも行き先も警戒レベルです',
    t_delay_if_you_can: '行き先のほうが危険です。延期できるなら延期を', t_dont_go_now: '行き先に危険レベルの災害があります。今は行かないで', t_dest_unknown: '行き先のデータが不完全で、行っても大丈夫とは言えません',
    t_new: '行き先にだけある危険: ', notify_title: '身近な危険: レベル上昇', notify_body: '現在「{lv}」— 開いて選択肢を確認'
  };
  T.zh = {
    trip_first: "请先检查当前位置，再输入目的地",
    src_weather: "高温、降雨、风、雷暴、PM2.5：Open-Meteo 24小时预报",
    src_quake: "地震：USGS（日本另有JMA震度）过去24小时",
    src_gdacs: "风暴、洪水、山火、火山、干旱：GDACS（联合国OCHA与欧盟委员会）",
    src_rules: "标准：泰国气象局体感指数·泰国污染控制厅PM2.5 24小时平均·地震和风暴距离为保守估计",
    src_official: "当地官方通告永远优先于本页",
    src_weather_s: "天气",
    src_air_s: "空气质量",
    src_quakes_s: "地震",
    src_gdacs_s: "灾害（GDACS）",
    m_flash: "·有极强降雨时段，可能突发内涝",
    m_tsunami: "{km}公里外的地震有海啸标记——仅与海边的人有关",
    m_alert: "GDACS预警：",
    al_green: "绿",
    al_orange: "橙",
    al_red: "红",
    guide_en: "（建议为英文）",
    hl_disaster: "泰国灾害热线",
    hl_medical: "医疗急救",
    hl_police: "警察",
    hl_intl: "国际紧急号码（手机）",
    t_check_failed: "现在无法检查行程",
    title: '身边的灾害', lead: '查看你所在地或目的地的高温、PM2.5、暴雨、强风、地震、风暴和洪水', use_gps: '使用我的位置', or: '或',
    search_ph: '输入城市名，如 清迈', search: '搜索', privacy: '位置在发送前会四舍五入到约11公里的网格。不保存，无需登录。',
    choices_h: '你还能做什么', hotlines_h: '紧急电话', trip_h: '要出行吗？', trip_lead: '输入目的地，看看那里有没有这里没有的灾害', trip_ph: '目的地，如 普吉',
    watch: '页面打开期间每15分钟重新检查', watch_note: '等级升高时页面会提醒（页面需保持打开）', about_h: '数据来源',
    push_h: '附近有危险时提醒我', push_lead: '此区域附近发生有感地震，或橙色、红色风暴、洪水、山火预警时，即使关闭此页面也会通知你 · 若预报PM2.5达到红色级别、出现危险高温或特大暴雨，白天每天提醒一次', push_on: '开启提醒', push_update: '改用此位置', push_off: '关闭提醒', push_note: '地震在发生后才通知，不是提前预警，可能延迟数分钟 · 只保存约11公里的区域，无需账号，关闭即删除', push_ios: 'iPhone：点分享→“添加到主屏幕”，从该图标打开后回到此页（需 iOS 16.4 及以上）', push_unsupported: '此浏览器暂不支持网页通知', push_denied: '通知已被阻止，可在浏览器设置中允许', push_done: '已开启，已向此设备发送测试通知', push_done_quiet: '已开启，但测试通知未送达此设备，请再试一次', push_offed: '已关闭，区域已删除', push_unavailable: '提醒功能目前已关闭',
    locating: '正在定位…', checking: '正在检查…', searching: '正在搜索…', no_gps: '此浏览器无法定位，请输入城市名', gps_denied: '未获得位置权限，请输入城市名',
    no_place: '未找到，请试试省名或大城市', failed: '现在无法检查，请重试', busy: '检查太频繁，请稍后再试',
    lv_none: '未发现', lv_watch: '关注', lv_warn: '注意', lv_danger: '危险', lv_unknown: '未知',
    st_clear: '所有已检查的来源均无预警或超标', st_clear_partial: '已获取的数据中未发现，但部分来源获取失败，因此不能说安全',
    st_unknown: '现在无法获取任何数据，无法判断是否有灾害——请关注当地公告', st_watch: '有值得了解的情况，暂不需要改变计划',
    st_warn: '有需要注意的灾害——请看下面的选择', st_danger: '此地附近有危险级灾害——请先听从当地部门指示',
    missing: '无法获取: ', area: '区域', checked: '检查时间',
    hz_heat: '酷热', hz_haze: 'PM2.5 雾霾', hz_rain: '暴雨', hz_wind: '强风', hz_thunder: '雷暴', hz_quake: '地震', hz_tsunami: '海啸', hz_storm: '热带气旋',
    hz_flood: '洪水', hz_wildfire: '山火', hz_volcano: '火山', hz_drought: '干旱',
    m_feels: '24小时内体感最高 {v}°C', m_pm: '24小时平均 {v} µg/m³', m_rain: '24小时降雨 {v} 毫米', m_gust: '阵风可达 {v} 公里/小时', m_thunder: '24小时内预报有雷暴',
    m_quake: '{v} 级，距离 {km} 公里，{h} 小时前', m_far: '距离 {km} 公里', t_km: '直线距离约 {km} 公里',
    c_go_ahead: '可以按计划进行，发现异常就停下重新检查', c_recheck: '出发前再查一次——天气几小时内就会变', c_go_with_care: '可以去，但按各项灾害的建议做好准备',
    c_prepare_kit: '把水、常用药、手电筒、充电宝放在身边', c_delay_travel: '推迟出行或户外活动——以后随时可以再做', c_tell_someone: '告诉信任的人你在哪里、何时回来',
    c_follow_officials: '先听从当地部门的指示', c_move_safe: '如果处在危险地点，在能安全移动时转移到更安全的地方',
    t_no_alerts: '目的地未发现灾害', t_go_prepared: '可以去，但目的地有值得了解的情况', t_both_risky: '这里和目的地都有需要注意的灾害',
    t_delay_if_you_can: '目的地比这里更危险——能推迟就推迟', t_dont_go_now: '目的地有危险级灾害——现在不要去', t_dest_unknown: '目的地数据不完整，不能说可以去',
    t_new: '目的地有而这里没有: ', notify_title: '身边的灾害：等级升高', notify_body: '现在为「{lv}」——打开查看选择'
  };
  T.ko = {
    trip_first: "먼저 지금 위치를 확인한 뒤 목적지를 입력하세요",
    src_weather: "폭염·비·바람·뇌우·초미세먼지: Open-Meteo 24시간 예보",
    src_quake: "지진: USGS(일본은 JMA 진도 포함) 최근 24시간",
    src_gdacs: "태풍·홍수·산불·화산·가뭄: GDACS(유엔 OCHA와 유럽연합 집행위원회)",
    src_rules: "기준: 태국 기상청 열지수·태국 오염관리국 PM2.5 24시간 평균·지진과 태풍 거리는 보수적 추정",
    src_official: "지역 당국의 발표가 언제나 이 페이지보다 우선입니다",
    src_weather_s: "날씨",
    src_air_s: "대기질",
    src_quakes_s: "지진",
    src_gdacs_s: "재해(GDACS)",
    m_flash: " · 매우 강한 비가 내리는 시간이 있어 갑작스런 침수 가능",
    m_tsunami: "{km}km 거리 지진에 쓰나미 표시 — 해안에 있을 때만 해당",
    m_alert: "GDACS 경보: ",
    al_green: "초록",
    al_orange: "주황",
    al_red: "빨강",
    guide_en: "(조언은 영어입니다)",
    hl_disaster: "태국 재난 핫라인",
    hl_medical: "응급 의료",
    hl_police: "경찰",
    hl_intl: "국제 긴급 번호(휴대전화)",
    t_check_failed: "지금은 경로를 확인할 수 없습니다",
    title: '가까운 위험', lead: '지금 있는 곳이나 가려는 곳의 폭염, 미세먼지, 폭우, 강풍, 지진, 태풍, 홍수를 확인', use_gps: '내 위치 사용', or: '또는',
    search_ph: '도시 이름 입력 (예: 치앙마이)', search: '검색', privacy: '위치는 약 11km 격자로 반올림한 뒤 보냅니다. 저장하지 않으며 로그인이 필요 없습니다.',
    choices_h: '아직 할 수 있는 것', hotlines_h: '긴급 전화', trip_h: '이동할 예정인가요?', trip_lead: '목적지를 입력하면 여기에는 없는 위험을 보여 줍니다', trip_ph: '목적지 (예: 푸껫)',
    watch: '이 페이지를 여는 동안 15분마다 다시 확인', watch_note: '위험 단계가 오르면 알려 줍니다 (페이지가 열려 있어야 함)', about_h: '데이터 출처',
    push_h: '근처에 위험이 있으면 알림 받기', push_lead: '이 지역 근처에 느낄 수 있는 지진이나 주황·빨강 단계의 폭풍, 홍수, 산불 경보가 있으면 페이지를 닫아도 알림을 보냅니다 · 초미세먼지 빨강 단계, 위험한 더위나 매우 강한 비가 예보되면 낮에 하루 한 번 알려 드립니다', push_on: '알림 켜기', push_update: '이 위치로 변경', push_off: '알림 끄기', push_note: '지진은 발생 후 알림이며 사전 경보가 아니고 몇 분 늦을 수 있습니다 · 약 11km 구역만 저장, 계정 불필요, 끄면 삭제', push_ios: 'iPhone: 공유 → "홈 화면에 추가", 그 아이콘으로 연 뒤 이 페이지로 오세요 (iOS 16.4 이상)', push_unsupported: '이 브라우저는 아직 웹 알림을 받을 수 없습니다', push_denied: '알림이 차단되어 있습니다. 브라우저 설정에서 허용할 수 있습니다', push_done: '켜졌습니다. 테스트 알림을 보냈습니다', push_done_quiet: '켜졌지만 테스트 알림이 도착하지 않았습니다. 다시 시도해 주세요', push_offed: '꺼졌습니다. 구역을 삭제했습니다', push_unavailable: '지금은 알림 기능이 꺼져 있습니다',
    locating: '위치 찾는 중…', checking: '확인 중…', searching: '검색 중…', no_gps: '이 브라우저는 위치를 찾을 수 없습니다. 도시 이름을 입력하세요',
    gps_denied: '위치 권한이 없습니다. 도시 이름을 입력하세요', no_place: '찾을 수 없습니다. 도 이름이나 큰 도시로 시도하세요', failed: '지금은 확인할 수 없습니다. 다시 시도해 주세요',
    busy: '요청이 너무 많습니다. 잠시 후 다시 시도해 주세요',
    lv_none: '위험 없음', lv_watch: '관심', lv_warn: '주의', lv_danger: '위험', lv_unknown: '알 수 없음',
    st_clear: '확인한 모든 출처에서 경보나 기준 초과가 없습니다', st_clear_partial: '받은 데이터에서는 없지만 일부 출처를 받지 못해 안전하다고 말할 수 없습니다',
    st_unknown: '지금은 데이터를 받을 수 없어 위험 여부를 알 수 없습니다 — 지역 발표를 따르세요', st_watch: '알아 둘 것이 있지만 계획을 바꿀 정도는 아닙니다',
    st_warn: '주의할 위험이 있습니다 — 아래 선택지를 보세요', st_danger: '이 근처에 위험 단계의 재해가 있습니다 — 먼저 지역 당국의 지시를 따르세요',
    missing: '받지 못한 정보: ', area: '구역', checked: '확인 시각',
    hz_heat: '폭염', hz_haze: '초미세먼지', hz_rain: '폭우', hz_wind: '강풍', hz_thunder: '뇌우', hz_quake: '지진', hz_tsunami: '쓰나미', hz_storm: '열대성 저기압',
    hz_flood: '홍수', hz_wildfire: '산불', hz_volcano: '화산', hz_drought: '가뭄',
    m_feels: '24시간 내 체감 최고 {v}°C', m_pm: '24시간 평균 {v} µg/m³', m_rain: '24시간 강수 {v}mm', m_gust: '돌풍 최대 {v} km/h', m_thunder: '24시간 내 뇌우 예보',
    m_quake: '규모 {v}, {km}km 거리, {h}시간 전', m_far: '{km}km 거리', t_km: '직선거리 약 {km}km',
    c_go_ahead: '계획대로 해도 됩니다. 이상하면 멈추고 다시 확인하세요', c_recheck: '출발 전에 다시 확인하세요 — 날씨는 몇 시간 만에 바뀝니다', c_go_with_care: '가도 되지만 각 위험의 조언대로 준비하세요',
    c_prepare_kit: '물, 상비약, 손전등, 보조 배터리를 가까이 두세요', c_delay_travel: '이동이나 야외 일정을 미루세요 — 나중에 언제든 할 수 있습니다',
    c_tell_someone: '믿을 만한 사람에게 위치와 돌아올 시간을 알리세요', c_follow_officials: '먼저 지역 당국의 지시를 따르세요', c_move_safe: '위험한 곳에 있다면 안전하게 움직일 수 있을 때 더 안전한 곳으로',
    t_no_alerts: '목적지에 위험이 없습니다', t_go_prepared: '가도 되지만 목적지에 알아 둘 것이 있습니다', t_both_risky: '여기와 목적지 모두 주의 단계입니다',
    t_delay_if_you_can: '목적지가 여기보다 위험합니다 — 미룰 수 있으면 미루세요', t_dont_go_now: '목적지에 위험 단계의 재해가 있습니다 — 지금은 가지 마세요', t_dest_unknown: '목적지 데이터가 불완전해 가도 된다고 말할 수 없습니다',
    t_new: '목적지에만 있는 위험: ', notify_title: '가까운 위험: 단계 상승', notify_body: '지금 「{lv}」 — 열어서 선택지를 확인하세요'
  };
  T.es = {
    trip_first: "Primero revisa dónde estás y luego añade el destino",
    src_weather: "Calor, lluvia, viento, tormentas, PM2.5: pronóstico de 24 h de Open-Meteo",
    src_quake: "Sismos: USGS (y shindo de JMA en Japón), últimas 24 horas",
    src_gdacs: "Tormentas, inundaciones, incendios, volcanes, sequía: GDACS (OCHA de la ONU y la Comisión Europea)",
    src_rules: "Umbrales: índice de calor del Departamento Meteorológico de Tailandia · PM2.5 promedio de 24 h del Departamento de Control de la Contaminación · las distancias de sismos y tormentas son estimaciones prudentes",
    src_official: "Los avisos oficiales locales siempre van antes que esta página",
    src_weather_s: "tiempo",
    src_air_s: "calidad del aire",
    src_quakes_s: "sismos",
    src_gdacs_s: "desastres (GDACS)",
    m_flash: " · incluye ráfagas muy intensas, posible inundación repentina",
    m_tsunami: "Aviso de tsunami en un sismo a {km} km — solo importa si estás en la costa",
    m_alert: "Alerta GDACS: ",
    al_green: "verde",
    al_orange: "naranja",
    al_red: "roja",
    guide_en: "(los consejos están en inglés)",
    hl_disaster: "Línea de desastres de Tailandia",
    hl_medical: "Emergencia médica",
    hl_police: "Policía",
    hl_intl: "Emergencia internacional (móvil)",
    t_check_failed: "No se pudo revisar el viaje ahora",
    title: 'Peligros cerca de ti', lead: 'Revisa calor, PM2.5, lluvia intensa, viento fuerte, sismos, tormentas e inundaciones donde estás o adonde vas', use_gps: 'Usar mi ubicación', or: 'o',
    search_ph: 'Escribe una ciudad, p. ej. Chiang Mai', search: 'Buscar', privacy: 'Tu ubicación se redondea a una cuadrícula de ~11 km antes de enviarse. No se guarda. Sin registro.',
    choices_h: 'Lo que aún puedes hacer', hotlines_h: 'Números de emergencia', trip_h: '¿Vas a viajar?', trip_lead: 'Escribe tu destino para ver peligros que allí hay y aquí no', trip_ph: 'Destino, p. ej. Phuket',
    watch: 'Volver a revisar cada 15 minutos mientras la página esté abierta', watch_note: 'Si sube el nivel, la página te avisa (debe seguir abierta)', about_h: 'De dónde vienen los datos',
    push_h: 'Recibe un aviso si hay peligro cerca', push_lead: 'Si hay un sismo perceptible o una alerta naranja o roja de tormenta, inundación o incendio cerca de esta zona, te llega un aviso aunque cierres la página · Si el pronóstico indica PM2.5 en nivel rojo, calor peligroso o lluvia muy intensa, recibes un aviso de día, una vez al día', push_on: 'Activar avisos', push_update: 'Usar esta ubicación', push_off: 'Desactivar avisos', push_note: 'Los sismos se avisan después de ocurrir, no es alerta temprana y puede tardar varios minutos · Solo se guarda una zona de ~11 km, sin cuenta; al desactivar se borra', push_ios: 'En iPhone: toca Compartir, luego "Añadir a pantalla de inicio", ábrelo desde ese icono y vuelve aquí (iOS 16.4 o posterior)', push_unsupported: 'Este navegador aún no recibe notificaciones web', push_denied: 'Las notificaciones están bloqueadas; puedes permitirlas en los ajustes del navegador', push_done: 'Avisos activados. Enviamos un mensaje de prueba', push_done_quiet: 'Avisos activados, pero el mensaje de prueba no llegó. Inténtalo de nuevo', push_offed: 'Avisos desactivados. Tu zona se borró', push_unavailable: 'Los avisos están desactivados por ahora',
    locating: 'Buscando tu ubicación…', checking: 'Revisando…', searching: 'Buscando…', no_gps: 'Este navegador no puede ubicarte — escribe una ciudad',
    gps_denied: 'No se dio permiso de ubicación — escribe una ciudad', no_place: 'Sin resultados. Prueba con una provincia o una ciudad grande.', failed: 'No se pudo revisar ahora. Inténtalo de nuevo.',
    busy: 'Demasiadas consultas. Espera un momento e inténtalo de nuevo.',
    lv_none: 'Sin alertas', lv_watch: 'Vigilar', lv_warn: 'Precaución', lv_danger: 'Peligro', lv_unknown: 'Desconocido',
    st_clear: 'Ninguna alerta ni lectura por encima del umbral en las fuentes revisadas', st_clear_partial: 'No se encontró nada en los datos obtenidos, pero algunas fuentes fallaron — no podemos decir que sea seguro',
    st_unknown: 'No se pudo obtener ningún dato ahora, así que no sabemos si hay peligro — sigue los avisos locales', st_watch: 'Hay algo que conviene saber, aún no es motivo para cambiar planes',
    st_warn: 'Hay un peligro con el que tener cuidado — mira tus opciones abajo', st_danger: 'Hay un peligro serio cerca — sigue primero a las autoridades locales',
    missing: 'No se pudo obtener: ', area: 'Zona', checked: 'Revisado a las',
    hz_heat: 'Calor extremo', hz_haze: 'Bruma PM2.5', hz_rain: 'Lluvia intensa', hz_wind: 'Viento fuerte', hz_thunder: 'Tormentas eléctricas', hz_quake: 'Sismo', hz_tsunami: 'Tsunami',
    hz_storm: 'Ciclón tropical', hz_flood: 'Inundación', hz_wildfire: 'Incendio forestal', hz_volcano: 'Volcán', hz_drought: 'Sequía',
    m_feels: 'Sensación de hasta {v}°C en 24 h', m_pm: 'Promedio de 24 h {v} µg/m³', m_rain: '{v} mm de lluvia en 24 h', m_gust: 'Rachas de hasta {v} km/h', m_thunder: 'Tormentas previstas en 24 h',
    m_quake: 'Magnitud {v}, a {km} km, hace {h} h', m_far: 'a {km} km', t_km: 'Unos {km} km en línea recta',
    c_go_ahead: 'Sigue con tus planes, pero detente y revisa si algo parece raro', c_recheck: 'Revisa otra vez antes de salir — el tiempo cambia en horas', c_go_with_care: 'Puedes ir, pero prepárate según cada peligro',
    c_prepare_kit: 'Ten a mano agua, tus medicinas, una linterna y una batería externa', c_delay_travel: 'Pospón el viaje o los planes al aire libre — siempre puedes hacerlo después',
    c_tell_someone: 'Dile a alguien de confianza dónde estás y cuándo vuelves', c_follow_officials: 'Sigue primero las instrucciones oficiales locales', c_move_safe: 'Si estás en un lugar de riesgo, muévete a uno más seguro cuando sea seguro hacerlo',
    t_no_alerts: 'No hay peligros en el destino', t_go_prepared: 'Puedes ir, pero hay algo que saber en el destino', t_both_risky: 'Aquí y en el destino hay peligros de precaución',
    t_delay_if_you_can: 'El destino es más riesgoso que aquí — pospón si puedes', t_dont_go_now: 'Peligro serio en el destino — no vayas ahora', t_dest_unknown: 'Los datos del destino están incompletos, no podemos decir que puedas ir',
    t_new: 'En el destino pero no aquí: ', notify_title: 'Peligros cerca: subió el nivel', notify_body: 'Ahora en {lv} — abre para ver tus opciones'
  };
  T.vi = {
    trip_first: "Hãy kiểm tra vị trí hiện tại trước rồi mới thêm nơi đến",
    src_weather: "Nắng nóng, mưa, gió, dông, PM2.5: dự báo 24 giờ từ Open-Meteo",
    src_quake: "Động đất: USGS (và cấp shindo của JMA ở Nhật), 24 giờ qua",
    src_gdacs: "Bão, lũ, cháy rừng, núi lửa, hạn hán: GDACS (OCHA Liên Hợp Quốc và Ủy ban châu Âu)",
    src_rules: "Ngưỡng: chỉ số nhiệt của Cục Khí tượng Thái Lan · PM2.5 trung bình 24 giờ của Cục Kiểm soát Ô nhiễm Thái Lan · khoảng cách động đất và bão là ước tính thận trọng",
    src_official: "Thông báo chính thức ở địa phương luôn quan trọng hơn trang này",
    src_weather_s: "thời tiết",
    src_air_s: "chất lượng không khí",
    src_quakes_s: "động đất",
    src_gdacs_s: "thiên tai (GDACS)",
    m_flash: " · có lúc mưa rất to, có thể ngập nhanh",
    m_tsunami: "Có cờ sóng thần từ trận động đất cách {km} km — chỉ liên quan nếu bạn ở ven biển",
    m_alert: "Cảnh báo GDACS: ",
    al_green: "xanh",
    al_orange: "cam",
    al_red: "đỏ",
    guide_en: "(lời khuyên bằng tiếng Anh)",
    hl_disaster: "Đường dây thiên tai Thái Lan",
    hl_medical: "Cấp cứu y tế",
    hl_police: "Cảnh sát",
    hl_intl: "Số khẩn cấp quốc tế (di động)",
    t_check_failed: "Hiện không kiểm tra được chuyến đi",
    title: 'Hiểm họa gần bạn', lead: 'Kiểm tra nắng nóng, bụi PM2.5, mưa lớn, gió mạnh, động đất, bão và lũ nơi bạn ở hoặc sắp đến', use_gps: 'Dùng vị trí của tôi', or: 'hoặc',
    search_ph: 'Nhập tên thành phố, ví dụ Chiang Mai', search: 'Tìm', privacy: 'Vị trí được làm tròn theo ô ~11 km trước khi gửi. Không lưu. Không cần đăng nhập.',
    choices_h: 'Bạn vẫn có thể làm gì', hotlines_h: 'Số khẩn cấp', trip_h: 'Sắp đi xa?', trip_lead: 'Nhập nơi đến để xem hiểm họa ở đó mà ở đây không có', trip_ph: 'Nơi đến, ví dụ Phuket',
    watch: 'Kiểm tra lại mỗi 15 phút khi trang đang mở', watch_note: 'Nếu mức độ tăng, trang sẽ báo (trang phải đang mở)', about_h: 'Nguồn dữ liệu',
    push_h: 'Nhắn tôi khi có nguy hiểm gần đây', push_lead: 'Nếu có động đất cảm nhận được, hoặc cảnh báo cam hay đỏ về bão, lũ, cháy rừng gần khu vực này, bạn sẽ nhận thông báo kể cả khi đã đóng trang · Nếu dự báo bụi mịn PM2.5 ở mức đỏ, nắng nóng nguy hiểm hoặc mưa rất lớn, bạn nhận một tin vào ban ngày, mỗi ngày một lần', push_on: 'Bật thông báo', push_update: 'Dùng vị trí này', push_off: 'Tắt thông báo', push_note: 'Động đất được báo sau khi xảy ra, không phải cảnh báo sớm, có thể chậm vài phút · Chỉ lưu ô khu vực ~11 km, không cần tài khoản; tắt là xóa', push_ios: 'Trên iPhone: chạm Chia sẻ, chọn "Thêm vào MH chính", mở từ biểu tượng đó rồi quay lại trang này (iOS 16.4 trở lên)', push_unsupported: 'Trình duyệt này chưa nhận được thông báo web', push_denied: 'Thông báo đang bị chặn; bạn có thể cho phép trong cài đặt trình duyệt', push_done: 'Đã bật. Đã gửi tin thử đến máy này', push_done_quiet: 'Đã bật nhưng tin thử chưa đến máy. Hãy thử lại', push_offed: 'Đã tắt. Đã xóa khu vực của bạn', push_unavailable: 'Hiện tính năng thông báo đang tắt',
    locating: 'Đang tìm vị trí…', checking: 'Đang kiểm tra…', searching: 'Đang tìm…', no_gps: 'Trình duyệt này không tìm được vị trí — hãy nhập tên thành phố',
    gps_denied: 'Chưa cho phép vị trí — hãy nhập tên thành phố', no_place: 'Không tìm thấy. Thử tên tỉnh hoặc thành phố lớn.', failed: 'Hiện không kiểm tra được. Vui lòng thử lại.',
    busy: 'Quá nhiều lượt kiểm tra. Hãy đợi một chút rồi thử lại.',
    lv_none: 'Không có cảnh báo', lv_watch: 'Theo dõi', lv_warn: 'Thận trọng', lv_danger: 'Nguy hiểm', lv_unknown: 'Chưa rõ',
    st_clear: 'Không có cảnh báo hay chỉ số vượt ngưỡng ở mọi nguồn đã kiểm tra', st_clear_partial: 'Không thấy gì trong dữ liệu lấy được, nhưng một số nguồn lỗi — nên chưa thể nói là an toàn',
    st_unknown: 'Hiện không lấy được dữ liệu nào nên không biết có hiểm họa hay không — hãy theo thông báo địa phương', st_watch: 'Có điều nên biết, chưa cần đổi kế hoạch',
    st_warn: 'Có hiểm họa cần thận trọng — xem lựa chọn bên dưới', st_danger: 'Có hiểm họa nguy hiểm gần đây — hãy làm theo chính quyền địa phương trước',
    missing: 'Không lấy được: ', area: 'Khu vực', checked: 'Kiểm tra lúc',
    hz_heat: 'Nắng nóng gay gắt', hz_haze: 'Bụi PM2.5', hz_rain: 'Mưa lớn', hz_wind: 'Gió mạnh', hz_thunder: 'Dông sét', hz_quake: 'Động đất', hz_tsunami: 'Sóng thần',
    hz_storm: 'Bão nhiệt đới', hz_flood: 'Lũ lụt', hz_wildfire: 'Cháy rừng', hz_volcano: 'Núi lửa', hz_drought: 'Hạn hán',
    m_feels: 'Cảm giác lên tới {v}°C trong 24 giờ', m_pm: 'Trung bình 24 giờ {v} µg/m³', m_rain: '{v} mm mưa trong 24 giờ', m_gust: 'Gió giật tới {v} km/h', m_thunder: 'Dự báo có dông trong 24 giờ',
    m_quake: 'Độ lớn {v}, cách {km} km, {h} giờ trước', m_far: 'cách {km} km', t_km: 'Khoảng {km} km đường chim bay',
    c_go_ahead: 'Cứ theo kế hoạch, nhưng dừng lại kiểm tra nếu thấy bất thường', c_recheck: 'Kiểm tra lại trước khi đi — thời tiết đổi trong vài giờ', c_go_with_care: 'Có thể đi, nhưng chuẩn bị theo lời khuyên của từng hiểm họa',
    c_prepare_kit: 'Để sẵn nước, thuốc thường dùng, đèn pin, sạc dự phòng', c_delay_travel: 'Hoãn chuyến đi hoặc hoạt động ngoài trời — lúc nào cũng làm lại được',
    c_tell_someone: 'Báo người bạn tin biết bạn ở đâu và khi nào về', c_follow_officials: 'Làm theo hướng dẫn chính thức ở địa phương trước', c_move_safe: 'Nếu đang ở chỗ nguy hiểm, chuyển tới nơi an toàn hơn khi có thể đi an toàn',
    t_no_alerts: 'Không có hiểm họa ở nơi đến', t_go_prepared: 'Có thể đi, nhưng nơi đến có điều nên biết', t_both_risky: 'Cả ở đây và nơi đến đều ở mức thận trọng',
    t_delay_if_you_can: 'Nơi đến nguy hiểm hơn ở đây — hoãn nếu có thể', t_dont_go_now: 'Nơi đến có hiểm họa nguy hiểm — đừng đi lúc này', t_dest_unknown: 'Dữ liệu nơi đến chưa đủ nên không thể nói là đi được',
    t_new: 'Ở nơi đến mà ở đây không có: ', notify_title: 'Hiểm họa gần bạn: mức độ tăng', notify_body: 'Hiện ở mức {lv} — mở để xem lựa chọn'
  };

  // Burmese
  T.my = {
    back: "← KING DIADEM", title: "သင့်အနီးရှိ ဘေးအန္တရာယ်များ", lead: "သင်ရှိနေသောနေရာ သို့မဟုတ် သွားမည့်နေရာရှိ အပူ၊ PM2.5 မြူခိုး၊ မိုးသည်းထန်မှု၊ လေပြင်း၊ ငလျင်၊ မုန်တိုင်းနှင့် ရေကြီးမှုကို စစ်ဆေးပါ",
    use_gps: "ကျွန်ုပ်၏ တည်နေရာကို သုံးမည်", or: "သို့မဟုတ်", search_ph: "မြို့အမည် ရိုက်ပါ၊ ဥပမာ ရန်ကုန်", search: "ရှာမည်", privacy: "မပို့မီ သင့်တည်နေရာကို 11 ကီလိုမီတာခန့် အကွက်အဖြစ် ဝိုင်းထားပါသည်။ ဘာမှ မသိမ်းပါ။ အကောင့်ဝင်ရန် မလိုပါ။",
    choices_h: "သင် ဆက်လုပ်နိုင်သည်များ", hotlines_h: "အရေးပေါ် ဖုန်းနံပါတ်များ", trip_h: "ခရီးထွက်မလား?", trip_lead: "သွားမည့်နေရာကို ရိုက်ပြီး ဤနေရာတွင် မရှိသော ဘေးအန္တရာယ် ထိုနေရာတွင် ရှိမရှိ ကြည့်ပါ",
    trip_ph: "သွားမည့်နေရာ၊ ဥပမာ ဘန်ကောက်", watch: "ဤစာမျက်နှာ ဖွင့်ထားစဉ် 15 မိနစ်တိုင်း ပြန်စစ်မည်", watch_note: "အဆင့် မြင့်လာပါက စာမျက်နှာက အသိပေးပါမည် (စာမျက်နှာကို ဖွင့်ထားရပါမည် — ပိတ်ထားလျှင် သတိပေးချက် မပို့ပါ)",
    push_h: "ဘေးအန္တရာယ် နီးလာလျှင် မက်ဆေ့ချ် ရယူပါ", push_lead: "ဤဒေသအနီးတွင် ခံစားရသော ငလျင် သို့မဟုတ် မုန်တိုင်း၊ ရေကြီးမှု၊ တောမီး၏ လိမ္မော်ရောင် သို့မဟုတ် အနီရောင် သတိပေးချက် ရှိပါက ဤစာမျက်နှာ ပိတ်ထားသော်လည်း အသိပေးချက် ရပါမည် · ခန့်မှန်းချက်တွင် PM2.5 အနီရောင်အဆင့်၊ အန္တရာယ်ရှိသော အပူ သို့မဟုတ် မိုးအလွန်သည်းထန်မှု ရှိပါက နေ့ခင်းဘက် တစ်နေ့ တစ်ကြိမ် သတိပေးပါမည်",
    push_on: "သတိပေးချက် ဖွင့်မည်", push_update: "ဤတည်နေရာကို အစားသုံးမည်", push_off: "သတိပေးချက် ပိတ်မည်", push_note: "ငလျင် သတိပေးချက်သည် ငလျင်ဖြစ်ပြီးမှ လာခြင်းဖြစ်ပြီး ကြိုတင်သတိပေးချက် မဟုတ်ပါ၊ မိနစ်အနည်းငယ် နောက်ကျနိုင်ပါသည် · 11 ကီလိုမီတာခန့် ဧရိယာကိုသာ သိမ်းပြီး အကောင့် မလိုပါ၊ ပိတ်လိုက်လျှင် ချက်ချင်း ဖျက်ပါသည်",
    push_ios: "iPhone တွင်: Share ကို နှိပ်ပြီး \"Add to Home Screen\" ကို ရွေးပါ၊ ထိုအိုင်ကွန်မှ ဖွင့်ပြီး ဤနေရာသို့ ပြန်လာပါ (iOS 16.4 နှင့်အထက်)", push_unsupported: "ဤဘရောက်ဇာသည် ဝဘ်အသိပေးချက်များကို မရယူနိုင်သေးပါ",
    push_denied: "အသိပေးချက်များကို ပိတ်ထားပါသည်၊ ဘရောက်ဇာ ဆက်တင်တွင် ခွင့်ပြုနိုင်ပါသည်", push_done: "သတိပေးချက် ဖွင့်ပြီးပါပြီ။ ဤစက်သို့ စမ်းသပ်မက်ဆေ့ချ် ပို့ပြီးပါပြီ", push_done_quiet: "သတိပေးချက် ဖွင့်ပြီးပါပြီ၊ သို့သော် စမ်းသပ်မက်ဆေ့ချ် ဤစက်သို့ မရောက်သေးပါ။ ထပ်စမ်းကြည့်ပါ",
    push_offed: "သတိပေးချက် ပိတ်ပြီးပါပြီ။ သင့်ဧရိယာကို ဖျက်ပြီးပါပြီ", push_unavailable: "သတိပေးစနစ်ကို ယခု ပိတ်ထားပါသည်", about_h: "ဒေတာ ဘယ်ကလာသလဲ", src_weather: "အပူ၊ မိုး၊ လေ၊ မိုးကြိုးမုန်တိုင်း၊ PM2.5: Open-Meteo ၏ 24 နာရီ ခန့်မှန်းချက်",
    src_quake: "ငလျင်: USGS (ဂျပန်တွင် JMA shindo ပါ)၊ နောက်ဆုံး 24 နာရီ", src_gdacs: "မုန်တိုင်း၊ ရေကြီးမှု၊ တောမီး၊ မီးတောင်၊ မိုးခေါင်မှု: GDACS (ကုလသမဂ္ဂ OCHA နှင့် ဥရောပ ကော်မရှင်)", src_rules: "သတ်မှတ်ချက်များ: ထိုင်း မိုးလေဝသဌာန၏ အပူညွှန်းကိန်း · ထိုင်း ညစ်ညမ်းမှုထိန်းချုပ်ရေးဌာန၏ 24 နာရီ PM2.5 · ငလျင်နှင့် မုန်တိုင်း အကွာအဝေးများမှာ သတိထား ခန့်မှန်းထားခြင်း ဖြစ်သည်",
    src_official: "ဒေသတွင်း တရားဝင် သတိပေးချက်များကို ဤစာမျက်နှာထက် အမြဲ ဦးစားပေးပါ", locating: "သင့်တည်နေရာကို ရှာနေသည်…", checking: "ဘေးအန္တရာယ်များ စစ်နေသည်…", searching: "ရှာနေသည်…", no_gps: "ဤဘရောက်ဇာသည် သင့်တည်နေရာကို မရှာနိုင်ပါ — မြို့အမည် ရိုက်ပါ",
    gps_denied: "တည်နေရာ ခွင့်ပြုချက် မပေးထားပါ — မြို့အမည် ရိုက်ပါ", no_place: "မတွေ့ပါ။ တိုင်း၊ ပြည်နယ် သို့မဟုတ် ပိုကြီးသောမြို့ကို စမ်းကြည့်ပါ။", failed: "ယခု မစစ်နိုင်သေးပါ။ ထပ်စမ်းကြည့်ပါ။",
    busy: "ယခု စစ်ဆေးမှု များလွန်းနေပါသည်။ ခဏစောင့်ပြီး ထပ်စမ်းပါ။", lv_none: "သတိပေးချက် မရှိ", lv_watch: "စောင့်ကြည့်ရန်", lv_warn: "သတိထားရန်", lv_danger: "အန္တရာယ်", lv_unknown: "မသိရ", st_clear: "စစ်ဆေးခဲ့သော ရင်းမြစ်အားလုံးတွင် သတိပေးချက် သို့မဟုတ် သတ်မှတ်ချက်ကျော် တန်ဖိုး မရှိပါ",
    st_clear_partial: "ရရှိသော ဒေတာတွင် ဘာမှ မတွေ့ပါ၊ သို့သော် ရင်းမြစ်အချို့ မရခဲ့ပါ — ထို့ကြောင့် လုံခြုံသည်ဟု မပြောနိုင်ပါ", st_unknown: "ယခု ဒေတာ မရနိုင်သဖြင့် ဘေးအန္တရာယ် ရှိမရှိ မပြောနိုင်ပါ — ဒေသတွင်း ကြေညာချက်များကို လိုက်နာပါ",
    st_watch: "သိထားသင့်သည့်အရာ ရှိသည်၊ အစီအစဉ် ပြောင်းရန် မလိုသေးပါ", st_warn: "သတိထားရမည့် ဘေးအန္တရာယ် ရှိသည် — အောက်ပါ ရွေးချယ်စရာများကို ကြည့်ပါ", st_danger: "ဤနေရာအနီးတွင် ပြင်းထန်သော ဘေးအန္တရာယ် ရှိသည် — ဒေသတွင်း အာဏာပိုင်များ၏ ညွှန်ကြားချက်ကို အရင် လိုက်နာပါ",
    missing: "မရယူနိုင်ခဲ့ပါ: ", src_weather_s: "ရာသီဥတု", src_air_s: "လေထုအရည်အသွေး", src_quakes_s: "ငလျင်", src_gdacs_s: "သဘာဝဘေး (GDACS)", area: "ဧရိယာ", checked: "စစ်ဆေးချိန်", hz_heat: "အလွန်ပူပြင်းမှု",
    hz_haze: "PM2.5 မြူခိုး", hz_rain: "မိုးသည်းထန်မှု", hz_wind: "လေပြင်း", hz_thunder: "မိုးကြိုးမုန်တိုင်း", hz_quake: "ငလျင်", hz_tsunami: "ဆူနာမီ", hz_storm: "အပူပိုင်း ဆိုင်ကလုန်း", hz_flood: "ရေကြီးမှု",
    hz_wildfire: "တောမီး", hz_volcano: "မီးတောင်", hz_drought: "မိုးခေါင်မှု", m_feels: "နောက် 24 နာရီအတွင်း ခံစားရသော အပူချိန် {v}°C အထိ", m_pm: "24 နာရီ ပျမ်းမျှ {v} µg/m³", m_rain: "24 နာရီအတွင်း မိုး {v} မီလီမီတာ",
    m_flash: " · အလွန်သည်းထန်သော မိုးပါဝင်ပြီး ရုတ်တရက် ရေကြီးနိုင်သည်", m_gust: "လေတိုက်နှုန်း တစ်နာရီ {v} ကီလိုမီတာအထိ", m_thunder: "24 နာရီအတွင်း မိုးကြိုးမုန်တိုင်း ခန့်မှန်းထားသည်", m_quake: "ပြင်းအား {v}၊ {km} ကီလိုမီတာ အကွာ၊ {h} နာရီက",
    m_tsunami: "{km} ကီလိုမီတာ အကွာရှိ ငလျင်တွင် ဆူနာမီ အမှတ်အသား — ကမ်းခြေတွင် ရှိမှသာ အရေးကြီးသည်", m_far: "{km} ကီလိုမီတာ အကွာ", m_alert: "GDACS သတိပေးချက်: ", al_green: "အစိမ်း", al_orange: "လိမ္မော်",
    al_red: "အနီ", guide_en: "(အကြံပြုချက်များမှာ အင်္ဂလိပ်ဘာသာဖြင့် ဖြစ်သည်)", c_go_ahead: "အစီအစဉ်အတိုင်း ဆက်လုပ်ပါ၊ သို့သော် တစ်ခုခု မှားနေပုံရလျှင် ရပ်ပြီး ပြန်စစ်ပါ", c_recheck: "မထွက်မီ ပြန်စစ်ပါ — ရာသီဥတုသည် နာရီပိုင်းအတွင်း ပြောင်းနိုင်သည်",
    c_go_with_care: "သွားနိုင်ပါသည်၊ သို့သော် အောက်ပါ ဘေးအန္တရာယ်တစ်ခုစီအတွက် အကြံပြုထားသည်များကို ယူသွားပါ", c_prepare_kit: "ရေ၊ သင့်ဆေးဝါး၊ လက်နှိပ်ဓာတ်မီးနှင့် ပါဝါဘဏ်ကို အနီးတွင် ထားပါ",
    c_delay_travel: "ခရီး သို့မဟုတ် အပြင်ထွက်မည့် အစီအစဉ်ကို ရွှေ့ဆိုင်းပါ — နောက်မှ လုပ်လို့ ရပါသည်", c_tell_someone: "ယုံကြည်ရသူ တစ်ဦးကို သင်ဘယ်မှာရှိပြီး ဘယ်အချိန် ပြန်လာမည်ကို ပြောထားပါ",
    c_follow_officials: "ဒေသတွင်း တရားဝင် ညွှန်ကြားချက်များကို အရင် လိုက်နာပါ", c_move_safe: "အန္တရာယ်ရှိသော နေရာတွင် ရှိနေပါက ရွှေ့ရန် လုံခြုံသည့်အချိန်တွင် ပိုလုံခြုံသောနေရာသို့ ရွှေ့ပါ",
    hl_disaster: "ထိုင်း သဘာဝဘေး ဖုန်းလိုင်း", hl_medical: "ဆေးဘက်ဆိုင်ရာ အရေးပေါ်", hl_police: "ရဲ", hl_intl: "နိုင်ငံတကာ အရေးပေါ် (မိုဘိုင်း)", t_no_alerts: "သွားမည့်နေရာတွင် ဘေးအန္တရာယ် မတွေ့ပါ",
    t_go_prepared: "သွားနိုင်ပါသည်၊ သို့သော် သွားမည့်နေရာတွင် သိထားသင့်သည်များ ရှိသည်", t_both_risky: "ဤနေရာနှင့် သွားမည့်နေရာ နှစ်ခုလုံးတွင် သတိထားရမည့် ဘေးအန္တရာယ် ရှိသည်", t_delay_if_you_can: "သွားမည့်နေရာသည် ဤနေရာထက် ပိုအန္တရာယ်ရှိသည် — ဖြစ်နိုင်လျှင် ရွှေ့ဆိုင်းပါ",
    t_dont_go_now: "သွားမည့်နေရာတွင် ပြင်းထန်သော ဘေးအန္တရာယ် ရှိသည် — ယခု မသွားပါနှင့်", t_dest_unknown: "သွားမည့်နေရာ၏ ဒေတာ မပြည့်စုံသဖြင့် သွားလို့ရသည်ဟု မပြောနိုင်ပါ", t_check_failed: "ယခု ခရီးစဉ်ကို မစစ်နိုင်သေးပါ",
    t_km: "မျဉ်းဖြောင့် အကွာအဝေး {km} ကီလိုမီတာခန့်", t_new: "သွားမည့်နေရာတွင် ရှိပြီး ဤနေရာတွင် မရှိ: ", trip_first: "ယခုနေရာကို အရင်စစ်ပြီးမှ သွားမည့်နေရာကို ထည့်ပါ", notify_title: "သင့်အနီးရှိ ဘေးအန္တရာယ်: အဆင့် မြင့်လာသည်",
    notify_body: "ယခု {lv} — ရွေးချယ်စရာများ ကြည့်ရန် ဖွင့်ပါ"
  };

  // Lao
  T.lo = {
    back: "← KING DIADEM", title: "ໄພອັນຕະລາຍໃກ້ຕົວ", lead: "ກວດເບິ່ງຄວາມຮ້ອນ, ໝອກຄວັນ PM2.5, ຝົນຕົກໜັກ, ລົມແຮງ, ແຜ່ນດິນໄຫວ, ພາຍຸ ແລະ ນ້ຳຖ້ວມ ຢູ່ບ່ອນທີ່ທ່ານຢູ່ ຫຼື ບ່ອນທີ່ກຳລັງຈະໄປ", use_gps: "ໃຊ້ທີ່ຕັ້ງຂອງຂ້ອຍ",
    or: "ຫຼື", search_ph: "ພິມຊື່ເມືອງ ເຊັ່ນ ວຽງຈັນ", search: "ຊອກຫາ", privacy: "ທີ່ຕັ້ງຂອງທ່ານຖືກປັດເປັນຊ່ອງປະມານ 11 ກມ ກ່ອນສົ່ງ. ບໍ່ມີການບັນທຶກ. ບໍ່ຕ້ອງເຂົ້າສູ່ລະບົບ.", choices_h: "ສິ່ງທີ່ທ່ານຍັງເຮັດໄດ້",
    hotlines_h: "ເບີໂທສຸກເສີນ", trip_h: "ກຳລັງຈະເດີນທາງບໍ?", trip_lead: "ພິມປາຍທາງ ແລ້ວເບິ່ງວ່າຢູ່ຫັ້ນມີໄພທີ່ຢູ່ນີ້ບໍ່ມີບໍ", trip_ph: "ປາຍທາງ ເຊັ່ນ ຫຼວງພະບາງ", watch: "ກວດຄືນທຸກ 15 ນາທີ ຂະນະທີ່ເປີດໜ້ານີ້ໄວ້",
    watch_note: "ຖ້າລະດັບໄພສູງຂຶ້ນ ໜ້ານີ້ຈະແຈ້ງເຕືອນ (ຕ້ອງເປີດໜ້ານີ້ໄວ້ — ບໍ່ມີການແຈ້ງເຕືອນເມື່ອປິດໜ້າ)", push_h: "ໃຫ້ລະບົບແຈ້ງເມື່ອມີໄພໃກ້ທ່ານ", push_lead: "ຖ້າມີແຜ່ນດິນໄຫວທີ່ຮູ້ສຶກໄດ້ ຫຼື ການເຕືອນລະດັບສີສົ້ມ ຫຼື ສີແດງ ສຳລັບພາຍຸ, ນ້ຳຖ້ວມ, ໄຟໄໝ້ປ່າ ໃກ້ພື້ນທີ່ນີ້ ທ່ານຈະໄດ້ຮັບການແຈ້ງເຕືອນ ເຖິງວ່າຈະປິດໜ້ານີ້ແລ້ວ · ຖ້າຄາດການວ່າ PM2.5 ຮອດລະດັບສີແດງ, ຮ້ອນຈັດຈົນອັນຕະລາຍ ຫຼື ຝົນຕົກໜັກຫຼາຍ ຈະເຕືອນຕອນກາງເວັນ ມື້ລະເທື່ອ",
    push_on: "ເປີດການແຈ້ງເຕືອນ", push_update: "ໃຊ້ທີ່ຕັ້ງນີ້ແທນ", push_off: "ປິດການແຈ້ງເຕືອນ", push_note: "ການແຈ້ງແຜ່ນດິນໄຫວມາຫຼັງຈາກເກີດແລ້ວ ບໍ່ແມ່ນການເຕືອນລ່ວງໜ້າ ແລະ ອາດຊ້າຫຼາຍນາທີ · ເກັບພຽງຊ່ອງພື້ນທີ່ປະມານ 11 ກມ ບໍ່ຜູກກັບບັນຊີ; ກົດປິດແລ້ວລຶບທັນທີ",
    push_ios: "ໃນ iPhone: ກົດແບ່ງປັນ ແລ້ວ \"ເພີ່ມໃສ່ໜ້າຈໍຫຼັກ\", ເປີດຈາກໄອຄອນນັ້ນ ແລ້ວກັບມາໜ້ານີ້ (iOS 16.4 ຂຶ້ນໄປ)", push_unsupported: "ບຣາວເຊີນີ້ຍັງຮັບການແຈ້ງເຕືອນຈາກເວັບບໍ່ໄດ້", push_denied: "ການແຈ້ງເຕືອນຖືກບລັອກ; ເປີດໄດ້ໃນການຕັ້ງຄ່າຂອງບຣາວເຊີ",
    push_done: "ເປີດແລ້ວ. ສົ່ງຂໍ້ຄວາມທົດສອບເຂົ້າເຄື່ອງນີ້ແລ້ວ", push_done_quiet: "ເປີດແລ້ວ ແຕ່ຂໍ້ຄວາມທົດສອບຍັງບໍ່ຮອດເຄື່ອງນີ້. ລອງກົດໃໝ່ອີກຄັ້ງ", push_offed: "ປິດແລ້ວ. ລຶບພື້ນທີ່ຂອງທ່ານອອກແລ້ວ",
    push_unavailable: "ຕອນນີ້ລະບົບແຈ້ງເຕືອນປິດຢູ່", about_h: "ຂໍ້ມູນມາຈາກໃສ", src_weather: "ຄວາມຮ້ອນ, ຝົນ, ລົມ, ພາຍຸຟ້າຄະນອງ, PM2.5: ຄາດການ 24 ຊົ່ວໂມງຈາກ Open-Meteo", src_quake: "ແຜ່ນດິນໄຫວ: USGS (ແລະ shindo ຂອງ JMA ໃນຍີ່ປຸ່ນ), 24 ຊົ່ວໂມງຜ່ານມາ",
    src_gdacs: "ພາຍຸ, ນ້ຳຖ້ວມ, ໄຟໄໝ້ປ່າ, ພູເຂົາໄຟ, ໄພແຫ້ງແລ້ງ: GDACS (UN OCHA ແລະ ຄະນະກຳມາທິການເອີຣົບ)", src_rules: "ເກນ: ດັດຊະນີຄວາມຮ້ອນຂອງກົມອຸຕຸນິຍົມໄທ · PM2.5 24 ຊົ່ວໂມງຂອງກົມຄວບຄຸມມົນລະພິດໄທ · ໄລຍະຫ່າງຂອງແຜ່ນດິນໄຫວ ແລະ ພາຍຸ ເປັນການຄາດຄະເນແບບລະມັດລະວັງ",
    src_official: "ການເຕືອນທາງການໃນທ້ອງຖິ່ນມາກ່ອນໜ້ານີ້ສະເໝີ", locating: "ກຳລັງຊອກຫາທີ່ຕັ້ງຂອງທ່ານ…", checking: "ກຳລັງກວດໄພ…", searching: "ກຳລັງຊອກຫາ…", no_gps: "ບຣາວເຊີນີ້ຊອກຫາທີ່ຕັ້ງຂອງທ່ານບໍ່ໄດ້ — ພິມຊື່ເມືອງແທນ",
    gps_denied: "ບໍ່ໄດ້ອະນຸຍາດໃຫ້ໃຊ້ທີ່ຕັ້ງ — ພິມຊື່ເມືອງແທນ", no_place: "ບໍ່ພົບ. ລອງຊື່ແຂວງ ຫຼື ເມືອງທີ່ໃຫຍ່ກວ່າ.", failed: "ຕອນນີ້ກວດບໍ່ໄດ້. ກະລຸນາລອງໃໝ່.", busy: "ຕອນນີ້ມີການກວດຫຼາຍເກີນໄປ. ລໍຖ້າບຶດໜຶ່ງແລ້ວລອງໃໝ່.",
    lv_none: "ບໍ່ມີການເຕືອນ", lv_watch: "ຕິດຕາມ", lv_warn: "ລະວັງ", lv_danger: "ອັນຕະລາຍ", lv_unknown: "ບໍ່ຮູ້", st_clear: "ບໍ່ມີການເຕືອນ ຫຼື ຄ່າທີ່ເກີນເກນ ໃນທຸກແຫຼ່ງທີ່ກວດ", st_clear_partial: "ບໍ່ພົບຫຍັງໃນຂໍ້ມູນທີ່ໄດ້ມາ ແຕ່ບາງແຫຼ່ງດຶງບໍ່ໄດ້ — ຈຶ່ງບອກບໍ່ໄດ້ວ່າປອດໄພ",
    st_unknown: "ຕອນນີ້ດຶງຂໍ້ມູນບໍ່ໄດ້ເລີຍ ຈຶ່ງບອກບໍ່ໄດ້ວ່າມີໄພຫຼືບໍ່ — ໃຫ້ຕິດຕາມປະກາດໃນທ້ອງຖິ່ນ", st_watch: "ມີສິ່ງທີ່ຄວນຮູ້ ແຕ່ຍັງບໍ່ຕ້ອງປ່ຽນແຜນ", st_warn: "ມີໄພທີ່ຕ້ອງລະວັງ — ເບິ່ງທາງເລືອກຂອງທ່ານດ້ານລຸ່ມ",
    st_danger: "ມີໄພອັນຕະລາຍໃກ້ບ່ອນນີ້ — ເຮັດຕາມເຈົ້າໜ້າທີ່ໃນທ້ອງຖິ່ນກ່ອນ", missing: "ດຶງບໍ່ໄດ້: ", src_weather_s: "ດິນຟ້າອາກາດ", src_air_s: "ຄຸນນະພາບອາກາດ", src_quakes_s: "ແຜ່ນດິນໄຫວ", src_gdacs_s: "ໄພພິບັດ (GDACS)",
    area: "ພື້ນທີ່", checked: "ກວດເມື່ອ", hz_heat: "ຮ້ອນຈັດ", hz_haze: "ໝອກຄວັນ PM2.5", hz_rain: "ຝົນຕົກໜັກ", hz_wind: "ລົມແຮງ", hz_thunder: "ພາຍຸຟ້າຄະນອງ", hz_quake: "ແຜ່ນດິນໄຫວ", hz_tsunami: "ສຶນາມິ",
    hz_storm: "ພາຍຸໝູນເຂດຮ້ອນ", hz_flood: "ນ້ຳຖ້ວມ", hz_wildfire: "ໄຟໄໝ້ປ່າ", hz_volcano: "ພູເຂົາໄຟ", hz_drought: "ໄພແຫ້ງແລ້ງ", m_feels: "ຮູ້ສຶກຮ້ອນສູງສຸດ {v}°C ໃນ 24 ຊົ່ວໂມງຂ້າງໜ້າ", m_pm: "ສະເລ່ຍ 24 ຊົ່ວໂມງ {v} µg/m³",
    m_rain: "ຝົນ {v} ມມ ໃນ 24 ຊົ່ວໂມງ", m_flash: " · ມີຝົນຕົກແຮງຫຼາຍເປັນຊ່ວງໆ ອາດເກີດນ້ຳຖ້ວມຢ່າງກະທັນຫັນ", m_gust: "ລົມກະໂຊກສູງສຸດ {v} ກມ/ຊມ", m_thunder: "ຄາດວ່າມີພາຍຸຟ້າຄະນອງໃນ 24 ຊົ່ວໂມງ", m_quake: "ຂະໜາດ {v}, ຫ່າງ {km} ກມ, {h} ຊົ່ວໂມງກ່ອນ",
    m_tsunami: "ມີສັນຍານສຶນາມິຈາກແຜ່ນດິນໄຫວທີ່ຫ່າງ {km} ກມ — ສຳຄັນສະເພາະເມື່ອທ່ານຢູ່ແຄມທະເລ", m_far: "ຫ່າງ {km} ກມ", m_alert: "ການເຕືອນ GDACS: ", al_green: "ສີຂຽວ", al_orange: "ສີສົ້ມ", al_red: "ສີແດງ",
    guide_en: "(ຄຳແນະນຳເປັນພາສາອັງກິດ)", c_go_ahead: "ໄປຕາມແຜນໄດ້ ແຕ່ຖ້າເຫັນຫຍັງຜິດປົກກະຕິ ໃຫ້ຢຸດ ແລະ ກວດຄືນ", c_recheck: "ກວດຄືນກ່ອນອອກເດີນທາງ — ອາກາດປ່ຽນໄດ້ພາຍໃນບໍ່ເທົ່າໃດຊົ່ວໂມງ", c_go_with_care: "ໄປໄດ້ ແຕ່ກຽມສິ່ງທີ່ແຕ່ລະໄພດ້ານລຸ່ມແນະນຳ",
    c_prepare_kit: "ກຽມນ້ຳ, ຢາຂອງທ່ານ, ໄຟສາຍ ແລະ ແບັດເຕີຣີສຳຮອງ ໄວ້ໃກ້ຕົວ", c_delay_travel: "ເລື່ອນການເດີນທາງ ຫຼື ກິດຈະກຳນອກເຮືອນ — ໄວ້ເຮັດພາຍຫຼັງໄດ້ສະເໝີ", c_tell_someone: "ບອກຄົນທີ່ທ່ານໄວ້ໃຈວ່າທ່ານຢູ່ໃສ ແລະ ຈະກັບເມື່ອໃດ",
    c_follow_officials: "ເຮັດຕາມຄຳແນະນຳທາງການໃນທ້ອງຖິ່ນກ່ອນ", c_move_safe: "ຖ້າຢູ່ບ່ອນທີ່ສ່ຽງ ໃຫ້ຍ້າຍໄປບ່ອນທີ່ປອດໄພກວ່າ ເມື່ອການເຄື່ອນຍ້າຍປອດໄພແລ້ວ", hl_disaster: "ສາຍດ່ວນໄພພິບັດຂອງໄທ", hl_medical: "ສຸກເສີນທາງການແພດ",
    hl_police: "ຕຳຫຼວດ", hl_intl: "ສຸກເສີນສາກົນ (ມືຖື)", t_no_alerts: "ບໍ່ພົບໄພຢູ່ປາຍທາງ", t_go_prepared: "ໄປໄດ້ ແຕ່ມີສິ່ງທີ່ຄວນຮູ້ຢູ່ປາຍທາງ", t_both_risky: "ທັງຢູ່ນີ້ ແລະ ປາຍທາງ ມີໄພລະດັບລະວັງ",
    t_delay_if_you_can: "ປາຍທາງສ່ຽງກວ່າຢູ່ນີ້ — ຖ້າເລື່ອນໄດ້ກໍເລື່ອນ", t_dont_go_now: "ປາຍທາງມີໄພອັນຕະລາຍ — ຢ່າໄປຕອນນີ້", t_dest_unknown: "ຂໍ້ມູນປາຍທາງຍັງບໍ່ຄົບ ຈຶ່ງບອກບໍ່ໄດ້ວ່າໄປໄດ້", t_check_failed: "ຕອນນີ້ກວດການເດີນທາງບໍ່ໄດ້",
    t_km: "ປະມານ {km} ກມ ເປັນເສັ້ນຊື່", t_new: "ມີຢູ່ປາຍທາງ ແຕ່ບໍ່ມີຢູ່ນີ້: ", trip_first: "ກວດບ່ອນທີ່ທ່ານຢູ່ກ່ອນ ແລ້ວຈຶ່ງເພີ່ມປາຍທາງ", notify_title: "ໄພໃກ້ຕົວ: ລະດັບສູງຂຶ້ນ", notify_body: "ຕອນນີ້ຢູ່ລະດັບ {lv} — ເປີດເພື່ອເບິ່ງທາງເລືອກ"
  };

  // Khmer
  T.km = {
    back: "← KING DIADEM", title: "គ្រោះថ្នាក់នៅជិតអ្នក", lead: "ពិនិត្យកំដៅ ផ្សែងអ័ព្ទ PM2.5 ភ្លៀងធ្លាក់ខ្លាំង ខ្យល់ខ្លាំង រញ្ជួយដី ព្យុះ និងទឹកជំនន់ នៅកន្លែងដែលអ្នកនៅ ឬកំពុងនឹងទៅ", use_gps: "ប្រើទីតាំងរបស់ខ្ញុំ",
    or: "ឬ", search_ph: "វាយឈ្មោះទីក្រុង ឧ. ភ្នំពេញ", search: "ស្វែងរក", privacy: "ទីតាំងរបស់អ្នកត្រូវបានបង្គត់ទៅជាក្រឡាប្រហែល 11 គ.ម. មុនផ្ញើ។ មិនរក្សាទុកអ្វីទេ។ មិនចាំបាច់ចូលគណនី។", choices_h: "អ្វីដែលអ្នកនៅតែអាចធ្វើបាន",
    hotlines_h: "លេខបន្ទាន់", trip_h: "កំពុងនឹងធ្វើដំណើរ?", trip_lead: "វាយគោលដៅ ដើម្បីមើលថាតើនៅទីនោះមានគ្រោះថ្នាក់ដែលនៅទីនេះគ្មានឬទេ", trip_ph: "គោលដៅ ឧ. សៀមរាប", watch: "ពិនិត្យឡើងវិញរៀងរាល់ 15 នាទី ពេលទំព័រនេះបើក",
    watch_note: "បើកម្រិតកើនឡើង ទំព័រនឹងជូនដំណឹង (ត្រូវទុកទំព័រនេះបើក — មិនផ្ញើការជូនដំណឹងពេលបិទទេ)", push_h: "ទទួលសារពេលមានគ្រោះថ្នាក់នៅជិត", push_lead: "បើមានរញ្ជួយដីដែលអាចដឹងបាន ឬការព្រមានកម្រិតពណ៌ទឹកក្រូច ឬក្រហម សម្រាប់ព្យុះ ទឹកជំនន់ ឬភ្លើងឆេះព្រៃ នៅជិតតំបន់នេះ អ្នកនឹងទទួលការជូនដំណឹង ទោះបិទទំព័រនេះក៏ដោយ · បើការព្យាករបង្ហាញ PM2.5 កម្រិតក្រហម កំដៅដល់កម្រិតគ្រោះថ្នាក់ ឬភ្លៀងធ្លាក់ខ្លាំងណាស់ អ្នកនឹងទទួលការព្រមានម្តងក្នុងមួយថ្ងៃ នៅពេលថ្ងៃ",
    push_on: "បើកការជូនដំណឹង", push_update: "ប្រើទីតាំងនេះជំនួសវិញ", push_off: "បិទការជូនដំណឹង", push_note: "ការជូនដំណឹងរញ្ជួយដីមកក្រោយពេលវាកើតឡើង មិនមែនការព្រមានជាមុនទេ ហើយអាចយឺតច្រើននាទី · រក្សាទុកតែតំបន់ប្រហែល 11 គ.ម. គ្មានគណនី ពេលបិទនឹងលុបភ្លាម",
    push_ios: "នៅលើ iPhone៖ ចុច Share រួច \"Add to Home Screen\" បើកពីរូបតំណាងនោះ ហើយត្រឡប់មកទំព័រនេះវិញ (iOS 16.4 ឡើងទៅ)", push_unsupported: "កម្មវិធីរុករកនេះមិនទាន់អាចទទួលការជូនដំណឹងពីវេបបានទេ",
    push_denied: "ការជូនដំណឹងត្រូវបានរារាំង អ្នកអាចអនុញ្ញាតក្នុងការកំណត់របស់កម្មវិធីរុករក", push_done: "បានបើកហើយ។ បានផ្ញើសារសាកល្បងទៅឧបករណ៍នេះ", push_done_quiet: "បានបើកហើយ ប៉ុន្តែសារសាកល្បងមិនទាន់ដល់ឧបករណ៍នេះទេ។ សូមព្យាយាមម្តងទៀត",
    push_offed: "បានបិទហើយ។ បានលុបតំបន់របស់អ្នកហើយ", push_unavailable: "ប្រព័ន្ធជូនដំណឹងកំពុងបិទនៅពេលនេះ", about_h: "ទិន្នន័យមកពីណា", src_weather: "កំដៅ ភ្លៀង ខ្យល់ ព្យុះផ្គររន្ទះ PM2.5៖ ការព្យាករ 24 ម៉ោងពី Open-Meteo",
    src_quake: "រញ្ជួយដី៖ USGS (និង shindo របស់ JMA នៅជប៉ុន) 24 ម៉ោងចុងក្រោយ", src_gdacs: "ព្យុះ ទឹកជំនន់ ភ្លើងឆេះព្រៃ ភ្នំភ្លើង គ្រោះរាំងស្ងួត៖ GDACS (UN OCHA និងគណៈកម្មការអឺរ៉ុប)", src_rules: "កម្រិតកំណត់៖ សន្ទស្សន៍កំដៅរបស់នាយកដ្ឋានឧតុនិយមថៃ · PM2.5 24 ម៉ោងរបស់នាយកដ្ឋានត្រួតពិនិត្យការបំពុលថៃ · ចម្ងាយរញ្ជួយដី និងព្យុះ ជាការប៉ាន់ស្មានដោយប្រុងប្រយ័ត្ន",
    src_official: "ការព្រមានផ្លូវការក្នុងតំបន់ តែងមកមុនទំព័រនេះជានិច្ច", locating: "កំពុងស្វែងរកទីតាំងរបស់អ្នក…", checking: "កំពុងពិនិត្យគ្រោះថ្នាក់…", searching: "កំពុងស្វែងរក…", no_gps: "កម្មវិធីរុករកនេះរកទីតាំងរបស់អ្នកមិនឃើញ — សូមវាយឈ្មោះទីក្រុងជំនួស",
    gps_denied: "មិនបានអនុញ្ញាតឱ្យប្រើទីតាំង — សូមវាយឈ្មោះទីក្រុងជំនួស", no_place: "រកមិនឃើញ។ សាកល្បងឈ្មោះខេត្ត ឬទីក្រុងធំជាងនេះ។", failed: "មិនអាចពិនិត្យបាននៅពេលនេះ។ សូមព្យាយាមម្តងទៀត។", busy: "មានការពិនិត្យច្រើនពេកនៅពេលនេះ។ សូមរង់ចាំបន្តិច រួចព្យាយាមម្តងទៀត។",
    lv_none: "គ្មានការព្រមាន", lv_watch: "តាមដាន", lv_warn: "ប្រុងប្រយ័ត្ន", lv_danger: "គ្រោះថ្នាក់", lv_unknown: "មិនដឹង", st_clear: "គ្មានការព្រមាន ឬតម្លៃលើសកម្រិត នៅក្នុងប្រភពណាមួយដែលបានពិនិត្យ",
    st_clear_partial: "រកមិនឃើញអ្វីទេក្នុងទិន្នន័យដែលទទួលបាន ប៉ុន្តែប្រភពខ្លះទាញមិនបាន — ដូច្នេះយើងមិនអាចនិយាយថាមានសុវត្ថិភាពទេ", st_unknown: "មិនអាចទាញទិន្នន័យបាននៅពេលនេះ ដូច្នេះយើងមិនអាចប្រាប់ថាមានគ្រោះថ្នាក់ឬអត់ — សូមធ្វើតាមសេចក្តីប្រកាសក្នុងតំបន់",
    st_watch: "មានរឿងគួរដឹង ប៉ុន្តែមិនទាន់ចាំបាច់ប្តូរផែនការទេ", st_warn: "មានគ្រោះថ្នាក់ដែលត្រូវប្រុងប្រយ័ត្ន — មើលជម្រើសរបស់អ្នកខាងក្រោម", st_danger: "មានគ្រោះថ្នាក់ធ្ងន់ធ្ងរនៅជិតកន្លែងនេះ — ធ្វើតាមអាជ្ញាធរក្នុងតំបន់ជាមុនសិន",
    missing: "ទាញមិនបាន៖ ", src_weather_s: "អាកាសធាតុ", src_air_s: "គុណភាពខ្យល់", src_quakes_s: "រញ្ជួយដី", src_gdacs_s: "គ្រោះមហន្តរាយ (GDACS)", area: "តំបន់", checked: "ពិនិត្យនៅម៉ោង", hz_heat: "កំដៅខ្លាំង",
    hz_haze: "ផ្សែងអ័ព្ទ PM2.5", hz_rain: "ភ្លៀងធ្លាក់ខ្លាំង", hz_wind: "ខ្យល់ខ្លាំង", hz_thunder: "ព្យុះផ្គររន្ទះ", hz_quake: "រញ្ជួយដី", hz_tsunami: "រលកស៊ូណាមិ", hz_storm: "ព្យុះត្រូពិច", hz_flood: "ទឹកជំនន់",
    hz_wildfire: "ភ្លើងឆេះព្រៃ", hz_volcano: "ភ្នំភ្លើង", hz_drought: "គ្រោះរាំងស្ងួត", m_feels: "សីតុណ្ហភាពដែលមានអារម្មណ៍រហូតដល់ {v}°C ក្នុង 24 ម៉ោងខាងមុខ", m_pm: "មធ្យម 24 ម៉ោង {v} µg/m³", m_rain: "ភ្លៀង {v} ម.ម. ក្នុង 24 ម៉ោង",
    m_flash: " · មានភ្លៀងខ្លាំងៗម្តងម្កាល អាចមានទឹកជំនន់ភ្លាមៗ", m_gust: "ខ្យល់បក់ខ្លាំងរហូតដល់ {v} គ.ម./ម៉ោង", m_thunder: "មានការព្យាករព្យុះផ្គររន្ទះក្នុង 24 ម៉ោង", m_quake: "កម្រិត {v} ចម្ងាយ {km} គ.ម. កាលពី {h} ម៉ោងមុន",
    m_tsunami: "សញ្ញាស៊ូណាមិលើរញ្ជួយដីចម្ងាយ {km} គ.ម. — សំខាន់តែពេលអ្នកនៅតាមឆ្នេរ", m_far: "ចម្ងាយ {km} គ.ម.", m_alert: "ការព្រមាន GDACS៖ ", al_green: "បៃតង", al_orange: "ទឹកក្រូច", al_red: "ក្រហម",
    guide_en: "(ដំបូន្មានជាភាសាអង់គ្លេស)", c_go_ahead: "បន្តផែនការរបស់អ្នក ប៉ុន្តែឈប់ ហើយពិនិត្យឡើងវិញ បើមានអ្វីមើលទៅមិនប្រក្រតី", c_recheck: "ពិនិត្យឡើងវិញមុនចេញដំណើរ — អាកាសធាតុអាចប្រែប្រួលក្នុងរយៈពេលប៉ុន្មានម៉ោង",
    c_go_with_care: "អ្នកអាចទៅបាន ប៉ុន្តែត្រៀមរបស់ដែលគ្រោះថ្នាក់នីមួយៗខាងក្រោមណែនាំ", c_prepare_kit: "ទុកទឹក ថ្នាំរបស់អ្នក ពិល និងថ្មបម្រុង នៅជិតខ្លួន", c_delay_travel: "ពន្យារការធ្វើដំណើរ ឬសកម្មភាពក្រៅផ្ទះ — អ្នកអាចធ្វើពេលក្រោយបានជានិច្ច",
    c_tell_someone: "ប្រាប់អ្នកដែលអ្នកទុកចិត្តថាអ្នកនៅឯណា និងពេលណាត្រឡប់មកវិញ", c_follow_officials: "ធ្វើតាមការណែនាំផ្លូវការក្នុងតំបន់ជាមុនសិន", c_move_safe: "បើអ្នកនៅកន្លែងប្រថុយប្រថាន សូមផ្លាស់ទៅកន្លែងដែលមានសុវត្ថិភាពជាង នៅពេលការផ្លាស់ទីមានសុវត្ថិភាព",
    hl_disaster: "ខ្សែទូរស័ព្ទគ្រោះមហន្តរាយថៃ", hl_medical: "សង្គ្រោះបន្ទាន់វេជ្ជសាស្ត្រ", hl_police: "ប៉ូលិស", hl_intl: "លេខបន្ទាន់អន្តរជាតិ (ទូរស័ព្ទដៃ)", t_no_alerts: "រកមិនឃើញគ្រោះថ្នាក់នៅគោលដៅ",
    t_go_prepared: "អ្នកអាចទៅបាន ប៉ុន្តែមានរឿងគួរដឹងនៅគោលដៅ", t_both_risky: "ទាំងទីនេះ និងគោលដៅ មានគ្រោះថ្នាក់កម្រិតប្រុងប្រយ័ត្ន", t_delay_if_you_can: "គោលដៅមានហានិភ័យច្រើនជាងទីនេះ — ពន្យារបើអាច",
    t_dont_go_now: "មានគ្រោះថ្នាក់ធ្ងន់ធ្ងរនៅគោលដៅ — កុំទៅពេលនេះ", t_dest_unknown: "ទិន្នន័យគោលដៅមិនទាន់គ្រប់ ដូច្នេះយើងមិនអាចនិយាយថាទៅបានទេ", t_check_failed: "មិនអាចពិនិត្យការធ្វើដំណើរបាននៅពេលនេះ",
    t_km: "ប្រហែល {km} គ.ម. ជាបន្ទាត់ត្រង់", t_new: "មាននៅគោលដៅ តែគ្មាននៅទីនេះ៖ ", trip_first: "ពិនិត្យកន្លែងដែលអ្នកនៅមុនសិន រួចបន្ថែមគោលដៅ", notify_title: "គ្រោះថ្នាក់នៅជិតអ្នក៖ កម្រិតបានកើនឡើង",
    notify_body: "ឥឡូវនៅកម្រិត {lv} — បើកដើម្បីមើលជម្រើសរបស់អ្នក"
  };

  // Hindi
  T.hi = {
    back: "← KING DIADEM", title: "आपके आसपास के खतरे", lead: "जहाँ आप हैं या जहाँ जा रहे हैं, वहाँ की गर्मी, PM2.5 धुंध, भारी बारिश, तेज़ हवा, भूकंप, तूफ़ान और बाढ़ जाँचें", use_gps: "मेरी लोकेशन इस्तेमाल करें",
    or: "या", search_ph: "शहर का नाम लिखें, जैसे दिल्ली", search: "खोजें", privacy: "भेजने से पहले आपकी लोकेशन को लगभग 11 किमी के खाने तक गोल किया जाता है। कुछ भी सेव नहीं होता। लॉगिन की ज़रूरत नहीं।",
    choices_h: "आप अभी क्या कर सकते हैं", hotlines_h: "आपातकालीन नंबर", trip_h: "यात्रा पर जा रहे हैं?", trip_lead: "अपनी मंज़िल लिखें और देखें कि वहाँ ऐसे खतरे तो नहीं जो यहाँ नहीं हैं", trip_ph: "मंज़िल, जैसे मुंबई",
    watch: "जब तक यह पेज खुला है, हर 15 मिनट में दोबारा जाँचें", watch_note: "अगर स्तर बढ़ता है तो पेज आपको बताएगा (पेज खुला रहना चाहिए — बंद होने पर अलर्ट नहीं भेजे जाते)", push_h: "खतरा पास होने पर संदेश पाएँ",
    push_lead: "अगर इस इलाके के पास महसूस होने लायक भूकंप आए, या तूफ़ान, बाढ़ या जंगल की आग की नारंगी या लाल चेतावनी हो, तो यह पेज बंद होने पर भी आपको सूचना मिलेगी · अगर पूर्वानुमान में PM2.5 लाल स्तर पर हो, खतरनाक गर्मी हो या बहुत भारी बारिश हो, तो दिन के समय, दिन में एक बार अलर्ट मिलेगा",
    push_on: "अलर्ट चालू करें", push_update: "इसके बजाय यह लोकेशन इस्तेमाल करें", push_off: "अलर्ट बंद करें", push_note: "भूकंप का अलर्ट भूकंप आने के बाद आता है, पहले से चेतावनी नहीं, और कुछ मिनट देर से आ सकता है · सिर्फ़ लगभग 11 किमी का इलाका रखा जाता है, कोई अकाउंट नहीं; बंद करते ही मिट जाता है",
    push_ios: "iPhone पर: शेयर दबाएँ, फिर \"होम स्क्रीन में जोड़ें\", उस आइकन से खोलें और यहाँ वापस आएँ (iOS 16.4 या नया)", push_unsupported: "यह ब्राउज़र अभी वेब सूचनाएँ नहीं ले सकता", push_denied: "सूचनाएँ ब्लॉक हैं; आप ब्राउज़र की सेटिंग में इन्हें चालू कर सकते हैं",
    push_done: "अलर्ट चालू हो गए। इस डिवाइस पर एक टेस्ट संदेश भेजा गया", push_done_quiet: "अलर्ट चालू हैं, पर टेस्ट संदेश इस डिवाइस तक नहीं पहुँचा। कृपया फिर से कोशिश करें", push_offed: "अलर्ट बंद हो गए। आपका इलाका मिटा दिया गया",
    push_unavailable: "अलर्ट अभी बंद हैं", about_h: "डेटा कहाँ से आता है", src_weather: "गर्मी, बारिश, हवा, आँधी-तूफ़ान, PM2.5: Open-Meteo का 24 घंटे का पूर्वानुमान", src_quake: "भूकंप: USGS (जापान में JMA शिंदो भी), पिछले 24 घंटे",
    src_gdacs: "तूफ़ान, बाढ़, जंगल की आग, ज्वालामुखी, सूखा: GDACS (संयुक्त राष्ट्र OCHA और यूरोपीय आयोग)", src_rules: "सीमाएँ: थाईलैंड मौसम विभाग का हीट इंडेक्स · थाईलैंड प्रदूषण नियंत्रण विभाग का 24 घंटे का PM2.5 · भूकंप और तूफ़ान की दूरी सावधानी से लगाया गया अनुमान है",
    src_official: "स्थानीय सरकारी चेतावनी हमेशा इस पेज से पहले मानें", locating: "आपकी लोकेशन ढूँढ रहे हैं…", checking: "खतरे जाँच रहे हैं…", searching: "खोज रहे हैं…", no_gps: "यह ब्राउज़र आपकी लोकेशन नहीं ढूँढ पा रहा — शहर का नाम लिखें",
    gps_denied: "लोकेशन की अनुमति नहीं मिली — शहर का नाम लिखें", no_place: "कुछ नहीं मिला। राज्य या बड़े शहर का नाम आज़माएँ।", failed: "अभी जाँच नहीं हो सकी। कृपया फिर से कोशिश करें।", busy: "अभी बहुत ज़्यादा जाँचें हो रही हैं। थोड़ा रुककर फिर कोशिश करें।",
    lv_none: "कोई अलर्ट नहीं", lv_watch: "नज़र रखें", lv_warn: "सावधान", lv_danger: "खतरा", lv_unknown: "पता नहीं", st_clear: "जाँचे गए किसी भी स्रोत में कोई चेतावनी या सीमा से ऊपर का आँकड़ा नहीं",
    st_clear_partial: "जो डेटा मिला उसमें कुछ नहीं दिखा, पर कुछ स्रोत नहीं मिल पाए — इसलिए हम इसे सुरक्षित नहीं कह सकते", st_unknown: "अभी कोई डेटा नहीं मिल पाया, इसलिए हम नहीं कह सकते कि खतरा है या नहीं — स्थानीय घोषणाओं का पालन करें",
    st_watch: "जानने लायक कुछ है, पर अभी योजना बदलने की ज़रूरत नहीं", st_warn: "सावधान रहने लायक खतरा है — नीचे अपने विकल्प देखें", st_danger: "इस जगह के पास गंभीर खतरा है — पहले स्थानीय अधिकारियों की बात मानें",
    missing: "नहीं मिल पाया: ", src_weather_s: "मौसम", src_air_s: "हवा की गुणवत्ता", src_quakes_s: "भूकंप", src_gdacs_s: "आपदाएँ (GDACS)", area: "इलाका", checked: "जाँच का समय", hz_heat: "भीषण गर्मी",
    hz_haze: "PM2.5 धुंध", hz_rain: "भारी बारिश", hz_wind: "तेज़ हवा", hz_thunder: "आँधी-तूफ़ान", hz_quake: "भूकंप", hz_tsunami: "सुनामी", hz_storm: "चक्रवात", hz_flood: "बाढ़", hz_wildfire: "जंगल की आग",
    hz_volcano: "ज्वालामुखी", hz_drought: "सूखा", m_feels: "अगले 24 घंटों में महसूस होने वाला तापमान {v}°C तक", m_pm: "24 घंटे का औसत {v} µg/m³", m_rain: "24 घंटों में {v} मिमी बारिश", m_flash: " · बीच-बीच में बहुत तेज़ बारिश, अचानक बाढ़ आ सकती है",
    m_gust: "हवा के झोंके {v} किमी/घंटा तक", m_thunder: "24 घंटों में आँधी-तूफ़ान का पूर्वानुमान", m_quake: "तीव्रता {v}, {km} किमी दूर, {h} घंटे पहले", m_tsunami: "{km} किमी दूर के भूकंप पर सुनामी का संकेत — यह सिर्फ़ तट पर होने पर मायने रखता है",
    m_far: "{km} किमी दूर", m_alert: "GDACS चेतावनी: ", al_green: "हरी", al_orange: "नारंगी", al_red: "लाल", guide_en: "(सलाह अंग्रेज़ी में है)", c_go_ahead: "अपनी योजना जारी रखें, पर कुछ गड़बड़ लगे तो रुककर दोबारा जाँचें",
    c_recheck: "निकलने से पहले दोबारा जाँचें — मौसम कुछ घंटों में बदल सकता है", c_go_with_care: "आप जा सकते हैं, पर नीचे हर खतरे के लिए बताई गई चीज़ें साथ रखें", c_prepare_kit: "पानी, अपनी दवाइयाँ, टॉर्च और पावर बैंक पास रखें",
    c_delay_travel: "यात्रा या बाहर की योजना टाल दें — आप इसे बाद में भी कर सकते हैं", c_tell_someone: "किसी भरोसेमंद व्यक्ति को बताएँ कि आप कहाँ हैं और कब लौटेंगे", c_follow_officials: "पहले स्थानीय सरकारी निर्देशों का पालन करें",
    c_move_safe: "अगर आप जोखिम वाली जगह पर हैं, तो जब निकलना सुरक्षित हो तब किसी ज़्यादा सुरक्षित जगह चले जाएँ", hl_disaster: "थाईलैंड आपदा हेल्पलाइन", hl_medical: "मेडिकल इमरजेंसी", hl_police: "पुलिस",
    hl_intl: "अंतरराष्ट्रीय आपातकाल (मोबाइल)", t_no_alerts: "मंज़िल पर कोई खतरा नहीं मिला", t_go_prepared: "आप जा सकते हैं, पर मंज़िल के बारे में कुछ जानने लायक है", t_both_risky: "यहाँ और मंज़िल, दोनों जगह सावधानी वाले खतरे हैं",
    t_delay_if_you_can: "मंज़िल यहाँ से ज़्यादा जोखिम भरी है — हो सके तो टाल दें", t_dont_go_now: "मंज़िल पर गंभीर खतरा है — अभी न जाएँ", t_dest_unknown: "मंज़िल का डेटा अधूरा है, इसलिए हम नहीं कह सकते कि जाना ठीक है",
    t_check_failed: "अभी यात्रा की जाँच नहीं हो सकी", t_km: "सीधी रेखा में लगभग {km} किमी", t_new: "मंज़िल पर है पर यहाँ नहीं: ", trip_first: "पहले अपनी अभी की जगह जाँचें, फिर मंज़िल जोड़ें", notify_title: "आपके आसपास खतरा: स्तर बढ़ा",
    notify_body: "अब {lv} — अपने विकल्प देखने के लिए खोलें"
  };

  // Indonesian
  T.id = {
    back: "← KING DIADEM", title: "Bahaya di dekat Anda", lead: "Cek panas, kabut asap PM2.5, hujan lebat, angin kencang, gempa, badai, dan banjir di tempat Anda berada atau yang akan Anda tuju",
    use_gps: "Pakai lokasi saya", or: "atau", search_ph: "Ketik nama kota, mis. Jakarta", search: "Cari", privacy: "Lokasi Anda dibulatkan ke kotak sekitar 11 km sebelum dikirim. Tidak ada yang disimpan. Tanpa login.",
    choices_h: "Yang masih bisa Anda lakukan", hotlines_h: "Nomor darurat", trip_h: "Mau bepergian?", trip_lead: "Ketik tujuan Anda untuk melihat bahaya di sana yang tidak ada di sini", trip_ph: "Tujuan, mis. Bali",
    watch: "Cek ulang setiap 15 menit selama halaman ini terbuka", watch_note: "Jika level naik, halaman ini akan memberi tahu Anda (halaman harus tetap terbuka — tidak ada peringatan saat ditutup)",
    push_h: "Dapat pesan saat ada bahaya di dekat Anda", push_lead: "Jika ada gempa yang terasa, atau peringatan oranye atau merah untuk badai, banjir, atau kebakaran hutan di dekat area ini, Anda akan mendapat notifikasi meski halaman ini ditutup · Jika prakiraan menunjukkan PM2.5 level merah, panas berbahaya, atau hujan sangat lebat, Anda mendapat satu peringatan pada siang hari, sekali sehari",
    push_on: "Nyalakan peringatan", push_update: "Pakai lokasi ini saja", push_off: "Matikan peringatan", push_note: "Peringatan gempa dikirim setelah gempa terjadi, bukan peringatan dini, dan bisa terlambat beberapa menit · Hanya area sekitar 11 km yang disimpan, tanpa akun; mematikan peringatan langsung menghapusnya",
    push_ios: "Di iPhone: ketuk Bagikan, lalu \"Tambah ke Layar Utama\", buka dari ikon itu dan kembali ke sini (iOS 16.4 atau lebih baru)", push_unsupported: "Browser ini belum bisa menerima notifikasi web",
    push_denied: "Notifikasi diblokir; Anda bisa mengizinkannya di pengaturan browser", push_done: "Peringatan aktif. Pesan uji sudah dikirim ke perangkat ini", push_done_quiet: "Peringatan aktif, tetapi pesan uji belum sampai ke perangkat ini. Silakan coba lagi",
    push_offed: "Peringatan mati. Area Anda sudah dihapus", push_unavailable: "Sistem peringatan sedang dimatikan", about_h: "Dari mana datanya", src_weather: "Panas, hujan, angin, badai petir, PM2.5: prakiraan 24 jam dari Open-Meteo",
    src_quake: "Gempa: USGS (ditambah skala shindo JMA di Jepang), 24 jam terakhir", src_gdacs: "Badai, banjir, kebakaran hutan, gunung api, kekeringan: GDACS (UN OCHA dan Komisi Eropa)", src_rules: "Ambang batas: indeks panas Departemen Meteorologi Thailand · PM2.5 24 jam dari Departemen Pengendalian Polusi Thailand · jarak gempa dan badai adalah perkiraan yang hati-hati",
    src_official: "Peringatan resmi setempat selalu lebih utama daripada halaman ini", locating: "Mencari lokasi Anda…", checking: "Mengecek bahaya…", searching: "Mencari…", no_gps: "Browser ini tidak bisa menemukan lokasi Anda — ketik nama kota saja",
    gps_denied: "Izin lokasi tidak diberikan — ketik nama kota saja", no_place: "Tidak ditemukan. Coba nama provinsi atau kota yang lebih besar.", failed: "Belum bisa dicek sekarang. Silakan coba lagi.",
    busy: "Terlalu banyak pengecekan saat ini. Tunggu sebentar lalu coba lagi.", lv_none: "Tidak ada peringatan", lv_watch: "Waspada", lv_warn: "Siaga", lv_danger: "Bahaya", lv_unknown: "Tidak diketahui",
    st_clear: "Tidak ada peringatan atau angka di atas ambang batas dari semua sumber yang dicek", st_clear_partial: "Tidak ada temuan dari data yang berhasil didapat, tetapi beberapa sumber gagal — jadi kami tidak bisa bilang aman",
    st_unknown: "Belum ada data yang bisa diambil, jadi kami tidak bisa bilang ada bahaya atau tidak — ikuti pengumuman setempat", st_watch: "Ada hal yang perlu diketahui, tapi belum perlu mengubah rencana",
    st_warn: "Ada bahaya yang perlu diwaspadai — lihat pilihan Anda di bawah", st_danger: "Ada bahaya serius di dekat tempat ini — ikuti petugas setempat lebih dulu", missing: "Gagal mengambil: ",
    src_weather_s: "cuaca", src_air_s: "kualitas udara", src_quakes_s: "gempa", src_gdacs_s: "bencana (GDACS)", area: "Area", checked: "Dicek pukul", hz_heat: "Panas ekstrem", hz_haze: "Kabut asap PM2.5",
    hz_rain: "Hujan lebat", hz_wind: "Angin kencang", hz_thunder: "Badai petir", hz_quake: "Gempa", hz_tsunami: "Tsunami", hz_storm: "Siklon tropis", hz_flood: "Banjir", hz_wildfire: "Kebakaran hutan",
    hz_volcano: "Gunung api", hz_drought: "Kekeringan", m_feels: "Suhu terasa hingga {v}°C dalam 24 jam ke depan", m_pm: "Rata-rata 24 jam {v} µg/m³", m_rain: "Hujan {v} mm dalam 24 jam", m_flash: " · termasuk hujan sangat deras sesaat, bisa terjadi banjir bandang",
    m_gust: "Embusan angin hingga {v} km/jam", m_thunder: "Diperkirakan ada badai petir dalam 24 jam", m_quake: "Magnitudo {v}, {km} km dari sini, {h} jam lalu", m_tsunami: "Tanda tsunami pada gempa {km} km dari sini — hanya penting jika Anda di pantai",
    m_far: "{km} km dari sini", m_alert: "Peringatan GDACS: ", al_green: "hijau", al_orange: "oranye", al_red: "merah", guide_en: "(saran dalam bahasa Inggris)", c_go_ahead: "Lanjutkan rencana Anda, tapi berhenti dan cek ulang jika ada yang terasa janggal",
    c_recheck: "Cek ulang sebelum berangkat — cuaca bisa berubah dalam hitungan jam", c_go_with_care: "Anda bisa pergi, tapi bawa apa yang disarankan untuk tiap bahaya di bawah", c_prepare_kit: "Simpan air, obat-obatan Anda, senter, dan power bank di dekat Anda",
    c_delay_travel: "Tunda perjalanan atau kegiatan di luar — Anda selalu bisa melakukannya nanti", c_tell_someone: "Beri tahu orang yang Anda percaya di mana Anda berada dan kapan kembali",
    c_follow_officials: "Ikuti instruksi resmi setempat lebih dulu", c_move_safe: "Jika Anda di tempat berisiko, pindah ke tempat yang lebih aman saat sudah aman untuk bergerak", hl_disaster: "Hotline bencana Thailand",
    hl_medical: "Darurat medis", hl_police: "Polisi", hl_intl: "Darurat internasional (ponsel)", t_no_alerts: "Tidak ada bahaya di tujuan", t_go_prepared: "Anda bisa pergi, tapi ada hal yang perlu diketahui di tujuan",
    t_both_risky: "Di sini dan di tujuan sama-sama ada bahaya tingkat siaga", t_delay_if_you_can: "Tujuan lebih berisiko daripada di sini — tunda jika bisa", t_dont_go_now: "Ada bahaya serius di tujuan — jangan pergi sekarang",
    t_dest_unknown: "Data tujuan belum lengkap, jadi kami tidak bisa bilang aman untuk pergi", t_check_failed: "Perjalanan belum bisa dicek sekarang", t_km: "Sekitar {km} km garis lurus", t_new: "Ada di tujuan tapi tidak di sini: ",
    trip_first: "Cek tempat Anda sekarang dulu, lalu tambahkan tujuan", notify_title: "Bahaya di dekat Anda: level naik", notify_body: "Sekarang {lv} — buka untuk melihat pilihan Anda"
  };

  // Arabic
  T.ar = {
    back: "→ KING DIADEM", title: "المخاطر القريبة منك", lead: "تحقّق من الحرّ الشديد وضباب PM2.5 والأمطار الغزيرة والرياح القوية والزلازل والعواصف والفيضانات في مكانك أو في وجهتك", use_gps: "استخدم موقعي",
    or: "أو", search_ph: "اكتب اسم مدينة، مثل دبي", search: "بحث", privacy: "يُقرَّب موقعك إلى مربع بحجم 11 كم تقريبًا قبل إرساله. لا يُحفظ شيء. لا حاجة لتسجيل الدخول.", choices_h: "ما يمكنك فعله الآن",
    hotlines_h: "أرقام الطوارئ", trip_h: "هل ستسافر؟", trip_lead: "اكتب وجهتك لترى المخاطر الموجودة هناك وغير الموجودة هنا", trip_ph: "الوجهة، مثل بانكوك", watch: "أعد الفحص كل 15 دقيقة ما دامت هذه الصفحة مفتوحة",
    watch_note: "إذا ارتفع المستوى فستنبّهك الصفحة (يجب أن تبقى مفتوحة — لا تُرسل تنبيهات عند إغلاقها)", push_h: "تلقَّ رسالة عندما يقترب خطر", push_lead: "إذا وقع زلزال محسوس، أو صدر تنبيه برتقالي أو أحمر لعاصفة أو فيضان أو حريق غابات قرب هذه المنطقة، يصلك إشعار حتى لو كانت الصفحة مغلقة · وإذا توقّعت النشرة PM2.5 بالمستوى الأحمر أو حرًّا خطيرًا أو أمطارًا غزيرة جدًا، يصلك تنبيه واحد نهارًا كل يوم",
    push_on: "شغّل التنبيهات", push_update: "استخدم هذا الموقع بدلًا من ذلك", push_off: "أوقف التنبيهات", push_note: "تنبيه الزلزال يصل بعد وقوعه وليس إنذارًا مبكرًا، وقد يتأخر بضع دقائق · نحتفظ فقط بمنطقة تقارب 11 كم، بلا حساب؛ وعند الإيقاف تُحذف فورًا",
    push_ios: "على iPhone: اضغط مشاركة ثم \"إضافة إلى الشاشة الرئيسية\"، وافتح من تلك الأيقونة ثم عُد إلى هنا (iOS 16.4 أو أحدث)", push_unsupported: "هذا المتصفح لا يستقبل إشعارات الويب بعد",
    push_denied: "الإشعارات محظورة؛ يمكنك السماح بها من إعدادات المتصفح", push_done: "تم تشغيل التنبيهات. أُرسلت رسالة تجريبية إلى هذا الجهاز", push_done_quiet: "تم تشغيل التنبيهات، لكن الرسالة التجريبية لم تصل إلى هذا الجهاز. يُرجى المحاولة مرة أخرى",
    push_offed: "تم إيقاف التنبيهات وحُذفت منطقتك", push_unavailable: "التنبيهات متوقفة حاليًا", about_h: "من أين تأتي البيانات", src_weather: "الحرّ والمطر والرياح والعواصف الرعدية وPM2.5: توقعات 24 ساعة من Open-Meteo",
    src_quake: "الزلازل: USGS (ومقياس شيندو من JMA في اليابان)، آخر 24 ساعة", src_gdacs: "العواصف والفيضانات وحرائق الغابات والبراكين والجفاف: GDACS (مكتب الأمم المتحدة لتنسيق الشؤون الإنسانية والمفوضية الأوروبية)",
    src_rules: "الحدود: مؤشر الحرارة لإدارة الأرصاد الجوية التايلاندية · PM2.5 لمدة 24 ساعة من إدارة مكافحة التلوث التايلاندية · مسافات الزلازل والعواصف تقديرات حذرة", src_official: "التحذيرات الرسمية المحلية تأتي دائمًا قبل هذه الصفحة",
    locating: "جارٍ تحديد موقعك…", checking: "جارٍ فحص المخاطر…", searching: "جارٍ البحث…", no_gps: "لا يستطيع هذا المتصفح تحديد موقعك — اكتب اسم مدينة بدلًا من ذلك", gps_denied: "لم يُمنح إذن الموقع — اكتب اسم مدينة بدلًا من ذلك",
    no_place: "لا توجد نتائج. جرّب اسم محافظة أو مدينة أكبر.", failed: "تعذّر الفحص الآن. يُرجى المحاولة مرة أخرى.", busy: "عدد الفحوص كبير الآن. انتظر قليلًا ثم حاول مرة أخرى.", lv_none: "لا تنبيهات",
    lv_watch: "انتبه", lv_warn: "حذر", lv_danger: "خطر", lv_unknown: "غير معروف", st_clear: "لا تحذيرات ولا قراءات فوق الحدود في أي مصدر تم فحصه", st_clear_partial: "لم نجد شيئًا في البيانات التي حصلنا عليها، لكن تعذّر الوصول إلى بعض المصادر — لذا لا نستطيع القول إن المكان آمن",
    st_unknown: "تعذّر الحصول على أي بيانات الآن، لذا لا نستطيع القول إن كان هناك خطر — اتبع الإعلانات المحلية", st_watch: "هناك ما يستحق المعرفة، لكن لا داعي بعد لتغيير خططك", st_warn: "هناك خطر يستدعي الحذر — اطّلع على خياراتك أدناه",
    st_danger: "هناك خطر جسيم قرب هذا المكان — اتبع تعليمات السلطات المحلية أولًا", missing: "تعذّر جلب: ", src_weather_s: "الطقس", src_air_s: "جودة الهواء", src_quakes_s: "الزلازل", src_gdacs_s: "الكوارث (GDACS)",
    area: "المنطقة", checked: "وقت الفحص", hz_heat: "حرّ شديد", hz_haze: "ضباب PM2.5", hz_rain: "أمطار غزيرة", hz_wind: "رياح قوية", hz_thunder: "عواصف رعدية", hz_quake: "زلزال", hz_tsunami: "تسونامي", hz_storm: "إعصار مداري",
    hz_flood: "فيضان", hz_wildfire: "حريق غابات", hz_volcano: "بركان", hz_drought: "جفاف", m_feels: "الحرارة المحسوسة حتى {v}°C خلال الـ24 ساعة القادمة", m_pm: "متوسط 24 ساعة {v} ميكروغرام/م³", m_rain: "{v} مم من المطر خلال 24 ساعة",
    m_flash: " · تشمل زخات شديدة جدًا، وقد تحدث فيضانات مفاجئة", m_gust: "هبّات رياح حتى {v} كم/س", m_thunder: "عواصف رعدية متوقعة خلال 24 ساعة", m_quake: "بقوة {v}، على بعد {km} كم، قبل {h} ساعة",
    m_tsunami: "علامة تسونامي على زلزال على بعد {km} كم — تهمّك فقط إن كنت على الساحل", m_far: "على بعد {km} كم", m_alert: "تنبيه GDACS: ", al_green: "أخضر", al_orange: "برتقالي", al_red: "أحمر", guide_en: "(النصائح باللغة الإنجليزية)",
    c_go_ahead: "تابع خططك، لكن توقّف وأعد الفحص إذا بدا شيء غير طبيعي", c_recheck: "أعد الفحص قبل أن تخرج — قد يتغير الطقس خلال ساعات", c_go_with_care: "يمكنك الذهاب، لكن جهّز ما يقترحه كل خطر أدناه",
    c_prepare_kit: "أبقِ الماء وأدويتك ومصباحًا يدويًا وشاحنًا متنقلًا قريبًا منك", c_delay_travel: "أجّل الرحلة أو الأنشطة الخارجية — يمكنك القيام بها لاحقًا", c_tell_someone: "أخبر شخصًا تثق به بمكانك ومتى ستعود",
    c_follow_officials: "اتبع تعليمات السلطات المحلية أولًا", c_move_safe: "إذا كنت في مكان خطر، فانتقل إلى مكان أكثر أمانًا عندما يصبح التنقّل آمنًا", hl_disaster: "خط الكوارث في تايلاند", hl_medical: "طوارئ طبية",
    hl_police: "الشرطة", hl_intl: "الطوارئ الدولية (من الجوال)", t_no_alerts: "لا توجد مخاطر في الوجهة", t_go_prepared: "يمكنك الذهاب، لكن هناك ما ينبغي معرفته عن الوجهة", t_both_risky: "هنا وفي الوجهة مخاطر تستدعي الحذر",
    t_delay_if_you_can: "الوجهة أخطر من هنا — أجّل إن استطعت", t_dont_go_now: "خطر جسيم في الوجهة — لا تذهب الآن", t_dest_unknown: "بيانات الوجهة غير مكتملة، لذا لا نستطيع القول إن الذهاب مناسب",
    t_check_failed: "تعذّر فحص الرحلة الآن", t_km: "نحو {km} كم في خط مستقيم", t_new: "في الوجهة وليس هنا: ", trip_first: "افحص مكانك الحالي أولًا، ثم أضف الوجهة", notify_title: "المخاطر القريبة منك: ارتفع المستوى",
    notify_body: "المستوى الآن {lv} — افتح لترى خياراتك"
  };

  var lang = 'th';
  try { var saved = localStorage.getItem('kd_lang'); if (LANGS.indexOf(saved) >= 0) lang = saved; } catch (_) {}
  if (lang === 'th' && !/^th\b/i.test(navigator.language || 'th')) {
    var nav = (navigator.language || '').slice(0, 2).toLowerCase();
    try { if (!localStorage.getItem('kd_lang') && LANGS.indexOf(nav) >= 0) lang = nav; } catch (_) {}
  }

  function t(key, vars) {
    var s = (T[lang] && T[lang][key] != null) ? T[lang][key] : (T.en[key] != null ? T.en[key] : key);
    if (vars) Object.keys(vars).forEach(function (k) { s = s.split('{' + k + '}').join(String(vars[k])); });
    return s;
  }
  var $ = function (id) { return document.getElementById(id); };

  function applyLang() {
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
    [].forEach.call(document.querySelectorAll('[data-t]'), function (el) { el.textContent = t(el.getAttribute('data-t')); });
    [].forEach.call(document.querySelectorAll('[data-tp]'), function (el) { el.setAttribute('placeholder', t(el.getAttribute('data-tp'))); });
    $('lang').value = lang;
    if (last) render(last);
    if (lastTrip) renderTrip(lastTrip);
  }

  // ── ตำแหน่ง ─────────────────────────────────────────────────────────────
  function round1(x) { return Math.round(x * 10) / 10; }        // ช่อง 0.1° — ปัดก่อนส่งออกจากเครื่อง
  var here = null, last = null, lastLevel = -1, timer = null, lastTrip = null;

  function status(msg, err) { var s = $('status'); s.textContent = msg || ''; s.className = err ? 'err' : ''; }

  function post(url, body) {
    return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) {
        if (r.status === 429) throw new Error('busy');
        return r.json().then(function (j) { if (!r.ok || !j.ok) throw new Error('failed'); return j; });
      });
  }

  function check(pos, quiet) {
    here = { lat: round1(pos.lat), lon: round1(pos.lon), name: pos.name || '' };
    if (!quiet) status(t('checking'));
    return post('/api/nearby', { lat: here.lat, lon: here.lon, lang: lang }).then(function (r) {
      status('');
      r._name = here.name;
      if (quiet && r.level > lastLevel && lastLevel >= 0) alertUp(r.level);
      lastLevel = r.level;
      last = r; render(r);
    }).catch(function (e) { status(t(e.message === 'busy' ? 'busy' : 'failed'), true); });
  }

  function alertUp(level) {
    var lv = t('lv_' + ['none', 'watch', 'warn', 'danger'][level]);
    try {
      if (window.Notification && Notification.permission === 'granted') new Notification(t('notify_title'), { body: t('notify_body', { lv: lv }), icon: '/static/icons/favicon-48.png', dir: 'auto' });
    } catch (_) {}
    status(t('notify_title') + ' — ' + lv, true);
  }

  $('use-gps').addEventListener('click', function () {
    if (!navigator.geolocation) { status(t('no_gps'), true); return; }
    status(t('locating'));
    navigator.geolocation.getCurrentPosition(function (p) {
      check({ lat: p.coords.latitude, lon: p.coords.longitude });
    }, function (err) {
      status(t(err && err.code === 1 ? 'gps_denied' : 'no_gps'), true);
    }, { enableHighAccuracy: false, timeout: 15000, maximumAge: 600000 });      // ไม่ต้องละเอียด — ใช้แค่ช่อง 11 กม.
  });

  // ── ค้นชื่อเมือง ─────────────────────────────────────────────────────────
  function searchPlaces(q, listId, pick) {
    var ul = $(listId);
    ul.textContent = ''; ul.hidden = true;
    if (q.trim().length < 2) return;
    status(t('searching'));
    fetch('/api/nearby/places?q=' + encodeURIComponent(q.trim()) + '&lang=' + lang)
      .then(function (r) { if (r.status === 429) throw new Error('busy'); return r.json(); })
      .then(function (j) {
        status('');
        if (!j.ok) { status(t('failed'), true); return; }
        if (!j.places.length) { status(t('no_place'), true); return; }
        j.places.forEach(function (p) {
          var li = document.createElement('li'), b = document.createElement('button'), sm = document.createElement('small');
          b.type = 'button'; b.textContent = p.name; sm.textContent = p.area; b.appendChild(sm);
          b.addEventListener('click', function () { ul.hidden = true; pick(p); });
          li.appendChild(b); ul.appendChild(li);
        });
        ul.hidden = false;
      }).catch(function (e) { status(t(e.message === 'busy' ? 'busy' : 'failed'), true); });
  }
  $('search').addEventListener('submit', function (e) {
    e.preventDefault();
    searchPlaces($('q').value, 'places', function (p) { check({ lat: p.lat, lon: p.lon, name: p.name }); });
  });

  // ── แสดงผล ───────────────────────────────────────────────────────────────
  function el(tag, cls, text) { var x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; }
  var LV = ['none', 'watch', 'warn', 'danger'];

  function meta(h) {
    var v = h.value, s = '';
    switch (h.hazard) {
      case 'heat': s = t('m_feels', { v: v }); break;
      case 'haze': s = t('m_pm', { v: v }); break;
      case 'rain': s = (v != null ? t('m_rain', { v: v }) : '') + (h.flash ? t('m_flash') : ''); break;
      case 'wind': s = t('m_gust', { v: v }); break;
      case 'thunder': s = t('m_thunder'); break;
      case 'quake': s = t('m_quake', { v: v, km: h.km, h: h.hours }) + (h.place ? ' · ' + h.place : ''); break;
      case 'tsunami': s = t('m_tsunami', { km: h.km }); break;
      default:
        s = t('m_far', { km: h.km }) + (h.place ? ' · ' + h.place : '');
        if (h.alert) s += ' · ' + t('m_alert') + t('al_' + h.alert);
    }
    return s;
  }

  function stateKey(r) { return r.level > 0 ? LV[r.level] : r.state; }

  function render(r) {
    $('result').hidden = false;
    var sum = $('summary'), key = stateKey(r);
    sum.className = 'summary card lv-' + (r.level > 0 ? LV[r.level] : (r.state === 'clear' ? 'none' : 'unknown'));
    sum.textContent = '';
    sum.appendChild(el('span', 'badge', t('lv_' + (r.level > 0 ? LV[r.level] : (r.state === 'clear' ? 'none' : 'unknown')))));
    sum.appendChild(el('p', null, t('st_' + key)));
    var where = t('area') + ' ' + (r._name ? r._name + ' · ' : '') + r.cell.lat.toFixed(1) + ', ' + r.cell.lon.toFixed(1) +
      ' · ' + t('checked') + ' ' + new Date(r.checked).toLocaleTimeString(lang, { hour: '2-digit', minute: '2-digit' });
    sum.appendChild(el('p', 'dim small', where));
    if (r.missing && r.missing.length) {
      sum.appendChild(el('p', 'dim small', t('missing') + r.missing.map(function (m) { return t('src_' + m + '_s'); }).join(', ')));
    }
    var box = $('hazards'); box.textContent = '';
    (r.hazards || []).forEach(function (h) {
      var c = el('div', 'card haz lv-' + LV[h.level]);
      c.appendChild(el('h3', null, t('hz_' + h.hazard) + ' · ' + t('lv_' + LV[h.level])));
      c.appendChild(el('p', 'meta', meta(h)));
      if (h.guide && h.guide.length) {
        var ul = el('ul');
        h.guide.forEach(function (g) { ul.appendChild(el('li', null, g)); });
        c.appendChild(ul);
        if (r.guide_lang === 'en' && lang !== 'en' && t('guide_en')) c.appendChild(el('p', 'dim small', t('guide_en')));
      }
      box.appendChild(c);
    });
    var cl = $('choices'); cl.textContent = '';
    (r.choices || []).forEach(function (k) { cl.appendChild(el('li', null, t('c_' + k))); });
    var hl = $('hotlines'); hl.textContent = '';
    (r.hotlines || []).forEach(function (x) {
      var a = el('a', null, x.n + ' · ' + t('hl_' + x.k)); a.href = 'tel:' + x.n; hl.appendChild(a);
    });
  }

  // ── เดินทาง ──────────────────────────────────────────────────────────────
  $('trip').addEventListener('submit', function (e) {
    e.preventDefault();
    if (!here) { status(t('trip_first'), true); return; }
    searchPlaces($('tq').value, 'tplaces', function (p) {
      var out = $('trip-out'); out.textContent = ''; status(t('checking'));
      post('/api/nearby/trip', { from: { lat: here.lat, lon: here.lon }, to: { lat: round1(p.lat), lon: round1(p.lon) }, lang: lang })
        .then(function (j) {
          status('');
          lastTrip = { name: p.name, trip: j.trip }; renderTrip(lastTrip);
        }).catch(function (e2) { status(t(e2.message === 'busy' ? 'busy' : 'failed'), true); });
    });
  });

  function renderTrip(x) {
    var out = $('trip-out'), tr = x.trip, v = el('div', 'verdict');
    out.textContent = '';
    v.appendChild(el('strong', null, x.name + ': ' + t('t_' + tr.advice)));
    if (tr.ok) {
      v.appendChild(el('p', 'dim small', t('t_km', { km: tr.km })));
      if (tr.new_hazards.length) v.appendChild(el('p', null, t('t_new') + tr.new_hazards.map(function (k) { return t('hz_' + k); }).join(', ')));
      var ul = el('ul'); tr.choices.forEach(function (k) { ul.appendChild(el('li', null, t('c_' + k))); }); v.appendChild(ul);
    }
    out.appendChild(v);
  }

  // ── เช็กซ้ำ ──────────────────────────────────────────────────────────────
  $('watch').addEventListener('change', function () {
    clearInterval(timer); timer = null;
    if (!this.checked) return;
    try { if (window.Notification && Notification.permission === 'default') Notification.requestPermission(); } catch (_) {}
    timer = setInterval(function () { if (here && !document.hidden) check(here, true); }, 15 * 60 * 1000);
  });

  // ── ให้ระบบทักเมื่อมีภัยใกล้ตัว (Web Push · core/push_alerts.py) ──────────────────────────
  // ส่งออกจากเครื่องแค่ช่อง 0.1° (here ถูกปัดแล้ว) + ที่อยู่ส่งของเบราว์เซอร์ · ปิด = ลบที่เซิร์ฟเวอร์ทันที
  var pushOn = false;
  function pushMsg(key) { $('push-status').textContent = key ? t(key) : ''; }
  function pushUI(on) {
    pushOn = on;
    $('push-off').hidden = !on;
    $('push-on').textContent = t(on ? 'push_update' : 'push_on');
  }
  function pushSupported() {
    return window.isSecureContext && 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;
  }
  function isIOS() { return /iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1); }
  function swReady() {
    return navigator.serviceWorker.register('/service-worker.js', { scope: '/' }).then(function () { return navigator.serviceWorker.ready; });
  }
  function keyBytes(b64) {
    var s = (b64 + '===='.slice(0, (4 - b64.length % 4) % 4)).replace(/-/g, '+').replace(/_/g, '/');
    var raw = atob(s), out = new Uint8Array(raw.length);
    for (var i = 0; i < raw.length; i++) out[i] = raw.charCodeAt(i);
    return out;
  }
  function pushInit() {
    pushUI(false);
    if (!pushSupported()) {
      $('push-on').disabled = true;
      pushMsg(isIOS() ? 'push_ios' : 'push_unsupported');
      return;
    }
    swReady().then(function (reg) { return reg.pushManager.getSubscription(); })
      .then(function (s) { pushUI(!!s); }).catch(function () {});
  }
  $('push-on').addEventListener('click', function () {
    if (!here || !pushSupported()) return;
    var btn = this; btn.disabled = true; pushMsg('');
    var perm = Notification.requestPermission();            // ต้องเรียกทันทีตอนกด (iPhone ไม่ให้ขอสิทธิ์นอกการกด)
    Promise.resolve(perm).then(function (p) {
      if (p !== 'granted') throw new Error('denied');
      return Promise.all([fetch('/api/push/key').then(function (r) { return r.json(); }), swReady()]);
    }).then(function (x) {
      var key = x[0], reg = x[1];
      if (!key.enabled || !key.key) throw new Error('off');
      return reg.pushManager.getSubscription().then(function (s) {
        return s || reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: keyBytes(key.key) });
      });
    }).then(function (sub) {
      return post('/api/push/subscribe', { sub: sub.toJSON(), lat: here.lat, lon: here.lon, lang: lang });
    }).then(function (j) {
      pushUI(true); pushMsg(j.test_sent ? 'push_done' : 'push_done_quiet');
    }).catch(function (e) {
      pushMsg(e.message === 'denied' ? 'push_denied' : e.message === 'off' ? 'push_unavailable' : e.message === 'busy' ? 'busy' : 'failed');
    }).then(function () { btn.disabled = false; });
  });
  $('push-off').addEventListener('click', function () {
    var btn = this; btn.disabled = true;
    swReady().then(function (reg) { return reg.pushManager.getSubscription(); }).then(function (s) {
      if (!s) return null;
      return post('/api/push/unsubscribe', { endpoint: s.endpoint }).catch(function () {}).then(function () { return s.unsubscribe(); });
    }).then(function () { pushUI(false); pushMsg('push_offed'); })
      .catch(function () { pushMsg('failed'); })
      .then(function () { btn.disabled = false; });
  });

  $('lang').addEventListener('change', function () {
    lang = this.value;
    try { localStorage.setItem('kd_lang', lang); } catch (_) {}
    applyLang();
    pushUI(pushOn);
    if (here) check(here, true);
  });

  applyLang();
  pushInit();
})();
