/* 3D-øvelser i appen: ett felles lerret flyttes til øvelseskortet som er synlig. Stillbildet vises til figuren er klar,
   og blir stående hvis telefonen ikke støtter WebGL2. Data: ex/3d/figur.bin og ex/3d/<slug>.bin. */
(function () {
  'use strict';
  var V = '?v=' + (window.COACH_3D_V || '1'), BASE = 'ex/3d/', mo = null, cv = null, vert = null, ex = null, s = 0, start = 0, last = 0, raf = 0, dra = null, vx = 0, stille = false, nr = 0, feilet = false, tapt = 0;
  var rolig = window.matchMedia ? matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  function lys() { return document.documentElement.hasAttribute('data-light'); }
  function tegn() { var f = stille ? (ex.th == null ? .35 : ex.th) : Coach3D.rytme(s, ex); mo.fase(f); mo.tegn(f); }
  /* Tegner nå, så bildet kan kopieres i samme øyeblikk («Tren nå» toner fra én øvelse til den neste). */
  window.COACH_TRE_TEGN = function () { if (vert && ex && mo) tegn(); };
  function gang(t) {
    raf = 0; if (!vert || !ex) return;
    if (!vert.isConnected) return slipp();
    var r = vert.getBoundingClientRect(), synlig = r.bottom > 0 && r.top < innerHeight && r.width > 0;
    if (synlig && !document.hidden) { var d = Math.min(.05, (t - last) / 1000 || 0), i = Math.max(0, Math.min(1, (t - start - 200) / 500)); d *= i * i; /* myk start fra stillbildet */ if (!stille) s += d; if (!dra && Math.abs(vx) > 1e-4) { mo.az += vx; vx *= .93; } if (!stille || dra || Math.abs(vx) > 1e-4) tegn(); }
    last = t; raf = requestAnimationFrame(gang);
  }
  /* Tida der bevegelsen går gjennom samme stilling som stillbildet, så figuren tar over akkurat der bildet er. */
  function stillTid(e) { var m = e.th == null ? .35 : e.th, i, b = 0, bd = 9; for (i = 0; i < 400; i++) { var v = Math.abs(Coach3D.rytme(i / 100, e) - m); if (v < bd - 1e-6) { bd = v; b = i / 100; } if (bd < .004) break; } return b; }
  function mal() { var r = Math.min(window.devicePixelRatio || 1, 2), w = Math.round(vert.clientWidth * r), h = Math.round(vert.clientHeight * r); if (w && h && (cv.width !== w || cv.height !== h)) { cv.width = w; cv.height = h; mo.D0 = null; } }
  function slipp() { nr++; if (raf) cancelAnimationFrame(raf); raf = 0; if (cv && cv.parentNode) cv.remove();
    /* Kortet kan fortsatt stå på siden (historikk åpnet oppå «Tren nå»): vis stillbildet, og la det få figuren tilbake etterpå. */
    if (vert) { vert.classList.remove('klar'); delete vert.dataset.paa; } vert = ex = null; }
  function lerret() {
    cv = document.createElement('canvas'); cv.className = 'trecv'; cv.setAttribute('aria-hidden', 'true');
    cv.addEventListener('pointerdown', function (e) { dra = { x: e.clientX, y: e.clientY }; vx = 0; try { cv.setPointerCapture(e.pointerId); } catch (x) { } if (vert) vert.classList.add('rort'); });
    cv.addEventListener('pointermove', function (e) { if (!dra || !mo) return; vx = -(e.clientX - dra.x) * .011; mo.az += vx; dra.x = e.clientX; });
    ['pointerup', 'pointercancel'].forEach(function (n) { cv.addEventListener(n, function () { dra = null; }); });
    cv.addEventListener('webglcontextlost', function (e) { e.preventDefault(); if (this !== cv) return; slipp(); mo = null; cv = null; igjen(); });
  }
  /* iPhone kan ta fra appen grafikken når den ligger i bakgrunnen. Lag en ny når appen er framme igjen (høyst fem ganger). */
  function igjen() { if (++tapt > 5) { feilet = true; return; } setTimeout(function () { if (!document.hidden) se(); }, 400); }
  document.addEventListener('visibilitychange', function () { if (!document.hidden) setTimeout(se, 100); });
  /* Å bygge motoren tar tid. Vent til arket eller siden den ligger i, har glidd ferdig (høyst 0,9 s), så glidningen ikke hakker. */
  function naarRo(k) { return new Promise(function (f) { var flate = k.closest('.sheet, .page'), n = 0; (function sjekk() { var g = flate && flate.getAnimations && flate.getAnimations().some(function (a) { return a.playState === 'running'; }); if (g && n++ < 15) setTimeout(sjekk, 60); else f(); })(); }); }
  function monter(k) {
    if (feilet || k === vert || !window.DecompressionStream || !window.Coach3D) return;
    slipp(); var meg = ++nr; vert = k; k.dataset.paa = '1';
    Promise.all([Coach3D.loadFig(BASE + 'figur.bin' + V), Coach3D.hent(BASE + k.dataset.tre + '.bin' + V)]).then(function (r) { return naarRo(k).then(function () { return r; }); }).then(function (r) {
      if (meg !== nr || !k.isConnected) return;
      if (!mo) { if (!cv) lerret(); try { mo = new Coach3D.Motor(cv); } catch (e) { cv = null; vert = null; igjen(); return; } }
      ex = r[1]; s = stillTid(ex); vx = 0; stille = rolig.matches; k.insertBefore(cv, k.firstChild); mal(); mo.tema({ lys: lys(), accent: '#ff7a2e' }); mo.D0 = null; mo.sett(ex); tegn(); k.classList.add('klar');
      var b = k.querySelector('.trepause'); if (b) b.setAttribute('aria-pressed', stille); last = start = performance.now(); if (!raf) raf = requestAnimationFrame(gang);
    }).catch(function () { if (meg === nr) vert = null; });
  }
  /* Er ikke stillbildet hentet ennå, tones det inn når det kommer. */
  function bildeInn(im) { im.dataset.ton = '1'; if (im.complete || rolig.matches || !im.animate) return; im.style.opacity = '0'; ['load', 'error'].forEach(function (n) { im.addEventListener(n, function () { im.style.opacity = ''; if (n === 'load' && !im.closest('.klar')) im.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, easing: 'ease-out' }); }, { once: true }); }); }
  function se() { document.querySelectorAll('.extre > img:not([data-ton])').forEach(bildeInn); document.querySelectorAll('.krp:not([data-paa])').forEach(kropp); var a = document.querySelectorAll('.extre'), k = a[a.length - 1]; if (k && !k.dataset.paa) monter(k); }
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.trepause, .tresnu'); if (!b || !vert || !vert.contains(b) || !ex) return;
    if (b.classList.contains('tresnu')) { var fra = mo.az, t0 = performance.now(), n = nr; (function r(t) { if (n !== nr) return; var q = Math.min(1, (t - t0) / 520), z = 1 - Math.pow(1 - q, 3); mo.az = fra + Math.PI * z; if (stille) tegn(); if (q < 1) requestAnimationFrame(r); })(t0); }
    else { stille = !stille; b.setAttribute('aria-pressed', stille); b.setAttribute('aria-label', stille ? 'Spill av' : 'Pause'); if (stille && ex) { mo.tegn(0); } }
  });
  addEventListener('resize', function () { if (vert && mo && ex) { mal(); if (stille) tegn(); } });
  /* ---------- Kroppskartet: figuren tegnes forfra og bakfra i ett bilde. Dra for å snu, trykk for å velge muskel. ---------- */
  var km = null, kc = null, kex = null, vri = 0;
  try { var pr = document.createElement('canvas').getContext('webgl2'), tp = pr && pr.getExtension('WEBGL_lose_context'); if (!pr || !window.DecompressionStream) window.COACH_3D_OK = false; if (tp) tp.loseContext(); } catch (e) { window.COACH_3D_OK = false; }
  function kroppMotor() {
    if (km) return; var c = document.createElement('canvas'); c.width = 200; c.height = 400; var m = new Coach3D.Motor(c, { hold: true }); m.sett(kex); m.kart = 1; kc = c; km = m;
    c.addEventListener('webglcontextlost', function (e) { e.preventDefault(); if (km === m) km = null; });
  }
  function kroppTegn(k) {
    kroppMotor();
    var c = k.querySelector('canvas'), r = Math.min(window.devicePixelRatio || 1, 2.5), w = Math.round(k.clientWidth * r), h = Math.round(k.clientHeight * r); if (!w || !h) return;
    if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
    var b = Math.round(w / 2); if (kc.width !== b || kc.height !== h) { kc.width = b; kc.height = h; km.D0 = null; }
    km.tema({ lys: lys(), accent: '#ff7a2e' }); km.gulv *= .3; km.farger(JSON.parse(k.dataset.krp)); km.fase(0);
    var x = c.getContext('2d'); x.clearRect(0, 0, w, h);
    [0, 1].forEach(function (i) { km.az = vri + i * Math.PI; km.el = .05; km.tegn(.35); x.drawImage(kc, i * b, 0); });
  }
  /* Stort bilde av én øvelse (brukes når du deler en økt). null = telefonen støtter ikke 3D. */
  window.COACH_OVELSEBILDE = function (slug, w, h) {
    if (window.COACH_3D_OK === false) return Promise.resolve(null);
    return Promise.all([Coach3D.loadFig(BASE + 'figur.bin' + V), Coach3D.hent(BASE + slug + '.bin' + V)]).then(function (r) {
      var c = document.createElement('canvas'); c.width = w; c.height = h; var m = new Coach3D.Motor(c, { hold: true }), f = r[1].th == null ? .35 : r[1].th, ut = document.createElement('canvas');
      m.tema({ lys: false, accent: '#ff7a2e' }); m.sett(r[1]); m.fase(f); m.tegn(f); ut.width = w; ut.height = h; ut.getContext('2d').drawImage(c, 0, 0);
      var gl = c.getContext('webgl2'), x = gl && gl.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); return ut;
    }).catch(function () { return null; });
  };
  function kropp(k) {
    k.dataset.paa = '1'; if (window.COACH_3D_OK === false) return;
    function klar() { try { if (!k.isConnected) return; kroppTegn(k); k.classList.add('klar'); } catch (e) { window.COACH_3D_OK = false; km = null; } }
    if (km && kex) { k.classList.add('straks'); klar(); }
    else Promise.all([Coach3D.loadFig(BASE + 'figur.bin' + V), kex || Coach3D.hent(BASE + 'kropp.bin' + V)]).then(function (r) { kex = r[1]; return naarRo(k); }).then(klar).catch(function () { });
    var p = null, flytt = 0, vent = 0;
    k.addEventListener('pointerdown', function (e) { p = { x: e.clientX, y: e.clientY }; flytt = 0; try { k.setPointerCapture(e.pointerId); } catch (x) { } });
    k.addEventListener('pointermove', function (e) { if (!p || !kex) return; var d = e.clientX - p.x; flytt += Math.abs(d) + Math.abs(e.clientY - p.y); p = { x: e.clientX, y: e.clientY }; if (flytt < 8) return; vri -= d * .012; if (!vent) vent = requestAnimationFrame(function () { vent = 0; try { if (k.isConnected) kroppTegn(k); } catch (x) { } }); });
    k.addEventListener('pointercancel', function () { p = null; });
    k.addEventListener('pointerup', function (e) {
      if (!p || !kex) return; p = null; if (flytt >= 8) return; try { kroppMotor(); } catch (x) { return; }
      var q = k.getBoundingClientRect(), x = (e.clientX - q.left) / q.width * 2, i = x >= 1 ? 1 : 0; km.az = vri + i * Math.PI; km.el = .05; km.fase(0); km.kamera();
      var g = km.plukk((x - i) * 2 - 1, 1 - (e.clientY - q.top) / q.height * 2), m = g && JSON.parse(k.dataset.grp)[g], b = m && k.querySelector('[data-m="' + m + '"]'); if (b) b.click();
    });
  }
  addEventListener('resize', function () { document.querySelectorAll('.krp.klar').forEach(function (k) { try { if (kex) kroppTegn(k); } catch (x) { } }); });
  /* Er kartet tegnet før, tegnes det nye i samme bilde som det settes inn. Før sto det tomt i ett bilde og blinket ved hver endring. */
  window.COACH_KROPP = function () { if (km && kex) document.querySelectorAll('.krp:not([data-paa])').forEach(kropp); };
  var vent = 0; new MutationObserver(function () { window.COACH_KROPP(); if (!vent) vent = requestAnimationFrame(function () { vent = 0; se(); }); }).observe(document.documentElement, { childList: true, subtree: true });
})();
