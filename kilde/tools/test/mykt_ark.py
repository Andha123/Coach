"""Måler overganger bilde for bilde: ark, sider, tastatur, meldinger, kalender og bytte av design.

Klokka står på pause og alle animasjoner flyttes for hånd (16 ms per bilde), så tallene er like hver gang.
  python3 mykt_ark.py                 # alle prøvene, standard og dagbok
  python3 mykt_ark.py tema melding    # bare noen
  BILDER=/mappe python3 mykt_ark.py   # lagrer også bildene
Krever mk.py --siste 0 og server på PORT. Kode 1 ved feil."""
import io, os, sys
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from common import URL, launch_args

STEP = """ms=>{for(const a of document.getAnimations()){if(a._t===undefined){a._t=0;try{a.pause();a.currentTime=0}catch(e){}}else a._t+=ms;
 const e=a.effect&&a.effect.getComputedTiming().endTime;try{if(e!==Infinity&&a._t>=e)a.finish();else a.currentTime=a._t}catch(e){}}}"""
BILDER = os.environ.get('BILDER')
MS = 16

class App:
    def __init__(s, b, tema, extra='', rolig=False):
        s.tema = tema
        s.c = b.new_context(viewport={'width': 393, 'height': 852}, is_mobile=True, has_touch=True, device_scale_factor=1, reduced_motion='reduce' if rolig else 'no-preference')
        # Animasjoner appen starter selv står stille til steg() flytter dem (ellers rekker de å gå litt før første bilde)
        s.c.add_init_script("{const o=Element.prototype.animate;Element.prototype.animate=function(){const a=o.apply(this,arguments);try{a.pause();a.currentTime=0;a._t=0}catch(e){}return a}}")
        s.c.add_init_script("localStorage.setItem('coach.xmas','{\"on\":false}');for(const y of [2026,2027])localStorage.setItem('coach.xmasHello.'+y,'1');if(!localStorage.getItem('coach.theme'))localStorage.setItem('coach.theme','%s');%s" % (tema, extra))
        s.p = s.c.new_page(); s.feil = []; s.p.on('pageerror', lambda e: s.feil.append(str(e)))
        s.p.route('**/version.json*', lambda r: r.abort())
        s.p.clock.install(); s.p.goto(URL); s.p.wait_for_timeout(300)
        for _ in range(40): s.p.clock.run_for(100)
        s.p.wait_for_timeout(200)
        s.p.clock.pause_at(s.js('Date.now()') / 1000 + 2)
        s.ro(40)
    def js(s, q, *a): return s.p.evaluate(q, *a)
    def steg(s, ms=MS): s.p.clock.run_for(ms); s.js(STEP, ms)
    def ro(s, n=50):
        for _ in range(n): s.steg()
        s.p.wait_for_timeout(120); s.steg(); s.steg()
    def bilde(s): return np.asarray(Image.open(io.BytesIO(s.p.screenshot(type='png', timeout=60000))).convert('RGB')).astype(np.int16)
    def film(s, navn, gjor, n=34, les=None):
        """Kjører gjor() og tar n bilder. Gir liste med forskjell mellom nabobilder (0–100) og verdiene fra les."""
        B = [s.bilde()]; V = [s.js(les)] if les else []
        gjor(); s.js(STEP, 0)
        for _ in range(n):
            B.append(s.bilde())
            if les: V.append(s.js(les))
            s.steg()
        if BILDER:
            d = os.path.join(BILDER, navn + '-' + (s.tema or 'varm')); os.makedirs(d, exist_ok=True)
            for i, x in enumerate(B): Image.fromarray(x.astype(np.uint8)).save('%s/%03d.png' % (d, i))
        s.B = B
        return [float(np.abs(B[i + 1] - B[i]).mean() / 2.55) for i in range(len(B) - 1)], V
    def klikk(s, q): s.js("q=>{const n=document.querySelector(q);if(!n)throw Error('mangler '+q);n.click();(%s)(0)}" % STEP, q)
    def fane(s, v): s.klikk('#tabs [data-view="%s"]' % v); s.ro()
    def slutt(s): s.c.close()

DIM = """()=>{let g=1;document.querySelectorAll('#sheetHost .sheet-dim').forEach(d=>{const c=getComputedStyle(d);if(c.display!=='none'&&c.visibility!=='hidden')g*=1-parseFloat(c.opacity)});return 1-g}"""
TOPP = """()=>{const q=[...document.querySelectorAll('#sheetHost .sheet-bg:not(.closing) .sheet')].pop();return q?q.getBoundingClientRect().top:852}"""
def hopp(V): return max([abs(V[i + 1] - V[i]) for i in range(len(V) - 1)] or [0])
def f1(L): return '[' + ' '.join('%.1f' % x for x in L) + ']'

