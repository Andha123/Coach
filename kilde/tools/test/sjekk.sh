#!/usr/bin/env bash
# Alle kontroller før publisering: bygg, enhetstester, og visuelle tester med syntetiske data.
#   bash tools/test/sjekk.sh          (fra kilde/)
# Python med Playwright: $PYTHON, ellers ~/.venvs/coach-test/bin/python, ellers python3.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
KILDE="$(cd "$HERE/../.." && pwd)"
PORT="${PORT:-8765}"
PY="${PYTHON:-}"
if [ -z "$PY" ]; then
  if [ -x "$HOME/.venvs/coach-test/bin/python" ]; then PY="$HOME/.venvs/coach-test/bin/python"; else PY=python3; fi
fi
export PORT

cd "$KILDE"
echo "== Bygg"; node build.js | tail -1
echo "== Enhetstester"; node --test tests/test.js 2>&1 | grep -E '^(ℹ|#) (tests|pass|fail)'
node --test tests/test.js >/dev/null 2>&1 || { echo "Enhetstestene feilet – kjør: node --test tests/test.js"; exit 1; }
python3 tools/test/mk.py --siste 0 >/dev/null

if (exec 3<>"/dev/tcp/127.0.0.1/$PORT") 2>/dev/null; then echo "Port $PORT er i bruk – sett PORT=..."; exit 1; fi
(cd "$HERE" && exec python3 -m http.server "$PORT" >/dev/null 2>&1) &
SRV=$!
trap 'kill $SRV 2>/dev/null' EXIT
sleep 1

echo "== audit.py (sidebredde, sidelengs scrolling, knapper som brytes, tekst under 12 px)"; "$PY" "$HERE/audit.py"
echo "== overlap.py (tekst oppå tekst; «+»-knappen i Matvarer er tilsiktet)"; "$PY" "$HERE/overlap.py" ",paper"
echo "== e2e6.py (julearket, snøkanten)"; "$PY" "$HERE/e2e6.py"
echo "== ios_e2e.py (iPhone-appen med falsk Capacitor, og nett uendret)"; "$PY" "$HERE/ios_e2e.py"
