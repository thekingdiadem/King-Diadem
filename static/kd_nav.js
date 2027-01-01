/* แถบบนกับเมนูกลางของ KING DIADEM — ไฟล์เดียว ใส่ได้ทุกหน้า
 *
 * พี่คิงเลือกทาง "บ้านหลังเดียว" (14 ธ.ค. 2569): เดิมแต่ละหน้าสร้างแยกกันคนละบ้าน
 * บางหน้ากลับหน้าแรกไม่ได้ (หลุมดำ /saturn · /kidney · /universe · /safe) บางหน้าไม่มีทางเข้าจากแอปเลย
 * ไฟล์นี้ให้ทุกหน้ามีปุ่มกลับบ้านกับเมนูเดียวกัน เมนูจัดกลุ่มตาม 4 แท็บของแอป (ปรึกษา · จักรวาล · เครื่องมือ · ระบบ)
 *
 * 22 ธ.ค. 2569 พี่คิงบอกว่าเมนูรก: แต่ละปุ่มเรียบง่าย แต่ 23 กล่องหน้าตาเท่ากันขึ้นมาพร้อมกัน คนเลยมองว่าซับซ้อนก่อนได้อ่าน
 * ตอนนี้เปิดเมนูแล้วเห็นแค่ ปุ่มแดงฉุกเฉิน → 5 หน้าที่คนต้องใช้ตอนมีเรื่อง (FIRST) → 3 หมวดที่แตะแล้วกางออก
 * 5 หน้าแรกถึงใน 2 แตะ (เปิดเมนู → เลือกหน้า) ตามเข็มทิศข้อ 2 ใน docs/UXUI_BLUEPRINT.md · หน้าในหมวดเพิ่มอีก 1 แตะ
 * ซ้อนแค่ชั้นเดียว และทุกหมวดมีบรรทัดบอกว่าข้างในมีอะไร (หลัก progressive disclosure ของ Nielsen Norman Group)
 *
 * วิธีใส่: <script src="/static/kd_nav.js" defer></script>
 *   data-mode="bar"   (ค่าเริ่มต้น) แถบบนติดหัวจอ อยู่ในเนื้อหน้า ดันเนื้อหาลงเอง — หน้าเอกสารที่เลื่อนอ่าน
 *   data-mode="float" ปุ่มเม็ดยาเล็กลอยมุมจอ — หน้าเต็มจอที่มีปุ่มของตัวเองอยู่แล้ว (หลุมดำ จักรวาล ท้องฟ้า ระบบสุริยะ)
 *                     data-pos = tl · tr (มุมซ้ายบน · ขวาบน)
 *   data-mode="none"  ไม่วาดแถบ ใช้แค่เมนู — หน้าแรก (แอปมีแถบของตัวเองแล้ว) เปิดด้วยปุ่มที่มี data-kdnav-open
 *
 * รายชื่อหน้าอยู่ที่ GROUPS ที่เดียว (FIRST แค่หยิบบางหน้าขึ้นมาก่อน หน้าที่ไม่ได้หยิบอยู่ในหมวดของมันเสมอ ไม่มีทางหาย) · tests/test_shared_nav.py ตรวจว่าทุกลิงก์มีหน้าจริง และทุกหน้าสาธารณะโหลดไฟล์นี้
 * ไม่เรียกเซิร์ฟเวอร์ ไม่ใช้ innerHTML ไม่มี onclick ในแท็ก (CSP) · ภาษา: ใช้ค่า kd_lang เดียวกับหน้าแรก ไทย/อังกฤษ
 */
