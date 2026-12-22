"""Regresjon for mat, vekt, kondisjon og profil med tregt nett (stub.js: __lat, __rpcLat, __failCol, __failSet).
Krever mk.py --siste 0 og en server i denne mappen.  PORT=8765 python3 stabil_mat.py [bokstaver]"""
import sys
from common import PORT, launch_args
from playwright.sync_api import sync_playwright
PORTS={'ETTER':PORT}
only=sys.argv[1:] 
SEED='''(o)=>{const D=window.__D();const now=new Date();const t=new Date(now-now.getTimezoneOffset()*6e4).toISOString().slice(0,10);
const P=D.products;const it=(id,pid,a)=>{const p=P[pid];const v={};for(const k in p.per100)v[k]=p.per100[k]==null?null:p.per100[k]*a/100;return{id,productId:pid,name:p.name,per100:p.per100,basis:p.basis||'g',state:'ferdig',unit:'g',amount:a,qty:a,values:v}};
const c=new Date(now-3*36e5).toISOString();
D.days={};D.days[t]={date:t,meals:[{id:'mA',type:'frokost',name:'Havregrøt',status:'bekreftet',createdAt:c,items:[it('i1','p-test-00',80),it('i2','p-test-08',60),it('i3','p-test-09',120),it('i4','p-test-10',50)]},{id:'mB',type:'lunsj',name:'Laks',status:'bekreftet',createdAt:c,items:[it('i5','p-test-05',150)]},{id:'mC',type:'lunsj',name:'Ris',status:'bekreftet',createdAt:c,items:[it('i6','p-test-06',200)]}]};
D.recipes={r1:{id:'r1',name:'Testgryte',kind:'oppskrift',aliases:[],defaultMealType:'middag',currentVersion:1,versions:[{version:1,portions:2,items:[{key:'kyl',productId:'p-test-04',amount:400,unit:'g'}],createdAt:c}],variants:[]}};
localStorage.setItem('__D',JSON.stringify(D));localStorage.setItem('coach.xmasHello.2026','1');for(const k in o)localStorage.setItem(k,o[k]);return t}'''
def mk(b,port,view='idag',lat=0,**ls):
    cx=b.new_context(viewport={'width':393,'height':852},is_mobile=True,has_touch=True,device_scale_factor=1,locale='nb-NO',reduced_motion='reduce')
    p=cx.new_page(); p.errs=[]; p.on('pageerror',lambda e:p.errs.append(str(e)))
    u='http://localhost:%d/index.html'%port
    p.goto(u); p.wait_for_selector('.datenav',timeout=20000)
    pre=ls.pop('pre',None)
    p.t=p.evaluate(SEED,{**{'pt.view':view},**ls})
    if pre: p.evaluate(pre)
    p.reload(); p.wait_for_selector('#v-%s > *'%view,state='attached',timeout=20000); p.wait_for_timeout(1200)
    p.evaluate("l=>localStorage.setItem('__lat',l)",str(lat))
    return p
def day(p): return p.evaluate("t=>window.__D().days[t]",p.t)
def items(p): return {i['id']:i['amount'] for m in day(p)['meals'] for i in m['items']}
def names(p): return [i['name']+':'+str(i['amount']) for m in day(p)['meals'] for i in m['items']]
def jsclick(p,sel): p.evaluate("s=>{const e=document.querySelector(s);if(!e)throw Error('mangler '+s);e.click()}",sel)
def openadd(p,name,slot='middag'):
    jsclick(p,'.addbtn[data-addslot="%s"]'%slot); p.wait_for_selector('#ff_q'); p.fill('#ff_q',name); p.wait_for_timeout(300)
    p.evaluate("n=>[...document.querySelectorAll('#ff_res [data-pid]')].find(b=>b.textContent.includes(n)).click()",name); p.wait_for_selector('#af_go')
T={}
def t(f): T[f.__name__]=f; return f

@t
def a_mengde_og_sletting_samtidig(b,port):
    p=mk(b,port,lat=400)
    p.evaluate("()=>{const i=document.querySelector('[data-item=i1] input');i.value='100';i.dispatchEvent(new FocusEvent('blur'));document.querySelector('[data-delitem=i2]').click()}"); p.wait_for_timeout(4500)
    x=items(p); return x.get('i1')==100 and 'i2' not in x, x
