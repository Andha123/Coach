from lib import *
class RK(Kit): # samme utstyrsliste, men høyrehendt ramme: Kit sin tower/bench/sete/stabel gir speilvendt matrise når de står langs x
    def __init__(s,k): s.P=k.P
    def box(s,c,size,R=np.eye(3),mat='r',bev=.012): R=np.asarray(R,float);Kit.box(s,c,size,R*[-1,1,1] if np.linalg.det(R)<0 else R,mat,bev)
_ex=ex
def ex(*a,**q): return lambda f:_ex(*a,**q)(lambda k,t:f(RK(k),t))
S_=lambda pel,p,s:lok(pel,p,[s*.205,-.02,.455])            # skulderledd (hvile)
def fase(t,T,V): V=np.array(V,float);return np.interp(t,T,V) if V.ndim==1 else np.array([np.interp(t,T,V[:,i]) for i in range(V.shape[1])])
def retn(s,a,phi): # a=grader fra rett ned, phi=0 foran, 90 til siden -> (retning, tommel opp, tommel inn/fram)
    a,f=math.radians(a),math.radians(phi);h=A3(s*math.sin(f),-math.cos(f),0);z=A3(0,0,1);return h*math.sin(a)-z*math.cos(a),h*math.cos(a)+z*math.sin(a),A3(-s*math.cos(f),-math.sin(f),0)
STA=dict(pelvis=[0,.02,.935],pitch=1)
def kropp(hands,w=.14,**k): return dict(STA,hands=hands,feet=stand(w),**k)
def knaer(w,ut): return both(lambda s:dict(at=[s*w,0,.075],toe=[s*ut,-1,0],pole=[s*ut*1.2,-1,.15])) # fast kneretning ved dyp bøy
def hofte(s): return flat([s*.205,-.035,.985],palm=[-s,.1,0],hand=[0,-.75,-.65],pole=[s*1,.75,.1])
def dhand(k,g,ax,p,w=.12): # D-håndtak med vaier fra trinse p
    g=A3(*g);a=nrm(ax);k.handle(g,a,w);d=nrm(A3(*p)-g);m=g+d*.11
    for e in(-1,1): k.cyl(g+a*e*w/2,m,.006,mat='t')
    k.cable(p,m)
def strikkh(k,g,ax,p): k.handle(g,ax,.12);k.band(p,g,.009)
def sittbenk(k,ang=80,z=.46): # skråbenk; gir hofte og pitch når ryggen ligger på puta
    u=math.radians(ang);dy=(math.cos(u)*.10-.088)/math.sin(u);k.bench([0,-dy,z],ang=ang);return A3(0,0,z+.10),ang-90
SITF=both(lambda s:dict(at=[s*.21,-.44,.075],toe=[s*.35,-1,0],pole=[s*.4,-1,.5]))
def stolpe(k,x,y,h=1.9): k.cyl([x,y,0],[x,y,h],.035,mat='r');k.cyl([x,y,0],[x,y,.03],.20,mat='r')
def kbarm(k,s,g,a,pole,r=.09): # a=0 håndflate mot deg, 90 nøytral, 180 fram
    u=math.radians(a);ax=A3(s*math.cos(u),math.sin(u),0);k.kettlebell(g,down=[s*math.sin(u)*.8,-math.cos(u)*.8,-.6],ax=ax,r=r);return grep(g,ax,pole,[0,-.1,1],hw=.85)
OPP=[1.0,.3,1.6,.2]
def keys(t,T,V): V=np.array(V,float);return np.array([np.interp(t,T,V[:,i]) for i in range(V.shape[1])])
def orto(a,d): d=nrm(d);a=np.array(a,float);return nrm(a-d*(a@d))
def dors(s,ax,f): return nrm(np.cross(orto(ax,f),nrm(f)))*s # retning ut fra håndbaken
_I=np.linalg.norm
def strak(s,S0,d,ax,pel=(0,.02,.935),p=0,roll=0,yaw=0,v=163,palm=None,shrug=0,prot=0):
    """grepspunkt på linja S0+d*L der albuen er v grader (samme kragebeinsregel som motoren)"""
    cR=rot([0,0,1],yaw)@rot([0,1,0],roll)@rot([1,0,0],p);S='L' if s>0 else 'R';o=(MAN.seg['hiL']+MAN.seg['hiR'])/2;at=lambda q:cR@(q-o)+np.array(pel,float);sh0=MAN.seg['sh'+S];cl0=MAN.H['clavicle.'+S];d=nrm(d)
    D=math.sqrt(MAN.la**2+MAN.lb**2-2*MAN.la*MAN.lb*math.cos(math.radians(v)))
    def av(L):
        G=np.array(S0,float)+d*L;sh=at(sh0)
        for _ in range(2):
            q=cR.T@nrm(G-sh);up=max(0,math.degrees(math.asin(max(-1,min(1,q[2]))))+25)*.33+shrug;fw=max(-18,min(26,-q[1]*24+prot));sh=cR@rot([0,1,0],-s*up)@rot([0,0,1],-s*fw)@(sh0-cl0)+at(cl0)
        if palm is None: A=orto(ax,d);w=G-d*.082+np.cross(A,d)*s*.030
        else: n=nrm(palm);h=nrm(d-n*(d@n));w=G-h*.085-n*.022
        return _I(w-sh)
    a,b=.30,.95
    for _ in range(22):
        m=(a+b)/2
        if av(m)<D: a=m
        else: b=m
    return np.array(S0,float)+d*a
# ---------- kettlebell i hånda: phi 0 = henger under hånda, 115 = hviler mot håndbaken/underarmen ----------
def kb(k,s,pos,ax,f,phi,pole,r=.092,**q):
    ax=orto(ax,f);d=dors(s,ax,f);u=math.radians(phi);k.kettlebell(pos,down=nrm(f)*math.cos(u)+d*math.sin(u),ax=ax,r=r)
    return grep(pos,ax,pole,f,**q)
