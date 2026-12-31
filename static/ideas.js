/* static/ideas.js — หน้า /ideas (core/ideas_page.py): ปุ่มก๊อปพรอมพ์ (เรื่องภาษาอยู่ที่ static/page_lang.js) */
(function () {
  'use strict';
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
