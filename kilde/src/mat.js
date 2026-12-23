  /* ====================================================================
   * Hurtiglogging, kilder og feilmeldinger for matdelen.
   * Ligger i egen fil og settes inn i app.js av build.js etter nytt.js (samme lukking).
   * ==================================================================== */

  /* ---------- Ofte brukt og samme måltid som sist ----------
   * Ingenting logges av seg selv: brukeren trykker «+» på hver vare, og meldingen har «Angre». */
  var MALTID = { frokost: 'frokost', lunsj: 'lunsj', middag: 'middag', kvelds: 'kvelds', 'mellommåltid': 'mellommåltid', annet: 'annet' };
  /* Varene du oftest har til dette måltidet de siste 60 dagene (nylig teller mest), med mengden fra sist. */
  function ofteBrukt(type, dato, n, alle) {
    var fra = C.addDays(dato, -60), s = {}, sist = {};
    Array.from(S.days.keys()).sort().forEach(function (d) {
      if (d < fra || d > dato) return;
      ((S.days.get(d) || {}).meals || []).forEach(function (m) {
        if (m.recipeRef || m.status === 'foreslått') return;
        (m.items || []).forEach(function (i) {
          var p = i.productId && S.products.get(i.productId); if (!p || p.archived || !(i.amount > 0)) return;
          if (!alle && m.type !== type) return;
          s[p.id] = (s[p.id] || 0) + (d >= C.addDays(dato, -14) ? 2 : 1);
          sist[p.id] = { p: p, amount: i.amount, unit: i.unit || 'g' };
        });
      });
    });
    /* Lite historikk for dette måltidet: vis det du bruker mest ellers. */
    if (!alle && Object.keys(sist).length < 2) { var a = ofteBrukt(type, dato, n, true); a.alle = true; return a; }
    return Object.keys(sist).map(function (id) {
      var x = sist[id]; try { x.v = E.calcItem(x.p, x.amount, x.unit).values; } catch (e) { return null; }
      x.s = s[id]; return x;
    }).filter(Boolean).sort(function (a, b) { return b.s - a.s || a.p.name.localeCompare(b.p.name, 'nb'); }).slice(0, n || 5);
  }
  function mengdeTxt(x) { return (isCount(x.unit) ? halfTxt(x.amount) : fmt(x.amount, 1)) + ' ' + unitShort(x.unit, x.p); }
  function ofteHtml(liste, type) {
    if (!liste.length) return '';
    return '<div class="fhead"><span>' + (liste.alle ? 'Ofte brukt' : 'Ofte til ' + MALTID[type]) + '</span><em>+ logger ' + (liste.alle ? 'til ' + MALTID[type] : 'med en gang') + '</em></div><div class="list">' + liste.map(function (x) {
      var navn = foodParts(x.p)[0];
      return '<div class="li frow"><button type="button" class="frmain" data-pid="' + esc(x.p.id) + '">' + foodAv(x.p) + '<span class="grow"><span class="t1">' + esc(navn) + '</span><span class="t2">' + esc(mengdeTxt(x)) + ' · ' + fmt(x.v.kcal) + ' kcal</span></span></button>' +
        '<button type="button" class="frq" data-quick="' + esc(x.p.id) + '" aria-label="Loggfør ' + esc(mengdeTxt(x) + ' ' + navn) + ' til ' + MALTID[type] + '">' + NI.plus + '</button></div>';
    }).join('') + '</div>';
  }
  /* Siste dag (inntil to uker tilbake) med dette måltidet. Vises bare når måltidet er tomt den dagen du logger på. */
  function sisteMaltid(type, dato) {
    var alt = function (d) { return ((S.days.get(d) || {}).meals || []).filter(function (m) { return m.type === type && m.status !== 'foreslått' && (m.items || []).length; }); };
    if (alt(dato).length) return null;
    for (var i = 1; i <= 14; i++) {
      var d = C.addDays(dato, -i), ms = alt(d); if (!ms.length) continue;
      var it = [].concat.apply([], ms.map(function (m) { return m.items; }));
      return { dato: d, navn: it.map(function (x) { return x.name.split(',')[0]; }), kcal: E.sum(it.map(function (x) { return x.values || {}; })).values.kcal };
    }
    return null;
  }
  function sammeHtml(x, type, dato) {
    if (!x) return '';
    var naar = x.dato === C.addDays(dato, -1) ? (dato === today() ? 'i går' : 'dagen før') : dateTxt(x.dato, 'w', { weekday: 'long' }) + ' ' + shortDate(x.dato);
    return '<button type="button" class="ffbuild ffsame" id="ff_same"><span class="ffouti">' + NI.plus + '</span><span><b>Samme ' + MALTID[type] + ' som ' + esc(naar) + '</b><em>' + esc(x.navn.slice(0, 3).join(', ') + (x.navn.length > 3 ? ' og ' + (x.navn.length - 3) + ' til' : '')) + ' · ' + fmt(x.kcal) + ' kcal</em></span></button>';
  }
  function bindHurtig(res, dato, type, liste, igjen) {
    var opptatt = {};
    res.querySelectorAll('[data-quick]').forEach(function (b) { b.onclick = async function (e) {
      e.stopPropagation();
      var id = b.dataset.quick, x = liste.find(function (y) { return y.p.id === id; }); if (!x || opptatt[id]) return;
      opptatt[id] = 1; b.disabled = true;
      async function logg(tving) {
        var r = await C.logMeal(ctx, { date: dato, meal_type: type, items: [{ product_id: id, amount: x.amount, unit: x.unit }], force: tving });
        haptic('success'); b.classList.add('ok'); b.innerHTML = ICON.check;
        setTimeout(function () { if (b.isConnected) { b.classList.remove('ok'); b.innerHTML = NI.plus; } }, 1600);
        toast('Loggført ' + mengdeTxt(x) + ' ' + foodParts(x.p)[0] + ' til ' + MALTID[type], 'Angre', async function () { await C.deleteMeal(ctx, { date: dato, meal_id: r.meal.id }); b.classList.remove('ok'); if (b.isConnected) b.innerHTML = NI.plus; });
      }
      try { await logg(false); } catch (er) { if (er.duplicate) toast('Du logget akkurat det samme. En gang til?', 'Ja', function () { return logg(true); }); else toast(er.message); }
      /* Et dobbelttrykk skal ikke bli to. */
      setTimeout(function () { opptatt[id] = 0; b.disabled = false; }, 500);
    }; });
    var sb = $('#ff_same', res);
    if (sb) sb.onclick = async function (e) {
      e.stopPropagation(); if (sb.disabled) return; sb.disabled = true;
      var body = sb.closest('#sheetBody');
      try {
        var r = await C.copyMeals(ctx, { date: dato, from: igjen.dato, type: type });
        haptic('success'); if (body) closeOwn(body);
        toast('Loggført samme ' + MALTID[type] + ' · ' + fmt(r.kcal) + ' kcal', 'Angre', async function () { for (var i = 0; i < r.ids.length; i++) await C.deleteMeal(ctx, { date: dato, meal_id: r.ids[i] }); });
      } catch (er) { sb.disabled = false; toast(er.message); }
    };
  }

  /* Svært store tall i måltidslisten er nesten alltid en skrivefeil: si fra, og la brukeren angre. */
  function sjekkStorMengde(dato, mealId, itemId, gammel) {
    var m = ((S.days.get(dato) || {}).meals || []).find(function (x) { return x.id === mealId; }), i = m && m.items.find(function (x) { return x.id === itemId; }); if (!i) return;
    var q = isCount(i.unit) ? 0 : i.qty || 0, kc = i.values.kcal || 0; if (q <= 5000 && kc <= 5000) return;
    toast(foodParts(i)[0] + ' er nå ' + (q > 5000 ? fmt(q / 1000, 1) + (i.basis === 'ml' ? ' liter' : ' kg') + ' og ' : '') + fmt(kc) + ' kcal. Stemmer det?', 'Angre', function () { return C.updateMeal(ctx, { date: dato, meal_id: mealId, set_amounts: [{ item_id: itemId, amount: gammel }] }); });
  }

  /* ---------- Kamera nektet eller ikke funnet ---------- */
  function kameraStopp(feil, onCode, onPhoto) {
    var nei = feil && /NotAllowed|Security/.test(feil.name || '');
    /* Ligger det et ark åpent (f.eks. oppskriften du lager), skal det ikke byttes ut. */
    if (S.sheet) { toast(nei ? 'Coach får ikke bruke kameraet. Slå det på i Innstillinger.' : 'Fikk ikke startet kameraet.', 'Ta bilde', onPhoto); return; }
    openSheet(nei ? 'Coach får ikke bruke kameraet' : 'Fikk ikke startet kameraet', function (body) {
      body.innerHTML = '<div class="stack"><p class="small muted" style="margin:0">' + (nei ? 'Slå på kamera for Coach i Innstillinger på telefonen for å skanne. Du kan også skrive inn nummeret under strekkoden.' : 'Prøv igjen, eller skriv inn nummeret under strekkoden.') + '</p>' +
        '<div class="row"><input class="input grow" id="cam_code" inputmode="numeric" placeholder="Nummeret under strekkoden" aria-label="Nummeret under strekkoden"><button type="button" class="btn primary" id="cam_go">Finn</button></div>' +
        '<button type="button" class="btn" id="cam_photo">Ta bilde av strekkoden</button></div>';
      $('#cam_photo').onclick = function () { closeSheet(); onPhoto(); };
      $('#cam_go').onclick = function () { var c = $('#cam_code').value.replace(/\D/g, ''); if (c.length < 6) { toast('Skriv inn hele nummeret.'); return; } closeSheet(); setTimeout(function () { onCode(c); }, 230); };
    });
  }

  /* ---------- Kilder og lisenser ----------
   * Open Food Facts (ODbL) krever navn, lenke og lisens; Matvaretabellen (CC BY 4.0) krever navn og at endringer nevnes. */
  function openKilderPage() {
    openPage('Kilder og lisenser', function (body) {
      function a(u, t) { return '<a href="' + u + '" target="_blank" rel="noopener">' + t + '</a>'; }
      function kort(navn, tekst) { return '<div class="gcard pgcard"><p class="small" style="margin:0 0 4px"><b>' + navn + '</b></p><p class="small muted" style="margin:0">' + tekst + '</p></div>'; }
      body.innerHTML = '<div class="pggt">Mat</div>' +
        kort('Butikkvarer: Open Food Facts', 'Næringstall og strekkoder kommer fra ' + a('https://openfoodfacts.org', 'Open Food Facts') + ' og bidragsyterne der, under ' + a('https://opendatacommons.org/licenses/odbl/1-0/', 'Open Database License (ODbL)') + '. Bildene er under ' + a('https://creativecommons.org/licenses/by-sa/3.0/', 'CC BY-SA') + '. Coach har plukket ut varer på norsk og rettet noen kalorital som ikke stemte med protein, karbo og fett.') +
        kort('Råvarer: Matvaretabellen', a('https://www.matvaretabellen.no', 'Matvaretabellen') + ', Mattilsynet, under ' + a('https://creativecommons.org/licenses/by/4.0/deed.no', 'CC BY 4.0') + '. Coach viser et utvalg av tallene.') +
        kort('Strekkoder i norske butikker: Kassalapp', 'Noen varer slås opp hos ' + a('https://kassal.app', 'kassal.app') + '.') +
        kort('Restauranter', 'Tallene kommer fra kjedenes egne næringstabeller. Tall merket som anslag er regnet ut av Coach.') +
        '<div class="pggt">Trening</div>' +
        kort('Figur og muskler', 'Muskelkartet bygger på ' + a('https://github.com/Z-Anatomy', 'Z-Anatomy') + ' og BodyParts3D, under ' + a('https://creativecommons.org/licenses/by-sa/4.0/deed.no', 'CC BY-SA 4.0') + '. Figuren er laget med MakeHuman (CC0).') +
        '<p class="pgfoot center">Tallene kan ha feil. Stemmer de ikke med pakken, gjelder pakken.</p>';
    });
  }
