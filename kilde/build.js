// Setter sammen to versjoner av appen av de samme kildefilene:
//  1) dist/pt-appen.html  – Claude-artefakten (database og AI via Claude)
//  2) dist/web/           – egen app (Supabase-database og innlogging, ingen AI), klar for GitHub Pages
const fs = require('fs');
require('./tools-mkrest.js');
const path = require('path');
const les = (f) => fs.readFileSync(path.join(__dirname, 'src', f), 'utf8');
// app.js er én lukking; nytt.js (Tren nå, programmer, bibliotek, deling), mat.js, kilder.js og ios.js (iPhone-appen) settes inn på merkene.
// policy.js: kontaktadresse og ansvarlig hentes fra web.config.json (ett sted å fylle inn).
const KONF = JSON.parse(fs.readFileSync(path.join(__dirname, 'web.config.json'), 'utf8'));
const trygg = (t) => String(t || '').trim().replace(/[&<>"'\\]/g, (c) => '&#' + c.charCodeAt(0) + ';');
const kontakt = () => { const e = trygg(KONF.kontaktEpost); return e ? '<a data-contact href="mailto:' + e + '">' + e + '</a>' : '<span data-contact="mangler">Kontaktadressen er ikke lagt inn ennå.</span>'; };
const ansvarlig = () => { const a = trygg(KONF.ansvarlig); return a ? a + ' er behandlingsansvarlig for opplysningene.' : '<span data-ansvarlig="mangler">Navn på ansvarlig er ikke lagt inn ennå.</span>'; };
if (!KONF.kontaktEpost || !KONF.ansvarlig) console.warn('NB: fyll inn "kontaktEpost" og "ansvarlig" i web.config.json før Coach sendes til App Store.');
const src = (f) => f === 'app.js' ? les(f).replace('/*@@NYTT@@*/', () => les('nytt.js') + les('mat.js') + les('kilder.js')).replace('/*@@MYKT@@*/', () => les('mykt.js')).replace('/*@@IOS@@*/', () => les('ios.js')) : f === 'policy.js' ? les(f).replace(/@@KONTAKT@@/g, kontakt).replace(/@@ANSVARLIG@@/g, ansvarlig) : les(f);
const out = (...p) => path.join(__dirname, 'dist', ...p);

const artifact = `<title>Coach</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>
${src('styles.css')}
${['polish-color.css','polish-layout.css','polish-motion.css','polish-detail.css','emil-native.css','emil-motion.css','emil-gesture.css','emil-breakui.css','emil-shift.css','emil-opps.css','ecc-design.css','ecc-a11y.css','fix-snow.css','fix-weight.css','fix-food.css','fix-onboard.css','fix-workout.css','fix-clarity.css','fix-tre.css','perf-bg.css','perf-press.css','perf-tabs.css','perf-settings.css','perf-stabil.css','fix-stabil.css','stabil-trykk.css','nytt.css','fix-tilgj.css','fix-start.css','fix-faner.css','fix-ark.css','fix-innhold.css'].map(function (f) { return fs.existsSync(path.join(__dirname, 'src', f)) ? src(f) : ''; }).join('\n')}
</style>
<div id="root"></div>
<script>
${src('logo.js')}
</script>
<script>
${src('policy.js')}
</script>
<script>
${src('exercises-db.js')}
</script>
<script>
${src('exercises-art.js')}
</script>
<script>
${src('exercises.js')}
</script>
<script>
${src('restaurants.js')}
</script>
<script>
${src('body.js')}
</script>
<script>
${src('engine.js')}
</script>
<script>
${src('core.js')}
</script>
<script>
${src('import-csv.js')}
</script>
<script>
${src('app.js')}
</script>
`;
fs.mkdirSync(out(), { recursive: true });
fs.writeFileSync(out('pt-appen.html'), artifact);
// Samme side med dokumentskall, klar til å publiseres som artefakt fra fil.
fs.mkdirSync(out('artifact'), { recursive: true });
fs.writeFileSync(out('artifact', 'index.html'), '<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}html{scroll-padding-top:env(safe-area-inset-top,0px)}body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:#fff;color:#000}img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style></head><body>\n' + artifact + '</body></html>\n');
console.log('dist/pt-appen.html', (artifact.length / 1024).toFixed(1) + ' KB');

// Egen app. Nøkkelen er Supabase sin offentlige «anon»-nøkkel: den er laget for å ligge i nettleseren,
// og tilgangen styres av radreglene i databasen (hver bruker ser bare sine egne rader).
const BUILD = String(Date.now());
// Samler alle små øvelsestegninger (ex/**/*t.webp i roten av repoet) i én fil: første linje er JSON {navn:[start,lengde]}, resten er bildene.
// Filnavnet følger innholdet, og gamle samlefiler fjernes. Husk å ta med ex/ når nye tegninger publiseres.
function thumbPack() {
  const ex = path.join(__dirname, '..', 'ex');
  if (!fs.existsSync(ex)) return null;
  const list = fs.readdirSync(ex, { recursive: true }).map(String).map(f => f.split(path.sep).join('/')).filter(f => f.endsWith('t.webp')).sort();
  const idx = {}, parts = []; let off = 0;
  for (const f of list) { const b = fs.readFileSync(path.join(ex, f)); idx[f.slice(0, -6)] = [off, b.length]; off += b.length; parts.push(b); }
  const buf = Buffer.concat([Buffer.from(JSON.stringify(idx) + '\n'), ...parts]);
  const name = 'smaa-' + require('crypto').createHash('sha256').update(buf).digest('hex').slice(0, 10) + '.bin';
  if (!fs.existsSync(path.join(ex, name))) {
    fs.readdirSync(ex).filter(f => /^smaa-.*\.bin$/.test(f)).forEach(f => fs.unlinkSync(path.join(ex, f)));
    fs.writeFileSync(path.join(ex, name), buf);
  }
  return name;
}
// Versjonen av 3D-øvelsene (lages av tre-d/eksport.py). Tom = appen viser bare stillbilder.
function treV() { try { return JSON.parse(fs.readFileSync(path.join(__dirname, 'src', 'tre.json'), 'utf8')).v; } catch (e) { return ''; } }
const cfg = KONF;
// Designene med egen skrift. Skriften hentes helt først i siden, så teksten ikke skifter skrift etter at den er vist.
function temaSkrift() { return fs.readdirSync(path.join(__dirname, 'vendor', 'fonts')).filter((f) => f.endsWith('.css')).map((f) => f.slice(0, -4)).sort(); }
const web = `<!doctype html>
<html lang="nb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,minimum-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<title>Coach</title>
<meta name="description" content="Coach er en personlig app for matlogg, styrketrening og fremgang. Logg mat og økter, få anbefalt vekt og repetisjoner, og se musklene og kroppsvekten utvikle seg.">
<link rel="canonical" href="https://andha123.github.io/Coach/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Coach">
<meta property="og:title" content="Coach – mat, trening og fremgang på ett sted">
<meta property="og:description" content="Logg mat og styrkeøkter, få anbefalt vekt og repetisjoner, og se fremgangen din uke for uke.">
<meta property="og:url" content="https://andha123.github.io/Coach/">
<meta property="og:image" content="https://andha123.github.io/Coach/preview.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Coach-appen på en telefon med dagens kalorier og protein, ved siden av logoen og teksten «Mat, trening og fremgang på ett sted».">
<meta property="og:locale" content="nb_NO">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Coach – mat, trening og fremgang på ett sted">
<meta name="twitter:description" content="Logg mat og styrkeøkter, få anbefalt vekt og repetisjoner, og se fremgangen din uke for uke.">
<meta name="twitter:image" content="https://andha123.github.io/Coach/preview.png">
<meta name="theme-color" content="#120e0b">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black">
<meta name="apple-mobile-web-app-title" content="Coach">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">
<script>if (navigator.standalone === true || (window.matchMedia && matchMedia('(display-mode: standalone)').matches)) document.documentElement.classList.add('standalone');</script>
<script>try { var th = localStorage.getItem('coach.theme'); if (th) { document.documentElement.setAttribute('data-theme', th); var bgs = { gym: '#0d0b08', armor: '#0c0507', steel: '#0c0e10', neon: '#0a0614', forest: '#0a100c', arctic: '#07101a', light: '#f3eee8', lava: '#0a0504', army: '#11130c', retro: '#0d0221', ocean: '#03121c', mono: '#000000', marble: '#f2efe9', paper: '#f6f1e3' }; if (bgs[th]) document.documentElement.style.background = bgs[th]; var shp = { gym: 'sharp', armor: 'sharp', steel: 'square', lava: 'sharp', army: 'square', retro: 'sharp', ocean: 'round', forest: 'round', mono: 'sharp', marble: 'sharp' }; if (shp[th]) document.documentElement.setAttribute('data-shape', shp[th]); if ({ army: 1, mono: 1, marble: 1, paper: 1 }[th]) document.documentElement.setAttribute('data-surface', 'flat'); if ({ light: 1, marble: 1, paper: 1 }[th]) document.documentElement.setAttribute('data-light', '1'); if (bgs[th]) document.querySelector('meta[name="theme-color"]').setAttribute('content', bgs[th]); } } catch (e) {}</script>
<script>try { (function (id) { if (${JSON.stringify(temaSkrift())}.indexOf(id) < 0) return; var l = document.createElement('link'); l.id = 'thfont-' + id; l.rel = 'stylesheet'; l.href = 'fonts/' + id + '.css'; l.onload = function () { document.fonts.forEach(function (f) { if (/U\\+0+-/.test(f.unicodeRange)) f.load().catch(function () {}); }); }; document.head.appendChild(l); })(localStorage.getItem('coach.theme')); } catch (e) {}</script>
<style>
html { height: 100%; background: #120e0b; overflow: hidden; overscroll-behavior: none; }
body { margin: 0; height: 100%; min-height: 100dvh; overflow: hidden; overscroll-behavior: none; }
/* Hele skjermen, også under statuslinjen og hjem-streken på iPhone */
#root { position: fixed; inset: 0; box-sizing: border-box; padding-top: env(safe-area-inset-top, 0px); }
/* Som app på hjemskjermen. Statuslinjen er nå heldekkende («black»): da går visningen helt ned på iOS 26 (WebKit bug 301108).
   Apper som ble lagt til med gammel innstilling, får i tillegg en litt høyere side, som får iOS til å bruke hele høyden. */
html.standalone, html.standalone body { background: #120e0b; }
@media (display-mode: standalone) { html { min-height: min(100lvh, calc(100% + env(safe-area-inset-top, 0px))); } }
[hidden] { display: none !important; }
${src('styles.css')}
${['polish-color.css','polish-layout.css','polish-motion.css','polish-detail.css','emil-native.css','emil-motion.css','emil-gesture.css','emil-breakui.css','emil-shift.css','emil-opps.css','ecc-design.css','ecc-a11y.css','fix-snow.css','fix-weight.css','fix-food.css','fix-onboard.css','fix-workout.css','fix-clarity.css','fix-tre.css','perf-bg.css','perf-press.css','perf-tabs.css','perf-settings.css','perf-stabil.css','fix-stabil.css','stabil-trykk.css','nytt.css','fix-tilgj.css','fix-start.css','fix-faner.css','fix-ark.css','fix-innhold.css'].map(function (f) { return fs.existsSync(path.join(__dirname, 'src', f)) ? src(f) : ''; }).join('\n')}
</style>
</head>
<body>
<script>/* Alt i appen er skjult til den er ferdig tegnet, og kommer så mykt fram (inn() i app.js). I iPhone-appen dekkes det første bildet av en kopi av oppstartsskjermen. */
(function () { var d = document.documentElement; d.classList.add('oppst'); window.COACH_OPPST = setTimeout(function () { d.classList.remove('oppst'); }, 8000);
  var c = window.Capacitor; if (!(c && c.isNativePlatform && c.isNativePlatform())) return;
  var s = document.createElement('div'); s.className = 'splash nat'; s.innerHTML = '<div class="splogo"></div>'; document.body.appendChild(s); })();</script>
<div id="root"></div>
<script src="lib/supabase.js" integrity="sha384-BWcjm9OdFth9TbhCxZPdm+gAOUMAzQy9nmTs12ioXdCcbVnJaPMn+fMUoQCLt60R"></script>
<script>window.COACH_CONFIG = ${JSON.stringify({ url: cfg.supabaseUrl, key: cfg.supabaseAnonKey })}; window.COACH_BUILD = '${BUILD}'; window.COACH_LIB = true; window.COACH_THUMBS = ${JSON.stringify(thumbPack())}; window.COACH_3D_V = ${JSON.stringify(treV())};</script>
<script>
${src('logo.js')}
</script>
<script>
${src('standalone.js')}
</script>
<script>
${src('policy.js')}
</script>
<script>
${src('exercises-db.js')}
</script>
<script>
${src('exercises-art.js')}
</script>
<script>
${src('exercises.js')}
</script>
<script>
${src('restaurants.js')}
</script>
<script>
${src('body.js')}
</script>
<script>
${src('engine.js')}
</script>
<script>
${src('core.js')}
</script>
<script>
${src('import-csv.js')}
</script>
<script>
${src('motor3d.js')}
</script>
<script>
${src('tre.js')}
</script>
<script>
${src('app.js')}
</script>
<script>
if ('serviceWorker' in navigator && !(window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform())) window.addEventListener('load', function () { navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then(function (r) { try { r.update(); } catch (e) {} }).catch(function () {}); });
</script>
</body>
</html>
`;
fs.mkdirSync(out('web'), { recursive: true });
// Tredjepartsfiler (Supabase, ZXing, Tesseract, temafonter) ligger i appen, ikke på jsDelivr/Google: se tools/vendor.js.
{ const v = path.join(__dirname, 'vendor');
  if (!fs.existsSync(path.join(v, 'lib', 'supabase.js'))) throw new Error('Mangler vendor/ – kjør først: node tools/vendor.js');
  for (const d of ['lib', 'fonts']) { fs.rmSync(out('web', d), { recursive: true, force: true }); fs.cpSync(path.join(v, d), out('web', d), { recursive: true }); } }
// Content-Security-Policy: bare appens egne skript (med hash), skript fra jsDelivr (Supabase, strekkode- og tekstleser),
// og nettkall til Supabase, Open Food Facts og jsDelivr. Stiler tillater inline (style="" brukes mye i markupen).
// frame-ancestors kan ikke settes i en meta-tag; GitHub Pages lar oss ikke sette egne headere.
function withCsp(html) {
  const crypto = require('crypto');
  const hashes = [];
  html.replace(/<script>([\s\S]*?)<\/script>/g, (m, code) => { hashes.push("'sha256-" + crypto.createHash('sha256').update(code, 'utf8').digest('base64') + "'"); return m; });
  const supa = new URL(cfg.supabaseUrl);
  const csp = [
    "default-src 'self'",
    "script-src 'self' " + hashes.join(' ') + " 'wasm-unsafe-eval'",
    "style-src 'self' 'unsafe-inline'",
    "font-src 'self' data:",
    "img-src 'self' data: blob: https:",
    "connect-src 'self' data: blob: " + supa.origin + ' wss://' + supa.host + ' https://world.openfoodfacts.org',
    "worker-src 'self' blob:",
    "media-src 'self' blob:",
    "manifest-src 'self'",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'"
  ].join('; ');
  return html.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta http-equiv="Content-Security-Policy" content="' + csp + '">\n<meta name="referrer" content="strict-origin-when-cross-origin">');
}
fs.writeFileSync(out('web', 'index.html'), withCsp(web));
fs.writeFileSync(out('web', 'manifest.webmanifest'), JSON.stringify({
  id: './', name: 'Coach', short_name: 'Coach', description: 'Matlogg, styrketrening og fremgang på ett sted.', start_url: './', scope: './', display: 'standalone', orientation: 'portrait',
  categories: ['health', 'fitness', 'food'],
  shortcuts: [
    { name: 'Start økt', short_name: 'Økt', url: './#trening' },
    { name: 'Logg mat', short_name: 'Mat', url: './#idag' },
    { name: 'Fremgang', url: './#fremgang' }
  ],
  background_color: '#120e0b', theme_color: '#120e0b', lang: 'nb',
  icons: [
    { src: 'icon-192.png', sizes: '192x192', type: 'image/png' },
    { src: 'icon-512.png', sizes: '512x512', type: 'image/png' },
    { src: 'icon-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' }
  ]
}, null, 2));
// Enkel service worker: appen åpner raskt og virker uten nett for selve skallet; data hentes alltid fra Supabase.
fs.writeFileSync(out('web', 'version.json'), JSON.stringify({ build: BUILD }));
fs.writeFileSync(out('web', 'sw.js'), `const C = 'coach-${BUILD}';
// Fast lager for tegninger og fonter: overlever oppdateringer av appen, så de aldri må hentes på nytt.
const FAST = 'coach-fast-5';
self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => Promise.all([
  // index.html hentes én gang og legges på begge adressene. lib/supabase.js må med: uten den starter ikke appen uten nett.
  fetch(new Request('./index.html', { cache: 'no-cache' })).then(r => { if (!r.ok) throw new Error('index ' + r.status); return Promise.all([c.put('./', r.clone()), c.put('./index.html', r)]); }),
  c.addAll(['./manifest.webmanifest', './icon-180.png', './lib/supabase.js'])
]))); self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C && k !== FAST).map(k => caches.delete(k))))
  // Eldre utgaver av appen la også index.html i det faste lageret.
  .then(() => caches.open(FAST)).then(c => Promise.all([c.delete('./'), c.delete('./index.html')]))); self.clients.claim(); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  if (u.pathname.endsWith('version.json')) return;
  // Selve appen (index.html) vises straks fra lagret kopi og oppdateres i bakgrunnen (stale-while-revalidate).
  // Appen sjekker version.json etter oppstart og laster inn ny versjon når den finnes (se oppdateringssjekken i app.js).
  const shell = u.pathname.endsWith('/') || u.pathname.endsWith('/index.html');
  if (shell) {
    // «?t=» er appen som henter en ny versjon: den skal aldri få den lagrede kopien.
    if (u.searchParams.has('t')) return;
    // no-cache: spør alltid serveren, men laster bare ned når siden er endret (ellers 304). Én adresse for hele skallet.
    const net = fetch(new Request('./index.html', { cache: 'no-cache', credentials: 'same-origin' })).then(r => {
      if (r.ok && r.type === 'basic') { const a = r.clone(), b = r.clone(); e.waitUntil(caches.open(C).then(c => Promise.all([c.put('./', a), c.put('./index.html', b)]))); }
      return r;
    });
    // Bare lageret til denne versjonen: en gammel index.html i et annet lager ble før vist igjen og igjen.
    e.respondWith(caches.open(C).then(c => c.match('./index.html')).then(c => {
      if (c) { e.waitUntil(net.catch(() => {})); return c; }
      return net;
    }));
    return;
  }
  if (/\\/(ex|fonts)\\//.test(u.pathname)) {
    e.respondWith(caches.open(FAST).then(c => c.match(e.request).then(h => h || fetch(e.request).then(r => {
      if (r.ok && r.type === 'basic') {
        const cp = r.clone();
        c.put(e.request, cp).catch(() => {});
        // Ny samlefil med tegninger: slett den forrige.
        if (u.pathname.includes('/smaa-')) c.keys().then(ks => ks.forEach(k => { if (k.url.includes('/smaa-') && k.url !== e.request.url) c.delete(k); }));
      }
      return r;
    }))));
    return;
  }
  // Andre sider (personvern.html) hentes ferske; lagret kopi brukes bare uten nett.
  const html = e.request.mode === 'navigate' || u.pathname.endsWith('.html');
  e.respondWith(fetch(html ? new Request(u.href, { cache: 'no-store', credentials: 'same-origin' }) : e.request).then(r => { if (r.ok && r.type === 'basic') { const cp = r.clone(); caches.open(C).then(c => c.put(e.request, cp)); } return r; }).catch(() => caches.match(e.request).then(r => r || caches.match('./index.html'))));
});
// Pushvarsler (påminnelser fra Coach). Safari på iPhone krever at hvert push viser et varsel.
self.addEventListener('push', e => {
  let m = {}; try { m = e.data ? e.data.json() : {}; } catch (er) { m = { body: e.data ? e.data.text() : '' }; }
  e.waitUntil(self.registration.showNotification(m.title || 'Coach', { body: m.body || '', tag: m.tag || undefined, icon: 'icon-192.png', badge: 'icon-192.png', data: { url: m.url || './' } }));
});
self.addEventListener('notificationclick', e => {
  e.notification.close();
  // Bare adresser inne i appen: et varsel kan aldri sende brukeren til en annen side.
  let url = new URL((e.notification.data && e.notification.data.url) || './', self.registration.scope).href;
  if (!url.startsWith(self.registration.scope)) url = self.registration.scope;
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(cs => {
    for (const c of cs) { if ('focus' in c) { c.postMessage({ coachNav: url }); return c.focus(); } }
    return self.clients.openWindow(url);
  }));
});
`);
// Personvernerklæring, støtteside og lisenser som egne sider (App Store krever adresse til de to første).
{ const w = { window: {} }; new Function('window', src('policy.js'))(w.window);
  const sider = [['personvern.html', 'Personvernerklæring', 'COACH_POLICY'], ['support.html', 'Hjelp og kontakt', 'COACH_SUPPORT'], ['lisenser.html', 'Kilder og lisenser', 'COACH_LICENSES']];
  for (const [fil, tittel, felt] of sider) {
    const meny = sider.filter(x => x[0] !== fil).map(x => '<a href="' + x[0] + '">' + x[1] + '</a>').concat('<a href="./">Åpne Coach</a>').join(' · ');
    fs.writeFileSync(out('web', fil), '<!doctype html><html lang="nb"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + tittel + ' – Coach</title><link rel="icon" type="image/png" href="icon-192.png"><style>body{font:16px/1.55 -apple-system,system-ui,sans-serif;max-width:680px;margin:0 auto;padding:28px 20px 60px;color:#211a14;background:#fbf7f2}h3{font-size:26px;margin:0 0 4px}h4{margin:26px 0 6px}a{color:#a84a0c}footer{margin-top:36px;padding-top:16px;border-top:1px solid #e6dccf}</style></head><body><main>' + w.window[felt] + '</main><footer>' + meny + '</footer></body></html>');
  }
  fs.copyFileSync(path.join(__dirname, 'assets', 'tredjepart.txt'), out('web', 'tredjepart.txt'));
}
// Forhåndsbildet når lenken deles (Open Graph / Twitter)
{ const pv = path.join(__dirname, 'assets', 'preview.png'); if (fs.existsSync(pv)) fs.copyFileSync(pv, out('web', 'preview.png')); }
fs.writeFileSync(out('web', '.nojekyll'), '');
console.log('dist/web/index.html', (web.length / 1024).toFixed(1) + ' KB');
