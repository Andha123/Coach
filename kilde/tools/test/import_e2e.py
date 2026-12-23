"""Import fra Strong og Hevy: velg fil, forhåndsvisning, pund, lagre, samme fil igjen, omlasting og angre. Krever mk.py --siste 0 og testserveren. import_e2e.py [tema]"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import datetime, re, time
from common import URL, launch_args, out
from playwright.sync_api import sync_playwright
T = _sys.argv[1] if len(_sys.argv) > 1 else ''
HODE = '"title","start_time","end_time","description","exercise_title","superset_id","exercise_notes","set_index","set_type","weight_kg","reps","distance_km","duration_seconds","rpe"\n'
def hevy(n):
    r = []
    for i in range(n):
        d = datetime.date(2025, 10, 30) - datetime.timedelta(days=i * 2); t = d.strftime('%-d %b %Y')
        for ov in ('Bench Press (Barbell)', 'Squat (Barbell)', 'Min egen <b>øvelse</b>'):
            for s in range(4): r.append('"Økt %d","%s, 18:00","%s, 19:10","","%s",,"",%d,"%s",%s,8,,,8' % (n - i, t, t, ov, s, 'warmup' if s == 0 else 'normal', 40 if s == 0 else 80.5))
    return (HODE + '\n'.join(r)).encode()
STRONG = 'Date,Workout Name,Duration,Exercise Name,Set Order,Weight,Reps,Distance,Seconds,Notes,Workout Notes,RPE\n2024-04-30 18:51:52,"Kveld",1h 10m,"Deadlift (Barbell)",1,225,5,0,0,"","",\ntull,"Kveld",1h,"Deadlift (Barbell)",2,225,5,0,0,"","",\n'.encode()
with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); c = b.new_context(viewport={'width': 393, 'height': 852}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c.add_init_script("localStorage.setItem('coach.theme','%s');localStorage.setItem('coach.xmasHello.2026','1');localStorage.setItem('coach.xmas',JSON.stringify({on:false}))" % T)
    g = c.new_page(); g.set_default_timeout(20000); F = []
    g.on('pageerror', lambda e: '404' in str(e) or F.append(str(e))); g.on('console', lambda m: m.type == 'error' and '404' not in m.text and F.append(m.text))
    def ok(v, t): print('ok  ' if v else 'FEIL', t); v or F.append(t)
    def bilde(n): g.wait_for_timeout(700); g.screenshot(path=out('import-%s-%s.png' % (T or 'std', n)))
    def aapne(): g.locator('#btnSettings').tap(); g.locator('#pg_import').tap(); g.wait_for_selector('#imp_velg'); g.wait_for_timeout(700)
    def fil(navn, data): g.set_input_files('#imp_fil', {'name': navn, 'mimeType': 'text/csv', 'buffer': data})
    side = '.page:not(.out) .pgbody'
    g.goto(URL); g.wait_for_timeout(2800); aapne(); bilde('1start')
    with g.expect_file_chooser(): g.locator('#imp_velg').tap()
    fil('bilde.csv', b'a,b\n1,2'); g.wait_for_selector('.notice.bad'); ok('Strong eller Hevy' in g.locator('#imp_msg').inner_text(), 'feil fil gir forklaring')
    fil('strong.csv', STRONG); g.wait_for_selector('#imp_ja'); t = g.locator(side).last.inner_text()
    ok('1 ny økt fra Strong' in t and 'linje 3' in t and 'Deadlift 225 × 5' in t, 'forhåndsvisning av Strong, med raden som ikke kan leses')
    g.locator('[data-enhet=lbs]').tap(); ok('102,06' in g.locator(side).last.inner_text(), 'pund regnes om'); bilde('2strong')
    g.locator('#imp_nei').tap(); ok(g.locator('#imp_velg').count() == 1, 'avbryt lagrer ingenting')
    N = 700; fil('hevy.csv', hevy(N)); g.wait_for_selector('#imp_ja'); bilde('3hevy')
    ok(g.evaluate("(()=>{const e=document.querySelector('.page:not(.out):last-child .pgbody');return e.scrollWidth<=e.clientWidth&&!e.querySelector('b b, .small b')})()"), 'ingen sidelengs rulling, og HTML i øvelsesnavn vises som tekst')
    t0 = time.time(); g.locator('#imp_ja').tap(); g.wait_for_selector('.notice.info', timeout=150000); print('     %d økter lagret på %.1f s' % (N, time.time() - t0)); bilde('4ferdig')
    ok('%d økter' % N in g.locator('.notice.info').inner_text(), 'alle er lagret')
    g.reload(); g.wait_for_timeout(3000); g.locator('nav.tabs button', has_text='Fremgang').tap(); g.wait_for_timeout(800); g.locator('#v-fremgang [data-per=alt]').first.tap(); g.wait_for_timeout(1500)
    tx = g.locator('#v-fremgang').inner_text(); m = re.search(r'(?im)^økter\s+(\d+)', tx); ok(m and int(m.group(1)) >= N, 'etter ny start teller Fremgang alle øktene, ikke bare de 300 nyeste (%s)' % (m.group(1) if m else tx[:600])); bilde('5alt'); aapne()
    fil('hevy.csv', hevy(N)); g.wait_for_selector('#imp_nei'); t = g.locator(side).last.inner_text(); ok('0 nye økter' in t and 'finnes fra før' in t and not g.locator('#imp_ja').count(), 'samme fil igjen gir ingen dubletter')
    g.locator('#imp_nei').tap(); ok('(%d økter)' % N in g.locator('#imp_angre').inner_text(), 'alle øktene kan angres, også over 300'); g.locator('#imp_angre').tap(); g.wait_for_selector('.notice.info', timeout=150000); g.wait_for_timeout(500)
    ok('angret' in g.locator('.notice.info').inner_text() and not g.locator('#imp_angre').count(), 'importen kan angres'); bilde('5angret')
    fil('strong.csv', STRONG); g.locator('#imp_ja').tap(); g.wait_for_selector('.notice.info')
    for _ in range(2): g.locator('.page:not(.out) .pgback').last.tap(); g.wait_for_timeout(700)
    ok(g.evaluate("Object.keys(__D().workouts).filter(k=>/^imp-/.test(k)).length") == 1, 'bare den siste importen ligger igjen')
    g.locator('nav.tabs button', has_text='Fremgang').tap(); bilde('6fremgang'); print('FEIL:' if F else 'Ingen feil', F[:6]); b.close()
_sys.exit(1 if F else 0)
