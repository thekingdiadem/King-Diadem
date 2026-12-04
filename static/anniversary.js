/* KING DIADEM — วันถือกำเนิด (23 ธันวาคม 2025)
 * ช่วง 22–24 ธันวาคม (เวลาไทย) ซึ่งตรงกับฝนดาวตกเออร์ซิดจริงบนฟ้า:
 *  · หน้าจักรวาล: ดาวตกเส้นบางสีขาวนวลพาดผ่านนานๆ ครั้ง + บรรทัด "1 ปีที่ KING DIADEM ถือกำเนิด"
 *  · หน้าแชท: ดาวตกหนึ่งเส้นผ่านหลังแชทครั้งเดียวต่อวัน
 * ไม่มีป๊อปอัป ไม่บังจอ · ลดการเคลื่อนไหว = ไม่มีดาวตก (บรรทัดข้อความยังขึ้น) · นอกช่วงวันนี้ไม่ทำอะไรเลย */
(function () {
  'use strict';
  var BORN = 2025;

  /* วันที่ตามเวลาไทย (ทุกคนเห็นช่วงเดียวกัน ไม่ขึ้นกับเขตเวลาเครื่อง) */
  function bangkokDate(now) {
    try {
      var p = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Bangkok', year: 'numeric', month: '2-digit', day: '2-digit' }).format(now);
      var a = p.split('-'); return { y: +a[0], m: +a[1], d: +a[2] };
    } catch (e) { return { y: now.getFullYear(), m: now.getMonth() + 1, d: now.getDate() }; }
  }
  function inWindow(t) { return t.m === 12 && t.d >= 22 && t.d <= 24 && t.y > BORN; }
  window.KD_anniversary = { bangkokDate: bangkokDate, inWindow: inWindow };

  var force = /[?&]anniv=1\b/.test(location.search);           // ดูตัวอย่างล่วงหน้าได้ด้วย ?anniv=1
  var today = bangkokDate(new Date());
  if (!force && !inWindow(today)) return;
  var years = Math.max(1, today.y - BORN);

  var reduced = matchMedia('(prefers-reduced-motion: reduce)').matches || document.documentElement.classList.contains('kd-calm');

  var css = document.createElement('style');
  css.textContent =
    '.kd-meteor{position:fixed;z-index:2;pointer-events:none;width:180px;height:1.5px;border-radius:2px;' +
    'background:linear-gradient(90deg,rgba(255,248,231,0),rgba(255,248,231,.9));box-shadow:0 0 6px rgba(255,236,200,.7);' +
    'transform-origin:100% 50%;animation:kd-meteor 1.3s cubic-bezier(.3,.6,.4,1) forwards}' +
    '@keyframes kd-meteor{0%{opacity:0;translate:0 0}12%{opacity:1}70%{opacity:.9}100%{opacity:0;translate:var(--dx) var(--dy)}}' +
    '.kd-anniv{display:block;margin-top:10px;font:500 12px/1.5 "Noto Sans Thai Looped",system-ui,sans-serif;letter-spacing:.02em;color:#edcc62;font-style:normal}';
  document.head.appendChild(css);

  function meteor() {
    if (document.hidden) return;
    var m = document.createElement('i'), W = innerWidth, H = innerHeight;
    // เออร์ซิดพุ่งออกจากทางกลุ่มดาวหมีเล็ก (ฟ้าทิศเหนือ) → บนจอไหลจากมุมบนลงล่างเฉียง
    var ang = 18 + Math.random() * 22, len = Math.min(W * .45, 220 + Math.random() * 260), r = ang * Math.PI / 180;
    m.className = 'kd-meteor';
    m.style.left = Math.round(W * (.08 + Math.random() * .42)) + 'px';
    m.style.top = Math.round(H * (.04 + Math.random() * .35)) + 'px';
    m.style.rotate = ang + 'deg';
    m.style.setProperty('--dx', Math.round(Math.cos(r) * len) + 'px');
    m.style.setProperty('--dy', Math.round(Math.sin(r) * len) + 'px');
    document.body.appendChild(m);
    setTimeout(function () { m.remove(); }, 1500);
  }

  function start() {
    var cite = document.querySelector('.ego-quote cite');
    if (cite && !document.querySelector('.kd-anniv')) {
      var a = document.createElement('span'); a.className = 'kd-anniv';
      a.textContent = years + ' ปีที่ KING DIADEM ถือกำเนิด · 23.12.' + BORN;
      cite.parentNode.insertBefore(a, cite.nextSibling);
    }
    if (reduced) return;
    if (document.getElementById('galaxy')) {                 // หน้าจักรวาล: นานๆ ครั้ง ไม่ถี่จนรำคาญ
      (function loop() { meteor(); setTimeout(loop, 7000 + Math.random() * 11000); })();
    } else {                                                  // หน้าแชท: ครั้งเดียวต่อวัน
      var key = 'kd-anniv-' + today.y;
      try { if (localStorage.getItem(key) === String(today.d)) return; localStorage.setItem(key, String(today.d)); } catch (e) {}
      setTimeout(meteor, 1800);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
