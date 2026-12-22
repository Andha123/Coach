from lib import *
from bake import MAN
# ---------- hjelpere ----------
BAK=[0,.085,.505];FRONT=[0,-.120,.478];SK=[0,-.02,.455]
def ip(t,ts,vs):
    v=np.array(vs,float)
    return float(np.interp(t,ts,v)) if v.ndim==1 else np.array([np.interp(t,ts,v[:,i]) for i in range(v.shape[1])])
def rettz(P,S='LR',v=176,opp=False): # flytter grepet loddrett til armen er strak (v grader i albuen); gir grepets z
    L=math.sqrt(MAN.la**2+MAN.lb**2-2*MAN.la*MAN.lb*math.cos(math.radians(v)))
    for _ in range(14):
        MAN.pose(P,skinn=False);D=[]
        for s in S: sh,w,d=MAN.info['rekk'+s];D.append((d-L)/max(.45,abs(w[2]-sh[2])/d))
        q=sum(D)/len(D)*(-1 if opp else 1)
        for s in S: P['hands'][s]['at']=[*P['hands'][s]['at'][:2],P['hands'][s]['at'][2]+q]
        if abs(q)<4e-4: break
    return P['hands'][S[0]]['at'][2]
ss=lambda a:(lambda q:q*q*(3-2*q))(min(1,max(0,a)))
def fot(w=.21,out=.42,y=0,z=0): return both(lambda s:dict(at=[s*w,y,.075+z],toe=[s*out,-1,0],pole=[s*out*1.3,-1,0]))
def taa(x,by,a,out=0,z=0,pole=None): # foten på tåballen: by=tåballens y, a=hvor mye hælen er løftet
    u=math.radians(a);c,s_=math.cos(u),math.sin(u);n=nrm([out,-1,0])
    return dict(at=[x-n[0]*(.13*c-.055*s_),by-n[1]*(.13*c-.055*s_),z+.02+.13*s_+.055*c],toe=[n[0]*c,n[1]*c,-s_],sole=[-n[0]*s_,-n[1]*s_,-c],ball=a*.9,pole=pole or [out,-1,-.15])
def bal(p,off,yb,z,x=0): return A3(x,yb-(rot([1,0,0],p)@A3(*off))[1],z) # hofta slik at punktet off står over y=yb
def hopp(w,y,ay=0): return .075+math.sqrt(max(.01,.872**2-(w-.11)**2-(y-ay)**2))
def H_rygg(c,w=.36): return both(lambda s:dict(at=[c[0]+s*w,c[1],c[2]],axis=[-s,0,0],pole=[s*.35,.55,-1],hand=[0,.25,1]))
def H_front(c,w=.355): return both(lambda s:dict(at=[c[0]+s*w,c[1],c[2]],axis=[-s,0,0],pole=[s*.1,-1,-.5],hand=[0,.3,.95],hw=1))
def H_kryss(c): return both(lambda s:flat([c[0]-s*.13,c[1]-.005,c[2]+.03],[0,.15,-1],[-s,.12,-.05],[s*.8,-1,.45],curl=.45))
def H_hofte(pel,p): return both(lambda s:flat(lok(pel,p,[s*.175,-.035,.115]),[-s*.9,.25,-.3],[-s*.35,-.9,-.25],[s,.75,0],curl=.25))
def H_bryst(pel,p): return both(lambda s:flat(lok(pel,p,[-s*.10,-.155-.02*(s>0),.36+.02*s]),[0,1,-.1],[-s,-.1,.25],[s*.6,-.6,-.7],curl=.2)) # armene i kryss foran brystet
def H_fram(pel,p,t): # armene løftes fram som motvekt
    sh=lok(pel,p,SK);u=math.radians(12+77*t);l=.575+.085*t;return both(lambda s:flat(sh+A3(s*(.24-.08*t),-math.sin(u)*l,-math.cos(u)*l),[-s*(1-t),0,-t-.01],[0,-math.sin(u),-math.cos(u)],[s,.6,-.4]))
def henge(k,pel,p,l=.592,ut=.075,ys=0): # manualer hengende ved siden
    H={}
    for s in 'LR': x=X(s);g=lok(pel,p,[x*.205,-.02,.455])+A3(x*ut,ys,-l);k.dumbbell(g,[0,1,0]);H[s]=grep(g,[0,-1,0],[x*.4,1,-.1],[0,0,-1])
    return H
def pad(k,c,l,n,L,W=.34,T=.08): # pute med overflate i c; l=lengderetning, n=retning ut fra overflata
    l=nrm(l);n=nrm(n);k.box(A3(*c)-n*T/2,(W,L,T),np.stack([np.cross(l,n),l,n],1),'p',.025)
def bur(k,x=.60,y=.42,h=2.32): # styrkestativ med fire stolper
    for e in(-1,1):
        for f in(-1,1): k.box([e*x,.03+f*y,h/2],(.055,.055,h))
        k.box([e*x,.03,h],(.06,2*y+.06,.06));k.box([e*x,.03,.03],(.07,2*y+.25,.06))
    k.box([0,.03+y,h],(2*x,.05,.06));k.box([0,.03+y,.05],(2*x,.05,.05))
def kasse(k,y,h,w=.55,d=.42): k.box([0,y,h/2],(w,d,h),mat='r',bev=.01);k.box([0,y,h-.004],(w+.01,d+.01,.03),mat='p')
def belte(k,pel,p,z=.06,rx=.178,ry=.128): k.tube([lok(pel,p,[rx*math.sin(a),ry*math.cos(a)-.018,z-.010*(1-math.cos(a))]) for a in np.linspace(0,2*math.pi,17)],.019,'a')
def sele(k,pel,p): # belte og skulderstropper
    belte(k,pel,p,.08)
    for e in(-1,1): k.tube([lok(pel,p,q) for q in([e*.06,.105,.06],[e*.08,.13,.30],[e*.085,.105,.46],[e*.085,.03,.54],[e*.085,-.075,.505],[e*.10,-.155,.40],[e*.115,-.14,.25],[e*.125,-.115,.07])],.013,'a')
def tverrbenk(k,y,z,L=1.1,wid=.30): # benk på tvers (langs x)
    k.box([0,y,z-.04],(L,wid,.08),mat='p',bev=.025);k.box([0,y,z-.11],(L*.8,.07,.06))
    for e in(-1,1): k.box([e*L*.38,y,(z-.08)/2],(.06,.06,z-.08));k.box([e*L*.38,y,.022],(.07,.48,.045))
def taarn(k,x,y,z,h=2.2,lift=0): # kabeltårn til siden for figuren, vendt inn mot den; returnerer kabelens utgang
    f=-1 if x>0 else 1
    for e in(-1,1): k.box([x,y+e*.20,h/2],(.08,.06,h))
    k.box([x,y,h],(.10,.46,.08));k.box([x,y,.03],(.55,.62,.06))
    for i in range(10): k.box([x,y,.12+i*.058+(lift if i>4 else 0)],(.11,.29,.050),mat='g',bev=.008)
    k.cyl([x,y,.68+lift],[x,y,h],.007);k.box([x+f*.055,y,z],(.08,.06,.10),mat='a');k.cyl([x+f*.10,y-.014,z],[x+f*.10,y+.014,z],.045,mat='g');return A3(x+f*.13,y,z)
def kjetting(k,c,x=.655,n=22): # kjettinger som når gulvet og samler seg der
    for e in(-1,1):
        for i in range(n):
            z=c[2]-.03-i*.062;o=max(0,.022-z);q=A3(e*(x+.02*math.sin(o*40)),c[1]-min(o,.9)*.10*(1 if i%2 else -1),max(z,.022));k.ball(q,.023+.007*(i%2),'s')
        k.cyl(c+A3(e*(x-.02),0,0),c+A3(e*(x+.02),0,0),.026,mat='a')
STD=dict(forside=1,sete=.7,innside=.45,korsrygg=.35);R0=[1.5,.2,1.05,.35]
# ---------- knebøyfamilien ----------
def boy(t,z1=.47,p=(4,38),w=.21,out=.42,yb=.03,off=BAK,z0=None,ay=0,fz=0,neck=(-4,-20),x=0,sp=2):
    pi=p[0]+(p[1]-p[0])*t;a=bal(p[0],off,yb,0);zt=(hopp(w,a[1],ay) if z0 is None else z0)+fz;pel=bal(pi,off,yb,zt+(z1+fz-zt)*t,x)
    return pel,pi,dict(pelvis=pel,pitch=pi,spine=[sp],neck=neck[0]+(neck[1]-neck[0])*t,feet=fot(w,out,ay,fz))
