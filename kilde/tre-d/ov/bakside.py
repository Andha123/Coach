from lib import *
from scipy.interpolate import PchipInterpolator
HX=float(MAN.seg['hiL'][0])
def kf(t,ts,vs): return PchipInterpolator(ts,np.array(vs,float))(t)
def RX(p): return rot([1,0,0],p)
def ret(p,v): return RX(p)@np.array(v,float)
def rettz(P,S='LR',v=176,opp=False): # flytter grepet loddrett til armen er strak (v grader i albuen); gir grepets z
    L=math.sqrt(MAN.la**2+MAN.lb**2-2*MAN.la*MAN.lb*math.cos(math.radians(v)))
    for _ in range(14):
        MAN.pose(P,skinn=False);D=[]
        for s in S: sh,w,d=MAN.info['rekk'+s];D.append((d-L)/max(.45,abs(w[2]-sh[2])/d))
        q=sum(D)/len(D)*(-1 if opp else 1)
        for s in S: P['hands'][s]['at']=[*P['hands'][s]['at'][:2],P['hands'][s]['at'][2]+q]
        if abs(q)<4e-4: break
    return P['hands'][S[0]]['at'][2]
def heng(pel,p,by,gx,R=.572): # høyde på grep når strake armer henger; by = grepets y
    q=lok(pel,p,[.205,-.02,.455]);d=R*R-(gx-.205)**2-(by-q[1])**2;return q[2]-math.sqrt(max(1e-4,d))
def senk(bz,p,py,by,gx,R=.572): return bz-heng([0,py,0],p,by,gx,R) # bekkenhøyde slik at strake armer når bz
def stang(gx,c,pole=(.6,.5,0),**k): return both(lambda s:grep([s*gx,c[1],c[2]],[-s,0,0],[s*pole[0],pole[1],pole[2]],**k))
def fot(x,y=0,out=.2,kne=None,z=.075): return both(lambda s:dict(at=[s*x,y,z],toe=[s*out,-1,0],pole=[s*(out*1.2 if kne is None else kne),-1,0]))
def taa(x,h,out=.15,y=0): # tåhev h grader rundt fotballen
    u=math.radians(h);dy=.13*math.cos(u)-.06*math.sin(u)-.13;z=.015+.06*math.cos(u)+.13*math.sin(u)
    return both(lambda s:dict(at=[s*x,y+dy,z],toe=[s*out,-math.cos(u),-math.sin(u)],sole=[0,math.sin(u),-math.cos(u)],ball=h,pole=[s*out*1.5,-1,0]))
def ledd(pel,p,s,th,ka,pl=0): # bein fra hoftevinkel th (0=ned, + = fram) og knebøy ka; pl=strekk i ankel
    hip=np.array(pel,float)+ret(p,[s*HX,0,0]);d=lambda a:A3(0,-math.sin(math.radians(a)),-math.cos(math.radians(a)));kn=hip+d(th)*.429;f=th-ka;an=kn+d(f)*.438;g=math.radians(f-pl);u=math.radians(th-ka/2)
    return dict(at=an.tolist(),toe=[s*.08,-math.cos(g),math.sin(g)],sole=[0,-math.sin(g),-math.cos(g)],pole=[0,-math.cos(u),math.sin(u)]),kn,an
def bak(a): # normal på baksiden av leggen når leggen har vinkel a
    u=math.radians(a);return A3(0,math.cos(u),-math.sin(u))
def kne(pel,p,f,s): return MAN.ik(np.array(pel,float)+ret(p,[s*HX,0,0]),np.array(f['at'],float),MAN.lc,MAN.ld,np.array(f['pole'],float))[0]
def slakk(k,a,b,L,ut,r=.008,mat='a',n=13): # kjetting med lengde L fra a (oppe) til b: slakken henger ned som en smal bue
    a,b=A3(*a),A3(*b);D=np.linalg.norm(b-a);d=max(0,(L-D)/2);q=min(1,d/.08);w=.10*q;o=nrm(ut)*w;P=[]
    m=b+o;l=np.linalg.norm(m-a)+0;u=[0,.25,.5,.75,1]
    for x in u: P.append(a+(m-a)*x)
    for x in (1/6,2/6,3/6,4/6,5/6): P.append(b+o*(.5+.5*math.cos(math.pi*x))+A3(0,0,-d*math.sin(math.pi*x)**.6))
    P+=[b,b,b];k.tube(P[:n],r,mat)
def loop(k,a,b,r=.05,rr=.009): # miniband rundt to bein
    a,b=A3(*a),A3(*b);P=[]
    for i in range(7): u=math.pi*i/6;P.append(a+A3(math.sin(u),math.cos(u),0)*r)
    for i in range(7): u=math.pi*i/6;P.append(b+A3(-math.sin(u),-math.cos(u),0)*r)
    k.tube(P+[P[0]],rr,'a')

# ---------------------------------------------------------------- markløft-familien
def rdl(k,t,kind='rdl'):
    stiv=kind!='rdl';pel=mix([0,.02,.944],[0,.20,.914] if stiv else [0,.31,.815],t);p=1+(82 if stiv else 70)*t;fx=2+(16 if stiv else 2)*t
    by=-.125-.02*math.sin(math.pi*t)-(.03*t if stiv else 0);gx=.27
    if kind=='smith': by=-.145
    z=heng(pel,p+fx*.55*stiv,by,gx,.560);c=[0,by,z]
    if kind=='smith': k.smith(c)
    elif kind=='db':
        gx=.19;by-=.062+.02*math.sin(math.pi*min(1,t*1.3)) # klar av lårene på vei ned
        z=rettz(dict(pelvis=pel,pitch=p,spine=[fx],hands=both(lambda s:grep([s*gx,by,z],[-s,.25,0],[s*.6,.5,0])),feet=fot(.12,0,.12)))
        for s in(1,-1): k.dumbbell([s*gx,by,z],[1,-.25*s,0],L=.30)
    else: k.barbell(c)
    return dict(pelvis=pel,pitch=p,spine=[fx],neck=-3-(16 if stiv else 24)*t,hands=both(lambda s:grep([s*gx,by,z],[-s,.25 if kind=='db' else 0,0],[s*.6,.5,0])),feet=fot(.12,0,.12))
ex('Romanian deadlift',dict(bakside=1,sete=.8,korsrygg=.6,underarm=.3),122,8,th=.7)(lambda k,t:rdl(k,t))
ex('Stiff-leg deadlift',dict(bakside=1,korsrygg=.8,sete=.6,underarm=.3),118,8,th=.7)(lambda k,t:rdl(k,t,'stiv'))
ex('Smith machine stiff-legged deadlift',dict(bakside=1,korsrygg=.7,sete=.6),132,8,th=.7)(lambda k,t:rdl(k,t,'smith'))
ex('Stiff-legged dumbbell deadlift',dict(bakside=1,korsrygg=.7,sete=.6),122,8,th=.7)(lambda k,t:rdl(k,t,'db'))

