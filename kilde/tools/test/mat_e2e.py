"""Regresjon for matloggen: enheter, søk og skann uten nett, redigering av varer, midnatt og hurtiglogging.
Krever mk.py --siste 0 og en server i denne mappen.  PORT=8765 python3 mat_e2e.py [test …]"""
import os, sys
HER = os.path.dirname(os.path.abspath(__file__))
from common import PORT, launch_args
from playwright.sync_api import sync_playwright
# Samme oppsett (SEED, mk, day …) som stabil_mat.py, uten å kjøre testene der.
exec(open(os.path.join(HER, 'stabil_mat.py'), encoding='utf-8').read().split('\nT={}')[0].replace('only=sys.argv[1:]', ''))
only = sys.argv[1:]
T = {}
def t(f): T[f.__name__] = f; return f

UTEN_NETT = '''()=>{const s=window.coachSupabase,e={message:'TypeError: Load failed'};s.rpc=()=>Promise.resolve({data:null,error:e});s.functions.invoke=()=>Promise.resolve({data:null,error:e});
const f=s.from.bind(s);s.from=n=>n==='docs'?f(n):{select(){return this},ilike(){return this},limit(){return Promise.resolve({data:null,error:e})}}}'''
def uten_nett(p): p.context.route('**/*openfoodfacts.org/**', lambda r: r.abort()); p.evaluate(UTEN_NETT)
def vare(p, id, **kw):
    """Legg en vare i databasen før siden lastes på nytt."""
    v = dict(id=id, name=id, brand='', basis='g', state='ferdig', status='bruker', version=1, history=[], source={'type': 'bruker', 'name': 'Lagt inn selv'},
             per100=dict(kcal=200, protein=10, carbs=20, sugars=1, fat=8, satFat=1, fiber=1, salt=1)); v.update(kw)
    p.evaluate("v=>{const D=window.__D();D.products[v.id]=v;localStorage.setItem('__D',JSON.stringify(D))}", v)
def last(p, view='idag'): p.reload(); p.wait_for_selector('#v-%s > *' % view, state='attached', timeout=20000); p.wait_for_timeout(1000)
def tekst(p, sel): return p.evaluate("s=>[...document.querySelectorAll(s)].map(e=>e.innerText).join(' | ')", sel)
def finn(p, q, slot=None):
    jsclick(p, '.addbtn[data-addslot="%s"]' % slot if slot else '#btnLogFood'); p.wait_for_selector('#ff_q'); p.fill('#ff_q', q); p.wait_for_timeout(900)
def velg(p, navn):
    p.evaluate("n=>[...document.querySelectorAll('#ff_res .li')].find(b=>b.textContent.includes(n)).click()", navn); p.wait_for_selector('#af_go'); p.wait_for_timeout(200)

@t
def enhet_i_matvarer(b, port):
    p = mk(b, port, view='matvarer'); jsclick(p, '[data-pm=az]'); p.wait_for_timeout(300)
    r = p.evaluate("()=>{const o={h:(document.querySelector('.perhd')||{}).innerText||''};for(const x of document.querySelectorAll('.prow')){const n=x.querySelector('.t1').innerText;if(/Lettmelk|smoothie|Laks/.test(n))o[n]=x.querySelector('.t2').innerText}return o}")
    return 'per 100 g' not in r['h'] and 'per 100 ml' in r['Lettmelk'] and 'per stk' in r['Hjemmelaget smoothie'] and 'per 100 g' in r['Laks'], r
@t
def endre_antall_pizzastykker(b, port):
    p = mk(b, port); vare(p, 'pz', name='Testpizza', portions=[dict(key='stor-stk', label='stykke stor', short='stk stor', g=120)]); last(p)
    finn(p, 'Testpizza'); velg(p, 'Testpizza'); jsclick(p, '#af_go'); p.wait_for_timeout(700)
    p.evaluate("()=>{const i=[...document.querySelectorAll('[data-item]')].find(r=>r.innerText.includes('Testpizza')).querySelector('input');i.value='3';i.dispatchEvent(new FocusEvent('blur'))}"); p.wait_for_timeout(700)
    i = [i for m in day(p)['meals'] for i in m['items'] if i['name'] == 'Testpizza'][0]
    return i['amount'] == 3 and abs(i['values']['kcal'] - 720) < .1, (i['amount'], i['values']['kcal'], tekst(p, '#toastHost'))
