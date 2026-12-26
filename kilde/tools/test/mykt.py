"""Måler om overgangene i appen er myke. Krever mk.py --siste 0 og testserveren (PORT=…), numpy og pillow.

  mykt.py                        alt, begge temaer (ca. 7 min)
  mykt.py faner ark              bare disse gruppene (mykt.py --liste viser navnene)
  mykt.py --bare "Fremgang"      bare overganger med dette i navnet
  mykt.py --tema paper           ett tema (std eller paper)
  mykt.py --uten-fart            bare bilder (ingen måling av layout shift og lange oppgaver)
  mykt.py --remser MAPPE         lagrer en filmremse per overgang (med det største hoppet merket)
  mykt.py --ut FIL               skriver tabellen til en fil i tillegg

To runder per tema:
  bilder  Klokka står stille og alle animasjoner flyttes for hånd, 8 ms om gangen. For hvert par nabobilder deles skjermen i ruter,
          og en rute «hopper» når det meste av endringen dens (over halvparten) skjer mellom to bilder. En myk overgang fordeler den på mange bilder.
  fart    (bare siste tema, tida er den samme i alle) Vanlig klokke med 4× tregere CPU: layout shift og lange oppgaver fra PerformanceObserver. 3D-figuren er av her (den tegnes av CPU-en på testmaskinen).

Kolonner: hopp = så mye av skjermen som hopper i samme bilde. tom = innhold på det tommeste bildet, sett mot det minste av før og etter.
lys = brått lysere/mørkere enn både før og etter fra ett bilde til det neste (0–255; rolig demping bak et ark teller ikke). felt = px toppfelt/fanelinje flytter seg (ikke når talltastaturet er oppe) (P = toppfeltet blinker).
shift = layout shift. lang = lengste oppgave i ms (ved oppstart er grensa åtte ganger høyere, fordi hele appen leses inn da). Avslutter med 1 ved FEIL. «treg» (over 50 ms, under grensa) er bare et varsel."""
import argparse, base64, io, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from common import URL, launch_args
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('grupper', nargs='*'); ap.add_argument('--bare', default=''); ap.add_argument('--tema', default='std,paper')
ap.add_argument('--uten-fart', action='store_true'); ap.add_argument('--bare-fart', action='store_true'); ap.add_argument('--liste', action='store_true'); ap.add_argument('--remser'); ap.add_argument('--ut')
ap.add_argument('--hopp', type=float, default=17); ap.add_argument('--tom', type=float, default=.45); ap.add_argument('--lys', type=float, default=14)
ap.add_argument('--shift', type=float, default=.05); ap.add_argument('--lang', type=float, default=200)
A = ap.parse_args()
W, H, RW, RH = 393, 852, 12, 26
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']

FAST = """(()=>{const y=new Date().getFullYear();for(const a of [y,y+1])localStorage.setItem('coach.xmasHello.'+a,'1');localStorage.setItem('coach.xmas',JSON.stringify({on:false}));
window.__STUBOPT={echo:true};
window.__ls=[];window.__lo=[];try{new PerformanceObserver(l=>l.getEntries().forEach(e=>__ls.push([e.value,(e.sources||[]).map(s=>s.node&&s.node.nodeType===1?s.node.tagName.toLowerCase()+(s.node.id?'#'+s.node.id:'')+(typeof s.node.className==='string'&&s.node.className?'.'+s.node.className.split(' ').join('.'):''):'').filter(Boolean).slice(0,2).join(' ')]))).observe({type:'layout-shift',buffered:true});
new PerformanceObserver(l=>l.getEntries().forEach(e=>__lo.push(e.duration))).observe({type:'longtask'})}catch(e){}})();"""
# Myk rulling går på ekte tid i nettleseren og må følge den styrte klokka
RULL = """(()=>{const P=Element.prototype;for(const n of ['scrollTo','scrollBy']){const o=P[n];P[n]=function(a){if(a&&a.behavior==='smooth'){const el=this,y0=el.scrollTop,y1=Math.max(0,Math.min(el.scrollHeight-el.clientHeight,(n==='scrollBy'?y0:0)+(a.top||0))),t0=Date.now();
 clearInterval(el._ri);el._ri=setInterval(()=>{const t=Math.min(1,(Date.now()-t0)/350);el.scrollTop=y0+(y1-y0)*(1-Math.pow(1-t,3));if(t>=1)clearInterval(el._ri)},8);return}return o.apply(this,arguments)}}
 const s=P.scrollIntoView;P.scrollIntoView=function(o){return s.call(this,o&&o.behavior?Object.assign({},o,{behavior:'auto'}):o)}})();"""
