# Navn og opphavsrett

Undersøkt 23. desember 2026. Ikke juridisk rådgivning.

## Navnet i App Store
Et navn kan bare brukes av én app per språk, og om det er ledig, vises først når du oppretter appen i App Store Connect (https://developer.apple.com/help/app-store-connect/create-an-app-record/add-a-new-app). **Ingen av navnene under er derfor bekreftet ledige.** Søket hos iTunes var sperret her, så dette bygger på nettsøk i apps.apple.com.

- **«Coach» alene:** regn med at det er tatt. Nettsøk ga blant annet «The Coach», «The Coach: gym workout log», «Coach by app», «Coach Gyms» og «Coach Nation». COACH er også et registrert varemerke for motehuset.
- Under ikonet på telefonen kan det fortsatt stå «Coach».

| Forslag | Tegn | Treff på samme navn i søk |
|---|---|---|
| **Coach: mat og trening** (anbefalt, ligger i `metadata/`) | 21 | Ingen |
| Coach Matlogg og styrke | 23 | Ingen |
| Coach – kost og styrke | 22 | Ikke søkt særskilt |
| Formcoach: mat og styrke | 24 | Ingen på «Formcoach» |
| Matcoach og styrkelogg | 22 | Ingen på «Matcoach» |

Engelsk: «Coach: Food & Strength Log» (26). Prøv dem i denne rekkefølgen, og søk i Patentstyrets register før du bestemmer deg.

## 3D-figuren
- **Z-Anatomy:** CC BY-SA 4.0 (https://github.com/Z-Anatomy/Models-of-human-anatomy). **BodyParts3D:** Z-Anatomy oppgir CC BY-SA 2.1 Japan, mens databasen selv nå oppgir CC BY 4.0 (https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html). **MakeHuman:** CC0.
- **Kreditering** krever opphaver, lenke til lisensen og at endringer er nevnt. Det står nå i Innstillinger → Kilder og lisenser og på `lisenser.html`.
- **Share-alike** betyr at det vi har laget *av* modellen, må deles på samme vilkår: `ex/3d/figur.bin`, `ex/3d/kropp.bin` og bildene av figuren. Andre kan altså bruke figuren vår fritt, også i egne apper. Appens kode, navn, logo, tekster og treningsdata er egne verk og omfattes ikke etter vår vurdering.
- **App Store og DRM:** lisensen forbyr tekniske sperrer og ekstra vilkår som hindrer andre i å bruke materialet (https://creativecommons.org/licenses/by-sa/4.0/legalcode.en, 2(a)(5)). Apple legger kopisperre på apper. Derfor sier lisenssiden at App Store-vilkårene ikke begrenser rettighetene, og filene kan lastes ned fritt fra nettsiden. Dette demper risikoen, men lisensen sier ikke uttrykkelig at det er nok. Vil du ha det helt trygt, spør Z-Anatomy om skriftlig ja.
- Z-Anatomy inneholder også deler med forbud mot kommersiell bruk (det indre øret og en nyre). Coach bruker bare muskler. **Ta aldri inn de delene.**

## Mat
- **Matvaretabellen:** NLOD 2.0 (https://data.norge.no/en/datasets/9d082918-e3d4-4ae2-8efd-e7d025dfd52d/matvaretabellen). Kreditert.
- **Open Food Facts:** ODbL for databasen, CC BY-SA 3.0 for bildene (https://world.openfoodfacts.org/terms-of-use). Kreditert. `off_foods` er en endret kopi, så den må utleveres på samme vilkår til den som spør. Hold Kassalapp og Matvaretabellen i egne tabeller, slik det er nå.
- **Kassalapp:** gratis bare så lenge Coach ikke tjener penger, og høyst 10 000 oppslag i måneden for alle brukere til sammen. Med betaling eller reklame kreves bedriftsavtalen til 750 kr i måneden uten mva. (https://kassal.app/api).
- **Restauranter:** næringstall er fakta, men navnene er varemerker. Ikke bruk navn eller logoer i skjermbilder eller salgstekst.

## Resten
- **Øvelsesnavn** er vanlige faguttrykk. Øvelsesdata: free-exercise-db (Unlicense). Tegningene fra Everkinetic er ikke lenger i appen.
- **Skrifttyper:** tolv familier under SIL Open Font License 1.1. Lisensen skal følge med, og gjør det nå i `tredjepart.txt`.
- **Biblioteker:** Supabase og Capacitor (MIT), ZXing (Apache 2.0, selv om pakken også oppgir MIT) og Tesseract (Apache 2.0). Tekstene ligger i `assets/tredjepart.txt`. Oppdater den når et bibliotek byttes.

## Aldersgrense for samtykke
Dagens grense i personopplysningsloven § 5 er 13 år. Regjeringen har foreslått 15 (https://www.medietilsynet.no/globalassets/dokumenter/horinger/2025-horingssvar/medietilsynets-horingssvar--endringer-i-personopplysningsloven--aldersgrense-for-barns-samtykke-ved-bruk-av-informasjonssamfunnstjenester.pdf). Om forslaget er vedtatt, fant vi ikke ut. Coach bruker 14, som oppstarten alt gjorde. Blir grensen 15, endres den i `policy.js`, `standalone.js` og `app.js` (`st === 'age'`).
