"""Felles verktøy for øvelsene. from lib import *"""
from bake import *
X=lambda s:1 if s=='L' else -1
def both(f): return {s:f(X(s)) for s in 'LR'}
mix=lambda a,b,t:(np.array(a,float)*(1-t)+np.array(b,float)*t) if not np.isscalar(a) else a*(1-t)+b*t
A3=lambda *a:np.array(a,float)
def stand(w=.16,y=0,out=.22): return both(lambda s:dict(at=[s*w,y,.075],toe=[s*out,-1,0]))
def lok(pel,pitch,p): "punkt festet til overkroppen (p målt fra hoftesenter i stående stilling: x=venstre, y=bak, z=opp)"; return np.array(pel,float)+rot([1,0,0],pitch)@np.array(p,float)
def bue(c,r,a,plan='yz'): "punkt på sirkel rundt c; a i grader, 0 = rett ned, positiv = framover (-y) (yz) eller utover mot +x (xz)"; u=math.radians(a);c=np.array(c,float);return c+(A3(0,-math.sin(u),-math.cos(u)) if plan=='yz' else A3(math.sin(u),0,-math.cos(u)))*r
E={}
def ex(n,m,az=40,el=7,r=None,th=.35,runde=False):
    """n = nøyaktig øvelsesnavn (eller liste av navn), m = {muskel:0-1}, az/el = kamera, r=[ned,stopp,opp,stopp] sekunder, th = fasen som brukes til småbildet, runde=True: spill bare 0→1 om igjen (start og slutt må være like)"""
    def d(f):
        for q in ([n] if isinstance(n,str) else n): E[q]=(f,dict(m=m,az=az,el=el,th=th,**({'r':r} if r else {}),**({'o':1} if runde else {})))
        return f
    return d
# ---------- mer utstyr (legges på Kit) ----------
def _m(f): setattr(Kit,f.__name__,f);return f
@_m
def handle(k,c,ax,w=.13): # enkelthåndtak / D-håndtak
    c=A3(*c);a=nrm(ax);k.cyl(c-a*w/2,c+a*w/2,.016,mat='g')
@_m
def ez(k,c,L=1.2,plates=(.15,),fw=(0,-1,0)): # EZ-stang langs x; fw=retningen knekken peker
    c=A3(*c);f=nrm(fw);xs=[-.36,-.24,-.13,0,.13,.24,.36];ys=[0,.0,.035,.0,.035,.0,0];P=[c+A3(x,0,0)+f*y for x,y in zip(xs,ys)];k.tube(P,.0145,'s')
    for e in(-1,1):
        k.cyl(c+A3(e*.36,0,0),c+A3(e*L/2,0,0),.02);x=.42
        for r in plates: k.plate(c+A3(e*x,0,0),(1,0,0),r);x+=.046
@_m
def smith(k,bar,plates=(.225,),x=.68,y=None,h=2.2): # smithmaskin; bar = stangas posisjon
    b=A3(*bar);y=b[1] if y is None else y
    for e in(-1,1): k.box([e*x,y,h/2],(.06,.06,h));k.box([e*x,y,.03],(.08,1.1,.06));k.cyl([e*(x-.06),y,.06],[e*(x-.06),y,h-.05],.012);k.box([e*(x-.06),y,b[2]],(.07,.06,.09),mat='a')
    k.box([0,y,h],(2*x+.06,.07,.07));k.barbell(b,L=2.0,plates=plates)
@_m
def band(k,a,b,r=.008): k.cyl(a,b,r,mat='a')
@_m
def chain(k,bar,x=.66,n=9): # kjettinger som henger fra stanga (alltid n ledd per side)
    b=A3(*bar)
    for e in(-1,1):
        for i in range(n): z=max(.02,b[2]-.05-i*.062);k.ball([e*x+(0 if b[2]-.05-i*.062>.02 else e*.03*(i%3)),b[1],z],.026,'s')
@_m
def trapbar(k,c,plates=(.225,)): # c=midten mellom håndtakene; grep ved x=±.32 langs y
    c=A3(*c);P=[c+A3(.32,-.30,0),c+A3(.62,0,0),c+A3(.32,.30,0),c+A3(-.32,.30,0),c+A3(-.62,0,0),c+A3(-.32,-.30,0)]
    k.tube(P+[P[0]],.018,'r')
    for e in(-1,1): k.cyl(c+A3(e*.32,-.30,0),c+A3(e*.32,.30,0),.017);k.cyl(c+A3(e*.62,0,0),c+A3(e*.95,0,0),.025);[k.plate(c+A3(e*(.70+.046*i),0,0),(1,0,0),r) for i,r in enumerate(plates)]
@_m
def landmine(k,g,foot=(0,-1.9,.05),plate=.17,forb=.14): # stang festet i gulvet; g=grepet i enden. returnerer retningen
    g=A3(*g);a=A3(*foot);d=nrm(g-a);k.cyl(a,g+d*forb,.0145);k.cyl(g-d*.34,g+d*forb,.024);k.plate(g-d*.28,d,plate);k.box([a[0],a[1],.04],(.24,.24,.08));return d
@_m
def dipbars(k,z=1.22,w=.29,y0=-.30,y1=.35): # dipsstativ; grep ved x=±w
    for e in(-1,1): k.cyl([e*w,y0,z],[e*w,y1,z],.02);[k.cyl([e*w,y,0],[e*w,y,z],.025,mat='r') for y in(y0+.05,y1-.05)];k.box([e*w,(y0+y1)/2,.02],(.07,y1-y0+.2,.04))
    k.box([0,y1-.05,.03],(2*w,.06,.05))
