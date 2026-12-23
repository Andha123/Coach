"""Lager App Store-skjermbildene (1320 × 2868, 6,9") fra det ferdige bygget med syntetiske data fra demodata.js.

  cd kilde && node build.js && python3 appstore/skjermbilder.py            alle bildene
  python3 appstore/skjermbilder.py 1 4                                     bare noen av dem
  python3 appstore/skjermbilder.py --sprak en                              engelske overskrifter (appen er norsk)

Bildene legges i appstore/skjermbilder/<språk>/. Skriptet starter sin egen server og nettleser og lukker dem etterpå.
Datoen i bildene er fast (DATO), og julepynten er av, så bildene passer hele året. Kjøres det på Mac, brukes Apples egen
skrift; ellers Inter hvis den er installert. Krever playwright og pillow (se tools/test/README.md)."""
import functools, http.server, json, os, re, shutil, subprocess, sys, tempfile, threading
HER = os.path.dirname(os.path.abspath(__file__)); KILDE = os.path.dirname(HER); DIST = os.path.join(KILDE, 'dist', 'web')
sys.path.insert(0, os.path.join(KILDE, 'tools', 'test'))
from common import launch_args
from playwright.sync_api import sync_playwright
from PIL import Image

DATO = '2027-02-10'                      # onsdag
B, H, TOPP = 440, 956, 54                # iPhone 6,9" i punkter, og høyden på statuslinjen
SPRAK = 'en' if '--sprak' in sys.argv and sys.argv[sys.argv.index('--sprak') + 1] == 'en' else 'no'
BARE = {int(x) for x in sys.argv[1:] if x.isdigit()}
UT = os.path.join(HER, 'skjermbilder', {'no': 'no', 'en': 'en-US'}[SPRAK])

def fane(g, navn): g.locator('nav.tabs button', has_text=navn).tap(); g.wait_for_timeout(900)
def idag(g): pass
def trening(g):
    fane(g, 'Trening'); g.locator('[data-snar=prog]').tap(); g.wait_for_timeout(900); g.locator('[data-prog]').nth(3).tap(); g.wait_for_timeout(1500)
    g.locator('#pr_velg').tap(); g.wait_for_selector('[data-dag]', timeout=15000); g.wait_for_timeout(1200)
    for _ in range(2): g.locator('.page:not(.out) .pgback').last.tap(); g.wait_for_timeout(900)
    g.locator('#v-trening [data-pk=start]').tap(); g.wait_for_selector('.tn', timeout=15000); g.wait_for_timeout(3000)
def bibliotek(g): fane(g, 'Trening'); g.locator('[data-snar=ovelser]').tap(); g.wait_for_selector('.lbgrid', timeout=15000); g.evaluate("document.querySelector('.lbkart [data-m=CHEST]').click()"); g.wait_for_timeout(3000)
def ovelse(g): bibliotek(g); g.locator('.lbk').first.tap(); g.wait_for_timeout(3000)
def fremgang(g): fane(g, 'Fremgang'); g.wait_for_timeout(2500)
def muskler(g):
    fremgang(g); g.locator('#v-fremgang button', has_text=re.compile('^Måned$')).first.tap(); g.wait_for_timeout(1500)
    # Rull så muskelkartet kommer midt på skjermen
    g.get_by_text('Musklene dine').first.evaluate("e => { let p = e; while (p && !(p.scrollHeight > p.clientHeight + 40 && /auto|scroll/.test(getComputedStyle(p).overflowY))) p = p.parentElement; p.scrollTop += e.getBoundingClientRect().top + 190; }"); g.wait_for_timeout(2500)
def programmer(g): fane(g, 'Trening'); g.locator('[data-snar=prog]').tap(); g.wait_for_timeout(2500)
def matvarer(g): fane(g, 'Matvarer'); g.wait_for_timeout(1200)
def innstillinger(g): g.locator('#btnSettings').tap(); g.wait_for_timeout(1200)

# (filnavn, norsk overskrift, engelsk overskrift, hva som gjøres i appen)
BILDER = [
    ('idag', 'Se hva du har igjen i dag', 'See what you have left today', idag),
    ('tren-na', 'Ett sett om gangen', 'One set at a time', trening),
    ('ovelse', 'Se hvordan øvelsen gjøres', 'See how it is done', ovelse),
    ('fremgang', 'Følg fremgangen', 'Follow your progress', fremgang),
    ('muskler', 'Se hvilke muskler du trener', 'See what you train', muskler),
    ('bibliotek', '663 øvelser i 3D', '663 exercises in 3D', bibliotek),
    ('programmer', 'Velg et ferdig program', 'Pick a ready-made plan', programmer),
    ('matvarer', 'Finn maten din raskt', 'Find your food fast', matvarer),
]

