"""Stresstest: raske, tilfeldige trykk som åpner og lukker ark, sider, velgere og faner. Etter hver runde får appen falle til ro,
og da skal ingenting henge igjen: ingen lag over appen, ingen klasser på <html>, ingen doble id-er, og hver fane skal virke.
  PORT=8813 python3 stress.py [runder=12] [frø=1]"""
import asyncio, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
from common import URL, launch_args
SEL = ['#tabs button', '#btnSettings', '.pgback', '#sheetClose', '.page:not(.out) .pgrow', '#prodList [data-pid]', '#fabProduct', '#pLog', '#pEdit', '#ff_own', '#af_other', '.sheet-bg:not(.closing) .btn', '.cselect', '.cpick [data-k]', '#lg_date', '.dp button', '.dpnav',
       '.logger [data-lg=picker]', '.logger [data-lg=addset]', '.logger input[data-kp]', '.kp button', '#v-fremgang button', '#v-idag button', 'BAK', 'SVEIP', 'DRAG', 'ESC']
PICK = """(s)=>{const a=[...document.querySelectorAll(s)].filter(e=>{const r=e.getBoundingClientRect();if(r.width<2||r.top<0||r.bottom>innerHeight||r.left<0||r.right>innerWidth||/Slett|Logg ut|Eksport|Koble|Garmin|bilde|kamera|skann|Last/i.test(e.textContent+(e.ariaLabel||'')+e.id))return false;const t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return t&&e.contains(t)});
 if(!a.length)return null;const r=a[Math.floor(Math.random()*a.length)].getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}"""
REST = """()=>{const q=s=>document.querySelectorAll(s).length,h=[...document.documentElement.classList].filter(c=>c!='pg-still'&&c!='pg-covered'),id=[...document.querySelectorAll('[id]')].map(x=>x.id),ut=[];
 if(q('#sheetHost .sheet-bg'))ut.push('ark '+q('#sheetHost .sheet-bg'));if(q('#pageHost .page'))ut.push('side '+q('#pageHost .page'));if(q('.dp-bg,.cpick-bg,.scanner,.onb,.kp'))ut.push('lag i body');if(q('.dragging'))ut.push('dragging');
 if(h.length||q('html.pg-still')||q('html.pg-covered'))ut.push('html-klasser '+document.documentElement.className);const d=[...new Set(id.filter((x,k)=>id.indexOf(x)!=k))];if(d.length)ut.push('doble id '+d.slice(0,5));return ut}"""
