"""Traps, underarm, nakke og helkroppsløft (71 øvelser)"""
from lib import *
# ---------- hjelpere ----------
_o0=(MAN.seg['hiL']+MAN.seg['hiR'])/2
class Kr:
    "Overkroppen i en gitt stilling. at(p)/hd(p): hvilepunkt (stående mål) -> verden, på brystkassa/hodet. sh(s,G) = skulderleddet når hånda er i G"
    def __init__(c,pel,pitch=0,spine=(0,),neck=0,yaw=0,roll=0):
        c.pel=np.array(pel,float);R=rot([0,0,1],yaw)@rot([0,1,0],roll)@rot([1,0,0],pitch);T=c.pel-R@_o0;c.b=(R,T);fx,lt,tw=(list(spine)+[0,0])[:3]
        for b,w in zip(('spine05','spine04','spine03','spine02','spine01'),(.18,.24,.24,.2,.14)):
            o=R@MAN.H[b]+T;R=R@rot([1,0,0],fx*w)@rot([0,1,0],lt*w)@rot([0,0,1],tw*w);T=o-R@MAN.H[b]
        c.R,c.T=R,T;n=(list(np.atleast_1d(neck))+[0])[:2]
        for b,w in zip(('neck01','neck02','neck03','head'),(.25,.25,.2,.3)):
            o=R@MAN.H[b]+T;R=R@rot([1,0,0],n[0]*w)@rot([0,0,1],n[1]*w);T=o-R@MAN.H[b]
        c.hR,c.hT=R,T
    def at(c,p): return c.R@A3(*p)+c.T
    def bk(c,p): return c.b[0]@A3(*p)+c.b[1]
    def hd(c,p): return c.hR@A3(*p)+c.hT
    def sh(c,s,G,shrug=0):
        S='L' if s>0 else 'R';sh0=MAN.seg['sh'+S];cl=MAN.H['clavicle.'+S];sh=c.at(sh0);G=np.array(G,float)
        for _ in range(2):
            d=c.R.T@nrm(G-sh);el=math.degrees(math.asin(max(-1,min(1,d[2]))));up=max(0,el+25)*.33+shrug;fw=max(-18,min(26,-d[1]*24));sh=c.R@rot([0,1,0],-s*up)@rot([0,0,1],-s*fw)@(sh0-cl)+c.at(cl)
        return sh
    def strak(c,s,G,d=(0,0,-1),shrug=0,L=.588):
        "flytt G langs d til armen er strak"
        G=np.array(G,float);d=nrm(d)
        for _ in range(12): v=G-c.sh(s,G,shrug);a=v@d;h2=v@v-a*a;G=G+d*(math.sqrt(max(0,L*L-h2))-a)
        return G
def hw(W,hd,ax,s,**k):
    "hånd ut fra HÅNDLEDDETS plass W, håndretning hd og grepakse ax (mot tommelen)"
    A=nrm(ax);hd=nrm(hd);hd=nrm(hd-A*(hd@A));pn=-np.cross(A,hd)*s;return dict(at=(np.array(W,float)+hd*.082+pn*.030).tolist(),axis=A.tolist(),hand=hd.tolist(),hw=1,**k)
def fot(s,w=.15,y=0,th=0,out=.22,pole=None):
    "fot med hælen løftet th grader; fotballen står stille"
    u=math.radians(th);d=nrm([s*out,-1,0]);b=A3(s*w,y,.0)+d*.13;a=b-d*(.13*math.cos(u)-.06*math.sin(u));a[2]=.015+.06*math.cos(u)+.13*math.sin(u)
    q=dict(at=a.tolist(),toe=[d[0]*math.cos(u),d[1]*math.cos(u),-math.sin(u)],sole=[d[0]*-math.sin(u),d[1]*-math.sin(u),-math.cos(u)],ball=th);q['pole']=list(pole) if pole is not None else [s*(out+.08),-1,0];return q
KNE=lambda s,x,y,z=.055:dict(at=[s*x,y,z],toe=[0,1,-.12],sole=[0,0,1],pole=[s*.1,-1,-.6]) # knestående: vrista i gulvet
# ---------- skuldertrekk ----------
def shrug(k,t,u):
    sv=mix(-2,20,t);pel=[0,.02,.935];p=2;C=Kr(pel,p,[2]);x,y={'bar':(.30,-.135),'db':(.30,-.03),'bak':(.27,.165),'kab':(.24,-.16),'lev':(.33,-.04),'sbak':(.27,.165)}[u]
    G={s:C.strak(s,[s*x,y,.8],shrug=sv) for s in(1,-1)};c=(G[1]+G[-1])/2;ax=lambda s:[-s,0,0]
    if u in('bar','bak'): k.barbell(c,plates=(.225,.225))
    if u=='sbak': k.smith(c,plates=(.225,.225),y=.165)
    if u=='db':
        ax=lambda s:[0,-1,0]
        for s in(1,-1): k.dumbbell(G[s],[0,1,0],L=.36,r=.08)
    if u=='kab':
        a=k.tower(0,-1.25,.22,lift=.04+.10*t);k.cyl(c-A3(.36,0,0),c+A3(.36,0,0),.016);k.ball(c-A3(0,.03,.02),.022);k.cable(a,c-A3(0,.03,.02))
    if u=='lev':
        ax=lambda s:[0,-1,0]
        for s in(1,-1):
            g=G[s];pv=A3(s*.50,1.0,.95);e=A3(s*.46,-.10,g[2]+.0);k.arm(pv,e,.026);k.cyl(e,[g[0],e[1],g[2]],.018);k.handle([g[0],y,g[2]],[0,1,0],.16);k.plate(A3(s*.56,.32,mix(pv[2],e[2],.62)),(1,0,0),.2,.05)
            k.box([s*.50,1.0,.49],(.07,.09,.98));k.box([s*.50,.45,.03],(.08,1.25,.06))
        k.box([0,1.0,.93],(1.0,.07,.07));k.box([0,1.0,.03],(1.0,.07,.06))
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-4,hands=both(lambda s:grep(G[s],ax(s),pole=[s*.5,1,0],hand=[0,0,-1],shrug=sv)),feet=stand(.13))
R1=[1.0,.4,1.4,.25]
for n,u,az in(('Barbell shrug','bar',30),('Dumbbell shrug','db',32),('Barbell shrug behind the back','bak',145),('Cable shrug','kab',150),('Leverage shrug','lev',145),('Smith machine behind the back shrug','sbak',150)):
    ex(n,dict(trapes=1,ovrerygg=.4,underarm=.4),az=150 if u=='db' else az,el=8,r=R1,th=1)(lambda k,t,u=u:shrug(k,t,u))
