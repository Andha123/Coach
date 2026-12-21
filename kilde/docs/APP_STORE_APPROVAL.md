# Coach: revisjon for App Store-godkjenning

**Dato:** 21. desember 2026
**Grunnlag:** skillen «app-store-approval» (MIT, artbyjazi), Apples *App Review Guidelines* og *Upcoming Requirements*, hentet 20.–21. desember 2026.
**Hva er revidert:** kildekoden til Coach (`kilde/`), det vil si nettappen slik den skal pakkes med Capacitor (se APPSTORE.md).

Det finnes ennå ikke noe Xcode-prosjekt. Skillens skanneskript (Info.plist, PrivacyInfo.xcprivacy, SDK-er) kan derfor ikke kjøres før `npx cap add ios` er gjort på Mac. Funnene nedenfor er satt ut fra koden, planen og retningslinjene.

Alvorsnivåer:
- **HARD BLOCK:** opplastingen eller gjennomgangen feiler, uten tvil.
- **LIKELY REJECTION:** dette er en kjent avvisningsgrunn.
- **RISK FLAG:** krever skjønn hos den som vurderer.

> Datoene i skillen er fra august 2026. På Apples side for kommende krav står det fortsatt at appene må bygges med Xcode 26 og iOS 26 SDK (fra 28. april 2026), at de må støtte iOS 13 eller nyere (fra 9. september 2026), og at de nye spørsmålene om aldersgrense gjelder (fra 31. januar 2026). Siden har ingen nye krav for 2027 og ingen egne krav om AI. Dette er ikke juridisk rådgivning, og de som vurderer appene, gjør det ikke alltid likt.

---

## Sammendrag

| Nivå | Antall | Kort |
|---|---|---|
| HARD BLOCK | 4 | Ikon i 1024 px, Xcode 26/iOS 26 SDK, bruksformål for kamera, demokonto |
| LIKELY REJECTION | 4 | Nettside-innpakning (4.2), plassholderen «e-post kommer snart», støtteside, kode lastet fra nettet |
| RISK FLAG | 8 | Personvernerklæring, tvungen innlogging, helse-ansvarsfraskrivelse, Apple Helse, juledekor som styres av dato, personvernetiketter, aldersgrense, DSA |
| I orden | 6 | Kontosletting, ingen tredjeparts-AI, innlogging uten Apple-krav (4.8), ingen kjøp (3.1), ingen Android-referanser, eksportsamsvar er enkelt |

---

## HARD BLOCK

### 1. App-ikon i 1024×1024 mangler (ITMS-90022/90023)
- **Hvorfor:** Opplastingen avvises hvis appen ikke har et markedsføringsikon på 1024 px uten gjennomsiktighet.
- **Bevis:** `build.js:183-186` (største ikon er `icon-512.png`).
- **Fiks:** Lag et ikon på 1024×1024 px uten alfakanal, og legg det i `AppIcon.appiconset`. Capacitor har også en standard oppstartsskjerm. Den må beholdes.
- **Kilde:** https://developer.apple.com/design/human-interface-guidelines/app-icons

### 2. Byggverktøy: Xcode 26 og iOS 26 SDK (ITMS-90725)
- **Hvorfor:** Siden 28. april 2026 må alle opplastinger bygges med Xcode 26 eller nyere og iOS 26 SDK. Minste iOS-versjon appen kan kreve, er 13.
- **Bevis:** gjelder byggemaskinen, ikke koden. APPSTORE.md nevner Mac med Xcode eller Codemagic.
- **Fiks:** Bygg på en Mac med Xcode 26, eller bruk et byggebilde hos Codemagic eller Appflow med Xcode 26. Sjekk med `xcodebuild -version`.
- **Kilde:** https://developer.apple.com/news/upcoming-requirements/