def kbk(k,s,t,T,K,**q): # K: rader (pos3, akse3, underarm3, phi, pole3) for venstre side; speiles for høyre
    v=keys(t,T,[[*a,*b,*c,d,*e] for a,b,c,d,e in K]);m=A3(s,1,1);return kb(k,s,v[:3]*m,v[3:6]*m,v[6:9]*m,v[9],v[10:13]*m,**q)
def RACK(pel,p=0): return (lok(pel,p,[.165,-.245,.445]),(-.2,1,0),(-.12,-.25,1),112,(.35,-.1,-1))
def MIDT(pel,p=0): return (lok(pel,p,[.31,-.19,.745]),(-.75,.6,0),(.02,-.05,1),115,(.8,-.35,-.6))
def TOPPKB(pel,p=0): return (strak(1,A3(.21,pel[1]-.02,pel[2]+.45*math.cos(math.radians(p))),(0,0,1),(-1,.1,0),pel,p),(-1,.1,0),(0,0,1),115,(1,-.3,0))
ST=(0,.02,.935)
def hang(pel,p,ang,x=.05,L=.575,ax=(-1,0,0),phi=0): # hånda fra skulderen, ang = grader framover fra loddrett
    u=math.radians(ang);d=A3(0,-math.sin(u),-math.cos(u));g=lok(pel,p,[.13,-.02,.455])+d*L;g[0]=x;return (g,ax,d,phi,(.8,.5,.1))

SK=dict(fdelt=1,sdelt=.7,triceps=.6,trapes=.3)
# ---------------- press
@ex('Overhead press',SK,36,r=OPP,th=.8)
def _(k,t):
    c=fase(t,[0,.25,.5,.75,1],[[0,-.175,1.47],[0,-.225,1.615],[0,-.20,1.765],[0,-.08,1.92],[0,.0,2.065]]);k.barbell(c)
    return dict(pelvis=[0,.02,.935],pitch=-5+5*t,neck=-6*math.sin(math.pi*t),hands=both(lambda s:grep([s*.27,c[1],c[2]],[-s,0,0],[s*.7,-.5,-1])),feet=stand(.16))
def dbp(s,S,u): return A3(*mix([S[0]+s*.20,S[1]-.05,S[2]+.13],[S[0]-s*.02,S[1]-.01,S[2]+.68],u))+A3(s*.05*math.sin(math.pi*u),0,0)
def sitt_db(k,t,ang):
    pel,p=sittbenk(k,ang);H={}
    for n in 'LR': s=X(n);g=dbp(s,S_(pel,p,s),t);ax=[-s,.25,0];k.dumbbell(g,ax);H[n]=grep(g,ax,[s*1,-.45,-1])
    return dict(pelvis=pel,pitch=p,neck=4,hands=H,feet=SITF)
ex('Seated dumbbell shoulder press',SK,36,r=OPP,th=.15)(lambda k,t:sitt_db(k,t,80))
ex('Incline shoulder press dumbbell',dict(fdelt=1,bryst=.5,sdelt=.4,triceps=.6),58,9,r=OPP,th=.15)(lambda k,t:sitt_db(k,t,58))
@ex('Arnold press',SK,30,r=[1.2,.3,1.7,.2],th=.1)
def _(k,t):
    pel,p=sittbenk(k,80);H={}
    for n in 'LR':
        s=X(n);S=S_(pel,p,s);g=fase(t,[0,.5,1],[S+[-s*.03,-.27,.06],S+[s*.13,-.10,.28],S+[-s*.02,-.01,.68]]);a=math.radians(fase(t,[0,.55,1],[5,125,168]));ax=[s*math.cos(a),math.sin(a),0];k.dumbbell(g,ax);H[n]=grep(g,ax,mix([s*.35,-.6,-1],[s*1,-.4,-1],min(1,2*t)))
    return dict(pelvis=pel,pitch=p,neck=4,hands=H,feet=SITF)
@ex('Machine shoulder press',SK,48,9,r=OPP,th=.15)
def _(k,t):
    k.sete([0,-.02,.46],rygg=True,ang=82,h=.74);a=math.radians(-14+44*t);H={}
    for n in 'LR':
        s=X(n);P=A3(s*.43,.72,1.29);g=P+A3(0,-math.cos(a),math.sin(a))*.74;k.arm(P,g);k.cyl(g,g-A3(s*.20,0,0),.017,mat='g');g=g-A3(s*.115,0,0);H[n]=grep(g,[-s,0,0],[s*1,-.3,-1]);k.box([s*.43,.76,.66],(.06,.08,1.32));k.cyl([s*.43,.72,1.29],[s*.20,.72,1.29],.022,mat='r')
    k.box([0,.76,.05],(.92,.08,.06));k.box([0,.52,.03],(.07,.55,.05));k.stabel(0,.86,lift=.26*t,h=1.45,face=(0,-1,0))
    return dict(pelvis=[0,.0,.56],pitch=-7,neck=3,hands=H,feet=SITF)
@ex('Smith machine shoulder press',SK,42,8,r=OPP,th=.15)
def _(k,t):
    pel,p=sittbenk(k,82);c=mix([0,-.155,1.13],[0,-.155,1.665],t);k.smith(c)
    return dict(pelvis=pel,pitch=p,neck=0,hands=both(lambda s:grep([s*.32,c[1],c[2]],[-s,0,0],[s*1,-.25,-1])),feet=SITF)
def dyp(d): return dict(pelvis=[0,.02+.06*d,.935-.15*d],pitch=1+3*d) # liten knebøy, d=0-1
@ex('Push press',dict(fdelt=1,sdelt=.7,triceps=.6,forside=.6,sete=.4),42,r=[1.4,.35,1.6,.3],th=.25)
def _(k,t):
    d=fase(t,[0,.25,.5,1],[0,1,0,0]);c=fase(t,[0,.25,.375,.5,.75,1],[[0,-.17,1.47],[0,-.15,1.315],[0,-.185,1.45],[0,-.215,1.62],[0,-.12,1.86],[0,0,2.065]]);k.barbell(c)
    return dict(dyp(d),neck=-4,hands=both(lambda s:grep([s*.27,c[1],c[2]],[-s,0,0],[s*.6,-.8,-.8])),feet=stand(.17))
