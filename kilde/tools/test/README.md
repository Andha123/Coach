# Testoppsett for Coach

Kjører appen lokalt i en ekte nettleser med **syntetiske testdata** og en falsk Supabase (`stub.js`), så ingenting går mot ekte tjenester eller ekte brukerdata.

## Krav
- Node (for `build.js`) og Python 3
- `pip install playwright pillow` og `python3 -m playwright install chromium`
  (eller sett `CHROME_PATH` til en Chrome; `/usr/bin/google-chrome` brukes automatisk hvis den finnes)

## Slik gjør du
```bash
cd kilde
node build.js                          # bygger dist/web/index.html
python3 tools/test/mk.py               # testside med testbruker (siste økt for 7 dager siden → snøfonn)
python3 tools/test/mk.py --siste 0     # siste økt i dag
python3 tools/test/mk.py --ny          # helt ny bruker (oppstart)
cd tools/test && python3 -m http.server 8765 &
```
Eller alt på én gang (bygg, enhetstester, testserver, audit, overlap og e2e6): `bash tools/test/sjekk.sh`.
Skriptet bruker `$PYTHON`, ellers `~/.venvs/coach-test/bin/python` hvis den finnes, ellers `python3`.

Åpne http://localhost:8765/index.html, eller kjør skriptene (fra hvor som helst):

| Skript | Hva det gjør |
|---|---|
| `shots.py [navn]` | Skjermbilder av I dag, Matvarer, Trening, Fremgang og Innstillinger i standard og dagbok |
| `audit.py [navn]` | Sidebredde, rader som scroller sidelengs, knapper som brytes, for liten tekst (375 og 393 px) |
| `overlap.py ",paper,light"` | Tekst oppå tekst og julepynt oppå tekst, i valgte temaer (tom = standard). «+»-knappen i Matvarer er tilsiktet |
| `e2e6.py` | Julearket kommer først når appen er i ro, snøkanten ligger over fanelinja og er skjult under en økt |
| `butikk_e2e.py` | Samtykke ved ny bruker, hjelp, lisenser, eksport og de egne sidene (krever `mk.py --siste 0`) |
| `synk_e2e.py` | Tregt nett, sanntidsekko og nettbrudd: ingen tapte endringer, ingen unødige tegninger (krever `mk.py --siste 0`) |
| `uten_nett.py [test …]` | Ekte service worker og Supabase-bibliotek: oppstart uten nett, utløpt innlogging, avlogging, eksport, oppdatering med ett trykk (egen server på PORT + 50) |
| `mykt.py [gruppe …]` | Måler om overgangene er myke, bilde for bilde med styrt klokke: hopp, tomme bilder, blink, toppfelt/fanelinje, layout shift og lange oppgaver (4× tregere CPU). `--remser MAPPE` lagrer filmremser, `--bare NAVN` kjører noen få. Kode 1 ved feil (krever `mk.py --siste 0`, numpy) |
| `innhold_e2e.py [test …]` | Kroppskart, 3D-figur, øvelsesbilder, søketreff og skrift kommer inn uten blink (krever `mk.py --siste 0`) |
| `xss.py [maks]` | HTML i alle navn og søketreff; appen klikkes gjennom, og ingenting skal bli til elementer eller farlige lenker |
| `sider_e2e.py [test …]` | Fremgang, Innstillinger, oppstart, varsler og datovelger: dobbelttrykk, treg database, omlasting (krever `mk.py --siste 0`) |
| `fremgang_e2e.py [test …]` | Dagsskifte og årsskifte (julepynten ned), innlogging med norske feil, kilder, oppstart, kalender og velgere med skjermleser/tastatur, «reduser bevegelse» (krever `mk.py --siste 0`) |
| `tilgjengelig.py [temaer\|alle] [skjermer]` | axe-core (`AXE=/sti/axe.min.js`, ikke i repoet), kontrast målt i bildet, navn på knapper og trykkflater. Kjør med `alle` når farger er endret |
| `fuzz_logger.py` | Bruker øktloggeren tilfeldig (med seed) og sammenligner med en fasit etter hvert steg. Faste scenarioer + tilfeldige runder, treg database, sanntidsekko, annen enhet, lagring og autolagring. `mk.py --siste 0` først. Kode 1 ved feil |
| `mat_e2e.py [test …]` | Matloggen: enheter (ml, stk, porsjon), søk og skann uten nett, kamera nektet, Rediger, midnatt, hurtiglogging og urimelige mengder (krever `mk.py --siste 0`) |
| `okt_e2e.py [test …]` | Trening: 3D-figuren etter lukket ark og tapt grafikk, feltet synlig over tastaturet, «Endre» fra historikk, program uten vekter, planke i sekunder, smale skjermer og stor tekst (krever `mk.py --siste 0`) |
| `trykk.py [test …]` | 21 trykktester: doble, skjeve og raske trykk, filvelger, drag med to fingre, treg lagring (krever `mk.py --siste 0`) |
| `treff.py` | Hver synlig knapp på alle faner, sider og noen ark kan faktisk treffes (standard og dagbok), og ingen doble id-er |
| `import_e2e.py [tema]` | Import fra Strong og Hevy: feil fil, forhåndsvisning, pund, 700 økter, dubletter, omstart og angre (krever `mk.py --siste 0`) |
| `stress.py [runder] [frø]` | Raske, tilfeldige trykk; sjekker at ingen lag, klasser eller drag henger igjen |
| `ios_e2e.py [test …]` | iPhone-appen (`src/ios.js`) med en falsk `window.Capacitor`: varsler, hviletimer, Apple Helse, deling, lenker og innlogging fra e-post, og at nettutgaven ikke rører broen (krever `mk.py --siste 0`). Swift-koden testes ikke her |
| `start_mykt.py [test …]` | Myk start: intro, innlogging, bytte av skjema, «Oppdater», iPhone-skallet, nytt design og tregt nett filmes bilde for bilde (`film.py`, klokka på pause), og ingen nabobilder får være for ulike (krever `mk.py --siste 0`) |
| `mykt_ark.py [prøve …]` | Myke overganger målt bilde for bilde: ark som avløser ark, ark som skifter høyde, sider, tastatur, meldinger, kalender, «Tren nå», bytte av design og avbrudd midt i. `BILDER=/mappe` lagrer bildene (krever `mk.py --siste 0`) |
| `perfcmp.py` | Rammetider med 4× tregere CPU: «før» på `PORT_FOR` (standard PORT+1) mot «etter» på `PORT` |