@t
def endret_stkvekt_endrer_ikke_gammel_mat(b, port):
    p = mk(b, port); vare(p, 'bar', name='Testbar', unitWeights={'stk': 50}); last(p)
    finn(p, 'Testbar'); velg(p, 'Testbar'); jsclick(p, '#af_go'); p.wait_for_timeout(700)
    vare(p, 'bar', name='Testbar', unitWeights={'stk': 100}); last(p)
    p.evaluate("()=>{const i=[...document.querySelectorAll('[data-item]')].find(r=>r.innerText.includes('Testbar')).querySelector('input');i.value='2';i.dispatchEvent(new FocusEvent('blur'))}"); p.wait_for_timeout(700)
    i = [i for m in day(p)['meals'] for i in m['items'] if i['name'] == 'Testbar'][0]
    return abs(i['values']['kcal'] - 200) < .1, i['values']['kcal']
@t
def ml_vare_med_porsjon(b, port):
    p = mk(b, port); vare(p, 'saft', name='Testsaft', basis='ml', servingSize=250); last(p)
    finn(p, 'Testsaft'); velg(p, 'Testsaft'); jsclick(p, '[data-u=porsjon]'); p.wait_for_timeout(200)
    x = tekst(p, '#af_res'); return '= 125 ml' in x, x
@t
def sok_uten_nett_sier_fra(b, port):
    p = mk(b, port); uten_nett(p); finn(p, 'zzkake'); x = tekst(p, '#ff_res'); p.evaluate("()=>document.querySelector('#sheetClose').click()"); p.wait_for_timeout(400)
    jsclick(p, '[data-view=matvarer]'); p.wait_for_timeout(300); p.fill('#prodSearch', 'zzkake'); p.wait_for_timeout(1200); y = tekst(p, '#prodMvt')
    return 'Fant ikke' not in x and 'nett' in x and 'Fant ikke' not in y and 'nett' in y, (x, y)
@t
def skann_uten_nett_sier_fra(b, port):
    p = mk(b, port, **{'coach.scanMode': 'photo'}); uten_nett(p)
    with p.expect_file_chooser() as fc: jsclick(p, '#btnLogFood'); p.wait_for_selector('#ff_scan'); jsclick(p, '#ff_scan')
    from PIL import Image; import io; o = io.BytesIO(); Image.new('RGB', (40, 40)).save(o, 'PNG')
    fc.value.set_files(files=[dict(name='a.png', mimeType='image/png', buffer=o.getvalue())]); p.wait_for_selector('#sf_code', timeout=15000)
    p.evaluate("()=>{document.querySelector('#sf_code').value='7038010009457';document.querySelector('#sf_go').click()}"); p.wait_for_timeout(1500)
    x = tekst(p, '#sheetBg'); return 'Fant ikke varen' not in x and 'nett' in x and p.locator('#sc_retry').count() == 1, x
@t
def rediger_kan_tomme_felt(b, port):
    p = mk(b, port, view='matvarer'); vare(p, 'x1', name='Testfelt', servingSize=30, barcode='7038010009457', packageSize=500, aliases=['feilnavn']); last(p, 'matvarer')
    p.fill('#prodSearch', 'Testfelt'); p.wait_for_timeout(400); jsclick(p, '#prodList [data-pid]'); p.wait_for_selector('#pEdit'); jsclick(p, '#pEdit'); p.wait_for_selector('#pf')
    p.evaluate("()=>{for(const k of ['pf_serving','pf_barcode','pf_pkg','pf_aliases'])document.querySelector('#'+k).value='';document.querySelector('#pf button[type=submit]').click()}"); p.wait_for_timeout(700)
    v = p.evaluate("()=>window.__D().products.x1"); r = {k: v.get(k) for k in ('servingSize', 'barcode', 'packageSize', 'aliases')}; return not any(r.values()), r
