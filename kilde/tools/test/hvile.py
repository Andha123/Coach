"""Hviletimeren skal ligge fast rett over fanelinja på Trening mens du blar, også når du endrer en lagret økt."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import URL,launch_args
from playwright.sync_api import sync_playwright
F=[]
def ok(b,t):
    print('ok   ' if b else 'FEIL ',t); b or F.append(t)
with sync_playwright() as p:
    b=p.chromium.launch(**launch_args())
    for tema in ('','paper'):
        c=b.new_context(viewport=dict(width=393,height=852),device_scale_factor=2,is_mobile=True,has_touch=True)
        c.add_init_script("localStorage.setItem('coach.xmasHello.2026','1')");g=c.new_page();g.on('pageerror',lambda e:F.append(str(e)));g.goto(URL);g.wait_for_timeout(2500)
        if tema: g.evaluate("document.documentElement.dataset.theme='paper';document.documentElement.setAttribute('data-light','')")
        g.locator('nav.tabs button',has_text='Trening').tap();g.wait_for_timeout(500);g.locator('[data-split=Pull]').first.tap();g.wait_for_timeout(400)
        for _ in range(3): g.locator('.expchip:not(.on)').first.tap();g.wait_for_timeout(300)
        for f,t in(('w','60'),('r','8')):
            g.locator(f'.exrow input[data-f="{f}"]').first.tap();g.wait_for_timeout(400)
            for k in t: g.locator(f'.kp [data-kpk="{k}"]').tap()
        g.locator('.kpdone').tap();g.wait_for_timeout(500);g.locator('.exrow .setno').first.tap();g.wait_for_timeout(700)
        M="()=>{const v=document.querySelector('#v-trening'),r=document.querySelector('#lg_rest').getBoundingClientRect(),n=document.querySelector('nav.tabs').getBoundingClientRect();return [r.top,n.top-r.bottom,v.scrollTop]}"
        A=[]
        for y in (0,200,500,99999):
            g.evaluate("y=>{document.querySelector('#v-trening').scrollTop=y}",y);g.wait_for_timeout(200);A.append(g.evaluate(M))
        ok(max(a[0] for a in A)-min(a[0] for a in A)<1 and A[-1][2]>400, f'{tema or "std"}: timeren står stille mens du blar ({[round(a[2]) for a in A]})')
        ok(all(2<=a[1]<=8 for a in A), f'{tema or "std"}: rett over menyen ({round(A[0][1],1)} px)')
        fri=g.evaluate("()=>{const s=document.querySelector('[data-lg=save]').getBoundingClientRect(),r=document.querySelector('#lg_rest').getBoundingClientRect();return s.bottom<=r.top}")
        ok(fri, f'{tema or "std"}: «Lagre økt» er fri når du er nederst')
        g.wait_for_timeout(1500);ok(g.evaluate("()=>{return [...document.querySelectorAll('#xpile, nav.tabs .xcap, #v-trening .xscene')].every(x=>+getComputedStyle(x).opacity<.05)}"),'snøen er borte under økta')
        g.screenshot(path=f'/tmp/vis/hvile-{tema or "std"}-ned.png')
        g.evaluate("document.querySelector('#v-trening').scrollTop=300");g.wait_for_timeout(300);g.screenshot(path=f'/tmp/vis/hvile-{tema or "std"}-midt.png')
        t0=g.locator('#lg_restt').inner_text();g.locator('[data-lg="rest+"]').tap();g.wait_for_timeout(200);t1=g.locator('#lg_restt').inner_text();sek=lambda t:int(t[0])*60+int(t[2:])
        ok(sek(t1)-sek(t0)>=13,f'{tema or "std"}: +15 virker ({t0} → {t1})')
        g.locator('nav.tabs button',has_text='Fremgang').tap();g.wait_for_timeout(300);ok(g.locator('#lg_rest').count()==0,'borte på andre faner')
        g.locator('nav.tabs button',has_text='Trening').tap();g.wait_for_timeout(300);ok(g.locator('#lg_rest').count()==1,'tilbake på Trening')
        g.locator('[data-lg="restx"]').tap();g.wait_for_timeout(1300);ok(g.locator('#lg_rest').count()==0,'× fjerner den')
        c.close()
    b.close()
sys.exit(bool(F))
