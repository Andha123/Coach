"""Triceps – 68 øvelser."""
from lib import *
S0=MAN.seg;_H=MAN.H
NED=[1.5,.25,1.0,.35] # start strak arm, senk først
OPP=[.95,.35,1.5,.25] # start bøyd arm, strekk først
def D(a,x=0): "retning i sideplanet: 0 ned, 90 fram, 180 opp, 270 bak"; u=math.radians(a);return nrm([x,-math.sin(u),-math.cos(u)])
# ---------- arm med valgt overarms- og underarmsretning (samme regnestykke som i MAN.pose) ----------
def _bryst(P):
    R=rot([0,0,1],P.get('yaw',0))@rot([0,1,0],P.get('roll',0))@rot([1,0,0],P.get('pitch',0));o0=(S0['hiL']+S0['hiR'])/2;T=np.array(P['pelvis'],float)-R@o0
    fx,lt,tw=(list(P.get('spine',[0,0,0]))+[0,0])[:3]
    for b,w in zip(('spine05','spine04','spine03','spine02','spine01'),(.18,.24,.24,.2,.14)):
        R2=R@rot([1,0,0],fx*w)@rot([0,1,0],lt*w)@rot([0,0,1],tw*w);T=R@_H[b]+T-R2@_H[b];R=R2
    return R,T
def skulder(P,S,G,**h):
    sg=X(S);cR,cT=_bryst(P);sh0=S0['sh'+S];cl0=_H['clavicle.'+S];sh=cR@sh0+cT
    for _ in range(2):
        dl=cR.T@nrm(G-sh);el=math.degrees(math.asin(max(-1,min(1,dl[2]))));up=max(0,el+25)*.33;up=up*(.72 if el>20 else .5)+h.get('shrug',0);fw=max(-18,min(26,(-dl[1])*24));fw=fw*(.22 if fw>0 else 1)+h.get('prot',0)
        Rc=cR@rot([0,1,0],-sg*up)@rot([0,0,1],-sg*fw);sh=Rc@(sh0-cl0)+cR@cl0+cT
    return sh
def arm(P,S,u,f,gx=None,**h):
    "u/f = retning på over-/underarm; gx = ønsket x for grepet (lukkes ved å vri underarmen inn/ut)"
    u=nrm(u);f=nrm(f);cR,cT=_bryst(P);G=cR@S0['sh'+S]+cT+(u+f)*.27
    for it in range(14):
        sh=skulder(P,S,G,**h);e=sh+u*MAN.la;w=e+f*MAN.lb
        if 'axis' in h:
            A=nrm(h['axis']);hd=nrm(f-A*(f@A))
            if 'hand' in h: hh=np.array(h['hand'],float);hw=h.get('hw',.7);hd=nrm(nrm(hh-A*(hh@A))*hw+hd*(1-hw))
            pn=-np.cross(A,hd)*X(S);G=w+hd*.082+pn*.030
        else: pn=nrm(h['palm']);hd=nrm(h.get('hand',f));hd=nrm(hd-pn*(hd@pn));G=w+hd*h.get('off',.085)+pn*.022
        if gx is not None and it<13: f=nrm(f+A3((gx-G[0])/.36,0,0))
    pole=e-(sh+w)/2
    return dict(at=G,pole=nrm(pole) if np.linalg.norm(pole)>.004 else nrm(u),**h)
def begge(P,u,f,gx=None,**h):
    "u,f,axis … gitt for venstre side, speiles til høyre"
    M=A3(-1,1,1);m=lambda v:np.array(v,float)*M
    return dict(L=arm(P,'L',u,f,gx,**h),R=arm(P,'R',m(u),m(f),None if gx is None else -gx,**{a:(m(b) if a in('axis','palm','hand') else b) for a,b in h.items()}))
def midt(H): return (H['L']['at']+H['R']['at'])/2
OVER=(-1,0,0);UNDER=(1,0,0)
def hofte(P,S='R'): # ledig hånd på hofta
    s=X(S);p=P.get('pitch',0);R=rot([1,0,0],p);return dict(at=lok(P['pelvis'],p,[s*.185,-.03,.075]),palm=R@A3(-s,0,.1),hand=R@A3(-s*.1,-.8,-.55),pole=R@A3(s*1,.55,0))
def mage(P,S='R'): # ledig hånd på magen
    s=X(S);p=P.get('pitch',0);R=rot([1,0,0],p);return dict(at=lok(P['pelvis'],p,[s*.03,-.155,.17]),palm=R@A3(0,1,0),hand=R@A3(-s*1,0,.15),pole=R@A3(s*1,.2,-.1))
# ---------- kroppsstillinger ----------
FB=lambda y=-.52,w=.27:both(lambda s:dict(at=[s*w,y,.075],toe=[s*.35,-1,0],pole=[s*.35,-.7,1]))
def ligg(k=None,L=1.25,y=.02,arch=-5):
    if k: k.bench([0,y,.46],L=L)
    return dict(pelvis=[0,-.18,.575],pitch=-90,spine=[arch],neck=6,feet=FB())
def gulv(k):
    k.mat_((0,.0),(.75,1.9));return dict(pelvis=[0,-.22,.128],pitch=-90,spine=[0],neck=4,feet=both(lambda s:dict(at=[s*.17,-.66,.09],toe=[s*.2,-1,0],pole=[s*.12,-.3,1])))
def staa(p=0,y=.02,split=0):
    f=stand(.15) if not split else {'L':dict(at=[.13,-split+.05,.075],pole=[.15,-1,0]),'R':dict(at=[-.13,split+.05,.105],toe=[-.12,-1,-.22],pole=[-.12,-1,0],ball=12)}
    return dict(pelvis=[0,y,.93 if not split else .905],pitch=p,spine=[0],neck=0,feet=f)
