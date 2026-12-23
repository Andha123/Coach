/* Coach som egen app: gir appen det samme «claude.use()»-grensesnittet som i Claude, men med Supabase som database
 * og innlogging. Ingen AI: «sample» og «mcp» finnes ikke her, så appen bruker sitt eget skrivefelt og egne oppslag. */
(function () {
  'use strict';
  var CFG = window.COACH_CONFIG || {};
  /* iPhone-appen (Capacitor): lenkene i e-posten åpner appen med sitt eget skjema, og bærer bare en engangskode (PKCE)
   * som er verdiløs uten nøkkelen på denne telefonen. */
  var NATIVE = !!(window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform());
  var BACK_URL = NATIVE ? 'no.andha.coach://innlogging' : location.origin + location.pathname;
  var AUTH = { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true, storageKey: 'coach-auth', storage: window.localStorage };
  if (NATIVE) { AUTH.detectSessionInUrl = false; AUTH.flowType = 'pkce'; }
  var sb = window.supabase.createClient(CFG.url, CFG.key, { auth: AUTH });
  window.coachSupabase = sb;

  /* ---------- Dokumentlager over tabellen docs (col, id, data) ----------
   * cache er det appen ser: databasen pluss egne endringer som ikke er bekreftet ennå (out).
   * Regler: 1) et svar fra databasen får aldri overskrive en egen endring som er nyere enn forespørselen,
   * 2) lyttere kalles bare når noe faktisk er endret, 3) en endring uten nett blir liggende på telefonen og sendes igjen. */
  var cache = {};       // col -> Map(id -> data). Dataene endres aldri på stedet, bare byttes ut.
  var ok = {};          // col -> true når hele samlingen er hentet minst én gang
  var known = {};       // path -> true når dokumentet er lest eller skrevet mot databasen
  var loaded = {};      // col -> Promise
  var listeners = {};   // col -> [fn]
  var docListeners = {}; // path -> [fn]
  var userId = null;
  var seq = 0, wrote = {}, got = {}; // rekkefølge: siste egne skriving og siste brukte svar per dokument
  var out = {};         // path -> ikke bekreftet endring { col, id, data, del, base, merge, st, seq, n, w }
  var own = {};         // path -> tidsstempler på egne skrivinger, for å kjenne igjen sanntidsekko
  var OUT_KEY = 'coach.outbox', failN = 0, lastFail = 0, retryT = 0;

  function clone(o) { return o === undefined ? undefined : JSON.parse(JSON.stringify(o)); }
  function mapOf(col) { return cache[col] || (cache[col] = new Map()); }
  function err(e) { if (e && e.coach) return e; var x = new Error((e && e.message) || 'Databasefeil'); x.code = e && e.code === '42501' ? 'not_granted' : 'unknown'; x.coach = true; return x; }
  /* Lik uansett rekkefølge på feltene (jsonb i databasen sorterer dem om). */
  function same(a, b) {
    if (a === b) return true;
    if (!a || !b || typeof a !== 'object' || typeof b !== 'object' || Array.isArray(a) !== Array.isArray(b)) return false;
    var k = Object.keys(a); if (k.length !== Object.keys(b).length) return false;
    return k.every(function (x) { return Object.prototype.hasOwnProperty.call(b, x) && same(a[x], b[x]); });
  }
  /* Feil som går over av seg selv: ikke nett, tidsavbrudd, utløpt innlogging, travel server. */
  function transient(r) { var s = r.status, e = r.error || {}; return s ? s >= 500 || s === 401 || s === 408 || s === 429 : !e.code; }
  function timed(q, ms) {
    var ctl = null, t = 0;
    if (q.abortSignal && window.AbortController) { ctl = new AbortController(); q = q.abortSignal(ctl.signal); }
    return Promise.race([Promise.resolve(q), new Promise(function (r) { t = setTimeout(function () { r({ error: { message: 'Fikk ikke svar. Sjekk nettet.' } }); if (ctl) ctl.abort(); }, ms); })])
      .then(function (r) { clearTimeout(t); return r; }, function (e) { clearTimeout(t); return { error: { message: (e && e.message) || 'Ingen nett' } }; });
  }
  /* Så lenge venter vi på nettet når telefonen har en kopi å vise eller lagre i. */
  function patience() { return navigator.onLine === false ? 100 : Date.now() - lastFail < 30000 ? 800 : 4000; }
  /* Vent på svaret, men ikke lenger enn patience(); da brukes telefonens kopi (svaret tas inn når det kommer). */
  function atMost(p) { var done = false; p.then(function () { done = true; }, function () { done = true; }); return Promise.race([p, sleep(patience()).then(function () { if (!done) lastFail = Date.now(); })]); }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

  /* Et svar fra databasen. start = seq da forespørselen ble sendt. Gir true hvis noe ble endret. */
  function applyRow(col, id, has, data, start) {
    var path = col + '/' + id, m = mapOf(col);
    if (out[path] || (wrote[path] || 0) > start || (got[path] || 0) > start) return false;
    got[path] = start;
    if (has ? m.has(id) && same(m.get(id), data) : !m.has(id)) return false;
    if (has) m.set(id, data); else m.delete(id);
    return true;
  }
  async function fetchCol(col) {
    var all = [], from = 0, page = 1000, start = ++seq;
    for (;;) {
      var q = sb.from('docs').select('id,data').eq('col', col);
      if (q.order) q = q.order('id');
      var r = await timed(q.range(from, from + page - 1), 30000);
      if (r.error) { if (transient(r)) lastFail = Date.now(); var x = err(r.error); x.transient = transient(r); throw x; }
      all = all.concat(r.data || []);
      if (!r.data || r.data.length < page) break;
      from += page;
    }
    var seen = {}, changed = [];
    all.forEach(function (row) { seen[row.id] = 1; if (applyRow(col, row.id, true, row.data, start)) changed.push(row.id); });
    Array.from(mapOf(col).keys()).forEach(function (id) { if (!Object.prototype.hasOwnProperty.call(seen, id) && applyRow(col, id, false, null, start)) changed.push(id); });
    changed.first = !ok[col]; ok[col] = true;
    return changed;
  }
  async function fetchDoc(col, id) {
    var start = ++seq;
    var r = await timed(sb.from('docs').select('data').eq('col', col).eq('id', id).maybeSingle(), 15000);
    if (r.error) { if (transient(r)) lastFail = Date.now(); var x = err(r.error); x.transient = transient(r); throw x; }
    known[col + '/' + id] = true;
    if (applyRow(col, id, !!r.data, r.data && r.data.data, start)) notify(col, [id]);
  }
  function ensure(col) { return loaded[col] || (loaded[col] = fetchCol(col).catch(function (e) { delete loaded[col]; setTimeout(function () { if (!ok[col]) refreshCol(col); }, 8000); throw e; })); }
  function snapDoc(col, id) {
    var m = mapOf(col), has = m.has(id), v = m.get(id);
    return { id: id, exists: has, data: function () { return has ? clone(v) : undefined; }, metadata: { fromCache: false } };
  }
  function call(f) { try { f(); } catch (e) { console.error(e); } }
  function notify(col, ids) {
    if (!ids.length) return;
    (listeners[col] || []).forEach(call);
    ids.forEach(function (id) { (docListeners[col + '/' + id] || []).forEach(call); });
  }
  function notifyChanged(col, changed) {
    if (!changed.first) { notify(col, changed); return; }
    (listeners[col] || []).forEach(call);
    Object.keys(docListeners).forEach(function (p) { if (p.indexOf(col + '/') === 0) docListeners[p].forEach(call); });
  }

  /* ---------- Skriving: kø per dokument, bare siste utgave sendes ---------- */
  function persist() {
    var items = {}, any = false, paths = Object.keys(out).filter(function (p) { return p !== 'meta/diag'; });
    paths.forEach(function (p) { var e = out[p]; any = true; items[p] = { col: e.col, id: e.id, data: e.data, del: e.del, base: e.base, merge: e.merge, st: e.st }; });
    try {
      if (any) localStorage.setItem(OUT_KEY, JSON.stringify({ uid: userId, items: items })); else localStorage.removeItem(OUT_KEY);
      paths.forEach(function (p) { out[p].saved = true; });
    } catch (e) { paths.forEach(function (p) { out[p].saved = false; }); }
  }
  function restoreOut() {
    try {
      var o = JSON.parse(localStorage.getItem(OUT_KEY) || 'null'); if (!o || o.uid !== userId) return;
      Object.keys(o.items || {}).forEach(function (p) {
        var e = o.items[p]; e.w = []; e.n = 1; e.saved = true; e.st = e.st || []; e.seq = wrote[p] = ++seq; out[p] = e;
        if (!e.del) mapOf(e.col).set(e.id, e.data);
      });
    } catch (e) {}
  }
  /* Har noen andre (Garmin-synken, en annen enhet) endret dokumentet mens endringen lå i kø, slås de sammen:
   * felt for felt, og lister med id (måltider, meldinger) rad for rad. Er samme felt endret begge steder, vinner vår. */
  function merge3(base, mine, theirs) {
    base = base || {}; var res = {};
    Object.keys(Object.assign({}, theirs, mine)).forEach(function (k) {
      var b = base[k], m = mine[k], t = theirs[k], v;
      if (same(m, b)) v = t; else if (same(t, b)) v = m;
      else if (listed(m) && listed(t) && (m.length || t.length)) v = mergeList(listed(b) ? b : [], m, t);
      else v = m;
      if (v !== undefined) res[k] = v;
    });
    return res;
  }
  function rid(x) { return x && typeof x === 'object' ? x.id || x.ts : undefined; }
  function listed(a) { return Array.isArray(a) && a.every(rid); }
  function mergeList(b, m, t) {
    function by(a) { var o = new Map(); a.forEach(function (x) { o.set(rid(x), x); }); return o; }
    var B = by(b), M = by(m), T = by(t), res = [];
    t.forEach(function (x) { var i = rid(x), mx = M.get(i), bx = B.get(i); if (mx) res.push(same(mx, bx) ? x : mx); else if (!bx) res.push(x); });
    m.forEach(function (x) { var i = rid(x), bx = B.get(i); if (!T.has(i) && (!bx || !same(x, bx))) res.push(x); });
    return res;
  }
  function put(col, id, data, del) {
    var path = col + '/' + id, m = mapOf(col), had = m.has(id), prev = m.get(id), e = out[path];
    if (!e) e = out[path] = { col: col, id: id, base: had ? prev : null, merge: !(ok[col] || known[path]), st: [], n: 0, w: [] };
    e.data = data; e.del = del; e.seq = wrote[path] = ++seq; e.at = new Date().toISOString();
    e.st = e.st.concat([Date.parse(e.at)]).slice(-8);
    if (del) m.delete(id); else m.set(id, data);
    persist();
    if (del ? had : !had || !same(prev, data)) notify(col, [id]);
    return new Promise(function (res, rej) {
      var mySeq = e.seq; e.w.push({ seq: mySeq, res: res, rej: rej });
      setTimeout(function () { if (e.saved) settle(e, mySeq); }, patience());
      send(path);
    });
  }
  function settle(e, upTo, error) {
    var now = e.w.filter(function (x) { return x.seq <= upTo; }); e.w = e.w.filter(function (x) { return x.seq > upTo; });
    now.forEach(function (x) { if (error) x.rej(error); else x.res(); });
  }
  async function send(path) {
    var e = out[path]; if (!e || e.busy || !userId) return;
    e.busy = true;
    var sent = e.seq, mine = e.data, pay = mine, at = e.at || new Date().toISOString(), r = null;
    if (!e.del && (e.merge || e.n)) {
      r = await timed(sb.from('docs').select('data,updated_at').eq('col', e.col).eq('id', e.id).maybeSingle(), 15000);
      if (!r.error && r.data && !same(r.data.data, e.base) && (e.merge || e.st.indexOf(Date.parse(r.data.updated_at)) < 0)) { pay = merge3(e.base, mine, r.data.data); at = new Date().toISOString(); }
    }
    if (!r || !r.error) {
      own[path] = (own[path] || []).concat([Date.parse(at)]).slice(-12);
      r = await timed(e.del ? sb.from('docs').delete().eq('col', e.col).eq('id', e.id)
        : sb.from('docs').upsert({ user_id: userId, col: e.col, id: e.id, data: pay, updated_at: at }, { onConflict: 'user_id,col,id' }), 20000);
    }
    e.busy = false;
    if (out[path] !== e) return;
    if (r.error) {
      if (transient(r)) lastFail = Date.now();
      if (transient(r) && e.saved) { e.n++; settle(e, e.seq); retryLater(); return; }
      /* Avvist, eller ikke mulig å ta vare på: vis det som faktisk er lagret, og si fra. */
      delete out[path]; persist(); wrote[path] = ++seq;
      var m = mapOf(e.col); if (e.base) m.set(e.id, e.base); else m.delete(e.id);
      notify(e.col, [e.id]); settle(e, e.seq, err(r.error));
      if (!transient(r)) fetchDoc(e.col, e.id).catch(function () {});
      return;
    }
    failN = 0; lastFail = 0; known[path] = true; wrote[path] = ++seq;
    if (e.seq === sent) {
      delete out[path]; persist();
      if (pay !== mine && !same(pay, mine)) { mapOf(e.col).set(e.id, pay); notify(e.col, [e.id]); }
      settle(e, sent);
    } else {
      e.base = mine; e.n = 0; e.merge = pay !== mine; if (e.merge) e.st = [];
      persist(); settle(e, sent); send(path);
    }
  }
  function flush() { return Promise.all(Object.keys(out).map(send)); }
  function retryLater() { if (retryT) return; retryT = setTimeout(function () { retryT = 0; flush(); }, Math.min(60000, 3000 * Math.pow(2, failN++))); }

  function query(col, ord, lim) {
    function build() {
      var rows = Array.from(mapOf(col).entries());
      if (ord) rows.sort(function (a, b) { var x = a[1][ord.f], y = b[1][ord.f]; return (x < y ? -1 : x > y ? 1 : 0) * (ord.d === 'desc' ? -1 : 1); });
      if (lim) rows = rows.slice(0, lim);
      var docs = rows.map(function (r) { return snapDoc(col, r[0]); });
      return { docs: docs, size: docs.length, empty: !docs.length, docChanges: function () { return []; }, metadata: { fromCache: false } };
    }
    return {
      orderBy: function (f, d) { return query(col, { f: f, d: d || 'asc' }, lim); },
      limit: function (n) { return query(col, ord, n); },
      where: function () { return query(col, ord, lim); },
      doc: function (id) { return doc(col + '/' + id); },
      get: async function () {
        var had = ok[col], p = fetchCol(col).then(function (ch) { loaded[col] = Promise.resolve(); notifyChanged(col, ch); });
        try { await (had ? atMost(p) : p); } catch (e) { if (!had || !e.transient) throw e; }
        p.catch(function () {});
        return build();
      },
      onSnapshot: function (next, onErr) {
        var f = function () { next(build()); };
        (listeners[col] = listeners[col] || []).push(f);
        ensure(col).then(f, function (e) { if (onErr) onErr(err(e)); });
        return function () { listeners[col] = (listeners[col] || []).filter(function (x) { return x !== f; }); };
      }
    };
  }
  function doc(path) {
    var parts = path.split('/'), col = parts[0], id = parts.slice(1).join('/');
    return {
      get: async function () {
        if (out[path]) return snapDoc(col, id);
        var had = ok[col] || known[path], p = fetchDoc(col, id);
        try { await (had ? atMost(p) : p); } catch (e) { if (!out[path] && (!had || !e.transient)) throw e; }
        p.catch(function () {});
        return snapDoc(col, id);
      },
      set: function (obj) { return put(col, id, clone(obj), false); },
      delete: function () { return put(col, id, null, true); },
      onSnapshot: function (next, onErr) {
        var f = function () { next(snapDoc(col, id)); };
        (docListeners[path] = docListeners[path] || []).push(f);
        ensure(col).then(f, function (e) { if (onErr) onErr(err(e)); });
        return function () { docListeners[path] = (docListeners[path] || []).filter(function (x) { return x !== f; }); };
      }
    };
  }
  var db = { doc: doc, collection: function (c) { return query(c); } };

  /* Endringer fra andre steder (Garmin-synken, en annen enhet): hent det som er endret. Egne ekko hoppes over. */
  var pending = {}, dirty = {};
  function watched(col) { return !!(listeners[col] && listeners[col].length) || Object.keys(docListeners).some(function (p) { return p.indexOf(col + '/') === 0; }); }
  function refreshCol(col) {
    if (pending[col]) return; pending[col] = setTimeout(function () {
      delete pending[col];
      if (!watched(col)) return;
      fetchCol(col).then(function (ch) { loaded[col] = Promise.resolve(); notifyChanged(col, ch); }, function () { if (!ok[col]) setTimeout(function () { refreshCol(col); }, 15000); });
    }, 300);
  }
  function refreshAll() {
    var cols = {}; Object.keys(listeners).forEach(function (c) { cols[c] = 1; }); Object.keys(docListeners).forEach(function (p) { cols[p.split('/')[0]] = 1; });
    Object.keys(cols).forEach(refreshCol);
  }
  function onChange(p) {
    var row = p.new && p.new.col ? p.new : p.old || {}, col = row.col, id = row.id;
    if (!col) { refreshAll(); return; }
    if (!watched(col)) return;
    if (!id) { refreshCol(col); return; }
    var path = col + '/' + id, m = mapOf(col), gone = p.eventType === 'DELETE' || row !== p.new;
    if (!gone && (own[path] || []).indexOf(Date.parse(row.updated_at)) >= 0) return;
    if (gone ? !m.has(id) : row.data && m.has(id) && same(m.get(id), row.data)) return;
    if (out[path]) { if (!gone) out[path].merge = true; return; }
    if (!dirty[col]) {
      dirty[col] = {};
      setTimeout(function () {
        var ids = Object.keys(dirty[col]); delete dirty[col];
        if (ids.length > 8) refreshCol(col); else ids.forEach(function (i) { fetchDoc(col, i).catch(function () { refreshCol(col); }); });
      }, 300);
    }
    dirty[col][id] = 1;
  }
  function startRealtime() {
    var subs = 0, hiddenAt = 0;
    try {
      sb.channel('docs-' + userId).on('postgres_changes', { event: '*', schema: 'public', table: 'docs', filter: 'user_id=eq.' + userId }, onChange)
        .subscribe(function (st) { if (st === 'SUBSCRIBED' && subs++) refreshAll(); }); // koblet til igjen: noe kan være gått tapt
    } catch (e) { /* sanntid er bonus */ }
    /* Tilbake i appen: send det som venter, og hent på nytt bare etter en pause (sanntid dekker korte turer ut). */
    document.addEventListener('visibilitychange', function () {
      if (document.visibilityState !== 'visible') { hiddenAt = Date.now(); return; }
      failN = 0; flush();
      if (hiddenAt && Date.now() - hiddenAt > 30000) refreshAll();
    });
    window.addEventListener('online', function () { failN = 0; lastFail = 0; flush(); refreshAll(); });
  }

  /* ---------- Innlogging ---------- */
  var dbReady, resolveDb;
  dbReady = new Promise(function (r) { resolveDb = r; });

  function loginHtml(mode, msg) {
    var su = mode === 'signup';
    return '<div class="authwrap"><div class="authcard">' +
      '<div class="authlogo">' + (window.COACH_LOGO_SVG || '') + '</div>' +
      '<h1>Coach</h1><p class="authsub">' + (su ? 'Lag bruker. Dataene dine er bare dine.' : 'Logg inn for å fortsette.') + '</p>' +
      '<form id="authForm" novalidate><input class="input" id="authEmail" type="email" autocomplete="email" placeholder="E-post" required>' +
      '<input class="input" id="authPw" type="password" autocomplete="' + (su ? 'new-password' : 'current-password') + '" placeholder="Passord' + (su ? ' (minst 8 tegn)' : '') + '" required>' +
      '<div id="authMsg">' + (msg || '') + '</div>' +
      '<button class="btn primary" type="submit">' + (su ? 'Lag bruker' : 'Logg inn') + '</button></form>' +
      '<button class="btn ghost" id="authSwitch" type="button">' + (su ? 'Har du bruker? Logg inn' : 'Ny her? Lag bruker') + '</button>' +
      (su ? '' : '<button class="btn ghost small" id="authForgot" type="button">Glemt passord</button>') +
      '</div></div>';
  }
  function showLogin(mode, msg) {
    var host = document.getElementById('authHost');
    if (!host) { host = document.createElement('div'); host.id = 'authHost'; document.body.appendChild(host); }
    host.innerHTML = loginHtml(mode, msg);
    var form = document.getElementById('authForm');
    form.onsubmit = async function (e) {
      e.preventDefault();
      var email = document.getElementById('authEmail').value.trim(), pw = document.getElementById('authPw').value;
      var box = document.getElementById('authMsg'), btn = form.querySelector('button[type=submit]');
      if (!email || !pw) { box.innerHTML = '<div class="notice bad">Fyll inn e-post og passord.</div>'; return; }
      btn.disabled = true;
      try {
        if (mode === 'signup') {
          if (pw.length < 8) throw new Error('Passordet må ha minst 8 tegn.');
          var s = await sb.auth.signUp({ email: email, password: pw, options: { emailRedirectTo: BACK_URL } });
          if (s.error) throw s.error;
          if (!s.data.session) { showLogin('login', '<div class="notice info">Sjekk e-posten din' + (NATIVE ? ' på denne telefonen' : '') + ' og trykk på bekreftelseslenken. Logg så inn her.</div>'); return; }
        } else {
          var l = await sb.auth.signInWithPassword({ email: email, password: pw });
          if (l.error) throw l.error;
        }
      } catch (er) {
        var m = String(er.message || er);
        if (/Invalid login/i.test(m)) m = 'Feil e-post eller passord.';
        if (/not confirmed/i.test(m)) m = 'E-posten er ikke bekreftet ennå. Sjekk innboksen.';
        if (/already registered/i.test(m)) m = 'Det finnes allerede en bruker med denne e-posten.';
        box.innerHTML = '<div class="notice bad">' + m.replace(/</g, '&lt;') + '</div>';
        btn.disabled = false;
      }
    };
    document.getElementById('authSwitch').onclick = function () { showLogin(mode === 'signup' ? 'login' : 'signup'); };
    var fg = document.getElementById('authForgot');
    if (fg) fg.onclick = async function () {
      var email = document.getElementById('authEmail').value.trim(), box = document.getElementById('authMsg');
      if (!email) { box.innerHTML = '<div class="notice bad">Skriv inn e-posten din først.</div>'; return; }
      var r = await sb.auth.resetPasswordForEmail(email, { redirectTo: BACK_URL });
      box.innerHTML = r.error ? '<div class="notice bad">Kunne ikke sende lenken nå. Sjekk e-posten og prøv igjen om litt.</div>' : '<div class="notice info">Sjekk e-posten' + (NATIVE ? ' på denne telefonen' : '') + ' for lenke til nytt passord.</div>';
    };
  }
  /* Nytt passord etter lenke fra e-post: eget skjema med skjult passordfelt (ikke prompt(), som viser passordet i klartekst). */
  function showRecovery() {
    var host = document.getElementById('authHost');
    if (!host) { host = document.createElement('div'); host.id = 'authHost'; document.body.appendChild(host); }
    host.innerHTML = '<div class="authwrap"><div class="authcard"><div class="authlogo">' + (window.COACH_LOGO_SVG || '') + '</div>' +
      '<h1>Nytt passord</h1><p class="authsub">Velg et nytt passord på minst 8 tegn.</p>' +
      '<form id="authForm" novalidate><input class="input" id="authPw" type="password" autocomplete="new-password" placeholder="Nytt passord" required>' +
      '<div id="authMsg"></div><button class="btn primary" type="submit">Lagre passord</button></form></div></div>';
    document.getElementById('authForm').onsubmit = async function (e) {
      e.preventDefault();
      var pw = document.getElementById('authPw').value, box = document.getElementById('authMsg'), btn = this.querySelector('button[type=submit]');
      if (pw.length < 8) { box.innerHTML = '<div class="notice bad">Passordet må ha minst 8 tegn.</div>'; return; }
      btn.disabled = true;
      var r = await sb.auth.updateUser({ password: pw });
      if (r.error) { box.innerHTML = '<div class="notice bad">Kunne ikke endre passordet. Åpne lenken i e-posten på nytt.</div>'; btn.disabled = false; return; }
      box.innerHTML = '<div class="notice info">Passordet er endret.</div>';
      setTimeout(function () { hideLogin(); sb.auth.getSession().then(function (x) { onSession(x.data && x.data.session); }); }, 900);
    };
  }
  /* Lokale data som hører til én bruker (kladder, minne for visninger, varsler). Tema, enheter og andre
     innstillinger for enheten beholdes. Tømmes ved utlogging og når en annen bruker logger inn på samme enhet
     (coach.owner beholdes ved utlogging, så en kladd som lagres idet siden lastes på nytt, slettes hvis neste bruker er en annen). */
  var USER_KEYS = ['coach.draft', 'coach.draftParked', 'coach.draftBackup', 'coach.onboarding', 'coach.cardioDraft', 'coach.closedSlots', 'pt.garminSync', 'coach.push', 'coach.prodN', 'coach.outbox', 'coach.lv', 'coach.hk'];
  function wipeUserLocal(keepOut) {
    if (keepOut !== true) out = {};
    if (NATIVE) ['cancelAll', 'removeAllDeliveredNotifications'].forEach(function (m) { window.Capacitor.nativePromise('LocalNotifications', m, {}).catch(function () {}); });
    try {
      USER_KEYS.forEach(function (k) { if (keepOut !== true || k !== OUT_KEY) localStorage.removeItem(k); });
      Object.keys(localStorage).forEach(function (k) { if (k.indexOf('coach.pgtopH.') === 0) localStorage.removeItem(k); });
    } catch (e) {}
  }
  window.coachWipeLocal = wipeUserLocal;
  function bindOwner(uid) {
    try { var prev = localStorage.getItem('coach.owner'); if (prev && prev !== uid) wipeUserLocal(); localStorage.setItem('coach.owner', uid); } catch (e) {}
  }
  function hideLogin() { var h = document.getElementById('authHost'); if (h) h.remove(); }

  var started = false;
  function onSession(session) {
    if (!session) { if (!started) showLogin('login'); return; }
    hideLogin();
    if (started) { if (session.user.id !== userId) location.reload(); return; }
    started = true; userId = session.user.id; window.coachEmail = session.user.email || '';
    bindOwner(userId);
    restoreOut(); flush();
    startRealtime();
    resolveDb(db);
  }
  sb.auth.onAuthStateChange(function (ev, session) {
    if (ev === 'PASSWORD_RECOVERY') { showRecovery(); return; }
    if (ev === 'SIGNED_OUT') { location.reload(); return; }
    onSession(session);
  });
  sb.auth.getSession().then(function (r) { onSession(r.data && r.data.session); });

  /* no.andha.coach://innlogging?code=… (e-post) tas her. Resten (trening, idag, fremgang, skann) går til app.js. */
  if (NATIVE) {
    window.coachUrlQ = [];
    window.Capacitor.addListener('App', 'appUrlOpen', async function (e) {
      var m = /^no\.andha\.coach:\/\/([a-z]+)\/?(?:\?([^#]*))?(?:#(.*))?$/i.exec((e && e.url) || ''); if (!m) return;
      var host = m[1].toLowerCase();
      if (host !== 'innlogging') { if (window.coachOnUrl) window.coachOnUrl(host); else window.coachUrlQ.push(host); return; }
      var code = new URLSearchParams(m[2] || '').get('code'), r = null;
      try { r = code ? await sb.auth.exchangeCodeForSession(code) : null; } catch (er) { r = null; }
      if ((!r || r.error) && !started) showLogin('login', '<div class="notice info">Lenken er brukt, for gammel eller åpnet på en annen telefon. Er du ny, prøv å logge inn. Skal du bytte passord, be om en ny lenke.</div>');
    });
  }

  /* ---------- claude.use()-grensesnittet ---------- */
  /* iPhone-appen har ingen nedlastinger: filen legges midlertidig på telefonen og åpnes i delingsarket (Lagre i Filer, AirDrop …). */
  if (NATIVE) window.coachShareFile = async function (blob, name) {
    function cap(p, m, a) { return window.Capacitor.nativePromise(p, m, a); }
    var b64 = await new Promise(function (res, rej) { var r = new FileReader(); r.onload = function () { res(String(r.result).split(',')[1] || ''); }; r.onerror = function () { rej(r.error); }; r.readAsDataURL(blob); });
    var f = await cap('Filesystem', 'writeFile', { path: name, data: b64, directory: 'CACHE' });
    try { await cap('Share', 'share', { files: [f.uri] }); }
    catch (e) { if (/cancel/i.test((e && e.message) || '')) { var x = new Error('Avbrutt'); x.name = 'AbortError'; x.code = 'declined'; throw x; } throw e; }
    finally { cap('Filesystem', 'deleteFile', { path: name, directory: 'CACHE' }).catch(function () {}); }
  };
  var downloads = {
    save: async function (o) {
      var blob = o.data instanceof Blob ? o.data : new Blob([typeof o.data === 'string' ? o.data : JSON.stringify(o.data)], { type: 'application/json' });
      if (NATIVE) { await window.coachShareFile(blob, o.filename || 'coach.json'); return { ok: true }; }
      var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = o.filename || 'coach.json';
      document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
      return { ok: true };
    }
  };
  var user = {
    isOwner: function () { return true; }, canEdit: function () { return true; }, can: function () { return true; },
    id: async function () { return userId; }, me: async function () { return { id: userId }; }, profiles: async function () { return {}; }
  };
  window.COACH_STANDALONE = true;
  /* Utlogging: fjern pushvarsler for denne enheten mens vi fortsatt er logget inn (ellers får enheten varsler for
     forrige bruker), tøm lokale brukerdata, og logg ut. */
  window.coachSignOut = async function () {
    try {
      var rg = navigator.serviceWorker && await navigator.serviceWorker.getRegistration();
      var ps = rg && rg.pushManager && await rg.pushManager.getSubscription();
      if (ps) { try { await sb.from('push_subs').delete().eq('endpoint', ps.endpoint); } catch (e1) {} try { await ps.unsubscribe(); } catch (e2) {} }
    } catch (e) {}
    /* Send det som venter først. Rekker det ikke fram, blir det liggende til samme bruker logger inn igjen (slettes hvis en annen gjør det). */
    flush(); for (var i = 0; i < 25 && Object.keys(out).length; i++) await sleep(200);
    wipeUserLocal(Object.keys(out).length > 0);
    return sb.auth.signOut();
  };
  window.claude = {
    use: function (name) {
      if (name === 'db') return dbReady;
      if (name === 'user') return dbReady.then(function () { return user; });
      if (name === 'downloads') return Promise.resolve(downloads);
      return Promise.resolve(null);
    }
  };
})();
