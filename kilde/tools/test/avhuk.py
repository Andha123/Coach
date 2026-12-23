"""Når et sett hukes av, skal raden stå stille på skjermen og bli grønn med myk overgang."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import URL,launch_args
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(**launch_args());c=b.new_context(viewport=dict(width=393,height=852),device_scale_factor=2,is_mobile=True,has_touch=True)
    c.add_init_script("localStorage.setItem('coach.xmasHello.2026','1');localStorage.setItem('coach.xmas',JSON.stringify({on:false}))");g=c.new_page();F=[];g.on('pageerror',lambda e:F.append(str(e)));g.goto(URL);g.wait_for_timeout(2500)
    g.locator('nav.tabs button',has_text='Trening').tap();g.wait_for_timeout(500);g.locator('[data-split=Pull]').first.tap();g.wait_for_timeout(400)
    for _ in range(2): g.locator('.expchip:not(.on)').first.tap();g.wait_for_timeout(400)
    g.locator('.exrow input[data-f="w"]').first.scroll_into_view_if_needed();g.evaluate("document.querySelector('#v-trening').scrollTop+=260");g.wait_for_timeout(300)
    for f,t in(('w','100'),('r','6')):
        g.locator(f'.exrow input[data-f="{f}"]').first.tap();g.wait_for_timeout(500)
        for k in t: g.locator(f'.kp [data-kpk="{k}"]').tap()
    g.locator('.kpdone').tap();g.wait_for_timeout(600)
    r=g.evaluate("""async()=>{const row=document.querySelector('.setrow'),y=[],f=[];const cs=()=>getComputedStyle(row.querySelector('.setno')).backgroundColor;y.push(row.getBoundingClientRect().top);f.push(cs());row.querySelector('.setno').click();for(let i=0;i<45;i++){await new Promise(requestAnimationFrame);y.push(document.querySelector('.setrow').getBoundingClientRect().top);f.push(cs())}return [y,[...new Set(f)].length,document.querySelector('.setrow').className]}""")
    d=max(r[0])-min(r[0]);ok=d<1.5 and 'done' in r[2] and r[1]>3 and not F;print('ok  ' if ok else 'FEIL','raden flyttet seg',round(d,1),'px, fargetrinn',r[1],r[2],F);b.close();sys.exit(not ok)