def sitt(k,rygg=0,z=.46):
    if rygg: k.bench([0,.10,z],ang=rygg);u=math.radians(rygg);b=A3(0,math.cos(u),math.sin(u));n=A3(0,-math.sin(u),math.cos(u));pel=A3(0,.10,z)+b*.075+n*.118;pel[2]=max(pel[2],z+.10);p=-(90-rygg)
    else: k.bench([0,.14,z],L=.95);pel=A3(0,.0,z+.105);p=0
    return dict(pelvis=pel,pitch=p,spine=[0],neck=0 if p>-20 else 8,feet=both(lambda s:dict(at=[s*.21,pel[1]-(.52 if rygg else .46),.075],toe=[s*.3,-1,0],pole=[s*.3,-1,.4])))
def skraaned(k,g=16):
    "nedoverskrå benk med fotruller; hodet lavest"
    u=math.radians(g);h=A3(0,math.cos(u),-math.sin(u));n=A3(0,math.sin(u),math.cos(u));pel=A3(0,-.20,.74);c=pel-n*.115+h*.20;R=np.stack([A3(1,0,0),h,n],1);k.box(c-n*.04,(.30,1.10,.08),R,'p',.025);k.box(c-n*.105,(.07,1.1,.05),R)
    for q in(-.44,.40): e=c+h*q-n*.12;k.box([0,e[1],e[2]/2],(.06,.06,e[2]));k.box([0,e[1],.022],(.48,.07,.045))
    kn=c-h*.62-n*.03;ru=A3(0,-.540,.640);k.cyl(c-h*.40-n*.10,ru,.025,mat='r');k.rulle(ru,w=.50,r=.055);an=kn+A3(0,-.20,-.31);k.cyl(ru,an+A3(0,.075,-.03),.022,mat='r');k.rulle(an+A3(0,-.105,.09),w=.50,r=.05);k.cyl(an+A3(0,.075,-.03),an+A3(0,-.105,.09),.018,mat='r')
    return dict(pelvis=pel,pitch=-90-g,spine=[0],neck=6,feet=both(lambda s:dict(at=[s*.14,an[1]-.01,an[2]],toe=[s*.1,-1,.10],pole=[s*.1,-.5,1])))
# ---------- utstyr ----------
def stolper(k,y=.60,h=1.04,x=.62):
    for e in(-1,1): k.box([e*x,y,h/2],(.06,.07,h));k.box([e*x,y,.03],(.08,.5,.06))
    k.box([0,y,.20],(2*x,.05,.06))
def stang(k,c,pl=(.16,),L=1.75): k.barbell(c,L=L,plates=pl)
def feste(k,y): # lavt stativ som strikk festes i
    k.box([0,y,.10],(.60,.07,.07))
    for e in(-1,1): k.box([e*.30,y,.5],(.07,.07,1.0));k.box([e*.30,y,.03],(.08,.5,.06))
def kort(k,c,w=.24,to=None): # kort kabelstang, to = retning mot kabelen
    c=A3(*c);d=nrm(to);k.cyl(c-A3(w,0,0),c+A3(w,0,0),.015);k.cyl(c,c+d*.07,.012);k.ball(c+d*.08,.018,'s');[k.ball(c+A3(e*w,0,0),.021,'g') for e in(-1,1)];return c+d*.09
def dhand(k,p,G,ax=OVER): # D-håndtak på kabel
    G=A3(*G);a=nrm(ax)*.06;d=nrm(A3(*p)-G);k.handle(G,ax,.12);k.tube([G+a,G+d*.10,G-a],.006,'s');k.cable(p,G+d*.10)
def tau(k,p,H,l=.23): # tau mellom kabel og hender
    g=midt(H);m=g+nrm(p-g)*l;k.cable(p,m);k.ball(m,.02,'s');k.rope(m,H['L']['at'],H['R']['at']);return m
def tauarm(P,u,f,gx,p,l=.23): # hender på tau, tommel mot kabelen
    H=begge(P,u,f,gx,axis=D(180))
    for _ in range(3):
        g=midt(H);m=g+nrm(p-g)*l;q=nrm(m-H['L']['at']);fu=nrm(f);ax=nrm(q-fu*(q@fu)*.6);H=begge(P,u,f,gx,axis=ax)
    return H
def manual1(k,P,u,f,opp=(0,0,1),gx=.045): # én manual holdt med begge hender under øverste skive
    d=nrm(opp);q=nrm(np.cross([1,0,0],d));q=-q if q@nrm(f)<-.02 else q
    H=begge(P,u,f,gx,palm=d,hand=nrm(A3(-1,0,0)*.75+q*.65),off=.07,curl=.25);c=midt(H)-d*.068;k.dumbbell(c,d,L=.34,r=.075);return H
def manualer(k,H,L=.29,r=.06):
    for S in 'LR': k.dumbbell(H[S]['at'],H[S]['axis'],L=L,r=r)