@ex('Bradford/rocky press',SK,48,8,r=[1.6,.15,1.6,.15],th=.5)
def _(k,t):
    c=fase(t,[0,.125,.25,.5,.75,.875,1],[[0,-.17,1.48],[0,-.225,1.60],[0,-.215,1.74],[0,-.03,1.86],[0,.12,1.77],[0,.13,1.65],[0,.125,1.52]]);k.barbell(c)
    return dict(STA,neck=fase(t,[0,.25,.5,1],[0,-4,0,10]),hands=both(lambda s:grep([s*.36,c[1],c[2]],[-s,0,0],[s*1,-.15,-1])),feet=stand(.16))
@ex('Dumbbell one-arm shoulder press',dict(fdelt=1,sdelt=.7,triceps=.6,trapes=.3),32,r=OPP,th=.15)
def _(k,t):
    g=dbp(1,S_([0,.02,.935],1,1),t);ax=[-1,.25,0];k.dumbbell(g,ax);return kropp(dict(L=grep(g,ax,[1,-.4,-1]),R=hofte(-1)),.17)
# ---------------- hev
SH=dict(sdelt=1,fdelt=.35,trapes=.35)
def hev(k,t,a0,a1,phi,opp,L=.565,ut=0):
    H={}
    for n in 'LR':
        s=X(n);d,T,I=retn(s,a0+(a1-a0)*t,phi);g=S_([0,.02,.935],1,s)+A3(s*ut,0,.02*t)+d*L;ax=T if opp else I;k.dumbbell(g,ax);H[n]=grep(g,ax,[s*1,.5,-.5] if opp else [s*.4,1,-.3])
    return kropp(H)
ex('Lateral raise',SH,28,r=OPP,th=.9)(lambda k,t:hev(k,t,9,88,82,0,ut=.02))
ex('Dumbbell scaption',dict(sdelt=1,fdelt=.8,trapes=.4),28,r=OPP,th=.9)(lambda k,t:hev(k,t,17,96,42,1,ut=.03))
ex('Front two-dumbbell raise',dict(fdelt=1,sdelt=.35,bryst=.3),50,r=OPP,th=.9)(lambda k,t:hev(k,t,20,90,2,0))
def to(t): return math.sin(math.pi*t)**2,(math.sin(math.pi*(t-.5))**2 if t>.5 else 0) # først venstre, så senkes den mens høyre går opp
@ex('Front raise',dict(fdelt=1,sdelt=.35,bryst=.3),44,r=[2.6,.2,2.6,.2],th=.5)
def _(k,t):
    H={}
    for n,u in zip('LR',to(t)): s=X(n);d,T,I=retn(s,20+70*u,2);g=S_([0,.02,.935],1,s)+A3(0,0,.02*u)+d*.565;k.dumbbell(g,I);H[n]=grep(g,I,[s*.4,1,-.3])
    return kropp(H)
@ex('Alternating deltoid raise',dict(fdelt=1,sdelt=1,trapes=.35),34,r=[2.9,.2,2.9,.2],th=.25)
def _(k,t): # først framover, så ut til siden
    u=fase(t,[0,.25,.625,1],[0,1,0,0]);v=fase(t,[0,.625,1],[0,0,1]);H={};w=fase(t,[0,.25,.75,1],[0,0,1,1])
    for n in 'LR': s=X(n);d,T,I=retn(s,20+69*(u+v),5+77*w);g=S_([0,.02,.935],1,s)+A3(s*.02*w,0,.02*(u+v))+d*.565;k.dumbbell(g,I);H[n]=grep(g,I,[s*.4,1,-.3])
    return kropp(H)
ex('Crucifix',dict(sdelt=1,fdelt=.6,trapes=.5,underarm=.4),18,r=[2,.2,2,.2],th=0)(lambda k,t:hev(k,t,89,86.5,85,0,ut=.02))
@ex('Cable lateral raise',SH,24,r=OPP,th=.9)
def _(k,t):
    p=k.tower(-1.05,-.50,.16,face=(1,0,0),lift=.02+.45*t);d,T,I=retn(1,4+84*t,78);g=S_([0,.02,.935],1,1)+A3(.02-.06*(1-t),-.10*(1-t),.02*t)+d*.565;dhand(k,g,I,p)
    return kropp(dict(L=grep(g,I,[.4,1,-.3]),R=hofte(-1)))
@ex('Machine lateral raise',SH,32,10,r=OPP,th=.9)
def _(k,t):
    k.sete([0,-.02,.46],rygg=True,ang=84,h=.60);S0=A3(0,0,.56);H={};a=16+70*t;u=math.radians(a);v=math.radians(60*t)
    for n in 'LR': s=X(n);e=S_(S0,-5,s)+A3(0,-.01,.02+.03*t)+retn(s,a,88)[0]*.257;H[n]=grep(e+A3(0,-.34,0),[-s*math.sin(v),0,math.cos(v)],[s*math.sin(u),.15,-math.cos(u)])
    P=dict(pelvis=S0,pitch=-5,neck=2,hands=H,feet=SITF);MAN.pose(P)
    for n in 'LR':
        s=X(n);q=MAN.info['albue'+n]+A3(s*math.cos(u),0,math.sin(u))*.095;Pv=A3(s*.20,.44,1.03);g=A3(*H[n]['at']);x=nrm(H[n]['axis'])
        k.cyl(q+A3(0,-.17,0),q+A3(0,.06,0),.05,mat='p');k.cyl(q+A3(0,.06,0),[q[0],.44,q[2]],.018,mat='r');k.arm(Pv,[q[0],.44,q[2]],.022);k.cyl(g-x*.06,g+x*.06,.016,mat='g');k.cyl(g+x*.06,q+A3(0,-.17,0),.011,mat='r')
    k.box([0,.50,.56],(.10,.08,1.12));k.box([0,.50,1.03],(.50,.08,.08));k.stabel(0,.72,lift=.26*t,h=1.45,face=(0,-1,0));k.box([0,.40,.03],(.07,.70,.05))
    return P
