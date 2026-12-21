# Testoppsett for Coach

Kjører appen lokalt i en ekte nettleser med **syntetiske testdata** og en falsk Supabase (`stub.js`), så ingenting går mot ekte tjenester eller ekte brukerdata.

## Krav
- Node (for `build.js`) og Python 3
- `pip install playwright pillow` og `python3 -m playwright install chromium`
  (eller sett `CHROME_PATH` til en Chrome; `/usr/bin/google-chrome` brukes automatisk hvis den finnes)

## Slik gjør du
```bash
cd kilde
node build.js                          # bygger dist/web/index.html
python3 tools/test/mk.py               # testside med testbruker (siste økt for 7 dager siden → snøfonn)
python3 tools/test/mk.py --siste 0     # siste økt i dag
python3 tools/test/mk.py --ny          # helt ny bruker (oppstart)
cd tools/test && python3 -m http.server 8765 &
```
Åpne http://localhost:8765/index.html, eller kjør skriptene (fra hvor som helst):

| Skript | Hva det gjør |
|---|---|
| `shots.py [navn]` | Skjermbilder av I dag, Matvarer, Trening, Fremgang og Innstillinger i standard og dagbok |
| `audit.py [navn]` | Sidebredde, rader som scroller sidelengs, knapper som brytes, for liten tekst (375 og 393 px) |
| `overlap.py ",paper,light"` | Tekst oppå tekst og julepynt oppå tekst, i valgte temaer (tom = standard). «+»-knappen i Matvarer er tilsiktet |
| `e2e6.py` | Julearket kommer først når appen er i ro, snøkanten ligger over fanelinja og er skjult under en økt |
| `perfcmp.py` | Rammetider med 4× tregere CPU: «før» på `PORT_FOR` (standard PORT+1) mot «etter» på `PORT` |

Skjermbilder havner i `tools/test/ut/`. Port og adresse: `PORT=8790` eller `URL=...`.

## Testdata
`fixture.json` er laget av `lag_fixture.py` og er helt oppdiktet («Testbruker», test@example.com): ~6 uker med push/pull/bein, tre veiinger, 12 dager med mat og en egen vare. `mk.py` flytter datoene så de alltid er ferske. **Legg aldri ekte brukerdata her** – repoet er offentlig.
