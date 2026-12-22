"""Biceps + legger. Armene regnes ut framover (skulder -> albue -> hånd), så grepet alltid treffer nøyaktig."""
from lib import *
M=MAN;D2=math.radians
# ---------- kropp ----------
def bryst(P):
    o0=(M.seg['hiL']+M.seg['hiR'])/2;pel=A3(*P['pelvis']);R=rot([0,0,1],P.get('yaw',0))@rot([0,1,0],P.get('roll',0))@rot([1,0,0],P.get('pitch',0));Rp,Tp=R,pel-R@o0;fx,lt,tw=(list(P.get('spine',[0,0,0]))+[0,0])[:3]
    for b,w in zip(('spine05','spine04','spine03','spine02','spine01'),(.18,.24,.24,.2,.14)):
        R=R@rot([1,0,0],fx*w)@rot([0,1,0],lt*w)@rot([0,0,1],tw*w);T=Rp@M.H[b]+Tp-R@M.H[b];Rp,Tp=R,T
    return R,Tp
def skulder(C,S,up,fw): # skulderledd med gitt kragebein
    cR,cT=C;sg=X(S);cl=M.H['clavicle.'+S];Rc=cR@rot([0,1,0],-sg*up)@rot([0,0,1],-sg*fw);return Rc@(M.seg['sh'+S]-cl)+cR@cl+cT
def laas(C,S,G,up,fw): # finn shrug/prot som gir akkurat dette kragebeinet
    cR,cT=C;sh0=cR@M.seg['sh'+S]+cT;a=b=0
    for _ in range(8):
        sh=sh0
        for i in range(2):
            dl=cR.T@nrm(G-sh);u0=max(0,math.degrees(math.asin(max(-1,min(1,dl[2]))))+25)*.33;f0=-dl[1]*24;u=u0+a;f=max(-18,min(26,f0+b));sh=skulder(C,S,u,f)
        a=up-u0;b=fw-f0
    return a,b
def pal(S,A,hd): return -np.cross(A,hd)*X(S) # håndflatens retning når A peker mot tommelen
def gr(S,G,A,hand,pole,curl=1,**k): # hånd som griper rundt punktet G
    A=nrm(A);return dict(at=list(A3(*G)),axis=list(A),hand=list(A3(*hand)),hw=1,pole=list(pole),curl=curl,**k)
def fl(S,G,palm,hand,pole,curl=.12): return flat(list(G),list(palm),list(hand),list(pole),curl=curl) # flat hånd som hviler på noe
def arm(P,S,u,d,A,gx=None,up=None,fw=None,curl=1):
    """u = overarmens retning, d = underarmens retning, A = mot tommelen. returnerer (hånd, grepspunkt, akse, albue, skulder)"""
    C=bryst(P);u=nrm(u);d=nrm(d);A=nrm(A);ul=C[0].T@u
    if up is None: up=max(0,math.degrees(math.asin(max(-1,min(1,ul[2]))))+25)*.33
    if fw is None: fw=max(-14,min(22,-ul[1]*20))
    sh=skulder(C,S,up,fw);e=sh+u*M.la
    if gx is not None: # lås bredden på grepet
        x=max(-.9,min(.9,(X(S)*gx-e[0])/M.lb));q=nrm(d*[0,1,1]);d=q*math.sqrt(1-x*x)+A3(x,0,0)
    wr=e+d*M.lb*.9995;hd=nrm(d-A*(d@A));pm=pal(S,A,hd);G=wr+hd*.082+pm*.030;a,b=laas(C,S,G,up,fw)
    m=(sh+wr)/2;pl=e-m;pl=nrm(pl) if np.linalg.norm(pl)>1e-4 else A3(0,1,0)
    return dict(at=list(G),axis=list(A),hand=list(hd),hw=1,pole=list(pl),curl=curl,shrug=a,prot=b),G,A,e,sh
def dirs(s,a,out=0,psi=0): # a = grader fra rett ned og framover
    o=D2(out);v=A3(s*math.sin(o),-math.sin(D2(a))*math.cos(o),-math.cos(D2(a))*math.cos(o));return rot([0,0,1],s*psi)@v
def cu(P,S,ua,fa,sup=90,out=4,fout=0,psi=0,psiu=0,gx=None,**k):
    s=X(S);u=dirs(s,ua,out,psiu);d=dirs(s,fa,fout,psi);N=rot([0,0,1],s*psi)@A3(0,-math.cos(D2(fa)),math.sin(D2(fa)));sd=rot([0,0,1],s*psi)@A3(s,0,0);A=N*math.cos(D2(sup))+sd*math.sin(D2(sup));
    if gx is None: A=nrm(A-d*(A@d))
    return arm(P,S,u,d,A,gx,**k)
def heng(P,S,ua=4,fa=14,out=9): return cu(P,S,ua,fa,0,out,2,curl=.35)[0] # ledig arm
BI=dict(biceps=1,underarm=.4);HA=dict(biceps=1,underarm=.7);RE=dict(underarm=1,biceps=.7)
OPP=[1.05,.3,1.6,.25]
stat=lambda:dict(pelvis=[0,.02,.935],pitch=-1,neck=0)
def P_(P,H,F=None): P=dict(P);P['hands']=H;P['feet']=F or stand(.15);return P
# ---------- utstyr i hendene ----------
def manual(k,g): k.dumbbell(g[1],g[2],L=.30,r=.06)
def stang(k,H,typ='bar',plates=(.17,),L=1.7):
    c=(H['L'][1]+H['R'][1])/2
    if typ=='bar': k.barbell(c,L=L,plates=plates)
    elif typ[:2]=='ez':
        f=nrm(pal('L',A3(1,0,0),nrm(A3(*H['L'][0]['hand'])*[0,1,1])));f=f if typ=='ezs' else -f;k.ez(c-f*.0175,plates=plates,fw=f)
    elif typ=='kabel': k.cyl(c-A3(L/2,0,0),c+A3(L/2,0,0),.0145);[k.cyl(c+A3(e*L/2,0,0),c+A3(e*(L/2-.03),0,0),.02,mat='g') for e in(-1,1)];k.ball(c,.022,'s')
    return c
