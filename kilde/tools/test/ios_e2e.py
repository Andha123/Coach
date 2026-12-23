"""iPhone-appen (src/ios.js) med en falsk window.Capacitor, og at nettutgaven aldri rører broen.
Krever mk.py --siste 0 og testserveren. Swift-koden testes ikke her. ios_e2e.py [test …]"""
import os as _os, sys as _sys, json, re; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import URL, launch_args, out
from playwright.sync_api import sync_playwright

DIST = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', 'dist', 'web', 'index.html')
# Etterligner native-bridge.js (nativePromise, addListener) og oppførselen til pluginene i Capacitor 9.
BRO = """(function(){
  var B = window.__B = { kall: [], L: {}, perm: %(perm)s, etter: 'granted', plan: {}, vekter: %(vekter)s, okt: true, delAvbryt: false, feil: {} };
  function svar(p, m, o) {
    var k = p + '.' + m; if (B.feil[k]) throw Object.assign(new Error('nei'), { code: B.feil[k] });
    if (k === 'LocalNotifications.checkPermissions') return { display: B.perm };
    if (k === 'LocalNotifications.requestPermissions') { B.perm = B.etter; return { display: B.perm }; }
    if (k === 'LocalNotifications.schedule') { o.notifications.forEach(function (n) { if (!(n.schedule.at instanceof Date)) throw new Error('at må være Date'); if (n.schedule.at < Date.now()) throw new Error('i fortiden: vises straks'); B.plan[n.id] = n; }); return {}; }
    if (k === 'LocalNotifications.cancel') { if (!o.notifications.length) throw new Error('tom liste'); o.notifications.forEach(function (n) { delete B.plan[n.id]; }); return {}; }
    if (k === 'LocalNotifications.cancelAll') { B.plan = {}; return {}; }
    if (k === 'CoachHelse.beOmTilgang') return { okt: B.okt };
    if (k === 'CoachHelse.lesVekt') return { vekter: B.vekter.filter(function (v) { return v.tid >= o.fra; }) };
    if (k === 'Filesystem.writeFile') return { uri: 'file:///cache/' + o.path };
    if (k === 'Share.share' && B.delAvbryt) throw new Error('Share canceled');
    return {};
  }
  window.Capacitor = { isNativePlatform: function () { return true; },
    nativePromise: function (p, m, o) { B.kall.push([p + '.' + m, o]); return new Promise(function (r, x) { try { r(svar(p, m, o || {})); } catch (e) { x(e); } }); },
    addListener: function (p, e, f) { B.L[p + '.' + e] = f; return { remove: function () {} }; } };
})();"""
F = []
def ok(v, t): print('  ok  ' if v else '  FEIL', t); v or F.append(t)
UTKAST = """(function(){ if (localStorage.getItem('coach.draft')) return; var n = Date.now(), s = function (d) { return { w: '70', r: '8', done: d }; };
  localStorage.setItem('coach.draft', JSON.stringify({ date: new Date(n - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 10), split: 'Push', title: '', exercises: [{ name: 'Benkpress', sets: [s(true), s(true), s(true), { w: '', r: '' }] }], editId: null, startedAt: n - %d * 60000, lastSetAt: n - 2 * 60000, updatedAt: n, tN: 3, wid: 'w-ios-1' })); })();"""

