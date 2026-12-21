---
name: design-polish-17
description: Gå gjennom et web-grensesnitt eller en app med 17 design-polish-tips før publisering. Brukes når brukeren ber om design-polish, «de 17 tipsene» eller finpuss før noe legges ut.
---

# Design-polish: 17 tips før publisering

Målet er å finpusse et ferdig grensesnitt uten å endre funksjonen. Ingenting publiseres før brukeren har sett før/etter-bilder og sagt «legg ut».

## Arbeidsflyt

1. **Ta før-bilder** av alle hovedskjermene på 375 og 393 px bredde, i alle temaer (mørkt/lyst eller andre design). Lagre dem; de brukes til sammenligning til slutt.
2. **Lag egne CSS-filer per område** som lastes etter hovedstilarket (f.eks. `polish-color.css`, `polish-layout.css`, `polish-motion.css`, `polish-detail.css`), og en egen gren. Da kan alt rulles tilbake samlet.
3. **Del arbeidet i fem spor** og kjør dem parallelt hvis brukeren vil det (én agent per spor, hver på sin egen kopi), og slå sammen til slutt:
   - Farge: tips 4, 10, 16
   - Layout: tips 5, 12, 13, 14 (ord-delen)
   - Meta: tips 2
   - Bevegelse: tips 3, 6, 8, 15
   - Detalj: tips 1, 7, 9, 11, 17
4. **Slå sammen og sjekk** (se «Kontroller»), rett det som kolliderte, og ta etter-bilder.
5. **Vis brukeren** sammenligningsark (FØR-rad over ETTER-rad per skjerm og tema), delingsbildet, og en kort oppsummering i vanlige ord av hva de vil merke. Spør om det skal legges ut.
6. **Publiser først når brukeren sier ja.**

## De 17 tipsene, og hvordan de gjøres

1. **Færre justeringslinjer.** Tell ulike venstrekanter (x-posisjoner) per skjerm. Samle innhold på 2–3 faste linjer ved å bruke lik indre luft i kort, lister og rader, og fjern innrykk på overskrifter som ikke trenger det.
2. **Meta-tagger og delingsbilde.** `description`, `canonical`, `og:title/description/url/image` (1200×630), `og:locale`, `twitter:card=summary_large_image`. Lag delingsbildet selv: logo, navn, én setning og et skjermbilde med testdata — aldri ekte brukerdata.
3. **24 fps eller mer.** Animer bare `transform` og `opacity`, ikke `height`, `top`, `width` eller `filter` i løkker. Ingen bildefrekvens-styrte trinn under 24 fps.
4. **Alle nyanser i samme fargetone.** Bytt nøytrale grå (#888, rgba(0,0,0,…)) mot tokens tonet mot designets hovedfarge, for linjer, skygger og bakgrunner, i hvert tema.
5. **Knapper på én linje.** `white-space: nowrap` og ellipsis på knappetekst. Korte ned tekster som ikke får plass i stedet for å la dem brytes.
6. **Easede gradienter.** Bytt lineære to-stopp-gradienter mot 7–9 stopp som følger en ease-kurve, så overgangen ikke får synlig kant.
7. **Null med strek i kode.** `font-variant-numeric: slashed-zero tabular-nums` på `code`, `kbd`, `samp` og en `.mono`-klasse for strekkoder, ID-er og lignende.
8. **Fade overlapp som gruppe.** Når to lag krysstoner, la det nederste stå på opacity 1 og fade bare det øverste. Ark/modaler glir uten egen opacity mens bakteppet fader. Fade en container i stedet for mange barn hver for seg.
9. **Valg skal synes.** Valgt tilstand får fyll i aksentfargen, ring, tonet skygge og fet tekst — ikke bare en litt annen grå.
10. **Bruk designsystemet.** Bytt hardkodede farger, radier og skygger mot appens egne variabler. Ingen nye farger som ikke finnes i systemet.
11. **Behold fokusringen.** Aldri `outline: none` uten erstatning. Legg en tydelig `:focus-visible`-ring (ca. 2–3 px i aksentfargen) på knapper, lenker og valg.
12. **Ingenting scroller sidelengs.** Sjekk at sidebredden ikke overstiger skjermen, og at ingen rad har `overflow-x` med innhold som stikker ut. Chip- og pillerekker brytes over linjer i stedet; skjul tomme valg hvis rekken blir for høy.
13. **Ingen tynn, liten tekst.** All tekst minst 12 px. Tekst på 12–13 px får vekt 500 eller mer.
14. **Haster det, si det med ord.** Farge alene er ikke nok: skriv «over mål», «anslag», «utløper i dag» osv. der fargen signaliserer noe.
15. **Fullskjerm i svh.** `height: 100vh` som reserve, deretter `100svh` (eller `dvh` der høyden skal følge verktøylinja).
16. **Tonede skygger på farge.** Skygger under fargede elementer (primærknapp, aktiv fane, merke) får elementets egen farge med lav opasitet i stedet for svart.
17. **Heng anførselstegnene.** `hanging-punctuation: first last` på brødtekst og sitater, eller negativ innrykk på åpningstegnet.

## Kontroller før du viser brukeren

Kjør i en ekte nettleser (f.eks. Playwright) med testdata, på 375 og 393 px, alle temaer:

- Ingen JS-feil i konsollen.
- Sidebredde = skjermbredde; ingen rader som scroller sidelengs.
- Ingen knapper der teksten brytes over to linjer.
- Antall tekster under 12 px = 0.
- Antall ulike venstrekanter per skjerm, før og etter (skal gå ned eller stå stille).
- Prosjektets egne tester består, og bygget går gjennom.
- Se selv på etter-bildene: kuttet tekst («…»), rekker som ble for høye, verdier som forsvant. Rett dette før du viser brukeren.

## Regler

- Ikke publiser før brukeren har sett og godkjent.
- Ingen ekte brukerdata i delingsbilde, skjermbilder eller offentlig repo.
- Endre ikke funksjon eller tall; bare utseende og ordlyd.
- Oppsummer for brukeren i vanlige ord hva de merker, ikke CSS-detaljer.
