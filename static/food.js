/* หน้า /food — ราคาอาหารจากกรมการค้าภายใน (GET /api/food-prices · core/food_prices.py)
 *
 * ภาษา: ใช้ค่าเดียวกับหน้าแรก (localStorage 'kd_lang') · คำแปลอยู่ในไฟล์นี้ทั้งหมด 7 ภาษา
 * ปลายทางช้า: ยกเลิกคำขอเองหลัง 8 วินาที แล้วบอกตรงๆ — หน้าไม่ค้าง ไม่แสดงตัวเลขที่ไม่ได้มาจากแหล่งข้อมูล
 */
(function () {
  'use strict';
  var T = {
    th: { back: '← KING DIADEM', title: 'ราคาอาหารวันนี้', lead: 'ของกินพื้นฐาน ราคาขายปลีกล่าสุด เทียบกับราว 30 วันก่อน',
      reload: 'โหลดใหม่', about_h: 'ข้อมูลมาจากไหน',
      src: 'ราคาขายปลีกจากกรมการค้าภายใน กระทรวงพาณิชย์ (ข้อมูลเปิด data.moc.go.th) อัปเดตวันละครั้ง',
      rule: 'ขึ้น = แพงขึ้นตั้งแต่ 5% · ขึ้นแรง = ตั้งแต่ 15% · ลง = ถูกลงตั้งแต่ 5% เทียบกับราคาราว 30 วันก่อน',
      vary: 'ราคาแต่ละตลาดและแต่ละจังหวัดต่างกันได้ ใช้เป็นแนวโน้ม ไม่ใช่ราคาที่ร้านต้องขาย',
      honest: 'ถ้าดึงข้อมูลไม่ได้ หน้านี้จะบอกตรงๆ และไม่แสดงตัวเลขที่ไม่ได้มาจากแหล่งข้อมูล',
      loading: 'กำลังดึงราคาล่าสุด…', busy: 'เรียกถี่ไปนิด รอสักครู่แล้วลองใหม่นะคะ',
      unavailable: 'ตอนนี้ดึงราคาจากกรมการค้าภายในไม่ได้ ลองใหม่ภายหลัง',
      stale: 'ดึงข้อมูลใหม่ไม่ได้ — แสดงข้อมูลล่าสุดที่มี (ณ {d})', partial: 'ดึงได้บางรายการ ที่เหลือยังดึงไม่ได้',
      as_of: 'ข้อมูล ณ {d}', since: 'เทียบ {d}', rising: 'ขึ้นราคา {n} รายการ',
      old: 'ราคาย้อนหลัง ณ {d} (เก่ากว่า 10 วัน) — ยังไม่มีข้อมูลล่าสุด อย่าใช้ตัดสินว่าวันนี้ถูกหรือแพง',
      w_h: 'เอลนีโญตอนนี้', w_ffpi_h: 'ราคาอาหารโลก',
      s_el_nino_advisory: 'กำลังเกิดเอลนีโญ', s_el_nino_watch: 'เฝ้าระวัง อาจเกิดเอลนีโญ', s_final_el_nino_advisory: 'เอลนีโญกำลังจบ',
      s_la_nina_advisory: 'กำลังเกิดลานีญา', s_la_nina_watch: 'เฝ้าระวัง อาจเกิดลานีญา', s_final_la_nina_advisory: 'ลานีญากำลังจบ',
      s_not_active: 'ตอนนี้ไม่มีเอลนีโญหรือลานีญา', w_issued: 'NOAA ประกาศ {d}',
      w_oni: 'ผิวน้ำทะเลแปซิฟิกช่วงกลาง ต่างจากปกติ {v}°C (เฉลี่ย 3 เดือน {s} {y})',
      w_roni: 'ดัชนีหลักของ NOAA (RONI) {v}°C เฉลี่ย 3 เดือน {s} {y}',
      w_effect: 'ช่วงเอลนีโญ ฝนในไทยและอาเซียนมักน้อยลง ข้าวกับมันสำปะหลังมักได้รับผลก่อน ตามด้วยอ้อย ข้าวโพด ผลไม้ ราคาจึงมักขยับขึ้น (วิจัยกรุงศรี)',
      w_ffpi: 'ดัชนีราคาอาหารโลก {v} จุด ({m})', w_vs_prev: 'เทียบเดือนก่อน {p}%', w_vs_year: 'เทียบปีก่อน {p}%',
      w_src: 'ข้อมูลจาก NOAA CPC และ FAO · ระบบดึงเองทุกวัน', w_old: 'ข้อมูลเมื่อ {d} · รอบใหม่ยังดึงไม่ได้',
      m_spike: 'ขึ้นแรง', m_up: 'ขึ้น', m_steady: 'ทรงตัว', m_down: 'ลง', m_unknown: 'ยังเทียบไม่ได้' },
    en: { back: '← KING DIADEM', title: 'Food prices today', lead: 'Basic foods: latest retail prices compared with about 30 days ago',
      reload: 'Reload', about_h: 'Where the data comes from',
      src: 'Retail prices from Thailand\'s Department of Internal Trade, Ministry of Commerce (open data, data.moc.go.th), updated daily',
      rule: 'Rising = up 5% or more · Sharp rise = 15% or more · Falling = down 5% or more, compared with about 30 days ago',
      vary: 'Prices differ by market and province. Use this as a trend, not as the price a shop must charge.',
      honest: 'If the data cannot be fetched, this page says so and never shows numbers that did not come from the source.',
      loading: 'Getting the latest prices…', busy: 'Too many requests. Please wait a moment and try again.',
      unavailable: 'Could not get prices from the Department of Internal Trade right now. Please try later.',
      stale: 'Could not refresh — showing the latest data we have (as of {d})', partial: 'Some items could be fetched; the rest are not available yet',
      as_of: 'Data as of {d}', since: 'vs {d}', rising: '{n} items rising',
      old: "Past prices as of {d} (over 10 days old) — no recent data yet. Do not use this to judge today's prices.",
      w_h: 'El Niño now', w_ffpi_h: 'World food prices',
      s_el_nino_advisory: 'El Niño is happening', s_el_nino_watch: 'Watch: El Niño may develop', s_final_el_nino_advisory: 'El Niño is ending',
      s_la_nina_advisory: 'La Niña is happening', s_la_nina_watch: 'Watch: La Niña may develop', s_final_la_nina_advisory: 'La Niña is ending',
      s_not_active: 'No El Niño or La Niña right now', w_issued: 'NOAA update {d}',
      w_oni: 'Central Pacific sea surface is {v}°C from normal (3-month average {s} {y})',
      w_roni: 'NOAA\'s main index (RONI) {v}°C, 3-month average {s} {y}',
      w_effect: 'During El Niño, rain in Thailand and Southeast Asia usually drops. Rice and cassava are usually hit first, then sugarcane, corn and fruit, so prices tend to rise (Krungsri Research).',
      w_ffpi: 'FAO Food Price Index {v} points ({m})', w_vs_prev: 'vs last month {p}%', w_vs_year: 'vs a year ago {p}%',
      w_src: 'Sources: NOAA CPC and FAO · updated automatically every day', w_old: 'Data from {d} · the latest update could not be fetched',
      m_spike: 'Sharp rise', m_up: 'Rising', m_steady: 'Steady', m_down: 'Falling', m_unknown: 'No comparison yet' }
  };
  T.ja = { back: '← KING DIADEM', title: '今日の食品価格', lead: '基本的な食品の最新小売価格（約30日前と比較）',
    reload: '再読み込み', about_h: 'データの出典',
    src: 'タイ商務省国内取引局の小売価格（オープンデータ data.moc.go.th）、毎日更新',
    rule: '上昇＝5%以上 · 急上昇＝15%以上 · 下落＝5%以上の値下がり（約30日前と比較）',
    vary: '価格は市場や県によって異なります。傾向として使い、店の販売価格ではありません。',
    honest: '取得できない場合はそのまま表示し、出典にない数字は出しません。',
    loading: '最新価格を取得中…', busy: 'リクエストが多すぎます。少し待ってから再度お試しください',
    unavailable: '現在、国内取引局から価格を取得できません。後でもう一度お試しください',
    stale: '更新できませんでした — 手元の最新データ（{d}時点）を表示しています', partial: '一部の品目のみ取得できました',
    as_of: '{d}時点', since: '{d}比', rising: '値上がり {n} 品目',
    old: '{d}時点の過去の価格（10日以上前）— 最新データはまだありません。今日の価格判断には使わないでください',
    w_h: 'エルニーニョの現状', w_ffpi_h: '世界の食料価格',
    s_el_nino_advisory: 'エルニーニョ発生中', s_el_nino_watch: '注意：エルニーニョ発生の可能性', s_final_el_nino_advisory: 'エルニーニョは終息に向かっています',
    s_la_nina_advisory: 'ラニーニャ発生中', s_la_nina_watch: '注意：ラニーニャ発生の可能性', s_final_la_nina_advisory: 'ラニーニャは終息に向かっています',
    s_not_active: '現在エルニーニョもラニーニャも発生していません', w_issued: 'NOAA発表 {d}',
    w_oni: '太平洋中部の海面水温は平年差 {v}°C（3か月平均 {s} {y}）',
    w_roni: 'NOAAの主要指数（RONI）{v}°C（3か月平均 {s} {y}）',
    w_effect: 'エルニーニョの時期はタイと東南アジアの雨が少なくなりがちです。まず米とキャッサバ、次にサトウキビ・トウモロコシ・果物が影響を受け、価格が上がりやすくなります（クルンシィ・リサーチ）。',
    w_ffpi: 'FAO食料価格指数 {v} ポイント（{m}）', w_vs_prev: '前月比 {p}%', w_vs_year: '前年比 {p}%',
    w_src: '出典：NOAA CPC・FAO · 毎日自動で更新', w_old: '{d}時点のデータ · 最新の更新を取得できませんでした',
    m_spike: '急上昇', m_up: '上昇', m_steady: '横ばい', m_down: '下落', m_unknown: 'まだ比較できません' };
  T.zh = { back: '← KING DIADEM', title: '今日食品价格', lead: '基本食品的最新零售价，与约30天前比较',
    reload: '重新加载', about_h: '数据来源',
    src: '泰国商务部国内贸易厅零售价（开放数据 data.moc.go.th），每日更新',
    rule: '上涨＝涨5%以上 · 大幅上涨＝15%以上 · 下跌＝跌5%以上（与约30天前比较）',
    vary: '各市场和府的价格可能不同，仅作趋势参考，不是商店必须的售价。',
    honest: '如果无法获取数据，本页会直接说明，绝不显示非来源的数字。',
    loading: '正在获取最新价格…', busy: '请求太频繁，请稍后再试',
    unavailable: '暂时无法获取国内贸易厅的价格，请稍后再试',
    stale: '无法刷新 — 显示现有的最新数据（截至 {d}）', partial: '仅获取到部分品项',
    as_of: '数据截至 {d}', since: '对比 {d}', rising: '{n} 项上涨',
    old: '截至 {d} 的历史价格（超过10天）— 暂无最新数据，请勿用来判断今天的价格',
    w_h: '厄尔尼诺现状', w_ffpi_h: '全球食品价格',
    s_el_nino_advisory: '厄尔尼诺正在发生', s_el_nino_watch: '注意：可能出现厄尔尼诺', s_final_el_nino_advisory: '厄尔尼诺即将结束',
    s_la_nina_advisory: '拉尼娜正在发生', s_la_nina_watch: '注意：可能出现拉尼娜', s_final_la_nina_advisory: '拉尼娜即将结束',
    s_not_active: '目前没有厄尔尼诺或拉尼娜', w_issued: 'NOAA 发布 {d}',
    w_oni: '太平洋中部海面温度与常年相差 {v}°C（3个月平均 {s} {y}）',
    w_roni: 'NOAA 主要指数（RONI）{v}°C（3个月平均 {s} {y}）',
    w_effect: '厄尔尼诺期间，泰国和东南亚的降雨通常减少。大米和木薯通常最先受影响，其次是甘蔗、玉米和水果，价格往往上涨（大城银行研究）。',
    w_ffpi: '粮农组织食品价格指数 {v} 点（{m}）', w_vs_prev: '环比 {p}%', w_vs_year: '同比 {p}%',
    w_src: '来源：NOAA CPC 与粮农组织 · 每日自动更新', w_old: '数据截至 {d} · 暂时无法获取最新数据',
    m_spike: '大幅上涨', m_up: '上涨', m_steady: '持平', m_down: '下跌', m_unknown: '暂无可比数据' };
  T.ko = { back: '← KING DIADEM', title: '오늘의 식품 가격', lead: '기본 식품의 최신 소매가를 약 30일 전과 비교',
    reload: '새로고침', about_h: '데이터 출처',
    src: '태국 상무부 국내무역국 소매가 (공공데이터 data.moc.go.th), 매일 업데이트',
    rule: '상승 = 5% 이상 · 급등 = 15% 이상 · 하락 = 5% 이상 하락 (약 30일 전 대비)',
    vary: '시장과 지역마다 가격이 다릅니다. 추세로만 보시고 가게의 판매가가 아닙니다.',
    honest: '데이터를 가져오지 못하면 그대로 알려 드리며, 출처에 없는 숫자는 보여 주지 않습니다.',
    loading: '최신 가격을 가져오는 중…', busy: '요청이 너무 많습니다. 잠시 후 다시 시도하세요',
    unavailable: '지금은 국내무역국 가격을 가져올 수 없습니다. 나중에 다시 시도하세요',
    stale: '새로 고칠 수 없어 가장 최근 데이터({d} 기준)를 보여 드립니다', partial: '일부 품목만 가져왔습니다',
    as_of: '{d} 기준', since: '{d} 대비', rising: '{n}개 품목 상승',
    old: '{d} 기준 과거 가격 (10일 이상 지남) — 최신 데이터가 아직 없습니다. 오늘 가격 판단에 쓰지 마세요',
    w_h: '지금의 엘니뇨', w_ffpi_h: '세계 식량 가격',
    s_el_nino_advisory: '엘니뇨 진행 중', s_el_nino_watch: '주의: 엘니뇨 발생 가능', s_final_el_nino_advisory: '엘니뇨가 끝나가는 중',
    s_la_nina_advisory: '라니냐 진행 중', s_la_nina_watch: '주의: 라니냐 발생 가능', s_final_la_nina_advisory: '라니냐가 끝나가는 중',
    s_not_active: '지금은 엘니뇨도 라니냐도 없음', w_issued: 'NOAA 발표 {d}',
    w_oni: '태평양 중부 해수면 온도 평년 대비 {v}°C (3개월 평균 {s} {y})',
    w_roni: 'NOAA 주요 지수(RONI) {v}°C (3개월 평균 {s} {y})',
    w_effect: '엘니뇨 기간에는 태국과 동남아시아의 비가 대체로 줄어듭니다. 쌀과 카사바가 먼저 영향을 받고 사탕수수, 옥수수, 과일이 뒤따라 가격이 오르기 쉽습니다 (크룽스리 리서치).',
    w_ffpi: 'FAO 식량가격지수 {v}포인트 ({m})', w_vs_prev: '전월 대비 {p}%', w_vs_year: '전년 대비 {p}%',
    w_src: '출처: NOAA CPC · FAO · 매일 자동 업데이트', w_old: '{d} 기준 데이터 · 최신 업데이트를 가져오지 못했습니다',
    m_spike: '급등', m_up: '상승', m_steady: '보합', m_down: '하락', m_unknown: '아직 비교 불가' };
  T.es = { back: '← KING DIADEM', title: 'Precios de alimentos hoy', lead: 'Alimentos básicos: precio minorista reciente comparado con hace unos 30 días',
    reload: 'Recargar', about_h: 'De dónde vienen los datos',
    src: 'Precios minoristas del Departamento de Comercio Interior de Tailandia (datos abiertos data.moc.go.th), actualizados a diario',
    rule: 'Sube = 5% o más · Subida fuerte = 15% o más · Baja = 5% o menos, frente a hace unos 30 días',
    vary: 'Los precios varían según el mercado y la provincia. Úsalo como tendencia, no como precio obligatorio.',
    honest: 'Si no se pueden obtener los datos, esta página lo dice y nunca muestra cifras que no vengan de la fuente.',
    loading: 'Obteniendo los precios más recientes…', busy: 'Demasiadas solicitudes. Espera un momento e inténtalo de nuevo',
    unavailable: 'No se pudieron obtener precios del Depto. de Comercio Interior. Inténtalo más tarde.',
    stale: 'No se pudo actualizar — mostrando los últimos datos disponibles (al {d})', partial: 'Solo se obtuvieron algunos productos',
    as_of: 'Datos al {d}', since: 'vs {d}', rising: '{n} productos suben',
    old: 'Precios pasados al {d} (más de 10 días) — aún no hay datos recientes. No los uses para juzgar los precios de hoy.',
    w_h: 'El Niño ahora', w_ffpi_h: 'Precios mundiales de alimentos',
    s_el_nino_advisory: 'El Niño está activo', s_el_nino_watch: 'Vigilancia: puede formarse El Niño', s_final_el_nino_advisory: 'El Niño está terminando',
    s_la_nina_advisory: 'La Niña está activa', s_la_nina_watch: 'Vigilancia: puede formarse La Niña', s_final_la_nina_advisory: 'La Niña está terminando',
    s_not_active: 'Ahora no hay El Niño ni La Niña', w_issued: 'Aviso de NOAA {d}',
    w_oni: 'La superficie del Pacífico central está {v}°C respecto a lo normal (promedio de 3 meses {s} {y})',
    w_roni: 'Índice principal de la NOAA (RONI) {v}°C, promedio de 3 meses {s} {y}',
    w_effect: 'Con El Niño suele llover menos en Tailandia y el Sudeste Asiático. El arroz y la yuca suelen sufrir primero, luego la caña de azúcar, el maíz y la fruta, y los precios tienden a subir (Krungsri Research).',
    w_ffpi: 'Índice de precios de los alimentos de la FAO {v} puntos ({m})', w_vs_prev: 'vs mes anterior {p}%', w_vs_year: 'vs hace un año {p}%',
    w_src: 'Fuentes: NOAA CPC y FAO · se actualiza solo cada día', w_old: 'Datos del {d} · no se pudo obtener la última actualización',
    m_spike: 'Subida fuerte', m_up: 'Sube', m_steady: 'Estable', m_down: 'Baja', m_unknown: 'Aún sin comparación' };
  T.vi = { back: '← KING DIADEM', title: 'Giá thực phẩm hôm nay', lead: 'Thực phẩm cơ bản: giá bán lẻ mới nhất so với khoảng 30 ngày trước',
    reload: 'Tải lại', about_h: 'Nguồn dữ liệu',
    src: 'Giá bán lẻ từ Cục Nội thương, Bộ Thương mại Thái Lan (dữ liệu mở data.moc.go.th), cập nhật hằng ngày',
    rule: 'Tăng = từ 5% · Tăng mạnh = từ 15% · Giảm = giảm từ 5%, so với khoảng 30 ngày trước',
    vary: 'Giá mỗi chợ và mỗi tỉnh có thể khác. Dùng để xem xu hướng, không phải giá cửa hàng bắt buộc.',
    honest: 'Nếu không lấy được dữ liệu, trang này sẽ nói rõ và không hiển thị con số không đến từ nguồn.',
    loading: 'Đang lấy giá mới nhất…', busy: 'Yêu cầu quá nhiều. Vui lòng đợi một chút rồi thử lại',
    unavailable: 'Hiện không lấy được giá từ Cục Nội thương. Vui lòng thử lại sau.',
    stale: 'Không cập nhật được — đang hiển thị dữ liệu mới nhất hiện có (ngày {d})', partial: 'Chỉ lấy được một số mặt hàng',
    as_of: 'Dữ liệu ngày {d}', since: 'so với {d}', rising: '{n} mặt hàng tăng giá',
    old: 'Giá cũ ngày {d} (hơn 10 ngày) — chưa có dữ liệu mới. Đừng dùng để đánh giá giá hôm nay.',
    w_h: 'El Niño hiện nay', w_ffpi_h: 'Giá lương thực thế giới',
    s_el_nino_advisory: 'El Niño đang diễn ra', s_el_nino_watch: 'Theo dõi: có thể hình thành El Niño', s_final_el_nino_advisory: 'El Niño sắp kết thúc',
    s_la_nina_advisory: 'La Niña đang diễn ra', s_la_nina_watch: 'Theo dõi: có thể hình thành La Niña', s_final_la_nina_advisory: 'La Niña sắp kết thúc',
    s_not_active: 'Hiện không có El Niño hay La Niña', w_issued: 'NOAA công bố {d}',
    w_oni: 'Mặt biển Thái Bình Dương vùng giữa chênh {v}°C so với bình thường (trung bình 3 tháng {s} {y})',
    w_roni: 'Chỉ số chính của NOAA (RONI) {v}°C, trung bình 3 tháng {s} {y}',
    w_effect: 'Khi có El Niño, mưa ở Thái Lan và Đông Nam Á thường ít đi. Lúa gạo và sắn thường bị ảnh hưởng trước, sau đó là mía, ngô và trái cây, nên giá thường tăng (Krungsri Research).',
    w_ffpi: 'Chỉ số giá lương thực FAO {v} điểm ({m})', w_vs_prev: 'so với tháng trước {p}%', w_vs_year: 'so với năm trước {p}%',
    w_src: 'Nguồn: NOAA CPC và FAO · tự cập nhật mỗi ngày', w_old: 'Dữ liệu ngày {d} · chưa lấy được bản cập nhật mới',
    m_spike: 'Tăng mạnh', m_up: 'Tăng', m_steady: 'Ổn định', m_down: 'Giảm', m_unknown: 'Chưa so sánh được' };

  var LANGS = ['th', 'en', 'ja', 'zh', 'ko', 'es', 'vi'];
  var MOVES = ['spike', 'up', 'steady', 'down', 'unknown'];
  // หน่วยจากกรมฯ เป็นภาษาไทย — ภาษาอื่นแปลงเฉพาะแบบที่รู้จัก ที่ไม่รู้จักแสดงตามต้นฉบับ
  var UNITS = { 'บาท/กก.': 'THB/kg', 'บาท/ฟอง': 'THB/egg', 'บาท/ถุง': 'THB/bag', 'บาท/ขวด': 'THB/bottle', 'บาท/ลิตร': 'THB/L', 'บาท/ผล': 'THB/each' };
  function unit(u) { u = String(u || ''); return lang === 'th' ? u : (UNITS[u.replace(/\s+/g, '')] || u); }
  var lang = 'th';
  try { var saved = localStorage.getItem('kd_lang'); if (LANGS.indexOf(saved) >= 0) lang = saved; } catch (_) {}
  var last = null;

  function t(key, vars) {
    var s = (T[lang] && T[lang][key]) || T.en[key] || key;
    if (vars) Object.keys(vars).forEach(function (k) { s = s.split('{' + k + '}').join(String(vars[k])); });
    return s;
  }
  var $ = function (id) { return document.getElementById(id); };
  function el(tag, cls, text) { var x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; }

  function applyLang() {
    document.documentElement.lang = lang;
    [].forEach.call(document.querySelectorAll('[data-t]'), function (x) { x.textContent = t(x.getAttribute('data-t')); });
    $('lang').value = lang;
    if (last) render(last);
    if (world) renderWorld(world);
  }
  function status(msg) { $('status').textContent = msg || ''; }

  function render(r) {
    var ul = $('items'), b = $('banner');
    ul.textContent = ''; b.textContent = ''; b.hidden = true;
    var items = Array.isArray(r.items) ? r.items : [];
    if (r.state === 'unavailable' || !items.length) { status(t('unavailable')); return; }
    var rising = items.filter(function (x) { return x.move === 'up' || x.move === 'spike'; }).length;
    status(t('as_of', { d: r.as_of || '' }) + (rising ? ' · ' + t('rising', { n: rising }) : ''));
    if (r.state === 'stale' || r.state === 'partial' || r.state === 'old') {
      b.hidden = false;
      b.className = 'card' + (r.state === 'old' ? ' warn' : '');
      b.appendChild(el('p', null, t(r.state, { d: r.as_of || '' })));
    }
    items.forEach(function (x) {
      var mv = MOVES.indexOf(x.move) >= 0 ? x.move : 'unknown';
      var li = el('li', 'mv-' + mv);
      var nm = el('span', 'nm', lang === 'th' ? x.name : (x.name_en || x.name));
      if (lang !== 'th') nm.appendChild(el('span', 'orig', x.name));
      var pr = el('span', 'pr', Number(x.price).toLocaleString() + ' ' + unit(x.unit));
      var pct = typeof x.change_pct === 'number' ? ' ' + (x.change_pct > 0 ? '+' : '') + x.change_pct.toFixed(1) + '%' : '';
      pr.appendChild(el('span', 'mv', t('m_' + mv) + pct + (x.since ? ' · ' + t('since', { d: x.since }) : '')));
      li.appendChild(nm); li.appendChild(pr); ul.appendChild(li);
    });
  }

  // ── ข้อมูลโลก (GET /api/world-watch · core/world_watch.py) — ไม่มีข้อมูล = ซ่อนทั้งการ์ด ไม่แต่งตัวเลข ──
  var ENSO = ['el_nino_advisory', 'el_nino_watch', 'final_el_nino_advisory', 'la_nina_advisory', 'la_nina_watch', 'final_la_nina_advisory', 'not_active'];
  var world = null;
  function signed(v, d) { return (v > 0 ? '+' : '') + Number(v).toFixed(d); }
  function renderWorld(w) {
    var box = $('world');
    if (!box) return;
    var e = w && w.enso, f = w && w.ffpi;
    var okE = e && ENSO.indexOf(e.status) >= 0, okF = f && typeof f.food === 'number';
    box.hidden = !(okE || okF);
    if (box.hidden) return;
    $('w_enso_box').hidden = !okE;
    if (okE) {
      $('w_enso').textContent = t('s_' + e.status) + (e.issued ? ' · ' + t('w_issued', { d: e.issued }) : '');
      /* RONI = ดัชนีทางการของ NOAA ตั้งแต่ ก.พ. 2569 · ไฟล์เก่าที่ยังไม่มี RONI ใช้ ONI */
      var o = e.roni && typeof e.roni.anom === 'number' ? e.roni : e.oni, key = o === e.roni ? 'w_roni' : 'w_oni';
      $('w_oni').textContent = o && typeof o.anom === 'number' ? t(key, { v: signed(o.anom, 1), s: o.season, y: o.year }) : '';
      $('w_effect').hidden = e.status.indexOf('el_nino') < 0;
    }
    $('w_ffpi_box').hidden = !okF;
    if (okF) {
      var parts = [t('w_ffpi', { v: f.food.toFixed(1), m: f.month })];
      if (typeof f.change_pct === 'number') parts.push(t('w_vs_prev', { p: signed(f.change_pct, 1) }));
      if (typeof f.year_change_pct === 'number') parts.push(t('w_vs_year', { p: signed(f.year_change_pct, 1) }));
      $('w_ffpi').textContent = parts.join(' · ');
    }
    $('w_src').textContent = w.state === 'old' ? t('w_old', { d: w.generated_at || '' }) : t('w_src');
  }
  function loadWorld() {
    var ctl = window.AbortController ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctl) ctl.abort(); }, 8000);
    fetch('/api/world-watch', ctl ? { signal: ctl.signal } : {})
      .then(function (res) { return res.ok ? res.json() : null; })
      .then(function (w) { world = w; renderWorld(w); })
      .catch(function () { renderWorld(null); })
      .then(function () { clearTimeout(timer); });
  }

  function load() {
    status(t('loading'));
    $('reload').disabled = true;
    var ctl = window.AbortController ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctl) ctl.abort(); }, 8000);
    fetch('/api/food-prices', ctl ? { signal: ctl.signal } : {})
      .then(function (res) {
        if (res.status === 429) throw new Error('busy');
        return res.json();
      })
      .then(function (r) { last = r; render(r); })
      .catch(function (e) { status(t(e && e.message === 'busy' ? 'busy' : 'unavailable')); })
      .then(function () { clearTimeout(timer); $('reload').disabled = false; });
  }

  $('lang').addEventListener('change', function () {
    lang = $('lang').value;
    try { localStorage.setItem('kd_lang', lang); } catch (_) {}
    applyLang();
  });
  $('reload').addEventListener('click', load);
  applyLang();
  load();
  loadWorld();
})();