@ex('Calf-machine shoulder shrug',dict(trapes=1,ovrerygg=.4),az=145,el=9,r=R1,th=1)
def _(k,t):
    sv=mix(-2,20,t);d=A3(0,0,.11);C=Kr([0,.02,.935],1,[1]);z=mix(1.585,1.625,t)
    k.box([0,-.62,1.05],(.10,.10,2.1));k.box([0,-.30,.03],(.60,.95,.06));k.box([0,-.05,.085],(.60,.30,.05),mat='p')
    pv=A3(0,-.62,1.70)
    for s in(1,-1):
        P=A3(s*.135,-.01,z);a=A3(s*.27,-.36,z+.045);k.cyl(pv+A3(s*.06,0,0),a,.024,mat='r');k.cyl(a,[s*.27,.06,z+.045],.024,mat='r');k.cyl([s*.27,0,z+.045],P+A3(0,0,.03),.02,mat='r');k.box(P,(.11,.24,.06),rot([0,1,0],s*16),'p',.025)
    k.cyl(pv-A3(.12,0,0),pv+A3(.12,0,0),.035)
    return dict(pelvis=[0,.02,1.045],pitch=1,spine=[1],neck=-2,hands=both(lambda s:dict(at=(C.strak(s,[s*.29,-.03,.8],shrug=sv)+d).tolist(),pole=[s*.5,1,0],shrug=sv)),feet=both(lambda s:dict(at=[s*.12,0,.185],toe=[s*.2,-1,0])))
# ---------- håndledd ----------
def ha(a): u=math.radians(a);return A3(0,-math.cos(u),math.sin(u)) # 0=fram, + = opp
def sitt(k,x=.17,pit=36,L=.85):
    k.bench([0,.33,.43],L=L);return dict(pelvis=[0,.12,.54],pitch=pit,spine=[10],neck=-6),both(lambda s:dict(at=[s*x,-.30,.075],toe=[s*.15,-1,0],pole=[s*.12,-1,.6]))
def kabstang(k,c,t):
    o=k.tower(0,-1.30,.22,lift=.03+.06*t);k.cyl(c-A3(.27,0,0),c+A3(.27,0,0),.016);m=c+A3(0,-.035,-.01);k.ball(m,.022,'s');k.cable(o,m)
def hsitt(k,t,u,opp,en=False):
    b,f=sitt(k);a=mix(-52,42,t) if opp else mix(-55,30,t);q=1 if opp else -1;H={}
    for s in(1,-1):
        if en and s<0: H['R']=flat([-.17,-.22,.625],hand=[.1,-1,-.05],pole=[-1,.4,0]);continue
        H['L' if s>0 else 'R']=hw([s*.165,-.395,.655],ha(a),[q*s,0,0],s,pole=[s*.35,.3,-1])
    g=A3(*H['L']['at']);c=A3(0,g[1],g[2])
    if u=='db':
        for S in H:
            if 'axis' in H[S]: k.dumbbell(H[S]['at'],[1,0,0],L=.29,r=.055)
    if u=='bar': k.barbell(c,L=1.5,plates=(.13,))
    if u=='kab': kabstang(k,c,t)
    return dict(b,hands=H,feet=f)
UA=dict(underarm=1);RW=[.9,.3,1.2,.25]
for n,u,o,e in(('Wrist curl','db',1,0),('Reverse wrist curl','db',0,0),('Seated one-arm dumbbell palms-down wrist curl','db',0,1),('Seated one-arm dumbbell palms-up wrist curl','db',1,1),('Seated palm-up barbell wrist curl','bar',1,0),('Seated palms-down barbell wrist curl','bar',0,0),('Seated two-arm palms-up low-pulley wrist curl','kab',1,0)):
    ex(n,UA,az=58 if u!='kab' else 115,el=12,r=RW,th=1)(lambda k,t,a=(u,o,e):hsitt(k,t,*a))
def hbenk(k,t,opp,kab=False):
    k.bench([0,-.17,.46],L=1.15,head=(1,0,0));a=mix(-55,42,t) if opp else mix(-55,30,t);q=1 if opp else -1
    H=both(lambda s:hw([s*.17,-.335,.505],ha(a),[q*s,0,0],s,pole=[s*.3,.3,-1]));g=A3(*H['L']['at']);c=A3(0,g[1],g[2])
    if kab: kabstang(k,c,t)
    else: k.barbell(c,L=1.7,plates=(.13,))
    return dict(pelvis=[0,.36,.46],pitch=34,spine=[14],neck=-4,hands=H,feet=both(lambda s:KNE(s,.13,.62)))
for n,o,c in(('Palms-down wrist curl over a bench',0,0),('Palms-up barbell wrist curl over a bench',1,0),('Cable wrist curl',1,1)):
    ex(n,UA,az=58 if not c else 112,el=13,r=RW,th=1)(lambda k,t,a=(o,c):hbenk(k,t,*a))
@ex('Reverse curl',dict(underarm=1,biceps=.6),az=36,r=[1.0,.25,1.5,.25],th=.6)
def _(k,t):
    a=math.radians(28+102*t);e=A3(.255,-.035,1.14);d=A3(-.02,-math.sin(a),-math.cos(a));W=e+d*.262;H=both(lambda s:hw(W*[s,1,1],d*[s,1,1],[-s,0,0],s,pole=[s*.25,1,-.6]));g=H['L']['at'];k.barbell([0,g[1],g[2]],L=1.7,plates=(.16,))
    return dict(pelvis=[0,.02,.935],pitch=-1,hands=H,feet=stand(.15))
@ex('Finger curl',UA,az=40,el=8,r=[1.0,.4,1.4,.3],th=.5)
def _(k,t):
    C=Kr([0,.02,.935],1);cu=mix(.35,1,t);H={}
    for s in(1,-1): H['L' if s>0 else 'R']=hw(C.strak(s,[s*.27,-.185,.8],L=.505),[0,0,-1],[-s,0,0],s,curl=cu,pole=[s*.5,1,0])
    g=A3(*H['L']['at']);k.barbell([0,g[1],g[2]-.050*(1-t)],plates=(.17,))
    return dict(pelvis=[0,.02,.935],pitch=1,neck=14,hands=H,feet=stand(.14))
@ex('Standing palms-up barbell behind the back wrist curl',UA,az=135,el=8,r=RW,th=1)
def _(k,t):
    C=Kr([0,.0,.935],3);a=math.radians(mix(-8,58,t));H={}
    for s in(1,-1): w=C.strak(s,[s*.25,.16,.85],L=.505);H['L' if s>0 else 'R']=hw(w,[0,math.sin(a),-math.cos(a)],[-s,0,0],s,pole=[s*.6,1,0])
    g=H['L']['at'];k.barbell([0,g[1],g[2]],plates=(.17,));return dict(pelvis=[0,.0,.935],pitch=3,neck=-2,hands=H,feet=stand(.14))