async def main():
    runder = int(sys.argv[1]) if len(sys.argv) > 1 else 12; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1; rnd = random.Random(seed); feil = 0
    async with async_playwright() as pw:
        b = await pw.chromium.launch(**launch_args()); c = await b.new_context(viewport={'width':393,'height':852}, is_mobile=True, has_touch=True)
        await c.add_init_script("localStorage.setItem('coach.xmasHello.'+new Date().getFullYear(),'1');sessionStorage.setItem('coach.splash','1');localStorage.setItem('pt.view','trening');let q=%d;Math.random=()=>(q=(q*16807)%%2147483647)/2147483647" % (seed * 7919 + 1))
        hist = []; p = await c.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e)[:200])); p.on('framenavigated', lambda f: print('NAVIGERTE', f.url, hist[-2:], flush=True)); await p.expose_function('sisteTrykk', lambda t: hist.append(t)); await c.add_init_script("addEventListener('click',e=>{try{sisteTrykk((e.target.closest('button,a')||e.target).outerHTML.slice(0,110))}catch(_){}},true)"); 
        # location.replace: ellers går Chromes egen kantsveip tilbake til about:blank
        await p.evaluate('u=>location.replace(u)', URL); await p.wait_for_timeout(1500); await p.wait_for_function("document.querySelector('#v-trening button')"); await p.wait_for_timeout(1000)
        await p.evaluate("document.querySelector('[data-split=\"Push\"]')?.click()"); cdp = await c.new_cdp_session(p); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': float(os.environ.get('CPU', '1'))})
        async def t(typ, *pts): await cdp.send('Input.dispatchTouchEvent', {'type': typ, 'touchPoints': [{'x': x, 'y': y, 'id': k} for k, (x, y) in enumerate(pts)]})
        for i in range(runder):
            log = []
            for _ in range(28):
                s = rnd.choice(SEL); log.append(s)
                if s == 'ESC': await p.keyboard.press('Escape')
                elif s == 'BAK': await p.touchscreen.tap(200, 25)
                elif s in ('SVEIP', 'DRAG'):
                    x, y, dx, dy = (6, 400, rnd.choice([30, 60]), 0) if s == 'SVEIP' else (200, rnd.choice([110, 300, 500]), 0, rnd.choice([20, 70]))
                    await t('touchStart', (x, y))
                    for k in range(1, 5):
                        pts = [(x + dx * k, y + dy * k)]
                        if k == 3 and rnd.random() < .3: await t('touchStart', pts[0], (320, 760))
                        else: await t('touchMove', *pts)
                    await t(rnd.choice(['touchEnd', 'touchEnd', 'touchCancel']))
                else:
                    m = await p.evaluate(PICK, s)
                    if m: await p.touchscreen.tap(*m); 
                    if m and rnd.random() < .2: await p.touchscreen.tap(*m)
                await p.wait_for_timeout(rnd.choice([0, 20, 60, 130, 260, 420]))
            await p.wait_for_timeout(2300)
            skjev = await p.evaluate("(()=>{const o=[];if(document.querySelector('.dragging'))o.push('dragging i ro');const s=document.querySelector('.sheet-bg:not(.closing) .sheet');if(s&&Math.abs(innerHeight-s.getBoundingClientRect().bottom)>2)o.push('ark halvveis '+Math.round(s.getBoundingClientRect().bottom));const g=[...document.querySelectorAll('.page:not(.out)')].pop();if(g&&Math.abs(g.getBoundingClientRect().left)>1)o.push('side halvveis');return o})()")
            # Lukk pent det som er åpent, som en bruker
            for _ in range(14):
                k = await p.evaluate("(()=>{for(const s of ['.kpdone','.onb #on_close','.scanner [data-x]','#sheetClose'])if(document.querySelector(s)){const r=document.querySelector(s).getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}if(document.querySelector('.dp-bg,.cpick-bg'))return [4,4];const g=[...document.querySelectorAll('.page:not(.out) .pgback')].pop();if(g){const r=g.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}return null})()")
                if not k: break
                await p.touchscreen.tap(*k); await p.wait_for_timeout(700)
            await p.wait_for_timeout(900)
            if not await p.evaluate("!!document.querySelector('#tabs')"): print('runde', i + 1, 'forlot appen:', p.url, ' > '.join(log[-6:])); feil += 1; await p.goto(URL); await p.wait_for_timeout(1800); continue
            ut = skjev + await p.evaluate(REST)
            for v in ('idag', 'matvarer', 'trening'):
                r = await p.evaluate("v=>{const r=document.querySelector('#tabs [data-view='+v+']').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}", v); await p.touchscreen.tap(*r); await p.wait_for_timeout(120)
                if await p.evaluate("document.querySelector('#tabs [aria-current]').dataset.view") != v: ut.append('fanen %s svarte ikke' % v)
            await p.wait_for_timeout(500); feil += bool(ut); print('runde', i + 1, 'ok' if not ut else 'FEIL ' + str(ut) + ' ' + ' > '.join(log[-8:]), flush=True)
            if ut: await p.reload(); await p.wait_for_timeout(1800)
        print('JS-feil:', list(dict.fromkeys(errs))[:5]); feil += bool(errs); await b.close()
    print('Feil:', feil); sys.exit(bool(feil))
asyncio.run(main())
