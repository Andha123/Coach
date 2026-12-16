# Coach i App Store: plan og status

Coach er i dag en nettapp (PWA) som kan legges på Hjem-skjermen. Dette er det som må til for å få den inn i App Store.

## Krav fra Apple, og status

| Krav | Hva Apple sier | Status i Coach |
|---|---|---|
| Mer enn en nettside (retningslinje 4.2) | Apper som bare pakker inn en nettside avvises. Appen må ha funksjoner, innhold og et grensesnitt som gjør den til mer enn en ompakket nettside. | Delvis. Mye funksjon og eget grensesnitt, men for å være trygge bør innpakningen bruke ekte iPhone-funksjoner: varsler via Apple (APNs), Apple Helse (vekt, økter), haptikk og kamera til strekkoder. |
| Sletting av konto i appen (5.1.1(v)) | Apper der man lager konto, må la brukeren starte sletting av kontoen i appen, uten e-post eller telefon. | Bygget: Innstillinger → Slett data → «Hele kontoen min». Funksjonen `delete_my_account` i databasen må godkjennes og legges inn. |
| Personvernerklæring | Lenke i App Store Connect og i appen. | Bygget: Innstillinger → Personvernerklæring, og `personvern.html`. Kontakt-e-post mangler. |
| Personvernetiketter (App Privacy) | Fylles ut i App Store Connect. | Svar: e-post (konto), helse og trening (vekt, økter, mat), ikke koblet til sporing, ingen reklame. |
| Støtteside | Adresse med kontaktmåte. | Mangler. Kan være en enkel side på samme nettsted. |
| Ikoner og skjermbilder | 1024×1024-ikon uten gjennomsiktighet; skjermbilder for 6,9" iPhone. | Ikonet finnes i 512 px; må lages i 1024 px. Skjermbilder lages fra appen. |
| Testkonto til Apple | Apple må kunne logge inn. | Lag en egen demokonto med eksempeldata (ikke ekte brukerdata). |

## Det som krever eieren

1. **Apple Developer Program** (99 USD per år) med Apple-ID-en din.
2. **En Mac med Xcode** for å bygge og laste opp (eller en skybygger som Codemagic eller Ionic Appflow, som også krever Apple-kontoen).
3. **Godkjenne databasefunksjonen** for kontosletting og tidsplanen for påminnelser.
4. **Kontakt-e-post** til personvernerklæringen og støttesiden.

## Innpakning (Capacitor)

Capacitor legger nettappen i en ekte iOS-app og gir tilgang til iPhone-funksjoner. Oppsettet kjøres på Mac-en:

```
npm i @capacitor/core @capacitor/ios @capacitor/push-notifications @capacitor/haptics
npx cap init Coach no.andha.coach --web-dir dist/web
npx cap add ios
npx cap sync ios && npx cap open ios
```

Forslag til første versjon i App Store:
- Varsler via Apple (APNs) i stedet for nettvarsler, med samme påminnelser som nå.
- Apple Helse: lese kroppsvekt og skrive styrkeøkter.
- Haptikk ved lagrede sett og nye rekorder.
- TestFlight først, så noen få testere kan teste før innsending.

## Nettvarsler nå (uten App Store)

Fungerer fra iOS 16.4 når Coach ligger på Hjem-skjermen: Innstillinger → Varsler → «Slå på varsler». Påminnelser: ulagret økt etter 35 min, mat ikke logget innen valgt klokkeslett, ukesoppsummering søndag kveld. Sendes av funksjonen `push` i Supabase; tidsplanen (hvert kvarter) må slås på.