PROVER = {}
def prove(f): PROVER[f.__name__] = f; return f

@prove
def lukk_alle(b, t):
    """closeAllPages: siden skal gli ut, ikke forsvinne på ett bilde."""
    a = App(b, t); a.fane('trening'); a.klikk('[data-snar=ovelser]'); a.p.wait_for_timeout(300); a.ro(60)
    a.klikk('.lbk'); a.ro(60); a.klikk('#xv_add'); a.ro(60)
    d, v = a.film('lukk_alle', lambda: a.klikk('#toastAct'), 34, "()=>{const q=document.querySelector('#pageHost .page');return q?q.getBoundingClientRect().left:393}")
    rest = a.js("document.querySelectorAll('#pageHost .page').length"); a.ro(10); a.slutt()
    return hopp(v) < 110 and rest == 0, 'siden flytter seg høyst %.0f px per bilde (før: 393), bilde %.1f, sider igjen %d' % (hopp(v), max(d), rest), a.feil

@prove
def ark_kjede(b, t):
    """Ett ark avløses av et annet: bakteppet skal ikke blinke lyst imellom."""
    a = App(b, t); a.fane('trening'); a.klikk('.addexbtn, [data-lg=picker]') ; a.ro(60)
    d, v = a.film('ark_kjede', lambda: a.js("document.querySelector('.sheet [data-xprev]').click()"), 50, DIM)
    n = a.js("document.querySelectorAll('#sheetHost .sheet-bg').length"); a.slutt()
    return min(v) > .85 and n == 1, 'bakteppet på det lyseste %.2f av 1, ark %d' % (min(v), n), a.feil

@prove
def ark_hoyde(b, t):
    """Arket skifter høyde: toppen skal gli, ikke hoppe."""
    a = App(b, t); a.fane('trening'); a.klikk('.addexbtn, [data-lg=picker]'); a.ro(60)
    ut = []
    for gjor in ("document.querySelector('#sheetBody').style.height='300px'", "document.querySelector('#sheetBody').style.height='560px'"):
        d, v = a.film('ark_hoyde%d' % len(ut), lambda: a.js(gjor), 26, TOPP); ut.append((hopp(v), max(v) - min(v), v[-1]))
        a.gap = a.js("(()=>{const r=document.elementFromPoint(196,848);return !!(r&&r.closest('.sheet'))})()"); a.ro(5)
    a.slutt()
    return all(h < .45 * m for h, m, _ in ut), ' / '.join('største steg %.0f av %.0f px' % (h, m) for h, m, _ in ut), a.feil

@prove
def tastatur_ned(b, t):
    """Talltastaturet lukkes nederst på siden: innholdet skal gli ned, ikke hoppe."""
    a = App(b, t); a.fane('trening'); a.klikk('[data-split=Pull]'); a.ro()
    a.klikk('.expchip:not(.on)'); a.ro()
    L = "()=>{const i=[...document.querySelectorAll('.exrow input[data-f=r]')].pop();return i?i.getBoundingClientRect().top:0}"
    a.js("document.querySelector('.view.on,#v-trening').scrollTop=1e5"); a.ro(20)
    a.p.locator('.exrow input[data-f=r]').last.tap(force=True); a.ro(40)
    a.js("document.querySelector('#v-trening').scrollTop=1e5"); a.ro(5)
    d, v = a.film('tastatur_ned', lambda: a.js("document.querySelector('.kpdone').dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true}))"), 34, L)
    pad = a.js("getComputedStyle(document.querySelector('#v-trening')).paddingBottom"); kl = a.js("document.documentElement.className"); a.slutt()
    m = max(v) - min(v)
    return m < 5 or hopp(v) < .45 * m, 'største steg %.0f av %.0f px (luft etterpå %s, %s)' % (hopp(v), m, pad, kl), a.feil

@prove
def melding(b, t):
    """En melding som avløser en annen toner over, og «Angre» toner meldingen ut."""
    a = App(b, t); a.fane('trening'); a.klikk('[data-snar=ovelser]'); a.p.wait_for_timeout(300); a.ro(60)
    a.klikk('.lbk'); a.ro(60); a.klikk('#xv_add'); a.ro(40)
    S = "()=>{let g=1;document.querySelectorAll('#toastHost .toast').forEach(x=>g*=1-parseFloat(getComputedStyle(x).opacity));return 1-g}"
    a.klikk('.lbk'); a.ro(60)
    d, v = a.film('melding', lambda: a.klikk('#xv_add'), 24, S); a.slutt()
    return min(v) > .55 and hopp(v) < .5, 'synlighet minst %.2f, største sprang %.2f' % (min(v), hopp(v)), a.feil

