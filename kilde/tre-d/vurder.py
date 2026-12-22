"""Vurderingsark: python3 vurder.py <gruppe> ["Navn" ...] -> /tmp/v/<gruppe>_<nn>.png (6 øvelser per ark) og /tmp/v/<gruppe>.txt med leddvinkler.
Rad: hovedvinkel fase 0, .5, 1 | snudd 90 grader fase 0 og 1."""
import sys,json,io,base64,os,numpy as np;from playwright.sync_api import sync_playwright;from PIL import Image,ImageDraw,ImageFont
g_=sys.argv[1];only=sys.argv[2:];d=json.load(open(f'/home/claude/m3/ov/ut_{g_}.json'));N=[n for n in open(f'/home/claude/m3/ov/liste_{g_}.txt').read().split('\n') if n in d and(not only or n in only)];w=250;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14);os.makedirs('/tmp/v',exist_ok=True);T=[]
JS="""([t])=>{vis(t,null);const F=Coach3D.fig(),h=F,S=mo,P={},crs=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];for(const s of 'LR')for(const n of ['upperarm01.','lowerarm01.','wrist.','upperleg01.','lowerleg01.','foot.']){const i=h.bones.indexOf(n+s),b=i*4,p=h.ledd[i];let q0=S.Q[b],u=[S.Q[b+1],S.Q[b+2],S.Q[b+3]],d0=S.D[b],e=[S.D[b+1],S.D[b+2],S.D[b+3]];const l=q0*q0+u[0]*u[0]+u[1]*u[1]+u[2]*u[2],c=crs(u,p),k=c.map((x,m)=>x+q0*p[m]),r=crs(u,k),f=crs(u,e);P[n+s]=p.map((x,m)=>x+(2*r[m]+2*(q0*e[m]-d0*u[m]+f[m]))/l)}return P}"""
def v(a,b,c):
    a,b,c=map(np.array,(a,b,c));p,q=a-b,c-b;return int(round(np.degrees(np.arccos(np.clip(p@q/np.linalg.norm(p)/np.linalg.norm(q),-1,1)))))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.goto('http://localhost:8860/test2.html');g.evaluate(f'init({w*2},{w*2})')
    for s in range(0,len(N),6):
        L=N[s:s+6];W=Image.new('RGB',(5*w,len(L)*(w+18)),(26,21,17));D=ImageDraw.Draw(W)
        for i,n in enumerate(L):
            y=i*(w+18);g.evaluate('([d])=>sett(d)',[d[n]]);D.rectangle((0,y,5*w,y+17),fill=(60,48,38));D.text((4,y+1),n+'   muskler: '+', '.join(f'{k} {x}' for k,x in d[n]['m'].items()),fill='white',font=F);az=d[n]['az'];r=[]
            for c,(t,a) in enumerate(((0,az),(.5,az),(1,az),(0,az+90 if az<90 else az-90),(1,az+90 if az<90 else az-90))):
                m=Image.open(io.BytesIO(base64.b64decode(g.evaluate('([t,a])=>vis(t,a)',[t,a]).split(',')[1]))).convert('RGBA').resize((w,w),Image.LANCZOS);W.paste(m,(c*w,y+18),m)
            for t in(0,.25,.5,.75,1):
                P=g.evaluate(JS,[t])
                if P['wrist.L']: r.append((t,*[v(P[a+S],P[b_+S],P[c+S]) for a,b_,c in(('upperarm01.','lowerarm01.','wrist.'),('upperleg01.','lowerleg01.','foot.')) for S in 'LR'],round(100*(P['wrist.L'][0]-P['wrist.R'][0]))))
            T.append(n+' | t, albue V/H, kne V/H (180=strak), avstand mellom håndledd i cm sidelengs (minus = krysset): '+' ; '.join(' '.join(map(str,q)) for q in r))
        f=f'/tmp/v/{g_}_{"ny" if only else ""}{s//6:02d}.png';W.save(f);print(f,'; '.join(L),flush=True)
    b.close()
open(f'/tmp/v/{g_}{"_ny" if only else ""}.txt','w').write('\n'.join(T))