def to(P,ua,fa,gx,sup=90,**k): return {S:cu(P,S,ua,fa,sup,gx=gx,**k) for S in 'LR'}
hh=lambda H:{S:H[S][0] for S in 'LR'}
# ================= stående =================
def st_bar(k,t,typ='bar',gx=.235,b=22,e=138,plates=(.17,),ez=0,pron=0,strikk=0):
    P=stat();P['pitch']=-1-2*t;H=to(P,6+9*t,mix(b,e,t),gx,-90 if pron else 90-ez,out=mix(5,3,t) if gx<.3 else 9);c=stang(k,H,typ,plates)
    if strikk:
        for s in(-1,1): k.band([s*.13,-.06,.012],c+A3(s*.30,0,-.01));
        k.cyl([-.13,-.06,.012],[.13,-.06,.012],.008,mat='a')
    return P_(P,hh(H))
for n,a in {'Barbell curl':dict(),'Barbell close grip standing biceps curl':dict(gx=.10),'Barbell wide grip standing biceps curl':dict(gx=.40),'EZ-bar curl':dict(typ='ez',gx=.185,ez=17,plates=(.15,)),'Close-grip EZ-bar curl':dict(typ='ezs',gx=.07,ez=15,plates=(.15,)),'Close-grip EZ-bar curl with band':dict(typ='ezs',gx=.07,ez=15,plates=(.13,),strikk=1)}.items():
    ex(n,BI,30 if 'grip' in n else 38,7,OPP,.6)(lambda k,t,a=a:st_bar(k,t,**a))
def st_db(k,t,mode='sup',vek=0,arms='LR',psi=0,sitt=0,strikk=0):
    P=stat()
    if sitt: k.bench([0,.36,.46],L=1.0);P=dict(pelvis=[0,.05,.57],pitch=1,neck=0)
    H={}
    for S in 'LR':
        q=t
        if vek: q=max(0,1-2*t) if S=='R' else max(0,2*t-1)
        if vek==2: q=t if S=='L' else 1-t
        if S not in arms: H[S]=heng(P,S);continue
        if mode=='sup': b=np.interp(q,[0,.12,.45,.7,1],[1,1,.8,0,0]);g=cu(P,S,mix(3,14,q),mix(12,138,q),90*np.interp(q,[0,.15,.6,1] if not sitt else [0,.4,.8,1],[.05,.1,1,1]),mix(9,5,q)+(4+4*sitt)*b,mix(4,2,q)+(6+6*sitt)*b)
        elif mode=='hel': g=cu(P,S,mix(7,14,q),mix(24,138,q),90,mix(9,5,q),mix(5,2,q))
        elif mode=='ham': b=np.interp(q,[0,.15,.4],[1,1,0]);g=cu(P,S,mix(3,12,q),mix(12,132,q),0,mix(9,5,q)+4*b,mix(4,0,q)+5*b)
        elif mode=='kryss': g=cu(P,S,mix(3,12,q),mix(12,124,q),0,mix(9,4,q)+4*max(0,1-2*q),mix(4,0,q)+5*max(0,1-2*q),psi=-46*float(np.interp(q,[0,.3,.85,1],[0,0,1,1])))
        elif mode=='inn': g=cu(P,S,mix(2,8,q),mix(20,132,q),90,mix(7,3,q),0,psi=52)
        H[S]=g[0]
        if strikk: k.handle(g[1],g[2]);k.band([X(S)*.17,-.18,.03],g[1]+A3(0,0,-.02))
        else: manual(k,g)
    if strikk: k.cyl([-.17,-.18,.03],[.17,-.18,.03],.008,mat='a')
    return P_(P,H,both(lambda s:dict(at=[s*.17,-.38,.075],toe=[s*.25,-1,0],pole=[s*.3,-1,.3])) if sitt else None)
VR=[1.9,.25,1.9,.25]
for n,a,m,az,r,th in [('Dumbbell curl',dict(),BI,36,OPP,.7),('Standing dumbbell curl',dict(mode='hel'),BI,24,OPP,.7),('Hammer curl',dict(mode='ham'),HA,42,OPP,.7),('Alternate hammer curl',dict(mode='ham',vek=1),HA,36,VR,1),('Dumbbell alternating hammer curl',dict(mode='ham',vek=2),HA,30,VR,1),('Dumbbell alternate bicep curl',dict(vek=1),BI,30,VR,1),
    ('Dumbbell cross body hammer curl',dict(mode='kryss',vek=1),HA,22,VR,1),('Dumbbell standing inner biceps curl',dict(mode='inn'),BI,18,OPP,.6),('Dumbbell seated bicep curl',dict(sitt=1),BI,40,OPP,.7),('Seated dumbbell inner biceps curl',dict(mode='inn',sitt=1),BI,20,OPP,.6),('Band quick alternating biceps curl',dict(mode='hel',vek=2,strikk=1),BI,34,[.65,.05,.65,.05],1)]:
    ex(n,m,az,7,r,th)(lambda k,t,a=a:st_db(k,t,**a))