def stangboy(k,t,mode='rygg',plates=(.225,),hw=.36,ekstra=None,stang=True,L=2.0,**a):
    off=BAK if mode=='rygg' else FRONT if mode=='front' else [0,-.165,.445];pel,p,P=boy(t,off=off,**a);c=lok(pel,p,off)
    if stang: k.barbell(c,plates=plates,L=L)
    P['hands']=H_rygg(c,hw) if mode=='rygg' else H_front(c) if mode=='front' else H_kryss(c)
    if ekstra: ekstra(k,c,t,pel,p)
    return P
def reg(n,m,f,az=40,el=7,r=R0,th=.8,**a): ex(n,m,az,el,r,th)(lambda k,t:f(k,t,**a))
F_=dict(p=(2,14),z1=.42,neck=(-2,-6),sp=0);MF=dict(forside=1,sete=.6,ovrerygg=.35,korsrygg=.3,innside=.35)
reg('Back squat',STD,stangboy,38,z1=.45,p=(4,38),plates=(.225,.225))
reg('Front squat',MF,stangboy,42,mode='front',**F_)
reg('Front squat (clean grip)',MF,stangboy,68,10,mode='front',plates=(.225,.17),**F_)
reg('Barbell narrow stance squat',dict(forside=1,sete=.55,korsrygg=.35,innside=.25),stangboy,30,w=.10,out=.10,p=(4,42),z1=.47)
reg('Wide stance barbell squat',dict(forside=1,innside=.8,sete=.8,korsrygg=.35),stangboy,18,w=.40,out=.85,p=(5,40),z1=.47)
reg('Barbell speed squat',STD,stangboy,40,r=[.75,.05,.5,.35],plates=(.17,),z1=.50)
def kjett(k,c,t,pel,p): kjetting(k,c)
def strikkned(k,c,t,pel,p):
    for e in(-1,1): k.band([e*.62,.03,.05],c+A3(e*.62,0,0),.010);k.box([e*.62,.03,.03],(.14,.30,.06))
def strikkopp(k,c,t,pel,p):
    bur(k)
    for e in(-1,1): k.band([e*.56,.03,2.29],c+A3(e*.52,0,0),.011)
def boks(h,y,*fs):
    def f(k,c,t,pel,p): kasse(k,y,h);[g(k,c,t,pel,p) for g in fs]
    return f
BX=dict(w=.30,out=.6,z1=.505,p=(5,47),yb=.055);MB=dict(forside=1,sete=.9,bakside=.45,innside=.5,korsrygg=.4)
reg('Box squat',MB,stangboy,55,ekstra=boks(.40,.46),**BX)
reg('Speed box squat',MB,stangboy,62,r=[.8,.25,.5,.35],plates=(.17,),ekstra=boks(.40,.46),**BX)
reg('Box squat with chains',MB,stangboy,50,ekstra=boks(.40,.46,kjett),**BX)
reg('Box squat with bands',MB,stangboy,50,ekstra=boks(.40,.46,strikkned),**BX)
reg('Reverse band box squat',MB,stangboy,24,ekstra=boks(.40,.46,strikkopp),**BX)
reg('Reverse band power squat',STD,stangboy,20,ekstra=strikkopp,z1=.47,w=.28,out=.55,p=(4,42))
reg('Squat with chains',STD,stangboy,38,ekstra=kjett,z1=.47)
def benkbak(k,c,t,pel,p): tverrbenk(k,.47,.44)
reg('Barbell squat to a bench',MB,stangboy,48,ekstra=benkbak,w=.24,out=.45,z1=.545,p=(4,44),yb=.05)
reg('Front barbell squat to a bench',MF,stangboy,48,mode='kryss',ekstra=benkbak,w=.22,out=.4,z1=.545,p=(2,24),yb=-.01,neck=(-2,-14))
def smithboy(k,t,**a): return stangboy(k,t,stang=False,ekstra=lambda k,c,t,pel,p:k.smith(c),**a)
reg('Smith machine squat',dict(forside=1,sete=.7,innside=.35),smithboy,38,ay=-.14,p=(2,22),z1=.46,neck=(-2,-10))
@ex('Smith machine hack squat',dict(forside=1,sete=.6,underarm=.3),42,8,R0,.7)
def _(k,t): # stanga bak lårene
    pel=mix([0,-.05,.935],[0,-.02,.50],t);p=2+20*t;c=A3(0,.17,lok(pel,p,SK)[2]-.47);k.smith(c)
    return dict(pelvis=pel,pitch=p,neck=-10*t,hands=both(lambda s:grep([s*.30,c[1],c[2]],[-s,0,0],[s*.7,1,.1],[0,.1,-1])),feet=both(lambda s:dict(at=[s*.17,-.26,.075],toe=[s*.25,-1,0],pole=[s*.3,-1,0])))
@ex('Barbell overhead squat',dict(forside=1,sete=.7,fdelt=.5,trapes=.4,korsrygg=.35),38,7,R0,.8)
def _(k,t):
    pel,p,P=boy(t,z1=.43,p=(2,30),w=.23,out=.5,off=SK,yb=.0,neck=(0,-22));c=A3(0,.045,lok(pel,p,SK)[2]+.515);k.barbell(c)
    P['hands']=both(lambda s:grep([s*.50,c[1],c[2]],[-s,0,0],[s*.5,.6,-.8],[s*.3,0,1]));return P
@ex('Goblet squat',dict(forside=1,sete=.7,innside=.5,mage=.3),36,7,R0,.8)
def _(k,t):
    pel,p,P=boy(t,z1=.40,p=(1,16),w=.23,out=.55,off=SK,yb=-.05,neck=(0,-8));c=lok(pel,p,[0,-.235,.475]);k.kettlebell(c,r=.095)
    P['hands']=both(lambda s:grep(c+A3(s*.068,0,-.045),[0,0,1],[s*.35,-.3,-1],[-s*.2,-.8,.4]));return P
@ex('Bodyweight squat',dict(forside=1,sete=.7,innside=.35),48,7,R0,.8)
def _(k,t): pel,p,P=boy(t,z1=.42,p=(1,32),off=SK,yb=-.03,neck=(0,-18));P['hands']=H_fram(pel,p,t);return P
@ex('Chair squat',dict(forside=1,sete=.8,bakside=.35),58,8,R0,.7)
def _(k,t):
    k.box([0,.42,.42],(.44,.44,.05),mat='p');k.box([0,.665,.72],(.42,.035,.30),mat='p')
    for e in(-1,1): k.cyl([e*.19,.24,0],[e*.19,.24,.40],.016);k.cyl([e*.19,.665,0],[e*.19,.665,.84],.016)
    pel,p,P=boy(t,z1=.545,p=(1,30),w=.19,out=.3,off=SK,yb=.0,neck=(0,-15));pel=P['pelvis']=pel+A3(0,.12*t,0);P['hands']=H_fram(pel,p,t);return P
@ex('Plie dumbbell squat',dict(innside=1,forside=.9,sete=.7),12,7,R0,.75)
def _(k,t):
    pel,p,P=boy(t,z1=.50,p=(0,10),w=.42,out=1.1,off=SK,yb=-.04,neck=(0,-4));c=A3(0,-.215,lok(pel,p,SK)[2]-.45);k.dumbbell(c-A3(0,0,.155),[0,0,1],L=.36,r=.075)
    P['hands']=both(lambda s:flat(c+A3(s*.05,0,-.045),[-s*.35,0,.95],[-s*.35,-.8,-.55],[s,.3,0],curl=.45));return P
@ex('Dumbbell iron cross',dict(forside=1,sdelt=.6,fdelt=.5,sete=.6,trapes=.35),20,7,R0,0)
def _(k,t):
    pel,p,P=boy(t,z1=.47,p=(1,20),w=.22,out=.5,off=SK,yb=0,neck=(0,-10));sh=lok(pel,p,SK);u=math.radians(90*(1-t));H={}
    for s in 'LR': x=X(s);d=nrm([x*math.sin(u),-math.cos(u)-.06,0]);g=sh+A3(x*.235,0,.01)+d*.555;a=nrm([-x*math.cos(u),-math.sin(u),0]);k.dumbbell(g,a);H[s]=grep(g,a,[x*.3,.5,-1])
    P['hands']=H;return P
