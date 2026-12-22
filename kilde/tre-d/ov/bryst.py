from lib import *
from types import SimpleNamespace as NS
B1=dict(bryst=1,triceps=.6,fdelt=.6);BI=dict(bryst=1,fdelt=.75,triceps=.55);BD=dict(bryst=1,triceps=.6,fdelt=.35);FL=dict(bryst=1,fdelt=.5,biceps=.3);PU=dict(bryst=1,triceps=.6,fdelt=.55,mage=.35)
Z=A3(0,0,1);Xv=A3(1,0,0)
UP=[1.1,.3,1.5,.25] # 0→1 er løftet
lerp=lambda t,xs,ys:float(np.interp(t,xs,ys))
def ip(t,xs,P): P=np.array(P,float);return A3(*[np.interp(t,xs,P[:,i]) for i in range(P.shape[1])])
# ---------- benker og liggestilling ----------
def tarn(k,x,y,pul,h=2.2,s=1,lift=0): # kabeltårn på siden (x=±), vendt innover. Kit.tower får speilvendt rotasjon når face er ±x
    f=A3(-s,0,0);c=A3(x,y,0)
    for e in(-1,1): k.box(c+A3(0,e*.20,h/2),(.08,.06,h))
    k.box(c+Z*h,(.10,.46,.08));k.box(c+Z*.03,(.55,.62,.06))
    for i in range(10): k.box(c+Z*(.12+i*.058+(lift if i>4 else 0)),(.11,.29,.050),mat='g',bev=.008)
    k.cyl(c+Z*(.68+lift),c+Z*h,.007);q=c+f*.10+Z*pul;k.box(c+f*.055+Z*pul,(.08,.06,.10),mat='a');k.cyl(q-A3(0,.014,0),q+A3(0,.014,0),.045,mat='g');return q+f*.03
def benktverr(k,y,z): # flat benk på tvers (langs x)
    k.box([0,y,z-.04],(1.15,.32,.08),mat='p',bev=.025);k.box([0,y,z-.11],(.95,.07,.06))
    for e in(-1,1): k.box([e*.42,y,(z-.08)/2],(.06,.06,z-.08));k.box([e*.42,y,.022],(.07,.48,.045))
def nedbenk(k,hip,b,n): # skrå nedover-benk med leggrulle
    R=np.stack([Xv,b,n],1);c=hip-n*.115+b*.22;k.box(c+b*.075-n*.04,(.30,1.05,.08),R,'p',.025);k.box(c+b*.075-n*.105,(.07,1.0,.05),R)
    for q,w in((.45,.5),(-.37,.5)): p=c+b*q-n*.12;k.box([0,p[1],p[2]/2],(.06,.06,p[2]));k.box([0,p[1],.022],(w,.07,.045))
    kn=hip-b*.43;an=kn+nrm([0,.16,-1])*.44;r=an+A3(0,-.115,.06);k.cyl(r-Xv*.24,r+Xv*.24,.05,mat='p');k.cyl(r-Xv*.27,r+Xv*.27,.014)
    q=c-b*.42-n*.10;k.cyl(q,[0,r[1],r[2]],.022,mat='r')
    return an
def ligg(k,ang=0,sted='benk'):
    """ang>0 skråbenk, <0 nedover, sted='gulv'/'benk'. Gir hofte, retning mot hodet b, ut av brystet n, skuldermidte S og føtter"""
    u=math.radians(ang);b=A3(0,math.cos(u),math.sin(u));n=A3(0,-math.sin(u),math.cos(u))
    if sted=='gulv': k.mat_((0,.12),(.75,1.7));pel=A3(0,-.18,.135);ft=both(lambda s:dict(at=[s*.20,-.66,.092],toe=[s*.25,-1,0],pole=[s*.15,-.5,1]))
    elif ang==0: k.bench([0,.02,.46],L=1.25);pel=A3(0,-.18,.575);ft=both(lambda s:dict(at=[s*.27,-.52,.075],toe=[s*.35,-1,0],pole=[s*.35,-.7,1]))
    elif ang>0: c=A3(0,-.12,.44);k.bench(c,ang);pel=c+n*.115+b*.055;ft=both(lambda s:dict(at=[s*.27,pel[1]-.40,.075],toe=[s*.35,-1,0],pole=[s*.35,-.7,1]))
    else: pel=A3(0,-.10,.74);an=nedbenk(k,pel,b,n);ft=both(lambda s:dict(at=[s*.11,an[1],an[2]],toe=[s*.1,-1,-.35],sole=[0,-.35,-1],pole=[0,-1,.6]))
    return NS(pel=pel,pitch=ang-90,b=b,n=n,S=pel+b*.455+n*.02,ft=ft,ang=ang)
def ut(L,hands,**a): return {**dict(pelvis=L.pel,pitch=L.pitch,spine=[-8 if L.ang>=0 else -5],neck=8,hands=hands,feet=L.ft),**a}
def stativ(k,L,x=.62): # oppleggsstativ bak hodet
    y=L.S[1]+.25;h=L.S[2]+.47
    for e in(-1,1): k.box([e*x,y,h/2],(.06,.07,h));k.box([e*x,y,.03],(.08,.5,.06))
    k.box([0,y,.12],(2*x,.05,.06))
def albue(L,ut_=1,ned=.45): return lambda s:Xv*s*ut_-L.b*ned-Z*.75
magehand=lambda L,s=-1:flat(L.pel+L.b*.20+L.n*.155+Xv*s*.05,palm=-L.n,hand=[-s*.8,-.45,0],pole=Xv*s-L.n*.3)
# ---------- stangpress ----------
def stang(k,t,ang=0,g=.36,sted='benk',ned=.205,mot=.085,topp=.55,smith=False,ekstra=None,plates=(.225,),alb=(1,.45),opp=False,neck=8):
    L=ligg(k,ang,sted);a=L.S+Z*topp+A3(0,.03,0);c1=L.S+L.n*ned-L.b*mot
    if smith: a=A3(0,c1[1],a[2])
    c=mix(a,c1,t)
    if not smith: c[1]-=.02*math.sin(math.pi*t)
    if smith: k.smith(c,plates=plates,h=1.95 if ang>0 else 1.7)
    else:
        k.barbell(c,plates=plates)
        if sted!='gulv': stativ(k,L)
    if ekstra: ekstra(k,c,L)
    if opp: L.ft=both(lambda s:dict(at=L.pel+A3(s*.07,-.40,.27),toe=[0,-1,-.3],sole=[0,-.3,-1],pole=[s*.2,-.3,1]))
    return ut(L,both(lambda s:grep([s*g,c[1],c[2]],[-s,0,0],albue(L,*alb)(s),[0,0,1])),neck=neck)