STEG = """D=>{let n=0;for(const a of document.getAnimations({subtree:true})){if(a._t===undefined){a._t=0;try{a.pause();a.currentTime=0}catch(e){}}else a._t+=D;
 let e=Infinity;try{e=a.effect.getComputedTiming().endTime}catch(x){}if(e!==Infinity)n++;try{if(e!==Infinity&&a._t>=e)a.finish();else a.currentTime=a._t}catch(x){}}
 const r=q=>{const x=document.querySelector(q);if(!x)return null;const b=x.getBoundingClientRect();return b.height?[b.left,b.top,b.width,b.height]:null};return [n,[r('header.topbar'),r('header .brand'),r('#btnSettings'),document.documentElement.classList.contains('kp-open')?null:r('nav.tabs')]]}"""
UTE = """;(function(){var c0=window.supabase.createClient;window.supabase.createClient=function(){var s=c0(),cb=[],inne=null,se={user:{id:'u1',email:'test@example.com'}};s.auth.onAuthStateChange=function(f){cb.push(f)};s.auth.getSession=function(){return Promise.resolve({data:{session:inne}})};
s.auth.signInWithPassword=function(){inne=se;setTimeout(function(){cb.forEach(function(f){f('SIGNED_IN',se)})},30);return Promise.resolve({data:{session:se},error:null})};return s}})();"""


