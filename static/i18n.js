/* KING DIADEM — สลับภาษาหน้าเว็บ (ไทย · English · 日本語)
 * แปลเฉพาะข้อความคงที่ของหน้า (เมนู ปุ่ม ช่องกรอก) ด้วยพจนานุกรม — คำตอบของ LYLA ตอบตามภาษาที่ผู้ใช้พิมพ์อยู่แล้ว
 * ไม่ส่งอะไรไปเซิร์ฟเวอร์ · จำภาษาที่เลือกไว้ในเครื่อง (ถ้าเบราว์เซอร์ไม่ให้เก็บ ก็ใช้ภาษาตามเครื่องแทน) */
(function () {
  'use strict';
  // ไทย → [English, 日本語] อยู่ที่ static/i18n/base.js — โหลดเฉพาะตอนเลือกภาษาอื่น (หน้าเขียนเป็นไทยอยู่แล้ว คนไทยไม่ต้องโหลด)
  var D = window.KD_I18N_BASE || {};
  // ภาษาเพิ่ม (จีน เกาหลี สเปน) อยู่ใน static/i18n/<lang>.js — โหลดเฉพาะตอนเลือก คนที่ไม่ได้เลือกไม่ต้องโหลดเพิ่ม
  // ตรงกับ 6 ภาษาที่ระบบตอบได้เต็มตอนไม่มี AI (ไทย อังกฤษ จีน ญี่ปุ่น เกาหลี สเปน) · ข้อความไหนยังไม่มีในชุดภาษา ใช้อังกฤษแทน
  // 54 ภาษาที่ระบบตอบแชทได้ (core/world_replies · asia_replies) — ทั้งเว็บแปลครบ 10 ภาษา (FULL ★) · หน้าแรกแปลครบทุกภาษา (static/i18n/<รหัส>.js) ส่วนอื่นที่ยังไม่แปลใช้อังกฤษ แชทตอบเป็นภาษานั้นเสมอ
  var NAMES = {th: ["ไทย", "Thai"], en: ["English (US)", "English (US)"], "en-GB": ["English (UK)", "English (UK)"], ja: ["日本語", "Japanese"], zh: ["简体中文", "Chinese (Simplified)"], "zh-TW": ["繁體中文（台灣）", "Chinese (Traditional, Taiwan)"], "zh-HK": ["繁體中文（香港）", "Chinese (Traditional, Hong Kong)"], ko: ["한국어", "Korean"], es: ["Español", "Spanish"], vi: ["Tiếng Việt", "Vietnamese"], fr: ["Français", "French"], de: ["Deutsch", "German"], pt: ["Português", "Portuguese"], it: ["Italiano", "Italian"], nl: ["Nederlands", "Dutch"], ru: ["Русский", "Russian"], uk: ["Українська", "Ukrainian"], pl: ["Polski", "Polish"], tr: ["Türkçe", "Turkish"], ar: ["العربية", "Arabic"], he: ["עברית", "Hebrew"], fa: ["فارسی", "Persian"], ur: ["اردو", "Urdu"], hi: ["हिन्दी", "Hindi"], bn: ["বাংলা", "Bengali"], ne: ["नेपाली", "Nepali"], si: ["සිංහල", "Sinhala"], ta: ["தமிழ்", "Tamil"], my: ["မြန်မာ", "Burmese"], km: ["ខ្មែរ", "Khmer"], lo: ["ລາວ", "Lao"], id: ["Bahasa Indonesia", "Indonesian"], ms: ["Bahasa Melayu", "Malay"], tl: ["Filipino", "Filipino"], mn: ["Монгол", "Mongolian"], kk: ["Қазақша", "Kazakh"], uz: ["Oʻzbekcha", "Uzbek"], ka: ["ქართული", "Georgian"], hy: ["Հայերեն", "Armenian"], el: ["Ελληνικά", "Greek"], bg: ["Български", "Bulgarian"], sh: ["Srpskohrvatski", "Serbo-Croatian"], cs: ["Čeština", "Czech"], sk: ["Slovenčina", "Slovak"], hu: ["Magyar", "Hungarian"], ro: ["Română", "Romanian"], sv: ["Svenska", "Swedish"], no: ["Norsk", "Norwegian"], da: ["Dansk", "Danish"], fi: ["Suomi", "Finnish"], sw: ["Kiswahili", "Swahili"], am: ["አማርኛ", "Amharic"], ha: ["Hausa", "Hausa"], yo: ["Yorùbá", "Yoruba"], zu: ["isiZulu", "Zulu"], af: ["Afrikaans", "Afrikaans"], so: ["Soomaali", "Somali"]};
  // ชื่อภาษาไทย (ใช้ค้นหา — คนไทยพิมพ์หรือพูดว่า "ญี่ปุ่น" ไม่ใช่ "Japanese")
  var TH_NAME = {"th": "ไทย", "en": "อังกฤษ อเมริกา สหรัฐ", "en-GB": "อังกฤษ สหราชอาณาจักร บริติช", "ja": "ญี่ปุ่น", "zh": "จีน ตัวย่อ แผ่นดินใหญ่", "zh-TW": "จีน ตัวเต็ม ไต้หวัน", "zh-HK": "จีน ตัวเต็ม ฮ่องกง มาเก๊า กวางตุ้ง", "ko": "เกาหลี", "es": "สเปน", "vi": "เวียดนาม", "fr": "ฝรั่งเศส", "de": "เยอรมัน", "pt": "โปรตุเกส", "it": "อิตาลี", "nl": "ดัตช์ ฮอลันดา", "ru": "รัสเซีย", "uk": "ยูเครน", "pl": "โปแลนด์", "tr": "ตุรกี", "ar": "อาหรับ", "he": "ฮีบรู อิสราเอล", "fa": "เปอร์เซีย อิหร่าน", "ur": "อูรดู ปากีสถาน", "hi": "ฮินดี อินเดีย", "bn": "เบงกาลี บังกลาเทศ", "ne": "เนปาล", "si": "สิงหล ศรีลังกา", "ta": "ทมิฬ", "my": "พม่า เมียนมา", "km": "เขมร กัมพูชา", "lo": "ลาว", "id": "อินโดนีเซีย", "ms": "มาเลย์ มาเลเซีย", "tl": "ฟิลิปปินส์ ตากาล็อก", "mn": "มองโกเลีย", "kk": "คาซัค", "uz": "อุซเบก", "ka": "จอร์เจีย", "hy": "อาร์เมเนีย", "el": "กรีก", "bg": "บัลแกเรีย", "sh": "เซอร์เบีย โครเอเชีย บอสเนีย", "cs": "เช็ก", "sk": "สโลวัก", "hu": "ฮังการี", "ro": "โรมาเนีย", "sv": "สวีเดน", "no": "นอร์เวย์", "da": "เดนมาร์ก", "fi": "ฟินแลนด์", "sw": "สวาฮีลี", "am": "อัมฮาริก เอธิโอเปีย", "ha": "เฮาซา", "yo": "โยรูบา", "zu": "ซูลู", "af": "แอฟริคานส์", "so": "โซมาลี"};
  // รหัสโทรของประเทศที่ใช้ภาษานั้นเป็นหลัก — พิมพ์ "+66" ในช่องค้นหาก็เจอไทย (เจ้าของโปรเจกต์: "ไทย+66")
  // ที่มา: en.wikipedia.org/wiki/List_of_country_calling_codes (+90 +91 +92 จากหน้า Telephone numbers in Turkey/India/Pakistan)
  var CC = {"th": "66", "en": "1", "en-GB": "44 353 61 64", "ja": "81", "zh": "86 65", "zh-TW": "886", "zh-HK": "852 853", "ko": "82", "es": "34 52 54 57 56 51", "vi": "84", "fr": "33 32 41", "de": "49 43 41", "pt": "351 55", "it": "39", "nl": "31 32", "ru": "7", "uk": "380", "pl": "48", "tr": "90", "ar": "966 20 971", "he": "972", "fa": "98 93", "ur": "92", "hi": "91", "bn": "880", "ne": "977", "si": "94", "ta": "91 94 65", "my": "95", "km": "855", "lo": "856", "id": "62", "ms": "60", "tl": "63", "mn": "976", "kk": "7", "uz": "998", "ka": "995", "hy": "374", "el": "30 357", "bg": "359", "sh": "381 385 387 382", "cs": "420", "sk": "421", "hu": "36", "ro": "40 373", "sv": "46", "no": "47", "da": "45", "fi": "358", "sw": "254 255", "am": "251", "ha": "234 227", "yo": "234", "zu": "27", "af": "27", "so": "252"};
  var FULL = ['th', 'en', 'en-GB', 'ja', 'zh', 'zh-TW', 'zh-HK', 'ko', 'es', 'vi'];
  // ชื่อภาษาจากเครื่องที่ต่างจากรหัสของเรา ("nb" นอร์เวย์ · "fil" ฟิลิปปินส์ · "sr/hr/bs" เซอร์โบ-โครเอเชีย · "iw" ฮีบรูรุ่นเก่า)
  var ALIAS = { nb: 'no', nn: 'no', fil: 'tl', sr: 'sh', hr: 'sh', bs: 'sh', iw: 'he', 'in': 'id', zsm: 'ms' };
  var BOT = /googlebot|google-inspectiontool|bingbot|yandexbot|baiduspider|duckduckbot|applebot|yeti\/|slurp|seznambot|petalbot/i;   // ชื่อเครื่องมือค้นหาตรงตัว (Yeti = Naver) · ไม่ใช้คำกว้างอย่าง "bot" เพราะมือถือยี่ห้อ Cubot ก็มีคำนี้
  var LANGS = Object.keys(NAMES), KEY = 'kd_lang', ATTRS = ['title', 'placeholder', 'aria-label', 'alt'];
  // ทุกภาษายกเว้น ไทย อังกฤษ(US) ญี่ปุ่น (อยู่ใน base.js) มีชุดของตัวเองใน static/i18n/<รหัส>.js — โหลดเฉพาะตอนเลือก
  var PACKS_LANGS = LANGS.filter(function (c) { return ['th', 'en', 'ja'].indexOf(c) < 0; });
  // ข้อความที่ชุดภาษายังไม่มี ใช้ภาษาใกล้ที่สุดก่อนอังกฤษ — จีนตัวเต็มฮ่องกง → ไต้หวัน → ตัวย่อ · อังกฤษ UK → US
  var FB = { 'zh-HK': 'zh-TW', 'zh-TW': 'zh', 'en-GB': 'en' };
  var PACK = window.KD_I18N_PACKS = window.KD_I18N_PACKS || {};
  var REV = {};                                 // ข้อความที่แปลแล้ว → ไทย (สลับกลับได้โดยไม่ต้องโหลดหน้าใหม่)
  function learnBase() { D = window.KD_I18N_BASE || D; Object.keys(D).forEach(function (th) { REV[D[th][0]] = th; REV[D[th][1]] = th; }); Object.keys(PACK).forEach(learn); }
  learnBase();
  function learn(lang) { var P = PACK[lang] || {}; Object.keys(P).forEach(function (th) { if (D[th]) REV[P[th]] = th; }); }

  function pick() {
    // ลิงก์ภาษาจากเครื่องมือค้นหา (/?lang=en) มาก่อนเสมอ — core/seo_langs.py ใส่ชื่อเรื่องภาษานั้นไว้แล้ว
    try { var q = canon(new URLSearchParams(location.search).get('lang')); if (q) return q; } catch (e) {}
    // เครื่องมือค้นหาเปิดหน้าด้วยเครื่องที่ตั้งเป็นอังกฤษ — ถ้าสลับตามภาษาเครื่อง หน้า "/" (ไทย) จะกลายเป็นอังกฤษ
    // ซ้ำกับ /?lang=en แล้ว Google เก็บไว้หน้าเดียว · ให้เห็นภาษาที่เซิร์ฟเวอร์ประกาศไว้ใน <html lang> (คนจริงยังสลับตามเครื่องเหมือนเดิม)
    try { if (BOT.test(navigator.userAgent || '')) { var h = document.documentElement.lang; return LANGS.indexOf(h) >= 0 ? h : 'th'; } } catch (e) {}
    try { var s = localStorage.getItem(KEY); if (LANGS.indexOf(s) >= 0) return s; } catch (e) {}
    var n = String((navigator.languages && navigator.languages[0]) || navigator.language || 'th').toLowerCase().replace(/_/g, '-'), base = n.split('-')[0];
    // ภาษาตามภูมิภาค: จีนตัวเต็ม (ไต้หวัน / ฮ่องกง มาเก๊า) · อังกฤษแบบบริติช (UK ไอร์แลนด์ ออสเตรเลีย นิวซีแลนด์)
    if (base === 'zh') return /-(hk|mo)\b/.test(n) ? 'zh-HK' : /-(tw|hant)\b/.test(n) ? 'zh-TW' : 'zh';
    if (base === 'en') return /-(gb|uk|ie|au|nz)\b/.test(n) ? 'en-GB' : 'en';
    if (ALIAS[base]) return ALIAS[base];
    if (LANGS.indexOf(base) >= 0) return base;
    return 'en';
  }
  // รหัสจากลิงก์ไม่สนตัวพิมพ์ใหญ่เล็ก (?lang=zh-tw = zh-TW)
  function canon(q) { q = String(q || '').toLowerCase(); for (var i = 0; i < LANGS.length; i++) if (LANGS[i].toLowerCase() === q) return LANGS[i]; return null; }
  function packOf(lang, th) { for (var l = lang; l; l = FB[l]) if (PACK[l] && PACK[l][th]) return PACK[l][th]; return null; }
  function tr(s, lang) {
    var key = s.trim(), th = D[key] ? key : REV[key];
    if (!th) return null;
    var out = lang === 'th' ? th : lang === 'ja' ? D[th][1] : packOf(lang, th) || D[th][0];
    return out === key ? null : s.replace(key, out);
  }
  var loading = {}, tried = {};
  function fetchJs(lang, done) {               // lang = 'base' (อังกฤษ+ญี่ปุ่น) หรือชุดภาษาเพิ่ม
    if (tried[lang]) { done(); return; }
    if (loading[lang]) { loading[lang].push(done); return; }
    loading[lang] = [done];
    var sc = document.createElement('script');
    var base = SRC || '/static/i18n.js';
    sc.src = base.replace(/i18n\.js.*$/, 'i18n/' + lang + '.js');
    sc.onload = sc.onerror = function () { tried[lang] = true; if (lang === 'base') learnBase(); else learn(lang); var q = loading[lang]; loading[lang] = null; q.forEach(function (f) { f(); }); };
    document.head.appendChild(sc);
  }
  function need(lang) { var out = []; for (var l = lang; l; l = FB[l]) if (PACKS_LANGS.indexOf(l) >= 0 && !PACK[l] && !tried[l]) out.push(l); return out; }   // ชุดภาษานี้ + ภาษาสำรอง
  function ready(lang) { return lang === 'th' || ((tried.base || window.KD_I18N_BASE) && !need(lang).length); }
  function load(lang, done) {
    if (!(tried.base || window.KD_I18N_BASE)) { fetchJs('base', function () { load(lang, done); }); return; }
    var miss = need(lang);
    if (miss.length) { fetchJs(miss[0], function () { load(lang, done); }); return; }
    done();
  }
  function apply(root, lang) {
    if (!root || root.nodeType !== 1) return;
    if (root.closest && root.closest('script,style,.m,.bubble,#sim-out,[data-i18n-skip]')) return;   // ไม่แตะข้อความแชท
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        var p = n.parentNode;
        return p && p.closest && p.closest('script,style,.m,.bubble,#sim-out,[data-i18n-skip]') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT;
      }
    });
    var n, todo = [];
    while ((n = w.nextNode())) todo.push(n);
    todo.forEach(function (t) { var v = tr(t.nodeValue, lang); if (v !== null) t.nodeValue = v; });
    [root].concat([].slice.call(root.querySelectorAll('[' + ATTRS.join('],[') + ']'))).forEach(function (el) {
      ATTRS.forEach(function (a) { if (el.hasAttribute && el.hasAttribute(a)) { var v = tr(el.getAttribute(a), lang); if (v !== null) el.setAttribute(a, v); } });
    });
  }
  var current = pick(), drawn = 'th', SRC = document.currentScript && document.currentScript.src;
  function set(lang) {
    if (LANGS.indexOf(lang) < 0) return;
    if (!ready(lang)) { load(lang, function () { set(lang); }); return; }
    current = lang;
    try { localStorage.setItem(KEY, lang); } catch (e) {}
    document.documentElement.lang = lang;
    apply(document.body, lang);
    var sel = document.getElementById('lang-pick');
    if (sel) { if (sel.tagName === 'SELECT') sel.value = lang; else (sel.querySelector('#lang-name') || sel).textContent = (NAMES[lang] || [lang])[0]; }   // ไอคอนลูกโลกอยู่ใน HTML ของปุ่ม เปลี่ยนแค่ชื่อภาษา
    // หน้าเขียนเป็นไทยไว้ก่อน — ภาษาเปลี่ยนจากที่วาดไว้เมื่อไร บอกหน้าให้วาดส่วนที่สคริปต์ประกอบเองใหม่ (ตัวเลข ชื่อ ข้อความในแชท)
    if (lang !== drawn) { drawn = lang; try { document.dispatchEvent(new CustomEvent('kd:lang', { detail: lang })); } catch (e) {} }
  }
  // ── ตัวเลือก 54 ภาษา: ปุ่มเดียว "ไทย" → แผ่นรายชื่อที่มีช่องค้นหา (เดิมเป็นกล่องเลือก 7 ภาษาที่เจ้าของโปรเจกต์ว่ารก) ──
  var sheet = null;
  function openSheet(btn) {
    if (!sheet) {
      sheet = document.createElement('div'); sheet.id = 'lang-sheet'; sheet.setAttribute('role', 'dialog'); sheet.setAttribute('aria-label', 'Language');
      sheet.setAttribute('data-i18n-skip', '');
      var q = document.createElement('input'); q.type = 'search'; q.placeholder = 'ค้นหาภาษา หรือ +66 · Search language or +1'; q.setAttribute('aria-label', 'Search language');
      var ul = document.createElement('ul'); ul.setAttribute('role', 'listbox');
      var note = document.createElement('p'); note.className = 'lang-note';
      note.textContent = '★ เมนูแปลครบ · ทุกภาษา LYLA ตอบเป็นภาษาของคุณ — ★ full menus · LYLA replies in every language';
      LANGS.forEach(function (c) {
        var li = document.createElement('li'); li.setAttribute('role', 'option'); li.dataset.lang = c;
        li.dataset.q = (c + ' ' + NAMES[c][0] + ' ' + NAMES[c][1] + ' ' + (TH_NAME[c] || '') + ' ' + String(CC[c] || '').replace(/(\d+)/g, '+$1')).toLowerCase();
        var a = document.createElement('span'); a.textContent = NAMES[c][0]; a.setAttribute('lang', c);
        var b = document.createElement('small'); b.textContent = (FULL.indexOf(c) >= 0 ? '★ ' : '') + NAMES[c][1] + (CC[c] ? ' · +' + CC[c].split(' ')[0] : '');
        li.appendChild(a); li.appendChild(b);
        li.addEventListener('click', function () { set(c); close(); });
        ul.appendChild(li);
      });
      q.addEventListener('input', function () {
        var f = q.value.trim().toLowerCase();
        [].forEach.call(ul.children, function (li) { li.hidden = !!f && li.dataset.q.indexOf(f) < 0; });
      });
      q.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') close();
        if (e.key === 'Enter') { var first = [].filter.call(ul.children, function (li) { return !li.hidden; })[0]; if (first) first.click(); }
      });
      // พูดชื่อภาษาแทนการพิมพ์ ("ญี่ปุ่น" "Spanish") — เหลือภาษาเดียวเลือกให้เลย · เบราว์เซอร์ที่ไม่รองรับไม่เห็นปุ่ม
      var SR = window.SpeechRecognition || window.webkitSpeechRecognition, row = document.createElement('div'); row.className = 'lang-row';
      row.appendChild(q);
      if (SR) {
        var mic = document.createElement('button'); mic.type = 'button'; mic.className = 'lang-mic'; mic.innerHTML = '<svg class="kd-i" width="20" height="20" aria-hidden="true"><use href="/static/icons/kd.svg#mic"/></svg>';
        mic.setAttribute('aria-label', 'พูดชื่อภาษา · Say a language');
        mic.addEventListener('click', function () {
          var r = new SR(); r.lang = current === 'th' ? 'th-TH' : (navigator.language || 'en-US'); r.interimResults = false; r.maxAlternatives = 3;
          mic.classList.add('on'); q.placeholder = current === 'th' ? 'กำลังฟัง… พูดชื่อภาษาได้เลย' : 'Listening… say a language';
          r.onresult = function (e) {
            var alts = [].map.call(e.results[0], function (a) { return a.transcript.trim(); });
            for (var i = 0; i < alts.length; i++) {
              q.value = alts[i].replace(/^ภาษา\s*/, ''); q.dispatchEvent(new Event('input'));
              var left = [].filter.call(ul.children, function (li) { return !li.hidden; });
              if (left.length === 1) { left[0].click(); return; }
              if (left.length) return;
            }
          };
          r.onend = r.onerror = function () { mic.classList.remove('on'); q.placeholder = 'ค้นหาภาษา หรือ +66 · Search language or +1'; };
          try { r.start(); } catch (e) { mic.classList.remove('on'); }
        });
        row.appendChild(mic);
        mic.title = 'เบราว์เซอร์บางตัวส่งเสียงไปแปลงเป็นข้อความที่เซิร์ฟเวอร์ของผู้ผลิต · Some browsers send audio to their own servers';
        note.textContent += ' · เมื่อใช้ไมค์ เสียงอาจถูกส่งไปที่ผู้ผลิตเบราว์เซอร์';
      }
      sheet.appendChild(row); sheet.appendChild(ul); sheet.appendChild(note);
      document.body.appendChild(sheet);
      document.addEventListener('click', function (e) { if (sheet.classList.contains('on') && !e.target.closest('#lang-sheet,#lang-pick')) close(); });
    }
    [].forEach.call(sheet.querySelectorAll('li'), function (li) { li.setAttribute('aria-selected', li.dataset.lang === current ? 'true' : 'false'); li.hidden = false; });
    sheet.querySelector('input').value = '';
    sheet.classList.add('on'); btn.setAttribute('aria-expanded', 'true');
    setTimeout(function () { sheet.querySelector('input').focus(); var cur = sheet.querySelector('[aria-selected=true]'); if (cur) cur.scrollIntoView({ block: 'center' }); }, 30);
  }
  function close() { if (!sheet) return; sheet.classList.remove('on'); var b = document.getElementById('lang-pick'); if (b) { b.setAttribute('aria-expanded', 'false'); b.focus(); } }

  window.KD_I18N = { set: set, names: NAMES, get: function () { return current; }, t: function (s) { return tr(s, current) || s; } };
  Object.defineProperty(window.KD_I18N, 'dict', { get: function () { return D; } });

  function boot() {
    var sel = document.getElementById('lang-pick');
    if (sel && sel.tagName === 'SELECT') sel.addEventListener('change', function () { set(sel.value); });
    else if (sel) sel.addEventListener('click', function () { if (sheet && sheet.classList.contains('on')) close(); else openSheet(sel); });
    // ส่วนที่สคริปต์เพิ่มทีหลัง (เมนู ป๊อปอัป) ก็แปลด้วย — ต้องเฝ้าก่อน set() เพราะ set() สั่งหน้าวาดใหม่ทันที
    if (window.MutationObserver) new MutationObserver(function (ms) {
      if (current === 'th') return;
      ms.forEach(function (m) { [].forEach.call(m.addedNodes, function (x) { apply(x.nodeType === 1 ? x : x.parentNode, current); }); });
    }).observe(document.body, { childList: true, subtree: true });
    set(current);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
