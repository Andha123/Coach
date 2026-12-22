from lib import *
V=lambda p,v:rot([1,0,0],p)@A3(*v)
OPP=[1.0,.3,1.6,.25] # draget går 0->1
RY=dict(lats=1,ovrerygg=.8,biceps=.5,bdelt=.4)
CH=dict(lats=1,biceps=.6,ovrerygg=.6,underarm=.35)
MK=dict(korsrygg=1,sete=.8,bakside=.8,trapes=.5,underarm=.4)
GM=dict(korsrygg=1,bakside=.8,sete=.6)
def to(w,c,ax=-1,pole=(.6,1,-.2),dax=0,**kw): # begge hender på stang gjennom c; ax -1 overgrep, 1 undergrep
    return both(lambda s:grep([s*w,c[1],c[2]],[ax*s,0,0],[s*pole[0],pole[1],pole[2]],**kw))
def fot(w=.16,y=0,z=0,out=.22,px=None):
    return both(lambda s:dict(at=[s*w,y,.075+z],toe=[s*out,-1,0],pole=[s*(px or out+.05),-1,0]))
def tverr(k,c,L=1.05,w=.32): # benk på tvers (langs x), c = midt på puta
    c=A3(*c);k.box(c-A3(0,0,.04),(L,w,.08),mat='p',bev=.025);k.box(c-A3(0,0,.11),(L*.85,.07,.06))
    for e in(-1,1): k.box([c[0]+e*L*.36,c[1],(c[2]-.08)/2],(.06,.06,c[2]-.08));k.box([c[0]+e*L*.36,c[1],.022],(.07,.44,.045))
def foran(pel,z,ay=0,az=.075,r1=.062,r2=.10): # y rett foran beina i høyde z, så stanga går utenpå leggen og låret
    kn,an,_=MAN.ik(A3(0,pel[1],pel[2]),A3(0,ay,az),MAN.lc,MAN.ld,A3(0,-1,0));y=9.
    for u in np.linspace(0,1,41):
        for c,r in((an+(kn-an)*u,r1),(kn+(A3(0,pel[1],pel[2])-kn)*u,r1+(r2-r1)*u)):
            h=r*r-(z-c[2])**2
            if h>0: y=min(y,c[1]-math.sqrt(h))
    return y-.022
def klar(c,pel,ay=0,az=.075,**k): c=A3(*c);c[1]=min(c[1],foran(pel,c[2],ay,az,**k));return c
def rett(P,G,r=.56): # G(r) -> hender; finner r så armene er helt strake
    for _ in range(6): P['hands']=G(r);MAN.pose(P,skinn=False);r+=.5178-MAN.info['rekkR'][2]
    return r
# ================= MARKLØFT =================
def mark(k,t,z0=.23,dz=0,w=.235,plates=(.225,),typ='bar',grip=.0145,bands=0,chains=0,block=0,pins=0,rev=0):
    f=lambda z:(.815-(z-dz))/.585
    q=f(z0)*(1-t);bz=.803-.573*q # hofta og knærne først, så stanga går fri av lårene
    p=1+137*q-78*q*q;py=.02+.58*q-.24*q*q;c=A3(0,-.115 if typ=='smith' else -.13+.02*q,bz);u=V(p,[0,-.02,.455]);pel=A3(0,py,min(.941,bz-u[2]+math.sqrt(.6036**2-(py+u[1]-c[1])**2)))
    if typ!='smith': c=klar(c,pel)
    c[2]+=dz;pel[2]+=dz
    if typ=='smith': k.smith(c,plates=plates)
    else: k.barbell(c,plates=plates,grip=grip)
    if dz: k.box([0,-.02,dz/2],(.62,.62,dz),mat='p')
    if block:
        for e in(-1,1): k.box([e*.76,-.13,(z0-.225)/2],(.34,.5,z0-.225),mat='p')
    if pins:
        k.rack(.55,-.45)
        for e in(-1,1): k.box([e*.55,-.03,z0-.045],(.05,.72,.05),mat='r');k.box([e*.55,.31,z0/2-.02],(.06,.06,z0-.04),mat='r')
    if bands:
        for e in(-1,1): k.box([e*.60,-.12,.02],(.10,.34,.04));[k.band([e*.60,-.12+j*.13,.04],[e*.60,c[1]+j*.018,c[2]],.009) for j in(-1,1)]
    if chains: k.chain(c)
    if rev:
        k.rack(.60,-.42,2.3);
        for e in(-1,1): k.box([e*.60,-.24,2.28],(.07,.45,.06));[k.band([e*.60,-.12+j*.05,2.26],[e*.60,c[1]+j*.018,c[2]],.009) for j in(-1,1)]
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-3-25*q,hands=to(w,c,pole=(.6,.5,0)),feet=fot(.13,0,dz,.18,.25))
for n,a in {'Deadlift':{},'Axle deadlift':dict(grip=.026),'Deadlift with bands':dict(bands=1),'Deadlift with chains':dict(chains=1),'Deficit deadlift':dict(dz=.09),'Rack pull':dict(z0=.50,pins=1),'Rack pull with bands':dict(z0=.50,block=1,bands=1),'Reverse band deadlift':dict(rev=1),'Smith machine deadlift':dict(typ='smith')}.items():
    ex(n,MK,az=118,r=[1.1,.3,1.6,.25],th=.25)(lambda k,t,a=a:mark(k,t,**a))
# ================= GOOD MORNING =================
def gm(k,t,smith=0,strak=0):
    p=8+44*t if smith else 3+(80 if strak else 70)*t;pel=mix([0,.03,.94],[0,.30,.895] if strak else [0,.31,.83],t)
    if strak: pel[2]=.075+math.sqrt(.876**2-pel[1]**2)
    if smith: r=math.radians(p);pel[1]=.505*math.sin(r)-.085*math.cos(r);pel[2]=.075+math.sqrt((.874-.03*t)**2-(pel[1]-.07)**2)
    c=lok(pel,p,[0,.085,.505]);yf=.07 if smith else 0
    k.smith(c,plates=(.225,)) if smith else k.barbell(c,plates=(.17,))
    q=V(p,[0,.55,-1])
    return dict(pelvis=pel,pitch=p,spine=[1],neck=-4-26*t,hands=both(lambda s:grep([s*.36,c[1],c[2]],[-s,0,0],[s*.35,q[1],q[2]],V(p,[0,.25,1]))),feet=fot(.14 if strak else .17,yf))
ex('Good morning',GM,az=118)(lambda k,t:gm(k,t))
ex('Stiff leg barbell good morning',dict(korsrygg=.9,bakside=1,sete=.6),az=118)(lambda k,t:gm(k,t,strak=1))
ex('Smith machine good morning',GM,az=122)(lambda k,t:gm(k,t,smith=1))
@ex('Seated good morning',dict(korsrygg=1,sete=.5,bakside=.4),az=122,th=.7)
def _(k,t):
    tverr(k,[0,.05,.46]);p=2+52*t;pel=[0,.04,.565];c=lok(pel,p,[0,.085,.505]);k.barbell(c,plates=(.17,));q=V(p,[0,.55,-1])
    return dict(pelvis=pel,pitch=p,spine=[6*t],neck=-4-20*t,hands=both(lambda s:grep([s*.36,c[1],c[2]],[-s,0,0],[s*.35,q[1],q[2]],V(p,[0,.25,1]))),feet=both(lambda s:dict(at=[s*.36,-.38,.075],toe=[s*.6,-1,0],pole=[s*.8,-1,.4])))
# ================= FOROVERBØYD ROING =================
def roing(k,t,p=62,pel=(0,.27,.80),w=.30,ax=-1,z0=.43,typ='bar',zl=.20,plates=(.225,),dd=.157):
    e=lok(pel,p,[0,-dd,zl]);c=mix(A3(0,-.15,z0),e,t);c[1]=mix(-.15,e[1],t*t);c=klar(c,pel)
    if typ=='smith': c[1]=-.115
    if typ=='smith': k.smith(c,plates=plates)
    elif typ=='bar': k.barbell(c,plates=plates)
    pp=V(p,[0,1,-.35])
    if typ in('bar','smith'): H=to(w,c,ax,(.55 if ax<0 else .15,pp[1],pp[2]))
    else:
        e=lambda s:lok(pel,p,[s*.30,-.04,zl]) if typ[-1]=='n' else lok(pel,p,[s*.30,-.20,.23])
        def G(s):
            g=mix([s*(.30 if typ[-1]=='n' else .25),-.15,z0+.02],e(s),t)
            if typ[-1]!='n': g[1]=min(mix(-.15,e(s)[1],t*t),foran(pel,g[2])-.08)
            return g
        A=lambda s:A3(0,-1,0) if typ[-1]=='n' else nrm(A3(-s*(1-.0*t),-.15,0))
        for s in(1,-1): k.kettlebell(G(s),ax=A(s),r=.09) if typ[0]=='k' else k.dumbbell(G(s),A(s))
        H=both(lambda s:grep(G(s),A(s),[s*(.15 if typ[-1]=='n' else .5),pp[1],pp[2]]))
    return dict(pelvis=list(pel),pitch=p,spine=[0,0,0],neck=-22,hands=H,feet=fot(.16) if typ[-1]!='n' else fot(.12,px=.14))
