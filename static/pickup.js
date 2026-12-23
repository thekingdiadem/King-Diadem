/* "มีคนรับไหม" — ถามสั้นๆ หลังกดโทรขอความช่วยเหลือ (23 ธ.ค. 2569)
 *
 * กดโทรแล้วไม่ได้แปลว่ามีคนช่วยแล้ว เดิมสาย 1323 ไม่มีคนรับ หน้าเว็บก็เงียบ ไม่พาไปทางต่อ
 * พี่คิงสั่งว่าเอาแบบเล็ก ไม่บังจอ: เป็นบรรทัดเดียวต่อท้ายเบอร์ที่กด อยู่ในเนื้อหน้า ไม่ลอย ไม่เด้ง ปล่อยผ่านได้
 *
 * หลัก
 *   · เว็บรู้ไม่ได้ว่ามีคนรับสายไหม จึงถามตอนคนกลับมาที่หน้า · ไม่ตอบ = ไม่รู้ ไม่นับว่าได้รับความช่วยเหลือแล้ว และเบอร์เดิมทุกเบอร์ยังอยู่
 *   · ไม่ส่ง ไม่เก็บ ไม่นับ ว่าใครโทรหาสายไหน จำไว้ในหน้านี้เท่านั้น ปิดหน้าก็หาย
 *   · เบอร์ที่เพิ่งไม่มีคนรับ ไม่ถูกเสนอเป็นเบอร์ถัดไปซ้ำใน 10 นาที (กันวนทางตัน) แต่ปุ่มโทรซ้ำมีให้เสมอ
 *   · เบอร์ไหนไม่มีทางต่อที่ตรวจแล้ว ไม่ถาม
 *   · ทุกเบอร์ต้องอยู่ใน core/hotlines.py — tests/test_pickup.py ตรวจ
 */