def strikkbenk(k,c,L):
    for e in(-1,1): k.box([e*.60,.22,.03],(.12,.30,.06));k.band([e*.585,.22,.06],[e*.585,c[1],c[2]],.011);k.band([e*.615,.22,.06],[e*.615,c[1],c[2]],.011)
for n,m,az,el,a in [
 ('Bench press',B1,52,14,{}),('Wide grip bench press',dict(bryst=1,triceps=.4,fdelt=.6),25,16,dict(g=.47,topp=.49,ned=.21)),
 ('Incline bench press',BI,52,10,dict(ang=32,mot=.02)),('Decline bench press',BD,52,14,dict(ang=-17,mot=.115)),
 ('Wide grip decline bench press',dict(bryst=1,triceps=.4,fdelt=.35),28,16,dict(ang=-17,mot=.115,g=.47,topp=.49)),
 ('Smith machine bench press',B1,48,12,dict(smith=True)),('Smith machine incline press',BI,48,9,dict(ang=32,mot=.02,smith=True)),('Decline Smith press',BD,48,12,dict(ang=-17,mot=.115,smith=True)),
 ('Barbell guillotine bench press',dict(bryst=1,fdelt=.6,triceps=.4),48,16,dict(g=.44,topp=.51,ned=.19,mot=-.03,alb=(1,.1),neck=0)),
 ('Barbell neck press',dict(bryst=1,fdelt=.6,triceps=.4),60,14,dict(g=.38,ned=.195,mot=-.035,alb=(1,.15),neck=0)),
 ('Bench press (with bands)',B1,48,12,dict(ekstra=strikkbenk)),('Floor press',dict(bryst=1,triceps=.75,fdelt=.5),50,14,dict(sted='gulv',ned=.255,mot=.09))]:
    ex(n,m,az,el,[1.5,.25,1.0,.35],.5)(lambda k,t,a=a:stang(k,t,**a))
# ---------- manualpress ----------
def manual(k,t,ang=0,neutral=False,x0=.20,x1=.42,dyp=.235,topp=.54,arm=(1,-1),sted='benk',r=.065,mot=None):
    mot=(.19 if neutral else .05) if mot is None else mot;L=ligg(k,ang,sted);al=albue(L,.55,1.0) if neutral else albue(L);H={}
    ax=lambda s:nrm(A3(-s*.12,1,0)) if neutral else nrm(A3(-s,.28,0))
    for s in(1,-1):
        if s in arm:
            g=mix(L.S+Z*topp+Xv*s*x0,L.S+Z*dyp+Xv*s*x1-L.b*mot,t)+Xv*s*.04*math.sin(math.pi*t)
            k.dumbbell(g,ax(s),r=r);H['L' if s>0 else 'R']=grep(g,ax(s),al(s),[0,0,1])
        else: H['L' if s>0 else 'R']=magehand(L,s)
    return ut(L,H)
for n,m,az,el,a in [
 ('Dumbbell bench press',B1,48,14,{}),('Incline dumbbell press',BI,45,9,dict(ang=32)),('Decline dumbbell press',BD,48,14,dict(ang=-17)),
 ('Dumbbell bench press with neutral grip',dict(bryst=1,triceps=.75,fdelt=.5),42,15,dict(neutral=True,x0=.17,x1=.285)),
 ('Hammer grip incline bench press',BI,40,9,dict(ang=32,neutral=True,x0=.17,x1=.285)),('Incline dumbbell bench with palms facing in',BI,55,9,dict(ang=45,neutral=True,x0=.13,x1=.31)),
 ('One arm bench press',dict(bryst=1,triceps=.6,fdelt=.6,skraa=.35),45,14,dict(arm=(1,)))]:
    ex(n,m,az,el,[1.5,.25,1.0,.35],.5)(lambda k,t,a=a:manual(k,t,**a))
# ---------- flyes ----------
def boyle(k,p,g,ax,mat='t',kab=True,d=None,ut_=.8): # D-håndtak: kabel, stropp og håndtak
    p=A3(*p);g=A3(*g);ax=nrm(ax);u=nrm(p-g);u=u if d is None else nrm(u+ut_*nrm(u-d*(u@d)));j=g+u*.10
    (k.cable if kab else k.band)(p,j);k.ball(j,.013,'s')
    for e in(-1,1): k.cyl(j,g+ax*e*.062,.0055,mat=mat)
    k.handle(g,ax,.14)
def fly(k,t,ang=0,arm=(1,-1),vri=False,R=.525,kabel=False,a0=-12,a1=94):
    L=ligg(k,ang);H={};a=math.radians(mix(a0,a1,t))
    for s in(1,-1):
        if s not in arm: H['L' if s>0 else 'R']=magehand(L,s);continue
        d=nrm(A3(s*math.sin(a),-.10*math.sin(a),math.cos(a)));q=L.S+Xv*s*.19+d*R;ax=A3(0,1,0)
        if vri: ax=mix([s*.95,.25,0],[0,1,0],min(1,t*1.25))
        ax=nrm(ax-d*(ax@d))
        if kabel: p=tarn(k,s*1.2,.20,.42,h=1.6,s=s,lift=.04+.36*(1-t));boyle(k,p,q,ax)
        else: k.dumbbell(q,ax)
        H['L' if s>0 else 'R']=grep(q,ax,[s*.5,-.35,-1],d)
    return ut(L,H)
