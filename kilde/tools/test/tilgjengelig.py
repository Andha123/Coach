"""Tilgjengelighet på alle skjermer: axe-core (hvis AXE peker på axe.min.js), kontrast målt i bildet (også på fargeoverganger, som
axe ikke måler), navn på knapper/felt og trykkflater under 44 px.
  AXE=/sti/til/axe.min.js PORT=8765 python3 tilgjengelig.py [temaer, f.eks. ",paper" eller "alle"] [skjermer] [--skudd]
axe-core (MPL-2.0) ligger ikke i repoet: npm pack axe-core. Krever mk.py --siste 0. Kode 1 ved feil."""
import asyncio, collections, io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from playwright.async_api import async_playwright
from common import URL, launch_args, out

ALLE = ['', 'gym', 'armor', 'steel', 'lava', 'army', 'retro', 'neon', 'ocean', 'forest', 'arctic', 'mono', 'light', 'marble', 'paper']
arg = [x for x in sys.argv[1:] if not x.startswith('--')]
TEMA = ALLE if arg and arg[0] == 'alle' else (arg[0].split(',') if arg else ['', 'paper'])
BARE = arg[1].split(',') if len(arg) > 1 else None
SKUDD = '--skudd' in sys.argv
AXE = open(os.environ['AXE'], encoding='utf-8').read() if os.environ.get('AXE') else None

# Øverste lag, så det som ligger skjult under en side eller et ark ikke måles
TOPP = """window.__topp = () => { const s = ['.dp', '.cpick', '.onb', '.authwrap', '#sheetBg .sheet', '#pageHost .page:not(.out):last-child']; for (const q of s) { const e = [...document.querySelectorAll(q)].pop(); if (e) return e; } return document.querySelector('.app'); };"""
TEKST = r"""() => { const rot = window.__topp(), ut = [], vis = e => e.checkVisibility({opacityProperty: true, visibilityProperty: true});
  const w = document.createTreeWalker(rot, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) { const t = n.textContent.trim(), p = n.parentElement; if (!t || !p || !vis(p) || p.closest('[aria-hidden="true"], :disabled, [aria-disabled="true"], .isoff, svg defs, .dis')) continue;
    const rg = document.createRange(); rg.selectNodeContents(n); const r = rg.getClientRects()[0]; if (!r || r.width < 3 || r.height < 5 || r.top < 0 || r.bottom > innerHeight || r.left < 0 || r.right > innerWidth) continue;
    /* Tekst som er halvt under toppfeltet, fanelinja eller snøkanten telles ikke; den rulles fram. */
    const nav = rot.matches('.app') && document.querySelector('nav.tabs'), bar = document.querySelector('.topbar'); if (nav && !nav.contains(p) && !bar.contains(p) && (r.bottom > nav.getBoundingClientRect().top - 34 || r.top < bar.getBoundingClientRect().bottom + 24)) continue;
    if (rot.matches('.sheet') && !p.closest('.sh') && r.top < rot.getBoundingClientRect().top + 24) continue;
    if ([[.5, .5], [.02, .1], [.98, .9]].some(q => { const m = document.elementFromPoint(r.left + r.width * q[0], r.top + r.height * q[1]); return !m || !(p.contains(m) || m.contains(p)); })) continue;
    const cs = getComputedStyle(p); if (/text/.test(cs.webkitBackgroundClip || cs.backgroundClip)) continue; if (cs.webkitTextFillColor === 'rgba(0, 0, 0, 0)') continue;
    let op = 1; for (let e = p; e; e = e.parentElement) op *= +getComputedStyle(e).opacity;
    const cv = window.__cv || (window.__cv = Object.assign(document.createElement('canvas'), {width: 1, height: 1}).getContext('2d', {willReadFrequently: true}));
    cv.clearRect(0, 0, 1, 1); cv.fillStyle = p.closest('svg') ? cs.fill : cs.color; cv.fillRect(0, 0, 1, 1); const d = cv.getImageData(0, 0, 1, 1).data;
    const fs = parseFloat(cs.fontSize) * (p.closest('svg') ? 1 : 1), stor = fs >= 24 || (fs >= 18.66 && +cs.fontWeight >= 700);
    const c = typeof p.className === 'string' ? p.className : '', pc = p.parentElement && typeof p.parentElement.className === 'string' ? p.parentElement.className : '';
    ut.push({ t: t.slice(0, 26), k: p.tagName.toLowerCase() + (c ? '.' + c.trim().split(/\s+/).join('.') : '') + ' < ' + pc.split(' ')[0], r: [r.left, r.top, r.right, r.bottom], c: [d[0], d[1], d[2], d[3] / 255 * op], krav: stor ? 3 : 4.5 }); }
  return ut; }"""
