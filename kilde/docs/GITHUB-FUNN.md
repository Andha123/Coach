# Funn på GitHub som hjelper Coach (23. desember 2026)

Sortert etter verdi for innsatsen. «Aktiv» er siste commit, lest med `git clone` 23. desember 2026. Stjerner er lest fra GitHub-sidene, men noen av kopiene er eldre (dato i parentes). «–» = ikke slått opp. AGPL- og GPL-kode er bare lest for ideer; ingenting er kopiert.

## Bygget inn nå
**Import fra Strong og Hevy** (`src/import-csv.js`, Innstillinger → Data). Egen kode, laget etter disse filene:

| Repo | Stjerner | Aktiv | Lisens | Hva vi brukte det til |
|---|---|---|---|---|
| AlexandrosKyriakakis/StrongAppAnalytics `1e1e371` | – | 2023-01-28 | MIT | Ekte Strong-eksport med komma (1903 rader): varighet «2h 38m», ingen enhet på vekten, 0 for kroppsvekt |
| aimarchirico/gymruntohevy `3c6ec9e` | – | 2025-06-07 | ingen | Strong-fil med semikolon: «Weight (kg)», «Duration (sec)», «Distance (meters)» |
| matanabudy/workout-data-sync `cddbf12` | – | 2026-12-16 | MIT | Hevy-eksport i kg |
| Fitersed/LiftShift `d0fa572` | – | 2026-02-09 | AGPL-3.0 | Hevy-eksport med 843 oppvarmingssett (bare fila lest) |
| astashov/liftosaur `dc22be3` | 784 (24.11.) | 2026-12-22 | AGPL-3.0 | Testene viser `weight_lbs` og «Oct 7, 2026, 8:30 AM» (bare formatet) |

De fire eksempelfilene leses uten at noen rad faller ut. Ikke funnet: et ekte eksempel på bokstavkoder i «Set Order» hos Strong (oppvarming, drop-sett). Slike sett tas med som vanlige sett.

## Neste, etter verdi
| # | Funn | Kilde | Verdi / innsats | I vår kode |
|---|---|---|---|---|
| 1 | **«Eksporter alt» virker trolig ikke i iOS-appen.** Nedlasting av `blob:` gjør ingenting i Capacitor på iOS. Saken er fortsatt åpen. | ionic-team/capacitor, sak 5478 | Høy / lav | `downloads.save` i `standalone.js` bruker `a.download`. I `isNativeApp()`: `navigator.share` med fil, eller Filesystem + Share. Må prøves på iPhone. «Slett konto» ber folk eksportere først |
| 2 | Brukere sletter økter ved et uhell og vil ha dem tilbake | liftosaur, sak 322 | Høy / lav | `wo_dely` i `openWorkout` sier «kan ikke angres». `toast(…, 'Angre', …)` med `repo.set` av kopien holder |
| 3 | Dele-knapp skal åpne iPhone-delingen | liftosaur, sak 231 | Middels / lav | «Del økta» gjør det alt; samme vei kan brukes til punkt 1 |
| 4 | Notat per sett eller øvelse | wger, sak 2437 | Middels / middels | `logStrength` lagrer `notes` per øvelse, men loggen har ikke felt, og «Endre» mister dem |
| 5 | Import fra FitNotes og StrongLifts. LiftLog har testfiler for begge | LiamMorrow/LiftLog `2689afe`, 594 (20.10.), aktiv 2026-12-01, AGPL-3.0 | Middels / lav | Nye kolonnenavn i `tolk()`. Lag egne testfiler |
| 6 | Kondisjon med egne felt og bedre støtte | wger `d4ce46b`, 7,0k (6.10.), aktiv 2026-12-22, AGPL-3.0, sak 2510 og 2563 | Lav / middels | Coach har tid, distanse, puls og stigning. Trengs ikke før lansering |
| 7 | Varsel om glemt økt | liftosaur, sak 113 | Har vi | Nettvarsel etter 35 min. I App Store-appen trengs APNs |

## Feil andre har hatt, sjekket mot Coach
- **Desimalkomma** (wger, sak 2505): Coach tåler komma, også i importen.
- **Dato i feil format** (wger, sak 2536): Coach viser norske datoer. Importen avviser 03/04/2026 i stedet for å gjette.
- **Appen kastes ut av minnet midt i økta** (Liftosaurs blogg om PWA på iOS): Coach lagrer utkastet hele tiden.
- **Eldre historikk ble borte:** vår egen feil, funnet under importtesten. Appen leste bare de 300 nyeste øktene. Rettet i `app.js`.

## Mat
| Kilde | Stjerner | Lisens | Vurdering |
|---|---|---|---|
| Matvaretabellen (Mattilsynet) | | NLOD 2.0 ifølge data.norge.no | I bruk. Siden om opphavsrett hos Mattilsynet lot seg ikke lese, så ordlyden i krediteringen må sjekkes før innsending |
| simonoppowa/OpenNutriTracker | 3,1k (3.12.) | GPL-3.0 | Bare ideer |
| davidhealey/waistline | 763 (6.12.) | GPL-3.0 | Bare ideer |

## Ikke dekket
- FitoTrack, import fra MyFitnessPal, 1RM-formler, testverktøy og nye App Store-sjekklister er ikke undersøkt. Coach har alt Epley-formelen, Playwright-tester og en egen App Store-revisjon.
- Saker sortert etter stemmer kunne ikke hentes (GitHub sperrer den siden for roboter). Listen bygger på første side av åpne saker hos wger og et utvalg hos liftosaur, og sier ikke hva flest ber om.