def zott(t): # opp med håndflatene opp, vri på toppen, ned med håndflatene ned
    return np.interp(t,[0,.375,.625,1],[0,1,1,0]),np.interp(t,[0,.375,.625,1],[90,90,-80,-80])
ZR=[3.2,.3,3.2,.3]
@ex('Dumbbell Zottman curl',HA,30,7,ZR,.3,runde=True)
def _(k,t):
    q,su=zott(t);P=stat();H={}
    for S in 'LR': g=cu(P,S,mix(7,12,q),mix(22,126,q),su,mix(13,7,q),mix(9,3,q));manual(k,g);H[S]=g[0]
    return P_(P,H)
@ex('Barbell drag curl',dict(biceps=1,underarm=.4,bdelt=.3),62,7,OPP,.6)
def _(k,t):
    P=stat();fa=mix(18,120,t);y=-.215+.344*math.sin(D2(fa))+.03*math.cos(D2(fa))+.02;ua=-math.degrees(math.asin(max(-.2,min(.7,y/.257))));H=to(P,ua,fa,.235,out=7);stang(k,H);return P_(P,hh(H))
@ex('Barbell one arm bicep curl',HA,30,7,OPP,.6)
def _(k,t):
    P=stat();g=cu(P,'L',mix(5,12,t),mix(22,134,t),90,6,3);k.barbell(g[1],g[2],L=1.5,plates=(.12,));return P_(P,dict(L=g[0],R=heng(P,'R',-16,2,12)))
@ex('Barbell bicep curl with deadlift',dict(biceps=1,bakside=.6,sete=.6,korsrygg=.5,underarm=.4),52,8,[2.2,.3,2.4,.3],.8)
def _(k,t):
    q=1-min(1,t/.55);c=max(0,(t-.55)/.45);q=q*q*(3-2*q);P=dict(pelvis=mix([0,.02,.935],[0,.34,.675],q),pitch=-1+59*q,spine=[2*q],neck=-26*q)
    a=to(P,mix(3,14,c),mix(20,136,c),.235,out=5)
    G=mix((a['L'][1]+a['R'][1])/2,A3(0,-.115,.235),q);sz=skulder(bryst(P),'L',0,21*q);G[2]=max(G[2],sz[2]-(math.sqrt(.592**2-(sz[1]-G[1])**2)) if q>0 else -9);k.barbell(G,plates=(.225,));hd=nrm(mix(A3(*a['L'][0]['hand']),A3(0,.05,-1),q))
    if q<1e-6: return P_(P,hh(a))
    return P_(P,both(lambda s:gr('L' if s>0 else 'R',G+A3(s*.235,0,0),[s,0,0],hd,mix(A3(*a['L'][0]['pole'])*[s,1,1],A3(s*.4,1,-.1),q))),both(lambda s:dict(at=[s*.15,0,.075],toe=[s*.22,-1,0],pole=[s*.25,-1,0])))
# ================= kabel stående =================
def st_kab(k,t,typ='bar',pron=0):
    P=stat();P['pitch']=-2;p=k.tower(0,-1.0,.16,h=1.6,lift=.02+.36*t)
    if typ=='tau':
        H={S:cu(P,S,mix(5,12,t),mix(28,128,t),0,mix(6,4,t),0,gx=mix(.11,.15,t)) for S in 'LR'};L,R=H['L'][1],H['R'][1];m=(L+R)/2+nrm(p-(L+R)/2)*.17;k.cable(p,m);k.ball(m,.02,'s')
        for g in(L,R): k.cyl(m,g,.013,mat='t');u=nrm(H['L'][2]);k.cyl(g-u*.07,g+u*.05,.015,mat='t');k.ball(g+u*.065,.024,'g')
    else: H=to(P,6+9*t,mix(28,134,t),.225,-90 if pron else 90,out=5);c=stang(k,H,'kabel',L=.62);k.cable(p,c)
    return P_(P,hh(H))
ex('Cable curl',BI,52,7,OPP,.6)(lambda k,t:st_kab(k,t))
ex('Reverse cable curl',RE,44,7,OPP,.6)(lambda k,t:st_kab(k,t,pron=1))
ex('Cable hammer curl with rope',HA,52,7,OPP,.6)(lambda k,t:st_kab(k,t,'tau'))
def enhand(k,p,g): k.handle(g[1],g[2]);m=g[1]+nrm(p-g[1])*.10;[k.cyl(g[1]+g[2]*e*.06,m,.006,mat='g') for e in(-1,1)];k.cable(p,m)
@ex('Cable standing one arm bicep curl',BI,48,7,OPP,.6)
def _(k,t):
    P=stat();p=k.tower(.25,-1.0,.16,h=1.6,lift=.02+.36*t);g=cu(P,'L',mix(6,14,t),mix(28,134,t),90,5,2);enhand(k,p,g);return P_(P,dict(L=g[0],R=heng(P,'R')))
@ex('Bayesian cable curl',BI,66,7,OPP,.55)
def _(k,t):
    P=dict(pelvis=[0,-.02,.915],pitch=6,neck=-4);p=k.tower(.66,1.15,.45,h=1.7,face=(0,-1,0),lift=.02+.36*t);g=cu(P,'L',mix(-36,-18,t),mix(-24,108,t),90,7,2);enhand(k,p,g)
    return P_(P,dict(L=g[0],R=heng(P,'R')),dict(L=dict(at=[.12,.22,.105],toe=[.1,-1,-.25],sole=[0,.25,-1],ball=14,pole=[.15,-1,0]),R=dict(at=[-.13,-.24,.075],toe=[-.15,-1,0])))