NAVN = r"""() => { const rot = window.__topp(), ut = {navn: [], smaa: []}, vis = e => e.checkVisibility({opacityProperty: true, visibilityProperty: true});
  rot.querySelectorAll('button, a[href], input, select, textarea, [role=button], summary, [tabindex="0"]').forEach(e => { if (!vis(e) || e.closest('[aria-hidden="true"]') || e.type === 'hidden') return;
    const k = e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/).join('.') : '');
    const n = (e.getAttribute('aria-label') || (e.labels && [...e.labels].map(l => l.textContent).join(' ')) || (e.getAttribute('aria-labelledby') && 'x') || (/INPUT|TEXTAREA|SELECT/.test(e.tagName) ? '' : e.textContent) || '').replace(/[\s×+−–‹›<>…]/g, '');
    if (!n) ut.navn.push(k + ' «' + (e.getAttribute('aria-label') || e.textContent || e.placeholder || '').trim().slice(0, 20) + '»');
    const r = e.getBoundingClientRect(); if (!r.width || e.tagName === 'A' && getComputedStyle(e).display === 'inline') return;
    const lab = e.closest('label'), b = lab ? lab.getBoundingClientRect() : r; let h = Math.max(r.height, b.height), w = Math.max(r.width, b.width);
    const cx = r.left + r.width / 2, cy = r.top + r.height / 2; /* usynlig utvidet flate (::before/::after) */
    if (h < 43.5 || w < 43.5) { if (cy < 0 || cy > innerHeight) return; const mal = (dx, dy) => { let n = 0; while (n < 30) { const m = document.elementFromPoint(cx + dx * (n + 1), cy + dy * (n + 1)); if (!m || !(e.contains(m) || lab && lab.contains(m))) break; n++; } return n; };
      h = Math.max(h, mal(0, 1) + mal(0, -1) + 1); w = Math.max(w, mal(1, 0) + mal(-1, 0) + 1); }
    if (h < 43.5 || w < 43.5) ut.smaa.push(k.slice(0, 60) + ' ' + Math.round(w) + '×' + Math.round(h)); });
  return ut; }"""

def lum(c):
    v = [x / 255 for x in c[:3]]; v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
def kontrast(c, bg):
    f = [c[i] * c[3] + bg[i] * (1 - c[3]) for i in range(3)]; a, b = sorted((lum(f), lum(bg)), reverse=True)
    return (a + .05) / (b + .05)

SKJUL = "*, *::before, *::after { -webkit-text-fill-color: transparent !important; text-shadow: none !important; } svg text { fill: transparent !important; } input::placeholder { color: transparent !important; }"
FEIL = collections.defaultdict(set)

