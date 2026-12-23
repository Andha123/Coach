# Coach i App Store: plan og status

Coach er i dag en nettapp (PWA) som kan legges på Hjem-skjermen. Her står det som må til for å få den inn i App Store.

Full revisjon med alvorsnivåer, hvor i koden og kilder: `APP_STORE_APPROVAL.md` (21. desember 2026).

> **23. desember 2026:** iPhone-appen har nå lokale varsler, Apple Helse, hurtigvalg, delingsark, Safari-visning og innlogging fra e-post. Biblioteker og fonter ligger inne i appen. Koden er ikke kompilert på Mac ennå. Oppskrift og liste over hva som skal prøves: `ios-app/README.md`. Der teksten under sier noe annet om varsler (APNs), Helse, ikon eller innpakning, gjelder dette.

## Krav fra Apple, og status

| Krav | Hva Apple sier | Status i Coach |
|---|---|---|
| Byggverktøy (ITMS-90725) | Fra 28. april 2026 må appen bygges med Xcode 26 og iOS 26 SDK, og den må støtte iOS 13 eller nyere. | Mangler. Krever Mac eller skybygger med Xcode 26. |
| Mer enn en nettside (4.2) | Apper som bare pakker inn en nettside, avvises. Appen må ha funksjoner, innhold og et grensesnitt som gjør den til mer enn en ompakket nettside. | Delvis. Coach har mye funksjonalitet og et eget grensesnitt. Innpakningen bør likevel bruke ekte iPhone-funksjoner: varsler via Apple (APNs), haptikk, kamera til strekkoder, og gjerne Apple Helse. |
| Kode inne i appen (2.5.2) | Appen skal ikke laste ned kode som endrer hvordan den virker. | Må fikses i innpakningen. Supabase, ZXing, Tesseract og språkdata kommer i dag fra jsDelivr, og fonter fra Google. Alt dette må ligge inne i appen (`webDir`, ikke `server.url`). Oppdateringssjekken mot `version.json` slås av i appen. |
| Sletting av konto i appen (5.1.1(v)) | Apper der man lager konto, må la brukeren starte sletting av kontoen i appen, uten e-post eller telefon. | I drift. Innstillinger → Slett data → «Hele kontoen min». Funksjonen `delete_my_account` er lagt inn i databasen. |
| Personvernerklæring (5.1.1(i)) | Lenke i App Store Connect og i appen. Erklæringen skal nevne alle mottakere og si hvor lenge data lagres. | Nesten. Den finnes i Innstillinger → Personvernerklæring og i `personvern.html`. Kontaktadressen er fortsatt plassholderen «e-post kommer snart». Kassalapp og hvor lenge data lagres, må legges til. |
| Personvernetiketter (App Privacy) og PrivacyInfo.xcprivacy | Fylles ut i App Store Connect og må stemme med appen. | Svar: e-post og navn (konto og profil), helse og trening (vekt, økter, mat) og bruker-ID. Alt er koblet til brukeren, uten sporing og uten reklame. Det samme legges i `PrivacyInfo.xcprivacy`. |
| Tredjeparts-AI (5.1.2(i)) | Deling med AI-tjenester krever tydelig informasjon og samtykke. | I orden. Appen sender ingen data til AI. Chatten bruker en lokal tolker. |
| Bruksformål for kamera | `NSCameraUsageDescription` må stå i Info.plist. | Legges inn i innpakningen: «Coach bruker kameraet til å skanne strekkoder og lese næringsdeklarasjoner. Bildene blir på telefonen.» |
| Helseråd (1.4.1) | Apper med helseråd bør minne brukeren på å snakke med lege. | Mangler én linje: «Coach gir generelle råd og erstatter ikke lege eller ernæringsfysiolog.» |
| Støtteside (1.5) | Adresse med kontaktmåte. | Mangler. Kan være en enkel `support.html` på samme nettsted. |
| Ikoner og skjermbilder | Ikon på 1024×1024 uten gjennomsiktighet, og skjermbilder for 6,9" iPhone. | Ikonet finnes bare i 512 px og må lages i 1024 px. Skjermbilder lages fra appen med demokontoen. |
| Testkonto til Apple (2.1) | Apple må kunne logge inn. | Mangler. Lag en fast demokonto med eksempeldata, uten ekte brukerdata og uten bekreftelse på e-post. |
| Aldersgrense | Nytt spørreskjema med fem trinn fra 31. januar 2026. | Besvares i App Store Connect. Sannsynligvis 4+, siden appen ikke har sosial strøm eller innhold fra andre brukere. |
| Eksportsamsvar | Spørsmålet om kryptering må besvares. | `ITSAppUsesNonExemptEncryption = false` i Info.plist, fordi appen bare bruker HTTPS. |
| Innlogging med Apple (4.8) | Kreves bare ved Google- eller Facebook-innlogging. | Trengs ikke. Appen har bare egen e-post og passord. |

## Det som krever eieren

1. **Apple Developer Program** (99 USD per år) med Apple-ID-en din.
2. **En Mac med Xcode 26** for å bygge og laste opp, eller en skybygger med Xcode 26 som Codemagic eller Ionic Appflow. Skybyggeren krever også Apple-kontoen.
3. **Kontaktadresse** til personvernerklæringen og støttesiden.
4. **Demokonto** til Apple, med eksempeldata.
5. **DSA-status**, hvis appen skal ligge i EU-butikkene: næringsdrivende eller privatperson.
6. **Navn i App Store.** «Coach» kan være tatt, og da trengs for eksempel «Coach – mat og trening».

## Innpakning (Capacitor)

Capacitor legger nettappen i en ekte iOS-app og gir tilgang til iPhone-funksjoner. Oppsettet kjøres på Mac-en:

```
npm i @capacitor/core @capacitor/ios @capacitor/push-notifications @capacitor/haptics
npx cap init Coach no.andha.coach --web-dir dist/web
npx cap add ios
npx cap sync ios && npx cap open ios
```

Når iOS-prosjektet finnes, kjør skanningen fra skillen «app-store-approval» på det. Den sjekker blant annet Info.plist, PrivacyInfo.xcprivacy og SDK-er.

Forslag til første versjon i App Store:
- Varsler via Apple (APNs) i stedet for nettvarsler, med de samme påminnelsene som nå.
- Haptikk ved lagrede sett og nye rekorder.
- Apple Helse, hvis det kommer med: lese kroppsvekt og skrive styrkeøkter. Det krever rettighet, to bruksformål og at funksjonen synes i appen og i beskrivelsen.
- Alle biblioteker, språkdata og fonter inne i appen, så den virker uten nett og ikke laster kode fra nettet.
- TestFlight først, så noen få testere kan prøve appen før innsending.

## Nettvarsler nå (uten App Store)

Nettvarsler fungerer fra iOS 16.4 når Coach ligger på Hjem-skjermen: Innstillinger → Varsler → «Slå på varsler».

Påminnelser:
- ulagret økt etter 35 min
- mat ikke logget innen valgt klokkeslett
- ukesoppsummering søndag kveld

Påminnelsene sendes av funksjonen `push` i Supabase. Tidsplanen kjører hvert kvarter og er i drift. Tokenet ligger i Supabase Vault.
