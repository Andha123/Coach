"""Fremgang, Innstillinger, oppstart, varsler og datovelger: funksjonsfeil som er rettet, med ekte berøring og treg database.
Krever mk.py --siste 0 og en testserver (PORT eller URL). Uten argument kjøres alle; ellers navn på testene."""
import asyncio, json, os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
from common import URL, launch_args

PROFIL = {'age': 34, 'heightCm': 181, 'goalType': 'fettreduksjon'}
PUSH = """
Object.defineProperty(window, 'PushManager', { value: function(){}, configurable: true });
window.Notification = function(){}; Notification.permission = 'granted'; localStorage.setItem('coach.push', '1');
window.__push = { rows: { e1: { draft: false, food: '18:00', weekly: false } }, fail: false, lat: [], up: [] };
var __sub = { endpoint: 'e1', toJSON: function(){ return { keys: { p256dh: 'a', auth: 'b' } }; }, unsubscribe: function(){ return Promise.resolve(true); } };
Object.defineProperty(navigator, 'serviceWorker', { configurable: true, value: { ready: Promise.resolve({ pushManager: { getSubscription: function(){ return Promise.resolve(__sub); } } }), addEventListener: function(){}, getRegistration: function(){ return Promise.resolve(null); }, register: function(){ return Promise.reject(new Error('nei')); } } });
"""
PUSH_DB = """;(function(){ var mk = window.supabase.createClient; window.supabase.createClient = function(){ var c = mk(), from = c.from; c.from = function(t){ var q = from(t); if (t !== 'push_subs') return q; var P = window.__push;
  q.maybeSingle = function(){ return Promise.resolve(P.fail ? { data: null, error: { message: 'Failed to fetch' } } : { data: { prefs: P.rows.e1 }, error: null }); };
  q.upsert = function(row){ var ms = P.lat.length ? P.lat.shift() : 0; return new Promise(function(r){ setTimeout(function(){ if (row.prefs) P.rows.e1 = row.prefs; P.up.push(row.prefs); r({ error: null }); }, ms); }); }; return q; }; return c; }; })();"""

class App:
    def __init__(s, p): s.p = p
    async def start(s, treg=0, ny=False, init='', prof=None, stub='', fixjs='', lagre=''):
        s.b = await s.p.chromium.launch(**launch_args())
        s.c = await s.b.new_context(viewport={'width': 393, 'height': 852}, is_mobile=True, has_touch=True, bypass_csp=True, locale='nb-NO', timezone_id='Europe/Oslo')
        await s.c.add_init_script("localStorage.setItem('coach.xmasHello.2026','1');" + ("window.__STUBOPT={min:%d,max:%d};" % (treg, treg) if treg else '') + init)
        s.pg = await s.c.new_page(); s.feil = []; s.pg.on('pageerror', lambda e: s.feil.append(str(e))); s.dl = 0
        def dl(_): s.dl += 1
        s.pg.on('download', dl)
        async def fix(route):
            r = await route.fetch(); t = 'window.__FIX={};' if ny else await r.text() + ';Object.assign(window.__FIX.meta.profile,%s);' % json.dumps(prof or PROFIL)
            await route.fulfill(response=r, body=t + fixjs)
        async def st(route):
            r = await route.fetch(); await route.fulfill(response=r, body=await r.text() + stub)
        await s.pg.route('**/fix.js', fix); await s.pg.route('**/stub.js', st)
        await s.pg.goto(URL); await s.pg.wait_for_selector('.onb' if ny else '#v-idag .datenav', timeout=40000); await s.w(1800); return s
    async def w(s, ms): await s.pg.wait_for_timeout(ms)
    async def ev(s, x, *a): return await s.pg.evaluate(x, *a)
    async def tap(s, q, ms=700):
        l = s.pg.locator(q).last; await l.scroll_into_view_if_needed(timeout=8000); await l.tap(timeout=8000); await s.w(ms)
    async def dbl(s, q, gap=90, ms=900):
        l = s.pg.locator(q).last; await l.scroll_into_view_if_needed(timeout=8000); await s.w(250); b = await l.bounding_box(); x, y = b['x'] + b['width'] / 2, b['y'] + b['height'] / 2
        await s.pg.touchscreen.tap(x, y); await s.w(gap); await s.pg.touchscreen.tap(x, y); await s.w(ms)
    async def skriv(s, q, v): await s.ev("([q,v])=>{const l=document.querySelectorAll(q),e=l[l.length-1];e.value=v;['input','change'].forEach(t=>e.dispatchEvent(new Event(t,{bubbles:true})))}", [q, v])
    async def prof(s): return await s.ev("(window.__D().meta||{}).profile||null")
    async def ark(s): return await s.ev("(document.querySelector('#sheetBg h2')||{}).innerText||null")
    async def meld(s, q): return await s.ev("q=>(document.querySelector(q)||{}).innerText||''", q)

