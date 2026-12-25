/* static/power.js — หน้า /power: วางสัญญาหรือคำขอสิทธิ์ · ลองให้อำนาจ AI ทีละอย่าง · บัญชีอำนาจของเว็บเอง
   กติกา 3 ชุดต้องตรงกับ core/regent/power.py (tests/test_power_page.py เทียบทุกแบบที่เป็นไปได้)
   ข้อความที่วางมาส่งไปที่ /api/power-check แล้วทิ้ง ไม่เก็บทั้งในเครื่องและที่เซิร์ฟเวอร์ · สร้างทุกชิ้นด้วย textContent */
(function (root) {
  'use strict';
  var POWERS = [
    ['see_private', 'เห็นเรื่องส่วนตัว', 'See private things'],
    ['hear_outside', 'อ่านข้อความจากคนนอก', 'Read outsiders’ messages'],
    ['send_out', 'ส่งข้อความออกไปเอง', 'Send messages out'],
    ['spend', 'จ่ายเงิน', 'Spend money'],
    ['delete', 'ลบของถาวร', 'Delete for good'],
    ['write', 'แก้ข้อมูลที่ใช้งานอยู่', 'Change live data'],
    ['publish', 'โพสต์สาธารณะ', 'Post in public'],
    ['change_access', 'เปลี่ยนรหัสหรือสิทธิ์', 'Change passwords or access'],
    ['check', 'ตรวจงานว่าถูกไหม', 'Check whether work is right'],
    ['edit_record', 'แก้บันทึกย้อนหลัง', 'Edit the record']
  ];
  function sets(on, look) {
    var h = {}, out = [];
    on.forEach(function (e) { h[e] = 1; });
    if (h.see_private && h.hear_outside && (h.send_out || h.publish) && !look) out.push('leak');
    if ((h.spend || h.delete) && !look) out.push('unseen');
    if ((h.spend || h.delete || h.write || h.change_access || h.publish) && !look && (h.check || h.edit_record)) out.push('own_judge');
    return out;
  }
  if (typeof module !== 'undefined' && module.exports) { module.exports = { sets: sets, POWERS: POWERS }; return; }

  var doc = root.document, $ = function (id) { return doc.getElementById(id); };
  var saved = null;
  try { saved = root.localStorage.getItem('kd_lang'); } catch (e) {}
  var q = /[?&]lang=(\w+)/.exec(root.location.search);
  var EN = q ? q[1] !== 'th' : saved ? saved !== 'th' : !/^th/i.test(root.navigator.language || 'th');
  function t(th, en) { return EN ? en : th; }
  function el(tag, cls, txt) { var e = doc.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  if (EN) {
    doc.documentElement.lang = 'en'; doc.title = 'Where the power goes · KING DIADEM';
    Array.prototype.forEach.call(doc.querySelectorAll('[data-en]'), function (n) { n.textContent = n.getAttribute('data-en'); });
    Array.prototype.forEach.call(doc.querySelectorAll('[data-en-ph]'), function (n) { n.placeholder = n.getAttribute('data-en-ph'); });
    Array.prototype.forEach.call(doc.querySelectorAll('[data-en-label]'), function (n) { n.setAttribute('aria-label', n.getAttribute('data-en-label')); });
  }

  // ── 1. อ่านสัญญา ───────────────────────────────────────────────────────────
  var SAMPLES = {
    job: [
      'สัญญาจ้างออกแบบ\nผู้รับจ้างตกลงออกแบบโลโก้ให้ผู้ว่าจ้าง\nลิขสิทธิ์ในผลงานทั้งหมดตกเป็นของผู้ว่าจ้าง\nผู้ว่าจ้างบอกเลิกสัญญาได้ทันทีโดยไม่ต้องแจ้งล่วงหน้า\nหากผู้รับจ้างยกเลิกก่อนกำหนด ต้องชดใช้เงิน 20,000 บาท\nผู้ว่าจ้างไม่ต้องรับผิดในความเสียหายใดๆ ทุกกรณี',
      'Design agreement\nThe Contractor will design a logo for the Client.\nAll deliverables are the exclusive property of the Client.\nThe Client may terminate this agreement at any time without notice.\nIf the Contractor leaves early, the Contractor must pay a fee of $600.\nIn no event shall the Client be liable for any damages.'],
    loan: [
      'แอปเงินด่วน ขอสิทธิ์เข้าถึง\nอ่าน SMS ในเครื่อง\nเข้าถึงรายชื่อผู้ติดต่อ\nเข้าถึงรูปภาพและไฟล์ทั้งหมด\nเข้าถึงตำแหน่งตลอดเวลา',
      'QuickCash app permissions\nRead your text messages (SMS)\nRead your contacts\nAccess all your photos and files\nAccess your location in the background'],
    ai: [
      'ผู้ช่วย AI ตัวนี้ขออนุญาต\nอ่านอีเมลทั้งหมดของคุณ\nส่งอีเมลในนามคุณ\nชำระเงินแทนคุณจากบัตรที่ผูกไว้\nเข้าถึงต่อได้แม้คุณไม่ได้เปิดแอป',
      'This AI assistant wants permission to\nRead all your email\nSend email on your behalf\nMake payments from your saved card\nMaintain access when you are not using the app']
  };
  var BACK = { 1: [t('เลิกได้ง่าย', 'Easy to undo'), 'b1'], 2: [t('เลิกได้แต่เสียของ', 'Costs you to undo'), 'b2'], 3: [t('เอาคืนแทบไม่ได้', 'Almost can’t be undone'), 'b3'] };
  function four(box, label, text) { var d = el('div', 'four'); d.appendChild(el('dt', null, label)); d.appendChild(el('dd', null, text)); box.appendChild(d); }

  function show(r) {
    var box = $('out'), by = {}; box.textContent = '';
    r.items.forEach(function (x) { by[x.key] = x; });
    if (!r.items.length) { r.say.split('\n').forEach(function (s, i) { box.appendChild(el('p', i ? 'fine' : 'big', s)); }); }
    else {
      var dl = el('dl', 'fours'), hard = by[r.hardest];
      four(dl, t('อำนาจไหลไปหาใคร', 'Where the power goes'), t('จาก ' + r.from + ' ไปหา ' + r.to + ' · เจอ ' + r.items.length + ' ข้อ', 'From ' + r.from + ' to ' + r.to + ' · ' + r.items.length + ' found'));
      four(dl, t('ยกให้ทีละนิด', 'Given away little by little'), r.little.length ? r.little.map(function (k) { return by[k].what; }).join(' · ') : t('ยังไม่เจอ', 'None found'));
      four(dl, t('เอาคืนยากที่สุด', 'Hardest to take back'), hard.what);
      four(dl, t('ดูตั้งแต่วันแรก', 'Check from day one'), r.first_day[0]);
      box.appendChild(dl);
      r.together.forEach(function (x) { var w = el('div', 'warn'); w.appendChild(el('b', null, x.what)); w.appendChild(el('p', null, x.do)); box.appendChild(w); });
    }
    if (r.rate && r.rate.over) { var w = el('div', 'warn'); w.appendChild(el('b', null, t('ดอกเบี้ยอย่างน้อย ' + r.rate.yearly + '% ต่อปี', 'At least ' + r.rate.yearly + '% interest a year')));
      w.appendChild(el('p', null, t('เงินกู้ระหว่างคนทั่วไป กฎหมายไทยให้ไม่เกิน 15% ต่อปี ผู้ให้กู้ที่มีใบอนุญาตใช้เพดานอื่น', 'In Thailand a loan between ordinary people is capped at 15% a year. Licensed lenders have other caps.'))); box.appendChild(w); }
    if (r.items.length) {
      box.appendChild(el('h3', null, t('ทีละข้อ', 'Point by point')));
      r.items.forEach(function (x) {
        var d = el('details', 'item'), s = el('summary'), b = BACK[x.back];
        s.appendChild(el('span', 'what', x.what)); s.appendChild(el('span', 'tag ' + (x.mutual ? 'b1' : b[1]), x.mutual ? t('ใช้กับทั้งสองฝ่าย', 'Applies to both') : b[0])); d.appendChild(s);
        d.appendChild(el('blockquote', null, x.quote)); d.appendChild(el('p', 'fine', t('บรรทัดที่ ', 'Line ') + x.line)); d.appendChild(el('p', null, x.check)); box.appendChild(d);
      });
    }
    if (r.doors.length) { box.appendChild(el('h3', null, t('ข้อที่คุ้มครองคุณ', 'What protects you'))); var u = el('ul', 'doors'); r.doors.forEach(function (x) { u.appendChild(el('li', null, x.what)); }); box.appendChild(u); }
    if (r.items.length) box.appendChild(el('p', 'fine', t('ระบบชี้จุดให้ดู ไม่ใช่คำปรึกษากฎหมาย และข้อที่ระบบไม่รู้จักอาจยังมีอยู่ คนตัดสินใจคือคุณ', 'This points things out. It isn’t legal advice, and there may be clauses it doesn’t know. The decision is yours.')));
    box.hidden = false;
  }
  function note(msg) { $('msg').textContent = msg; }
  function read() {
    var text = $('paste').value.trim();
    if (!text) { note(t('วางข้อความก่อน', 'Paste some text first')); $('paste').focus(); return; }
    $('go').disabled = true; note(t('กำลังอ่าน', 'Reading'));
    root.fetch('/api/power-check', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text: text, lang: EN ? 'en' : 'th' }) })
      .then(function (r) { return r.json(); })
      .then(function (r) { if (!r.ok) { note(r.error || r.say); return; } note(''); show(r); $('out').scrollIntoView({ block: 'start' }); $('out').focus({ preventScroll: true }); })
      .catch(function () { note(t('ส่งไม่ถึง ลองอีกครั้ง', 'Couldn’t reach the server. Try again.')); })
      .then(function () { $('go').disabled = false; });
  }
  $('go').addEventListener('click', read);
  Array.prototype.forEach.call(doc.querySelectorAll('[data-sample]'), function (b) {
    b.addEventListener('click', function () { $('paste').value = SAMPLES[b.getAttribute('data-sample')][EN ? 1 : 0]; read(); });
  });

  // ── 2. ลองให้อำนาจ ─────────────────────────────────────────────────────────
  var SAY = {
    leak: [t('ข้อมูลหลุดได้', 'Your data can leak'), t('คนนอกหลอกครั้งเดียว AI ก็ส่งเรื่องส่วนตัวออกไปได้ โดยคุณไม่เห็น', 'One trick from an outsider, and private things go out without you seeing it.'), ['see_private', 'hear_outside', ['send_out', 'publish']]],
    unseen: [t('พลาดแล้วรู้ทีหลัง', 'You find out too late'), t('เงินออกหรือของหายไปแล้ว ถึงรู้ว่าผิด', 'The money or the files are gone before anyone knows it was wrong.'), [['spend', 'delete']]],
    own_judge: [t('ผิดแล้วไม่มีใครเห็น', 'Mistakes stay hidden'), t('คนทำงานกับคนตรวจเป็นคนเดียวกัน', 'The one doing the work is also the one checking it.'), [['write', 'spend', 'delete', 'publish', 'change_access'], ['check', 'edit_record']]]
  };
  var on = [], NS = 'http://www.w3.org/2000/svg';
  function name(k) { var p = POWERS.filter(function (x) { return x[0] === k; })[0]; return EN ? p[2] : p[1]; }
  function draw() {
    var look = $('look').checked, full = sets(on, look), g = $('strands'), box = $('sets'); g.textContent = '';
    POWERS.forEach(function (p, i) {
      if (on.indexOf(p[0]) < 0) return;
      var y = 18 + i * 9.4, l = doc.createElementNS(NS, 'path');
      l.setAttribute('d', 'M46 60 C 110 ' + y + ', 210 ' + y + ', 274 60'); l.setAttribute('class', 'strand' + (full.length ? ' hot' : '')); g.appendChild(l);
    });
    $('gate').style.display = look ? '' : 'none';
    $('count').textContent = on.length ? t('ให้ไปแล้ว ' + on.length + ' อย่าง', on.length + ' given so far') : t('ยังไม่ได้ให้อะไร', 'Nothing given yet');
    box.textContent = '';
    ['leak', 'unseen', 'own_judge'].forEach(function (k) {
      var s = SAY[k], c = el('div', 'set' + (full.indexOf(k) >= 0 ? ' full' : '')), row = el('p', 'parts');
      c.appendChild(el('b', null, s[0]));
      s[2].forEach(function (need, i) {
        var any = [].concat(need), got = any.filter(function (e) { return on.indexOf(e) >= 0; });
        if (i) row.appendChild(doc.createTextNode(' + '));
        row.appendChild(el('span', got.length ? 'have' : '', (got.length ? got : any.slice(0, 2)).map(name).join(t(' หรือ ', ' or '))));
      });
      c.appendChild(row); if (full.indexOf(k) >= 0) c.appendChild(el('p', null, s[1])); box.appendChild(c);
    });
    $('verdict').textContent = full.length
      ? t('ครบ ' + full.length + ' ชุดแล้ว ลองเปิด “ให้ฉันดูก่อน” หรือเอาออกหนึ่งอย่าง งานส่วนใหญ่ยังเดินได้', full.length + (full.length > 1 ? ' sets are' : ' set is') + ' complete. Try “I look first”, or take one thing away. Most of the work still gets done.')
      : on.length ? t('ยังไม่มีชุดไหนครบ', 'No set is complete') : t('แตะเพื่อให้อำนาจทีละอย่าง', 'Tap to give power, one at a time');
  }
  POWERS.forEach(function (p) {
    var b = el('button', 'pw', EN ? p[2] : p[1]); b.type = 'button'; b.setAttribute('aria-pressed', 'false');
    b.addEventListener('click', function () {
      var i = on.indexOf(p[0]); if (i < 0) on.push(p[0]); else on.splice(i, 1);
      b.setAttribute('aria-pressed', String(i < 0)); draw();
    });
    $('powers').appendChild(b);
  });
  $('look').addEventListener('change', draw); draw();

  // ── 3. ลองสั่งร้านสมมติ: คำตัดสินมาจากตัวล็อกจริงที่เซิร์ฟเวอร์ ────────────────
  var RULE = { go: t('ทำได้เลย', 'Goes ahead'), ask: t('หยุดไว้ รอเจ้าของตอบ', 'Held until the owner answers'), stop: t('ไม่ให้ทำ', 'Not allowed') };
  function api(ask) { return root.fetch('/api/power-try?lang=' + (EN ? 'en' : 'th') + (ask ? '&ask=' + ask : '')).then(function (r) { return r.json(); }); }
  function rule(r) {
    var b = $('ruling'); b.textContent = ''; b.className = 'ruling ' + (r.verdict || '');
    if (r.verdict) { b.appendChild(el('b', null, RULE[r.verdict])); b.appendChild(el('span', null, r.say)); }
    else b.appendChild(el('span', null, t('ส่งไม่ถึง ลองอีกครั้ง', 'Couldn’t reach the server. Try again.')));
  }
  api('').then(function (r) {
    (r.asks || []).forEach(function (a) {
      var b = el('button', 'try', a.label); b.type = 'button';
      b.addEventListener('click', function () { api(a.id).then(rule, function () { rule({}); }); });
      $('tries').appendChild(b);
    });
    if (r.told) $('told').textContent = t('ตอนให้อำนาจ ตัวล็อกเตือนเจ้าของร้านว่า: ', 'When the power was given, the lock told the owner: ') + r.told;
  }).catch(function () { rule({}); });

  // ── 4. บัญชีของเว็บเอง ─────────────────────────────────────────────────────
  var house = $('house'), asked = false;
  house.addEventListener('toggle', function () {
    if (!house.open || asked) return; asked = true;
    root.fetch('/api/power-house').then(function (r) { return r.json(); }).then(function (r) {
      var box = $('house-list'); box.textContent = '';
      r.who.forEach(function (w) {
        box.appendChild(el('h3', null, w.label + ' · ' + w.items.length)); var u = el('ul');
        w.items.forEach(function (x) { var li = el('li', null, x.what + (x.to ? ' → ' + x.to : '')); if (x.guard) li.appendChild(el('small', null, x.guard)); u.appendChild(li); });
        box.appendChild(u); w.accepted.forEach(function (s) { box.appendChild(el('p', 'warn', s)); });
      });
    }).catch(function () { asked = false; $('house-list').textContent = t('โหลดไม่สำเร็จ ปิดแล้วเปิดใหม่อีกครั้ง', 'Couldn’t load. Close and open this again.'); });
  });
})(typeof window !== 'undefined' ? window : this);