### 3. Bruksformål for kamera mangler i Info.plist (ITMS-90683 / 5.1.1)
- **Hvorfor:** Strekkodeskanneren bruker kameraet. Uten `NSCameraUsageDescription` avvises opplastingen, eller appen krasjer når kameraet startes. En generisk tekst avvises ved gjennomgangen.
- **Bevis:**
  - `src/app.js:2368` (`getUserMedia` med bakkamera).
  - `src/app.js:315` (filvelger for bilder av næringsdeklarasjoner).
- **Fiks:** Legg inn en tekst som sier hva kameraet brukes til, for eksempel «Coach bruker kameraet til å skanne strekkoder og lese næringsdeklarasjoner. Bildene blir på telefonen.» Gjelder Apple Helse også, trengs `NSHealthShareUsageDescription` og `NSHealthUpdateUsageDescription` (se risiko 4).
- **Kilde:** https://developer.apple.com/documentation/bundleresources/information-property-list/nscamerausagedescription

### 4. Demokonto til Apple (2.1(a))
- **Hvorfor:** Alt i appen krever innlogging. Uten en fungerende demokonto i App Review Information blir appen avvist under 2.1. Dette er en av de vanligste avvisningene.
- **Bevis:** `src/standalone.js:147` (`signUp`) og `src/standalone.js:151` (`signInWithPassword`). Appen viser innlogging før noe annet.
- **Fiks:** Lag en fast demokonto med eksempeldata, ikke ekte brukerdata. Den skal ikke kreve bekreftelse på e-post, og den skal tåle at noen logger inn flere ganger. Brukernavn og passord legges inn under «Sign-in required».
- **Kilde:** https://developer.apple.com/app-store/review/guidelines/#app-completeness

---

## LIKELY REJECTION

### 5. Minimumsfunksjonalitet: «mer enn en ompakket nettside» (4.2)
- **Hvorfor:** Apper som i praksis er én WKWebView, blir avvist under 4.2. Dette er den vanligste grunnen til at innpakkede nettapper stoppes. Coach har mye funksjonalitet og et eget grensesnitt. Det som avgjør, er likevel om appen føles som en app.
- **Bevis:** APPSTORE.md, avsnittet «Innpakning (Capacitor)». Nettvarsler (`src/app.js:6197`) fungerer ikke inne i en innpakket app.
- **Fiks:** Ha med ekte iPhone-funksjoner i første versjon:
  - varsler via Apple (APNs) med `@capacitor/push-notifications`
  - haptikk
  - Apple Helse (vekt inn, økter ut)
  - at appen virker uten nett med filene inne i appen

  Beskriv disse i merknadene til gjennomgangen.
- **Kilde:** https://developer.apple.com/app-store/review/guidelines/#minimum-functionality

### 6. Plassholder i personvernerklæringen: «e-post kommer snart» (2.1 / 5.1.1(i))
- **Hvorfor:** Midlertidig innhold skal fjernes før innsending. Erklæringen må også ha en måte å kontakte deg på for innsyn og sletting.
- **Bevis:** `src/policy.js:18`. Teksten vises både i appen og i `personvern.html`.
- **Fiks:** Legg inn en ekte kontaktadresse. Det kan være en egen adresse for appen.
- **Kilde:** https://developer.apple.com/app-store/review/guidelines/#app-completeness

### 7. Støtteside med kontaktmåte mangler (1.5)
- **Hvorfor:** Støtte-URL er påkrevd. En side uten virkende kontaktmåte er en av de tre vanligste avvisningene.
- **Bevis:** Det finnes ingen støtteside i bygget (`build.js` lager bare `index.html` og `personvern.html`).
- **Fiks:** Lag en enkel `support.html` på samme nettsted. Den bør ha e-post, kort hjelp og lenke til personvernerklæringen.
- **Kilde:** https://developer.apple.com/app-store/review/guidelines/#developer-information