(function () {
  'use strict';
  if (window.KDPickup) return;

  // เบอร์ (ตัวเลขล้วน) → ป้ายไทย
  var LABEL = {
    '191': 'ตำรวจ', '1669': 'เจ็บป่วยฉุกเฉิน', '1323': 'สายด่วนสุขภาพจิต 24 ชม.', '1300': 'ศูนย์ช่วยเหลือสังคม 24 ชม.',
    '021136789': 'สะมาริตันส์ รับฟังใจ 12:00–22:00 น.'
  };
  var SHOW = { '021136789': '02-113-6789' };
  // next = เบอร์ถัดไปตามลำดับ · danger = เบอร์ถ้าอันตรายตอนนี้ · sms = ส่งข้อความแทนการพูดได้ · loc = ส่งตำแหน่งแทนการพูดได้ (/safe)
  var PLAN = {
    '1323': { next: ['021136789', '1300'], danger: '1669' },
    '021136789': { next: ['1323', '1300'], danger: '1669' },
    '1300': { next: ['1323', '021136789'], danger: '191' },
    '1387': { next: ['1300', '1323'], danger: '191' },
    '1669': { next: ['191'], as: 'ตำรวจ ช่วยประสานรถพยาบาล', er: true },   // ทางสำรองเดียวกับคำตอบ "1669 โทรไม่ติด" ใน core/kernel_voice.py
    '1367': { next: ['1669'], er: true },
    '191': { next: ['1669'], loc: true },
    '199': { next: ['191'] },
    '1155': { next: ['191'] },
    // ต่างประเทศ: เฉพาะเบอร์ที่ทะเบียนมีเบอร์ฉุกเฉินของประเทศเดียวกัน และเลขไม่ซ้ำกับประเทศอื่น
    '988': { next: [], danger: '911', sms: true },   // สหรัฐฯ แคนาดา
    '109': { next: [], danger: '119' },              // เกาหลี
    '1737': { next: [], danger: '111', sms: true },  // นิวซีแลนด์
    '188': { next: [], danger: '192' }               // บราซิล
  };
  var EN = {
    'มีคนรับไหม': 'Did someone answer?',
    'มีคนรับ': 'Yes',
    'ไม่มีคนรับ': 'No answer',
    'ดีแล้ว ถ้าอยากคุยอีก เราอยู่ตรงนี้': 'Good. If you want to talk again, we are here.',
    'สายอาจไม่ว่าง ลองสายนี้ต่อได้เลย': 'The line may be busy. Try this one next.',
    'สายอาจไม่ว่าง โทรซ้ำได้เลย ระหว่างนี้ไปอยู่ใกล้คนที่ไว้ใจได้': 'The line may be busy. You can call again, and stay near someone you trust.',
    'ถ้ารอไม่ได้ ให้คนอื่นขับพาไปห้องฉุกเฉินที่ใกล้ที่สุด': 'If you cannot wait, have someone else drive to the nearest emergency room.',
    'โทร {n} ซ้ำ': 'Call {n} again',
    'ส่งข้อความหา {n}': 'Text {n}',
    'อันตรายตอนนี้ โทร {n}': 'In danger now? Call {n}',
    'ส่งตำแหน่งให้คนที่ไว้ใจ ›': 'Send my location to someone I trust ›',
    'ตำรวจ': 'Police',
    'ตำรวจ ช่วยประสานรถพยาบาล': 'Police, can help get an ambulance',
    'เจ็บป่วยฉุกเฉิน': 'Medical emergency',
    'สายด่วนสุขภาพจิต 24 ชม.': 'Mental health hotline, 24 hours (Thailand)',
    'ศูนย์ช่วยเหลือสังคม 24 ชม.': 'Social help, 24 hours (Thailand)',
    'สะมาริตันส์ รับฟังใจ 12:00–22:00 น.': 'Samaritans of Thailand, 12:00–22:00'
  };
  // หน้าแรกใช้ตัวแปลกลาง (static/i18n.js) · หน้าอื่น (/safe /filmed /ask) มีแค่ไทยกับอังกฤษ
  function t(s, n) {
    var o = window.KD_I18N ? window.KD_I18N.t(s) : /^th/i.test(document.documentElement.lang || 'th') ? s : EN[s];
    return n ? o.replace('{n}', n) : o;
  }

  var AGAIN = 10 * 60 * 1000, missed = {}, pending = null, row = null, timer = 0;

  function digits(s) { return String(s || '').replace(/^tel:/i, '').replace(/\D/g, ''); }
  function show(n) { return SHOW[n] || n; }
  // สะมาริตันส์รับสาย 12:00–22:00 เวลาไทย · นอกเวลาไม่เสนอ จะได้ไม่พาไปเจอสายที่ไม่มีคนรับอีก
  function open(n, now) { if (n !== '021136789') return true; var h = new Date(now + 7 * 3600000).getUTCHours(); return h >= 12 && h < 22; }
  function nextOf(n, now) {
    return PLAN[n].next.filter(function (x) { return !(missed[x] && now - missed[x] < AGAIN) && open(x, now); })[0] || null;
  }

  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }
  function link(href, text, cls) { var a = el('a', cls, text); a.href = href; return a; }
  function btn(text, cls, fn) { var b = el('button', cls, text); b.type = 'button'; b.addEventListener('click', fn); return b; }

  function css() {
    if (document.getElementById('kd-pick-css')) return;
    var s = el('style'); s.id = 'kd-pick-css';
    s.textContent = '.kd-pick{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:8px 0 0;font-size:14px;line-height:1.4;color:inherit;white-space:normal;outline:0;scroll-margin:14px}' +
      '.kd-pick p{margin:0;flex:1 1 auto;color:inherit;font-size:14px}.kd-pick p.w{flex-basis:100%}' +
      '.kd-pick button,.kd-pick a{display:inline-flex;align-items:center;justify-content:center;min-height:44px;margin:0;padding:0 14px;border-radius:999px;' +
      'border:1px solid currentColor;background:none;color:inherit;font-family:inherit;font-size:14px;font-weight:600;line-height:1.25;text-decoration:none;white-space:normal;text-align:center;cursor:pointer}' +
      '.kd-pick a.n{background:#f1ede4;color:#14101c;border-color:#8a8172;flex:1 1 auto}.kd-pick a.q{border-color:transparent;padding:0 6px;text-decoration:underline;text-underline-offset:3px}' +
      '.kd-pick button:focus-visible,.kd-pick a:focus-visible{outline:3px solid #9fd0ff;outline-offset:2px}' +
      '#sos-bar .kd-pick{grid-column:1/-1;margin:0;color:#fff}';
    document.head.appendChild(s);
  }

  // วางต่อท้ายเบอร์ที่กด ในเนื้อหน้าเสมอ (ไม่ลอยทับอะไร)
  function place(a) {
    var bar = a.closest('#sos-bar');
    if (bar) {   // แถบ SOS เตี้ยไว้ ไม่ให้โตกินจอ → ไปอยู่ในการ์ดล่าสุดของแชท · แชทไม่ได้เปิดอยู่ค่อยใส่ในแถบ
      var cards = [].filter.call(document.querySelectorAll('#chat-scroll .crisis-card'), function (c) { return c.offsetParent; });
      if (cards.length) cards[cards.length - 1].appendChild(row); else bar.insertBefore(row, bar.firstChild);
      return;
    }
    var after = a.closest('.bubble,.call'), box = a.closest('.crisis-card,.kd-card,li,p,section,div');
    if (after) after.parentNode.insertBefore(row, after.nextSibling); else (box || document.body).appendChild(row);
  }
  function fit() { var bar = document.getElementById('sos-bar'); if (bar && !bar.classList.contains('hide')) document.documentElement.style.setProperty('--sos-h', bar.offsetHeight + 'px'); }
  function fill(nodes) { row.textContent = ''; nodes.forEach(function (n) { if (n) row.appendChild(n); }); fit(); }
  function clear() { if (row) { row.remove(); row = null; fit(); } }

  function ask() {
    if (!pending) return;
    var p = pending; pending = null; clearTimeout(timer);
    if (!p.a.isConnected) {   // แชทวาดใหม่ระหว่างที่คนกำลังโทร ปุ่มที่กดหายไปแล้ว → ใช้ปุ่มเบอร์เดียวกันที่ยังเห็นอยู่
      p.a = [].filter.call(document.querySelectorAll('a[href="' + p.a.getAttribute('href') + '"]'), function (x) { return x.getClientRects().length; }).pop();
      if (!p.a) return;
    }
    css();
    var keep = row && row.contains(p.a);
    if (!keep) {
      clear();
      row = el('div', 'kd-pick'); row.setAttribute('role', 'group'); row.setAttribute('data-i18n-skip', ''); row.tabIndex = -1;
      place(p.a);
    }
    row.setAttribute('aria-label', t('มีคนรับไหม') + ' ' + show(p.n));
    var q = el('p'); q.setAttribute('role', 'status');
    fill([q, btn(t('มีคนรับ'), '', yes), btn(t('ไม่มีคนรับ'), '', function () { no(p.n); })]);
    q.textContent = t('มีคนรับไหม');   // เติมหลังวางแล้ว โปรแกรมอ่านจอจึงอ่านให้ โดยไม่แย่งตำแหน่งที่กำลังอ่านอยู่
    if (row.scrollIntoView) row.scrollIntoView({ block: 'nearest' });
  }
  function yes() {
    var mine = row, p = el('p', 'w', t('ดีแล้ว ถ้าอยากคุยอีก เราอยู่ตรงนี้')); p.setAttribute('role', 'status');
    missed = {}; fill([p]); row.focus({ preventScroll: true });
    setTimeout(function () { if (row === mine && mine.contains(p)) clear(); }, 6000);
  }
  function no(n) {
    var now = Date.now(), plan = PLAN[n], nx, d = plan.danger, here = location.pathname.replace(/\/+$/, '');
    missed[n] = now; nx = nextOf(n, now);
    var a = nx && link('tel:' + nx, show(nx) + ' · ' + t(plan.as || LABEL[nx]), 'n');
    var first = a || (plan.sms && link('sms:' + n, t('ส่งข้อความหา {n}', show(n)), 'n'));
    fill([
      el('p', 'w', t(nx ? 'สายอาจไม่ว่าง ลองสายนี้ต่อได้เลย' : 'สายอาจไม่ว่าง โทรซ้ำได้เลย ระหว่างนี้ไปอยู่ใกล้คนที่ไว้ใจได้')),
      first,
      link('tel:' + n, t('โทร {n} ซ้ำ', show(n)), first ? '' : 'n')
    ].concat(nx ? [] : plan.next.filter(function (x) { return missed[x]; }).map(function (x) {   // ลองครบแล้ว: ให้โทรซ้ำได้ทุกสายที่ลองมา
      return link('tel:' + x, t('โทร {n} ซ้ำ', show(x)), 'n');
    }), [
      d && !near(d) && link('tel:' + d, t('อันตรายตอนนี้ โทร {n}', d), 'q'),
      plan.loc && here !== '/safe' && safeLink(),
      !nx && [n].concat(plan.next).some(function (x) { return PLAN[x].er && missed[x]; }) && el('p', 'w', t('ถ้ารอไม่ได้ ให้คนอื่นขับพาไปห้องฉุกเฉินที่ใกล้ที่สุด'))
    ]));
    (first || row.querySelector('a')).focus({ preventScroll: true });
    if (row.scrollIntoView) row.scrollIntoView({ block: 'nearest' });
  }
  // เบอร์อันตรายโชว์อยู่ในการ์ดเดียวกันแล้ว ไม่พิมพ์ซ้ำ แถวจะได้เล็ก
  function near(d) { var c = row.closest('.crisis-card'); return !!(c && [].some.call(c.querySelectorAll('a[href="tel:' + d + '"]'), function (x) { return !row.contains(x); })); }
  function safeLink() { var a = link('/safe', t('ส่งตำแหน่งให้คนที่ไว้ใจ ›'), 'q'); a.target = '_blank'; a.rel = 'noopener'; return a; }

  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="tel:"]'); if (!a) return;
    var n = digits(a.getAttribute('href')); if (!PLAN[n]) return;
    pending = { n: n, a: a, left: false }; clearTimeout(timer);
    timer = setTimeout(function () { if (!document.hidden) ask(); }, 12000);   // บางเครื่องสายขึ้นเป็นแถบเล็ก หน้าเว็บไม่เคยหายไป จึงไม่มีจังหวะ "กลับมา"
  });
  function left() { if (pending) pending.left = true; }
  function back() { if (pending && pending.left && !document.hidden) ask(); }
  document.addEventListener('visibilitychange', function () { if (document.hidden) left(); else back(); });
  window.addEventListener('blur', left);
  window.addEventListener('focus', back);
  window.addEventListener('pageshow', back);

  window.KDPickup = { plan: PLAN, text: EN, label: LABEL, next: nextOf };
})();