for n,m,az,el,a in [
 ('Dumbbell fly',FL,30,16,{}),('Incline dumbbell fly',dict(bryst=1,fdelt=.65,biceps=.3),32,9,dict(ang=32)),('Decline dumbbell fly',FL,30,16,dict(ang=-17)),
 ('Incline fly with a twist',dict(bryst=1,fdelt=.65,biceps=.3),24,10,dict(ang=32,vri=True,a0=6)),('One arm flat bench fly’s',dict(bryst=1,fdelt=.5,skraa=.35,biceps=.3),32,16,dict(arm=(1,))),
 ('Flat bench cable fly',FL,22,13,dict(kabel=True))]:
    ex(n,m,az,el,[1.7,.25,1.2,.3],.6)(lambda k,t,a=a:fly(k,t,**a))
@ex('Around the worlds',dict(bryst=1,fdelt=.6,lats=.35),30,24,[1.8,.25,1.8,.25],.5)
def _(k,t):
    L=ligg(k);H={};a=math.radians(mix(-69,82,t))
    for s in(1,-1):
        d=nrm(A3(s*math.cos(a),math.sin(a),.10));g=L.S+Xv*s*.19+d*.545;ax=nrm(A3(-d[1]*s,d[0]*s,0));k.dumbbell(g,ax,L=.27);H['L' if s>0 else 'R']=grep(g,ax,A3(s*.1,-.2,-1),d)
    return ut(L,H)
# ---------- pullover ----------
def over(k,t,ang=0,g=.20,a0=0,a1=100,R0=.54,R1=.54,db=False,ut_=.35,plates=(.15,)):
    L=ligg(k,ang);a=math.radians(mix(a0,a1,t));d=L.b*math.sin(a)+L.n*math.cos(a);c=L.S+d*mix(R0,R1,t);p=-(L.b*math.cos(a)-L.n*math.sin(a)) # albuen peker mot føttene når armene er rett opp, mot taket når de er bak hodet
    if db:
        v=a+math.radians(50)*t;D=L.b*math.sin(v)+L.n*math.cos(v);q=L.b*math.cos(v)-L.n*math.sin(v);k.dumbbell(c-D*.065,D,L=.28)
        return ut(L,both(lambda s:flat(c+Xv*s*.030-q*s*.012,palm=D,hand=Xv*-s*.75+q*.66,pole=Xv*s*.6+p*.8)),neck=4)
    k.barbell(c,L=1.6,plates=plates)
    return ut(L,both(lambda s:grep(c+Xv*s*g,[-s,0,0],Xv*s*ut_+p*.9,d)),neck=4)
ex('Straight-arm dumbbell pullover',dict(bryst=1,lats=.7,triceps=.4,fdelt=.3),68,12,[1.7,.25,1.2,.3],.7)(lambda k,t:over(k,t,db=True,R0=.50,R1=.53,a1=106))
ex('Bent arm pullover',dict(bryst=1,lats=.7,triceps=.45),66,12,[1.7,.25,1.2,.3],.6)(lambda k,t:over(k,t,g=.19,a0=-14,a1=116,R0=.36,R1=.44))
ex('Barbell front raise and pullover',dict(bryst=1,fdelt=.7,lats=.5,triceps=.35),66,12,[2.0,.25,2.0,.3],.75)(lambda k,t:over(k,t,g=.21,a0=-66,a1=98,R1=.62))
ex('Wide-grip decline barbell pullover',dict(bryst=1,lats=.7,triceps=.4),62,12,[1.7,.25,1.2,.3],.6)(lambda k,t:over(k,t,ang=-17,g=.42,a0=0,a1=100,R0=.49,R1=.60))
# ---------- gulvpress med kettlebell / én arm ----------
def kb(k,g,s,r=.088): ax=nrm(A3(-s,1,0));k.kettlebell(g,down=nrm([s*.55,.55,-.62]),ax=ax,r=r);return ax
def gulv(k,t,alt=False,arm=(1,-1),bein=None,stang_=False,strekk=0,r=.088):
    L=ligg(k,0,'gulv');H={};S0=L.S.copy();P={}
    if bein=='over': P=dict(roll=-38,spine=[-4,0,34]);L.pel=L.pel+A3(0,0,.045);L.ft={'L':dict(at=[-.40,-.52,.10],toe=[-.7,-.7,0],pole=[-.6,-.3,.45]),'R':dict(at=[-.10,-1.03,.10],toe=[-.35,-.2,1],sole=[0,-1,-.1],pole=[-.2,0,1])}
    elif bein=='lang': P=dict(roll=mix(-22,-4,t),spine=[-4,0,mix(-6,2,t)]);L.pel=L.pel+A3(0,0,.03);L.ft={'L':dict(at=[-.02,-.60,.092],toe=[-.1,-1,0],pole=[-.45,-.3,1]),'R':dict(at=[-.15,-1.03,.10],toe=[-.2,-.2,1],sole=[0,-1,-.1],pole=[0,0,1])}
    def topp(g,ax,i): # helt strak arm på toppen, målt fra skulderen slik kroppen ligger akkurat nå
        for _ in range(6):
            MAN.pose(ut(L,{i:grep(g,ax,[s*.9,-.6,-.7],[0,0,1])},**P),skinn=False);sh,_w,d=MAN.info['rekk'+i];g=A3(sh[0]+s*.01,sh[1],g[2]+(.5178-d)*.9)
        return g
    for s in(1,-1):
        i='L' if s>0 else 'R'
        if s not in arm: H[i]=flat([s*.62,.22,.035],hand=[s*.7,-.7,0],pole=[s*.2,.2,1]) if bein else magehand(L,s);continue
        u=t if s>0 or not alt else 1-t;g=mix(S0+Z*(.53+strekk)+Xv*s*(.20-strekk*.6),S0+Z*.265+Xv*s*.40-A3(0,.08,0),u)+Xv*s*.03*math.sin(math.pi*u)
        if bein: g=mix(topp(S0+Z*.53+Xv*s*.20,nrm(A3(-s,1,0)),i),S0+Z*.265+Xv*s*.40-A3(0,.08,0),t)+Xv*s*.03*math.sin(math.pi*t)
        if stang_: ax=A3(0,1,0);k.barbell(g,(0,1,0),L=1.5,plates=(.15,))
        else: ax=kb(k,g,s,r)
        H[i]=grep(g,ax,[s*.9,-.6,-.7],[0,0,1])
    return ut(L,H,**P)
