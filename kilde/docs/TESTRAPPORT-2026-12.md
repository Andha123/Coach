# Coach: samlet brukertest, 21. desember 2026

**Status:** Punkt 1–12 ble rettet og lagt ut 21. desember 2026. Det som gjenstår står nederst.

Testversjonen kjørte lokalt med eksempeldata og et uekte Supabase-oppsett. Matsøket og innloggingen var derfor ikke de ekte: Grandiosa, brød, gulost og melk manglet i testen, men Grandiosa finnes i den ekte databasen. Testdataene hadde 7 dager siden forrige økt, så snøfonna var stor.

Hvem testet:
- Fire blindtestere uten kjennskap til koden: Ingrid (34, ny, mat), Jonas (24, styrke), Bjørn (58, svakt syn) og Sara (28, utålmodig). Alle er oppdiktede personer.
- Lighthouse og axe.
- App Store-revisjon.

Karakterer: Jonas 6/10, Ingrid 5/10, Bjørn 5/10, Sara 4/10.

## Det som fungerer
- Talltastaturet med ↑/↓ og ±2,5.
- Angre når mat slettes, og mengden kan rettes rett i listen.
- Bruksmåte («Bare trening») er lett å finne.
- Juledekoren forklarer hvordan den slås av.
- «Lys dag» er lett å lese.
- Ingen doble oppføringer ved dobbelttrykk.
- Dataene overlever at appen lukkes.
- Personvernteksten er kort og klar.

## Funn og hva som ble gjort
1. **P1 Snøfonna dekket innhold.** *Rettet:* fonna er en lav kant over fanelinja (14–58 px) og er skjult mens en økt pågår og når et ark eller en side er åpen. Skiltet er lite og åpner Trening.
2. **P1 Vektfremgang vistes ikke.** *Rettet:* grafen vises alltid, også med én eller to veiinger. Kortet viser «Ned X kg siden …», og periodeknappene har tydelig valgt og avslått tilstand. Vektkortet ligger øverst på Fremgang, og vektarket foreslår siste veiing. Målene endres ikke automatisk; appen spør «Oppdater målene?».
3. **P1 «Per stk» på egen vare.** *Rettet:* virker uten vekt, og «Lagre og loggfør» logger 1 stk direkte.
4. **P2 Meldinger oppå hverandre.** *Rettet:* meldingene står i kø og vises bare når appen er i ro. Julearket stjeler ikke første trykk.
5. **P2 Søkearket endret høyde.** *Rettet:* fast høyde, søkefeltet får fokus, og arket lukkes ikke av et trykk på bakteppet like etter at det har endret høyde.
6. **P2 Oppstarten.** *Rettet:* tastaturet dekker ikke «Neste», «Neste» forklarer hvorfor den er låst, fremdriften lagres, og tilbake går ett steg. Plansiden er skrevet på vanlig norsk.
7. **P2 Loggføring av økt.** *Rettet:* «+ Sett» åpner reps, «Bruk» fyller ut vekt og reps, sletting kan angres. Det er hake per sett med hviletimer (90 s, ±15 s).
8. **P2 Fremgangsgrafene.** *Rettet:* verdier, akse og datoer. Store prosenter er byttet ut med tall, og medaljer og volum er forklart.
9. **P2 Sletting av konto.** *Rettet:* egen rad og egen side «Slett konto».
10. **P2 Urimelige mengder.** *Rettet:* over 5 kg, 5 liter eller 5000 kcal må bekreftes. Kvelds velges mellom kl. 00 og 04, og pålegg har vanlige porsjoner.
11. **P2 Fagord og engelsk.** *Rettet:* protein, karbo og fett skrives fullt ut, og det finnes et valg for tekststørrelse (Normal, Stor, Størst).
12. **P2 Ytelse.** *Rettet:* service workeren viser lagret kopi straks og oppdaterer i bakgrunnen. Snøen er billigere å tegne.
13. **P3 Tilgjengelighet.** *Delvis:* tilbakeknappen har riktig navn for skjermleser. Zoom er fortsatt sperret, og det er et bevisst valg.
14. **P3 Detaljer.** Det meste er rettet. Se «Gjenstår».

## Gjenstår
- Kontakt-e-post på personvernsiden og en støtteside (eieren må gi adresse).
- Sjekke ferdigmat (Grandiosa o.l.) i det ekte søket.
- Matvarer-listen viser «per 100 g» også for ml- og stk-varer.
- Ny blindtest etter rettingene.

## Senere samme dag: flyt og ytelse
- Snøen daler bare i toppfeltet; all julepynt stopper mens en side eller et ark er åpent.
- Glass (backdrop-filter) er fjernet på innholdskort, beholdt på fanelinja, tastaturet og toasts.
- Innstillinger oppdaterer brytere der de står i stedet for å tegne hele siden på nytt.
- Faner som er tegnet før, vises med en gang. Ark glir med Web Animations i stedet for JS-fjær ved knappetrykk.
- View Transitions er slått av ved fanebytte, fordi toppfeltet blinket i øyeblikksbildet på iPhone.
- Gjenstår: første bilde når Innstillinger åpnes er fortsatt litt tungt, og temabytte må tegne hele appen på nytt.