@t
def b_to_mengder_raskt(b,port):
    p=mk(b,port,lat=400)
    p.evaluate("()=>{for(const [k,v] of [['i1','100'],['i5','99']]){const i=document.querySelector('[data-item='+k+'] input');i.value=v;i.dispatchEvent(new FocusEvent('blur'))}}"); p.wait_for_timeout(4500)
    x=items(p); return x.get('i1')==100 and x['i5']==99, x
@t
def c_dobbelttrykk_kryss_sletter_en(b,port):
    p=mk(b,port,lat=60)
    r=p.locator('[data-delitem=i2]'); r.scroll_into_view_if_needed(); r=r.bounding_box(); X,Y=r['x']+r['width']/2,r['y']+r['height']/2
    # Andre trykk 120 ms etter at raden er borte, på samme sted (gjøres i siden, så en treg maskin ikke forskyver det)
    p.evaluate("""([x,y])=>{const tap=()=>{const e=document.elementFromPoint(x,y).closest('button');window.__traff=e&&(e.dataset.delitem||e.dataset.delmeal);e&&e.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,clientX:x,clientY:y}))};
      const iv=setInterval(()=>{if(!document.querySelector('[data-item=i2]')){clearInterval(iv);setTimeout(tap,120)}},5);tap()}""",[X,Y]); p.wait_for_timeout(2500)
    x=items(p); t=p.evaluate("()=>window.__traff"); return len(x)==5 and t=='i3', (t,x)

@t
def d_angre_vare_beholder_annen_endring(b,port):
    p=mk(b,port,lat=50)
    jsclick(p,'[data-delitem=i2]'); p.wait_for_selector('#toastAct')
    p.evaluate("()=>{const i=document.querySelector('[data-item=i1] input');i.value='100';i.dispatchEvent(new FocusEvent('blur'))}"); p.wait_for_timeout(600)
    jsclick(p,'#toastAct'); p.wait_for_timeout(900); x=items(p); return x.get('i1')==100 and x.get('i2')==60, x
@t
def e_loggfor_dobbelt_via_hurtigvalg(b,port):
    p=mk(b,port,lat=500); openadd(p,'Pasta')
    p.evaluate("()=>{document.querySelector('#af_go').click();setTimeout(()=>document.querySelector('[data-q]').click(),200);setTimeout(()=>{const g=document.querySelector('#af_go');g&&g.click()},300)}"); p.wait_for_timeout(5000)
    n=[x for x in names(p) if 'Pasta' in x]; return n==['Pasta, kokt:100'], n
@t
def f_treg_lagring_lukker_ikke_nytt_ark(b,port):
    p=mk(b,port,lat=700); openadd(p,'Pasta')
    jsclick(p,'#af_go'); p.wait_for_timeout(100); jsclick(p,'#sheetClose'); p.wait_for_timeout(450)
    jsclick(p,'.addbtn[data-addslot="kvelds"]'); p.wait_for_selector('#ff_q'); p.fill('#ff_q','eg'); p.wait_for_timeout(3500)
    return p.locator('#ff_q').count()==1 and any('Pasta' in x for x in names(p)), p.locator('#ff_q').count()
@t
def g_to_varer_paa_rad(b,port):
    p=mk(b,port,lat=1300); openadd(p,'Pasta'); jsclick(p,'#af_go'); jsclick(p,'#sheetClose'); p.wait_for_timeout(400)
    openadd(p,'Skyr'); jsclick(p,'#af_go'); p.wait_for_timeout(9500); n=names(p); return any('Pasta' in x for x in n) and any('Skyr' in x for x in n), n
@t
def h_kondisjon_dobbel(b,port):
    p=mk(b,port,view='trening',lat=500); jsclick(p,'[data-tt=kondisjon]'); p.wait_for_selector('#cd_min')
    p.evaluate("()=>{const i=document.querySelector('#cd_min');i.value='33';i.dispatchEvent(new Event('input',{bubbles:true}));document.querySelector('#cd_save').click()}")
    for _ in range(4): p.wait_for_timeout(400); p.evaluate("()=>{const b=document.querySelector('#cd_save');b&&b.click()}")
    p.wait_for_timeout(4000); n=p.evaluate("()=>Object.values(window.__D().workouts).filter(w=>w.cardio&&w.cardio.durationMin==33).length"); return n==1 and p.input_value('#cd_min')=='', n