GE=dict(bryst=1,triceps=.7,fdelt=.5,skraa=.35)
ex('Alternating floor press',GE,42,16,[1.3,.15,1.3,.15],0)(lambda k,t:gulv(k,t,alt=True))
ex('One-arm kettlebell floor press',GE,42,16,th=.0)(lambda k,t:gulv(k,t,arm=(1,)))
ex('Extended range one-arm kettlebell floor press',GE,36,18,th=0)(lambda k,t:gulv(k,t,arm=(1,),bein='lang',strekk=.03))
ex('Leg-over floor press',GE,30,20,th=0)(lambda k,t:gulv(k,t,arm=(1,),bein='over'))
ex('One arm barbell floor press',GE,40,15,th=0)(lambda k,t:gulv(k,t,arm=(1,),stang_=True))
# ---------- kjetting, strikk og kabel på benk ----------
def kjede(k,g,n=20):
    for i in range(n):
        z=g[2]-.07-i*.046;f=(.035-z)/.046
        k.ball([g[0],g[1],z] if z>.035 else [g[0]+.045*math.sin(f*1.6),g[1]+.045*(1-math.cos(f*1.3)),.022],.021,'s')
def benkhand(k,t,ang,x0,fest): # press med løse håndtak
    L=ligg(k,ang);H={}
    for s in(1,-1):
        g=mix(L.S+Z*.54+Xv*s*x0,L.S+Z*.235+Xv*s*.42-L.b*.05,t)+Xv*s*.04*math.sin(math.pi*t);ax=nrm([-s,.25,0]);fest(s,g,ax);H['L' if s>0 else 'R']=grep(g,ax,albue(L)(s),[0,0,1])
    return ut(L,H)
@ex('Chain press',B1,46,12)
def _(k,t):
    def f(s,g,ax): k.handle(g,ax,.17);j=g-ax*.145;k.cyl(g-ax*.08,j,.012);k.cyl(j,j-Z*.05,.007);kjede(k,j)
    return benkhand(k,t,0,.22,f)
@ex('Band incline bench press',BI,45,9)
def _(k,t): k.cyl([-.62,1.05,.05],[.62,1.05,.05],.018);return benkhand(k,t,35,.22,lambda s,g,ax:boyle(k,[s*.60,1.05,.06],g,ax,'a',False,Z))
@ex('Incline cable chest press',BI,38,10)
def _(k,t): return benkhand(k,t,35,.16,lambda s,g,ax:boyle(k,tarn(k,s*1.1,1.05,.30,h=1.6,s=s,lift=.04+.28*(1-t)),g,ax,d=Z))
# ---------- maskiner ----------
def maskin(k,t,vinkel=0,lene=10,plater=False,Rm=.62,hz=-.10,under=False): # vinkel: pressretning over (+) / under (-) vannrett
    st=A3(0,0,.455);k.sete(st,rygg=True,ang=90-lene,h=.66);u=math.radians(lene);b=A3(0,math.sin(u),math.cos(u));n=A3(0,-math.cos(u),math.sin(u));pel=A3(0,.20-(.10-.105*math.sin(u))/math.cos(u),st[2]+.105);S=pel+b*.455+n*.02
    v=math.radians(vinkel);d=A3(0,-math.cos(v),math.sin(v));per=A3(0,math.sin(v),math.cos(v));g0=S+Z*hz+A3(0,-.215,0);LN=.33;m=g0+d*LN/2;P=m+per*Rm*(-1 if under else 1);h0=math.asin(LN/2/Rm);a=mix(-h0,h0,t);g=P+Rm*(d*math.sin(a)+per*math.cos(a)*(1 if under else -1))
    yb=.62;zt=P[2]+.05 if under else max(P[2],1.15)
    for e in(-1,1):
        q=A3(e*.50,P[1],P[2]);k.box([e*.50,yb,zt/2],(.07,.07,zt));k.cyl(A3(e*.50,yb,zt-.03),q,.03,mat='r');k.ball(q,.05,'s');w=A3(e*.50,g[1],g[2])
        k.cyl(q,w,.024,mat='r');k.ball(w,.026,'r');k.cyl(w,A3(e*.27,g[1],g[2]),.017,mat='g')
        if plater: c=q+(w-q)*.62;k.cyl(c,c+Xv*e*.16,.025);k.plate(c+Xv*e*.07,Xv,.18);k.plate(c+Xv*e*.118,Xv,.18)
    k.box([0,yb,zt-.03],(1.07,.06,.07));k.box([0,yb,.03],(1.1,.10,.06));k.box([0,.32,.03],(.08,.62,.06))
    if not plater: k.stabel(0,yb+.12,.02+.30*t,h=1.35)
    return dict(pelvis=pel,pitch=-lene,neck=4,hands=both(lambda s:grep([s*.41,g[1],g[2]],[-s,0,0],[s*1,.55,-.45],[0,-1,.0])),feet=both(lambda s:dict(at=[s*.20,-.42,.075],toe=[s*.25,-1,0],pole=[s*.2,-1,.4])))
ex('Machine chest press',B1,48,9,UP,.6)(maskin)
ex('Incline machine press',BI,48,9,UP,.6)(lambda k,t:maskin(k,t,38,25,hz=-.02))
ex('Decline chest press',BD,48,9,UP,.6)(lambda k,t:maskin(k,t,-24,8,hz=-.16,under=True))
ex('Leverage decline chest press',BD,42,10,UP,.6)(lambda k,t:maskin(k,t,-28,14,True,hz=-.16,under=True))
@ex('Pec deck',dict(bryst=1,fdelt=.5),32,10,UP,.35)
def _(k,t):
    st=A3(0,0,.455);k.sete(st,rygg=True,ang=88,h=.70);pel=A3(0,.095,.56);S=pel+Z*.455+A3(0,-.02,0);H={};a=math.radians(mix(4,103,t));zt=S[2]+.50;k.box([0,.42,zt/2],(.10,.08,zt));k.box([0,.24,zt+.03],(.56,.44,.06));k.box([0,.42,.03],(.9,.10,.06));k.stabel(0,.60,.02+.28*t,h=1.35)
    for s in(1,-1):
        d=nrm(A3(s*math.cos(a),-math.sin(a),-.05));g=S+Xv*s*.20+d*.545;o=A3(s*.21,S[1],zt);w=A3(g[0],g[1],zt)+d*.03;k.cyl(o-Z*.03,o+Z*.05,.04,mat='s');k.cyl(o,w,.022,mat='r');k.ball(w,.024,'r');k.cyl(w,[w[0],w[1],g[2]+.13],.020,mat='r');k.cyl([w[0],w[1],g[2]+.13],g+Z*.09,.016);k.cyl(g+Z*.09,g-Z*.09,.017,mat='g')
        H['L' if s>0 else 'R']=grep(g,[0,0,1],[s*.6,.8,-.55],d)
    return dict(pelvis=pel,pitch=-2,neck=2,hands=H,feet=both(lambda s:dict(at=[s*.20,-.42,.075],toe=[s*.25,-1,0],pole=[s*.2,-1,.4])))
