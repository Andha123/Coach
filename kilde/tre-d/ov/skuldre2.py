"""Skuldre, del 2 (53 øvelser). «axis» peker alltid mot tommelen."""
from lib import *
SK=dict(fdelt=1,sdelt=.6,triceps=.6)
def keys(t,T,V): V=np.array(V,float);return np.array([np.interp(t,T,V[:,i]) for i in range(V.shape[1])])
def orto(a,d): d=nrm(d);a=np.array(a,float);return nrm(a-d*(a@d))
def dors(s,ax,f): return nrm(np.cross(orto(ax,f),nrm(f)))*s # retning ut fra håndbaken
def sk(s,pel=(0,.02,.935),p=0): return lok(pel,p,[s*.205,-.02,.455])
def fot(w=.16,y=0,out=.22,pole=.45): return both(lambda s:dict(at=[s*w,y,.075],toe=[s*out,-1,0],pole=[s*pole,-1,0]))
def hofte(s,pel=(0,.02,.935),p=0): return dict(at=lok(pel,p,[s*.185,-.02,.085]).tolist(),palm=[-s,.1,-.1],hand=[-s*.1,-1,-.35],pole=[s,.45,0],curl=.25)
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
def OPP(pel,p=0): return (strak(1,A3(.21,pel[1]-.02,pel[2]+.45*math.cos(math.radians(p))),(0,0,1),(-1,.1,0),pel,p),(-1,.1,0),(0,0,1),115,(1,-.3,0))
ST=(0,.02,.935)
def dbl(k,s,pos,ax,pole,f=None,**q): k.dumbbell(pos,ax,**{a:q.pop(a) for a in('L','r') if a in q});return grep(pos,ax,pole,f,**q)

# ================= KETTLEBELL =================
@ex('Kettlebell halo with overhead extension',dict(fdelt=1,sdelt=.7,triceps=.7,mage=.35,trapes=.35),38,8,[2.6,.3,2.6,.3],.0)
def _(k,t):
    v=keys(t,[0,.25,.5,1],[[0,-.30,1.36, 0,0,1, 1,0,0],[.165,-.14,1.66, .75,-.3,.45, .55,.8,0],[.0,.17,1.71, .0,.75,-.65, 1,.0,0],[0,-.02,1.975, 0,.25,1, 1,0,0]])
    if t>.5: a=math.radians(np.interp(t,[.5,1],[-41,76]));v[3:6]=[0,math.cos(a),math.sin(a)];v[1]+=.05*math.sin((t-.5)*2*math.pi)
    c,d=v[:3],nrm(v[3:6]);ax=orto(v[6:9],d);k.kettlebell(c,down=d,ax=ax,r=.085)
    return dict(pelvis=ST,pitch=0,neck=0,hands=both(lambda s:grep(c+ax*s*.066+d*.045,d,[s*.9,-.5,-.6+min(1,t*2)],None)),feet=fot())
@ex('Kettlebell pirate ships',dict(fdelt=1,sdelt=.5,skraa=.6,mage=.4,trapes=.3),18,8,[1.05,.12,1.05,.12],0)
def _(k,t):
    q=math.sin(math.pi/2*(1-2*t));u=abs(q);I=lambda V:float(np.interp(u,[0,.2,.38,.56,.71,.83,.92,1],V));sg=1 if q>0 else -1;a=math.radians(104*q);y=sg*I([0,9,16,20,21.5,25,24,22]);tw=sg*I([0,15,26,31,34,40,41,42]);c=A3(I([.03,.03,.03,.04,.05,.09,.12,.13])*math.sin(a),-.02,1.40);d=nrm(A3(math.sin(a),-.42-.2*abs(math.cos(a)),-math.cos(a)));g=c+d*I([.645,.615,.58,.62,.625,.595,.575,.565]) # armene nesten strake hele veien
    ax=orto([math.cos(a),0,math.sin(a)],d);k.kettlebell(g,down=d,ax=ax)
    return dict(pelvis=[.05*q,.02,.90],yaw=y,pitch=3,spine=[2,0,tw],neck=[0,10*q],hands=both(lambda s:grep(g+ax*s*.036,-s*ax,[s*.6,.3,-.7])),feet=both(lambda s:dict(at=[s*.36,0,.075],toe=[s*.4+.25*q,-1,0],pole=[s*.6,-1,0])))
@ex('Kettlebell seated press',dict(fdelt=1,sdelt=.6,triceps=.6,mage=.4),38,9,[1.0,.3,1.5,.25],.8)
def _(k,t):
    k.mat_((0,-.25),(1.3,1.7));pel=(0,.18,.125)
    return dict(pelvis=pel,pitch=0,neck=0,hands={'L':to(k,1,t,pel),'R':flat([-.25,-.17,.235],(0,.1,-1),(-.3,-1,-.1),(-1,.4,0))},feet=both(lambda s:dict(at=[s*.42,-.60,.075],toe=[s*.25,-.25,1],sole=[s*.3,-1,-.2],pole=[s*.3,0,1])))
def to(k,s,t,pel=ST,p=0): return kbk(k,s,t,[0,.5,1],[RACK(pel,p),MIDT(pel,p),OPP(pel,p)])
@ex('Kettlebell seesaw press',dict(fdelt=1,sdelt=.7,triceps=.6,skraa=.3),24,7,[1.3,.2,1.3,.2],0)
def _(k,t): return dict(pelvis=ST,pitch=-1,spine=[0,-5*(1-2*t)],neck=0,hands={'L':to(k,1,1-t),'R':to(k,-1,t)},feet=fot(.17))
@ex('Two-arm kettlebell military press',SK,30,7,[1.1,.3,1.6,.25],.6)
def _(k,t): return dict(pelvis=ST,pitch=-3+4*t,neck=0,hands=dict(L=to(k,1,t),R=to(k,-1,t)),feet=fot(.15))
@ex('Kettlebell thruster',dict(fdelt=1,forside=.8,sete=.6,triceps=.5),40,7,[1.1,.25,1.5,.2],0)
def _(k,t):
    q=1-min(1,t/.7);pel=mix(ST,[0,.24,.47],q);p=24*q;u=max(0,(t-.35)/.65)
    return dict(pelvis=pel,pitch=p,spine=[2*q],neck=-20*q,hands=dict(L=to(k,1,u,pel,p),R=to(k,-1,u,pel,p)),feet=fot(.21,0,.42,.55))