@t
def vare_per_stk_viser_tall_per_stk(b, port):
    p = mk(b, port); jsclick(p, '#btnLogFood'); p.wait_for_selector('#ff_own'); jsclick(p, '#ff_own'); p.wait_for_selector('#qp')
    p.evaluate("()=>{document.querySelector('[data-b=stk]').click();for(const [k,v] of [['qp_name','Testbolle'],['qp_kcal','1200'],['qp_protein','30'],['qp_carbs','100'],['qp_fat','70']])document.querySelector('#'+k).value=v;document.querySelector('#qp_go').click()}"); p.wait_for_timeout(1200)
    jsclick(p, '[data-view=matvarer]'); p.fill('#prodSearch', 'Testbolle'); p.wait_for_timeout(500); jsclick(p, '#prodList [data-pid]'); p.wait_for_selector('#pEdit'); a = tekst(p, '#sheetBg .label')
    jsclick(p, '#pEdit'); p.wait_for_selector('#pf'); k = p.input_value('#pf_kcal'); p.evaluate("()=>{document.querySelector('#pf_kcal').value='1000';document.querySelector('#pf button[type=submit]').click()}"); p.wait_for_timeout(700)
    v = p.evaluate("()=>Object.values(window.__D().products).find(x=>x.name==='Testbolle')"); kc = v['per100']['kcal'] * v['unitWeights']['stk'] / 100
    return 'Per stk' in a.replace('PER STK', 'Per stk') and '1 200' in a.replace('\xa0', ' ') and k == '1200' and abs(kc - 1000) < .1 and v.get('perStk'), (a[:80], k, kc)
@t
def oppskrift_null_porsjoner(b, port):
    p = mk(b, port, view='oppskrifter'); jsclick(p, '.rmain'); p.wait_for_selector('#rl_go'); p.evaluate("()=>{const i=document.querySelector('#rl_por');i.value='0';i.dispatchEvent(new Event('input'));document.querySelector('#rl_go').click()}"); p.wait_for_timeout(500)
    n = len([m for m in day(p)['meals'] if m['name'] == 'Testgryte']); return n == 0 and p.locator('#rl_go').count() == 1, (n, tekst(p, '#rl_msg'))
@t
def strekkode_blander_ikke_varer(b, port):
    p = mk(b, port, **{'coach.scanMode': 'photo'}); vare(p, 'k1', name='Kvarg', brand='Q', barcode='7038010009457'); last(p)
    p.evaluate("()=>{window.coachSupabase.functions.invoke=()=>Promise.resolve({data:{found:true,product:{name:'Kvarg',brand:'Q',basis:'g',barcode:'7038010013966',per100:{kcal:99,protein:9,carbs:9,fat:3}}},error:null})}")
    with p.expect_file_chooser() as fc: jsclick(p, '#btnLogFood'); p.wait_for_selector('#ff_scan'); jsclick(p, '#ff_scan')
    from PIL import Image; import io; o = io.BytesIO(); Image.new('RGB', (40, 40)).save(o, 'PNG')
    fc.value.set_files(files=[dict(name='a.png', mimeType='image/png', buffer=o.getvalue())]); p.wait_for_selector('#sf_code', timeout=15000)
    p.evaluate("()=>{document.querySelector('#sf_code').value='7038010013966';document.querySelector('#sf_go').click()}"); p.wait_for_timeout(1500)
    x = tekst(p, '.afsub'); return '99 kcal' in x, x
@t
def midnatt_med_appen_oppe(b, port):
    p = mk(b, port); p.clock.install(); p.reload(); p.wait_for_selector('.datenav'); p.clock.run_for(3000)
    p.clock.set_system_time(p.evaluate("()=>{const d=new Date();d.setDate(d.getDate()+1);d.setHours(0,1,0,0);return d.getTime()/1000}")); p.clock.run_for(90000); x = tekst(p, '.datenav .d')
    a = p.evaluate("()=>new Date().getDate()"); return 'I dag' in x and ('%d.' % a) in x, x
