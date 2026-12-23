# Coach: risiko for avvisning i App Store

**Kontrollert:** 23. desember 2026, mot App Review Guidelines (sist endret 16. oktober 2026) og koden i `kilde/`.
**Kilde der ikke annet står:** https://developer.apple.com/app-store/review/guidelines/
Erstatter revisjonen fra 21. desember. Kravtabell og resten av kildene: `../APPSTORE.md`. Dette er ikke juridisk rådgivning.

## Stopper innsendingen
| Funn | Hvor | Hva som må til |
|---|---|---|
| Kontaktadresse og navn på ansvarlig mangler (1.5, 2.1(a), 5.1.1(i)) | `web.config.json` | Eieren fyller inn to felt |
| Demokonto mangler (2.1(a)) | – | `appstore/DEMOKONTO.md` |
| Status for medisinsk utstyr og DSA | App Store Connect | `appstore/SKJEMAER.md` |

## Kan gi avvisning
1. **Innpakket nettside (4.2).** Coach er én WKWebView. Det som taler for oss, er at alt ligger i appen, at den har 3D-motor, skanner og haptikk, og at den tåler å miste nettet. Varsler via APNs bør med i første versjon. Apple Helse styrker saken, men er ikke et krav.
2. **Skjulte funksjoner (2.5.19, ny).** `app.js` inneholder AI-chat, nettsøk og Garmin-verktøy som bare virker i Claude-utgaven. De kan ikke nås i App Store-appen, men de ligger der. Innstillinger → Garmin viser i tillegg en oppskrift for Claude på Mac eller PC, som ikke hjelper en App Store-bruker. Anbefalt: skjul Garmin-raden når `isNativeApp()`, og ta den andre koden ut av nettbygget når det passer.
3. **Personvernskjemaet stemmer ikke med `PrivacyInfo.xcprivacy` (5.1.2).** Filen mangler navn, produktbruk og diagnostikk. Se `appstore/SKJEMAER.md`.
4. **Navnet.** «Coach» alene er et vanlig ord, og flere apper bruker det. Se `appstore/RETTIGHETER.md`.

## Bør vurderes
- **Krav om konto (5.1.1(v)).** Appen kan ikke brukes uten innlogging. Begrunnelsen er synk og sikkerhetskopi, og den står i merknadene til Apple. Avvises den, er løsningen en lokal modus uten konto.
- **Privatperson og sensitive data (5.1.1(ix)).** Apple vil at apper som krever sensitive opplysninger, sendes inn av et firma. Punktet gjelder tungt regulerte tjenester som helsevesen. En matlogg er neppe det, men vær klar for spørsmålet.
- **Feilsøkingen (`meta/diag`).** Trykk i øktloggen og feilmeldinger lagres på kontoen. Det er nå oppgitt i erklæringen og skjemaet. Trengs ikke trykkene lenger, er det enklest å slutte å lagre dem.
- **Juledekor.** Styres av dato, kan slås av, og er nevnt i merknadene.
- **iPhone Duo.** Skjermbilder kreves fra april 2027 når appen er bygget med iOS 27.1 SDK eller nyere. Appen bør prøves på begge skjermene.

## Rettet 23. desember 2026
| Feil | Årsak | Rettet i |
|---|---|---|
| Erklæringen sa at bruksstatistikk ikke samles inn | `meta/diag` lagrer trykk, feil og nettlesertype | `src/policy.js` |
| Kassalapp, GitHub, Apple, bilder fra andre nettsteder, lagringstid, grunnlag og klagerett manglet | Teksten var ikke oppdatert | `src/policy.js` |
| «Bare du kan lese dataene dine» | Den som driver databasen, har også tilgang | `src/policy.js`, `src/app.js` |
| Ingen samtykke til helseopplysninger | Skjemaet for ny bruker spurte ikke | `src/standalone.js` |
| «Eksporter alt» manglet utkast og feilsøking | Samlingen `meta` var ikke med | `src/app.js` |
| Krediteringen manglet lisenslenke, hva som er endret, og share-alike | Sto bare som en linje nederst i øvelsesvelgeren | `lisenser.html`, Innstillinger → Kilder og lisenser |
| Lisenstekstene til skrifttyper og biblioteker fulgte ikke med | Bare filene ble kopiert | `assets/tredjepart.txt` |

## I orden
Kontosletting i appen, ingen tredjeparts-AI (5.1.2(i)), bare egen innlogging (4.8), ingen kjøp (3.1), formålstekster for kamera og bilder, ikon i 1024 px, ingen kode fra nettet (2.5.2), påminnelse om lege (1.4.1).