def tgu(k,t,squat):
    k.mat_((-.05,-.1),(1.1,2.1));T=[0,.25,.5,.75,1];K=lambda V:keys(t,T,V)
    if squat:
        P=[[0,.05,.125,-90,0],[0,.05,.125,-30,0],[-.05,.05,.30,2,-44],[0,-.12,.40,27,0],[0,-.40,.935,0,0]];RF=[[-.2,-.80,.085],[-.2,-.80,.085],[-.24,-.50,.09],[-.21,-.41,.075],[-.17,-.41,.075]]
        RT=[[-.2,-.2,1],[-.2,-.2,1],[-.4,-1,.0],[-.4,-1,0],[-.3,-1,0]];RS=[[0,-1,-.2],[0,-1,-.2],[0,0,-1],[0,0,-1],[0,0,-1]];RP=[[-.2,0,1],[-.2,0,1],[-.6,-.6,.6],[-.6,-1,.3],[-.4,-1,0]];RB=[0]*5;H4=[-.50,-.30,.55]
    else:
        P=[[0,.05,.125,-90,0],[0,.05,.125,-30,0],[-.05,.06,.32,2,-44],[0,.0,.515,3,0],[0,-.40,.935,0,0]];RF=[[-.2,-.80,.085],[-.2,-.80,.085],[-.22,.20,.135],[-.12,.42,.17],[-.17,-.41,.075]]
        RT=[[-.2,-.2,1],[-.2,-.2,1],[-.8,.1,-.4],[0,-.3,-1],[-.3,-1,0]];RS=[[0,-1,-.2],[0,-1,-.2],[.2,1,-.2],[0,1,-.2],[0,0,-1]];RP=[[-.2,0,1],[-.2,0,1],[-.9,-.8,-.2],[0,-1,-.6],[-.4,-1,0]];RB=[0,0,15,42,0];H4=[-.50,.0,.75]
    x,y,z,p,ro=K(P);RFt=K(RF)
    if not squat: z+=.045*math.sin(math.pi*min(1,max(0,(t-.5)/.25)));RFt[2]+=.045*math.sin(math.pi*min(1,max(0,(t-.5)/.5))) # foten går klar av gulvet
    pel=[x,y,z];B_=rot([0,1,0],ro)@rot([1,0,0],p);S=A3(*pel)+B_@A3(.205,-.02,.455);G=strak(1,S,(0,0,1),(-1,0,0),pel,p,ro)
    h=kb(k,1,G,(-1,0,0),(0,0,1),115,(1,-.2,0),r=.09)
    H=K([[-.50,.14,.05],[-.45,.35,.05],[-.60,.34,.05],H4,[-.36,-.40,.86]]);hd=K([[-.3,-1,0],[-.6,.8,0],[-.6,.8,0],[-.5,-.4,-.7],[-.1,-.1,-1]]);pm=K([[0,0,-1],[0,0,-1],[0,0,-1],[.4,0,-.9],[1,0,-.1]])
    return dict(pelvis=pel,pitch=p,roll=ro,spine=[np.interp(t,T,[0,4,0,0,0])],neck=np.interp(t,T,[-4,-12,-25,-20,-8]),hands=dict(L=h,R=flat(H,pm,hd,(-.7,.6,.2))),
        feet=dict(L=dict(at=[.2,-.41,.075],toe=[.25,-1,0],pole=[.25+.2*squat,-.7,1-.9*t]),R=dict(at=RFt,toe=K(RT),sole=K(RS),pole=K(RP),ball=np.interp(t,T,RB))))
ex('Kettlebell Turkish get-up (lunge style)',dict(fdelt=1,mage=.7,sete=.5,forside=.5,triceps=.4),55,9,[4.2,.4,4.2,.4],.75)(lambda k,t:tgu(k,t,0))
ex('Kettlebell Turkish get-up (squat style)',dict(fdelt=1,mage=.7,forside=.6,sete=.5,triceps=.4),55,9,[4.2,.4,4.2,.4],.75)(lambda k,t:tgu(k,t,1))

# --- støt, rykk, frivending ---
LOW=(0,.30,.66);LP=52;DIP=(0,.03,.80);H0=(0,.0,.94)
def enarm(k,t,T,B,A,fe=None,to_=False):
    """B: rader (pelvis3, pitch, tåhev), A: rader i kbk"""
    v=keys(t,T,B);pel=v[:3];p=v[3];th=v[4]
    F=fe(t) if fe else both(lambda s:dict(at=[s*(.25 if B[0][2]<.7 else .20),-.045*th,.075+.075*th],toe=[s*.3,-1,-.75*th],sole=[0,.75*th,-1],pole=[s*.5,-1,0],ball=36*th))
    H={'L':kbk(k,1,t,T,A)};H['R']=kbk(k,-1,t,T,A) if to_ else dict(at=lok(pel,p,[-.40,-.04,.03]).tolist(),pole=[-.5,1,.1])
    return dict(pelvis=pel,pitch=p,neck=-.45*p,hands=H,feet=F)
def hang(pel,p,ang,x=.05,L=.575,ax=(-1,0,0),phi=0): # hånda fra skulderen, ang = grader framover fra loddrett
    u=math.radians(ang);d=nrm(A3((x-.205)/.58,-math.sin(u),-math.cos(u)));g=strak(1,lok(pel,p,[.205,-.02,.455]),d,orto(ax,d),pel,p,v=168);return (g,ax,d*(0,1,1),phi,(.8,.5,.1)) # strak arm
