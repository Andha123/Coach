"""Samtykke ved ny bruker, Hjelp og kontakt, Kilder og lisenser, eksport og de egne sidene. Krever mk.py --siste 0 og testserveren."""
import os as _os, sys as _sys, json; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import URL, HERE, launch_args, out
from playwright.sync_api import sync_playwright
F = []
def ok(v, t): print('ok  ' if v else 'FEIL', t); v or F.append(t)
UTE = open(_os.path.join(HERE, 'stub.js'), encoding='utf-8').read() + """
(function(){ var c = window.supabase.createClient; window.supabase.createClient = function(){ var s = c.apply(this, arguments);
  s.auth.getSession = function(){ return Promise.resolve({data:{session:null}}); };
  s.auth.signUp = function(o){ window.__signup = o; return Promise.resolve({data:{session:null},error:null}); }; return s; }; })();"""
with sync_playwright() as p:
    b = p.chromium.launch(**launch_args())
    def side(ute=False):
        c = b.new_context(viewport={'width': 393, 'height': 852}, device_scale_factor=2, is_mobile=True, has_touch=True, accept_downloads=True)
        c.add_init_script("localStorage.setItem('coach.xmasHello.'+new Date().getFullYear(),'1');localStorage.setItem('coach.xmas',JSON.stringify({on:false}))")
        g = c.new_page(); g.on('pageerror', lambda e: F.append('JS: ' + str(e)))
        if ute: g.route('**/stub.js', lambda r: r.fulfill(body=UTE, content_type='text/javascript'))
        g.goto(URL); g.wait_for_timeout(2500); return g
    g = side(True); g.locator('#authSwitch').tap(); g.locator('#authEmail').fill('test@example.com'); g.locator('#authPw').fill('bare-en-test'); g.wait_for_timeout(200)
    g.screenshot(path=out('butikk-1samtykke.png')); g.locator('#authForm button[type=submit]').tap(); g.wait_for_timeout(200)
    ok(g.evaluate('!window.__signup') and 'samtykke' in g.locator('#authMsg').inner_text(), 'ingen bruker uten samtykke')
    g.locator('#authPol').tap(); ok('Hva som lagres' in g.locator('#authPolT').inner_text(), 'erklæringen kan leses før man lager bruker'); g.screenshot(path=out('butikk-2erklaering.png')); g.locator('#authPol').tap()
    g.locator('.authok').tap(); g.locator('#authForm button[type=submit]').tap(); g.wait_for_timeout(300)
    s = g.evaluate('window.__signup'); ok(s and s['options']['data'].get('samtykke') and s['options']['data'].get('samtykke_tid'), 'samtykket lagres med dato')
    ok(g.locator('#authOk').count() == 0, 'innlogging spør ikke om samtykke'); g.context.close()
    g = side(); g.locator('#btnSettings').tap(); g.wait_for_timeout(900)
    g.locator('#pg_help').scroll_into_view_if_needed(); g.wait_for_timeout(300); g.screenshot(path=out('butikk-3innst.png'))
    g.locator('#pg_help').tap(); g.wait_for_timeout(800); ok('Slett konto' in g.locator('.page:not(.out) .policy').last.inner_text(), 'Hjelp og kontakt åpnes'); g.screenshot(path=out('butikk-4hjelp.png')); g.locator('.page:not(.out) .pgback').last.tap(); g.wait_for_timeout(800)
    g.locator('#pg_lic').tap(); g.wait_for_timeout(800); g.screenshot(path=out('butikk-5lisenser.png')); g.locator('[data-lictext]').tap(); g.wait_for_selector('.lictext', timeout=5000)
    ok('Open Font License' in g.locator('.lictext').inner_text().title() and g.evaluate("document.querySelector('.lictext').scrollWidth <= document.querySelector('.lictext').clientWidth"), 'lisenstekstene vises i appen'); g.locator('.page:not(.out) .pgback').last.tap(); g.wait_for_timeout(800)
    g.evaluate("window.claude.use('db').then(d => d.doc('meta/diag').set({entries:[{tag:'prove'}]}))"); g.wait_for_timeout(300)
    with g.expect_download() as d: g.locator('#pg_export').tap()
    e = json.load(open(d.value.path(), encoding='utf-8')); ok(e.get('diagnostics') and 'draft' in e and e.get('profile'), 'eksporten har med feilsøking og utkast'); g.context.close()
    for f in ('personvern', 'support', 'lisenser'):
        c = b.new_context(viewport={'width': 393, 'height': 852}, device_scale_factor=2); g = c.new_page(); g.goto(URL.replace('index.html', f + '.html')); t = g.content()
        ok('@@' not in t and g.evaluate('document.documentElement.scrollWidth <= innerWidth') and g.locator('footer a').count() == 3, f + '.html'); g.screenshot(path=out('butikk-6%s.png' % f)); c.close()
    b.close()
print('FEIL:' if F else 'Ingen feil', F); _sys.exit(1 if F else 0)
