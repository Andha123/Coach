# Coach for iOS (Capacitor 9.2)

Dette er iOS-skallet for Coach. Nettappen ligger i `www/` (bygget fra `kilde/` med `node build.js`), og Xcode-prosjektet ligger i `ios/App/`.

## Dette er ferdig
- **Bundle og navn:** bundle-ID `no.andha.coach`, visningsnavnet «Coach» og versjon 1.0 (1).
- **Enheter:** bare iPhone og bare stående format, fra iOS 16.
- **Ikon og oppstartsskjerm:** app-ikon på 1024 × 1024 uten gjennomsiktighet, og mørk oppstartsskjerm med logoen.
- **`Info.plist`:**
  - Kamera og bilder har formålstekster på norsk (strekkodeskanner og tekstleser).
  - `ITSAppUsesNonExemptEncryption = false`, siden appen bare bruker HTTPS.
- **`PrivacyInfo.xcprivacy`:** ingen sporing. Data som er knyttet til brukeren og brukes bare til appens funksjoner: e-post, bruker-ID, helse, trening og eget innhold.
- **`App.entitlements`:** `aps-environment` for varsler via Apple.
- **Programtillegg:** Haptics og Push Notifications fra Capacitor.

## Bygge på Mac
1. **Installer:** Xcode 26 eller nyere med iOS 26 SDK, som Apple krever fra 28. april 2026, og Node 24 eller nyere.
2. **Kopier inn nettappen og åpne prosjektet:** `bash ios-app/sync.sh` fra `kilde/`, så `npx cap open ios`.
3. **Signering:** under Signing & Capabilities velger du teamet ditt fra Apple Developer Program. Legg til Push Notifications hvis den ikke allerede står der.
4. **Last opp:** Product → Archive, så Distribute App → App Store Connect. Test i TestFlight før du sender inn.

Etter hver endring i Coach: kjør `bash ios-app/sync.sh` fra `kilde/`. Det bygger, kopierer `dist/web` (med `lib/` og `fonts/`) og øvelsestegningene i `ex/` til `www/`, og kjører `npx cap sync ios`.

## Gjenstår
- **Varsler via Apple:** I iOS-appen fungerer ikke nettvarslene, så varslene må sendes via Apple. Det krever tre ting:
  - Appen registrerer seg med `@capacitor/push-notifications`.
  - Enhetstokenet lagres i `push_subs`.
  - Edge-funksjonen `push` sender via APNs med en nøkkel (.p8) fra Apple Developer.
- **Lenker i e-post:** Lenken for nytt passord peker til nettsiden. Legg eventuelt inn en Universal Link eller et eget skjema for lenker inn i appen.
- **App Store Connect:**
  - Personvernlenke (`https://andha123.github.io/Coach/personvern.html`) og støtteside med kontaktmåte.
  - Demokonto med eksempeldata, så Apple kan logge inn og se appen.
  - Personvernetiketter som stemmer med `PrivacyInfo.xcprivacy`.
  - Aldersgrensen (5-trinns spørreskjema).
  - Skjermbilder for 6,9" iPhone.