class Side:
    """Én fane i nettleseren. fart=False: styrt klokke og bilder. fart=True: ekte klokke, 4× tregere CPU."""
    def __init__(s, b, tema, fart, ute=False, ekstra='', goto=True, tre=True):
        s.fart, s.tema, s.b, s.holdt = fart, tema, b, None
        s.c = b.new_context(viewport={'width': W, 'height': H}, is_mobile=True, has_touch=True)
        th = '' if tema == 'std' else tema
        s.c.add_init_script(FAST + ("localStorage.setItem('coach.theme','%s');" % th) + ekstra + ('delete window.DecompressionStream;' if fart or not tre else '') + ('' if fart else RULL))
        s.g = s.c.new_page(); s.g.set_default_timeout(20000); s.cdp = s.c.new_cdp_session(s.g)
        s.g.on('pageerror', lambda e: FEIL.append('JS: ' + str(e)[:200]))
        s.g.route('**/version.json*', lambda r: r.abort())
        fix = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fix.js'), encoding='utf-8').read()
        if th: s.g.route('**/fix.js', lambda r: r.fulfill(body=fix.replace('"theme": ""', '"theme": "%s"' % th, 1), content_type='text/javascript; charset=utf-8'))
        if ute: s.g.route('**/stub.js', lambda r: r.fulfill(body=open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stub.js'), encoding='utf-8').read() + UTE, content_type='text/javascript; charset=utf-8'))
        if fart: s.cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        else: s.c.clock.install(); s.c.clock.pause_at(time.time() + 1); s.cdp.send('Animation.enable'); s.cdp.send('Animation.setPlaybackRate', {'playbackRate': 0})  # ingen animasjon rekker å løpe i ekte tid før den styres
        if goto: s.apne()
    def apne(s, ro=True):
        s.g.goto(URL)
        if ro: s.ro(2600, 600)
    def js(s, q, *a): return s.g.evaluate(q, *a)
    def hold(s, monster):
        """Holder igjen filer (treg nedlasting) til slipp()."""
        s.holdt = []; s.monster = monster; s.g.route(monster, lambda r: s.holdt.append(r) if s.holdt is not None else r.continue_())
    def slipp(s):
        h, s.holdt = s.holdt or [], None
        for r in h:
            try: r.continue_()
            except Exception: pass
        s.g.unroute(s.monster)
    def steg(s, ms):
        s.c.clock.run_for(ms); return s.js(STEG, ms)
    def ro(s, ms=700, ekte=30):
        """La alt bli ferdig før neste måling."""
        if s.fart: s.g.wait_for_timeout(ms * .6 + 150); return
        n = max(1, ms // 100)
        for i in range(n):
            s.steg(100)
            if i in (0, n // 2): s.g.wait_for_timeout(ekte)
    def bilde(s): return Image.open(io.BytesIO(base64.b64decode(s.cdp.send('Page.captureScreenshot', {'format': 'jpeg', 'quality': 80, 'optimizeForSpeed': True})['data']))).convert('RGB')
    def vent(s, q, n=80):
        """Venter i ekte tid (nedlasting) til q er sann, og lar klokka gå litt."""
        for _ in range(n):
            if s.js(q): return True
            if s.fart: s.g.wait_for_timeout(60)
            else: s.g.wait_for_timeout(40); s.steg(8)
        return False
    def mal(s, navn, gjor, lengde=560, slag='', klar=None, omr=None):
        """Mål én overgang. gjor = JS-tekst eller funksjon. klar = vent på dette (nedlasting) mens bildene tas. omr = regn bare på dette elementet."""
        if A.bare and A.bare.lower() not in navn.lower():
            gjor() if callable(gjor) else s.js(gjor); klar and s.vent(klar); s.ro(); return
        k = (navn, s.tema)
        if k not in RES: RES[k] = {}; REKKE.append(k)
        if s.fart:
            s.js("()=>{if(window.__ls)__ls.length=__lo.length=0}"); gjor() if callable(gjor) else s.js(gjor); klar and s.vent(klar); s.g.wait_for_timeout(lengde + 200)
            ls, lo = s.js("()=>[__ls,__lo]"); RES[k].update(shift=sum(x[0] for x in ls), kilde=max(ls, key=lambda x: x[0])[1] if ls else '', lang=max(lo or [0]), oppstart=navn.startswith(('Start', 'Tregt'))); return
        B = [s.bilde()]; felt = [s.js(STEG, 0)[1]]; gjor() if callable(gjor) else s.js(gjor)
        t, ro = 0, 0
        if klar:
            for _ in range(200):
                s.g.wait_for_timeout(25); s.steg(8)
                if s.js(klar): break
            else: FEIL.append(navn + ': ventet forgjeves på ' + klar)
            B.append(s.bilde())
        while t < lengde:
            D = 8 if t < 240 else 16 if t < 320 or klar else 32
            n, f = s.steg(D); t += D; felt.append(f); B.append(s.bilde()); ro = ro + 1 if n == 0 and B[-1].tobytes() == B[-2].tobytes() else 0
            if ro > 7 and t > 260: break
        if slag != 'gar': s.ro(700); B.append(s.bilde())  # figuren går videre: da sier bildet 0,7 s senere ingenting
        felt.append(s.js(STEG, 0)[1])
        ut = s.js("q=>{const e=[...document.querySelectorAll(q)].filter(x=>x.offsetWidth).pop();if(!e)return null;const b=e.getBoundingClientRect();return [Math.max(0,b.left),Math.max(0,b.top),Math.min(innerWidth,b.right),Math.min(innerHeight-80,b.bottom)]}", omr) if omr else None
        RES[k].update(regn(B, felt, slag, ut)); A.remser and remse(B, RES[k], navn, s.tema)
    def slutt(s): s.c.close()


def regn(B, felt, slag, ut=None):
    if ut: B = [b.crop([int(v) for v in ut]) for b in B]
    F = [np.asarray(b.reduce(2), dtype=np.int16) for b in B]; h, w = F[0].shape[:2]
    rh, rw = (RH, RW) if not ut else (max(4, h // 16), max(4, w // 16)); ys = [round(i * h / rh) for i in range(rh)]; xs = [round(i * w / rw) for i in range(rw)]
    ant = np.add.reduceat(np.add.reduceat(np.ones((h, w)), ys, 0), xs, 1)
    S = np.array([np.add.reduceat(np.add.reduceat(np.abs(F[i] - F[i - 1]).max(2), ys, 0), xs, 1) / ant for i in range(1, len(F))])
    vei = S.sum(0); hopp = ((S > 4) & (S >= .5 * vei)).mean((1, 2)) * 100; i = int(hopp.argmax())
    def kant(f): g = (f if ut else f[50:-45]).mean(2); return float(np.abs(np.diff(g, axis=0)).mean() + np.abs(np.diff(g, axis=1)).mean())
    K = [kant(f) for f in F]; L = [float(f.mean()) for f in F]; bunn = min(K[0], K[-1])
    lo, hi = min(L[0], L[-1]), max(L[0], L[-1]); lys = max([min(abs(L[i] - L[i - 1]), max(lo - L[i], L[i] - hi, 0)) for i in range(1, len(L))])
    flytt = 0
    for a in felt:
        for x, y in zip(a, felt[0]):
            if x and y: flytt = max(flytt, max(abs(p - q) for p, q in zip(x, y)))
    top = False
    if slag == 'fane':
        hd = [f[:28] for f in F]; top = bool(max(np.abs(x - hd[0]).max(2).mean() for x in hd) > 1.5 + np.abs(hd[-1] - hd[0]).max(2).mean())
    return dict(hopp=float(hopp[i]), nr=i + 1, tom=min(K) / bunn if bunn > .4 else 1.0, tomnr=int(np.argmin(K)), lys=lys, felt=flytt, top=top, n=len(B))


def remse(B, r, navn, tema):
    os.makedirs(A.remser, exist_ok=True); n = len(B); nr = r['nr']
    v = sorted(set([0, n - 1, nr - 1, nr, min(n - 1, nr + 1), r['tomnr']] + [round(i * (n - 1) / 7) for i in range(8)]))
    w, h = 196, 426; I = Image.new('RGB', ((w + 6) * len(v), h + 18), '#888'); d = ImageDraw.Draw(I)
    for i, j in enumerate(v):
        I.paste(B[j].resize((w, h)), (i * (w + 6), 18)); d.text((i * (w + 6) + 4, 3), '%d%s%s' % (j, '  HOPP %.0f%%' % r['hopp'] if j == nr and r['hopp'] >= A.hopp else '', '  tomt' if j == r['tomnr'] and r['tom'] < A.tom else ''), fill='white')
    I.save(os.path.join(A.remser, '%s - %s.jpg' % (tema, navn.replace('/', '-').replace(':', ''))), quality=82)


# ---------- Gruppene ----------
def fane(v): return "document.querySelector('#tabs [data-view=%s]').click()" % v
def klikk(q, n=0): return "document.querySelectorAll(%r)[%d].click()" % (q, n)
def tekst(q, t): return "[...document.querySelectorAll(%r)].find(b=>b.textContent.includes(%r)).click()" % (q, t)
LUKK = "document.querySelector('#sheetClose').click()"
TILBAKE = "[...document.querySelectorAll('#pageHost .page:not(.out) .pgback')].pop().click()"
NAVN = dict(idag='I dag', matvarer='Matvarer', oppskrifter='Oppskrifter', trening='Trening', fremgang='Fremgang')
KLAR3D = "(()=>{const k=[...document.querySelectorAll('.extre')].pop();return !!(k&&k.classList.contains('klar'))})()"
KROPP = "(()=>{const k=[...document.querySelectorAll('.krp')].filter(x=>x.offsetWidth).pop();return !!(k&&k.classList.contains('klar'))})()"
def fjern(col, id_, js): return "()=>{const d=JSON.parse(JSON.stringify((__D()[%r]||{})[%s]||null));(%s)(d);__remote(%r,%s,d)}" % (col, id_, js, col, id_)

def g_start(b, tema, fart):
    s = Side(b, tema, fart, goto=False)
    if fart: s.mal('Start: intro til app', lambda: s.apne(False), 2600); s.slutt(); return
    s.apne(False); s.g.wait_for_timeout(300); s.ro(900, 200); s.mal('Start: intro til app', '1', 1100); s.slutt()

def g_innlogging(b, tema, fart):
    s = Side(b, tema, fart, ute=True)
    s.mal('Innlogging: ny bruker', "document.querySelector('#authSwitch').click()"); s.ro(); s.js("document.querySelector('#authSwitch').click()"); s.ro()
    s.js("()=>{document.querySelector('#authEmail').value='test@example.com';document.querySelector('#authPw').value='hemmelig-test'}")
    s.mal('Innlogging: logg inn til app', "document.querySelector('#authForm button[type=submit]').click()", 1300); s.slutt()

def g_faner(b, tema, fart):
    s = Side(b, tema, fart); s.ro(1600, 300); R = ['idag', 'matvarer', 'oppskrifter', 'trening', 'fremgang']
    for x, y in list(zip(R, R[1:])) + list(zip(R[::-1], R[::-1][1:])): s.mal('Fane: %s til %s' % (NAVN[x], NAVN[y]), fane(y), 420, 'fane'); s.ro()
    s.slutt()

def g_trening(b, tema, fart):
    s = Side(b, tema, fart); s.js(fane('trening')); s.ro()
    s.mal('Trening: velg Push', klikk('[data-split=Push]')); s.ro(); s.mal('Trening: legg til øvelse', klikk('.expchip:not(.on)')); s.ro(); s.js(klikk('.expchip:not(.on)')); s.ro()
    s.js("()=>{const r=document.querySelector('.setrow');r.scrollIntoView({block:'center'});for(const [f,v] of [['w','60'],['r','8']]){const i=r.querySelector('input[data-f='+f+']');i.value=v;i.dispatchEvent(new Event('input',{bubbles:true}));i.dispatchEvent(new Event('change',{bubbles:true}))}}"); s.ro()
    s.mal('Trening: huk av sett', klikk('.exrow .setno'), 800); s.ro(1200); s.mal('Trening: nytt sett', klikk('.addset')); s.ro()
    s.js("document.querySelector('#v-trening').scrollTop=0"); s.mal('Trening: til Statistikk', klikk('[data-trtab=stats]')); s.ro(); s.mal('Trening: til Logg', klikk('[data-trtab=logg]')); s.slutt()

def g_sider(b, tema, fart):
    s = Side(b, tema, fart); P = ".page:not(.out) .pgbody button"
    s.mal('Side: Innstillinger inn', klikk('#btnSettings')); s.ro()
    for t in ('Aktivitet og trening', 'Tekststørrelse', 'Hjelp og kontakt'):
        if s.js("t=>[...document.querySelectorAll('.page .pgbody button')].some(b=>b.textContent.includes(t))", t): s.mal('Side: %s inn' % t, tekst(P, t)); s.ro(); s.mal('Side: %s ut' % t, TILBAKE); s.ro()
        else: FEIL.append('fant ikke siden ' + t)
    s.mal('Side: Innstillinger ut', TILBAKE); s.ro(); s.js(fane('trening')); s.ro()
    s.mal('Side: Øvelser inn', klikk('[data-snar=ovelser]')); s.ro(900, 400); s.js(TILBAKE); s.ro()
    s.mal('Side: Programmer inn', klikk('[data-snar=prog]')); s.ro(); s.slutt()
    s = Side(b, tema, fart, tre=False); s.js(fane('trening')); s.ro(); s.js(klikk('[data-split=Push]')); s.ro(); s.js(klikk('.expchip:not(.on)')); s.ro(); s.mal('Side: Tren nå inn', klikk('[data-lg=guide]')); s.ro(); s.mal('Side: Tren nå ut', TILBAKE); s.slutt()

def g_ark(b, tema, fart):
    s = Side(b, tema, fart, tre=False)
    s.mal('Ark: Loggfør mat opp', klikk('#btnLogFood')); s.ro(); s.mal('Ark: Loggfør mat ned', LUKK); s.ro(); s.js(fane('matvarer')); s.ro()
    s.mal('Ark: matvare opp', klikk('#prodList [data-pid]')); s.ro(); s.mal('Ark: matvare ned', LUKK); s.ro(); s.js(fane('trening')); s.ro(); s.js(klikk('[data-split=Push]')); s.ro()
    s.mal('Ark: Legg til øvelse opp', klikk('.addexbtn')); s.ro(); s.mal('Ark: øvelse i øvelsesvelgeren', klikk('.sheet [data-xprev]'), 900); s.ro(); s.js(LUKK); s.ro()
    s.js(fane('trening')); s.js(klikk('[data-trtab=stats]')); s.ro(); s.mal('Ark: økt opp', klikk('#v-trening [data-wid]')); s.slutt()

def g_mat(b, tema, fart):
    s = Side(b, tema, fart, ekstra="localStorage.setItem('__rpcLat','120');")
    s.js(klikk('#btnLogFood')); s.ro(); S = "v=>{const q=document.querySelector(%r);q.focus();q.value=v;q.dispatchEvent(new Event('input',{bubbles:true}))}"
    s.js(S % '#ff_q', 'kyll'); s.ro(1500); s.mal('Mat: søk, én bokstav til', lambda: s.js(S % '#ff_q', 'kylli'), 900); s.ro(1200)
    s.mal('Mat: søk til mengde', tekst('.sheet .li', 'Kylling'), 800); s.ro(); s.mal('Mat: loggfør', klikk('#af_go'), 900); s.ro(2500)
    s.js(fane('matvarer')); s.ro(); s.js(S % '#prodSearch', 'kyll'); s.ro(1500); s.mal('Matvarer: søk, én bokstav til', lambda: s.js(S % '#prodSearch', 'kylli'), 900); s.ro(1200)
    s.mal('Matvarer: tøm søket', lambda: s.js(S % '#prodSearch', ''), 400); s.ro(); s.js('document.activeElement.blur()'); s.mal('Matvarer: Mest brukt til A–Å', klikk('[data-pm=az]'), 400); s.slutt()

def g_innhold(b, tema, fart):
    s = Side(b, tema, fart)
    if not fart: s.hold('**/ex/3d/*')
    s.js(fane('fremgang')); s.ro(900, 300); s.js("()=>{const v=document.querySelector('#v-fremgang'),k=v.querySelector('.pgtop');v.scrollTop+=k.getBoundingClientRect().top-90}"); s.ro()
    if not fart: s.mal('Innhold: kroppskartet kommer', s.slipp, 400, klar=KROPP, omr='.krp'); s.ro()
    s.mal('Innhold: Fremgang, uke til måned', klikk('#v-fremgang [data-per=maned]')); s.ro(); s.mal('Innhold: velg muskel', klikk('#v-fremgang [data-msel=CHEST]')); s.ro(); s.js(klikk('#v-fremgang [data-msel=""]')); s.ro()
    s.mal('Innhold: ny økt fra databasen', "()=>{const w=__D().workouts,k=Object.keys(w).sort((a,b)=>w[a].date<w[b].date?1:-1)[3],n=JSON.parse(JSON.stringify(w[k]));n.id='ny-test';n.date=new Date().toISOString().slice(0,10);__remote('workouts','ny-test',n)}", 800, klar="true"); s.ro()
    s.js("document.querySelector('#v-fremgang').scrollTop=0"); s.ro(); s.mal('Innhold: ny vekt fra databasen', "()=>{const d=new Date().toISOString().slice(0,10);__remote('weights',d,{date:d,kg:79.4,weightKg:79.4})}", 800); s.ro()
    s.js(fane('idag')); s.ro()
    s.mal('Innhold: måltid fra databasen', "()=>{const D=__D().days,k=Object.keys(D).sort(),d=new Date().toISOString().slice(0,10),n=JSON.parse(JSON.stringify(D[k[k.length-1]]));n.date=d;const f=JSON.parse(JSON.stringify(D[k[k.length-2]].meals[0]));f.id='m-ny';n.meals=(D[d]?n.meals:[]).concat([f]);__remote('days',d,n)}", 900); s.ro()
    s.js(fane('trening')); s.ro(); s.js(klikk('[data-snar=ovelser]')); s.ro(1200, 700); L = "v=>{const q=document.querySelector('#lb_q');q.focus();q.value=v;q.dispatchEvent(new Event('input',{bubbles:true}))}"
    s.js(L, 'ben'); s.ro(900, 700); s.mal('Innhold: øvelsessøk, én bokstav til', lambda: s.js(L, 'benk'), 400); s.slutt()
    if fart: return
    s = Side(b, tema, fart); s.js(fane('trening')); s.ro(); s.js(klikk('[data-snar=ovelser]')); s.ro(1200, 500); s.js(L, 'bench press'); s.ro(700, 500)
    s.hold('**/ex/3d/*'); s.js("document.querySelector('.lbk').click()"); s.ro(1000, 500); s.mal('Innhold: stillbilde til 3D-figur', s.slipp, 460, klar=KLAR3D, omr='.extre', slag='gar'); s.slutt()

def g_treg(b, tema, fart):
    for v, n in (('idag', 'I dag'), ('matvarer', 'Matvarer'), ('fremgang', 'Fremgang')):
        s = Side(b, tema, fart, ekstra="sessionStorage.setItem('coach.splash','1');localStorage.setItem('__lat','1500');localStorage.setItem('pt.view','%s');" % v, goto=False); s.apne(False)
        if fart: s.mal('Tregt nett: %s kommer' % n, '1', 2600); s.slutt(); continue
        s.g.wait_for_timeout(300); s.ro(1300, 100); s.mal('Tregt nett: %s kommer' % n, '1', 1000); s.slutt()

def g_skrift(b, tema, fart):
    """Skriftene i designet skal være hentet mens introen vises, og ingen skal hentes først når en fane åpnes."""
    if fart or tema == 'std' or (A.bare and A.bare.lower() not in 'skrift'): return
    k = ('Skrift: klar før introen er borte', tema); REKKE.append(k); s = Side(b, tema, fart, goto=False); hentet = []; s.g.on('request', lambda r: '.woff2' in r.url and hentet.append(r.url)); s.apne(False); s.g.wait_for_timeout(700); s.ro(1000, 100)
    ok = s.js("['700 20px Caveat','20px \"Patrick Hand\"'].every(f=>document.fonts.check(f))"); n = len(hentet); s.ro(1500, 200)
    for v in ('trening', 'fremgang', 'oppskrifter', 'matvarer'): s.js(fane(v)); s.ro(600, 100)
    RES[k] = dict(merk=('' if ok else 'ikke lastet ved oppstart ') + ('' if len(hentet) == n else '%d hentes sent' % (len(hentet) - n))); s.slutt()

GR = dict(start=g_start, innlogging=g_innlogging, faner=g_faner, trening=g_trening, sider=g_sider, ark=g_ark, mat=g_mat, innhold=g_innhold, treg=g_treg, skrift=g_skrift)
if A.liste: print(' '.join(GR)); sys.exit()
RES, REKKE, FEIL = {}, [], []

def dom(r):
    f = []
    if r.get('hopp', 0) >= A.hopp: f.append('hopp')
    if r.get('tom', 1) < A.tom: f.append('tom')
    if r.get('lys', 0) >= A.lys: f.append('lys')
    if r.get('felt', 0) > .6 or r.get('top'): f.append('felt')
    if r.get('shift', 0) >= A.shift: f.append('shift')
    if r.get('lang', 0) > (A.lang * 8 if r.get('oppstart') else A.lang): f.append('lang')
    if r.get('merk', '').strip(): f.append(r['merk'].strip())
    return f

t0 = time.time()
with sync_playwright() as p:
    a = launch_args(); a['args'] = list(a.get('args') or []) + GL; b = p.chromium.launch(**a)
    for tema in A.tema.split(','):
        for n in A.grupper or GR:
            for fart in ([] if A.bare_fart else [False]) + ([] if A.uten_fart or tema != A.tema.split(',')[-1] else [True]):
                t = time.time()
                try: GR[n](b, tema, fart)
                except Exception as e:
                    FEIL.append('%s %s stoppet: %s' % (tema, n, str(e).split('\n')[0][:200]))
                    for c in list(b.contexts): c.close()
                print('… %s %s %s %.0f s' % (tema, n, 'fart' if fart else 'bilder', time.time() - t), file=sys.stderr, flush=True)
    b.close()
L = ['%-5s %-38s %5s %5s %4s %5s %6s %5s  %s' % ('tema', 'overgang', 'hopp%', 'tom', 'lys', 'felt', 'shift', 'lang', '')]; nf = 0
for k in REKKE:
    r = RES[k]; f = dom(r); nf += bool(f)
    def v(n, fm): return fm % r[n] if n in r else '–'
    L.append('%-5s %-38s %5s %5s %4s %5s %6s %5s  %s' % (k[1], k[0], v('hopp', '%.0f'), v('tom', '%.2f'), v('lys', '%.0f'), v('felt', '%.0f') + ('P' if r.get('top') else ''), v('shift', '%.3f'), v('lang', '%.0f'),
             'FEIL ' + ', '.join(f) + (' [' + r['kilde'] + ']' if 'shift' in f and r.get('kilde') else '') if f else 'OK' + (' (treg)' if r.get('lang', 0) > 50 else '')))
L += ['FEIL ' + x for x in dict.fromkeys(FEIL)] + ['%d overganger, %d FEIL, %.0f s' % (len(REKKE), nf + len(set(FEIL)), time.time() - t0)]
print('\n'.join(L))
if A.ut: open(A.ut, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
sys.exit(bool(nf or FEIL))
