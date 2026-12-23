"""Ekte service worker og ekte Supabase-bibliotek mot en falsk Supabase (svarene lages her). Ingenting går på nettet.
Prøver det testsiden fra mk.py ikke dekker: oppstart uten nett, utløpt innlogging, avlogging uten nett og eksport.
Krever bare node build.js. Starter sin egen server på PORT + 50.   python3 uten_nett.py [test …]"""
import asyncio, base64, http.server, json, os, re, shutil, sys, tempfile, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
from urllib.parse import urlparse, parse_qs
from common import HERE, PORT, launch_args, out

KILDE = os.environ.get('KILDE') or os.path.normpath(os.path.join(HERE, '..', '..'))  # KILDE=<annen kopi> prøver en eldre bygning
P = PORT + 50
UID = '00000000-0000-4000-8000-000000000001'
FIX = json.loads(open(os.path.join(HERE, 'fix.js'), encoding='utf-8').read()[len('window.__FIX='):-1])

class Side(http.server.SimpleHTTPRequestHandler):
    logg = []
    def log_message(self, *a): pass
    def send_response(self, code, msg=None): Side.logg.append((self.path, code)); super().send_response(code, msg)

class Nettsted:
    def __init__(self, port):
        self.port = port
        self.dir = tempfile.mkdtemp(prefix='coach-'); d = os.path.join(self.dir, 'Coach')
        shutil.copytree(os.path.join(KILDE, 'dist', 'web'), d)
        for f in ('icon-180.png', 'icon-192.png', 'icon-512.png'): shutil.copy(os.path.join(KILDE, '..', f), d)
        os.symlink(os.path.join(KILDE, '..', 'ex'), os.path.join(d, 'ex')); self.s = None
    def ny_versjon(self):
        d = os.path.join(self.dir, 'Coach'); gml = json.load(open(os.path.join(d, 'version.json')))['build']; ny = str(int(gml) + 1); self.gml = getattr(self, 'gml', gml)
        for f in ('index.html', 'sw.js', 'version.json'):
            t = open(os.path.join(d, f), encoding='utf-8').read()
            if f == 'index.html':  # CSP-hashen følger innholdet i skriptet
                import hashlib
                m = re.search(r"<script>(window\.COACH_CONFIG[^<]*)</script>", t); h = lambda x: base64.b64encode(hashlib.sha256(x.encode()).digest()).decode()
                t = t.replace(h(m.group(1)), h(m.group(1).replace(gml, ny)))
            open(os.path.join(d, f), 'w', encoding='utf-8').write(t.replace(gml, ny))
        return ny
    def opp(self):
        if self.s: return
        h = lambda *a, **k: Side(*a, directory=self.dir, **k)
        http.server.ThreadingHTTPServer.allow_reuse_address = True
        self.s = http.server.ThreadingHTTPServer(('127.0.0.1', self.port), h); self.s.daemon_threads = True
        threading.Thread(target=self.s.serve_forever, daemon=True).start()
    def ned(self):
        if self.s: self.s.shutdown(); self.s.server_close(); self.s = None
    def rydd(self): self.ned(); shutil.rmtree(self.dir, ignore_errors=True)

def jwt(exp):
    b = lambda o: base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
    return b({'alg': 'HS256', 'typ': 'JWT'}) + '.' + b({'sub': UID, 'exp': exp, 'role': 'authenticated', 'aud': 'authenticated'}) + '.x'

def okt(sek):
    exp = int(time.time()) + sek
    return {'access_token': jwt(exp), 'refresh_token': 'test-' + str(exp), 'token_type': 'bearer', 'expires_in': max(sek, 0), 'expires_at': exp,
            'user': {'id': UID, 'email': 'test@example.com', 'aud': 'authenticated', 'role': 'authenticated', 'app_metadata': {}, 'user_metadata': {}, 'created_at': '2026-01-01T00:00:00Z'}}