for n,a,az in(('Barbell row',{},118),('Reverse grips bent over barbell row',dict(ax=1,w=.24,zl=.16,dd=.175),122),('Smith machine bent over row',dict(typ='smith'),122),('Bent over two-dumbbell row',dict(typ='db'),122),('Bent over two-dumbbell row with palms in',dict(typ='dbn',zl=.12),122),('Two-arm kettlebell row',dict(typ='kbn',zl=.12),122)):
    ex(n,RY,az=az,el=9,r=OPP,th=.8)(lambda k,t,a=a:roing(k,t,**a))
ex('Pendlay row',dict(ovrerygg=1,lats=.9,biceps=.5,bdelt=.5,korsrygg=.4),az=118,el=9,r=[.8,.2,1.2,.4],th=.0)(lambda k,t:roing(k,t,p=80,pel=(0,.36,.735),z0=.23,w=.34,zl=.36,dd=.185))
@ex('Alternating kettlebell row',RY,az=122,el=9,r=[1.0,.1,1.0,.1],th=.0)
def _(k,t):
    p=62;pel=[0,.27,.80];pp=V(p,[0,1,-.35]);u={1:t,-1:1-t}
    G=lambda s:mix([s*.30,-.15,.43],lok(pel,p,[s*.30,-.04,.12]),u[s])
    for s in(1,-1): k.kettlebell(G(s),ax=(0,-1,0),r=.09)
    return dict(pelvis=pel,pitch=p,spine=[0,0,8*(1-2*t)*-1],neck=-22,hands=both(lambda s:grep(G(s),[0,-1,0],[s*.15,pp[1],pp[2]])),feet=fot(.12,px=.14))
@ex('Dumbbell row',dict(lats=1,ovrerygg=.7,biceps=.5,bdelt=.4),az=-50,el=10,r=OPP,th=.8)
def _(k,t):
    k.bench([.12,-.02,.45],L=1.2);pel=[0,.24,.875];p=74;g=mix([-.25,-.22,.42],[-.28,-.02,.80],t);k.dumbbell(g,[0,-1,0])
    return dict(pelvis=pel,pitch=p,spine=[0,0,-6+8*t],neck=-22,hands={'L':flat([.17,-.27,.452],pole=[.6,.5,0]),'R':grep(g,[0,-1,0],[-.15,1,.7])},feet={'L':dict(at=[.12,.55,.52],toe=[0,1,-.12],sole=[0,.12,1],pole=[0,-1,-.6]),'R':dict(at=[-.22,.36,.075],toe=[-.2,-1,0],pole=[-.2,-1,0])})
@ex('One-arm kettlebell row',dict(lats=1,ovrerygg=.7,biceps=.5,bdelt=.4),az=-50,el=9,r=OPP,th=.8)
def _(k,t): # utfallsstilling, fri hånd på fremre lår
    pel=[0,.16,.74];p=62;g=mix([-.24,-.27,.38],lok(pel,p,[-.30,-.05,.13]),t);k.kettlebell(g,ax=(0,-1,0));pp=V(p,[0,1,-.3])
    return dict(pelvis=pel,pitch=p,spine=[0,0,-5+7*t],neck=-22,hands={'L':flat([.14,-.17,.635],palm=(0,.1,-1),hand=(-.2,-1,-.15),pole=[1,.5,.3]),'R':grep(g,[0,-1,0],[-.15,pp[1],pp[2]])},feet={'L':dict(at=[.13,-.22,.075],toe=[.15,-1,0],pole=[.1,-1,0]),'R':dict(at=[-.17,.62,.10],toe=[-.25,-1,-.25],ball=15,sole=[0,.25,-1],pole=[-.2,-1,-.2])})
# ================= NEDTREKK =================
def nedapp(k,lift,py=-.28,z=2.2): # nedtrekksapparat foran figuren; returnerer trinsa
    k.stabel(0,-.92,lift,h=z);k.box([0,(-.92+py)/2,z+.03],(.08,abs(-.92-py)+.12,.07));k.cyl([-.016,py,z-.05],[.016,py,z-.05],.055,mat='g')
    k.sete([0,.02,.485],d=.36);k.box([0,-.45,.04],(.08,.95,.05));k.box([0,-.42,.38],(.06,.06,.72));k.box([0,-.36,.715],(.06,.16,.05))
    for e in(-1,1): k.rulle([e*.14,-.28,.715],w=.20,r=.05)
    return A3(0,py,z-.10)
SF=lambda:both(lambda s:dict(at=[s*.17,-.36,.075],toe=[s*.25,-1,0],pole=[s*.25,-1,.5]))
def ned(k,t,typ='lat',w=.42,ax=-1,z0=1.56,nakke=0,zl=.40,p0=-5,p1=-17):
    pel=[0,0,.585];py=.06 if nakke else -.28
    a=nedapp(k,.02+.48*t,py)
    p=mix(p0,p1,t)
    if nakke: c0=A3(0,.03,z0);c1=lok(pel,p1,[0,.135,.525]);c=mix(c0,c1,t);c[1]+=.05*math.sin(math.pi*min(1,t*1.1))
    else: c=mix(A3(0,-.21,z0),lok(pel,p1,[0,-.185,zl]),t)
    m=c+A3(0,0,.05);PO=lambda s:[s*mix(.8,.75 if w>.25 else .35,t),mix(.0 if nakke else -.2,.15,t),-1]
    if typ=='lat': k.latbar(c,L=1.16);k.cyl(c,m,.012);k.cable(a,m);H=both(lambda s:grep([s*w,c[1],c[2]],[ax*s,0,0],PO(s)))
    elif typ=='kort': k.cyl(c-A3(.27,0,0),c+A3(.27,0,0),.015);k.cyl(c,m,.012);k.cable(a,m);H=both(lambda s:grep([s*w,c[1],c[2]],[ax*s,0,0],PO(s)))
    else: # to parallelle håndtak ('par') eller V ('v')
        m=c+A3(0,-.02,.15);G=lambda s:c+A3(s*w,0,0)
        A=lambda s:nrm([0,1,.35]) if typ=='par' else nrm([-s*.35,.5,1])
        if typ=='par':
            for s in(1,-1): k.handle(G(s),A(s),.14);[k.cyl(G(s)+A(s)*e*.065,m-A3(s*-.02,0,.03),.010) for e in(-1,1)]
        else:
            for s in(1,-1): k.cyl(m,G(s)-A(s)*.07,.014,mat='s');k.cyl(G(s)-A(s)*.07,G(s)+A(s)*.06,.019,mat='g')
        k.ball(m,.022,'s');k.cable(a,m);H=both(lambda s:grep(G(s),A(s),PO(s)))
    return dict(pelvis=pel,pitch=p,spine=[-4*t],neck=(18 if nakke else -4+4*t),hands=H,feet=SF())
RN=[1.1,.3,1.7,.25]
for n,m,az,a in(('Lat pulldown',CH,150,{}),('Close-grip lat pulldown',CH,135,dict(typ='par',w=.095,z0=1.58)),('Close-grip front lat pulldown',CH,150,dict(w=.15,z0=1.60)),
    ('V-bar pulldown',CH,120,dict(typ='v',w=.065,z0=1.56,zl=.33,p1=-20)),('Underhand cable pulldown',dict(lats=1,biceps=.8,ovrerygg=.5),150,dict(w=.20,ax=1,z0=1.60,zl=.38)),('Underhand pulldown',dict(lats=1,biceps=.8,ovrerygg=.5),125,dict(typ='kort',w=.17,ax=1,z0=1.60,zl=.38)),
    ('Wide-grip pulldown behind the neck',dict(lats=1,ovrerygg=.7,biceps=.5,bdelt=.4),155,dict(nakke=1,w=.47,p0=8,p1=14,z0=1.58))):
    ex(n,m,az=az,el=8,r=RN,th=.75)(lambda k,t,a=a:ned(k,t,**a))
@ex('Single-arm lat pulldown',CH,az=140,el=8,r=RN,th=.8)
def _(k,t):
    pel=[0,0,.585];a=nedapp(k,.02+.4*t);p=mix(-3,-10,t);g=mix([-.17,-.20,1.60],lok(pel,-10,[-.27,-.13,.36]),t);u=nrm(a-g);x=nrm(mix([1,0,0],[0,1,.25],t));d=g+u*.10;k.handle(g,x,.12)
    for e in(-1,1): k.cyl(g+x*e*.055,d,.006,mat='t')
    k.cable(a,d)
    return dict(pelvis=pel,pitch=p,spine=[0,-3+6*t,0],neck=-2,hands={'R':grep(g,x,[-.7,mix(-.2,.2,t),-1]),'L':flat([.17,-.21,.685],hand=(-.1,-1,0),pole=[1,.5,0])},feet=SF())
# ---------- strake armer ----------
def strak(k,t,typ='bar',p0=22,p1=12,a0=128,a1=6,pz=2.05,ty=-1.15,py=.16):
    p=mix(p0,p1,t);pel=mix([0,py,.915],[0,.06,.93],t) if p0<40 else mix([0,.34,.82],[0,.12,.92],t)
    a=k.tower(0,ty,pz,lift=.02+.40*t);sh=lok(pel,p,[0,-.02,.455]);an=mix(a0,a1,t);g=sh+bue([0,0,0],.545,an);u=nrm(g-sh)
    if typ=='bar': m=g+nrm(a-g)*.04;k.cyl(g-A3(.30,0,0),g+A3(.30,0,0),.015);k.cable(a,m);k.ball(m,.02,'s');H=both(lambda s:grep([s*.19,g[1],g[2]],[-s,0,0],[s*.8,.5,.5]))
    else:
        L=g+A3(mix(.07,.17,t),0,0);R=L*A3(-1,1,1);m=g+nrm(a-g)*.22;k.cable(a,m);k.ball(m,.02,'s');k.rope(m,L,R);d={1:nrm(m-L),-1:nrm(m-R)};H=both(lambda s:grep(L if s>0 else R,d[s],[s*.8,.5,.4]))
    return dict(pelvis=pel,pitch=p,spine=[0],neck=-p*.4,hands=H,feet=fot(.15))