def hoy(k,t,pul,el,topp,m): # to høye trinser, armene ut til sidene
    P=stat();H={}
    for S in 'LR':
        s=X(S);p=k.tower(s*1.25,0,pul,h=pul+.14,face=(-s,0,0),lift=.02+.30*t);u=A3(s*math.cos(D2(el)),-.10,math.sin(D2(el)));f=D2(mix(el+8,el+topp,t));d=A3(s*math.cos(f),-.10-.10*t,math.sin(f));A=nrm(A3(0,1,0)-nrm(d)*(A3(0,1,0)@nrm(d)))
        if pal(S,A,nrm(d))@A3(-s*math.sin(f),0,math.cos(f))<0: A=-A # håndflata mot bøyeretningen
        g=arm(P,S,u,d,A);H[S]=g[0];enhand(k,p,g)
    return P_(P,H,stand(.17))
ex('High cable curl',BI,14,7,OPP,.7)(lambda k,t:hoy(k,t,1.62,2,122,BI))
ex('Overhead cable curl',BI,14,7,OPP,.7)(lambda k,t:hoy(k,t,2.08,20,128,BI))
# ================= skråbenk på ryggen =================
def inc(k,t,mode='sup',ang=52,vek=0,a0=0):
    z=.44;c=A3(0,.12,z);k.bench(c,ang);q=D2(ang);off=.095;w=.115;y=(w-off*math.cos(q))/math.sin(q);pel=c+A3(0,math.cos(q),math.sin(q))*y+A3(0,-math.sin(q),math.cos(q))*off
    P=dict(pelvis=pel,pitch=-(90-ang),neck=10);H={}
    for S in 'LR':
        r=t if not vek else (max(0,1-2*t) if S=='R' else max(0,2*t-1))
        if mode=='inn': g=cu(P,S,mix(-2,4,r),mix(10,124,r),90,mix(12,9,r),0,psi=52)
        elif mode=='ham': b=math.sin(math.pi*r);g=cu(P,S,mix(-4,6,r),mix(4,122,r),0,mix(9,7,r)+5*b,mix(4,1,r)+9*b)
        elif mode=='flex': b=math.sin(math.pi*r);g=cu(P,S,mix(-2,6,r),mix(12,126,r),90,mix(9,7,r)+6*b,mix(8,3,r)+10*b)
        else: b=math.sin(math.pi*r);g=cu(P,S,mix(-4,6,r),mix(4,126,r),90*np.interp(r,[0,.5,.95,1],[.12,.18,1,1]),mix(9,7,r)+6*b,mix(4,2,r)+10*b)
        H[S]=g[0]
        if mode=='flex': k.dumbbell(g[1]+g[2]*.032,g[2],L=.30,r=.06)
        else: manual(k,g)
    return P_(P,H,both(lambda s:dict(at=[s*.19,pel[1]-.45,.075],toe=[s*.25,-1,0],pole=[s*.3,-1,.5])))
for n,a,m,az,r,th in [('Incline dumbbell curl',dict(),BI,56,OPP,.6),('Alternate incline dumbbell curl',dict(vek=1),BI,48,VR,1),('Dumbbell incline inner biceps curl',dict(mode='inn'),BI,24,OPP,.6),('Flexor incline dumbbell curl',dict(mode='flex',ang=45),BI,40,OPP,.6),('Incline hammer curl',dict(mode='ham'),HA,56,OPP,.6)]:
    ex(n,m,az,9,r,th)(lambda k,t,a=a:inc(k,t,**a))
# ---------- fot som vipper på tåballen ----------
def cfot(b,th,yaw=0,pole=None,R=np.eye(3),tb=None): # b = tåballens punkt på underlaget, th = hæl opp i grader
    Q=np.asarray(R)@rot([1,0,0],th);v=nrm(A3(yaw,-1,0));back=-v*.143;f=dict(at=list(A3(*b)+Q@(back+A3(0,0,.075))),toe=list(Q@v),sole=list(Q@A3(0,0,-1)),ball=th if tb is None else tb)
    if pole is not None: f['pole']=list(pole)
    return f
# ================= på magen på skråbenk =================
def mage(k,t,typ='bar',ang=48,gx=.21,ez=0,s0=.33,plates=(.15,)):
    q=D2(ang);b=A3(0,-math.cos(q),math.sin(q));n=A3(0,math.sin(q),math.cos(q));c=A3(0,.25,.46);k.bench(c,ang,head=(0,-1,0));pel=c+b*s0+n*.145
    P=dict(pelvis=pel,pitch=90-ang,spine=[-4],neck=-14)
    if typ=='db':
        H={S:cu(P,S,mix(2,8,t),mix(10,134,t),90,mix(6,4,t),2) for S in 'LR'};[manual(k,H[S]) for S in 'LR']
    else: H=to(P,mix(2,8,t),mix(10,134,t),gx,90-ez,out=4 if gx<.3 else 9);stang(k,H,typ,plates,1.5)
    y=pel[1]+math.sqrt(max(.01,.845**2-(pel[2]-.135)**2));F=both(lambda s:cfot([s*.32,y-.13,0],24,s*.12,pole=[s*.3,-1,-.2]));return P_(P,hh(H),F)
for n,a,m,az in [('Spider curl',dict(typ='ez',gx=.185,ez=17,ang=58,s0=.36),BI,58),('Dumbbell prone incline biceps curl',dict(typ='db',ang=45),BI,50),('Barbell curl lying against an incline',dict(gx=.24,ang=45),BI,44),('Barbell lying incline curl',dict(gx=.12,ang=34,s0=.36),BI,62)]:
    ex(n,m,az,9,OPP,.6)(lambda k,t,a=a:mage(k,t,**a))