# ---------- stående kabel / strikk ----------
UT=lambda y=0:{'L':dict(at=[.13,y-.26,.075],toe=[.15,-1,0]),'R':dict(at=[-.14,y+.30,.12],toe=[-.25,-1,-.32],sole=[0,.32,-1],ball=22)}
def kryss(k,t,z0,d0,d1,lene=12,R=.54,kryss_=0,strikk=None,ty=.02,tx=1.25,h=2.2,fot=None,lift=.34,ut_=.8):
    pel=A3(0,.02,.905);S=lok(pel,lene,[0,-.02,.455]);H={}
    for s in(1,-1):
        f=lambda v:nrm(A3(v[0]*s,v[1],v[2]));a,b=f(d0),f(d1);w=math.acos(max(-1,min(1,a@b)));d=(a*math.sin((1-t)*w)+b*math.sin(t*w))/math.sin(w);g=S+Xv*s*.20+d*R
        if kryss_: g=g+A3(0,-.03*t*s,.045*t*s)
        A=nrm(Z-d*(Z@d))
        if strikk: k.box([s*tx,ty,h/2],(.08,.08,h));k.box([s*tx,ty,.03],(.12,.7,.06));p=A3(s*(tx-.04),ty,z0);k.ball(p,.03,'s');boyle(k,p,g,A,'a',False,d,ut_)
        else: p=tarn(k,s*tx,ty,z0,h=h,s=s,lift=.03+lift*t);boyle(k,p,g,A,d=d,ut_=ut_)
        H['L' if s>0 else 'R']=grep(g,A,[s*.55,1,-.35],d)
    if strikk and h>1.9: k.box([0,ty,h],(2*tx+.08,.08,.08))
    return dict(pelvis=pel,pitch=lene,spine=[4],neck=-8,hands=H,feet=fot or UT())
KF=dict(bryst=1,fdelt=.5,biceps=.3)
ex('Cable fly',KF,26,9,UP,.45)(lambda k,t:kryss(k,t,1.35,(1,.02,.0),(-.27,-1,-.05)))
ex('High-to-low cable fly',dict(bryst=1,fdelt=.35,triceps=.3),26,9,UP,.45)(lambda k,t:kryss(k,t,1.86,(1,.0,.30),(-.27,-.85,-.75),16))
ex('Low-to-high cable fly',dict(bryst=1,fdelt=.75,biceps=.4),26,9,UP,.6)(lambda k,t:kryss(k,t,.35,(.80,.05,-.75),(-.27,-1,.12),6,ty=-.20,ut_=2))
ex('Low cable crossover',dict(bryst=1,fdelt=.75,biceps=.4),12,9,UP,.6)(lambda k,t:kryss(k,t,.20,(.62,.05,-.90),(-.42,-1,-.10),6,.52,0,fot=stand(.15),ty=-.10,ut_=2))
ex('Cable iron cross',dict(bryst=1,lats=.6,fdelt=.35),14,8,UP,.35)(lambda k,t:kryss(k,t,2.0,(1,-.05,.30),(.20,-.22,-1),2,.555,ty=.0,fot=stand(.15)))
ex('Band crossover',KF,38,9,UP,.5)(lambda k,t:kryss(k,t,1.9,(1,.02,.22),(-.27,-.85,-.65),14,.53,0,ut_=2,strikk='to',ty=-.30,tx=1.0,h=2.0))
ex('Cross over (with bands)',KF,24,9,UP,.6)(lambda k,t:kryss(k,t,1.38,(1,.02,.02),(-.27,-1,-.03),10,.53,0,ut_=2,strikk='to',ty=-.36,tx=1.3,h=1.7))
@ex('Cable chest press',dict(bryst=1,triceps=.6,fdelt=.6,mage=.3),30,9,UP,.6)
def _(k,t):
    pel=A3(0,.02,.905);S=lok(pel,10,[0,-.02,.455]);H={}
    for s in(1,-1):
        g=mix(S+A3(s*.40,-.17,-.10),S+A3(s*.17,-.60,-.05),t)+Xv*s*.03*math.sin(math.pi*t);ax=nrm([-s,0,.2]);p=k.tower(s*.80,1.15,1.00,h=2.1,face=(0,-1,0),lift=.03+.30*t);boyle(k,p,g,ax);H['L' if s>0 else 'R']=grep(g,ax,[s*1,.45,-.25],[0,-1,0])
    return dict(pelvis=pel,pitch=10,spine=[3],neck=-8,hands=H,feet=UT())
@ex('Landmine press',dict(bryst=1,fdelt=.8,triceps=.6,mage=.3),50,9,UP,.5)
def _(k,t):
    F=A3(0,-1.95,.05);R=2.05;z=mix(1.20,1.60,t);y=F[1]+math.sqrt(R*R-(z-.05)**2);g=A3(0,y,z);p=mix(4,11,t);pel=A3(0,.10-.04*t,.915);d=k.landmine(g,tuple(F),forb=.05);h=nrm(np.cross(d,Xv));h=h if h[2]>0 else -h
    return dict(pelvis=pel,pitch=p,spine=[3],neck=-6,hands=both(lambda s:grep(g+Xv*s*.018-d*(.02+.015*s),d,[s*.75,.5,-1],h)),feet=both(lambda s:dict(at=[s*.17,.06,.075],toe=[s*.25,-1,0])))