class App:
    def __init__(s, p, native=True, perm='prompt', vekter='[]', init='', url=URL): s.b = p.chromium.launch(**launch_args()); s.start(native, perm, vekter, init, url)
    def start(s, native, perm, vekter, init, url):
        s.c = s.b.new_context(viewport={'width': 393, 'height': 852}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='nb-NO', timezone_id='Europe/Oslo')
        s.c.add_init_script("localStorage.setItem('coach.xmasHello.2026','1');" + init)
        if native: s.c.add_init_script(BRO % {'perm': json.dumps(perm), 'vekter': vekter})
        s.g = s.c.new_page(); s.g.on('pageerror', lambda e: F.append('JS-feil: ' + str(e)))
        s.g.goto(url); s.g.wait_for_selector('#v-idag .datenav', timeout=40000, state='attached'); s.w(1800)
    def w(s, ms): s.g.wait_for_timeout(ms)
    def ev(s, x, a=None): return s.g.evaluate(x, a)
    def tap(s, q, ms=700): s.g.locator(q).last.tap(timeout=8000); s.w(ms)
    def kall(s, navn): return [k[1] for k in s.ev('__B.kall') if k[0] == navn]
    def plan(s): return {int(k): v for k, v in s.ev("Object.fromEntries(Object.entries(__B.plan).map(([k,n])=>[k,{title:n.title,body:n.body,at:+n.schedule.at,silent:n.silent,tab:(n.extra||{}).tab}]))").items()}
    def varsler_paa(s): s.tap('#btnSettings', 900); s.tap('#pg_push', 800); s.tap('#pu_on', 900)
    def slutt(s): s.b.close()

def nett(p):
    """Nettutgaven: ingen bro, ingen iPhone-rader, samme rader som før."""
    a = App(p, native=False); a.tap('#btnSettings', 900)
    ok(a.g.locator('#pg_health').count() == 0 and a.g.locator('#pg_reload').count() == 1 and a.g.locator('#pg_garmin').count() == 0, 'nett: «Oppdater appen» er der, «Garmin» (ikke koblet til) og «Apple Helse» er ikke')
    ok(a.ev("!document.documentElement.classList.contains('native') && !window.coachShareFile && !window.coachOnUrl"), 'nett: broen er ikke satt opp')
    a.tap('#pg_push', 800); ok(a.g.locator('#pu_rest').count() == 0 and 'Varslene lages på telefonen' not in a.ev("document.querySelector('#pageHost').textContent"), 'nett: vanlig varselside'); a.slutt()

def varsler(p):
    """Tillatelse spørres først når brukeren slår på; planen er riktig og følger mat, bruksmåte og av-knappen."""
    a = App(p); ok(not a.kall('LocalNotifications.requestPermissions') and not a.kall('LocalNotifications.schedule'), 'ingen spørsmål ved oppstart')
    a.tap('#btnSettings', 900); ok('Av' in a.g.locator('#pg_push').inner_text(), 'raden viser Av'); ok(a.g.locator('#pg_reload').count() == 0 and a.g.locator('#pg_garmin').count() == 0, '«Oppdater appen» og «Garmin» er skjult i iPhone-appen')
    a.g.locator('#pg_health').scroll_into_view_if_needed(); a.w(300); a.g.screenshot(path=out('ios-innstillinger.png'))
    a.tap('#pg_push', 800); a.g.screenshot(path=out('ios-varsler-av.png')); a.tap('#pu_on', 900); a.g.screenshot(path=out('ios-varsler-paa.png'))
    P = a.plan(); ok({120, 121, 122, 123} <= set(P) and {111, 112, 113, 114, 115, 116} <= set(P), 'mat og uke er planlagt %s' % sorted(P))
    ok(a.ev("Object.values(__B.plan).filter(n=>n.id>=120).every(n=>n.schedule.at.getDay()===0&&n.schedule.at.getHours()===19)"), 'ukesoppsummering søndag kl. 19')
    ok(a.ev("Object.values(__B.plan).filter(n=>n.id>=110&&n.id<117).every(n=>n.schedule.at.getHours()===20)") and all(x['silent'] for x in P.values()), 'mat kl. 20, ingen banner mens appen er åpen')
    ok(re.search(r'\d+ økt(er)? og mat logget \d av 7 dager', P[120]['body']), 'uka: ' + P[120]['body'])
    ok(110 not in P, 'mat er logget i dag, så i dag får ingen påminnelse')
    a.ev("const t=document.querySelector('#pu_time');t.value='21:15';t.dispatchEvent(new Event('change',{bubbles:true}))"); a.w(300)
    ok(a.ev("__B.plan[111].schedule.at.getHours()*60+__B.plan[111].schedule.at.getMinutes()") == 1275, 'nytt klokkeslett flytter planen')
    a.ev("document.querySelector('#pu_food').click()"); a.w(400); ok(not any(110 <= i < 117 for i in a.plan()), 'mat av fjerner matvarslene')
    n = len(a.ev('__B.kall')); a.ev("window.dispatchEvent(new Event('resize'))"); a.w(900); ok(len([1 for k in a.ev('__B.kall')[n:] if k[0].endswith('schedule')]) == 0, 'uendret plan sendes ikke på nytt')
    a.tap('#pu_test', 300); ok(130 in a.plan() and not a.plan()[130]['silent'], 'testvarsel vises også når appen er åpen')
    a.tap('#pu_off', 600); ok(a.plan() == {} and a.g.locator('#pu_on').count() == 1, 'av fjerner alt'); a.slutt()