def hopp_(k,t,stang):
    T=[0,.4,.7,1];z=ip(t,T,[.943,.50,.945,1.20]);p=ip(t,T,[3,38,4,2]);pel=bal(p,BAK if stang else SK,.03 if stang else -.02,z);a=ip(t,[0,.55,.7,1],[0,0,35,60]);l=ip(t,[0,.7,1],[0,0,.245]);c=lok(pel,p,BAK)
    if stang: k.barbell(c,plates=(.17,))
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-.55*p,hands=H_rygg(c) if stang else H_bryst(pel,p),feet=both(lambda s:taa(s*.19,-.125,a,s*.3,l)))
ex('Freehand jump squat',dict(forside=1,sete=.7,legg=.6,bakside=.35),40,7,[1.25,.05,1.0,.35],1)(lambda k,t:hopp_(k,t,0))
ex('Weighted jump squat',dict(forside=1,sete=.7,legg=.6,bakside=.35),40,7,[1.25,.05,1.0,.35],1)(lambda k,t:hopp_(k,t,1))
@ex('Front squat with two kettlebells',MF,34,7,R0,.8)
def _(k,t):
    pel,p,P=boy(t,z1=.42,p=(1,16),w=.23,out=.5,off=SK,yb=-.05,neck=(0,-8));H={}
    for s in 'LR': x=X(s);g=lok(pel,p,[x*.115,-.185,.43]);dn=nrm([x*.86,-.18,-.45]);a=nrm(A3(0,1,0)-dn*dn[1]);k.kettlebell(g,down=dn,ax=a,r=.085);H[s]=grep(g,a,[-x*.12,.05,-1],[-x*.35,-.1,1])
    P['hands']=H;return P
@ex('One-arm overhead kettlebell squat',dict(forside=1,sete=.7,fdelt=.5,mage=.35,trapes=.3),32,7,R0,.8)
def _(k,t):
    pel,p,P=boy(t,z1=.43,p=(1,24),w=.23,out=.5,off=SK,yb=0,neck=(0,-12));g=lok(pel,p,[.205,-.02,.455])+A3(.02,.035,.655);k.kettlebell(g,down=[0,.82,-.55],r=.09)
    P['hands']=dict(L=grep(g,[-1,0,0],[.6,.6,-.3],[0,0,1]),R=flat(lok(pel,p,[-.205,-.02,.455])+A3(-.45,-.14,-.16),[0,0,-1],[-1,-.25,-.1],[-.3,.8,-.5]));return P
@ex('Squat with bands',STD,30,7,R0,.6)
def _(k,t): # strikk under føttene, holdt ved skuldrene
    pel,p,P=boy(t,z1=.45,p=(2,28),w=.24,out=.45,off=SK,yb=0,neck=(0,-14));H={}
    for s in 'LR':
        x=X(s);g=lok(pel,p,[x*.36,-.13,.47])
        for d in(-.03,.03): k.tube([[x*.26,-.05+d,.01],[x*.46,-.05+d,.03],g+A3(x*.035,0,-.03)],.008,'a')
        k.handle(g,[-1,0,0],.12);H[s]=grep(g,[-x,0,0],[x*.35,.1,-1],[0,-.1,1])
    k.tube([[-.46,-.05,.012],[.46,-.05,.012]],.010,'a');P['hands']=H;return P
@ex('Squat with plate movers',dict(forside=1,innside=.7,sete2=.5,sete=.7,korsrygg=.3),25,8,R0,.8)
def _(k,t): # føttene på hver sin vektskive som glir utover
    w=.20+.20*t;pel,p,P=boy(t,z1=.49,p=(4,36),w=w,out=.3+.4*t,fz=.045,z0=.93);c=lok(pel,p,BAK);k.barbell(c);P['hands']=H_rygg(c)
    for s in(1,-1): k.plate([s*(w+.02*t),-.06,.022],(0,0,1),.19)
    return P
def rekkverk(k,y=-.62,z=1.12):
    for e in(-1,1): k.box([e*.34,y,z/2],(.05,.05,z));k.box([e*.34,y,.03],(.07,.5,.06))
    k.cyl([-.42,y,z],[.42,y,z],.019);k.box([0,y,.5],(.68,.04,.05))
@ex('Belt squat',dict(forside=1,sete=.8,innside=.5),50,8,R0,.7)
def _(k,t):
    h=.24;pel,p,P=boy(t,z1=.45,p=(3,24),w=.27,out=.45,off=SK,yb=0,fz=h,neck=(0,-10));belte(k,pel,p)
    for e in(-1,1): k.box([e*.33,.05,h/2],(.34,.95,h-.01));k.box([e*.33,.05,h-.004],(.33,.93,.02),mat='p')
    rekkverk(k,-.56,1.26);q=lok(pel,p,[0,-.12,0]);piv=A3(0,1.12,.30);e_=A3(0,-.10,max(.10,q[2]-.62));d=nrm(piv-e_);w=piv-d*.36;k.arm(piv,e_);k.box([0,1.12,.15],(.12,.12,.30));k.box([0,1.12,.02],(.7,.12,.04))
    k.cyl(piv-A3(.25,0,0),piv+A3(.25,0,0),.03,mat='r');k.cyl(mix(e_,piv,(q[1]-e_[1])/1.22),q,.011,mat='a');k.cyl(w-A3(.20,0,0),w+A3(.20,0,0),.02);[k.plate(w+A3(e*.10,0,0),(1,0,0),.17) for e in(-1,1)]
    P['hands']=both(lambda s:grep([s*.22,-.56,1.26],[-s,0,0],[s*.6,.4,-.8]));return P
@ex('Weighted squat',dict(forside=1,sete=.8,innside=.5),28,8,R0,.7)
def _(k,t): # to benker, vekt i belte mellom beina
    h=.40;pel,p,P=boy(t,z1=.45,p=(3,26),w=.26,out=.35,off=SK,yb=-.03,fz=h,neck=(0,-12));belte(k,pel,p)
    for e in(-1,1): k.bench([e*.31,0,h],L=1.0,wid=.27)
    q=lok(pel,p,[0,-.12,.02]);b=A3(0,q[1],q[2]-.42);k.cyl(q,b,.011);[k.plate(b+A3(0,.045*(i-.5),-.10),(0,1,0),.155) for i in(0,1)]
    P['hands']=H_bryst(pel,p);return P
# ---------- ettbeins ----------
def ettb(t,z1=.36,p=(2,34),yb=-.02,off=SK,neck=(0,-18)):
    pi=p[0]+(p[1]-p[0])*t;pel=bal(pi,off,yb,mix(.941,z1,t),-.035)
    return pel,pi,dict(pelvis=pel,pitch=pi,spine=[4*t],neck=neck[0]+(neck[1]-neck[0])*t,feet=dict(L=dict(at=[.045,0,.075],toe=[.10,-1,0],pole=[.12,-1,0]),R=None))
def fri(pel,t,z=.24): # strakt bein fram
    hp=pel+A3(-.13,0,0);e=math.asin(max(-1,min(1,(pel[2]-z)/.845)));e=mix(math.radians(74),e,ss(t*2));L=mix(.775,.845,ss(t*2))
    u=A3(0,-math.cos(e),-math.sin(e));v=A3(0,-math.sin(e),math.cos(e));to=nrm(v*(.55+.45*t)+u*(1-t)*.6);return dict(at=hp+u*L,toe=to,sole=nrm(u-to*(u@to)),pole=[0,-.6,1])
@ex('Kettlebell pistol squat',dict(forside=1,sete=.8,innside=.35,mage=.35),62,7,R0,1)
def _(k,t):
    pel,p,P=ettb(t,.33,(2,36));P['feet']['R']=fri(pel,t);c=lok(pel,p,[0,-.25-.03*t,.37]);k.kettlebell(c,r=.08)
    P['hands']=both(lambda s:grep(c+A3(s*.068,0,-.045),[0,0,1],[s*.4,-.2,-1],[-s*.2,-.8,.4]));return P
@ex('Smith machine pistol squat',dict(forside=1,sete=.8,innside=.35),50,7,R0,1)
def _(k,t):
    pel,p,P=ettb(t,.42,(2,24),.05,BAK,(0,-10));P['feet']['R']=fri(pel,t,.30);P['feet']['L']['at']=[.045,-.10,.075];c=lok(pel,p,BAK);c[0]=0;k.smith(c,plates=(.17,));P['hands']=H_rygg(c);return P