@ex('Svend press',dict(bryst=1,fdelt=.6,triceps=.4),40,8,UP,.6)
def _(k,t):
    c=mix([0,-.31,1.27],[0,-.60,1.33],t)
    for e in(-1,1): k.plate(c+Xv*e*.018,Xv,.115,.032)
    return dict(pelvis=[0,.02,.935],pitch=1,hands=both(lambda s:flat(c+A3(s*.042,.01,0),palm=[-s,0,0],hand=[0,-1,.30-.2*t],pole=[s*1,.35,-.35])),feet=stand(.15))
@ex('Forward drag with press',dict(bryst=1,forside=.6,triceps=.6,fdelt=.55,sete=.45),62,9,[1.2,.3,1.3,.25],.8)
def _(k,t): # slede bak, stropper til hendene: steg fram + press
    y=-.50*t;pel=A3(0,.02+y,.80+.055*math.sin(math.pi*t));lene=20;S=lok(pel,lene,[0,-.02,.455]);k.slede([0,1.75+y,0],h=.75);H={}
    for s in(1,-1):
        g=mix(S+A3(s*.33,-.16,-.12),S+A3(s*.20,-.60,.02),t);ax=nrm([-s,0,.25]);boyle(k,[s*.16,1.50+y,.10],g,ax,'g',True);H['L' if s>0 else 'R']=grep(g,ax,[s*1,.5,-.3],[0,-1,.1])
    l=math.sin(math.pi*t)*.09;w=max(0,t-.4)/.6;bak=lambda q:dict(toe=[-.1,-1,-.75*q],sole=[0,.75*q,-1],ball=36*q)
    return dict(pelvis=pel,pitch=lene,spine=[3],neck=-14,hands=H,feet={'L':dict(at=[.12,-.34,.075+.055*w],**bak(w),pole=[.1,-1,.1]),'R':dict(at=[-.12,mix(.42,-.84,t),.13*(1-t)+.075*t+l],**bak(1-t),pole=[-.1,-1,.1])})
@ex('Chest dips',dict(bryst=1,triceps=.7,fdelt=.55),52,7,[1.5,.25,1.1,.35],.6)
def _(k,t):
    w=.285;k.dipbars(1.22,w);S=mix([0,-.06,1.765],[0,-.20,1.475],t);p=mix(16,34,t);pel=S-rot([1,0,0],p)@A3(0,-.02,.455)
    return dict(pelvis=pel,pitch=p,spine=[4],neck=-10-6*t,hands=both(lambda s:grep([s*w,-.02,1.22],[0,-1,0],[s*.65,1,.15],[0,-.15,-1])),feet=both(lambda s:dict(at=pel+A3(s*.05,.50,-.52),toe=[0,.35,-1],sole=[0,1,.35],pole=[s*.1,-.45,-1])))
# ---------- armhevinger ----------
LB=.873
RH=1.23;D0=.52 # RH = ankel–håndledd: hendene står under skuldrene på toppen og ved brystet i bunnen, ikke foran hodet
def planke(H,Bz,d,skyv=0,dt=D0,al=RH):
    """H=(y,z) håndledd. Bz=høyde under tåballen. d=avstand hånd–kroppslinje, dt=samme på toppen. Gir ankel, tåball, helning e og hofte"""
    za=Bz+.175;R2=al*al+dt*dt;ay=H[0]+math.sqrt(R2-(za-H[1])**2);by=ay-.031;ay-=.050*skyv;R=math.hypot(ay-H[0],za-H[1]);e=math.asin(d/R)-math.atan2(za-H[1],ay-H[0]);dr=A3(0,-math.cos(e),math.sin(e))
    return NS(A=A3(0,ay,za),By=by,fi=60+20*skyv,e=math.degrees(e),dr=dr,pel=A3(0,ay,za)+dr*LB)
def tær(q,x=.10): # tåleddet står fast på underlaget, foten vipper rundt det
    f=math.radians(q.fi);return both(lambda s:dict(at=[s*x,q.A[1],q.A[2]],toe=[0,-math.cos(f),-math.sin(f)],sole=[0,math.sin(f),-math.cos(f)],pole=[0,-.3,-1],ball=q.fi))
ALB=lambda s,o=.8:[s*o,.9,.15]
def push(k,t,w=.29,hz=0,Bz=0,d1=.165,wpole=.8,fot=None,neck=-10,matte=True,al=RH,d0=D0):
    d=mix(d0,d1,t);H=(-.55,hz+.045);Bz=.014 if matte else Bz;q=planke(H,Bz,d,t,al=al)
    if matte: k.mat_((0,.12),(1.0,1.95))
    m=.016 if matte else 0
    h=both(lambda s:flat([s*w,H[0]-.085,hz+.022+m],hand=[-s*.05,-1,0],pole=ALB(s,wpole)))
    return q,dict(pelvis=q.pel,pitch=90-q.e,spine=[0],neck=neck,hands=h,feet=fot(q) if fot else tær(q))
def reg(n,f,m=PU,az=58,el=11,r=None,th=.5): ex(n,m,az,el,r or [1.4,.2,.9,.3],th)(f)
reg('Push-up',lambda k,t:push(k,t)[1])
reg('Push-up wide',lambda k,t:push(k,t,.44,wpole=1.6)[1],dict(bryst=1,fdelt=.6,triceps=.35,mage=.35),32,16)
def vektet(k,t):
    q,P=push(k,t);R=rot([1,0,0],P['pitch'])
    for i in range(2): k.plate(q.pel+R@A3(0,.142+.040*i,.27),R@A3(0,1,0),.20,.036)
    return P
reg('Weighted push-up',vektet,az=62,el=16)
def skraa_opp(k,t,w=.29,wp=.8): benktverr(k,-.65,.42);return push(k,t,w,hz=.42,matte=False,wpole=wp,neck=-6)[1]
reg('Incline push-up',skraa_opp)
reg('Incline push-up wide',lambda k,t:skraa_opp(k,t,.45,1.6),dict(bryst=1,fdelt=.55,triceps=.35,mage=.35),36,13)
def omvendt(k,t):
    q,P=push(k,t,.24,hz=.60,matte=False);c=A3(0,-.60,.60);k.smith(c,plates=(),x=.68,h=1.35)
    P['hands']=both(lambda s:grep(c+Xv*s*.25,[s,0,0],[s*.45,1,-.1],[0,-.75,-.75]));return P
