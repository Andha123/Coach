"""python3 kjor.py <fil i ov/ uten .py> ["Øvelse" ...]  -> bygger, sjekker og lager bildeark /tmp/<fil>_<n>.png
Hver rad = én øvelse: fase 0, 0.5, 1 i valgt vinkel + fase 0 og 1 rett fra siden (az 90)."""
import sys,importlib,json,os
sys.path[:0]=['/home/claude/m3','/home/claude/m3/ov']
import pickle,numpy as np
import lib
from bake import MAN,bake,Kit
from strak import strak,dyp
def maksvri(d):
    r=0
    for b,v in zip(KB_,d['b']):
        if len(v)>1 and 'finger' not in b: q=np.array(v)[:,:4];r=max(r,np.degrees(2*np.arccos(np.clip((q[1:]*q[:-1]).sum(1),-1,1))).max())
    return r
from bake import KB as KB_
M=importlib.import_module(sys.argv[1]);navn=[a for a in sys.argv[2:] if a[0]!='-'];o={};feil=0
if not navn and '-alt' not in sys.argv: print('Alle',len(lib.E),'øvelser i fila (gi navn for færre)')
for n,(f,m) in lib.E.items():
    if navn and n not in navn: continue
    try:
        o[n],ms=bake(f,9,m,strak(n),dyp(n))
        if maksvri(o[n])>88: o[n],ms=bake(f,25,m,strak(n),dyp(n)) # raske vridninger trenger tettere prøver
    except Exception as e: print('FEIL',n,repr(e));feil+=1;continue
    lav=0
    for t in(0,.5,1): V=MAN.pose(f(Kit(),t));lav=min(lav,V[:,2].min())
    adv=([f'når ikke fram: {ms}'] if any(v>.02 for v in ms.values()) else [])+([f'under gulvet: {lav:.2f} m'] if lav<-.02 else [])
    if adv: print('OBS',n,'; '.join(adv))
ut=f'/home/claude/m3/ov/ut_{sys.argv[1]}.json'
gm=json.load(open(ut)) if navn and os.path.exists(ut) else {};gm.update(o);json.dump(gm,open(ut,'w'),separators=(',',':'),ensure_ascii=False);print('OK',len(o),'feil',feil,'->',ut)
if '-nobilde' in sys.argv: sys.exit()
from playwright.sync_api import sync_playwright;from PIL import Image,ImageDraw;import io,base64
w=300;R=5;N=list(o)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.on('pageerror',lambda e:print('FEIL',e));g.goto('http://localhost:8860/test2.html');g.evaluate(f'init({w},{w})')
    for s in range(0,len(N),6):
        W=Image.new('RGB',(5*w,min(6,len(N)-s)*(w+18)),(26,21,17));D=ImageDraw.Draw(W)
        for r,n in enumerate(N[s:s+6]):
            g.evaluate('([d])=>sett(d)',[o[n]]);D.text((6,r*(w+18)+3),n,fill='white')
            for c,(t,az) in enumerate(((0,None),(.5,None),(1,None),(0,90),(1,90))):
                m=Image.open(io.BytesIO(base64.b64decode(g.evaluate('([t,a])=>vis(t,a)',[t,az]).split(',')[1]))).convert('RGBA');W.paste(m,(c*w,r*(w+18)+18),m)
        W.save(f'/tmp/{sys.argv[1]}_{s//6}.png');print(f'/tmp/{sys.argv[1]}_{s//6}.png',N[s:s+6])
    b.close()
