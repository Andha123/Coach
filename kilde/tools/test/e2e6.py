import asyncio
# Ende-til-ende: julearket kommer først når appen er i ro, snøkanten ligger over fanelinja, og den er skjult under en økt.
from playwright.async_api import async_playwright
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import URL, PORT, launch_args, out
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        for th in ['', 'paper']:
            tag = th or 'std'
            c = await b.new_context(viewport={'width':393,'height':852}, device_scale_factor=2, is_mobile=True, has_touch=True)
            await c.add_init_script("localStorage.setItem('coach.theme','%s'); localStorage.setItem('pt.view','idag');" % th)
            pg = await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(URL); await pg.wait_for_timeout(1200)
            early = await pg.evaluate("document.querySelectorAll('#sheetHost .sheet').length")
            await pg.wait_for_timeout(3500)
            late = await pg.evaluate("document.querySelectorAll('#sheetHost .sheet').length")
            await pg.screenshot(path=out('e6-%s-1start.png' % tag))
            await pg.keyboard.press('Escape'); await pg.wait_for_timeout(800)
            pile = await pg.evaluate("(() => { const e = document.getElementById('xpile'); if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.height), getComputedStyle(e).display]; })()")
            tabs = await pg.evaluate("Math.round(document.querySelector('nav.tabs').getBoundingClientRect().top)")
            await pg.screenshot(path=out('e6-%s-2idag.png' % tag))
            await pg.tap('nav.tabs >> text=Trening'); await pg.wait_for_timeout(1200)
            sp = await pg.query_selector('[data-split="Push"]')
            if sp: await sp.tap(); await pg.wait_for_timeout(800)
            st = await pg.query_selector('text=Start økt')
            if st: await st.tap(); await pg.wait_for_timeout(1500)
            xw = await pg.evaluate("document.documentElement.hasAttribute('data-xworkout')")
            pilevis = await pg.evaluate("(() => { const e = document.getElementById('xpile'); return e ? getComputedStyle(e).opacity + '/' + getComputedStyle(e).visibility + '/' + getComputedStyle(e).display : null })()")
            await pg.screenshot(path=out('e6-%s-3okt.png' % tag))
            print(tag, 'ark ved 1,2s', early, 'ved 4,7s', late, 'fonn', pile, 'faner', tabs, 'økt-flagg', xw, 'fonn under økt', pilevis, 'feil', errs[:3])
            await c.close()
        await b.close()
asyncio.run(main())