@ex('Barbell lying high bench biceps curl',BI,58,8,OPP,.6)
def _(k,t):
    z=1.0;P=dict(pelvis=[0,.42,z+.145],pitch=88,spine=[-2],neck=-12);k.bench([0,.80,z],L=1.55,wid=.34);H=to(P,mix(2,6,t),mix(10,120,t),.22);stang(k,H,'bar',(.15,),1.5)
    return P_(P,hh(H),both(lambda s:dict(at=[s*.09,1.28,z+.085],toe=[0,1,-.25],sole=[0,.25,1],pole=[0,0,-1])))
@ex('Dumbbell lying supine biceps curl',BI,58,10,OPP,.6)
def _(k,t):
    z=.56;k.bench([0,.05,z],L=1.25,wid=.28);P=dict(pelvis=[0,-.22,z+.10],pitch=-90,neck=4);H={}
    for S in 'LR': b=math.sin(math.pi*min(1,t*.72));g=cu(P,S,mix(22,34,t),mix(26,150,t),90,mix(12,10,t)+7*b,mix(5,3,t)+11*b);manual(k,g);H[S]=g[0]
    return P_(P,H,both(lambda s:dict(at=[s*.25,-.60,.075],toe=[s*.2,-1,0],pole=[s*.25,-.7,1])))
# ================= liggende kabel =================
def gulv(k,t,gx=.21):
    k.mat_((0,.05),(.7,1.9));P=dict(pelvis=[0,-.15,.115],pitch=-90,neck=6);p=k.tower(0,-1.50,.16,h=1.12,lift=.02+.30*t);H=to(P,mix(103,106,t),mix(113,232,t),gx,out=6);c=stang(k,H,'kabel',L=.62 if gx>.15 else .36);k.cable(p,c)
    return P_(P,hh(H),both(lambda s:dict(at=[s*.12,-.995,.085],toe=[s*.18,-.22,1],sole=[0,-1,-.2],pole=[s*.1,-.2,1])))
ex('Lying bicep cable curl',BI,62,14,OPP,.6)(lambda k,t:gulv(k,t))
ex('Cable lying close grip biceps curl',BI,50,17,OPP,.6)(lambda k,t:gulv(k,t,.085))
@ex('Lying close-grip bar curl on high pulley',BI,62,9,OPP,.6)
def _(k,t):
    k.bench([0,.02,.46],L=1.25);P=dict(pelvis=[0,-.18,.56],pitch=-90,neck=4);p=k.tower(0,1.30,2.05,face=(0,-1,0),lift=.02+.25*t);H=to(P,mix(178,172,t),mix(188,270,t),.085,out=0);c=stang(k,H,'kabel',L=.40);k.cable(p,c)
    return P_(P,hh(H),both(lambda s:dict(at=[s*.25,-.55,.075],toe=[s*.3,-1,0],pole=[s*.35,-.7,1])))
# ================= preacher =================
def pute(k,sh,u,w=.60,s0=.13,L=.38,off=.052,x=0): # skråpute under overarmen
    u=nrm(A3(0,u[1],u[2]));N=nrm(A3(0,u[2],-u[1]));a=A3(x,sh[1],sh[2])+u*s0-N*off;c=a+u*L/2-N*.03;k.box(c,(w,L,.06),np.stack([A3(1,0,0),u,np.cross(A3(1,0,0),u)],1),'p',.02)
    f=c-N*.03+u*.06;k.cyl(f,[x,f[1]-.02,.04],.03,mat='r');k.box([x,f[1]-.02,.02],(.50,.09,.04));k.box([x,(f[1]+.10)/2,.03],(.07,abs(f[1])+.14,.05));return c,N
def prea(k,t,typ='bar',gx=.20,ez=0,sup=90,arms='LR',ua=52,kabel=0,zo=0,hel=(12,112),plates=(.15,)):
    P=dict(pelvis=[0,.10,.60],pitch=20,spine=[6],neck=2);k.sete([0,.12,.49],w=.34,d=.34);q,su=(zott(t) if zo else (t,sup));fa=mix(ua+hel[0],ua+hel[1],q);kw=dict(up=2,fw=24);H={}
    if typ=='db':
        for S in 'LR':
            if S in arms: g=cu(P,S,ua,fa,su,2,3,**kw);manual(k,g);H[S]=g;sh=g[4]
        for S in 'LR':
            if S not in arms: H[S]=(fl(S,[X(S)*.21,-.215,.665],[0,0,-1],[-X(S)*.15,-1,0],[X(S)*1,.5,.3]),)
    else:
        H=to(P,ua,fa,gx,(-90 if sup<0 else 90-ez),out=0,**kw);sh=H['L'][4];c=stang(k,H,typ,plates,1.4 if typ!='kabel' else .6)
        if kabel: k.cable(k.tower(0,-1.25,.16,h=1.4,lift=.02+.30*t),c)
    pute(k,sh,dirs(1,ua));return P_(P,hh(H),both(lambda s:dict(at=[s*.27,-.30,.075],toe=[s*.3,-1,0],pole=[s*.42,-1,.3])))
for n,a,m,az,r in [('Preacher curl',dict(typ='ez',gx=.185,ez=17),BI,58,OPP),('Cable preacher curl',dict(typ='kabel',kabel=1),BI,62,OPP),('One arm dumbbell preacher curl',dict(typ='db',arms='L'),BI,56,OPP),('Two-arm dumbbell preacher curl',dict(typ='db'),BI,44,OPP),('Preacher hammer dumbbell curl',dict(typ='db',arms='L',sup=0,hel=(12,98)),HA,46,OPP),('Reverse barbell preacher curl',dict(sup=-90),RE,52,OPP),('Dumbbell Zottman preacher curl',dict(typ='db',zo=1,hel=(12,100)),HA,42,ZR)]:
    ex(n,m,az,9,r,.3 if 'Zott' in n else .55)(lambda k,t,a=a:prea(k,t,**a))
