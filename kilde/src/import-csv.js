/* Import av treningshistorikk fra Strong og Hevy (CSV). Egen kode, ingen biblioteker.
 * Formatene bygger på ekte filer og tester på GitHub (se docs/GITHUB-FUNN.md):
 *  - Hevy: "title","start_time","end_time","description","exercise_title","superset_id","exercise_notes","set_index","set_type","weight_kg","reps","distance_km","duration_seconds","rpe"
 *    (weight_lbs for pund; tid som «22 Dec 2025, 08:00» eller «Oct 7, 2026, 8:30 AM»)
 *  - Strong, komma: Date,Workout Name,Duration,Exercise Name,Set Order,Weight,Reps,Distance,Seconds,Notes,Workout Notes,RPE  (varighet «2h 38m», ingen enhet på vekten)
 *  - Strong, semikolon: "Workout #";"Date";"Workout Name";"Duration (sec)";"Exercise Name";"Set Order";"Weight (kg)";"Reps";"RPE";"Distance (meters)";"Seconds";"Notes";"Workout Notes"
 * tolk() er ren (tekst inn, økter ut). planlegg() finner dubletter, lagre()/angre() skriver, side() er visningen i Innstillinger. */
(function (root) {
  'use strict';
  var LBS = 0.45359237, MAX_KG = 600, MAX_REPS = 1000; // samme grenser som core.js

  /* ---------- CSV ---------- */
  function skilletegn(text) {
    var n = { ',': 0, ';': 0, '\t': 0 }, q = false;
    for (var i = 0; i < text.length; i++) {
      var c = text[i];
      if (c === '"') q = !q; else if (!q && (c === '\n' || c === '\r')) break; else if (!q && c in n) n[c]++;
    }
    return n[';'] > n[','] && n[';'] >= n['\t'] ? ';' : n['\t'] > n[','] ? '\t' : ',';
  }
  /* Rader med linjenummeret de starter på. Tåler BOM, CRLF, "" inni felt og linjeskift inni anførselstegn. */
  function rader(text) {
    text = String(text || '').replace(/^\uFEFF/, '');
    var d = skilletegn(text), res = [], rad = [], felt = '', q = false, linje = 1, start = 1;
    function ut() { rad.push(felt); if (rad.some(function (x) { return x.trim(); })) res.push({ linje: start, felt: rad }); rad = []; felt = ''; }
    for (var i = 0; i < text.length; i++) {
      var c = text[i];
      if (q) { if (c === '"') { if (text[i + 1] === '"') { felt += '"'; i++; } else q = false; } else { if (c === '\n') linje++; felt += c; } }
      else if (c === '"' && !felt.trim()) { felt = ''; q = true; }
      else if (c === d) { rad.push(felt); felt = ''; }
      else if (c === '\n' || c === '\r') { if (c === '\r' && text[i + 1] === '\n') i++; ut(); linje++; start = linje; }
      else felt += c;
    }
    if (felt || rad.length) ut();
    return res;
  }

  /* ---------- Verdier ---------- */
  /* Tomt = null, tall med punktum eller komma = tall, alt annet = NaN. */
  function tall(s) {
    s = String(s === undefined || s === null ? '' : s).replace(/[\s\u00a0]/g, '');
    if (!s) return null;
    if (/^-?\d+,\d+$/.test(s)) s = s.replace(',', '.');
    return /^-?\d+(\.\d+)?$/.test(s) ? parseFloat(s) : NaN;
  }
  var MND = { jan: 1, feb: 2, mar: 3, apr: 4, mai: 5, may: 5, jun: 6, jul: 7, aug: 8, sep: 9, okt: 10, oct: 10, nov: 11, des: 12, dec: 12 };
  function to(n) { return (n < 10 ? '0' : '') + n; }
  /* Klokka i fila brukes som den står (ingen tidssone). 03/04/2026 godtas ikke: dag og måned kan ikke skilles. */
  function tid(s) {
    s = String(s || '').trim();
    var m, y, mo, d, r;
    if ((m = /^(\d{4})-(\d{1,2})-(\d{1,2})(?:[T ,]+(.*))?$/.exec(s))) { y = +m[1]; mo = +m[2]; d = +m[3]; r = m[4]; }
    else if ((m = /^(\d{1,2})\.(\d{1,2})\.(\d{4})(?:[ ,]+(.*))?$/.exec(s))) { d = +m[1]; mo = +m[2]; y = +m[3]; r = m[4]; }
    else if ((m = /^(\d{1,2})\.? ([a-zæøå]+)\.?,? (\d{4})(?:[ ,]+(.*))?$/i.exec(s))) { d = +m[1]; mo = MND[m[2].toLowerCase().slice(0, 3)]; y = +m[3]; r = m[4]; }
    else if ((m = /^([a-zæøå]+)\.? (\d{1,2}),? (\d{4})(?:[ ,]+(.*))?$/i.exec(s))) { mo = MND[m[1].toLowerCase().slice(0, 3)]; d = +m[2]; y = +m[3]; r = m[4]; }
    if (!mo) return null;
    var dt = new Date(Date.UTC(y, mo - 1, d));
    if (y < 1990 || dt.getUTCMonth() !== mo - 1 || dt.getUTCDate() !== d) return null;
    var k = /^(\d{1,2})[:.](\d{2})(?:[:.]\d{2}(?:\.\d+)?)?\s*([ap])?\.?m?\.?/i.exec(r || ''), t = 0, mi = 0;
    if (k) { t = +k[1]; mi = +k[2]; if (k[3]) t = t % 12 + (/p/i.test(k[3]) ? 12 : 0); if (t > 23 || mi > 59) { t = 0; mi = 0; } }
    return { dato: y + '-' + to(mo) + '-' + to(d), kl: to(t) + ':' + to(mi), min: dt.getTime() / 60000 + t * 60 + mi };
  }
  /* «2h 38m», «01:02:00», «3723» (sekunder) → minutter */
  function varighet(s) {
    s = String(s || '').trim(); var m, v = null;
    if ((m = /^(\d+):(\d{2}):(\d{2})$/.exec(s))) v = +m[1] * 60 + +m[2] + m[3] / 60;
    else if (/^\d+$/.test(s)) v = s / 60;
    else if (/^(\d+\s*(h|m|min|s)\s*)+$/i.test(s)) { v = 0; s.replace(/(\d+)\s*(h|m|s)/gi, function (x, n, e) { v += n * ({ h: 60, m: 1, s: 1 / 60 })[e.toLowerCase()]; }); }
    v = v === null ? null : Math.round(v);
    return v > 0 && v <= 720 ? v : null;
  }
  function kort(s, n) { s = String(s || '').trim(); return s.length > n ? s.slice(0, n - 1).trim() + '…' : s; }
  function norsk(n) { return String(n).replace('.', ','); }

  /* ---------- Øvelsesnavn ---------- */
  function nn(s) { return String(s || '').toLowerCase().replace(/[^a-z0-9æøå]+/g, ' ').trim(); }
  /* Strong og Hevy skriver utstyret i parentes, Coach har det først i navnet. Bare sikre treff byttes; resten beholder navnet sitt. */
  var KJENT = {
    'squat barbell': 'Back squat', 'full squat': 'Back squat', 'squat smith machine': 'Smith machine squat',
    'strict military press barbell': 'Overhead press', 'standing military press barbell': 'Overhead press',
    'bench press dumbbell': 'Dumbbell bench press', 'incline bench press dumbbell': 'Incline dumbbell press', 'decline bench press dumbbell': 'Decline dumbbell press',
    'incline bench press smith machine': 'Smith machine incline press', 'bench press close grip barbell': 'Close-grip bench press',
    'chest press machine': 'Machine chest press', 'incline chest press machine': 'Incline machine press', 'butterfly pec deck': 'Pec deck',
    'chest fly dumbbell': 'Dumbbell fly', 'incline chest fly dumbbell': 'Incline dumbbell fly', 'chest dip': 'Chest dips', 'bench dip': 'Bench dips',
    'shoulder press dumbbell': 'Seated dumbbell shoulder press', 'seated shoulder press machine': 'Machine shoulder press', 'shoulder press machine': 'Machine shoulder press',
    'overhead press smith machine': 'Smith machine shoulder press', 'lateral raise dumbbell': 'Lateral raise', 'arnold press dumbbell': 'Arnold press',
    'triceps pushdown cable': 'Triceps pushdown', 'triceps rope pushdown': 'Rope pushdown', 'skullcrusher barbell': 'Skull crusher', 'face pull cable': 'Face pull',
    'bicep curl barbell': 'Barbell curl', 'bicep curl dumbbell': 'Dumbbell curl', 'bicep curl cable': 'Cable curl', 'bicep curl machine': 'Machine curl', 'hammer curl dumbbell': 'Hammer curl',
    'lat pulldown cable': 'Lat pulldown', 'lat pulldown machine': 'Lat pulldown', 'pullover dumbbell': 'Dumbbell pullover', 'pull up weighted': 'Pull-up', 'chin up weighted': 'Chin-up', 'push up weighted': 'Weighted push-up',
    'bent over row barbell': 'Barbell row', 'bent over row dumbbell': 'Dumbbell row', 'seated row machine': 'Seated machine row', 'seated cable row': 'Seated cable row',
    'leg extension machine': 'Leg extension', 'leg press machine': 'Leg press', 'leg press': 'Leg press', 'lying leg curl machine': 'Lying leg curl', 'seated leg curl machine': 'Seated leg curl', 'hack squat machine': 'Hack squat',
    'hip abduction machine': 'Hip abduction', 'hip adduction machine': 'Hip adduction', 'deadlift trap bar': 'Trap bar deadlift', 'straight leg deadlift': 'Stiff-leg deadlift', 'goblet squat kettlebell': 'Goblet squat',
    'triceps dip': 'Dips', 'triceps dip weighted': 'Dips', 'triceps pressdown': 'Triceps pushdown', 'ez bar biceps curl': 'EZ-bar curl', 'cable fly crossovers': 'Cable fly', 'russian twist weighted': 'Russian twist',
    'rear delt reverse fly dumbbell': 'Rear delt fly', 'rear delt reverse fly cable': 'Cable rear delt fly', 'rear delt reverse fly machine': 'Reverse pec deck', 'straight arm lat pulldown cable': 'Straight-arm pulldown',
    'lat pulldown close grip cable': 'Close-grip lat pulldown', 'back extension hyperextension': 'Back extension', 'calf press machine': 'Leg press calf raise',
    'shrug barbell': 'Barbell shrug', 'shrug dumbbell': 'Dumbbell shrug', 'crunch cable': 'Cable crunch', 'ab wheel': 'Ab wheel rollout', 'farmers walk': "Farmer's walk"
  };
  var FORAN = { dumbbell: 'dumbbell ', cable: 'cable ', machine: 'machine ', 'smith machine': 'smith machine ', kettlebell: 'kettlebell ' };
  /* bank: listen i window.COACH_EXERCISES. Gir en funksjon navn → navnet i Coach, eller null når vi ikke er sikre. */
  function navnebok(bank) {
    var navn = {}; (bank || []).forEach(function (x) { navn[nn(x.name)] = x.name; });
    return function (s) {
      var k = nn(s), t = Object.prototype.hasOwnProperty.call(KJENT, k) ? KJENT[k] : null;
      if (t && navn[nn(t)]) return navn[nn(t)];
      if (navn[k]) return navn[k];
      var m = /^(.*\S)\s*\(([^()]+)\)$/.exec(String(s).trim()); if (!m) return null;
      var b = nn(m[1]), u = nn(m[2]);
      if (u === 'barbell') return navn['barbell ' + b] || navn[b] || null;
      return (FORAN[u] && navn[FORAN[u] + b]) || null;
    };
  }

  /* ---------- Tolker ----------
   * o: { enhet: 'kg'|'lbs' (brukes bare når fila ikke sier det), bank: øvelsesbanken, idag: 'YYYY-MM-DD' }
   * → { kilde, enhet, enhetUkjent, okter: [{ id, dato, kl, tittel, min, type, ovelser: [{ navn, sett }], notat, kondisjon }],
   *     navn: [{ fra, til }], hoppet: [{ linje, hvorfor }], sett, oppvarming }. Kaster Error med norsk tekst når fila ikke kan brukes. */
  function tolk(text, o) {
    o = o || {};
    var R = rader(text); if (!R.length) throw new Error('Fila er tom.');
    var kol = {}; R[0].felt.forEach(function (h, i) { h = h.trim().toLowerCase(); if (!(h in kol)) kol[h] = i; });
    function finn(re) { return Object.keys(kol).find(function (h) { return re.test(h); }); }
    var hevy = 'exercise_title' in kol && 'start_time' in kol, strong = 'exercise name' in kol && 'set order' in kol && 'date' in kol;
    if (!hevy && !strong) throw new Error('Dette ser ikke ut som en CSV-fil fra Strong eller Hevy. Eksporter på nytt med appen på engelsk, og velg fila uten å åpne den i et regneark først.');
    var vk = hevy ? ['weight_kg', 'weight_lbs'].filter(function (h) { return h in kol; }) : [finn(/^weight( \(.*\))?$/)].filter(Boolean);
    if (!vk.length || !('reps' in kol)) throw new Error('Fila mangler kolonner for vekt eller repetisjoner.');
    var iFila = hevy ? null : /\(lbs?\)/.test(vk[0]) ? 'lbs' : /\(kgs?\)/.test(vk[0]) ? 'kg' : null;
    var ukjent = !hevy && !iFila, enhet = iFila || (o.enhet === 'lbs' ? 'lbs' : 'kg');
    var avst = hevy ? 'distance_km' : finn(/^distance( \(.*\))?$/), avstF = hevy ? 1 : /\(meters\)/.test(avst || '') ? 0.001 : 0;
    var K = hevy ? { d: 'start_time', t: 'title', o: 'exercise_title', on: 'exercise_notes', n: 'description', s: 'duration_seconds' }
      : { d: 'date', t: 'workout name', o: 'exercise name', on: 'notes', n: 'workout notes', s: 'seconds', v: finn(/^duration( \(sec\))?$/) };
    var slaa = navnebok(o.bank), timed = {}; (o.bank || []).forEach(function (x) { if (x.timed) timed[x.name] = 1; });
    var oktFor = {}, okter = [], navnFor = {}, hoppet = [], antSett = 0, antVarm = 0;

    R.slice(1).forEach(function (r) {
      function f(h) { var v = h === undefined ? undefined : r.felt[kol[h]]; return v === undefined ? '' : v.trim(); }
      function hopp(hvorfor) { hoppet.push({ linje: r.linje, hvorfor: hvorfor }); }
      var t = tid(f(K.d)), raa = kort(f(K.o), 80);
      if (!t) return hopp('ukjent dato «' + kort(f(K.d), 30) + '»');
      if (o.idag && t.dato > o.idag) return hopp('dato fram i tid');
      if (!raa) return hopp('mangler øvelsesnavn');
      var reps = tall(f('reps')), sek = tall(f(K.s)), rpe = tall(f('rpe')), a = tall(f(avst)), kg = null;
      vk.forEach(function (h) { var v = tall(f(h)); if (kg !== null || v === null) return; kg = (hevy ? h === 'weight_lbs' : enhet === 'lbs') ? Math.round(v * LBS * 100) / 100 : v; });
      if (kg !== kg || reps !== reps) return hopp('vekt eller reps er ikke et tall');
      if (kg !== null && (kg < 0 || kg > MAX_KG)) return hopp('vekten er utenfor 0–' + MAX_KG + ' kg');
      if (reps !== null && (reps < 0 || reps > MAX_REPS)) return hopp('reps er utenfor 0–' + MAX_REPS);
      if (!(sek > 0)) sek = 0;
      if (!(a > 0)) a = 0;

      var tittel = kort(f(K.t), 80) || 'Styrketrening', key = t.dato + ' ' + t.kl + ' ' + tittel, w = oktFor[key];
      if (!w) {
        w = oktFor[key] = { id: 'imp-' + (hevy ? 'hevy' : 'strong') + '-' + t.dato.replace(/-/g, '') + t.kl.replace(':', '') + '-' + (nn(tittel).replace(/æ/g, 'ae').replace(/ø/g, 'o').replace(/å/g, 'a').replace(/ /g, '-').slice(0, 40) || 'okt'),
          dato: t.dato, kl: t.kl, tittel: tittel, min: null, ov: {}, ovelser: [], notater: [] };
        if (hevy) { var e = tid(f('end_time')), diff = e ? e.min - t.min : 0; w.min = diff > 0 && diff <= 720 ? diff : null; } else w.min = varighet(f(K.v));
        okter.push(w);
      }
      function notat(s) { s = kort(s, 300); if (s && w.notater.indexOf(s) < 0) w.notater.push(s); }
      notat(f(K.n));
      var navn = navnFor[raa] || (navnFor[raa] = slaa(raa) || raa);
      if (f(K.on)) notat(navn + ': ' + f(K.on));
      var x = w.ov[navn]; if (!x) { x = w.ov[navn] = { navn: navn, sett: [], varm: [], tid: 0, km: 0 }; w.ovelser.push(x); }
      if (reps === 0) reps = null;
      if (kg === 0) kg = null; // Strong skriver 0 for kroppsvekt
      if (reps === null && sek && sek <= MAX_REPS && timed[navn]) { reps = Math.round(sek); sek = 0; } // planke: sekunder i reps-feltet, som ellers i Coach
      if (reps === null) {
        if (sek || a) { x.tid += sek; x.km += a * avstF; if (a && !avstF) notat(navn + ': avstand ' + norsk(a) + ' (enhet ikke oppgitt i fila)'); return; }
        return hopp('settet har ingen reps');
      }
      if (hevy && f('set_type').toLowerCase() === 'warmup') { x.varm.push((kg === null ? 'KV' : norsk(kg)) + ' × ' + norsk(reps)); antVarm++; return; }
      x.sett.push({ reps: reps, weightKg: kg, rir: null, rpe: rpe >= 1 && rpe <= 10 ? rpe : null }); antSett++;
    });

    okter = okter.map(function (w) {
      var med = w.ovelser.filter(function (x) { return x.sett.length; }), tidOv = w.ovelser.filter(function (x) { return x.tid || x.km; });
      w.ovelser.forEach(function (x) { if (x.varm.length) w.notater.push('Oppvarming, ' + x.navn + ': ' + x.varm.join(', ')); });
      function tidTxt(x) { return [x.tid ? (x.tid < 120 ? Math.round(x.tid) + ' sek' : norsk(Math.round(x.tid / 6) / 10) + ' min') : '', x.km ? norsk(Math.round(x.km * 100) / 100) + ' km' : ''].filter(Boolean).join(', '); }
      var kond = null;
      if (!med.length && tidOv.length) {
        var s = tidOv.reduce(function (n, x) { return n + x.tid; }, 0), km = tidOv.reduce(function (n, x) { return n + x.km; }, 0);
        kond = { hva: tidOv.map(function (x) { return x.navn; }).join(', ').slice(0, 80), min: s ? Math.max(1, Math.round(s / 60)) : w.min, km: km ? Math.round(km * 100) / 100 : null };
        if (tidOv.length > 1) tidOv.forEach(function (x) { w.notater.push(x.navn + ': ' + tidTxt(x)); });
      } else tidOv.forEach(function (x) { w.notater.push(x.navn + ': ' + tidTxt(x)); });
      return { id: w.id, dato: w.dato, kl: w.kl, tittel: w.tittel, min: w.min, type: kond ? 'kondisjon' : 'styrke', kondisjon: kond,
        ovelser: med.map(function (x) { return { navn: x.navn, sett: x.sett }; }), notat: kort(w.notater.join('\n'), 2000) };
    }).filter(function (w) { return w.ovelser.length || w.kondisjon; }).sort(function (a, b) { return a.dato + a.kl < b.dato + b.kl ? -1 : 1; });
    return { kilde: hevy ? 'Hevy' : 'Strong', enhet: enhet, enhetUkjent: ukjent, okter: okter, hoppet: hoppet, sett: antSett, oppvarming: antVarm,
      navn: Object.keys(navnFor).map(function (k) { return { fra: k, til: navnFor[k], kjent: !!slaa(k) }; }) };
  }

  /* ---------- Dubletter ---------- */
  function innhold(ov) {
    return ov.map(function (e) { return nn(e.name || e.navn) + '=' + (e.sets || e.sett || []).map(function (s) { return (s.weightKg || 0) + 'x' + (s.reps || 0); }).join(','); }).sort().join('|');
  }
  /* Samme økt = hentet før (importId), eller samme dag med akkurat de samme øvelsene og settene (lagt inn for hånd).
   * En tom styrkeøkt fra klokka samme dag fylles ut (som logStrength gjør), så puls og varighet beholdes. */
  function planlegg(okter, finnes) {
    var id = {}, dag = {}, brukt = {}, ny = [], dub = [];
    (finnes || []).forEach(function (w) { id[w.importId || w.id] = 1; (dag[w.date] = dag[w.date] || []).push(w); });
    okter.forEach(function (o) {
      var d = (dag[o.dato] || []).filter(function (w) { return !w.planned; }), sig = innhold(o.ovelser);
      if (id[o.id] || (o.ovelser.length && d.some(function (w) { return (w.exercises || []).length && innhold(w.exercises) === sig; }))) { dub.push(o); return; }
      var skall = o.type === 'styrke' ? d.find(function (w) { return w.type === 'styrke' && !(w.exercises || []).length && !brukt[w.id]; }) : null;
      if (skall) brukt[skall.id] = 1;
      ny.push({ okt: o, fyll: skall || null });
    });
    return { ny: ny, dubletter: dub };
  }

  /* ---------- Lagre og angre ---------- */
  function dok(p, batch, naa, kilde) {
    var o = p.okt, m = { importId: o.id, importBatch: batch, importedAt: naa, importKilde: kilde };
    var ov = o.ovelser.map(function (e) { return { name: e.navn, sets: e.sett, notes: '' }; });
    if (p.fyll) return Object.assign({}, p.fyll, m, { title: o.tittel, exercises: ov, notes: [p.fyll.notes, o.notat].filter(Boolean).join('\n'), importFyll: { title: p.fyll.title, notes: p.fyll.notes || '' } });
    var k = o.kondisjon;
    return Object.assign({ id: o.id, date: o.dato, type: o.type, externalId: null, source: 'import', title: o.tittel, planned: false, exercises: ov,
      cardio: k ? { modality: k.hva, durationMin: k.min, speedKmh: null, inclinePct: null, distanceKm: k.km, rpe: null, avgHr: null, maxHr: null, kcal: null, kcalEstimated: false, intensity: null } : null,
      notes: o.notat, durationMin: k ? null : o.min, avgHr: null, maxHr: null, createdAt: naa }, m);
  }
  /* Fire om gangen: raskt nok, uten å fylle køen på telefonen (coach.outbox) med alt på én gang. */
  async function hver(liste, fn, framdrift) {
    var i = 0, n = 0, feil = null;
    async function arbeider() { while (i < liste.length && !feil) { var x = liste[i++]; try { await fn(x); n++; if (framdrift) framdrift(n, liste.length); } catch (e) { feil = feil || e; } } }
    await Promise.all([1, 2, 3, 4].map(arbeider));
    return { n: n, feil: feil };
  }
  async function lagre(ctx, ny, kilde, framdrift) {
    var naa = (ctx.now ? ctx.now() : new Date()).toISOString(), batch = 'b' + naa.replace(/\D/g, '');
    var r = await hver(ny, async function (p) {
      if (p.fyll) { var f = await ctx.repo.get('workouts/' + p.fyll.id); if (!f || (f.exercises || []).length) p = { okt: p.okt, fyll: null }; else p = { okt: p.okt, fyll: f }; }
      var d = dok(p, batch, naa, kilde); await ctx.repo.set('workouts/' + d.id, d);
    }, framdrift);
    r.batch = batch; return r;
  }
  function sisteImport(finnes) {
    var b = (finnes || []).reduce(function (m, w) { return w.importBatch > m ? w.importBatch : m; }, ''); if (!b) return null;
    var alle = finnes.filter(function (w) { return w.importBatch === b; });
    var urort = alle.filter(function (w) { return !(w.updatedAt > w.importedAt); });
    return { batch: b, kilde: alle[0].importKilde, tid: alle[0].importedAt, urort: urort, endret: alle.length - urort.length };
  }
  /* Økter du har endret etter importen, røres ikke. Utfylte klokkeøkter blir tomme klokkeøkter igjen. */
  function angre(ctx, imp, framdrift) {
    return hver(imp.urort, async function (w) {
      if (!w.importFyll) return ctx.repo.del('workouts/' + w.id);
      var o = Object.assign({}, w, w.importFyll, { exercises: [] });
      ['importId', 'importBatch', 'importedAt', 'importKilde', 'importFyll'].forEach(function (k) { delete o[k]; });
      return ctx.repo.set('workouts/' + o.id, o);
    }, framdrift);
  }

  /* ---------- Siden i Innstillinger ----------
   * st: tilstanden (lever så lenge siden er åpen). h: { ctx, okter() (alle øktene, fra databasen), bank, esc, dato(d), idag(), toast, logg } fra app.js. */
  function side(body, st, h) {
    var esc = h.esc;
    function tegn() { side(body, st, h); }
    async function hent() { st.alle = await h.okter(); }
    function ant(n, en, fl) { return n.toLocaleString('nb-NO') + ' ' + (n === 1 ? en : fl); }
    function kort_(inner) { return '<div class="gcard pgcard stack">' + inner + '</div>'; }
    var html = '', P = null;
    if (!st.alle && !st.henter) { st.henter = hent().then(visSiste, function (e) { feil('Fikk ikke lest øktene dine. ' + e.message); }); }
    if (st.jobb) html = kort_('<p style="margin:0" role="status" id="imp_st">' + esc(st.jobb) + '</p><p class="small muted" style="margin:0">La appen stå åpen til det er ferdig.</p>');
    else if (st.fil) {
      var T = st.fil; P = planlegg(T.okter, st.alle);
      var fyll = P.ny.filter(function (p) { return p.fyll; }).length, foerste = T.okter[0], siste = T.okter[T.okter.length - 1];
      var bytt = T.navn.filter(function (n) { return n.kjent && nn(n.fra) !== nn(n.til); }), ukj = T.navn.filter(function (n) { return !n.kjent; });
      html = kort_('<div><b>' + ant(P.ny.length, 'ny økt', 'nye økter') + ' fra ' + T.kilde + '</b>' + (T.okter.length ? '<div class="small muted">' + esc(h.dato(foerste.dato)) + ' til ' + esc(h.dato(siste.dato)) + ' · ' + ant(T.sett, 'sett', 'sett') + ' · ' + ant(T.navn.length, 'øvelse', 'øvelser') + '</div>' : '') + '</div>' +
        '<ul class="small" style="margin:0;padding-left:18px">' +
          (P.dubletter.length ? '<li>' + ant(P.dubletter.length, 'økt', 'økter') + ' finnes fra før og hoppes over.</li>' : '') +
          (fyll ? '<li>' + ant(fyll, 'tom økt', 'tomme økter') + ' fra klokka fylles ut med øvelsene.</li>' : '') +
          (T.oppvarming ? '<li>' + ant(T.oppvarming, 'oppvarmingssett', 'oppvarmingssett') + ' legges i notatet på økta, så de ikke påvirker forslagene til vekt.</li>' : '') +
          (T.hoppet.length ? '<li>' + ant(T.hoppet.length, 'rad', 'rader') + ' kan ikke leses: ' + T.hoppet.slice(0, 3).map(function (x) { return 'linje ' + x.linje + ' (' + esc(x.hvorfor) + ')'; }).join(', ') + (T.hoppet.length > 3 ? ' …' : '') + '</li>' : '') +
          '<li>Kaloriene og målene dine endres ikke.</li></ul>' +
        (T.enhetUkjent ? '<div><div class="small" style="margin-bottom:6px">Fila sier ikke om vektene er i kg eller pund. Hva brukte du i Strong?</div><div class="seg" role="group" aria-label="Vektenhet">' + ['kg', 'lbs'].map(function (e) { return '<button type="button" data-enhet="' + e + '" aria-pressed="' + (T.enhet === e) + '">' + (e === 'kg' ? 'Kilo' : 'Pund') + '</button>'; }).join('') + '</div></div>' : '') +
        '<div id="imp_msg"></div>' +
        (P.ny.length ? '<button type="button" class="btn primary" id="imp_ja">Hent inn ' + ant(P.ny.length, 'økt', 'økter') + '</button>' : '<p class="small" style="margin:0">Det er ingenting nytt å hente inn.</p>') +
        '<button type="button" class="btn ghost" id="imp_nei">' + (P.ny.length ? 'Avbryt' : 'Velg en annen fil') + '</button>') +
        (P.ny.length ? '<div class="pggt">De nyeste øktene</div><div class="list">' + P.ny.slice(-3).reverse().map(function (p) { var o = p.okt; return '<div class="li"><div class="grow"><div class="t1">' + esc(o.tittel) + ' <span class="faint">· ' + esc(h.dato(o.dato)) + '</span></div><div class="t2">' + esc(o.kondisjon ? [o.kondisjon.hva, o.kondisjon.min ? o.kondisjon.min + ' min' : '', o.kondisjon.km ? norsk(o.kondisjon.km) + ' km' : ''].filter(Boolean).join(' · ') : o.ovelser.map(function (e) { var s = e.sett[0]; return e.navn + ' ' + (s.weightKg === null ? 'KV' : norsk(s.weightKg)) + ' × ' + norsk(s.reps); }).join(', ')) + '</div></div></div>'; }).join('') + '</div>' : '') +
        (bytt.length ? '<div class="pggt">Får navnet de har i Coach</div><div class="gcard pgcard small">' + bytt.map(function (n) { return esc(n.fra) + ' → ' + esc(n.til); }).join('<br>') + '</div>' : '') +
        (ukj.length ? '<div class="pggt">Beholder navnet fra ' + T.kilde + '</div><div class="gcard pgcard small">' + ukj.map(function (n) { return esc(n.fra); }).join('<br>') + '</div>' : '');
    } else {
      html = (st.melding ? '<div class="notice info" role="status" style="margin-bottom:12px">' + esc(st.melding) + '</div>' : '') +
        kort_('<p style="margin:0">Ta med øktene dine fra Strong eller Hevy. Du ser hva som hentes inn før noe lagres.</p>' +
          '<ul class="small muted" style="margin:0;padding-left:18px"><li>Eksporter treningsøktene som CSV fra innstillingene i Strong eller Hevy, med appen på engelsk.</li><li>Lagre fila i Filer, og velg den her.</li></ul>' +
          '<div id="imp_msg"></div><button type="button" class="btn primary" id="imp_velg">Velg fil</button><input type="file" id="imp_fil" accept=".csv,text/csv,text/comma-separated-values,text/plain" hidden>') +
        '<div id="imp_siste"></div>';
    }
    body.innerHTML = html;
    function $(s) { return body.querySelector(s); }
    function feil(t) { var m = $('#imp_msg'); if (m) m.innerHTML = '<div class="notice bad" role="alert">' + esc(t) + '</div>'; else h.toast(t); }
    function framdrift(ord) { return function (n, av) { st.jobb = ord + ' ' + n + ' av ' + av + ' …'; var e = body.querySelector('#imp_st'); if (e) e.textContent = st.jobb; }; }
    function les(enhet) { st.fil = tolk(st.tekst, { enhet: enhet, bank: h.bank, idag: h.idag() }); }
    async function ferdig(t) { try { await hent(); } catch (e) { st.alle = null; st.henter = null; } st.jobb = null; st.melding = t; tegn(); if (!body.isConnected) h.toast(t); }
    /* Fylles inn for seg selv når øktene er lest, så «Velg fil» ikke byttes ut under fingeren. */
    function visSiste() {
      var boks = $('#imp_siste'), I = boks && sisteImport(st.alle); if (!I) return;
      boks.innerHTML = (I && I.urort.length ? '<div class="pggt">Siste import</div>' + kort_('<p class="small" style="margin:0">' + ant(I.urort.length + I.endret, 'økt', 'økter') + ' fra ' + esc(I.kilde) + ', hentet ' + esc(h.dato(String(I.tid).slice(0, 10))) + '.' + (I.endret ? ' ' + ant(I.endret, 'økt', 'økter') + ' du har endret etterpå, beholdes hvis du angrer.' : '') + '</p><button type="button" class="btn" id="imp_angre">Angre importen (' + ant(I.urort.length, 'økt', 'økter') + ')</button>') : '');
      if ($('#imp_angre')) $('#imp_angre').onclick = async function () {
        if (st.jobb) return;
        st.jobb = 'Fjerner …'; tegn();
        var r = await angre(h.ctx, I, framdrift('Fjerner'));
        if (r.n) h.logg('import', 'angret: ' + ant(r.n, 'økt', 'økter') + ' fra ' + I.kilde);
        ferdig(r.feil ? 'Fjernet ' + r.n + ' av ' + I.urort.length + '. ' + r.feil.message : 'Importen er angret. ' + ant(r.n, 'økt', 'økter') + ' er fjernet.');
      };
    }
    if (st.jobb) return;
    if (st.fil) {
      body.querySelectorAll('[data-enhet]').forEach(function (b) { b.onclick = function () { les(b.dataset.enhet); tegn(); }; });
      $('#imp_nei').onclick = function () { st.fil = null; st.tekst = ''; st.melding = ''; tegn(); };
      if ($('#imp_ja')) $('#imp_ja').onclick = async function () {
        if (st.jobb) return;
        var kilde = st.fil.kilde, ny = P.ny; st.jobb = 'Lagrer …'; tegn();
        var r = await lagre(h.ctx, ny, kilde, framdrift('Lagrer'));
        if (r.n) h.logg('import', ant(r.n, 'økt', 'økter') + ' fra ' + kilde);
        if (r.feil) { try { await hent(); } catch (e) {} st.jobb = null; tegn(); feil('Lagret ' + r.n + ' av ' + ny.length + ' økter. ' + r.feil.message + ' Prøv igjen, så tas bare resten.'); return; }
        st.fil = null; st.tekst = ''; ferdig(ant(r.n, 'økt', 'økter') + ' fra ' + kilde + ' ligger nå i Trening og Fremgang.');
      };
      return;
    }
    $('#imp_velg').onclick = function () { $('#imp_fil').click(); };
    $('#imp_fil').onchange = async function () {
      var f = this.files && this.files[0]; if (!f) return;
      if (f.size > 20e6) return feil('Fila er for stor (over 20 MB).');
      try { st.tekst = await f.text(); await hent(); les('kg'); if (!st.fil.okter.length) { var hv = st.fil.hoppet[0]; st.fil = null; throw new Error('Fant ingen økter i fila.' + (hv ? ' Første feil: linje ' + hv.linje + ', ' + hv.hvorfor + '.' : '')); } st.melding = ''; tegn(); if (body.scrollTo) body.scrollTo(0, 0); }
      catch (e) { st.fil = null; feil(e.message); }
    };
    visSiste();
  }

  var api = { tolk: tolk, rader: rader, tid: tid, varighet: varighet, tall: tall, planlegg: planlegg, lagre: lagre, angre: angre, sisteImport: sisteImport, side: side };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.CoachImport = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