@ex('Dumbbell raise',dict(sdelt=1,trapes=.6,fdelt=.5,biceps=.3),30,r=OPP,th=.9)
def _(k,t):
    H={}
    for n in 'LR': s=X(n);g=mix([s*.27,-.06,.835],[s*.31,-.17,1.35],t);ax=nrm([-s*(.55+.35*t),-(1-t)*.75-.25,0]);k.dumbbell(g,ax);H[n]=grep(g,ax,[s*1,.15+.2*(1-t),.10+.45*t])
    return kropp(H)
@ex('Upright row',dict(sdelt=1,trapes=.8,fdelt=.4,biceps=.35),34,r=OPP,th=.9)
def _(k,t):
    c=mix([0,-.17,.81],[0,-.20,1.32],t);k.barbell(c,L=1.7,plates=(.17,));return kropp(both(lambda s:grep([s*.20,c[1],c[2]],[-s,0,0],[s*1,-.05+.3*(1-t),.10+.45*t])))
@ex('Cuban press',dict(sdelt=1,bdelt=.6,ovrerygg=.6,trapes=.5,fdelt=.4),30,r=[2.4,.25,2.4,.25],th=.65)
def _(k,t):
    H={};a=math.radians(fase(t,[0,.25,.75,1],[0,0,180,180]))
    for n in 'LR':
        s=X(n);e=A3(s*.47,-.03,1.43);top=e+A3(0,-math.sin(a),-math.cos(a))*.335;g=mix(strak(s,S_(ST,1,s),(s*.06,-.36,-1),(-s,0,0),p=1,v=173),top,t/.25) if t<.25 else (top if t<=.75 else mix(top,strak(s,S_(ST,1,s),(0,0,1),(-s,0,0),p=1,v=173),(t-.75)/.25));ax=[-s,0,0];k.dumbbell(g,ax);H[n]=grep(g,ax,fase(t,[0,.25,.75,1],[[s*1,.25,.1],[s*1,.05,.65],[s*1,-.05,-.75],[s*1,-.1,-1]]))
    return kropp(H)
# ---------------- kabel
@ex('Cable Y-raise',dict(sdelt=1,trapes=.8,ovrerygg=.6,bdelt=.5),145,8,r=OPP,th=.9)
def _(k,t):
    H={}
    for n in 'LR':
        s=X(n);p=k.tower(s*.30,-1.30,.18,lift=.02+.55*t);d,T,I=retn(s,24+122*t,4+24*t);g=S_([0,.02,.935],1,s)+A3(0,0,.07*t)+d*.57;dhand(k,g,T,p);H[n]=grep(g,T,[s*1,.4,-.4])
    return kropp(H,neck=-3)
def kabelpress(k,uL,uR):
    H={}
    for n,u in zip('LR',(uL,uR)): s=X(n);p=k.tower(s*.40,1.2,.18,face=(0,-1,0),lift=.02+.52*u);g=dbp(s,S_([0,.02,.935],3,s),u)+A3(0,-.03,0);ax=[-s,.15,0];dhand(k,g,ax,p);H[n]=grep(g,ax,[s*1,-.4,-1])
    return dict(pelvis=[0,.02,.935],pitch=3,hands=H,feet=dict(L=dict(at=[.15,-.16,.075],toe=[.15,-1,0]),R=dict(at=[-.15,.22,.105],toe=[-.25,-1,0],ball=18,sole=[0,.30,-1])))
ex('Cable shoulder press',SK,34,r=OPP,th=.15)(lambda k,t:kabelpress(k,t,t))
ex('Alternating cable shoulder press',SK,34,r=[2.6,.2,2.6,.2],th=.5)(lambda k,t:kabelpress(k,*to(t)))
@ex('Front cable raise',dict(fdelt=1,sdelt=.35,bryst=.3),52,r=OPP,th=.9)
def _(k,t):
    p=k.tower(.28,1.15,.16,face=(0,-1,0),lift=.02+.40*t);d,T,I=retn(1,2+89*t,0);g=S_([0,.02,.935],3,1)+A3(.045,0,.02*t)+d*.57;dhand(k,g,I,p)
    return dict(pelvis=[0,.02,.935],pitch=3,hands=dict(L=grep(g,I,[.5,1,-.3]),R=hofte(-1)),feet=stand(.15))
BD=dict(bdelt=1,ovrerygg=.7,trapes=.4,triceps=.3)
@ex('Cable rear delt fly',BD,150,8,r=OPP,th=.9)
def _(k,t):
    H={}
    for n in 'LR':
        s=X(n);p=k.tower(-s*.85,-1.15,1.52,face=(s*.55,1,0),lift=.02+.40*t);u=math.radians(-10+98*t);g=A3(s*.205,-.02,1.43+s*.03*(1-t))+A3(s*math.sin(u),-math.cos(u),0)*.55;dhand(k,g,[0,0,1],p);H[n]=grep(g,[0,0,1],[s*1,.55,-.35])
    return kropp(H,.17)
@ex('Face pull',dict(bdelt=1,ovrerygg=.8,trapes=.5,biceps=.3),140,8,r=OPP,th=.9)
def _(k,t):
    p=k.tower(0,-1.35,1.62,lift=.02+.30*t);L=mix([.05,-.50,1.51],[.33,-.05,1.63],t);R=L*[-1,1,1];m=(L+R)/2+A3(0,-.20-.04*t,0);k.cable(p,m);k.ball(m,.02,'s');k.rope(m,L,R);d={'L':nrm(L-m),'R':nrm(R-m)}
    return dict(pelvis=[0,.05,.93],pitch=-3,hands={s:grep(L if s=='L' else R,d[s],[X(s)*1,.15,.15*t],[X(s)*.1,-.3+.3*t,t+.05]) for s in 'LR'},feet={'L':dict(at=[.15,-.16,.075]),'R':dict(at=[-.16,.24,.075],toe=[-.35,-1,0])})