reg('Incline push-up reverse grip',omvendt,dict(bryst=1,biceps=.4,triceps=.55,fdelt=.6))
def foten(k,qP,f): f(qP[0].By);return qP[1]
reg('Push-up with feet elevated',lambda k,t:foten(k,push(k,t,Bz=.44,matte=False,neck=-22,d1=.20),lambda y:benktverr(k,y,.44)),dict(bryst=1,fdelt=.7,triceps=.6,mage=.4))
reg('Decline push-up',lambda k,t:foten(k,push(k,t,Bz=.612,matte=False,neck=-26,d1=.225),lambda y:k.plyo([0,y+.10,0],(.6,.5,.60))),dict(bryst=1,fdelt=.8,triceps=.6,mage=.4))
def ball(k,t):
    r=.30;q,P=push(k,t,Bz=2*r-.115+.05*t,matte=False,neck=-20,d1=.20,fot=lambda q:both(lambda s:dict(at=[s*.075,q.A[1],q.A[2]],toe=[0,1,-.15],sole=[0,.15,1],pole=[0,-.1,-1])))
    k.swissball([0,q.By-.03,r],r);return P
reg('Push-up with feet on an exercise ball',ball,dict(bryst=1,mage=.6,fdelt=.65,triceps=.6))
def bosu(k,t):
    N=7;h=.20;R=.33
    for i in range(N): a,b=math.pi/2*i/N,math.pi/2*(i+1)/N;k.cyl([0,-.63,h*(1-math.cos(a))],[0,-.63,h*(1-math.cos(b))],max(.03,R*math.sin(a)),R*math.sin(b),mat='a')
    k.cyl([0,-.63,h],[0,-.63,h+.035],R+.01,mat='g');k.cyl([0,-.63,h+.035],[0,-.63,h+.04],R-.03,mat='r')
    return push(k,t,.25,hz=h+.038,matte=False,neck=-8,d1=.175,d0=.555)[1]
reg('Bosu ball push-up',bosu,dict(bryst=1,mage=.6,triceps=.6,fdelt=.55))
def slynge(k,t):
    q,P=push(k,t,hz=.32,matte=False,neck=-8,d1=.17,al=1.33);w=mix(.24,.30,t);G=[A3(s*w,-.61,.335) for s in(1,-1)];ya=-.85;an=A3(0,ya,1.65);k.straps(an,G);k.box([0,ya,1.71],(1.5,.07,.07))
    for e in(-1,1): k.box([e*.74,ya,.85],(.07,.07,1.7));k.box([e*.74,ya,.03],(.08,.9,.06))
    for g in G: d=nrm(g-an);j=g-d*.10;[k.cyl(j,g+A3(0,e*.06,0),.006,mat='a') for e in(-1,1)];k.handle(g,(0,1,0),.13)
    P['hands']=both(lambda s:grep(G[0 if s>0 else 1],[0,-1,0],[s*.8,1,.1],[0,-.2,-1]));return P
reg('Suspended push-up',slynge,dict(bryst=1,mage=.6,triceps=.6,fdelt=.55),52,8)
def enarm(k,t):
    q,P=push(k,t,.16,d1=.26,d0=.60);R=rot([1,0,0],P['pitch']);P['roll']=mix(3,9,t)
    P['feet']={i:dict(f,at=[X(i)*.27,f['at'][1],f['at'][2]]) for i,f in P['feet'].items()};P['hands']['L']=flat([.13,-.62,.038],hand=[0,-1,0],pole=[.75,1,.15]);P['hands']['R']=flat(q.pel+R@A3(-.04,.125,.13),palm=R@A3(0,-1,0),hand=R@A3(.8,0,.45),pole=[-1,.2,.9]);return P
reg('Single-arm push-up',enarm,dict(bryst=1,triceps=.8,fdelt=.6,skraa=.5,mage=.5),40,13)
def biased(k,t):
    q,P=push(k,t,d1=.235,d0=.565);k.medball([-.46,-.62,.137],.12);P['roll']=mix(4,5,t);P['hands']['L']=flat([.27,-.635,.038],pole=[.8,.9,.15]);P['hands']['R']=flat([-.46,-.63,.268],pole=[-1,.8,.35]);return P
reg('One-arm biased push-up',biased,dict(bryst=1,triceps=.7,fdelt=.6,mage=.4),36,13)
def smalvid(k,t): # vid ned/opp, hendene flyttes inn, smal ned
    T=[0,.375,.625,1];d=lerp(t,T,[D0,.18,D0,.19]);w=lerp(t,T,[.44,.44,.13,.13]);u=lerp(t,T,[0,1,0,1]);l=.05*math.sin(math.pi*max(0,min(1,(t-.40)/.25)));q,P=push(k,u,w)
    q=planke((-.55,.045),.014,d,u);P.update(pelvis=q.pel,pitch=90-q.e,feet=tær(q));P['hands']=both(lambda s:flat([s*w,-.635,.038+l],hand=[-s*mix(.25,.05,(w-.13)/.31),-1,0],pole=ALB(s,mix(1.6,.6,(.44-w)/.31))));return P
reg('Push-up (close and wide hand positions)',smalvid,dict(bryst=1,triceps=.75,fdelt=.55,mage=.35),32,16,[3.0,.2,3.0,.3],.3)
def rundt(P,q,c,yaw): # drei hele stillingen om c (føttene)
    R=rot(Z,yaw);v=lambda p:c+R@(A3(*p)-c);r=lambda p:R@A3(*p);P['pelvis']=v(P['pelvis']);P['yaw']=yaw
    for D in(P['hands'],P['feet']):
        for h in D.values():
            h['at']=v(h['at'])
            for a in('hand','pole','toe','sole','axis','palm'):
                if a in h: h[a]=r(h[a])
    return P