def nektet(p):
    a = App(p); a.ev("__B.etter='denied'"); a.varsler_paa(); a.g.screenshot(path=out('ios-varsler-nektet.png'))
    ok(a.g.locator('a[href="app-settings:"]').count() == 1 and not a.kall('LocalNotifications.schedule'), 'nei gir vei til Innstillinger, ingenting planlegges'); a.slutt()

def hvile(p):
    """Hviletimeren og ulagret økt: planlegges når settet hukes av, flyttes med +15 og fjernes når hvilen avsluttes og økta lagres."""
    a = App(p, perm='granted', init=UTKAST % 40 + "localStorage.setItem('coach.lv',JSON.stringify({on:true,rest:true,draft:true,food:null,weekly:false}));localStorage.setItem('coach.hk',JSON.stringify({okt:true}));")
    P = a.plan(); ok(set(P) == {102} and abs(P[102]['at'] - a.ev('Date.now()') - 33 * 60000) < 60000, 'ulagret økt 35 min etter siste sett: %s' % P)
    a.ev("document.querySelector('nav.tabs [data-view=trening]').click()"); a.w(900)
    a.ev("[...document.querySelectorAll('.logger [data-lg=setdone]')].pop().click()"); a.w(900)
    P = a.plan(); t = a.ev("JSON.parse(localStorage.getItem('coach.draft')).restUntil"); ok(101 in P and abs(P[101]['at'] - t) < 1100, 'hvilen er planlagt til timeren går ut')
    a.tap('[data-lg="rest+"]', 900); ok(a.plan()[101]['at'] - P[101]['at'] >= 14000, '+15 flytter varselet')
    a.ev("window.__h=document.hidden;Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'hidden'});document.dispatchEvent(new Event('visibilitychange'))"); a.w(100); ok(101 in a.plan(), 'ligger der når appen legges bort')
    a.ev("delete document.visibilityState;document.dispatchEvent(new Event('visibilitychange'))"); a.w(300); ok(a.kall('LocalNotifications.removeDeliveredNotificationsById')[-1] == {'ids': [101]}, 'gammelt hvilevarsel ryddes når appen åpnes')
    a.tap('[data-lg="restx"]', 900); ok(101 not in a.plan(), 'avsluttet hvile fjerner varselet')
    a.ev("document.querySelector('.logger [data-lg=save]').click()"); a.w(2500)
    ok(102 not in a.plan(), 'lagret økt fjerner «ulagret økt»')
    k = a.kall('CoachHelse.skrivOkt'); w = a.ev("(window.__D().workouts||{})['w-ios-1']")
    ok(len(k) == 1 and k[0]['id'] == 'w-ios-1' and 0 < k[0]['slutt'] - k[0]['start'] <= w['durationMin'] * 60000, 'økta er skrevet til Helse én gang med ekte tid %s' % k)
    a.slutt()

