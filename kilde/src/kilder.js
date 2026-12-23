  /* ---------- Kildene bak mål og beregninger (Innstillinger → Slik regner Coach) ----------
   * Settes inn i app.js sammen med nytt.js. Endres en formel i engine.js, endres teksten her også. */
  var HELSE = 'Coach gir generelle råd og erstatter ikke lege eller ernæringsfysiolog.';
  /* Garmin hentes med eierens egen Mac. Andre har ingen måte å koble til på, så da vises det ikke. */
  function hasGarmin() { return !isNativeApp() && (!window.COACH_STANDALONE || S.garminAvail || !!(S.garminMeta && S.garminMeta.lastSync) || !!(S.garmin && S.garmin.size)); }
  function ogListe(a) { return a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' og ' + a[a.length - 1]; }
  function shortDateY(ds) { return shortDate(ds) + (ds.slice(0, 4) !== today().slice(0, 4) && ds < C.addDays(today(), -300) ? ' ' + ds.slice(0, 4) : ''); }
  /* Kildene bak tallene (App Store 1.4.1). Alle er slått opp desember 2026. */
  var KILDER = [
    ['Kalorier', 'Hvileforbrenningen regnes ut med Mifflin-St Jeor. Aktivitet legges til med MET-verdier (hvor mye energi en aktivitet bruker). Har du pulsklokke, brukes snittpulsen for kondisjon.', [
      ['Mifflin mfl. 1990: formelen for hvileforbrenning', 'https://pubmed.ncbi.nlm.nih.gov/2305711/'],
      ['Frankenfield mfl. 2005: sammenligning av formlene', 'https://pubmed.ncbi.nlm.nih.gov/15883556/'],
      ['Compendium of Physical Activities 2024: MET-verdier', 'https://pubmed.ncbi.nlm.nih.gov/38242596/'],
      ['Keytel mfl. 2005: kalorier ut fra puls', 'https://pubmed.ncbi.nlm.nih.gov/15966347/']]],
    ['Tempo, protein, fett og fiber', 'Forslagene følger anbefalt tempo for vektendring og proteinmengde for folk som trener. Fett og fiber følger de nordiske anbefalingene. Vann er en tommelfingerregel: 35 ml per kilo kroppsvekt.', [
      ['Helms mfl. 2014: gå ned i vekt og beholde muskler', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC4033492'],
      ['Iraki mfl. 2019: gå opp i vekt', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6680710'],
      ['Morton mfl. 2018: protein og styrketrening', 'https://pubmed.ncbi.nlm.nih.gov/28698222/'],
      ['PROT-AGE 2013: protein for deg over 65', 'https://pubmed.ncbi.nlm.nih.gov/23867520/'],
      ['Nordiske næringsanbefalinger 2023', 'https://pub.norden.org/nord2023-003/']]],
    ['Trening', 'Antall sett per uke, økning i vekt og estimert 1RM (det tyngste du trolig klarer én gang) bygger på forskning på styrketrening. Muskelnivåene sammenligner løftene dine med tall fra andre som løfter. De sier ikke noe om helsen din.', [
      ['Schoenfeld mfl. 2017: hvor mange sett per uke', 'https://pubmed.ncbi.nlm.nih.gov/27433992/'],
      ['ACSM 2009: hvordan øke vekten', 'https://pubmed.ncbi.nlm.nih.gov/19204579/'],
      ['Helsedirektoratet: råd om fysisk aktivitet for voksne', 'https://www.helsedirektoratet.no/faglige-rad/fysisk-aktivitet-i-forebygging-og-behandling/voksne-og-eldre/voksne-rad-anbefaling-fysisk-aktivitet-150-300-minutter-per-uke'],
      ['Strength Level: styrkenormer', 'https://strengthlevel.com/strength-standards/male/kg']]]
  ];
  function openSourcesPage() {
    openPage('Slik regner Coach', function (body) {
      body.innerHTML = '<div class="gcard pgcard stack"><p style="margin:0"><b>' + HELSE + '</b></p>' +
        '<p class="small muted" style="margin:0">Snakk med lege før du endrer kosthold eller trening hvis du er gravid eller ammer, er under 18 år, har en sykdom, bruker faste medisiner eller har eller har hatt en spiseforstyrrelse. Stopp og kontakt lege ved smerter i brystet, svimmelhet eller uvanlig tung pust.</p>' +
        '<p class="small muted" style="margin:0">Alle tall om kalorier og forbrenning er anslag.</p></div>' +
        KILDER.map(function (k) {
          return '<div class="pggt">' + esc(k[0]) + '</div><div class="gcard pgcard stack kilder"><p class="small" style="margin:0">' + esc(k[1]) + '</p><ul>' + k[2].map(function (l) { return '<li><a href="' + l[1] + '" target="_blank" rel="noopener">' + esc(l[0]) + '</a></li>'; }).join('') + '</ul></div>';
        }).join('');
    });
  }