@ex('Single-leg high box squat',dict(forside=1,sete=.8,innside=.35),60,7,R0,1)
def _(k,t): pel,p,P=ettb(t,.625,(2,32),0);pel[1]+=.09*t;kasse(k,.47,.52);P['feet']['R']=fri(pel,t,.36);P['hands']=H_fram(pel,p,t);return P
@ex('Barbell single leg squat',dict(forside=1,sete=.8,innside=.35,korsrygg=.3),50,7,R0,.9)
def _(k,t): # fritt bein bøyd bak
    pel,p,P=ettb(t,.56,(4,34),.03,BAK,(-4,-18));c=lok(pel,p,BAK);c[0]=0;k.barbell(c,plates=(.17,));P['hands']=H_rygg(c)
    P['feet']['R']=dict(at=pel+A3(-.12,mix(.36,.33,t),mix(-.52,-.30,t)),toe=[0,-.1,-1],sole=[0,1,-.1],pole=[-.1,-1,-.7]);return P
# ---------- utfall ----------
MU=dict(forside=1,sete=.8,bakside=.4,innside=.35)
@ex('Split squat with dumbbells',MU,55,7,R0,.85)
def _(k,t):
    pel=A3(0,.06,mix(.82,.49,t));p=mix(2,7,t)
    return dict(pelvis=pel,pitch=p,neck=-p*.6,hands=henge(k,pel,p),feet=dict(L=dict(at=[.12,-.36,.075],toe=[.08,-1,0],pole=[.1,-1,0]),R=taa(-.12,.50,mix(48,62,t),0,0,[-.05,-1,-.3])))
def bulg(k,t,utst,p=(3,16),bh=.40,ry=.66,benk=True): # bakre fot på benk (vrista ned)
    pel=mix([0,.04,.86],[0,.10,.50],t);p=mix(*p,t)
    if utst=='smith': pel[1]=.15-(rot([1,0,0],p)@A3(*BAK))[1]
    P=dict(pelvis=pel,pitch=p,neck=-p*.6,feet=dict(L=dict(at=[.10,-.30,.075],toe=[.06,-1,0],pole=[.1,-1,0]),R=dict(at=[-.12,ry,bh+.075],toe=[0,.9,-.35],sole=[0,.35,.9],pole=[-.05,-1,-.6])))
    if benk: tverrbenk(k,.80,bh)
    c=lok(pel,p,BAK)
    if utst=='stang': k.barbell(c,plates=(.17,))
    if utst=='smith': k.smith(c,plates=(.17,))
    P['hands']=henge(k,pel,p) if utst=='db' else H_hofte(pel,p) if not utst else H_rygg(c);return P
ex('Bulgarian split squat',MU,58,7,R0,.9)(lambda k,t:bulg(k,t,'db'))
ex('One leg barbell squat',MU,48,7,R0,.9)(lambda k,t:bulg(k,t,'stang',(4,14)))
ex('Smith single-leg split squat',MU,45,7,R0,.9)(lambda k,t:bulg(k,t,'smith',(2,8)))
@ex('Suspended split squat',MU,60,7,R0,.9)
def _(k,t):
    P=bulg(k,t,'',benk=False);k.rack(.60,.80,2.25);k.box([0,.80,2.2],(1.2,.06,.07));y=.62+.10*t;P['feet']['R']['at']=[-.12,y,.40];k.box([-.12,.80,2.13],(.08,.06,.08))
    for e in(-1,1): k.tube([[-.12,.80,2.12],[-.12+e*.055,y+.07,.52],[-.12+e*.055,y+.09,.375]],.009,'a')
    k.cyl([-.185,y+.09,.365],[-.055,y+.09,.365],.016,mat='g');return P
def bakutfall(k,t,utst,step=0): # steg bak
    u=ss(t/.65);v=ss((t-.12)/.88);lf=.09*math.sin(math.pi*u);pel=A3(0,mix(.01,.40,v),mix(.943,.525,v)+step);p=mix(2,8,v)
    R=taa(-.12,mix(-.13,.77,u),mix(0,62,u),-.1*(1-u),step*(1-ss((t-.12)/.5))+lf,[-.05,-1,-.1]);P=dict(pelvis=pel,pitch=p,neck=-p*.6,feet=dict(L=dict(at=[.11,0,.075+step],toe=[.1,-1,0],pole=[.12,-1,0]),R=R))
    if step: k.box([0,-.06,step/2],(.62,.42,step));k.box([0,-.06,step-.004],(.63,.43,.02),mat='p')
    if utst=='db': P['hands']=henge(k,pel,p)
    else: c=lok(pel,p,BAK);k.barbell(c,plates=(.17,));P['hands']=H_rygg(c)
    return P
RL=[1.6,.2,1.2,.35]
ex('Reverse lunge',MU,60,7,RL,1)(lambda k,t:bakutfall(k,t,'db'))
ex('Barbell rear lunge',MU,45,7,RL,1)(lambda k,t:bakutfall(k,t,'stang'))
ex('Elevated back lunge',MU,50,8,RL,1)(lambda k,t:bakutfall(k,t,'stang',.16))
def gaa(k,t,utst): # gående utfall: venstre fot står, høyre går fra bak til fram
    pel=A3(0,mix(.42,-.44,t),ip(t,[0,.25,.5,.75,1],[.53,.77,.925,.77,.53]));p=6;u=ss((t-.08)/.80)
    L=taa(.11,-.13,62*ss((t-.5)/.45),.05,0,[.08,-1,-.1]);R=taa(-.11,mix(.79,-.99,u),mix(62,0,ss((u-.35)/.45)),-.05,.16*math.sin(math.pi*u),[-.08,-1,-.1+.2*u])
    return dict(pelvis=pel,pitch=p,neck=-4,feet=dict(L=L,R=R),hands=henge(k,pel,p) if utst else H_hofte(pel,p))
ex('Walking lunge',MU,62,8,[2.0,.2,2.0,.2],1)(lambda k,t:gaa(k,t,1))
ex('Bodyweight walking lunge',MU,55,8,[2.0,.2,2.0,.2],1)(lambda k,t:gaa(k,t,0))
@ex('Step-up',MU,72,8,[1.1,.25,1.5,.3],.4)
def _(k,t):
    h=.42;T=[0,.25,.5,.75,1];k.plyo([0,-.42,0],(.62,.50,h));pel=ip(t,T,[[0,.02,.90],[0,-.13,.99],[0,-.24,1.14],[0,-.30,1.28],[0,-.32,.943+h]]);p=ip(t,[0,.3,1],[14,18,2]);d=ip(t,T,[0,.7,.5,.1,0])
    R=dict(at=ip(t,[0,.125,.25,.5,.75,1],[[-.12,.16,.075],[-.12,.16,.14],[-.12,.15,.27],[-.12,.08,.56],[-.12,-.18,.58],[-.12,-.33,.075+h]]),toe=[-.08,-1,-d],sole=[0,-d,-1],pole=[-.08,-1,0])
    return dict(pelvis=pel,pitch=p,neck=-p*.5,hands=henge(k,pel,p),feet=dict(L=dict(at=[.12,-.33,.075+h],toe=[.08,-1,0],pole=[.1,-1,0]),R=R))
@ex('Barbell side split squat',dict(innside=1,forside=1,sete=.7,korsrygg=.3),12,7,R0,.9)
def _(k,t):
    p=4+26*t;pel=bal(p,BAK,.04,mix(.79,.47,t),.24*t);c=lok(pel,p,BAK);k.barbell(c)
    return dict(pelvis=pel,pitch=p,neck=-.5*p,hands=H_rygg(c),feet=both(lambda s:dict(at=[s*.56,0,.075],toe=[s*.75,-1,0],pole=[s*.9,-1,0])))
@ex('Barbell side squat',dict(innside=.9,forside=1,sete=.7,korsrygg=.3),5,7,[1.6,.25,1.6,.25],0)
def _(k,t): # fra side til side
    q=1-2*t;a=abs(q);p=22+10*a;pel=bal(p,BAK,.04,.66-.19*a**1.5,.26*q);c=lok(pel,p,BAK);k.barbell(c)
    return dict(pelvis=pel,pitch=p,neck=-.5*p,hands=H_rygg(c),feet=both(lambda s:dict(at=[s*.57,0,.075],toe=[s*.55,-1,0],pole=[s*.75,-1,0])))