@ex('Machine curl',BI,60,9,OPP,.55)
def _(k,t):
    P=dict(pelvis=[0,.10,.60],pitch=16,spine=[6],neck=2);k.sete([0,.12,.49],w=.36,d=.36);ua=62;fa=mix(ua+14,ua+116,t);H=to(P,ua,fa,.17,out=-3,up=2,fw=24);sh=H['L'][4];e=(H['L'][3]+H['R'][3])/2;c=stang(k,H,'kabel',L=.52);pute(k,sh,dirs(1,ua),w=.52)
    for s in(-1,1): k.cyl(e+A3(s*.36,0,0),c+A3(s*.30,0,0),.022,mat='r');k.cyl(c+A3(s*.30,0,0),c+A3(s*.24,0,0),.018);k.cyl(e+A3(s*.31,0,0),e+A3(s*.41,0,0),.055,mat='a');k.box([s*.44,e[1],e[2]/2+.02],(.06,.09,e[2]+.04));k.box([s*.44,(e[1]-1.0)/2,.03],(.07,1.0-abs(e[1])+.35,.06))
    k.box([0,-1.05,.03],(.95,.07,.06));k.stabel(0,-1.05,.02+.28*t,1.35);return P_(P,hh(H),both(lambda s:dict(at=[s*.27,-.26,.075],toe=[s*.3,-1,0],pole=[s*.42,-1,.3])))
@ex('Standing one-arm dumbbell curl over incline bench',BI,60,8,OPP,.55)
def _(k,t):
    ang=48;ua=90-ang;P=dict(pelvis=[-.03,.10,.915],pitch=12,spine=[8],neck=2);g=cu(P,'L',ua,mix(ua+10,ua+108,t),90,0,2,up=2,fw=24);manual(k,g);u=dirs(1,ua,0);N=nrm(A3(0,u[2],-u[1]));topp=A3(g[4][0]+.01,g[4][1],g[4][2])+u*.16-N*.052;q=D2(ang);c=topp-A3(0,math.cos(q),math.sin(q))*.83;k.bench(c,ang)
    return P_(P,dict(L=g[0],R=heng(P,'R',10,24)),dict(L=dict(at=[.14,.24,.075],toe=[.2,-1,0]),R=dict(at=[-.16,-.12,.075],toe=[-.25,-1,0])))
# ================= konsentrasjon =================
@ex('Concentration curl',BI,28,9,OPP,.6)
def _(k,t):
    k.bench([0,.10,.46],L=1.0,head=(1,0,0));P=dict(pelvis=[0,.06,.57],pitch=44,spine=[10,0,-6],neck=6);a=mix(8,120,t);d=A3(-math.sin(D2(a))*.62,-math.sin(D2(a))*.78,-math.cos(D2(a)));N=A3(-math.cos(D2(a))*.62,-math.cos(D2(a))*.78,math.sin(D2(a)));A=np.cross(N,d);A=A if pal('L',A,d)@N>0 else -A
    g=arm(P,'L',[.06,-.02,-1],d,A);manual(k,g)
    return P_(P,dict(L=g[0],R=fl('R',[-.30,-.30,.625],[.1,0,-1],[-.1,-1,-.1],[-1,.4,.5])),both(lambda s:dict(at=[s*.36,-.40,.075],toe=[s*.5,-1,0],pole=[s*.62,-1,.3])))
@ex('Seated close-grip concentration barbell curl',BI,34,9,OPP,.6)
def _(k,t):
    k.bench([0,.10,.46],L=1.0,head=(1,0,0));P=dict(pelvis=[0,.06,.57],pitch=46,spine=[8],neck=4);H=to(P,mix(4,6,t),mix(16,124,t),.09,out=-3);stang(k,H,'bar',(.10,),1.35);return P_(P,hh(H),both(lambda s:dict(at=[s*.33,-.38,.075],toe=[s*.5,-1,0],pole=[s*.62,-1,.3])))
# ================= legger =================
LG=dict(legg=1);LR=[.95,.4,1.5,.3]
def knaer(P,F,S): # kneets plass
    hp=A3(*P['pelvis'])+rot([1,0,0],P.get('pitch',0))@(M.seg['hi'+S]-(M.seg['hiL']+M.seg['hiR'])/2);return M.ik(hp,A3(*F[S]['at']),M.lc,M.ld,F[S].get('pole',[X(S)*.25,-1,0]))[0]
def kloss(k,y,h=.12,w=.60,bak=0): # kloss under tåballene (bak=1: under hælene)
    y=y+(.14 if bak else -.13);k.box([0,y,h/2],(w,.32,h),mat='r');k.box([0,y,h+.004],(w,.32,.010),mat='p')
def staa(t,h=.125,lo=-16,hi=36,y=0,w=.12,kn=.866): # oppreist på kloss
    th=mix(lo,hi,t);F=both(lambda s:cfot([s*w,y,h],th,s*.10));a=F['L']['at'];return th,F,dict(pelvis=[0,y+.10,a[2]+kn],pitch=1,neck=0)
