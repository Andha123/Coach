import asyncio, sys
from playwright.async_api import async_playwright
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import URL, PORT, launch_args, out
tag = sys.argv[1] if len(sys.argv) > 1 else 'shot'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        for th in ['', 'paper']:
            c = await b.new_context(viewport={'width':393,'height':852}, device_scale_factor=2, is_mobile=True, has_touch=True)
            await c.add_init_script("localStorage.setItem('coach.theme','%s'); localStorage.setItem('pt.view','idag'); localStorage.setItem('coach.xmasHello.2026','1'); localStorage.setItem('coach.xmas', JSON.stringify({on:false}))" % th)
            pg = await c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(URL); await pg.wait_for_timeout(2800)
            t = th or 'std'
            await pg.screenshot(path=out('%s-%s-1idag.png' % (tag, t)))
            for v, n in (('Matvarer','2mat'), ('Fremgang','4frem')):
                await pg.evaluate("v => [...document.querySelectorAll('nav button')].find(b=>b.textContent.includes(v)).click()", v); await pg.wait_for_timeout(800)
                await pg.screenshot(path=out('%s-%s-%s.png' % (tag, t, n)))
            await pg.evaluate("[...document.querySelectorAll('nav button')].find(b=>/Trening/.test(b.textContent)).click()"); await pg.wait_for_timeout(600)
            if await pg.query_selector('[data-lg="start"]'): await pg.tap('[data-lg="start"]')
            await pg.tap('[data-split="Push"]'); await pg.wait_for_timeout(300)
            ch = await pg.query_selector('[data-pick]'); await ch.tap(); await pg.wait_for_timeout(500)
            await pg.screenshot(path=out('%s-%s-3tren.png' % (tag, t)))
            await pg.tap('#btnSettings'); await pg.wait_for_timeout(800)
            await pg.screenshot(path=out('%s-%s-5set.png' % (tag, t)))
            print(t, errs[:2]); await c.close()
        await b.close()
asyncio.run(main())