def sumo(k,t,kind=None):
    gx=.17;q=math.sin(math.pi*t/2);by=-.115+.045*t-.03*math.sin(math.pi*t);p=2+48*q;py=.24*q;zb=senk(.23,50,.24,-.07,gx,.583);pel=[0,py,mix(.893,zb,t**2)] # knærne strekkes først, så hofta: stanga går klar av lårene
    z=heng(pel,p,by,gx,.583);c=[0,by,z]
    if kind=='rband':
        k.rack(.62,.16,2.25,2.2)
        for e in(-1,1):
            for d in(-.035,.035): k.band([e*.55+d,.16,2.2],[e*.55+d,by,z],.009)
    k.barbell(c)
    if kind=='kjetting':
        for e in(-1,1):
            for i in range(17): zz=c[2]-.03-i*.045;k.ball([e*(.60+(.028*((i*7)%4) if zz<.024 else 0)),c[1]+(.03*((i*5)%3-1) if zz<.024 else .008*(-1)**i),max(.027,zz)],.026,'s')
    if kind=='band':
        for e in(-1,1):
            k.box([e*.60,-.07,.012],(.12,.34,.024),mat='r')
            for d in(-.14,.14): k.band([e*.60,-.07+d,.03],[e*.60,by+d*.12,z],.009)
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-3-22*t,hands=stang(gx,c),feet=both(lambda s:dict(at=[s*.41,0,.075],toe=[s*.75,-1,0],pole=[s*1.1,-1,0])))
for n,q in(('Sumo deadlift',None),('Reverse band sumo deadlift','rband'),('Sumo deadlift with bands','band'),('Sumo deadlift with chains','kjetting')): ex(n,dict(sete=1,bakside=.8,innside=.8,forside=.5,korsrygg=.5),28,7,th=.75)(lambda k,t,q=q:sumo(k,t,q))

@ex('Trap bar deadlift',dict(sete=1,bakside=.8,forside=.8,trapes=.5,korsrygg=.5),42,9,th=.7)
def _(k,t):
    p=2+50*t;gx=.32;by=0;py=mix(.01,.34,t);zb=senk(.24,p,py,by,gx,.56);pel=[0,py,mix(.944,zb,t)];z=heng(pel,p,by,gx,.56);k.trapbar([0,by,z])
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-3-20*t,hands=both(lambda s:grep([s*gx,by,z],[0,-1,0],[s*.4,1,0])),feet=fot(.13,0,.15))

@ex('Snatch pull',dict(bakside=1,trapes=.8,sete=.7,forside=.5,korsrygg=.5),42,7,[.9,.15,1.3,.3],th=.1)
def _(k,t):
    gx=.44;ts=[0,.4,.75,1];p=kf(t,ts,[66,50,8,-4]);py=kf(t,ts,[.36,.31,.07,.02]);by=kf(t,ts,[-.08,-.085,-.12,-.125]);z0=senk(.23,66,.36,-.08,gx);pz=kf(t,ts,[z0,.76,.915,.995]);h=kf(t,[0,.7,1],[0,0,24]);pel=[0,py,pz]
    z=heng(pel,p,by,gx,.622)+kf(t,[0,.7,1],[0,0,.065]);c=[0,by,z];k.barbell(c)
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-22+18*t,hands=stang(gx,c,(1,.4,.3),shrug=kf(t,[0,.7,1],[0,0,16])),feet=taa(.14,h))

def ettbein(k,t,kb):
    pel=mix([0,.02,.935],[0,.17,.865],t);p=1+79*t;R=ledd(pel,p,-1,mix(-2.,-86.,t),mix(42.,10.,t),10)[0];H={}
    if kb:
        by=-.10-.09*t;g=[mix(-.27,-.16,t),by,heng(pel,p,by,.205,.565)];k.kettlebell(g);H['R']=grep(g,[1,0,0],[-.5,1,0]);H['L']=dict(at=mix(lok(pel,p,[.30,-.02,-.10]),lok(pel,p,[.62,.0,.30]),t).tolist(),pole=[.4,1,-.3])
    else:
        for s in(1,-1):
            by=-.165-.045*t-.04*math.sin(math.pi*t);gx=mix(.27,.21,t);g=[s*gx,by,heng(pel,p,by,gx,.565)];k.dumbbell(g,[1,-s*.3,0],L=.30);H['L' if s>0 else 'R']=grep(g,[-s,.3,0],[s*.6,.6,0])
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-2-22*t,hands=H,feet={'L':dict(at=[.075,0,.075],toe=[.06,-1,0],pole=[.1,-1,0]),'R':R})
ex('Single-leg Romanian deadlift',dict(bakside=1,sete=.9,korsrygg=.4,sete2=.4),116,8,th=.75)(lambda k,t:ettbein(k,t,0))
ex('Kettlebell one-legged deadlift',dict(bakside=1,sete=.9,korsrygg=.4,sete2=.4),-112,8,th=.75)(lambda k,t:ettbein(k,t,1))

# ---------------------------------------------------------------- leg curl
@ex('Lying leg curl',dict(bakside=1,legg=.4,sete=.2),68,12,[1.0,.25,1.5,.2],th=.75)
def _(k,t):
    pel=[0,.0,.715];k.box([0,-.33,.545],(.40,.94,.08),mat='p',bev=.025);k.box([0,-.33,.475],(.09,1.0,.07))
    for y in(0,-.68): k.box([0,y,.24],(.09,.09,.48));k.box([0,y,.022],(.60,.08,.045))
    a=4+108*t;F=both(lambda s:ledd(pel,90,s,-90,a,8)[0]);kn,an=ledd(pel,90,1,-90,a)[1:];d=nrm(an-kn);ro=an-d*.05+bak(-90-a)*.105
    for e in(-1,1): k.arm([e*.27,kn[1],kn[2]],[e*.27,ro[1],ro[2]]);k.box([e*.27,kn[1]-.02,.32],(.05,.07,.64));k.box([e*.27,kn[1]-.02,.022],(.07,.40,.045));k.cyl([0,-.78,.47],[e*.30,-.78,.47],.016)
    k.rulle(ro,.50);k.box([0,.20,.30],(.54,.06,.06));k.box([0,.20,.40],(.06,.06,.20))
    return dict(pelvis=pel,pitch=90,spine=[-4],neck=-14,hands=both(lambda s:grep([s*.235,-.78,.47],[-s,0,0],[s*1,.2,-.5])),feet=F)