TM=dict(triceps=1,underarm=.3);PM=dict(triceps=1,bryst=.6,fdelt=.45)
# ================= KABEL: PUSHDOWN =================
def pushdown(k,t,typ):
    P=staa(9,.05);P['neck']=3;p=k.tower(0,-.74,2.05,lift=.02+.40*t);u=D(13-3*t,.10)
    f=D(mix(116,12,t))
    if typ=='tau': H=tauarm(P,u,f,.05+.13*t*t,p,.25);tau(k,p,H,.25)
    elif typ in('v1','v2'):
        w=.085 if typ=='v1' else .15;H=begge(P,u,f,w,axis=D(180))
        for _ in range(3): g=midt(H);n=nrm(p-g);m=g+n*(.15 if typ=='v1' else .085);H=begge(P,u,f,w,axis=nrm(m-H['L']['at']))
        k.cable(p,m);k.ball(m,.022,'s');k.vbar(m,H['L']['at'],H['R']['at'])
        for S in 'LR': k.ball(H[S]['at']+nrm(H[S]['at']-m)*.055,.021,'g')
    else:
        H=begge(P,u,f,.17 if typ=='over' else .15,axis=OVER if typ=='over' else UNDER);c=midt(H);k.cable(p,kort(k,c,.25,p-c))
    P['hands']=H;return P
for n,ty,az in(('Triceps pushdown','over',112),('Rope pushdown','tau',62),('Reverse grip triceps pushdown','under',112),('Cable triceps pushdown with v bar','v1',68),('Triceps pushdown (V-bar attachment)','v2',118)):
    ex(n,TM,az,8,OPP,.75)(lambda k,t,ty=ty:pushdown(k,t,ty))
# ================= OVER HODET =================
def overhode(t,ned=292): return D(172-4*t),D(mix(177,ned,t)) # t=0 strak, t=1 bak hodet
@ex('Overhead cable triceps extension',TM,75,7,OPP,.2)
def _(k,t):
    q=1-t;P=staa(24,.06,.20);P['neck']=-10;p=k.tower(0,1.35,.95,face=(0,-1,0),lift=.02+.35*t);H=tauarm(P,D(150,.05),D(mix(155,280,q)),.13-.07*q,p,.22);tau(k,p,H,.22);P['hands']=H;return P
@ex('Cable one arm low-pulley triceps extension',TM,118,7,OPP,.2)
def _(k,t):
    q=1-t;P=staa(8,.02,.16);p=k.tower(.2,1.45,.22,face=(0,-1,0),lift=.02+.35*t);h=arm(P,'L',D(166,.02),D(mix(172,304,q),-.12*q),axis=OVER);dhand(k,p,h['at']);P['hands']=dict(L=h,R=hofte(P));return P
@ex('Sled overhead triceps extension',dict(triceps=1,underarm=.3,mage=.3),78,8,OPP,.8)
def _(k,t):
    q=1-t;P=staa(22,.02,.22);P['neck']=-10;H=begge(P,D(151,.08),D(mix(155,276,q)),.24,axis=OVER);g=H['L']['at'];y=.25+g[1]+math.sqrt(2.0**2-(g[0]-.30)**2-(g[2]-.50)**2);k.slede([0,y,0],h=.8)
    for S in 'LR': G=H[S]['at'];b=A3(X(S)*.30,y-.25,.50);d=nrm(b-G);fa=nrm(G-A3(X(S)*.2,-.1,1.35));d=nrm(d+nrm(d-fa*(d@fa))*1.6);k.handle(G,OVER,.12);k.tube([G+A3(-.06,0,0),G+d*.10,G+A3(.06,0,0)],.007,'t');k.band(G+d*.10,b,.008);k.cyl(b-A3(0,0,.44),b+A3(0,0,.03),.018,mat='r')
    P['hands']=H;return P
@ex('Speed band overhead triceps',TM,68,7,[.6,.15,.9,.15],.25)
def _(k,t):
    q=1-t;P=staa(8,.02,.20);H=begge(P,D(164,.04),D(mix(167,300,q)),.10,axis=OVER);y=1.55
    for S in 'LR': k.band(H[S]['at']+A3(0,.045,0),A3(X(S)*.17,y,.10),.009)
    k.cyl(H['L']['at']+A3(.05,0,0),H['R']['at']-A3(.05,0,0),.011,mat='a');[k.cyl(H[S]['at'],H[S]['at']+A3(0,.045,0),.011,mat='a') for S in 'LR'];k.cyl([-.18,y,.10],[.18,y,.10],.011,mat='a');feste(k,y+.06);P['hands']=H;return P
@ex('Overhead dumbbell extension',TM,62,7,NED,.8)
def _(k,t): P=staa(-1,.02);P['hands']=manual1(k,P,*overhode(t,300),D(180-10*t));return P
@ex('Dumbbell seated two-arm triceps extension',TM,122,9,NED,.7)
def _(k,t):
    P=sitt(k);P['pitch']=2;u,f=overhode(t,304);H=begge(P,u+A3(.06,0,0),f,.095,axis=D(mix(270,385,t)));manualer(k,H);P['hands']=H;return P
@ex('Dumbbell seated triceps press',TM,58,9,NED,.8)
def _(k,t):
    k.sete([0,0,.46],w=.38,rygg=True,ang=86,h=.42);P=dict(pelvis=[0,.045,.565],pitch=1,spine=[0],neck=0,feet=both(lambda s:dict(at=[s*.21,-.42,.075],toe=[s*.3,-1,0],pole=[s*.3,-1,.4])));P['hands']=manual1(k,P,*overhode(t,300),D(180-10*t));return P
def enarm(k,t,sit):
    P=sitt(k) if sit else staa(0,.02);u,f=overhode(t,306);f=nrm(f+A3(-.22*t,0,0));ax=OVER if sit else D(mix(270,390,t));h=arm(P,'L',u,f,axis=ax);k.dumbbell(h['at'],ax,L=.29,r=.06);P['hands']=dict(L=h,R=mage(P) if sit else hofte(P));return P
