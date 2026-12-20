# Coach – designsystem

Dette dokumentet beskriver designsystemet slik det faktisk er bygget i koden. Det inneholder ingen brukerdata.

- **Kilde:** `src/styles.css`, med `src/polish-*.css`, `src/emil-*.css` og `src/ecc-*.css` lagt oppå i den rekkefølgen.
- **Revisjon:** ECC design-system (visuell revisjon og sjekk for AI-mønstre), 20. desember 2026.

## Prinsipper

1. **Én kolonne, mobil først.** Appen er bygget for iPhone i portrett, 320–430 px bred. Grensesnittet følger Apples formspråk:
   - systemfont
   - grupperte kort
   - fanelinje nederst
   - ark som glir opp nedenfra
2. **Fargene skal bety noe.** Hvert næringsstoff har sin faste farge, se tabellen under. Aksentfargen brukes bare til handlinger og det som er valgt.
3. **Ord sammen med farge.** «over mål», «≈ anslag» og «ingen» står alltid som tekst, ikke bare som farge.
4. **Én hovedknapp om gangen.** Hvert område har høyst én fylt aksentknapp. Andre handlinger er sekundære: flate eller «ghost»-knapper.
5. **Alle tokener i alle temaer.** Komponentene bruker bare variablene. Et tema overstyrer variablene, ikke komponentene, med unntak for dagbok, se under.

## Tokener (`:root`)

**Flater:**
- `--bg`: sidebakgrunn.
- `--surface`: gradientkort.
- `--surface-flat`, `--surface-2`, `--surface-3`: tonede flater i stigende styrke.
- `--surface-solid`: tett kortflate.
- `--glass` og `--glass-edge`: glassflate og glasskant.
- `--rule` og `--track`: skillelinjer og spor.
- Flatene blandes med `color-mix` av `--tint`. Da får alle gråtoner samme fargetone som temaet.

**Tekst:**
- `--ink` er hovedtekst.
- `--ink-2` er sekundærtekst, 66 % av `--ink`.
- `--ink-3` er svak tekst, 42 % av `--ink`.

**Handling:**
- `--accent`, `--accent-2` og `--accent-3` er grunnfarge, lysere og mørkere variant.
- `--accent-ink` er tekst på aksentfarge.
- `--accent-soft` er bakgrunn for valgt tilstand.

**Næringsstoffer:**

| Token | Brukes til | Standard |
|---|---|---|
| `--energy` | kalorier | = `--accent` |
| `--protein` | protein | `#7cc4ff` |
| `--carbs` | karbo | `#f5d36b` |
| `--fat` | fett | `#ff8a70` |
| `--fiber` | fiber | `#6fdc9a` |

**Status:** `--ok`, `--warn` og `--bad`, hver med en `-soft`-variant som bakgrunn.

**Form og dybde:**
- `--r` er 24 px og brukes på store kort.
- `--r-sm` er 14 px og brukes på små flater.
- `--shadow` er kortskygge. `--line`, `--line-strong` og `--shadow-c` er tonet etter temaet (fra polish-color).
- `--scrim` er bakteppet bak ark.
- Formvalget `html[data-shape]` (`sharp` eller `round`) skalerer radiene for hele appen.

**Typografi:**
- `--f-display` er for titler og tall.
- `--f-body` er for brødtekst.
- `--f-title` er for merkevaren.
- Dagbok bruker Caveat og Patrick Hand.

**Bevegelse** (fra emil-motion):
- `--e-out`: ease-out, til det meste.
- `--e-drawer`: `cubic-bezier(.32,.72,0,1)`, til ark og sider.
- Varighetene er 120–450 ms.
- Alt har en variant for `prefers-reduced-motion`.

## Temaer

Det er 14 temaer:
- standard (varm mørk)
- `light`
- `marble`
- `paper` («Dagbok»)
- `mono`
- `neon`
- `arctic`
- `ocean`
- `steel`
- `armor`
- `army`
- `forest`
- `gym`
- `lava`
- `retro`

`data-light` angir lyse temaer. Juledekoren (`data-x*`) ligger utenpå alle temaer.

Dagbok er det eneste temaet med egne komponentregler:
- håndskriftoverskrifter med gul overstreking
- harde «papirskygger» (`2px 3px 0`)
- ark med skrå medaljer

Alle kortflater i dagbok skal være `--surface-solid` (papirhvit) med samme kant og skygge.

## Regler for komponenter

- **Avstand:** innhold står på tre faste venstrekanter: 16, 28 og 32 px. Kort og rader har 15 px innvendig luft, og fliser har 11 px (fra polish-detail).
- **Tekst:** minst 12 px. Tekst på 12–13 px har vekt 500 eller mer, og tette søyleetiketter har 11,5 px i vekt 600.
- **Knapper:** står på én linje (`nowrap` med ellipse). Trykkflater er minst 44 px der det er mulig og aldri under 24 px.
- **Valgt tilstand:** aksentfyll eller ring, tonet skygge og fet tekst. Det som er tomt eller ikke valgt, dempes med farge, ikke med gjennomsiktighet.
- **Grafer:** ukedager skrives «Man, Tir …» og måneder «Jan, Feb …» i alle grafer. Datokalenderen bruker «ma ti on …».
- **Datointervall:** skrives «7–13 des» i samme måned og «30 nov–6 des» over månedsskiftet.
- **Lasting og tomme lister:** plassholdere har samme høyde som innholdet de erstatter (fra emil-shift). Tomme lister forklarer hva du kan gjøre, for eksempel «Legg til frokost» eller «Registrer vekt noen dager …».

