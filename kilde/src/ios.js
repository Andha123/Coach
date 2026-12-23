  /* ---------- iPhone-appen (Capacitor) ----------
   * Settes inn i app.js av build.js. Alt her er dødt i nettleseren: hver inngang sjekker isNativeApp() først.
   * Varsler planlegges på telefonen (UNUserNotificationCenter), uten server og uten APNs. */
  function ios(plugin, method, o) { return window.Capacitor.nativePromise(plugin, method, o || {}); }
  function lsJson(k) { try { return JSON.parse(localStorage.getItem(k) || 'null') || {}; } catch (e) { return {}; } }
  function lsSet(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }

  /* Påminnelser: prefs i coach.lv = { on, rest, draft, food: 'tt:mm' | null, weekly }. Id-ene er faste, så en ny plan erstatter den gamle. */
  function lvPrefs() { return lsJson('coach.lv'); }
  function iosReminders(p, now) {
    var ids = [], L = [], m = appMode(), d = loadDraft();
    function add(id, at, title, body, tab) {
      ids.push(id);
      /* Et tidspunkt som er passert, ville blitt vist med en gang. silent: ikke noe banner mens appen er åpen. */
      if (at && at > now + 1000) L.push({ id: id, title: title, body: body, sound: 'default', silent: true, extra: { tab: tab || '' }, schedule: { at: new Date(at) } });
    }
    function clock(ds, t) { var a = ds.split('-').map(Number), b = t.split(':').map(Number); return new Date(a[0], a[1] - 1, a[2], b[0], b[1]).getTime(); }
    function logged(ds) { var x = S.days.get(ds); return !!x && (x.meals || []).some(function (q) { return (q.items || []).length; }); }
    var ok = S.loaded.days && S.loaded.workouts && !(S.failed && (S.failed.days || S.failed.workouts));
    add(101, p.rest !== false && m !== 'mat' ? d.restUntil : 0, 'Hvilen er ferdig', 'Klar for neste sett.');
    var n = !d.editId ? draftSetCount(d) : 0;
    add(102, p.draft !== false && m !== 'mat' && n && d.lastSetAt ? d.lastSetAt + 35 * 60000 : 0, 'Økta di er ikke lagret', draftTitle(d) + ' · ' + n + ' sett. Trykk for å lagre den.', 'trening');
    if (!ok) return { ids: ids, list: L }; /* ikke rør mat og uke før dataene er lest */
    var t0 = today(), i;
    for (i = 0; i < 7; i++) {
      var ds = C.addDays(t0, i);
      add(110 + i, p.food && m !== 'trening' && !(i === 0 && logged(ds)) ? clock(ds, p.food) : 0, 'Ingen mat logget i dag', 'Et halvt minutt nå holder kaloriene og proteinet riktige.', 'idag');
    }
    var sun = C.addDays(t0, (7 - new Date(t0 + 'T12:00:00').getDay()) % 7);
    if (clock(sun, '19:00') <= now + 1000) sun = C.addDays(sun, 7);
    for (i = 0; i < 4; i++) {
      var to = C.addDays(sun, i * 7), from = C.addDays(to, -6), tx = 'Se hvordan uka gikk i Fremgang.';
      if (i === 0) {
        var nW = S.workouts.filter(function (w) { return !w.planned && w.date >= from && w.date <= to; }).length, nD = 0;
        for (var k = 0; k < 7; k++) if (logged(C.addDays(from, k))) nD++;
        var a = nW + (nW === 1 ? ' økt' : ' økter'), b = 'mat logget ' + nD + ' av 7 dager';
        tx = (m === 'trening' ? cap(a) : m === 'mat' ? cap(b) : a + ' og ' + b) + '. Se fremgangen i appen.';
      }
      add(120 + i, p.weekly !== false ? clock(to, '19:00') : 0, 'Uka di', tx, 'fremgang');
    }
    return { ids: ids, list: L };
  }
  var iosLast = {}, iosT = 0, iosPerm = '';
  /* Kalles når noe kan ha endret planen (sett, mat, økter, bruksmåte), og med en gang når appen legges bort. */
  function iosPlan(now) { if (!isNativeApp()) return; clearTimeout(iosT); if (now === true) iosSync(); else iosT = setTimeout(iosSync, 500); }
  function iosSync() {
    var p = lvPrefs(); if (!p.on || iosPerm !== 'granted') return;
    try {
      var w = iosReminders(p, Date.now()), add = [], del = [];
      w.ids.forEach(function (id) {
        var x = w.list.find(function (y) { return y.id === id; }), key = x ? x.title + '|' + x.body + '|' + +x.schedule.at : '';
        if (iosLast[id] === key) return;
        iosLast[id] = key; if (x) add.push(x); else del.push({ id: id });
      });
      function fail(L) { return function (e) { L.forEach(function (x) { delete iosLast[x.id]; }); diag('varsel-feil', e && e.message); }; }
      if (del.length) ios('LocalNotifications', 'cancel', { notifications: del }).catch(fail(del));
      if (add.length) ios('LocalNotifications', 'schedule', { notifications: add }).catch(fail(add));
    } catch (e) { diag('varsel-feil', e && (e.stack || e.message)); }
  }
  async function iosCheckPerm() { try { iosPerm = ((await ios('LocalNotifications', 'checkPermissions')) || {}).display || ''; } catch (e) { iosPerm = ''; } return iosPerm; }
  function iosPushState() { return !lvPrefs().on ? 'Av' : iosPerm === 'denied' ? 'Blokkert' : 'På'; }
  function iosSw(id, label, sub, val) { return '<label class="pusw"><span><b>' + label + '</b><em>' + sub + '</em></span><input type="checkbox" switch id="' + id + '"' + (val ? ' checked' : '') + '></label>'; }
  function iosRowVal(id, v) { var r = document.querySelector('#' + id + ' .pgv'); if (r) r.textContent = v; }
  function openIosPushPage() {
    openPage('Varsler', function (body) {
      async function draw() {
        await iosCheckPerm(); if (!body.isConnected) return;
        var p = lvPrefs(), m = appMode(); iosRowVal('pg_push', iosPushState());
        if (!p.on || iosPerm !== 'granted') {
          body.innerHTML = '<div class="gcard pgcard stack"><p class="small" style="margin:0">Få beskjed når hvilen er ferdig, når en økt ikke er lagret, når du ikke har logget mat på kvelden, og en kort oppsummering av uka på søndager. Du velger selv hva du vil ha. Varslene lages på telefonen.</p>' +
            (iosPerm === 'denied' ? '<div class="notice bad">Varsler er slått av for Coach på denne telefonen.</div><a class="btn primary" id="pu_set" style="text-decoration:none" href="app-settings:">Åpne Innstillinger</a>' : '<button class="btn primary" id="pu_on">Slå på varsler</button>') + '<div id="pu_msg" class="small" role="status"></div></div>';
          var b = body.querySelector('#pu_on'); if (b) b.onclick = async function () {
            b.disabled = true;
            try { iosPerm = (await ios('LocalNotifications', 'requestPermissions')).display; } catch (e) { b.disabled = false; body.querySelector('#pu_msg').textContent = 'Kunne ikke slå på varsler. Prøv igjen.'; return; }
            if (iosPerm === 'granted') { lsSet('coach.lv', Object.assign({ rest: true, draft: true, food: '20:00', weekly: true }, p, { on: true })); iosLast = {}; iosPlan(true); haptic(); }
            draw();
          };
          return;
        }
        body.innerHTML = '<div class="pggt">Påminnelser</div><div class="gcard pgcard stack pulist">' +
          (m === 'mat' ? '' : iosSw('pu_rest', 'Hvile ferdig', 'Når hviletimeren går ut og du ikke har appen åpen', p.rest !== false) +
            iosSw('pu_draft', 'Ulagret økt', 'Når du har logget sett, men ikke lagret økta etter 35 minutter', p.draft !== false)) +
          (m === 'trening' ? '' : iosSw('pu_food', 'Mat ikke logget', 'Hvis ingenting er logget i løpet av dagen', !!p.food) +
            '<div class="field" id="pu_tbox"' + (p.food ? '' : ' hidden') + '><label for="pu_time">Klokkeslett</label><input class="input" type="time" id="pu_time" value="' + esc(p.food || '20:00') + '"></div>') +
          iosSw('pu_week', 'Ukesoppsummering', 'Søndag kl. 19', p.weekly !== false) + '</div>' +
          '<div class="gcard pgcard stack"><button class="btn" id="pu_test">Send et testvarsel</button><button class="btn ghost danger" id="pu_off">Slå av alle varsler</button><div id="pu_msg" class="small" role="status"></div></div>';
        function el(id) { return body.querySelector('#' + id); }
        ['pu_rest', 'pu_draft', 'pu_food', 'pu_week', 'pu_time'].forEach(function (id) { var x = el(id); if (x) x.addEventListener('change', function () {
          var q = lvPrefs();
          if (el('pu_rest')) { q.rest = el('pu_rest').checked; q.draft = el('pu_draft').checked; }
          if (el('pu_food')) { q.food = el('pu_food').checked ? (el('pu_time').value || '20:00') : null; el('pu_tbox').hidden = !q.food; }
          q.weekly = el('pu_week').checked;
          lsSet('coach.lv', q); iosPlan(true); el('pu_msg').textContent = 'Lagret.';
        }); });
        el('pu_test').onclick = function () {
          ios('LocalNotifications', 'schedule', { notifications: [{ id: 130, title: 'Coach', body: 'Varsler virker. Du får påminnelser her.', sound: 'default', schedule: { at: new Date(Date.now() + 5000) } }] })
            .then(function () { el('pu_msg').textContent = 'Varselet kommer om fem sekunder.'; }, function () { el('pu_msg').textContent = 'Fikk ikke sendt varselet.'; });
        };
        el('pu_off').onclick = function () { var q = lvPrefs(); q.on = false; lsSet('coach.lv', q); iosLast = {}; ios('LocalNotifications', 'cancelAll').catch(function () {}); draw(); };
      }
      body.innerHTML = '<p class="small faint">Henter …</p>';
      draw();
    });
  }

  /* ---------- Apple Helse ----------
   * Egen Swift-plugin (ios-app/ios/App/App/Helse.swift). coach.hk = { vekt, okt, sist }. Av til brukeren slår det på.
   * Vekt hentes bare for dager uten vekt i Coach, og rører aldri kalori- eller makromål. */
  var HK_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.2 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z"/></svg>';
  function hkPrefs() { return lsJson('coach.hk'); }
  function hkState() { var p = hkPrefs(); return p.vekt || p.okt ? 'På' : 'Av'; }
  var hkBusy = null, hkAt = 0;
  function hkWeights(force) {
    if (!isNativeApp() || !hkPrefs().vekt || S.status !== 'ready' || !S.loaded.weights || (S.failed && S.failed.weights)) return Promise.resolve(0);
    if (hkBusy) return hkBusy;
    if (!force && Date.now() - hkAt < 60000) return Promise.resolve(0);
    hkAt = Date.now();
    hkBusy = (async function () {
      var r = await ios('CoachHelse', 'lesVekt', { fra: hkPrefs().sist || Date.now() - 30 * 864e5 }), by = {}, last = 0, n = 0;
      ((r && r.vekter) || []).forEach(function (x) {
        var kg = Math.round(x.kg * 10) / 10, t = +x.tid; if (!(kg >= 30 && kg <= 300) || !(t > 0) || t > Date.now() + 60000) return;
        var ds = C.localDate(new Date(t)); if (!by[ds] || t > by[ds].t) by[ds] = { t: t, kg: kg }; last = Math.max(last, t);
      });
      for (var ds of Object.keys(by).sort()) {
        if (!hkPrefs().vekt) return n; /* slått av underveis */
        if (S.weights.some(function (w) { return w.date === ds; })) continue;
        await C.logWeight(ctx, { date: ds, kg: by[ds].kg, source: 'helse' }); n++;
      }
      var p = hkPrefs(); if (last && p.vekt) { p.sist = last + 1; lsSet('coach.hk', p); }
      return n;
    })();
    var done = function () { hkBusy = null; }; hkBusy.then(done, done);
    return hkBusy;
  }
  /* Bare økter med ekte klokkeslett skrives til Helse (Apple 5.1.3: aldri unøyaktige data). Økter fra Garmin skriver Garmin selv. */
  function hkWorkout(w, d) {
    if (!isNativeApp() || !hkPrefs().okt || !w || w.type !== 'styrke' || w.merged || w.source === 'garmin') return;
    var min = +w.durationMin, st = +d.startedAt; if (!(min > 0) || !st || !sessionMinutes(d) || C.localDate(new Date(st)) !== w.date) return;
    var end = Math.min(Date.now(), st + min * 60000); if (end <= st) return;
    ios('CoachHelse', 'skrivOkt', { id: w.id, start: st, slutt: end }).catch(function (e) { diag('helse-feil', e && e.message); });
  }
  function hkDelete(id) { if (isNativeApp() && hkPrefs().okt !== undefined) ios('CoachHelse', 'slettOkt', { id: id }).catch(function () {}); }
  function openHealthPage() {
    openPage('Apple Helse', function (body) {
      var p = hkPrefs();
      body.innerHTML = '<div class="gcard pgcard stack pulist">' +
        iosSw('hk_vekt', 'Hent kroppsvekt', 'Fyller inn dager der du ikke har skrevet vekt selv', !!p.vekt) +
        iosSw('hk_okt', 'Lagre styrkeøkter', 'Start, slutt og type. Øvelser og kilo blir bare i Coach', !!p.okt) + '<div id="hk_msg" class="small" role="status"></div></div>' +
        '<p class="pgfoot">Vekt som hentes, lagres på Coach-kontoen din sammen med vekt du skriver inn selv. Den vises i Fremgang og er med når Coach foreslår mål. Målene dine endres aldri av seg selv. Slår du av, hentes ikke mer. Det som alt er hentet, blir liggende i Coach.</p>' +
        '<p class="pgfoot">Tilgangen styrer du i Helse-appen: profilbildet ditt → Apper → Coach. Sender klokka di også økter til Apple Helse, kan samme økt stå to ganger der.</p>';
      function msg(t) { var x = body.querySelector('#hk_msg'); if (x) x.textContent = t; }
      async function sw(k) {
        var el = body.querySelector('#hk_' + k), q = hkPrefs(); q[k] = el.checked; if (!el.checked) { lsSet('coach.hk', q); iosRowVal('pg_health', hkState()); msg('Slått av.'); return; }
        el.disabled = true;
        try {
          var r = await ios('CoachHelse', 'beOmTilgang', { vekt: k === 'vekt', okt: k === 'okt' });
          if (k === 'okt' && !r.okt) { el.checked = false; msg('Coach har ikke lov til å lagre økter. Slå det på i Helse-appen: profilbildet ditt → Apper → Coach.'); return; }
          q = hkPrefs(); q[k] = true; lsSet('coach.hk', q); iosRowVal('pg_health', hkState()); haptic();
          if (k === 'okt') { msg('På. Neste økt du lagrer, kommer også i Apple Helse.'); return; }
          msg('Henter …'); var n = await hkWeights(true);
          /* Apple sier ikke fra om brukeren svarte nei til lesing. */
          msg(n ? 'Hentet ' + n + (n === 1 ? ' vekt.' : ' vekter.') : 'Ingen nye vekter funnet de siste 30 dagene. Har du svart nei, kan du endre det i Helse-appen.');
        } catch (e) { if (!hkPrefs()[k]) el.checked = false; msg(e && e.code === 'UNAVAILABLE' ? 'Apple Helse finnes ikke på denne enheten.' : 'Fikk ikke kontakt med Apple Helse. Prøv igjen.'); }
        finally { el.disabled = false; }
      }
      ['vekt', 'okt'].forEach(function (k) { body.querySelector('#hk_' + k).addEventListener('change', function () { sw(k); }); });
    });
  }

  /* ---------- Lenker, varseltrykk og hurtigvalg på Hjem-skjermen ---------- */
  function iosWhen(ok, fn, n) { if (ok()) fn(); else if ((n || 0) < 60) setTimeout(function () { iosWhen(ok, fn, (n || 0) + 1); }, 250); }
  function iosOpen(tab, scan) {
    if (!/^(idag|trening|fremgang)$/.test(tab)) return;
    iosWhen(function () { return S.status === 'ready' && document.getElementById('v-' + tab); }, function () {
      if (MODE_HIDE[appMode()].indexOf(tab) >= 0) return;
      go(tab); if (scan) setTimeout(scanBarcode, 350);
    });
  }
  /* Lyst design trenger mørk skrift i statuslinjen (DARK = lys skrift på mørk bakgrunn). */
  function iosBars(light) { if (isNativeApp()) ios('SystemBars', 'setStyle', { style: light ? 'LIGHT' : 'DARK' }).catch(function () {}); }
  if (isNativeApp()) (function () {
    document.documentElement.classList.add('native');
    window.coachOnUrl = function (host) { if (host === 'skann') { closeAllPages(); iosOpen('idag', true); } else { closeAllPages(); iosOpen(host); } };
    (window.coachUrlQ || []).splice(0).forEach(window.coachOnUrl);
    try {
      window.Capacitor.addListener('LocalNotifications', 'localNotificationActionPerformed', function (e) {
        var x = e && e.actionId === 'tap' && e.notification && e.notification.extra; if (x && x.tab) iosOpen(String(x.tab));
      });
    } catch (e) { diag('varsel-feil', e && e.message); }
    /* Nettsider åpnes i Safari-visningen inne i appen, med «Ferdig»-knapp tilbake. */
    document.addEventListener('click', function (e) {
      var a = !e.defaultPrevented && e.target.closest && e.target.closest('a[href]'); if (!a || !/^https?:$/.test(a.protocol)) return;
      e.preventDefault(); ios('Browser', 'open', { url: a.href }).catch(function () { window.open(a.href, '_blank'); });
    });
    function awake() {
      ios('LocalNotifications', 'removeDeliveredNotificationsById', { ids: [101] }).catch(function () {});
      if (lvPrefs().on) iosCheckPerm().then(function () { iosPlan(); });
      hkWeights().catch(function (e) { diag('helse-feil', e && e.message); });
    }
    document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') iosPlan(true); else awake(); });
    iosWhen(function () { return S.status === 'ready' && S.loaded.weights; }, awake);
  })();