ex('Dumbbell one-arm triceps extension',TM,120,7,NED,.75)(lambda k,t:enarm(k,t,0))
ex('Dumbbell seated one arm triceps extension',TM,60,8,NED,.75)(lambda k,t:enarm(k,t,1))
@ex('Kettlebell overhead triceps extension',dict(triceps=1,underarm=.3,mage=.3),70,7,NED,.8)
def _(k,t): P=staa(-1,.02);H=begge(P,*overhode(t,300),.05,axis=OVER);k.kettlebell(midt(H),down=D(mix(292,364,t)));P['hands']=H;return P
@ex('Standing overhead barbell triceps extension',dict(triceps=1,underarm=.3,fdelt=.3),55,7,NED,.75)
def _(k,t): P=staa(-1,.02);H=begge(P,*overhode(t,304),.15,axis=OVER);stang(k,midt(H),(.14,),1.6);P['hands']=H;return P
@ex('Barbell seated overhead triceps extension',TM,122,9,NED,.75)
def _(k,t): P=sitt(k);H=begge(P,*overhode(t,304),.15,axis=OVER);stang(k,midt(H),(.14,),1.6);P['hands']=H;return P
@ex('Standing towel triceps extension',TM,132,7,OPP,.8)
def _(k,t): # håndkle bak ryggen, nederste hånd holder igjen
    q=1-t;P=staa(2,.02);h=arm(P,'L',D(170,-.05),D(mix(178,268,q),-.30-.15*q),axis=D(mix(290,350,q)));G=h['at'];b=A3(-.02,.205,G[2]-.80+.05*q)
    k.tube([G+nrm(G-b)*.07,G,mix(G,b,.5)+A3(0,.02,0),b,b-A3(0,0,.12)],.017,'p');P['hands']=dict(L=h,R=dict(at=b,axis=[0,0,1],hand=[1,.1,0],pole=[-1,.5,-.25]));return P
@ex('Machine triceps extension',TM,62,9,OPP,.6)
def _(k,t):
    k.sete([0,.03,.475],d=.34,rygg=True,ang=88,h=.66);P=dict(pelvis=[0,.045,.585],pitch=0,spine=[0],neck=4,feet=both(lambda s:dict(at=[s*.20,-.42,.075],toe=[s*.25,-1,0],pole=[s*.25,-1,.4])))
    u=D(78,-.12);H=begge(P,u,D(mix(182,84,t)),.15,axis=OVER);e=A3(0,-.31,.97);k.box([0,e[1]+.075,e[2]-.090],(.50,.24,.07),rot([1,0,0],-8),'p',.025);k.box([0,e[1]+.02,(e[2]-.12)/2],(.07,.07,e[2]-.12));k.box([0,(e[1]+.22)/2,.03],(.09,.75,.06))
    for s in(1,-1): v=A3(s*.31,e[1],e[2]);g=H['L' if s>0 else 'R']['at'];k.arm(v,[s*.31,g[1],g[2]]);k.cyl([s*.31,g[1],g[2]],[s*.09,g[1],g[2]],.016,mat='g');k.cyl([s*.24,e[1],e[2]-.10],v,.02,mat='r')
    k.stabel(0,.62,lift=.28*t,h=1.45,face=(0,-1,0));k.box([0,.40,.03],(.09,.5,.06));P['hands']=H;return P
# ================= LIGGENDE =================
def skull(k,t,P,w=.13,ax=OVER,u=(183,186),f=(186,286),pl=(.15,),L=1.6,eq='stang',x=.0):
    H=begge(P,D(mix(*u,t),x),D(mix(*f,t)),w,axis=ax);c=midt(H)
    if eq=='stang': stang(k,c,pl,L)
    else: k.ez(c,L=1.25,plates=pl,fw=D(mix(*f,t)))
    P['hands']=H;return P
ex('Skull crusher',TM,62,14,NED,.8)(lambda k,t:skull(k,t,ligg(k),.16))
ex('EZ-bar skullcrusher',dict(triceps=1,underarm=.35),48,16,NED,.8)(lambda k,t:skull(k,t,ligg(k),.14,u=(184,192),f=(187,296),eq='ez'))
ex('Lying close-grip barbell triceps press to chin',TM,62,14,NED,.8)(lambda k,t:skull(k,t,ligg(k),.09,u=(183,162),f=(186,284)))
ex('Lying close-grip barbell triceps extension behind the head',TM,72,12,OPP,.25)(lambda k,t:skull(k,1-t,ligg(k,L=1.10,y=-.05),.09,u=(243,243),f=(247,335),x=-.05))
ex('Old school reverse extension',dict(triceps=1,lats=.4,bryst=.3),70,13,[1.7,.25,1.2,.35],.8)(lambda k,t:skull(k,t,ligg(k,L=1.10,y=-.05),.15,ax=UNDER,u=(183,244),f=(187,330)))
@ex('Band skull crusher',TM,66,13,OPP,.75)
def _(k,t):
    q=1-t;P=ligg(k);H=begge(P,D(186),D(mix(186,284,q)),.12,axis=OVER)
    for S in 'LR': s=X(S);k.band(H[S]['at'],[s*.10,1.18,.10],.009);k.cyl(H[S]['at']-A3(s*.05,0,0),H[S]['at']+A3(s*.05,0,0),.012,mat='a')
    k.cyl([-.11,1.18,.10],[.11,1.18,.10],.011,mat='a');feste(k,1.24);P['hands']=H;return P