LS=lambda s:'L' if s>0 else 'R'
paarygg=lambda b:both(lambda s:gr(LS(s),[s*.36,b[1],b[2]],[-s,0,0],[0,-.05,1],[s*.35,.55,-1])) # hender på stang over skuldrene
@ex('Standing calf raise',LG,128,7,LR,.8)
def _(k,t):
    th,F,P=staa(t);kloss(k,0);H={}
    for s in(-1,1):
        q=lok(P['pelvis'],1,[s*.150,.0,.535]);k.box(q,(.13,.24,.07),mat='p',bev=.03);k.cyl(q+A3(0,-.10,0),[s*.15,-.62,q[2]],.024,mat='r');g=A3(s*.21,-.30,q[2]-.12);k.cyl(g+A3(0,0,.12),g-A3(0,0,.07),.016);H[LS(s)]=gr(LS(s),g,[0,0,1],[0,-1,.1],[s*1,.4,-1])
    z=P['pelvis'][2]+.535;k.cyl([-.15,-.62,z],[.15,-.62,z],.024,mat='r');k.box([0,-.62,z],(.10,.12,.16),mat='a')
    k.box([0,-.70,1.02],(.09,.09,2.04));k.box([0,-.42,.03],(.70,.95,.06));k.stabel(0,-.86,.02+.18*t,1.25);return P_(P,H,F)
@ex('Smith machine calf raise',LG,132,7,LR,.8)
def _(k,t): th,F,P=staa(t);kloss(k,0);b=lok(P['pelvis'],1,[0,.085,.505]);b[1]=.185;k.smith(b,(.2,));return P_(P,paarygg(b),F)
@ex('Smith machine reverse calf raise',dict(skinne=1,legg=.3),48,6,LR,.8)
def _(k,t):
    h=.10;th=mix(20,-22,t);kloss(k,0,h,bak=1);Q=rot([1,0,0],th);F=both(lambda s:dict(at=list(A3(s*.12,.02,h)+Q@A3(0,-.035,.075)),toe=list(Q@A3(s*.1,-1,0)),sole=list(Q@A3(0,0,-1)),ball=0));P=dict(pelvis=[0,.0,F['L']['at'][2]+.862],pitch=2);b=lok(P['pelvis'],2,[0,.085,.505]);b[1]=.075;k.smith(b,(.2,));return P_(P,paarygg(b),F)
@ex('Barbell rocking standing calf raise',dict(legg=1,skinne=.5),146,6,[1.5,.3,1.5,.3],.95)
def _(k,t):
    th=mix(-15,34,t)
    if th<0: Q=rot([1,0,0],th);F=both(lambda s:dict(at=list(A3(s*.13,.055,0)+Q@A3(0,-.055,.075)),toe=list(Q@A3(s*.1,-1,0)),sole=list(Q@A3(0,0,-1)),ball=0))
    else: F=both(lambda s:cfot([s*.13,-.143,0],th,s*.10))
    P=dict(pelvis=[0,mix(.035,-.06,t),F['L']['at'][2]+.862],pitch=mix(5,1,t));c=lok(P['pelvis'],P['pitch'],[0,.085,.505]);k.barbell(c);return P_(P,paarygg(c),F)
@ex('Calf raise (with bands)',LG,122,6,LR,.85)
def _(k,t):
    F=both(lambda s:cfot([s*.13,-.143,0],mix(0,38,t),s*.10));P=dict(pelvis=[0,mix(.02,-.05,t),F['L']['at'][2]+.862],pitch=0);H={}
    for s in(-1,1): g=lok(P['pelvis'],0,[s*.275,-.14,.50]);k.handle(g,[1,0,0]);k.band([s*.27,-.143,.012],g+A3(s*.05,0,0));H[LS(s)]=gr(LS(s),g,[-s,0,0],[0,-.1,1],[s*.3,-.2,-1])
    k.cyl([-.27,-.143,.010],[.27,-.143,.010],.010,mat='a');return P_(P,H,F)
@ex('Donkey calf raise',dict(legg=1,bakside=.3),118,7,LR,.8)
def _(k,t):
    th=mix(-16,36,t);F=both(lambda s:cfot([s*.12,0,.125],th,s*.10));kloss(k,0);a=F['L']['at'];P=dict(pelvis=[0,.17,a[2]+.858],pitch=82,spine=[4],neck=-16);pz=P['pelvis'][2]
    b=A3(0,-.66,.86);k.box(b-A3(0,0,.04),(.60,.30,.08),mat='p',bev=.025);k.box([0,-.66,.40],(.09,.09,.80));k.box([0,-.45,.03],(.50,.80,.06))
    q=A3(0,.14,pz+.088);k.box(q,(.36,.20,.07),mat='p',bev=.03);k.cyl(q+A3(0,.02,.05),[0,.78,q[2]+.05],.028,mat='r');k.box([0,.80,.70],(.09,.09,1.4));k.box([0,.62,.03],(.60,.80,.06));k.box([0,.80,q[2]+.05],(.12,.12,.14),mat='a')
    for i in(-1,1): k.cyl([0,.60,q[2]+.05],[i*.20,.60,q[2]+.05],.02);k.plate([i*.16,.60,q[2]+.05],(1,0,0),.15)
    return P_(P,both(lambda s:fl(LS(s),[s*.19,-.64,.862],[0,0,-1],[0,-1,0],[s*1,.5,.2])),F)