# ---------- maskiner ----------
def benpress(k,t,w=.17,out=.25): # t=0 strake bein, t=1 dypt
    pel=A3(0,.25,.44);th=-52;u=nrm([0,-.72,.69]);v=A3(0,.69,.72);A=pel+u*mix(.853,.43,t)+v*.06;T=rot([1,0,0],th)@A3(0,0,1);B=rot([1,0,0],th)@A3(0,1,0)
    pad(k,pel+T*.33+B*.118,T,-B,.86,.40);pad(k,pel+A3(0,-.05,-.118),[0,-1,.22],[0,.22,1],.34,.40)
    R=np.stack([[1,0,0],u,np.cross([1,0,0],u)],1);pl=A+u*.10+v*.03;k.box(pl,(.66,.045,.52),R,'g',.01);k.box(pl+u*.05,(.80,.06,.10),R)
    for e in(-1,1):
        a=pel-v*.30-u*.02;b=a+u*1.32;q=A3(e*.37,0,0);k.cyl(a+q,b+q,.022);k.box([e*.37,b[1],b[2]/2],(.06,.06,b[2]));k.box([e*.37,(b[1]+.85)/2,.03],(.07,.85-b[1]+.1,.06))
        g=pl+u*.05-v*.33;k.box(g+q+v*.16,(.05,.05,.36),R);k.box(g+q,(.07,.14,.07),R,'a');k.cyl(pl+u*.05+A3(e*.38,0,0),pl+u*.05+A3(e*.60,0,0),.024);[k.plate(pl+u*.05+A3(e*(.44+.046*i),0,0),(1,0,0),.20) for i in range(2)]
        bp=pel+T*.55+B*.20;k.cyl([e*.17,*bp[1:]],[e*.37,.80,.05],.022,mat='r');k.handle([e*.30,pel[1]-.02,pel[2]],[0,1,0]);k.cyl([e*.30,pel[1]+.04,pel[2]],[e*.37,pel[1]+.06,.05],.016,mat='r')
    k.box([0,.80,.03],(.8,.07,.06));k.box([0,b[1],b[2]],(.80,.06,.06));k.box([0,pel[1],pel[2]-.24],(.12,.12,.22))
    return dict(pelvis=pel,pitch=th,spine=[4],neck=12,hands=both(lambda s:grep([s*.30,pel[1]-.02,pel[2]],[0,-1,0],[s*.8,.8,.2])),feet=both(lambda s:dict(at=A+A3(s*w,0,0),toe=v+A3(s*out,0,0),sole=u,pole=[s*(.25+out*.8),.5,1])))
ML=dict(forside=1,sete=.6,innside=.35,bakside=.3)
ex('Leg press',ML,108,20,R0,.6)(lambda k,t:benpress(k,t))
ex('Narrow stance leg press',dict(forside=1,sete=.5,bakside=.3),112,22,R0,.6)(lambda k,t:benpress(k,t,.07,0))
@ex('Smith machine leg press',ML,116,14,R0,.4)
def _(k,t): # på ryggen under stanga
    k.mat_((0,.35),(.7,1.7));a=A3(0,.02,mix(.962,.56,t));k.smith(a+A3(0,.045,.092),h=1.9)
    return dict(pelvis=[0,0,.13],pitch=-90,neck=6,hands=both(lambda s:flat([s*.36,.10,.045],[0,0,-1],[s*.1,-1,0],[s,.4,.1])),feet=both(lambda s:dict(at=a+A3(s*.14,0,0),toe=[s*.1,1,0],sole=[0,0,1],pole=[s*.45,.9,.25])))
def skulderputer(k,pel,th,B,T): # skulderputer og håndtak på hack-/pendelsleder
    for e in(-1,1):
        sp=lok(pel,th,[e*.155,.01,.575]);k.box(sp,(.13,.24,.075),np.stack([[1,0,0],B,T],1),'p',.03);k.cyl(sp-B*.06,sp+B*.16,.018,mat='r');g=lok(pel,th,[e*.27,-.17,.56]);k.cyl(sp-B*.10,g,.014);k.handle(g,T,.12)
    return both(lambda s:grep(lok(pel,th,[s*.27,-.17,.56]),T,[s*.8,-.2,-.6]))
def hack(k,t,w=.20,out=.3,th=-45,ligg=False):
    T=rot([1,0,0],th)@A3(0,0,1);B=rot([1,0,0],th)@A3(0,1,0);A=A3(0,-.95,.62) if ligg else A3(0,-.62,.30);so=nrm(-T) if ligg else nrm(-T*.92-B*.38);to=nrm(np.cross([1,0,0],so));to=to if to@(-B)>0 else -to
    pel=A+T*mix(.857,.40,t)+B*(.02 if ligg else .13);pl=A+so*.095+to*.05;k.box(pl,(.72,.52,.04),np.stack([[1,0,0],to,np.cross([1,0,0],to)],1),'g',.01)
    pad(k,pel+T*.30+B*.118,T,-B,.98,.40,.07);pad(k,pel+T*.71+B*.055,T,-B,.18,.24,.05);d=.24 if ligg else .29;RT=np.stack([[1,0,0],B,T],1)
    q0=A+B*((.02 if ligg else .13)+d);q1=q0+T*1.70
    for e in(-1,1):
        x=A3(e*.27,0,0);k.cyl(q0+x,q1+x,.022);k.box(pel+T*.05+B*d+x,(.07,.12,.12),RT,'a');k.box(pel+T*.60+B*d+x,(.07,.12,.12),RT,'a')
        k.box([e*.27,q1[1],q1[2]/2],(.06,.06,q1[2]));k.box([e*.27,(q1[1]+pl[1])/2,.03],(.07,q1[1]-pl[1]+.15,.06));k.cyl([e*.27,pl[1],.05],pl+x,.025,mat='r')
        h=pel+T*.50+B*.20;k.cyl(h,h+A3(e*(.68 if ligg else .62),0,0),.022);[k.plate(h+A3(e*((.50 if ligg else .44)+.046*i),0,0),(1,0,0),.20) for i in range(2)]
    k.box([0,q1[1],q1[2]],(.60,.06,.06));k.box([0,q1[1],.03],(.6,.06,.06));H=skulderputer(k,pel,th,B,T)
    return dict(pelvis=pel,pitch=th,neck=4,hands=H,feet=both(lambda s:dict(at=A+A3(s*w,0,0),toe=to+A3(s*out,0,0),sole=so,pole=-B+A3(s*(out+.1),0,0))))
MH=dict(forside=1,sete=.6,innside=.35)
ex('Hack squat',MH,52,8,R0,.7)(lambda k,t:hack(k,t))
ex('Narrow stance hack squat',dict(forside=1,sete=.5,innside=.2),40,10,R0,.7)(lambda k,t:hack(k,t,.075,0))
ex('Lying squat',dict(forside=1,sete=.6,legg=.35,bakside=.3),58,12,R0,.7)(lambda k,t:hack(k,t,.17,.15,-80,True))
@ex('Pendulum squat',MH,58,8,R0,.7)
def _(k,t):
    a0=A3(0,.02,1.075);a1=A3(0,.27,.64);ch=nrm(a1-a0);C=(a0+a1)/2+A3(0,-ch[2],ch[1])*1.15;r=np.linalg.norm(a0-C);f=lambda a:math.atan2(a[2]-C[2],a[1]-C[1])%(2*math.pi);an=mix(f(a0),f(a1),t);pel=C+A3(0,math.cos(an),math.sin(an))*r;th=-20+math.degrees(an-f(a0))
    B=rot([1,0,0],th)@A3(0,1,0);T=rot([1,0,0],th)@A3(0,0,1);pad(k,pel+T*.30+B*.118,T,-B,.95,.38,.07);pad(k,pel+T*.70+B*.055,T,-B,.18,.24,.05);W=C+nrm(C-pel)*.38
    k.box([0,-.18,.10],(.80,.70,.20));k.box([0,-.20,.215],(.72,.60,.03),rot([1,0,0],-12),'g',.01)
    for e in(-1,1):
        x=A3(e*.27,0,0);u=pel+T*.55+B*.20;n=pel+B*.20;k.cyl(u+x,C+x,.025,mat='r');k.cyl(n+x,C+x,.025,mat='r');k.cyl(C+x,W+x,.025,mat='r');k.box([e*.36,C[1],C[2]/2],(.07,.08,C[2]));k.box([e*.36,C[1]/2-.1,.03],(.07,C[1]+.7,.06))
        k.cyl(u,u+x,.022,mat='r');k.cyl(n,n+x,.022,mat='r');k.cyl(W,W+x*1.9,.022);[k.plate(W+A3(e*(.34+.046*i),0,0),(1,0,0),.18) for i in range(2)]
    k.cyl(C-A3(.40,0,0),C+A3(.40,0,0),.03);H=skulderputer(k,pel,th,B,T)
    return dict(pelvis=pel,pitch=th,neck=2,hands=H,feet=both(lambda s:dict(at=[s*.17,-.17,.302],toe=[s*.25,-1,.21],sole=[0,-.21,-1],pole=[s*.35,-1,0])))