async def kalkulator_treg(a):
    """Kalkulatoren åpnes straks på treg database, og et ekstra trykk åpner den ikke på nytt."""
    await a.start(treg=1600); await a.tap('#btnSettings', 1200); await a.tap('#pg_calc', 900)
    yield 'åpen innen 0,9 s', await a.ark() == 'Kalkulator'
    if await a.ark() is None: await a.tap('.pgback', 600)
    await a.w(6000); 
    yield 'ett ark, ikke sprettet opp senere', await a.ev("document.querySelectorAll('.sheet-bg').length+'|'+document.querySelectorAll('#pageHost .page:not(.out)').length") == '1|1'

async def innstillinger_folger_kalkulator(a):
    """Nye mål fra kalkulatoren vises på Innstillinger med en gang."""
    await a.start(); await a.tap('#btnSettings', 900); await a.tap('#pg_calc', 1200)
    await a.skriv('#cl_steps', '9000'); await a.tap('#cl_goal [data-g="muskelvekst"]'); await a.tap('#cl_apply', 1800)
    k = str((await a.prof())['kcalTarget']); t = (await a.ev("document.querySelector('#pg_goals .pgv').innerText")).replace('\u00a0', '').replace(' ', '')
    yield 'mål %s, raden viser %s' % (k, t), k != '2400' and k in t

async def onboarding(a, svar, dobbel=False, treg=0, uten_nett=False):
    t = a.dbl if dobbel else a.tap
    await a.skriv('#on_name', svar['navn']); await t('#on_next', ms=900)
    await a.tap('.onchoice[data-v="%s"]' % svar['kjonn'], 1100)
    await a.skriv('#on_in', svar['alder']); await t('#on_next', ms=900)
    await a.skriv('#on_in', svar['hoyde']); await t('#on_next', ms=900)
    await a.tap('.onchoice[data-v="%s"]' % svar['mal'], 1100)
    await a.skriv('#on_in', svar['vekt']); await t('#on_next', ms=900)

async def oppstart_liten(a):
    """Liten, lett person (65 år, 160 cm, 50 kg) kommer gjennom oppstarten."""
    await a.start(ny=True); await onboarding(a, dict(navn='Test', kjonn='kvinne', alder='65', hoyde='160', mal='ned', vekt='50'))
    await a.tap('.onchoice[data-v="sittende"]'); await a.tap('.onpill[data-v="0"]'); await a.tap('#on_next', 900); await a.tap('.onchoice[data-v="moderat"]', 1100)
    await a.tap('#on_next', 2500); p = await a.prof()
    yield 'ferdig: %s %s' % ((p or {}).get('kcalTarget'), (await a.meld('#on_msg')).strip()), not await a.ev("!!document.querySelector('.onb')") and p.get('kcalTarget', 0) >= 1200

async def oppstart_dobbel(a):
    """Dobbelttrykk på alle knapper, omlasting midt i, treg database: ingen steg hoppes over og alt lagres én gang."""
    await a.start(ny=True, treg=500); await onboarding(a, dict(navn='Test', kjonn='mann', alder='30', hoyde='180', mal='fett', vekt='80'), dobbel=True)
    h = await a.ev("document.querySelector('.onb h1').innerText"); yield 'står på aktivitet: ' + h, 'aktiv' in h
    await a.pg.reload(); await a.pg.wait_for_selector('.onb', timeout=30000); await a.w(1500)
    h = await a.ev("document.querySelector('.onb h1').innerText"); yield 'samme steg etter omlasting: ' + h, 'aktiv' in h
    await a.tap('.onchoice[data-v="sittende"]'); await a.tap('.onpill[data-v="3"]'); await a.dbl('#on_next'); await a.tap('.onchoice[data-v="rolig"]', 1200); await a.dbl('#on_next', ms=7000)
    p = await a.prof(); w = await a.ev("Object.keys(window.__D().weights||{}).length")
    yield 'lagret én gang', bool(p) and p.get('onboarded') == 1 and len(p.get('targetHistory', [])) == 1 and w == 1 and p['age'] == 30 and p['heightCm'] == 180
    await a.pg.reload(); await a.pg.wait_for_selector('#v-idag .datenav', timeout=30000); await a.w(2500); yield 'kommer ikke igjen', not await a.ev("!!document.querySelector('.onb')")