class Base:
    """Falsk Supabase: tabellen docs i minnet, innlogging som alltid lykkes, og en bryter for nettet."""
    def __init__(self): self.d = json.loads(json.dumps(FIX)); self.nett = True; self.kall = []; self.forny = True
    async def __call__(self, route):
        r = route.request; u = urlparse(r.url); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        cors = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*'}
        if not self.nett: return await route.abort('internetdisconnected')
        if r.method == 'OPTIONS': return await route.fulfill(status=200, headers=cors)
        self.kall.append((r.method, u.path, q))
        async def svar(o, s=200): await route.fulfill(status=s, headers=cors, content_type='application/json', body='' if o is None else json.dumps(o))
        if u.path == '/auth/v1/token':
            return await (svar(okt(3600)) if self.forny else svar({'code': 'refresh_token_not_found', 'message': 'Invalid Refresh Token'}, 400))
        if u.path == '/auth/v1/logout': return await svar(None, 204)
        if u.path == '/rest/v1/docs':
            col, id = q.get('col', '')[3:], q.get('id', '')[3:]
            if r.method == 'GET':
                rows = [{'id': i, 'data': x, 'updated_at': '2026-01-01T00:00:00+00:00'} for i, x in self.d.get(col, {}).items() if not id or i == id]
                return await svar(rows)
            if r.method == 'DELETE': self.d.get(col, {}).pop(id, None); return await svar(None, 204)
            b = json.loads(r.post_data); self.d.setdefault(b.get('col', col), {})[b.get('id', id)] = b['data']; return await svar([{'id': b.get('id', id)}], 201 if r.method == 'POST' else 200)
        return await svar([])

FEIL = []
def sjekk(navn, ok, mer=''):
    print(('ok    ' if ok else 'FEIL  ') + navn + (' – ' + str(mer) if mer != '' else ''))
    if not ok: FEIL.append(navn)

async def side(b, base, sek=3600):
    c = await b.new_context(viewport={'width': 393, 'height': 852}, is_mobile=True, has_touch=True, accept_downloads=True)
    await c.route(re.compile(r'https://[^/]*supabase\.co/.*'), base)
    await c.route(re.compile(r'https://(?![^/]*supabase\.co).*'), lambda r: r.abort())
    pg = await c.new_page(); pg.feil = []; pg.on('pageerror', lambda e: pg.feil.append(str(e)))
    await pg.goto('http://127.0.0.1:%d/Coach/personvern.html' % P)
    await pg.evaluate("s => { localStorage.setItem('coach-auth', s); localStorage.setItem('coach.xmasHello.2026','1'); }", json.dumps(okt(sek)))
    await pg.goto('http://127.0.0.1:%d/Coach/' % P)
    if sek > 0 and not await vent(pg, MAT): raise Exception('appen kom ikke opp med nett: ' + str(pg.feil))
    await pg.wait_for_timeout(1500)
    return c, pg
async def vent(pg, js, ms=20000):
    t = time.time()  # ikke wait_for_function: den trenger eval, og det stopper CSP-en
    while time.time() - t < ms / 1000:
        try:
            if await pg.evaluate('!!(' + js + ')'): return True
        except Exception: pass
        await pg.wait_for_timeout(150)
    return False
MAT = "document.querySelectorAll('#v-idag [data-delmeal]').length > 0"

