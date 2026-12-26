"""Myke bytter: faner, visninger, dager, kategorier og rader. Klokka står stille, hver animasjon stilles for hånd, og det tas
ett bilde per 1/60 s. En overgang er god når ingen to nabobilder skiller seg mye mer enn resten (ingen hopp) og innholdet aldri
er borte underveis. Alt bygger på bilder, så testen bryr seg ikke om hvordan appen lager overgangen.

  PORT=8922 python3 myk_faner.py [navn …] [--tema paper] [--bilder mappe]
"""
import io, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from common import URL, launch_args
from playwright.sync_api import sync_playwright
A = sys.argv[1:]
def opt(n, d=None):
    if n in A: i = A.index(n); v = A[i + 1]; del A[i:i + 2]; return v
    return d
TEMAER = [opt('--tema')] if '--tema' in A else ['', 'paper']
MAPPE = opt('--bilder')
HOPP = 0.35   # største nabosprang som del av hele endringen
GLIR = 0.50   # det samme når store knapper og kort glir forbi (bevegelse, ikke et hopp)
TOMT = 0.62   # minste innhold underveis, som del av det minste av før og etter
STEG = """()=>{const D=1000/60;for(const a of document.getAnimations({subtree:true})){
 if(a._t===undefined){a._t=0;try{const n=a.currentTime||0;a.pause();a.currentTime=a._t=a._ny?n:0}catch(e){}}else a._t+=D;
 const e=a.effect&&a.effect.getComputedTiming().endTime;try{if(e!==Infinity&&a._t>=e)a.finish();else a.currentTime=a._t}catch(e){}}}"""
FEIL = []
def ok(b, t):
    print('ok   ' if b else 'FEIL ', t, flush=True); b or FEIL.append(t)

