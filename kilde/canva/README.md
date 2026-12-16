# Nye øvelsestegninger fra Canva

Målet er at alle 663 øvelser i Coach får en tegning i samme stil: svart strek på hvit bakgrunn,
utstyret med, ingen skygge eller farge. Tegningene lages med Canva (`generate-image`) og sjekkes én for én.

## Filer
- `jobs.json`: alle øvelser med muskelgruppe, ferdig beskrivelse av stillingen (`pose`) der den finnes, og et hint fra free-exercise-db.
- `prosesser.py`: gjør en ferdig tegning (PNG, svart på hvitt) om til appens format, `ex/cv/<slug>a.webp` og `ex/cv/<slug>t.webp`.
- `../src/exercises-art.js`: kobler øvelsesnavn til tegning (`'Lat pulldown': 'cv/lat-pulldown'`). Tom til alt er godkjent.

## Arbeidsliste
Tabellen `public.exercise_art` i Supabase-prosjektet `qihytqjnnlxzpovqtcxq` holder status:
`pending` → `generated` → `ok` / `redo` (ny runde) / `failed` (fire forsøk) → `downloaded` (bildet ligger i tabellen som base64-webp).
`prio` 1 er øvelsene som faktisk brukes, så de mest brukte, så resten.

## Tekst til Canva
`Black-and-white line drawing of a muscular man <pose>. ` + STIL, der STIL er:

> Side or three-quarter view, the whole body and all equipment fully inside the frame with margin around it. Technical exercise-manual illustration: thin, clean, even black outlines with simple anatomical muscle contour lines, no shading, no color, no text, no logos, plain pure white background. Every limb, hand, foot and piece of equipment is clearly separated and readable: nothing merges, overlaps or floats into anything else, hands firmly grip the handles, correct anatomy with two arms, two legs and five fingers on each hand.

`pose` er én setning om ett øyeblikk midt i bevegelsen, med utstyret beskrevet (for eksempel «seated at a lat pulldown machine with thighs under the knee pads, wide overhand grip on the long bar, pulling the bar down to his upper chest»). Bruk alltid `aspectRatio: SQUARE_1_1`.

## Krav for å godkjenne et bilde
Riktig øvelse og riktig utstyr, riktig grep, hele kroppen og utstyret innenfor bildet, ingenting som flyter inn i hverandre
(armer, ben, håndtak, stang, benk), ingen ekstra eller manglende lemmer, hvit bakgrunn, ingen tekst, ingen farge eller skygge.
Er noe feil: skriv grunnen i `note`, forbedre `pose`, sett `redo`.