def skive(k,t,klem):
    C=Kr([0,.02,.935],1);H={}
    for s in(1,-1):
        g=C.strak(s,[s*.30,-.04,.8],L=.60 if klem else .585);S='L' if s>0 else 'R'
        if klem:
            H[S]=dict(at=[g[0],g[1],g[2]+.004*t],palm=[-s,0,0],hand=[0,0,-1],curl=.13,pole=[s*.5,1,0])
            for i in(0,1): k.plate(A3(s*(.283-.027*i),-.04,g[2]-.155+.004*t),(1,0,0),.17,.024)
        else:
            H[S]=dict(at=g.tolist(),axis=[0,-1,0],hand=[0,0,-1],hw=1,curl=mix(.30,.62,t),pole=[s*.5,1,0]);k.plate(A3(s*.30,-.04,g[2]-.17-.045*(1-t)),(1,0,0),.19,.03)
    return dict(pelvis=[0,.02,.935],pitch=1,neck=0,hands=H,feet=stand(.15))
ex('Plate pinch',UA,az=40,el=8,r=[2,.2,2,.2],th=0)(lambda k,t:skive(k,t,1))
ex('Standing olympic plate hand squeeze',dict(underarm=1,biceps=.3),az=40,el=8,r=[1.0,.4,1.4,.3],th=.5)(lambda k,t:skive(k,t,0))
@ex('Wrist roller',dict(underarm=1,fdelt=.5),az=48,el=8,r=[2.4,.3,2.4,.3],th=.45)
def _(k,t):
    C=Kr([0,.04,.935],-3);H={};v=t*2*math.pi*2
    for s in(1,-1): W=C.sh(s,[s*.14,-.6,1.37]);W=A3(s*.13,W[1]-.495,1.36);H['L' if s>0 else 'R']=hw(W,ha(-8+32*s*math.sin(v)),[-s,0,0],s,pole=[s*.6,.1,-1])
    c=(A3(*H['L']['at'])+A3(*H['R']['at']))/2;c[0]=0;k.cyl(c-A3(.27,0,0),c+A3(.27,0,0),.019,mat='s');z=mix(.42,1.08,t);k.cyl(c-A3(.016+.018*t,0,0),c+A3(.016+.018*t,0,0),.024,mat='t');k.cable(c,[0,c[1],z]);k.plate([0,c[1],z-.10],(1,0,0),.125,.04);k.cyl([0,c[1],z-.02],[0,c[1],z+.03],.008)
    return dict(pelvis=[0,.04,.935],pitch=-3,neck=2,hands=H,feet=stand(.15))
@ex('Wrist rotations with straight bar',UA,az=38,el=10,r=[1.1,.2,1.1,.2],th=0)
def _(k,t):
    c=A3(0,-.40,1.10);H={};v=mix(-1,1,t)
    for s in(1,-1): d=ha(6+34*s*v);h=hw([0,0,0],d,[-s,0,0],s);H['L' if s>0 else 'R']=hw(c+A3(s*.20,0,0)-h['at'],d,[-s,0,0],s,pole=[s*.45,1,-.8])
    k.barbell(c,L=1.6,plates=(.10,));return dict(pelvis=[0,.02,.935],pitch=0,neck=16,hands=H,feet=stand(.15))
@ex('Dumbbell lying pronation',dict(underarm=1,bdelt=.3),az=60,el=14,r=[1.0,.3,1.3,.25],th=.5)
def _(k,t): # på magen, overarmen rett ut til siden, underarmen svinger fra hengende til fram
    k.bench([0,.22,.46],L=1.45);pel=[0,.25,.632];sh=Kr(pel,90).sh(1,[.5,-.2,.4]);e=sh+A3(.257,0,0);a=math.radians(mix(0,82,t));d=A3(0,-math.sin(a),-math.cos(a));g=e+d*.345;k.dumbbell(g,[1,0,0],L=.28,r=.055)
    return dict(pelvis=pel,pitch=90,neck=-6,hands={'L':dict(at=g.tolist(),axis=[-1,0,0],hand=d.tolist(),hw=1,pole=[1,0,0]),'R':flat([-.03,-.42,.50],hand=[1,-.2,0],pole=[-1,-.3,-.2])},feet=both(lambda s:dict(at=[s*.10,1.09,.54],toe=[0,.6,-1],sole=[0,1,.6],pole=[0,0,-1])))
@ex('Dumbbell lying supination',dict(underarm=1,bdelt=.3),az=-50,el=14,r=[1.0,.3,1.3,.25],th=.6)
def _(k,t): # på siden, albuen mot kroppen, underarmen roteres opp
    k.bench([0,.0,.46],L=1.95);pel=[0,-.15,.685];sh=Kr(pel,-90,roll=-90).sh(1,[-.2,.1,.9]);e=sh+A3(-.02,-.255,.02);a=math.radians(mix(-22,68,t));d=A3(-math.cos(a),0,math.sin(a));g=e+d*.345;k.dumbbell(g,[0,1,0],L=.28,r=.055)
    return dict(pelvis=pel,pitch=-90,roll=-90,neck=8,hands={'L':dict(at=g.tolist(),axis=[0,1,0],hand=d.tolist(),hw=1,pole=[.2,-1,.1]),'R':flat([.0,.84,.53],palm=[0,0,1],hand=[0,1,0],pole=[-1,0,-.1])},feet={'L':dict(at=[-.12,-.93,.62],toe=[-1,-.5,0],sole=[.5,-1,0],pole=[-1,0,0]),'R':dict(at=[-.10,-.93,.515],toe=[-1,-.5,0],sole=[.5,-1,0],pole=[-1,0,0])})
# ---------- nakke ----------
NA=dict(hals=1,trapes=.4);RN=[1.0,.3,1.4,.3]
def ligg_nakke(k,t,ned):
    if ned: k.bench([0,.49,.46],L=1.22);pel=[0,.35,.630];p=90;n=mix(34,-22,t);py=.075
    else: k.bench([0,-.44,.46],L=1.06);pel=[0,-.34,.575];p=-90;n=mix(-30,30,t);py=-.215
    C=Kr(pel,p,[0],n);z=1.665;c=C.hd([0,py,z]);ax=C.hR@A3(0,1,0);k.plate(c,ax,.145,.04)
    H={}
    for s in(1,-1):
        g=C.hd([s*.150,py,z-.01]);H['L' if s>0 else 'R']=dict(at=g.tolist(),axis=(C.hR@A3(0,0,1)).tolist(),hand=(C.hR@A3(s*.15,1 if ned else -1,0)).tolist(),hw=1,curl=.62,pole=[s*1,.1 if ned else -.35,-.5])
    f=both(lambda s:dict(at=[s*.10,1.19,.54],toe=[0,.6,-1],sole=[0,1,.6],pole=[0,0,-1])) if ned else both(lambda s:dict(at=[s*.22,-.70,.075],toe=[s*.3,-1,0],pole=[s*.3,-.7,1]))
    return dict(pelvis=pel,pitch=p,neck=n,hands=H,feet=f)