def drag(pel,x=.17,z=.32): return (lok(pel,0,[x,-.27,z]),(-.5,.75,.4),(-.05,-.75,.45),75,(.9,.35,-.2))
M1=dict(fdelt=1,triceps=.6,forside=.55,sete=.55,trapes=.35)
def split(t):
    q=min(1,max(0,(t-.5)/.5));l=math.sin(math.pi*q)*.05
    return dict(L=dict(at=[.22-.05*q,.32*q,.075+.085*q+l],toe=[.12,-1,-.95*q],sole=[0,.95*q,-1],pole=[.2,-1,-.3*q],ball=44*q),R=dict(at=[-.22+.05*q,-.40*q,.075+l],toe=[-.12,-1,0],pole=[-.2,-1,.0]))
R0=RACK(ST);JB=[[*ST,0,0],[*DIP,0,0],[*H0,0,.7],[0,.05,.80,2,0],[*ST,0,0]];JA=[R0,RACK(DIP),MIDT(H0),OPP((0,.05,.80),2),OPP(ST)];JT=[0,.25,.45,.7,1]
ex('One-arm kettlebell clean and jerk',M1,40,7,[2.3,.35,2.3,.25],.5)(lambda k,t:enarm(k,t,[0,.25,.5,.75,1],[[*LOW,LP,0],[*H0,0,.4],[*ST,0,0],[*DIP,0,0],[*ST,0,0]],[hang(LOW,LP,-28),drag(H0),R0,RACK(DIP),OPP(ST)]))
ex('One-arm kettlebell jerk',M1,40,7,[1.5,.3,1.7,.25],.6)(lambda k,t:enarm(k,t,JT,JB,JA))
ex('Two-arm kettlebell jerk',M1,32,7,[1.5,.3,1.7,.25],.7)(lambda k,t:enarm(k,t,JT,JB,JA,to_=True))
ex('One-arm kettlebell push press',M1,40,7,[1.2,.3,1.6,.25],.25)(lambda k,t:enarm(k,t,[0,.25,.5,1],[[*ST,0,0],[*DIP,0,0],[0,0,.955,0,.6],[*ST,0,0]],[R0,RACK(DIP),MIDT((0,0,.955)),OPP(ST)]))
ex('One-arm kettlebell snatch',dict(fdelt=1,sete=.6,bakside=.55,trapes=.5,korsrygg=.4),48,7,[1.5,.35,1.6,.2],.0)(lambda k,t:enarm(k,t,[0,.35,.65,1],[[*LOW,LP,0],[*H0,-2,.3],[*H0,0,.4],[*ST,0,0]],
    [hang(LOW,LP,-28),(A3(.10,-.42,1.12),(-1,0,0),(0,-.75,-.6),25,(.8,.5,0)),(A3(.25,-.36,1.60),(-.8,.5,.1),(.02,-.45,.9),75,(.9,-.1,-.4)),OPP(ST)]))
ex('One-arm kettlebell split jerk',M1,55,7,[1.4,.45,1.6,.25],1)(lambda k,t:enarm(k,t,[0,.25,.5,1],[[*ST,0,0],[*DIP,0,0],[0,0,.94,0,0],[0,-.03,.76,0,0]],[R0,RACK(DIP),MIDT((0,0,.94)),OPP((0,-.03,.76))],split))
ex('One-arm kettlebell split snatch',dict(fdelt=1,forside=.6,sete=.6,trapes=.5,bakside=.4),55,7,[1.6,.45,1.8,.25],1)(lambda k,t:enarm(k,t,[0,.35,.6,1],[[0,.26,.60,46,0],[*H0,0,0],[0,0,.92,0,0],[0,-.03,.70,0,0]],
    [hang((0,.26,.60),46,2,.02),(A3(.18,-.30,1.16),(-1,.2,0),(0,-.35,-.9),10,(.9,.4,.3)),(A3(.25,-.36,1.58),(-.8,.5,.1),(.02,-.4,.9),75,(.9,-.1,-.4)),OPP((0,-.03,.70))],split))
ex('Two-arm kettlebell clean',dict(fdelt=1,trapes=.6,sete=.6,bakside=.5,biceps=.3),44,7,[1.2,.35,1.5,.2],1)(lambda k,t:enarm(k,t,[0,.5,1],[[*LOW,LP-4,0],[*H0,0,.45],[*ST,0,0]],
    [hang(LOW,LP-4,4,.145,.57,(-.3,-1,0)),(lok(H0,0,[.24,-.24,.27]),(-.25,.4,1),(0,-1,.35),75,(.8,.5,-.2)),R0],to_=True))
@ex('One-arm kettlebell military press to the side',dict(fdelt=1,sdelt=.8,triceps=.6,skraa=.3),14,7,[1.2,.3,1.6,.25],.5)
def _(k,t):
    h=kbk(k,1,t,[0,.5,1],[(A3(.20,-.18,1.37),(0,1,0),(-.03,-.2,1),112,(.6,.1,-1)),(A3(.47,-.08,1.66),(-.2,1,0),(.3,-.05,1),112,(1,-.1,-.7)),(strak(1,A3(.23,0,1.4),(.06,0,1),(-.9,.4,0)),(-.9,.4,0),(.05,0,1),115,(1,-.2,0))])
    return dict(pelvis=ST,pitch=0,spine=[0,-4*math.sin(math.pi*t)],neck=[-8*t,34],hands=dict(L=h,R=hofte(-1)),feet=fot(.17))
@ex('One-arm kettlebell para press',dict(fdelt=1,sdelt=.8,triceps=.6),20,7,[1.2,.3,1.6,.25],0)
def _(k,t):
    h=kbk(k,1,t,[0,.5,1],[(A3(.40,-.05,1.44),(-1,.05,0),(0,-.05,1),112,(1,-.05,-.7)),(A3(.40,-.04,1.70),(-1,.05,0),(0,0,1),114,(1,-.05,-.4)),(strak(1,A3(.22,0,1.4),(.02,0,1),(-1,.1,0)),(-1,.1,0),(0,0,1),115,(1,-.1,0))])
    return dict(pelvis=ST,pitch=0,neck=0,hands=dict(L=h,R=hofte(-1)),feet=fot(.17))

