"""Trykktester: beviser at raske, skjeve og doble trykk gjør det de skal, og at ingenting blir liggende over knappene.
  PORT=8813 python3 trykk.py [navn på test ...]     (krever mk.py --siste 0 og en server i denne mappen)"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
from common import URL, launch_args
INIT = "localStorage.setItem('coach.xmasHello.'+new Date().getFullYear(),'1');localStorage.setItem('pt.view','%s');sessionStorage.setItem('coach.splash','1');"
T = {}
def test(f): T[f.__name__] = f; return f
async def fresh(b, view='matvarer', extra=''):
    c = await b.new_context(viewport={'width':393,'height':852}, is_mobile=True, has_touch=True)
    await c.add_init_script(INIT % view + extra)
    p = await c.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    await p.goto(URL); await p.wait_for_function("v=>document.querySelector(v=='matvarer'?'#prodList [data-pid]':'#v-'+v+' button')", arg=view); await p.wait_for_timeout(500)
    p.cdp = await c.new_cdp_session(p)
    return p
async def mid(p, sel, i=0):
    r = await p.evaluate("([s,i])=>{const e=[...document.querySelectorAll(s)].filter(x=>x.offsetParent!==null||getComputedStyle(x).position=='fixed')[i];if(!e)return null;const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}", [sel, i])
    assert r, 'fant ikke ' + sel
    return r
async def tap(p, sel, i=0): x, y = await mid(p, sel, i); await p.touchscreen.tap(x, y)
async def touch(p, typ, pts): await p.cdp.send('Input.dispatchTouchEvent', {'type': typ, 'touchPoints': [{'x': x, 'y': y, 'id': k} for k, (x, y) in enumerate(pts)]})
async def sheets(p): return await p.evaluate("[...document.querySelectorAll('#sheetHost .sheet-bg:not(.closing) .sheet')].map(x=>x.getAttribute('aria-label'))")

@test
async def filvelger_etter_lukket_ark(b):
    p = await fresh(b); await tap(p, '#fabProduct'); await p.wait_for_timeout(700)
    await p.evaluate("document.querySelector('#ff_own').click()"); await p.wait_for_timeout(900)
    got = []; p.on('filechooser', lambda f: got.append(1))
    await tap(p, '#qp_photo'); await p.wait_for_timeout(1000)
    return len(got) == 1, 'filvelgere åpnet: %d' % len(got)
@test
async def trykk_rett_etter_lukking(b):
    p = await fresh(b); await tap(p, '#prodList [data-pid]'); await p.wait_for_timeout(700)
    await tap(p, '#sheetClose'); await p.wait_for_timeout(100); await tap(p, '#tabs [data-view=trening]'); await p.wait_for_timeout(500)
    v = await p.evaluate("document.querySelector('#tabs [aria-current]').dataset.view"); return v == 'trening', v
@test
async def dobbelttrykk_lukk(b):
    p = await fresh(b); await p.evaluate("()=>{window.n=0;const x=document.createElement('button');x.style.cssText='position:fixed;inset:0;z-index:25;opacity:.01';x.onclick=()=>n++;document.querySelector('.app').appendChild(x);document.querySelector('#prodList [data-pid]').click()}")
    await p.wait_for_timeout(700); x, y = await mid(p, '#sheetClose')
    await p.touchscreen.tap(x, y); await p.wait_for_timeout(120); await p.touchscreen.tap(x + 5, y + 4); await p.wait_for_timeout(200)
    n = await p.evaluate('n'); return n == 0, 'trykk som traff bak: %d' % n
@test
async def dobbelttrykk_apne(b):
    p = await fresh(b); x, y = await mid(p, '#btnNewProduct') if await p.evaluate("!!document.querySelector('#btnNewProduct')?.offsetParent") else await mid(p, '#prodList [data-pid]')
    await p.touchscreen.tap(x, y); await p.wait_for_timeout(130); await p.touchscreen.tap(x, y); await p.wait_for_timeout(700)
    s = await sheets(p); return len(s) == 1, 'ark: %s y=%d' % (s, y)
@test
async def trykk_mens_arket_glir_inn(b):
    # Treg innglidning (6x), så trykket sikkert kommer mens arket er i bevegelse
    p = await fresh(b, extra="const A=Element.prototype.animate;Element.prototype.animate=function(k,o){if(this.classList.contains('sheet'))o=Object.assign({},o,{duration:o.duration*6,easing:'linear'});return A.call(this,k,o)};")
    await p.evaluate("document.querySelector('#prodList [data-pid]').click()")
    for _ in range(60):
        t = await p.evaluate("document.querySelector('.sheet').getBoundingClientRect().top")
        if t < 600: break
        await p.wait_for_timeout(30)
    await p.evaluate("document.querySelector('.sheet')._samme=1")
    x = 200; y = min(845, t + 60); await touch(p, 'touchStart', [(x, y)]); await p.wait_for_timeout(60); await touch(p, 'touchEnd', []); await p.wait_for_timeout(3500)
    s = await sheets(p); r = await p.evaluate("document.querySelector('.sheet')?.getBoundingClientRect().bottom"); sam = await p.evaluate("!!document.querySelector('.sheet')?._samme"); return sam and abs(r - 852) < 2, 'samme ark %s, topp' % sam + ' ved trykk %d, ark %s, bunn %s' % (t, s, r)
@test
async def skjelving_dreper_ikke_klikk(b):
    p = await fresh(b); await p.evaluate("document.querySelector('#prodList [data-pid]').click()"); await p.wait_for_timeout(800)
    r = await p.evaluate("""()=>{const t=document.querySelector('.sheet button.btn')||document.querySelector('#sheetClose'),o=[];
      const ev=(n,y)=>{const q=new Touch({identifier:1,target:t,clientX:100,clientY:y});const e=new TouchEvent(n,{bubbles:true,cancelable:true,touches:n=='touchend'?[]:[q],changedTouches:[q]});t.dispatchEvent(e);return e.defaultPrevented};
      ev('touchstart',400);o.push(ev('touchmove',402),ev('touchmove',406));ev('touchend',406);return o}""")
    return r == [False, False], 'preventDefault ved 2 og 6 px: %s' % r
@test
async def finger_to_midt_i_drag(b):
    p = await fresh(b); await p.evaluate("document.querySelector('#prodList [data-pid]').click()"); await p.wait_for_timeout(800)
    x, y = await mid(p, '.sheet .sh h2')
    await touch(p, 'touchStart', [(x, y)])
    for d in (12, 30, 50): await touch(p, 'touchMove', [(x, y + d)]); await p.wait_for_timeout(40)
    await touch(p, 'touchStart', [(x, y + 50), (300, 700)]); await p.wait_for_timeout(200); await touch(p, 'touchEnd', []); await p.wait_for_timeout(900)
    r = await p.evaluate("(()=>{const s=document.querySelector('.sheet');return [s&&Math.round(852-s.getBoundingClientRect().bottom),document.querySelectorAll('.dragging').length]})()")
    return r[1] == 0 and r[0] in (0, None), 'avvik/dragging %s' % r
@test
async def finger_to_midt_i_sidesveip(b):
    p = await fresh(b); await tap(p, '#btnSettings'); await p.wait_for_timeout(800)
    await touch(p, 'touchStart', [(8, 400)])
    for d in (25, 50, 80): await touch(p, 'touchMove', [(8 + d, 400)]); await p.wait_for_timeout(40)
    await touch(p, 'touchStart', [(88, 400), (300, 700)]); await p.wait_for_timeout(200); await touch(p, 'touchEnd', []); await p.wait_for_timeout(900)
    r = await p.evaluate("(()=>{const s=document.querySelector('.page');return [s?Math.round(s.getBoundingClientRect().left):0,document.querySelectorAll('.dragging').length]})()")
    return r == [0, 0], 'venstre/dragging %s' % r
@test
async def innhold_byttes_under_fingeren(b):
    p = await fresh(b); await p.evaluate("document.querySelector('#prodList [data-pid]').click()"); await p.wait_for_timeout(800)
    x, y = await mid(p, '.sheet .sh h2')
    await touch(p, 'touchStart', [(x, y)])
    for d in (12, 30, 50): await touch(p, 'touchMove', [(x, y + d)]); await p.wait_for_timeout(40)
    await p.evaluate("(()=>{const h=document.querySelector('.sheet .sh h2');h.replaceWith(h.cloneNode(true))})()"); await p.wait_for_timeout(200); await touch(p, 'touchEnd', []); await p.wait_for_timeout(900)
    r = await p.evaluate("(()=>{const s=document.querySelector('.sheet');return [s&&Math.round(852-s.getBoundingClientRect().bottom),document.querySelectorAll('.dragging').length]})()")
    return r[1] == 0 and r[0] in (0, None), 'avvik/dragging %s' % r
@test
async def animasjon_uten_slutt(b):
    p = await fresh(b, extra="const A=Element.prototype.animate;Element.prototype.animate=function(k,o){if(this.classList.contains('sheet')){return {cancel(){},onfinish:null}}return A.call(this,k,o)};")
    await p.evaluate("document.querySelector('#prodList [data-pid]').click()"); await p.wait_for_timeout(700); await tap(p, '#sheetClose'); await p.wait_for_timeout(1500)
    n = await p.evaluate("document.querySelectorAll('#sheetHost .sheet-bg').length+(document.documentElement.classList.contains('sh-open')?10:0)"); return n == 0, 'rester: %d' % n
@test
async def dobbelttrykk_side(b):
    p = await fresh(b); await tap(p, '#btnSettings'); await p.wait_for_timeout(700)
    await p.evaluate("()=>{const x=document.querySelector('#pg_prof');x.click();x.click()}"); await p.wait_for_timeout(700)
    n = await p.evaluate("document.querySelectorAll('.page').length"); d = await p.evaluate("(()=>{const i=[...document.querySelectorAll('[id]')].map(x=>x.id);return [...new Set(i.filter((x,k)=>i.indexOf(x)!=k))]})()")
    return n == 2 and not d, 'sider %d, doble id-er %s' % (n, d[:5])
@test
async def tastatur_spretter_ikke_opp(b):
    p = await fresh(b); await tap(p, '#prodSearch'); await p.keyboard.type('m'); await p.wait_for_timeout(300)
    await p.evaluate("document.querySelector('#prodList [data-pid]').click()"); await p.wait_for_timeout(700); await tap(p, '#sheetClose'); await p.wait_for_timeout(500)
    a = await p.evaluate("document.activeElement.tagName"); await tap(p, '#prodSearch'); await p.evaluate("document.querySelector('#btnSettings').click()"); await p.wait_for_timeout(700); await tap(p, '.pgback'); await p.wait_for_timeout(700)
    c = await p.evaluate("document.activeElement.tagName"); return a != 'INPUT' and c != 'INPUT', 'fokus etter ark %s, etter side %s' % (a, c)
SLOW = "window.__slow=0;let sb;Object.defineProperty(window,'supabase',{get(){return sb},set(v){const cc=v.createClient;v.createClient=function(){const c=cc.apply(this,arguments),f=c.from;c.from=function(t){const q=f(t),u=q.upsert;q.upsert=function(r){return new Promise(k=>setTimeout(k,window.__slow)).then(()=>u.call(q,r))};return q};return c};sb=v}});"
@test
async def treg_lagring_lukker_ikke_nytt_ark(b):
    p = await fresh(b, extra=SLOW); await tap(p, '#prodList [data-pid]'); await p.wait_for_timeout(700)
    await p.evaluate("document.querySelector('#pLog').click()"); await p.wait_for_timeout(900)
    await p.evaluate("window.__slow=700"); await tap(p, '#af_go'); await p.wait_for_timeout(80); await tap(p, '#sheetClose'); await p.wait_for_timeout(420)
    await p.evaluate("document.querySelector('#prodList [data-pid]').click()"); await p.wait_for_timeout(2500)
    s = await sheets(p); return s == ['Matvare'], 'ark: %s' % s
@test
async def dobbelttrykk_lagre_logger_en_gang(b):
    p = await fresh(b, extra=SLOW); tell = "Object.values(__D().days).reduce((a,d)=>a+(d.meals||[]).reduce((q,m)=>q+(m.items||[]).length,0),0)"
    n0 = await p.evaluate(tell); 
    # Loggfør-versjonen av «Lag din egen», via et søk uten treff i loggen
    await p.evaluate("document.querySelector('#tabs [data-view=idag]').click()"); await p.wait_for_timeout(900)
    await p.evaluate("(document.querySelector('#v-idag [data-addmeal]')||[...document.querySelectorAll('#v-idag button')].find(x=>/Legg til|Loggfør|Søk/.test(x.textContent+(x.ariaLabel||'')))).click()"); await p.wait_for_timeout(800)
    await p.evaluate("document.querySelector('#ff_own').click()"); await p.wait_for_timeout(800)
    await p.evaluate("()=>{document.querySelector('#qp_basis [data-b=stk]').click();const s=(i,v)=>{document.getElementById(i).value=v};s('qp_name','Dobbelvare');s('qp_kcal','100');s('qp_protein','10');s('qp_carbs','5');s('qp_fat','3');window.__slow=400;const g=document.getElementById('qp_go');g.click();g.click()}")
    await p.wait_for_timeout(3500); n = await p.evaluate(tell) - n0; return n == 1, 'loggført %d ganger' % n
@test
async def velger_stjeler_ikke_trykk(b):
    p = await fresh(b); await p.evaluate("document.querySelector('#prodList [data-pid]').click()"); await p.wait_for_timeout(700); await p.evaluate("document.querySelector('#pEdit').click()"); await p.wait_for_timeout(900)
    await tap(p, '#pf_state__btn'); await p.wait_for_timeout(300); await tap(p, '.cpick [data-k]', 1); await p.wait_for_timeout(40)
    r = await p.evaluate("(()=>{const e=document.querySelector('#sheetClose'),q=e.getBoundingClientRect(),t=document.elementFromPoint(q.left+q.width/2,q.top+q.height/2);return e.contains(t)||t.className})()"); return r is True, 'treffer: %s' % r
@test
async def kalender_etter_omtegning(b):
    p = await fresh(b, 'trening'); 
    await p.evaluate("(()=>{const s=document.querySelector('[data-split=\"Push\"]');s&&s.click()})()"); await p.wait_for_timeout(700)
    if not await p.evaluate("!!document.querySelector('#lg_date')"): return False, 'fant ikke datofeltet'
    old = await p.evaluate("document.querySelector('#lg_date').value"); await p.evaluate("document.querySelector('#lg_date').click()"); await p.wait_for_timeout(300)
    await p.evaluate("(()=>{const v=document.querySelector('#v-trening');v._html='';window.__o=document.querySelector('#lg_date');const c=document.querySelector('#btnSettings');c.click();const z=document.querySelector('.pgback');z.click();document.querySelector('#tabs [data-view=idag]').click();document.querySelector('#tabs [data-view=trening]').click()})()"); await p.wait_for_timeout(900)
    byttet = await p.evaluate("!window.__o.isConnected"); await p.evaluate("[...document.querySelectorAll('.dpq')][1].click()"); await p.wait_for_timeout(900)
    new = await p.evaluate("document.querySelector('#lg_date').value"); return byttet and new != old, 'omtegnet %s, %s -> %s' % (byttet, old, new)
@test
async def tastaturpanel_stjeler_ikke_trykk(b):
    p = await fresh(b, 'trening'); await p.evaluate("(()=>{const s=document.querySelector('[data-split=\"Push\"]');s&&s.click()})()"); await p.wait_for_timeout(700)
    await p.evaluate("(()=>{const s=document.querySelector('.logger [data-sugg]');s&&s.click()})()"); await p.wait_for_timeout(700)
    await p.evaluate("document.querySelector('.logger input[data-kp]').scrollIntoView({block:'center'})"); await tap(p, '.logger input[data-kp]'); await p.wait_for_timeout(700)
    r = await p.evaluate("()=>{const k=document.querySelector('.kp'),q=k.getBoundingClientRect();k.classList.remove('in');const t=document.elementFromPoint(q.left+q.width/2,q.top+q.height/2);k.classList.add('in');return !k.contains(t)}")
    await tap(p, '.kpdone'); await p.wait_for_timeout(600); v = await p.evaluate("document.querySelector('#tabs [aria-current]').dataset.view"); return r and v == 'trening', 'slipper gjennom %s, fane %s' % (r, v)
@test
async def ferdig_holdt_inne(b):
    p = await fresh(b, 'trening'); await p.evaluate("(()=>{const s=document.querySelector('[data-split=\"Push\"]');s&&s.click()})()"); await p.wait_for_timeout(700)
    await p.evaluate("(()=>{const s=document.querySelector('.logger [data-sugg]');s&&s.click()})()"); await p.wait_for_timeout(700)
    await p.evaluate("document.querySelector('.logger input[data-kp]').scrollIntoView({block:'center'})"); await tap(p, '.logger input[data-kp]'); await p.wait_for_timeout(700)
    await p.evaluate("()=>{window.n=0;document.addEventListener('click',e=>{if(!e.target.closest('.kp'))n++})}")
    x, y = await mid(p, '.kpdone'); await touch(p, 'touchStart', [(x, y)]); await p.wait_for_timeout(420); await touch(p, 'touchEnd', []); await p.wait_for_timeout(500)
    n = await p.evaluate('n'); return n == 0, 'klikk som falt gjennom: %d' % n
@test
async def toast_fjernes_ved_trykk(b):
    p = await fresh(b, extra=SLOW); await p.evaluate("document.querySelector('#prodList [data-pid]').click()"); await p.wait_for_timeout(700); await p.evaluate("document.querySelector('#pLog').click()"); await p.wait_for_timeout(900); await tap(p, '#af_go'); await p.wait_for_timeout(900)
    await tap(p, '.toast span'); await p.wait_for_timeout(400); n = await p.evaluate("document.querySelectorAll('.toast').length"); return n == 0, 'toast igjen: %d' % n

@test
async def oppdateringsbar_dekker_ikke_tilbake(b):
    p = await fresh(b); await p.evaluate("()=>{const b=document.createElement('button');b.id='updBar';b.className='updbar';b.innerHTML='Ny versjon av Coach er klar · <b>Oppdater</b>';document.body.appendChild(b)}")
    await tap(p, '#btnSettings'); await p.wait_for_timeout(800)
    r = await p.evaluate("(()=>{const e=document.querySelector('.pgback'),r=e.getBoundingClientRect();return e.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2))})()"); return r, 'Tilbake nås: %s' % r

async def main():
    names = sys.argv[1:] or list(T); bad = 0
    async with async_playwright() as pw:
        b = await pw.chromium.launch(**launch_args())
        for n in names:
            try: ok, info = await T[n](b)
            except Exception as e: ok, info = False, 'UNNTAK ' + str(e)[:200]
            bad += not ok; print('OK  ' if ok else 'FEIL', n, '·', info, flush=True)
            for c in b.contexts: await c.close()
        await b.close()
    print('Feil:', bad); sys.exit(bool(bad))
asyncio.run(main())