SA=dict(lats=1,ovrerygg=.4,triceps=.3,mage=.3)
ex('Straight-arm pulldown',SA,az=125,r=RN,th=.4)(lambda k,t:strak(k,t))
ex('Rope straight-arm pulldown',SA,az=115,r=RN,th=.5)(lambda k,t:strak(k,t,'rope',a0=122,a1=-4))
ex('Lat pullover',SA,az=105,r=RN,th=.25)(lambda k,t:strak(k,t,'rope',p0=62,p1=16,a0=170,a1=2,ty=-1.35))
# ================= OPPTREKK =================
HZ=lambda w:.455+.075+math.sqrt(.583**2-(w-.205)**2)
def hengb(pz,y=.42,x=0): return both(lambda s:dict(at=[x+s*.07,y,pz-.62],toe=[0,.2,-1],sole=[0,1,.2],pole=[s*.1,-1,-.3]))
def opp(k,t,w=.36,ax=(-1,-1),top=1.69,nakke=0,band=0,B=2.28,p1=-12):
    k.pullup(B);pz=mix(B-HZ(w),top,t);pel=[0,mix(.06,.13,t),pz];p=mix(-3,p1,t);neck=-6
    if nakke: pel=[0,mix(-.02,-.13,min(1,t*1.4)),pz];p=mix(2,9,t);neck=14*t
    def H1(S):
        s=X(S);u=ax[0 if S=='L' else 1];return grep([s*w,0,B],[u*s,0,0],[s*.35,mix(-.3,-.55,t),-1] if u>0 else [s,-.1 if nakke else .1,-1])
    F=hengb(pz,pel[1]+.35)
    if band:
        pel[1]+=.07;fz=pz-.84;fy=pel[1]-.20
        for e in(-1,1): k.band([e*.035,-.02,B],[e*.035,fy-.03,fz-.09],.010)
        k.cyl([-.16,fy-.03,fz-.09],[.16,fy-.03,fz-.09],.012,mat='a');k.cyl([-.05,0,B],[.05,0,B],.024,mat='a')
        F=both(lambda s:dict(at=[s*.08,fy,fz],toe=[s*.1,-1,-.25],pole=[s*.1,-1,.2]))
    return dict(pelvis=pel,pitch=p,spine=[-5*t],neck=neck,hands={S:H1(S) for S in 'LR'},feet=F)
RO=[1.2,.3,1.7,.3]
for n,m,az,a in(('Pull-up',CH,205,{}),('Chin-up',dict(lats=1,biceps=.9,ovrerygg=.5,underarm=.35),40,dict(w=.19,ax=(1,1))),('Wide grip chin-up',CH,195,dict(w=.52,top=1.66)),('Wide-grip rear pull-up',dict(lats=1,ovrerygg=.7,biceps=.5,bdelt=.4),205,dict(w=.50,nakke=1,top=1.68)),
    ('Mixed grip chin',CH,25,dict(w=.24,ax=(-1,1))),('Band assisted pull-up',CH,40,dict(band=1))):
    ex(n,m,az=az,el=6,r=RO,th=.75)(lambda k,t,a=a:opp(k,t,**a))
@ex('V-bar pull-up',CH,az=125,el=6,r=RO,th=.75)
def _(k,t): # V-håndtaket ligger over stanga; stanga går framover langs y
    B=2.32
    for e in(-1,1): k.box([0,e*.95,B/2],(.07,.07,B));k.box([0,e*.95,.03],(1.0,.08,.06))
    k.cyl([0,-.95,B],[0,.95,B],.017);G=lambda s:A3(s*.085,-.02,B-.16)
    for s in(1,-1): k.tube([A3(0,-.09,B+.02),A3(s*.085,-.09,B-.16),A3(s*.085,.05,B-.16),A3(0,.05,B+.02)],.012,'s');k.cyl(A3(s*.085,-.075,B-.16),A3(s*.085,.035,B-.16),.018,mat='g')
    p=mix(-6,-34,t);pel=mix([0,.07,B-.16-1.10],[0,.02,1.54],t)
    return dict(pelvis=pel,pitch=p,spine=[-6*t],neck=-6-6*t,hands=both(lambda s:grep(G(s),[0,1,0],[s*.45,-.3,-1])),feet=hengb(pel[2]-.04,pel[1]+.33))
@ex('Gironda sternum chins',dict(lats=1,ovrerygg=.8,biceps=.6,underarm=.35),az=70,el=6,r=RO,th=.85)
def _(k,t):
    B=2.28;k.pullup(B);p=mix(-8,-58,t);e=A3(0,-.02,B)-V(-58,[0,-.165,.36]);pel=mix([0,.09,B-HZ(.2)],e,t);pel[1]+=.03*math.sin(math.pi*t);q=V(p*.55,[0,.12,-.82])
    return dict(pelvis=pel,pitch=p,spine=[-14*t],neck=-10-14*t,hands=both(lambda s:grep([s*.2,0,B],[s,0,0],[s*.4,-.1,-1])),feet=both(lambda s:dict(at=[s*.06,pel[1]+q[1],pel[2]+q[2]],toe=[0,-.35,-1],sole=[0,1,-.35],pole=[s*.1,-1,-.1])))
@ex('Side to side chins',CH,az=195,el=6,r=[2.4,.25,2.4,.25],th=.375)
def _(k,t):
    B=2.28;k.pullup(B,x=.75);u=np.interp(t,[0,.375,.625,1],[0,1,0,1]);x=np.interp(t,[0,.375,.625,1],[0,.19,0,-.19]);w=.38;pel=[x,mix(.06,.13,u),mix(B-HZ(w),1.655,u)]
    return dict(pelvis=pel,pitch=mix(-3,-12,u),spine=[-4*u],neck=-6,hands=both(lambda s:grep([s*w,0,B],[-s,0,0],[s,.1,-1])),feet=hengb(pel[2],.42,x))
@ex('Rocky pull-up/pulldown',dict(lats=1,ovrerygg=.7,biceps=.6,bdelt=.4),az=125,el=6,r=[2.6,.25,2.6,.25],th=.375)
def _(k,t): # opp foran haka, ned, opp bak nakken
    B=2.28;k.pullup(B,x=.75);K_=[0,.25,.375,.5,.625,.75,1];u=np.interp(t,[0,.375,.625,1],[0,1,0,1]);y=np.interp(t,K_,[.04,.12,.13,.10,-.04,-.13,-.13]);w=.46;pel=[0,y,mix(B-HZ(w),1.675,u)];p=np.interp(t,[0,.375,.625,1],[-3,-12,0,9])
    return dict(pelvis=pel,pitch=p,neck=np.interp(t,[0,.375,.625,1],[-6,-6,4,14]),hands=both(lambda s:grep([s*w,0,B],[-s,0,0],[s,0,-1])),feet=hengb(pel[2],y+.35))
@ex('One arm chin-up',dict(lats=1,biceps=1,underarm=.6,ovrerygg=.5),az=35,el=6,r=[1.6,.3,2.0,.3],th=.7)
def _(k,t):
    B=2.28;k.pullup(B);x=mix(.17,.13,t);pel=[x,mix(.06,.13,t),mix(B-HZ(.2)-.028,1.67,t)];p=mix(-3,-10,t);h=lok(pel,p,[.24,-.17,.12])
    return dict(pelvis=pel,pitch=p,neck=-5,hands={'R':grep([0,0,B],[-1,0,0],[-.35,mix(-.3,-.5,t),-1]),'L':dict(at=list(h),pole=[.6,1,-.2],curl=.8)},feet=hengb(pel[2],pel[1]+.35,x))
def kf(t,T,P): # nøkkelfaser: T tider, P verdier (tall eller vektorer)
    P=np.array(P,float);return float(np.interp(t,T,P)) if P.ndim==1 else np.array([np.interp(t,T,P[:,i]) for i in range(P.shape[1])])