# ================= LANDMINE =================
def lmpkt(foot,R,z,x=0): return A3(x,foot[1]+math.sqrt(R*R-(z-foot[2])**2),z)
@ex('Landmine linear jammer',dict(fdelt=1,triceps=.6,forside=.6,sete=.5,bryst=.4),58,8,[.95,.25,1.5,.25],0)
def _(k,t):
    q=1-t;pel=mix([0,.03,.915],[0,.33,.66],q);p=mix(14,24,q);foot=A3(0,-2.02,.05);g=lmpkt(foot,2.1,mix(1.09,1.60,t))
    d=k.landmine(g,foot,forb=.02);n=nrm(np.cross(d,[1,0,0]));n=n if n[2]>0 else -n
    k.cyl(g+A3(-.21,0,0),g+A3(.21,0,0),.016);H={}
    for s in(1,-1): c=g+A3(s*.21,0,0)+n*.055;k.cyl(c-n*.07,c+n*.085,.016,mat='g');H['L' if s>0 else 'R']=grep(c+n*.01,n,[s*.6,.1,-1],[0,-.7,.6])
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-p*.7,hands=H,feet=fot(.24,.05,.35,.5))
@ex('Single-arm linear jammer',dict(fdelt=1,triceps=.6,forside=.5,sete=.5,bryst=.4),58,8,[.95,.25,1.5,.25],0)
def _(k,t):
    q=1-t;pel=mix([0,.0,.895],[0,.12,.80],q);p=mix(10,12,q);foot=A3(.14,-2.03,.05);g=lmpkt(foot,2.1,mix(1.19,1.63,t),.15+.05*q);d=k.landmine(g,foot)
    return dict(pelvis=pel,pitch=p,spine=[2,0,-12+24*t],neck=[-p*.6,8-14*t],hands=dict(L=grep(g+d*.02,orto([-.25,.2,1],d),[.7,.3,-1],[0,-.75,.55]),R=dict(at=lok(pel,p,[-.40,-.10+.12*t,.06]).tolist(),pole=[-.4,1,.1])),
        feet=dict(L=dict(at=[.20,.40,.075+.05*t],toe=[.2,-1,-.55*t],sole=[0,.55*t,-1],pole=[.3,-1,0],ball=28*t),R=dict(at=[-.20,-.25,.075],toe=[-.2,-1,0],pole=[-.3,-1,0])))

# ================= SIDEHEV-FAMILIEN =================
def sidehev(k,t,a0=10,a1=88,fr=.18,v=160,pel=ST,p=3,feet=None,sides=(1,-1),fri=None,tegn=None):
    H={}
    for s in(1,-1):
        if s not in sides: H['R']=fri;continue
        a=math.radians(mix(a0,a1,t));d=nrm(A3(s*math.sin(a),-fr,-math.cos(a)));ax=orto([0,-1,0],d);g=strak(s,sk(s,pel,p),d,ax,pel,p,v=v);(tegn or (lambda s,g,ax,d:k.dumbbell(g,ax)))(s,g,ax,d);H['L' if s>0 else 'R']=grep(g,ax,[s*.3,1,-.2],d)
    return dict(pelvis=pel,pitch=p,neck=0,hands=H,feet=feet or fot(.14))
@ex('Lateral raise (with bands)',dict(sdelt=1,fdelt=.35,trapes=.35),24,7,[1.1,.3,1.6,.25],.9)
def _(k,t):
    k.band([-.24,-.02,.012],[.24,-.02,.012])
    def T(s,g,ax,d): k.handle(g,ax);b=g+d*.055;k.cyl(g-ax*.06,b,.006,mat='a');k.cyl(g+ax*.06,b,.006,mat='a');k.band(b,[s*.24,-.02,.012])
    return sidehev(k,t,14,88,.14,tegn=T,feet=fot(.17))
ex('One-arm side lateral',dict(sdelt=1,fdelt=.3,trapes=.35),20,7,[1.0,.3,1.6,.25],.9)(lambda k,t:sidehev(k,t,sides=(1,),fri=hofte(-1,ST,3)))
ex('Power partials',dict(sdelt=1,fdelt=.4,trapes=.5),-28,7,[.8,.15,1.0,.1],.8)(lambda k,t:sidehev(k,t,16,78,.10,170,feet=fot(.20),tegn=lambda s,g,ax,d:k.dumbbell(g,ax,L=.36,r=.078)))
@ex('Seated side lateral raise',dict(sdelt=1,fdelt=.35,trapes=.3),32,8,[1.0,.3,1.6,.25],.9)
def _(k,t): k.bench([0,.42,.46]);return sidehev(k,t,14,88,.16,pel=(0,-.02,.565),p=2,feet=SIT((0,-.02,.565),.16))
@ex('Side lateral to front raise',dict(sdelt=1,fdelt=1,trapes=.35),30,8,[2.0,.25,2.0,.25],.5)
def _(k,t):
    H={};u=min(1,t*2);w=max(0,t*2-1)
    for s in(1,-1):
        a=math.radians(10+78*u);b=math.radians(10+76*w);d=nrm(A3(s*math.sin(a)*math.cos(b),-math.sin(a)*math.sin(b)-.03,-math.cos(a)));ax=orto([-s*math.sin(b),-math.cos(b),0],d);g=strak(s,sk(s),d,ax,p=1,v=160)
        H['L' if s>0 else 'R']=dbl(k,s,g,ax,[s*(.3+.5*w),1-.6*w,-.3-.4*w],d)
    return dict(pelvis=ST,pitch=1,hands=H,feet=fot(.14))
def fdir(a0,a1,t): a=math.radians(mix(a0,a1,t));return A3(0,-math.sin(a),-math.cos(a))
@ex('Standing dumbbell straight-arm front delt raise above head',dict(fdelt=1,sdelt=.5,trapes=.4),48,8,[1.4,.3,1.9,.25],.45)
def _(k,t):
    d=fdir(19,174,t);return dict(pelvis=ST,pitch=-1,hands=both(lambda s:dbl(k,s,strak(s,A3(s*.20,-.02,1.40),d,(-s,0,0),p=-1),[-s,0,0],[s,.25,0],d)),feet=fot(.15))