def etterlogget(p):
    """Økt skrevet inn på sekunder (logget i ettertid) har ingen sann tid og skal ikke til Helse."""
    a = App(p, init=UTKAST % 2 + "localStorage.setItem('coach.hk',JSON.stringify({okt:true}));"); a.ev("document.querySelector('nav.tabs [data-view=trening]').click()"); a.w(900)
    a.ev("document.querySelector('.logger [data-lg=save]').click()"); a.w(2500); ok(a.ev("!!(window.__D().workouts||{})['w-ios-1']") and not a.kall('CoachHelse.skrivOkt'), 'økt uten sann tid lagres i Coach, ikke i Helse'); a.slutt()

def helse(p):
    vekter = "(function(){var d=864e5,n=Date.now();return [{kg:80.44,tid:n-3*d-6e4},{kg:80.12,tid:n-3*d},{kg:79.9,tid:n-d},{kg:900,tid:n-2*d}]})()"
    a = App(p, vekter=vekter); for0 = a.ev("[JSON.stringify(window.__D().weights),window.__D().meta.profile.kcalTarget,window.__D().meta.profile.proteinTarget]")
    ok(not [k for k in a.ev('__B.kall') if k[0].startswith('CoachHelse')], 'Helse røres ikke før brukeren slår det på')
    a.tap('#btnSettings', 900); a.tap('#pg_health', 900); a.g.screenshot(path=out('ios-helse.png'))
    a.ev("document.querySelector('#hk_vekt').click()"); a.w(1500)
    W = a.ev("window.__D().weights"); nye = {k: v for k, v in W.items() if v['source'] == 'helse'}
    ok(sorted(v['kg'] for v in nye.values()) == [79.9, 80.1], 'siste vekt per dag, ugyldig hoppet over: %s' % nye); ok(all(W[k] == v for k, v in json.loads(for0[0]).items()), 'egne veiinger er urørt')
    ok('Hentet 2 vekter' in a.g.locator('#hk_msg').inner_text(), a.g.locator('#hk_msg').inner_text()); a.g.screenshot(path=out('ios-helse-paa.png'))
    ok(a.ev("[window.__D().meta.profile.kcalTarget,window.__D().meta.profile.proteinTarget]") == for0[1:], 'målene er ikke endret')
    ok(a.kall('CoachHelse.beOmTilgang') == [{'vekt': True, 'okt': False}], 'spør bare om det som slås på')
    a.ev("__B.okt=false;document.querySelector('#hk_okt').click()"); a.w(500); ok(not a.ev("document.querySelector('#hk_okt').checked") and not a.ev("JSON.parse(localStorage['coach.hk']).okt"), 'nei i Helse: bryteren går av igjen')
    a.ev("document.querySelector('#hk_vekt').click()"); a.w(300); ok(a.ev("JSON.parse(localStorage['coach.hk']).vekt") is False, 'av er av'); a.slutt()

