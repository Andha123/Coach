"""Lager testsiden index.html i denne mappen fra det ferdige bygget (../../dist/web/index.html).
Testdata legges som eksterne filer (fix.js + stub.js), fordi CSP-en stopper inline-skript.

  python3 mk.py            # syntetisk testbruker, siste økt 7 dager siden (snøfonn)
  python3 mk.py --siste 0  # siste økt i dag
  python3 mk.py --ny       # helt ny bruker (oppstart)

stub.js erstatter Supabase med et lite lager i localStorage, så ingenting går mot ekte tjenester."""
import argparse, datetime as dt, json, os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
KILDE = os.path.normpath(os.path.join(HERE, '..', '..'))
DIST = os.path.join(KILDE, 'dist', 'web')

ap = argparse.ArgumentParser()
ap.add_argument('--ny', action='store_true', help='tom bruker (oppstart)')
ap.add_argument('--siste', type=int, default=7, help='dager siden siste økt (standard 7)')
a = ap.parse_args()

src = open(os.path.join(DIST, 'index.html'), encoding='utf-8').read()
if a.ny:
    fix = {}
else:
    fix = json.load(open(os.path.join(HERE, 'fixture.json'), encoding='utf-8'))
    # Flytt alle datoer så siste økt blir --siste dager før i dag
    last = max(w['date'] for w in fix['workouts'].values())
    shift = (dt.date.today() - dt.timedelta(days=a.siste)) - dt.date.fromisoformat(last)
    rx = re.compile(r'(?<!\d)(\d{4}-\d{2}-\d{2})(?!\d)')
    s = rx.sub(lambda m: (dt.date.fromisoformat(m.group(1)) + shift).isoformat(), json.dumps(fix, ensure_ascii=False))
    fix = json.loads(s)
open(os.path.join(HERE, 'fix.js'), 'w', encoding='utf-8').write('window.__FIX=' + json.dumps(fix, ensure_ascii=False) + ';')

tag = '<div id="root"></div>'
i = src.index(tag) + len(tag)
src = src[:i] + '\n<script src="fix.js"></script>\n<script src="stub.js"></script>' + src[i:]
# Den ekte Supabase (lib/supabase.js) ville overskrevet stub.js
src, n = re.subn(r'<script src="lib/supabase\.js"[^>]*></script>', '', src)
assert n == 1, 'fant ikke Supabase-skriptet i bygget'
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(src)
# Filene appen henter ved siden av index.html (ikoner, version.json osv.)
for f in os.listdir(DIST):
    # sw.js kopieres ikke: service workeren ville cachet testsiden mellom kjøringer
    if f not in ('index.html', 'sw.js') and os.path.isfile(os.path.join(DIST, f)):
        shutil.copy(os.path.join(DIST, f), os.path.join(HERE, f))
# Tredjepartsfiler og temafonter (lib/, fonts/) fra tools/vendor.js
for d in ('lib', 'fonts'):
    shutil.rmtree(os.path.join(HERE, d), ignore_errors=True)
    shutil.copytree(os.path.join(DIST, d), os.path.join(HERE, d))
# Øvelsestegningene ligger i ex/ i roten av repoet
ex = os.path.join(HERE, 'ex')
if not os.path.exists(ex) and os.path.isdir(os.path.join(KILDE, '..', 'ex')):
    os.symlink(os.path.join('..', '..', '..', 'ex'), ex)
print('ok:', 'ny bruker' if a.ny else 'testbruker, siste økt for %d dager siden' % a.siste)