@ex('Seated leg curl',dict(bakside=1,legg=.4),66,9,[1.0,.25,1.5,.2],th=.75)
def _(k,t):
    pel=[0,.115,.735];p=-14;k.sete([0,-.025,.62],.40,.39,rygg=True,ang=76);a=3+97*t;F=both(lambda s:ledd(pel,p,s,86,a,0)[0]);kn,an=ledd(pel,p,1,86,a)[1:];d=nrm(an-kn);ro=an-d*.05+bak(86-a)*.10
    for e in(-1,1): k.arm([e*.28,kn[1],kn[2]],[e*.28,ro[1],ro[2]]);k.box([e*.28,kn[1]+.03,.33],(.05,.07,.66));k.box([e*.28,-.10,.022],(.06,.95,.045))
    k.rulle(ro,.52);k.rulle([0,kn[1]+.10,kn[2]+.175],.52);k.cyl([-.28,kn[1]+.17,.53],[.28,kn[1]+.17,.53],.016,mat='r');k.box([0,kn[1]+.30,.53],(.06,.26,.03))
    for e in(-1,1): k.cyl([e*.28,kn[1]+.03,.64],[e*.28,kn[1]+.10,kn[2]+.175],.02,mat='r');k.handle([e*.29,-.10,.70],[0,1,0]);k.cyl([e*.29,-.10,.70],[e*.29,-.10,.03],.016)
    return dict(pelvis=pel,pitch=p,spine=[2],neck=6,hands=both(lambda s:grep([s*.29,-.10,.70],[0,-1,0],[s*.7,1,.1])),feet=F)
@ex('Seated band hamstring curl',dict(bakside=1,legg=.4),62,9,[1.0,.25,1.5,.2],th=.75)
def _(k,t):
    pel=[0,.03,.565];p=-4;k.bench([0,.05,.455],L=1.0,wid=.38,head=(1,0,0));a=28+72*t;F=both(lambda s:ledd(pel,p,s,88,a,0)[0]);an=ledd(pel,p,1,88,a)[2]
    k.box([0,-1.45,.55],(.08,.08,1.1));k.box([0,-1.45,.03],(.6,.5,.06));pts=[A3(.02,-1.41,.32),an+A3(.05,0,.03),an+A3(.03,.055,.03)];pts+=[A3(-x,y,z) for x,y,z in pts[::-1]];k.tube(pts,.010,'a')
    return dict(pelvis=pel,pitch=p,spine=[2],neck=8,hands=both(lambda s:dict(at=[s*.30,.02,.475],palm=[0,0,-1],hand=[s*.5,-.6,0],pole=[s*.5,1,0],off=.05)),feet=F)

# ---------------------------------------------------------------- knestående senking
def nordic(k,t,kind):
    pmax={'nordic':64,'floor':80,'nat':72}[kind];p=2+(pmax-2)*t;h={'nordic':.115,'floor':.112,'nat':.625}[kind]
    hip=8*math.sin(math.pi*t)+(6 if kind!='nordic' else 4)*t;u=math.radians(p);pel=A3(0,-MAN.lc*math.sin(u),h+MAN.lc*math.cos(u));pp=p+hip;ank=A3(0,MAN.ld*.9985,h+(.02 if kind=='nat' else 0))
    F=both(lambda s:dict(at=[s*.11,ank[1],ank[2]],toe=[0,1,-.28 if kind=='nat' else -.06],sole=[0,.28 if kind=='nat' else .06,1],pole=[0,-1,-.6]))
    if kind=='nordic':
        k.box([0,.03,.012],(.60,.34,.024),mat='p');k.rulle([0,.40,ank[2]+.10],.50);k.box([0,.50,.01],(.62,.36,.02))
        for e in(-1,1): k.box([e*.27,.40,.12],(.05,.07,.24))
    elif kind=='floor': k.mat_((0,-.1),(.7,1.1));k.barbell([0,.40,.225],plates=(.225,.225));k.rulle([0,.40,.225],.44,.050)
    else:
        k.box([0,.0,.50],(.42,.36,.09),mat='p',bev=.025);k.box([0,.0,.23],(.10,.12,.46));k.box([0,.30,.03],(.10,1.2,.06));k.rulle([0,.39,ank[2]+.108],.50);k.cyl([0,.70,ank[2]+.108],[0,.39,ank[2]+.108],.02,mat='r');k.tower(0,.75,2.0,face=(0,-1,0));k.cable([0,.62,2.0],[0,.62,1.95]);k.latbar([0,.62,1.95],1.0)
    def H(s):
        a=lok(pel,pp,[s*.20,-.20,.44]);P=RX(pp)
        if kind=='floor':
            g=A3(s*.27,-.98,.040);q=max(0,(t-.35)/.65);q=q*q*(3-2*q);return flat(mix(a,g,q).tolist(),nrm(mix(P@A3(0,-1,0),A3(0,0,-1),q)),nrm(mix(P@A3(0,-.2,1),A3(0,-1,0),q)),mix([s*.7,.2,-1],[s*1,.6,-.2],q))
        return flat(a.tolist(),P@A3(0,-1,-.1),P@A3(0,-.1,1),[s*.7,.3,-1])
    return dict(pelvis=pel,pitch=pp,spine=[2],neck=-4-6*t,hands=both(H),feet=F)
M_N=dict(bakside=1,sete=.5,legg=.4,korsrygg=.4)
ex('Nordic curl',M_N,66,8,[2.0,.2,1.2,.3],th=.6)(lambda k,t:nordic(k,t,'nordic'))
ex('Floor glute-ham raise',M_N,58,9,[2.0,.25,1.1,.3],th=.6)(lambda k,t:nordic(k,t,'floor'))
ex('Natural glute ham raise',M_N,62,9,[2.0,.2,1.2,.3],th=.6)(lambda k,t:nordic(k,t,'nat'))
def kors(pel,p,z=.36): return both(lambda s:dict(at=lok(pel,p,[-s*.09,-.175-.02*(s>0),z]).tolist(),palm=ret(p,[0,1,0]),hand=ret(p,[-s,0,.45]),pole=ret(p,[s*1,-.25,-.8]))) # armene i kryss på brystet
@ex('Glute ham raise',M_N,66,9,[1.7,.2,1.2,.3],th=.6)
def _(k,t):
    p=8+80*t;h=.80;u=math.radians(p);pel=A3(0,-.429*math.sin(u),h+.429*math.cos(u));an=A3(0,.436,h);F=both(lambda s:dict(at=[s*.11,an[1],an[2]],toe=[0,.05,-1],sole=[0,1,.05],pole=[0,-1,-.6]))
    k.cyl([-.24,-.10,h-.20],[.24,-.10,h-.20],.098,mat='p');k.box([0,.53,h-.05],(.46,.03,.36));k.rulle([0,.38,h+.115],.46,.05);k.rulle([0,.38,h-.105],.46,.05)
    for e in(-1,1): k.box([e*.27,.22,h-.32],(.05,.74,.06));k.box([e*.27,.53,(h+.12)/2],(.05,.06,h+.12));k.box([e*.27,-.12,(h-.18)/2],(.05,.06,h-.18));k.box([e*.27,.2,.025],(.06,1.3,.05));k.cyl([e*.27,-.12,h-.20],[e*.24,-.10,h-.20],.02);k.cyl([e*.23,.38,h+.115],[e*.27,.53,h+.115],.014);k.cyl([e*.23,.38,h-.105],[e*.27,.53,h-.105],.014)
    k.box([0,.80,.025],(.6,.06,.05));k.box([0,-.42,.025],(.6,.06,.05))
    return dict(pelvis=pel,pitch=p,spine=[1],neck=-6,hands=kors(pel,p),feet=F)