def legext(k,t,en=False):
    pel=A3(0,.10,.66);k.sete([0,.03,.545],d=.39,w=.42,rygg=True,ang=80);kn=pel+A3(0,-.43,-.015);ft={};k.stabel(0,.66,lift=.24*t,h=1.35)
    v=lambda s:math.radians(-12+98*(t if s=='L' or not en else 0));D=lambda s:A3(0,-math.sin(v(s)),-math.cos(v(s)));Fr=lambda s:A3(0,-math.cos(v(s)),math.sin(v(s)))
    for s in 'LR': x=X(s);ft[s]=dict(at=kn+A3(x*.13,0,0)+D(s)*.443,toe=Fr(s)+A3(x*.08,0,0)-D(s)*.15,sole=D(s),pole=[x*.08,-1,.5])
    ro=kn+D('L')*.40+Fr('L')*.105;k.rulle(ro+A3(.13 if en else 0,0,0),.22 if en else .44);piv=kn+A3(.30,0,-.01);k.arm(piv,ro+A3(.30,0,0));k.cyl(ro+A3(.1,0,0),ro+A3(.30,0,0),.018,mat='r');k.tube([piv,[.30,-.17,.47],[0,-.12,.44]],.026,'r')
    k.box([0,-.02,.42],(.10,.40,.08));k.box([0,.32,.03],(.09,.75,.06))
    for e in(-1,1): k.handle([e*.265,.10,.58],[0,1,0]);k.cyl([e*.265,.14,.58],[e*.15,.14,.48],.014,mat='r')
    return dict(pelvis=pel,pitch=-10,neck=4,hands=both(lambda s:grep([s*.265,.10,.58],[0,-1,0],[s*.6,1,0])),feet=ft)
RU=[1.0,.35,1.6,.25]
ex('Leg extension',dict(forside=1),58,8,RU,.8)(lambda k,t:legext(k,t))
ex('Single-leg leg extension',dict(forside=1),46,8,RU,.9)(lambda k,t:legext(k,t,True))
def sissy(k,t,vekt):
    a=mix(8,52,t);f=both(lambda s:taa(s*.11,-.10,a,0,0,[s*.05,-1,.1]));an=A3(0,*f['L']['at'][1:]);sh=math.radians(mix(4,62,t));kn=an+A3(0,-math.sin(sh),math.cos(sh))*.444;tk=math.radians(mix(0,46,t));pel=kn+A3(0,math.sin(tk),math.cos(tk))*.431;p=-math.degrees(tk)
    k.box([-.50,-.30,.62],(.05,.05,1.24));k.box([-.50,-.30,.025],(.34,.34,.05));k.cyl([-.50,-.30,.75],[-.50,-.30,1.22],.03,mat='g');H=dict(R=grep([-.50,-.30,mix(1.12,.98,t)],[0,0,1],[-.5,.8,-.6]))
    if vekt: c=lok(pel,p,[0,-.19,.33]);n=rot([1,0,0],p)@A3(0,1,0);k.plate(c,n,.17);H['L']=flat(c-n*.025+A3(.03,0,0),n,[-.85,0,.25],[.8,-.3,-.7],curl=.15)
    else: H['L']=H_hofte(pel,p)['L']
    return dict(pelvis=pel,pitch=p,neck=mix(2,22,t),hands=H,feet=f)
ex('Sissy squat',dict(forside=1,mage=.3,legg=.3),62,7,R0,.9)(lambda k,t:sissy(k,t,0))
ex('Weighted sissy squat',dict(forside=1,mage=.35,legg=.3),52,7,R0,.9)(lambda k,t:sissy(k,t,1))
# ---------- strikk/kabel for hofta ----------
STAA=dict(at=[-.07,0,.075],toe=[-.1,-1,0],pole=[-.15,-1,0])
def adduk(k,t,utst):
    pel=A3(-.05,0,.93);q=A3(mix(.42,-.17,t),-.17*ss(t*1.3),mix(.22,.14,t))
    if utst=='kabel': p=taarn(k,1.02,-.02,.16,h=1.9,lift=.02+.30*t);k.cable(p,q+A3(.05,0,0))
    else: k.box([1.02,-.02,.40],(.07,.07,.80));k.box([1.02,-.02,.03],(.40,.40,.06));p=A3(.98,-.02,.16);k.ball(p,.03,'s');k.band(p,q+A3(.04,0,0),.011)
    k.cyl(q-A3(0,0,.035),q+A3(0,0,.045),.058,mat='a')
    return dict(pelvis=pel,pitch=1,roll=mix(-3,1,t),spine=[0,mix(3,-1,t)],hands=H_hofte(pel,1),feet=dict(R=STAA,L=dict(at=q,toe=[.12,-1,.1],sole=[0,-.1,-1],pole=[.1,-1,0])))
ex('Band hip adductions',dict(innside=1),8,7,[1.1,.35,1.5,.25],.7)(lambda k,t:adduk(k,t,'strikk'))
ex('Cable hip adduction',dict(innside=1),12,7,[1.1,.35,1.5,.25],.7)(lambda k,t:adduk(k,t,'kabel'))
@ex('Hip flexion with band',dict(forside=1,mage=.4),68,7,[1.0,.35,1.5,.25],1)
def _(k,t):
    pel=A3(-.05,0,.932);u=math.radians(mix(-14,88,t));w=u-math.radians(mix(34,84,t)+14*math.sin(math.pi*t));kn=pel+A3(.13,-math.sin(u)*.431,-math.cos(u)*.431);dn=A3(0,-math.sin(w),-math.cos(w));a=kn+dn*.443;q=a-dn*.03
    k.box([.07,1.0,.35],(.07,.07,.70));k.box([.07,1.0,.03],(.4,.4,.06));p=A3(.07,.96,.16);k.ball(p,.03,'s');k.band(p,q+A3(0,.04,0),.011);k.cyl(q-dn*.04,q+dn*.03,.058,mat='a')
    return dict(pelvis=pel,pitch=1,hands=H_hofte(pel,1),feet=dict(R=STAA,L=dict(at=a,toe=[0,-math.cos(w),math.sin(w)],sole=dn,pole=[0,-1,.4])))
# ---------- slede / gange ----------
def steg(t,amp=.22,x=.12,lift=.07,out=.1,y0=0): # på stedet: L fram->bak, R bak->fram
    u=ss(t)
    def f(s,y,l): return taa(X(s)*x,y+y0-.13,max(0,y/amp)*38,X(s)*out,l,[X(s)*.1,-1,0])
    return dict(L=f('L',mix(-amp,amp,u),0),R=f('R',mix(amp,-amp,u),math.sin(math.pi*t)*lift))
RG=[.95,.02,.95,.02]
@ex('Backward drag',dict(forside=1,legg=.4,ovrerygg=.35,underarm=.3),62,8,RG,0)
def _(k,t):
    k.slede([0,-1.62,0],.75);pel=A3(0,.24,.70+.015*math.sin(math.pi*t));p=-6;sh=lok(pel,p,SK);H={}
    for s in 'LR': x=X(s);g=sh+A3(x*.17,-.50,-.25);k.handle(g,[x*.3,0,1],.12);k.cyl(g+A3(0,-.02,0),[x*.28,-1.13,.055],.010,mat='a');H[s]=grep(g,[x*.3,0,1],[x*.5,.3,-1],[0,-1,-.4])
    return dict(pelvis=pel,pitch=p,spine=[6],neck=4,hands=H,feet=steg(t,.17,lift=.05,y0=-.06))
@ex('Sled drag (harness)',dict(forside=1,sete=.8,legg=.6,bakside=.4),62,8,RG,0)
def _(k,t):
    k.slede([0,1.75,0],.5);pel=A3(0,.02,.84+.015*math.sin(math.pi*t));p=32;sele(k,pel,p)
    for e in(-1,1): k.cyl(lok(pel,p,[e*.10,.09,.08]),[e*.28,1.26,.055],.011,mat='a')
    def h(s): sw=mix(1,-1,ss(t))*X(s);q=lok(pel,p,[X(s)*.23,-.02,.455]);return dict(at=q+A3(X(s)*.03,-.16+.24*sw,-.33+.05*abs(sw)),axis=[-X(s)*.2,-.5,1],pole=[X(s)*.5,1,-.2])
    return dict(pelvis=pel,pitch=p,neck=-20,hands={s:h(s) for s in 'LR'},feet=steg(t,.27,y0=.10,lift=.10))
