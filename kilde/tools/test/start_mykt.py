"""Myk start: intro, innlogging, bytte av skjema, omlasting og iPhone-skallet filmes bilde for bilde, og ingen nabobilder får være for ulike.
Krever mk.py --siste 0 og en testserver (PORT eller URL). Skriver bildeark til ut/start-*.jpg.   python3 start_mykt.py [test …]"""
import datetime as dt, sys
from playwright.sync_api import sync_playwright
from common import URL, launch_args, out
from film import film, maal, ark, bilde
from tilgjengelig import UTLOGGET
GRENSE = 14      # største snittforskjell mellom to bilder med 25 ms mellomrom (før: 75 i lyse design)
SKIFTE = 38      # når hele flaten går fra mørk til lys på 450 ms (oppstartsskjermen eller nytt design fra profilen)
INNLOGG = """;(function(){var L=[],o=window.supabase.createClient;window.supabase.createClient=function(){var c=o.apply(this,arguments);c.auth.onAuthStateChange=function(f){L.push(f)};
c.auth.signInWithPassword=function(p){if(p.password==='feil')return Promise.resolve({error:{message:'Invalid login'}});var s={user:{id:'u1',email:'t@example.com'},refresh_token:'x',expires_at:4e9};c.auth.getSession=function(){return Promise.resolve({data:{session:s}})};return Promise.resolve({data:{},error:null}).then(function(r){L.forEach(function(f){f('SIGNED_IN',s)});return r})};
c.auth.signOut=function(){L.forEach(function(f){f('SIGNED_OUT',null)});return Promise.resolve({})};return c}})();"""
SKALL = "window.Capacitor={isNativePlatform:function(){return true},addListener:function(){return {remove:function(){}}},nativePromise:function(){return Promise.resolve({})}};"
F = []
def ok(v, t): print('  ok  ' if v else '  FEIL', t, flush=True); v or F.append(t)
def start(b, tema, ut=False, init='', fix=''):
    c = b.new_context(viewport={'width': 393, 'height': 852}, is_mobile=True, has_touch=True, locale='nb-NO', timezone_id='Europe/Oslo')
    c.add_init_script("for(const y of [2026,2027])localStorage.setItem('coach.xmasHello.'+y,'1');localStorage.setItem('coach.xmas',JSON.stringify({on:false}));localStorage.setItem('pt.view','idag');" + ("if(localStorage.getItem('coach.theme')===null)localStorage.setItem('coach.theme','%s');" % tema if tema is not None else '') + init)
    pg = c.new_page(); pg.on('pageerror', lambda e: ok(False, 'JS-feil: ' + str(e)[:200]))
    def stub(r): x = r.fetch(); r.fulfill(response=x, body=x.text() + (UTLOGGET if ut else '') + INNLOGG)
    def data(r): x = r.fetch(); r.fulfill(response=x, body=x.text() + fix)
    pg.route('**/stub.js', stub); pg.route('**/fix.js', data)
    t = dt.datetime.now(); pg.clock.install(time=t); pg.clock.pause_at(t + dt.timedelta(seconds=1)); pg.goto(URL); return pg
def mykt(navn, f, grense=GRENSE):
    m = max(maal(f), key=lambda x: x[1]); ark(f, out('start-%s.jpg' % navn), 2); ok(m[1] <= grense, '%s: største hopp %.1f ved %d ms (grense %d)' % (navn, m[1], m[0], grense))
def trykk(pg, q): pg.evaluate("q=>document.querySelector(q).click()", q)

# Med bildet fra før trykket: et brått bytte ligger ellers før det første bildet.
def trykkfilm(pg, q, ms): f = bilde(pg); trykk(pg, q); return [(-25, f)] + film(pg, ms)

def intro(b, tema, n):
    pg = start(b, tema); f = film(pg, 1800); mykt('intro-' + n, f)
    ok(max(abs(x - y) for x, y in zip(f[0][1].getpixel((5, 420)), f[-1][1].getpixel((5, 420)))) <= 8, 'designets egen bakgrunn fra første bilde')
    ok(pg.evaluate("!document.querySelector('.splash,.fly')&&!!document.querySelector('#v-idag .datenav')"), 'introen er borte og I dag er tegnet'); pg.context.close()
    pg = start(b, tema); film(pg, 1500, 50, False); pg.touchscreen.tap(355, 820); pg.clock.run_for(400)
    ok(pg.evaluate("document.querySelector('#tabs [aria-current]').dataset.view") == 'fremgang', 'appen kan brukes etter 1,5 s, som før'); pg.context.close()