async def sjekk(pg, tema, navn):
    await pg.wait_for_timeout(220)
    await pg.evaluate(TOPP)
    if SKUDD: await pg.screenshot(path=out('tg-%s-%s.png' % (tema or 'std', navn)))
    if AXE:
        if not await pg.evaluate('!!window.axe'): await pg.evaluate(AXE)
        r = await pg.evaluate("async()=>{const r=await axe.run({include:[window.__topp()],exclude:[['.view[hidden]']]},{runOnly:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice'],rules:{region:{enabled:false},'landmark-one-main':{enabled:false},'page-has-heading-one':{enabled:false},'color-contrast':{enabled:false}, /* søylene leses som «Fredag 25. desember: …», ikke «Fre» */ 'label-content-name-mismatch':{enabled:false}}});return r.violations.map(v=>[v.id,v.impact,v.nodes.map(n=>n.target.join(' ')+' '+n.html.slice(0,110))])}")
        for i, imp, ns in r:
            for n in ns[:6]: FEIL['axe %s (%s)' % (i, imp)].add((navn, n))
    n = await pg.evaluate(NAVN)
    for x in n['navn']: FEIL['uten navn'].add((navn, x))
    for x in n['smaa']: FEIL['under 44 px'].add((navn, x))
    ts = await pg.evaluate(TEKST)
    h = await pg.add_style_tag(content=SKJUL); await pg.wait_for_timeout(60)
    im = Image.open(io.BytesIO(await pg.screenshot())).convert('RGB'); await h.evaluate('e=>e.remove()')
    s = im.width / (await pg.evaluate('innerWidth'))
    for t in ts:
        l, o, r, b = [int(x * s) for x in t['r']]; d = im.crop((l, o, max(l + 1, r), max(o + 1, b))).resize((12, 4), Image.BOX); px = list(d.get_flattened_data() if hasattr(d, "get_flattened_data") else d.getdata())
        k = sorted(kontrast(t['c'], p) for p in px)[len(px) // 5]
        if k < t['krav'] - .05: FEIL['kontrast ' + (tema or 'std')].add((navn, '%.1f < %s  %s  «%s»' % (k, t['krav'], t['k'][:80], t['t'])))

async def fane(pg, v): await pg.evaluate("v=>document.querySelector('nav.tabs [data-view=\"'+v+'\"]').click()", v); await pg.wait_for_timeout(600)
async def klikk(pg, q, ms=450):
    await pg.evaluate("q=>{const l=[...document.querySelectorAll(q)];l[l.length-1].click()}", q); await pg.wait_for_timeout(ms)
async def rull(pg, tema, navn, q):
    """Hele siden, en skjermhøyde om gangen."""
    for i in range(12):
        await sjekk(pg, tema, navn + (str(i) if i else ''))
        if not await pg.evaluate("q=>{const l=[...document.querySelectorAll(q)],e=l[l.length-1];const f=e.scrollTop;e.scrollTop+=e.clientHeight*.75;return e.scrollTop-f>4}", q): break

SIDER = ['pg_prof', 'pg_act', 'pg_garmin', 'pg_mode', 'pg_theme', 'pg_tsize', 'pg_xmas', 'pg_push', 'pg_scan', 'pg_priv', 'pg_policy', 'pg_wipe', 'pg_delacct', 'pg_help', 'pg_lic', 'pg_src']
def vil(n): return not BARE or n in BARE
async def kjor(b, tema):
    async def ny(init='', tom=False):
        c = await b.new_context(viewport={'width': 393, 'height': 852}, is_mobile=True, has_touch=True, bypass_csp=True, locale='nb-NO', timezone_id='Europe/Oslo', reduced_motion='reduce')
        await c.add_init_script("localStorage.setItem('coach.xmasHello.'+new Date().getFullYear(),'1');localStorage.setItem('coach.theme',%s);" % json.dumps(tema) + init)
        pg = await c.new_page(); pg.on('pageerror', lambda e: FEIL['JS-feil'].add((tema, str(e))))
        if tom:
            async def fx(route): await route.fulfill(body='window.__FIX={};', content_type='text/javascript')
            await pg.route('**/fix.js', fx)
        await pg.goto(URL); return c, pg
    if vil('app') or vil('frem') or vil('sider') or vil('ark') or vil('tren'):
        c, pg = await ny(); await pg.wait_for_selector('#v-idag .datenav', timeout=40000); await pg.wait_for_timeout(1500)
        if vil('app'):
            await rull(pg, tema, 'idag', '#v-idag'); await fane(pg, 'matvarer'); await sjekk(pg, tema, 'matvarer'); await fane(pg, 'oppskrifter'); await sjekk(pg, tema, 'oppskrifter')
        if vil('frem'): await fane(pg, 'fremgang'); await rull(pg, tema, 'fremgang', '#v-fremgang')
        if vil('sider'):
            await klikk(pg, '#btnSettings'); await rull(pg, tema, 'innst', '.page .pgbody')
            for s in SIDER:
                if not await pg.query_selector('#' + s): continue
                await klikk(pg, '#' + s); await rull(pg, tema, s, '.page .pgbody'); await klikk(pg, '.page:not(.out) .pgback', 500)
            await klikk(pg, '#pg_calc', 1000); await rull(pg, tema, 'kalkulator', '.sheet'); await klikk(pg, '#sheetClose'); await klikk(pg, '.page .pgback', 600)
        if vil('ark'):
            await fane(pg, 'fremgang'); await klikk(pg, '#pg_addw'); await sjekk(pg, tema, 'vektark'); await klikk(pg, '#sheetClose')
            if await pg.query_selector('[data-mlv]'): await klikk(pg, '[data-mlv]'); await sjekk(pg, tema, 'nivaa'); await klikk(pg, '#sheetClose')
            await fane(pg, 'idag'); q = '#btnLogFood' if await pg.query_selector('#btnLogFood') else '#btnAddItem'
            await klikk(pg, q, 900); await sjekk(pg, tema, 'finnmat'); await klikk(pg, '#sheetClose')
        if vil('tren'):
            await fane(pg, 'trening'); await rull(pg, tema, 'trening', '#v-trening')
            if await pg.query_selector('[data-lg="start"]'): await klikk(pg, '[data-lg="start"]')
            await klikk(pg, '[data-split="Push"]'); await rull(pg, tema, 'okt', '#v-trening')
            if await pg.query_selector('input[data-datepick]'): await klikk(pg, 'input[data-datepick]', 500); await sjekk(pg, tema, 'kalender'); await klikk(pg, '.dp .dpq', 500)
            await klikk(pg, '[data-trtab="stats"]', 900); await rull(pg, tema, 'historikk', '#v-trening')
        await c.close()
    if vil('start'):
        c, pg = await ny(tom=True); await pg.wait_for_selector('.onb', timeout=40000); await pg.wait_for_timeout(700)
        async def fyll(v): await pg.evaluate("v=>{const e=document.querySelector('#on_name,#on_in');e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}", v)
        await sjekk(pg, tema, 'start-navn'); await fyll('Test'); await klikk(pg, '#on_next', 500)
        await sjekk(pg, tema, 'start-kjonn'); await klikk(pg, '.onchoice', 1000)
        await sjekk(pg, tema, 'start-alder'); await fyll('34'); await klikk(pg, '#on_next', 500); await fyll('178'); await klikk(pg, '#on_next', 500)
        await rull(pg, tema, 'start-maal', '.onpage'); await klikk(pg, '.onchoice[data-v="ned"]', 1000); await fyll('80'); await klikk(pg, '#on_next', 500)
        await sjekk(pg, tema, 'start-aktiv'); await klikk(pg, '.onchoice[data-v="sittende"]', 200); await klikk(pg, '.onpill[data-v="3"]', 200); await klikk(pg, '#on_next', 500)
        await sjekk(pg, tema, 'start-tempo'); await klikk(pg, '#on_next', 500); await rull(pg, tema, 'start-plan', '.onpage')
        await klikk(pg, '#on_next', 1500); await sjekk(pg, tema, 'tom-idag')
        for v in ['matvarer', 'oppskrifter', 'trening', 'fremgang']: await fane(pg, v); await rull(pg, tema, 'tom-' + v, '#v-' + v)
        await c.close()
    if vil('inn'):
        c, pg = await ny(); await pg.close(); pg = await c.new_page()
        async def st(route): r = await route.fetch(); await route.fulfill(response=r, body=await r.text() + UTLOGGET)
        await pg.route('**/stub.js', st); await pg.goto(URL); await pg.wait_for_selector('.authcard'); await pg.wait_for_timeout(1800)
        await sjekk(pg, tema, 'logginn'); await klikk(pg, '#authSwitch'); await sjekk(pg, tema, 'nybruker'); await klikk(pg, '#authForm button[type=submit]'); await sjekk(pg, tema, 'nybruker-feil')
        await pg.evaluate("window.__auth('PASSWORD_RECOVERY',null)"); await sjekk(pg, tema, 'nyttpassord'); await c.close()

UTLOGGET = """;(function(){var mk=window.supabase.createClient;window.supabase.createClient=function(){var c=mk();c.auth.getSession=function(){return Promise.resolve({data:{session:null}})};c.auth.onAuthStateChange=function(f){window.__auth=f};
 c.auth.signInWithPassword=function(){return Promise.resolve({error:{message:'Invalid login credentials'}})};c.auth.signUp=function(a){window.__sup=a;return Promise.resolve(window.__supsvar||{data:{session:null,user:{}}})};c.auth.resetPasswordForEmail=function(e,o){window.__rst=[e,o];return Promise.resolve({})};c.auth.updateUser=function(){return Promise.resolve({})};return c}})();"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        for t in TEMA:
            try: await kjor(b, t)
            except Exception as e: FEIL['stoppet'].add((t, str(e).split('\n')[0]))
            print('ferdig:', t or 'standard', flush=True)
        await b.close()
    n = 0
    for k in sorted(FEIL):
        rader = collections.defaultdict(list)
        for s, x in sorted(FEIL[k]): rader[x].append(s)
        if k != 'under 44 px': n += len(rader)
        print('\n== %s: %d' % (k, len(rader)))
        for x, s in sorted(rader.items()): print('  ', x, ' [' + ', '.join(s[:4]) + (' +%d' % (len(s) - 4) if len(s) > 4 else '') + ']')
    print('\nfeil i alt (uten trykkflater):', n); sys.exit(1 if n else 0)
if __name__ == '__main__': asyncio.run(main())