# ---------------------------------------------------------------- hofteløft
@ex('Hip thrust',dict(sete=1,bakside=.6,forside=.35),72,8,[.9,.35,1.4,.2],th=1)
def _(k,t):
    k.bench([0,.42,.42],L=.42,wid=1.1);pel=mix([0,-.17,.22],[0,-.215,.455],t);a=A3(0,.30,.50);p=-math.degrees(math.atan2(a[1]-pel[1],a[2]-pel[2]-.03));c=pel+ret(p,[0,-.145,.015+.04*(1-t)]);k.barbell(c)
    return dict(pelvis=pel,pitch=p,spine=[0],neck=22-4*(1-t),hands=both(lambda s:dict(at=[s*.34,c[1],c[2]],axis=[-s,0,0],pole=[s*1,.4,-.3])),feet=both(lambda s:dict(at=[s*.17,-.66,.075],toe=[s*.2,-1,0],pole=[s*.12,-.7,1])))
def bro(t,z0=.135,top=27,ys=.455): # ryggliggende: skuldrene ligger fast, hofta løftes
    a=1+(top-1)*t;pel=A3(0,ys,z0)-ret(-90-a,[0,0,.455]);return pel,-90-a,a
def armned(s,x=.34,y=.06): return flat([s*x,y,.045],(0,0,-1),(s*.12,-1,0),[s*1,.4,.3])
BF=lambda: both(lambda s:dict(at=[s*.14,-.40,.09],toe=[s*.12,-1,0],pole=[s*.1,-.7,1]))
UP=[.9,.35,1.4,.2]
@ex('Glute bridge',dict(sete=1,bakside=.6,korsrygg=.3),68,9,UP,th=1)
def _(k,t):
    k.mat_((0,.1),(.7,1.7));pel,p,a=bro(t);c=pel+ret(p,[0,-.145,.015+.05*(1-t)]);k.barbell(c)
    return dict(pelvis=pel,pitch=p,spine=[0],neck=4+a*.85,hands=both(lambda s:grep([s*.33,c[1],c[2]],[-s,0,0],[s*1,.4,-.1])),feet=BF())
@ex('Butt lift (bridge)',dict(sete=1,bakside=.6,korsrygg=.3),62,10,UP,th=1)
def _(k,t):
    k.mat_((0,.1),(.8,1.8));pel,p,a=bro(t,top=26)
    return dict(pelvis=pel,pitch=p,spine=[0],neck=4+a*.85,hands=both(armned),feet=BF())
@ex('Single leg glute bridge',dict(sete=1,bakside=.7,sete2=.4,mage=.3),60,10,UP,th=1)
def _(k,t):
    k.mat_((0,.1),(.8,1.8));pel,p,a=bro(t,top=26);R=ledd(pel,p,-1,90+a+mix(14.,3.,t),6,-10)[0]
    return dict(pelvis=pel,pitch=p,spine=[0],neck=4+a*.85,hands=both(armned),feet=dict(L=dict(at=[.10,-.40,.09],toe=[.05,-1,0],pole=[.05,-.7,1]),R=R))
@ex('Hip lift with band',dict(sete=1,bakside=.6,legg=.3),58,11,UP,th=1)
def _(k,t):
    k.mat_((0,.1),(.8,1.8));pel,p,a=bro(t,top=26)
    for e in(-1,1): k.box([e*.62,0,.40],(.07,.07,.80));k.box([e*.62,0,.025],(.08,.9,.05))
    f=lambda x,z:pel+ret(p,[x,-z,.05])
    for d in(-.02,.02): D=A3(0,d,0);k.tube([A3(-.62,d,.10),f(-.185,.05)+D,f(-.10,.125)+D,f(.10,.125)+D,f(.185,.05)+D,A3(.62,d,.10)],.011,'a')
    return dict(pelvis=pel,pitch=p,spine=[0],neck=4+a*.85,hands=both(lambda s:armned(s,.36,.17)),feet=BF())
@ex('Physioball hip bridge',dict(sete=1,bakside=.6,korsrygg=.4),66,8,UP,th=1)
def _(k,t):
    B=A3(0,.42,.24);k.swissball(B,.24);a=mix(-38.,-3.,t);p=-90-a;pel=B+ret(p,[0,-.315,-.36])
    return dict(pelvis=pel,pitch=p,spine=[0],neck=mix(20.,8.,t),hands=kors(pel,p,.33),feet=both(lambda s:dict(at=[s*.16,-.40,.075],toe=[s*.18,-1,0],pole=[s*.12,-.7,1])))
@ex('Ball leg curl',dict(bakside=1,sete=.6,legg=.5,mage=.3),66,9,[1.0,.25,1.5,.2],th=.7)
def _(k,t):
    k.mat_((0,.2),(.8,1.5));r=.30;pel,p,a=bro(1,top=mix(22.,36.,t));by=mix(-.76,-.37,t);k.swissball([0,by,r],r)
    F=both(lambda s:dict(at=[s*.09,by-.02*t,2*r+mix(.055,.075,t)],toe=[s*.1,mix(-.35,-.75,t),1-.45*t],sole=[0,-1,-1.0*t-.3],pole=[s*.08,-.2,1]))
    return dict(pelvis=pel,pitch=p,spine=[0],neck=4+a*.8,hands=both(lambda s:armned(s,.38,.16)),feet=F)
@ex('Platform hamstring slides',dict(bakside=1,sete=.6,legg=.3),60,11,[1.1,.25,1.6,.2],th=.7)
def _(k,t):
    k.box([0,-.45,.01],(.9,1.1,.02),mat='r');k.mat_((0,.55),(.8,.9));pel,p,a=bro(1,top=mix(9.,24.,t));y=mix(pel[1]-.835,-.40,t)
    for e in(-1,1): k.cyl([e*.12,y+.03,.02],[e*.12,y+.03,.036],.09,mat='a')
    return dict(pelvis=pel,pitch=p,spine=[0],neck=4+a*.85,hands=both(lambda s:armned(s,.36,.18)),feet=both(lambda s:dict(at=[s*.12,y,.105],toe=[s*.1,-.75,mix(1.,.55,t)],sole=[0,-1,-.75],pole=[s*.08,-.7,1])))