@ex('Cable rope rear-delt row',dict(bdelt=1,ovrerygg=.8,biceps=.4,lats=.3),128,9,r=OPP,th=.9)
def _(k,t):
    k.box([0,.10,.31],(.36,.95,.08),mat='p',bev=.025);k.box([0,-.20,.13],(.08,1.9,.06));k.box([0,.40,.14],(.07,.07,.27));k.box([0,-.25,.20],(.07,.07,.16));k.box([0,.40,.02],(.5,.07,.04))
    for e in(-1,1): k.box([e*.15,-.872,.38],(.20,.03,.30),rot([1,0,0],12),mat='r')
    p=k.tower(0,-1.45,.80,lift=.02+.40*t);L=mix([.05,-.52,.87],[.25,-.13,.99],t);R=L*[-1,1,1];m=(L+R)/2+A3(0,-.20-.04*t,-.02);k.cable(p,m);k.ball(m,.02,'s');k.rope(m,L,R);d={'L':nrm(L-m),'R':nrm(R-m)}
    return dict(pelvis=[0,.03,.45],pitch=-2,hands={s:grep(L if s=='L' else R,d[s],[X(s)*1,.3,.12*t],[X(s)*.1,-1,.15]) for s in 'LR'},feet=both(lambda s:dict(at=[s*.15,-.77,.36],toe=[s*.1,-.2,1],sole=[0,-1,-.2],pole=[s*.15,-.3,1])))
def rotkrop(s,g,ax): return kropp({('L' if s>0 else 'R'):grep(g,ax,[s*.15,1,-.2]),('R' if s>0 else 'L'):hofte(-s)})
def rotg(s,v): u=math.radians(v);return A3(s*.255,-.015,1.125)+A3(s*math.sin(u),-math.cos(u),0)*.335 # albuen låst mot siden; v>0 = utover
RU=dict(ovrerygg=1,bdelt=.6);RI=dict(fdelt=1,bryst=.6,lats=.5)
def rotasjon(k,t,s,v0,v1,strikk): # stativet står alltid på figurens høyre side (-x)
    g=rotg(s,v0+(v1-v0)*t)
    if strikk: stolpe(k,-.95,-.20,1.6);k.cyl([-.95,-.20,1.115],[-.95,-.20,1.145],.041,mat='a');strikkh(k,g,[0,0,1],A3(-.915,-.20,1.13))
    else: p=k.tower(-1.10,-.22,1.13,face=(1,0,0),lift=.02+.28*t);dhand(k,g,[0,0,1],p)
    return rotkrop(s,g,[0,0,1])
ex('External rotation with cable',RU,150,10,r=OPP,th=.9)(lambda k,t:rotasjon(k,t,1,-52,48,0))
ex('External rotation with band',RU,150,10,r=OPP,th=.9)(lambda k,t:rotasjon(k,t,1,-52,48,1))
ex('Cable internal rotation',RI,14,9,r=OPP,th=.9)(lambda k,t:rotasjon(k,t,-1,42,-52,0))
ex('Internal rotation with band',RI,14,9,r=OPP,th=.9)(lambda k,t:rotasjon(k,t,-1,42,-52,1))
@ex('External rotation',RU,158,24,r=OPP,th=.8)
def _(k,t): # sideliggende på benk, manual
    k.bench([-.08,0,.46],L=1.62,head=(-1,0,0));pel=A3(.08,.0,.672);B=lambda p:pel+rot([0,1,0],-85)@A3(*p);e=B([.235,-.02,.20]);u=math.radians(-34+92*t);g=e+A3(0,-math.cos(u),math.sin(u))*.335;k.dumbbell(g,[-1,0,0],L=.26,r=.055)
    return dict(pelvis=pel,roll=-85,neck=0,hands=dict(L=grep(g,[-1,0,0],[.25,1,-.15]),R=flat(B([-.19,-.03,1.0]),palm=[0,0,1],hand=[-1,-.15,0],pole=[0,-1,-.1])),feet=dict(L=dict(at=[.90,-.06,.645],toe=[.1,-1,0],sole=[1,0,0],pole=[0,-1,.1]),R=dict(at=[.92,.02,.53],toe=[.1,-1,0],sole=[1,0,0],pole=[0,-1,0])))
# ---------------- bakre skulder
def heng(p=74): return dict(pelvis=[0,.25,.85],pitch=p,spine=[-4],neck=-22),lambda s:S_([0,.25,.85],p-3,s) # foroverbøyd
@ex('Rear delt fly',BD,38,12,r=OPP,th=.9)
def _(k,t):
    P,Sk=heng();H={}
    for n in 'LR': s=X(n);u=math.radians(-6+88*t);g=Sk(s)+A3(s*math.sin(u)*.555,-.07,-math.cos(u)*.555);ax=[-s*.2,-1,0];k.dumbbell(g,ax);H[n]=grep(g,ax,[s*.3,1,.35])
    return dict(P,hands=H,feet=stand(.15))
@ex('Bent over low-pulley side lateral',BD,30,12,r=OPP,th=.9)
def _(k,t):
    P,Sk=heng(70);p=k.tower(-1.10,-.22,.14,face=(1,0,0),lift=.02+.42*t);u=math.radians(-16+98*t);g=Sk(1)+A3(math.sin(u)*.555,-.06,-math.cos(u)*.555);ax=[-.15,-1,0];dhand(k,g,ax,p)
    return dict(P,hands=dict(L=grep(g,ax,[.3,1,.35]),R=flat([-.15,-.10,.60],palm=[.1,1,-.5],hand=[.05,-.35,-1],pole=[-1,-.1,.2])),feet=stand(.17))
@ex('Barbell rear delt row',dict(bdelt=1,ovrerygg=.8,lats=.4,biceps=.4),44,10,r=OPP,th=.9)
def _(k,t):
    P,Sk=heng(70);S=Sk(1);c=mix([0,S[1]-.02,S[2]-.52],[0,S[1]-.02,S[2]-.235],t);k.barbell(c,plates=(.17,));return dict(P,hands=both(lambda s:grep([s*.44,c[1],c[2]],[-s,0,0],[s*1,.12,.25*t+.05])),feet=stand(.16))