@ex('Standing front barbell raise over head',dict(fdelt=1,sdelt=.5,trapes=.4,bryst=.3),44,8,[1.4,.3,1.9,.25],.45)
def _(k,t):
    d=fdir(15,174,t);c=strak(1,A3(.16,-.02,1.40),d,(-1,0,0),p=-1)*[0,1,1];k.barbell(c,L=1.7,plates=(.13,));return dict(pelvis=ST,pitch=-1,hands=both(lambda s:grep([s*.16,c[1],c[2]],[-s,0,0],[s,.25,0],d)),feet=fot(.15))
@ex('Single dumbbell raise',dict(fdelt=1,sdelt=.35,bryst=.35,trapes=.3),42,8,[1.1,.3,1.6,.25],.9)
def _(k,t):
    d=fdir(20,100,t);c=strak(1,A3(.152,-.02,1.40),d,None,p=1,palm=(-1,0,0),v=158)*[0,1,1];k.dumbbell(c,[1,0,0],L=.30,r=.075)
    return dict(pelvis=ST,pitch=1,hands=both(lambda s:flat(c+A3(s*.152,0,0),[-s,0,0],d,[s,.3,-.3],curl=.45)),feet=fot(.27,0,.35))

# ================= LIGGENDE/SKRÅBENK =================
@ex('Lying one-arm lateral raise',dict(bdelt=1,sdelt=.6,ovrerygg=.5,trapes=.35),128,16,[1.1,.3,1.6,.25],.9)
def _(k,t):
    k.bench([0,-.28,.56],L=1.10);pel=(0,.20,.732);p=90;a=math.radians(mix(6,86,t));d=nrm(A3(math.sin(a),-.12,-math.cos(a)));g=strak(1,lok(pel,p,[.205,-.02,.455]),d,(0,-1,0),pel,p,v=mix(128,162,t))
    return dict(pelvis=pel,pitch=p,neck=[-12,0],hands=dict(L=dbl(k,1,g,orto([0,-1,0],d),[.8,.6,.6],d,L=.28,r=.058),R=flat([-.175,-.44,.51],[1,0,0],[0,-.6,-.8],[-1,.5,-.1])),
        feet=both(lambda s:dict(at=[s*.26,.86,.20],toe=[s*.1,-.45,-1],sole=[0,1,-.45],pole=[s*.5,-.5,-1],ball=44)))
def skraapute(k,c,b,n,L=.86): # skråpute uten sete, så beina kan stå på gulvet
    k.box(c+b*L/2-n*.04,(.30,L,.08),np.stack([A3(1,0,0),b,n],1),'p',.025);Q=[c+b*L*f-n*.08 for f in(.15,.80)]
    for q in Q: k.box([0,q[1],q[2]/2],(.06,.06,q[2]));k.box([0,q[1],.022],(.48,.07,.045))
    k.box([0,(Q[0]+Q[1])[1]/2,.07],(.06,Q[1][1]-Q[0][1],.05))
@ex('One-arm incline lateral raise',dict(sdelt=1,bdelt=.5,trapes=.35),-48,10,[1.1,.3,1.6,.25],.9)
def _(k,t):
    A=45;c=A3(0,.10,.46);u=math.radians(A);b=A3(0,math.cos(u),math.sin(u));n=A3(0,-math.sin(u),math.cos(u));skraapute(k,c,b,n);pel=c+b*.13+n*.24;f=A3(-1,0,0)
    a=math.radians(mix(-4,72,t));d=nrm(f*math.cos(a)+n*math.sin(a)-b*.35);g=strak(1,pel+b*.455+n*.205,d,b,pel,0,-(90-A),-90,v=155)
    return dict(pelvis=pel,yaw=-90,roll=-(90-A),pitch=0,neck=0,hands=dict(L=dbl(k,1,g,orto(b,d),[.2,-.5,-1],d),R=flat(pel+b*.14+f*.27-n*.03,[1,0,0],b*-.6+f*.35,f*1.0-n*.3+b*.2,curl=.2)),
        feet=dict(L=dict(at=[-.16,-.56,.075],toe=[-1,-.25,0],pole=[-1,-.3,.4]),R=dict(at=[.09,-.46,.075],toe=[-1,-.25,0],pole=[-1,-.3,.3])))
def prone(k,A=40,s0=.22,c=(0,.22,.44)): # på magen mot skråbenk, hodet mot -y
    c=A3(*c);k.bench(c,A,head=(0,-1,0));u=math.radians(A);b=A3(0,-math.cos(u),math.sin(u));n=A3(0,math.sin(u),math.cos(u));pel=c+b*s0+n*.17
    return pel,90-A,b,both(lambda s:dict(at=[s*.30,pel[1]+.60,.19],toe=[s*.1,-.45,-1],sole=[0,1,-.45],pole=[s*.45,-.6,-.6],ball=44))
@ex('Reverse fly with external rotation',dict(bdelt=1,ovrerygg=.7,trapes=.4,sdelt=.3),140,14,[1.2,.35,1.6,.25],.95)
def _(k,t):
    pel,p,b,F=prone(k);H={}
    for s in(1,-1):
        a=math.radians(mix(4,86,t));d=nrm(A3(s*math.sin(a),0,-math.cos(a))+b*.10*t);ax=orto(mix([-s*.9,-.45,0],[0,-.8,.6],t),d);g=strak(s,lok(pel,p,[s*.205,-.02,.455]),d,ax,pel,p,v=158);H['L' if s>0 else 'R']=dbl(k,s,g,ax,[s*.3,.8,.5],d,L=.28,r=.056)
    return dict(pelvis=pel,pitch=p,neck=-18,hands=H,feet=F)
@ex('Straight raise on incline bench',dict(fdelt=1,bdelt=.5,trapes=.6,ovrerygg=.4),60,10,[1.3,.3,1.7,.25],.9)
def _(k,t):
    pel,p,b,F=prone(k);d=fdir(2,118,t);c=strak(1,lok(pel,p,[.21,-.02,.455]),d,(-1,0,0),pel,p)*[0,1,1];k.barbell(c,L=1.7,plates=(.13,))
    return dict(pelvis=pel,pitch=p,neck=-22,hands=both(lambda s:grep([s*.21,c[1],c[2]],[-s,0,0],[s,.3,.4],d)),feet=F)