# ---------------------------------------------------------------- kickback, abduksjon
def staabein(k,t,kind): # høyre bein står, venstre føres bak
    lean={'cable':22,'kab1':48,'band':14,'fri':8}[kind];p=lean+4*t;pel=[0,{'cable':.06,'kab1':.16}.get(kind,.04),.935-(.02 if kind=='kab1' else 0)]
    if kind=='kab1': th,ka=mix(55.,-34.,t),kf(t,[0,.6,1],[85,52,8])
    else: th,ka=mix(14.,-36.,t),mix(24.,8.,t)
    F,kn,an=ledd(pel,0,1,th,ka,10 if kind=='kab1' else mix(-12.,0.,t));sh=lok(pel,lean+2,[.205,-.02,.455]);ty=sh[1]-.42;gz=1.10 if kind!='kab1' else .98;d=nrm(an-kn);w=an-d*.05
    if kind in('cable','kab1'):
        P=k.tower(0,ty,.16,lift=.03+.25*t,h=1.9);k.cyl(w-d*.03,w+d*.03,.058,mat='g');k.cable(P,w+A3(0,-.06,0));k.ball(w+A3(0,-.06,0),.014,'s');hands=both(lambda s:grep([s*.20,ty,gz],[0,0,1],[s*1,.3,-.7],[0,-1,.1]))
    elif kind=='band':
        for e in(-1,1): k.cyl([e*.20,ty,0],[e*.20,ty,1.15],.022,mat='r');k.box([e*.20,ty,.025],(.07,.6,.05));k.band([.09+e*.02,ty,.12],w+A3(e*.045,0,0),.008)
        k.cyl([-.22,ty,1.15],[.22,ty,1.15],.02);k.cyl([-.20,ty,.12],[.20,ty,.12],.016);k.tube([w+A3(-.045,0,0),w+A3(-.03,.045,0),w+A3(.03,.045,0),w+A3(.045,0,0)],.010,'a');hands=both(lambda s:grep([s*.13,ty,1.15],[-s,0,0],[s*1,.4,-.7]))
    else: k.rack(.45,ty,2.0,1.10);k.cyl([-.45,ty,1.95],[.45,ty,1.95],.03,mat='r');hands=both(lambda s:grep([s*.17,ty,1.10],[-s,0,0],[s*1,.4,-.7]))
    return dict(pelvis=pel,pitch=p,spine=[-3*t],neck=-lean*.5,hands=hands,feet=dict(L=F,R=dict(at=[-.09,.02,.075],toe=[-.12,-1,0],pole=[-.1,-1,0])))
for n,q,az in(('Cable kickback','cable',68),('One-legged cable kickback','kab1',72),('Hip extension with bands','band',108),('Leg lift','fri',116)): ex(n,dict(sete=1,bakside=.6,sete2=.35),az,8,[.9,.3,1.4,.2],th=1)(lambda k,t,q=q:staabein(k,t,q))
def abd(k,t,ab):
    pel=[0,.115,.605];p=-12;k.sete([0,-.03,.49],.44,.46,rygg=True,ang=78);u=math.radians(mix(8.,42.,t if ab else 1-t));F={}
    for s in(1,-1):
        d=A3(s*math.sin(u),-math.cos(u),-.03);kn=A3(s*HX,.115,.605)+d*.428;an=kn+A3(s*.02,-.05,-.43);F['L' if s>0 else 'R']=dict(at=an.tolist(),toe=[s*math.sin(u),-math.cos(u),0],pole=[s*math.sin(u),-math.cos(u),.5])
        side=A3(s*math.cos(u),math.sin(u),0)*(1 if ab else -1);pc=kn-d*.05+side*.105;Rr=np.stack([nrm(side),nrm(A3(d[0],d[1],0)),A3(0,0,1)],1);k.box(pc,(.055,.22,.17),Rr,'p',.02)
        el=A3(pc[0],pc[1],.36)+side*.03;k.cyl(A3(s*.13,.0,.36),el,.022,mat='r');k.cyl(el,pc+side*.03,.02,mat='r');k.ball(el,.026,'r');k.box(an+A3(0,0,-.09)+nrm(d*[1,1,0])*.07,(.12,.28,.03),Rr,'r');k.cyl(an+A3(0,0,-.09),A3(an[0]*.6,-.12,.12),.016,mat='r');k.handle([s*.30,-.02,.56],[0,1,0]);k.cyl([s*.30,-.02,.56],[s*.20,-.02,.40],.014)
    k.box([0,-.10,.12],(.10,.40,.10));k.stabel(0,.72,.02+.2*t,1.45,(0,-1,0))
    return dict(pelvis=pel,pitch=p,spine=[2],neck=4,hands=both(lambda s:grep([s*.30,-.02,.56],[0,-1,0],[s*.6,1,0])),feet=F)
ex('Hip abduction',dict(sete2=1,sete=.6),56,14,[1.0,.3,1.5,.2],th=1)(lambda k,t:abd(k,t,1))
ex('Hip adduction',dict(innside=1,sart=.3),22,14,[1.0,.3,1.5,.2],th=.1)(lambda k,t:abd(k,t,0))
@ex('Monster walk',dict(sete2=1,sete=.7,forside=.4,innside=.2),34,8,[.8,.12,.8,.12],th=.0)
def _(k,t):
    pel=[.03*math.cos(math.pi*t),.10,.82];p=20;l=.07*math.sin(math.pi*t)
    F=dict(L=dict(at=[.25,mix(-.20,.18,t),.075],toe=[.12,-1,0],pole=[.35,-1,0]),R=dict(at=[-.25,mix(.18,-.20,t),.075+l],toe=[-.12,-1,0],pole=[-.35,-1,0]))
    A={s:A3(*F[s]['at'])+A3(0,0,.05) for s in 'LR'};loop(k,A['L'],A['R'],.052);h={s:mix(kne(pel,p,F[s],X(s)),lok(pel,p,[X(s)*HX,0,0]),.22) for s in 'LR'};loop(k,h['L'],h['R'],.085,.011)
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-14,hands=both(lambda s:dict(at=lok(pel,p,[s*.05,-.27,.33]).tolist(),palm=[-s,0,0],hand=[-s*.35,-.5,.8],pole=[s*.8,.3,-1])),feet=F)