def skraa(k,c,ang,L): # smal benk for mageleie; c = nederste kant av puta (hofta), hodet mot -y
    u=math.radians(ang);b=A3(0,-math.cos(u),math.sin(u));n=A3(0,math.sin(u),math.cos(u));c=A3(*c);R=np.stack([A3(1,0,0),b,np.cross(A3(1,0,0),b)],1);k.box(c+b*L/2-n*.04,(.28,L,.08),R,'p',.025)
    for f in(.18,.82): q=c+b*L*f-n*.08;k.box([0,q[1],q[2]/2],(.06,.06,q[2]));k.box([0,q[1],.022],(.46,.07,.045))
    k.box([0,(c+b*L*.5)[1],.06],(.06,L*.66*math.cos(u),.05));return b,n
def mage_benk(k,t,en):
    kz=.60;skraa(k,[0,.10,kz],6,.72);pel=A3(0,.10,kz+.178);p=84;H={}
    for s in((1,) if en else(1,-1)): S=S_(pel,p,s);u=math.radians(2+82*t);g=S+A3(s*math.sin(u)*.555,-.03,-math.cos(u)*.555);ax=[-s*.1,-1,0];k.dumbbell(g,ax);H['L' if s>0 else 'R']=grep(g,ax,[s*.3,1,.35])
    if en: H['R']=flat([-.135,-.44,kz-.03],palm=[1,0,.0],hand=[0,-.6,-.8],pole=[-1,.5,-.1])
    return dict(pelvis=pel,pitch=p,neck=-14,hands=H,feet=both(lambda s:dict(at=[s*.12,.68,.19],toe=[0,-.35,-1],sole=[0,1,-.35],ball=45,pole=[0,-.6,-1])))
ex('Dumbbell lying rear lateral raise',BD,40,14,r=OPP,th=.9)(lambda k,t:mage_benk(k,t,0))
ex('Dumbbell lying one-arm rear lateral raise',BD,40,14,r=OPP,th=.9)(lambda k,t:mage_benk(k,t,1))
@ex('Anti-gravity press',dict(fdelt=1,ovrerygg=.6,trapes=.6,triceps=.6),66,9,r=OPP,th=.9)
def _(k,t):
    a=38;b,n=skraa(k,[0,.12,.50],a,.50);pel=A3(0,.12,.50)+b*.06+n*.15;p=90-a;B=lambda q:lok(pel,p,q);c=mix(B([0,-.23,.545]),B([0,-.05,1.11]),t);k.barbell(c,L=1.7,plates=(.13,))
    return dict(pelvis=pel,pitch=p,neck=-16,hands=both(lambda s:grep([s*.27,c[1],c[2]],[-s,0,0],B([s*.7,-.7,-.6])-pel)),feet=both(lambda s:dict(at=[s*.15,.70,.155],toe=[s*.05,-.8,-.55],sole=[0,.55,-.8],ball=30,pole=[0,-1,-.4])))
@ex('Reverse pec deck',BD,148,10,r=OPP,th=.9)
def _(k,t):
    k.sete([0,.0,.46]);k.box([0,-.225,.93],(.26,.08,.52),rot([1,0,0],4),'p',.025);k.box([0,-.52,.80],(.09,.09,1.60));k.box([0,-.40,.93],(.06,.26,.06));k.box([0,-.28,1.60],(.09,.56,.08));k.box([0,-.02,1.60],(.46,.10,.08));k.box([0,-.30,.03],(.08,.9,.05));H={}
    for n in 'LR':
        s=X(n);u=math.radians(-6+94*t);r=A3(s*math.sin(u),-math.cos(u),0);P=A3(s*.20,-.02,1.52);g=A3(s*.20,-.02,1.02)+r*.555;q=P+r*.60;j=A3(q[0],q[1],1.13);k.ball(P,.04,'s');k.cyl(P,[P[0],P[1],1.60],.03,mat='s');k.cyl(P,q,.022,mat='r');k.ball(q,.024,'r');k.cyl(q,j,.02,mat='r');k.cyl(j,g+A3(0,0,.07),.016,mat='r');k.cyl(g+A3(0,0,.075),g-A3(0,0,.075),.017,mat='g');H[n]=grep(g,[0,0,1],[s*1,.55,-.3])
    k.stabel(0,-.80,lift=.26*t,h=1.60,face=(0,1,0))
    return dict(pelvis=[0,-.01,.56],pitch=4,neck=0,hands=H,feet=both(lambda s:dict(at=[s*.27,-.30,.075],toe=[s*.4,-1,0],pole=[s*.6,-1,.4])))
@ex('Back fly (with bands)',BD,150,8,r=OPP,th=.9)
def _(k,t):
    stolpe(k,0,-1.25,1.9);k.cyl([0,-1.25,1.40],[0,-1.25,1.44],.042,mat='a');H={}
    for n in 'LR': s=X(n);u=math.radians(-4+92*t);g=A3(s*.205,-.02,1.42)+A3(s*math.sin(u),-math.cos(u),0)*.555;strikkh(k,g,[0,0,1],[s*.04,-1.25,1.42]);H[n]=grep(g,[0,0,1],[s*1,.55,-.35])
    return kropp(H,.16)
@ex('Band pull apart',dict(bdelt=1,ovrerygg=.8,trapes=.5),24,10,r=OPP,th=.9)
def _(k,t):
    H={};G={}
    for n in 'LR': s=X(n);u=math.radians(-3+88*t);G[n]=A3(s*.205,-.02,1.42)+A3(s*math.sin(u),-math.cos(u),0)*.555;H[n]=grep(G[n],[-s*(.35+.65*(1-t)),-.93*t,0],[s*1,.4,-.4])
    m=A3(0,min(-.215,G['L'][1]),1.40)
    for n in 'LR': s=X(n);a=G[n];b=A3(s*.17,m[1],1.40);k.band(a,b,.011);k.ball(b,.011,'a');k.band(b,m,.011);v=nrm(H[n]['axis']);k.band(a,a-v*.12,.011)
    k.ball(m,.011,'a');return kropp(H,.16)