ex('Lying face down plate neck resistance',NA,az=62,el=14,r=RN,th=.6)(lambda k,t:ligg_nakke(k,t,1))
ex('Lying face up plate neck resistance',dict(hals=1),az=118,el=14,r=RN,th=.8)(lambda k,t:ligg_nakke(k,t,0))
@ex('Seated head harness neck resistance',NA,az=58,el=9,r=RN,th=.5)
def _(k,t):
    b,f=sitt(k,x=.22,pit=30);n=mix(34,-26,t);b.update(neck=n,pitch=30,spine=[6]);C=Kr(b['pelvis'],30,[6],n)
    k.tube([C.hd([.088*math.sin(a),-.070-.112*math.cos(a),1.695+.02*math.cos(a)]) for a in np.linspace(0,2*math.pi,17)],.011,'t')
    for s in(1,-1): k.tube([C.hd([s*.088,-.075,1.69]),C.hd([s*.092,-.10,1.60]),C.hd([s*.055,-.20,1.535])],.008,'t')
    m=(C.hd([.055,-.20,1.535])+C.hd([-.055,-.20,1.535]))/2+A3(0,-.02,-.05)
    for s in(1,-1): k.cyl(C.hd([s*.055,-.20,1.535]),m,.006)
    n_=14
    for i in range(n_): k.ball(m-A3(0,0,.022*i+.01),.0105,'s')
    q=m-A3(0,0,.022*n_+.01);k.cyl(m,q-A3(0,0,.04),.004);k.plate(q-A3(0,0,.105),(1,0,0),.12,.04)
    return dict(b,hands=both(lambda s:flat([s*.215,-.20,.625],hand=[s*-.25,-1,-.1],pole=[s*1,.5,.2])),feet=f)
# ---------- gange, slede ----------
def steg(s,t,w=.11,fram=.22,bak=.16,loft=.12):
    "s=+1 er framme/løftet ved t=0, s=-1 ved t=1; begge i gulvet midtveis"
    q=(1-t) if s>0 else t;u=2*q-1
    if u>=0: return dict(at=[s*w,-fram*u,.075+loft*math.sin(u*math.pi/2)],toe=[s*.12,-1,.10*u],pole=[s*.15,-1,.2])
    y=bak*-u;return fot(s,w,y,24*-u,.12)
RG=[.75,.03,.75,.03]
@ex("Farmer's walk",dict(underarm=1,trapes=.8,mage=.35,sete=.3),az=56,el=8,r=RG,th=0)
def _(k,t):
    dz=.012*math.sin(math.pi*t);pel=[.02*(2*t-1),.0,.925+dz];C=Kr(pel,3,[1,0,4*(1-2*t)]);G={}
    for s in(1,-1):
        G[s]=C.strak(s,[s*.32,-.03-.03*s*(1-2*t),.8]);c=G[s];k.cyl(c-A3(0,.62,.05),c+A3(0,.62,-.05),.022,mat='s')
        k.handle(c,[0,1,0],.15)
        for e in(-1,1): k.cyl(c+A3(0,e*.075,0),c+A3(0,e*.085,-.05),.012);k.plate(c+A3(0,e*.44,-.05),(0,1,0),.19,.05);k.plate(c+A3(0,e*.495,-.05),(0,1,0),.19,.05)
    return dict(pelvis=pel,pitch=3,spine=[1,0,4*(1-2*t)],neck=-2,hands=both(lambda s:grep(G[s],[0,-1,0],pole=[s*.5,1,0],hand=[0,0,-1])),feet=both(lambda s:steg(s,t)))
@ex('Rickshaw carry',dict(underarm=1,trapes=.8,forside=.4,sete=.4,mage=.35),az=42,el=11,r=RG,th=0)
def _(k,t):
    dz=.012*math.sin(math.pi*t);pel=[0,.0,.925+dz];C=Kr(pel,3,[1]);G={s:C.strak(s,[s*.33,-.03,.8]) for s in(1,-1)};z=G[1][2]
    for s in(1,-1): k.cyl([s*.33,-.85,z],[s*.33,.85,z],.021,mat='s');k.cyl([s*.33,.70,z],[s*.75,.70,z],.024);[k.plate([s*(.50+.05*i),.70,z],(1,0,0),.2,.045) for i in(0,1)];[k.plate([s*(.50+.05*i),-.70,z],(1,0,0),.2,.045) for i in(0,1)];k.cyl([s*.33,-.70,z],[s*.75,-.70,z],.024)
    k.cyl([-.33,.85,z],[.33,.85,z],.021);k.cyl([-.33,-.85,z],[.33,-.85,z],.021)
    return dict(pelvis=pel,pitch=3,spine=[1],neck=-2,hands=both(lambda s:grep(G[s],[0,-1,0],pole=[s*.5,1,0],hand=[0,0,-1])),feet=both(lambda s:steg(s,t)))
@ex('Sled push',dict(forside=1,sete=.9,legg=.6,bakside=.4),az=62,el=9,r=[.6,.03,.6,.03],th=0)
def _(k,t):
    pel=[0,.10,.80+.01*math.sin(math.pi*t)];p=48;C=Kr(pel,p,[2]);gy=-.66;k.slede([0,gy-.25,0],h=1.05,plates=3);G={s:A3(s*.25,gy,.93) for s in(1,-1)}
    def ff(s):
        q=(1-t) if s>0 else t;m=math.sin(math.pi*q)*.10*(1 if q>.5 else .3);b=fot(s,.12,mix(.72,.02,q),mix(38,14,q),.10,[s*.12,-1,.1]);b['at'][2]+=m;return b
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-26,hands=both(lambda s:grep(G[s],[0,0,1],pole=[s*.8,.6,-.8],hand=[0,-1,.1],hw=1)),feet=both(ff))
@ex('Scapular pull-up',dict(ovrerygg=1,trapes=.6,lats=.7,underarm=.3),az=200,el=6,r=[.9,.5,1.2,.3],th=1)
def _(k,t):
    k.pullup(2.28);sv=mix(8,-22,t);G=A3(.29,0,2.28);z=1.18;p=mix(-2,-8,t)
    for _ in range(12): C=Kr([0,.04+.03*t,z],p,[-3]);sh=C.sh(1,G,sv);z+=(G[2]-math.sqrt(.588**2-(G[0]-sh[0])**2-sh[1]**2))-sh[2]
    return dict(pelvis=[0,.04+.03*t,z],pitch=p,spine=[-3],neck=-4,hands=both(lambda s:grep(G*[s,1,1],[-s,0,0],pole=[s*1,.3,-.6],hand=[0,-.05,1],shrug=sv)),feet=both(lambda s:dict(at=[s*.08,.36,z-.72],toe=[0,.25,-1],sole=[0,1,.25],pole=[s*.1,-1,-.3])))