(function () {
  'use strict';
  if (window.KDNav) return;

  var S = document.currentScript || document.querySelector('script[src^="/static/kd_nav.js"]');
  var MODE = (S && S.getAttribute('data-mode')) || 'bar';
  var POS = (S && S.getAttribute('data-pos')) || 'tl';
  // ถูกฝังเป็นมุมมองดาวในแท็บจักรวาลของหน้าแรก (บ้านหลังเดียว ขั้นที่ 3) — แอปมีแถบเมนูอยู่แล้ว ไม่วาดซ้ำ
  // นับเฉพาะกรอบจากเว็บเราเอง (เว็บอื่นฝังไม่ได้อยู่แล้ว เซิร์ฟเวอร์ห้าม) · อ่าน top ไม่ได้ = ไม่ใช่เว็บเรา
  var EMBED = false;
  try { EMBED = window.self !== window.top && window.top.location.origin === location.origin; } catch (e) { EMBED = false; }

  function pickLang() {
    try {
      var q = new URLSearchParams(location.search).get('lang');
      if (q) return q === 'th' ? 'th' : 'en';
      var s = localStorage.getItem('kd_lang');
      if (s) return s === 'th' ? 'th' : 'en';
    } catch (e) {}
    var h = (document.documentElement.getAttribute('lang') || 'th').slice(0, 2);
    return h === 'th' ? 'th' : 'en';
  }
  var L = pickLang();
  function t(th, en) { return L === 'th' ? th : en; }

  // [ลิงก์, ไทย, อังกฤษ] · เรียงตาม 4 แท็บของแอป · ช่องที่ 4 ของหมวด = บรรทัดบอกว่าข้างในมีอะไร
  var GROUPS = [
    ['ปรึกษา', 'Talk', [
      ['/', 'ปรึกษา LYLA · VEGA', 'Talk with LYLA · VEGA']
    ]],
    ['ดูดาวและจักรวาล', 'Stars and space', [
      ['/?tab=universe', 'เรื่องของฉัน · จักรวาลการตัดสินใจ', 'My decisions · your universe'],
      ['/universe', 'The Universe', 'The Universe'],
      ['/saturn', 'หลุมดำทางเลือก (Black Saturn)', 'Black Saturn'],
      ['/sky', 'ท้องฟ้าคืนนี้', 'Tonight’s sky'],
      ['/static/planets.html', 'ระบบสุริยะ', 'Solar system']
    ], ['ดาว หลุมดำ ท้องฟ้าคืนนี้', 'Stars, black hole, tonight’s sky']],
    ['เครื่องมือ', 'Tools', [
      ['/?tab=tools', 'เช็กแชทว่าโดนหลอกไหม · จำลองทางเลือก', 'Is this chat a scam? · Choice simulator'],
      ['/safe', 'ไม่ปลอดภัยตอนนี้', 'Not safe right now'],
      ['/filmed', 'สงสัยว่าโดนแอบถ่าย', 'Think someone filmed you?'],
      ['/lost', 'สัตว์เลี้ยงหาย · ทำใบประกาศ', 'Lost a pet? · Make a flyer'],
      ['/power', 'ตรวจสัญญาก่อนเซ็น · สิทธิ์แอป', 'Check a contract before you sign · app permissions'],
      ['/nearby', 'ภัยใกล้ตัว', 'Hazards near you'],
      /* ราคาอาหาร (/food) ซ่อนไว้ก่อน 18 ธ.ค. 2569 จนกว่าจะมีเครื่องในไทยส่งราคามา · ต้องตรงกับแท็บเครื่องมือใน static/index.html */
      ['/survival', 'คู่มือเอาชีวิตรอด', 'Survival guide'],
      ['/kidney', 'ดูแลไต เบาหวาน ความดัน', 'Kidney, diabetes, blood pressure'],
      ['/pregnancy', 'คู่มือคุณแม่ตั้งครรภ์', 'Pregnancy guide'],
      ['/learn', 'เรียนรู้ระบบ · ฝึกจำลองวิกฤต', 'Learn · crisis practice']
    ], ['ตรวจสัญญา เช็กแชทหลอก ดูแลไต', 'Contract check, scam chat check, kidney care']],
    ['เบื้องหลัง', 'How it works', [
      ['/?tab=system', 'ระบบจริง', 'The live system'],
      ['/care', 'ถ้าใจไม่ไหว ระบบทำอะไรบ้าง', 'If it’s too much: what the system does'],
      ['/lock', 'สำหรับธุรกิจ · ให้ AI ทำงานแทนแบบไม่ยกอำนาจให้หมด', 'For business · let AI work without giving it everything'],
      ['/circuit', 'วงจรระบบ', 'System circuit'],
      ['/proof', 'สนามสอบเปิด · ผลสอบจริง', 'Open test · real scores'],
      ['/architecture', 'สถาปัตยกรรม', 'Architecture'],
      ['/equations', 'สมการ', 'Equations'],
      ['/guide', 'คู่มือการใช้งาน', 'Human guide'],
      ['/ask', 'ถาม LYLA (หน้าเดียว)', 'Ask LYLA (single page)'],
      ['/letter', 'จดหมายจากผู้ก่อตั้ง', 'Founder’s letter'],
      ['/ideas', 'หลักคิดที่เอาไปใช้ได้', 'Ideas you can use'],
      ['/give', 'ส่งประโยคให้ LYLA เรียนรู้', 'Teach LYLA a sentence']
    ], ['ทำงานยังไง ผลสอบจริง สำหรับธุรกิจ', 'The live system, real scores, for business']]
  ];
  // เปิดจากแอป Android บน Google Play (กติกาเดียวกับ static/app.js): Google ให้แอปการแพทย์ใช้บัญชีแบบองค์กรเท่านั้น
  // แอปรุ่นแรกใช้บัญชีส่วนตัว จึงไม่มีหน้าในรายชื่อนี้ · บนเว็บยังอยู่ครบ · ไม่แตะปุ่มฉุกเฉินและคู่มือเอาชีวิตรอด
  var WEB_ONLY = ['/kidney', '/pregnancy'], IN_APP = false;
  try {
    if (/[?&]src=twa\b/.test(location.search) || /^android-app:\/\//.test(document.referrer || '')) sessionStorage.setItem('kd-in-app', '1');
    IN_APP = sessionStorage.getItem('kd-in-app') === '1';
  } catch (e) {}
  if (IN_APP) {
    if (WEB_ONLY.indexOf(location.pathname.replace(/\/+$/, '')) >= 0) { location.replace('/?tab=tools'); return; }
    for (var n = 0; n < GROUPS.length; n++) {
      GROUPS[n][2] = GROUPS[n][2].filter(function (it) { return WEB_ONLY.indexOf(it[0]) < 0; });
      if (GROUPS[n][1] === 'Tools') GROUPS[n][3] = ['ตรวจสัญญา เช็กก่อนนัดเจอ ภัยใกล้ตัว', 'Contract check, meet-up check, hazards'];
    }
    var off = document.createElement('style');                // ลิงก์ในเนื้อหน้าและท้ายเมนู · กระเป๋าเครดิตขายของ จึงซ่อนในแอปด้วย
    off.textContent = WEB_ONLY.concat('/wallet', '/static/wallet.html').map(function (p) { return 'a[href^="' + p + '"]'; }).join(',') + '{display:none!important}';
    document.head.appendChild(off);
  }
  // หน้าที่ขึ้นมาก่อน: เรื่องที่คนต้องใช้ตอนมีเรื่องจริง (docs/CREATOR.md: คนที่ชีวิตกำลังอันตรายมาก่อน) · ไม่เกิน 5 จะได้มองแวบเดียวจบ
  var FIRST = ['/', '/nearby', '/survival', '/filmed', '/lost'];
  // สัญลักษณ์ลายเส้นคม: คนจำรูปทรงได้ก่อนอ่าน (22 ธ.ค. 2569) · [สี, รูปหลัก, รอยเฉือน, หมึก]
  // แก้รูปที่ scripts/build_menu_icons.py แล้วรันไฟล์นั้น อย่าแก้ตัวเลขตรงนี้ · g1–g3 = หมวดตามลำดับใน GROUPS
  var INK = {
    "/": ["#f2c46d", "M24.5 2.5C36.5 2.5 45.5 10 45.5 20C45.5 30 36.5 37.5 24.5 37.5C22 37.5 19.5 37.2 17.3 36.6C13.5 42 8.5 45.5 2.5 46.5C6.5 42 8.2 37.3 7.7 32C4.8 28.8 3.5 24.6 3.5 20C3.5 10 12.5 2.5 24.5 2.5Z", "M34 -1C33.5 -0.7 32.2 0.1 30.9 0.9C29.7 1.7 27.9 2.8 26.6 3.8C25.3 4.9 24 6 23.1 7.2C22.3 8.3 21.9 9.6 21.5 10.9C21.2 12.1 21.1 13.4 21.1 14.6C21 15.8 21 17.1 21.2 18.3C21.4 19.5 21.8 20.8 22.2 22C22.6 23.2 23.2 24.3 23.6 25.3C23.9 26.3 24.2 27.1 24.2 28C24.2 28.8 24 29.6 23.8 30.5C23.5 31.3 23.1 32.2 22.6 33.1C22.2 33.9 21.7 34.7 21.1 35.6C20.4 36.5 19.5 37.4 18.5 38.4C17.6 39.3 16.2 40.3 15.3 41.1C14.4 41.9 13.4 42.7 13 43L13 43C13.5 42.8 14.6 42.2 15.7 41.7C16.8 41.2 18.4 40.5 19.6 39.8C20.8 39 22 38.2 22.9 37.4C23.9 36.5 24.6 35.6 25.3 34.7C25.9 33.7 26.5 32.7 26.9 31.6C27.4 30.5 27.7 29.2 27.8 28C27.9 26.8 27.6 25.5 27.3 24.2C26.9 23 26.3 21.9 26 20.8C25.6 19.7 25.3 18.7 25.2 17.7C25 16.7 25 15.7 25 14.7C25 13.7 25 12.6 25.1 11.7C25.3 10.7 25.3 9.9 25.9 8.8C26.4 7.8 27.2 6.6 28.2 5.4C29.1 4.2 30.6 2.7 31.5 1.6C32.5 0.6 33.6 -0.6 34 -1Z", "M29 2.7C38.6 4.4 45.5 11.4 45.5 20C45.5 30 36.5 37.5 24.5 37.5L21 37.3C33 30 16 17 29 2.7Z"],
    "/nearby": ["#7db8ff", "M24 1.5C35 1.5 42.5 9.5 42.5 19.5C42.5 30 33 36 24 47C15 36 5.5 30 5.5 19.5C5.5 9.5 13 1.5 24 1.5Z", "M31.5 3.5L10 22.5L18.5 23L13 39L36.5 15.5L27 15.5Z", "M29 8L14.5 20.8L21.5 21L18 32L32 17.5L24.5 17.5Z"],
    "/survival": ["#ff7a50", "M26.5 0.5C27.5 9 40 14 40 26C40 32 36.5 36.5 31 38L17 38C11.5 36 8 31 8.5 24.5C9 18.5 13.5 17 12.5 9.5C17 11.5 19 14.5 19 18C24.5 13.5 27.5 7.5 26.5 0.5Z", "M24.5 14C25 18.5 23.5 22.5 21 25.5C21 24 20 22 17 21C17.5 25.5 15 26 14.5 30C14 34.5 14.5 37 15.5 39.5L32.5 39.5C33.5 37 34.5 35 34.5 31C34.5 23 25 21 24.5 14ZM3 37C14.4 45 31.2 49.2 45 47.5C33.6 39.5 16.8 35.3 3 37ZM45 37C31.2 35.3 14.4 39.5 3 47.5C16.8 49.2 33.6 45 45 37Z", "M24.5 21C24.8 26 31 27.5 31 32.5C31 35 30 36.5 28.5 37.5L20 37.5C18.5 36 17.5 34 18 31.5C18.5 29.5 20 29 20 27C21.5 28 22 29 22 30C24 27.5 25 24.5 24.5 21ZM3 38C14.9 43.8 31.7 47.2 45 46.5C33.1 40.7 16.3 37.3 3 38ZM45 38C31.7 37.3 14.9 40.7 3 46.5C16.3 47.2 33.1 43.8 45 38Z"],
    "/filmed": ["#b9a0ff", "M2 13L13.5 12L17.5 4.5L30.5 4.5L34.5 12L46 13C44.5 22 44.5 32 46 43C32 41 16 41 2 43C3.5 32 3.5 22 2 13Z", "M24 13C16.5 13 10.5 19 10.5 26.5C10.5 34 16.5 39.5 24 39.5C31.5 39.5 37.5 34 37.5 26.5C37.5 19 31.5 13 24 13ZM5 17.5C7.2 18.5 9.8 18.1 11.5 16.5C9.3 15.5 6.7 15.9 5 17.5ZM43 17.5C41.3 15.9 38.7 15.5 36.5 16.5C38.2 18.1 40.8 18.5 43 17.5ZM18.5 8C21.8 9.5 26.2 9.5 29.5 8C26.2 6.5 21.8 6.5 18.5 8Z", "M12 26.5C17.5 18 30.5 18 36 26.5C30.5 35 17.5 35 12 26.5ZM24 20.5C21 24 21 29 24 32.5C27 29 27 24 24 20.5Z"],
    "/lost": ["#5fd0a8", "M24 23.5C31 23.5 39 33 37.5 40C36 46 30 42.5 24 42.5C18 42.5 12 46 10.5 40C9 33 17 23.5 24 23.5ZM3 13C1.2 20.9 5.2 27.5 13 29.5C14.8 21.6 10.8 15 3 13ZM14.5 1.5C10.6 9.1 13 16.9 20.5 21C24.4 13.4 22 5.6 14.5 1.5ZM33.5 1.5C26 5.6 23.6 13.4 27.5 21C35 16.9 37.4 9.1 33.5 1.5ZM45 13C37.2 15 33.2 21.6 35 29.5C42.8 27.5 46.8 20.9 45 13Z", "M13.5 38C13.7 37.7 14.2 37 14.7 36.4C15.1 35.8 15.8 34.9 16.3 34.3C16.9 33.6 17.3 33 17.9 32.4C18.5 31.8 19.2 31.2 19.9 30.5C20.6 29.9 21.6 29.1 22.3 28.5C23 27.9 23.7 27.2 24 27L24 27C23.6 27.1 22.7 27.4 21.8 27.7C21 28 19.7 28.4 18.8 28.8C17.8 29.3 16.8 29.9 16.1 30.6C15.4 31.3 14.9 32.3 14.6 33.3C14.2 34.2 14.1 35.3 13.9 36.1C13.7 36.9 13.6 37.7 13.5 38Z", "M3 13C1.7 16.8 3.5 19.6 7.4 20.2C8.7 16.4 6.9 13.6 3 13ZM14.5 1.5C12.1 5 13.1 8.3 17 9.8C19.4 6.3 18.4 3 14.5 1.5ZM33.5 1.5C29.6 3 28.6 6.3 31 9.8C34.9 8.3 35.9 5 33.5 1.5ZM45 13C41.1 13.6 39.3 16.4 40.6 20.2C44.5 19.6 46.3 16.8 45 13Z"],
    "g1": ["#c6d9f2", "M24 10.5C31.5 10.5 37.5 16.5 37.5 24C37.5 31.5 31.5 37.5 24 37.5C16.5 37.5 10.5 31.5 10.5 24C10.5 16.5 16.5 10.5 24 10.5Z", "M2.8 36.6C3.2 36.7 4.3 37 5.3 37.3C6.4 37.6 7.8 38.1 9.2 38.3C10.5 38.5 12.1 38.6 13.5 38.6C14.9 38.5 16.4 38.1 17.7 37.7C19.1 37.4 20.5 36.8 21.9 36.3C23.2 35.7 24.5 35.1 25.9 34.4C27.2 33.8 28.5 33.1 29.8 32.3C31.1 31.5 32.4 30.7 33.7 29.7C35 28.6 36.3 27.6 37.6 26.2C38.8 24.8 40.1 23 41.2 21.2C42.4 19.5 43.6 17.3 44.5 15.8C45.4 14.3 46.4 12.6 46.8 12L44.2 10C43.7 10.5 42.3 11.8 41.1 13C39.8 14.3 38 15.9 36.6 17.2C35.2 18.5 33.7 19.8 32.4 20.8C31.2 21.8 30.2 22.5 29 23.3C27.9 24.1 26.8 24.8 25.6 25.5C24.5 26.2 23.3 26.9 22.1 27.6C21 28.2 19.8 28.9 18.7 29.5C17.6 30.1 16.5 30.7 15.4 31.2C14.4 31.7 13.5 32.1 12.5 32.4C11.5 32.8 10.4 32.9 9.3 33.1C8.2 33.2 6.8 33.3 5.8 33.3C4.8 33.4 3.6 33.4 3.2 33.4ZM12 17.5C18.8 19 27.2 17.4 33 13.5C26.6 14 18.2 15.6 12 17.5Z", "M3 35C3.4 35.1 4.5 35.4 5.5 35.7C6.5 36 7.9 36.5 9.2 36.7C10.5 36.9 11.9 37.1 13.2 37C14.6 36.9 15.9 36.6 17.2 36.2C18.5 35.9 19.9 35.4 21.2 34.8C22.5 34.3 23.8 33.7 25.1 33C26.4 32.4 27.6 31.7 28.9 30.9C30.2 30.2 31.5 29.4 32.8 28.4C34 27.4 35.2 26.4 36.5 25C37.7 23.7 38.9 21.9 40 20.2C41.2 18.5 42.4 16.3 43.3 14.8C44.2 13.3 45.1 11.6 45.5 11L45.5 11C45 11.5 43.6 12.8 42.3 14C41 15.3 39.3 17 37.8 18.3C36.4 19.6 34.9 20.9 33.5 22C32.2 23 31.2 23.8 30 24.6C28.8 25.4 27.6 26.2 26.4 26.9C25.3 27.6 24.1 28.3 22.9 29C21.7 29.7 20.5 30.4 19.4 31C18.2 31.6 17.1 32.2 16 32.7C14.9 33.2 13.9 33.7 12.8 34C11.6 34.3 10.4 34.5 9.2 34.7C8.1 34.8 6.6 34.9 5.6 34.9C4.6 35 3.4 35 3 35ZM3 35C7.4 33.4 10 29.2 9.4 24.5C7 27.4 4.5 31.6 3 35ZM45.5 11C41.7 8.7 37.3 9.5 34.5 13C37.9 12.9 42.3 12.1 45.5 11Z"],
    "g2": ["#c6d9f2", "M33.7 0.5C25.5 -1.6 18.4 4.8 18.8 11.9C19.4 16.5 21.6 18.5 20.3 21.4L10.8 29.6L6.6 43.3L19.8 37.7L27 27.4C29.8 25.8 32 27.8 36.6 27.9C43.7 27.6 49.3 19.8 46.4 11.9L38.9 18.6L31 16.2L27.8 8.6Z", "M26.7 21C19.9 25 13.2 32.4 9.9 39.6C16.8 35.6 23.4 28.2 26.7 21Z", "M28.2 2.2C25.5 4.7 22.7 8.7 21.3 12.1C25.6 10.7 28.3 6.8 28.2 2.2Z"],
    "g3": ["#c6d9f2", "M6 36L1.5 9.5C6.5 18 11 22.5 15 23C19.5 18 22.5 10.5 24 1C25.5 10.5 28.5 18 33 23C37 22.5 41.5 18 46.5 9.5L42 36C35 33.5 13 33.5 6 36Z", "M9 15C9 15.4 9.1 16.6 9.2 17.7C9.2 18.8 9.3 20.3 9.4 21.5C9.5 22.8 9.6 24 9.8 25.2C10 26.4 10.3 27.5 10.5 28.7C10.8 29.8 11.1 31.1 11.4 32.1C11.6 33.1 11.9 34.1 12 34.5L12 34.5C12 34.1 12.1 33 12.2 32C12.2 31 12.4 29.7 12.4 28.5C12.4 27.3 12.4 26 12.2 24.8C12 23.6 11.6 22.4 11.2 21.2C10.9 19.9 10.3 18.6 9.9 17.5C9.6 16.5 9.2 15.4 9 15ZM39 15C38.8 15.4 38.4 16.5 38.1 17.5C37.7 18.6 37.1 19.9 36.8 21.2C36.4 22.4 36 23.6 35.8 24.8C35.6 26 35.6 27.3 35.6 28.5C35.6 29.7 35.8 31 35.8 32C35.9 33 36 34.1 36 34.5L36 34.5C36.1 34.1 36.4 33.1 36.6 32.1C36.9 31.1 37.2 29.8 37.5 28.7C37.7 27.5 38 26.4 38.2 25.2C38.4 24 38.5 22.8 38.6 21.5C38.7 20.3 38.8 18.8 38.8 17.7C38.9 16.6 39 15.4 39 15ZM24 14.5L18.5 24L24 33L29.5 24Z", "M24 18L21 24L24 29.5L27 24ZM4 43C16 44.5 32 44.5 44 43C32 37.9 16 37.9 4 43Z"],
    "/safe": ["#ff8aa0", "M27 0C18.6 9.3 16.6 23.1 22 34.5C30.4 25.2 32.4 11.4 27 0ZM23 36.5L28 41.5L22.5 47L17.5 41.5Z", "", ""]
  };
  var SWEEP = [["#1a2564", "M176 -16C173.1 -13.6 165.5 -7.8 158.4 -1.8C151.2 4.3 141.1 11.6 133.1 20.2C125.1 28.7 116.9 38.5 110.3 49.4C103.8 60.3 98.7 72.5 93.9 85.4C89 98.3 84.4 112.5 81.4 126.6C78.5 140.6 76.5 155.4 76 169.6C75.5 183.8 76.3 197.8 78.2 212C80.2 226.2 83.1 240.4 87.6 254.8C92.2 269.2 97.3 283.4 105.8 298.6C114.2 313.8 126.3 330.5 138.3 346.1C150.3 361.7 166.5 379.1 177.8 392.1C189.1 405.1 201.3 418.7 206 424L206 424C203.1 417.6 195.3 400.8 188.3 385.4C181.4 369.9 171.2 348.4 164.2 331.1C157.2 313.8 150.5 296.1 146.2 281.4C142 266.7 140.4 255.2 138.5 242.7C136.7 230.1 135.9 218.2 135.2 206.1C134.4 194.1 134.2 182.5 134 170.4C133.8 158.3 133.7 145.8 134.2 133.4C134.6 121 135.5 107.7 136.7 95.9C138 84.1 139.2 73.2 141.7 62.6C144.2 52 147.7 42.1 151.6 32.3C155.6 22.5 161.5 12 165.6 4C169.6 -4.1 174.3 -12.7 176 -16ZM134 6C131.9 9.5 126.4 18.6 121.4 27.3C116.3 36 109.1 47.4 103.8 58.1C98.5 68.8 93.3 80.2 89.6 91.3C85.9 102.3 83.6 113.1 81.5 124.6C79.3 136 77.6 148.1 76.8 160C76 171.9 75.5 183.4 76.5 196.2C77.6 209 80.2 223.2 83.1 236.8C86 250.3 90.8 266 94 277.5C97.1 289 100.7 301.3 102 306L102 306C101 301.2 98.4 288.7 96.1 277C93.8 265.3 90.2 249.4 88.1 235.8C86 222.3 84.2 208.3 83.5 195.8C82.8 183.2 83.2 172.1 83.9 160.4C84.6 148.8 85.8 136.9 87.6 125.6C89.3 114.4 91.2 103.8 94.4 92.7C97.6 81.7 102.2 70.3 106.9 59.5C111.6 48.7 118.1 36.9 122.6 28C127.1 19 132.1 9.7 134 6Z"], ["#c9a24e", "M178 -10C176.3 -7.2 172 0.1 168 7.1C164 14.1 158.3 23.1 154.1 32.2C149.9 41.3 145.8 51.2 142.8 61.7C139.9 72.2 138.2 83.4 136.6 95.4C135 107.3 133.8 120.5 133.1 133.3C132.4 146 132.3 159.1 132.5 172C132.7 185 133.2 197.9 134.3 211C135.3 224.1 136.6 237.7 138.9 250.9C141.2 264.1 143.5 276.7 148 290.3C152.4 304 158.9 318.8 165.4 332.8C172 346.9 181 362.9 187.3 374.7C193.5 386.6 200.4 399.1 203 404L203 404C200.5 399.1 193.9 386.4 187.8 374.4C181.8 362.5 173.1 346.3 166.8 332.2C160.5 318.1 154.3 303.3 150 289.7C145.8 276 143.6 263.6 141.5 250.4C139.3 237.3 138.1 223.9 137.1 210.8C136.1 197.7 135.7 184.9 135.5 172C135.3 159.1 135.4 146.1 136.1 133.4C136.7 120.7 137.8 107.6 139.3 95.7C140.9 83.9 142.5 72.8 145.2 62.3C147.9 51.8 151.7 42 155.6 32.9C159.5 23.7 164.9 14.6 168.6 7.4C172.3 0.3 176.4 -7.1 178 -10Z"]];
  var FOOT = [
    ['/support', 'ช่วยเหลือ', 'Help'],
    ['/wallet', 'เติมเครดิต', 'Credits'],
    ['/privacy', 'ความเป็นส่วนตัว', 'Privacy'],
    ['/terms', 'ข้อกำหนด', 'Terms'],
    ['/refund', 'การคืนเงิน', 'Refunds']
  ];
  // หน้าเดียวกันที่เปิดได้สองทาง
  var SAME = { '/static/king_diadem_universe.html': '/universe', '/static/black_saturn.html': '/saturn',
               '/static/wallet.html': '/wallet', '/static/sky.html': '/sky' };
  var here = SAME[location.pathname] || location.pathname.replace(/\/+$/, '') || '/';

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }

  function ink(key) {
    var d = INK[key], NS = 'http://www.w3.org/2000/svg', s = document.createElementNS(NS, 'svg');
    s.setAttribute('class', 'kdn-ink'); s.setAttribute('viewBox', '0 0 48 48');
    s.setAttribute('aria-hidden', 'true'); s.setAttribute('focusable', 'false');
    s.style.setProperty('--kdn-c', d[0]);
    ['a', 'c', 'b'].forEach(function (layer, i) {
      if (!d[i + 1]) return;
      var p = document.createElementNS(NS, 'path');
      p.setAttribute('class', 'kdn-ink-' + layer); p.setAttribute('d', d[i + 1]);
      s.appendChild(p);
    });
    return s;
  }

  // รอยดาบโค้งที่มุมขวาบน วาดเป็นภาพพื้นหลังของเมนูและหัวเมนู (หัวติดอยู่กับที่ตอนเลื่อน ลายจึงต่อกันพอดี)
  var SWEEP_BG = 'url("data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 440">' +
    SWEEP.map(function (p) { return '<path fill="' + p[0] + '" d="' + p[1] + '"/>'; }).join('') + '</svg>') + '") calc(100vw - 222px) 0/220px 440px no-repeat';   // จอแคบเลื่อนลายออกขวา (ดู @media ท้าย CSS) เส้นทองจะได้ไม่พาดตัวหนังสือ

  var CSS = [
    '.kdn,.kdn-sheet{--kdn-bg:#0f1729;--kdn-ink:#f1ede4;--kdn-ink2:#c9c4ba;--kdn-gold:#d4b45e;--kdn-gold-hi:#e8cc7a;',
    '--kdn-line:rgba(140,190,255,.20);--kdn-bad:#ff8aa0;font-family:"Noto Sans Thai Looped",system-ui,-apple-system,"Segoe UI",sans-serif;',
    'box-sizing:border-box;-webkit-tap-highlight-color:transparent}',
    // พื้นเมนู = ครามเข้มแบบผ้าย้อมคราม ลายเส้นสีงากับ 5 สีเด่นจะได้ลอยขึ้นมาชัด (แถบบนยังสีเดิม)
    '.kdn-sheet{--kdn-bg:#0c1130;--kdn-ink2:#c3cbe2;--kdn-cutline:linear-gradient(90deg,rgba(198,217,242,.38),rgba(198,217,242,0))}',
    '.kdn-sheet svg.kdn-ink{display:block;flex:none;width:38px;height:38px;margin:0;overflow:visible;stroke:none}',
    '.kdn-sheet .kdn-ink .kdn-ink-a{fill:var(--kdn-c);stroke:none}.kdn-sheet .kdn-ink .kdn-ink-b{fill:#f4efe2;stroke:none}.kdn-sheet .kdn-ink .kdn-ink-c{fill:var(--kdn-bg);stroke:none}',
    '.kdn *,.kdn-sheet *{box-sizing:border-box}',
    // กันสไตล์ของแต่ละหน้ารั่วเข้าเมนู (เช่น button{width:100%} ในหน้าโรคไต · span{display:none} · *{animation}) — 14 ธ.ค. เห็นบนจอจริง
    '.kdn,.kdn *,.kdn-sheet,.kdn-sheet *,.kdn-scrim{animation:none;transition:none;text-transform:none;text-shadow:none;box-shadow:none;float:none;min-width:0;max-width:none;filter:none}',
    '.kdn span{display:inline-block;margin:0;padding:0;width:auto;font:inherit;color:inherit;background:none;border:0}',
    '.kdn a.kdn-home,.kdn button.kdn-menu{position:static;flex:0 0 auto;width:auto;height:auto;margin:0;white-space:nowrap;text-align:left;justify-content:flex-start}',
    // หน้ารายงานตั้ง nav{position:sticky;height:56px} ไว้ เมนูเลยถูกบีบ — 14 ธ.ค. เห็นบนจอจริง
    '.kdn-sheet nav,.kdn-sheet section,.kdn-sheet ul,.kdn-sheet li{display:block;position:static;top:auto;z-index:auto;height:auto;min-height:0;max-height:none;',
    'overflow:visible;margin:0;padding:0;border:0;background:none;backdrop-filter:none;-webkit-backdrop-filter:none;list-style:none;width:auto}',
    '.kdn-sheet p,.kdn-sheet h2{background:none;border:0;padding:0;width:auto}',
    '.kdn-bar{position:sticky;top:0;z-index:900;display:flex;align-items:center;justify-content:space-between;gap:8px;width:100%;',
    'align-self:stretch;min-height:52px;margin:0;padding:6px max(12px,env(safe-area-inset-right)) 6px max(12px,env(safe-area-inset-left));',
    'background:color-mix(in srgb,var(--kdn-bg) 92%,transparent);border-bottom:1px solid var(--kdn-line)}',
    // หน้าที่ body เป็น flex แนวนอน (เช่น กระเป๋าเครดิต) แถบจะกลายเป็นคอลัมน์ข้างๆ — ตรึงไว้บนสุดแทน แล้วเว้นที่ให้เนื้อหา
    '.kdn-bar.kdn-fixed{position:fixed;left:0;right:0;top:0}',
    '.kdn-float{position:fixed;z-index:50;display:flex;gap:6px;top:calc(10px + env(safe-area-inset-top))}',
    '.kdn-float.kdn-tl{left:12px}.kdn-float.kdn-tr{right:12px}',
    '.kdn a.kdn-home,.kdn button.kdn-menu{display:inline-flex;align-items:center;gap:8px;min-height:40px;padding:0 12px;border-radius:999px;',
    'color:var(--kdn-ink);text-decoration:none;font:500 14px/1 inherit;font-family:inherit;letter-spacing:.02em;cursor:pointer;',
    'border:1px solid var(--kdn-line);background:rgba(4,5,20,.78)}',
    '.kdn-bar a.kdn-home{border-color:transparent;background:none;padding-left:2px}',
    '.kdn .kdn-k{display:inline-grid;place-items:center;width:28px;height:28px;border-radius:50%;font:600 14px/1 inherit;font-family:inherit;',
    'color:#14110a;background:linear-gradient(180deg,#f0dc9c,#d4b45e)}',
    '.kdn .kdn-word{display:inline;white-space:nowrap;color:var(--kdn-gold-hi);font-weight:500;letter-spacing:.08em;font-size:13px}',
    '.kdn-float .kdn-word,.kdn.kdn-float .kdn-word{display:none}.kdn-float a.kdn-home{padding:0 6px}',
    '.kdn button.kdn-menu .kdn-bars{font-size:16px;line-height:1}',
    '.kdn a:focus-visible,.kdn button:focus-visible,.kdn-sheet a:focus-visible,.kdn-sheet button:focus-visible{outline:2px solid var(--kdn-gold-hi);outline-offset:2px}',
    '.kdn-scrim{position:fixed;inset:0;z-index:9600;background:rgba(0,0,0,.55)}',
    '.kdn-sheet{position:fixed;z-index:9601;left:0;right:0;bottom:0;max-height:86vh;overflow:auto;overscroll-behavior:contain;',
    'margin:0 auto;max-width:560px;padding:0 16px calc(14px + env(safe-area-inset-bottom));border-radius:22px 22px 0 0;',
    'background:' + SWEEP_BG + ',var(--kdn-bg);color:var(--kdn-ink);border:1px solid var(--kdn-line);border-bottom:0;font-size:16px;line-height:1.5}',
    '.kdn-scrim[hidden],.kdn-sheet[hidden]{display:none}',
    // หัวเมนูติดอยู่บนสุดตอนเลื่อน ปุ่มปิดจึงไม่หายไปไหน
    '.kdn-sh-h{position:sticky;top:0;z-index:1;display:flex;align-items:center;justify-content:space-between;margin:0 -16px;padding:10px 8px 8px 16px;',
    'background:' + SWEEP_BG + ',var(--kdn-bg)}',
    '.kdn-sh-h b{color:var(--kdn-gold-hi);font-weight:500;letter-spacing:.1em;font-size:13px}',
    '.kdn-sheet button.kdn-x{display:flex;align-items:center;justify-content:center;flex:none;width:44px;height:44px;min-height:0;margin:0;padding:0;border-radius:50%;',
    'border:0;background:none;color:var(--kdn-ink2);font-weight:400;font-size:24px;line-height:1;font-family:inherit;cursor:pointer}',
    '.kdn-sheet a.kdn-sos{display:flex;align-items:center;gap:16px;margin:0 0 8px;padding:9px 14px 9px 0;border-radius:14px;color:var(--kdn-bad);text-decoration:none;',
    'border:1px solid rgba(255,138,160,.35);background:#2b1734;font-size:15px;font-weight:500;line-height:1.4}',
    '.kdn-sheet .kdn-sos>span{flex:1 1 auto}.kdn-sheet .kdn-sos span{display:block;margin:0;padding:0;border:0;background:none;font:inherit;color:inherit}.kdn-sheet .kdn-sos .kdn-now{font-size:18px;font-weight:600}',
    // หน้าที่ขึ้นมาก่อน: ตัวใหญ่ ไม่มีกล่อง · หมวด: ตัวเล็กกว่า มีเส้นบางคั่น — น้ำหนักต่างกัน ตาจึงรู้ว่าเริ่มตรงไหน
    '.kdn-sheet .kdn-first a{display:flex;align-items:center;gap:16px;min-height:54px;padding:8px 0;color:var(--kdn-ink);text-decoration:none;font-size:18px;font-weight:500;line-height:1.45}',
    '.kdn-sheet section.kdn-g{background:var(--kdn-cutline) left top/100% 1px no-repeat;scroll-margin-top:62px}',
    '.kdn-sheet .kdn-first+section.kdn-g{margin-top:8px}',
    '.kdn-sheet .kdn-g h2{margin:0;font:inherit;letter-spacing:normal;color:inherit;text-transform:none}',
    '.kdn-sheet button.kdn-more{display:flex;align-items:center;justify-content:flex-start;gap:16px;width:100%;height:auto;min-height:60px;margin:0;padding:9px 6px 9px 0;',
    'border:0;border-radius:0;background:none;color:var(--kdn-ink);font-weight:500;font-size:16px;line-height:1.4;font-family:inherit;letter-spacing:normal;text-align:left;white-space:normal;cursor:pointer}',
    '.kdn-sheet .kdn-more span{display:block;margin:0;padding:0;border:0;background:none;width:auto;font:inherit;color:inherit}',
    '.kdn-sheet .kdn-more .kdn-words{flex:1 1 auto}',
    '.kdn-sheet .kdn-more .kdn-hint{font-size:13.5px;font-weight:400;color:var(--kdn-ink2)}',
    '.kdn-sheet .kdn-more .kdn-chev{flex:none;width:9px;height:9px;margin:-4px 4px 0 0;border:solid var(--kdn-gold);border-width:0 1.6px 1.6px 0;transform:rotate(45deg)}',
    '.kdn-sheet .kdn-more[aria-expanded="true"] .kdn-chev{margin-top:5px;transform:rotate(225deg)}',
    '.kdn-sheet .kdn-more[aria-expanded="true"] .kdn-name{color:var(--kdn-gold-hi)}',
    '.kdn-sheet .kdn-g ul{padding:0 0 10px 54px}',
    '.kdn-sheet .kdn-g ul[hidden]{display:none}',
    '.kdn-sheet .kdn-g a{display:flex;align-items:center;min-height:44px;padding:6px 0;color:var(--kdn-ink);text-decoration:none;font-size:16px}',
    '.kdn-sheet nav a[aria-current="page"]{color:var(--kdn-gold-hi)}',
    '.kdn-sheet .kdn-foot{display:flex;flex-wrap:wrap;column-gap:12px;margin:0;padding:8px 0 0;background:var(--kdn-cutline) left top/100% 1px no-repeat;font-size:13px;color:var(--kdn-ink2)}',
    // หมวดกับปุ่มฉุกเฉิน ใช้สัญลักษณ์เล็กลง ช่องกว้างเท่าเดิม ตัวหนังสือจึงตรงแนวกันทั้งเมนู
    '.kdn-sheet .kdn-more svg.kdn-ink{height:30px}.kdn-sheet .kdn-sos svg.kdn-ink{width:37px;height:32px}',
    '.kdn-sheet .kdn-foot a{display:inline-flex;align-items:center;min-height:36px;color:var(--kdn-ink2);text-decoration:none}',
    '.kdn-sheet .kdn-foot a[aria-current="page"]{color:var(--kdn-gold-hi)}',
    '@media (hover:hover){.kdn-sheet nav a:hover,.kdn-sheet .kdn-foot a:hover,.kdn-sheet .kdn-more:hover .kdn-name{color:var(--kdn-gold-hi)}}',
    // วัดจากขอบซ้ายเท่ากันทั้งเมนูและหัวเมนู บนคอมแถบเลื่อนกินที่ด้านขวา ถ้าวัดจากขวาเส้นจะเหลื่อมกัน (เห็นบนเว็บจริง 22 ธ.ค.)
    '@media (min-width:560px){.kdn-sheet,.kdn-sh-h{background-position:338px 0,0 0!important}}',
    '@media (max-width:379px){.kdn-sheet,.kdn-sh-h{background-position:calc(100vw - 178px) 0,0 0!important}',
    '.kdn-sheet .kdn-first a{gap:12px;font-size:17px}.kdn-sheet a.kdn-sos,.kdn-sheet button.kdn-more{gap:12px}.kdn-sheet .kdn-g ul{padding-left:50px}}',
    '@media print{.kdn,.kdn-sheet,.kdn-scrim{display:none!important}}'
  ].join('');

  var scrim, sheet, opener = null, built = false, styled = false;

  function buildSheet() {
    if (built) return;
    built = true;
    if (!styled) { styled = true; var st = el('style'); st.textContent = CSS; document.head.appendChild(st); }
    scrim = el('div', 'kdn-scrim'); scrim.hidden = true;
    sheet = el('div', 'kdn-sheet'); sheet.id = 'kdn-sheet'; sheet.hidden = true;
    sheet.setAttribute('role', 'dialog'); sheet.setAttribute('aria-modal', 'true');
    sheet.setAttribute('aria-label', t('เมนู KING DIADEM', 'KING DIADEM menu'));
    sheet.setAttribute('data-i18n-skip', '');
    var head = el('div', 'kdn-sh-h');
    head.appendChild(el('b', '', 'KING DIADEM'));
    var x = el('button', 'kdn-x', '×'); x.type = 'button'; x.setAttribute('aria-label', t('ปิดเมนู', 'Close menu'));
    x.addEventListener('click', close);
    head.appendChild(x);
    sheet.appendChild(head);
    if (here !== '/safe') {
      // บรรทัดแรกบอกว่าปุ่มนี้คืออะไร บรรทัดสองบอกว่าทำอะไรได้ — คนตกใจอ่านแค่บรรทัดแรกก็พอ
      var sos = el('a', 'kdn-sos'), say = el('span');
      say.appendChild(el('span', 'kdn-now', t('ไม่ปลอดภัยตอนนี้', 'Not safe right now')));
      say.appendChild(el('span', '', t('โทร 191 · 1669 · หาที่ปลอดภัย', 'Call 191 · 1669 · find a safe place')));
      sos.appendChild(ink('/safe')); sos.appendChild(say);
      sos.href = L === 'th' ? '/safe' : '/safe?lang=en';
      sheet.appendChild(sos);
    }
    var nav = el('nav'); nav.setAttribute('aria-label', t('ทุกหน้า', 'All pages'));
    function link(it) {
      var li = el('li'), a = el('a', '', t(it[1], it[2]));
      a.href = it[0];
      if (it[0] === here) a.setAttribute('aria-current', 'page');
      li.appendChild(a);
      return li;
    }
    var first = el('ul', 'kdn-first'), more = [];
    first.setAttribute('aria-label', t('เริ่มตรงนี้', 'Start here'));
    FIRST.forEach(function (href) {
      GROUPS.forEach(function (g) {
        g[2].forEach(function (it) {
          if (it[0] !== href) return;
          var li = link(it), a = li.firstChild;
          a.insertBefore(ink(href), a.firstChild);
          first.appendChild(li);
        });
      });
    });
    nav.appendChild(first);
    GROUPS.forEach(function (g, i) {
      // /safe อยู่ในปุ่มแดงด้านบนแล้ว · หน้าที่เหลือทั้งหมดอยู่ในหมวดของมัน
      var rest = g[2].filter(function (it) { return it[0] !== '/safe' && FIRST.indexOf(it[0]) < 0; });
      if (!rest.length) return;
      var sec = el('section', 'kdn-g'), h = el('h2'), b = el('button', 'kdn-more'), words = el('span', 'kdn-words'), ul = el('ul');
      b.type = 'button';
      ul.id = 'kdn-g' + i;
      b.setAttribute('aria-controls', ul.id);
      words.appendChild(el('span', 'kdn-name', t(g[0], g[1])));
      if (g[3]) words.appendChild(el('span', 'kdn-hint', t(g[3][0], g[3][1])));
      var chev = el('span', 'kdn-chev'); chev.setAttribute('aria-hidden', 'true');
      b.appendChild(ink('g' + i)); b.appendChild(words); b.appendChild(chev);
      rest.forEach(function (it) { ul.appendChild(link(it)); });
      function show(on) { ul.hidden = !on; b.setAttribute('aria-expanded', on ? 'true' : 'false'); }
      more.push(show);
      show(rest.some(function (it) { return it[0] === here; }));   // อยู่หน้าไหน หมวดของหน้านั้นกางรอไว้
      b.addEventListener('click', function () {
        var on = ul.hidden;
        more.forEach(function (f) { f(false); });                 // กางทีละหมวด เมนูจะได้ไม่กลับไปรก
        show(on);
        if (on && sec.scrollIntoView) sec.scrollIntoView({ block: 'nearest' });
      });
      h.appendChild(b); sec.appendChild(h); sec.appendChild(ul); nav.appendChild(sec);
    });
    sheet.appendChild(nav);
    var foot = el('p', 'kdn-foot');
    FOOT.forEach(function (it) {
      var a = el('a', '', t(it[1], it[2])); a.href = it[0];
      if (it[0] === here) a.setAttribute('aria-current', 'page');
      foot.appendChild(a);
    });
    sheet.appendChild(foot);
    scrim.addEventListener('click', close);
    sheet.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { e.stopPropagation(); close(); return; }
      if (e.key !== 'Tab') return;                            // วนโฟกัสอยู่ในเมนูขณะเปิด
      var f = sheet.querySelectorAll('a[href],button'), a = f[0], z = f[f.length - 1];
      if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); }
      else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
    });
    document.body.appendChild(scrim);
    document.body.appendChild(sheet);
  }

  function open(from) {
    buildSheet();
    opener = from || document.activeElement;
    scrim.hidden = false; sheet.hidden = false;
    if (opener && opener.setAttribute) opener.setAttribute('aria-expanded', 'true');
    var first = sheet.querySelector('.kdn-x'); if (first) first.focus();
  }
  function close() {
    if (!sheet || sheet.hidden) return;
    scrim.hidden = true; sheet.hidden = true;
    if (opener && opener.setAttribute) { opener.setAttribute('aria-expanded', 'false'); if (opener.focus) opener.focus(); }
  }

  function buildBar() {
    var bar = el('div', 'kdn ' + (MODE === 'float' ? 'kdn-float kdn-' + (POS === 'tr' ? 'tr' : 'tl') : 'kdn-bar'));
    bar.setAttribute('data-i18n-skip', '');
    var home = el('a', 'kdn-home');
    home.href = '/';
    home.setAttribute('aria-label', t('กลับหน้าแรก KING DIADEM', 'Back to KING DIADEM home'));
    home.appendChild(el('span', 'kdn-k', 'K'));
    home.appendChild(el('span', 'kdn-word', 'KING DIADEM'));
    var btn = el('button', 'kdn-menu');
    btn.type = 'button';
    btn.setAttribute('aria-haspopup', 'dialog'); btn.setAttribute('aria-expanded', 'false'); btn.setAttribute('aria-controls', 'kdn-sheet');
    btn.appendChild(el('span', 'kdn-bars', '☰'));
    btn.appendChild(el('span', '', t('เมนู', 'Menu')));
    btn.addEventListener('click', function () { open(btn); });
    bar.appendChild(home); bar.appendChild(btn);
    if (MODE === 'float') document.body.appendChild(bar);
    else document.body.insertBefore(bar, document.body.firstChild);
    if (MODE !== 'float') {
      var cs = window.getComputedStyle(document.body);
      var sideways = /grid/.test(cs.display) || (/flex/.test(cs.display) && !/column/.test(cs.flexDirection || ''));
      if (sideways) {
        bar.classList.add('kdn-fixed');
        document.body.style.paddingTop = 'calc(' + cs.paddingTop + ' + 52px)';
      }
    }
    document.body.classList.add('kdn-on');
  }

  function start() {
    buildSheet();                                             // ใส่ CSS ก่อนวาดแถบ กันแถบกระพริบไม่มีสี
    if (EMBED) {
      document.body.classList.add('kdn-embed');               // หน้านั้นซ่อนปุ่มกลับหน้าหลักของตัวเองได้ (แอปมีปุ่มกลับให้แล้ว)
      // ลิงก์ไปหน้าอื่นในกรอบ ให้เปิดเต็มหน้าต่าง ไม่ใช่เปิดซ้อนในกรอบเล็ก
      document.addEventListener('click', function (e) {
        var a = e.target.closest && e.target.closest('a[href]');
        if (!a || a.target || a.hasAttribute('download')) return;
        var h = a.getAttribute('href');
        if (!h || h.charAt(0) === '#' || /^(javascript|mailto|tel):/i.test(h)) return;
        e.preventDefault();
        window.top.location.href = a.href;
      });
    } else if (MODE !== 'none') buildBar();
    document.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('[data-kdnav-open]');
      if (b) { e.preventDefault(); open(b); }
    });
  }

  // ภาษาของเมนูตามภาษาของหน้า: i18n.js เลือกภาษาทีหลัง (เช่นเครื่องตั้งเป็นอังกฤษ) แล้วประกาศ kd:lang
  // เดิมเมนูอ่านภาษาครั้งเดียวตอนโหลด หน้าเป็นอังกฤษแต่ปุ่มยังเป็น "เมนู" (24 ธ.ค.)
  document.addEventListener('kd:lang', function (e) {
    var nl = (e && e.detail) === 'th' ? 'th' : 'en';
    if (nl === L) return;
    L = nl;
    var home = document.querySelector('.kdn .kdn-home');
    if (home) home.setAttribute('aria-label', t('กลับหน้าแรก KING DIADEM', 'Back to KING DIADEM home'));
    var lab = document.querySelector('.kdn .kdn-menu span:last-child');
    if (lab) lab.textContent = t('เมนู', 'Menu');
    if (built && sheet && sheet.hidden) { sheet.remove(); scrim.remove(); built = false; buildSheet(); }
  });

  window.KDNav = { open: open, close: close, groups: GROUPS };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