# ---------------- ligg/sitt
@ex('Barbell incline shoulder raise',dict(fdelt=1,bryst=.5,trapes=.3),62,10,r=[1.0,.4,1.3,.3],th=1)
def _(k,t):
    pel,p=sittbenk(k,45);S=S_(pel,p,1);c=A3(0,S[1]-.05-.03*t,S[2]+.60+.085*t);k.barbell(c)
    return dict(pelvis=pel,pitch=p,neck=6+3*t,hands=both(lambda s:grep([s*.25,c[1],c[2]],[-s,0,0],[s*1,-.3,-.6],prot=-16+42*t,shrug=8*t)),feet=SITF)
@ex('Front incline dumbbell raise',dict(fdelt=1,sdelt=.35,bryst=.3),64,9,r=OPP,th=.9)
def _(k,t):
    pel,p=sittbenk(k,52,.50);H={}
    for n in 'LR': s=X(n);d,T,I=retn(s,68+38*t,4);g=S_(pel,p,s)+A3(s*(.05-.02*t),0,.02*t)+d*.56;k.dumbbell(g,I,L=.28,r=.055);H[n]=grep(g,I,[s*.5,1,-.3])
    return dict(pelvis=pel,pitch=p,neck=8,hands=H,feet=SITF)
# ---------------- kettlebell
def krack(k,s,u,pel,p=1): return kbk(k,s,u,[0,.5,1],[RACK(pel,p),MIDT(pel,p),TOPPKB(pel,p)]) # u=0 rack, 1 strak arm over hodet
KBM=dict(fdelt=1,sdelt=.7,triceps=.6,trapes=.3)
@ex('Alternating kettlebell press',KBM,30,r=[2.6,.2,2.6,.2],th=.5)
def _(k,t):
    uL,uR=to(t);return kropp(dict(L=krack(k,1,uL,[0,.02,.935]),R=krack(k,-1,uR,[0,.02,.935])),.16)
@ex('Kettlebell Arnold press',KBM,28,r=[1.2,.3,1.6,.2],th=.1)
def _(k,t):
    h=kbk(k,1,t,[0,.5,1],[((.155,-.27,1.42),(1,.1,0),(0,-.15,1),112,(.35,-.5,-1)),((.31,-.15,1.69),(-.1,1,0),(0,-.05,1),115,(1,-.3,-.7)),TOPPKB(ST,1)]);return kropp(dict(L=h,R=hofte(-1)),.17)
KBB=dict(fdelt=1,sdelt=.7,triceps=.6,forside=.6,sete=.4)
def kb2(k,d,u,w): P=dyp(d);return dict(P,hands=dict(L=krack(k,1,u,P['pelvis'],P['pitch']),R=krack(k,-1,u,P['pelvis'],P['pitch'])),feet=stand(w))
ex('Double kettlebell push press',KBB,34,r=[1.4,.35,1.6,.3],th=.25)(lambda k,t:kb2(k,fase(t,[0,.25,.5,1],[0,1,0,0]),fase(t,[0,.25,.5,1],[0,0,.38,1]),.17))
# dypp - driv - fang med strake armer i ny knebøy - reis deg
ex('Double kettlebell jerk',KBB,34,r=[1.9,.35,1.7,.3],th=.75)(lambda k,t:kb2(k,fase(t,[0,.25,.5,.75,1],[0,1,0,1.7,0]),fase(t,[0,.25,.5,.75,1],[0,0,.42,1,1]),.18))
@ex('Double kettlebell snatch',dict(fdelt=1,sdelt=.6,sete=.8,bakside=.7,trapes=.6),44,8,r=[1.8,.35,1.9,.25],th=.125)
def _(k,t):
    Q=lambda q:(mix(ST,[0,.30,.74],q),1+57*q);pel,p=Q(fase(t,[0,.25,.5,1],[1,.55,0,0]));q=(p-1)/57
    R=[hang(*Q(1),-18,.115,.575,(-.35,-1,0)),hang(*Q(.55),10,.14,.575,(-.35,-1,0)),((.22,-.43,1.14),(-.8,-.6,0),(0,-.75,-.6),25,(.8,.5,0)),((.27,-.36,1.60),(-.8,.5,.1),(.02,-.45,.9),75,(.9,-.1,-.4)),TOPPKB(ST,1)]
    for i in(0,1): h=R[i];R[i]=(h[0]+nrm(h[2])*.032,*h[1:]) # helt strake armer mellom beina
    return dict(pelvis=pel,pitch=p,neck=-20*q,hands=dict(L=kbk(k,1,t,[0,.25,.5,.75,1],R,r=.08),R=kbk(k,-1,t,[0,.25,.5,.75,1],R,r=.08)),feet=knaer(.27,.35))
@ex('Kettlebell halo',dict(sdelt=1,fdelt=.6,triceps=.5,trapes=.5,ovrerygg=.4),24,9,r=[2.8,.1,2.8,.1],th=.25)
def _(k,t):
    a=2*math.pi*t;c_,s_=math.cos(a),math.sin(a);b=(1-c_)/2;c=A3(.25*s_,-c_*(.33 if c_>0 else .17)-.02,1.39+.17*b+.28*s_*s_);v=math.radians(135*b);dn=A3(0,math.sin(v),math.cos(v));k.kettlebell(c,down=dn,ax=[1,0,0],r=.08)
    return dict(STA,neck=4,hands=both(lambda s:grep(c+A3(s*.068,0,0)+dn*.045,dn,mix([s*.9,-.6,-.7],[s*.9,-.8,.6],b))),feet=stand(.17))