# ================= SITTENDE KABELROING =================
def kabelroing(k,t,en=0,dz=0):
    zs=.33;k.box([0,.02,zs-.04],(.34,.62,.08),mat='p',bev=.025);k.box([0,-.45,zs-.13],(.08,1.5,.08));k.box([0,.22,(zs-.13)/2],(.07,.07,zs-.13));k.box([0,.22,.02],(.5,.08,.04))
    if dz: k.box([0,.02,zs+dz/2],(.42,.42,dz),mat='p',bev=.02)
    a=k.tower(0,-1.45,.42,h=1.9,lift=.02+.42*t);fy=-.80;R=rot([1,0,0],-18)
    for e in(-1,1): k.box([e*.17,fy-.10,.34],(.15,.03,.30),R,'g')
    k.box([0,fy-.10,.24],(.40,.05,.05))
    pel=[0,.0,zs+.10+dz];p=mix(14,-6,t);e=lok(pel,-6,[0,-.20,.17]);c=mix(A3(0,-.76,.67+dz*.8),e,t)
    feet=both(lambda s:dict(at=[s*.15,fy+.02,.36],toe=[s*.12,-.30,1],sole=[0,-1,-.30],pole=[s*.25,-.3,1]))
    if en:
        g=mix([-.05,-.76,.70],lok(pel,-6,[-.18,-.17,.27]),t);u=nrm(a-g);x=nrm(mix([.8,0,.5],[.12,0,1],t));x=nrm(x-u*(x@u));d=g+u*.11;k.handle(g,x)
        for q in(-1,1): k.cyl(g+x*q*.055,d,.006,mat='t')
        k.cable(a,d);H={'R':grep(g,x,[-.25,1,-.5]),'L':flat([.17,-.27,zs+.185],hand=(-.1,-1,.1),palm=(0,.1,-1),pole=[1,.5,0])}
    else:
        u=nrm(a-c);m=c+u*.14;x=lambda s:nrm([-s*.20,0,1]);G=lambda s:c+A3(s*.075,0,0)
        for s in(1,-1): k.cyl(G(s)-x(s)*.06,G(s)+x(s)*.06,.017,mat='g');[k.cyl(G(s)+x(s)*q*.06,m,.009) for q in(-1,1)]
        k.ball(m,.02,'s');k.cable(a,m);H=both(lambda s:grep(G(s),x(s),[s*mix(.5,.3,t),1,-.5]))
    return dict(pelvis=pel,pitch=p,spine=[mix(8,-3,t),0,mix(8,-6,t)*en],neck=-6,hands=H,feet=feet)
ex('Seated cable row',RY,az=130,el=10,r=OPP,th=.85)(lambda k,t:kabelroing(k,t))
ex('Seated one-arm cable pulley row',RY,az=-125,el=10,r=OPP,th=.85)(lambda k,t:kabelroing(k,t,en=1))
ex('Elevated cable row',dict(lats=1,ovrerygg=.8,biceps=.4,trapes=.4),az=115,el=9,r=OPP,th=.85)(lambda k,t:kabelroing(k,t,dz=.16))
# ================= KNESTÅENDE / STÅENDE KABELROING =================
KNE=lambda:both(lambda s:dict(at=[s*.12,.45,.065],toe=[0,1,-.15],sole=[0,.15,1],pole=[s*.12,-1,-.4]))
@ex('Kneeling high pulley row',RY,az=135,el=9,r=OPP,th=.8)
def _(k,t):
    k.mat_((0,.2),(.7,1.2));a=k.tower(0,-1.35,1.95,lift=.02+.38*t);pel=[0,.04,.50];p=mix(12,-4,t);L=mix([.06,-.54,1.29],lok(pel,-4,[.22,-.15,.27]),t);R=L*A3(-1,1,1);m=(L+R)/2+nrm(a-(L+R)/2)*mix(.20,.12,t);k.cable(a,m);k.ball(m,.02,'s');k.rope(m,L,R)
    return dict(pelvis=pel,pitch=p,spine=[-4*t],neck=-8,hands=both(lambda s:grep(L if s>0 else R,nrm(m-(L if s>0 else R)),[s*.5,.9,-.6])),feet=KNE())
@ex('Kneeling single-arm high pulley row',RY,az=-130,el=9,r=OPP,th=.8)
def _(k,t): # ett kne i gulvet
    k.mat_((0,.2),(.7,1.2));a=k.tower(0,-1.45,1.95,lift=.02+.38*t);pel=[0,.04,.50];p=mix(10,-2,t);g=mix([-.12,-.62,1.33],lok(pel,-2,[-.27,-.12,.26]),t);u=nrm(a-g);x=mix([1,0,0],[0,-.3,1],t);x=nrm(x-u*(x@u));d=g+u*.11;k.handle(g,x)
    for q in(-1,1): k.cyl(g+x*q*.055,d,.006,mat='t')
    k.cable(a,d);F=KNE();F['L']=dict(at=[.15,-.42,.075],toe=[.12,-1,0],pole=[.2,-1,.5])
    return dict(pelvis=pel,pitch=p,spine=[0,0,8-14*t],neck=-8,hands={'R':grep(g,x,[-.4,1,-.6]),'L':flat([.15,-.30,.605],palm=(0,0,-1),hand=(-.15,-1,0),pole=[1,.4,.1])},feet=F)
@ex('Shotgun row',RY,az=-125,el=9,r=OPP,th=.85)
def _(k,t): # stående utfall, lav trinse, grepet vris fra overhånd til nøytralt
    a=k.tower(0,-1.55,.55,lift=.02+.42*t);pel=[0,.10,.82];p=mix(34,24,t);g=mix([-.14,-.72,.86],lok(pel,24,[-.26,-.13,.14]),t);u=nrm(a-g);x=mix([1,0,0],[0,-.2,1],t);x=nrm(x-u*(x@u));d=g+u*.11;k.handle(g,x)
    for q in(-1,1): k.cyl(g+x*q*.055,d,.006,mat='t')
    k.cable(a,d)
    return dict(pelvis=pel,pitch=p,spine=[0,0,8-14*t],neck=-18,hands={'R':grep(g,x,[-.3,1,-.2]),'L':flat([.14,-.24,.735],palm=(0,.4,-1),hand=(-.15,-1,-.3),pole=[1,.6,.1])},feet={'L':dict(at=[.13,-.30,.075],toe=[.12,-1,0],pole=[.15,-1,0]),'R':dict(at=[-.16,.48,.09],toe=[-.25,-1,-.15],sole=[0,.15,-1],ball=8,pole=[-.2,-1,0])})
@ex('Sled row',RY,az=60,el=9,r=[1.0,.3,1.4,.25],th=.8)
def _(k,t): # sleden dras mot kroppen med stropper
    pel=[0,.22,.82];p=mix(42,24,t);G=lambda s:mix([s*.15,-.50,.74],lok(pel,24,[s*.25,-.14,.15]),t);y=-1.95+.44*t;k.slede([0,y,0],h=.9)
    for s in(1,-1): g=G(s);q=A3(s*.12,y+.27,.12);u=nrm(q-g);x=A3(0,0,1);x=nrm(x-u*(x@u));k.handle(g,x);[k.cyl(g+x*e*.055,g+u*.12,.006,mat='t') for e in(-1,1)];k.band(g+u*.12,q,.009);k.ball(q,.02,'s')
    def H(s): g=G(s);u=nrm(A3(s*.12,y+.27,.12)-g);x=A3(0,0,1);return grep(g,nrm(x-u*(x@u)),[s*.35,1,-.2])
    return dict(pelvis=pel,pitch=p,neck=-20,hands=both(H),feet=fot(.18,-.02))
# ================= MASKINER =================
def vip(A,B,s_,t): # A->B på sirkelbue i yz; gir (punkt, omdreiningspunkt)
    A=A3(*A);B=A3(*B);m=(A+B)/2;v=B-A;n=nrm([0,-v[2],v[1]]);P=m+n*s_;P[0]=0;a=A-P;b=B-P;a0=math.atan2(a[2],a[1]);b0=math.atan2(b[2],b[1]);d=(b0-a0+math.pi)%(2*math.pi)-math.pi;r=np.linalg.norm(a[1:]);q=a0+d*t;return A3(mix(A[0],B[0],t),P[1]+r*math.cos(q),P[2]+r*math.sin(q)),P
def brystpute(k,pel,p,z=.30,h=.34,d=.135,w=.28): # pute mot brystet med stolpe til gulvet
    c=lok(pel,p,[0,-d-.035,z]);k.box(c,(w,.07,h),rot([1,0,0],p),'p',.025);k.box([0,c[1]-.07,c[2]/2],(.07,.06,c[2]));k.box([0,(c[1]-.07)/2,.04],(.07,abs(c[1])+.05,.06))
@ex('Seated machine row',RY,az=130,el=9,r=OPP,th=.8)
def _(k,t):
    pel=[0,0,.585];k.sete([0,.02,.485]);brystpute(k,pel,2);g,P=vip([.19,-.60,.99],[.27,-.20,.90],  .72,t);P=A3(0,P[1],P[2]);k.stabel(0,-1.05,.02+.35*t,h=1.75);k.box([0,(P[1]-1.05)/2,1.72],(.08,abs(P[1]+1.05)+.1,.07));k.cyl([-.36,P[1],1.70],[.36,P[1],1.70],.028,mat='r')
    for e in(-1,1): q=A3(e*.34,g[1],g[2]);k.arm(A3(e*.34,P[1],1.70),q+A3(0,0,.05));k.cyl(q+A3(0,0,.05),A3(e*g[0],g[1],g[2]+.05),.014);k.cyl(A3(e*g[0],g[1],g[2]+.06),A3(e*g[0],g[1],g[2]-.07),.018,mat='g')
    return dict(pelvis=pel,pitch=2,spine=[mix(3,-3,t)],neck=-4,hands=both(lambda s:grep([s*g[0],g[1],g[2]],[0,0,1],[s*.35,1,-.45])),feet=both(lambda s:dict(at=[s*.24,-.36,.075],toe=[s*.3,-1,0],pole=[s*.4,-1,.5])))