@t
def kamera_nektet(b, port):
    p = mk(b, port); p.evaluate("()=>{Object.defineProperty(navigator,'mediaDevices',{value:{getUserMedia:()=>Promise.reject(new DOMException('nei','NotAllowedError'))},configurable:true})}")
    jsclick(p, '#btnLogFood'); p.wait_for_selector('#ff_scan'); jsclick(p, '#ff_scan'); p.wait_for_timeout(1200)
    x = tekst(p, '#sheetBg'); return 'Innstillinger' in x and p.locator('#cd_photo, #cam_photo').count() == 1 and p.locator('#cam_code').count() == 1, x
@t
def ett_trykk_logger_sist_brukte_mengde(b, port):
    p = mk(b, port); jsclick(p, '.addbtn[data-addslot=frokost]'); p.wait_for_selector('#ff_q'); p.wait_for_timeout(400)
    n0 = len(names(p)); t0 = tekst(p, '#ff_res'); p.evaluate("()=>{const x=[...document.querySelectorAll('#ff_res [data-quick]')].find(b=>b.closest('.frow').innerText.includes('Havregryn'));x.click();x.click()}"); p.wait_for_timeout(900)
    n = names(p); ny = n[-1]; jsclick(p, '#toastAct'); p.wait_for_timeout(600); etter = names(p)
    return len(n) == n0 + 1 and ny == 'Havregryn:80' and len(etter) == n0, (t0[:160], n, len(etter))
@t
def samme_maltid_som_sist(b, port):
    p = mk(b, port); p.evaluate("()=>{const D=window.__D(),d=Object.keys(D.days)[0],x=JSON.parse(JSON.stringify(D.days[d]));const g=new Date(d+'T12:00:00');g.setDate(g.getDate()-1);const y=g.toISOString().slice(0,10);x.date=y;D.days={};D.days[y]=x;localStorage.setItem('__D',JSON.stringify(D))}"); last(p)
    n0 = len(p.evaluate("t=>(window.__D().days[t]||{meals:[]}).meals", p.t)); jsclick(p, '.addbtn[data-addslot=lunsj]'); p.wait_for_selector('#ff_same'); x = tekst(p, '#ff_same'); p.evaluate("()=>{const b=document.querySelector('#ff_same');b.click();b.click()}"); p.wait_for_timeout(900)
    n = names(p); ids = [i['id'] for m in day(p)['meals'] for i in m['items']]; jsclick(p, '#toastAct'); p.wait_for_timeout(600)
    return n0 == 0 and sorted(n) == ['Laks:150', 'Ris, kokt:200'] and 'i5' not in ids and len(day(p)['meals']) == 0, (x, n)
@t
def urimelig_mengde_i_listen(b, port):
    p = mk(b, port); p.evaluate("()=>{const i=document.querySelector('[data-item=i1] input');i.value='80000';i.dispatchEvent(new FocusEvent('blur'))}"); p.wait_for_timeout(700)
    x = tekst(p, '#toastHost'); jsclick(p, '#toastAct'); p.wait_for_timeout(700); return '80 kg' in x and items(p)['i1'] == 80 and p.input_value('[data-item=i1] input') == '80', (x, items(p)['i1'])

if __name__ == '__main__':
    feil = 0
    with sync_playwright() as pw:
        b = pw.chromium.launch(**launch_args())
        for n, f in T.items():
            if only and n not in only: continue
            try: ok, info = f(b, PORT)
            except Exception as e: ok, info = False, 'KRASJ ' + str(e).split('\n')[0][:200]
            js = [e for c in b.contexts for q in c.pages for e in q.__dict__.get('errs', [])]
            if js: ok = False
            feil += not ok; print('OK  ' if ok else 'FEIL', n, str(info)[:330], js[:2] or '', flush=True)
            for c in b.contexts: c.close()
        b.close()
    sys.exit(1 if feil else 0)