async def slett_okt_synlig(a):
    """«Slett økta»: bekreftelsen er synlig uten å rulle, og økta blir borte."""
    await a.start(); await a.tap('nav.tabs >> text=Fremgang', 1200); await a.tap('#v-fremgang [data-per="maned"]')
    await a.pg.locator('#v-fremgang .pgstats [data-wid]').first.tap(); await a.w(900); await a.tap('#wo_del', 900)
    r = await a.ev("(()=>{const b=document.querySelector('#wo_dely').getBoundingClientRect(),e=document.elementFromPoint(b.x+b.width/2,b.y+b.height/2);return [Math.round(b.bottom),innerHeight,!!e&&e.id==='wo_dely']})()")
    yield 'bekreft-knappen kan trykkes %s' % r, r[2] and r[0] <= r[1]
    n = await a.ev("Object.keys(window.__D().workouts).length"); await a.dbl('#wo_dely', ms=1200)
    yield 'én økt slettet', await a.ev("Object.keys(window.__D().workouts).length") == n - 1 and await a.ark() is None

async def slett_okt_under_endring(a):
    """Slettes økta du endrer, lukkes redigeringen, og en økt i gang som var lagt til side kommer tilbake."""
    await a.start(); await a.tap('nav.tabs >> text=Fremgang', 1200); await a.tap('#v-fremgang [data-per="maned"]')
    q = '#v-fremgang .pgstats [data-wid]'
    await a.pg.locator(q).first.tap(); await a.w(900); await a.tap('#wo_edit', 1500); await a.tap('nav.tabs >> text=Fremgang', 1200)
    await a.pg.locator(q).first.tap(); await a.w(900); await a.tap('#wo_del', 900); await a.tap('#wo_dely', 1500); await a.tap('nav.tabs >> text=Trening', 1500)
    d = await a.ev("JSON.parse(localStorage.getItem('coach.draft'))"); w = await a.ev("Object.keys(window.__D().workouts)")
    yield 'loggen peker ikke på en slettet økt', not d.get('editId') or d['editId'] in w

async def nyhet_en_gang(a):
    """«Nytt i Coach» venter til appen er i ro, og er sett også når arket dras ned."""
    await a.start(init="window.__STUBOPT={echo:1};"); await a.tap('#btnSettings', 900)
    await a.ev("window.__remote('meta','notice',{id:'n1',title:'Nytt',text:'x',items:[]})"); await a.w(3500)
    yield 'kommer ikke oppå en åpen side', await a.ark() is None
    if await a.ark() is None: await a.tap('.pgback', 300); await a.w(6000)
    yield 'vises', await a.ark() == 'Nytt i Coach'
    c = await a.c.new_cdp_session(a.pg); y = await a.ev("document.querySelector('.sheet').getBoundingClientRect().top+20")
    await c.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': 190, 'y': y}]})
    for i in range(12): await c.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': 190, 'y': y + 25 * i}]}); await a.w(16)
    await c.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await a.w(1200)
    yield 'dratt ned = sett', await a.ark() is None and await a.ev("!!window.__D().meta.notice.seen")

async def datovelger(a):
    """Dobbelttrykk på datofeltet lukker ikke kalenderen; dobbelttrykk på en dag velger én gang."""
    await a.start(); await a.tap('nav.tabs >> text=Trening', 1200); await a.tap('[data-tt="kondisjon"]', 900)
    await a.ev("window.__n=0;document.addEventListener('change',e=>{if(e.target.id==='cd_date')window.__n++},true)")
    await a.dbl('#cd_date', gap=120, ms=600); yield 'kalenderen er åpen', await a.ev("document.querySelectorAll('.dp-bg:not(.out)').length") == 1
    if not await a.ev("document.querySelectorAll('.dp-bg:not(.out)').length"): await a.tap('#cd_date', 600)
    await a.dbl('.dpq:has-text("I går")', gap=60, ms=900); yield 'valgt én gang: %s' % await a.ev('window.__n'), await a.ev('window.__n') == 1
    yield 'lukket', await a.ev("document.querySelectorAll('.dp-bg').length") == 0