@_m
def swissball(k,c,r=.32): k.ball(c,r,'a')
@_m
def medball(k,c,r=.12): c=A3(*c);k.ball(c,r,'g');k.cyl(c-A3(0,0,.012),c+A3(0,0,.012),r*1.006,mat='a')
@_m
def plyo(k,c,size=(.6,.5,.5)): k.box([c[0],c[1],size[2]/2],size,mat='r',bev=.01);k.box([c[0],c[1],size[2]+.006],(size[0],size[1],.012),mat='p')
@_m
def straps(k,anchor,hands): # TRX/slynge: anchor=festepunkt høyt, hands=[grep,grep]
    a=A3(*anchor);k.box(a,(.10,.06,.06))
    for g in hands: g=A3(*g);d=nrm(g-a);k.cyl(a,g-d*.10,.008,mat='a')
@_m
def rings(k,L_,R_,top=2.6):
    for g in(L_,R_):
        g=A3(*g);k.cyl([g[0]+(.22 if g[0]>0 else -.22),g[1],top],g+A3(.02 if g[0]>0 else -.02,0,.20),.008,mat='a');P=[g+A3(0,.10*math.sin(t),.10-.10*math.cos(t)) for t in np.linspace(0,2*math.pi,15)];k.tube(P,.015,'t')
@_m
def vbar(k,m,L_,R_): # V-håndtak: m = kabelfeste
    for g in(L_,R_): g=A3(*g);d=nrm(g-m);k.cyl(m,g+d*.05,.013)
@_m
def latbar(k,c,L=1.1,drop=.06): # lat-stang langs x med bøyde ender
    c=A3(*c);k.tube([c+A3(-L/2,0,-drop),c+A3(-L/2+.16,0,0),c+A3(L/2-.16,0,0),c+A3(L/2,0,-drop)],.015,'s')
@_m
def sete(k,c,w=.36,d=.40,rygg=None,ang=80,h=.62,head=(0,1,0)): # maskinsete: c=midt på setet (topp). rygg=True gir ryggpute
    c=A3(*c);hd=nrm(head);sd=np.cross([0,0,1],hd);R=np.stack([sd,hd,[0,0,1]],1);k.box(c-A3(0,0,.04),(w,d,.08),R,'p',.025);k.box([c[0],c[1],(c[2]-.08)/2],(.09,.12,c[2]-.08),R);k.box([c[0],c[1],.02],(.40,.55,.04),R)
    if rygg:
        u=math.radians(ang);b=hd*math.cos(u)+A3(0,0,1)*math.sin(u);R2=np.stack([sd,b,np.cross(sd,b)],1);n=np.cross(sd,b);n=n if n@hd<0 else -n;k.box(c+hd*(d/2)+b*(h/2+.02)-n*.045,(w-.04,h,.08),R2,'p',.025);k.cyl(c+hd*(d/2+.12)+b*(h*.6),[*(c+hd*(d/2+.16))[:2],.03],.025,mat='r')
@_m
def stabel(k,x,y,lift=0,h=1.5,face=(0,1,0)): # vektstabel til maskiner
    f=nrm(face);sd=np.cross([0,0,1],f);c=A3(x,y,0);R=np.stack([sd,f,[0,0,1]],1)
    for e in(-1,1): k.box(c+sd*e*.19+A3(0,0,h/2),(.05,.12,h),R)
    k.box(c+A3(0,0,h),(.43,.13,.06),R);k.box(c+A3(0,0,.02),(.50,.40,.04),R)
    for i in range(10): k.box(c+A3(0,0,.09+i*.058+(lift if i>4 else 0)),(.29,.11,.050),R,'g',.008)
    k.cyl(c+A3(0,0,.65+lift),c+A3(0,0,h),.007)
@_m
def rulle(k,c,w=.34,r=.055,ax=(1,0,0)): c=A3(*c);a=nrm(ax);k.cyl(c-a*w/2,c+a*w/2,r,mat='p') # skumrulle på maskin
@_m
def arm(k,a,b,r=.024): k.cyl(a,b,r,mat='r');k.ball(a,r*1.25,'s') # vektarm fra omdreiningspunkt a
@_m
def slede(k,c,h=1.0,plates=2): # c = midt på sleden i bakkenivå; håndtak ved x=±.25,y=c.y+.25
    c=A3(*c)
    for e in(-1,1): k.box(c+A3(e*.28,0,.03),(.07,1.0,.06));k.cyl(c+A3(e*.25,.25,.06),c+A3(e*.25,.25,h),.022,mat='s')
    k.box(c+A3(0,0,.09),(.62,.5,.05));k.cyl(c+A3(0,0,.1),c+A3(0,0,.55),.025)
    for i in range(plates): k.plate(c+A3(0,0,.14+i*.05),(0,0,1),.2)
def grep(pos,ax=(-1,0,0),pole=None,hand=None,**k): # hånd rundt et rør
    d=dict(at=list(pos),axis=list(ax),**k)
    if pole is not None: d['pole']=list(pole)
    if hand is not None: d['hand']=list(hand)
    return d
def flat(pos,palm=(0,0,-1),hand=(0,-1,0),pole=None,**k): # flat hånd mot gulv/flate; pos = midt i håndflaten
    d=dict(at=list(pos),palm=list(palm),hand=list(hand),**k)
    if pole is not None: d['pole']=list(pole)
    return d
