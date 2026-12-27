/* static/ideas.js — หน้า /ideas (core/ideas_page.py): ปุ่มก๊อปพรอมพ์ และจำภาษาที่เลือกไว้ทั้งเว็บ */
(function () {
  'use strict';
  // คนที่เลือกภาษาอื่นไว้ในแอปแล้วกดมาจากเมนู (ลิงก์ไม่มี ?lang=) ได้ฉบับอังกฤษเลย · เลือก ?lang= เองแล้วไม่ย้าย
  try {
    var kept = localStorage.getItem('kd_lang');
    if (kept && kept !== 'th' && !new URLSearchParams(location.search).get('lang')) {
      location.replace('/ideas?lang=en' + location.hash);
      return;
    }
  } catch (e) {}
  document.querySelectorAll('.copy').forEach(function (b) {
    var label = b.textContent, box = document.getElementById(b.getAttribute('data-copy')), timer;
    function say(key) {
      b.textContent = b.getAttribute(key);
      clearTimeout(timer);
      timer = setTimeout(function () { b.textContent = label; }, 2400);
    }
    b.setAttribute('aria-live', 'polite');
    b.addEventListener('click', function () {
      if (!navigator.clipboard) { say('data-fail'); return; }
      navigator.clipboard.writeText(box.textContent).then(function () { say('data-done'); }, function () { say('data-fail'); });
    });
  });
})();