async def varsler(a):
    """Valgene for varsler overskrives ikke av standardvalg uten nett, og siste valg vinner på tregt nett."""
    await a.start(init=PUSH, stub=PUSH_DB); await a.ev("window.__push.fail=true"); await a.tap('#btnSettings', 900); await a.tap('#pg_push', 1500)
    yield 'uten svar: ingen brytere, men beskjed', await a.ev("!document.querySelector('#pu_draft')&&!!document.querySelector('#pu_retry')")
    await a.ev("window.__push.fail=false")
    if await a.ev("!!document.querySelector('#pu_retry')"): await a.tap('#pu_retry', 900)
    else: await a.tap('.pgback', 900); await a.tap('#pg_push', 1500)
    yield 'viser lagrede valg', await a.ev("[pu_draft.checked,pu_food.checked,pu_time.value,pu_week.checked].join()") == 'false,true,18:00,false'
    await a.ev("window.__push.lat=[1500,50]"); await a.tap('#pu_draft', 150); await a.tap('#pu_week', 2600)
    r = await a.ev("window.__push.rows.e1"); yield 'siste valg står: %s' % r, r['draft'] is True and r['weekly'] is True

async def slett_data(a):
    """«Slett» (iPhone skriver stor forbokstav) godtas, og reservekopier av økter på telefonen fjernes."""
    await a.start(); await a.ev("localStorage.setItem('coach.draftBackup','[{\"at\":1,\"draft\":{\"exercises\":[]}}]')")
    await a.tap('#btnSettings', 900); await a.tap('#pg_wipe', 900); await a.skriv('#s_wtext', 'Slett'); await a.dbl('#s_wgo', ms=3000)
    d = await a.ev("['days','weights','workouts'].map(c=>Object.keys(window.__D()[c]||{}).length).join()")
    yield 'slettet: %s %s' % (d, await a.meld('#s_wres')), d == '0,0,0' and 'Slettet' in await a.meld('#s_wres')
    yield 'reservekopi borte, profilen beholdt', await a.ev("!localStorage.getItem('coach.draftBackup')") and (await a.prof())['kcalTarget'] == 2400

async def eksport(a):
    """Dobbelttrykk på «Eksporter alt» gir én fil, og det vises at noe skjer på tregt nett."""
    await a.start(treg=700); await a.tap('#btnSettings', 900); await a.dbl('#pg_export', ms=900); t = await a.meld('#toastHost'); await a.w(9000)
    yield 'melding underveis: %r' % t, bool(t); yield 'antall filer: %d' % a.dl, a.dl == 1

async def ny_bruker_samme_telefon(a):
    """Forrige brukers kladder og oppstartssvar følger ikke med til neste bruker på samme telefon."""
    K = "['coach.draftParked','coach.draftBackup','coach.onboarding']"
    await a.start(init="if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('coach.owner','en-annen');%s.forEach(k=>localStorage.setItem(k,'{\"a\":{\"name\":\"Forrige\"}}'))}" % K)
    yield 'ryddet', await a.ev(K + ".every(k=>localStorage.getItem(k)===null)")

async def profil_skrivefeil(a):
    """En åpenbar skrivefeil i vekt eller høyde lagres ikke, og meldingen er på norsk."""
    await a.start(); await a.tap('#btnSettings', 900); await a.tap('#pg_prof', 1200); await a.skriv('#s_w', '8'); await a.tap('.pgsave', 1200)
    yield 'vekt 8 avvist: %s' % (await a.meld('#sf_msg')), (await a.prof())['weightKg'] == 82
    await a.skriv('#s_w', '81,5'); await a.tap('.pgsave', 1200); yield 'vekt 81,5 lagret', (await a.prof())['weightKg'] == 81.5

async def valg_og_mal(a):
    """Alle valg i Innstillinger overlever omlasting og uten nett, og ingen av dem endrer målene."""
    await a.start(); m0 = {k: v for k, v in (await a.prof()).items() if 'Target' in k}
    await a.tap('#btnSettings', 900)
    async def side(rad, *trykk):
        await a.tap(rad, 900)
        for t in trykk: await a.tap(t, 250)
        await a.tap('.page:not(.out) .pgback', 900)
    await side('#pg_theme', '[data-th="gym"]', '[data-th="paper"]', '[data-th="light"]', '[data-th="ocean"]'); await side('#pg_tsize', '[data-ts="storst"]', '[data-ts="stor"]')
    await side('#pg_mode', '[data-mode="mat"]', '[data-mode="begge"]', '[data-mode="trening"]'); await side('#pg_scan', '[data-sm="photo"]'); await side('#pg_xmas', '.pusw:has(#xm_snow)')
    v = "[document.documentElement.dataset.theme,document.documentElement.dataset.tsize,document.documentElement.dataset.mode,localStorage.getItem('coach.scanMode'),JSON.parse(localStorage.getItem('coach.xmas')).snow].join()"
    await a.w(1500); await a.pg.reload(); await a.pg.wait_for_selector('#v-idag .tdhero', timeout=30000); await a.w(2000)
    r = await a.ev(v); yield r, r == 'ocean,stor,trening,photo,false'
    p = await a.prof(); yield 'målene er uendret', {k: p.get(k) for k in m0} == m0 and p['theme'] == 'ocean' and p['appMode'] == 'trening'
    for f in ['idag', 'trening', 'fremgang']: await a.tap('nav.tabs [data-view="%s"]' % f, 600)
    yield 'mat er skjult', await a.ev("document.querySelector('nav.tabs [data-view=matvarer]').getClientRects().length") == 0 and not await a.ev("!!document.querySelector('#v-fremgang [data-calc]')")