@ex('Cable lying triceps extension',TM,66,13,OPP,.75)
def _(k,t):
    q=1-t;P=ligg(k);p=k.tower(0,1.42,.20,face=(0,-1,0),lift=.02+.35*t);H=begge(P,D(186),D(mix(186,288,q)),.12,axis=OVER);c=midt(H);k.cable(p,kort(k,c,.20,p-c));P['hands']=H;return P
@ex('Low cable triceps extension',TM,66,13,OPP,.75)
def _(k,t):
    q=1-t;P=gulv(k);p=k.tower(0,1.40,.20,face=(0,-1,0),lift=.02+.35*t);H=tauarm(P,D(186,.03),D(mix(186,290,q)),.12-.05*q,p,.2);tau(k,p,H,.2);P['hands']=H;return P
@ex('Dumbbell lying two arm triceps extension',TM,55,15,NED,.75)
def _(k,t): P=ligg(k);a=mix(186,292,t);H=begge(P,D(184,.02),D(a),.19,axis=D(a+90));manualer(k,H);P['hands']=H;return P
@ex('Dumbbell triceps extension (pronated grip)',TM,48,16,NED,.75)
def _(k,t): P=ligg(k);H=begge(P,D(184,.02),D(mix(186,290,t)),.21,axis=OVER);manualer(k,H);P['hands']=H;return P
@ex('Lying dumbbell tricep extension',TM,66,14,NED,.8)
def _(k,t): P=ligg(k,L=1.12,y=-.045);P['hands']=manual1(k,P,D(mix(184,212,t)),D(mix(187,300,t)),D(mix(182,168,t)));return P
def enliggende(k,t,typ):
    P=ligg(k);u=D(183,-.02)
    if typ=='ansikt': f=nrm(A3(-.88*math.sin(.10+1.57*t),.05+.35*t,math.cos(.10+1.57*t)));ax=A3(0,1,0)
    elif typ=='pro': f=nrm(D(mix(186,288,t))+A3(-.30*t,0,0));ax=A3(*OVER)
    else: f=nrm(D(mix(186,290,t))+A3(.06*t,0,0));ax=A3(*UNDER)
    ax=nrm(ax-f*(ax@f));h=arm(P,'L',u,f,axis=ax);k.dumbbell(h['at'],ax,L=.29,r=.06);P['hands']=dict(L=h,R=mage(P));return P
ex('Dumbbell lying triceps extension across face',TM,40,18,NED,.7)(lambda k,t:enliggende(k,t,'ansikt'))
ex('Dumbbell single arm pronated triceps extension',TM,58,15,NED,.75)(lambda k,t:enliggende(k,t,'pro'))
ex('Dumbbell single arm supinated triceps extension',TM,58,15,NED,.75)(lambda k,t:enliggende(k,t,'sup'))
@ex('Chain handle extension',TM,52,14,NED,.7)
def _(k,t):
    P=ligg(k);a=mix(186,285,t);H=begge(P,D(184,.06),D(a),.24,axis=D(a+90))
    for S in 'LR':
        G=H[S]['at'];ax=H[S]['axis'];k.handle(G,ax,.13);v=G+A3(X(S)*.055,0,-.085);k.tube([G-ax*.06,v,G+ax*.06],.006,'s')
        for i in range(12): z=G[2]-.11-i*.050;fl=z<.025;k.ball([G[0]+X(S)*(.055+(.028*(i%4) if fl else 0)),G[1]+(.03*(i%3) if fl else 0),max(.025,z)],.023,'s')
    P['hands']=H;return P
@ex('Tate press',dict(triceps=1,bryst=.4,fdelt=.3),30,20,NED,.8)
def _(k,t):
    P=ligg(k);r=math.radians(mix(3,62,t));f=A3(-math.sin(r),0,math.cos(r));ax=A3(-math.cos(r),0,-math.sin(r));H=begge(P,nrm(mix([.10,0,1],[.86,-.20,.55],t)),f,axis=ax);manualer(k,H,.28,.058);P['hands']=H;return P
# ================= SKRÅBENK =================
ex('Incline barbell triceps extension',TM,60,9,NED,.8)(lambda k,t:skull(k,t,sitt(k,48),.14,u=(186,190),f=(188,292)))
@ex('Cable incline triceps extension',TM,68,9,OPP,.25)
def _(k,t):
    q=1-t;P=sitt(k,48);p=k.tower(0,1.48,1.75,face=(0,-1,0),lift=.02+.35*t);H=begge(P,D(176),D(mix(165,275,q)),.12,axis=OVER);c=midt(H);k.cable(p,kort(k,c,.20,p-c));P['hands']=H;return P
ex('Barbell decline EZ-bar triceps extension',TM,62,13,NED,.8)(lambda k,t:skull(k,t,skraaned(k),.14,u=(186,196),f=(188,296),eq='ez'))
@ex('Decline dumbbell triceps extension',TM,55,14,NED,.8)
def _(k,t): P=skraaned(k);a=mix(188,298,t);H=begge(P,D(188,.02),D(a),.19,axis=D(a+90));manualer(k,H);P['hands']=H;return P
@ex('Decline close-grip bench to skull crusher',dict(triceps=1,bryst=.6,fdelt=.35),62,13,[2.4,.3,2.4,.3],1)
def _(k,t): # bryst -> strak -> panne
    P=skraaned(k);T=[0,.5,1];u=np.interp(t,T,[74,186,196]);f=np.interp(t,T,[200,188,294]);x=np.interp(t,T,[.35,0,0]);H=begge(P,D(u,x),D(f),.11,axis=OVER);stang(k,midt(H),(.16,),1.6);P['hands']=H;return P
