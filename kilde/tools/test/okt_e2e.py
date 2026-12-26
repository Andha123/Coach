"""Feil funnet i gjennomgangen 23. desember 2026: 3D-figuren etter lukket ark og tapt grafikk, talltastatur over feltet i «Tren nå»,
«Endre» fra historikken, program uten vekter, planke i sekunder, urimelige tall, og smale felt på små skjermer / stor tekst.
Krever mk.py --siste 0 og testserveren. okt_e2e.py [test …]"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import URL, launch_args, out
from playwright.sync_api import sync_playwright
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
TELL = "(()=>{window.__gl=[];const o=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...r){const c=o.call(this,t,...r);if(/webgl/.test(t)&&c&&!__gl.includes(c))__gl.push(c);return c}})();"
F = []
def ok(v, t): print('ok  ' if v else 'FEIL', t, flush=True); v or F.append(t)
with sync_playwright() as p:
    a = launch_args(); a['args'] = list(a.get('args') or []) + GL; b = p.chromium.launch(**a)
    class Side:
        def __init__(s, w=393, h=852, tekst='', tre=False):
            s.c = b.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True)
            s.c.add_init_script("localStorage.setItem('coach.textSize','%s');localStorage.setItem('coach.xmasHello.'+new Date().getFullYear(),'1');localStorage.setItem('coach.xmas',JSON.stringify({on:false}));%s" % (tekst, TELL if tre else 'delete window.DecompressionStream;'))
            s.g = s.c.new_page(); s.g.on('pageerror', lambda e: F.append('JS: ' + str(e)[:300])); s.g.goto(URL); s.g.wait_for_timeout(2500); s.g.locator('nav.tabs button', has_text='Trening').tap(); s.vent(500)
        def vent(s, ms): s.g.wait_for_timeout(ms)
        def trykk(s, q, n=0, ms=450): s.g.locator(q).nth(n).tap(); s.vent(ms)
        def js(s, j): return s.g.evaluate(j)
        def tast(s, felt, tall):
            s.trykk(felt); s.trykk('.kp [data-kpk="del"]', ms=60)
            for k in tall: s.trykk('.kp [data-kpk="%s"]' % k, ms=40)
            s.trykk('.kpdone')
        def push(s): s.trykk('[data-split=Push]'); s.trykk('.expchip:not(.on)', ms=700)

    def figur():
        s = Side(tre=True); s.push()
        for _ in range(30): s.js("document.querySelector('.exrow .thumbbtn').click()"); s.vent(260); s.g.keyboard.press('Escape'); s.vent(330)
        n = s.js("__gl.filter(x=>!x.isContextLost()).length"); ok(n <= 2, 'høyst 2 grafikkflater etter 30 åpninger (%d)' % n)
        KLAR = "(()=>{const k=[...document.querySelectorAll('.extre')].pop();return !!(k&&k.classList.contains('klar')&&k.querySelector('canvas'))})()"
        s.trykk('[data-lg=guide]'); s.g.wait_for_function('()=>' + KLAR, timeout=15000); s.trykk('[data-tn=historikk]', ms=2500); s.g.keyboard.press('Escape'); s.vent(600)
        try: s.g.wait_for_function("()=>document.querySelectorAll('.extre').length===1&&" + KLAR, timeout=8000); v = True
        except Exception: v = False
        ok(v, 'figuren er tilbake i «Tren nå» når historikken lukkes')
        s.js("document.querySelector('.extre canvas').getContext('webgl2').getExtension('WEBGL_lose_context').loseContext()"); s.vent(100)
        ok(s.js("getComputedStyle(document.querySelector('.extre img')).visibility") == 'visible' or s.js(KLAR), 'stillbildet vises når telefonen tar grafikken')
        try: s.g.wait_for_function('()=>' + KLAR, timeout=8000); v = True
        except Exception: v = False
        ok(v, 'figuren kommer tilbake etter tapt grafikk'); s.c.close()

    def tastatur():
        for w, h, t in ((393, 852, ''), (320, 568, ''), (393, 852, 'storst')):
            s = Side(w, h, t); s.push(); s.trykk('[data-lg=guide]', ms=900); s.trykk('.tnwork input[data-f=w]', ms=1200)
            r = s.js("[document.querySelector('.tnwork input[data-f=w]').getBoundingClientRect().bottom,document.querySelector('.kp').getBoundingClientRect().top]"); ok(r[0] <= r[1], 'feltet er synlig over tastaturet %s×%s %s %s' % (w, h, t, r))
            for k in '102,5': s.trykk('.kp [data-kpk="%s"]' % k, ms=40)
            q = s.js("(()=>{const i=document.querySelector('.tnwork input[data-f=w]');return [i.value,i.scrollWidth-i.clientWidth]})()"); ok(q[0] == '102,5' and q[1] <= 1, '«102,5» får plass %s' % q); s.c.close()

    def felt():
        for w, t in ((393, ''), (375, ''), (320, ''), (393, 'storst')):
            s = Side(w, 700, t); s.push()
            q = s.js("(()=>['w','r'].map(f=>{const i=document.querySelector('.setrow input[data-f='+f+']');i.value='100';return i.scrollWidth-i.clientWidth}))()"); ok(max(q) <= 1, 'kg og reps synes i loggen på %d %s %s' % (w, t, q))
            q = s.js("[...document.querySelectorAll('.lghead > *')].every(e=>e.getBoundingClientRect().right<=innerWidth-20)"); ok(q, 'dato, klokke og Volum er innenfor kortet'); s.c.close()

    def endre():
        s = Side(); s.trykk('[data-trtab=stats]', ms=800); s.trykk('#v-trening .section .list [data-wid]', ms=800); s.trykk('#wo_edit', ms=900)
        ok(s.g.locator('.logger .notice.info').count() == 1, '«Endre» fra historikken åpner loggen'); s.c.close()

    def program():
        s = Side(); s.trykk('[data-snar=prog]', ms=800); s.trykk('[data-prog]', 5, 800); s.js("document.querySelector('#pr_velg').click()"); s.vent(900); s.js("document.querySelector('[data-dag]').click()"); s.vent(1500)
        for _ in range(80):
            if not s.js("(()=>{const b=document.querySelector('[data-tn=klar],[data-tn=ferdig]');if(b)b.click();return !!b})()"): break
            s.vent(40)
        ok(s.g.locator('[data-tn=lagre]').count() == 1, '«Bare kroppsvekt» kan fullføres uten å skrive kg')
        if s.g.locator('[data-tn=lagre]').count():
            s.trykk('[data-tn=lagre]', ms=1500); t = s.g.locator('#sheetBody').inner_text(); ok('utenfor 5–30' not in t, 'planke i sekunder gir ikke rep-advarsel'); s.trykk('#sr_ok', ms=600)
            s.trykk('[data-trtab=stats]', ms=800)
            # Lista viser de åtte øvelsene med mest volum. Planke har ingen kg, så i «Uke» falt den ut når uka alt hadde åtte andre (avhengig av ukedag).
            s.trykk('#v-trening [data-per=dag]', ms=900); t = s.g.locator('#v-trening').inner_text(); ok('30 sek' in t and 'KV × 30' not in t, 'planke vises i sekunder')
        s.c.close()

    def urimelig():
        s = Side(); s.push(); s.tast('.setrow input[data-f=w]', '50'); s.tast('.setrow input[data-f=r]', '5000'); s.trykk('[data-lg=save]', ms=900)
        t = s.g.locator('#lg_msg').inner_text(); ok('Benkpress, sett 1' in t, 'feilmeldingen sier hvilket sett: ' + t); s.c.close()

    def sammedag():
        s = Side()
        for vol, reps in ((0, '8'), (1, '15')):
            s.trykk('[data-split=Pull]')
            if vol: s.trykk('#lg_vol')
            s.trykk('.addexbtn', ms=600); s.g.locator('#xp_q').fill('pull-up'); s.vent(300); s.trykk('#xp_res [data-xn] .t1', ms=700); s.tast('.setrow input[data-f=r]', reps); s.js("document.querySelector('[data-lg=save]').click()"); s.vent(1300); s.trykk('#sr_ok', ms=700)
        s.trykk('[data-split=Pull]'); s.trykk('.expchip', 0, 700); ok(s.g.locator('.exrow .eltr').count() == 0, 'ingen pil når vanlig økt sammenlignes med volumøkt')
        s.js("document.querySelector('.exrow .thumbbtn').click()"); s.vent(700); ok('volum' in s.g.locator('#sheetBody .list [data-wid]').first.inner_text(), 'to økter samme dag: den siste står øverst'); s.c.close()

    T = dict(sammedag=sammedag, figur=figur, tastatur=tastatur, felt=felt, endre=endre, program=program, urimelig=urimelig)
    for n in sys.argv[1:] or T:
        try: T[n]()
        except Exception as e: ok(False, n + ': ' + str(e)[:300])
    b.close()
print('FEIL: %s' % F if F else 'Ingen feil'); sys.exit(1 if F else 0)