# ================= PRESS =================
SIT=lambda pel,w=.20:both(lambda s:dict(at=[s*w,pel[1]-.44,.075],toe=[s*.25,-1,0],pole=[s*.3,-1,.6]))
@ex('Seated barbell shoulder press',SK,42,8,[1.0,.3,1.5,.25],.6)
def _(k,t):
    k.bench([0,.105,.46],78);k.rack(.60,.40,1.75);pel=(0,.0,.565);c=mix([0,-.215,1.085],strak(1,(.30,-.0,1.02),(0,0,1),(-1,0,0),(0,0,.565),-12)*[0,1,1],t);c[1]-=.035*math.sin(math.pi*t);k.barbell(c)
    for e in(-1,1): k.box([e*.60,.33,1.25],(.05,.10,.04),mat='a')
    return dict(pelvis=pel,pitch=-12,spine=[2],neck=-4+6*t,hands=both(lambda s:grep([s*.30,c[1],c[2]],[-s,0,0],[s*1,-.35,-.9],[0,0,1])),feet=SIT(pel))
@ex('Seated cable shoulder press',SK,30,8,[1.0,.3,1.5,.25],.4)
def _(k,t):
    k.bench([0,.08,.46],80);pel=(0,-.03,.565);H={}
    for s in(1,-1):
        p=k.tower(s*.98,-.12,.22,h=1.6,face=(-s,0,0),lift=.02+.32*t);g=mix([s*.43,-.06,1.10],strak(s,(s*.16,-.02,1.0),(0,0,1),(-s,0,0),pel,-10),t)+A3(s*.05,0,0)*math.sin(math.pi*t);ax=A3(-s,0,0);k.handle(g,ax);b=g+A3(s*.085,-.03,-.055);k.cyl(g-ax*.06,b,.006,mat='g');k.cyl(g+ax*.06,b,.006,mat='g');k.cable(p,b);H['L' if s>0 else 'R']=grep(g,ax,[s,-.1,-.9],[0,0,1])
    return dict(pelvis=pel,pitch=-10,hands=H,feet=SIT(pel))
TOPP=strak(1,(.21,0,1.4),(0,0,1),(-1,0,0),p=-1);TOPN=strak(1,(.21,0,1.4),(0,0,1),(0,1,0),p=-1)
def skrap(k,s,u,lo,hi,ax0,pole,b=.05): # manual fra skulder til strak arm
    m=A3(s,1,1);return dbl(k,s,mix(lo,hi,u)*m+A3(s*b*math.sin(math.pi*u),0,0),A3(*ax0)*m,A3(*pole)*m,[0,0,1])
@ex('Standing alternating dumbbell press',SK,28,7,[1.7,.2,1.7,.2],0)
def _(k,t):
    f=lambda s,u:skrap(k,s,u,(.39,-.09,1.50),TOPP,(-1,0,0),(1,-.15,-.9));return dict(pelvis=ST,pitch=-1,hands=dict(L=f(1,max(0,1-2*t)),R=f(-1,max(0,2*t-1))),feet=fot(.16))
@ex('See-saw press (alternating side press)',dict(fdelt=1,sdelt=.8,triceps=.6,skraa=.45),16,7,[1.5,.2,1.5,.2],0)
def _(k,t):
    q=1-2*t
    def f(s,u): g=mix([.23,-.22,1.40],[.30,0,2.045],u)*A3(s,1,1)+A3(s*.10*math.sin(math.pi*u)-q*.09,0,-.02*(1-u));w=math.radians(180*(1-u));return dbl(k,s,g,A3(-s*math.cos(w),math.sin(w),0),[s,-.2-.3*(1-u),-.9],[0,0,1])
    return dict(pelvis=[.035*q,.02,.935],pitch=-1,spine=[0,-13*q],neck=0,hands=dict(L=f(1,1-t),R=f(-1,t)),feet=fot(.19))
@ex('Standing palms-in dumbbell press',SK,42,7,[1.0,.3,1.5,.25],.5)
def _(k,t): return dict(pelvis=ST,pitch=-1,hands=both(lambda s:skrap(k,s,t,(.28,-.22,1.46),TOPN,(0,1,0),(.6,-.5,-.9),0)),feet=fot(.16))
@ex('Standing palm-in one-arm dumbbell press',SK,30,8,[1.0,.3,1.5,.25],.4)
def _(k,t):
    A=68;c=A3(-.60,.0,.46);k.bench(c,A);top=c+A3(0,math.cos(math.radians(A)),math.sin(math.radians(A)))*.83
    return dict(pelvis=[0,.12,.935],pitch=-1,hands=dict(L=skrap(k,1,t,(.28,-.12,1.46),TOPN+[0,.10,0],(0,1,0),(.6,-.5,-.9),0),R=flat(top+A3(.03,-.03,.018),(0,.1,-1),(-.7,.6,0),(-.3,.8,-.6),curl=.3)),feet=fot(.16,.10))
@ex('Shoulder press (with bands)',SK,28,7,[1.0,.3,1.5,.25],.5)
def _(k,t):
    H={};k.band([-.25,-.10,.012],[.25,-.10,.012]) # står på strikken
    for s in(1,-1):
        g=mix([s*.40,-.12,1.46],TOPP*[s,1,1],t);k.handle(g,[1,0,0]);b=g+A3(s*.085,-.05,-.05);k.cyl(g-A3(.06,0,0),b,.006,mat='a');k.cyl(g+A3(.06,0,0),b,.006,mat='a');k.band(b,[s*.25,-.10,.012]);H['L' if s>0 else 'R']=grep(g,[-s,0,0],[s,.1,-.9],[0,0,1])
    return dict(pelvis=ST,pitch=-1,hands=H,feet=fot(.17))
@ex('Standing barbell press behind neck',dict(fdelt=1,sdelt=.8,triceps=.6,trapes=.35),145,8,[1.0,.3,1.6,.25],.35)
def _(k,t):
    c=mix([0,.135,1.50],strak(1,(.40,.02,1.4),(0,0,1),(-1,0,0),p=3)*[0,1,1],t);c[1]+=.02*math.sin(math.pi*t);k.barbell(c)
    return dict(pelvis=ST,pitch=3,neck=10-4*t,hands=both(lambda s:grep([s*.40,c[1],c[2]],[-s,0,0],[s,.25,-.9],[0,0,1])),feet=fot(.17))