@prove
def tema(b, t):
    """Bytte av design: fargene skal tone over."""
    a = App(b, t); a.klikk('#btnSettings'); a.ro(60); a.klikk('#pg_theme'); a.ro(60)
    ny = 'ocean' if t else 'paper'
    d, _ = a.film('tema', lambda: a.klikk('[data-th=%s]' % ny), 44)
    ok = a.js("document.documentElement.getAttribute('data-theme')") == ny; tot = float(np.abs(a.B[-1] - a.B[0]).mean() / 2.55)
    igjen = a.js("document.querySelectorAll('.temaslor').length"); a.slutt()
    return ok and max(d) < .3 * tot + 1 and not igjen, 'største hopp %.1f av %.1f totalt %s' % (max(d), tot, f1(d[:26])), a.feil

@prove
def side_i_side(b, t):
    """Tilbake og rett inn på en annen side: siden under skal ligge i ro på plass, og alt skal kunne snus midt i."""
    a = App(b, t); a.klikk('#btnSettings'); a.ro(60); a.klikk('#pg_theme'); a.ro(60)
    a.klikk('.page:last-child .pgback'); [a.steg() for _ in range(5)]
    a.klikk('#pg_tsize'); [a.steg() for _ in range(3)]
    kl = a.js("[...document.querySelectorAll('#pageHost > .page')].map(x=>x.className)"); a.ro(60)
    u = a.js("[...document.querySelectorAll('#pageHost > .page')].map(x=>x.className)"); a.slutt()
    return len(u) == 2 and 'under' in u[0] and 'under' not in kl[1], '%s → %s' % (kl, u), a.feil

@prove
def side(b, t):
    """Åpne og lukke en side, og snu midt i."""
    a = App(b, t); X = "()=>{const q=document.querySelector('#pageHost .page');return q?q.getBoundingClientRect().left:393}"
    d1, v1 = a.film('side_inn', lambda: a.klikk('#btnSettings'), 34, X); a.ro()
    d2, v2 = a.film('side_ut', lambda: a.klikk('.pgback'), 30, X); a.ro()
    a.klikk('#btnSettings'); [a.steg() for _ in range(9)]; d3, v3 = a.film('side_snu', lambda: a.klikk('.pgback'), 30, X); a.slutt()
    return max(hopp(v1), hopp(v2), hopp(v3)) < 110, 'steg inn %.0f, ut %.0f, snudd %.0f px; bilde %.1f/%.1f' % (hopp(v1), hopp(v2), hopp(v3), max(d1), max(d2)), a.feil

@prove
def tren_naa(b, t):
    """«Tren nå»: sett ferdig → hvile → klar, og bytte av øvelse, skal tone over uten tomt bilde."""
    a = App(b, t); a.fane('trening'); a.klikk('[data-split=Pull]'); a.ro()
    for _ in range(2): a.klikk('.expchip:not(.on)'); a.ro()
    a.js("[...document.querySelectorAll('#v-trening button')].find(x=>/Tren nå/.test(x.textContent)).click()"); a.ro(60)
    a.js("document.querySelectorAll('.tnwork input').forEach(i=>{i.value='20';i.dispatchEvent(new Event('input',{bubbles:true}))})")
    r = {}
    for n, q in (('hvile', '[data-tn=ferdig]'), ('klar', '[data-tn=klar]'), ('neste', '[data-tn=neste]')):
        d, _ = a.film('tren_' + n, lambda: a.klikk(q), 26); r[n] = (max(d), float(np.abs(a.B[-1] - a.B[0]).mean() / 2.55), d); a.ro(20)
    a.slutt()
    return all(m < .5 * tot + .15 for m, tot, _ in r.values()), '; '.join('%s: hopp %.2f av %.2f %s' % (k, m, tot, '[' + ' '.join('%.2f' % x for x in d[:8]) + ']') for k, (m, tot, d) in r.items()), a.feil

@prove
def kalender(b, t):
    """Kalenderen: bytte av måned flytter ikke knappene under."""
    a = App(b, t); a.fane('trening'); a.klikk('input[data-datepick]'); a.ro()
    F = "()=>{const f=document.querySelector('.dpft');return f?f.getBoundingClientRect().top:0}"; r = []
    for i in range(5):
        d, v = a.film('kalender%d' % i, lambda: a.klikk('.dpnav[data-n="-1"]'), 20, F); r.append((hopp(v), max(v) - min(v), max(d))); a.ro(3)
    a.slutt()
    return all(m < 3 or h < .5 * m for h, m, _ in r), ' '.join('%.0f/%.0fpx bilde %.1f' % x for x in r), a.feil