# ---------------- resten
@ex('Battling ropes',dict(fdelt=1,sdelt=.6,underarm=.6,mage=.4,bryst=.3),56,9,r=[.32,.02,.32,.02],th=0)
def _(k,t):
    w=math.cos(math.pi*t);k.cyl([-.10,-2.35,.05],[.10,-2.35,.05],.05,mat='r');k.box([0,-2.35,.02],(.34,.26,.04));H={}
    for n in 'LR':
        s=X(n);z=.93+.20*s*w;g=A3(s*.21,-.42,z);P=[g+A3(0,.09,.015)]
        for i in range(29): u=i/28;P.append(A3(s*(.21*(1-u)+.06*u),-.42-1.93*u,max(.03,z*(1-u)**2.2+.03+.22*math.sin(u*1.9*2*math.pi+(0 if s>0 else math.pi)-math.pi*t)*(1-u)**.8*min(1,5*u))))
        k.tube(P,.021);H[n]=grep(g,[0,-1,-.1],[s*.8,.8,-.4])
    return dict(pelvis=[0,.22,.72+.012*w*w],pitch=26,spine=[4,0,5*w],neck=-16,hands=H,feet=stand(.24,0,.4))
@ex('Car drivers',dict(fdelt=1,sdelt=.5,underarm=.6,bryst=.3),22,8,r=[1.1,.1,1.1,.1],th=0)
def _(k,t):
    R=rot([0,1,0],72*math.cos(math.pi*t));c=A3(0,-.50,1.36);k.plate(c,[0,1,0],.19,.035);H={}
    for e in((1,0,1),(-1,0,1),(0,0,-1)): k.ball(c+R@nrm(A3(*e))*.115+A3(0,-.018,0),.022,'s')
    for n in 'LR': s=X(n);H[n]=grep(c+R@A3(s*.192,0,0),R@A3(0,0,1),[s*1,.4,-.6])
    return kropp(H,.16)
@ex('Clean and press',dict(fdelt=1,forside=.6,sete=.6,trapes=.6,triceps=.6),46,8,r=[2.4,.35,2.4,.3],th=0)
def _(k,t):
    T=[0,.125,.25,.375,.5,.625,.75,.875,1];I=T[:7]+[1]
    pel=fase(t,I,[[0,.30,.56],[0,.28,.72],[0,.05,.93],[0,.03,.935],[0,.05,.88],[0,.08,.82],[0,.02,.935],[0,.02,.935]]);p=fase(t,I,[50,46,6,0,2,3,-3,0]);c=fase(t,T,[[0,-.13,.225],[0,-.12,.55],[0,-.145,.84],[0,-.24,1.10],[0,-.30,1.27],[0,-.19,1.36],[0,-.17,1.475],[0,-.215,1.76],[0,0,2.065]]);k.barbell(c)
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-.38*p,hands=both(lambda s:grep([s*.29,c[1],c[2]],[-s,0,0],fase(t,I,[[s*.7,.5,0],[s*.7,.5,0],[s*1,.5,.1],[s*1,.4,.1],[s*1,.35,-.35],[s*.8,-.4,-.8],[s*.7,-.6,-.9],[s*.7,-.6,-.9]]),fase(t,I,[[0,-.1,-1],[0,-.1,-1],[0,-.2,-1],[0,-.65,-.75],[0,-1,.12],[0,-.5,.87],[0,-.1,1],[0,0,1]]),hw=.85)),feet=knaer(.16,.25))
@ex('Circus bell',dict(fdelt=1,triceps=.7,sdelt=.6,sete=.5,trapes=.4),40,8,r=[2.6,.35,2.6,.3],th=1)
def _(k,t): # stor strongmanmanual: gulv -> skulder med to hender -> én arm over hodet
    T=[0,.25,.5,.625,.75,1];pel=fase(t,T,[[0,.29,.54],[0,.20,.78],[0,.02,.935],[0,.07,.80],[0,.02,.935],[0,.02,.935]]);p=fase(t,T,[60,30,-3,2,0,0]);g=fase(t,T,[[.03,-.20,.14],[.05,-.42,.80],[.21,-.29,1.55],[.21,-.27,1.44],[.27,-.16,1.66],[.20,0,2.05]]);u=math.radians(fase(t,[0,.25,.5,1],[0,60,165,180]));ax=A3(0,-math.cos(u),math.sin(u))
    k.cyl(g-ax*.10,g+ax*.10,.026)
    for e in(-1,1): k.cyl(g+ax*e*.095,g+ax*e*.12,.09,.125,mat='g');k.cyl(g+ax*e*.12,g+ax*e*.23,.125,mat='g');k.cyl(g+ax*e*.225,g+ax*e*.236,.075,mat='a')
    R=fase(t,[0,.25,.5,.625,.75,1],[g-A3(.04,0,0),g-A3(.05,0,0),[.10,-.36,1.49],[-.08,-.42,1.37],[-.32,-.36,1.18],[-.66,-.14,1.28]]);v=math.radians(fase(t,[0,.25,.5,1],[0,60,165,80]));aR=A3(0,-math.cos(v),math.sin(v))
    return dict(pelvis=pel,pitch=p,spine=[max(0,p)*.15],neck=-.3*p,hands=dict(L=grep(g,ax,fase(t,T,[[1,.4,0],[1,.3,0],[.7,-.6,-.8],[.7,-.6,-.8],[.8,-.5,-.9],[.8,-.5,-.9]])),R=grep(R,aR,[-1,.4,-.3],curl=fase(t,T,[1,1,.75,.6,.5,.3]))),feet=knaer(.21,.35))
@ex('Handstand push-up',dict(fdelt=1,triceps=.8,sdelt=.6,trapes=.5),128,9,r=[1.6,.25,1.1,.3],th=0)
def _(k,t):
    k.box([0,-.315,1.10],(1.1,.08,2.20),mat='r');k.box([0,.10,.012],(1.1,.85,.024),mat='p',bev=.006);z=mix(1.135,.85,t);pel=A3(0,-.085,z)
    return dict(pelvis=pel,pitch=184,neck=-14-8*t,spine=[-3],hands=both(lambda s:flat([s*.29,-.03,.045],hand=[s*.15,-1,0],pole=[s*.8,1,.1])),feet=both(lambda s:dict(at=[s*.08,-.195,z+.85],toe=[0,.45,1],sole=[0,-1,.45],pole=[0,1,0])))