@ex('Standing bradford press',dict(fdelt=1,sdelt=.8,triceps=.5,trapes=.35),44,8,[1.6,.15,1.6,.15],.0)
def _(k,t):
    T=[0,.375,.625,1];c=keys(t,T,[[0,-.20,1.44],[0,-.12,1.85],[0,.09,1.85],[0,.135,1.51]]);k.barbell(c)
    return dict(pelvis=ST,pitch=0,neck=np.interp(t,T,[-6,0,4,10]),hands=both(lambda s:grep([s*.36,c[1],c[2]],[-s,0,0],[s,mix(-.4,.25,t),-.9],[0,0,1])),feet=fot(.17))
# ---------- tømmerstokk ----------
def log(k,c,u,r=.135): # u = håndtakenes retning (mot tommelen)
    c=A3(*c);u=nrm(u);x=A3(1,0,0);k.cyl(c-x*.165,c+x*.165,r,mat='r')
    for e in(-1,1):
        k.cyl(c+x*e*.315,c+x*e*.66,r,mat='r');k.cyl(c+x*e*.665,c+x*e*.675,r*1.02,mat='a');k.cyl(c+x*e*.66,c+x*e*.90,.025);k.plate(c+x*e*.72,x,.20)
        for w in(-1,1): k.cyl(c+x*e*.16+u*w*.105,c+x*e*.32+u*w*.105,.022,mat='r')
        k.cyl(c+x*e*.24-u*.105,c+x*e*.24+u*.105,.016)
@ex('Log lift',dict(fdelt=1,triceps=.6,forside=.5,sete=.5,trapes=.4),50,8,[2.6,.35,2.6,.3],.625)
def _(k,t):
    T=[0,.25,.5,.625,1];pel=keys(t,T,[[0,.34,.62],[0,.26,.62],[0,.0,.935],[0,.02,.86],[0,.02,.935]]);p=np.interp(t,T,[57,36,-10,-10,0])
    c=keys(t,T,[[0,-.20,.205],[0,-.24,.72],[0,-.36,1.36],[0,-.355,1.30],strak(1,(.24,-.02,1.4),(0,0,1),(0,1,0))*[0,1,1]])
    if t>.625: c[1]-=.09*math.sin(math.pi*(t-.625)/.375)
    a=math.radians(np.interp(t,T,[0,25,115,118,178]));u=A3(0,-math.cos(a),math.sin(a));log(k,c,u);f=keys(t,T,[[0,0,-1],[0,-.6,-.8],[0,-.75,.6],[0,-.75,.6],[0,0,1]])
    return dict(pelvis=pel,pitch=p,spine=[np.interp(t,T,[6,8,-2,-2,0])],neck=np.interp(t,T,[-25,-22,-14,-14,0]),hands=both(lambda s:grep(c+A3(s*.24,0,0),u,[s*np.interp(t,T,[.7,1,.7,.7,.8]),np.interp(t,T,[.6,.5,-.1,-.1,-.5]),-.5],f)),feet=fot(.20,0,.3,.5))

# ================= OPPREIST ROING / SHRUGS =================
MR=dict(sdelt=1,trapes=.9,biceps=.4,fdelt=.35);RR_=[1.0,.3,1.5,.25]
def roarm(s,x,y,z,t): return grep([s*x,y,z],[-s,0,0],[s,mix(.45,.05,t),mix(-.2,.55,t)],None)
UZ=lambda t:mix(.825,1.265,t)
@ex('One arm upright row',MR,26,7,RR_,.9)
def _(k,t): g=mix([.17,-.185,.805],[.17,-.215,1.265],t);k.dumbbell(g,[1,0,0]);return dict(pelvis=ST,pitch=1,hands=dict(L=roarm(1,*g,t),R=hofte(-1,ST,1)),feet=fot(.15))
@ex('Upright cable row',MR,40,8,RR_,.9)
def _(k,t):
    p=k.tower(0,-.95,.16,h=1.9,lift=.02+.30*t);c=A3(0,-.185-.035*t,mix(.82,1.265,t));k.cyl(c-A3(.27,0,0),c+A3(.27,0,0),.015);b=c+nrm(p-c)*.07;k.cyl(c,b,.012);k.cable(p,b)
    return dict(pelvis=ST,pitch=0,hands=both(lambda s:roarm(s,.14,c[1],c[2],t)),feet=fot(.15))
@ex('Upright row (with bands)',MR,30,7,RR_,.9)
def _(k,t):
    H={};k.band([-.16,-.20,.03],[.16,-.20,.03])
    for s in(1,-1):
        g=mix([s*.13,-.18,.81],[s*.12,-.215,1.265],t);k.handle(g,[1,0,0],.12);b=g+A3(0,.0,-.06);k.cyl(g-A3(.055,0,0),b,.006,mat='a');k.cyl(g+A3(.055,0,0),b,.006,mat='a');k.band(b,[s*.16,-.20,.03]);H['L' if s>0 else 'R']=roarm(s,abs(g[0]),g[1],g[2],t)
    return dict(pelvis=ST,pitch=0,hands=H,feet=fot(.16))
