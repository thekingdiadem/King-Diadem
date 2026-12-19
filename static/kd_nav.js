/* แถบบนกับเมนูกลางของ KING DIADEM — ไฟล์เดียว ใส่ได้ทุกหน้า
 *
 * พี่คิงเลือกทาง "บ้านหลังเดียว" (14 ธ.ค. 2569): เดิมแต่ละหน้าสร้างแยกกันคนละบ้าน
 * บางหน้ากลับหน้าแรกไม่ได้ (หลุมดำ /saturn · /kidney · /universe · /safe) บางหน้าไม่มีทางเข้าจากแอปเลย
 * ไฟล์นี้ให้ทุกหน้ามีปุ่มกลับบ้านกับเมนูเดียวกัน เมนูจัดกลุ่มตาม 4 แท็บของแอป (ปรึกษา · จักรวาล · เครื่องมือ · ระบบ)
 * ถึงทุกหน้าได้ในไม่เกิน 2 แตะ (เปิดเมนู → เลือกหน้า) ตามเข็มทิศข้อ 2 ใน docs/UXUI_BLUEPRINT.md
 *
 * วิธีใส่: <script src="/static/kd_nav.js" defer></script>
 *   data-mode="bar"   (ค่าเริ่มต้น) แถบบนติดหัวจอ อยู่ในเนื้อหน้า ดันเนื้อหาลงเอง — หน้าเอกสารที่เลื่อนอ่าน
 *   data-mode="float" ปุ่มเม็ดยาเล็กลอยมุมจอ — หน้าเต็มจอที่มีปุ่มของตัวเองอยู่แล้ว (หลุมดำ จักรวาล ท้องฟ้า ระบบสุริยะ)
 *                     data-pos = tl · tr (มุมซ้ายบน · ขวาบน)
 *   data-mode="none"  ไม่วาดแถบ ใช้แค่เมนู — หน้าแรก (แอปมีแถบของตัวเองแล้ว) เปิดด้วยปุ่มที่มี data-kdnav-open
 *
 * รายชื่อหน้าอยู่ที่ GROUPS ที่เดียว · tests/test_shared_nav.py ตรวจว่าทุกลิงก์มีหน้าจริง และทุกหน้าสาธารณะโหลดไฟล์นี้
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

  // [ลิงก์, ไทย, อังกฤษ] · เรียงตาม 4 แท็บของแอป
  var GROUPS = [
    ['ปรึกษา', 'Talk', [
      ['/', 'ปรึกษา LYLA · VEGA', 'Talk with LYLA · VEGA'],
      ['/ask', 'ถาม LYLA (หน้าเดียว)', 'Ask LYLA (single page)'],
      ['/safe', 'ไม่ปลอดภัยตอนนี้', 'Not safe right now'],
      ['/filmed', 'สงสัยว่าโดนแอบถ่าย', 'Think someone filmed you?'],
      ['/lost', 'สัตว์เลี้ยงหาย · ทำใบประกาศ', 'Lost a pet? · Make a flyer']
    ]],
    ['จักรวาล', 'Universe', [
      ['/?tab=universe', 'จักรวาลการตัดสินใจของคุณ', 'Your decision universe'],
      ['/universe', 'The Universe', 'The Universe'],
      ['/saturn', 'หลุมดำทางเลือก (Black Saturn)', 'Black Saturn'],
      ['/sky', 'ท้องฟ้าคืนนี้', 'Tonight’s sky'],
      ['/static/planets.html', 'ระบบสุริยะ', 'Solar system']
    ]],
    ['เครื่องมือ', 'Tools', [
      ['/?tab=tools', 'จำลองทางเลือก · เช็กก่อนนัดเจอ', 'Choice simulator · Meet-up check'],
      ['/nearby', 'ภัยใกล้ตัว', 'Hazards near you'],
      /* ราคาอาหาร (/food) ซ่อนไว้ก่อน 18 ธ.ค. 2569 จนกว่าจะมีเครื่องในไทยส่งราคามา · ต้องตรงกับแท็บเครื่องมือใน static/index.html */
      ['/survival', 'คู่มือเอาชีวิตรอด', 'Survival guide'],
      ['/kidney', 'ดูแลไต เบาหวาน ความดัน', 'Kidney, diabetes, blood pressure'],
      ['/pregnancy', 'คู่มือคุณแม่ตั้งครรภ์', 'Pregnancy guide'],
      ['/learn', 'เรียนรู้ระบบ · ฝึกจำลองวิกฤต', 'Learn · crisis practice']
    ]],
    ['ระบบ', 'System', [
      ['/?tab=system', 'ระบบจริง', 'The live system'],
      ['/circuit', 'วงจรระบบ', 'System circuit'],
      ['/proof', 'สนามสอบเปิด · ผลสอบจริง', 'Open test · real scores'],
      ['/architecture', 'สถาปัตยกรรม', 'Architecture'],
      ['/equations', 'สมการ', 'Equations'],
      ['/guide', 'คู่มือการใช้งาน', 'Human guide'],
      ['/letter', 'จดหมายจากผู้ก่อตั้ง', 'Founder’s letter'],
      ['/give', 'ส่งประโยคให้ LYLA เรียนรู้', 'Teach LYLA a sentence']
    ]]
  ];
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

  var CSS = [
    '.kdn,.kdn-sheet{--kdn-bg:#02030c;--kdn-ink:#f1ede4;--kdn-ink2:#c9c4ba;--kdn-gold:#d4b45e;--kdn-gold-hi:#e8cc7a;',
    '--kdn-line:rgba(140,190,255,.20);--kdn-bad:#ff8aa0;font-family:"Noto Sans Thai Looped",system-ui,-apple-system,"Segoe UI",sans-serif;',
    'box-sizing:border-box;-webkit-tap-highlight-color:transparent}',
    '.kdn *,.kdn-sheet *{box-sizing:border-box}',
    // กันสไตล์ของแต่ละหน้ารั่วเข้าเมนู (เช่น button{width:100%} ในหน้าโรคไต · span{display:none} · *{animation}) — 14 ธ.ค. เห็นบนจอจริง
    '.kdn,.kdn *,.kdn-sheet,.kdn-sheet *,.kdn-scrim{animation:none;transition:none;text-transform:none;text-shadow:none;box-shadow:none;float:none;min-width:0;max-width:none;filter:none}',
    '.kdn span{display:inline-block;margin:0;padding:0;width:auto;font:inherit;color:inherit;background:none;border:0}',
    '.kdn a.kdn-home,.kdn button.kdn-menu{position:static;flex:0 0 auto;width:auto;height:auto;margin:0;white-space:nowrap;text-align:left;justify-content:flex-start}',
    // หน้ารายงานตั้ง nav{position:sticky;height:56px} ไว้ เมนูเลยถูกบีบ — 14 ธ.ค. เห็นบนจอจริง
    '.kdn-sheet nav,.kdn-sheet section,.kdn-sheet ul,.kdn-sheet li{display:block;position:static;top:auto;z-index:auto;height:auto;min-height:0;max-height:none;',
    'overflow:visible;margin:0;padding:0;border:0;background:none;backdrop-filter:none;-webkit-backdrop-filter:none;list-style:none;width:auto}',
    '.kdn-sheet .kdn-g ul{display:grid}',
    '.kdn-sheet p,.kdn-sheet h2{background:none;border:0;padding:0;width:auto}',
    '.kdn-bar{position:sticky;top:0;z-index:900;display:flex;align-items:center;justify-content:space-between;gap:8px;width:100%;',
    'align-self:stretch;min-height:52px;margin:0;padding:6px max(12px,env(safe-area-inset-right)) 6px max(12px,env(safe-area-inset-left));',
    'background:rgba(2,3,12,.92);border-bottom:1px solid var(--kdn-line)}',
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
    '.kdn-sheet button.kdn-x{display:grid;place-items:center;flex:none;width:40px;height:40px;min-height:0;margin:0;padding:0}',
    '.kdn a:focus-visible,.kdn button:focus-visible,.kdn-sheet a:focus-visible,.kdn-sheet button:focus-visible{outline:2px solid var(--kdn-gold-hi);outline-offset:2px}',
    '.kdn-scrim{position:fixed;inset:0;z-index:9600;background:rgba(0,0,0,.55)}',
    '.kdn-sheet{position:fixed;z-index:9601;left:0;right:0;bottom:0;max-height:86vh;overflow:auto;overscroll-behavior:contain;',
    'margin:0 auto;max-width:560px;padding:14px 16px calc(18px + env(safe-area-inset-bottom));border-radius:18px 18px 0 0;',
    'background:var(--kdn-bg);color:var(--kdn-ink);border:1px solid var(--kdn-line);border-bottom:0;font-size:15px;line-height:1.5}',
    '.kdn-scrim[hidden],.kdn-sheet[hidden]{display:none}',
    '.kdn-sh-h{display:flex;align-items:center;justify-content:space-between;margin-bottom:10px}',
    '.kdn-sh-h b{color:var(--kdn-gold-hi);font-weight:500;letter-spacing:.1em;font-size:13px}',
    '.kdn-x{width:40px;height:40px;border-radius:50%;border:1px solid var(--kdn-line);background:none;color:var(--kdn-ink);font:400 22px/1 inherit;cursor:pointer}',
    'a.kdn-sos{display:block;margin:0 0 12px;padding:11px 14px;border-radius:12px;color:var(--kdn-bad);text-decoration:none;',
    'border:1px solid rgba(255,138,160,.35);background:rgba(255,138,160,.08);font-weight:500}',
    '.kdn-g{margin:0 0 10px}',
    '.kdn-g h2{margin:0 0 4px;font-size:12px;font-weight:500;letter-spacing:.12em;color:var(--kdn-gold);text-transform:uppercase}',
    '.kdn-g ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:6px}',
    '.kdn-g a{display:flex;align-items:center;min-height:44px;padding:8px 12px;border-radius:12px;color:var(--kdn-ink);text-decoration:none;',
    'border:1px solid var(--kdn-line);background:rgba(140,190,255,.04)}',
    '.kdn-g a[aria-current="page"]{border-color:var(--kdn-gold);color:var(--kdn-gold-hi)}',
    '.kdn-foot{margin:12px 0 0;font-size:13px;color:var(--kdn-ink2)}',
    '.kdn-foot a{color:var(--kdn-ink2)}',
    '@media (max-width:360px){.kdn-g ul{grid-template-columns:1fr}}',
    '@media print{.kdn,.kdn-sheet,.kdn-scrim{display:none!important}}'
  ].join('');

  var scrim, sheet, opener = null, built = false;

  function buildSheet() {
    if (built) return;
    built = true;
    var st = el('style'); st.textContent = CSS; document.head.appendChild(st);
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
      var sos = el('a', 'kdn-sos', t('ไม่ปลอดภัยตอนนี้ → โทร 191 · 1669 · หาที่ปลอดภัย', 'Not safe right now → call 191 · 1669 · find a safe place'));
      sos.href = L === 'th' ? '/safe' : '/safe?lang=en';
      sheet.appendChild(sos);
    }
    var nav = el('nav'); nav.setAttribute('aria-label', t('ทุกหน้า', 'All pages'));
    GROUPS.forEach(function (g) {
      var sec = el('section', 'kdn-g');
      sec.appendChild(el('h2', '', t(g[0], g[1])));
      var ul = el('ul');
      g[2].forEach(function (it) {
        if (it[0] === '/safe') return;                       // อยู่ในปุ่มแดงด้านบนแล้ว
        var li = el('li'), a = el('a', '', t(it[1], it[2]));
        a.href = it[0];
        if (it[0] === here) a.setAttribute('aria-current', 'page');
        li.appendChild(a); ul.appendChild(li);
      });
      sec.appendChild(ul); nav.appendChild(sec);
    });
    sheet.appendChild(nav);
    var foot = el('p', 'kdn-foot');
    FOOT.forEach(function (it, i) {
      if (i) foot.appendChild(document.createTextNode(' · '));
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

  window.KDNav = { open: open, close: close, groups: GROUPS };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
