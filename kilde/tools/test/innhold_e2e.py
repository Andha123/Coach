"""Innhold som kommer inn eller byttes skal gå mykt: kroppskart, 3D-figur, øvelsesbilder, søketreff og skrift.
Krever mk.py --siste 0 og testserveren. innhold_e2e.py [test …]. Overgangene måles bilde for bilde i mykt.py."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import URL, launch_args
from playwright.sync_api import sync_playwright
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
F = []
def ok(v, t): print('ok  ' if v else 'FEIL', t, flush=True); v or F.append(t)
SOK = "([s,v])=>{const q=document.querySelector(s);q.value=v;q.dispatchEvent(new Event('input',{bubbles:true}))}"
RAMMER = """async([gjor,les,n])=>{const f=eval(les),ut=[];eval(gjor);for(let i=0;i<n;i++){await new Promise(requestAnimationFrame);ut.push(f())}return ut}"""
with sync_playwright() as p:
    a = launch_args(); a['args'] = list(a.get('args') or []) + GL; b = p.chromium.launch(**a)
    class Side:
        def __init__(s, tema='paper', tre=False, ekstra='', **kw):
            s.c = b.new_context(viewport={'width': 393, 'height': 852}, is_mobile=True, has_touch=True, **kw)
            s.c.add_init_script("localStorage.setItem('coach.theme','%s');for(const y of [0,1])localStorage.setItem('coach.xmasHello.'+(new Date().getFullYear()+y),'1');localStorage.setItem('coach.xmas',JSON.stringify({on:false}));window.__STUBOPT={echo:true};%s%s" % (tema, '' if tre else 'delete window.DecompressionStream;', ekstra))
            s.g = s.c.new_page(); s.g.on('pageerror', lambda e: F.append('JS: ' + str(e)[:300])); s.g.goto(URL); s.vent(2600)
        def vent(s, ms): s.g.wait_for_timeout(ms)
        def js(s, j, *x): return s.g.evaluate(j, *x)
        def fane(s, v): s.js("v=>document.querySelector(`#tabs [data-view=${v}]`).click()", v); s.vent(700)

    def kart():
        s = Side(tre=True); s.fane('fremgang'); s.js("document.querySelector('.krp').scrollIntoView({block:'center'})")
        s.g.wait_for_function("()=>document.querySelector('#v-fremgang .krp.klar')", timeout=20000); s.vent(500)
        r = s.js(RAMMER, ["document.querySelector('#v-fremgang [data-msel=CHEST]').click()", "()=>{const k=document.querySelector('#v-fremgang .krp'),c=k.querySelector('canvas');if(!c.width||c.width===300)return 0;const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=400)n+=d[i]>0;return n}", 6])
        ok(min(r) > 20, 'kroppskartet er tegnet i alle bilder etter valg av muskel %s' % r); s.c.close()

    def figur():
        s = Side(tre=True); s.fane('trening'); s.js("document.querySelector('[data-snar=ovelser]').click()"); s.vent(1200); s.js(SOK, ['#lb_q', 'bench press']); s.vent(600)
        s.js("()=>{window.__f=[];const t=()=>{const k=document.querySelector('.extre');if(k){const i=k.querySelector('img'),q=getComputedStyle(i);__f.push([k.classList.contains('klar'),+q.opacity,q.visibility])}requestAnimationFrame(t)};t();document.querySelector('.lbk').click()}")
        s.g.wait_for_function("()=>document.querySelector('.extre.klar')", timeout=20000); s.g.wait_for_function("()=>getComputedStyle(document.querySelector('.extre img')).opacity==='0'||!document.querySelector('.extre.klar')", timeout=20000); s.vent(300); r = [x for x in s.js("__f") if x[0]]
        ok(r[0][1] > .6 and r[0][2] == 'visible' and r[-1][1] == 0, 'stillbildet toner bort oppå figuren %s … %s' % (r[0], r[-1])); s.c.close()

    def bilder():
        s = Side(); s.fane('trening'); s.js("document.querySelector('[data-snar=ovelser]').click()"); s.vent(1200); s.js(SOK, ['#lb_q', 'ben']); s.vent(1200)
        r = s.js("([q,v])=>{const f={};document.querySelectorAll('.lbk').forEach(k=>f[k.dataset.x]=k);const e=document.querySelector(q);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));const n=[...document.querySelectorAll('.lbgrid .lbk')].filter(k=>!k.closest('.tonlag'));return [n.filter(k=>f[k.dataset.x]).length,n.filter(k=>f[k.dataset.x]===k).length]}", ['#lb_q', 'benk'])
        ok(r[0] > 5 and r[0] == r[1], 'kortene som fortsatt passer, er de samme (%d av %d)' % (r[1], r[0]))
        s.js("document.querySelector('.lbk').click()"); s.vent(700); ok(s.g.locator('.sheet .extre, .sheet .exart').count() == 1, 'kortet kan fortsatt åpnes'); s.c.close()

    def sok():
        s = Side(ekstra="localStorage.setItem('__rpcLat','300');"); s.fane('matvarer'); s.js(SOK, ['#prodSearch', 'kyll']); s.vent(1500); n = s.js("document.querySelectorAll('#prodMvt [data-mvt]').length"); s.js(SOK, ['#prodSearch', 'kylli']); m = s.js("document.querySelectorAll('#prodMvt [data-mvt]').length")
        ok(n > 0 and m == n, 'Matvarer: treffene står mens du skriver videre (%d, %d)' % (n, m)); s.js(SOK, ['#prodSearch', 'xqz']); s.vent(1500); ok(s.js("document.querySelectorAll('#prodMvt [data-mvt]').length") == 0, 'treff som ikke passer, blir borte')
        s.js(SOK, ['#prodSearch', '']); s.fane('idag'); s.js("document.querySelector('#btnLogFood').click()"); s.vent(700); s.js(SOK, ['#ff_q', 'kyll']); s.vent(1500); n = s.js("document.querySelectorAll('#ff_mvt .li').length"); s.js(SOK, ['#ff_q', 'kylli']); m = s.js("document.querySelectorAll('#ff_mvt .li').length")
        ok(n > 0 and m == n, 'Loggfør mat: treffene står mens du skriver videre (%d, %d)' % (n, m)); s.js(SOK, ['#ff_q', 'xqz']); ok(s.js("document.querySelectorAll('#ff_mvt .li').length") == 0, 'gamle treff vises ikke for et nytt ord'); s.vent(1500); ok('Fant ikke' in s.g.locator('#ff_none').inner_text(), '«Fant ikke» kommer'); s.c.close()

    def raskt():
        s = Side(ekstra="localStorage.setItem('__rpcLat','150');"); s.fane('matvarer'); s.g.locator('#prodSearch').tap()
        for v in ('k', 'ky', 'kyl', 'kyll', 'kyl', 'kylli'): s.js(SOK, ['#prodSearch', v]); s.vent(45)
        ok(s.js("document.querySelectorAll('.tonlag').length") <= 1, 'høyst ett lag med gamle rader mens du skriver raskt'); s.js("window.__spor=0;new MutationObserver(()=>{__spor=Math.max(__spor,document.querySelectorAll('.tonlag [data-pid],.tonlag [data-off],.tonlag [data-mvt],.tonlag [id]').length)}).observe(document.body,{childList:true,subtree:true})"); s.js(SOK, ['#prodSearch', 'xqz']); s.js(SOK, ['#prodSearch', 'kylli']); s.vent(60); ok(s.js("__spor") == 0, 'gamle rader har ingen merker som kan treffes'); s.js("document.querySelector('#prodList [data-pid]').click()"); s.vent(600); ok(s.g.locator('.sheet').count() == 1, 'raden virker mens lista beveger seg'); s.js("document.querySelector('#sheetClose').click()"); s.vent(1200)
        ok(s.js("[document.querySelectorAll('.tonlag').length,document.getAnimations().filter(a=>a.effect.target&&a.effect.target.closest('#v-matvarer')).length]") == [0, 0], 'ingenting henger igjen')
        s.js(SOK, ['#prodSearch', '']); s.vent(800); a = s.js("[...document.querySelectorAll('#prodList [data-pid]')].map(x=>x.dataset.pid)"); ok(len(a) > 5 and len(set(a)) == len(a), 'hele lista er tilbake uten dubletter (%d)' % len(a)); s.c.close()
        s = Side(reduced_motion='reduce'); s.fane('matvarer'); s.js(SOK, ['#prodSearch', 'kyll']); ok(s.js("document.querySelectorAll('.tonlag').length") == 0, '«reduser bevegelse»: lista bare byttes'); s.c.close()

    def skrift():
        s = Side(); ok(s.js("[...document.fonts].filter(f=>/U\\+0+-/.test(f.unicodeRange)&&f.status!=='loaded').length") == 0, 'alle skriftene i dagbok er lastet ved oppstart')
        ok(s.js("performance.getEntriesByType('resource').find(r=>/paper\\.css/.test(r.name)).startTime < performance.timing.domInteractive-performance.timeOrigin"), 'skriften hentes før siden er lest ferdig'); ok(s.js("document.querySelectorAll('link[id^=thfont]').length") == 1, 'skriftfila hentes én gang'); s.c.close()

    T = dict(kart=kart, figur=figur, bilder=bilder, sok=sok, raskt=raskt, skrift=skrift)
    for n in sys.argv[1:] or T:
        try: T[n]()
        except Exception as e: ok(False, '%s stoppet: %s' % (n, str(e).split('\n')[0][:250]))
    b.close()
print('%d FEIL' % len(F)); sys.exit(bool(F))
