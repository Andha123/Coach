"""Tren nå, programmer, øvelsesbibliotek og deling. Krever mk.py --siste 0 og testserveren. nytt_e2e.py [tema]"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import URL, launch_args, out
from playwright.sync_api import sync_playwright
T = _sys.argv[1] if len(_sys.argv) > 1 else ''
with sync_playwright() as p:
    a = launch_args(); a['args'] = list(a.get('args') or []) + ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
    b = p.chromium.launch(**a); c = b.new_context(viewport={'width': 393, 'height': 852}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c.add_init_script("localStorage.setItem('coach.theme','%s');localStorage.setItem('coach.xmasHello.2026','1');localStorage.setItem('coach.xmas',JSON.stringify({on:false}))" % T)
    g = c.new_page(); F = []; g.on('pageerror', lambda e: '404' in str(e) or F.append(str(e) + ' ' + str(getattr(e,'stack',''))[:500])); g.on('console', lambda m: m.type == 'error' and '404' not in m.text and F.append(m.text)); g.goto(URL); g.wait_for_timeout(2800); n = [0]
    def bilde(navn, vent=700): g.wait_for_timeout(vent); n[0] += 1; g.screenshot(path=out('nytt-%s-%02d%s.png' % (T or 'std', n[0], navn)))
    def ok(v, t): print('ok  ' if v else 'FEIL', t); v or F.append(t)
    g.locator('nav.tabs button', has_text='Trening').tap(); bilde('trening')
    g.locator('[data-snar=ovelser]').tap(); g.wait_for_selector('.lbgrid', timeout=15000); bilde('bibliotek', 2500)
    g.evaluate("document.querySelector('.lbkart [data-m=CHEST]').click()"); bilde('bryst', 1500); ok(0 < g.locator('.lbk').count() <= 24, 'biblioteket filtrerer på muskel')
    g.locator('[data-u=manual]').tap(); g.wait_for_timeout(200); g.locator('.lbk').first.tap(); bilde('ovelse', 2500); g.locator('#xv_back').tap(); g.wait_for_timeout(500); g.locator('.pgback').last.tap(); g.wait_for_timeout(700)
    g.locator('[data-snar=prog]').tap(); bilde('programmer', 900); g.locator('[data-prog]').nth(1).tap(); bilde('program', 2500)
    g.locator('#pr_velg').tap(); g.wait_for_selector('[data-dag]', timeout=15000); bilde('valgt', 1800)
    g.locator('[data-bytt]').first.tap(); g.wait_for_timeout(700); nytt = g.locator('#sheetBody [data-n]').first; navn = nytt.get_attribute('data-n'); nytt.tap(); g.wait_for_timeout(900); ok(g.locator('.pgex', has_text=navn).count() > 0, 'øvelsen ble byttet til ' + navn)
    for _ in range(2): g.locator('.page:not(.out) .pgback').last.tap(); g.wait_for_timeout(800)
    g.locator('nav.tabs button', has_text='I dag').tap(); bilde('idag', 900); ok(g.locator('.planrad').count() == 1, 'neste økt ligger på I dag'); g.locator('nav.tabs button', has_text='Trening').tap()
    bilde('plankort'); ok(g.locator('.plankort').count() == 1, 'neste økt ligger på Trening')
    g.locator('#v-trening [data-pk=start]').tap(); g.wait_for_selector('.tn', timeout=15000); bilde('trennaa', 2600)
    q = g.evaluate("(()=>{const b=document.querySelector('.tnbody');return [b.scrollHeight-b.clientHeight,b.scrollWidth-b.clientWidth]})()"); ok(q[0] <= 1 and q[1] <= 0, 'alt får plass uten rulling %s' % q)
    g.locator('.tnwork [data-tn="w+"]').tap(); g.locator('.tnwork [data-tn="w+"]').tap(); v = g.locator('.tnwork input[data-f=w]').input_value()
    g.locator('[data-tn=ferdig]').tap(); bilde('hvile', 900); ok(g.locator('.tnrest').count() == 1, 'hviletimeren starter')
    d = g.evaluate("JSON.parse(localStorage.getItem('coach.draft'))"); ok(d['exercises'][0]['sets'][0]['w'] == v and d['exercises'][0]['sets'][0]['done'], 'settet ligger i loggen (%s kg)' % v)
    g.locator('[data-tn=klar]').tap(); g.wait_for_timeout(300); ok('Sett 2' in g.locator('[data-tn=ferdig]').inner_text(), 'går videre til sett 2')
    g.locator('.tnwork input[data-f=r]').tap(); bilde('tastatur', 500); g.locator('.kp [data-kpk="7"]').tap(); g.locator('.kpdone').tap(); g.wait_for_timeout(400); g.locator('[data-tn=ferdig]').tap(); g.wait_for_timeout(300)
    ok(g.evaluate("JSON.parse(localStorage.getItem('coach.draft')).exercises[0].sets[1].r") == '7', 'talltastaturet skriver reps')
    for _ in range(40):
        if g.locator('[data-tn=klar]').count(): g.locator('[data-tn=klar]').tap()
        elif g.locator('[data-tn=ferdig]').count():
            if not g.locator('.tnwork input[data-f=w]').input_value() and g.locator('.tnwork input[data-f=w]').get_attribute('placeholder') == '–': g.locator('.tnwork [data-tn="w+"]').tap()
            g.locator('[data-tn=ferdig]').tap()
        else: break
        g.wait_for_timeout(120)
    bilde('ferdig'); ok(g.locator('[data-tn=lagre]').count() == 1, 'økta blir ferdig'); g.locator('[data-tn=lagre]').tap(); g.wait_for_selector('#sr_del', timeout=6000); bilde('vurdering', 900)
    g.locator('#sr_del').tap(); g.wait_for_selector('.delb img', timeout=20000); bilde('del', 900)
    g.evaluate("document.querySelector('.delb img').src && fetch(document.querySelector('.delb img').src)"); g.keyboard.press('Escape'); g.wait_for_timeout(700)
    bilde('etterpaa'); print('FEIL:' if F else 'Ingen feil', F[:6]); b.close()
_sys.exit(1 if F else 0)