# ---------- vektløfting: nøkkelstillinger ----------
def LF(k,t,N,gx,w0=.15,plates=(.225,),blokk=0,rekv=None):
    """N = liste (tid, dict): pel=(y,z), p=lening, sp=rygg, nk=nakke, bar=('f',y,z)=armen strak og bekkenet tilpasses stanghøyden | ('s',y) strak arm ned | ('r',) foran på skuldrene | ('b',) på ryggen | ('o',y) strak over hodet | ('p',y,z) fritt punkt,
    ha=håndvinkel (0 ned, 90 fram, 180 opp), po=albueretning (ut,y,z), shr=skuldertrekk, w=fotbredde, ut=tåvinkel, th=hælløft, fL/fR=(y,hælløft) for splitt, hopp=høyde"""
    def los(d,mode):
        b=d['bar'];pel=[0,d['pel'][0],d['pel'][1]];K=lambda:Kr(pel,d['p'],[d['sp']],d['nk']);C=K();m=mode or b[0]
        if m=='f':
            for _ in range(10): C=K();g=C.strak(1,[gx,b[1],.3],shrug=d['shr']);pel[2]+=b[2]-g[2]
            return pel,A3(0,b[1],b[2])
        if m=='s': return pel,C.strak(1,[gx,b[1],.5],shrug=d['shr'])*[0,1,1]
        if m=='o': return pel,C.strak(1,[gx,b[1],2.],(0,0,1),d['shr'],.590)*[0,1,1]
        if m=='r': return pel,C.at([0,-.135,1.425])
        if m=='b': return pel,C.at([0,.082,1.452])
        return pel,A3(0,b[1],b[2])
    D=dict(sp=2,nk=0,ha=0,po=(.6,1,0),shr=0,w=w0,ut=.25,th=0,hopp=0,fL=None,fR=None);T=[a for a,_ in N];Q=[]
    for _,d in N:
        d={**D,**d};d['fL']=d['fL'] or (0,d['th']);d['fR']=d['fR'] or (0,d['th']);pel,g=los(d,None);d['pel']=(pel[1],pel[2]);d['g']=g;Q.append(d)
    i=min(max(int(np.searchsorted(T,t,'right'))-1,0),len(T)-2);u=(t-T[i])/(T[i+1]-T[i]);a,b=Q[i],Q[i+1]
    d={q:mix(a[q],b[q],u) for q in('pel','p','sp','nk','ha','po','shr','w','ut','hopp','g','fL','fR')}
    ma,mb=a['bar'][0],b['bar'][0];ma,mb=[('s' if m=='f' else m) for m in(ma,mb)];pel=[0,*d['pel']];g=A3(*d['g'])
    if ma==mb and ma!='p': d['bar']=(ma,g[1]);pel,g=los(d,ma)
    h=d['hopp'];pel=[0,float(pel[1]),float(pel[2]+h)];g=g+A3(0,0,h);v=math.radians(d['ha']);k.barbell(g,plates=plates)
    if blokk>0: [k.box([e*.76,-.10,blokk/2],(.36,.62,blokk),mat='p') for e in(-1,1)]
    if blokk<0: k.box([0,-.05,-blokk/2],(.62,.60,-blokk),mat='p')
    F={}
    for s in(1,-1):
        S='L' if s>0 else 'R';y,th=d['f'+S];f=fot(s,d['w'],y,th,d['ut'],[s*(d['ut']+.12),-1,.05]);f['at'][2]+=h;F[S]=f
    return dict(pelvis=pel,pitch=float(d['p']),spine=[float(d['sp'])],neck=float(d['nk']),hands=both(lambda s:dict(at=[s*gx,g[1],g[2]],axis=[-s,0,0],hand=[0,-math.sin(v),-math.cos(v)],hw=.9,pole=[s*d['po'][0],d['po'][1],d['po'][2]],shrug=float(d['shr']))),feet=F)
CG,SG=.26,.44 # grepbredde vending / rykk
def drag(g): # draget fra gulvet; g='c' eller 's'
    s=g=='s';return dict(F=dict(pel=(.33 if s else .32,.5),p=57 if s else 53,nk=-24,bar=('f',-.125,.228)),
      K=dict(pel=(.34,.70 if s else .72),p=56 if s else 52,nk=-22,bar=('s',-.125)),
      H=dict(pel=(.10,.855),p=20,nk=-8,bar=('s',-.165)),
      E=dict(pel=(-.035,.985),p=-7,nk=2,bar=('s',-.188),shr=17,th=32),
      P=dict(pel=(.02,.92),p=2,nk=0,bar=('p',-.215,1.30 if s else 1.18),ha=35 if s else 25,po=(1,.15,.75),shr=10,th=6))