@ex('Bear crawl sled drags',dict(forside=1,sete=.6,fdelt=.5,mage=.4,legg=.4),62,10,RG,0)
def _(k,t):
    k.slede([0,1.90,0],.5);pel=A3(0,.33,.618);p=83;belte(k,pel,p,.06);u=ss(t);l=math.sin(math.pi*t)*.06
    for e in(-1,1): k.cyl(lok(pel,p,[e*.185,.045,.06]),[e*.28,1.41,.055],.011,mat='a')
    return dict(pelvis=pel,pitch=p,neck=-28,hands=dict(L=flat([.21,-.20+mix(.10,-.16,u),.042+l],pole=[.6,.9,0]),R=flat([-.21,-.20+mix(-.16,.10,u),.042],pole=[-.6,.9,0])),feet=dict(L=taa(.15,.40+mix(-.14,.16,u),55,.1),R=taa(-.15,.40+mix(.16,-.14,u),55,-.1,l)))
@ex('Yoke walk',dict(forside=1,trapes=.6,korsrygg=.6,sete=.6,mage=.5),35,8,RG,0)
def _(k,t):
    pel=A3(0,.02,.885+.015*math.sin(math.pi*t));p=8;c=lok(pel,p,BAK);b=c[2];k.cyl(c-A3(.72,0,0),c+A3(.72,0,0),.03)
    for e in(-1,1):
        k.box([e*.70,c[1],b/2+.22],(.06,.06,b+.24));k.box([e*.70,c[1],.13],(.07,1.1,.06))
        for f in(-1,1): k.cyl([e*.70,c[1]+f*.34,.13],[e*.70,c[1]+f*.34,.62],.022);[k.plate([e*.70,c[1]+f*.34,.19+.046*i],(0,0,1),.17) for i in range(3)]
    k.box([0,c[1],b+.34],(1.46,.05,.05))
    return dict(pelvis=pel,pitch=p,neck=-6,hands=H_rygg(c,.42),feet=steg(t,.17,.13,.06))
def krok(P): # stang i albukroken: finn kroken fra posituren
    MAN.pose(P);o=[]
    for s in 'LR': e,sh,h=MAN.info['albue'+s],MAN.info['skulder'+s],MAN.info['hånd'+s];o.append(e+nrm(nrm(sh-e)+nrm(h-e))*.072)
    return (o[0]+o[1])/2*A3(0,1,1)
def H_zer(pel,p): r=rot([1,0,0],p);return both(lambda s:dict(at=lok(pel,p,[s*.115,-.33,.46]),axis=r@A3(s,-.15,0),pole=r@A3(s*.25,-.1,-1),hand=r@A3(-s*.2,-.25,1)))
@ex('Zercher squat',dict(forside=1,sete=.7,korsrygg=.45,ovrerygg=.4,mage=.4),45,7,R0,.7)
def _(k,t): pel,p,P=boy(t,z1=.45,p=(0,24),w=.25,out=.5,off=[0,-.26,.28],yb=-.10,neck=(0,-12));P['hands']=H_zer(pel,p);k.barbell(krok(P));return P
@ex("Conan's wheel",dict(forside=1,korsrygg=.5,mage=.5,biceps=.5,trapes=.4),38,14,RG,0)
def _(k,t):
    pel=A3(0,.05,.875+.012*math.sin(math.pi*t));P=dict(pelvis=pel,pitch=-2,spine=[-2],neck=2,hands=H_zer(pel,-2),feet=steg(t,.17,.12,.06));c=krok(P);e=A3(-1.75,c[1],c[2])
    k.cyl(c+A3(.42,0,0),e,.028);k.cyl([*e[:2],0],[*e[:2],c[2]+.12],.05,mat='r');k.cyl([*e[:2],0],[*e[:2],.05],.30,mat='r');k.ball(e+A3(0,0,.12),.06,'s');[k.plate(e+A3(.42+.046*i,0,0),(1,0,0),.225) for i in range(4)];k.box(e+A3(.62,0,0),(.05,.08,.08),mat='a');k.box(c+A3(.42,0,0),(.03,.07,.07),mat='a');return P
# ---------- løft fra gulvet ----------
MM=dict(forside=1,sete=.8,bakside=.6,korsrygg=.6,trapes=.45);RM=[1.5,.15,1.1,.35]
def markpos(t,z1=.52,p1=42,z0=.941,w=.17,yb=-.01): # nøytralt grep ved siden
    p=mix(2,p1,t);pel=bal(p,SK,yb,mix(z0,z1,t));return pel,p,lok(pel,p,SK),dict(pelvis=pel,pitch=p,spine=[2],neck=-.55*p,feet=fot(w,.2))
def H_side(g,x): return both(lambda s:grep(g+A3(s*x,0,0),[0,-1,0],[s*.5,.8,0],[0,0,-1]))
@ex('Barbell one arm side deadlift',dict(forside=1,sete=.7,skraa=.6,korsrygg=.5,underarm=.45),32,9,RM,.5)
def _(k,t):
    pel,p,sh,P=markpos(t,.47,42,yb=-.03);P['spine']=[2,0];P['hands']=dict(L=grep([.30,sh[1],mix(.825,.225,t)],[0,-1,0],[.5,.8,0],[0,0,-1]),R=flat(sh+A3(-.36-.10*t,-.08,-.42),[1,0,-.3],[-.3,-.4,-1],[-.5,.8,0]));k.barbell([.30,sh[1],max(.225,rettz(P,'L'))],(0,1,0),L=1.7);return P
@ex('Rickshaw deadlift',MM,48,10,RM,.6)
def _(k,t):
    pel,p,sh,P=markpos(t,.50,42);g=A3(0,-.03,mix(.805,.27,t))
    for e in(-1,1):
        k.cyl(g+A3(e*.33,-.78,0),g+A3(e*.33,.78,0),.022,mat='r');k.cyl(g+A3(e*.33,-.07,0),g+A3(e*.33,.07,0),.026,mat='g');k.cyl(g+A3(-.33,e*.78,0),g+A3(.33,e*.78,0),.022,mat='r')
        for f in(-1,1): q=g+A3(e*.33,f*.62,0);k.cyl(q,q+A3(e*.26,0,0),.024);[k.plate(q+A3(e*(.08+.046*i),0,0),(1,0,0),.225) for i in range(2)]
    P['hands']=H_side(g,.33);return P
@ex('Leverage deadlift',MM,52,9,RM,.6)
def _(k,t):
    pel,p,sh,P=markpos(t,.50,42);piv=A3(0,1.15,.42);g=A3(0,-.03,mix(.805,.29,t))
    for e in(-1,1):
        x=A3(e*.36,0,0);q=g+x;u=nrm(piv-g);k.cyl(piv+x,q-u*.42,.026,mat='r');k.cyl(q-u*.07,q+u*.07,.030,mat='g');w=q-u*.36;k.cyl(w,w+A3(e*.24,0,0),.024);[k.plate(w+A3(e*(.07+.046*i),0,0),(1,0,0),.20) for i in range(2)]
        k.box([e*.47,1.15,.24],(.07,.12,.48));k.box([e*.47,.35,.03],(.08,1.75,.06))
    k.cyl(piv-A3(.50,0,0),piv+A3(.50,0,0),.035);k.box([0,1.15,.03],(1.0,.08,.06));P['hands']=H_side(g,.36);return P