def klokke(k,t): # ned, eksplosivt opp og et steg rundt klokka med føttene i midten
    u=lerp(t,[0,.35,.7,1],[0,1,0,.55]);l=lerp(t,[0,.45,.7,.95,1],[0,0,.07,0,0]);yaw=lerp(t,[0,.42,.95,1],[-16,-16,16,16]);q,P=push(k,u,matte=False);c=A3(0,q.By,0);k.cyl([0,q.By,0],[0,q.By,.010],.20,mat='p')
    for i in range(-2,2): a=math.radians(i*32+16);p=c+A3(math.sin(a),-math.cos(a),0)*1.62;k.box(p+Z*.004,(.05,.14,.008),rot(Z,i*32+16),'a',.003)
    P['pelvis']=P['pelvis']+Z*l*.7;P['pitch']-=l*22
    for h in P['hands'].values(): h['at']=A3(*h['at'])+Z*(l*1.2)
    return rundt(P,q,c,yaw)
reg('Clock push-up',klokke,dict(bryst=1,triceps=.7,fdelt=.6,mage=.4),40,22,[1.9,.2,1.9,.2],.35)
def viskere(k,t):
    q,P=push(k,.62,.42,wpole=1.2);x=mix(-.17,.17,t);yaw=math.degrees(math.atan2(x,1.32));P=rundt(P,q,A3(0,q.By,0),yaw);P['hands']=both(lambda s:flat([s*.42,-.635,.038],hand=[s*.1,-1,0],pole=[s*1.2,.7,.25]));return P
reg('Isometric wipers',viskere,dict(bryst=1,triceps=.6,fdelt=.6,mage=.5),16,15,[1.4,.3,1.4,.3],1)
def sideplanke(k,t): # ned, opp, så rulles kroppen til sideplanke på høyre hånd
    u=lerp(t,[0,.3,.55,1],[0,1,0,0]);v=lerp(t,[0,.55,1],[0,0,1]);q,P=push(k,u);q=planke((-.55,.045),.014,mix(.56,.165,u)+.335*v,u);ro=-80*v;f=tær(q);S=q.pel+q.dr*.455;P.update(pelvis=q.pel,pitch=90-q.e,roll=ro)
    MAN.pose(dict(P,hands={'L':dict(at=A3(.27,-.635,.038) if v==0 else S+A3(math.cos(math.radians(-90+178*v)),0,math.sin(math.radians(-90+178*v)))*.6)}),skinn=False);sl=np.array(MAN.info['skulderL']);a=math.radians(-90+178*v);arc=lambda S_,a:S_+A3(math.cos(a),0,math.sin(a))*.597;lo=A3(.27,-.635,.038);q0=planke((-.55,.045),.014,.56);b=lo if v==0 else arc(sl,a)+(lo-arc(A3(.21,-.51,.57),math.radians(-90)))*(1-v)**3
    w=b-sl;w=nrm(w)*min(np.linalg.norm(w),.597) if v>0 else w;b=sl+w
    M=lambda x,y:nrm(mix(x,y,v))
    P['hands']={'L':dict(at=b,palm=M([0,0,-1],[1,-.05,0]),hand=nrm(mix([0,-1,0],nrm(w),min(1,v*2.5))),pole=mix([.8,.9,.15],[.1,.9,-.2],v)),'R':flat([mix(-.27,-.22,v),-.635,.038],hand=nrm([.35*v,-1,0]),pole=mix([-.8,.9,.15],[-.4,1,0],v))}
    P['feet']={'L':dict(at=mix(f['L']['at'],[.02,q.A[1]-.05,.215],v),toe=M(f['L']['toe'],[1,-.25,-.05]),sole=M(f['L']['sole'],[0,.6,-.8]),pole=M([0,-.3,-1],[1,0,-.1]),ball=q.fi*(1-v)),'R':dict(at=mix(f['R']['at'],[-.03,q.A[1]+.01,.105],v),toe=M(f['R']['toe'],[1,-.2,0]),sole=M(f['L']['sole'],[0,.6,-.8]),pole=M([0,-.3,-1],[1,0,-.1]),ball=q.fi*(1-v))}
    P['neck']=-10*(1-v);return P
reg('Push-up to side plank',sideplanke,dict(bryst=1,skraa=.7,triceps=.55,fdelt=.55,mage=.4),30,12,[2.6,.5,2.4,.3],1)
def plyokb(k,t): # én hånd på kettlebell – kast over til den andre siden
    k.kettlebell([0,-.62,.24],r=.085);x=mix(-.12,.12,t);h=math.sin(math.pi*t);d=.37+.27*h;q=planke((-.55,.045),0,min(d,.62),1-h*.8);P=dict(pelvis=q.pel+Xv*x*.65,pitch=90-q.e,spine=[0],neck=-10,feet=tær(q))
    P['yaw']=math.degrees(math.atan2(x*.5,.6))*.35;P['roll']=mix(5,-5,t)*(1-h)
    Lh=ip(t,[0,.3,.7,1],[[.0,-.62,.265],[.10,-.62,.33],[.34,-.63,.17],[.47,-.63,.024]]);Rh=ip(1-t,[0,.3,.7,1],[[.0,-.62,.265],[-.10,-.62,.33],[-.34,-.63,.17],[-.47,-.63,.024]])
    P['hands']={'L':flat(Lh,pole=[1,.8,.3]),'R':flat(Rh,pole=[-1,.8,.3])};return P
reg('Plyo kettlebell push-up',plyokb,dict(bryst=1,triceps=.7,fdelt=.6,mage=.4),24,14,[.9,.25,.9,.25],0)
def kroppsfly(k,t): # hendene på to stenger som ruller fra hverandre
    w=mix(.17,.585,t);z=.15;d=mix(D0,.345,t);q=planke((-.55,z+.075),0,d,t);P=dict(pelvis=q.pel,pitch=90-q.e,neck=-8,feet=tær(q))
    for s in(1,-1): k.barbell([s*w,-.60,z],(0,1,0),L=.95,plates=(.15,))
    P['hands']=both(lambda s:grep([s*w,-.60,z],[0,-1,0],[s*1,.35,.35],[0,-.1,-1]));return P
reg('Bodyweight fly',kroppsfly,dict(bryst=1,fdelt=.6,mage=.5,biceps=.3),30,13,[1.7,.25,1.2,.3],1)