RK=dict(bar=('r',),ha=200,po=(-.30,-1,.10));OH=dict(ha=186,po=(1,.35,-.3))
STA=dict(pel=(.02,.935),p=0,**RK);RKV=dict(pel=(.14,.73),p=10,nk=-6,w=.20,ut=.42,**RK);RBU=dict(pel=(.24,.44),p=20,nk=-14,w=.20,ut=.45,**RK)
def oh(y,pel,p,nk=-6,**q): return {**dict(pel=pel,p=p,nk=nk,bar=('o',y)),**OH,**q}
OST=oh(.0,(.02,.935),0);OKV=oh(.0,(.16,.72),14,-8,w=.21,ut=.42);OBU=oh(.02,(.28,.44),31,-22,w=.21,ut=.45)
def lf(n,m,N,gx,r,th,az=48,el=8,**q): ex(n,m,az=az,el=el,r=r,th=th)(lambda k,t:LF(k,t,N,gx,**q))
c,s_=drag('c'),drag('s')
MC=dict(bakside=.8,sete=1,forside=.8,trapes=.8,korsrygg=.5);MS=dict(sete=1,trapes=.8,forside=.8,bakside=.7,sdelt=.5)
RL=[1.9,.5,1.9,.35]
ledd=lambda *a:[(i/(len(a)-1),d) for i,d in enumerate(a)]
seq=lambda *a:list(a)
# vending
lf('Power clean',MC,seq((0,c['F']),(.125,c['K']),(.25,c['H']),(.375,c['E']),(.5,c['P']),(.75,RKV),(1,STA)),CG,RL,.75)
HS=dict(pel=(.02,.935),p=2,bar=('s',-.15));HK=dict(pel=(.25,.81),p=42,nk=-16,bar=('s',-.135));HU=dict(pel=(.33,.755),p=55,nk=-24,bar=('s',-.125))
SF=dict(fL=(-.34,0),fR=(.42,46),ut=.10,w=.13)
T_=dict(pel=(.10,.80),p=4,nk=-10,bar=('p',-.255,1.60),ha=125,po=(1,.25,.2),w=.18,ut=.34);TS={**T_,**dict(pel=(.02,.935),p=0,bar=('p',-.255,1.70),w=.15,ut=.25)}
DIP=dict(pel=(.06,.815),p=1,**RK);DRV=dict(pel=(.0,.99),p=-2,nk=-14,bar=('p',-.205,1.60),ha=186,po=(.9,-.6,-.6),th=30)
OSP=oh(.0,(.02,.755),1,-4,**SF);RSP=dict(pel=(.05,.74),p=5,nk=-4,**RK,**SF)
v=lambda *a:[(i/8,d) for i,d in a]
def BL(g): return dict(pel=(.30,.72),p=44,nk=-20,bar=('f',-.135,.52))
lf('Clean and jerk',{**MC,'sdelt':.5},v((0,c['F']),(1,c['H']),(2,c['E']),(3,RBU),(4,STA),(5,DIP),(6,DRV),(7,OSP),(8,OST)),.27,[3.0,.5,3.0,.4],.875)
lf('Snatch',MS,v((0,s_['F']),(1,s_['K']),(2,s_['H']),(3,s_['E']),(4,s_['P']),(5,T_),(6,OBU),(8,OST)),SG,[2.4,.5,2.4,.4],.75)
lf('Power snatch',MS,v((0,s_['F']),(1,s_['K']),(2,s_['H']),(3,s_['E']),(4,s_['P']),(5,T_),(6,OKV),(8,OST)),SG,[2.2,.5,2.2,.4],.75)
lf('Muscle snatch',{**MS,'sdelt':.7},v((0,s_['F']),(1,s_['K']),(2,s_['H']),(3,s_['E']),(5,{**s_['P'],'pel':(.02,.935),'th':0}),(6,TS),(8,OST)),SG,[2.2,.5,2.2,.4],.625)
lf('Split snatch',MS,v((0,s_['F']),(1,s_['K']),(2,s_['H']),(3,s_['E']),(4,s_['P']),(5,T_),(6,OSP),(8,OST)),SG,[2.4,.5,2.4,.4],.75,az=56)
lf('Split clean',MC,v((0,c['F']),(1,c['K']),(2,c['H']),(3,c['E']),(4,c['P']),(6,RSP),(8,STA)),CG,[2.2,.5,2.2,.4],.75,az=56)
lf('Clean from blocks',MC,v((0,BL(0)),(2,c['H']),(3,c['E']),(4,c['P']),(6,RBU),(8,STA)),CG,RL,.75,blokk=.29)
lf('Power clean from blocks',MC,v((0,BL(0)),(2,c['H']),(3,c['E']),(4,c['P']),(6,RKV),(8,STA)),CG,RL,0,blokk=.29)
lf('Snatch from blocks',MS,v((0,BL(1)),(2,s_['H']),(3,s_['E']),(4,s_['P']),(5,T_),(6,OBU),(8,OST)),SG,[2.1,.5,2.1,.4],.75,blokk=.29)
lf('Power snatch from blocks',MS,v((0,BL(1)),(2,s_['H']),(3,s_['E']),(4,s_['P']),(5,T_),(6,OKV),(8,OST)),SG,[2.1,.5,2.1,.4],.75,blokk=.29)
lf('Hang clean',MC,v((0,HS),(2,HK),(3,c['H']),(4,c['E']),(5,c['P']),(6,RBU),(8,STA)),CG,RL,.25)
lf('Hang clean (below the knees)',MC,v((0,HS),(2,HU),(3,c['H']),(4,c['E']),(5,c['P']),(6,RBU),(8,STA)),CG,RL,.25)
lf('Hang snatch',MS,v((0,HS),(1,HK),(2,s_['H']),(3,s_['E']),(4,s_['P']),(5,T_),(6,OBU),(8,OST)),SG,[2.2,.5,2.2,.4],.125)
lf('Hang snatch (below knees)',MS,v((0,HS),(1,HU),(2,s_['H']),(3,s_['E']),(4,s_['P']),(5,T_),(6,OBU),(8,OST)),SG,[2.2,.5,2.2,.4],.125)
RD=[1.1,.4,1.6,.3]
lf('Clean deadlift',dict(bakside=1,sete=1,korsrygg=.7,forside=.6,trapes=.5),v((0,c['F']),(3,c['K']),(5,c['H']),(8,HS)),CG,RD,0)
lf('Snatch deadlift',dict(bakside=1,sete=.9,korsrygg=.7,ovrerygg=.5,trapes=.5),v((0,s_['F']),(3,s_['K']),(5,s_['H']),(8,HS)),SG,RD,0)
lf('Clean pull',dict(trapes=1,sete=.9,bakside=.8,forside=.6,legg=.5),v((0,c['F']),(3,c['K']),(5,c['H']),(8,c['E'])),CG,[1.1,.25,1.6,.4],1,az=58)
SHM=dict(trapes=1,ovrerygg=.4,underarm=.4);KS=dict(pel=(.05,.92),p=8,nk=-5,bar=('s',-.15),shr=-2)
lf('Clean shrug',SHM,[(0,KS),(1,{**KS,'pel':(.0,.94),'p':0,'shr':20})],CG,R1,1,az=38)
lf('Snatch shrug',SHM,[(0,KS),(1,{**KS,'pel':(.0,.94),'p':0,'shr':20})],SG,R1,1,az=38)
lf('Romanian deadlift from deficit',dict(bakside=1,sete=.8,korsrygg=.6,underarm=.3),[(0,{**HS,'hopp':.15}),(1,dict(pel=(.29,.845),p=76,nk=-22,bar=('s',-.11),hopp=.15))],CG,[1.7,.25,1.2,.3],1,az=62,blokk=-.15)
lf('Wide stance stiff legs',dict(bakside=1,innside=.6,sete=.7,korsrygg=.5),[(0,dict(pel=(.02,.885),p=2,bar=('s',-.15),w=.36,ut=.4)),(1,dict(pel=(.25,.845),p=80,nk=-22,bar=('s',-.10),w=.36,ut=.4))],CG,[1.7,.25,1.2,.3],1,az=40)
# støt og over hodet
BA=dict(bar=('b',),ha=190,po=(.35,.55,-1));BST=dict(pel=(.02,.935),p=3,nk=-4,**BA);BDP=dict(pel=(.07,.82),p=6,nk=-6,**BA)
MO=dict(sdelt=1,triceps=.6,fdelt=.7,forside=.5,trapes=.4)
lf('Thruster',dict(forside=1,sete=.8,fdelt=.8,sdelt=.6,triceps=.6),v((0,STA),(3,RBU),(5,{**STA,'nk':-12}),(6,{**DRV,'th':0,'pel':(.0,.94)}),(8,OST)),.28,[2.0,.35,1.8,.3],.375)
lf('Jerk dip squat',dict(forside=1,sete=.5,legg=.4,mage=.3),[(0,STA),(1,{**DIP,'pel':(.07,.79)})],.28,[.9,.15,.8,.3],1,az=58)
lf('Power jerk',{**MO,'forside':.8},v((0,STA),(2,DIP),(4,DRV),(6,oh(.0,(.08,.83),5,w=.20,ut=.38)),(8,OST)),.28,[1.8,.5,1.8,.3],.75)
lf('Split jerk',{**MO,'forside':.8},v((0,STA),(2,DIP),(4,DRV),(6,OSP),(8,OST)),.28,[1.9,.5,1.9,.3],.75,az=58)
KSP=dict(fL=(-.16,0),fR=(.36,42),ut=.10,w=.13)
lf('Jerk balance',{**MO,'forside':.6},v((0,{**dict(pel=(.06,.87),p=0),**RK,**KSP}),(2,{**dict(pel=(.07,.80),p=1),**RK,**KSP}),(4,{**DRV,**KSP,'pel':(.05,.88),'bar':('p',-.17,1.52)}),(8,OSP)),.28,[1.5,.5,1.5,.3],1,az=62)
lf('Push press (behind the neck)',MO,v((0,BST),(2,BDP),(4,{**BST,'pel':(.0,.985),'th':28,'p':0,'nk':8}),(5,dict(pel=(.0,.96),p=2,nk=10,th=12,bar=('p',.13,1.64),ha=186,po=(1,.3,-.7))),(8,OST)),.36,[1.7,.4,1.7,.3],1)
SB=dict(p=8,nk=8,bar=('p',.13,1.60),ha=186,po=(1,.3,-.7));MB=dict(forside=1,sete=.8,sdelt=.7,trapes=.5,mage=.4)
lf('Snatch balance',MB,v((0,BST),(1,BDP),(2,{**BST,'pel':(.0,.985),'th':28}),(4,dict(pel=(.10,.84),w=.18,ut=.35,**SB)),(6,OBU),(8,OST)),SG,[2.0,.5,2.0,.3],.75)
Wd=dict(w=.21,ut=.45)
lf('Heaving snatch balance',MB,v((0,{**BST,**Wd,'pel':(.02,.925)}),(2,{**BDP,**Wd}),(3,{**BST,**Wd,'pel':(.02,.925)}),(5,{**SB,**Wd,'pel':(.12,.80)}),(8,OBU)),SG,[1.8,.4,1.8,.3],1,az=52)
lf('Rack delivery',dict(fdelt=1,trapes=.7,ovrerygg=.4,biceps=.4),v((0,{**c['P'],'pel':(.02,.935),'th':0,'bar':('p',-.20,1.16)}),(4,dict(pel=(.02,.935),p=0,bar=('p',-.21,1.30),ha=110,po=(.9,-.6,.2))),(8,STA)),.27,[.9,.4,1.1,.3],0)
lf('Olympic squat',dict(forside=1,sete=.8,innside=.4,korsrygg=.4),[(0,{**BST,'w':.17,'ut':.35}),(1,dict(pel=(.23,.41),p=27,nk=-16,w=.17,ut=.42,**BA))],.33,[1.7,.15,1.2,.3],1,az=52)
@ex('Frankenstein squat',dict(forside=1,sete=.8,mage=.5,ovrerygg=.4),az=52,el=8,r=[1.7,.15,1.2,.3],th=.8)
def _(k,t):
    P=LF(k,t,[(0,{**STA,'w':.17,'ut':.35}),(1,{**RBU,'w':.18})],.3);C=Kr(P['pelvis'],P['pitch'],P['spine']);H={}
    for s in(1,-1): sh=C.sh(s,C.sh(s,[s*.2,-2,1.4])+A3(0,-.5,.06));H['L' if s>0 else 'R']=flat(sh+A3(-s*.01,-.585,.09),palm=[0,0,-1],hand=[0,-1,.12],pole=[s*1,0,-.6])
    k.P=[flytt(p,(0,-.025,.078),1,1) for p in k.P];return dict(P,hands=H)