def sitt(k,z=.47): k.bench([0,.22,z],L=.42,wid=.36);return dict(pelvis=[0,.12,z+.115],pitch=2,neck=6)
@ex('Seated calf raise',LG,58,8,LR,.8)
def _(k,t):
    P=sitt(k);F=both(lambda s:cfot([s*.13,-.42,.10],mix(-16,34,t),s*.06,pole=[s*.12,-1,.6]));kloss(k,-.42,.095,.50);kn=knaer(P,F,'L');q=A3(0,kn[1]+.085,kn[2]+.105);k.rulle(q,.46,.05);k.arm([0,-.88,.42],q+A3(0,0,.045));k.cyl(q+A3(0,0,.045),q+A3(0,.0,.05),.03,mat='r')
    m=mix(A3(0,-.88,.42),q,.52)+A3(0,0,.03);k.cyl(m-A3(.22,0,0),m+A3(.22,0,0),.02);[k.plate(m+A3(s*.15,0,0),(1,0,0),.13) for s in(-1,1)];k.box([0,-.88,.21],(.08,.08,.42));k.box([0,-.40,.03],(.08,1.05,.05));k.box([0,-.88,.02],(.5,.08,.04));H={}
    for s in(-1,1): g=q+A3(s*.10,.0,.17);k.cyl(q+A3(s*.10,0,.03),g+A3(0,0,.05),.015);H[LS(s)]=gr(LS(s),g,[0,0,1],[0,-1,0],[s*1,.6,-.5])
    return P_(P,H,F)
@ex('Dumbbell seated one-leg calf raise',LG,112,8,LR,.8)
def _(k,t):
    P=sitt(k);F=dict(L=cfot([.13,-.42,.10],mix(-16,34,t),.06,pole=[.12,-1,.6]),R=dict(at=[-.20,-.30,.075],toe=[-.15,-1,0],pole=[-.25,-1,.6]));k.box([.13,-.55,.05],(.32,.32,.10),mat='p');kn=knaer(P,F,'L');g=A3(kn[0],kn[1]+.075,kn[2]+.135);k.dumbbell(g,[1,0,0],L=.32,r=.07)
    return P_(P,dict(L=gr('L',g,[-1,0,0],[0,-1,-.1],[1,.8,-.2]),R=fl('R',[-.16,-.16,.665],[0,0,-1],[0,-1,-.1],[-1,.7,.2])),F)
def press(k,t,v,kr): # v = beinas vinkel over vannrett, kr = overkroppens pitch
    e=A3(0,-math.cos(D2(v)),math.sin(D2(v)));o=A3(0,math.sin(D2(v)),math.cos(D2(v)));R=rot([1,0,0],-(90+v));z0=.36 if v>20 else .60;hp=A3(0,.25,z0);th=mix(-16,32,t);an=hp+e*.862
    f=cfot([0,0,0],th,0,R=R);b=an-A3(*f['at']);F={S:cfot(b+A3(X(S)*.12,0,0),th,X(S)*.10,pole=o+A3(X(S)*.15,0,0),R=R) for S in 'LR'}
    c=b+e*.025+o*.17;k.box(c,(.62,.40,.05),np.stack([A3(1,0,0),o,np.cross(A3(1,0,0),o)],1),'r')
    P=dict(pelvis=hp,pitch=kr,neck=16);q=D2(90+kr);bv=A3(0,math.cos(q),math.sin(q));n=A3(0,-math.sin(q),math.cos(q));m=hp-n*.10;k.box(m+bv*.34-n*.04,(.40,.80,.08),np.stack([A3(1,0,0),bv,np.cross(A3(1,0,0),bv)],1),'p',.03)
    sz=hp[2]-.115;k.box([0,hp[1]-.06,sz-.04],(.40,.36,.08),mat='p',bev=.03);H={}
    for s in(-1,1): g=A3(s*.27,hp[1]-.02,hp[2]+.02);k.cyl(g-A3(0,.08,0),g+A3(0,.08,0),.016);k.cyl(g+A3(0,.07,0),[g[0],g[1]+.07,.05],.018,mat='r');H[LS(s)]=gr(LS(s),g,[0,-1,0],[0,-.25,-1],[s*1,.7,.1])
    return P,F,H,c,e,o,hp,sz,m,bv
@ex('Leg press calf raise',LG,86,9,LR,.8)
def _(k,t):
    P,F,H,c,e,o,hp,sz,m,bv=press(k,t,45,-52)
    for s in(-1,1):
        a=hp+o*.17+e*.42+A3(s*.36,0,0);k.cyl(a,a+e*.95,.03,mat='s');k.box([a[0],a[1],a[2]/2],(.06,.06,a[2]));k.box(c+e*.06+A3(s*.35,0,0),(.10,.12,.12),mat='a');k.cyl(c+e*.09+A3(s*.30,0,0),c+e*.09+A3(s*.62,0,0),.024);[k.plate(c+e*.09+A3(s*(.44+.046*i),0,0),(1,0,0),.2) for i in(0,1)]
        w=a+e*.92;k.box([w[0],w[1],w[2]/2],(.07,.07,w[2]));k.box([s*.36,-.12,.03],(.07,1.45,.06))
    k.box([0,.55,.03],(.79,.07,.06));k.box([0,.22,(sz-.08)/2],(.12,.30,sz-.08));z=m+bv*.55;k.cyl(z-A3(0,-.10,.05),[0,.58,.05],.025,mat='r');return P_(P,H,F)
@ex('Calf press',LG,68,8,LR,.8)
def _(k,t):
    P,F,H,c,e,o,hp,sz,m,bv=press(k,t,0,-22);k.box([0,.20,(sz-.08)/2],(.10,.14,sz-.08));k.cyl(c+e*.03-o*.10,[0,c[1]-.05,.13],.03,mat='r');k.box([0,c[1]-.05,.10],(.16,.16,.08),mat='a');k.box([0,-.42,.04],(.10,1.75,.05));k.box([0,.42,.03],(.56,.07,.06));z=m+bv*.5;k.cyl(z+A3(0,.09,0),[0,.42,.05],.025,mat='r');k.stabel(0,-1.30,.02+.18*t,1.3);return P_(P,H,F)
