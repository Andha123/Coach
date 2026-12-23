# Coach for iPhone (Capacitor 9.2)

Xcode-prosjektet ligger i `ios/App/`. Nettappen bygges fra `kilde/` og pakkes inn i appen, så den henter ingen kode fra nettet.

## Fra git pull til TestFlight

Du trenger Mac med Xcode 27.3, Node 24 eller nyere (`node -v`) og medlemskap i Apple Developer Program.

1. Hent siste versjon og bygg:
   ```bash
   cd <mappen med repoet>
   git pull
   mkdir -p kilde/vendor && cp -R lib fonts kilde/vendor/
   cd kilde/ios-app && npm ci && cd ..
   bash ios-app/sync.sh
   python3 ios-app/valider.py
   open ios-app/ios/App/App.xcodeproj
   ```
2. I Xcode: velg prosjektet **App** → target **App** → **Signing & Capabilities**.
   - Kryss av for **Automatically manage signing** og velg teamet ditt.
   - **HealthKit** skal stå i listen. Mangler den: **+ Capability** → HealthKit. «Clinical Health Records» og «Background Delivery» skal være av.
3. Koble til iPhonen, velg den øverst og trykk **Run** (⌘R). Gå gjennom listen «Prøv på telefonen» under.
4. Supabase (én gang): **Authentication → URL Configuration → Redirect URLs** → legg til `no.andha.coach://innlogging`. Uten dette åpner lenkene i e-posten nettsiden i stedet for appen.
5. App Store Connect (én gang): **Apps → +** → New App. Bundle-ID `no.andha.coach`, språk norsk (bokmål).
6. I Xcode: velg **Any iOS Device (arm64)** øverst → **Product → Archive** → **Distribute App** → **App Store Connect** → **Upload**. Hver opplasting må ha nytt byggnummer; Xcode øker det selv når «Manage Version and Build Number» er krysset av.
7. App Store Connect → **TestFlight**: når bygget er behandlet (du får e-post), legg deg selv til under **Internal Testing** og åpne TestFlight på telefonen.

Stopper det i Xcode, kopier den røde feilmeldingen ordrett.

## Prøv på telefonen

- Varsler: Innstillinger → Varsler → Slå på → «Send et testvarsel». Huk av et sett, lås telefonen, vent på «Hvilen er ferdig».
- Apple Helse: slå på begge bryterne, sjekk at vekt kommer inn, lagre en økt og finn den i Helse-appen. Slett økta i Coach, og se at den forsvinner fra Helse.
- Hold inne app-ikonet: «Start økt», «Logg mat» og «Skann strekkode», både når appen er lukket og åpen.
- Strekkode med kameraet, og «Ta bilde i stedet».
- Del økta → Lagre bilde. Innstillinger → Eksporter alt → Arkiver i Filer.
- Glemt passord: lenken i e-posten åpner appen med «Nytt passord».
- Skriv i et vanlig tekstfelt (matsøk): feltet skal ikke ligge under tastaturet, og siden skal ikke stå forskjøvet etterpå.
- Lyst design (Dagbok): klokka øverst skal ha mørk skrift.
- Flymodus: lukk appen helt og åpne den igjen.

## Hva som er iPhone-app, ikke nettside

| Del | Hvor |
|---|---|
| Lokale varsler (hvile, ulagret økt, mat, uka), uten server | `src/ios.js`, `@capacitor/local-notifications` |
| Apple Helse: les vekt, skriv/slett egne styrkeøkter | `ios/App/App/Helse.swift` (egen, ingen pakke), `src/ios.js` |
| Hurtigvalg på Hjem-skjermen | `Info.plist`, `SceneDelegate.swift` |
| Delingsark for bilde og eksport | `coachShareFile` i `src/standalone.js`, `@capacitor/share` + `filesystem` |
| Lenker fra e-post tilbake til appen (PKCE) | `src/standalone.js`, skjemaet `no.andha.coach` |
| Safari-visning for eksterne lenker | `src/ios.js`, `@capacitor/browser` |
| Haptikk og statuslinje etter design | `src/app.js`, `src/ios.js` |

Pluginene er MIT. `@capacitor/push-notifications` og `aps-environment` er tatt ut: appen sender ikke via APNs, og en ubrukt rettighet gir bare spørsmål. `@capacitor/keyboard` er bevisst ikke med; appen tilpasser seg tastaturet selv.

Etter hver endring i Coach: kjør `bash ios-app/sync.sh` på nytt før du bygger. Test uten Mac: `tools/test/ios_e2e.py` og `ios-app/valider.py`. Kompilering uten Mac: `.github/workflows/ios.yml` (startes for hånd under Actions).

## Til App Review (lim inn i merknadene, sammen med demokontoen)

> Coach is a strength and food logger. Native features to try: Settings → Varsler (local notifications, including a rest timer alert on the Lock Screen), Settings → Apple Helse (reads body weight, writes strength workouts to Apple Health; both off by default), long-press the app icon for quick actions, live barcode scanning with the camera, sharing a workout image through the share sheet, and haptics. All code, exercise animations and fonts are bundled in the app. Health data is never used for advertising and is not stored in iCloud.

## Senere: hviletimeren på låseskjermen (Live Activity)

Ikke laget nå. Den krever et eget widget-mål i Xcode-prosjektet med egen bundle-ID, og kan ikke kontrolleres uten å bygge på Mac. Varselet «Hvilen er ferdig» dekker behovet i første versjon. Plan, når appen bygger på Mac:
1. Xcode: File → New → Target → Widget Extension «CoachWidget», med «Include Live Activity». iOS 16.2 som minste versjon for målet.
2. `NSSupportsLiveActivities = YES` i `App/Info.plist`.
3. `HvileAttributes: ActivityAttributes` med `slutt: Date` og `ovelse: String`, i en fil som er med i begge mål.
4. Visning med `Text(timerInterval:countsDown:)`, så telefonen teller selv uten oppdateringer fra appen. `staleDate = slutt`.
5. Egen plugin ved siden av `Helse.swift` med `start(slutt, ovelse)`, `flytt(slutt)` og `stopp()`, kalt fra `iosSync()` i `src/ios.js` der varsel 101 planlegges. Den må startes mens appen er åpen.
6. Rydd opp ved oppstart: avslutt alle aktiviteter der `slutt` er passert.