@ex('Kneeling jump squat',dict(sete=1,forside=.8,bakside=.5,legg=.5),az=56,el=9,r=[1.6,.4,1.6,.4],th=.5)
def _(k,t):
    T=[0,.25,.5,.625,1];I=lambda *a:float(np.interp(t,T,a));pel=[0,I(.02,.13,-.02,.13,-.10),I(.505,.42,.64,.47,.935)];p=I(4,24,14,26,2);C=Kr(pel,p,[2]);b=C.at([0,.082,1.452]);k.barbell(b);k.mat_((0,.12),(1.0,1.2))
    F={}
    for s in(1,-1):
        a=I(174,174,60,0,0);u=math.radians(a);d=A3(s*.25*(1-a/180),-1,0);d=nrm(d);F['L' if s>0 else 'R']=dict(at=[s*I(.14,.14,.17,.19,.17),I(.46,.46,.20,-.11,-.11),I(.07,.07,.24,.09,.09)],toe=[d[0]*math.cos(u),d[1]*math.cos(u),-math.sin(u)],sole=[0,math.sin(u),-math.cos(u)],pole=[s*.35,-1,-.5+.5*(t>.5)])
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-p*.5,hands=both(lambda s:dict(at=[s*.36,b[1],b[2]],axis=[-s,0,0],pole=[s*.35,.55,-1],hand=[0,.25,1])),feet=F)
@ex('Kettlebell sumo high pull',dict(trapes=1,sete=.8,forside=.6,sdelt=.6,innside=.5),az=30,el=8,r=[1.1,.25,1.4,.2],th=.85)
def _(k,t):
    q=min(1,t/.625);u=max(0,(t-.5)/.5);pel=mix([0,.22,.60],[0,.02,.905],q);p=mix(42,0,q);C=Kr(pel,p,[2]);y=mix(-.06,-.17,q);g=C.strak(1,[.036,y,.4])
    if u>0: g=mix(g,[.036,-.235,1.29],u)
    k.kettlebell([0,g[1],g[2]],down=[0,-.12*u,-1],r=.105);w=math.radians(mix(0,40,u))
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-18*(1-q),hands=both(lambda s:dict(at=[s*.036,g[1],g[2]],axis=[-s,0,0],hand=[-s*.55*u,-math.sin(w),-math.cos(w)],pole=[s*1,.35-.2*u,.1-.1*u])),feet=both(lambda s:fot(s,.31,0,0,.55,[s*.8,-1,0])))
@ex('Bottoms-up clean from the hang position',dict(underarm=1,biceps=.5,sdelt=.5,sete=.5),az=30,el=8,r=[1.1,.5,1.3,.25],th=1)
def _(k,t):
    q=min(1,t/.625);pel=mix([0,.22,.76],[0,.02,.93],q);p=mix(42,0,q);C=Kr(pel,p,[2,0,0]);a=float(np.interp(t,[0,.25,.625,1],[-12,8,75,180]));A=float(np.interp(t,[0,.25,.625,1],[-12,6,60,162]))
    x=float(np.interp(t,[0,.25,1],[.03,.06,.30]));g0=C.strak(1,[.05,.06,.4]);P=[g0,None,None,None];P[1]=C.strak(1,[.08,-.18,.5]);P[2]=A3(.24,-.46,1.10);P[3]=A3(.30,-.20,1.43)
    g=A3(*[np.interp(t,[0,.25,.625,1],[P[i][j] for i in range(4)]) for j in range(3)]);hd=A3(0,-math.sin(math.radians(a)),-math.cos(math.radians(a)));e=float(np.interp(t,[0,.4,1],[0,0,90]));ax=A3(-math.cos(math.radians(e)),math.sin(math.radians(e)),0);ax=nrm(ax-hd*(ax@hd)) if abs(ax@hd)<.97 else A3(-1,0,0)
    k.kettlebell(g,down=hd,ax=ax,r=.095)
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-18*(1-q),hands={'L':dict(at=g.tolist(),axis=ax.tolist(),hand=hd.tolist(),hw=1,pole=[.6,.8,-.8]),'R':dict(at=mix(C.sh(-1,[-.3,0,.8])+A3(-.16,.14,-.53),[-.38,-.02,.86],q).tolist(),pole=[-.6,1,0])},feet=both(lambda s:fot(s,.20,0,0,.35)))
@ex('Burpee',dict(forside=1,bryst=.8,triceps=.6,mage=.5,sete=.6),az=60,el=9,r=[2.1,.05,2.1,.05],th=.75)
def _(k,t):
    T=[0,.125,.375,.5,.75,1];I=lambda *a:float(np.interp(t,T,a));pel=[0,I(-.02,.05,.24,.22,.165,.15),I(1.12,.90,.42,.50,.475,.19)];p=I(-3,8,58,66,77,88)
    F={}
    for s in(1,-1): f=fot(s,I(.13,.14,.16,.14,.11,.11),I(0,0,0,.42,1.14,1.165),I(38,4,22,55,72,74),.12,[s*mix(.45,.05,t),-1,-.2*t]);f['at'][2]+=I(.115,0,0,.07,0,0);F['L' if s>0 else 'R']=f
    H={}
    for s in(1,-1):
        v_=math.radians(I(178,70,90,90,90,90));at=[s*I(.20,.27,.235,.235,.235,.235),I(-.06,-.44,-.30,-.30,-.30,-.30),I(2.27,1.02,.036,.036,.036,.036)];H['L' if s>0 else 'R']=flat(at,palm=nrm([-s*I(1,.6,0,0,0,0),0,-I(.05,.8,1,1,1,1)]),hand=[-s*.05,-math.sin(v_),-math.cos(v_)],pole=[s*I(.6,.7,.6,.6,.6,.9),I(.5,1,1,1,1,1),I(-.6,-.6,.1,.2,.2,.7)])
    return dict(pelvis=pel,pitch=p,spine=[I(-3,2,12,8,0,-4)],neck=I(-8,-2,-24,-22,-14,-18),hands=H,feet=F)