# ---------------------------------------------------------------- kettlebell
SW=dict(sete=1,bakside=.9,korsrygg=.5,fdelt=.3)
def swing(k,t,en):
    pel=mix([0,0,.935],[0,.32,.76],t);p=-3+63*t;a=math.radians(80-124*t);sh=lok(pel,p,[0,-.02,.45]);d=A3(0,-math.sin(a),-math.cos(a));g=sh+d*(mix(.61,.585,t) if en else mix(.605,.585,t))
    if en: g=g+A3(-.06*(1-t)-.02*t,0,0)
    k.kettlebell(g,down=d)
    if en: H=dict(R=grep(g,[1,0,0],[-.7,.2,-.4]),L=dict(at=lok(pel,p,mix([.52,-.12,.12],[.50,.22,.10],t)).tolist(),pole=[.5,1,-.3]))
    else: H=both(lambda s:dict(at=g+A3(s*.036,0,0),axis=[-s,0,0],pole=[s*.7,.2,-.4]))
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-20*t,hands=H,feet=stand(.24,0,.35))
ex('Kettlebell swing',SW,108,8,[.75,.05,.65,.08])(lambda k,t:swing(k,t,0))
ex('One-arm kettlebell swing',SW,-108,8,[.75,.05,.65,.08])(lambda k,t:swing(k,t,1))
def kbvei(u,s,pel,p,start,side=False): # klokkas vei fra heng til rack for én arm -> (grep,akse,ned)
    ts=[0,.5,.75,1];g=kf(u,[0,.22,.5,.75,1],[start,lok(pel,p,[s*.33,-.12,-.04]) if side else A3(s*.01,-.30,start[2]+.10),lok(pel,p,[s*(.33 if side else .17),-.32,.18]),lok(pel,p,[s*.175,-.31,.38]),lok(pel,p,[s*.135,-.205,.425])]);a=math.radians(kf(u,ts,[90,95,85,70] if side else [180,165,110,70]));return g,A3(s*math.cos(a),math.sin(a),0),nrm(kf(u,ts,[[0,0,-1],[0,-.25,-1],[s*.55,-.75,-.35],[s*.86,-.30,-.42]]))
def clean(k,t,kind):
    to=kind in('alt','dalt');ts=[0,.5,.7,1];p0,py0,pz0=(32,.18,.86) if kind=='alt' else (50,.26,.80)
    if kind=='dead': p0,py0=64,.34;pz0=senk(.285,p0,py0,-.05,.10,.615)
    p=kf(t,ts,[p0,0,4,0]);py=kf(t,ts,[py0,.02,.05,.02]);pz=kf(t,ts,[pz0,.935 if to else .945,.90,.93])
    if kind=='dalt': b=math.sin(math.pi*t);pz=.93-.12*b;py=.02+.14*b;p=20*b
    pel=A3(0,py,pz);H={}
    for s,S in((-1,'R'),(1,'L')):
        aktiv=S=='R' or kind=='dalt';u=(t if S=='R' else 1-t) if aktiv else 0
        if not aktiv and not to: H[S]=dict(at=lok(pel,p,mix([s*.50,.05,.08],[s*.42,-.05,.02],t)).tolist(),pole=[s*.4,1,-.2]);continue
        if to: hx,hy=.335,-.04;st=[s*hx,hy,heng(pel,p,hy,hx,.616)]
        elif kind=='dead': st=[s*.03,-.05,.285]
        else: hx,hy=.0,-.03;st=[s*hx,hy,heng(pel,p,hy,hx,.615)]
        g,ax,dn=kbvei(u,s,pel,p,st,to)
        if u<.5: q=lok(pel,p,[s*.205,-.02,.455]);v=g-q;g=q+v*min(1,.615/np.linalg.norm(v)) # innenfor rekkevidde
        k.kettlebell(g,down=dn,ax=ax,r=.092)
        H[S]=grep(g,ax,kf(u,[0,.5,.8,1],[[s*.7,.5,0],[s*1,.25,.35],[s*1,-.1,-.3],[s*.45,-.15,-1]]),kf(u,[0,.5,.8,1],[[0,0,-1],[0,-.6,-.6],[0,-.6,.8],[-s*.1,-.05,1]]))
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-p*.35,hands=H,feet=fot(.17 if to else .21,0,.3))
MC=dict(bakside=1,sete=.8,trapes=.5,korsrygg=.4,sdelt=.35)
for n,q,az in(('Alternating hang clean','alt',28),('Double kettlebell alternating hang clean','dalt',22),('Kettlebell dead clean','dead',-28),('Kettlebell hang clean','hang',-35),('One-arm kettlebell clean','en',-28)): ex(n,MC,az,7,[1.0,.35,1.1,.2],th=.9)(lambda k,t,q=q:clean(k,t,q))
def aapen(k,t,to): # klokka slippes og kula tas imot i åpen hånd
    ts=[0,.45,.7,1];p=kf(t,ts,[64,0,4,0]);py=kf(t,ts,[.34,.02,.05,.02]);z0=senk(.285,64,.34,-.05,.05,.612);pel=A3(0,py,kf(t,ts,[z0,.945,.90,.93]));r=.10;vn=lambda f:A3(0,-math.sin(math.radians(f)),-math.cos(math.radians(f)))
    q=max(0,(t-.65)/.35);x=0 if to else -.13;G=lambda t:kf(t,[0,.45,.65],[A3(0 if to else -.04,-.05,.285),lok([0,.02,.945],0,[x,-.33,.12]),lok([0,.05,.90],4,[x*1.3,-.36,.34])])
    if q==0: dn=vn(kf(t,[0,.45,.65],[0,18,55]));g=G(t);B=g+dn*(r+.075)
    else: dn=vn(55-38*q);B=mix(G(.65)+vn(55)*(r+.075),lok(pel,p,[0,-.31,.33] if to else [-.25,-.19,.52]),q);g=B-dn*(r+.075)
    k.kettlebell(g,down=dn,r=r);H={}
    for s in((1,-1) if to else(-1,)):
        S='L' if s>0 else 'R'
        if q==0: H[S]=grep(g+A3(s*.034 if to else 0,0,0),[-s,0,0],kf(t,[0,.45,.65],[[s*.7,.5,0],[s*1,.3,.3],[s*1,.2,-.2]]))
        else: # hånda glir fra håndtaket, rundt utsida og under kula
            u=math.radians(mix(120.,48. if to else 6.,q));D=nrm(A3(s*math.sin(u),.25*q*(not to),-math.cos(u)));H[S]=flat(B+D*(r+.010+.05*math.sin(math.pi*q)),-D,kf(q,[0,.5,1],[[0,-1,.3],[0,-1,.2],[-s*.25,-1,.15]] if to else [[0,-1,.3],[s*.9,-.5,.1],[s*.8,.5,.05]]),[s*.6,.2,-1] if to else [s*.45,-.2,-1])
    if not to: H['L']=dict(at=lok(pel,p,mix([.50,.05,.08],[.42,-.05,.02],t)).tolist(),pole=[.4,1,-.2])
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-p*.35,hands=H,feet=fot(.21,0,.3))
ex('Open palm kettlebell clean',MC,38,7,[1.0,.35,1.1,.2],th=.95)(lambda k,t:aapen(k,t,1))
ex('One-arm open palm kettlebell clean',MC,-30,7,[1.0,.35,1.1,.2],th=.95)(lambda k,t:aapen(k,t,0))
@ex('Lunge pass through',dict(bakside=1,sete=.8,forside=.7,skraa=.3),42,8,[1.1,.2,1.1,.2],th=.5)
def _(k,t):
    pel=A3(0,.05,.50);p=36;g=A3(mix(-.24,.40,t),-.20,.36-.045*math.sin(math.pi*t));k.kettlebell(g,r=.085);c=lambda a:max(0,min(1,a));lr=c((t-.5)/.5);ll=c((.5-t)/.5)
    R=grep(mix(g-A3(.033*(1-lr),0,0),lok(pel,p,[-.27,-.30,.10]),lr),[1,0,0],[-1,.5,0]);L=grep(mix(g+A3(.033*(1-ll),0,0),lok(pel,p,[.30,-.30,.10]),ll),[-1,0,0],[1,.5,0])
    return dict(pelvis=pel,pitch=p,spine=[4,0,mix(8.,-8.,t)],neck=-10,hands=dict(L=L,R=R),feet=dict(L=dict(at=[.12,-.42,.075],toe=[.05,-1,0],pole=[.15,-1,.3]),R=dict(at=[-.12,.62,.185],toe=[0,-.45,-1],sole=[0,1,-.45],ball=58,pole=[-.1,-.7,-1])))