def innlogging(b, tema, n):
    pg = start(b, tema, ut=True); mykt('til-innlogging-' + n, film(pg, 1800)); pg.fill('#authEmail', 'a@b.no'); pg.fill('#authPw', 'feil'); film(pg, 300, 50, False)
    mykt('feil-passord-' + n, trykkfilm(pg, '#authForm button[type=submit]', 350)); mykt('lag-bruker-' + n, trykkfilm(pg, '#authSwitch', 350)); mykt('logg-inn-' + n, trykkfilm(pg, '#authSwitch', 350))
    ok(pg.evaluate("document.querySelectorAll('.gml').length") == 0 and pg.input_value('#authEmail') == 'a@b.no', 'kopiene er ryddet, og e-posten står')
    trykk(pg, '#authSwitch'); film(pg, 75, 25, False); trykk(pg, '#authSwitch'); film(pg, 400, 50, False); ok(pg.evaluate("document.querySelectorAll('.authcard').length") == 1 and pg.is_visible('#authForgot'), 'bytte kan avbrytes midt i')
    pg.fill('#authPw', 'rett'); film(pg, 300, 50, False); mykt('inn-i-appen-' + n, trykkfilm(pg, '#authForm button[type=submit]', 900))
    ok(pg.evaluate("!document.querySelector('.authhost,.fly')&&getComputedStyle(document.querySelector('#root')).opacity==='1'"), 'innloggingen er borte'); pg.context.close()
def omlasting(b, tema, n):
    pg = start(b, tema); film(pg, 2200, 50, False); trykk(pg, '#btnSettings'); film(pg, 600, 50, False); mykt('ut-' + n, trykkfilm(pg, '#pg_reload', 150)); pg.clock.run_for(100); pg.wait_for_timeout(1500)
    f = film(pg, 700); mykt('lastet-' + n, f); ok(pg.evaluate("!!document.querySelector('#v-idag .datenav')&&!document.documentElement.classList.contains('oppst')"), 'appen er tilbake etter «Oppdater»'); pg.context.close()
def skall(b, tema, n):
    pg = start(b, tema, init=SKALL); f = film(pg, 1100); mykt('iphone-' + n, f, SKIFTE); ok(max(f[0][1].getpixel((5, 5))) < 26, 'starter på oppstartsskjermens farge'); pg.context.close()
def nytt_design(b, tema, n):
    if tema: return
    pg = start(b, None, ut=True, fix=";window.__FIX.meta.profile.theme='paper';"); film(pg, 1800, 50, False); pg.fill('#authEmail', 'a@b.no'); pg.fill('#authPw', 'rett'); film(pg, 300, 50, False)
    mykt('nytt-design', trykkfilm(pg, '#authForm button[type=submit]', 900), SKIFTE); ok(pg.evaluate("document.documentElement.dataset.theme") == 'paper', 'designet fra profilen er på'); pg.context.close()
def tregt(b, tema, n):
    pg = start(b, tema, init="localStorage.setItem('__lat','3500');"); f = film(pg, 4400); mykt('tregt-nett-' + n, f)
    pg.context.close(); pg = start(b, tema, init="localStorage.setItem('__lat','60000');"); film(pg, 3100, 50, False); ok(pg.evaluate("!document.querySelector('.splash')&&getComputedStyle(document.querySelector('#tabs')).opacity==='1'&&!document.documentElement.classList.contains('oppst')"), 'uten svar fra nettet åpnes appen likevel innen 3 s'); pg.context.close()
def ro(b, tema, n):
    pg = b.new_context(viewport={'width': 393, 'height': 852}, reduced_motion='reduce', locale='nb-NO').new_page(); pg.goto(URL); pg.wait_for_selector('#v-idag .datenav')
    ok(pg.evaluate("!document.querySelector('.splash,.fly')"), 'redusert bevegelse: ingen intro og ingen logo som flyr'); pg.wait_for_timeout(900); ok(pg.evaluate("getComputedStyle(document.querySelector('#root')).opacity") == '1', 'appen er synlig'); pg.context.close()
ALLE = [intro, innlogging, omlasting, skall, nytt_design, tregt, ro]
if __name__ == '__main__':
    valgt = [t for t in ALLE if not sys.argv[1:] or t.__name__ in sys.argv[1:]]
    with sync_playwright() as p:
        b = p.chromium.launch(**launch_args())
        for tema in ('', 'paper'):
            for t in valgt:
                print(t.__name__, tema or 'standard')
                try: t(b, tema, tema or 'standard')
                except Exception as e: ok(False, '%s stoppet: %s' % (t.__name__, str(e).split('\n')[0]))
        b.close()
    print('FEIL: %d' % len(F) if F else 'ALT OK'); sys.exit(1 if F else 0)
