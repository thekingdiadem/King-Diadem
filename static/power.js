/* static/power.js — หน้า /power: วางสัญญาหรือคำขอสิทธิ์ แล้วอ่านให้ทีละข้อ
   ข้อความที่วางมาส่งไปที่ /api/power-check แล้วทิ้ง ไม่เก็บทั้งในเครื่องและที่เซิร์ฟเวอร์ · สร้างทุกชิ้นด้วย textContent */
(function (root) {
  'use strict';
  var doc = root.document, $ = function (id) { return doc.getElementById(id); };
  var saved = null;
  try { saved = root.localStorage.getItem('kd_lang'); } catch (e) {}
  var q = /[?&]lang=(\w+)/.exec(root.location.search);
  var EN = q ? q[1] !== 'th' : saved ? saved !== 'th' : !/^th/i.test(root.navigator.language || 'th');
  function t(th, en) { return EN ? en : th; }
  function el(tag, cls, txt) { var e = doc.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  if (EN) {
    doc.documentElement.lang = 'en'; doc.title = 'Check a contract before you sign · KING DIADEM';
    Array.prototype.forEach.call(doc.querySelectorAll('[data-en]'), function (n) { n.textContent = n.getAttribute('data-en'); });
    Array.prototype.forEach.call(doc.querySelectorAll('[data-en-ph]'), function (n) { n.placeholder = n.getAttribute('data-en-ph'); });
    Array.prototype.forEach.call(doc.querySelectorAll('[data-en-label]'), function (n) { n.setAttribute('aria-label', n.getAttribute('data-en-label')); });
  }

  // ── อ่านสัญญา ───────────────────────────────────────────────────────────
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

})(typeof window !== 'undefined' ? window : this);