async def t_kaldstart(b, sted):
    """Åpnet én gang med nett, så lukket. Neste gang er det ikke nett (treningssenter i kjelleren)."""
    base = Base(); c, pg = await side(b, base); await pg.wait_for_timeout(2500); await pg.close()
    base.nett = False; sted.ned()
    pg = await c.new_page(); feil = []; pg.on('pageerror', lambda e: feil.append(str(e)))
    await pg.goto('http://127.0.0.1:%d/Coach/' % P); t = time.time()
    ok = await vent(pg, MAT); sek = time.time() - t
    await pg.wait_for_timeout(1500); await pg.screenshot(path=out('uten-nett-kaldstart.png'))
    sjekk('oppstart uten nett viser dagen', ok, '%.1f s, feil: %s, tekst: %s' % (sek, feil[:2], (await pg.evaluate("document.body.innerText"))[:90].replace('\n', ' ')))
    if ok:
        await pg.evaluate("document.querySelector('#v-idag [data-delmeal]').click()"); await pg.wait_for_timeout(1500)
        n = await pg.evaluate("document.querySelectorAll('#v-idag [data-delmeal]').length")
        før = sum(len(x.get('meals', [])) for x in base.d['days'].values())
        dag = sorted(base.d['days'])[-1]; base.d['days'][dag]['meals'].append(dict(base.d['days'][dag]['meals'][0], id='fra-pc', name='Fra PC'))
        sted.opp(); base.nett = True; await pg.evaluate("dispatchEvent(new Event('online'))"); await pg.wait_for_timeout(4000)
        etter = sum(len(x.get('meals', [])) for x in base.d['days'].values())
        sjekk('slettet uten nett, ny rad fra en annen enhet: begge er med', etter == før and any(m['id'] == 'fra-pc' for m in base.d['days'][dag]['meals']), (n, før, etter))
    sted.opp(); await c.close()

async def t_utlopt(b, sted):
    """Innloggingen er over en time gammel, og nettet er borte: appen skal ikke be om passord."""
    base = Base(); c, pg = await side(b, base); await pg.wait_for_timeout(2500); await pg.close()
    pg = await c.new_page(); await pg.goto('http://127.0.0.1:%d/Coach/personvern.html' % P); await pg.evaluate("s => localStorage.setItem('coach-auth', s)", json.dumps(okt(-4000)))
    base.nett = False; await pg.goto('http://127.0.0.1:%d/Coach/' % P); t = time.time()
    ok = await vent(pg, MAT, 45000); sek = time.time() - t
    login = await pg.evaluate("!!document.querySelector('#authForm')")
    await pg.screenshot(path=out('uten-nett-utlopt.png'))
    sjekk('utløpt innlogging uten nett: rett inn i appen', ok and not login and sek < 8, '%.1f s, innloggingsskjema: %s' % (sek, login))
    base.nett = True; await pg.evaluate("dispatchEvent(new Event('online'))"); await pg.wait_for_timeout(6000)
    n = await pg.evaluate("JSON.parse(localStorage.getItem('coach-auth')).expires_at * 1000 > Date.now()")
    sjekk('innloggingen fornyes når nettet kommer', n and not await pg.evaluate("!!document.querySelector('#authForm')"))
    await c.close()

async def t_ugyldig(b, sted):
    """Innloggingen er trukket tilbake på serveren: da skal innloggingen vises, og ingen data ligge igjen på skjermen."""
    base = Base(); c, pg = await side(b, base); await pg.wait_for_timeout(1500)
    await pg.evaluate("s => localStorage.setItem('coach-auth', s)", json.dumps(okt(-4000))); base.forny = False
    await pg.reload(); ok = await vent(pg, "document.querySelector('#authForm')", 40000)
    sjekk('avvist innlogging gir innloggingsskjema', ok and not await pg.evaluate(MAT)); await c.close()

async def t_loggut(b, sted):
    base = Base(); c, pg = await side(b, base); await pg.wait_for_timeout(1500)
    await pg.evaluate("s => localStorage.setItem('coach-auth', s)", json.dumps(okt(-4000))); base.nett = False
    await pg.reload(); await pg.wait_for_timeout(6000)
    await pg.evaluate("void window.coachSignOut()"); ok = await vent(pg, "!localStorage.getItem('coach-auth') && document.querySelector('#authForm')", 45000)
    sjekk('logg ut uten nett logger faktisk ut', ok)
    igjen = await pg.evaluate("""async () => { const a = Object.keys(localStorage).filter(k => /draft|outbox|garminSync/i.test(k)); const d = indexedDB.databases ? await indexedDB.databases() : []; let n = 0;
      for (const x of d) if (/coach/.test(x.name)) n += await new Promise(r => { const q = indexedDB.open(x.name); q.onsuccess = () => { const s = q.result; if (!s.objectStoreNames.length) return r(0); const c = s.transaction(s.objectStoreNames[0]).objectStore(s.objectStoreNames[0]).count(); c.onsuccess = () => { s.close(); r(c.result); }; }; q.onerror = () => r(0); }); return [a, n]; }""")
    sjekk('ingen mat- eller treningsdata igjen på telefonen', igjen[1] == 0 and not [k for k in igjen[0] if k != 'coach.draft'], igjen); await c.close()

