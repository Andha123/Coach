  /* ====================================================================
   * Tren nå, treningsprogrammer, øvelsesbibliotek og del økta.
   * Ligger i egen fil og settes inn i app.js av build.js (samme lukking, så alt i app.js kan brukes).
   * ==================================================================== */
  var NI = {
    minus: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 12h12"/></svg>', plus: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 6v12M6 12h12"/></svg>',
    left: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 5.5L8 12l6.5 6.5"/></svg>', right: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 5.5L16 12l-6.5 6.5"/></svg>',
    play: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l10.5-6.5z"/></svg>', share: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V4M8 7.5L12 3.5l4 4M6 11H5v9h14v-9h-1"/></svg>',
    plan: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5h14v15H5zM5 9.5h14M9 3v4M15 3v4M8.5 14l2 2 4-4"/></svg>', kropp: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="4.8" r="2.3"/><path d="M5 9.5l7-1 7 1M12 8.5v6M12 14.5L8.5 21M12 14.5l3.5 6.5"/></svg>'
  };
  function komma(v) { return v === null || v === undefined || v === '' ? '' : String(v).replace('.', ','); }

  /* ---------- Stang: skiver per side ---------- */
  var STANG_RE = /barbell|^(bench press|(incline|decline|close-grip) bench press|overhead press|push press|back squat|front squat|deadlift|sumo deadlift|romanian deadlift|stiff-leg deadlift|rack pull|good morning|hip thrust|pendlay row|floor press|power clean|clean and jerk|snatch|thruster)/i;
  function isBarbell(name) { var lx = libFor(name), n = lx ? lx.name : name; return STANG_RE.test(n) && !/smith|dumbbell|machine|kettlebell|cable|band only/i.test(n); }
  /* Øvelser som kan gjøres med eller uten vekt: tomt kg-felt betyr kroppsvekt (programmet «Bare kroppsvekt» stoppet på «Skriv vekten først»). */
  var UTEN_RE = /lunge|step-up|glute bridge|split squat|sissy squat|freehand|calf raise|glute[- ]ham|hyperextension|kneeling (jump )?squat|high box squat|elevated back/i;
  function kanUtenVekt(name) { if (bwFactor(name) !== null) return true; var x = libFor(name), n = x ? x.name : name; return UTEN_RE.test(n) && !/barbell|dumbbell|smith|machine|cable|kettlebell|weighted|seated|leg press/i.test(n); }
  function platesFor(kg) {
    var side = (kg - 20) / 2, out = []; if (!(side >= 0)) return null;
    [25, 20, 15, 10, 5, 2.5, 1.25].forEach(function (p) { while (side >= p - 1e-6) { out.push(p); side -= p; } });
    return side > 0.01 || out.length > 9 ? null : out;
  }
  function platesHtml(name, kg) {
    if (!isBarbell(name) || kg === null || kg < 20) return '';
    var p = platesFor(kg); if (!p) return '';
    if (!p.length) return '<div class="tnplates"><span>Bare stanga (20 kg)</span></div>';
    return '<div class="tnplates"><span class="tnbar" aria-hidden="true">' + p.map(function (x) { return '<i class="pl' + String(x).replace('.', '') + '"></i>'; }).join('') + '</span><span>På hver side: <b>' + p.map(komma).join(' + ') + '</b></span></div>';
  }

  /* ---------- Tren nå ----------
   * Ett sett om gangen med stor figur, store knapper og hviletimer. Skriver rett i det vanlige utkastet, så loggen,
   * autolagringen og forslagene er de samme. Øvelser og sett slås alltid opp med fast id (uid). */
  function openGuide() {
    var d0 = loadDraft(); if (!d0.exercises.length) { toast('Legg til en øvelse først'); return; }
    dropKeyboard();
    var st = { ex: null, set: null, w: '', r: '', hvilte: false }, lock = null, tick = 0;
    function exs() { return ensureIds(loadDraft()).exercises.filter(function (e) { return e.name.trim(); }); }
    function open(e) { return e.sets.find(function (x) { return !x.done && !String(x.r || '').trim(); }) || e.sets.find(function (x) { return !x.done; }) || null; }
    function curEx() { return exs().find(function (e) { return e.uid === st.ex; }) || null; }
    function pickEx(e) { st.ex = e ? e.uid : null; var s = e && open(e); pickSet(e, s || (e && e.sets[e.sets.length - 1])); }
    function pickSet(e, s) {
      st.set = s ? s.uid : null; st.w = ''; st.r = ''; if (!s) return;
      var j = e.sets.indexOf(s), d = loadDraft(), rec = recFor(e.name, d), last = histFor(e.name, d.editId, d.volume)[0], p = rec && rec.plan[Math.min(j, rec.plan.length - 1)], l = last && last.sets[Math.min(j, last.sets.length - 1)], prev = e.sets[j - 1];
      st.w = String(s.w || '').trim() || (prev && prev.done && String(prev.w || '').trim() && !(rec && rec.plan.some(function (x) { return x.w !== rec.plan[0].w; })) ? prev.w : p && p.w !== null ? komma(p.w) : l && l.weightKg ? komma(l.weightKg) : prev ? prev.w || '' : '');
      st.r = String(s.r || '').trim() || (p && p.r ? komma(p.r) : l && l.reps ? komma(l.reps) : prev && prev.r ? prev.r : e.mal ? String(e.mal).split(/[–-]/)[0] : isTimed(e.name) ? '30' : '10');
    }
    pickEx(exs().find(open) || exs()[0]);
    var pg = openPage('Tren nå', function (body, draw) {
      if (!body.firstChild) {
        body.classList.add('tnbody');
        body.innerHTML = '<div class="tn"><div class="tnprog"></div><div class="tnart"></div><div class="tnh"></div><div class="tnsets" role="group" aria-label="Sett"></div><div class="tnwork"></div><div class="tnnav"></div></div>';
        bind(body);
      }
      tegn(body);
    }, { backLabel: 'Tilbake' });
    if (!pg) return;
    var root = pg.querySelector('.pgbody');
    try { if (navigator.wakeLock) navigator.wakeLock.request('screen').then(function (l) { lock = l; if (!pg.isConnected) l.release(); }).catch(function () {}); } catch (e) {}
    tick = setInterval(function () {
      if (!pg.isConnected || pg.classList.contains('out')) { clearInterval(tick); try { if (lock) lock.release(); } catch (e) {} if (S.view === 'trening') renderTraining(); return; }
      var c = root.querySelector('[data-tnclock]'); if (c) tickTxt(c, elapsedTxt(loadDraft()));
      var hv = root.querySelector('.tnrest'); if (!hv) return;
      var left = restLeft(loadDraft());
      if (left === null || left <= 0) { ferdigHvilt(); return; }
      tickTxt(hv.querySelector('b'), restTxt(left)); ring(hv, left);
    }, 250);
    function ring(hv, left) { var c = hv.querySelector('.tnr2'), tot = Math.max(st.tot || restDefault(), left); if (c) c.style.strokeDashoffset = String(339.3 * (1 - left / tot)); }
    function ferdigHvilt() { var d = loadDraft(); delete d.restUntil; saveDraft(); haptic('success'); st.hvilte = true; tegn(root); }
    function neste() { var L = exs(), i = L.findIndex(function (e) { return e.uid === st.ex; }); return L.slice(i + 1).find(open) || L.find(open) || null; }
    /* Det som byttes, toner over: en stille kopi av det gamle ligger oppå og toner ut mens det nye toner inn. Kopiene ligger
       utenfor .pgbody og uten data-merker, så verken trykk, klokka eller oppslag i siden kan treffe dem. */
    function bytt(el, html, ny) {
      if (el._h === html && !ny) return false;
      if (el._h != null && el.offsetHeight && pg.classList.contains('in') && el.animate) {
        var g = el.cloneNode(true), r = el.getBoundingClientRect(), q = pg.getBoundingClientRect(), o = getComputedStyle(el).opacity, ms = MOTION ? 200 : 100;
        [g].concat([].slice.call(g.querySelectorAll('*'))).forEach(function (n) { [].slice.call(n.attributes).forEach(function (a) { if (a.name === 'id' || a.name.indexOf('data-') === 0) n.removeAttribute(a.name); }); if (n.classList.contains('extre')) n.dataset.paa = '1'; });
        var fra = el.querySelectorAll('canvas'), til = g.querySelectorAll('canvas'); if (fra.length && window.COACH_TRE_TEGN) window.COACH_TRE_TEGN();
        fra.forEach(function (c, i) { try { til[i].width = c.width; til[i].height = c.height; til[i].getContext('2d').drawImage(c, 0, 0); } catch (e) {} });
        var gi = g.querySelectorAll('input'); el.querySelectorAll('input').forEach(function (x, i) { gi[i].value = x.value; });
        var ytre = document.createElement('div'); ytre.className = 'tn tnkopi'; ytre.appendChild(g); g = ytre; g.setAttribute('aria-hidden', 'true'); g.inert = true;
        g.style.cssText = 'left:' + (r.left - q.left) + 'px;top:' + (r.top - q.top) + 'px;width:' + r.width + 'px;height:' + r.height + 'px';
        pg.appendChild(g); g.animate([{ opacity: o }, { opacity: 0 }], { duration: ms, easing: 'ease-in-out', fill: 'forwards' }); setTimeout(function () { g.remove(); }, ms + 20);
        if (el._inn) el._inn.cancel(); el._inn = el.animate([{ opacity: 0 }, { opacity: 1 }], { duration: ms, easing: 'ease-out' });
      }
      el.innerHTML = html; el._h = html; return true;
    }
    function tegn(b) {
      var L = exs(), d = loadDraft(), e = curEx(); if (!L.length) { closePage(pg); return; }
      if (!e) { pickEx(L.find(open) || L[0]); e = curEx(); }
      var i = L.indexOf(e), alle = !L.some(open), left = restLeft(d), hvil = left !== null && left > 0, x = libFor(e.name);
      bytt(b.querySelector('.tnprog'), '<div class="tnseg">' + L.map(function (q) { var n = q.sets.length || 1, f = q.sets.filter(function (s) { return s.done; }).length; return '<button type="button" data-tnex="' + q.uid + '" aria-label="' + esc(q.name) + ', ' + f + ' av ' + n + ' sett"' + (q === e ? ' class="on"' : '') + '><i style="transform:scaleX(' + f / n + ')"></i></button>'; }).join('') + '</div>' +
        '<div class="tnmeta"><span>Øvelse ' + (i + 1) + ' av ' + L.length + '</span>' + (d.startedAt ? '<span data-tnclock>' + elapsedTxt(d) + '</span>' : '') + '</div>');
      b.classList.toggle('fin', alle && !hvil);
      var art = b.querySelector('.tnart'); if (art.dataset.k !== e.uid + e.name) { art.dataset.k = e.uid + e.name; bytt(art, x ? exArtCard(x) : '<div class="tnph">' + exThumb(e.name, 'lg') + '</div>', true); }
      var last = histFor(e.name, d.editId, d.volume)[0], rec = recFor(e.name, d);
      bytt(b.querySelector('.tnh'), '<h3>' + esc(e.name) + '</h3><p>' + (last ? 'Sist: ' + esc(last.sets.slice(0, 4).map(function (x) { return setTxt(x, e.name); }).join(', ')) : e.mal ? 'Mål: ' + e.sets.length + ' × ' + esc(e.mal) + (isTimed(e.name) ? ' sek' : ' reps') : 'Ny øvelse') + (rec && rec.badge ? ' <span class="exrecb">' + esc(rec.badge) + '</span>' : '') + '</p>');
      bytt(b.querySelector('.tnsets'), e.sets.map(function (s, j) { var on = s.uid === st.set && !hvil; return '<button type="button" data-tnset="' + s.uid + '" class="' + (s.done ? 'done' : '') + (on ? ' on' : '') + '" aria-pressed="' + on + '" aria-label="Sett ' + (j + 1) + (s.done ? ', gjort' : '') + '">' + (s.done ? '<b>' + (isTimed(e.name) && !String(s.w || '').trim() ? esc(komma(s.r)) + ' sek' : (esc(komma(s.w)) || (kanUtenVekt(e.name) ? 'KV' : '–')) + ' × ' + esc(komma(s.r))) + '</b>' : 'Sett ' + (j + 1)) + '</button>'; }).join('') + '<button type="button" class="tnadd" data-tn="addset" aria-label="Legg til sett">' + NI.plus + '</button>');
      var s = e.sets.find(function (q) { return q.uid === st.set; }), w = b.querySelector('.tnwork'), bw = bwFactor(e.name) !== null, tm = isTimed(e.name), h;
      if (hvil) {
        var n = open(e) ? e : neste(), ns = n && open(n);
        h = '<div class="tnrest" role="timer"><div class="tnring"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="54"/><circle class="tnr2" cx="60" cy="60" r="54"/></svg><span>Hvile</span><b>' + restTxt(left) + '</b></div><div class="tnrs"><p>' + (ns ? 'Neste: <b>' + esc(n === e ? 'sett ' + (e.sets.indexOf(ns) + 1) : n.name) + '</b>' : 'Siste sett er tatt') + '</p><div class="row"><button type="button" class="btn sm" data-tn="r-" aria-label="15 sekunder kortere">−15</button><button type="button" class="btn sm" data-tn="r+" aria-label="15 sekunder lengre">+15</button></div><button type="button" class="btn primary" data-tn="klar">Jeg er klar</button></div></div>';
      } else if (alle) {
        h = '<div class="tnfin"><h3>Alle sett er tatt</h3><div class="lgtot">' + (draftVolume(d) ? '<div><span>Totalt løftet</span><b>' + kgTxt(Math.round(draftVolume(d))) + '</b></div>' : '') + '<div><span>Sett</span><b>' + draftSetCount(d) + '</b></div><div><span>Tid</span><b>' + (elapsedTxt(d) || '–') + '</b></div></div><button type="button" class="btn primary tnbig" data-tn="lagre">Lagre økta</button><button type="button" class="btn ghost" data-tn="flere">Legg til en øvelse</button></div>';
      } else if (!s) { h = ''; }
      else {
        var kg = E.num(st.w);
        function felt(f, v, u, lab) { return '<div class="tnstep"><button type="button" data-tn="' + f + '-" aria-label="Mindre ' + lab + '">' + NI.minus + '</button><label class="unitin" data-set="' + e.sets.indexOf(s) + '"><input class="input" data-f="' + f + '" inputmode="decimal" value="' + esc(komma(v)) + '" placeholder="' + (f === 'w' && kanUtenVekt(e.name) ? 'KV' : '–') + '" aria-label="' + lab + '"><span>' + u + '</span></label><button type="button" data-tn="' + f + '+" aria-label="Mer ' + lab + '">' + NI.plus + '</button></div>'; }
        h = '<div class="tnsteps">' + felt('w', st.w, bw ? '+kg' : 'kg', 'vekt') + felt('r', st.r, tm ? 'sek' : 'reps', tm ? 'sekunder' : 'reps') + '</div><div class="tnpl">' + platesHtml(e.name, kg) + '</div>' +
          '<button type="button" class="btn primary tnbig" data-tn="ferdig">' + (s.done ? 'Lagre endringen' : 'Sett ' + (e.sets.indexOf(s) + 1) + ' ferdig') + '</button>';
      }
      if (w._h0 !== h) { bytt(w, h, true); w._h0 = h; kpEnhance(w); if (hvil) ring(w.querySelector('.tnrest'), left); }
      bytt(b.querySelector('.tnnav'), '<button type="button" class="btn ghost sm" data-tn="forrige"' + (i ? '' : ' disabled') + '>' + NI.left + 'Forrige</button><button type="button" class="btn ghost sm" data-tn="historikk">Historikk</button><button type="button" class="btn ghost sm" data-tn="neste"' + (i < L.length - 1 ? '' : ' disabled') + '>Neste' + NI.right + '</button>');
    }
    function bind(b) {
      b.addEventListener('input', function (ev) { var f = ev.target.dataset.f; if (f !== 'w' && f !== 'r') return; st[f] = ev.target.value; b.querySelector('.tnwork')._h0 = null; if (f === 'w') { var e = curEx(); if (e) b.querySelector('.tnpl').innerHTML = platesHtml(e.name, E.num(st.w)); } });
      b.addEventListener('click', function (ev) {
        var q = ev.target.closest('[data-tnex],[data-tnset],[data-tn]'); if (!q || q.disabled) return;
        var L = exs(), e = curEx(), d = loadDraft();
        if (q.dataset.tnex) { pickEx(L.find(function (x) { return x.uid === q.dataset.tnex; })); if (KP.el) kpClose(); return tegn(b); }
        if (!e) return;
        if (q.dataset.tnset) { delete d.restUntil; saveDraft(); pickSet(e, e.sets.find(function (x) { return x.uid === q.dataset.tnset; })); return tegn(b); }
        var a = q.dataset.tn, i = L.indexOf(e);
        if (a === 'w-' || a === 'w+' || a === 'r-' || a === 'r+') {
          if (b.querySelector('.tnrest')) { hvile(a === 'r+' ? 15 : -15); return; }
          var f = a[0], v = E.num(st[f]), steg = f === 'r' ? (isTimed(e.name) ? 5 : 1) : (v !== null && v < 12 ? 1 : 2.5);
          v = v === null ? (f === 'w' ? (kanUtenVekt(e.name) ? (a === 'w+' ? 2.5 : null) : isBarbell(e.name) ? 20 : 5) : 8) : Math.max(f === 'r' ? 1 : 0, Math.round((v + (a[1] === '+' ? steg : -steg)) * 100) / 100);
          if (f === 'w' && v === 0 && kanUtenVekt(e.name)) v = null;
          st[f] = v === null ? '' : komma(v); haptic();
          var inp = b.querySelector('.tnwork input[data-f="' + f + '"]'); if (inp) inp.value = st[f]; b.querySelector('.tnwork')._h0 = null;
          if (f === 'w') b.querySelector('.tnpl').innerHTML = platesHtml(e.name, E.num(st.w)); return;
        }
        if (a === 'ferdig') {
          if (KP.el) kpClose();
          var s = e.sets.find(function (x) { return x.uid === st.set; }); if (!s) return;
          if (E.num(st.r) === null || E.num(st.r) <= 0) { toast(isTimed(e.name) ? 'Skriv hvor mange sekunder du holdt' : 'Skriv hvor mange reps du tok'); return; }
          if (E.num(st.w) === null && !kanUtenVekt(e.name)) { toast('Skriv vekten først'); return; }
          var var0 = s.done; s.w = st.w; s.r = st.r; s.done = true;
          if (!open(e)) e.folded = true;
          if (!var0 && exs().some(open)) { st.tot = restDefault(); d.restUntil = Date.now() + st.tot * 1000; } else delete d.restUntil;
          haptic('success'); saveDraft(); if (open(e)) pickSet(e, open(e)); return tegn(b);
        }
        if (a === 'klar') { delete d.restUntil; saveDraft(); if (!open(e)) { var n = neste(); if (n) pickEx(n); } return tegn(b); }
        if (a === 'addset') { var l = e.sets[e.sets.length - 1] || {}; e.sets.push({ w: '', r: '' }); e.folded = false; ensureIds(d); saveDraft(); if (l.done) { delete d.restUntil; pickSet(e, e.sets[e.sets.length - 1]); } return tegn(b); }
        if (a === 'forrige' || a === 'neste') { var t = L[i + (a === 'neste' ? 1 : -1)]; if (t) { if (KP.el) kpClose(); pickEx(t); tegn(b); } return; }
        if (a === 'historikk') { openExHistory(e.name); return; }
        if (a === 'flere') { closePage(pg); renderTraining(); setTimeout(function () { openExercisePicker(loadDraft().split); }, 340); return; }
        if (a === 'lagre') { q.disabled = true; closePage(pg); renderTraining(); setTimeout(function () { saveStrength(); }, 340); }
      });
    }
    function hvile(dl) {
      var d = loadDraft(), v = Math.max(Date.now() + 1000, Math.max(Date.now(), d.restUntil || 0) + dl * 1000); d.restUntil = v; st.tot = Math.max(st.tot || 0, Math.ceil((v - Date.now()) / 1000));
      try { localStorage.setItem('coach.restSec', String(Math.max(15, Math.min(600, restDefault() + dl)))); } catch (e) {}
      saveDraft(); var hv = root.querySelector('.tnrest'); if (hv) { tickTxt(hv.querySelector('b'), restTxt(restLeft(d))); ring(hv, restLeft(d)); }
    }
    var fh = ferdigHvilt; ferdigHvilt = function () { var e = curEx(); fh(); if (e && !open(e)) { var n = neste(); if (n) { pickEx(n); tegn(root); } } };
  }

  /* ---------- Treningsprogrammer ----------
   * Hver muskel to ganger i uka og 10–20 sett per uke for viderekomne (Schoenfeld mfl. 2016 og 2017, ACSM 2009). */
  function dag(name, focus, ex) { return { name: name, focus: focus, exercises: ex.map(function (x) { return { name: x[0], sets: x[1], reps: x[2] }; }) }; }
  var PROGRAMMER = [
    { id: 'full2', name: 'Fullkropp, 2 dager', niva: 'Ny eller lite tid', om: 'To økter som dekker hele kroppen. Nok til god fremgang det første året.', uke: 2, days: [
      dag('Fullkropp A', 'Knebøy og press', [['Back squat', 3, '6–10'], ['Bench press', 3, '6–10'], ['Seated cable row', 3, '8–12'], ['Lateral raise', 2, '12–15'], ['Plank', 2, '30–60']]),
      dag('Fullkropp B', 'Markløft og drag', [['Romanian deadlift', 3, '8–10'], ['Lat pulldown', 3, '8–12'], ['Seated dumbbell shoulder press', 3, '8–12'], ['Leg press', 3, '10–12'], ['Dumbbell curl', 2, '10–12']])] },
    { id: 'full3', name: 'Fullkropp, 3 dager', niva: 'Passer de fleste', om: 'Hver muskel trenes tre ganger i uka med korte, tunge økter.', uke: 3, days: [
      dag('Fullkropp A', 'Knebøy og benkpress', [['Back squat', 3, '5–8'], ['Bench press', 3, '5–8'], ['Seated cable row', 3, '8–12'], ['Lateral raise', 3, '12–15'], ['Triceps pushdown', 2, '10–15']]),
      dag('Fullkropp B', 'Markløft og skulderpress', [['Romanian deadlift', 3, '6–10'], ['Overhead press', 3, '6–10'], ['Lat pulldown', 3, '8–12'], ['Leg extension', 3, '10–15'], ['Dumbbell curl', 3, '8–12']]),
      dag('Fullkropp C', 'Beinpress og skråbenk', [['Leg press', 3, '8–12'], ['Incline dumbbell press', 3, '8–12'], ['Dumbbell row', 3, '8–12'], ['Lying leg curl', 3, '10–15'], ['Standing calf raise', 3, '10–15'], ['Cable crunch', 2, '10–15']])] },
    { id: 'over4', name: 'Overkropp og bein, 4 dager', niva: 'Har trent en stund', om: 'To overkroppsøkter og to beinøkter. God plass til både tungt og lett.', uke: 4, days: [
      dag('Overkropp A', 'Tungt', [['Bench press', 4, '5–8'], ['Barbell row', 4, '6–10'], ['Overhead press', 3, '6–10'], ['Lat pulldown', 3, '8–12'], ['EZ-bar curl', 3, '8–12'], ['Triceps pushdown', 3, '10–15']]),
      dag('Bein A', 'Knebøy', [['Back squat', 4, '5–8'], ['Romanian deadlift', 3, '8–10'], ['Leg extension', 3, '10–15'], ['Seated leg curl', 3, '10–15'], ['Standing calf raise', 4, '10–15']]),
      dag('Overkropp B', 'Flere reps', [['Incline dumbbell press', 4, '8–12'], ['Pull-up', 4, '6–10'], ['Lateral raise', 4, '12–20'], ['Seated cable row', 3, '10–12'], ['Hammer curl', 3, '10–12'], ['Overhead cable triceps extension', 3, '10–15']]),
      dag('Bein B', 'Markløft', [['Deadlift', 3, '4–6'], ['Bulgarian split squat', 3, '8–12'], ['Hip thrust', 3, '8–12'], ['Lying leg curl', 3, '10–15'], ['Seated calf raise', 4, '12–20'], ['Hanging leg raise', 3, '8–15']])] },
    { id: 'ppl', name: 'Push, pull og bein', niva: '3 eller 6 dager', om: 'Rullerer i rekkefølge. Tre dager i uka vedlikeholder og bygger rolig, seks dager gir mest volum.', uke: 3, days: [
      dag('Push', 'Bryst, skuldre, triceps', [['Bench press', 4, '5–8'], ['Seated dumbbell shoulder press', 3, '8–12'], ['Incline dumbbell press', 3, '8–12'], ['Lateral raise', 4, '12–20'], ['Cable fly', 3, '10–15'], ['Triceps pushdown', 3, '10–15']]),
      dag('Pull', 'Rygg, biceps, bakre skulder', [['Pull-up', 4, '6–10'], ['Barbell row', 4, '6–10'], ['Lat pulldown', 3, '10–12'], ['Face pull', 3, '12–20'], ['EZ-bar curl', 3, '8–12'], ['Hammer curl', 3, '10–12']]),
      dag('Bein', 'Lår, sete, legger', [['Back squat', 4, '5–8'], ['Romanian deadlift', 3, '8–10'], ['Leg press', 3, '10–12'], ['Lying leg curl', 3, '10–15'], ['Standing calf raise', 4, '10–15'], ['Cable crunch', 3, '10–15']])] },
    { id: 'hjemme', name: 'Hjemme med manualer, 3 dager', niva: 'Trenger manualer og benk', om: 'Hele kroppen uten apparater.', uke: 3, days: [
      dag('Fullkropp A', 'Bein og bryst', [['Goblet squat', 3, '8–12'], ['Dumbbell bench press', 3, '8–12'], ['Dumbbell row', 3, '8–12'], ['Lateral raise', 3, '12–15'], ['Plank', 3, '30–60']]),
      dag('Fullkropp B', 'Hofter og skuldre', [['Reverse lunge', 3, '8–12'], ['Seated dumbbell shoulder press', 3, '8–12'], ['Dumbbell pullover', 3, '10–12'], ['Dumbbell curl', 3, '8–12'], ['Overhead dumbbell extension', 3, '10–12']]),
      dag('Fullkropp C', 'Ett bein og skråbenk', [['Bulgarian split squat', 3, '8–12'], ['Incline dumbbell press', 3, '8–12'], ['Rear delt fly', 3, '12–15'], ['Hammer curl', 3, '10–12'], ['Side plank', 2, '20–40']])] },
    { id: 'kropp', name: 'Bare kroppsvekt, 3 dager', niva: 'Trenger en stang å henge i', om: 'Ingen vekter. Legg på reps, og så ekstra vekt når det blir lett.', uke: 3, days: [
      dag('Fullkropp A', 'Press', [['Push-up', 4, '8–20'], ['Walking lunge', 3, '10–16'], ['Inverted row', 4, '6–12'], ['Plank', 3, '30–60']]),
      dag('Fullkropp B', 'Drag', [['Pull-up', 4, '3–10'], ['Glute bridge', 4, '12–20'], ['Bench dips', 3, '8–15'], ['Dead bug', 3, '8–12']]),
      dag('Fullkropp C', 'Alt', [['Chin-up', 4, '3–10'], ['Step-up', 3, '10–15'], ['Push-up', 3, '8–20'], ['Hanging leg raise', 3, '6–12']])] }
  ];
  window.COACH_PROGRAMMER = PROGRAMMER;
  function aktivPlan() { return (S.plans || []).find(function (p) { return p.active && (p.days || []).some(function (d) { return (d.exercises || []).length; }); }) || null; }
  function planSett(day) { return (day.exercises || []).reduce(function (a, e) { return a + (E.num(e.sets) || 3); }, 0); }
  function planMin(day) { return Math.round((planSett(day) * 2.6 + 6) / 5) * 5; }
  /* Neste dag = den etter dagen du sist trente i dette programmet. */
  function nestePlanDag(p) {
    var days = p.days.filter(function (d) { return (d.exercises || []).length; }), t0 = String(p.createdAt || '').slice(0, 10);
    var w = doneWorkouts().find(function (x) { return x.date >= t0 && days.some(function (d) { return C.norm(d.name) === C.norm(String(x.title || '').replace(/\s*\(volum\)$/i, '')); }); });
    var i = w ? days.findIndex(function (d) { return C.norm(d.name) === C.norm(String(w.title).replace(/\s*\(volum\)$/i, '')); }) : -1;
    return { day: days[(i + 1) % days.length], i: (i + 1) % days.length, n: days.length, sist: w || null, idag: !!(w && w.date === today()) };
  }
  function planCardHtml() {
    var p = aktivPlan(); if (!p) return '';
    var n = nestePlanDag(p), ex = n.day.exercises;
    return '<div class="gcard plankort"><button type="button" class="pkh" data-pk="apne"><span>' + esc(p.name) + '</span><em>' + (n.idag ? 'Trent i dag' : 'Dag ' + (n.i + 1) + ' av ' + n.n) + '</em>' + NI.right + '</button><div class="pkb"><div class="grow"><b>' + (n.idag ? 'Neste gang: ' : '') + esc(n.day.name) + '</b><span>' + (n.day.focus ? esc(n.day.focus) + ' · ' : '') + ex.length + ' øvelser · ca. ' + planMin(n.day) + ' min</span></div></div><div class="pkx">' + ex.slice(0, 6).map(function (e) { return exThumb(e.name, 'lg'); }).join('') + '</div><button type="button" class="btn ' + (n.idag ? '' : 'primary') + '" data-pk="start">' + NI.play + 'Start økta</button></div>';
  }
  /* Én rad på I dag når du følger et program og ikke har trent ennå. */
  function planRadHtml() {
    var p = appMode() === 'begge' && aktivPlan(); if (!p) return ''; var d = S.draft, live = d && draftHasValues(d) && !d.editId, n = nestePlanDag(p); if (n.idag && !live) return '';
    return '<button type="button" class="planrad" data-pk="' + (live ? 'fortsett' : 'start') + '">' + exThumb((live ? d.exercises[0] : n.day.exercises[0]).name, 'lg') + '<span class="grow"><b>' + esc(live ? draftTitle(d) : n.day.name) + '</b><em>' + (live ? 'Økt i gang · ' + draftSetCount(d) + ' sett' : 'Neste økt · ca. ' + planMin(n.day) + ' min') + '</em></span><i>' + NI.play + '</i></button>';
  }
  function bindPlanCard(v) { v.querySelectorAll('[data-pk]').forEach(function (b) { b.onclick = function () { var p = aktivPlan(); if (!p) return; if (b.dataset.pk === 'fortsett') { go('trening'); setTimeout(openGuide, 380); } else if (b.dataset.pk === 'apne') openProgram(p); else startPlanDag(nestePlanDag(p).day); }; }); }
  function startPlanDag(day) {
    var d = loadDraft();
    if (draftHasValues(d)) { toast('Du har allerede en økt i gang'); closeAllPages(); go('trening'); return; }
    if (d.exercises.length) backupDraft(d);
    var nd = newDraft(); nd.split = splitOf(day.name) || ''; nd.title = day.name;
    nd.exercises = day.exercises.map(function (e) { var n = Math.max(1, Math.min(8, E.num(e.sets) || 3)), s = []; for (var j = 0; j < n; j++) s.push({ w: '', r: '' }); return { name: e.name, sets: s, mal: e.reps || '' }; });
    nd.startedAt = Date.now(); nd.timeManual = true; S.draft = ensureIds(nd); S.trType = 'styrke'; S.trTab = 'logg'; saveDraft(true);
    closeAllPages(); if (S.view !== 'trening') go('trening'); else renderTraining();
    setTimeout(openGuide, 420);
  }
  function ukeSett(p) {
    var M = {}, runder = (p.sessionsPerWeek || p.uke || p.days.length) / p.days.length;
    p.days.forEach(function (d) { (d.exercises || []).forEach(function (e) { var x = libFor(e.name); if (!x || !x.muscles) return; var n = E.num(e.sets) || 3, sett = {}; (x.muscles[0] || []).forEach(function (m) { m = mkey(m); if (!sett[m]) { sett[m] = 1; M[m] = (M[m] || 0) + n * runder; } }); (x.muscles[1] || []).forEach(function (m) { m = mkey(m); if (!sett[m]) { sett[m] = 1; M[m] = (M[m] || 0) + n * runder / 2; } }); }); });
    return M;
  }
  function openPrograms() {
    openPage('Treningsprogrammer', function (body) {
      var a = aktivPlan();
      body.innerHTML = '<p class="small muted" style="margin:0 2px 14px">Velg et program, så ligger neste økt klar på Trening. Vekt og reps foreslås ut fra det du løfter.</p>' +
        (a && !PROGRAMMER.some(function (p) { return p.name === a.name; }) ? '<button type="button" class="gcard prog on" data-prog="-1"><span class="grow"><b>' + esc(a.name) + '</b><em>Programmet du følger nå</em></span><i class="pgok">Aktivt</i></button>' : '') +
        PROGRAMMER.map(function (p, i) { var on = a && a.name === p.name; return '<button type="button" class="gcard prog' + (on ? ' on' : '') + '" data-prog="' + i + '"><span class="pgx">' + p.days[0].exercises.slice(0, 3).map(function (e) { return exThumb(e.name, 'lg'); }).join('') + '</span><span class="grow"><b>' + esc(p.name) + '</b><em>' + esc(p.niva) + '</em><span>' + esc(p.om) + '</span></span>' + (on ? '<i class="pgok">Aktivt</i>' : '') + '</button>'; }).join('');
      body.querySelectorAll('[data-prog]').forEach(function (b) { b.onclick = function () { var i = +b.dataset.prog, p = PROGRAMMER[i]; openProgram(i < 0 || (a && a.name === p.name) ? a : p); }; });
    }, { backLabel: 'Tilbake' });
  }
  function openProgram(p) {
    openPage(p.name, function (body, draw) {
      var a = aktivPlan(), on = !!(a && (a.id === p.id || a.name === p.name)), q = on ? a : p, M = ukeSett(q), N = EXLIB.muscleNames || {}, ks = Object.keys(M).sort(function (x, y) { return M[y] - M[x]; }), hi = Math.max.apply(null, ks.map(function (k) { return M[k]; }).concat([1]));
      body.innerHTML = (p.om || q.goal ? '<p class="small muted" style="margin:0 2px 10px">' + esc(p.om || q.goal) + '</p>' : '') +
        '<div class="gcard ukes"><h3>Sett per uke</h3>' + ks.slice(0, 9).map(function (k) { return '<div class="ukr"><span>' + esc(N[k] || k) + '</span><i><b style="transform:scaleX(' + (M[k] / hi).toFixed(3) + ')"></b></i><em>' + fmt(M[k], 1) + '</em></div>'; }).join('') + '<p class="small faint" style="margin:8px 0 0">Øvelser der muskelen hjelper til, teller halvt.</p></div>' +
        q.days.map(function (d, i) { return '<div class="section"><div class="pgday"><div><h3>' + esc(d.name) + '</h3><span class="small muted">' + (d.focus ? esc(d.focus) + ' · ' : '') + 'ca. ' + planMin(d) + ' min</span></div>' + (on ? '<button type="button" class="btn sm" data-dag="' + i + '">Start</button>' : '') + '</div><div class="list">' + d.exercises.map(function (e, j) { return '<div class="li pgli"><button type="button" class="pgex" data-se="' + esc(e.name) + '">' + exThumb(e.name, 'lg') + '<span class="grow"><span class="t1">' + esc(e.name) + '</span><span class="t2">' + esc(e.sets) + ' × ' + esc(e.reps) + (isTimed(e.name) ? ' sek' : ' reps') + '</span></span></button>' + (on ? '<button type="button" class="btn ghost sm" data-bytt="' + i + ',' + j + '">Bytt</button>' : '') + '</div>'; }).join('') + '</div></div>'; }).join('') +
        '<div class="pgfoot2">' + (on ? '<button type="button" class="btn ghost" id="pr_stopp">Slutt å følge programmet</button>' : '<button type="button" class="btn primary tnbig" id="pr_velg">Følg dette programmet</button>') + '</div>';
      body.querySelectorAll('[data-se]').forEach(function (b) { b.onclick = function () { visOvelse(b.dataset.se); }; });
      body.querySelectorAll('[data-dag]').forEach(function (b) { b.onclick = function () { startPlanDag(q.days[+b.dataset.dag]); }; });
      body.querySelectorAll('[data-bytt]').forEach(function (b) { b.onclick = function () { var ij = b.dataset.bytt.split(','), e = q.days[+ij[0]].exercises[+ij[1]]; byttOvelse(e.name, async function (n) { var ny = clone(aktivPlan() || q); ny.days[+ij[0]].exercises[+ij[1]].name = n; await lagrePlan(ny, ny.id); draw(); toast('Byttet til ' + n); }); }; });
      var v = body.querySelector('#pr_velg'); if (v) v.onclick = async function () { if (v.disabled) return; v.disabled = true; try { await lagrePlan(p); haptic('success'); toast('Du følger nå ' + p.name); draw(); } catch (e) { v.disabled = false; toast('Kunne ikke lagre: ' + e.message); } };
      var s = body.querySelector('#pr_stopp'); if (s) s.onclick = async function () { if (s.disabled) return; s.disabled = true; try { var c = clone(q); await lagrePlan(c, c.id, false); toast('Programmet er stoppet. Øktene dine er beholdt.'); draw(); } catch (e) { s.disabled = false; toast('Kunne ikke lagre: ' + e.message); } };
    }, { backLabel: 'Tilbake' });
  }
  async function lagrePlan(p, id, aktiv) {
    var gammel = id && (S.plans || []).find(function (x) { return x.id === id; });
    var r = await C.savePlan(ctx, { id: id || undefined, name: p.name, goal: p.om || p.goal || '', active: aktiv !== false, sessions_per_week: p.sessionsPerWeek || p.uke, days: p.days, cardio: p.cardio, notes: p.notes, created_at: gammel ? gammel.createdAt : undefined });
    S.plans = (S.plans || []).filter(function (x) { return x.id !== r.id; }).map(function (x) { return r.active && x.active ? Object.assign({}, x, { active: false }) : x; }).concat([r]);
    renderWhenIdle ? scheduleRender() : 0; return r;
  }
  /* Like øvelser: samme hovedmuskel, vanlige øvelser først. */
  function byttOvelse(name, cb) {
    var x = libFor(name), m = x && x.muscles && x.muscles[0] && x.muscles[0][0];
    var L = EXLIB.list.filter(function (y) { return y !== x && (x ? y.group === x.group && (!m || (y.muscles && (y.muscles[0] || []).indexOf(m) >= 0)) : y.cur); }).sort(function (a, b) { return (b.core - a.core) || (b.cur - a.cur) || a.name.localeCompare(b.name); }).slice(0, 40);
    openSheet('Bytt ut ' + name, function (body) {
      body.innerHTML = '<div class="list">' + L.map(function (y) { return '<button type="button" class="li" data-n="' + esc(y.name) + '">' + exThumb(y.name, 'lg') + '<div class="grow"><div class="t1">' + esc(y.name) + '</div><div class="t2">' + esc(EXLIB.groups[y.group]) + '</div></div></button>'; }).join('') + '</div>';
      body.querySelectorAll('[data-n]').forEach(function (b) { b.onclick = function () { closeSheet(); cb(b.dataset.n); }; });
    });
  }

  /* ---------- Øvelsesbibliotek ---------- */
  /* Utstyr der navnet ikke sier det (lest av fra 3D-scenene, tre-d/utstyr.py). */
  var UTSTYR_AV = {}; ([["kabel",["Lat pullover","Cable hammer curl with rope","Cable hip adduction","Pull through","Shotgun row"]],["manual",["Chest-supported row","Bulgarian split squat","Walking lunge","Reverse lunge","Step-up","Single-leg Romanian deadlift","Wrist curl","Reverse wrist curl","Alternating deltoid raise","Around the worlds","Crucifix","Cuban press","External rotation","Hammer grip incline bench press","Incline bench pull","Incline fly with a twist","Lying one-arm lateral raise","Middle back shrug","One arm bench press","One arm flat bench fly’s","One arm upright row","One-arm incline lateral raise","One-arm side lateral","Power partials","Reverse fly with external rotation","Seated side lateral raise","See-saw press (alternating side press)","Side lateral to front raise","Spell caster","Tate press","Weighted ball side bend"]],["stang",["Spider curl","Bodyweight fly","Jerk dip squat","Kneeling jump squat","Weighted jump squat"]],["maskin",["Belt squat","Standing calf raise","Calf press","Chair squat","Decline chest press","Leverage deadlift","Leverage decline chest press","Leverage high row","Leverage shrug"]],["kropp",["Sissy squat","Body tricep press","Body-up","Bottoms up","Floor glute-ham raise","Gironda sternum chins","Glute ham raise","Hyperextension with no hyperextension bench","Isometric wipers","Natural glute ham raise","Reverse hyperextension"]],["annet",["Sled push","Atlas stone trainer","Atlas stones","Backward drag","Car deadlift","Car drivers","Chain handle extension","Chain press","Circus bell","Conan's wheel","Donkey calf raise","Forward drag with press","Keg load","Log lift","Lying face down plate neck resistance","Lying face up plate neck resistance","Lying squat","One-arm long bar row","One-arm medicine ball slam","Otis-up","Plate pinch","Plate twist","Platform hamstring slides","Power stairs","Rickshaw carry","Rickshaw deadlift","Sandbag load","Seated head harness neck resistance","Seated leg tucks","Side to side chins","Single-leg high box squat","Sled overhead triceps extension","Sled row","Standing olympic plate hand squeeze","Standing towel triceps extension","Step-up with knee raise","Suspended fallout","Suspended row","Suspended split squat","Tire flip","Weighted ball hyperextension","Weighted sissy squat","Weighted squat","Wrist roller","Yoke walk"]],["kettlebell",["Turkish get-up","Alternating floor press","Alternating hang clean","Alternating renegade row","Bent press","Bottoms-up clean from the hang position","Leg-over floor press","Lunge pass through"]],["strikk",["Monster walk"]]]).forEach(function (g) { g[1].forEach(function (n) { UTSTYR_AV[n] = g[0]; }); });
  function utstyr(x) {
    var n = x.name; if (UTSTYR_AV[n]) return UTSTYR_AV[n];
    if (/kettlebell/i.test(n)) return 'kettlebell'; if (/\bbands?\b/i.test(n)) return 'strikk';
    if (/dumbbell|hammer curl|goblet|arnold|farmer|concentration curl|spider curl|^(lateral|front) raise$|^rear delt fly$|triceps kickback$|svend/i.test(n)) return 'manual';
    if (/smith|machine|leg press|hack squat|pendulum|pec deck|leg extension|leg curl|hip a[bd]duction|sled|seated calf|t-bar|preacher curl machine|captain/i.test(n)) return 'maskin';
    if (/cable|pulldown|pushdown|face pull|rope|pallof|pulley/i.test(n)) return 'kabel';
    if (x.bw !== null || x.timed || /push-?up|pull-?up|chin-?up|crunch|sit-?up|plank|bridge|jump|dead bug|burpee|leg raise|stretch|crawl/i.test(n)) return 'kropp';
    return 'stang';
  }
  var UTSTYR = [['', 'Alt utstyr'], ['stang', 'Stang'], ['manual', 'Manualer'], ['kabel', 'Kabel'], ['maskin', 'Maskin'], ['kropp', 'Kroppsvekt'], ['kettlebell', 'Kettlebell'], ['strikk', 'Strikk'], ['annet', 'Annet']];
  function visOvelse(name) {
    openExPreview(name); var a = $('#xv_add'), t = $('#xv_back'); if (t) t.textContent = 'Lukk';
    if (a) a.onclick = function () { closeSheet(); if (loadDraft().exercises.some(function (e) { return exKey(e.name) === exKey(name); })) { toast(name + ' er allerede med i økta'); return; } addExercise(name); toast(name + ' er lagt til', 'Gå til økta', function () { closeAllPages(); S.trTab = 'logg'; S.trType = 'styrke'; go('trening'); }); };
  }
  function openLibrary(m0) {
    var f = { m: m0 || '', u: '', q: '', n: 24 }, N = EXLIB.muscleNames || {};
    openPage('Øvelser', function (body) {
      if (body.firstChild) return;
      body.innerHTML = '<input class="input" id="lb_q" type="search" enterkeyhint="search" autocomplete="off" placeholder="Søk i ' + EXLIB.list.length + ' øvelser" aria-label="Søk etter øvelse"><div class="lbkart"></div><div class="mmscope lbut" role="group" aria-label="Utstyr">' + UTSTYR.map(function (u) { return '<button type="button" class="mmpill" data-u="' + u[0] + '" aria-pressed="' + (!u[0]) + '">' + u[1] + '</button>'; }).join('') + '</div><div class="lbres"></div>';
      function kart() {
        var k = body.querySelector('.lbkart'); if (!(window.COACH_3D_V && window.COACH_3D_OK !== false)) { k.hidden = true; return; }
        k.innerHTML = '<div class="gcard musmap compact"><div class="mmfig">' + kroppHtml(function (q) { return f.m ? (q === f.m ? 'rgb(250,104,34)' : null) : null; }, f.m) + '</div><p class="lbm">' + (f.m ? '<b>' + esc(N[f.m] || f.m) + '</b><button type="button" class="btn ghost sm" data-alle>Vis alle</button>' : 'Trykk på en muskel') + '</p></div>';
        k.querySelectorAll('.krp [data-m]').forEach(function (b) { b.onclick = function () { f.m = f.m === b.dataset.m ? '' : b.dataset.m; f.n = 24; haptic(); kart(); mykListe(); }; });
        var al = k.querySelector('[data-alle]'); if (al) al.onclick = function () { f.m = ''; f.n = 24; kart(); mykListe(); };
      }
      function mykListe() { tonListe(body.querySelector('.lbres'), liste); }
      function liste() {
        var L = exFind(f.q, '').filter(function (x) { return (!f.m || ((x.muscles && x.muscles[0]) || []).some(function (k) { return mkey(k) === f.m; })) && (!f.u || utstyr(x) === f.u); }), r = body.querySelector('.lbres'), har = {};
        /* Kortene som fortsatt passer, er de samme elementene, så bildene ikke forsvinner og kommer igjen for hver bokstav. */
        r.querySelectorAll('.lbk').forEach(function (k) { har[k.dataset.x] = k; });
        r.innerHTML = '<p class="small muted lbant">' + L.length + (L.length === 1 ? ' øvelse' : ' øvelser') + '</p>' + (L.length ? '<div class="lbgrid">' + L.slice(0, f.n).map(function (x) { return '<button type="button" class="lbk" data-x="' + esc(x.name) + '">' + (x.art ? '<img src="' + artSrc(x, 'a') + '" alt="" loading="lazy" decoding="async">' : exThumb(x.name, 'lg')) + '<b>' + esc(x.name) + '</b><span>' + esc(EXLIB.groups[x.group]) + '</span></button>'; }).join('') + '</div>' + (L.length > f.n ? '<button type="button" class="btn ghost lbmer">Vis flere</button>' : '') : '<p class="small muted">Ingen øvelser passer. Prøv et annet ord eller utstyr.</p>');
        r.querySelectorAll('.lbk').forEach(function (k) { var g = har[k.dataset.x]; if (g) k.parentNode.replaceChild(g, k); }); tonBilder(r);
        r.querySelectorAll('[data-x]').forEach(function (b) { b.onclick = function () { visOvelse(b.dataset.x); }; });
        var mer = r.querySelector('.lbmer'); if (mer) mer.onclick = function () { f.n += 36; liste(); };
      }
      body.querySelector('#lb_q').addEventListener('input', function (e) { f.q = e.target.value.trim(); f.n = 24; var K = body.querySelector('.lbkart'), byttet = K.hidden === !f.q; K.hidden = !!f.q; if (byttet) liste(); else mykListe(); });
      body.querySelectorAll('[data-u]').forEach(function (b) { b.onclick = function () { f.u = b.dataset.u; f.n = 24; body.querySelectorAll('[data-u]').forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); }); mykListe(); }; });
      kart(); liste();
    }, { backLabel: 'Tilbake' });
  }
  /* To rader øverst på Trening når loggen er tom. */
  function snarveierHtml() {
    return '<div class="snar"><button type="button" data-snar="prog">' + NI.plan + '<span><b>Programmer</b><em>' + (aktivPlan() ? 'Bytt eller se hele' : 'Ferdige planer') + '</em></span></button><button type="button" data-snar="ovelser">' + NI.kropp + '<span><b>Øvelser</b><em>Se alle ' + EXLIB.list.length + '</em></span></button></div>';
  }
  function bindSnarveier(v) { v.querySelectorAll('[data-snar]').forEach(function (b) { b.onclick = function () { if (b.dataset.snar === 'prog') openPrograms(); else openLibrary(); }; }); }

  /* ---------- Del økta: et bilde med figuren og tallene. Lages på telefonen, ingenting sendes før du deler. ---------- */
  async function delBilde(w) {
    var W = 1080, H = 1350, c = document.createElement('canvas'); c.width = W; c.height = H; var x = c.getContext('2d'), F = '-apple-system, "SF Pro Display", Inter, system-ui, sans-serif';
    var g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#2a1a10'); g.addColorStop(.55, '#15100c'); g.addColorStop(1, '#0d0a08'); x.fillStyle = g; x.fillRect(0, 0, W, H);
    g = x.createRadialGradient(W / 2, 560, 40, W / 2, 560, 620); g.addColorStop(0, 'rgba(242,154,84,.26)'); g.addColorStop(1, 'rgba(242,154,84,0)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
    /* Figuren viser øvelsen du løftet mest i (eller den med flest sett). */
    var top = (w.exercises || []).slice().sort(function (a, b) { return setsVolume(b.sets, b.name) - setsVolume(a.sets, a.name) || (b.sets || []).length - (a.sets || []).length; }).find(function (e) { return exTre(libFor(e.name)); });
    var b = top && window.COACH_OVELSEBILDE ? await window.COACH_OVELSEBILDE(exTre(libFor(top.name)), 1000, 840) : null; if (b) x.drawImage(b, 40, 200);
    if (top) { var ts = topSet((top.sets || []).filter(hasVal)); x.fillStyle = '#f7efe8'; x.font = '700 38px ' + F; x.fillText(top.name + (ts ? '  ' + setTxt(ts, top.name) : ''), 72, 1078, 936); }
    x.textBaseline = 'alphabetic'; x.fillStyle = '#f7efe8'; x.font = '800 76px ' + F; x.fillText(w.title || 'Styrkeøkt', 72, 128, 936); x.fillStyle = '#c9b8aa'; x.font = '500 34px ' + F; x.fillText(cap(new Date(w.date + 'T12:00:00').toLocaleDateString('nb-NO', { weekday: 'long', day: 'numeric', month: 'long' })), 74, 178, 900);
    var vol = workoutVolume(w), sett = (w.exercises || []).reduce(function (a, e) { return a + (e.sets || []).filter(hasVal).length; }, 0), T = [[vol ? kgTxt(vol) : String((w.exercises || []).length), vol ? 'løftet' : (w.exercises || []).length === 1 ? 'øvelse' : 'øvelser'], [String(sett), 'sett']]; if (w.durationMin) T.push([fmt(w.durationMin) + ' min', 'tid']);
    var X = 72; x.font = '800 66px ' + F; var br = T.map(function (t) { return Math.max(110, x.measureText(t[0]).width); }), luft = T.length > 1 ? Math.min(130, (936 - br.reduce(function (a, b) { return a + b; }, 0)) / (T.length - 1)) : 0;
    T.forEach(function (t, i) { if (i) X += br[i - 1] + luft; x.fillStyle = '#ffb072'; x.font = '800 66px ' + F; x.fillText(t[0], X, 1168); x.fillStyle = '#c9b8aa'; x.font = '500 32px ' + F; x.fillText(t[1], X, 1214); });
    x.fillStyle = 'rgba(255,255,255,.12)'; x.fillRect(72, 1252, 936, 2); x.fillStyle = '#f7efe8'; x.font = '700 34px ' + F; x.fillText('Coach', 72, 1310); x.fillStyle = '#a89789'; x.font = '500 28px ' + F; x.textAlign = 'right'; x.fillText('andha123.github.io/Coach', 1008, 1309);
    return await new Promise(function (r) { c.toBlob(r, 'image/jpeg', .92); });
  }
  function openShare(w) {
    openSheet('Del økta', function (body) {
      body.innerHTML = '<div class="stack"><div class="delb"><span class="small muted">Lager bildet …</span></div><button type="button" class="btn primary" id="dl_del" disabled>' + NI.share + 'Del bildet</button></div>';
      delBilde(w).then(function (bl) {
        if (!sheetAlive(body)) return; var url = URL.createObjectURL(bl), b = body.querySelector('#dl_del'), fil = new File([bl], 'coach-okt-' + w.date + '.jpg', { type: 'image/jpeg' });
        body.querySelector('.delb').innerHTML = '<img src="' + url + '" alt="Bilde av økta med muskelkart og tall">'; b.disabled = false;
        b.onclick = async function () { try { if (isNativeApp()) await window.coachShareFile(bl, fil.name); else if (navigator.canShare && navigator.canShare({ files: [fil] })) await navigator.share({ files: [fil] }); else { var a = document.createElement('a'); a.href = url; a.download = fil.name; a.click(); toast('Bildet er lagret'); } } catch (e) { if (e && e.name !== 'AbortError') toast('Kunne ikke dele bildet'); } };
      }).catch(function (e) { diag('del-feil', e && (e.stack || e.message)); if (sheetAlive(body)) body.querySelector('.delb').innerHTML = '<span class="small muted">Kunne ikke lage bildet på denne telefonen.</span>'; });
    });
  }