### 8. Kode lastes fra nettet når appen kjører (2.5.2 / 2.3.1)
- **Hvorfor:** Apper skal være selvstendige og ikke laste ned kode som legger til eller endrer funksjoner. Alt som styrer appen, bør derfor ligge inne i appen.
- **Bevis:**
  - Supabase-biblioteket hentes fra jsDelivr (`build.js`).
  - ZXing hentes fra jsDelivr (`src/app.js:2298`).
  - Tesseract og språkdata hentes fra jsDelivr (`src/app.js:3285`, `src/app.js:3331`).
  - Fonter til dagbok-temaet hentes fra Google (`src/app.js:5826`).
- **Fiks:**
  - Legg bibliotekene, språkdataene og fontene inne i appen, i `dist/web` som Capacitor pakker med.
  - Bruk `webDir` og ikke `server.url`, slik at appen ikke henter grensesnittet fra GitHub Pages.
  - Oppdateringssjekken mot `version.json` (`src/app.js:398`) bør slås av i den innpakkede appen.
- **Kilde:** https://developer.apple.com/app-store/review/guidelines/#software-requirements

---

## RISK FLAG

### 1. Personvernerklæringen er ikke helt fullstendig (5.1.1(i))
- **Det som mangler:**
  - Hvor lenge data lagres.
  - At tredjeparter gir like god beskyttelse.
  - Navn på alle mottakere.
- **Mottakere som ikke er nevnt:** Kassalapp får strekkoden gjennom funksjonen `food-lookup`. jsDelivr og Google Fonts ser IP-adressen så lenge filene hentes fra nett.
- **Bevis:** `src/policy.js:11-13`.
- **Fiks:** Legg til et avsnitt om hvor lenge data lagres («til du sletter kontoen»), og nevn Kassalapp. jsDelivr og Google Fonts faller bort når filene ligger inne i appen.
- **Kilde:** https://developer.apple.com/app-store/review/guidelines/#data-collection-and-storage

### 2. Tvungen innlogging (5.1.1(v), første ledd)
- **Hvorfor:** Apple krever at appen kan brukes uten innlogging når den ikke har vesentlige kontobaserte funksjoner. Coach synkroniserer mellom enheter, og det er et godt argument. En som vurderer appen kan likevel spørre om dette.
- **Fiks:** Forklar i merknadene at kontoen brukes til synkronisering og sikkerhetskopi. Alternativet er en lokal gjestemodus.

### 3. Helseråd uten påminnelse om lege (1.4.1)
- **Hvorfor:** Appen regner ut mål for kalorier og makronæringsstoffer. Apper med helseråd bør minne brukeren på å snakke med lege før medisinske beslutninger. I den frittstående appen finnes det ingen slik tekst. Linje 991 gjelder bare Claude-varianten.
- **Fiks:** Én linje under «Regn ut mine mål» og i personvernerklæringen eller om-siden: «Coach gir generelle råd og erstatter ikke lege eller ernæringsfysiolog.»

### 4. Apple Helse, hvis det kommer med (2.5.1 / 5.1.3)
- **Krav:**
  - HealthKit-funksjonen må synes i appen og i beskrivelsen.
  - Appen trenger rettigheten for HealthKit og begge bruksformålene.
  - Ingen helsedata kan brukes til markedsføring.
  - Ingen helsedata kan lagres i iCloud. Supabase er greit.
  - Det kan ikke skrives unøyaktige data til Apple Helse. Bare økter brukeren faktisk har lagret, skal skrives.
- **Fiks:** Legg dette inn bare hvis det kommer med i første versjon. Ellers skal rammeverket ikke lenkes inn.

### 5. Juledekor som slår seg på ut fra dato (2.3.1)
- **Hvorfor:** Funksjoner som styres av dato, kan oppfattes som skjulte. Dette er bare pynt, så risikoen er lav.
- **Bevis:** `src/app.js:6007` (`xmasSeason`).
- **Fiks:** Nevn det i én setning i merknadene: «Sesongpynt i desember, kan slås av.»