async def vekt_alle_bruksmater(a):
    """«+ Registrer vekt» i Fremgang virker i alle bruksmåter, og et dobbelttrykk på Lagre gir én veiing."""
    await a.start()
    for m in ['trening', 'mat', 'begge']:
        await a.tap('#btnSettings', 900); await a.tap('#pg_mode', 900); await a.tap('[data-mode="%s"]' % m, 900); await a.tap('.page:not(.out) .pgback', 700); await a.tap('.pgback', 900)
        for f in ['idag', 'fremgang']: await a.tap('nav.tabs [data-view="%s"]' % f, 900)
        await a.tap('#v-fremgang #pg_addw', 900); ok = await a.ark() == 'Registrer vekt'; yield m, ok
        if ok and m != 'begge': await a.tap('#sheetClose', 600)
    if ok:
        n = await a.ev("Object.keys(window.__D().weights).length"); await a.tap('#sheetBg .onstep[data-d="0.1"]', 200); await a.dbl('#ws_go', ms=1500)
        yield 'én ny veiing, målene uendret', await a.ev("Object.keys(window.__D().weights).length") == n + 1 and (await a.prof())['kcalTarget'] == 2400

async def dobbelttrykk_sider(a):
    """Dobbelttrykk på en rad i Innstillinger endrer ingenting på siden som åpnes, og dobbelttrykk på Tilbake går ett steg."""
    await a.start(); v = "[document.documentElement.dataset.theme||'',document.documentElement.dataset.tsize||'',document.documentElement.dataset.mode,localStorage.getItem('coach.scanMode'),localStorage.getItem('coach.xmas')].join()"
    v0 = await a.ev(v)
    for rad in ['pg_goals', 'pg_theme', 'pg_mode', 'pg_tsize', 'pg_xmas', 'pg_scan']:
        await a.tap('#btnSettings', 900); await a.dbl('#' + rad, gap=110, ms=1200)
        yield rad, await a.ev(v) == v0 and await a.ev("document.querySelectorAll('#pageHost .page:not(.out)').length==2&&!document.querySelector('.kp')")
        if await a.ev("!!document.querySelector('.kp')"): await a.pg.keyboard.press('Escape'); await a.w(400)
        await a.dbl('.page:not(.out) .pgback', ms=900)
        n = await a.ev("document.querySelectorAll('#pageHost .page:not(.out)').length")
        if rad == 'pg_goals': yield 'Tilbake går ett steg', n == 1
        if n: await a.tap('.page:not(.out) .pgback', 900)
        v0 = await a.ev(v)

TESTER = [dobbelttrykk_sider, vekt_alle_bruksmater, kalkulator_treg, innstillinger_folger_kalkulator, oppstart_liten, oppstart_dobbel, slett_okt_synlig, slett_okt_under_endring, nyhet_en_gang, datovelger, varsler, slett_data, eksport, ny_bruker_samme_telefon, profil_skrivefeil, valg_og_mal]
async def main():
    galt = 0
    async with async_playwright() as p:
        for t in TESTER:
            if len(sys.argv) > 1 and t.__name__ not in sys.argv[1:]: continue
            a = App(p); print(t.__name__, flush=True)
            try:
                async for navn, ok in t(a):
                    galt += not ok; print('  ', 'ok  ' if ok else 'FEIL', navn, flush=True)
            except Exception as e: galt += 1; print('   FEIL stoppet:', str(e).split('\n')[0], flush=True)
            if a.feil: galt += 1; print('   FEIL JS:', a.feil[:2])
            await a.b.close()
    print('feil i alt:', galt); sys.exit(1 if galt else 0)
if __name__ == '__main__': asyncio.run(main())