# ================= PRESS =================
def press(P,t,w=.16,top=(.315,1.225),bot=(.125,.758),pole=(.55,-.75,-.6),ax=OVER,buk=.02):
    c=mix([0,*top],[0,*bot],t);c[1]-=buk*math.sin(math.pi*t);P['hands']=both(lambda s:dict(at=[s*w,c[1],c[2]],axis=[s*ax[0],0,0],pole=[s*pole[0],pole[1],pole[2]],hand=[0,0,1]));return c
@ex('Close-grip bench press',PM,55,14,NED,.7)
def _(k,t): P=ligg(k,arch=-8);stolper(k);k.barbell(press(P,t,.15),L=2.0,plates=(.20,));return P
@ex('Barbell reverse triceps bench press',PM,40,16,NED,.7)
def _(k,t): P=ligg(k,arch=-8);stolper(k);k.barbell(press(P,t,.21,(.30,1.215),(.10,.758),(.45,-.9,-.5),UNDER),L=2.0,plates=(.20,));return P
@ex('Bench press (powerlifting)',dict(bryst=1,triceps=.9,fdelt=.55,ovrerygg=.35),62,12,[1.5,.4,.95,.35],.7)
def _(k,t): P=ligg(k,arch=-28);P['pelvis']=[0,-.15,.585];P['pitch']=-76;P['neck']=18;P['feet']=FB(-.36,.31);stolper(k,.62);k.barbell(press(P,t,.40,(.29,1.17),(.15,.768),(1,-.4,-.8)),L=2.1,plates=(.225,.225,.18));return P
@ex('Bench press with chains',PM,48,13,NED,.35)
def _(k,t): P=ligg(k,arch=-8);stolper(k,.62);c=press(P,t,.30,(.31,1.195),(.13,.758),(1,-.55,-.7));k.barbell(c,L=2.0,plates=(.20,));k.chain(c,x=.925,n=17);return P
@ex('Board press',PM,58,14,NED,.9)
def _(k,t):
    P=ligg(k,arch=-8);stolper(k,.62);k.barbell(press(P,t,.27,(.31,1.205),(.14,.822),(1,-.55,-.7)),L=2.0,plates=(.225,))
    for i in range(2): k.box([0,.17,.745+i*.04],(.13,.36 if i==0 else .30,.038),mat='a',bev=.004)
    return P
@ex('Pin press',PM,62,11,[1.0,.4,1.4,.4],0)
def _(k,t):
    P=ligg(k,arch=-8);pz=.93;k.barbell(press(P,1-t,.27,(.31,1.205),(.26,pz+.032),(1,-.55,-.7)),L=2.0,plates=(.225,))
    for e in(-1,1):
        k.box([e*.60,.62,.80],(.07,.07,1.6));k.box([e*.60,.35,.03],(.08,1.0,.06));k.cyl([e*.60,-.02,pz],[e*.60,.66,pz],.018,mat='a');k.box([e*.60,.62,pz],(.09,.09,.10),mat='a')
    k.box([0,.62,1.57],(1.27,.07,.07));k.box([0,.62,.20],(1.2,.05,.06));return P
@ex('Reverse band bench press',PM,56,10,NED,.7)
def _(k,t):
    P=ligg(k,arch=-8);c=press(P,t,.27,(.31,1.205),(.13,.758),(1,-.55,-.7));k.barbell(c,L=2.0,plates=(.225,))
    for e in(-1,1):
        k.box([e*.60,.62,1.05],(.07,.07,2.1));k.box([e*.60,.45,.03],(.08,1.0,.06));k.box([e*.60,.40,2.07],(.06,.50,.06))
        for d in(-.03,.03): k.band([e*.60,.25+d,2.05],[e*.60,c[1]+d*.4,c[2]],.009)
        k.cyl([e*.60,.21,2.06],[e*.60,.29,2.06],.045,mat='a')
    k.box([0,.62,2.07],(1.27,.07,.07));return P
@ex('Smith machine close-grip bench press',PM,50,12,NED,.7)
def _(k,t): P=ligg(k,arch=-8);k.smith(press(P,t,.15,(.17,1.225),(.17,.758),buk=0),plates=(.20,),h=2.0);return P
@ex('Close-grip EZ-bar press',PM,46,16,NED,.7)
def _(k,t): P=ligg(k,arch=-6);k.ez(press(P,t,.12),L=1.3,plates=(.17,.17),fw=(0,0,1));return P
@ex('Close-grip dumbbell press',PM,46,16,NED,.7)
def _(k,t):
    P=ligg(k,arch=-6);c=mix([0,.315,1.215],[0,.185,.80],t);P['hands']=both(lambda s:dict(at=[s*.066,c[1],c[2]],axis=[0,1,0],pole=[s*.7,-.6,-.5],hand=[0,0,1]));manualer(k,P['hands'],.31,.064);return P
@ex('JM press',dict(triceps=1,bryst=.45,fdelt=.3),62,14,NED,.85)
def _(k,t): P=ligg(k);stolper(k,.64);H=begge(P,D(mix(183,110,t),.10),D(mix(186,247,t)),.17,axis=OVER);stang(k,midt(H),(.20,),2.0);P['hands']=H;return P
@ex('Floor press with chains',PM,50,13,NED,.35)
def _(k,t): P=gulv(k);c=press(P,t,.27,(.28,.822),(.13,.385),(1,-.6,-.12));k.barbell(c,L=2.0,plates=(.20,));k.chain(c,x=.925,n=11);return P
# ================= KICKBACK / FORAN BØYD =================
def kick(k,P,t,S,x=.22,up=None): # overarmen ligger stille langs kroppen, underarmen går fra rett ned til strak arm
    b=-P['pitch']-4 if up is None else up;s=X(S);a=mix(b+90,b,t);h=arm(P,S,D(b,s*x),D(a,s*mix(x*.6,x,t)),axis=D(a+90));k.dumbbell(h['at'],h['axis'],L=.29,r=.06);return h