Skjermbilder havner i `tools/test/ut/`. Port og adresse: `PORT=8790` eller `URL=...`.

## Testdata
`fixture.json` er laget av `lag_fixture.py` og er helt oppdiktet («Testbruker», test@example.com): ~6 uker med push/pull/bein, tre veiinger, 12 dager med mat og en egen vare. Lettmelk måles i ml og smoothien per stk, så listene viser flere enheter.

`mk.py` fjerner Supabase-skriptet fra jsDelivr i testsiden; ellers overskriver det `stub.js` når maskinen har nett.

`overlap.py` hopper over to falske treff: samme tekst forkortet med «…» (to bokser for samme tekst), og bokser som bare går noen px inn i linjen under fordi skriften har høye over-/underlengder (Patrick Hand i dagbok). Tekst teller som oppå annen tekst når den dekker minst en tredjedel av høyden.

Enhetstestene (`tests/test.js`) bruker egne syntetiske varer og oppskrifter i `tests/testdata.js`. `mk.py` flytter datoene så de alltid er ferske. **Legg aldri ekte brukerdata her** – repoet er offentlig.

`myk_faner.py [faner|rask|rulling|dag|mat|trening|okt|fremgang|hvile] [--tema paper] [--bilder mappe]` tar ett bilde per 1/60 s gjennom hvert bytte og feiler på hopp, tom side, toppfelt som rører seg og hviletimer som blinker (krever `numpy` og `pillow`).