@t
def i_oppskriftsark_beholder_valg(b,port):
    p=mk(b,port,view='oppskrifter',lat=300); 
    jsclick(p,'[data-rid=r1]'); p.wait_for_selector('#rl_por')
    p.evaluate("()=>{const a=document.querySelector('#rl_por');a.value='3';a.dispatchEvent(new Event('input',{bubbles:true}));const s=document.querySelector('#rl_type');s.value='lunsj';s.dispatchEvent(new Event('change',{bubbles:true}));window.dispatchEvent(new Event('x'));document.dispatchEvent(new Event('visibilitychange'))}")
    p.wait_for_timeout(2500); v=[p.input_value('#rl_por'),p.input_value('#rl_type')]; return v==['3','lunsj'], v
@t
def j_gamle_treff_i_nytt_sok(b,port):
    p=mk(b,port,__rpcLat='900'); jsclick(p,'#btnLogFood'); p.wait_for_selector('#ff_q'); p.fill('#ff_q','kylling'); p.wait_for_timeout(400); jsclick(p,'#sheetClose'); p.wait_for_timeout(450)
    jsclick(p,'#btnLogFood'); p.wait_for_selector('#ff_q'); p.fill('#ff_q','zzbanan'); p.wait_for_timeout(700); 
    x=p.locator('#ff_res [data-mvt],#ff_res [data-off]').count(); return x==0, x
@t
def k_matvarer_treff_etter_tomt_sok(b,port):
    p=mk(b,port,view='matvarer',__rpcLat='500'); p.fill('#prodSearch','kylling'); p.wait_for_timeout(400); p.fill('#prodSearch',''); p.wait_for_timeout(2500)
    x=p.locator('#prodMvt .li').count(); return x==0, x
@t
def l_kalkulator_uten_skritt(b,port):
    p=mk(b,port); jsclick(p,'#btnGoals'); p.wait_for_selector('#cl_age')
    p.evaluate("()=>{for(const [k,v] of [['cl_age','30'],['cl_h','180'],['cl_w','82'],['cl_steps','']]){const e=document.querySelector('#'+k);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}document.querySelector('#cl_apply').click()}"); p.wait_for_timeout(800)
    m=p.evaluate("()=>{const e=document.querySelector('#cl_msg');return e?e.textContent:''}"); a=p.evaluate("()=>window.__D().meta.profile.age"); return a==30 and not m, (m,a)
def tapsel(p,sel):
    r=p.locator(sel).first; r.scroll_into_view_if_needed(); x=r.bounding_box(); p.touchscreen.tap(x['x']+x['width']/2,x['y']+x['height']/2)
@t
def m_profilside_overskriver_ikke_nye_maal(b,port):
    p=mk(b,port,pre="()=>{const D=window.__D();Object.assign(D.meta.profile,{age:30,heightCm:180,kcalTarget:3456,proteinTarget:150});localStorage.setItem('__D',JSON.stringify(D))}")
    jsclick(p,'#btnSettings'); p.wait_for_timeout(500); jsclick(p,'#pg_goals'); p.wait_for_selector('#s_calc2'); p.wait_for_timeout(400)
    jsclick(p,'#s_calc2'); p.wait_for_selector('#cl_steps'); p.evaluate("()=>{const e=document.querySelector('#cl_steps');e.value='8000';document.querySelector('#cl_apply').click()}"); p.wait_for_timeout(800)
    k1=p.evaluate("()=>window.__D().meta.profile.kcalTarget"); p.evaluate("()=>document.querySelector('#pf_form').requestSubmit()"); p.wait_for_timeout(500); k2=p.evaluate("()=>window.__D().meta.profile.kcalTarget"); return k1!=3456 and k1==k2, (k1,k2)
@t
def n_oppstart_uten_nett_viser_ikke_velkommen(b,port):
    p=mk(b,port); p.evaluate("()=>localStorage.setItem('__failCol','meta')"); p.reload(); p.wait_for_timeout(3500); x=p.locator('.onb').count(); return x==0, x
@t
def o_samme_vare_to_ganger(b,port):
    p=mk(b,port); openadd(p,'Pasta'); jsclick(p,'#af_go'); p.wait_for_timeout(900); openadd(p,'Pasta'); jsclick(p,'#af_go'); p.wait_for_timeout(400)
    m=p.evaluate("()=>document.querySelector('#af_msg')?.textContent||''"); jsclick(p,'#af_go'); p.wait_for_timeout(500); n=[x for x in names(p) if 'Pasta' in x]; return len(n)==2 and 'force' not in m, (m,n)
