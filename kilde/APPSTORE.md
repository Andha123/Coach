# Coach i App Store: krav, status og hva som gjenstår

Kontrollert mot Apples egne sider 23. desember 2026. App Review Guidelines er sist endret 16. oktober 2026.
Vurderingen av hver risiko står i `docs/APP_STORE_APPROVAL.md`. Alt som skal limes inn i App Store Connect, ligger i `appstore/`.

## Dette må eieren gjøre
1. **Kontaktadresse og navn på ansvarlig.** Fyll inn `kontaktEpost` og `ansvarlig` i `web.config.json`. Bygget setter dem inn i personvernerklæringen, på støttesiden og i appen. `node appstore/sjekk.js --innsending` feiler til det er gjort.
2. **Apple Developer Program**, og en appoppføring i App Store Connect. Det er bare der du får vite om navnet er ledig.
3. **DSA-status**: næringsdrivende eller ikke. Kreves av alle, også utenfor EU.
4. **Erklæring om medisinsk utstyr**: svar «No».
5. **Demokonto** til Apple. Følg `appstore/DEMOKONTO.md`.
6. **Databehandleravtale (DPA) med Supabase**, fordi appen lagrer helseopplysninger om andre enn deg.
7. **Bestem hva som skjer med dem som alt bruker Coach.** De har ikke gitt samtykket nye brukere nå gir.

> **23. desember 2026:** iPhone-appen har nå lokale varsler, Apple Helse, hurtigvalg, delingsark, Safari-visning og innlogging fra e-post. Biblioteker og fonter ligger inne i appen. Koden er ikke kompilert på Mac ennå. Oppskrift og liste over hva som skal prøves: `ios-app/README.md`.

## Krav og status

| Krav | Hva det går ut på | Status | Kilde |
|---|---|---|---|
| Byggverktøy | Xcode 26 og iOS 26 SDK eller nyere siden 28. april 2026. Laveste iOS-versjon må være minst 13 (siden 9. september 2026). | Klart. Xcode 27.3, iOS 16+. | [1] |
| Mer enn en nettside (4.2) | En innpakket nettside godtas ikke. | Største risiko. Filene ligger i appen. Lokale varsler, Apple Helse, hurtigvalg, delingsark og haptikk er bygget inn, men ikke prøvd på telefon. | [2] |
| Kode i appen (2.5.2) | Appen kan ikke hente kode som endrer den. | Klart. Biblioteker, skrifttyper og 3D-filer ligger i appen. | [2] |
| Skjulte funksjoner (2.5.19, ny i oktober 2026) | Alt appen kan, skal være synlig og beskrevet. | Se på: AI-verktøy og Garmin-oppsett for Claude-utgaven ligger fortsatt i koden, og Garmin-siden vises i Innstillinger. | [2][3] |
| Personvernerklæring (5.1.1) | Hva, hvorfor, hvem, hvor lenge, og hvordan man sletter. | Teksten er klar. Adresse og navn mangler. | [2] |
| Samtykke (5.1.1, GDPR art. 9) | Brukeren må godta at data samles inn. | Klart for nye brukere. | [2] |
| Sletting av konto (5.1.1(v)) | Skal kunne gjøres i appen. | Klart: Innstillinger → Slett konto. | [2] |
| App Privacy | Skjemaet må stemme med koden. | Svarene står i `appstore/SKJEMAER.md`. `PrivacyInfo.xcprivacy` må få de samme typene. | [4] |
| Støtteside (1.5) | Enkel måte å nå deg på, både på nettsiden og i appen. | Siden er laget. Adresse mangler. | [2] |
| Aldersgrense | Nye spørsmål siden 31. januar 2026. Råd om kosthold og trening gir **9+**. | Svarene er klare. (Før sto det 4+. Det var feil.) | [1][5] |
| Medisinsk utstyr | Nye apper i Health & Fitness må oppgi status for EØS, Storbritannia og USA siden 26. mars 2026. | Svar «No». | [6][7] |
| DSA | Alle må oppgi status. Næringsdrivende får adresse, telefon og e-post vist i butikken. | Eieren. | [8] |
| Tilgjengelighet | Merkene er frivillige nå. Apple sier de blir påkrevd, uten dato. | Ikke meld inn noe før det er testet. | [9] |
| Skjermbilder | 1–10 per størrelse, uten gjennomsiktighet. 6,9": 1320 × 2868. | Klart: `python3 appstore/skjermbilder.py`. | [10] |
| Skjermbilder for iPhone Duo | Påkrevd fra april 2027 for apper bygget med iOS 27.1 SDK eller nyere: 1398 × 2034 og 2007 × 2853. | Gjelder oss, siden Xcode er 27.3. Send inn før april, eller lag dem da. | [10] |
| Navn og tekster | Navn 2–30 tegn, undertittel 30, reklametekst 170, beskrivelse 4000, stikkord 100 **byte** (æ, ø og å teller to). | Klart. | [11][12] |
| Demokonto (2.1(a)) | Apple må kunne logge inn, og ingenting kan være uferdig. | Data og fremgangsmåte er klare. Eieren lager kontoen. | [2] |
| Helse (1.4.1) | Minn om lege. | Klart: nederst i Innstillinger, på støttesiden og i beskrivelsen. | [2] |
| Innlogging med Apple (4.8) | Bare ved innlogging via andre, for eksempel Google. | Trengs ikke. | [2] |
| Rettigheter (5.2) | Du må ha lov til å bruke innholdet. | Se `appstore/RETTIGHETER.md`. | [2] |
| Kryptering | Spørsmål ved opplasting. | Klart: bare HTTPS, satt i Info.plist. | – |

