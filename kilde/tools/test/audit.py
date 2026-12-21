import asyncio, sys, json
from playwright.async_api import async_playwright
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import URL, PORT, launch_args, out
tag = sys.argv[1] if len(sys.argv) > 1 else 'audit'; SHOT = len(sys.argv) > 2
AUD = """() => { const out = {small: {}, wrap: [], hs: [], page: document.documentElement.scrollWidth - innerWidth};
  const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'; };
  const id = e => e.tagName.toLowerCase() + (e.className && typeof e.className === 'string' ? '.' + e.className.trim().split(/\\s+/).join('.') : '') + ' < ' + (e.parentElement ? (e.parentElement.className && typeof e.parentElement.className === 'string' ? e.parentElement.className.split(' ')[0] : e.parentElement.tagName) : '');
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) { if (!n.textContent.trim()) continue; const e = n.parentElement; if (!e || !vis(e)) continue; if (e.closest('#xsnow,.xlights,svg')) continue;
    const cs = getComputedStyle(e), fs = parseFloat(cs.fontSize), fw = parseInt(cs.fontWeight);
    if (fs < 12 || (fs <= 13 && fw < 500)) { const k = id(e) + ' ' + fs + '/' + fw; out.small[k] = (out.small[k] || '') || n.textContent.trim().slice(0, 20); } }
  document.querySelectorAll('button, .btn, .seg button, .pgrow, .expchip, .mmpill, .splitbtn, .chip').forEach(b => { if (!vis(b)) return;
    const tw = document.createTreeWalker(b, NodeFilter.SHOW_TEXT); let tn;
    while ((tn = tw.nextNode())) { if (!tn.textContent.trim()) continue; const r = document.createRange(); r.selectNodeContents(tn);
      const tops = new Set([...r.getClientRects()].filter(x => x.width > 1).map(x => Math.round(x.top)));
      if (tops.size > 1) { out.wrap.push(tn.textContent.trim().slice(0, 30)); break; } } });
  document.querySelectorAll('*').forEach(e => { if (!vis(e)) return; const cs = getComputedStyle(e); if ((cs.overflowX === 'auto' || cs.overflowX === 'scroll') && e.scrollWidth > e.clientWidth + 1 && !e.closest('.tablewrap,.tbl')) out.hs.push(id(e) + ' ' + e.scrollWidth + '>' + e.clientWidth); });
  return out; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        agg = {'small': {}, 'wrap': set(), 'hs': set(), 'page': []}
        for vp in [(375, 667), (393, 852)]:
          for th in ['', 'paper']:
            c = await b.new_context(viewport={'width': vp[0], 'height': vp[1]}, device_scale_factor=2, is_mobile=True, has_touch=True)
            await c.add_init_script("localStorage.setItem('coach.theme','%s'); localStorage.setItem('pt.view','idag'); localStorage.setItem('coach.xmasHello.2026','1')" % th)
            pg = await c.new_page()
            await pg.goto(URL); await pg.wait_for_timeout(2600)
            t = (th or 'std') + str(vp[0])
            async def step(name):
                a = await pg.evaluate(AUD)
                for k, v in a['small'].items(): agg['small'][k] = v
                agg['wrap'].update(a['wrap']); agg['hs'].update(a['hs'])
                if a['page'] > 0: agg['page'].append((t, name, a['page']))
                if SHOT and vp[0] == 375: await pg.screenshot(path=out('%s-%s-%s.png' % (tag, t, name)))
            await step('idag')
            for v, n in (('Matvarer', 'mat'), ('Fremgang', 'frem')):
                await pg.evaluate("v => [...document.querySelectorAll('nav button')].find(b=>b.textContent.includes(v)).click()", v); await pg.wait_for_timeout(700)
                if n == 'frem':
                    await pg.tap('[data-per="alt"]'); await pg.wait_for_timeout(500)
                await step(n)
            await pg.evaluate("[...document.querySelectorAll('nav button')].find(b=>/Trening/.test(b.textContent)).click()"); await pg.wait_for_timeout(600)
            if await pg.query_selector('[data-lg="start"]'): await pg.tap('[data-lg="start"]')
            await pg.tap('[data-split="Push"]'); await pg.wait_for_timeout(300)
            await step('tren')
            await pg.evaluate("document.querySelector('[data-lg=\"picker\"]').click()"); await pg.wait_for_timeout(700)
            await step('picker')
            await pg.evaluate("document.querySelector('#sheetClose')?.click()"); await pg.wait_for_timeout(500)
            # legg-til-mat-arket
            await pg.evaluate("[...document.querySelectorAll('nav button')].find(b=>/I dag/.test(b.textContent)).click()"); await pg.wait_for_timeout(500)
            bt = await pg.query_selector('#btnLogFood') or await pg.query_selector('#btnAddItem')
            if bt:
                await bt.tap(); await pg.wait_for_timeout(600); await pg.fill('#ff_q', 'kylling'); await pg.wait_for_timeout(1300)
                h = await pg.query_selector('#ff_res [data-pid], #ff_res button.li')
                if h: await h.tap(); await pg.wait_for_timeout(700)
                await step('addfood')
            await pg.evaluate("document.querySelector('#sheetClose')?.click()"); await pg.wait_for_timeout(400)
            await pg.tap('#btnSettings'); await pg.wait_for_timeout(700); await step('set')
            await c.close()
        await b.close()
        print('SIDEBREDDE:', agg['page']); print('SCROLLRADER:', sorted(agg['hs'])); print('BRYTER:', sorted(agg['wrap']))
        print('SMÅ TEKSTER:', len(agg['small']))
        for k in sorted(agg['small']): print('  ', k, '|', agg['small'][k])
asyncio.run(main())