def builder(p):
    jsclick(p,'#btnLogFood'); p.wait_for_selector('#ff_build'); jsclick(p,'#ff_build'); p.wait_for_selector('#mb_add')
    for n in ['Laks','Ris']:
        jsclick(p,'#mb_add'); p.wait_for_selector('#ff_q'); p.fill('#ff_q',n); p.wait_for_timeout(300); p.evaluate("n=>[...document.querySelectorAll('#ff_res [data-pid]')].find(b=>b.textContent.includes(n)).click()",n); p.wait_for_selector('#mb_go')
    p.wait_for_timeout(500)
@t
def p_maltidsbygger_bytte_felt_med_talltastatur(b,port):
    p=mk(b,port); builder(p); tapsel(p,'[data-mbg="0"]'); p.wait_for_timeout(400); 
    for k in '90': p.evaluate("k=>document.querySelector('.kp [data-kpk=\"'+k+'\"]').click()",k)
    p.evaluate("()=>document.querySelector('.kp [data-kpn=\"1\"]').click()"); p.wait_for_timeout(500)
    o=p.locator('.kp.in').count(); f=p.evaluate("()=>document.querySelector('.kpfocus')?.dataset.mbg"); v=p.input_value('[data-mbg="0"]'); return o==1 and f=='1' and v=='90',(o,f,v)
@t
def q_maltidsbygger_loggfor_rett_etter_tall(b,port):
    p=mk(b,port); builder(p); p.evaluate("()=>document.querySelectorAll('[data-mbg]').forEach(e=>{e.readOnly=false;delete e.dataset.kp;e.setAttribute('data-kp','decimal')})")
    # fysisk mus: mousedown gir blur/change før slipp
    p.evaluate("()=>{const e=document.querySelector('[data-mbg=\"0\"]');e.focus();e.select()}"); p.keyboard.type('77'); g=p.locator('#mb_go'); g.scroll_into_view_if_needed(); r=g.bounding_box(); p.mouse.click(r['x']+50,r['y']+20); p.wait_for_timeout(900)
    n=names(p); return 'Laks:77' in n, n
@t
def r_lagre_egen_vare_dobbelttrykk(b,port):
    p=mk(b,port,lat=400); jsclick(p,'#btnLogFood'); p.wait_for_selector('#ff_own'); jsclick(p,'#ff_own'); p.wait_for_selector('#qp')
    p.evaluate("()=>{for(const [k,v] of [['qp_name','Testkake'],['qp_kcal','200'],['qp_protein','5'],['qp_carbs','20'],['qp_fat','10']])document.querySelector('#'+k).value=v;document.querySelector('#qp_go').click();setTimeout(()=>document.querySelector('#qp_go').click(),100)}"); p.wait_for_timeout(300)
    m=p.evaluate("()=>document.querySelector('#qp_msg')?.textContent||''"); p.wait_for_timeout(2500); n=p.evaluate("()=>Object.values(window.__D().products).filter(x=>x.name=='Testkake').length"); return m=='' and n==1,(m,n)
@t
def s_alt_registrert_sletter_ikke_ny_mat(b,port):
    p=mk(b,port,lat=500); openadd(p,'Pasta'); jsclick(p,'#af_go'); jsclick(p,'#sheetClose'); p.wait_for_timeout(380); p.evaluate("()=>document.querySelector('#dayComplete').click()"); p.wait_for_timeout(4500)
    n=names(p); return any('Pasta' in x for x in n) and day(p).get('complete')==True, (n,day(p).get('complete'))
@t
def u_natt_flytter_til_ny_dag(b,port):
    p=mk(b,port); p.evaluate("()=>{const D0=Date,off=864e5;class D2 extends D0{constructor(...a){a.length?super(...a):super(D0.now()+off)}static now(){return D0.now()+off}};window.Date=D2;document.dispatchEvent(new Event('visibilitychange'))}"); p.wait_for_timeout(700)
    x=p.inner_text('.datenav .d'); return x.startswith('I dag'), x
@t
def v_lukk_ark_apner_ikke_tastatur(b,port):
    p=mk(b,port,view='matvarer'); p.focus('#prodSearch'); p.evaluate("()=>document.querySelector('#prodList [data-pid]').click()"); p.wait_for_timeout(500); jsclick(p,'#sheetClose'); p.wait_for_timeout(300)
    x=p.evaluate("()=>document.activeElement.id"); return x!='prodSearch', x
