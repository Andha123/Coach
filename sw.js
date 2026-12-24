const C = 'coach-1798097784164';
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
  if (/\/(ex|fonts)\//.test(u.pathname)) {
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
