# Svar på skjemaene i App Store Connect

Laget 23. desember 2026 ut fra `standalone.js`, `app.js`, `core.js` og `supabase/`. Endres det appen lagrer eller sender, må svarene endres.

## App Privacy
Kilde: https://developer.apple.com/app-store/app-privacy-details/

**Samler appen inn data?** Ja. **Brukes noe til sporing?** Nei. Alt under er **koblet til brukeren** og har formålet **App Functionality**.

| Type hos Apple | Ja/nei | Hva i Coach | Hvor i koden |
|---|---|---|---|
| Contact Info → Email Address | Ja | Innlogging | `standalone.js`, `signUp` |
| Contact Info → Name | Ja | Navn i profilen, valgfritt | `meta/profile` |
| Health & Fitness → Health | Ja | Vekt, kroppsmål, høyde, alder, kjønn og mat | `weights`, `measures`, `days`, `meta/profile` |
| Health & Fitness → Fitness | Ja | Økter, planer og utkast | `workouts`, `plans`, `meta/draft` |
| User Content → Other User Content | Ja | Egne matvarer, oppskrifter og notater | `products`, `recipes` |
| Identifiers → User ID | Ja | Konto-ID | `docs.user_id` |
| Identifiers → Device ID | **Ja, når varsler er med** | Varslingsadresse eller APNs-token per telefon | `push_subs` |
| Usage Data → Product Interaction | Ja | Trykk i øktloggen, siste 60 hendelser | `meta/diag` |
| Diagnostics → Other Diagnostic Data | Ja | Feilmeldinger og nettlesertype | `meta/diag` |
| User Content → Photos | Nei | Bilder leses på telefonen og sendes ikke | – |
| Search History | Nei | Søkeord sendes for å gi svar og lagres ikke av oss | `food-lookup` |
| Location, Contacts, Browsing History, Purchases, Financial Info, Sensitive Info | Nei | – | – |

**`PrivacyInfo.xcprivacy` må ha de samme typene.** Mangler nå: `NSPrivacyCollectedDataTypeName`, `NSPrivacyCollectedDataTypeProductInteraction`, `NSPrivacyCollectedDataTypeOtherDiagnosticData`, og `NSPrivacyCollectedDataTypeDeviceID` når varsler er med. Alle: Linked = true, Tracking = false, formål `NSPrivacyCollectedDataTypePurposeAppFunctionality`.

Slutter appen å lagre trykk, kan Product Interaction strykes.

## Aldersgrense: 9+
Kilde: https://developer.apple.com/help/app-store-connect/reference/app-information/age-ratings-values-and-definitions/

| Spørsmål | Svar | Hvorfor |
|---|---|---|
| Health or Wellness Topics | **Ja** | Apple nevner kaloritelling, kostråd og treningsråd som eksempler. Gir 9+. |
| Medical or Treatment Information | None | Ingen diagnose, behandling eller råd om medisiner. (Sjeldent gir 13+, ofte 16+.) |
| Parental Controls, Age Assurance | Nei | Avkryssingen for 14 år er ikke alderskontroll. |
| Unrestricted Web Access | Nei | Lenker åpnes i Safari. |
| User-Generated Content, Social Media, Messaging and Chat, Shared Location, Advertising | Nei | Brukere ser ikke hverandre. |
| Alle spørsmål om språk, skrekk, rusmidler, sex, vold, våpen, spill og konkurranser | None / Nei | Øl og vin kan finnes som matvarer med næringsinnhold. Det er ikke omtale av bruk. |

Coach har selv 14 år som grense (oppstarten godtar ikke lavere alder). Apple lar deg sette en høyere aldersgrense enn svarene gir. Vurder det, så butikken og appen sier det samme.

## Medisinsk utstyr: No
Kilde: https://developer.apple.com/help/app-store-connect/manage-app-information/declare-regulated-medical-device-status

App Compliance → Regulated Medical Devices → **No**. Kreves fordi kategorien er Health & Fitness. EUs veiledning MDCG 2019-11 rev. 1 (juni 2025) regner velvære- og treningsapper uten medisinsk formål som utenfor regelverket: https://health.ec.europa.eu/document/download/b45335c5-1679-4c71-a91c-fc7a4d37f12b_en

Svaret holder bare så lenge Coach ikke lover å oppdage, forebygge eller behandle sykdom. Hold slike ord unna appen og salgstekstene.

## DSA: eieren må svare
Kilde: https://developer.apple.com/help/app-store-connect/manage-compliance-information/manage-european-union-digital-services-act-trader-requirements/

- Gratis hobbyapp uten inntekt og uten firma: **trolig ikke** næringsdrivende.
- Tar du betalt, viser reklame eller driver dette som virksomhet: **trolig** næringsdrivende. Da vises adresse eller postboks, telefon og e-post i butikken, og alt må bekreftes.

Apple avgjør ikke dette for deg. Uten status blir appen ikke tilgjengelig i EU.

## Content Rights
Appen viser innhold fra andre: **Ja**, og vi har rett til å bruke det. Se `RETTIGHETER.md`.

## Tilgjengelighet
Frivillig nå. Et merke krever at alle vanlige oppgaver kan gjøres med funksjonen: oppstart, innlogging, logging og innstillinger. Kandidater å teste på iPhone: Dark Interface og Reduced Motion. Ikke meld inn VoiceOver, Voice Control eller Larger Text (200 %) før de er prøvd fra start til slutt.

## Merknader til Apple
Lim inn `metadata/review/notes.txt`. Legg til varsler i avsnittet om tillatelser når APNs er med. Kontaktfeltene (navn, telefon med landskode, e-post) fyller eieren ut selv.