def lag_side(mappe):
    """Testside i en egen midlertidig mappe: bygget + falsk Supabase + eksempeldata (samme oppskrift som tools/test/mk.py)."""
    s = open(os.path.join(DIST, 'index.html'), encoding='utf-8').read(); tag = '<div id="root"></div>'
    s = s.replace(tag, tag + '\n<script src="fix.js"></script>\n<script src="stub.js"></script>', 1)
    s, n = re.subn(r'<script src="lib/supabase\.js"[^>]*></script>', '', s); assert n == 1, 'fant ikke Supabase-skriptet'
    open(os.path.join(mappe, 'index.html'), 'w', encoding='utf-8').write(s)
    data = subprocess.run(['node', os.path.join(HER, 'demodata.js'), '--json', '--dato', DATO], capture_output=True, text=True, check=True).stdout
    open(os.path.join(mappe, 'fix.js'), 'w', encoding='utf-8').write('window.__FIX=' + data + ';')
    shutil.copy(os.path.join(KILDE, 'tools', 'test', 'stub.js'), mappe)
    for f in ('lib', 'fonts'): os.symlink(os.path.join(DIST, f), os.path.join(mappe, f))
    for f in ('version.json', 'icon-192.png', 'tredjepart.txt'):
        if os.path.exists(os.path.join(DIST, f)): shutil.copy(os.path.join(DIST, f), mappe)
    os.symlink(os.path.join(KILDE, '..', 'ex'), os.path.join(mappe, 'ex'))

SKRIFT = "-apple-system, 'SF Pro Display', 'Inter', 'Inter Variable', system-ui, sans-serif"
PLAKAT = """<!doctype html><meta charset=utf-8><style>*{box-sizing:border-box;margin:0}
body{width:440px;height:956px;overflow:hidden;background:radial-gradient(85%% 42%% at 50%% 4%%,#5a3315 0,#2a1a10 52%%,transparent 100%%),#120e0b;font-family:%s;color:#fbf1e6;text-align:center;-webkit-font-smoothing:antialiased}
h1{font-size:43px;line-height:1.06;font-weight:800;letter-spacing:-.035em;height:150px;padding:8px 26px 0;display:grid;place-items:center;text-wrap:balance}
.t{position:absolute;left:32px;top:146px;width:376px;height:817px;border-radius:58px;padding:7px;background:linear-gradient(160deg,#6a5340,#2b211a 30%%,#1b1511 70%%,#584434);box-shadow:0 26px 60px rgba(0,0,0,.6)}
.s{position:relative;width:362px;height:803px;border-radius:51px;overflow:hidden;background:%s}
.s img{position:absolute;left:0;top:44px;width:362px;display:block}
.k{position:absolute;left:0;right:0;top:0;height:44px;padding:15px 30px 0;display:flex;justify-content:space-between;font-size:14px;font-weight:650}
.k svg{height:11px;margin-top:3px}</style>
<h1>%s</h1><div class=t><div class=s><img src="data:image/png;base64,%s"><div class=k><span>17.20</span><svg viewBox="0 0 26 12"><rect x=".5" y=".5" width="22" height="11" rx="3.5" fill="none" stroke="#fbf1e6" stroke-opacity=".5"/><rect x="2" y="2" width="19" height="8" rx="2" fill="#fbf1e6"/><path d="M24 4v4c1-.3 1.6-1.1 1.6-2S25 4.300 24 4z" fill="#fbf1e6" fill-opacity=".6"/></svg></div></div></div>"""

class Stille(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def main():
    import base64, io
    os.makedirs(UT, exist_ok=True); feil = []
    with tempfile.TemporaryDirectory() as mappe:
        lag_side(mappe)
        srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Stille, directory=mappe)); threading.Thread(target=srv.serve_forever, daemon=True).start()
        with sync_playwright() as p:
            a = launch_args(); a['args'] = list(a.get('args') or []) + ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
            b = p.chromium.launch(**a)
            try:
                for i, (fil, no, en, gjor) in enumerate(BILDER, 1):
                    if BARE and i not in BARE: continue
                    c = b.new_context(viewport={'width': B, 'height': H - TOPP}, device_scale_factor=3, is_mobile=True, has_touch=True, locale='nb-NO', timezone_id='Europe/Oslo')
                    aar = DATO[:4]
                    c.add_init_script("localStorage.setItem('coach.theme','');localStorage.setItem('coach.xmasHello.%s','1');localStorage.setItem('coach.xmas',JSON.stringify({on:false}));sessionStorage.setItem('coach.splash','1')" % aar)
                    g = c.new_page(); g.set_default_timeout(20000); g.clock.install(time=DATO + 'T17:20:00+01:00')
                    g.on('pageerror', lambda e: feil.append('%s: %s' % (fil, e)))
                    g.goto('http://127.0.0.1:%d/index.html' % srv.server_address[1]); g.wait_for_timeout(3000)
                    gjor(g)
                    # Stopp klokka i siden: 3D-figuren står stille, ellers rekker ikke bildet å bli tatt på en maskin uten skjermkort.
                    g.clock.pause_at(g.evaluate('Date.now()') / 1000 + 2)
                    bilde = g.screenshot(timeout=60000); farge = '#%02x%02x%02x' % Image.open(io.BytesIO(bilde)).convert('RGB').getpixel((B * 3 // 2, 2)); c.close()
                    c = b.new_context(viewport={'width': B, 'height': H}, device_scale_factor=3); g = c.new_page()
                    g.set_content(PLAKAT % (SKRIFT, farge, no if SPRAK == 'no' else en, base64.b64encode(bilde).decode())); g.wait_for_timeout(300)
                    sti = os.path.join(UT, '%02d-%s.png' % (i, fil)); raa = g.screenshot(); c.close()
                    im = Image.open(io.BytesIO(raa)).convert('RGB'); assert im.size == (1320, 2868), im.size   # uten gjennomsiktighet
                    im.save(sti); print(sti, os.path.getsize(sti) // 1024, 'KB')
            finally: b.close(); srv.shutdown()
    if feil: print('JS-FEIL:', feil[:5]); sys.exit(1)
if __name__ == '__main__': main()