Skjermbildesiden er ikke helt klar på om mellomstørrelsen (1206 × 2622) også må lastes opp. Den sier både at én slik kreves, og at det holder med den største når appen ser lik ut. Last opp 6,9" først og se om App Store Connect ber om mer.

## Innsending, i rekkefølge
1. `node build.js && node --test tests/test.js`, så `python3 appstore/skjermbilder.py` og `--sprak en`.
2. `node appstore/sjekk.js --innsending`
3. Publiser nettsiden, så disse adressene virker:
   - Personvern: https://andha123.github.io/Coach/personvern.html
   - Støtte: https://andha123.github.io/Coach/support.html
   - Lisenser: https://andha123.github.io/Coach/lisenser.html
4. Bygg og last opp fra Xcode (`ios-app/README.md`). Prøv i TestFlight først.
5. Lim inn tekstene fra `appstore/metadata/` (mappene passer også til fastlane). «Hva er nytt» brukes først fra versjon to.
6. Svar på skjemaene etter `appstore/SKJEMAER.md`.
7. Kategori: Health & Fitness, med Food & Drink som nummer to. Pris: gratis.

## Kilder (Apple, hentet 23. desember 2026)
1. https://developer.apple.com/news/upcoming-requirements/
2. https://developer.apple.com/app-store/review/guidelines/
3. https://developer.apple.com/news/?id=92th7e5i
4. https://developer.apple.com/app-store/app-privacy-details/
5. https://developer.apple.com/help/app-store-connect/reference/app-information/age-ratings-values-and-definitions/
6. https://developer.apple.com/news/?id=nyqbfz1y
7. https://developer.apple.com/help/app-store-connect/manage-app-information/declare-regulated-medical-device-status
8. https://developer.apple.com/help/app-store-connect/manage-compliance-information/manage-european-union-digital-services-act-trader-requirements/
9. https://developer.apple.com/help/app-store-connect/manage-app-accessibility/overview-of-accessibility-nutrition-labels
10. https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/
11. https://developer.apple.com/help/app-store-connect/reference/app-information/app-information/
12. https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information/

## Nettvarsler nå (uten App Store)
Virker fra iOS 16.4 når Coach ligger på Hjem-skjermen: Innstillinger → Varsler. Funksjonen `push` i Supabase sender dem hvert kvarter: ulagret økt etter 35 minutter, mat som ikke er logget innen valgt klokkeslett, og ukesoppsummering søndag kveld. Inne i iOS-appen virker de ikke. Der brukes lokale varsler i stedet (`src/ios.js`).