# ---------------------------------------------------------------- good morning
def nakkestang(pel,p): return lok(pel,p,[0,.085,.505])
def ghend(c,p=0,gx=.37): return both(lambda s:dict(at=[s*gx,c[1],c[2]],axis=[-s,0,0],pole=ret(p,[s*.4,.45,-1]).tolist(),hand=ret(p,[0,.25,1]).tolist()))
def gmpos(q): return mix([0,.02,.935],[0,.30,.84],q),2+70*q # q=1 nede
def gm(k,t,kind):
    q=1-t;pel,p=gmpos(q);c=nakkestang(pel,p);c0=nakkestang(*gmpos(1));hz=c0[2]
    for e in(-1,1): k.box([e*.60,-.55,1.1],(.07,.07,2.2));k.box([e*.60,-.10,.03],(.08,1.2,.06))
    k.box([0,-.55,2.17],(1.27,.07,.07))
    for e in(-1,1):
        if kind=='pins': k.cyl([e*.60,-.55,hz-.041],[e*.60,.40,hz-.041],.026,mat='r');k.box([e*.60,-.55,hz-.04],(.09,.09,.10),mat='a')
        else: k.box([e*.60,-.20,2.17],(.07,.70,.07));slakk(k,[e*.52,c0[1],2.14],[e*.52,c[1],c[2]],2.14-hz,(0,1,0),.011,'s')
    k.barbell(c);return dict(pelvis=pel,pitch=p,spine=[2],neck=-4-22*q,hands=ghend(c,p),feet=fot(.17,0,.2))
M_G=dict(bakside=1,korsrygg=.8,sete=.7,mage=.2)
ex('Good morning off pins',M_G,122,9,[1.0,.3,1.5,.25],th=.15)(lambda k,t:gm(k,t,'pins'))
ex('Hanging bar good morning',M_G,122,9,[1.0,.3,1.5,.25],th=.15)(lambda k,t:gm(k,t,'heng'))
def bgm(k,t,pull):
    pel,p=gmpos(t);L=lambda x,y,z:lok(pel,p,[x,y,z])
    if pull: k.box([0,1.35,.55],(.08,.08,1.1));k.box([0,1.35,.03],(.6,.5,.06));S0=lambda e:[A3(e*.02,1.31,.20),L(e*.022,-.085,-.085),L(e*.04,-.13,-.06),L(e*.075,-.155,.30)]
    else: k.tube([[-.17,-.20,.03],[.17,-.20,.03]],.011,'a');S0=lambda e:[A3(e*.17,-.20,.03),L(e*.10,-.165,.34)]
    for e in(-1,1): k.tube(S0(e)+[L(e*.095,-.13,.44),L(e*.10,-.045,.505),L(e*.075,.045,.512),L(0,.082,.512)],.011,'a')
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-4-16*t,hands=both(lambda s:grep(L(s*.10,-.175,.345),ret(p,[-s*.25,0,1]),ret(p,[s*1,.1,-.9]),ret(p,[-s*1,.2,.3]))),feet=fot(.24 if pull else .17,0,.2 if pull else .12))
ex('Band good morning',M_G,52,7,th=.7)(lambda k,t:bgm(k,t,0))
ex('Band good morning (pull through)',dict(bakside=1,sete=.8,korsrygg=.6),62,8,th=.7)(lambda k,t:bgm(k,t,1))
@ex('Pull through',dict(sete=1,bakside=.8,korsrygg=.5),58,8,[1.0,.3,1.5,.2],th=.15)
def _(k,t):
    q=1-t;pel=mix([0,-.02,.93],[0,.26,.80],q);p=-3+69*q;P=k.tower(0,1.35,.20,face=(0,-1,0),lift=.02+.35*t);g=lok(pel,p,[0,-.02,.455])+bue([0,0,0],.545,mix(-24.,13.,t));m=g+A3(0,.09,-.05);Lh,Rh=g+A3(.035,0,0),g-A3(.035,0,0);k.cable(P,m);k.ball(m,.018,'s');k.rope(m,Lh,Rh)
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-3-20*q,hands={S:grep(h,nrm(h-m),[X(S)*.7,.3,0]) for S,h in(('L',Lh),('R',Rh))},feet=fot(.24,0,.3))

# ---------------------------------------------------------------- resten
@ex('Barbell Jefferson squat',dict(sete=1,forside=.9,innside=.7,bakside=.5,korsrygg=.4),50,8,th=.8)
def _(k,t):
    pel=A3(0,.05+.07*t,mix(.90,.57,t));p=12+14*t;q=lok(pel,p,[0,-.02,.455]);z=q[2]-.535;yb=q[1]+.20;P=dict(pelvis=pel,pitch=p,spine=[10,0,12],neck=[-8-12*t,-8],hands=dict(R=grep([0,-.38,z],[0,-1,0],[-1,-.2,0],shrug=-10),L=grep([0,yb,z],[0,-1,0],[.8,1,0],shrug=-10)),feet=both(lambda s:dict(at=[s*.31,0,.075],toe=[s*.7,-1,0],pole=[s*1,-1,0])))
    z=rettz(P,'R');lg=math.sqrt(MAN.la**2+MAN.lb**2-2*MAN.la*MAN.lb*math.cos(math.radians(175)))
    P['hands']['L']['at']=[0,yb,z]
    for _ in range(25): MAN.pose(P,skinn=False);yb+=(lg-MAN.info['rekkL'][2])*.9;yb=min(max(yb,.0),.42);P['hands']['L']['at']=[0,yb,z]
    k.barbell([0,.03,z],ax=(0,1,0),L=1.9);return P
