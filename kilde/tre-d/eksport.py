"""Samler alle øvelser -> coach/ex/3d, ex/cv, kilde/src/exercises-art.js og panelets liste. python3 eksport.py [--uten-bilder]"""
import sys;sys.path.insert(0,'/home/claude/m3')
import json,re,gzip,os,glob,hashlib,shutil,io,base64
R='/home/claude/coach/';A=json.load(open('/tmp/all.json'));D={}
for f in sorted(glob.glob('/home/claude/m3/ov/ut_*.json')):
    if 'eksempel' in f: continue
    D.update(json.load(open(f)))
for q in('Dumbbell Zottman curl','Dumbbell Zottman preacher curl'):
    if q in D: D[q]['o']=1
from tempo import juster
D={n:juster(n,d) for n,d in D.items()}
nv=[x['n'] for x in A];mangler=[n for n in nv if n not in D];print('har',len(nv)-len(mangler),'mangler',len(mangler),mangler[:12])
def slug(n): return re.sub(r'-+','-',re.sub(r'[^a-z0-9]+','-',n.lower().replace('’',''))).strip('-')
S={};br={}
for n in nv:
    s=slug(n);br[s]=br.get(s,0)+1;S[n]=s if br[s]==1 else f'{s}-{br[s]}'
os.makedirs(R+'ex/3d',exist_ok=True);os.makedirs(R+'ex/cv',exist_ok=True);shutil.copy('/home/claude/m3/web/figur.bin',R+'ex/3d/figur.bin')
def kort(v): # færre siffer: 0,1 mm holder
    return round(v,4)
h=hashlib.sha256(open(R+'ex/3d/figur.bin','rb').read())
for n in nv:
    if n in D:
        b=gzip.compress(json.dumps(D[n],separators=(',',':')).encode(),9,mtime=0);h.update(b);open(f'{R}ex/3d/{S[n]}.bin','wb').write(b)
V=h.hexdigest()[:8];json.dump(dict(v=V,antall=len(D)),open(R+'kilde/src/tre.json','w'))
CV={n:'cv/'+S[n] for n in nv if n in D}
open(R+'kilde/src/exercises-art.js','w').write('/* Øvelsene tegnes av den samme 3D-figuren (ex/3d/). Stillbildene ligger i ex/cv/<slug>a.webp og t.webp.\n * Lages av kilde/tre-d/eksport.py. Navn i øvelsesbanken → bilde. */\nwindow.COACH_EX_CANVA = '+json.dumps(CV,ensure_ascii=False,indent=0,separators=(',',':'))+';\n')
LX={x['name']:x for x in json.load(open('/tmp/L.json'))};GR=dict(bryst='Bryst',rygg='Rygg',skuldre='Skuldre',biceps='Biceps',triceps='Triceps',forside='Forside lår',bakside='Bakside og sete',legger='Legger',mage='Mage og kjerne',trapes='Trapes og underarm',hel='Helkropp')
json.dump(dict(ovelser=[dict(n=x['n'],g=GR[x['g']],s=', '.join(LX.get(x['n'],{}).get('aliases',[])[:4]),**(dict(b='ex/cv/'+S[x['n']]+'t.webp',f=S[x['n']]) if x['n'] in D else {})) for x in A],sjekk=[dict(t='Personvernside',u='Kontakt-e-post mangler fortsatt',ok=False),dict(t='Beskyttelse mot lekkede passord',u='Må slås på i Supabase',ok=False),dict(t='Innlogging, sikkerhetskopi og sletting av konto',u='På plass',ok=True)]),open('/home/claude/panel/panel/ovelser.json','w'),ensure_ascii=False,separators=(',',':'))
print('data',sum(os.path.getsize(f) for f in glob.glob(R+'ex/3d/*'))//1024,'kB')
if '--uten-bilder' in sys.argv: sys.exit()
from playwright.sync_api import sync_playwright;from PIL import Image
only=set(sys.argv[1:])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.goto('http://localhost:8860/test2.html');g.evaluate('init(960,840)')
    for i,n in enumerate(nv):
        if n not in D or (only and n not in only): continue
        g.evaluate("([d])=>{mo.tema({accent:'#ff7a2e'});sett(d)}",[D[n]]);m=Image.open(io.BytesIO(base64.b64decode(g.evaluate('([t])=>vis(t,null)',[D[n].get('th',.35)]).split(',')[1]))).convert('RGBA')
        m.resize((640,560),Image.LANCZOS).save(f'{R}ex/cv/{S[n]}a.webp',quality=80,method=5)
        x0,y0,x1,y1=m.getchannel('A').point(lambda v:255 if v>150 else 0).getbbox();s=int(max(x1-x0,y1-y0)*1.08);cx,cy=(x0+x1)//2,(y0+y1)//2;t=Image.new('RGBA',(s,s));t.paste(m.crop((cx-s//2,cy-s//2,cx-s//2+s,cy-s//2+s)));t.resize((152,152),Image.LANCZOS).save(f'{R}ex/cv/{S[n]}t.webp',quality=58,alpha_quality=60,method=6)
        if i%100==0: print(i,flush=True)
    b.close()
print('bilder',sum(os.path.getsize(f) for f in glob.glob(R+'ex/cv/*'))//1024,'kB')