@ex('Car deadlift',MM,60,9,RM,.3)
def _(k,t):
    pel,p,sh,P=markpos(t,.575,40);g=A3(0,-.03,mix(.815,.38,t));piv=A3(0,-2.35,.14);u=nrm(g-piv);n=A3(0,-u[2],u[1]);R=np.stack([[1,0,0],u,n],1);m=piv+u*1.05+n*.16
    for e in(-1,1): x=A3(e*.36,0,0);k.cyl(piv+x,g+x+u*.12,.026,mat='r');k.cyl(g+x-u*.07,g+x+u*.07,.032,mat='g')
    k.cyl(piv-A3(.5,0,0),piv+A3(.5,0,0),.04);k.box([0,-2.35,.05],(1.1,.25,.10));k.box(m-n*.06,(.80,.06,.05),R);k.box(m+n*.13,(.86,1.45,.24),R,'a',.05);k.box(m+n*.36-u*.12,(.74,.75,.24),R,'g',.06);k.box(m+n*.49-u*.12,(.66,.60,.03),R,'a',.01)
    for e in(-1,1):
        for f in(-.46,.46): w=m+u*f+n*.03+A3(e*.40,0,0);k.cyl(w-A3(.06,0,0),w+A3(.06,0,0),.16,mat='g');k.cyl(w-A3(.064,0,0),w+A3(.064,0,0),.09)
        k.box(m+u*.73+n*.17+A3(e*.30,0,0),(.14,.02,.06),R,'s')
    P['hands']=H_side(g,.36);return P
@ex('Cable deadlift',MM,28,9,RM,.6)
def _(k,t):
    pel,p,sh,P=markpos(t,.50,38);H={}
    for s in 'LR':
        x=X(s);q=taarn(k,x*1.0,-.05,.12,h=1.9,lift=.02+.30*(1-t));g=A3(x*.30,sh[1]-.03,sh[2]-.555);e=g+A3(x*.03,0,-.09);k.handle(g,[0,1,0]);k.cable(q,e);[k.cyl(e,g+A3(0,f*.06,0),.006,mat='g') for f in(-1,1)];H[s]=grep(g,[0,-1,0],[x*.5,.8,0],[0,0,-1])
    P['hands']=H;return P
@ex('Barbell one arm snatch',dict(forside=1,sete=.8,trapes=.6,sdelt=.6,korsrygg=.5),35,7,[1.5,.4,1.7,.4],1)
def _(k,t):
    T=[0,.25,.45,.625,.75,1];z=ip(t,T,[.55,.74,.95,.80,.70,.943]);p=ip(t,T,[48,42,-4,10,14,1]);pel=A3(0,ip(t,T,[.33,.28,0,.09,.13,.02]),z);h=ip(t,T,[0,0,34,0,0,0]);sh=lok(pel,p,[.205,-.02,.455])
    g=ip(t,T,[[.09,-.13,.225],[.10,-.12,.45],[.12,-.25,1.12],[.21,-.14,1.62],[.22,.02,1.80],[.21,0,2.05]])
    if t>=.75: g[2]=sh[2]+.685
    k.barbell(g,L=1.7)
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-.5*p,hands=dict(L=grep(g,[-1,0,0],ip(t,[0,.25,.45,.7,1],[[.7,.5,0],[.7,.5,0],[1,.3,.6],[.9,-.2,-.5],[.7,.4,-.4]])),R=flat(lok(pel,p,[-.40,-.04,.10]),[1,0,0],[-.3,-.3,-1],[-.5,1,0])),feet=both(lambda s:taa(s*.18,-.13,h,s*.25,0,[s*.35,-1,0])))
@ex('Squat jerk',dict(forside=1,fdelt=.8,sete=.7,triceps=.6,trapes=.4),36,7,[1.4,.5,1.6,.4],1)
def _(k,t):
    T=[0,.25,.45,.625,.875,1];z=ip(t,T,[.935,.80,.95,.72,.43,.43]);p=ip(t,T,[1,3,0,12,26,26]);pel=bal(p,SK,0,z);sh=lok(pel,p,SK);h=ip(t,T,[0,0,34,8,0,0]);q=ss((t-.40)/.24);c=mix(lok(pel,p,FRONT),A3(0,.04,sh[2]+.64),q);c[1]-=.17*math.sin(math.pi*q);k.barbell(c);w=ip(t,T,[.15,.15,.15,.21,.23,.23])
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-.7*p,hands=both(lambda s:grep([s*.355,c[1],c[2]],[-s,0,0],mix([s*.1,-1,-.5],[s*.7,.35,-.7],q),mix([0,.3,.95],[s*.2,0,1],q),hw=.95)),feet=both(lambda s:taa(s*w,-.13,h,s*mix(.25,.5,t),0,[s*mix(.3,.65,t),-1,0])))
@ex('Tire flip',dict(forside=1,sete=.9,bakside=.6,korsrygg=.6,bryst=.4),68,9,[1.9,.3,1.9,.3],.3)
def _(k,t):
    D=1.10;T=[0,.25,.5,.75,1];u=math.radians(ip(t,T,[0,22,46,68,84]));far=A3(0,-1.50,0);e=A3(0,math.cos(u),math.sin(u));n=A3(0,-math.sin(u),math.cos(u));c=far+e*D/2+n*.15
    for h,r,m in((.15,.5,'g'),(.153,.40,'g2'),(.156,.275,'g'),(.158,.25,'g2')): k.cyl(c-n*h,c+n*h,D*r,mat=m)
    for i in range(16): v=2*math.pi*i/16;d=A3(math.cos(v),0,0)+e*math.sin(v);k.box(c+d*(D/2+.004),(.07,.025,.27),np.stack([np.cross(d,n),d,n],1),'g',.008)
    pel=ip(t,T,[[0,.20,.43],[0,.08,.56],[0,-.12,.74],[0,-.50,.84],[0,-.78,.86]]);p=ip(t,T,[60,52,30,20,16]);H={};vv=ip(t,[0,.35,.65,1],[[0,-.35,1],[0,-.35,1],[0,-1,.25],[0,-1,.05]]);hh=ip(t,[0,.35,.65,1],[[0,-1,-.4],[0,-1,-.1],[0,-.2,1],[0,0,1]])
    for s in 'LR': g=far+e*1.09+A3(X(s)*.27,0,0);g[2]=max(g[2],.05);H[s]=flat(g,vv,hh,[X(s)*.8,.5,-.5],curl=mix(.35,.12,t))
    w=ip(t,[0,.5,1],[.21,.18,.15]);L=taa(w,-.13-.62*ss((t-.45)/.25),0,.25,.08*math.sin(math.pi*min(1,max(0,(t-.45)/.25))));R=taa(-w,-.13-.40*ss((t-.75)/.25),ip(t,[0,.4,.7,1],[0,0,45,45]),-.2,.07*math.sin(math.pi*max(0,(t-.75)/.25)))
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-.5*p,hands=H,feet=dict(L=L,R=R))
@ex('Sandbag load',dict(forside=1,sete=.8,korsrygg=.6,biceps=.45,bakside=.5),58,9,[1.9,.35,1.9,.35],.5)
def _(k,t):
    h=1.0;k.box([0,-.98,h/2],(.80,.50,h));k.box([0,-.98,h-.004],(.81,.51,.03),mat='p');T=[0,.25,.5,.75,1];pel=ip(t,T,[[0,.27,.45],[0,.20,.62],[0,.07,.90],[0,.03,.93],[0,-.05,.92]]);p=ip(t,T,[52,44,8,2,24]);b=ip(t,T,[[0,-.31,.145],[0,-.31,.47],[0,-.30,1.00],[0,-.36,1.22],[0,-.77,1.165]])
    k.cyl(b-A3(.19,0,0),b+A3(.19,0,0),.14,mat='a')
    for e in(-1,1): k.cyl(b+A3(e*.19,0,0),b+A3(e*.225,0,0),.14,.09,mat='a');k.cyl(b+A3(e*.225,0,0),b+A3(e*.24,0,0),.05,.06,mat='g');k.cyl(b+A3(e*.09,0,0),b+A3(e*.12,0,0),.144,mat='g')
    u=ip(t,T,[20,10,10,10,10]);y=.145*math.sin(math.radians(u));z=-.145*math.cos(math.radians(u));c=ip(t,T,[.75,.2,0,0,0]) # hendene rundt endene (nede) og inn under sekken
    return dict(pelvis=pel,pitch=p,spine=[8*(1-t)],neck=-.45*p,hands=both(lambda s:flat(b+mix([s*.15,-y,z],[s*.245,0,-.02],c),mix([0,0,1],[-s,0,.1],c),mix([-s*.8,-.6,0],[-s*.1,-.6,-.8],c),[s,.35,-.3],curl=.3)),feet=both(lambda s:dict(at=[s*.20,0,.075],toe=[s*.4,-1,0],pole=[s*.6,-1,0])))
L_=[l.strip() for l in open('/home/claude/m3/ov/liste_forside.txt') if l.strip()]
if set(L_)^set(E): print('MANGLER',set(L_)-set(E),'EKSTRA',set(E)-set(L_))