@ex('Leverage high row',RY,az=125,el=9,r=OPP,th=.8)
def _(k,t):
    pel=[0,0,.585];k.sete([0,.02,.485]);brystpute(k,pel,-3);A=[.25,-.49,1.41];B=[.29,-.19,.96];g,P=vip(A,B,-.62,t)
    k.box([0,P[1]-.12,.04],(.95,.10,.08));k.box([0,P[1]/2,.04],(.08,abs(P[1])+.2,.06))
    for e in(-1,1):
        piv=A3(e*.36,P[1],P[2]);k.box([e*.36,P[1]-.02,P[2]/2],(.07,.08,P[2]+.06));q=A3(e*.36,g[1],g[2]);d=nrm(q-piv);k.arm(piv,q);k.cyl(q,A3(e*(g[0]-.07),g[1],g[2]),.017,mat='g');w=piv+d*np.linalg.norm(q-piv)*.55;k.cyl(w,w+A3(e*.16,0,0),.022);k.plate(w+A3(e*.08,0,0),(1,0,0),.17);k.plate(w+A3(e*.125,0,0),(1,0,0),.17)
    return dict(pelvis=pel,pitch=-3,spine=[mix(3,-3,t)],neck=-8,hands=both(lambda s:grep([s*g[0],g[1],g[2]],[-s,0,0],[s*.7,.7,-1])),feet=both(lambda s:dict(at=[s*.24,-.36,.075],toe=[s*.3,-1,0],pole=[s*.4,-1,.5])))
@ex('Machine pullover',dict(lats=1,bryst=.4,triceps=.3,ovrerygg=.3),az=62,el=9,r=RN,th=.35)
def _(k,t):
    k.sete([0,-.02,.485],rygg=True,ang=80,h=.60);pel=[0,.085,.595];p=-10;sh=lok(pel,p,[0,-.02,.455]);an=mix(178,48,t);d=bue([0,0,0],1,an);g=sh+d*.44
    k.stabel(0,.72,.02+.35*t,h=1.7);k.box([0,.55,1.05],(.98,.06,.07))
    for e in(-1,1): piv=A3(e*.46,sh[1],sh[2]);k.box([e*.46,(sh[1]+.55)/2+.03,1.05],(.05,.55-sh[1],.06));k.box([e*.46,.55,.52],(.06,.06,1.05));k.cyl(piv-A3(.03,0,0),piv+A3(.03,0,0),.10,mat='a');k.cyl(piv,piv+d*.47,.022,mat='r')
    q=sh+d*.44;k.cyl(q-A3(.46,0,0),q+A3(.46,0,0),.016)
    return dict(pelvis=pel,pitch=p,neck=4,hands=both(lambda s:grep([s*.17,g[1],g[2]],[-s,0,0],[s*.9,-.9*max(0,-math.cos(math.radians(an))),-.4])),feet=both(lambda s:dict(at=[s*.17,-.42,.075],toe=[s*.2,-1,0],pole=[s*.2,-1,.5])))
@ex('Dumbbell pullover',dict(lats=1,bryst=.8,triceps=.4),az=62,el=12,r=[1.6,.25,1.2,.3],th=.75)
def _(k,t):
    k.bench([0,.02,.46],L=1.25);sh=A3(0,.275,.60);an=mix(-3,97,t);d=A3(0,math.sin(math.radians(an)),math.cos(math.radians(an)));h=sh+d*.55;k.dumbbell(h-d*.045,d,L=.30,r=.068)
    return dict(pelvis=[0,-.18,.575],pitch=-90,spine=[-10],neck=8,hands=both(lambda s:flat(h+A3(s*.05,0,0),palm=d,hand=nrm(A3(-s*.75,d[2]*.5,-d[1]*.5)),pole=[s*1,-.3+.2*t,.3*t])),feet=both(lambda s:dict(at=[s*.27,-.52,.075],toe=[s*.35,-1,0],pole=[s*.35,-.7,1])))
@ex('Cable incline pushdown',dict(lats=1,ovrerygg=.4,triceps=.3,bryst=.3),az=60,el=10,r=RN,th=.45)
def _(k,t): # ligger på skråbenk med ryggen til trinsa, strake armer
    ang=40;p=ang-90;c=A3(0,-.05,.46);k.bench(c,ang=ang);pel=c+V(p,[0,-.118,.10]);sh=lok(pel,p,[0,-.02,.455]);a=k.tower(0,1.35,2.12,h=2.35,face=(0,-1,0),lift=.02+.40*t);an=math.radians(mix(152,28,t));d=V(p,[0,-math.sin(an),-math.cos(an)]);q=V(p,[0,.6,.2]);P=dict(pelvis=pel,pitch=p,neck=8,feet=both(lambda s:dict(at=[s*.26,-.50,.075],toe=[s*.3,-1,0],pole=[s*.4,-1,.8])));G=lambda r:both(lambda s:grep([s*.19,*(sh+d*r)[1:]],[-s,0,0],[s*.9,q[1],q[2]]));g=sh+d*rett(P,G);k.cyl(g-A3(.28,0,0),g+A3(.28,0,0),.015);m=g+nrm(a-g)*.05;k.ball(m,.02,'s');k.cable(a,m);return P
# ================= LIGGENDE PÅ BRYSTET =================
def prone(k,t,p=50,typ='n',sq=0,z0=None):
    pel=A3(0,.10,.66);k.bench(pel+V(p,[0,-.125,-.02]),ang=90-p,head=(0,-1,0));sh=lok(pel,p,[0,-.02,.455])
    a=A3(0,sh[1]-.02,sh[2]-.565)
    if sq: G=lambda s:mix([s*.235,a[1],a[2]],[s*.25,a[1]+.015,a[2]+.085],t)
    elif typ=='n': G=lambda s:mix([s*.23,a[1],a[2]],lok(pel,p,[s*.27,-.05,.20]),t)
    else: G=lambda s:mix([s*.24,a[1],a[2]],lok(pel,p,[s*.42,-.17,.36]),t)
    A=lambda s:A3(0,-1,0) if typ=='n' else A3(-s,0,0)
    q=V(p,[0,1,-.35 if typ=='n' else 0])
    for s in(1,-1): k.dumbbell(G(s),A(s))
    return dict(pelvis=list(pel),pitch=p,spine=[-3-2*t],neck=-28,hands=both(lambda s:grep(G(s),A(s),[s*(.15 if typ=='n' else .8),q[1],q[2]],**(dict(prot=mix(8,-55,t)) if sq else {}))),feet=both(lambda s:dict(at=[s*.27,.62,.10],toe=[s*.25,-1,-.25],sole=[0,.25,-1],ball=15,pole=[s*.5,-1,-.3])))
ex('Chest-supported row',RY,az=140,el=12,r=OPP,th=.8)(lambda k,t:prone(k,t))
ex('Incline bench pull',dict(ovrerygg=1,bdelt=.7,lats=.6,biceps=.4),az=150,el=12,r=OPP,th=.8)(lambda k,t:prone(k,t,p=58,typ='o'))
ex('Middle back shrug',dict(ovrerygg=1,trapes=.7,bdelt=.3),az=150,el=14,r=[.9,.5,1.2,.3],th=.9)(lambda k,t:prone(k,t,sq=1))
def seal(k,t,camb=0):
    zb=.92;k.bench([0,.22,zb],L=1.75);pel=[0,.18,zb+.115];w=.32;y=-.19;dr=.12 if camb else 0;c0=A3(0,y-.03,.47);c1=A3(0,y+.08,zb-.17+dr);c=mix(c0,c1,t)
    if camb: # stang med bøy midt på, så den går klar av benken
        m=c-A3(0,0,dr);k.tube([c+A3(-.70,0,0),c+A3(-.23,0,0),m+A3(-.17,0,0),m+A3(.17,0,0),c+A3(.23,0,0),c+A3(.70,0,0)],.0145,'s')
        for e in(-1,1): k.cyl(c+A3(e*.70,0,0),c+A3(e*.98,0,0),.025);k.plate(c+A3(e*.75,0,0),(1,0,0),.2)
    else: k.barbell(c,plates=(.2,))
    return dict(pelvis=pel,pitch=90,spine=[-2],neck=-27,hands=to(w,c,pole=(.6,.25,1)),feet=both(lambda s:dict(at=[s*.08,1.04,zb+.075],toe=[0,.5,-1],sole=[0,1,.5],pole=[s*.05,0,-1])))
ex('Seal row',dict(ovrerygg=1,lats=.9,bdelt=.5,biceps=.5),az=55,el=10,r=OPP,th=.8)(lambda k,t:seal(k,t))
ex('Lying cambered barbell row',dict(ovrerygg=1,lats=.9,bdelt=.5,biceps=.5),az=140,el=12,r=OPP,th=.8)(lambda k,t:seal(k,t,1))
# ================= T-STANG / LANGSTANG =================
def tstang(k,t,F,g0,z1,over=.36,r=.17): # stang festet i gulvet i F; returnerer (grep, retning framover langs stanga)
    F=A3(*F);g0=A3(*g0);L=np.linalg.norm((g0-F)[1:]);z=mix(g0[2],z1,t);y=F[1]-math.sqrt(L*L-(z-F[2])**2);g=A3(g0[0],y,z);d=nrm(g-F)
    k.cyl(F,g+d*over,.0145);k.cyl(g+d*(over-.26),g+d*over,.025);k.plate(g+d*(over-.16),d,r);k.plate(g+d*(over-.115),d,r);k.box([F[0],F[1]+.02,.045],(.22,.22,.09));k.ball(F,.035,'s')
    return g,d