@ex('Kneeling squat',dict(sete=1,bakside=.4,korsrygg=.4,mage=.3),50,8,th=.75)
def _(k,t):
    k.mat_((0,.15),(.9,1.1));h=.085;a=math.radians(mix(2.,62.,t));pel=A3(0,.427*math.sin(a),h+.427*math.cos(a));p=2+30*t;c=nakkestang(pel,p);k.barbell(c)
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-3-16*t,hands=ghend(c,p),feet=both(lambda s:dict(at=[s*.15,.436,h-.01],toe=[0,1,-.08],sole=[0,.08,1],pole=[s*.12,-1,-.35])))
@ex('Flutter kicks',dict(sete=1,bakside=.7,korsrygg=.4),62,12,[.55,.03,.55,.03],th=0)
def _(k,t):
    k.bench([0,-.52,.52],L=1.12);pel=[0,.02,.64]
    return dict(pelvis=pel,pitch=90,spine=[-2],neck=-12,hands=both(lambda s:grep([s*.165,-.72,.475],[0,-1,0],[s*1,.3,.1],[-s*.25,0,-1],hw=.95)),feet=both(lambda s:ledd(pel,90,s,mix(-100.,-76.,t if s>0 else 1-t),5,38)[0]))
@ex('Reverse hyperextension',dict(sete=1,bakside=.8,korsrygg=.7),64,9,[1.0,.25,1.5,.15],th=1)
def _(k,t):
    h=.96;k.box([0,-.47,h-.05],(.46,.86,.10),mat='p',bev=.03);k.box([0,-.48,h-.13],(.50,.78,.06));pel=[0,.06,h+.152];th=mix(16.,-90.,t);F=both(lambda s:ledd(pel,90,s,th,4,25)[0]);kn,an=ledd(pel,90,1,th,4)[1:];d=nrm(an-kn);w=an-d*.05;n=bak(th-4)*.095;a,b=w-n,w+n;pv=A3(0,.06,h-.13);m=pv+(a-pv)*.62
    k.rulle(a,.36,.04);k.rulle(b,.36,.04)
    for e in(-1,1):
        for y in(-.78,-.06): k.box([e*.27,y,(h-.10)/2],(.06,.06,h-.10))
        k.box([e*.27,-.40,.03],(.07,1.35,.06));k.cyl([e*.215,*pv[1:]],[e*.215,*a[1:]],.02,mat='r');k.cyl([e*.215,*a[1:]],[e*.215,*b[1:]],.016,mat='r');k.cyl([e*.215,*m[1:]],[e*.40,*m[1:]],.02);k.plate([e*.35,*m[1:]],(1,0,0),.15);k.cyl([e*.27,-.80,h-.18],[e*.27,-.94,h-.18],.016);k.cyl([e*.18,-.94,h-.18],[e*.36,-.94,h-.18],.016)
    return dict(pelvis=pel,pitch=90,spine=[0],neck=-6,hands=both(lambda s:grep([s*.27,-.94,h-.18],[-s,0,0],[s*1,.4,-.2])),feet=F)
@ex('Power stairs',dict(bakside=1,sete=.9,forside=.6,trapes=.5,korsrygg=.5),58,10,[1.0,.3,1.4,.25],th=.25)
def _(k,t):
    h=.20;ts=[0,.6,1];gz0=.66
    for i in range(3): k.box([0,.20-.60*i-.10*(i>0)-.06*(i<1),h*(i+1)/2],(1.1,.62+.12*(i<1),h*(i+1)),mat='r',bev=.01)
    ts=[0,.45,.75,1];p=kf(t,ts,[46,8,2,26]);py=kf(t,ts,[.36,.10,.05,.16]);gy=kf(t,ts,[.02,-.05,-.26,-.36]);pel=A3(0,py,kf(t,ts,[senk(gz0,46,.36,.02,.09),h+.93,h+.93,senk(gz0+h,26,.16,-.36,.09,.565)]));z=heng(pel,p,gy,.09,.565);c=A3(0,gy,z);b=c-A3(0,0,.44);k.cyl(c-A3(.17,0,0),c+A3(.17,0,0),.016);k.cyl(c,b,.018);k.cyl(b,b+A3(0,0,.20),.026)
    for i in range(3): k.plate(b+A3(0,0,.03+.046*i),(0,0,1),.16)
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-14+8*t,hands=both(lambda s:grep([s*.09,c[1],c[2]],[-s,0,0],[s*.8,.5,0])),feet=fot(.29,.06,.35,z=h+.075))
@ex('Smith machine hang power clean',MC,40,8,[.9,.35,1.3,.25],th=.95)
def _(k,t):
    by=-.15;ts=[0,.4,.65,.85,1];p=kf(t,ts,[42,2,2,6,0]);pel=A3(0,kf(t,ts,[.24,.03,.04,.10,.03]),kf(t,ts,[.80,.985,.93,.83,.935]));gx=.27
    z=kf(t,ts,[heng([0,.24,.80],42,by,gx,.612),heng([0,.03,.985],2,by,gx,.60),1.20,lok([0,.10,.83],6,[0,-.12,.462])[2],.935+.462]);z=heng(pel,p,by,gx,.612) if t<.41 else z;c=A3(0,by,z);k.smith(c);pol=kf(t,ts,[[.6,.5,0],[1,.3,.2],[1,-.05,.5],[.5,-1,-.9],[.45,-1,-.95]]);hd=kf(t,ts,[[0,0,-1],[0,0,-1],[0,-.6,-.6],[0,.3,1],[0,.35,1]])
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-p*.4-4,hands=both(lambda s:grep([s*gx,by,z],[-s,0,0],[s*pol[0],pol[1],pol[2]],hd)),feet=taa(.17,max(0,kf(t,ts,[0,22,8,0,0])),.2))
@ex('Step-up with knee raise',dict(sete=1,forside=.8,bakside=.7,legg=.3),50,8,[1.0,.3,1.4,.2],th=.9)
def _(k,t):
    h=.40;k.plyo([0,-.48,0],(.62,.46,h));p=kf(t,[0,.4,1],[14,22,0]);pel=A3(.02*t,kf(t,[0,.4,1],[.12,-.12,-.41]),kf(t,[0,.4,1],[.925,1.02,h+.94]));F1=ledd([.02,-.41,h+.94],0,-1,92,92)[0];a=kf(t,[0,.35,.65,1],[[-.11,.22,.075],[-.11,.20,.27],[-.11,-.08,.62],F1['at']]);tz=kf(t,[0,.35,.65,1],[0,-.8,-.5,0])
    def H(s):
        v=mix(-28.,42.,t if s>0 else 1-t);e=bue(lok(pel,p,[s*.225,-.02,.455]),.257,v);g=bue(e,.34,v+78);return dict(at=g.tolist(),pole=[s*.2,1,-.6],curl=.75)
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-p*.4,hands=both(H),feet=dict(L=dict(at=[.11,-.42,h+.087],toe=[.08,-1,0],pole=[.12,-1,0]),R=dict(at=a,toe=[-.05,-1,tz],sole=[0,tz,-1],pole=[-.05,-1,.4*t])))