async def t_eksport(b, sted):
    base = Base(); base.d.setdefault('meta', {})['draft'] = {'draft': {'date': '2026-12-01', 'exercises': [], 'updatedAt': 1}}; base.d.setdefault('coach_ny', {})
    c, pg = await side(b, base)
    await pg.tap('#btnSettings'); await pg.wait_for_timeout(900)
    async with pg.expect_download(timeout=15000) as dl: await pg.evaluate("document.querySelector('#pg_export').click()")
    o = json.load(open(await (await dl.value).path(), encoding='utf-8'))
    for col in ('products', 'days', 'weights', 'workouts'): sjekk('eksport har alle ' + col, len(o.get(col, [])) == len(FIX[col]), (len(o.get(col, [])), len(FIX[col])))
    sjekk('eksport har konto, profil og kladd', o.get('account', {}).get('email') == 'test@example.com' and bool(o.get('profile')) and 'draft' in (o.get('meta') or {}), list(o)); await c.close()

async def t_nedlasting(b, sted):
    """Hver åpning skal ikke laste ned hele appen på nytt når den er uendret."""
    c = await b.new_context(); pg = await c.new_page()  # uten route(): den slår av nettleserens hurtiglager
    for i in range(4):
        Side.logg.clear(); await pg.goto('http://127.0.0.1:%d/Coach/' % P); await pg.wait_for_timeout(3000)
    fulle = [p for p, s in Side.logg if s == 200 and (p.endswith('/Coach/') or 'index.html' in p)]
    sjekk('ny åpning laster ikke ned index.html på nytt', not fulle, [x for x in Side.logg if 'ex/' not in x[0]]); await c.close()

async def t_oppdatering(b, sted):
    """Ny versjon legges ut mens appen er åpen: ett trykk på «Oppdater» skal gi den nye."""
    for runde in range(3):
        base = Base(); c, pg = await side(b, base); await pg.wait_for_timeout(3000); ny = sted.ny_versjon(); Side.logg.clear()
        await pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); vist = await vent(pg, "document.querySelector('#updBar')", 9000); await pg.wait_for_timeout(2500)
        if vist: await pg.evaluate("document.querySelector('#updBar').click()")
        await pg.wait_for_timeout(3000); ok = await vent(pg, "window.COACH_BUILD === '%s'" % ny, 6000)
        sjekk('oppdatering med ett trykk (%d)' % (runde + 1), vist and ok, 'linja vist: %s, har %s, skal ha %s, ' % (vist, await pg.evaluate('String(window.COACH_BUILD)'), ny) + 'nedlastinger av index.html: %d' % len([1 for p, s in Side.logg if s == 200 and (p.endswith('/Coach/') or 'index.html' in p)])); await c.close()

async def main():
    navn = sys.argv[1:] or [k[2:] for k in globals() if k.startswith('t_')]
    sted = Nettsted(P); sted.opp()
    try:
        async with async_playwright() as p:
            kw = launch_args(); kw['args'] += ['--no-proxy-server', '--host-resolver-rules=MAP *.supabase.co 127.0.0.1:9'] # aldri den ekte databasen
            b = await p.chromium.launch(**kw)
            for n in navn:
                try: await globals()['t_' + n](b, sted)
                except Exception as e: sjekk(n, False, 'stoppet: ' + str(e)[:300])
                sted.opp()
            await b.close()
    finally: sted.rydd()
    print('FEIL: ' + ', '.join(FEIL) if FEIL else 'alt ok'); sys.exit(1 if FEIL else 0)
asyncio.run(main())