def trow(k,t,typ='V'):
    p=60;x=0;pel=[x,.27,.80];q=V(p,[0,1,-.35]);over=.42
    g,d=tstang(k,t,(0,1.30,.06),(0,-.15,.39 if typ=='T' else .45),.64 if typ!='en' else .66,over);n=nrm([0,d[2],-d[1]]) # n = opp fra stanga
    if typ=='T': c=g+n*.05;k.cyl(c-A3(.29,0,0),c+A3(.29,0,0),.017);k.cyl(g,c,.022,mat='r');H=both(lambda s:grep(c+A3(s*.22,0,0),[-s,0,0],[s*.6,q[1],q[2]]))
    elif typ=='V':
        for s in(1,-1): k.tube([g+n*.02-d*.07,g+A3(s*.09,0,0)-d*.07-n*.01,g+A3(s*.09,0,0)+d*.07-n*.01,g+n*.02+d*.07],.013,'s')
        H=both(lambda s:grep(g+A3(s*.09,0,0)-n*.01,d,[s*.3,q[1],q[2]]))
    elif typ=='to': H={'L':grep(g+d*.045,d,[.35,q[1],q[2]]),'R':grep(g-d*.055,d,[-.35,q[1],q[2]])}
    else: hv=lok(pel,p,[.17,-.20,.02]);H={'R':grep(g,d,[-.3,q[1],q[2]]),'L':flat([.17,-.02,.62],palm=(-.3,.6,-1),hand=(-.1,-1,-.6),pole=[1,.6,.3])}
    if typ=='T': k.box([0,.02,.02],(.75,.62,.04),mat='g');k.box([0,.70,.03],(.09,1.2,.05))
    dz=.04 if typ=='T' else 0;pel[2]+=dz*.5
    return dict(pelvis=pel,pitch=p,spine=[0,0,(-5+7*t)*(typ=='en')],neck=-24,hands=H,feet=both(lambda s:dict(at=[x+s*.20,0,.075+dz],toe=[s*.25,-1,0],pole=[s*.35,-1,0])))
for n,a,az in(('T-bar row','T',118),('T-bar row with handle','V',118),('Bent over two-arm long bar row','to',110),('Bent over one-arm long bar row','en',-118)):
    ex(n,dict(lats=1,ovrerygg=.9,biceps=.5,bdelt=.4),az=az,el=9,r=OPP,th=.8)(lambda k,t,a=a:trow(k,t,a))
@ex('One-arm long bar row',dict(lats=1,ovrerygg=.8,biceps=.5,bdelt=.4),az=-55,el=9,r=OPP,th=.8)
def _(k,t): # utfall ved siden av stanga
    pel=[0,.16,.74];p=62;q=V(p,[0,1,-.3]);g,d=tstang(k,t,(-.29,1.45,.06),(-.29,-.25,.40),.66,.42)
    return dict(pelvis=pel,pitch=p,spine=[0,0,-5+7*t],neck=-22,hands={'L':flat([.14,-.17,.635],palm=(0,.1,-1),hand=(-.2,-1,-.15),pole=[1,.5,.3]),'R':grep(g,d,[-.15,q[1],q[2]])},feet={'L':dict(at=[.13,-.22,.075],toe=[.15,-1,0],pole=[.1,-1,0]),'R':dict(at=[-.10,.62,.10],toe=[-.1,-1,-.25],ball=15,sole=[0,.25,-1],pole=[-.1,-1,-.2])})
@ex('Lying T-bar row',dict(ovrerygg=1,lats=.9,biceps=.5,bdelt=.5),az=130,el=11,r=OPP,th=.8)
def _(k,t): # maskin: ligger på skrå pute, vektarm under
    p=55;pel=A3(0,.10,.80);c=lok(pel,p,[0,-.165,.22]);k.box(c,(.27,.07,.62),rot([1,0,0],p),'p',.025);b=lok(pel,p,[0,-.22,-.05]);k.cyl(b,[0,b[1]+.02,.05],.03,mat='r');b2=lok(pel,p,[0,-.21,.45]);k.cyl(b2,[0,b2[1]-.12,.05],.03,mat='r');k.box([0,-.10,.03],(.10,1.5,.06));k.box([0,.62,.10],(.62,.34,.03),rot([1,0,0],20),'g')
    F=A3(0,.78,.30);sh=lok(pel,p,[0,-.02,.455]);g0=A3(0,sh[1]-.06,sh[2]-.55);L=np.linalg.norm((g0-F)[1:]);z=mix(g0[2],lok(pel,p,[0,-.16,.28])[2],t);y=F[1]-math.sqrt(L*L-(z-F[2])**2);g=A3(0,y,z);d=nrm(g-F)
    for e in(-1,1): f=F+A3(e*.40,0,0);k.box([e*.40,F[1],.16],(.06,.06,.32));h=g+A3(e*.40,0,0);k.arm(f,h);k.cyl(h,g+A3(e*.20,0,0),.017,mat='g');k.cyl(h,h+A3(e*.24,0,0),.024);k.plate(h+A3(e*.08,0,0),(1,0,0),.17);k.plate(h+A3(e*.126,0,0),(1,0,0),.17)
    k.box([0,F[1],.03],(.90,.08,.06));q=V(p,[0,1,-.2])
    return dict(pelvis=list(pel),pitch=p,spine=[-3*t],neck=-16,hands=both(lambda s:grep([s*.27,g[1],g[2]],[-s,0,0],[s*.6,q[1],q[2]])),feet=both(lambda s:dict(at=[s*.17,.60,.20],toe=[s*.15,-1,-.36],sole=[0,.36,-1],pole=[s*.3,-1,0])))
@ex('Straight bar bench mid row',RY,az=118,el=10,r=OPP,th=.8)
def _(k,t): # står på benken bak stanga
    zb=.42;k.box([0,.02,zb-.04],(.42,1.10,.08),mat='p',bev=.025);k.box([0,.02,zb-.11],(.07,.95,.06))
    for y in(-.36,.40): k.box([0,y,(zb-.08)/2],(.06,.06,zb-.08));k.box([0,y,.022],(.48,.07,.045))
    p=mix(80,72,t);pel=A3(0,.35,.74+zb);e=lok(pel,72,[0,-.19,.32]);c=mix(A3(0,-.17,zb+.21),e,t);c[1]=mix(-.17,e[1],t*t);c=klar(c,pel,.05,zb+.075);k.barbell(c);q=V(p,[0,1,-.35])
    return dict(pelvis=list(pel),pitch=p,neck=-22,hands=to(.32,c,pole=(.55,q[1],q[2])),feet=fot(.12,.05,zb,.15,.3))
# ================= KROPPSROING =================
def kropp(a,ay): # rett kropp på hælene, vinkel a over gulvet; ay=ankelens y
    u=A3(0,math.cos(math.radians(a)),math.sin(math.radians(a)));return A3(0,ay,.09)+u*.872,u,A3(0,-u[2],u[1])
def invert(k,t,a0=11,kne=0,ax=-1,w=.36,strop=0):
    a=mix(a0-2 if strop else a0,a0+19.9,t);th=math.radians(a0+26.6);R=1.24;h=A3(0,0,.09+R*math.sin(th));ay=-R*math.cos(th);pel,u,n=kropp(a,ay)
    if strop:
        top=1.75;k.rack(.62,0,top+.08,top);g=lambda s:A3(s*.20,mix(-.02,.02,t),h[2]);H={}
        for s in(1,-1): k.cyl([s*.20,0,top],g(s)+A3(0,0,.12),.009,mat='a');[k.cyl(g(s)+A3(0,0,.12),g(s)+A3(0,q*.055,0),.006,mat='a') for q in(-1,1)];k.handle(g(s),(0,1,0),.13);k.cyl([s*.20-.025,0,top],[s*.20+.025,0,top],.027,mat='a')
        H=both(lambda s:grep(g(s),[0,1,0],[s*.35,.5,-1]))
    else: k.rack(.66,0,1.25,h[2]);H=both(lambda s:grep([s*w,0,h[2]],[ax*s,0,0],[s*(.8 if ax<0 else .3),.35,-1]))
    F=both(lambda s:dict(at=[s*.09,ay,.09],toe=list(n+A3(s*.12,0,0)),sole=list(-u),pole=[0,-.3,1])) if not kne else both(lambda s:dict(at=[s*.15,ay+.36,.075],toe=[s*.15,-1,0],pole=[s*.2,-.4,1]))
    return dict(pelvis=list(pel),pitch=a-90,spine=[-2],neck=6,hands=H,feet=F)