@t
def w_forlater_appen_midt_i_tall(b,port):
    p=mk(b,port); p.evaluate("()=>{const i=document.querySelector('[data-item=i1] input');i.focus();i.value='100';Object.defineProperty(document,'visibilityState',{value:'hidden',configurable:true});document.dispatchEvent(new Event('visibilitychange'))}"); p.wait_for_timeout(500)
    x=items(p); return x['i1']==100, x['i1']
@t
def x_flere_raske_slettinger_ulike_rader(b,port):
    p=mk(b,port,lat=300); p.evaluate("()=>{document.querySelector('[data-delitem=i1]').click();document.querySelector('[data-delitem=i3]').click()}"); p.wait_for_timeout(3500); x=items(p); return sorted(x)==['i2','i4','i5','i6'],x
@t
def y_endringslogg_feiler_ikke_lagring(b,port):
    p=mk(b,port,__failSet='changes'); openadd(p,'Pasta'); jsclick(p,'#af_go'); p.wait_for_timeout(600); m=p.evaluate("()=>document.querySelector('#af_msg')?.textContent||''"); return p.locator('#af_go').count()==0,m
@t
def z_egen_vare_i_maltidsbygger(b,port):
    p=mk(b,port); builder(p); jsclick(p,'#mb_add'); p.wait_for_selector('#ff_own'); p.wait_for_timeout(400); jsclick(p,'#ff_own'); p.wait_for_selector('#qp')
    p.evaluate("()=>{for(const [k,v] of [['qp_name','Testkake'],['qp_kcal','200'],['qp_protein','5'],['qp_carbs','20'],['qp_fat','10']])document.querySelector('#'+k).value=v;document.querySelector('#qp_go').click()}"); p.wait_for_timeout(900)
    x=p.locator('.mbrow').count(); return x==3,x
@t
def A_vektark_treg_lagring(b,port):
    p=mk(b,port,view='fremgang',lat=500); jsclick(p,'#pg_addw'); p.wait_for_selector('#ws_go')
    p.evaluate("()=>{const i=document.querySelector('#ws_kg');i.value='81,4';i.dispatchEvent(new Event('input',{bubbles:true}));document.querySelector('#ws_go').click()}"); p.wait_for_timeout(100); jsclick(p,'#sheetClose'); p.wait_for_timeout(400); jsclick(p,'#btnSettings'); p.wait_for_timeout(3500)
    w=p.evaluate("t=>window.__D().weights[t]?.kg",p.t); k=p.evaluate("()=>window.__D().meta.profile"); return w==81.4 and k['weightKg']==81.4 and k['kcalTarget']==2400,(w,k)
@t
def B_tomt_kondisjonsskjema_folger_dagen(b,port):
    p=mk(b,port,view='trening'); p.evaluate("()=>localStorage.setItem('coach.cardioDraft',JSON.stringify({date:'2026-01-05',mod:'løping',min:'',km:'',hr:'',kcal:'',inc:'',intensity:'moderat',notes:''}))"); p.reload(); p.wait_for_selector('[data-tt=kondisjon]'); jsclick(p,'[data-tt=kondisjon]'); p.wait_for_selector('#cd_date'); x=p.input_value('#cd_date'); return x==p.t,x
@t
def C_mislykket_lagring_mistes_ikke(b,port):
    p=mk(b,port,__failSet='days'); p.evaluate("()=>{const i=document.querySelector('[data-item=i1] input');i.value='100';i.dispatchEvent(new FocusEvent('blur'))}"); p.wait_for_timeout(800); a=(items(p)['i1'],p.input_value('[data-item=i1] input'))
    p.evaluate("()=>{localStorage.removeItem('__failSet');window.dispatchEvent(new Event('online'))}"); p.wait_for_timeout(5000); return a==(80,'100') and items(p)['i1']==100,(a,items(p)['i1'])
with sync_playwright() as pw:
    b=pw.chromium.launch(**launch_args())
    for n,f in T.items():
        if only and n[0] not in only and not (len(only)==1 and only[0]=='etter'): continue
        for lab,port in PORTS.items():
            if only==['etter'] and lab=='FØR': continue
            try: ok,info=f(b,port)
            except Exception as e: ok,info='KRASJ',str(e).split('\n')[0][:200]
            print(lab.ljust(5),'OK  ' if ok is True else 'FEIL' if ok is False else ok, n, str(info)[:230],flush=True)
            for c in b.contexts:
                for q in c.pages:
                    if q.__dict__.get('errs'): print('   JS-feil',q.errs[:2])
                c.close()
    b.close()
