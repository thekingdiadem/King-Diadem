/* หน้า /nearby — ภัยใกล้ตัว (core/geo_risk.py)
 * ตำแหน่ง: ขอจากเบราว์เซอร์เมื่อผู้ใช้กดปุ่มเท่านั้น · ปัดเป็น 0.1° ที่นี่ก่อนส่ง (เซิร์ฟเวอร์ปัดซ้ำอีกชั้น) · ไม่เก็บใน localStorage
 * ภาษา: ใช้ค่าเดียวกับหน้าแรก (localStorage 'kd_lang') · คำแปลอยู่ในไฟล์นี้ทั้งหมด 7 ภาษา
 * CSP: ไม่มี onclick ใน HTML — ผูกด้วย addEventListener ทั้งหมด */
(function () {
  'use strict';
  var LANGS = ['th', 'en', 'ja', 'zh', 'ko', 'es', 'vi'];

  var T = {
    th: {
      back: '← KING DIADEM', title: 'ภัยใกล้ตัว', lead: 'เช็กความร้อน ฝุ่น ฝนหนัก ลมแรง แผ่นดินไหว พายุ และน้ำท่วม ตรงจุดที่คุณอยู่หรือกำลังจะไป',
      use_gps: 'ใช้ตำแหน่งตอนนี้', or: 'หรือ', search_ph: 'พิมพ์ชื่อเมือง เช่น เชียงใหม่', search: 'ค้นหา',
      privacy: 'ตำแหน่งถูกปัดเป็นช่องราว 11 กม. ก่อนส่ง ไม่บันทึก ไม่ต้องล็อกอิน',
      choices_h: 'ทางที่ยังทำได้', hotlines_h: 'เบอร์ฉุกเฉิน', trip_h: 'กำลังจะเดินทาง?',
      trip_lead: 'พิมพ์ปลายทาง แล้วดูว่าที่นั่นมีภัยที่ที่นี่ไม่มีไหม', trip_ph: 'ปลายทาง เช่น ภูเก็ต',
      watch: 'เช็กซ้ำให้ทุก 15 นาทีระหว่างเปิดหน้านี้ไว้',
      watch_note: 'ถ้าระดับภัยสูงขึ้น หน้าจะแจ้งเตือน (ต้องเปิดหน้านี้ไว้ ระบบไม่ส่งแจ้งเตือนตอนปิดหน้า)',
      push_h: 'ให้ระบบทักเมื่อมีภัยใกล้คุณ', push_lead: 'มีแผ่นดินไหวที่รู้สึกได้ หรือพายุ น้ำท่วม ไฟป่า ระดับส้มหรือแดงใกล้ช่องตำแหน่งนี้ ระบบจะส่งแจ้งเตือนเข้าเครื่อง แม้ปิดหน้านี้แล้ว · ถ้าพยากรณ์ว่าฝุ่น PM2.5 ถึงระดับแดง หรือร้อนจัดจนอันตราย จะเตือนตอนกลางวัน วันละครั้ง', push_on: 'เปิดแจ้งเตือน', push_update: 'ใช้ตำแหน่งนี้แทน', push_off: 'ปิดแจ้งเตือน', push_note: 'แผ่นดินไหวแจ้งหลังเกิดแล้ว ไม่ใช่เตือนล่วงหน้า และอาจช้าหลายนาที · เก็บแค่ช่องตำแหน่งราว 11 กม. ไม่ผูกบัญชี กดปิดแล้วลบทันที', push_ios: 'บน iPhone: กดแชร์ แล้ว "เพิ่มไปยังหน้าจอโฮม" เปิดจากไอคอนนั้น แล้วกลับมาหน้านี้ (ต้อง iOS 16.4 ขึ้นไป)', push_unsupported: 'เบราว์เซอร์นี้ยังรับแจ้งเตือนจากเว็บไม่ได้', push_denied: 'เครื่องยังไม่อนุญาตให้แจ้งเตือน เปิดได้ในการตั้งค่าของเบราว์เซอร์', push_done: 'เปิดแล้ว ส่งข้อความทดสอบเข้าเครื่องแล้ว', push_done_quiet: 'เปิดแล้ว แต่ข้อความทดสอบยังไม่ถึงเครื่อง ลองกดใหม่อีกครั้ง', push_offed: 'ปิดแล้ว ลบช่องตำแหน่งออกจากระบบแล้ว', push_unavailable: 'ตอนนี้ระบบแจ้งเตือนปิดอยู่',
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
      push_h: 'Get a message when danger is near', push_lead: 'If a felt earthquake, or an orange or red storm, flood or wildfire alert happens near this area, you get a notification, even with this page closed · If the forecast shows red-level PM2.5 or dangerous heat, you get one daytime alert per day', push_on: 'Turn on alerts', push_update: 'Use this location instead', push_off: 'Turn off alerts', push_note: 'Earthquake alerts come after it happens, not as an early warning, and may be several minutes late · Only an ~11 km area is kept, with no account; turning off deletes it', push_ios: 'On iPhone: tap Share, then "Add to Home Screen", open from that icon and come back here (iOS 16.4 or later)', push_unsupported: 'This browser cannot receive web notifications yet', push_denied: 'Notifications are blocked; you can allow them in your browser settings', push_done: 'Alerts on. A test message was sent to this device', push_done_quiet: 'Alerts on, but the test message did not reach this device. Please try again', push_offed: 'Alerts off. Your area was deleted', push_unavailable: 'Alerts are switched off right now',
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
    push_h: '近くで危険があれば通知', push_lead: 'この地域の近くで体に感じる地震や、オレンジ・赤の台風・洪水・山火事警報があれば、ページを閉じていても通知します · PM2.5が赤レベル、または危険な暑さの予報なら、日中に1日1回お知らせします', push_on: '通知をオン', push_update: 'この場所に変更', push_off: '通知をオフ', push_note: '地震は発生後のお知らせで、事前の警報ではありません。数分遅れることがあります · 保存するのは約11kmの区画だけ、アカウント不要、オフにすると削除', push_ios: 'iPhoneでは：共有→「ホーム画面に追加」、そのアイコンから開いてこのページへ（iOS 16.4以降）', push_unsupported: 'このブラウザはまだWeb通知に対応していません', push_denied: '通知がブロックされています。ブラウザの設定で許可できます', push_done: 'オンにしました。テスト通知を送りました', push_done_quiet: 'オンにしましたが、テスト通知が届きませんでした。もう一度お試しください', push_offed: 'オフにしました。区画を削除しました', push_unavailable: '現在、通知機能は停止中です',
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
    push_h: '附近有危险时提醒我', push_lead: '此区域附近发生有感地震，或橙色、红色风暴、洪水、山火预警时，即使关闭此页面也会通知你 · 若预报PM2.5达到红色级别或出现危险高温，白天每天提醒一次', push_on: '开启提醒', push_update: '改用此位置', push_off: '关闭提醒', push_note: '地震在发生后才通知，不是提前预警，可能延迟数分钟 · 只保存约11公里的区域，无需账号，关闭即删除', push_ios: 'iPhone：点分享→“添加到主屏幕”，从该图标打开后回到此页（需 iOS 16.4 及以上）', push_unsupported: '此浏览器暂不支持网页通知', push_denied: '通知已被阻止，可在浏览器设置中允许', push_done: '已开启，已向此设备发送测试通知', push_done_quiet: '已开启，但测试通知未送达此设备，请再试一次', push_offed: '已关闭，区域已删除', push_unavailable: '提醒功能目前已关闭',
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
    push_h: '근처에 위험이 있으면 알림 받기', push_lead: '이 지역 근처에 느낄 수 있는 지진이나 주황·빨강 단계의 폭풍, 홍수, 산불 경보가 있으면 페이지를 닫아도 알림을 보냅니다 · 초미세먼지가 빨강 단계이거나 위험한 더위가 예보되면 낮에 하루 한 번 알려 드립니다', push_on: '알림 켜기', push_update: '이 위치로 변경', push_off: '알림 끄기', push_note: '지진은 발생 후 알림이며 사전 경보가 아니고 몇 분 늦을 수 있습니다 · 약 11km 구역만 저장, 계정 불필요, 끄면 삭제', push_ios: 'iPhone: 공유 → "홈 화면에 추가", 그 아이콘으로 연 뒤 이 페이지로 오세요 (iOS 16.4 이상)', push_unsupported: '이 브라우저는 아직 웹 알림을 받을 수 없습니다', push_denied: '알림이 차단되어 있습니다. 브라우저 설정에서 허용할 수 있습니다', push_done: '켜졌습니다. 테스트 알림을 보냈습니다', push_done_quiet: '켜졌지만 테스트 알림이 도착하지 않았습니다. 다시 시도해 주세요', push_offed: '꺼졌습니다. 구역을 삭제했습니다', push_unavailable: '지금은 알림 기능이 꺼져 있습니다',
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
    push_h: 'Recibe un aviso si hay peligro cerca', push_lead: 'Si hay un sismo perceptible o una alerta naranja o roja de tormenta, inundación o incendio cerca de esta zona, te llega un aviso aunque cierres la página · Si el pronóstico indica PM2.5 en nivel rojo o calor peligroso, recibes un aviso de día, una vez al día', push_on: 'Activar avisos', push_update: 'Usar esta ubicación', push_off: 'Desactivar avisos', push_note: 'Los sismos se avisan después de ocurrir, no es alerta temprana y puede tardar varios minutos · Solo se guarda una zona de ~11 km, sin cuenta; al desactivar se borra', push_ios: 'En iPhone: toca Compartir, luego "Añadir a pantalla de inicio", ábrelo desde ese icono y vuelve aquí (iOS 16.4 o posterior)', push_unsupported: 'Este navegador aún no recibe notificaciones web', push_denied: 'Las notificaciones están bloqueadas; puedes permitirlas en los ajustes del navegador', push_done: 'Avisos activados. Enviamos un mensaje de prueba', push_done_quiet: 'Avisos activados, pero el mensaje de prueba no llegó. Inténtalo de nuevo', push_offed: 'Avisos desactivados. Tu zona se borró', push_unavailable: 'Los avisos están desactivados por ahora',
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
    push_h: 'Nhắn tôi khi có nguy hiểm gần đây', push_lead: 'Nếu có động đất cảm nhận được, hoặc cảnh báo cam hay đỏ về bão, lũ, cháy rừng gần khu vực này, bạn sẽ nhận thông báo kể cả khi đã đóng trang · Nếu dự báo bụi mịn PM2.5 ở mức đỏ hoặc nắng nóng nguy hiểm, bạn nhận một tin vào ban ngày, mỗi ngày một lần', push_on: 'Bật thông báo', push_update: 'Dùng vị trí này', push_off: 'Tắt thông báo', push_note: 'Động đất được báo sau khi xảy ra, không phải cảnh báo sớm, có thể chậm vài phút · Chỉ lưu ô khu vực ~11 km, không cần tài khoản; tắt là xóa', push_ios: 'Trên iPhone: chạm Chia sẻ, chọn "Thêm vào MH chính", mở từ biểu tượng đó rồi quay lại trang này (iOS 16.4 trở lên)', push_unsupported: 'Trình duyệt này chưa nhận được thông báo web', push_denied: 'Thông báo đang bị chặn; bạn có thể cho phép trong cài đặt trình duyệt', push_done: 'Đã bật. Đã gửi tin thử đến máy này', push_done_quiet: 'Đã bật nhưng tin thử chưa đến máy. Hãy thử lại', push_offed: 'Đã tắt. Đã xóa khu vực của bạn', push_unavailable: 'Hiện tính năng thông báo đang tắt',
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
      if (window.Notification && Notification.permission === 'granted') new Notification(t('notify_title'), { body: t('notify_body', { lv: lv }), icon: '/static/icons/favicon-48.png' });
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