IR=dict(ovrerygg=1,lats=.8,biceps=.5,bdelt=.5)
ex('Inverted row',IR,az=62,el=10,r=OPP,th=.8)(lambda k,t:invert(k,t))
ex('Body row',IR,az=50,el=10,r=OPP,th=.8)(lambda k,t:invert(k,t,a0=13,kne=1))
ex('Inverted row with straps',IR,az=55,el=10,r=OPP,th=.8)(lambda k,t:invert(k,t,strop=1))
@ex('Suspended row',IR,az=60,el=8,r=OPP,th=.8)
def _(k,t): # slynge i høyt feste, skrå kropp; stroppen holder samme lengde
    An=A3(0,-.95,2.45);ay=-.42;sh=lambda a:(lambda q:q[0]+q[1]*.455+q[2]*.02)(kropp(a,ay));L=np.linalg.norm(An-sh(38))-.575
    f=lambda a:np.linalg.norm(An-(kropp(a,ay)[0]+kropp(a,ay)[1]*.27+kropp(a,ay)[2]*.13))-L
    lo,hi=38,85
    for _ in range(30): m=(lo+hi)/2;lo,hi=(m,hi) if f(m)>0 else (lo,m)
    a=mix(38,lo,t);pel,u,n=kropp(a,ay);g0=sh(38)+nrm(An-sh(38))*.575;p1=kropp(lo,ay);g1=p1[0]+p1[1]*.27+p1[2]*.13;c=mix(g0,g1,t);G=lambda s:c+A3(s*mix(.13,.24,t),0,0)
    k.straps(An,[G(1),G(-1)]);k.box([0,An[1]-.05,1.25],(.09,.09,2.5));k.box([0,An[1]-.05,.03],(.9,.5,.06))
    X_=lambda s:(lambda w:nrm(mix([-s,0,0],[0,.2,1],t)-w*(mix([-s,0,0],[0,.2,1],t)@w)))(nrm(An-G(s)))
    for s in(1,-1): k.handle(G(s),X_(s));[k.cyl(G(s)+X_(s)*q*.055,G(s)+nrm(An-G(s))*.10,.006,mat='a') for q in(-1,1)]
    return dict(pelvis=list(pel),pitch=a-90,neck=5,hands=both(lambda s:grep(G(s),X_(s),[s*.4,1,-.6])),feet=both(lambda s:dict(at=[s*.12,ay,.09],toe=list(n+A3(s*.15,0,.0)),sole=list(-u),pole=[0,-.6,1])))
@ex('Bodyweight mid row',IR,az=62,el=8,r=OPP,th=.8)
def _(k,t): # henger vannrett under stanga med knærne trukket opp
    B=1.70;k.pullup(B);p=mix(-78,-68,t);w=.38;c=A3(0,0,B);sh0=c-A3(0,-.05,.60);pel=mix(sh0-V(-78,[0,-.02,.455]),c-V(-68,[0,-.155,.33]),t);q=V(p,[0,-.42,-.30])
    return dict(pelvis=list(pel),pitch=p,spine=[4],neck=8,hands=to(w,c,pole=(.8,.5,-1)),feet=both(lambda s:dict(at=[s*.10,pel[1]+q[1],pel[2]+q[2]],toe=[s*.1,-.9,.5],sole=[0,-.5,-1],pole=list(V(p,[s*.25,-.6,1])))))
# ================= RENEGADE =================
@ex('Alternating renegade row',dict(lats=1,ovrerygg=.7,mage=.6,biceps=.5,triceps=.3),az=48,el=11,r=[2.2,.2,2.2,.2],th=.375)
def _(k,t): # planke på kettlebells, annenhver arm
    zk=.24;T=[0,.375,.625,1];u={1:kf(t,T,[0,1,0,0]),-1:kf(t,T,[0,0,0,1])};a=33;c,s_=math.cos(math.radians(a)),math.sin(math.radians(a));an=A3(0,.95,.155);U=A3(0,-c,s_);pel=an+U*.872;p=90-a;sh=pel+U*.455
    G=lambda s:mix([s*.17,sh[1]-.02,zk],lok(pel,p,[s*.26,-.05,.18]),u[s]);q=V(p,[0,1,-.35]);tw=6*(u[1]-u[-1])
    for s in(1,-1): k.kettlebell(G(s),ax=(0,-1,0),r=.082)
    return dict(pelvis=list(pel),pitch=p,spine=[0,0,-tw],neck=-14,hands=both(lambda s:grep(G(s),[0,-1,0],[s*.3,q[1],q[2]])),feet=both(lambda s:dict(at=[s*.24,an[1],an[2]],toe=[0,-.55,-1],sole=[0,1,-.55],ball=55,pole=[s*.1,-.5,-1])))
# ================= STEIN / TØNNE =================
ST=dict(korsrygg=1,sete=.8,bakside=.6,forside=.5,biceps=.4)
def last(k,t,typ): # fra gulvet, opp i fanget, reise seg, opp på bordet (eller holde foran brystet)
    r={'stein':.20,'fat':.18,'trener':.17}[typ];T=[0,.18,.38,.70,1];pl=typ!='trener'
    C=kf(t,T,[[0,-.14,r],[0,-.16,.40],[0,-.21,.76],[0,-.30,1.09],[0,-.70,1.00+r] if pl else [0,-.28,1.16]])
    pel=kf(t,T,[[0,.36,.56],[0,.38,.68],[0,.36,.55],[0,.06,.915],[0,-.08,.905] if pl else [0,.03,.925]]);p=kf(t,T,[76,66,24,-4,22 if pl else -10]);sp=kf(t,T,[18,18,12,0,4 if pl else -4])
    if typ=='stein': k.ball(C,r,'r')
    elif typ=='fat':
        k.cyl(C-A3(.21,0,0),C+A3(.21,0,0),r,mat='s')
        for e in(-1,1): k.cyl(C+A3(e*.08,0,0),C+A3(e*.11,0,0),r+.008,mat='r');k.cyl(C+A3(e*.20,0,0),C+A3(e*.213,0,0),r+.006,mat='g')
    else: k.cyl(C-A3(.165,0,0),C+A3(.165,0,0),.03);[k.plate(C+A3(x,0,0),(1,0,0),r) for x in(-.115,-.069,-.023,.023,.069,.115)]
    if pl: k.box([0,-.78,.48],(.12,.12,.96),mat='r');k.box([0,-.78,.03],(.60,.50,.06),mat='r');k.box([0,-.78,.96],(.60,.44,.08),mat='p')
    ph=kf(t,T,[22,30,45,20,30 if pl else 20]) # hendene under lasten, vinkel framover fra rett under
    def H(s):
        d=A3(0,-math.sin(math.radians(ph)),-math.cos(math.radians(ph)))
        if typ=='stein': wx=.15;n=nrm(A3(s*wx,0,0)+d*math.sqrt(r*r-wx*wx));pos=C+n*(r+.012)
        elif typ=='fat': n=nrm(A3(s*1,0,0)+d*.25);pos=C+A3(s*.225,0,0)+d*.09 # håndflatene mot endene
        else: n=nrm(A3(s*1,0,0)+d*.5);pos=C+A3(s*.15,0,0)+d*.10
        tang=nrm((A3(-s*.8,0,0) if typ=='stein' else A3(0,0,0))+np.cross([1,0,0],d)*-.6);return flat(pos,palm=-n,hand=tang,pole=[s*1,.35,-.2 if t>.2 else .3])
    return dict(pelvis=list(pel),pitch=p,spine=[sp],neck=kf(t,T,[-26,-26,-14,-4,-10]),hands=both(H),feet=fot(.30,0,0,.45,.75))
ex('Atlas stones',ST,az=98,el=8,r=[2.6,.4,2.4,.3],th=.55)(lambda k,t:last(k,t,'stein'))
ex('Atlas stone trainer',ST,az=50,el=8,r=[2.3,.4,2.2,.3],th=.4)(lambda k,t:last(k,t,'trener'))
ex('Keg load',ST,az=70,el=8,r=[2.6,.4,2.4,.3],th=.55)(lambda k,t:last(k,t,'fat'))
# ================= RYGGHEV =================
KR=dict(korsrygg=1,sete=.7,bakside=.6)
def kors(pel,p,d=-.155,z=.36): # armene i kryss over brystet
    f=V(p,[0,1,0]);return both(lambda s:flat(lok(pel,p,[-s*.10,d-(.035 if s>0 else 0),z+(.03 if s>0 else 0)]),palm=f,hand=V(p,[-s*1,0,.45]),pole=V(p,[s*.7,-.5,-1])))
@ex('Back extension',KR,az=75,el=8,r=[1.6,.2,1.2,.4],th=.6)
def _(k,t):
    H=A3(0,-.10,.98);L=A3(0,.7071,-.7071);n=A3(0,-.7071,-.7071);p=mix(43,112,t);an=H+L*.872;R=rot([1,0,0],45)
    k.box(H+L*.20+n*.155,(.42,.30,.09),R,'p',.03);k.cyl(H+L*.20+n*.19,H+L*.20+n*.19+A3(0,.10,-.35),.03,mat='r');q=H+L*.20+n*.19+A3(0,.10,-.35);k.cyl(q,[0,q[1]+.02,.05],.035,mat='r');k.box([0,.25,.03],(.10,1.15,.06));k.box([0,-.32,.03],(.60,.08,.06));k.box([0,.82,.03],(.60,.08,.06))
    f=an+L*.10;k.box(f,(.46,.34,.03),R,'g');k.cyl(f,[0,f[1]-.02,.05],.03,mat='r');c=H+L*.76-n*.115
    for e in(-1,1): k.rulle(c+A3(e*.13,0,0),w=.22,r=.05)
    k.cyl(c,c+n*.32,.018,mat='r')
    return dict(pelvis=list(H),pitch=p,spine=[mix(-2,14,t)],neck=mix(0,6,t),hands=kors(H,p) if t<0 else both(lambda s:flat(lok(H,p,[-s*.10,-.16-.05*t-(.035 if s>0 else 0),.35+(.03 if s>0 else 0)]),palm=V(p,[0,1,0]),hand=V(p,[-s*1,0,.45]),pole=V(p,[s*.7,-.5,-1]))),feet=both(lambda s:dict(at=[s*.12,an[1],an[2]],toe=[s*.1,-1,-1],sole=list(L),pole=list(n+A3(s*.1,0,0)))))