## Revisjon (0–10)

Revisjonen er gjort i standard- og dagbok-temaet på 393 px.

| # | Dimensjon | Før | Etter | Begrunnelse |
|---|---|---|---|---|
| 1 | Fargekonsistens | 7 | 7,5 | Tokenene og fargetonen holder. Utenfor tokenene står det 216 hex-verdier (124 ulike) i `styles.css`, mest i temaspesifikke regler og juledekor, men også enkelte komponenter har hardkodede farger, f.eks. `.authlogo` (styles.css:676, hex) og `.bwhint` (styles.css:1541, rgba). |
| 2 | Typografisk hierarki | 7 | 7 | Hierarkiet er tydelig (tittel, h2, h3, brødtekst, hjelpetekst), men det finnes over 30 ulike skriftstørrelser, blant annet 12,5, 13,5 og 14,5 px. |
| 3 | Avstandsrytme | 6 | 6 | Avstandene er 2, 3, 4, 6, 8, 10, 12 og 14 px, og innvendig luft er 7–16 px uten fast skala. Tre faste venstrekanter redder helheten. |
| 4 | Komponentkonsistens | 7 | 8 | I dagbok var ukekort og nivåfliser grå mens resten var papirhvite. Volumgrafen skrev ukedagene annerledes enn kaloriuka. «Start økt» og «Lagre økt» var begge hovedknapper. Alt dette er rettet. |
| 5 | Responsivitet | 8 | 8 | Revisjonen fant ingen sidelengs rulling, ingen knapper som brytes og ingen tekst under 12 px på 375 og 393 px. 320 px er dekket av break-ui. |
| 6 | Mørk modus | 9 | 9 | Alle 14 temaene er komplette, med `theme-color` per tema. |
| 7 | Animasjon | 8 | 8 | Etter Emil-revisjonen bruker bevegelsen ease-out og bare `transform` og `opacity`, og den kan avbrytes. Juledekoren går i løkke, men er bare pynt i desember. |
| 8 | Tilgjengelighet | 7 | 7 | Fokusring, minst 12 px tekst og `reduced-motion` er på plass. Svak tekst (`--ink-3` på `--bg`) gir omtrent 4,0:1, som er under 4,5:1 for liten tekst. `user-scalable=no` stopper zoom. |
| 9 | Informasjonstetthet | 7 | 7 | I dag er tett, men ryddig. Fremgang er lang (muskler, medaljer, vekt, uke, øvelser, rekorder og ukehistorikk) uten snarveier. |
| 10 | Finpuss | 8 | 8,5 | Lastetilstander, tomme lister, trykkrespons og tydelige valg er på plass. Datointervallene er strammet inn. |

Snittet er 7,4 før og 7,6 etter.

## Sjekk for AI-mønstre

Det er lite generisk AI-design. Det finnes ingen lilla-til-blå standardgradient, ingen sentrert hero på gradient og ingen scrollanimasjoner. Fargene og tallene har en funksjon, og dagbok-temaet har en tydelig egen personlighet.

Tre ting ligger i grenseland:
- **Gradient og glød på hovedknappene** (`.btn.primary`) og på «Coach»-tittelen. De er bevisste i varmt mørkt tema, men bør ikke spre seg til flere elementer.
- **Glassmorfisme på kortene** i standardtemaet. Den gir dybde over den varme bakgrunnen, men utdyper ikke innholdet. Ikke legg til mer glass.
- **Systemfont uten egenart** i standardtemaet. Det er greit, siden tallene og fargene bærer identiteten.

## Rettet i denne runden (`src/ecc-design.css` og `src/app.js`)

1. **Grafetiketter.** Volumgrafen i Fremgang brukte «ma ti on», mens kaloriuka i I dag brukte «Man Tir Ons». Begge bruker nå samme format, og månedene skrives med stor forbokstav.
2. **Datointervall.** «7 des–13 des» er nå «7–13 des». Endringen gjelder ukehistorikken og overskriften i Trening-statistikken (`rangeTxt()`).
3. **Overstreking i dagbok.** Overstrekingen strakte seg over hele raden når overskriften sto i en rad med knapp (Vekt, Måltider, Dine mål). Nå følger den teksten.
4. **Kortflater i dagbok.** Ukekort (`.pgwk`) og nivåfliser (`.lvtile`) var tonet med blekk og så grå ut. De har nå samme papirflate, kant og skygge som de andre kortene. Valgt flis beholder gløden.
5. **Én hovedknapp i loggeren.** «Lagre økt» er sekundær til økta er startet eller har innhold. Da er «Start økt» den eneste hovedknappen før start.

## Anbefalt videre

- **Fast avstandsskala:** 4, 8, 12, 16, 24 og 32 px. Gjør om `gap`- og `padding`-verdiene utenfor skalaen gradvis.
- **Radier som tokener:** `--r-lg` 24, `--r-md` 18, `--r-sm` 14, `--r-xs` 10, og bytt ut faste px-verdier gradvis. Formvalget (`data-shape`) kan da overstyre tokenene i stedet for over 20 enkeltregler med `!important`.
- **Skriftskala:** 11,5, 12, 13, 14, 15, 17, 20, 24 og 32 px. Fjern mellomverdiene (12,5, 13,5 og 14,5 px).
- **Kontrast for svak tekst:** løft `--ink-3` til omtrent 50 % i mørke temaer, så liten tekst kommer over 4,5:1. Dette dekkes av tilgjengelighetsgjennomgangen.
- **Snarveier i Fremgang:** vurder å fordele innholdet i faner eller sammenleggbare seksjoner, så siden blir kortere.