S3=(0,.03,.935)
@ex('Smith machine upright row',MR,34,8,RR_,.9)
def _(k,t): c=A3(0,-.21,UZ(t));k.smith(c,plates=(.17,));return dict(pelvis=S3,pitch=1,hands=both(lambda s:roarm(s,.20,c[1],c[2],t)),feet=fot(.15,.02))
@ex('Smith machine one-arm upright row',MR,26,8,RR_,.9)
def _(k,t): c=A3(0,-.21,UZ(t));k.smith(c,plates=(.14,));return dict(pelvis=S3,pitch=1,hands=dict(L=roarm(1,.27,c[1],c[2],t),R=hofte(-1,S3,1)),feet=fot(.15,.02))
@ex('Smith machine shoulder shrug',dict(trapes=1,sdelt=.3,ovrerygg=.4,underarm=.4),150,8,[.9,.5,1.3,.25],1)
def _(k,t): c=A3(0,-.165,.825+.075*t);k.smith(c);return dict(pelvis=ST,pitch=1,neck=2,hands=both(lambda s:grep([s*.25,c[1],c[2]],[-s,0,0],[s*.6,.8,0],None,shrug=24*t)),feet=fot(.15,.02))
@ex('Smith incline shoulder raise',dict(fdelt=1,bryst=.5,sdelt=.4,trapes=.3),62,9,[1.0,.4,1.3,.3],.5)
def _(k,t):
    A=38;c=A3(0,-.10,.46);k.bench(c,A);u=math.radians(A);b=A3(0,math.cos(u),math.sin(u));n=A3(0,-math.sin(u),math.cos(u));pel=c+b*.10+n*.105;S=pel+b*.455;B=mix(*[strak(1,S+A3(.23,-.04,0),(0,0,1),(-1,0,0),pel,-(90-A),v=164,prot=22*q-8,shrug=16*q-6)*[0,1,1] for q in(0,1)],t);k.smith(B,plates=(.17,))
    return dict(pelvis=pel,pitch=-(90-A),neck=10,hands=both(lambda s:grep([s*.23,B[1],B[2]],[-s,0,0],[s,-.3,-.3],[0,0,1],prot=22*t-8,shrug=16*t-6)),feet=both(lambda s:dict(at=[s*.24,pel[1]-.47,.075],toe=[s*.25,-1,0],pole=[s*.35,-1,.7])))

# ================= KABEL OG SLEDE =================
@ex('Low pulley row to neck',dict(bdelt=1,ovrerygg=.7,trapes=.6,sdelt=.5,biceps=.4),130,12,[1.0,.35,1.5,.25],.95)
def _(k,t):
    k.box([0,.10,.24],(.34,.95,.08),mat='p',bev=.025);k.box([0,-.35,.10],(.08,1.9,.08));k.box([0,.10,.12],(.09,.8,.16));k.box([0,.45,.05],(.45,.08,.08));k.box([0,-.725,.38],(.62,.05,.26),rot([1,0,0],17),mat='g')
    p=k.tower(0,-1.35,.34,h=1.9,lift=.02+.34*t);m=mix([0,-.485,.785],[0,-.21,.87],t);R_={s:mix([s*.09,-.355,.82],[s*.16,-.08,.935],t) for s in(1,-1)};k.cable(p,m);k.ball(m,.02,'s');k.rope(m,R_[1],R_[-1])
    return dict(pelvis=(0,.18,.385),pitch=-3,neck=0,hands=both(lambda s:grep(R_[s],nrm(R_[s]-m),[s,.2+.2*t,.1+.35*t],None)),feet=both(lambda s:dict(at=[s*.17,-.60,.36],toe=[s*.1,-.3,1],sole=[0,-1,-.3],pole=[s*.35,-.2,1])))
@ex('Standing low-pulley deltoid raise',dict(sdelt=1,bdelt=.4,trapes=.35),14,8,[1.1,.3,1.6,.25],.9)
def _(k,t):
    p=k.tower(-.78,-.52,.16,h=1.9,face=(1,0,0),lift=.02+.36*t);a=math.radians(mix(-22,86,t));d=nrm(A3(math.sin(a),-.36+.2*t,-math.cos(a)));ax=orto(mix([-1,-.6,0],[-.2,-1,0],t),d);g=strak(1,sk(1),d,ax,p=1,v=158);k.handle(g,ax);b=g+nrm(p-g)*.09;k.cyl(g-ax*.06,b,.006,mat='g');k.cyl(g+ax*.06,b,.006,mat='g');k.cable(p,b)
    return dict(pelvis=ST,pitch=1,hands=dict(L=grep(g,ax,[.4,.9,-.2],d),R=grep([-.695,-.30,1.15],[0,0,1],[-.6,.6,-.5],[-.8,-.5,0])),feet=fot(.15))
def sledetau(k,H,y=-1.75):
    k.slede([0,y-.25,0],h=.75);k.cyl([-.14,y+.02,.20],[.14,y+.02,.20],.016)
    for s,g in H.items(): k.cyl([.12 if s=='L' else -.12,y+.02,.20],g,.007,mat='t')
@ex('Sled overhead backward walk',dict(fdelt=1,sdelt=.6,trapes=.5,forside=.6,mage=.3),62,8,[.8,.02,.8,.02],0)
def _(k,t):
    H={q:strak(s,(s*.17,.03,1.3),(0,.03,1),(-s,0,0),(0,.03,.875),-5) for q,s in(('L',1),('R',-1))}
    for g in H.values(): k.handle(g,[1,0,0],.12)
    def f(s): q=t if s>0 else 1-t;return dict(at=[s*.13,-.16+.34*q,.075+.03*q+(.07*math.sin(math.pi*t) if s>0 else 0)],toe=[s*.15,-1,-.28*q],sole=[0,.28*q,-1],pole=[s*.2,-1,0],ball=16*q)
    sledetau(k,H);return dict(pelvis=[0,.03,.875],pitch=-5,spine=[2],neck=2,hands=both(lambda s:grep(H['L' if s>0 else 'R'],[-s,0,0],[s,-.2,0],[0,-.1,1])),feet=both(f))
@ex('Sled reverse flye',dict(bdelt=1,ovrerygg=.7,trapes=.5,sdelt=.4),150,10,[1.0,.35,1.4,.25],.95)
def _(k,t):
    H={};A={};pel=(0,.06,.88)
    for s in(1,-1):
        a=math.radians(mix(4,82,t));d=nrm(A3(s*math.sin(a),-math.cos(a),mix(-.45,.0,t)));n='L' if s>0 else 'R';ax=orto([0,0,1],d);H[n]=strak(s,sk(s,pel,4),d,ax,pel,4,v=160);A[n]=grep(H[n],ax,[s*.4,.5,-1],d);k.handle(H[n],ax,.12)
    sledetau(k,H);return dict(pelvis=pel,pitch=4,neck=-3,hands=A,feet=fot(.19,0,.25))