@ex('Hyperextension with no hyperextension bench',KR,az=70,el=9,r=[1.6,.2,1.2,.4],th=.7)
def _(k,t): # på vanlig benk, beina holdt fast med rem
    zb=.62;k.bench([0,.48,zb],L=1.10);pel=A3(0,-.02,zb+.115);p=mix(88,128,t)
    for y in(.52,.62): k.tube([[-.17,y,zb-.08],[-.17,y,zb+.10],[-.12,y,zb+.165],[.12,y,zb+.165],[.17,y,zb+.10],[.17,y,zb-.08],[-.17,y,zb-.08]],.011,'a')
    return dict(pelvis=list(pel),pitch=p,spine=[mix(-3,16,t)],neck=mix(-4,8,t),hands=both(lambda s:flat(lok(pel,p,[-s*.10,-.16-.05*t-(.035 if s>0 else 0),.35+(.03 if s>0 else 0)]),palm=V(p,[0,1,0]),hand=V(p,[-s*1,0,.45]),pole=V(p,[s*.7,-.5,-1]))),feet=both(lambda s:dict(at=[s*.09,.845,zb+.085],toe=[0,1,-.25],sole=[0,.25,1],pole=[s*.05,0,-1])))
@ex('Weighted ball hyperextension',KR,az=65,el=9,r=[1.2,.4,1.6,.2],th=.85)
def _(k,t): # mage på ball, vektskive mot brystet
    r=.30;p=mix(94,66,t);f=V(p,[0,-1,0]);rel=-f*(r+.0)-V(p,[0,-.12,.12]);py=mix(-.02,.02,t);C=A3(0,py-rel[1],r);pel=C+rel;k.swissball(C,r);sp=mix(20,-8,t);sh=V(p+sp*.9,[0,-.20,.35]);c=lok(pel,p,[0,0,.07])+sh;ax=V(p+sp,[0,-1,0]);k.plate(c,ax,.15,.035)
    y=.63;up=V(p+sp,[0,0,1])
    return dict(pelvis=list(pel),pitch=p,spine=[sp],neck=mix(4,-6,t),hands=both(lambda s:dict(at=list(c+A3(s*.152,0,0)),axis=list(up),hand=list(ax*1.0+A3(-s*.3,0,0)),pole=list(V(p+sp,[s*1,.3,-.7])))),feet=both(lambda s:dict(at=[s*.20,y,.155],toe=[0,-.55,-1],sole=[0,1,-.55],ball=55,pole=[s*.15,-.5,-1])))
@ex('Supermans',dict(korsrygg=1,sete=.7,bakside=.5,ovrerygg=.4),az=62,el=12,r=[1.0,.8,1.2,.3],th=1)
def _(k,t):
    k.mat_((0,-.05),(.75,2.2));pel=A3(0,.05,mix(.18,.145,t));p=mix(90,88,t);z=mix(.075,.42,t)
    return dict(pelvis=list(pel),pitch=p,spine=[-30*t],neck=mix(-6,-14,t),hands=both(lambda s:flat([s*.20,mix(-1.07,-.98,t),z],palm=(0,-.3*t,-1),hand=(0,-1,.45*t),pole=[s*1,.2,.2])),feet=both(lambda s:dict(at=[s*.12,mix(.92,.89,t),mix(.10,.33,t)],toe=[0,1,-.25+.45*t],sole=[0,.25-.45*t,1],pole=[s*.05,0,-1])))
# ================= TAU =================
def tau(k,An,g1,g2,hale): k.tube([An,g1,g2,hale],.019,'t')
@ex('Rope climb',dict(lats=1,biceps=.8,underarm=.7,ovrerygg=.5,mage=.3),az=40,el=6,r=[1.5,.2,1.5,.2],th=.6)
def _(k,t): # tauet står stille; kroppen dras opp til øverste hånd, så griper den andre høyere
    top=3.3;y=-.17;k.box([0,y,top+.03],(1.3,.10,.10));T=[0,.55,1]
    zl=2.16;zr=kf(t,T,[1.74,1.80,2.46]);pel=A3(0,.03,kf(t,T,[1.125,1.42,1.45]));k.cyl([0,y,.05],[0,y,top],.019,mat='t')
    ff=kf(t,T,[.62,.62,.66]);fz=pel[2]-ff
    for z in(.3,): k.ball([0,y,.06],.035,'t')
    return dict(pelvis=list(pel),pitch=kf(t,T,[-3,-10,-4]),neck=-14,hands={'L':grep([0,y,zl],[0,0,1],[.8,-.1,-1]),'R':grep([0,y,zr],[0,0,1],[-.8,-.1,-1],)},feet={'L':dict(at=[.055,y+.09,fz],toe=[-.25,-1,-.5],pole=[.6,-1,.3]),'R':dict(at=[-.055,y+.12,fz-.05],toe=[.25,-1,-.5],pole=[-.6,-1,.3])})
@ex('London bridges',dict(lats=1,ovrerygg=.8,biceps=.7,underarm=.6,mage=.3),az=65,el=7,r=[1.8,.3,2.2,.3],th=.6)
def _(k,t): # føttene på låst stang, klatrer opp tauet fra vannrett til oppreist
    An=A3(0,-.30,3.15);ay=-.75;zb=.80;k.box([0,-.30,3.18],(1.3,.10,.10));k.rack(.62,ay,1.25,zb-.095)
    a=mix(12,58,t);u=A3(0,math.cos(math.radians(a)),math.sin(math.radians(a)));n=A3(0,-u[2],u[1]);ank=A3(0,ay,zb);pel=ank+u*.872;sh=pel+u*.455+n*.02
    d=nrm(An-sh);e=nrm(An-(pel+u*.36+n*.2));g=mix(sh+d*.50,pel+u*.42+n*.24,t);D=nrm(An-g);L=g+D*.044;R=g-D*.044
    k.tube([An,L,R,[-.30,R[1]-.06,R[2]-.18],[-.30,R[1]-.02,.25]],.019,'t')
    return dict(pelvis=list(pel),pitch=a-90,neck=8,hands={'L':grep(L,D,[.8,.8,-1]),'R':grep(R,D,[-.8,.8,-1])},feet=both(lambda s:dict(at=[s*.12,ay,zb],toe=list(n+A3(s*.1,0,0)),sole=list(-u),pole=[s*.1,-.4,1])))
# ================= MUSCLE UP =================
MU=dict(lats=1,triceps=.7,bryst=.6,biceps=.5,mage=.4)
@ex('Muscle up',MU,az=50,el=5,r=[2.6,.5,2.4,.35],th=.45)
def _(k,t): # i ringer: heng, drag til brystet, over ringene, press ut
    Z=2.2;T=[0,.40,.62,1];x=kf(t,T,[.20,.20,.27,.25]);pel=kf(t,T,[[0,.06,Z-1.145],[0,.20,Z-.38],[0,.17,Z-.17],[0,.03,Z+.155]]);p=kf(t,T,[-3,-20,28,2]);g=lambda s:A3(s*x,0,Z)
    tl=math.radians(kf(t,T,[4,10,34,32]))
    for s in(1,-1): u=A3(s*math.sin(tl),0,math.cos(tl));k.cyl([s*.45,0,3.35],g(s)+u*.20,.008,mat='a');k.tube([g(s)+A3(0,.10*math.sin(a),0)+u*(.10-.10*math.cos(a)) for a in np.linspace(0,2*math.pi,15)],.015,'t')
    k.box([0,0,3.38],(1.1,.08,.08));th=math.radians(kf(t,T,[0,35,125,180]));ax=[0,math.cos(th),math.sin(th)]
    P=lambda s:kf(t,T,[[s*.6,-.4,-1],[s*.45,.5,-1],[s*.25,1,.5],[s*.3,1,0]]);l=V(kf(t,T,[4,-28,-8,0]),[0,0,-.85])
    return dict(pelvis=list(pel),pitch=p,neck=kf(t,T,[-12,-6,-14,-4]),hands=both(lambda s:grep(g(s),ax,P(s))),feet=both(lambda s:dict(at=[s*.06,pel[1]+l[1],pel[2]+l[2]],toe=[s*.05,-.6,-1],sole=[0,.8,-.6],pole=[s*.1,-1,0])))
@ex('Kipping muscle up',MU,az=62,el=5,r=[1.7,.5,1.9,.35],th=.375)
def _(k,t): # i stang med sving: bue bak, hofte opp mot stanga, over, press ut
    B=2.28;k.pullup(B);T=[0,.375,.625,1];pel=kf(t,T,[[0,-.05,B-1.14],[0,.0,B-.62],[0,.36,B-.13],[0,.15,B+.165]]);p=kf(t,T,[10,-48,42,14]);w=.27
    P=lambda s:kf(t,T,[[s,.1,-.6],[s*.7,.3,-1],[s*.5,1,.6],[s*.4,1,.1]]);l=V(kf(t,T,[26,-78,-14,2]),[0,0,-.84])
    return dict(pelvis=list(pel),pitch=p,spine=[kf(t,T,[-14,8,6,0])],neck=kf(t,T,[-8,4,-20,-8]),hands=both(lambda s:grep([s*w,0,B],[-s,0,0],P(s))),feet=both(lambda s:dict(at=[s*.06,pel[1]+l[1],pel[2]+l[2]],toe=list(V(kf(t,T,[60,-40,20,40]),[0,-1,0])),sole=list(V(kf(t,T,[60,-40,20,40]),[0,0,-1])),pole=list(V(kf(t,T,[26,-78,-14,2]),[s*.1,-1,0]))))) 