@ex('Turkish get-up',dict(mage=1,sdelt=.8,sete=.7,forside=.6,skraa=.6),az=-42,el=11,r=[3.2,.5,3.2,.5],th=.5)
def _(k,t):
    T=[0,.25,.375,.5,.625,.75,1];I=lambda *a:float(np.interp(t,T,a));J=lambda *a:[float(np.interp(t,T,[q[i] for q in a])) for i in range(3)]
    pel=J([0,.0,.125],[.02,.0,.135],[.03,.04,.38],[.0,.17,.535],[0,.045,.515],[0,-.06,.62],[.0,-.36,.935]);p=I(-90,-42,-30,-12,2,10,0);ro=I(0,-14,-36,-54,0,0,0);sp=[I(0,10,4,0,0,0,0),I(0,0,-10,-24,0,0,0)];n=[I(8,6,-6,-14,-6,0,0)]
    C=Kr(pel,p,sp,n,0,ro);g=C.sh(1,[.3,.3,2])+A3(.02,0,.5)
    for _ in range(8): sh=C.sh(1,g);g=sh+A3(.03,0,.592)
    k.mat_((0,.0),(1.3,2.0));k.kettlebell(g,down=nrm([.42,.66,-.62]),ax=[-1,0,0],r=.095)
    ft={'L':dict(at=J(*[[.20,-.46,.09]]*6,[.14,-.38,.09]),toe=[.22,-1,0],pole=[.25,-1,.8*(1-t)]),'R':dict(at=J([-.16,-.86,.10],[-.16,-.84,.10],[-.10,-.14,.17],[-.08,.46,.155],[-.08,.46,.155],[-.09,.32,.16],[-.14,-.38,.09]),toe=J([-.15,-.35,1],[-.15,-.35,1],[-.9,-.35,-.3],[-.05,-.45,-.9],[-.05,-.45,-.9],[-.1,-.6,-.8],[-.2,-1,0]),sole=J([0,-1,-.35],[0,-1,-.35],[-.2,-.2,-1],[0,.9,-.45],[0,.9,-.45],[0,.8,-.6],[0,0,-1]),pole=J([0,-.2,1],[-.2,-.2,1],[-1,-.6,.3],[-.15,-1,-.9],[-.1,-1,-.9],[-.1,-1,-.3],[-.25,-1,0]),ball=I(0,0,0,62,62,52,0))}
    rh=J([-.60,.36,.035],[-.46,.36,.035],[-.46,.36,.035],[-.46,.36,.035],[-.40,.02,.52],[-.42,-.06,.60],[-.40,-.36,.84]);w=I(1,1,1,1,0,0,0)
    return dict(pelvis=pel,pitch=p,roll=ro,spine=sp,neck=n,hands={'L':dict(at=g.tolist(),axis=[-1,0,0],hand=[0,0,1],hw=1,pole=[1,.2,0]),'R':flat(rh,palm=nrm([.9*(1-w),.0,-w-.05]),hand=nrm([-.7*w,.5*w,-1.0*(1-w)]),pole=[-.6,1,-.1])},feet=ft)