def deling(p):
    a = App(p); a.tap('#btnSettings', 900); a.g.locator('#pg_export').scroll_into_view_if_needed(); a.tap('#pg_export', 1500)
    k = a.kall('Filesystem.writeFile'); ok(len(k) == 1 and k[0]['directory'] == 'CACHE' and k[0]['path'].endswith('.json'), 'eksport skrives til midlertidig fil')
    ok(a.ev("JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(__B.kall.find(k=>k[0]==='Filesystem.writeFile')[1].data),c=>c.charCodeAt(0)))).app") == 'Coach', 'filen er hel')
    ok(a.kall('Share.share')[0]['files'][0].startswith('file:///cache/coach-eksport') and len(a.kall('Filesystem.deleteFile')) == 1, 'deles og slettes etterpå')
    a.ev("__B.delAvbryt=true"); a.w(1200); a.ev("document.querySelector('.toast')&&document.querySelector('.toast').remove()"); a.tap('#pg_export', 1500); t = a.ev("document.body.innerText"); ok('feilet' not in t and 'Eksport lagret' not in t, 'avbrutt deling: verken feil eller «lagret»'); ok(len(a.kall('Filesystem.deleteFile')) == 2, 'filen slettes også når delingen avbrytes')
    a.ev("__B.delAvbryt=false"); a.w(1200); a.tap('#pg_delacct', 900)
    for feil, navn in (('Share.share', 'deling'), ('Filesystem.writeFile', 'lagring av filen')):
        n = len(a.kall('Share.share')); a.ev("k=>{__B.feil={[k]:'X'}}", feil); a.tap('#s_dexp', 700); ok('Eksport feilet' in a.ev("document.body.innerText"), 'Slett konto: feil i %s vises' % navn); a.w(1500)
    ok(len(a.kall('Share.share')) == n, 'uten fil åpnes ikke delingsarket')
    a.ev("__B.feil={}"); a.tap('#s_dexp', 700); ok('Eksport lagret' in a.ev("document.body.innerText") and len(a.kall('Share.share')) == n + 1, 'Slett konto: eksporten kommer i delingsarket'); a.slutt()

def lenker(p):
    a = App(p)
    ok(a.kall('SystemBars.setStyle')[0] == {'style': 'DARK'}, 'lys skrift i statuslinjen på mørkt design')
    a.tap('#btnSettings', 900); a.tap('#pg_theme', 900); a.ev("document.querySelector('[data-th=paper]').click()"); a.w(700); ok(a.kall('SystemBars.setStyle')[-1] == {'style': 'LIGHT'}, 'mørk skrift på lyst design')
    a.ev("(()=>{const x=document.createElement('a');x.href='https://pubmed.ncbi.nlm.nih.gov/15883556/';x.target='_blank';x.innerHTML='<b>k</b>';document.body.append(x);x.firstChild.click()})()"); a.w(200)
    ok(a.kall('Browser.open') == [{'url': 'https://pubmed.ncbi.nlm.nih.gov/15883556/'}] and len(a.c.pages) == 1, 'nettside åpnes i Safari-visningen')
    def url(u): a.ev("u=>__B.L['App.appUrlOpen']({url:u})", u); a.w(1100)
    url('no.andha.coach://trening'); ok(a.ev("!document.querySelector('#v-trening').hidden && !document.querySelector('#pageHost .page') && !document.documentElement.classList.contains('pg-open')"), 'hurtigvalg «Start økt» lukker sider og åpner Trening')
    a.ev("__B.L['LocalNotifications.localNotificationActionPerformed']({actionId:'tap',notification:{extra:{tab:'fremgang'}}})"); a.w(900); ok(a.ev("!document.querySelector('#v-fremgang').hidden"), 'trykk på ukesvarselet åpner Fremgang')
    url('no.andha.coach://skann'); ok(a.ev("!document.querySelector('#v-idag').hidden") and (a.g.locator('.scanner').count() == 1 or a.g.locator('#cam_code').count() == 1 or a.g.locator('input[type=file][capture]').count() >= 1), 'hurtigvalg «Skann strekkode» åpner skanneren')
    url('no.andha.coach://noe-annet'); url('https://ond.example/#trening'); ok(a.ev("!document.querySelector('#v-idag').hidden"), 'ukjente lenker gjør ingenting'); a.slutt()