class Side:
    def __init__(s, b, tema):
        s.c = b.new_context(viewport=dict(width=393, height=852), is_mobile=True, has_touch=True, device_scale_factor=1); s.tema = tema
        s.c.add_init_script("localStorage.setItem('coach.xmas','{\"on\":false}');for(const y of [2026,2027])localStorage.setItem('coach.xmasHello.'+y,'1');"
            # Animasjoner fra appen starter på pause; ellers er de ferdige i ekte tid før første bilde på en treg maskin
            "const an=Element.prototype.animate;Element.prototype.animate=function(k,o){const a=an.call(this,k,o);if(window.__film){a.pause();a.currentTime=0;a._ny=1}return a};")
        s.p = s.c.new_page(); s.p.on('pageerror', lambda e: ok(False, 'JS-feil ' + str(e))); s.p.route('**/version.json*', lambda r: r.abort())
        s.p.clock.install(); s.p.goto(URL); s.p.wait_for_timeout(300)
        s.p.clock.pause_at(s.js('Date.now()') / 1000 + 1)
        if tema: s.js("t=>{document.documentElement.dataset.theme=t;document.documentElement.setAttribute('data-light','')}", tema)
        for _ in range(45): s.p.clock.run_for(100)
        for _ in range(80):
            if s.js("()=>!!document.querySelector('#v-idag .hero')&&!document.querySelector('.splash')"): break
            s.p.clock.run_for(200); s.p.wait_for_timeout(40)
        s.js("document.querySelector('.brand .bt').style.animation='none'")  # lysstripen i navnet hører ikke til byttet
        s.ro(2500); s.k = 0
    def js(s, q, *a): return s.p.evaluate(q, *a)
    def steg(s):
        s.k = getattr(s, 'k', 0) + 1; s.p.clock.run_for(17 if s.k % 3 else 16); s.js(STEG)
    def ro(s, ms=900):
        for _ in range(ms // 50): s.p.clock.run_for(50)
        s.js("()=>{for(const a of document.getAnimations({subtree:true})){try{if(a.effect.getComputedTiming().endTime!==Infinity){a._ny&&a.play();a.finish()}else a.pause()}catch(e){}}}"); s.p.wait_for_timeout(60); s.p.clock.run_for(50)
    def bilde(s):
        return np.asarray(Image.open(io.BytesIO(s.p.screenshot(timeout=120000))).convert('RGB')).astype(np.int16)
    def klikk(s, q): s.js("q=>{const b=document.querySelector(q);if(!b)throw Error('mangler '+q);b.click();(%s)()}" % STEG, q)
    def topp(s): return s.js("()=>[document.querySelector('.topbar').getBoundingClientRect().bottom,document.querySelector('nav.tabs').getBoundingClientRect().top].map(Math.round)")
    def fane(s, v): s.klikk('#tabs [data-view=%s]' % v); s.ro()
    def okt(s, sett=True):
        s.fane('trening'); s.klikk('[data-split=Pull]'); s.ro()
        for _ in range(2): s.klikk('.expchip:not(.on)'); s.ro()
        if sett:
            s.js("()=>{for(const [f,v] of [['w','60'],['r','8']]){const i=document.querySelector(`.exrow input[data-f=${f}]`);i.value=v;i.dispatchEvent(new Event('input',{bubbles:true}))}}"); s.ro()

def grov(x):
    """8×8 punkter slått sammen: tekst som glir et par punkter er bevegelse, ikke et hopp."""
    h, w = x.shape[0] // 8 * 8, x.shape[1] // 8 * 8; return x[:h, :w].reshape(h // 8, 8, w // 8, 8, 3).mean(axis=(1, 3))
def film(s, gjor, n=34):
    s.ro(200); s.js('window.__film=1'); B = [s.bilde()]; gjor()
    for _ in range(n): s.steg(); B.append(s.bilde())
    s.js('window.__film=0')
    return B
def maal(s, navn, gjor, n=34, hopp=HOPP, tomt=TOMT, fast=True, krev=True):
    t, nav = s.topp(); B = film(s, gjor, n); nav0 = nav
    u = [b[t + 4:nav - 60] for b in B]; g = [grov(x) for x in u]; d = [float(np.abs(g[i + 1] - g[i]).mean()) for i in range(n)]
    hele = max(float(np.abs(x - g[0]).mean()) for x in g[1:]); m = max(d); r = m / hele if hele else 0
    # innhold = hvor mye som skiller seg fra bakgrunnen (nabopunkter)
    inn = [float(np.abs(np.diff(x, axis=0)).mean() + np.abs(np.diff(x, axis=1)).mean()) for x in u]; i0 = min(inn[0], inn[-1]); low = min(inn) / i0 if i0 else 1
    topp = max(float(np.abs(B[i + 1][:t - 2] - B[i][:t - 2]).max()) for i in range(n)); ut = s.tema or 'std'
    if MAPPE:
        os.makedirs(MAPPE, exist_ok=True); v = [Image.fromarray(B[i].astype(np.uint8)).resize((196, 426)) for i in (0, 1, 2, 3, 5, 7, 9, 12, 16, n)]
        a = Image.new('RGB', (196 * len(v), 426)); [a.paste(x, (196 * i, 0)) for i, x in enumerate(v)]; a.save('%s/%s-%s.jpg' % (MAPPE, ut, navn.replace(' ', '_')), quality=85)
    ok(not krev or ((r <= hopp or m <= .8) and low >= tomt and (not fast or topp == 0)), '%-5s %-26s hopp %.2f (bilde %d)  innhold %.2f  toppfelt %d  [%.1f]' % (ut, navn, r, d.index(m) + 1, low, topp, hele))
    return B

def alle(b, tema, vil):
    on = lambda n: not vil or n in vil
    if on('faner'):
        s = Side(b, tema)
        for v in ('matvarer', 'oppskrifter', 'trening', 'fremgang', 'idag', 'fremgang', 'matvarer', 'idag'): maal(s, 'til ' + v, lambda: s.klikk('#tabs [data-view=%s]' % v)); s.ro()
        s.c.close()
    if on('rask'):
        s = Side(b, tema)
        for v in ('matvarer', 'oppskrifter', 'trening', 'fremgang', 'idag'): s.fane(v)
        def fire():
            for v in ('matvarer', 'oppskrifter', 'trening'):
                s.klikk('#tabs [data-view=%s]' % v); s.ut = s.js("()=>[...document.querySelectorAll('.view:not([hidden])')].map(v=>v.id)+''"); s.r = getattr(s, 'r', []) + [s.ut]
                for _ in range(4): s.steg(); s.x.append(s.bilde())
            s.klikk('#tabs [data-view=fremgang]')
        s.x = []; B = film(s, fire, 30); t, nav = s.topp(); B = [B[0]] + s.x + B[1:]; u = [grov(x[t + 4:nav - 60]) for x in B]
        d = [float(np.abs(u[i + 1] - u[i]).mean()) for i in range(len(u) - 1)]; hele = max(float(np.abs(x - u[0]).mean()) for x in u)
        ok(s.r == ['v-matvarer', 'v-oppskrifter', 'v-trening'], 'raske trykk følger fingeren med en gang'); ok(max(d) / hele <= HOPP, '%s raske trykk uten hopp %.2f' % (tema or 'std', max(d) / hele)); s.c.close()
    if on('rulling'):
        s = Side(b, tema); s.fane('fremgang'); s.js("document.querySelector('#v-fremgang').scrollTop=400"); s.fane('matvarer'); s.js("document.querySelector('#v-matvarer').scrollTop=300")
        s.ro(); ST0 = s.js("document.querySelector('#v-matvarer').scrollTop"); y = lambda: s.js("()=>Math.round(document.querySelector('#fabProduct').getBoundingClientRect().top)"); y0 = y(); maal(s, 'rullet til fremgang', lambda: s.klikk('#tabs [data-view=fremgang]'))
        ok(s.js("document.querySelector('#v-fremgang').scrollTop") == 400, 'Fremgang står der den var'); Y = []
        s.klikk('#tabs [data-view=matvarer]')
        for _ in range(20): s.steg(); Y.append(y())
        ST = s.js("document.querySelector('#v-matvarer').scrollTop"); ok(abs(ST - ST0) <= 1 and max(abs(q - y0) for q in Y) <= 3, '«+» står i ro og Matvarer står der den var %s %s' % (sorted(set(Y)), ST)); s.c.close()
    if on('dag'):
        s = Side(b, tema); maal(s, 'dag tilbake', lambda: s.klikk('#dPrev')); s.ro(); maal(s, 'dag fram', lambda: s.klikk('#dNext')); s.ro()
        s.js("document.querySelector('#v-idag').scrollTop=520"); s.ro(); maal(s, 'lukk måltid', lambda: s.klikk('.slot:not(.closed) .slottog[data-togslot]')); s.ro(); maal(s, 'åpne måltid', lambda: s.klikk('.slot.closed .slottog')); s.ro()
        maal(s, 'slett matvare', lambda: s.klikk('#v-idag [data-delitem], #v-idag [data-delmeal]'), 44); s.c.close()
    if on('mat'):
        s = Side(b, tema); s.fane('matvarer')
        for m in ('az', 'recent', 'own', 'top'): maal(s, 'matvarer ' + m, lambda: s.klikk('[data-pm=%s]' % m)); s.ro()
        s.c.close()
    if on('trening'):
        s = Side(b, tema); s.fane('trening'); maal(s, 'historikk og tall', lambda: s.klikk('[data-trtab=stats]')); s.ro()
        for p in ('maned', 'uke'):
            q = "[...document.querySelectorAll('#v-trening [data-per]')].map(b=>b.dataset.per)+''"; L = s.js(q).split(',')
        for p in L[1:] + L[:1]: maal(s, 'periode ' + p, lambda: s.klikk('#v-trening [data-per="%s"]' % p), hopp=GLIR); s.ro()
        maal(s, 'logg økt', lambda: s.klikk('[data-trtab=logg]')); s.ro(); maal(s, 'kondisjon', lambda: s.klikk('[data-tt=kondisjon]')); s.ro(); maal(s, 'styrke', lambda: s.klikk('[data-tt=styrke]')); s.c.close()
    if on('okt'):
        # Økttypen skifter farge med en gang (trykket skal kjennes), så der måles bare at innholdet aldri er borte. krev=False: siden rulles
        # også, og nettleserens egen myke rulling følger ikke testklokka.
        s = Side(b, tema); s.fane('trening'); maal(s, 'velg push', lambda: s.klikk('[data-split=Push]'), hopp=1); s.ro(); maal(s, 'velg pull', lambda: s.klikk('[data-split=Pull]'), hopp=1); s.ro()
        maal(s, 'legg til øvelse', lambda: s.klikk('.expchip:not(.on)'), 44, krev=False); s.ro()
        s.js("document.querySelector('.exrow').scrollIntoView()"); s.ro(); maal(s, 'hvorfor åpne', lambda: s.klikk('[data-lg=recwhy]'), hopp=GLIR); s.ro(); maal(s, 'hvorfor lukk', lambda: s.klikk('[data-lg=recwhy]'), hopp=GLIR); s.ro()
        maal(s, 'nytt sett', lambda: s.klikk('[data-lg=addset]'), 44, krev=False); s.js("{const k=document.querySelector('.kpdone');if(k)k.click();document.activeElement.blur()}"); s.ro(1500); maal(s, 'fjern sett', lambda: s.klikk('[data-lg=delset]'), hopp=GLIR); s.ro(9000)
        if s.js("!!document.querySelector('[data-lg=fold]')"): maal(s, 'fold øvelse', lambda: s.klikk('[data-lg=fold]'), krev=False); s.ro(); maal(s, 'åpne øvelse', lambda: s.klikk('[data-lg=fold]'), krev=False); s.ro()
        s.c.close()
    if on('fremgang'):
        s = Side(b, tema); s.fane('fremgang')
        s.js("document.querySelector('.pgtop').scrollIntoView()"); s.ro(); L = s.js("[...document.querySelectorAll('.pgtop [data-per]')].map(b=>b.dataset.per)+''").split(',')
        for p in L[1:] + L[:1]: maal(s, 'fremgang ' + p, lambda: s.klikk('.pgtop [data-per="%s"]' % p), hopp=GLIR); s.ro()
        s.c.close()
    if on('hvile'):
        s = Side(b, tema); s.okt(); s.klikk('.exrow .setno'); s.ro(); O = []
        H = "()=>{const r=document.querySelector('#restHost .restbar');if(!r)return 0;const c=getComputedStyle(r);return +c.opacity*(c.visibility==='hidden'?0:1)}"
        for v in ('fremgang', 'trening'):
            O = [s.js(H)]; s.klikk('#tabs [data-view=%s]' % v)
            for _ in range(24): O.append(s.js(H)); s.steg()
            O.append(s.js(H)); m = max(abs(O[i + 1] - O[i]) for i in range(len(O) - 1)); ok(m <= .3 and O[-1] == (v == 'trening'), '%s hviletimer mot %s: største sprang %.2f, slutter på %.0f' % (tema or 'std', v, m, O[-1])); s.ro()
        s.klikk('#tabs [data-view=fremgang]'); [s.steg() for _ in range(4)]; a = s.js(H); s.klikk('#tabs [data-view=trening]'); s.steg(); ok(abs(s.js(H) - a) < .3 and s.js("document.querySelectorAll('#lg_rest').length") == 1, 'hviletimeren snur der den er'); s.c.close()

if __name__ == '__main__':
    with sync_playwright() as pw:
        b = pw.chromium.launch(**launch_args())
        for t in TEMAER: alle(b, t, A)
        b.close()
    print('%d feil' % len(FEIL)); sys.exit(bool(FEIL))