@prove
def tastatur_i_ark(b, t):
    """Talltastaturet i et ark: arket glir opp og ned, og feltet er synlig over tastene."""
    a = App(b, t); a.fane('fremgang'); a.klikk('#pg_addw'); a.ro(60)
    q = '.sheet input[data-kp]'
    d, v = a.film('tastatur_opp_ark', lambda: a.p.locator(q).first.tap(), 34, TOPP); a.ro(10)
    fri = a.js("q=>document.querySelector('.kp').getBoundingClientRect().top-document.querySelector(q).getBoundingClientRect().bottom", q)
    d, w = a.film('tastatur_ned_ark', lambda: a.js("document.querySelector('.kpdone').dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true}))"), 40, TOPP); a.slutt()
    m = max(v) - min(v)
    return fri > 0 and hopp(v) < .45 * m and hopp(w) < .45 * m, 'opp %.0f, ned %.0f av %.0f px, felt %.0f px over tastene' % (hopp(v), hopp(w), m, fri), a.feil

@prove
def avbrutt(b, t):
    """Snu midt i: lukk et ark som avløser et annet, åpne ark oppå ark, velg design to ganger, åpne siden mens den glir ut."""
    a = App(b, t); a.fane('trening'); a.klikk('.addexbtn, [data-lg=picker]'); a.ro(60); ut = []; ok = True
    a.js("document.querySelector('.sheet [data-xprev]').click()"); [a.steg() for _ in range(15)]
    d, v = a.film('avbrutt_dim', lambda: a.klikk('#sheetClose'), 34, DIM)
    n = a.js("document.querySelectorAll('#sheetHost .sheet-bg').length"); ut.append('bakteppe %.2f, ark igjen %d' % (hopp(v), n)); ok &= hopp(v) < .35 and n == 0
    a.klikk('.addexbtn, [data-lg=picker]'); [a.steg() for _ in range(5)]
    d, v = a.film('avbrutt_ark', lambda: a.klikk('#sheetClose'), 34, "()=>{const q=document.querySelector('#sheetHost .sheet');return q?q.getBoundingClientRect().top:852}")
    ut.append('lukket midt i åpning %.0f px' % hopp(v)); ok &= hopp(v) < 190
    a.fane('idag'); a.klikk('#btnSettings'); [a.steg() for _ in range(40)]; a.klikk('.pgback'); [a.steg() for _ in range(5)]
    d, v = a.film('avbrutt_side', lambda: a.klikk('#btnSettings'), 34, "()=>{const q=document.querySelector('#pageHost .page');return q?q.getBoundingClientRect().left:393}")
    ut.append('side snudd %.0f px, slutt %.0f' % (hopp(v), v[-1])); ok &= hopp(v) < 110 and v[-1] == 0
    a.ro(); a.klikk('#pg_theme'); a.ro(60); a.klikk('[data-th=ocean]'); [a.steg() for _ in range(6)]; a.klikk('[data-th=lava]'); [a.steg() for _ in range(18)]; a.klikk('[data-th=light]'); a.ro(60)
    th = a.js("[document.documentElement.dataset.theme,localStorage.getItem('coach.theme'),document.querySelectorAll('.temaslor').length,document.querySelector('[data-th][aria-pressed=true]').dataset.th].join()")
    ut.append(th); ok &= th == 'light,light,0,light'; a.slutt()
    # «Reduser bevegelse»: alt skal ende riktig, uten at noe henger igjen
    r = App(b, t, rolig=True); r.fane('trening'); r.klikk('.addexbtn, [data-lg=picker]'); r.ro(10); r.js("document.querySelector('.sheet [data-xprev]').click()"); r.ro(10)
    n = r.js("document.querySelectorAll('#sheetHost .sheet-bg').length"); r.klikk('#sheetClose'); r.ro(10); m = r.js("document.querySelectorAll('#sheetHost .sheet-bg').length")
    ut.append('rolig %d→%d' % (n, m)); ok &= n == 1 and m == 0; r.slutt()
    return ok, '; '.join(ut), a.feil + r.feil

if __name__ == '__main__':
    vil = [x for x in sys.argv[1:]]; galt = 0
    with sync_playwright() as pw:
        kw = launch_args(); kw['args'] += ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
        b = pw.chromium.launch(**kw)
        for n, f in PROVER.items():
            if vil and n not in vil: continue
            for t in ('', 'paper'):
                try: ok, tekst, feil = f(b, t)
                except Exception as e: ok, tekst, feil = False, 'KRASJ ' + str(e)[:300], []
                ok = ok and not feil; galt += not ok
                print('OK  ' if ok else 'FEIL', n, t or 'varm', '-', tekst, feil[:2] or '', flush=True)
        b.close()
    sys.exit(1 if galt else 0)
