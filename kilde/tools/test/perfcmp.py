import asyncio, statistics
from playwright.async_api import async_playwright
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import URL, PORT, launch_args, out
import os
# Sammenligner to bygg: «før» på PORT_FOR (standard PORT+1) og «etter» på PORT.
PORT_FOR = int(os.environ.get('PORT_FOR', PORT + 1))
RAF = """window.__f=[]; (function(){ let last=performance.now(); function t(n){ window.__f.push(n-last); last=n; if(window.__run) requestAnimationFrame(t); } window.__run=true; requestAnimationFrame(t); })();"""
async def measure(pg, action):
    await pg.evaluate(RAF); await action(); await pg.wait_for_timeout(200)
    f = await pg.evaluate("window.__run=false; window.__f")
    f = [x for x in f[1:] if x > 0]
    if not f: return (0,0,0)
    s = sorted(f); return (round(s[len(s)//2]), round(s[int(len(s)*.95)-1]), sum(1 for x in f if x > 34))
async def run(b, port, th):
    c = await b.new_context(viewport={'width':393,'height':852}, device_scale_factor=2, is_mobile=True, has_touch=True)
    await c.add_init_script("localStorage.setItem('coach.theme','%s'); localStorage.setItem('pt.view','idag'); localStorage.setItem('coach.xmasHello.2026','1')" % th)
    pg = await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(URL.replace(':%d/' % PORT, ':%d/' % port)); await pg.wait_for_timeout(3000)
    cdp = await c.new_cdp_session(pg); await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    res = {}
    async def tabs():
        for t in ['Matvarer','Trening','Fremgang','I dag']:
            await pg.tap('nav.tabs >> text=%s' % t); await pg.wait_for_timeout(700)
    res['faner'] = await measure(pg, tabs)
    async def settings():
        await pg.tap('#btnSettings'); await pg.wait_for_timeout(900)
        await pg.mouse.wheel(0, 600); await pg.wait_for_timeout(500)
        await pg.tap('.pgback'); await pg.wait_for_timeout(900)
    res['innstillinger'] = await measure(pg, settings)
    async def sheet():
        b2 = await pg.query_selector('.slotempty, .addbtn')
        if b2: await b2.tap()
        await pg.wait_for_timeout(900); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(700)
    res['ark'] = await measure(pg, sheet)
    async def idle(): await pg.wait_for_timeout(2000)
    res['ro'] = await measure(pg, idle)
    await c.close(); return res, errs
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        for th in ['', 'paper']:
            for name, port in [('før', PORT_FOR), ('etter', PORT)]:
                rs = []
                for k in range(2): rs.append(await run(b, port, th))
                print(th or 'std', name, ' | '.join('%s p50/p95/>34ms: %s / %s' % (k, rs[0][0][k], rs[1][0][k]) for k in rs[0][0]), 'feil', rs[0][1][:1] + rs[1][1][:1])
        await b.close()
asyncio.run(main())
