/* Ernæringsmotor — ren, deterministisk og testbar. Ingen DOM, ingen nettverk.
 * All næringsberegning i appen går gjennom denne modulen; AI-modellen regner aldri selv. */
(function (root) {
  'use strict';

  var NUTRIENTS = ['kcal', 'protein', 'carbs', 'sugars', 'fat', 'satFat', 'fiber', 'salt'];
  var CORE = ['kcal', 'protein', 'carbs', 'fat', 'fiber'];
  var LABELS = { kcal: 'Energi', protein: 'Protein', carbs: 'Karbohydrater', sugars: 'Sukkerarter', fat: 'Fett', satFat: 'Mettet fett', fiber: 'Fiber', salt: 'Salt' };

  function isNum(v) { return typeof v === 'number' && isFinite(v); }
  function num(v) {
    if (isNum(v)) return v;
    if (typeof v === 'string' && v.trim() !== '') {
      var n = Number(v.replace(',', '.').trim());
      return isFinite(n) ? n : null;
    }
    return null;
  }

  /* ---------- Enheter ---------- */
  var UNIT_ALIASES = {
    g: 'g', gram: 'g', gr: 'g', grams: 'g',
    kg: 'kg', ml: 'ml', dl: 'dl', l: 'l', liter: 'l',
    stk: 'stk', stykk: 'stk', pcs: 'stk', 'st': 'stk',
    porsjon: 'porsjon', porsjoner: 'porsjon', serving: 'porsjon', pakke: 'pakke', pakker: 'pakke', pk: 'pakke',
    g_med_skall: 'g_med_skall', 'g med skall': 'g_med_skall'
  };
  function normUnit(u) {
    if (!u) return 'g';
    var k = String(u).toLowerCase().trim();
    /* Navngitte porsjoner på varen, f.eks. «p:stor-stk» = ett stykke av en stor pizza. */
    if (/^p:[a-z0-9-]{1,24}$/.test(k)) return k;
    return UNIT_ALIASES[k] || null;
  }
  function portionOf(product, unit) {
    var k = String(unit || '').slice(2);
    return (product && product.portions || []).find(function (x) { return x.key === k; }) || null;
  }

  /* Vekt per stykk når produktet ikke har lagret sin egen: vanlige frukter/grønnsaker (spiselig del, typisk størrelse),
   * ellers én pakning (f.eks. én iskaffe eller én proteinbar). Brukeren kan alltid overstyre med egen vekt per stk. */
  var STK_DEFAULTS = {
    banan: 120, bananer: 120, eple: 150, epler: 150, pære: 170, pærer: 170, appelsin: 140, appelsiner: 140,
    klementin: 55, klementiner: 55, mandarin: 60, mandariner: 60, kiwi: 70, paprika: 150, tomat: 100, tomater: 100,
    cherrytomat: 15, cherrytomater: 15, agurk: 350, gulrot: 70, gulrøtter: 70, avokado: 140, egg: 55, løk: 100,
    rødløk: 100, vårløk: 15, potet: 100, poteter: 100, søtpotet: 250, nektarin: 130, fersken: 130, plomme: 55, plommer: 55,
    sitron: 90, lime: 60, mango: 250, granateple: 200, grapefrukt: 250, squash: 300, aubergine: 300, hvitløk: 5,
    brokkoli: 350, blomkål: 600, sjampinjong: 20, dadler: 8, daddel: 8, riskake: 8, riskaker: 8, knekkebrød: 13,
    brødskive: 40, skive: 40, tortilla: 60, wrap: 60, pølse: 70, pølser: 70, kyllingfilet: 150
  };
  function stkWeight(product) {
    if (!product) return null;
    if (product.unitWeights && isNum(product.unitWeights.stk)) return { g: product.unitWeights.stk, src: 'lagret' };
    /* Typisk vekt (banan, paprika …) gjelder hele råvarer. Ferdigvarer med merke/strekkode bruker pakningen først,
     * og bearbeidet mat («bananchips», «smoothie», «kake») får ingen typisk stk-vekt. */
    var name = String(product.name || '').toLowerCase();
    var first = name.replace(/[^a-zæøå ]+/g, ' ').trim().split(/\s+/)[0];
    var typical = first && STK_DEFAULTS[first] && !/tørket|chips|kake|smoothie|juice|saft|syltet|hermetisk|pulver|mos\b|puré|is\b|yoghurt|skyr|muffins|brød/.test(name) ? { g: STK_DEFAULTS[first], src: 'typisk' } : null;
    var pack = isNum(product.packageSize) && product.packageSize > 0 && product.packageSize <= 1000 ? { g: product.packageSize, src: 'pakning' } : null;
    if (product.barcode || product.brand) return pack || typical;
    return typical || pack;
  }

  /* Enheten for vekt per stk og porsjon: drikke uten kjent tetthet måles i ml (250 ml-porsjonen på flasken), ellers gram. */
  function sizeUnit(product) { return product && product.basis === 'ml' && !isNum(product.density) ? 'ml' : 'g'; }

  /* Gjør om en mengde til produktets basisenhet (g eller ml), med spiselig del.
   * Returnerer { qty, basis, notes[] } eller kaster Error med norsk melding. */
  function toBasis(product, amount, unit) {
    var a = num(amount);
    if (a === null || a < 0) throw new Error('Ugyldig mengde: ' + amount);
    var u = normUnit(unit);
    if (!u) throw new Error('Ukjent enhet: ' + unit);
    var basis = product.basis === 'ml' ? 'ml' : 'g';
    var notes = [];
    var grams = null, ml = null;
    if (u.indexOf('p:') === 0) {
      var po = portionOf(product, u);
      if (!po || !isNum(po.g)) throw new Error('Ukjent størrelse for ' + product.name + '.');
      grams = a * po.g;
      notes.push(a + ' × ' + po.label + ' (' + po.g + ' g)');
    }
    switch (u) {
      case 'g': grams = a; break;
      case 'kg': grams = a * 1000; break;
      case 'ml': ml = a; break;
      case 'dl': ml = a * 100; break;
      case 'l': ml = a * 1000; break;
      case 'stk':
        var sw = stkWeight(product);
        if (!sw) throw new Error('Mangler vekt per stk for ' + product.name + '. Oppgi mengden i gram, eller hvor mye én stk veier.');
        grams = a * sw.g;
        notes.push(a + ' stk × ' + sw.g + ' ' + (sw.src === 'pakning' && basis === 'ml' ? 'ml' : sizeUnit(product)) + (sw.src === 'typisk' ? ' (typisk vekt)' : sw.src === 'pakning' ? ' (én pakning)' : ''));
        if (basis === 'ml' && (sw.src === 'pakning' || sizeUnit(product) === 'ml')) { ml = grams; grams = null; }
        break;
      case 'porsjon':
        if (!isNum(product.servingSize)) throw new Error('Mangler porsjonsstørrelse for ' + product.name + '. Oppgi mengden i gram.');
        grams = a * product.servingSize;
        notes.push(a + ' porsjon × ' + product.servingSize + ' ' + sizeUnit(product));
        if (sizeUnit(product) === 'ml') { ml = grams; grams = null; }
        break;
      case 'pakke':
        if (!isNum(product.packageSize)) throw new Error('Mangler pakningsstørrelse for ' + product.name + '. Oppgi mengden i gram, eller lagre hvor mye pakken inneholder.');
        grams = a * product.packageSize;
        notes.push(a + ' pakke × ' + product.packageSize + ' ' + (product.basis === 'ml' ? 'ml' : 'g'));
        if (product.basis === 'ml') { ml = grams; grams = null; }
        break;
      case 'g_med_skall':
        if (!isNum(product.edibleFactor)) throw new Error('Mangler andel spiselig del for ' + product.name + '.');
        grams = a * product.edibleFactor;
        notes.push(a + ' g med skall × ' + Math.round(product.edibleFactor * 100) + ' % spiselig = ' + round(grams, 1) + ' g');
        break;
    }
    if (basis === 'g') {
      if (grams === null) {
        if (!isNum(product.density)) throw new Error(product.name + ' har næringsverdier per 100 g. Oppgi mengden i gram (tetthet er ukjent).');
        grams = ml * product.density;
        notes.push(ml + ' ml × ' + product.density + ' g/ml');
      }
      return { qty: grams, basis: 'g', notes: notes };
    }
    if (ml === null) {
      if (!isNum(product.density)) throw new Error(product.name + ' har næringsverdier per 100 ml. Oppgi mengden i ml (tetthet er ukjent).');
      ml = grams / product.density;
      notes.push(round(grams, 1) + ' g ÷ ' + product.density + ' g/ml');
    }
    return { qty: ml, basis: 'ml', notes: notes };
  }

  /* ---------- Karakter for dagen (1–6) ----------
   * Gis bare når brukeren sier at alt er registrert. Poeng (maks 6): energi mot målet 2, protein 1,5, fiber 1,
   * karbo og fett innenfor ±25 % av målene 0,5 hver, sukker under 10 % av energien 0,5. */
  function rateDay(v, tg) {
    v = v || {}; tg = tg || {};
    var pts = 0, max = 0, notes = [];
    function add(p, m, ok, text, tip) { pts += p; max += m; notes.push({ ok: ok, text: text, tip: ok ? '' : tip || '', loss: m - p }); }
    var kc = v.kcal || 0;
    if (tg.kcal) {
      var d = (kc - tg.kcal) / tg.kcal, ad = Math.abs(d);
      add(ad <= .05 ? 2 : ad <= .1 ? 1.5 : ad <= .2 ? .8 : ad <= .3 ? .3 : 0, 2, ad <= .1,
        ad <= .05 ? 'Kaloriene traff målet nesten helt' : d < 0 ? Math.round(-d * 100) + ' % under kaloriemålet' : Math.round(d * 100) + ' % over kaloriemålet', d < 0 ? 'spis litt mer, så du treffer kaloriemålet' : 'litt mindre totalt, så du holder deg på kaloriemålet');
    }
    if (tg.protein) {
      var pq = (v.protein || 0) / tg.protein;
      add(pq >= .95 ? 1.5 : pq >= .85 ? 1.1 : pq >= .7 ? .6 : 0, 1.5, pq >= .9, pq >= .95 ? 'Proteinmålet er nådd' : 'Protein ' + Math.round(v.protein || 0) + ' av ' + Math.round(tg.protein) + ' g', 'mer protein, f.eks. kylling, fisk, skyr, kvarg eller egg');
    }
    var ft = tg.fiber || 30;
    if (v.fiber !== null && v.fiber !== undefined) {
      var fq = v.fiber / ft;
      add(fq >= 1 ? 1 : fq >= .7 ? .6 : fq >= .5 ? .3 : 0, 1, fq >= .85, fq >= 1 ? 'Nok fiber' : 'Fiber ' + Math.round(v.fiber) + ' av ' + Math.round(ft) + ' g', 'mer fiber: grønnsaker, frukt, grovt brød, havregryn eller bønner');
    }
    [['carbs', 'Karbo'], ['fat', 'Fett']].forEach(function (x) {
      if (!tg[x[0]]) return;
      var q = (v[x[0]] || 0) / tg[x[0]];
      add(Math.abs(q - 1) <= .25 ? .5 : Math.abs(q - 1) <= .4 ? .25 : 0, .5, Math.abs(q - 1) <= .25, x[1] + ' ' + (Math.abs(q - 1) <= .25 ? 'i passe mengde' : q > 1 ? 'en del over målet' : 'en del under målet'), (q > 1 ? 'mindre ' : 'mer ') + x[1].toLowerCase());
    });
    if (kc > 0 && v.sugars !== null && v.sugars !== undefined) {
      var sq = v.sugars * 4 / kc;
      add(sq <= .1 ? .5 : sq <= .15 ? .25 : 0, .5, sq <= .12, sq <= .1 ? 'Lite sukker' : 'Sukker utgjør ' + Math.round(sq * 100) + ' % av kaloriene', 'mindre sukker, f.eks. færre søte drikker og mindre godteri');
    }
    if (!max) return null;
    var score = pts / max * 6, grade = Math.max(1, Math.min(6, Math.round(score)));
    if (tg.kcal && kc < tg.kcal * .5) grade = Math.min(grade, 2);
    return { grade: grade, score: Math.round(score * 10) / 10, notes: notes, low: !!(tg.kcal && kc < tg.kcal * .5) };
  }

  /* ---------- Vurdering av en styrkeøkt (1–6) ----------
   * Bygger på oppsummert forskning:
   * - Progresjon: mer vekt eller flere reps enn sist er det beste enkelttegnet på at treningen virker (progressiv overbelastning).
   * - Volum: flere harde sett gir mer vekst, men per økt flater det ut rundt ~11 «brøk-sett» per muskel
   *   (direkte sett = 1, sett der muskelen hjelper til = 0,5; Pelland mfl. 2024). Per uke: ca. 10–20 sett per muskel.
   * - Reps: 5–30 reps gir omtrent lik vekst når settene går nær failure (Schoenfeld mfl. 2017, Lopez mfl. 2021);
   *   tunge sett (1–5) gir mest maksstyrke.
   * - Innsats: å stoppe 0–2 reps før failure gir like mye vekst som failure (Refalo mfl. 2024); nærhet til failure
   *   betyr mer for vekst enn for styrke (Robinson mfl. 2024). Appen ser det indirekte: faller repsene utover i settene?
   * - Pauser: over ~60 s gir litt mer vekst, over ~90 s lite ekstra (Singer mfl. 2024).
   * Oppvarmingssett (under halvparten av tyngste vekt på øvelsen) telles ikke.
   * input: { exercises: [{ name, sets:[{weightKg,reps}], prev:[sets]|null, best: tidligere beste e1RM, muscles:{navn:1|0.5}, bw }],
   *          durationMin, volume } */
  function sessionE(x) { var w = num(x.weightKg), r = num(x.reps); if (!r || r <= 0) return 0; return w ? w * (1 + Math.min(r, 15) / 30) : r; }
  function workSets(sets) {
    var v = (sets || []).filter(function (x) { return num(x.reps) > 0; });
    var mw = v.reduce(function (a, x) { return Math.max(a, num(x.weightKg) || 0); }, 0);
    return mw ? v.filter(function (x) { return (num(x.weightKg) || 0) >= mw * 0.5; }) : v;
  }
  function rateSession(inp) {
    inp = inp || {};
    var exs = (inp.exercises || []).map(function (e) { return Object.assign({}, e, { work: workSets(e.sets) }); }).filter(function (e) { return e.work.length; });
    if (!exs.length) return null;
    var pts = 0, max = 0, notes = [], highs = [];
    function add(p, m, ok, text, tip) { p = Math.max(0, Math.min(m, p)); pts += p; max += m; notes.push({ ok: ok, text: text, tip: ok ? '' : tip || '', loss: m - p }); }
    var N = exs.reduce(function (a, e) { return a + e.work.length; }, 0);
    /* 1. Progresjon mot forrige sammenlignbare økt (maks 2) */
    var cmp = [], up = [], same = [], down = [], prs = [];
    exs.forEach(function (e) {
      var top = Math.max.apply(null, e.work.map(sessionE));
      var isPr = !!(e.best && top > e.best * 1.005 && !e.bw);
      if (isPr) prs.push(e.name);
      var pw = e.prev ? workSets(e.prev) : [];
      if (!pw.length) return;
      var ptop = Math.max.apply(null, pw.map(sessionE)), d = ptop ? (top - ptop) / ptop : 0;
      var vl = e.work.reduce(function (a, x) { return a + (num(x.weightKg) || 1) * num(x.reps); }, 0), pvl = pw.reduce(function (a, x) { return a + (num(x.weightKg) || 1) * num(x.reps); }, 0);
      /* En ny rekord er alltid fremgang, også når den bare er litt over forrige økt. */
      var st = isPr || d >= 0.01 || (d > -0.01 && vl > pvl * 1.03) ? 'up' : d > -0.01 ? 'same' : d > -0.04 ? 'slight' : 'down';
      cmp.push(st); (st === 'up' ? up : st === 'same' ? same : down).push(e.name);
    });
    function list(a) { return a.length <= 3 ? a.slice(0, -1).join(', ') + (a.length > 1 ? ' og ' : '') + a[a.length - 1] : a.slice(0, 3).join(', ') + ' m.fl.'; }
    if (prs.length) highs.push('Ny rekord på ' + list(prs));
    if (!cmp.length) add(1.4, 2, true, 'Ingen tidligere tall å sammenligne med ennå. Denne økta blir grunnlaget.', '');
    else {
      var avg = cmp.reduce(function (a, s) { return a + (s === 'up' ? 1 : s === 'same' ? 0.65 : s === 'slight' ? 0.35 : 0); }, 0) / cmp.length;
      add(2 * avg, 2, avg >= 0.6,
        (up.length ? 'Fremgang på ' + up.length + ' av ' + cmp.length + ' øvelser' + (down.length ? ', tilbake på ' + list(down) : '') : down.length ? 'Tilbake på ' + list(down) : 'Samme nivå som sist på ' + (cmp.length === 1 ? 'øvelsen' : 'alle ' + cmp.length + ' øvelsene')) + ' sammenlignet med sist',
        down.length > up.length ? 'når tallene går tilbake: sjekk søvn, mat og pauser, og prøv å slå repsene fra sist før du legger på vekt'
          : 'på øvelsene som sto stille: ta én rep mer per sett, og legg på 2,5 kg når du klarer toppen av rep-området (dobbel progresjon)');
      var upOnly = up.filter(function (n) { return prs.indexOf(n) < 0; });
      if (upOnly.length) highs.push('Fremgang på ' + upOnly.slice(0, 3).join(', ') + (upOnly.length > 3 ? ' m.fl.' : ''));
    }
    /* 2. Volum (maks 1,5) */
    var lo = inp.volume ? 12 : 9, hi = inp.volume ? 30 : 24;
    var vp = N >= lo && N <= hi ? 1.5 : N >= lo - 3 && N <= hi + 6 ? 1 : N < lo - 3 ? 0.5 : 0.8;
    var mus = {};
    exs.forEach(function (e) { Object.keys(e.muscles || {}).forEach(function (m) { mus[m] = (mus[m] || 0) + e.work.length * e.muscles[m]; }); });
    var over = Object.keys(mus).filter(function (m) { return mus[m] > 12; });
    vp = Math.max(0.5, vp - 0.25 * over.length);
    add(vp, 1.5, N >= lo && N <= hi && !over.length,
      N + ' arbeidssett' + (N < lo ? ' – i minste laget' : N > hi ? ' – mye for én økt' : ' – passe mengde for én økt') + (over.length ? '; ' + over.join(' og ') + ' fikk over 12 sett' : ''),
      N < lo ? 'litt mer volum: ' + lo + '–' + hi + ' harde sett er et godt nivå for en økt, f.eks. ett sett ekstra på de viktigste øvelsene'
        : over.length ? 'fordel settene: over ~11 sett for én muskel i samme økt gir lite ekstra – flytt noen til en annen dag'
        : 'færre sett, men tyngre: over ' + hi + ' sett i én økt gir lite ekstra og mer slitasje');
    /* 3. Rep-område (maks 1) */
    var allW = [].concat.apply([], exs.map(function (e) { return e.timed ? [] : e.work; })); /* sekunder (planke) er ikke reps */
    var inR = allW.filter(function (x) { return x.reps >= 5 && x.reps <= 30; }).length, lowR = allW.filter(function (x) { return x.reps < 5; }).length;
    var share = allW.length ? inR / allW.length : 1;
    if (allW.length) add(share, 1, share >= 0.8, share >= 0.8 ? 'Repsene ligger der muskelvekst skjer (5–30 per sett)' : Math.round((1 - share) * 100) + ' % av settene er utenfor 5–30 reps',
      lowR > allW.length - inR - lowR ? 'sett med 1–4 reps bygger mest styrke; for muskelvekst bør de fleste settene ha 5–30 reps' : 'over 30 reps tar lang tid: legg på vekt så du havner under 30');
    /* 4. Innsats, sett indirekte (maks 0,5) */
    var multi = 0, flat = 0, single = 0;
    exs.forEach(function (e) {
      if (e.work.length < 2) { single++; return; }
      if (e.timed) return;
      var tw = Math.max.apply(null, e.work.map(function (x) { return num(x.weightKg) || 0; }));
      var at = e.work.filter(function (x) { return (num(x.weightKg) || 0) === tw; });
      if (at.length < 2) return;
      multi++;
      if (at.every(function (x) { return x.reps === at[0].reps; }) && at[0].reps >= 8) flat++;
    });
    if (multi) add(0.5 * (1 - flat / multi), 0.5, flat / multi <= 0.5,
      flat / multi <= 0.5 ? 'Repsene falt utover i settene – tegn på at du jobbet nær failure' : 'Like mange reps i alle settene på ' + flat + ' av ' + multi + ' øvelser',
      'gå nærmere failure: stopp 0–2 reps før du ikke klarer flere. Klarer du like mange reps i alle sett, kan vekten opp');
    if (single > exs.length / 2 && exs.length >= 3) notes.push({ ok: false, text: single + ' øvelser med bare ett sett', tip: 'ett sett fungerer hvis det går helt til failure, men 2–3 sett gir mer', loss: 0.2 });
    /* 5. Tid og pauser (maks 1) */
    var Nall = exs.reduce(function (a, e) { return a + (e.sets || []).filter(function (x) { return num(x.reps) > 0; }).length; }, 0);
    var dur = num(inp.durationMin), mps = dur && Nall ? dur / Nall : null;
    if (mps) {
      var tp = mps >= 2 && mps <= 5.5 ? 1 : (mps >= 1.5 && mps < 2) || (mps > 5.5 && mps <= 7) ? 0.6 : 0.3;
      add(tp, 1, tp === 1, Math.round(dur) + ' min, ca. ' + (Math.round(mps * 10) / 10).toString().replace('.', ',') + ' min per sett' + (mps < 2 ? ' – korte pauser' : mps > 5.5 ? ' – lange pauser' : ''),
        mps < 2 ? 'litt lengre pauser: hvile over 60–90 sek mellom settene gir litt mer vekst' : 'kortere pauser: over ~3 min hvile gir lite ekstra, og økta blir lang');
      if (dur > 110) notes.push({ ok: false, text: 'Økta varte over ' + Math.floor(dur / 60) + ' time' + (dur >= 120 ? 'r' : ''), tip: 'kutt øvelser som gir lite, og hold økta under ca. 90 min', loss: 0.1 });
    }
    var score = pts / max * 6, grade = Math.max(1, Math.min(6, Math.round(score)));
    return { grade: grade, score: Math.round(score * 10) / 10, notes: notes, highlights: highs, sets: N, durationMin: dur || null, minPerSet: mps ? Math.round(mps * 10) / 10 : null,
      muscles: Object.keys(mus).sort(function (a, b) { return mus[b] - mus[a]; }).map(function (m) { return { name: m, sets: Math.round(mus[m] * 10) / 10 }; }) };
  }

  /* ---------- Anbefalt vekt og reps for i dag ----------
   * Dobbel progresjon innenfor et rep-område, slik forskningen beskriver:
   * - Øk vekten 2–10 % (minste steg på apparatet) når du klarer 1–2 reps over målet (ACSM 2009, progresjonsmodeller).
   * - Ellers samme vekt og én rep mer; flere reps på samme vekt gir like mye vekst som mer vekt (Plotkin mfl. 2022).
   * - Rep-område: vanlig økt 5–8 (basisøvelser) / 6–10 (isolasjon), volumøkt 8–12 / 10–15. Alt i 5–30 gir vekst når
   *   settene går nær failure (Schoenfeld mfl. 2017), og 0–2 reps før failure er nok (Refalo mfl. 2024).
   * - Ny vekt: reps regnes ut fra estimert 1RM (Epley), og fallet mellom settene fra sist beholdes.
   * - Gikk tallene ned to økter på rad: ca. 10 % lettere i dag og bygg opp igjen. Lenge siden sist (> 14 dager): samme nivå.
   * hist: [{ date, same (samme økttype), sets:[{weightKg,reps}] }] nyeste først. o: { compound, volume, timed, today } */
  function roundStep(w, step, base) { var b = isNum(base) ? base : 0; return Math.round((b + Math.round((w - b) / step) * step) * 100) / 100; }
  function recommendSets(hist, o) {
    o = o || {};
    hist = (hist || []).map(function (h) { return Object.assign({}, h, { work: workSets(h.sets) }); }).filter(function (h) { return h.work.length; });
    if (!hist.length) return null;
    var range = o.volume ? (o.compound ? [8, 12] : [10, 15]) : (o.compound ? [5, 8] : [6, 10]), lo = range[0], hi = range[1];
    var ws = [];
    hist.forEach(function (h) { h.work.forEach(function (x) { var w = num(x.weightKg); if (w > 0 && ws.indexOf(w) < 0) ws.push(w); }); });
    ws.sort(function (a, b) { return a - b; });
    var step = 0;
    for (var i = 1; i < ws.length; i++) { var dd = Math.round((ws[i] - ws[i - 1]) * 100) / 100; if (dd >= 0.5 && (!step || dd < step)) step = dd; }
    if (!step || step > 10) step = 2.5;
    /* Minste fornuftige økning: små hopp som 0,5 kg på 100+ kg kommer oftest av avrunding (lb → kg), ikke av utstyret. */
    var wMax = ws.length ? ws[ws.length - 1] : 0, minStep = wMax >= 40 ? 2.5 : wMax >= 15 ? 1 : 0.5;
    var floored = step < minStep;
    if (floored) step = minStep;
    var base = ws.length && !floored ? ws[0] : 0;
    function e1(x) { var w = num(x.weightKg), r = num(x.reps); return w > 0 && r > 0 ? w * (1 + Math.min(r, 15) / 30) : 0; }
    function bestE(h) { return Math.max.apply(null, h.work.map(e1)); }
    function repsAt(e, w) { return Math.max(1, Math.floor(30 * (e / w - 1))); }
    var same = hist.filter(function (h) { return h.same; }), last = same[0], src = last || hist[0];
    var prevSets = src.work.slice(0, 4).map(function (x) { return { w: num(x.weightKg) || 0, r: num(x.reps) }; });
    if (prevSets.length === 1) prevSets.push({ w: prevSets[0].w, r: prevSets[0].r });
    function out(plan, kind, why, badge, points) {
      plan = plan.map(function (x, i) {
        var w = x.w > 0 ? Math.round(x.w * 100) / 100 : null, r = Math.max(1, Math.round(x.r)), p = kind === 'convert' ? null : prevSets[i];
        return { w: w, r: r, dw: p ? Math.round(((w || 0) - (p.w || 0)) * 100) / 100 : 0, dr: p ? r - p.r : 0 };
      });
      return { plan: plan, weight: plan[0].w, reps: plan.map(function (x) { return x.r; }), sets: plan.length, range: o.timed ? null : range, kind: kind, why: why, badge: badge || '', points: points || [why], step: step, from: src.date };
    }
    var W = Math.max.apply(null, prevSets.map(function (x) { return x.w; }));
    if (o.timed) return out(prevSets.map(function (x) { return { w: x.w, r: x.r + 5 }; }), 'reps', 'Hold 5 sekunder lenger enn sist.', '+5 sek', ['5 sekunder lenger enn sist']);
    if (!W) return out(prevSets.map(function (x, i) { return { w: 0, r: x.r + (i === 0 ? 1 : 0) }; }), 'reps', 'Kroppsvekt: én rep mer enn sist.', '+1 rep', ['Én rep mer på første sett', 'Ved ' + hi + '+ reps i alle sett: legg på ekstra vekt']);
    var drops = prevSets.map(function (x) { return prevSets[0].r - x.r; });
    if (!last) {
      var e0 = bestE(hist[0]), t = Math.round((lo + hi) / 2), w0 = roundStep(e0 / (1 + t / 30), step, base);
      return out(drops.map(function (d) { return { w: w0, r: Math.max(lo, Math.min(hi, repsAt(e0, w0) - 1) - d) }; }), 'convert', 'Regnet ut fra beste sett.', 'Beregnet', ['Første ' + (o.volume ? 'volumøkt' : 'vanlige økt') + ' med øvelsen', 'Ut fra beste sett ellers, ca. ' + Math.round(e0) + ' kg 1RM', 'Mål: ' + lo + '–' + hi + ' reps']);
    }
    var days = o.today && last.date ? Math.round((new Date(o.today + 'T12:00:00') - new Date(last.date + 'T12:00:00')) / 864e5) : 0;
    if (days > 14) return out(prevSets, 'hold', days + ' dager siden sist.', 'Samme', [days + ' dager siden sist', 'Start på samme nivå, bygg videre neste gang']);
    if (same.length >= 3) {
      var a = bestE(same[0]), b = bestE(same[1]), c = bestE(same[2]);
      if (a < b * 0.97 && b < c * 0.97) {
        var wd = roundStep(W * 0.9, step, base);
        return out(drops.map(function (d) { return { w: wd, r: Math.min(hi, Math.max(lo, repsAt(c, wd) - 2 - d)) }; }), 'down', 'Ned to økter på rad.', '−10 %', ['Tallene har gått ned to økter på rad', 'Rundt 10 % lettere i dag, bygg opp igjen', 'Sjekk søvn, mat og pauser']);
      }
    }
    /* Sett for sett: klarte du toppen av området, går vekten opp (store hopp, over 10 %, først ved 2 reps over).
     * Langt under området: litt lettere. Ellers samme vekt, og én rep mer på første sett som ikke er på toppen. */
    var plusUsed = false, nUp = 0, nDown = 0;
    var plan = prevSets.map(function (x, i) {
      var big = step / x.w > 0.1, need = big ? hi + 2 : hi, e = x.w * (1 + Math.min(x.r, 15) / 30);
      if (x.r >= need) { var wu = roundStep(x.w + step, step, base); nUp++; return { w: wu, r: Math.min(hi, Math.max(lo, repsAt(e, wu))) }; }
      if (x.r < lo - 1 && x.w - step > 0) { var wl = roundStep(x.w - step, step, base); nDown++; return { w: wl, r: Math.min(hi, Math.max(lo, repsAt(e, wl))) }; }
      var add = 0;
      if (!plusUsed && x.r < need) { add = 1; plusUsed = true; } else if (i > 0 && x.r < prevSets[0].r - 1) add = 1;
      return { w: x.w, r: Math.min(need, x.r + add) };
    });
    var fmtStep = String(Math.round(step * 100) / 100).replace('.', ',');
    if (nUp) return out(plan, 'up', 'Mer vekt.', '+' + fmtStep + ' kg', ['Du nådde ' + hi + ' reps sist', 'Mer vekt der du klarte det', 'Mål: ' + lo + '–' + hi + ' reps']);
    if (nDown) return out(plan, 'down', 'Litt lettere.', '−' + fmtStep + ' kg', ['Under ' + lo + ' reps sist', 'Litt lettere gir flere gode reps', 'Mål: ' + lo + '–' + hi + ' reps']);
    var need0 = step / prevSets[0].w > 0.1 ? hi + 2 : hi;
    return out(plan, 'reps', 'Samme vekt, én rep mer.', '+1 rep', ['Samme vekt, én rep mer enn sist', 'Mål: ' + lo + '–' + need0 + ' reps', 'Ved ' + need0 + ' reps: +' + fmtStep + ' kg' + (need0 > hi ? ' (stort vekthopp)' : '')]);
  }

  /* ---------- Muskelnivå 1–6 ----------
   * Styrkenormer fra Strength Level (strengthlevel.com, millioner av registrerte løft, hentet desember 2026), estimert 1RM i kg
   * for hele miljøet: [Beginner, Novice, Intermediate, Advanced, Elite] = sterkere enn 5 / 20 / 50 / 80 / 95 % av løfterne.
   * Elite her (nivå 10) settes 20 % over deres «Elite» (≈ topp 1 %, på høyde med ExRx sitt «Elite: utøver i styrkeidrett»),
   * så det skal være ekstremt vanskelig. Kroppsvekt: normene gjelder snittløfteren (ca. 82 kg menn / 66 kg kvinner) og skaleres
   * med (kroppsvekt / snitt)^0,7, som stemmer med tabellene deres per kroppsvekt. Hantelnormer gjelder én manual. */
  var STD = {
    bench: { m: [47, 70, 98, 132, 169], f: [17, 31, 51, 74, 101], g: 'Bryst', n: 'Benkpress' },
    incline_bench: { m: [43, 63, 86, 114, 144], f: [15, 27, 43, 63, 85], g: 'Bryst', n: 'Skråbenk' },
    smith_bench: { m: [46, 69, 97, 130, 166], f: [17, 31, 52, 77, 106], g: 'Bryst', n: 'Smith benkpress' },
    chest_press: { m: [32, 57, 90, 131, 177], f: [10, 21, 38, 59, 84], g: 'Bryst', n: 'Brystpress maskin' },
    machine_fly: { m: [37, 58, 85, 118, 154], f: [13, 24, 40, 59, 80], g: 'Bryst', n: 'Flyes maskin' },
    cable_fly: { m: [7, 18, 35, 57, 84], f: [3, 10, 20, 35, 53], g: 'Bryst', n: 'Kabelflyes' },
    db_fly: { m: [6, 13, 24, 37, 52], f: [3, 7, 12, 19, 27], g: 'Bryst', n: 'Flyes manual' },
    lat_pulldown: { m: [42, 60, 82, 107, 134], f: [23, 34, 47, 63, 80], g: 'Rygg', n: 'Nedtrekk' },
    straight_pulldown: { m: [18, 32, 52, 77, 105], f: [11, 19, 31, 45, 60], g: 'Rygg', n: 'Nedtrekk strake armer' },
    cable_row: { m: [41, 60, 84, 112, 142], f: [22, 33, 48, 65, 84], g: 'Rygg', n: 'Sittende roing' },
    bent_row: { m: [43, 62, 87, 116, 147], f: [18, 30, 44, 62, 82], g: 'Rygg', n: 'Roing stang' },
    t_bar: { m: [37, 59, 89, 124, 164], f: [16, 30, 47, 70, 95], g: 'Rygg', n: 'T-bar roing' },
    db_row: { m: [10, 20, 34, 51, 71], f: [6, 12, 20, 30, 42], g: 'Rygg', n: 'Roing manual' },
    deadlift: { m: [78, 112, 152, 200, 250], f: [38, 60, 87, 120, 157], g: 'Rygg', n: 'Markløft' },
    ohp: { m: [29, 44, 62, 84, 107], f: [13, 21, 33, 46, 61], g: 'Skuldre', n: 'Skulderpress stang' },
    db_shoulder: { m: [13, 21, 30, 42, 55], f: [6, 10, 15, 21, 28], g: 'Skuldre', n: 'Skulderpress manual' },
    machine_shoulder: { m: [25, 45, 73, 108, 148], f: [8, 18, 31, 49, 70], g: 'Skuldre', n: 'Skulderpress maskin' },
    db_lat: { m: [4, 9, 16, 24, 34], f: [3, 6, 9, 13, 18], g: 'Skuldre', n: 'Sidehev manual' },
    cable_lat: { m: [3, 8, 15, 26, 39], f: [2, 5, 10, 15, 22], g: 'Skuldre', n: 'Sidehev kabel' },
    machine_lat: { m: [22, 37, 58, 84, 113], f: [9, 17, 28, 42, 58], g: 'Skuldre', n: 'Sidehev maskin' },
    rear_fly: { m: [4, 13, 28, 49, 75], f: [3, 7, 14, 23, 34], g: 'Bakre skulder', n: 'Omvendt flyes' },
    bb_curl: { m: [19, 30, 45, 62, 82], f: [8, 15, 24, 36, 50], g: 'Biceps', n: 'Curl stang' },
    db_curl: { m: [7, 13, 21, 31, 42], f: [4, 7, 12, 18, 25], g: 'Biceps', n: 'Curl manual' },
    hammer: { m: [9, 15, 23, 32, 43], f: [5, 8, 12, 18, 23], g: 'Biceps', n: 'Hammercurl' },
    pushdown: { m: [19, 34, 54, 79, 107], f: [10, 18, 30, 45, 62], g: 'Triceps', n: 'Triceps pushdown' },
    lying_ext: { m: [17, 28, 42, 59, 78], f: [7, 13, 21, 31, 42], g: 'Triceps', n: 'Liggende triceps' },
    squat: { m: [64, 93, 130, 173, 219], f: [30, 48, 73, 103, 136], g: 'Forside lår', n: 'Knebøy' },
    smith_squat: { m: [48, 79, 120, 170, 225], f: [22, 41, 66, 98, 134], g: 'Forside lår', n: 'Smith knebøy' },
    leg_press: { m: [96, 153, 227, 316, 414], f: [52, 94, 151, 222, 302], g: 'Forside lår', n: 'Beinpress' },
    hack_squat: { m: [59, 98, 152, 217, 289], f: [26, 53, 92, 142, 200], g: 'Forside lår', n: 'Hack squat' },
    leg_ext: { m: [43, 68, 99, 137, 179], f: [23, 39, 61, 88, 119], g: 'Forside lår', n: 'Beinspark' },
    lying_curl: { m: [26, 43, 63, 89, 116], f: [15, 25, 37, 53, 70], g: 'Bakside lår og sete', n: 'Liggende lårcurl' },
    seated_curl: { m: [35, 55, 80, 110, 143], f: [20, 32, 49, 69, 92], g: 'Bakside lår og sete', n: 'Sittende lårcurl' },
    rdl: { m: [58, 87, 122, 164, 210], f: [31, 48, 68, 93, 120], g: 'Bakside lår og sete', n: 'Rumensk markløft' },
    hip_thrust: { m: [45, 85, 140, 208, 286], f: [35, 64, 102, 149, 203], g: 'Bakside lår og sete', n: 'Hip thrust' },
    calf: { m: [43, 82, 137, 205, 283], f: [22, 49, 88, 140, 200], g: 'Legger', n: 'Tåhev maskin' },
    cable_crunch: { m: [23, 41, 65, 95, 128], f: [12, 30, 57, 94, 138], g: 'Mage', n: 'Kabelcrunch' }
  };
  var LEVEL_GROUPS = ['Bryst', 'Rygg', 'Skuldre', 'Bakre skulder', 'Biceps', 'Triceps', 'Forside lår', 'Bakside lår og sete', 'Legger', 'Mage'];
  /* Hvilken norm en øvelse hører til. Ser på navnet du har skrevet først (sier det «manual» eller ikke), så øvelsesbanken. */
  function stdKeyFor(raw, lib) {
    var n = String(raw || '').toLowerCase(), t = n + ' ' + String(lib || '').toLowerCase(), has = function (re) { return re.test(n) || re.test(t); };
    var db = /dumb|manual|hantel|\bdb\b/.test(n), cab = /cab|kabel/.test(n), mach = /maskin|machine/.test(n);
    if (/rear|reverse fly|bakre|omvendt|face pull/.test(t)) return /face pull/.test(t) ? null : 'rear_fly';
    if (/smith/.test(n) && /incline|skrå/.test(n)) return 'incline_bench';
    if (/smith/.test(n) && /squat|knebøy/.test(n)) return 'smith_squat';
    if (/smith/.test(n) && /bench|benk|press/.test(n)) return 'smith_bench';
    if (/close|smal/.test(n) && /bench|benk/.test(n)) return null;
    if (/bench|benk/.test(n) && !db) return /incline|skrå/.test(n) ? 'incline_bench' : /decline/.test(n) ? 'bench' : 'bench';
    if (/chest press|brystpress/.test(t) && !db) return 'chest_press';
    if (/pec deck|butterfly|machine fly|flyes maskin/.test(t)) return 'machine_fly';
    if (/fly|flye/.test(t) && !/pullover/.test(t)) return db && !cab ? 'db_fly' : 'cable_fly';
    if (/straight|strak/.test(t) && /pulldown|nedtrekk/.test(t)) return 'straight_pulldown';
    if (/pulldown|nedtrekk/.test(t)) return 'lat_pulldown';
    if (/t-bar|t bar/.test(t)) return 't_bar';
    if (/row|roing/.test(t) && !/upright|stående roing/.test(t)) return db || /enarms|one arm/.test(t) ? 'db_row' : /barbell|stang|bent over|pendlay|foroverbøyd/.test(n) ? 'bent_row' : 'cable_row';
    if (/romanian|rumensk|rdl|stiff/.test(t)) return 'rdl';
    if (/deadlift|markløft/.test(t) && !/single|trap|rack/.test(t)) return 'deadlift';
    if (/hack/.test(t)) return 'hack_squat';
    if (/calf|tåhev|legger/.test(t)) return 'calf';
    if (/leg press|beinpress/.test(t)) return 'leg_press';
    if (/squat|knebøy/.test(t) && !/goblet|split|sissy|bulgar|pendulum|belt/.test(t)) return 'squat';
    if (/leg ext|beinspark|knestrekk/.test(t)) return 'leg_ext';
    if (/seated leg curl|sittende lårcurl/.test(t)) return 'seated_curl';
    if (/leg curl|lårcurl/.test(t) && !/nordic/.test(t)) return 'lying_curl';
    if (/hip thrust/.test(t)) return 'hip_thrust';
    if (/lateral|side delt|sidehev|y-raise/.test(t)) return cab ? 'cable_lat' : mach ? 'machine_lat' : 'db_lat';
    if (/shoulder press|skulderpress|overhead press|military|ohp|arnold/.test(t)) return db || /arnold/.test(n) ? 'db_shoulder' : mach ? 'machine_shoulder' : 'ohp';
    if (/hammer/.test(t)) return 'hammer';
    if (/curl/.test(t) && !/leg|wrist|reverse|nordic/.test(t)) return /barbell|stang|ez/.test(n) ? 'bb_curl' : cab || /bayesian|spider|preacher|machine/.test(t) ? null : 'db_curl';
    if (/pushdown|push down|press ned/.test(t)) return 'pushdown';
    if (/skull|lying tricep|liggende tricep|french/.test(t)) return 'lying_ext';
    if (/cable crunch|kabelcrunch/.test(t)) return 'cable_crunch';
    return null;
  }
  /* 6 nivåer, som de vanlige styrkenormene (5 trinn hos Strength Level og ExRx) pluss ett ekstremt Elite-trinn:
   * Jern < Novice (svakere enn 80 %), Bronse ≥ Novice (topp 80 %), Sølv ≥ Intermediate (topp 50 %), Gull ≥ Advanced (topp 20 %),
   * Diamant ≥ deres Elite (topp 5 %), Elite ≥ 120 % av deres Elite (ca. topp 1 %, nivå som utøvere i styrkeidrett). */
  var LEVEL_NAMES = ['', 'Jern', 'Bronse', 'Sølv', 'Gull', 'Diamant', 'Elite'];
  var LEVEL_MAX = 6;
  function levelThreshold(std, lvl) { return [0, 0, std[1], std[2], std[3], std[4], std[4] * 1.2][lvl]; }
  function strengthScore(e1, std) {
    if (e1 < std[1]) return 1 + Math.max(0, e1 / std[1]) * 0.999;
    for (var k = 2; k < LEVEL_MAX; k++) { var a = levelThreshold(std, k), b = levelThreshold(std, k + 1); if (e1 < b) return k + (e1 - a) / (b - a); }
    return LEVEL_MAX;
  }
  /* Treningsmengde: snitt harde sett per uke for muskelen (10–20 per uke er et godt nivå for vekst). */
  function volScore(s) { return s <= 0 ? 1 : s < 3 ? 2 : s < 6 ? 3 : s < 10 ? 4 : s < 15 ? 5 : 6; }
  /* lifts: [{ name, key, e1rm }], setsPerWeek: { gruppe: snitt harde sett per uke siste 8 uker }, bw, sex ('mann'/'kvinne') */
  function muscleLevels(lifts, setsPerWeek, bw, sex) {
    var fem = sex === 'kvinne', ref = fem ? 66 : 82, f = Math.pow((num(bw) || ref) / ref, 0.7);
    setsPerWeek = setsPerWeek || {};
    return LEVEL_GROUPS.map(function (g) {
      var rows = (lifts || []).filter(function (l) { return l.key && STD[l.key] && STD[l.key].g === g && l.e1rm > 0; }).map(function (l) {
        var st = (fem ? STD[l.key].f : STD[l.key].m).map(function (x) { return x * f; });
        return { name: l.name, key: l.key, e1rm: l.e1rm, std: st, s: strengthScore(l.e1rm, st) };
      }).sort(function (a, b) { return b.s - a.s; });
      var best = rows[0] || null, S = best ? best.s : null, spw = setsPerWeek[g] || 0, V = volScore(spw);
      /* Styrken bestemmer nivået; treningsmengden (sett per uke) flytter skåren litt opp eller ned (±0,4). */
      var C = S === null ? Math.min(3, V) : S + (V - 3.5) * 0.15, lvl = Math.max(1, Math.min(LEVEL_MAX, Math.floor(C + 1e-9)));
      var eliteBlocked = false;
      if (lvl >= LEVEL_MAX && (S === null || S < LEVEL_MAX)) lvl = LEVEL_MAX - 1;
      if (S !== null && S >= LEVEL_MAX) { if (V >= 4) lvl = LEVEL_MAX; else { lvl = LEVEL_MAX - 1; eliteBlocked = true; } }
      if (S !== null && lvl > Math.floor(S) + 1) lvl = Math.floor(S) + 1;
      var next = null;
      if (best && lvl < LEVEL_MAX && !eliteBlocked) {
        var target = Math.min(LEVEL_MAX, lvl + 1), kg = levelThreshold(best.std, target);
        next = { level: target, name: best.name, kg: Math.round(kg * 2) / 2, now: Math.round(best.e1rm * 2) / 2 };
      }
      return { group: g, level: lvl, name: LEVEL_NAMES[lvl], score: Math.round(C * 100) / 100, strength: S === null ? null : Math.round(S * 100) / 100,
        volume: Math.round(V * 10) / 10, setsPerWeek: Math.round(spw * 10) / 10, lifts: rows, elite: lvl === LEVEL_MAX, eliteBlocked: eliteBlocked, next: next, progress: Math.max(0, Math.min(1, C - Math.floor(C))) };
    });
  }

  /* ---------- Måltidsforslag ----------
   * Fra det du har (f.eks. kyllingfilet, potet, brokkoli) og et mål for måltidet (kcal og protein):
   * grønnsaker får en vanlig porsjon, fettkilder litt, proteinkilden nok til proteinmålet og karbokilden resten av kaloriene.
   * Mengder du har låst selv beholdes. Returnerer gram per vare og rollen den fikk. */
  function mealRole(per) {
    var k = per && isNum(per.kcal) ? per.kcal : 0;
    if (!k) return 'veg';
    var pe = (per.protein || 0) * 4 / k, ce = (per.carbs || 0) * 4 / k, fe = (per.fat || 0) * 9 / k;
    if (k < 70 && pe < 0.45) return 'veg';
    if (pe >= 0.4) return 'protein';
    if (fe >= 0.6) return 'fat';
    if (ce >= 0.45) return 'carb';
    return pe >= 0.25 ? 'protein' : 'carb';
  }
  function suggestMeal(list, target) {
    var K = Math.max(0, target.kcal || 0), P = Math.max(0, target.protein || 0);
    var roles = list.map(function (x) { return x.role || mealRole(x.per100); });
    var g = list.map(function (x) { return x.locked && isNum(x.grams) ? x.grams : 0; });
    function kc(i) { return (list[i].per100.kcal || 0) * g[i] / 100; }
    function pr(i) { return (list[i].per100.protein || 0) * g[i] / 100; }
    var free = function (i) { return !list[i].locked; };
    var nVeg = roles.filter(function (r, i) { return r === 'veg' && free(i); }).length;
    roles.forEach(function (r, i) {
      if (!free(i)) return;
      if (r === 'veg') g[i] = nVeg > 2 ? 100 : 150;
      if (r === 'fat') g[i] = (list[i].per100.kcal || 0) > 650 ? 10 : 30;
    });
    var prot = [], carb = [];
    roles.forEach(function (r, i) { if (free(i) && r === 'protein') prot.push(i); if (free(i) && r === 'carb') carb.push(i); });
    for (var it = 0; it < 8; it++) {
      var fixedP = 0, fixedK = 0;
      list.forEach(function (x, i) { if (prot.indexOf(i) < 0 && carb.indexOf(i) < 0) { fixedP += pr(i); fixedK += kc(i); } });
      var carbP = carb.reduce(function (a, i) { return a + pr(i); }, 0);
      var need = Math.max(0, P - fixedP - carbP);
      prot.forEach(function (i) { var p100 = list[i].per100.protein || 0; g[i] = p100 > 0 ? Math.min(450, Math.max(40, need / prot.length / p100 * 100)) : 100; });
      var left = K - fixedK - prot.reduce(function (a, i) { return a + kc(i); }, 0);
      carb.forEach(function (i) { var k100 = list[i].per100.kcal || 0; g[i] = k100 > 0 ? Math.min(600, Math.max(0, left / carb.length / k100 * 100)) : 0; });
    }
    /* For lite kalorier igjen til proteinet: skaler ned frie varer så måltidet holder seg innenfor. */
    var tot = list.reduce(function (a, x, i) { return a + kc(i); }, 0);
    if (K > 0 && tot > K * 1.05) {
      var lockedK = list.reduce(function (a, x, i) { return a + (free(i) ? 0 : kc(i)); }, 0), freeK = tot - lockedK;
      var f = freeK > 0 ? Math.max(0.3, (K - lockedK) / freeK) : 1;
      list.forEach(function (x, i) { if (free(i)) g[i] *= f; });
    }
    return {
      grams: g.map(function (v, i) { if (!free(i)) return v; return v < 100 ? Math.round(v / 5) * 5 : Math.round(v / 10) * 10; }),
      roles: roles
    };
  }

  /* ---------- Beregning ---------- */
  /* per100: { kcal, protein, ... } der manglende verdi er null/undefined (ikke 0). */
  function scale(per100, qty) {
    var out = {};
    NUTRIENTS.forEach(function (k) {
      var v = per100 ? per100[k] : null;
      out[k] = isNum(v) ? v * qty / 100 : null;
    });
    return out;
  }

  /* Beregn én ingrediens. Returnerer { qty, basis, values, notes }. */
  function calcItem(product, amount, unit) {
    if (!product || !product.per100) throw new Error('Produktet mangler næringsdata.');
    var b = toBasis(product, amount, unit);
    return { qty: b.qty, basis: b.basis, values: scale(product.per100, b.qty), notes: b.notes };
  }

  /* Summer verdier. Manglende verdier telles ikke som 0: missing[k] = antall varer uten data. */
  function sum(list) {
    var total = {}, missing = {};
    NUTRIENTS.forEach(function (k) { total[k] = 0; missing[k] = 0; });
    (list || []).forEach(function (v) {
      NUTRIENTS.forEach(function (k) {
        if (v && isNum(v[k])) total[k] += v[k]; else missing[k] += 1;
      });
    });
    return { values: total, missing: missing, count: (list || []).length };
  }

  function divide(values, n) {
    var out = {};
    NUTRIENTS.forEach(function (k) { out[k] = isNum(values[k]) ? values[k] / n : null; });
    return out;
  }

  function round(v, d) {
    if (!isNum(v)) return null;
    var f = Math.pow(10, d || 0);
    return Math.round(v * f) / f;
  }
  /* Visningsavrunding: kcal hele tall, gram med én desimal (salt to). Summer regnes alltid fra uavrundede tall. */
  function display(values) {
    var out = {};
    NUTRIENTS.forEach(function (k) { out[k] = round(values[k], k === 'kcal' ? 0 : (k === 'salt' ? 2 : 1)); });
    return out;
  }

  /* ---------- Oppskrifter ---------- */
  /* items: [{ key, productId, amount, unit }]. mods: { set: {key|productId: amount}, remove: [key|productId], add: [item] } */
  function applyMods(items, mods) {
    mods = mods || {};
    var set = mods.set || {}, remove = mods.remove || [], add = mods.add || [];
    var used = {};
    var out = [];
    items.forEach(function (it) {
      var ids = [it.key, it.productId].filter(Boolean);
      if (ids.some(function (id) { return remove.indexOf(id) >= 0; })) { ids.forEach(function (id) { used[id] = 1; }); return; }
      var copy = Object.assign({}, it);
      ids.forEach(function (id) {
        if (Object.prototype.hasOwnProperty.call(set, id)) {
          var n = num(set[id]);
          if (n === null || n < 0) throw new Error('Ugyldig mengde for ' + id);
          copy.amount = n; copy.modified = true; used[id] = 1;
        }
      });
      if (copy.amount === 0) return;
      out.push(copy);
    });
    var unknown = Object.keys(set).concat(remove).filter(function (id) { return !used[id]; });
    if (unknown.length) throw new Error('Fant ikke ingrediens i oppskriften: ' + unknown.join(', '));
    add.forEach(function (it) { out.push(Object.assign({ added: true }, it)); });
    return out;
  }

  /* Beregn hel oppskrift. getProduct(id) -> produkt. Returnerer total og per porsjon. */
  function calcRecipe(version, getProduct, mods) {
    var items = applyMods(version.items || [], mods);
    var rows = items.map(function (it) {
      var p = getProduct(it.productId);
      if (!p) throw new Error('Mangler produkt ' + it.productId + ' i matdatabasen.');
      var c = calcItem(p, it.amount, it.unit || 'g');
      return { item: it, product: p, qty: c.qty, basis: c.basis, values: c.values, notes: c.notes };
    });
    var t = sum(rows.map(function (r) { return r.values; }));
    var portions = num(version.portions) || 1;
    return { rows: rows, total: t.values, missing: t.missing, portions: portions, perPortion: divide(t.values, portions) };
  }

  /* Andel av en oppskrift: porsjoner, eller gram av ferdig rett når ferdigvekt er kjent. */
  function recipeFraction(version, opts) {
    opts = opts || {};
    if (isNum(num(opts.portionGrams)) && opts.portionGrams !== null && opts.portionGrams !== undefined) {
      var cw = num(version.cookedWeightG);
      if (!cw) throw new Error('Ferdigvekt for oppskriften er ukjent, så jeg kan ikke regne ut fra gram. Oppgi antall porsjoner, eller vei hele retten én gang.');
      return num(opts.portionGrams) / cw;
    }
    var portions = num(version.portions) || 1;
    var n = num(opts.portions);
    if (n === null) n = 1;
    if (n <= 0) throw new Error('Antall porsjoner må være større enn 0.');
    return n / portions;
  }

  /* ---------- Validering av produktdata ---------- */
  function validateProduct(p) {
    var errors = [], warnings = [];
    if (!p || typeof p !== 'object') return { ok: false, errors: ['Mangler produktdata.'], warnings: [] };
    if (!p.name || String(p.name).trim().length < 2) errors.push('Produktnavn mangler.');
    var per = p.per100 || {};
    if (!isNum(per.kcal)) errors.push('Energi (kcal per 100) mangler.');
    ['protein', 'carbs', 'fat'].forEach(function (k) { if (!isNum(per[k])) errors.push(LABELS[k] + ' per 100 mangler.'); });
    NUTRIENTS.forEach(function (k) {
      if (per[k] === undefined || per[k] === null) return;
      if (!isNum(per[k]) || per[k] < 0) errors.push(LABELS[k] + ' må være et tall ≥ 0.');
      else if (k !== 'kcal' && per[k] > 100) errors.push(LABELS[k] + ' kan ikke være over 100 g per 100.');
    });
    if (isNum(per.kcal) && per.kcal > 900) errors.push('Over 900 kcal per 100 er ikke mulig.');
    if (isNum(per.sugars) && isNum(per.carbs) && per.sugars > per.carbs + 0.1) errors.push('Sukkerarter kan ikke være mer enn karbohydrater.');
    if (isNum(per.satFat) && isNum(per.fat) && per.satFat > per.fat + 0.1) errors.push('Mettet fett kan ikke være mer enn fett.');
    var mass = ['protein', 'carbs', 'fat', 'fiber', 'salt'].reduce(function (s, k) { return s + (isNum(per[k]) ? per[k] : 0); }, 0);
    if (mass > 102) errors.push('Summen av makronæringsstoffer er over 100 g per 100 g.');
    if (!errors.length) {
      var est = energyFromMacros(per, p.polyols);
      var diff = Math.abs(est - per.kcal);
      if (diff > Math.max(15, per.kcal * 0.12)) warnings.push('Oppgitt energi (' + round(per.kcal) + ' kcal) avviker fra beregnet fra makroer (' + round(est) + ' kcal). Kontroller avlesningen.');
    }
    if (p.basis && p.basis !== 'g' && p.basis !== 'ml') errors.push('Basis må være g eller ml.');
    if (p.edibleFactor !== undefined && p.edibleFactor !== null && !(isNum(p.edibleFactor) && p.edibleFactor > 0 && p.edibleFactor <= 1)) errors.push('Spiselig andel må være mellom 0 og 1.');
    return { ok: errors.length === 0, errors: errors, warnings: warnings };
  }
  /* EU-faktorer. Polyoler (2,4 kcal/g) trekkes fra karbohydrater når de er oppgitt. */
  function energyFromMacros(per, polyols) {
    var pol = isNum(polyols) ? polyols : 0;
    var carbs = (isNum(per.carbs) ? per.carbs : 0) - pol;
    return (isNum(per.protein) ? per.protein : 0) * 4 + carbs * 4 + pol * 2.4 + (isNum(per.fat) ? per.fat : 0) * 9 + (isNum(per.fiber) ? per.fiber : 0) * 2;
  }

  /* Omregning fra deklarasjon per porsjon til per 100. */
  function perServingTo100(perServing, servingGrams) {
    var s = num(servingGrams);
    if (!s || s <= 0) throw new Error('Ugyldig porsjonsstørrelse.');
    var out = {};
    NUTRIENTS.forEach(function (k) { var v = num(perServing[k]); out[k] = v === null ? null : v * 100 / s; });
    return out;
  }

  /* ---------- Energibehov ---------- */
  function mifflin(sex, weightKg, heightCm, age) {
    var base = 10 * weightKg + 6.25 * heightCm - 5 * age;
    return sex === 'kvinne' ? base - 161 : base + 5;
  }

  /* Lineær regresjon på vektmålinger -> kg per dag. */
  function weightTrend(points) {
    var pts = (points || []).filter(function (p) { return isNum(p.kg) && p.date; });
    if (pts.length < 2) return null;
    var t0 = Date.parse(pts[0].date);
    var xs = pts.map(function (p) { return (Date.parse(p.date) - t0) / 86400000; });
    var ys = pts.map(function (p) { return p.kg; });
    var n = xs.length, mx = xs.reduce(add0) / n, my = ys.reduce(add0) / n;
    var sxx = 0, sxy = 0;
    for (var i = 0; i < n; i++) { sxx += (xs[i] - mx) * (xs[i] - mx); sxy += (xs[i] - mx) * (ys[i] - my); }
    if (sxx === 0) return null;
    return { slopeKgPerDay: sxy / sxx, mean: my, n: n, spanDays: xs[n - 1] - xs[0] };
  }
  function add0(a, b) { return a + b; }

  /* Adaptivt estimat av vedlikeholdsbehov. Krever nok data, ellers null. */
  function adaptiveTdee(dayTotals, weights, opts) {
    opts = opts || {};
    var minDays = opts.minDays || 14;
    var logged = (dayTotals || []).filter(function (d) { return d.complete && isNum(d.kcal); });
    var tr = weightTrend(weights);
    if (logged.length < Math.max(10, Math.floor(minDays * 0.7)) || !tr || tr.n < 6 || tr.spanDays < minDays - 1) return null;
    var avg = logged.reduce(function (s, d) { return s + d.kcal; }, 0) / logged.length;
    var tdee = avg - tr.slopeKgPerDay * 7700;
    return { tdee: tdee, avgIntake: avg, kgPerWeek: tr.slopeKgPerDay * 7, days: logged.length, weighIns: tr.n };
  }

  /* Glidende gjennomsnitt (7 dager) over vektmålinger sortert på dato. */
  function rollingAvg(points, days) {
    days = days || 7;
    var sorted = (points || []).slice().sort(function (a, b) { return a.date < b.date ? -1 : 1; });
    return sorted.map(function (p) {
      var end = Date.parse(p.date), start = end - (days - 1) * 86400000;
      var win = sorted.filter(function (q) { var t = Date.parse(q.date); return t >= start && t <= end; });
      return { date: p.date, kg: p.kg, avg: win.reduce(function (s, q) { return s + q.kg; }, 0) / win.length };
    });
  }

  /* ---------- Energibehov fra reelle data ----------
   * Mifflin–St Jeor for hvileforbrenning. Aktivitet legges til som separate komponenter
   * (hverdag/skritt, jobb, styrke, kondisjon) i stedet for én grov aktivitetsfaktor, slik at det
   * er synlig hva estimatet bygger på. Netto MET (MET − 1) brukes for trening, fordi hvileforbruket
   * allerede ligger i grunnlinjen. Usikkerhet ±10 % (typisk avvik for prediksjonsformler). */
  var STEP_BASELINE = 3000;          // skritt som allerede ligger i faktor 1,2
  var KCAL_PER_STEP_PER_KG = 0.00035; // netto, rolig gange
  var JOB_DEFAULT_STEPS = { sittende: 5000, 'stående': 9000, fysisk: 12000 };
  var CARDIO_MET = { lett: 4, moderat: 6, hard: 9 };
  var STRENGTH_MET = 4.5;

  function round50(v) { return Math.round(v / 50) * 50; }
  function round5(v) { return Math.round(v / 5) * 5; }

  /* input: { sex, age, heightCm, weightKg, job, steps:{avg, source}, strength:{sessionsPerWeek, minutes, source}, cardio:{minutesPerWeek, intensity, walking, source} } */
  function estimateEnergy(input) {
    var kg = num(input.weightKg), h = num(input.heightCm), age = num(input.age);
    if (!kg || !h || !age) throw new Error('Trenger alder, høyde og vekt for å beregne energibehov.');
    var bmr = mifflin(input.sex, kg, h, age);
    var assumptions = [], comps = [];
    comps.push({ key: 'base', label: 'Hvileforbrenning + lett hverdag og fordøyelse (BMR × 1,2)', kcal: bmr * 1.2 });
    var job = JOB_DEFAULT_STEPS[input.job] !== undefined ? input.job : null;
    var steps = input.steps && isNum(num(input.steps.avg)) ? num(input.steps.avg) : null;
    var stepsSource = steps !== null ? (input.steps.source || 'oppgitt') : null;
    if (steps === null) {
      steps = JOB_DEFAULT_STEPS[job || 'sittende'];
      stepsSource = 'antatt';
      assumptions.push('Skritt per dag er antatt til ' + steps.toLocaleString('nb-NO') + (job ? ' ut fra jobbtypen' : ' (jobbtype og skritt er ukjent)') + '.');
    }
    if (!job) assumptions.push('Jobbtype er ukjent; antatt mest sittende.');
    comps.push({ key: 'steps', label: 'Gange og hverdagsaktivitet (' + Math.round(steps).toLocaleString('nb-NO') + ' skritt/dag, ' + stepsSource + ')', kcal: Math.max(0, steps - STEP_BASELINE) * KCAL_PER_STEP_PER_KG * kg });
    if (job === 'fysisk') comps.push({ key: 'job', label: 'Fysisk arbeid (løfting, bæring)', kcal: bmr * 0.1 });
    var st = input.strength || {};
    var sSess = num(st.sessionsPerWeek), sMin = num(st.minutes) || 60;
    if (sSess === null) { sSess = 0; assumptions.push('Antall styrkeøkter er ukjent; satt til 0.'); }
    comps.push({ key: 'strength', label: 'Styrketrening (' + fmtN(sSess, 1) + ' økter × ' + Math.round(sMin) + ' min per uke' + (st.source ? ', ' + st.source : '') + ')', kcal: sSess * (sMin / 60) * (STRENGTH_MET - 1) * kg / 7 });
    var cd = input.cardio || {};
    var cMin = num(cd.minutesPerWeek);
    if (cMin === null) { cMin = 0; assumptions.push('Kondisjonstrening er ukjent; satt til 0.'); }
    var met = CARDIO_MET[cd.intensity] || CARDIO_MET.moderat;
    var cKcal = (cMin / 60) * (met - 1) * kg / 7;
    var cLabel = 'Kondisjon (' + Math.round(cMin) + ' min/uke, ' + (cd.intensity || 'moderat') + (cd.source ? ', ' + cd.source : '') + ')';
    if (cd.walking && stepsSource === 'klokke') { cKcal *= 0.5; cLabel += ' – halv vekt fordi gangen er med i skrittallet'; }
    comps.push({ key: 'cardio', label: cLabel, kcal: cKcal });
    var tdee = comps.reduce(function (s, c) { return s + c.kcal; }, 0);
    return { bmr: bmr, tdee: tdee, low: tdee * 0.9, high: tdee * 1.1, components: comps, assumptions: assumptions };
  }
  function fmtN(v, d) { return isNum(v) ? String(round(v, d || 0)).replace('.', ',') : '–'; }

  /* Mål ut fra energibehov og målsetting.
   * goal: fettreduksjon | vedlikehold | muskelvekst; pace: rolig | moderat | raskere */
  var LOSS_RATE = { rolig: 0.0025, moderat: 0.005, raskere: 0.0075 }; // andel av kroppsvekt per uke
  var GAIN_SURPLUS = { rolig: 0.10, moderat: 0.15, raskere: 0.20 }; // overskudd som andel av forbruket (Iraki mfl. 2019: 10–20 %)
  var GAIN_RATE = { rolig: 0.0025, moderat: 0.0035, raskere: 0.005 }; // forventet økning, andel av kroppsvekt per uke (0,25–0,5 %)
  function computeTargets(energy, opts) {
    var kg = num(opts.weightKg), goal = opts.goal || 'fettreduksjon', pace = opts.pace || 'moderat';
    var why = [], warnings = [];
    var tdee = num(opts.tdeeOverride) || energy.tdee;
    var adjust = 0, kgPerWeek = 0;
    if (goal === 'fettreduksjon') {
      var rate = LOSS_RATE[pace] || LOSS_RATE.moderat;
      kgPerWeek = -rate * kg;
      adjust = kgPerWeek * 7700 / 7;
      if (-adjust > tdee * 0.25) { adjust = -tdee * 0.25; kgPerWeek = adjust * 7 / 7700; warnings.push('Underskuddet er begrenset til 25 % av energibehovet.'); }
      why.push('Vekttap i ' + pace + ' tempo: ca. ' + fmtN(rate * 100, 2) + ' % av kroppsvekten per uke (' + fmtN(-kgPerWeek, 2) + ' kg). Forskningen anbefaler 0,5–1 % per uke for å beholde mest mulig muskler når du trener styrke (Helms mfl. 2014).');
    } else if (goal === 'muskelvekst') {
      var gs = GAIN_SURPLUS[pace] || GAIN_SURPLUS.moderat;
      adjust = Math.round(tdee * gs / 10) * 10;
      kgPerWeek = (GAIN_RATE[pace] || GAIN_RATE.moderat) * kg;
      why.push('Vektøkning: overskudd på ' + Math.round(gs * 100) + ' % (+' + adjust + ' kcal), som gir omtrent ' + fmtN(kgPerWeek, 2) + ' kg opp per uke. Anbefalt er 10–20 % overskudd og 0,25–0,5 % av kroppsvekten per uke; jo mer trent du er, jo lavere ende (Iraki mfl. 2019).');
    } else why.push('Vedlikehold: inntak omtrent lik estimert forbruk.');
    var kcal = round50(tdee + adjust);
    var floor = round50(energy.bmr * 1.1);
    if (kcal < floor) {
      kcal = floor;
      /* Tempoet må følge med når kaloriene løftes; før sto det «0,4 kg i uka» ved siden av kalorier som ga under 0,3. */
      if (goal === 'fettreduksjon') kgPerWeek = Math.min(0, (kcal - tdee) * 7 / 7700);
      warnings.push('Kaloriene er satt litt høyere enn tempoet du valgte, så du ikke spiser for lite.' + (goal === 'fettreduksjon' && kgPerWeek < -0.05 ? ' Da går du ned rundt ' + fmtN(-kgPerWeek, 1) + ' kg i uka.' : ''));
    }
    /* Samme grenser som appen godtar når målet lagres. Uten dem fikk små og lette personer et forslag (f.eks. 1 100 kcal)
     * som ikke kunne lagres, og oppstarten stoppet på siste side. */
    if (kcal < 1200) { kcal = 1200; if (kcal > tdee + adjust) { kgPerWeek = goal === 'fettreduksjon' ? Math.min(0, (kcal - tdee) * 7 / 7700) : kgPerWeek; } warnings.push('Forslaget er aldri lavere enn 1 200 kcal.'); }
    if (kcal > 6000) { kcal = 6000; warnings.push('Forslaget er aldri høyere enn 6 000 kcal.'); }
    var pPerKg = goal === 'fettreduksjon' ? 2.2 : goal === 'muskelvekst' ? 1.8 : 1.6;
    /* Proteinet regnes ut fra en referansevekt: ved BMI over 25 brukes vekten ved BMI 25, fordi behovet følger muskelmassen,
     * ikke fettet. Fra 65 år gjelder egne anbefalinger: minst 1,2 g/kg for aktive eldre, 1,2–1,5 ved sykdom (PROT-AGE, Bauer mfl. 2013; ESPEN 2014). */
    var hM = num(opts.heightCm) ? num(opts.heightCm) / 100 : 0, age = num(opts.age), refKg = kg;
    /* Råd, ikke endring av tallene: brukeren bestemmer selv. */
    if (goal === 'fettreduksjon' && age && age < 18) warnings.push('Du er under 18 år. Snakk med helsesykepleier eller fastlegen før du prøver å gå ned i vekt.');
    else if (goal === 'fettreduksjon' && hM && kg < 18.5 * hM * hM) warnings.push('Vekten din er allerede lav for høyden. Snakk med fastlegen før du prøver å gå ned mer.');
    if (hM && kg > 25 * hM * hM) refKg = Math.round(25 * hM * hM * 10) / 10;
    var older = age >= 65;
    if (older) pPerKg = goal === 'muskelvekst' || goal === 'fettreduksjon' ? 1.5 : 1.3;
    var protein = round5(pPerKg * refKg);
    why.push(older
      ? 'Protein ' + fmtN(pPerKg, 1) + ' g/kg: for aktive over 65 år anbefales minst 1,2 g per kg kroppsvekt per dag (PROT-AGE, Bauer mfl. 2013). Har du nyresykdom, snakk med lege først.'
      : goal === 'fettreduksjon'
      ? 'Protein ' + fmtN(pPerKg, 1) + ' g/kg: i kaloriunderskudd beskytter høyt proteininntak muskelmassen. Anbefalt er 2,3–3,1 g per kg fettfri masse (Helms mfl. 2014), som for de fleste tilsvarer rundt 2–2,4 g per kg kroppsvekt.'
      : 'Protein ' + fmtN(pPerKg, 1) + ' g/kg: muskelveksten flater ut rundt 1,6 g/kg, med øvre anslag opp mot 2,2 g/kg (Morton mfl. 2018).');
    if (refKg < kg) why.push('Proteinet er regnet ut fra ' + fmtN(refKg, 0) + ' kg (vekten ved BMI 25 for din høyde), fordi behovet følger muskelmassen og ikke den totale vekten.');
    var fat = round5(Math.min(kcal * 0.35 / 9, Math.max(0.8 * kg, kcal * 0.25 / 9)));
    why.push('Fett ' + fat + ' g (ca. ' + Math.round(fat * 9 / kcal * 100) + ' % av energien). Nordiske næringsanbefalinger (NNR 2023) anbefaler 25–40 %, og for trening anbefales 20–35 % (Iraki mfl. 2019).');
    var carbs = round5((kcal - protein * 4 - fat * 9) / 4);
    if (carbs < 100) warnings.push('Lite karbohydrater igjen; det kan gå ut over treningsøktene.');
    why.push('Karbohydrater fyller resten av energien (' + carbs + ' g) og er viktigste drivstoff for trening.');
    var fiberMin = opts.sex === 'kvinne' ? 25 : 35;
    var fiber = Math.max(fiberMin, Math.round(kcal * 4.184 / 1000 * 3));
    why.push('Fiber minst ' + fiber + ' g: NNR 2023 anbefaler minst 3 g per MJ, det vil si minst ' + fiberMin + ' g per dag for ' + (opts.sex === 'kvinne' ? 'kvinner' : 'menn') + '.');
    var water = Math.round((35 * kg + (opts.trainingDaysPerWeek ? opts.trainingDaysPerWeek / 7 * 500 : 0)) / 100) * 100;
    return { kcal: kcal, protein: protein, fat: fat, carbs: carbs, fiber: fiber, waterMl: water, tdee: tdee, adjust: round(adjust), kgPerWeek: kgPerWeek, goal: goal, pace: pace, why: why, warnings: warnings };
  }

  /* Forslag til justering etter flere uker med data. Endrer aldri noe selv. */
  function recommendAdjustment(o) {
    var reasons = [];
    if (!o || !o.adaptive) return { action: 'vent', deltaKcal: 0, reasons: ['For lite data ennå. Trenger minst to uker med fullstendig matlogg og jevnlige veiinger.'] };
    var weeks = (o.adaptive.days || 0) / 7;
    var obs = o.adaptive.kgPerWeek, target = o.targetKgPerWeek, kcal = o.targetKcal;
    var checkin = o.checkin || {};
    reasons.push('Observert vektendring ' + fmtN(obs, 2) + ' kg/uke over ' + fmtN(weeks, 1) + ' uker; målet er ' + fmtN(target, 2) + ' kg/uke.');
    reasons.push('Beregnet faktisk forbruk fra dine data: ca. ' + Math.round(o.adaptive.tdee / 10) * 10 + ' kcal/dag.');
    if (weeks < 3) return { action: 'behold', deltaKcal: 0, reasons: reasons.concat(['Under tre uker med data: vekten svinger for mye til å konkludere. Behold målet.']) };
    var lowEnergy = isNum(checkin.energy) && checkin.energy <= 2 || isNum(checkin.performance) && checkin.performance <= 2;
    if (target < 0) {
      if (obs < target * 1.5) return { action: 'øk', deltaKcal: 150, newKcal: kcal + 150, reasons: reasons.concat(['Du går ned raskere enn planlagt, noe som øker risikoen for å miste muskelmasse. Foreslår +150 kcal.']) };
      if (obs > target * 0.5) {
        if (lowEnergy) return { action: 'behold', deltaKcal: 0, reasons: reasons.concat(['Vekten går saktere ned enn planlagt, men energi eller treningsform er lav. Se på søvn, aktivitet og loggføring før kaloriene kuttes.']) };
        return { action: 'reduser', deltaKcal: -100, newKcal: kcal - 100, reasons: reasons.concat(['Vekttapet er under halvparten av planlagt tempo over tid. Foreslår −100 kcal, eller flere skritt.']) };
      }
    } else if (target > 0) {
      if (obs < target * 0.5) return { action: 'øk', deltaKcal: 100, newKcal: kcal + 100, reasons: reasons.concat(['Vekten øker saktere enn planlagt. Foreslår +100 kcal.']) };
      if (obs > target * 2) return { action: 'reduser', deltaKcal: -100, newKcal: kcal - 100, reasons: reasons.concat(['Vekten øker raskere enn planlagt. Foreslår −100 kcal.']) };
    } else if (Math.abs(obs) > 0.2) {
      var d = obs > 0 ? -100 : 100;
      return { action: d > 0 ? 'øk' : 'reduser', deltaKcal: d, newKcal: kcal + d, reasons: reasons.concat(['Vekten endrer seg mer enn ventet ved vedlikehold.']) };
    }
    return { action: 'behold', deltaKcal: 0, reasons: reasons.concat(['Utviklingen er innenfor planen. Behold målet.']) };
  }

  /* ---------- Styrke ---------- */
  function e1rm(weightKg, reps) {
    var w = num(weightKg), r = num(reps);
    if (!w || !r || r < 1) return null;
    if (r === 1) return w;
    return w * (1 + Math.min(r, 12) / 30); // Epley, upålitelig over ~12 reps
  }
  function parseRepRange(s) {
    var m = /(\d+)\s*[-–]\s*(\d+)/.exec(String(s || ''));
    if (m) return [+m[1], +m[2]];
    var n = parseInt(s, 10);
    return isFinite(n) ? [n, n] : null;
  }
  /* Dobbel progresjon: fyll øvre rep-grense i alle arbeidssett med minst 1 RIR, så øk belastning. */
  function progressionSuggestion(lastSets, repRange, opts) {
    opts = opts || {};
    var sets = (lastSets || []).filter(function (s) { return isNum(s.reps) && isNum(s.weightKg); });
    var range = Array.isArray(repRange) ? repRange : parseRepRange(repRange);
    if (!sets.length) return { action: 'ingen data', text: 'Ingen registrerte sett med vekt og repetisjoner.' };
    if (!range) return { action: 'ukjent mål', text: 'Mangler rep-område i programmet.' };
    var w = Math.max.apply(null, sets.map(function (s) { return s.weightKg; }));
    var top = sets.filter(function (s) { return s.weightKg === w; });
    var allTop = top.every(function (s) { return s.reps >= range[1]; });
    var lowRir = top.some(function (s) { return isNum(s.rir) && s.rir < 1; });
    var anyBelow = top.some(function (s) { return s.reps < range[0]; });
    var step = w >= 100 ? 5 : opts.small ? 1 : 2.5;
    if (allTop && !lowRir) return { action: 'øk vekt', weightKg: w + step, text: 'Alle sett nådde ' + range[1] + ' reps. Neste økt: ' + fmtN(w + step, 1) + ' kg og sikt mot ' + range[0] + '+ reps.' };
    if (anyBelow) return { action: 'behold', weightKg: w, text: 'Noen sett var under ' + range[0] + ' reps. Behold ' + fmtN(w, 1) + ' kg til alle sett er innenfor området.' };
    return { action: 'flere reps', weightKg: w, text: 'Behold ' + fmtN(w, 1) + ' kg og prøv å legge til 1 rep per sett.' };
  }

  /* ---------- Duplikatsjekk ---------- */
  function mealSignature(meal) {
    var items = (meal.items || []).map(function (i) { return (i.productId || i.name) + ':' + round(i.qty, 1); }).sort();
    return (meal.type || '') + '|' + (meal.recipeRef ? meal.recipeRef.id : '') + '|' + items.join(',');
  }
  function findDuplicate(existingMeals, meal, windowMs, now) {
    var sig = mealSignature(meal);
    now = now || Date.now();
    windowMs = windowMs || 20 * 60 * 1000;
    return (existingMeals || []).find(function (m) {
      return mealSignature(m) === sig && Math.abs(now - Date.parse(m.createdAt || 0)) < windowMs;
    }) || null;
  }

  /* ---------- Dagssum ---------- */
  function dayTotals(day) {
    var vals = [], estimated = 0, items = 0;
    ((day && day.meals) || []).forEach(function (m) {
      (m.items || []).forEach(function (i) {
        vals.push(i.values); items++;
        if (i.estimated) estimated++;
      });
    });
    var s = sum(vals);
    return { values: s.values, missing: s.missing, items: items, estimated: estimated };
  }

  /* Kaloriforbruk for kondisjonsøkter (grovt estimat, brutto kcal inkl. hvile). I prioritert rekkefølge:
   * 1) Snittpuls + alder + kjønn + vekt: Keytel mfl. 2005 (J Sports Sci 23:289), gyldig ved jevn innsats (puls ≥ 90).
   * 2) Fart kjent for gange/løping: ACSM-likningene for oksygenopptak (gange 0,1·v + 1,8·v·stigning + 3,5; løping 0,2·v + 0,9·v·stigning + 3,5
   *    ml/kg/min, v i m/min), 5 kcal per liter O2.
   * 3) Ellers MET-verdier fra Compendium of Physical Activities (2024) etter aktivitet og hvor hardt: kcal = MET × kg × timer. */
  var ACT_MET = {
    'løping': [8.0, 9.8, 11.8], 'gåtur': [3.0, 3.8, 5.0], 'tredemølle': [3.5, 5.0, 8.0], 'sykkel': [5.8, 7.5, 10.0], 'spinning': [6.8, 8.5, 10.5],
    'roing': [4.8, 7.0, 8.5], 'ellipse': [4.0, 5.0, 6.8], 'svømming': [5.8, 7.0, 9.8], 'annet': [4.0, 6.0, 8.0]
  };
  function cardioKcal(o) {
    o = o || {};
    var min = num(o.min), kg = num(o.kg) || 75, km = num(o.km), hr = num(o.hr), age = num(o.age), grade = (num(o.inclinePct) || 0) / 100;
    if (!min || min <= 0) return null;
    var mod = String(o.mod || 'annet').toLowerCase(), lvl = { lett: 0, moderat: 1, hard: 2 }[o.intensity] !== undefined ? { lett: 0, moderat: 1, hard: 2 }[o.intensity] : 1;
    if (hr && hr >= 90 && age && (o.sex === 'mann' || o.sex === 'kvinne') && num(o.kg)) {
      var perMin = o.sex === 'kvinne' ? (-20.4022 + 0.4472 * hr - 0.1263 * kg + 0.074 * age) / 4.184 : (-55.0969 + 0.6309 * hr + 0.1988 * kg + 0.2017 * age) / 4.184;
      if (perMin > 2) return { kcal: Math.round(perMin * min), method: 'puls' };
    }
    if (km && (mod === 'løping' || mod === 'gåtur' || mod === 'tredemølle')) {
      var v = km * 1000 / min, run = mod === 'løping' || (mod === 'tredemølle' && v > 134), vo2 = run ? 0.2 * v + 0.9 * v * grade + 3.5 : 0.1 * v + 1.8 * v * grade + 3.5;
      return { kcal: Math.round(vo2 * kg / 1000 * 5 * min), method: 'fart' };
    }
    var met = (ACT_MET[mod] || ACT_MET.annet)[lvl];
    return { kcal: Math.round(met * kg * min / 60), method: 'met' };
  }

  var api = {
    NUTRIENTS: NUTRIENTS, CORE: CORE, LABELS: LABELS,
    num: num, normUnit: normUnit, portionOf: portionOf, mealRole: mealRole, suggestMeal: suggestMeal, rateDay: rateDay, rateSession: rateSession, recommendSets: recommendSets, muscleLevels: muscleLevels, stdKeyFor: stdKeyFor, LEVEL_NAMES: LEVEL_NAMES, LEVEL_GROUPS: LEVEL_GROUPS, LEVEL_MAX: LEVEL_MAX, stkWeight: stkWeight, sizeUnit: sizeUnit, toBasis: toBasis, scale: scale, calcItem: calcItem, sum: sum, divide: divide,
    round: round, display: display, applyMods: applyMods, calcRecipe: calcRecipe, recipeFraction: recipeFraction,
    validateProduct: validateProduct, energyFromMacros: energyFromMacros, perServingTo100: perServingTo100,
    mifflin: mifflin, weightTrend: weightTrend, adaptiveTdee: adaptiveTdee, rollingAvg: rollingAvg,
    mealSignature: mealSignature, findDuplicate: findDuplicate, dayTotals: dayTotals,
    estimateEnergy: estimateEnergy, computeTargets: computeTargets, recommendAdjustment: recommendAdjustment,
    e1rm: e1rm, parseRepRange: parseRepRange, progressionSuggestion: progressionSuggestion, cardioKcal: cardioKcal
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.Engine = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