KM=dict(triceps=1,bdelt=.35)
@ex('Triceps kickback',KM,76,9,OPP,.9)
def _(k,t):
    k.bench([-.14,.10,.41],L=1.25);P=dict(pelvis=[0,.27,.865],pitch=78,spine=[0],neck=-18,feet=dict(L=dict(at=[.17,.38,.075],toe=[.2,-1,0],pole=[.2,-1,0]),R=dict(at=[-.14,.53,.49],toe=[0,1,-.05],sole=[0,.05,1],pole=[-.05,-1,-.6])))
    P['hands']=dict(L=kick(k,P,t,'L'),R=flat([-.17,-.24,.432],pole=[-.6,1,0]));return P
def staakick(k,t,to):
    P=dict(pelvis=[0,.20,.85],pitch=66,spine=[2],neck=-22,feet=stand(.13,0));H=dict(L=kick(k,P,t,'L',.42 if to else .22))
    if to: H['R']=kick(k,P,t,'R',.42)
    else: P['feet']=dict(L=dict(at=[.13,.20,.075],pole=[.15,-1,0]),R=dict(at=[-.14,-.18,.075],pole=[-.15,-1,0]));H['R']=flat([-.14,-.055,.585],palm=(0,.25,-1),hand=(.2,-1,-.3),pole=(-1,.2,.2))
    P['hands']=H;return P
ex('Dumbbell bent-over one arm triceps extension',KM,78,8,OPP,.9)(lambda k,t:staakick(k,t,0))
ex('Dumbbell bent-over two arm triceps extension',KM,58,8,OPP,.9)(lambda k,t:staakick(k,t,1))
def sittkick(k,t,to):
    k.bench([0,.38,.46],L=.95);P=dict(pelvis=[0,.06,.565],pitch=60,spine=[6],neck=-20,feet=both(lambda s:dict(at=[s*.13,-.36,.075],toe=[s*.15,-1,0],pole=[s*.12,-1,.4])));H=dict(L=kick(k,P,t,'L',.34,-62))
    H['R']=kick(k,P,t,'R',.34,-62) if to else flat([-.145,-.445,.42],palm=(0,1,.1),hand=(.25,0,-1),pole=(-1,.4,.3));P['hands']=H;return P
ex('Seated bent-over one-arm dumbbell triceps extension',KM,76,9,OPP,.9)(lambda k,t:sittkick(k,t,0))
ex('Seated bent-over two-arm dumbbell triceps extension',KM,56,10,OPP,.9)(lambda k,t:sittkick(k,t,1))
# ================= KNELENDE KABEL =================
@ex('Kneeling cable triceps extension',TM,72,12,OPP,.8)
def _(k,t):
    q=1-t;P=dict(pelvis=[0,.32,.50],pitch=75,spine=[0],neck=4,feet=both(lambda s:dict(at=[s*.14,.78,.075],toe=[0,1,-.12],sole=[0,.1,1],pole=[s*.1,-1,-.6])));p=k.tower(0,1.35,2.1,face=(0,-1,0),lift=.02+.30*t)
    k.mat_((0,.55),(.6,.8));H=tauarm(P,D(58,-.10),D(mix(88,158,q)),.12-.04*q,p,.22);k.bench([0,-.72,.45],L=.90,wid=.42);tau(k,p,H,.22);P['hands']=H;return P
@ex('Cable kneeling triceps concentration extension',TM,38,8,OPP,.8)
def _(k,t):
    P=dict(pelvis=[0,.16,.50],pitch=34,spine=[8,0,0],neck=-8,feet=dict(L=dict(at=[.27,-.27,.075],toe=[.35,-1,0],pole=[.5,-1,.3]),R=dict(at=[-.13,.60,.075],toe=[0,1,-.12],sole=[0,.1,1],pole=[-.12,-1,-.6])))
    p=k.tower(-.55,-1.0,2.05,face=(.35,1,0),lift=.02+.35*t);h=arm(P,'L',D(16,-.16),D(mix(128,10,t),-.22),axis=OVER);dhand(k,p,h['at']);P['hands']=dict(L=h,R=hofte(P));return P
# ================= KROPPSVEKT =================
def planke(fot,p): # rett kropp som vipper om tærne; fot=(y,z) for ankelen, p = helning (90 = vannrett)
    A=A3(0,fot[0],fot[1]);r=math.radians(p);return dict(pelvis=A+A3(0,-math.sin(r),math.cos(r))*.868,pitch=p,spine=[0],neck=-6,feet=both(lambda s:dict(at=[s*.09,*fot],toe=D(p-75),sole=D(p-165),pole=D(p),ball=max(0,min(80,p-10)))))
def pushup(t,y,z,w,p,pole,hand=(0,-1,0)):
    P=planke((.86,.19),mix(*p,t));P['hands']=both(lambda s:flat([s*w,y,z],(0,0,-1),[s*hand[0],hand[1],hand[2]],[s*pole[0],pole[1],pole[2]]));return P
