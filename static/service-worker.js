/* ================================================================
   KING DIADEM — Service Worker v4
   เสิร์ฟที่ /service-worker.js (app.py ใส่ Service-Worker-Allowed: /) → ดูแลทั้งแอป ไม่ใช่แค่ /static/
   ลงทะเบียนจาก static/index.html

   หลัก: เครือข่ายมาก่อนเสมอ (network-first) — ทุกครั้งที่ออนไลน์ได้ไฟล์ใหม่ล่าสุด ไม่ค้างของเก่าหลัง deploy
         แคชใช้เฉพาะตอนออฟไลน์: เปิดแอปได้ แชทที่เคยคุยยังอยู่ในเครื่อง (ข้อมูลแชทอยู่ใน localStorage)
   แคชเฉพาะ: หน้าแรก "/" + ไฟล์ใน /static/ ที่ไม่มี query
   ไม่แคชเด็ดขาด: API / บัญชี / เครดิต / รายงาน / ทุกอย่างที่ไม่ใช่ GET — ข้อมูลส่วนตัวไม่ค้างในเครื่องที่ใช้ร่วมกัน
   ================================================================ */
'use strict';

var CACHE = 'kd-v21';   // v21: ไอคอนวงกลม K บนฟ้าจริงโอไรออน (Hipparcos + Tycho-2) — ล้างไอคอนเก่าที่เครื่องจำไว้ ·   // v20: ไอคอน K ไร้กรอบ (เสี้ยววงโคจร) — ล้างไอคอนเก่าที่เครื่องจำไว้ ·   // v19: app.js/app.css มี ?v= ตามเนื้อไฟล์ — แคชออฟไลน์ต้องรับลิงก์แบบนี้ด้วย ·   // v18: ไอคอนคอนทราสต์สูงขึ้น ·   // v17: ไอคอนชุดเนบิวลา ·   // v16: ไอคอน K ทองแสงสองดวง — ล้างไอคอนเก่าที่เครื่องจำไว้ ·   // v15: ไอคอนแอปเป็นตรามินิมอล ·   // v9: ล้างแคชทั้งหมดหลังอัปเดตใหญ่ (ฟ้าจริง Gaia · ระบบสุริยะ · ระบบดูแลตัวเอง) — เครื่องที่ติดตั้งแอปไว้ได้ไฟล์ใหม่ทันที (v8: ตรามงกุฎรุ่นเวกเตอร์)
//   // v6: หน้าแรกแยกเป็น index.html + app.css + app.js   // v5: โลโก้มงกุฎใหม่ — เครื่องที่ติดตั้งแอปไว้จะได้ไอคอนใหม่
var OFFLINE = '/static/offline.html';
var PRECACHE = ['/', OFFLINE, '/static/manifest.json', '/static/icons/icon-192.png', '/static/icons/favicon-48.png', '/static/i18n.js', '/static/app.css', '/static/app.js', '/static/pickup.js'];

self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(CACHE)
      .then(function (c) { return Promise.all(PRECACHE.map(function (u) { return c.add(u).catch(function () {}); })); })
      .then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener('activate', function (e) {
  e.waitUntil(
    caches.keys()
      .then(function (keys) { return Promise.all(keys.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); })); })
      .then(function () { return self.clients.claim(); })
  );
});

function cacheable(url) {
  if (url.origin !== self.location.origin) return false;
  if (url.search && !/^\?v=[0-9a-f]+$/.test(url.search)) return false;   // ?v=<hash> ของไฟล์หลักแคชได้ query อื่นไม่แตะ
  return url.pathname === '/' || url.pathname.indexOf('/static/') === 0;
}

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  var nav = req.mode === 'navigate';
  if (!nav && !cacheable(url)) return;            // API/บัญชี/ข้ามโดเมน → ให้เบราว์เซอร์จัดการเอง ไม่แตะ

  e.respondWith(
    fetch(req).then(function (res) {
      if (res && res.status === 200 && res.type === 'basic' && cacheable(url)) {
        var copy = res.clone();
        caches.open(CACHE).then(function (c) {
          c.put(req, copy);
          if (url.search) c.keys().then(function (ks) {   // เก็บแค่เวอร์ชันล่าสุดของไฟล์นั้น ไม่ให้แคชบวมทุก deploy
            ks.forEach(function (k) { var u = new URL(k.url); if (u.pathname === url.pathname && k.url !== req.url) c.delete(k); });
          });
        });
      }
      return res;
    }).catch(function () {
      return caches.match(req, { ignoreSearch: /^\?v=/.test(url.search) }).then(function (hit) {   // ออฟไลน์: ?v= ใหม่ยังไม่เคยแคช ใช้ตัวที่เก็บไว้ก่อน
        if (hit) return hit;
        if (nav) return caches.match(url.pathname === '/' ? '/' : OFFLINE).then(function (r) { return r || caches.match(OFFLINE); });
        return Response.error();
      });
    })
  );
});

/* ── แจ้งเตือนภัยใกล้ตัว (Web Push · core/push_alerts.py) ───────────────────────────────
   เซิร์ฟเวอร์ส่ง {title, body, url, tag} มาแบบเข้ารหัส · เปิดได้เฉพาะลิงก์ในเว็บเราเอง (กันลิงก์ข้ามโดเมน) */
self.addEventListener('push', function (e) {
  var d = {};
  try { d = e.data ? e.data.json() : {}; } catch (_) { d = {}; }
  var title = String(d.title || 'KING DIADEM').slice(0, 120);
  e.waitUntil(self.registration.showNotification(title, {
    body: String(d.body || '').slice(0, 300),
    tag: String(d.tag || 'kd-alert').slice(0, 120),
    dir: 'auto',                                     // อาหรับเขียนขวาไปซ้าย
    icon: '/static/icons/icon-192.png',
    badge: '/static/icons/favicon-48.png',
    data: { url: (typeof d.url === 'string' && d.url.charAt(0) === '/' && d.url.charAt(1) !== '/') ? d.url : '/nearby' }
  }));
});

self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  var target = new URL((e.notification.data && e.notification.data.url) || '/nearby', self.location.origin).href;
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (list) {
    for (var i = 0; i < list.length; i++) {
      if (list[i].url === target && 'focus' in list[i]) return list[i].focus();
    }
    return self.clients.openWindow(target);
  }));
});
