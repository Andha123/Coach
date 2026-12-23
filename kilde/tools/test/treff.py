"""Treffer fingeren? Går gjennom alle faner, innstillingssider og noen ark i '' og 'paper', og sjekker med elementFromPoint at
hver synlig knapp nås i midten (etter at den er rullet fram slik en bruker ville gjort).  PORT=8813 python3 treff.py"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
from common import URL, launch_args
JS = """(rot)=>{const R=typeof rot=='string'?[...document.querySelectorAll(rot)].pop():document.querySelector('.app'),ut=[];let n=0;
 for(const e of R.querySelectorAll('button,a[href],input:not([type=hidden]):not([type=file]),select,summary,[role=button]')){
  if(e.disabled||e.checkVisibility&&!e.checkVisibility()||e.closest('[hidden]')||e.classList.contains('cnative'))continue;let cs=getComputedStyle(e);if(cs.visibility=='hidden'||cs.pointerEvents=='none')continue;
  let r=e.getBoundingClientRect();if(r.width<2||r.height<2)continue;
  e.scrollIntoView({block:'center',inline:'center'});r=e.getBoundingClientRect();
  const x=r.left+r.width/2,y=r.top+r.height/2;if(x<0||y<0||x>innerWidth||y>innerHeight){ut.push('UTENFOR '+(e.id||e.className)+' '+Math.round(x)+','+Math.round(y));continue}
  n++;const t=document.elementFromPoint(x,y);if(t&&(e===t||e.contains(t)||t.contains(e)&&t.closest('label')))continue;
  ut.push((e.id||e.className||e.tagName)+' «'+(e.textContent||e.ariaLabel||'').trim().slice(0,24)+'» dekkes av '+(t?t.tagName+'.'+(t.id||t.className.baseVal||t.className):'ingenting')+' @'+Math.round(x)+','+Math.round(y))}
 const id=[...document.querySelectorAll('[id]')].map(x=>x.id);return [n,ut,[...new Set(id.filter((x,k)=>id.indexOf(x)!=k))]]}"""
async def main():
    feil = 0
    async with async_playwright() as pw:
        b = await pw.chromium.launch(**launch_args())
        for th in ('', 'paper'):
            c = await b.new_context(viewport={'width':393,'height':852}, is_mobile=True, has_touch=True, bypass_csp=True)
            await c.add_init_script("localStorage.setItem('coach.xmasHello.'+new Date().getFullYear(),'1');localStorage.setItem('coach.theme','%s');localStorage.setItem('pt.view','idag');sessionStorage.setItem('coach.splash','1')" % th)
            p = await c.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); await p.goto(URL); await p.wait_for_function("document.querySelector('#v-idag button')"); await p.wait_for_timeout(1200)
            async def se(navn, rot=None):
                nonlocal feil
                n, ut, dob = await p.evaluate(JS, rot); feil += len(ut) + len(dob); print('%-6s %-28s %3d knapper  %s%s' % (th or 'std', navn, n, ('FEIL ' + ' | '.join(ut[:6])) if ut else 'ok', ' DOBLE ID ' + ','.join(dob[:8]) if dob else ''), flush=True)
            async def js(s, ms=800): await p.evaluate(s); await p.wait_for_timeout(ms)
            for v in ('idag', 'matvarer', 'oppskrifter', 'trening', 'fremgang'):
                await js("document.querySelector('#tabs [data-view=%s]').click()" % v); await se(v)
            await js("document.querySelector('#tabs [data-view=trening]').click()"); await js("document.querySelector('[data-split=\"Push\"]')?.click()"); await js("document.querySelector('.logger [data-sugg]')?.click()"); await se('trening: økt')
            await js("document.querySelector('.logger [data-lg=picker]')?.click()"); await se('ark: velg øvelse', '#sheetBg'); await js("document.querySelector('#sheetClose')?.click()")
            await js("document.querySelector('#tabs [data-view=matvarer]').click()"); await js("document.querySelector('#prodList [data-pid]').click()"); await se('ark: matvare', '#sheetBg')
            await js("document.querySelector('#pLog').click()"); await se('ark: mengde', '#sheetBg'); await js("document.querySelector('#sheetClose').click()")
            await js("document.querySelector('#fabProduct').click()"); await se('ark: finn mat', '#sheetBg'); await js("document.querySelector('#ff_own').click()", 1100); await se('ark: lag din egen', '#sheetBg'); await js("document.querySelector('#sheetClose').click()")
            await js("document.querySelector('#btnSettings').click()"); await se('innstillinger', '.page')
            ids = await p.evaluate("[...document.querySelectorAll('.page .pgrow')].map(x=>x.id)")
            for i in ['pg_prof'] + ids:
                if i in ('pg_calc', 'pg_export', 'pg_out', 'pg_logout', 'pg_onb'): continue
                k = await p.evaluate("document.querySelectorAll('.page:not(.out)').length"); await js("document.querySelector('#%s')?.click()" % i)
                if await p.evaluate("document.querySelectorAll('.page:not(.out)').length") > k:
                    await se('side: ' + i, '.page'); await js("[...document.querySelectorAll('.page')].pop().querySelector('.pgback').click()")
                elif await p.evaluate("!!document.querySelector('#sheetBg')"): await se('ark: ' + i, '#sheetBg'); await js("document.querySelector('#sheetClose').click()")
                else:
                    await p.evaluate("document.querySelector('.onb #on_close')?.click()"); await p.wait_for_timeout(500)
            print('JS-feil:', errs[:3]); await c.close()
        await b.close()
    print('Feil:', feil); sys.exit(bool(feil))
asyncio.run(main())
