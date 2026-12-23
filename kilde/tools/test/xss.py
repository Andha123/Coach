"""Alle navn og tekster i testdataene (og i søketreffene) inneholder HTML. Appen klikkes gjennom, og ingenting av det skal bli til elementer.
Krever mk.py --siste 0 og en testserver (PORT).   python3 xss.py [maks knapper per side]"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
from common import URL, launch_args
MAKS = int(sys.argv[1]) if len(sys.argv) > 1 else 70
GIFT = """'"><img src=x data-xss onerror="window.__xss=1"><b data-xss>"""
FELT = {'name', 'brand', 'title', 'notes', 'note', 'variant', 'category', 'label', 'short', 'aliases', 'url', 'image', 'chain', 'focus', 'goal', 'cardio', 'text', 'serving', 'packageLabel'}
def forgift(o, k=''):
    if isinstance(o, dict): return {a: forgift(b, a) for a, b in o.items()}
    if isinstance(o, list): return [forgift(x, k) for x in o]
    return o + GIFT if isinstance(o, str) and k in FELT else o

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args()); c = await b.new_context(viewport={'width': 393, 'height': 852}, is_mobile=True, has_touch=True)
        await c.add_init_script("localStorage.setItem('coach.xmasHello.2026','1');"); pg = await c.new_page(); feil = []; funn = {}; n = 0
        pg.on('pageerror', lambda e: feil.append(str(e))); pg.on('dialog', lambda d: asyncio.ensure_future(d.dismiss()))
        async def fix(route):
            r = await route.fetch(); d = json.loads((await r.text())[len('window.__FIX='):-1]); d = forgift(d)
            for q in d['products'].values(): q['source'] = {'type': 'nett', 'name': 'X' + GIFT, 'url': 'javascript:window.__xss=1'}; q['aliases'] = ['alias' + GIFT]
            x = next(iter(d['products'])); g = GIFT
            d['recipes'] = {'r1': {'id': 'r1', 'name': 'Grøt' + g, 'kind': 'oppskrift', 'aliases': ['a' + g], 'currentVersion': 1, 'versions': [{'version': 1, 'portions': 2, 'items': [{'key': 'a' + g, 'productId': x, 'amount': 100, 'unit': 'g'}], 'notes': 'n' + g}], 'variants': [{'name': 'uten' + g, 'mods': {'set': {}, 'remove': []}}]}}
            d['plans'] = {'p1': {'id': 'p1', 'name': 'Plan' + g, 'goal': g, 'active': True, 'days': [{'name': 'Dag' + g, 'focus': g, 'exercises': [{'name': 'Benkpress' + g, 'sets': 3, 'reps': '8' + g, 'rir': g, 'notes': g}]}], 'cardio': g, 'notes': g}}
            d['meta']['notice'] = {'title': g, 'text': g, 'items': [g], 'seen': False}
            await route.fulfill(response=r, body='window.__FIX=' + json.dumps(d) + ';')
        async def stub(route):
            r = await route.fetch(); t = await r.text(); g = json.dumps(GIFT)
            await route.fulfill(response=r, body=t.replace("name:'Kylling", "image:'https://x/'+" + g + ",name:" + g + "+'Kylling").replace("brand:'", "brand:" + g + "+'"))
        await pg.route('**/fix.js', fix); await pg.route('**/stub.js', stub)
        async def start(v): await pg.goto(URL); await pg.evaluate("v => localStorage.setItem('pt.view', v)", v); await pg.reload(); await pg.wait_for_timeout(1800)
        async def se(hvor):
            nonlocal n; n += 1
            for x in await pg.evaluate("[...document.querySelectorAll('[data-xss]')].map(e => (e.parentElement.id || e.parentElement.className || e.parentElement.tagName) + '').concat([...document.querySelectorAll('a[href]')].filter(a => !/^(https:|#|mailto:)/.test(a.getAttribute('href'))).map(a => 'lenke ' + a.getAttribute('href').slice(0, 30))).concat(window.__xss ? ['SKRIPT KJØRT'] : [])"): funn.setdefault(x, hvor)
        KNAPP = "[...document.querySelectorAll(%s)].filter(e => e.offsetParent && !e.disabled && !/Logg ut|Oppdater appen/.test(e.innerText || ''))"
        async def klikk(sel, hvor, dybde):
            ant = min(MAKS, await pg.evaluate("%s.length" % (KNAPP % json.dumps(sel))))
            for i in range(ant):
                navn = await pg.evaluate("i => { const e = %s[i]; if (!e) return ''; const n = (e.id || e.className || '') + ' ' + (e.innerText || e.ariaLabel || '').slice(0, 24); e.click(); return n; }" % (KNAPP % json.dumps(sel)), i)
                await pg.wait_for_timeout(260); await se(hvor + ' > ' + navn)
                lag = await pg.evaluate("document.querySelector('.page') ? '.page button, .page [role=button], .page summary' : document.querySelector('#sheetHost .sheet') ? '#sheetHost .sheet button, #sheetHost .sheet summary' : ''")
                if lag and dybde: await klikk(lag, hvor + ' > ' + navn, 0)
                for _ in range(4):
                    if not await pg.evaluate("(() => { const x = [...document.querySelectorAll('.pgback, .page [aria-label=\"Tilbake\"], #sheetClose')].filter(e => e.offsetParent).pop(); if (x) x.click(); return !!x; })()"): break
                    await pg.wait_for_timeout(200)
                if await pg.evaluate("!!document.querySelector('.page, #sheetHost .sheet')"): await start(v)
        for v in ('idag', 'matvarer', 'oppskrifter', 'trening', 'fremgang'):
            await start(v); await se(v); await klikk('#v-%s button, #v-%s [role=button], #v-%s summary, #v-%s .li' % (v, v, v, v), v, v in ('idag', 'matvarer', 'oppskrifter'))
        await start('matvarer'); await klikk('#v-matvarer [data-pid]', 'matvare', 0)
        await start('idag'); bt = await pg.query_selector('#btnLogFood')
        if bt: await bt.click(); await pg.wait_for_timeout(500); await pg.fill('#ff_q', 'kylling'); await pg.wait_for_timeout(1800); await se('matsøk'); await klikk('#ff_res button', 'matsøk', 0)
        await start('idag'); await pg.click('#btnSettings'); await pg.wait_for_timeout(700); await se('innstillinger')
        print('visninger sjekket:', n, '| elementer laget av tekst:', funn or 'ingen', '| JS-feil:', sorted(set(feil))[:5]); await b.close(); sys.exit(1 if funn else 0)
asyncio.run(main())
