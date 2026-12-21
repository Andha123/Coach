import asyncio, json, sys
from playwright.async_api import async_playwright
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import URL, PORT, launch_args, out
THEMES = sys.argv[1].split(',') if len(sys.argv) > 1 else ['', 'paper']
VIEWS = ['idag', 'matvarer', 'trening', 'fremgang']
JS = r"""
() => {
  const vis = e => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > 0.05; };
  const texts = [];
  const view = document.querySelector('.view:not([hidden])');
  const w = document.createTreeWalker(document.querySelector('.app'), NodeFilter.SHOW_TEXT);
  while (w.nextNode()) { const n = w.currentNode; if (!n.textContent.trim()) continue; const p = n.parentElement; if (!p || !vis(p) || p.closest('[aria-hidden="true"]')) continue;
    const rg = document.createRange(); rg.selectNodeContents(n); for (const r of rg.getClientRects()) if (r.width > 2 && r.height > 4 && r.bottom > 0 && r.top < innerHeight) texts.push({p, n, t: n.textContent.trim().slice(0, 24), r: [r.left, r.top, r.right, r.bottom], inTop: !!p.closest('.topbar'), inTabs: !!p.closest('nav.tabs'), inView: !!(view && view.contains(p))}); }
  const deco = [...document.querySelectorAll('.xb, .xlights svg, .xdeco, .xhat, .xcap')].filter(vis).map(e => { const r = e.getBoundingClientRect(); return {d: e.getAttribute('class'), r: [r.left, r.top, r.right, r.bottom], inScene: !!e.closest('.xscene')}; });
  // innhold i siden som er synlig: klipp mot main
  const m0 = document.querySelector('main').getBoundingClientRect(); const tb = document.querySelector('nav.tabs').getBoundingClientRect(); const m = {top: m0.top + 16, bottom: Math.min(m0.bottom, tb.top - 12)};
  const hit = (a, b) => a[0] < b[2] - 1 && b[0] < a[2] - 1 && a[1] < b[3] - 1 && b[1] < a[3] - 1;
  const out = [];
  for (const d of deco) if (!d.inScene) for (const t of texts) if (hit(d.r, t.r) && !(t.inTop && d.d.includes('xhat'))) {
    // tekst i siden må være synlig innenfor main
    if (t.inView && (t.r[1] < m.top || t.r[3] > m.bottom)) continue;
    out.push('DEKOR ' + d.d + ' over «' + t.t + '»'); }
  for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++) { const a = texts[i], b = texts[j];
    if (a.inView !== b.inView) { const v = a.inView ? a : b; if (v.r[1] < m.top || v.r[3] > m.bottom) continue; }
    // Samme tekstnode (f.eks. forkortet med «…» gir to bokser) er ikke overlapp
    if (a.n === b.n || !hit(a.r, b.r)) continue;
    // Skrifter med høye over-/underlengder (f.eks. Patrick Hand i dagbok) gir bokser som går noen px inn i linjen under
    // uten at bokstavene møtes: krev at de dekker minst en tredjedel av den laveste tekstens høyde
    const ov = Math.min(a.r[3], b.r[3]) - Math.max(a.r[1], b.r[1]);
    if (ov < Math.min(a.r[3] - a.r[1], b.r[3] - b.r[1]) / 3) continue;
    const cx = (Math.max(a.r[0], b.r[0]) + Math.min(a.r[2], b.r[2])) / 2, cy = (Math.max(a.r[1], b.r[1]) + Math.min(a.r[3], b.r[3])) / 2;
    const st = document.elementsFromPoint(cx, cy); const has = q => st.some(e => e === q || q.contains(e) || e.contains(q) && e !== document.body && e !== document.documentElement && !e.matches('.app,main,.view,.section,.card'));
    if (!(st.some(e => e === a.p || a.p.contains(e)) && st.some(e => e === b.p || b.p.contains(e)))) continue;
    out.push('TEKST «' + a.t + '» x «' + b.t + '»'); }
  return [...new Set(out)];
}
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        for th in THEMES:
            for vw in VIEWS:
                c = await b.new_context(viewport={'width': 393, 'height': 852}, device_scale_factor=2, is_mobile=True, has_touch=True)
                await c.add_init_script("localStorage.setItem('coach.theme','%s'); localStorage.setItem('pt.view','%s'); localStorage.setItem('coach.xmasHello.2026','1'); localStorage.setItem('coach.xmas', JSON.stringify({pile:false}))" % (th, vw))
                pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
                await pg.goto(URL); await pg.wait_for_timeout(2500)
                res = []
                H = await pg.evaluate("(() => { const v = document.querySelector('.view:not([hidden])'); return v.scrollHeight - v.clientHeight; })()")
                for k, frac in enumerate([0, .25, .5, .75, 1]):
                    await pg.evaluate("y => { const v = document.querySelector('.view:not([hidden])'); v.scrollTop = y; }", int(H * frac)); await pg.wait_for_timeout(250)
                    r = await pg.evaluate(JS); res += r
                    if th in ('', 'paper') and vw == 'fremgang' and k in (0, 2, 4): await pg.screenshot(path=out('ov-%s-%s-%d.png' % (th or 'std', vw, k)))
                res = sorted(set(res))
                print((th or 'std'), vw, 'feil:', errs[:1], 'overlapp:', len(res)); [print('   ', x) for x in res[:12]]
                await c.close()
        await b.close()
asyncio.run(main())
