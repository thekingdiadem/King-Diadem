/* ── ฉากหน้าเครื่องมือกับหน้าระบบ: ชั้นภาพเลื่อนตามนิ้วหรือการเอียงเครื่องช้าๆ (ตัวอย่างรอบหก เจ้าของโปรเจกต์บอกว่านุ่มพอแล้ว 22 ธ.ค. 2569)
   ไม่แตะอะไรเลยถ้า: ตั้งลดการเคลื่อนไหว · โหมดสงบ (kd-calm) · โหมดเบา (kd-lite) · ธีมพื้นสว่าง · อยู่แท็บอื่น · ซ่อนแอปไว้
   ขยับแค่ transform ของชั้นในแท็บที่เปิดอยู่ ไม่เกิน 30 ครั้งต่อวินาที และหยุดเองเมื่อนิ่ง */
(function(){
  var scenes = document.querySelectorAll('.scene');
  if(!scenes.length || !window.requestAnimationFrame) return;
  var mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  var byView = { tools: [], system: [] };
  Array.prototype.forEach.call(scenes, function(s){
    var sec = s.closest('.view'), key = sec && sec.id === 'view-system' ? 'system' : 'tools';
    Array.prototype.forEach.call(s.querySelectorAll('[data-d]'), function(p){ byView[key].push([p, +p.getAttribute('data-d') || 0]); });
  });
  var tx = 0, ty = 0, x = 0, y = 0, last = -1e9, px = 9, py = 9, prev = 0, raf = 0;
  function still(){
    var h = document.documentElement, v = document.body.dataset.view;
    return (mq && mq.matches) || h.classList.contains('kd-calm') || h.classList.contains('kd-lite') || h.hasAttribute('data-ink') || document.hidden || !byView[v];
  }
  function tick(t){
    raf = 0;
    if(still()) return;
    raf = requestAnimationFrame(tick);
    if(t - prev < 33) return;
    prev = t;
    if(t - last > 2500){ tx = Math.sin(t * .00022) * .45; ty = Math.cos(t * .00017) * .32; }   // ไม่มีใครแตะ: ลอยวนเองช้าๆ
    x += (tx - x) * .045; y += (ty - y) * .045;
    if(Math.abs(x - px) < .002 && Math.abs(y - py) < .002) return;
    px = x; py = y;
    var L = byView[document.body.dataset.view];
    for(var i = 0; i < L.length; i++){ var d = L[i][1]; L[i][0].style.transform = 'translate3d(' + (x * d).toFixed(2) + 'px,' + (y * d).toFixed(2) + 'px,0)'; }
  }
  function wake(){ if(!raf && !still()) raf = requestAnimationFrame(tick); }
  function aim(nx, ny){ tx = Math.max(-1, Math.min(1, nx)); ty = Math.max(-1, Math.min(1, ny)); last = performance.now(); wake(); }
  ['view-tools', 'view-system'].forEach(function(id){
    var sec = document.getElementById(id); if(!sec) return;
    sec.addEventListener('pointermove', function(e){ var r = sec.getBoundingClientRect(); if(r.width) aim((e.clientX - r.left) / r.width * 2 - 1, (e.clientY - r.top) / r.height * 2 - 1); }, { passive: true });
  });
  window.addEventListener('deviceorientation', function(e){ if(e.gamma != null && e.beta != null) aim(e.gamma / 40, (e.beta - 45) / 40); }, { passive: true });
  document.addEventListener('visibilitychange', wake);
  if(window.MutationObserver){
    new MutationObserver(wake).observe(document.body, { attributes: true, attributeFilter: ['data-view'] });
    new MutationObserver(wake).observe(document.documentElement, { attributes: true, attributeFilter: ['class', 'data-ink'] });
  }
  if(mq && mq.addEventListener) mq.addEventListener('change', wake);
  wake();
})();
