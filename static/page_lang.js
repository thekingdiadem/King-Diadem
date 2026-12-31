/* static/page_lang.js — หน้าที่มีหลายภาษาจริง (/ideas · /architecture · /equations)
   คนที่เลือกภาษาไว้ในแอปแล้วกดมาจากเมนู (ลิงก์ไม่มี ?lang=) ได้ฉบับภาษานั้นเลย · ไม่มีภาษานั้นได้อังกฤษ
   ภาษาที่มี อ่านจาก <link hreflang> ของหน้าเอง จึงไม่ต้องมีรายชื่อซ้ำ · เลือก ?lang= มาเองแล้วไม่ย้าย */
(function () {
  'use strict';
  try {
    var kept = localStorage.getItem('kd_lang');
    if (!kept || kept === 'th' || new URLSearchParams(location.search).get('lang')) return;
    var find = function (code) { return document.querySelector('link[rel="alternate"][hreflang="' + code.replace(/[^\w-]/g, '') + '"]'); };
    var to = find(kept) || find(kept.split('-')[0]) || find('en');
    if (to) location.replace('?lang=' + new URL(to.href).searchParams.get('lang') + location.hash);
  } catch (e) {}
})();