### 6. Personvernetiketter og PrivacyInfo.xcprivacy (5.1.2)
- **Etikettene må stemme med det appen gjør:**
  - Kontaktinfo: e-post og navn i profilen.
  - Helse og trening: vekt, økter og mat.
  - Bruker-ID.
  - Alt er koblet til brukeren, men brukes ikke til sporing.
- **Fiks:**
  - Legg en `PrivacyInfo.xcprivacy` i appen med de samme datatypene og `NSPrivacyTracking` satt til `false`.
  - Sjekk at Capacitor 6 eller nyere har med sine egne manifest.
  - Kjør skillens skanneskript på Xcode-prosjektet.

### 7. Aldersgrense (5-trinns system fra 31. januar 2026)
- **Hvorfor:** Appen kan ikke sendes inn før spørreskjemaet er besvart. Coach har ingen sosial strøm og ingen innhold fra andre brukere. Den lokale chatten er ikke AI. 4+ er derfor sannsynlig.
- **Fiks:** Svar på spørreskjemaet i App Store Connect.

### 8. DSA-status for EU
- **Hvorfor:** Skal appen ligge i EU-butikkene, må du oppgi om du er næringsdrivende eller privatperson.
- **Fiks:** Velg det som stemmer i App Store Connect. Alternativt kan du begrense distribusjonen til Norge.

---

## I orden

- **Kontosletting (5.1.1(v)):** Innstillinger → Slett data → «Hele kontoen min» kaller `delete_my_account` (`src/app.js:6252-6260`). Funksjonen sletter docs, push_subs og selve kontoen på serveren, og er i drift.
- **Ingen tredjeparts-AI (5.1.2(i)):** I den frittstående appen er `claude.use('sample')` alltid `null` (`src/standalone.js:249-255`). Chatten bruker den lokale tolkeren (`src/app.js:1094-1099`), og ingen data sendes til en AI-tjeneste. Kommer AI senere, må det inn et eget samtykke og en oppdatert erklæring.
- **Innlogging (4.8):** Bare egen e-post og passord, uten Google eller Facebook. Sign in with Apple trengs ikke.
- **Kjøp (3.1):** Ingen kjøp, abonnement eller betalingsmur.
- **Andre plattformer (2.3.10):** Ingen omtale av Android eller Google Play.
- **Eksportsamsvar:** Appen bruker bare HTTPS. Legg inn `ITSAppUsesNonExemptEncryption = false` i Info.plist, så står ikke TestFlight og venter på «Missing Compliance».

---

## Spørsmål bare eieren kan svare på

1. Har du Apple Developer Program og en Mac eller skybygger med Xcode 26?
2. Hvilken kontaktadresse skal stå i personvernerklæringen og på støttesiden?
3. Skal demokontoen lages nå? Den må ha eksempeldata og ingen ekte brukerdata.
4. Skal første versjon ha Apple Helse, eller bare varsler via Apple og haptikk?
5. Skal appen ligge i EU-butikkene, og er du i så fall næringsdrivende eller privatperson etter DSA?
6. Skal appen hete «Coach» i App Store? Navnet kan være tatt, og da trengs for eksempel «Coach – mat og trening».

---

## Forslag til merknader for gjennomgangen (App Review Notes)

> Coach er en matlogg og treningslogg. Logg inn med demokontoen nedenfor. Den har eksempeldata for to uker.
> Hovedfunksjoner:
> - I dag: logg mat med søk eller strekkodeskanning (kamera).
> - Trening: start og lagre styrkeøkter.
> - Fremgang: grafer og muskelkart.
> - Innstillinger: varsler, eksport og sletting av konto (Innstillinger → Slett data → «Hele kontoen min»).
>
> Kontoen brukes til å synkronisere og ta sikkerhetskopi av brukerens egne data. Ingen data sendes til AI-tjenester, reklame eller sporing.
> Matsøk sender bare søkeordet eller strekkoden til Matvaretabellen, Open Food Facts og Kassalapp.
> Juledekor vises i desember og kan slås av.