def innlogging(p):
    """Ekte Supabase-bibliotek, falskt nett: bekreftelse og nytt passord kommer tilbake til appen (PKCE)."""
    html = open(DIST, encoding='utf-8').read(); api = json.loads(re.search(r'COACH_CONFIG = (\{.*?\})', html).group(1))['url']; bruker = {'id': '00000000-0000-4000-8000-000000000001', 'email': 'test@example.com', 'aud': 'authenticated', 'app_metadata': {}, 'user_metadata': {}, 'created_at': '2026-01-01T00:00:00Z'}
    for native in (True, False):
        b = p.chromium.launch(**launch_args()); c = b.new_context(viewport={'width': 393, 'height': 852}, is_mobile=True, has_touch=True, service_workers='block'); sett = []
        if native: c.add_init_script(BRO % {'perm': '"prompt"', 'vekter': '[]'})
        def nett_svar(r):
            u, d = r.request.url, r.request.post_data or ''; sett.append((u, d)); h = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*'}
            if r.request.method == 'OPTIONS': return r.fulfill(status=200, headers=h)
            if 'grant_type=pkce' in u: 
                if 'god' not in d: return r.fulfill(status=400, headers=h, json={'error_code': 'flow_state_expired', 'msg': 'utløpt'})
                return r.fulfill(status=200, headers=h, json={'access_token': 'a.eyJzdWIiOiJ4IiwiZXhwIjo0MTAyNDQ0ODAwfQ.c', 'refresh_token': 'r', 'token_type': 'bearer', 'expires_in': 3600, 'expires_at': 4102444800, 'user': bruker})
            return r.fulfill(status=200, headers=h, json={} if '/auth/' in u else [])
        c.route(api + '/**', nett_svar); c.route('**/index.html', lambda r: r.fulfill(status=200, content_type='text/html', body=html))
        g = c.new_page(); g.goto(URL); g.wait_for_selector('#authForgot', timeout=20000); g.fill('#authEmail', 'test@example.com'); g.tap('#authForgot'); g.wait_for_timeout(900)
        rec = [x for x in sett if '/recover' in x[0]][0]
        if not native:
            ok('redirect_to=http%3A%2F%2Flocalhost' in rec[0] and 'code_challenge":"' not in rec[1], 'nett: lenken går til nettsiden som før'); b.close(); continue
        ok('redirect_to=no.andha.coach%3A%2F%2Finnlogging' in rec[0] and 'code_challenge":"' in rec[1], 'iPhone: lenken går til appen, med PKCE')
        g.evaluate("__B.L['App.appUrlOpen']({url:'no.andha.coach://innlogging?code=daarlig'})"); g.wait_for_timeout(900); ok('Lenken er brukt' in g.locator('#authMsg').inner_text(), 'gammel lenke gir forklaring')
        g.fill('#authEmail', 'test@example.com'); g.tap('#authForgot'); g.wait_for_timeout(900)
        g.evaluate("__B.L['App.appUrlOpen']({url:'no.andha.coach://innlogging?code=god'})"); g.wait_for_timeout(1200); ok('Nytt passord' in g.locator('.authcard h1').inner_text(), 'god lenke åpner «Nytt passord»'); g.screenshot(path=out('ios-nytt-passord.png')); b.close()

def utlogging(p):
    a = App(p, perm='granted', init="if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('coach.lv',JSON.stringify({on:true,food:'20:00',weekly:true}));localStorage.setItem('coach.hk',JSON.stringify({okt:false}))}")
    ok(len(a.plan()) > 5, 'planlagt'); a.ev("window.coachWipeLocal()"); a.w(900); ok(a.plan() == {} and a.ev("localStorage['coach.lv']===undefined&&localStorage['coach.hk']===undefined"), 'utlogging fjerner varsler og valg'); a.slutt()

if __name__ == '__main__':
    T = [nett, varsler, nektet, hvile, etterlogget, helse, deling, lenker, innlogging, utlogging]; valgt = _sys.argv[1:]
    with sync_playwright() as p:
        for t in T:
            if valgt and t.__name__ not in valgt: continue
            print(t.__name__)
            try: t(p)
            except Exception as e: F.append(t.__name__ + ': ' + str(e)[:400]); print('  FEIL', str(e)[:400])
    print('FEIL: %s' % F if F else 'Ingen feil'); _sys.exit(1 if F else 0)