BM=dict(triceps=1,bryst=.6,fdelt=.4,mage=.3)
@ex('Close triceps push-up',BM,52,10,NED,.7)
def _(k,t): return pushup(t,-.37,.032,.055,(71.3,84.8),(.75,1,.2),(-.55,-1,0))
@ex('Incline push-up close-grip',BM,62,9,NED,.7)
def _(k,t): k.bench([0,-.42,.46],L=1.2,wid=.36,head=(1,0,0));return pushup(t,-.31,.482,.075,(50,65),(.5,1,-.1))
@ex('Close-grip push-up off of a dumbbell',BM,55,9,NED,.65)
def _(k,t): k.dumbbell([0,-.34,.17],(0,0,1),L=.34,r=.085);return pushup(t,-.34,.362,.035,(55,72),(.8,1,0),(-.7,-1,0))
@ex('Body-up',dict(triceps=1,mage=.6,underarm=.4,fdelt=.3),70,9,OPP,.5)
def _(k,t): k.mat_((0,.0),(.75,2.1));return pushup(1-t,-.785,.036,.20,(71.8,83.1),(.15,1,-.6))
@ex('Body tricep press',dict(triceps=1,mage=.4,underarm=.3),106,8,NED,.8)
def _(k,t):
    P=planke((.86,.182),mix(43,61,t));z=1.02;y=-.665;k.rack(.62,y,1.7);k.cyl([-.72,y,z],[.72,y,z],.0155)
    for e in(-1,1): k.box([e*.62,y+.05,z-.02],(.05,.07,.05),mat='a')
    P['hands']=both(lambda s:dict(at=[s*.17,y,z],axis=[-s,0,0],pole=[s*.12,-.45,-1]));return P
def dipkropp(pz,y,p): return dict(pelvis=[0,y,pz],pitch=p,spine=[4],neck=-4-p*.4,feet=both(lambda s:dict(at=[s*.07,y+.40,pz-.62],toe=[0,.35,-1],sole=[0,1,.35],pole=[s*.12,-1,-.3])))
@ex('Dips',PM,52,8,NED,.75)
def _(k,t):
    P=dipkropp(mix(1.325,1.10,t),mix(.03,.11,t),mix(4,20,t));k.dipbars(1.22,.27,-.35,.40);P['hands']=both(lambda s:dict(at=[s*.27,0,1.22],axis=[0,-1,0],pole=[s*.25,1,.1],hand=[0,0,-1]));return P
def ringer(k,w,z,top): # ringene henger på skrå utover, underarmen går på innsiden
    v=nrm(A3(.55,0,1))
    for s in(1,-1):
        M=A3(s,1,1);g=A3(s*w,0,z);u=v*M;k.tube([g+u*(.105-.105*math.cos(q))+A3(0,.105*math.sin(q),0) for q in np.linspace(0,2*math.pi,15)],.015,'t');k.cyl([s*(w+.24),0,top],g+u*.21,.008,mat='a')
@ex('Ring dips',dict(PM,mage=.3),45,8,NED,.7)
def _(k,t):
    P=dipkropp(mix(1.325,1.11,t),mix(.03,.11,t),mix(4,20,t));w=mix(.25,.29,t);ringer(k,w,1.22,2.30);k.box([0,0,2.33],(1.5,.08,.08));[k.box([e*.75,0,1.18],(.08,.08,2.37)) for e in(-1,1)];[k.box([e*.75,0,.03],(.09,1.0,.06)) for e in(-1,1)]
    a=math.radians(mix(20,0,t));P['hands']=both(lambda s:dict(at=[s*w,0,1.22],axis=[s*math.sin(a),-math.cos(a),0],pole=[s*.3,1,.1],hand=[0,0,-1]));return P
@ex('Bench dips',dict(triceps=1,fdelt=.45,bryst=.35),70,8,NED,.75)
def _(k,t):
    k.bench([0,.17,.46],L=1.15,wid=.34,head=(1,0,0));P=dict(pelvis=[0,mix(-.155,-.19,t),mix(.485,.29,t)],pitch=mix(-2,4,t),spine=[2],neck=0,feet=both(lambda s:dict(at=[s*.11,-.90,.075],toe=[s*.12,-.75,.75],sole=[0,-.75,-.75],pole=[s*.1,-.3,1])));P['hands']=both(lambda s:flat([s*.22,.035,.478],(0,0,-1),(0,-1,0),(s*.15,1,.1)));return P
@ex('Machine dips',PM,58,9,OPP,.6)
def _(k,t):
    k.sete([0,.04,.51],w=.34,d=.32,rygg=True,ang=86,h=.66);P=dict(pelvis=[0,.045,.625],pitch=3,spine=[2],neck=2,feet=both(lambda s:dict(at=[s*.19,-.40,.075],toe=[s*.25,-1,0],pole=[s*.25,-1,.4])));v=A3(.30,.62,.92);a=math.radians(mix(12,35,t));g=v+A3(0,-math.cos(a),-math.sin(a))*.68
    for s in(1,-1): M=A3(s,1,1);k.arm(v*M,(g+A3(0,.10,.06))*M);k.cyl((g+A3(0,.10,.06))*M,(g+A3(0,.09,0))*M,.018,mat='r');k.cyl((g+A3(0,.09,0))*M,(g-A3(0,.07,0))*M,.017,mat='g');k.box([s*.30,.62,.46],(.06,.06,.92))
    k.box([0,.62,.92],(.60,.05,.05));k.box([0,.62,.03],(.68,.08,.06));k.box([0,.42,.03],(.09,.45,.06));k.stabel(0,.86,lift=.28*t,h=1.4,face=(0,-1,0));P['hands']=both(lambda s:dict(at=g*A3(s,1,1),axis=[0,-1,0],pole=[s*.35,1,.1],hand=[0,-.2,-1]));return P
