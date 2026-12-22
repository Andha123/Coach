from lib import *
from bake import MAN
sin=lambda g:math.sin(math.radians(g));cos=lambda g:math.cos(math.radians(g))
D=lambda a:A3(0,-sin(a),-cos(a)) # retning i yz: 0=ned, 90=fram, 180=opp
ip=lambda t,*p:float(np.interp(t,np.linspace(0,1,len(p)),p))
ipv=lambda t,*p:A3(*[ip(t,*[q[i] for q in p]) for i in range(3)])
glatt=lambda x:(lambda u:u*u*(3-2*u))(min(1,max(0,x)))
O0=(MAN.seg['hiL']+MAN.seg['hiR'])/2
class Kr:
    "kroppens posisjon: hip/br/ho(p) gir verdenspunkt for et punkt målt fra hoftesenteret i stående stilling; hR/bR/oR er rotasjonene"
    def __init__(s,pel=(0,0,0),pitch=0,spine=(0,0,0),neck=0,yaw=0,roll=0,fest=None):
        spine=(list(spine)+[0,0])[:3];s.a=dict(pitch=pitch,spine=spine,neck=neck,yaw=yaw,roll=roll);pel=A3(*pel);s.regn(pel)
        if fest: s.regn(pel+A3(*fest[1])-s.br(fest[0])) # fest=(punkt på brystkassa, verdenspunkt)
    def regn(s,pel):
        a=s.a;R=rot([0,0,1],a['yaw'])@rot([0,1,0],a['roll'])@rot([1,0,0],a['pitch']);s.pel=pel;s.hR=R;fx,lt,tw=a['spine'];T=pel-R@O0
        for b,w in zip(('spine05','spine04','spine03','spine02','spine01'),(.18,.24,.24,.2,.14)):
            h=MAN.H[b];o=R@h+T;R=R@rot([1,0,0],fx*w)@rot([0,1,0],lt*w)@rot([0,0,1],tw*w);T=o-R@h
        s.bR=R;s.bT=T;nf=(list(np.atleast_1d(a['neck']))+[0,0])[:3]
        for b,w in zip(('neck01','neck02','neck03','head'),(.25,.25,.2,.3)):
            h=MAN.H[b];o=R@h+T;R=R@rot([1,0,0],nf[0]*w)@rot([0,0,1],nf[1]*w);T=o-R@h
        s.oR=R;s.oT=T
    def hip(s,p): return s.pel+s.hR@A3(*p)
    def br(s,p): return s.bR@(O0+A3(*p))+s.bT
    def ho(s,p): return s.oR@(O0+A3(*p))+s.oT
    def sk(s,g): return s.br([g*.195,-.02,.455])
    def ut(s,hands,feet): return dict(pelvis=list(s.pel),hands=hands,feet=feet,**s.a)
def bein(K,g,a,k,pf=0,ab=0,ut=0,inn=0,R=None):
    "bein ut fra hofta: a=lårvinkel (i kroppens/verdens yz-plan), k=knebøy, pf=strekk i ankel, ab=ut til siden, ut=knær fra hverandre. R=None: verdensvinkler"
    B=np.eye(3) if R is None else R;Q=B@rot([0,0,1],g*ut)@rot([0,1,0],-g*ab);h=K.hip([g*.11,0,0]);kn=h+Q@D(a)*.428;Q2=Q@rot([0,0,1],-g*inn);an=kn+Q2@D(a-k)*.438
    return dict(at=list(an),pole=list(Q@D(a+90)),toe=list(Q2@D(a-k+90-pf)),sole=list(Q2@D(a-k-pf)))
def bak(K,g,opp=0): "hånd ved bakhodet/øret";return flat(K.ho([g*.105,.045,.665]),palm=K.oR@A3(-g*.75,-.6,0),hand=K.oR@A3(-g*.35,.45,.6),pole=K.oR@A3(g*1,-.15+opp,-.1),off=.07)
def motkne(K,g,F,t): # bak(), men albuen peker mot motsatt kne når t går mot 1
    S='R' if g>0 else 'L';h=K.hip([-g*.11,0,0]);kn=MAN.ik(h,A3(*F[S]['at']),.428,.438,A3(*F[S]['pole']))[0];b=bak(K,g);b['pole']=list(mix(b['pole'],nrm(kn-(K.sk(g)+A3(*b['at']))/2)+K.bR@A3(g*.25,0,0),t));return b
def kryss(K,g): "hånd på motsatt skulder";return flat(K.br([-g*.115,-.135-(g<0)*.035,.415]),palm=K.bR@A3(0,1,-.1),hand=K.bR@A3(-g,0,.45),pole=K.bR@A3(g*.35,-.6,-1),off=.06)
def gulvh(K,g,x=.30,y=None,z=.03): "hånd flatt ned langs siden";p=K.sk(g);return flat([p[0]+g*(x-.195),p[1]-.53 if y is None else y,z],hand=(0,-1,0),pole=(g*1,.2,.3))
def kne(y,x=.12,z=.058): "knestående: ankel for kne på (x,y)";return both(lambda g:dict(at=[g*x,y+.438,z],toe=[0,1,-.06],sole=[0,.06,1],pole=[g*.08,-1,-.35]))
def taa(y,x=.09,z=.172,q=.25): "tåstand (planke); y=ankel";return both(lambda g:dict(at=[g*x,y,z],toe=[0,-q,-1],sole=[0,1,-q],pole=[g*.05,-.4,-1],ball=62))
def sk2(K,g,mål): # skulderen etter at kragebeinet har fulgt armen (samme regning som i figuren)
    S='L' if g>0 else 'R';sh0=MAN.seg['sh'+S];cl=MAN.H['clavicle.'+S];T=lambda p:K.bR@p+K.bT;sh=T(sh0)
    for _ in range(2):
        d=K.bR.T@nrm(A3(*mål)-sh);up=max(0,math.degrees(math.asin(max(-1,min(1,d[2]))))+25)*.33;fw=max(-18,min(26,-d[1]*24));sh=K.bR@rot([0,1,0],-g*up)@rot([0,0,1],-g*fw)@(sh0-cl)+T(cl)
    return sh
def arm(K,g,d,L=.575): "hånd med (nesten) strak arm i retning d; L ca .60 for flat hånd, .575 for grep";q=K.sk(g)+nrm(d);return sk2(K,g,q)+nrm(d)*L
def los(f,a,b,n=30): # halveringssøk
    fa=f(a)
    for _ in range(n):
        m=(a+b)/2;fm=f(m)
        if (fm>0)==(fa>0): a,fa=m,fm
        else: b=m
    return (a+b)/2
MZ=.016;LIG=.115+MZ
def fot(y,x=.14,z=.075+MZ): return both(lambda g:dict(at=[g*x,y,z],toe=[g*.12,-1,0],pole=[g*.12,-.4,1]))
# ---------- planke ----------
def plankekropp(shz,az,hy=0,pike=0,spine=0): # skulderhøyde, ankelhøyde
    s=math.asin((shz-az)/1.32);g=math.degrees(s);return [0,hy,az+.868*sin(g)],90-g
def underarm(K,g,x=.0,z=.046): p=K.sk(g);return flat([g*(.195+x),p[1]-.35,z],hand=(-g*.12,-1,0),pole=(0,.35,-1))
@ex('Plank',dict(mage=1,skraa=.6,fdelt=.35,forside=.3),62,8,[2,.2,2,.2],.0)
def _(k,t):
    k.mat_((0,.1),(.75,2.0));pel,p=plankekropp(.348,.172);pel[2]+=.008*t;K=Kr(pel,p,[3+2*t],-12);return K.ut(both(lambda g:underarm(K,g)),taa(.862))
@ex('Butt-ups',dict(mage=1,skraa=.5,fdelt=.4),68,8,[1.0,.35,1.4,.2],1)
def _(k,t):
    k.mat_((0,.1),(.75,2.0));pel,p=plankekropp(.348,.172);q=23*t;sh=A3(0,-.455,.352);K=Kr((0,0,0),p+q,[2+16*t],-12-14*t);K.regn(sh+A3(0,0,.012*t)-(K.sk(1)+K.sk(-1))/2);an=A3(0,.862,.172)
    L=np.linalg.norm(K.pel-an);y=an[1] if L<.86 else K.pel[1]+math.sqrt(max(0,.86**2-(K.pel[2]-.165)**2))
    return K.ut(both(lambda g:dict(underarm(K,g),at=[g*.195,-.805,.046])),taa(y))
def hoyplanke(k,knx): pass
@ex('Spider crawl',dict(mage=1,skraa=.8,bryst=.4,triceps=.3,fdelt=.35),82,14,[1.0,.25,1.0,.25],1)
def _(k,t): # høy planke -> kne ut til albue
    pel,p=plankekropp(.610,.165);pel=A3(*pel)+A3(0,-.02*t,.02*t);K=Kr(pel,p,[4,0,8*t],-14)
    f=taa(.80,.13);a=mix(A3(.13,.80,.172),A3(.37,.11,.33),t);a[2]+=.04*math.sin(math.pi*t)
    f['L']=dict(at=list(a),toe=list(mix([0,-.25,-1],[.3,-.1,-1],t)),sole=list(mix([0,1,-.25],[0,1,-.1],t)),pole=list(mix([.15,-.3,-1],[1,-.9,.25],t)),ball=62*(1-t))
    return K.ut(both(lambda g:flat([g*.25,-.50,.022],hand=(g*.05,-1,0),pole=(g*.7,1,0))),f)
@ex('Exercise ball pull-in',dict(mage=1,skraa=.5,forside=.45,fdelt=.35),78,9,[1.0,.35,1.4,.2],1)
def _(k,t):
    r=.29;sh=A3(0,-.45,.585);K=Kr((0,0,0),86+14*t,[4+16*t],-16);K.regn(sh-(K.sk(1)+K.sk(-1))/2)
    a=ip(t,-4,42,82);kb=ip(t,3,62,108);F=both(lambda g:bein(K,g,a-86+0,kb,pf=55) if 0 else None)
    # lår: vinkel i verden 270=bakover(+y); kneet går fram under magen
    th=270+ip(t,-6,30,66);sk=th-ip(t,2,38,72) # leggen peker bakover
    h=K.pel;kn=h+D(th)*.428;an=kn+D(sk)*.438;m=kn+D(sk)*ip(t,.36,.33,.27);n=D(sk-90);n=n if n[2]<0 else -n;c=m+n*(r+.082)
    dz=c[2]-r;an[2]-=dz;kn[2]-=dz;c[2]=r;k.swissball(c,r)
    return K.ut(both(lambda g:flat([g*.23,-.48,.022],hand=(0,-1,0),pole=(g*.7,1,0))),both(lambda g:dict(at=[g*.08,an[1],an[2]],toe=list(D(sk-8)),sole=list(-n),pole=[g*.1,-1,-.6])))
# ---------- sideplanke ----------
def side(k,hev,armopp):
    k.mat_((.15,-.05),(2.0,.8));g0=ip(hev,7,17);an=.085;L=.868;hz=an+L*sin(g0);roll=90-g0;lt=los(lambda v:Kr((0,0,hz+.03),0,[0,v,0],0,0,roll).sk(1)[2]-.345,-65,25)
    K=Kr((0,0,hz+.03),0,[0,lt,0],0,0,roll);K.regn(A3(.455,0,.51-.0)-(K.sk(1)+K.sk(-1))/2*A3(1,0,1)) if 0 else None
    c=(K.sk(1)+K.sk(-1))/2;s=K.sk(1);H={'L':flat([s[0],-.33,.046],hand=(0,-1,0),palm=(0,0,-1),pole=(0,.25,-1))}
    H['R']=grep(K.sk(-1)+A3(0,-.02,.55),(1,0,0)) if 0 else (flat(arm(K,-1,(-.04,-.02,1),.60),palm=(0,-1,0),hand=(0,0,1),pole=(-1,.2,0)) if armopp else flat(K.hip([-.175,-.02,.06]),palm=K.hR@A3(1,.1,0),hand=K.hR@A3(.15,-.8,-.55),pole=K.hR@A3(-1,.35,.1),off=.05))
    f=lambda x,z:dict(at=[K.pel[0]-math.sqrt(max(.01,.862**2-(K.pel[2]-z)**2)),x,z],toe=[0,-1,0],sole=[-1,0,-.1],pole=[0,-1,.1])
    return K,H,{'L':f(.03,.062),'R':f(-.02,.135)}
@ex('Side plank',dict(skraa=1,mage=.6,sete2=.5,sdelt=.35),18,8,[2,.2,2,.2],.0)
def _(k,t): K,H,F=side(k,1-.04*t,True);return K.ut(H,F)
@ex('Side bridge',dict(skraa=1,mage=.6,sete2=.5,sdelt=.35),18,8,[1.1,.6,1.4,.2],1)
def _(k,t): K,H,F=side(k,t,False);return K.ut(H,F)
@ex('Side jackknife',dict(skraa=1,mage=.6,sete2=.45),22,14,[1.0,.35,1.4,.2],1)
def _(k,t):
    k.mat_((0,-.05),(2.0,.8));K0=lambda v:Kr((0,0,.185+MZ),-8,[4+6*t,v,0],[0,0,0],0,88);K=K0(los(lambda v:K0(v).sk(1)[2]-.10,-40,25)-22*t);H={'R':bak(K,-1)}
    H['L']=flat([K.sk(1)[0]+.08,-.585+.06*t,.04],hand=(.2,-1,0),pole=(1,.1,.8));R=K.hR
    return K.ut(H,{'L':dict(bein(K,1,8,10,30,ab=-5,R=R)),'R':bein(K,-1,8+6*t,8,30,ab=-5+36*t,R=R)})
# ---------- liggende crunch og situps ----------
def ligg(k,t,pitch=-90,fx=0,tw=0,lt=0,neck=None,z=LIG,y=0,yaw=0): return Kr((0,y,z),pitch,[fx,lt,tw],(6+fx*.25) if neck is None else neck,yaw)
@ex('Crunch',dict(mage=1,skraa=.4),68,10,[.9,.35,1.4,.2],1)
def _(k,t): k.mat_((0,.1));K=ligg(k,t,fx=2+42*t);return K.ut(both(lambda g:bak(K,g)),fot(-.60))
@ex('Sit-up',dict(mage=1,forside=.45,skraa=.4),68,9,[1.1,.25,1.6,.2],.6)
def _(k,t): k.mat_((0,.1));K=ligg(k,t,ip(t,-90,-68,-22),ip(t,0,34,36),neck=8);return K.ut(both(lambda g:bak(K,g)),fot(-.60))
@ex('3/4 sit-up',dict(mage=1,forside=.4,skraa=.4),68,9,[1.0,.25,1.4,.15],.7)
def _(k,t): k.mat_((0,.1));K=ligg(k,t,ip(t,-84,-66,-44),ip(t,12,36,38),neck=8);return K.ut(both(lambda g:kryss(K,g)),fot(-.60))
@ex('Janda sit-up',dict(mage=1,bakside=.5,sete=.4,skraa=.4),68,9,[1.4,.25,1.8,.2],.6)
def _(k,t): # partner/strikk bak leggene: hamstrings spennes
    k.mat_((0,.1));K=ligg(k,t,ip(t,-90,-68,-26),ip(t,0,36,38),neck=8);F=fot(-.52);k.cyl([-.30,-.415,.17],[.30,-.415,.17],.045,mat='p')
    for e in(-1,1): k.box([e*.30,-.415,.09],(.05,.09,.18));k.box([e*.30,-.50,.02],(.07,.45,.04))
    return K.ut(both(lambda g:kryss(K,g)),F)
@ex('Frog sit-up',dict(mage=1,innside=.4,skraa=.4),52,14,[1.0,.3,1.5,.2],.7)
def _(k,t):
    k.mat_((0,.1),(.9,1.9));K=ligg(k,t,ip(t,-90,-72,-46),ip(t,0,34,38),neck=8);return K.ut(both(lambda g:bak(K,g)),both(lambda g:dict(at=[g*.055,-.44,.075+MZ],toe=[g*.10,-1,.25],sole=[-g*1,0,-.25],pole=[g*1,-.15,.30])))
def plate_h(k,c,n,r=.17): k.plate(c,n,r,.04)
@ex('Otis-up',dict(mage=1,fdelt=.45,forside=.4,triceps=.35),68,9,[1.2,.3,1.7,.2],1)
def _(k,t): # vektskive fra bryst til over hodet mens man setter seg opp
    k.mat_((0,.1));K=ligg(k,t,ip(t,-90,-66,-12),ip(t,0,32,14),neck=ip(t,8,8,0));c0=K.br([0,-.235,.39]);u=A3(0,0,1);c1=(K.sk(1)+K.sk(-1))/2+A3(0,-.06,.62);w=glatt(t*1.05);c=mix(c0,c1,w);n=nrm(mix(K.bR@A3(0,-1,0),A3(0,-.95,.3),w))
    k.plate(c,n,.17);return K.ut(both(lambda g:flat(c+A3(g*.178,0,0),palm=(-g,0,0),hand=nrm(mix(K.bR@A3(0,-1,.35),A3(0,-.1,1),w)),pole=K.bR@A3(g*1,.2,-.7),off=.06,curl=.35)),fot(-.60))
@ex('Weighted sit-up (with bands)',dict(mage=1,forside=.45,skraa=.4),68,9,[1.1,.25,1.6,.2],.7)
def _(k,t):
    k.mat_((0,.1));K=ligg(k,t,ip(t,-90,-68,-26),ip(t,0,34,36),neck=8);H={}
    for e in(-1,1): k.box([e*.30,1.42,.04],(.10,.10,.08));k.cyl([e*.30,1.42,.07],[e*.30,1.42,.16],.014)
    k.box([0,1.42,.025],(.80,.16,.05))
    for S,g in(('L',1),('R',-1)): p=K.br([g*.235,-.11,.665]);a=A3(g*.30,1.42,.14);d=nrm(p-a);k.band(a,p,.007);H[S]=grep(p,(g*.9,0,.1) if 0 else nrm(K.bR@A3(-g,0,.1)),pole=K.bR@A3(g*.5,-.5,-1),hand=K.bR@A3(0,.2,1));k.handle(p,K.bR@A3(1,0,0),.11)
    return K.ut(H,fot(-.60))
@ex('Jackknife sit-up',dict(mage=1,forside=.5,skraa=.35),75,8,[1.0,.25,1.5,.2],1)
def _(k,t):
    k.mat_((0,0),(.7,2.0));K=ligg(k,t,ip(t,-90,-70,-46),ip(t,0,30,44),neck=ip(t,0,8,14));a=ip(t,88,115,140);f=both(lambda g:bein(K,g,a,2,35));d=mix(A3(0,1,.10),nrm(D(118)),glatt(t));return K.ut(both(lambda g:flat(arm(K,g,d+A3(-g*.06*t,0,0),mix(.60,.56,glatt(3*t))),palm=nrm(A3(0,-.1,1)*(1-t)+A3(0,.4,-1)*t+A3(-g,0,0)*math.sin(math.pi*t)),hand=d,pole=(g*1,0,-.2),off=.085)),f)
@ex('Elbow to knee',dict(skraa=1,mage=.9),-48,13,[.9,.3,1.4,.2],1)
def _(k,t): # høyre ankel over venstre kne, venstre albue mot høyre kne
    k.mat_((0,.1),(.9,1.9));K=ligg(k,t,pitch=-90+22*t,fx=2+50*t,tw=-46*t);F=fot(-.56);h=K.hip([.11,0,0]);kn=MAN.ik(h,A3(*F['L']['at']),.428,.438,A3(*F['L']['pole']))[0]
    F['R']=dict(at=list(kn+A3(.045,-.05,.055)),toe=[.15,-.8,.75],sole=[1,.1,.15],pole=[-1,-.2,.75]);H={'L':motkne(K,1,F,t),'R':flat([-.70,mix(.40,.20,t),.040],hand=(-1,-.25,0),pole=(0,.2,1))};return K.ut(H,F)
@ex('Cross body crunch',dict(skraa=1,mage=.9,forside=.3),58,12,[.9,.25,1.3,.2],1)
def _(k,t): # høyre albue mot venstre kne som løftes
    k.mat_((0,.1));K=ligg(k,t,pitch=-90+12*t,fx=2+48*t,tw=42*t);F=fot(-.60);b=bein(K,1,196,125,20);a=mix(A3(*F['L']['at']),A3(*b['at']),t);F['L']=dict(at=list(a),toe=list(mix([.1,-1,0],b['toe'],t)),sole=list(mix([0,0,-1],b['sole'],t)),pole=[.05,-.4,1]);return K.ut({'L':bak(K,1),'R':motkne(K,-1,F,t)},F)
@ex('Alternate heel touchers',dict(skraa=1,mage=.8),48,20,[1.0,.25,1.0,.25],1)
def _(k,t):
    k.mat_((0,.1),(.9,1.9));q=2*t-1;K=ligg(k,t,fx=30,lt=0,neck=12);K=Kr((0,0,LIG),-90,[30,26*q,0],[12,0,0]);H={}
    for S,g in(('L',1),('R',-1)): s=K.sk(g);u=glatt((g*q+1)/2);H[S]=flat(s+nrm(mix(A3(g*.22,-.82,-.16),A3(g*.12,-1,-.36),u))*mix(.55,.60,u),palm=(-g*1,0,-.25),hand=(0,-1,-.12),pole=(g*.6,.2,1))
    return K.ut(H,fot(-.47,.15))
@ex('Dead bug',dict(mage=1,skraa=.5,forside=.35),62,12,[1.3,.2,1.3,.2],1)
def _(k,t):
    k.mat_((0,.05),(.8,2.0));K=ligg(k,t,fx=2,neck=4);u={'L':glatt(1-2*t),'R':glatt(2*t-1)};H={};F={}
    for S,g in(('L',1),('R',-1)):
        v=u[S];o=u['R' if S=='L' else 'L'];F[S]=bein(K,g,mix(180,102,v),mix(90,6,v),pf=mix(5,20,v));d=D(mix(178,258,o));H[S]=flat(arm(K,g,d,.60),palm=nrm(A3(-g,0,0)),hand=d,pole=(g*.4,.2,-1))
    return K.ut(H,F)
# ---------- beinhev / hoftehev liggende ----------
RY=[0,.115,.40] # punkt på øvre rygg som hviler på underlaget
def hoft(vipp,y=.40,z=MZ,neck=4): return Kr((0,0,0),-90-vipp,[vipp],neck,fest=(RY,(0,y,z)))
@ex('Leg pull-in',dict(mage=1,forside=.4,skraa=.35),72,9,[1.0,.3,1.4,.2],1)
def _(k,t): k.mat_((0,-.05),(.7,2.0));K=hoft(12*t);return K.ut(both(lambda g:gulvh(K,g,.24)),both(lambda g:bein(K,g,ip(t,96,155,214),ip(t,6,88,132),25)))
@ex('Bent-knee hip raise',dict(mage=1,skraa=.45,forside=.3),72,9,[1.0,.35,1.5,.2],1)
def _(k,t): k.mat_((0,.1));K=hoft(ip(t,0,8,42));return K.ut(both(lambda g:gulvh(K,g,.32,-.10)),both(lambda g:bein(K,g,ip(t,140,185,222),ip(t,104,112,112),15)))
@ex('Bottoms up',dict(mage=1,skraa=.45,forside=.3),72,9,[1.3,.35,1.7,.2],1)
def _(k,t): # knær mot bryst -> strekk beina rett opp og løft setet
    k.mat_((0,-.05),(.7,2.0));K=hoft(ip(t,0,8,42));return K.ut(both(lambda g:gulvh(K,g,.32,-.10)),both(lambda g:bein(K,g,ip(t,96,208,186),ip(t,6,130,4),ip(t,25,20,25))))
def flatbenk(k,y0=0,z=.46): k.bench([0,.50+y0,z],L=1.18);return z+.115
def benkgrep(K,g,y,z=.46): return grep([g*.165,y,z-.035],(0,-1,0) if 0 else (0,1,0),pole=(g*1,.1,-.45),hand=(-g*.3,-.1,-1))
@ex('Flat bench lying leg raise',dict(mage=1,forside=.5,skraa=.35),72,9,[1.1,.25,1.6,.2],.7)
def _(k,t): z=flatbenk(k);K=hoft(10*t,z=.46);return K.ut(both(lambda g:grep([g*.165,.16,.425],(0,-1,0),pole=(g*1,.4,0),hand=(-g*.2,-.6,-1))),both(lambda g:bein(K,g,ip(t,84,135,178),3,25)))
@ex('Flat bench leg pull-in',dict(mage=1,forside=.4,skraa=.35),72,9,[1.0,.3,1.4,.2],1)
def _(k,t): z=flatbenk(k);K=hoft(14*t,z=.46);return K.ut(both(lambda g:grep([g*.165,.16,.425],(0,-1,0),pole=(g*1,.4,0),hand=(-g*.2,-.6,-1))),both(lambda g:bein(K,g,ip(t,88,150,212),ip(t,4,84,132),25)))
@ex('Smith machine hip raise',dict(mage=1,skraa=.45),62,9,[1.0,.35,1.5,.2],1)
def _(k,t):
    k.bench([0,.50,.46],L=1.18);K=hoft(70*t,.42,.46);K.pel;an=K.pel+A3(0,-.10*(1-t)-.06*t,.848);b=[0,an[1]-.035,an[2]+.095];k.smith(b,plates=(.17,),y=None,h=2.2)
    return K.ut(both(lambda g:grep([g*.165,.16,.425],(0,-1,0),pole=(g*1,.4,0),hand=(-g*.2,-.6,-1))),both(lambda g:dict(at=[g*.12,an[1],an[2]],toe=[0,-1,.05],sole=[0,.05,1],pole=[g*.1,1,.2])))
# ---------- hengende og dips ----------
def heng(k,vipp,a,kb,w=.30,pf=25):
    k.pullup(2.28);K=Kr((0,0,0),-vipp-2,[vipp-2],2);K.regn(A3(0,.03+.03*vipp/40,1.715)-(K.sk(1)+K.sk(-1))/2)
    return K.ut(both(lambda g:grep([g*w,0,2.28],(-g,0,0),pole=(g*1,.3,-.4),hand=(0,-.15,1))),both(lambda g:bein(K,g,a,kb,pf)))
@ex('Hanging leg raise',dict(mage=1,forside=.5,skraa=.4,underarm=.3),62,6,[1.1,.3,1.6,.25],1)
def _(k,t): return heng(k,ip(t,0,8,26),ip(t,2,48,94),ip(t,6,4,4))
@ex('Hanging pike',dict(mage=1,forside=.5,skraa=.4,underarm=.35,lats=.3),68,6,[1.2,.3,1.7,.25],1)
def _(k,t): return heng(k,ip(t,0,26,62),ip(t,2,84,160),ip(t,6,3,3),pf=35)
def benlofter(K,t,a1,k1,vipp=0): return both(lambda g:bein(K,g,ip(t,0,a1/2,a1),ip(t,8,k1*.62,k1),20))
@ex("Captain's chair leg raise",dict(mage=1,forside=.5,skraa=.4),42,8,[1.0,.3,1.5,.25],1)
def _(k,t): # rygg mot pute, underarmer på puter
    v=ip(t,0,6,20);K=Kr((0,0,0),-v,[v],2);K.regn(A3(0,.0,1.56)-(K.sk(1)+K.sk(-1))/2)
    k.box([0,.175,1.33],(.30,.07,.66),mat='p',bev=.025);k.box([0,.24,1.0],(.10,.07,2.0));k.box([0,.24,.03],(1.0,.08,.06))
    for e in(-1,1):
        k.box([e*.285,-.09,1.225],(.11,.40,.06),mat='p',bev=.02);k.box([e*.285,.03,1.175],(.05,.44,.04));k.box([e*.285,.24,1.175],(.05,.05,.05));k.box([e*.15,.24,1.175],(.30,.05,.05));k.cyl([e*.285,-.305,1.19],[e*.285,-.305,1.38],.017);k.box([e*.47,.0,.03],(.07,.9,.06))
    k.box([0,.40,.03],(.94,.06,.06))
    return K.ut(both(lambda g:grep([g*.285,-.305,1.315],(0,0,1),pole=(g*.25,.35,-1),hand=(0,-1,0))),both(lambda g:bein(K,g,ip(t,2,47,92),ip(t,6,5,5),20)))
@ex('Knee/hip raise on parallel bars',dict(mage=1,forside=.5,skraa=.4,triceps=.3),42,8,[1.0,.3,1.4,.25],1)
def _(k,t):
    k.dipbars(1.22,.29);v=ip(t,0,8,26);K=Kr((0,0,0),4-v,[v],2);K.regn(A3(0,-.01,1.735)-(K.sk(1)+K.sk(-1))/2)
    return K.ut(both(lambda g:grep([g*.29,0,1.22],(0,-1,0),pole=(g*.3,1,0),hand=(g*.1,-.2,-1))),both(lambda g:bein(K,g,ip(t,2,60,112),ip(t,12,70,112),20)))
# ---------- utrulling ----------
def rull(K,zg,w,v,L=.580): # hvor stanga må stå (y) når armene er strake og grepet er i høyde zg
    q=K.sk(1)+D(v)
    for _ in range(12): sh=sk2(K,1,q);q=A3(w,sh[1]-math.sqrt(max(0,L*L-(w-sh[0])**2-(sh[2]-zg)**2)),zg)
    return A3(0,q[1],zg)
def knel(kz,lean,x=0): u=math.radians(lean);return A3(0,-.428*math.sin(u),kz+.428*math.cos(u)) # hofte over kne i (0,kz); lean=lårets vinkel framover
def bakoverpol(g): return (g*.35,1,.15)
def hjulgrep(c,w): return both(lambda g:grep([g*w,c[1],c[2]],(-g,0,0),pole=(g*.5,1,.2)))
@ex('Ab wheel rollout',dict(mage=1,skraa=.5,lats=.45,fdelt=.3),70,8,[1.6,.2,1.2,.25],1)
def _(k,t):
    k.mat_((0,.15),(.6,.95));z=.062+MZ;K=Kr(knel(z,mix(-4,50,t)),mix(62,74,t),[mix(26,6,t)],-14);c=rull(K,.10,.13,mix(10,75,t));k.cyl(c-A3(.028,0,0),c+A3(.028,0,0),.10,mat='g');k.cyl(c-A3(.031,0,0),c+A3(.031,0,0),.062,mat='a');k.cyl(c-A3(.19,0,0),c+A3(.19,0,0),.015)
    return K.ut(hjulgrep(c,.13),kne(0,z=z))
@ex('Barbell ab rollout (on knees)',dict(mage=1,skraa=.5,lats=.45,fdelt=.35,korsrygg=.3),62,9,[1.6,.2,1.2,.25],1)
def _(k,t):
    k.mat_((0,.15),(.6,.95));z=.062+MZ;K=Kr(knel(z,mix(-4,48,t)),mix(62,76,t),[mix(26,6,t)],-14);c=rull(K,.17,.24,mix(10,75,t));k.barbell(c,L=1.7,plates=(.17,));return K.ut(hjulgrep(c,.24),kne(0,z=z))
@ex('Barbell ab rollout',dict(mage=1,skraa=.5,lats=.45,fdelt=.35,korsrygg=.4),68,8,[1.7,.2,1.3,.25],1)
def _(k,t): # stående: strake bein, fra bøyd stilling til nesten planke
    a=mix(6,65,t);K=Kr(A3(0,-.86*sin(a),.11+.86*cos(a)),mix(112,82,t),[mix(26,8,t)],-14);c=rull(K,.225,.26,mix(20,70,t));k.barbell(c,L=1.8,plates=(.225,));q=mix(2.2,.35,t)
    return K.ut(hjulgrep(c,.26),both(lambda g:dict(at=[g*.10,-.02*t,.082+.075*t],toe=[0,-q,-mix(.05,1,t)],sole=[0,mix(.05,1,t),-q],pole=[g*.05,-1,.1],ball=mix(0,60,t))))
@ex('Barbell rollout from bench',dict(mage=1,skraa=.45,lats=.5,fdelt=.35,sete=.3),66,10,[1.6,.2,1.2,.25],1)
def _(k,t):
    k.bench([0,.30,.44],L=1.10,wid=.34);z=.44+.062;K=Kr(knel(z,mix(8,56,t)),mix(104,99,t),[mix(24,8,t)],-18);c=rull(K,.225,.24,mix(5,70,t));k.barbell(c,L=1.8,plates=(.225,));return K.ut(hjulgrep(c,.24),kne(0,.10,z=z))
@ex('Suspended fallout',dict(mage=1,skraa=.5,lats=.4,fdelt=.35,korsrygg=.3),66,8,[1.6,.2,1.2,.25],1)
def _(k,t):
    an=A3(0,-.62,2.35);k.box([0,-.62,2.42],(1.5,.08,.08))
    for e in(-1,1): k.box([e*.75,-.62,1.21],(.08,.08,2.42));k.box([e*.75,-.62,.03],(.09,.9,.06))
    a=mix(24,56,t);K=Kr(A3(0,-.862*sin(a),.16+.862*cos(a)),a+2,[mix(4,2,t)],-8);d=D(mix(56,108,t));H={}
    for S,g in(('L',1),('R',-1)): H[S]=arm(K,g,d+A3(-g*.02,0,0),.572)
    k.straps(an,[H['L'],H['R']])
    for h in H.values(): k.handle(h,(1,0,0),.13)
    return K.ut({S:grep(H[S],(-X(S),0,0),pole=(X(S)*.5,1,-.3)) for S in 'LR'},both(lambda g:dict(at=[g*.10,0,.16],toe=list(D(a+68)),sole=list(D(a-22)),pole=[g*.05,-1,0],ball=mix(20,50,t))))
# ---------- skråbenk nedover ----------
def nedbenk(k,H,th=25): # H = hoftesenter; tegner benk med hodet lavest og ruller for beina, returnerer føttene
    b=A3(0,cos(th),-sin(th));n=A3(0,sin(th),cos(th));R=np.stack([[1,0,0],b,n],1);c=H+b*.36-n*.148;k.box(c,(.32,1.08,.08),R,'p',.025);k.box(c-n*.07,(.07,1.0,.06),R)
    top=c-b*.42-n*.08;bun=c+b*.40-n*.08;k.box([0,top[1],top[2]/2],(.07,.07,top[2]));k.box([0,bun[1],bun[2]/2],(.07,.07,bun[2]))
    for y in(top[1],bun[1]): k.box([0,y,.025],(.55,.08,.05))
    k.box([0,(top[1]+bun[1])/2,.03],(.07,bun[1]-top[1],.05));K=Kr(H);F=both(lambda g:bein(K,g,120,80,5));kn=H+D(120)*.428;an=kn+D(40)*.438;r1=kn+nrm(D(40)-D(120))*.172;r2=an+D(130)*.105-D(40)*.05
    e=H-b*.20-n*.20;k.cyl(e,r1,.022,mat='r');k.rulle(r1,.44,.055);k.cyl(r1,r1+D(40)*.40+D(-55)*.0,.02,mat='r');q=r1+D(40)*.40;k.cyl(q,r2,.02,mat='r') if 0 else k.cyl([.24,*q[1:]],[.24,*r2[1:]],.014);k.cyl([-.24,*q[1:]],[-.24,*r2[1:]],.014);k.cyl([-.24,*q[1:]],[.24,*q[1:]],.014);k.rulle(r2,.46,.045);return F
def ned(k,p,fx,tw=0): H=A3(0,0,.70);F=nedbenk(k,H);return Kr(H,-115+p,[fx,0,tw],8),F
@ex('Decline sit-up',dict(mage=1,forside=.5,skraa=.4),68,8,[1.1,.25,1.7,.2],.7)
def _(k,t): K,F=ned(k,ip(t,0,24,76),ip(t,0,34,36));return K.ut(both(lambda g:kryss(K,g)),F)
@ex('Decline crunch',dict(mage=1,skraa=.4),68,8,[.9,.35,1.4,.2],1)
def _(k,t): K,F=ned(k,2*t,2+42*t);return K.ut(both(lambda g:bak(K,g)),F)
@ex('Decline oblique crunch',dict(skraa=1,mage=.9,forside=.3),58,10,[1.0,.3,1.5,.2],1)
def _(k,t): # høyre albue mot venstre kne, venstre hånd på låret
    K,F=ned(k,40*t,2+44*t,40*t);return K.ut({'R':motkne(K,-1,F,t),'L':flat(K.pel+A3(.13,-.10-.02*t,.135+.02*t),palm=(-.15,-.35,-1),hand=(-.2,-1,.45),pole=(1,.3,-.2))},F)
def tverrbenk(k,y=.02,z=.46): # benk på tvers (langs x)
    k.box([0,y,z-.04],(1.18,.30,.08),mat='p',bev=.025);k.box([0,y,z-.11],(1.0,.07,.06))
    for e in(-1,1): k.box([e*.44,y,(z-.08)/2],(.06,.06,z-.08));k.box([e*.44,y,.022],(.07,.48,.045))
def taarn(k,x,y,pul,h=2.2,face=(1,0,0),lift=0): # kabelstativ som står på siden (rettvendt rotasjon)
    f=nrm(face);sd=np.cross(f,[0,0,1]);c=A3(x,y,0);R=np.stack([sd,f,[0,0,1]],1);u=lambda z:A3(0,0,z)
    for e in(-1,1): k.box(c+sd*e*.20+u(h/2),(.06,.08,h),R)
    k.box(c+u(h),(.46,.10,.08),R);k.box(c+u(.03),(.62,.55,.06),R)
    for i in range(10): k.box(c+u(.12+i*.058+(lift if i>4 else 0)),(.29,.11,.050),R,'g',.008)
    k.cyl(c+u(.68+lift),c+u(h),.007);p=c+f*.10+u(pul);k.box(c+f*.055+u(pul),(.06,.08,.10),R,'a');k.cyl(p-sd*.014,p+sd*.014,.045,mat='g');return p+f*.03
# ---------- sittende vri ----------
def sittvri(k,t,kn,a): k.mat_((0,.05));q=2*t-1;return Kr((0,0,LIG),-38,[14,0,40*q],[4,-14*q]),q,both(lambda g:bein(KK(),g,a,kn,10))
KK=lambda:Kr((0,0,LIG),-38)
def foldede(K,c,g,fr): return flat(c+K.bR@A3(g*.018,g*.012,0),palm=K.bR@A3(-g,0,0),hand=fr,pole=K.bR@A3(g*1,.1,-.6),off=.055,curl=.62)
@ex('Russian twist',dict(skraa=1,mage=.7,forside=.3),38,14,[.9,.15,.9,.15],1)
def _(k,t): K,q,F=sittvri(k,t,82,132);c=K.br([.10*q,-.36,.16]);return K.ut(both(lambda g:foldede(K,c,g,K.bR@A3(.1*q,-1,-.45))),F)
@ex('Plate twist',dict(skraa=1,mage=.7,forside=.35),38,14,[1.0,.15,1.0,.15],1)
def _(k,t): # beina nesten strake og krysset
    K,q,F=sittvri(k,t,30,113);k.P[-1:]=k.P[-1:];c=K.br([.08*q,-.37,.15]);n=K.bR@A3(0,-.5,1);k.plate(c,n,.16)
    F={'L':bein(KK(),1,113,34,15,ab=-8),'R':bein(KK(),-1,120,30,15,ab=-8)};return K.ut(both(lambda g:flat(c+K.bR@A3(g*.168,.02,0),palm=K.bR@A3(-g,0,0),hand=K.bR@A3(0,-1,-.4),pole=K.bR@A3(g*1,.2,-.6),off=.06,curl=.4)),F)
@ex('Seated barbell twist',dict(skraa=1,mage=.6,korsrygg=.35),14,12,[1.2,.15,1.2,.15],1)
def _(k,t):
    q=2*t-1;k.bench([0,.36,.46],L=1.1);K=Kr((0,0,.565),2,[2,0,48*q],[-4,-22*q],8*q);b=K.br([0,.088,.505]);ax=K.bR@A3(1,0,0);k.barbell(b,ax,L=1.7,plates=(.13,))
    return K.ut(both(lambda g:grep(b+ax*g*.42,-g*ax,pole=K.bR@A3(g*.4,.5,-1),hand=K.bR@A3(0,.25,1))),both(lambda g:dict(at=[g*.26,-.42,.075],toe=[g*.45,-1,0],pole=[g*.5,-1,.3])))
def sittbenk(k,t,tvers): # sittende på benk, knær inn mot brystet
    if tvers: tverrbenk(k)
    else: k.bench([0,.46,.46],L=1.18)
    K=Kr((0,-.02,.568),mix(-34,-24,t),[mix(4,36,t)],mix(6,10,t))
    H=both(lambda g:grep([g*.27,-.115,.445],(g*1,0,0) if 0 else (-g*1,0,0),pole=(g*.6,1,.2),hand=(0,-.45,-1))) if tvers else both(lambda g:grep([g*.165,.15,.43],(0,-1,0),pole=(g*.8,1,.2),hand=(-g*.15,-.2,-1)))
    return K.ut(H,both(lambda g:bein(K,g,ip(t,80,122,150),ip(t,4,82,128),25)))
@ex('Seated flat bench leg pull-in',dict(mage=1,forside=.5,skraa=.35),66,9,[1.0,.3,1.4,.2],1)
def _(k,t): return sittbenk(k,t,False)
@ex('Seated leg tucks',dict(mage=1,forside=.5,skraa=.35),44,11,[1.0,.3,1.4,.2],1)
def _(k,t): return sittbenk(k,t,True)
# ---------- ball ----------
@ex('Stability ball abdominal crunch',dict(mage=1,skraa=.45),68,8,[1.0,.35,1.5,.2],1)
def _(k,t):
    c=A3(0,.05,.30);k.swissball(c,.30);K=Kr((0,0,0),-98,[ip(t,-20,10,38)],ip(t,4,8,12),fest=None);K.regn(A3(0,-.10,.705))
    return K.ut(both(lambda g:bak(K,g)),both(lambda g:dict(at=[g*.19,-.56,.075],toe=[g*.2,-1,0],pole=[g*.2,-.6,1])))
@ex('Cable Russian twists',dict(skraa=1,mage=.7,sete=.3),32,14,[1.2,.2,1.4,.2],1)
def _(k,t): # skuldrene på ball, strake armer, vri bort fra kabelen
    c=A3(0,.42,.30);k.swissball(c,.30);q=mix(-22,52,t);K=Kr((0,0,0),-90,[2,0,q],[4,-q*.5]);K.regn(A3(0,.0,.725));P=taarn(k,-1.45,.36,.95,lift=.02+.30*t)
    m=(K.sk(1)+K.sk(-1))/2+K.bR@A3(0,-.585,-.05);ax=K.bR@A3(0,0,1);k.handle(m,ax,.17);k.cable(P,m-K.bR@A3(.035,0,0))
    return K.ut({S:grep(m+ax*X(S)*.04,ax,pole=K.bR@A3(X(S)*1,0,-.3),hand=K.bR@A3(-X(S)*.3,-1,0)) for S in 'LR'},both(lambda g:dict(at=[g*.20,-.42,.075],toe=[g*.2,-1,0],pole=[g*.15,-.6,1])))
@ex('Weighted ball side bend',dict(skraa=1,mage=.5,sete2=.3),18,8,[1.1,.35,1.5,.2],1)
def _(k,t): # venstre side ned over ballen
    k.swissball((0,0,.30),.30);K0=Kr((0,0,0),0,[2,mix(24,-22,t),0],[0,0],0,68);K0.regn(A3(-.10,0,.765));K=K0;f=lambda g,y,z:dict(at=[K.pel[0]-math.sqrt(.855**2-(K.hip([g*.11,0,0])[2]-z)**2-(y-K.pel[1])**2)+K.hip([g*.11,0,0])[0]-K.pel[0],y,z],toe=[.1,-1,0],sole=[-.55,0,-1],pole=[0,-1,.2]);c=K.br([0,-.185,.37]);ax=K.bR@A3(0,0,1);k.dumbbell(c,ax,.30,.06)
    return K.ut(both(lambda g:grep(c+ax*(.0),ax if 0 else ax,pole=K.bR@A3(g*1,-.1,-.8),hand=K.bR@A3(-g*1,-.2,.2)) if g<0 else flat(c+K.bR@A3(.03,-.06,0) ,palm=K.bR@A3(-.3,1,0),hand=K.bR@A3(-1,-.3,.1),pole=K.bR@A3(.35,-1,-.35),off=.06,curl=.6)),{'L':f(1,-.16,.085),'R':f(-1,.12,.085)})
# ---------- kabel ----------
def hofte_h(K,g): return flat(K.hip([g*.172,-.02,.07]),palm=K.hR@A3(-g,.1,0),hand=K.hR@A3(-g*.1,-.75,-.6),pole=K.hR@A3(g*1,.45,.1),off=.05)
def to_grep(K,m,ax,w=.04,pole=(1,.35,-.7),hand=(-.25,-1,.1)): return {S:grep(m+ax*X(S)*w,ax,pole=K.bR@A3(X(S)*pole[0],*pole[1:]),hand=K.bR@A3(X(S)*hand[0],*hand[1:])) for S in 'LR'}
@ex('Cable crunch',dict(mage=1,skraa=.45),62,8,[1.1,.35,1.6,.2],1)
def _(k,t):
    k.mat_((0,.22),(.6,.85));p=k.tower(0,-.86,2.02,lift=.02+.30*t);z=.062+MZ;K=Kr(knel(z,mix(6,-10,t))+A3(0,.12,0),mix(8,32,t),[mix(6,56,t)],mix(4,6,t));L,R=[K.ho(mix([g*.115,-.13,.63],[g*.105,-.10,.79],t)) for g in(1,-1)];mm=(L+R)/2;m=mm+nrm(p-mm)*.24;k.cable(p,m);k.ball(m,.02,'s');k.rope(m,L,R)
    return K.ut({S:grep(h,nrm(m-h),pole=K.oR@A3(X(S)*.5,-.8,-1),hand=K.oR@A3(-X(S)*.3,.8,.35)) for S,h in(('L',L),('R',R))},kne(.12,z=z))
@ex('Pallof press',dict(skraa=1,mage=.8,fdelt=.3),28,7,[1.1,.6,1.2,.2],1)
def _(k,t):
    P=taarn(k,-1.40,-.28,1.30,lift=.04+.05*t);K=Kr((0,.03,.915),2);m=mix(K.br([0,-.235,.36]),K.br([0,-.60,.36]),t);ax=A3(0,0,1);k.handle(m,ax,.16);k.cable(P,m-A3(.03,0,0));return K.ut(to_grep(K,m,ax),stand(.21,0,.25))
@ex('Pallof press with rotation',dict(skraa=1,mage=.8,fdelt=.35,bryst=.3),22,9,[1.6,.35,1.6,.2],1)
def _(k,t):
    P=taarn(k,-1.40,-.42,1.34,lift=ip(t,.04,.09,.38));u=ip(t,0,1,1);v=glatt(t*2-1);K=Kr((0,.03,.915),2,[0,0,36*v],[0,-10*v],12*v);m=mix(K.br([0,-.235,.36]),K.br([0,-.60,.36]),u);ax=A3(0,0,1);k.handle(m,ax,.16);k.cable(P,m-K.bR@A3(.03,0,0))
    F=stand(.21,0,.25);F['R'].update(toe=[-.25+.75*v,-1,0]);return K.ut(to_grep(K,m,ax),F)
@ex('Standing cable lift',dict(skraa=1,mage=.7,fdelt=.45,sete=.3),24,8,[1.1,.25,1.6,.2],1)
def _(k,t): # fra lav trinse ved siden til høyt på motsatt side
    P=taarn(k,-1.40,-.12,.34,lift=.02+.42*t);K=Kr(mix([-.05,.10,.80],[.04,.03,.92],t),mix(24,0,t),[mix(6,-2,t),0,mix(-34,34,t)],[-6,mix(6,-4,t)],mix(-16,16,t));mm=(K.sk(1)+K.sk(-1))/2;d=nrm(mix(A3(-.55,-.50,-.62),A3(.55,-.62,.52),t));m=mm+d*ip(t,.55,.55,.58);u=nrm(m-P);ax=nrm(A3(0,0,1)-d*d[2]);k.handle(m,ax,.16);k.cable(P,m-u*.03)
    return K.ut({S:grep(m+ax*X(S)*.04,ax,pole=K.bR@A3(X(S)*1,.1,-.7),hand=d) for S in 'LR'},stand(.27,0,.3))
@ex('Cable judo flip',dict(skraa=1,mage=.8,sete=.3,fdelt=.3),18,9,[1.1,.25,1.6,.2],1)
def _(k,t): # tauet dras over skulderen mens kroppen vris bort fra kabelen
    P=taarn(k,-1.45,.10,.34,lift=.02+.45*t);K=Kr(mix([-.04,.08,.82],[.05,.0,.86],t),mix(20,18,t),[mix(6,14,t),0,mix(-30,26,t)],[0,0],mix(-22,62,t));mm=(K.sk(1)+K.sk(-1))/2;d=nrm(A3(-.72,-.42,-.62));a=mm+d*.47
    b=K.br([-.03,-.30,.50]);w=glatt(t);H={};c=mix(a,b,w)+K.bR@A3(-.10,-.16,.10)*math.sin(math.pi*w);m0=a+nrm(P-a)*.24;m1=K.br([-.15,.075,.615]);m=mix(m0,m1,w)+A3(-.10,-.12,.16)*math.sin(math.pi*w)
    e=K.bR@A3(1,0,0)
    for S,g in(('L',1),('R',-1)): H[S]=c+e*g*.045
    k.cable(P,m);k.ball(m,.02,'s');k.rope(m,H['L'],H['R']);return K.ut({S:grep(H[S],nrm(H[S]-m),pole=K.bR@A3(X(S)*1,-.1,-.8),hand=nrm(mix(d,K.bR@A3(-X(S)*.5,-.2,.8),w))) for S in 'LR'},stand(.29,0,.3))
@ex('One-arm high-pulley cable side bends',dict(skraa=1,mage=.4,lats=.3),6,7,[1.1,.35,1.5,.2],1)
def _(k,t):
    P=taarn(k,-1.05,-.02,2.05,lift=.02+.28*t);K=Kr((.0+.035*t,.02,.925),0,[2+4*t,mix(8,-36,t),0],[0,0],0,-4*t);h=K.br([-.36,-.10,.60]);u=nrm(P-h);ax=nrm(A3(0,1,0)-u*u[1]);k.handle(h,ax,.13);k.cable(P,h+u*.02)
    return K.ut({'R':grep(h,ax,pole=K.bR@A3(-.55,-.1,-1),hand=u),'L':hofte_h(K,1)},stand(.16))
@ex('Dumbbell side bend',dict(skraa=1,mage=.4,korsrygg=.3),8,7,[1.4,.25,1.1,.2],1)
def _(k,t):
    K=Kr((.0+.04*t,.02,.925),0,[2,mix(6,-32,t),0],[0,0],0,-5*t);h=arm(K,-1,(-.24+.10*t,-.03,-1),.572);ax=A3(0,-1,0);k.dumbbell(h,ax,.34,.07);return K.ut({'R':grep(h,ax,pole=(-.6,1,0),hand=(-.05,0,-1)),'L':bak(K,1)},stand(.16))
# ---------- kettlebell ----------
def mill(t,ned=0): # vindmølle: høyre arm rett opp, overkroppen felles mot venstre fot
    return Kr(mix([0,.02,.885],[-.13,.11,.835],t),mix(0,12,t),[0,mix(0,34,t),mix(0,-8,t)],[0,-42*t+(-6)],0,mix(0,50+ned,t))
MF=lambda:{'L':dict(at=[.36,-.02,.075],toe=[.75,-1,0],pole=[.6,-1,.1]),'R':dict(at=[-.36,.04,.075],toe=[.45,-1,0],pole=[.1,-1,.1])}
def kbopp(k,K,d=(0,0,1)): h=arm(K,-1,d,.592);k.kettlebell(h,down=(0,.86,-.45),ax=(1,0,0));return grep(h,(1,0,0),pole=(-1,.4,.1),hand=d)
@ex('Kettlebell windmill',dict(skraa=1,mage=.7,sete=.5,bakside=.45,fdelt=.4),20,7,[1.8,.3,1.4,.3],1)
def _(k,t):
    K=mill(t);R=kbopp(k,K);h=arm(K,1,mix(A3(.25,-.05,-1),A3(.03,-.14,-1),t),mix(.60,.575,t));return K.ut({'R':R,'L':flat(h,palm=mix(A3(-1,0,0),A3(-.3,.6,-.6),t),hand=(0,-.05,-1),pole=(.4,1,0))},MF())
@ex('Advanced kettlebell windmill',dict(skraa=1,mage=.7,sete=.5,bakside=.45,fdelt=.4),20,7,[1.8,.3,1.4,.3],1)
def _(k,t): # fri hånd på ryggen
    K=mill(t,6);R=kbopp(k,K);return K.ut({'R':R,'L':flat(K.br([.02,.150,.10]),palm=K.bR@A3(0,-1,0),hand=K.bR@A3(-1,.1,.15),pole=K.bR@A3(1,.7,-.1),off=.05)},MF())
@ex('Double kettlebell windmill',dict(skraa=1,mage=.7,sete=.5,bakside=.45,fdelt=.4),20,7,[1.8,.3,1.4,.3],1)
def _(k,t): # én over hodet, én løftes fra gulvet
    K=mill(t);R=kbopp(k,K);h=arm(K,1,mix(A3(.36,-.10,-1),A3(.03,-.45,-1),t),mix(.59,.585,t));k.kettlebell(h,down=(0,0,-1),ax=(0,1,0),r=.095);return K.ut({'R':R,'L':grep(h,(0,-1,0),pole=(.7,.8,.2),hand=(0,0,-1))},MF())
@ex('Bent press',dict(skraa=1,mage=.7,sete=.45,fdelt=.5,triceps=.45),20,7,[1.8,.35,1.6,.25],1)
def _(k,t): # kroppen bøyes under vekta til armen er strak
    K=Kr(mix([0,.02,.90],[-.12,.12,.77],t),mix(0,16,t),[0,mix(-4,32,t),mix(0,-8,t)],[0,-40*t-4],0,mix(0,42,t));h0=K.br([-.255,-.13,.43]);h1=arm(K,-1,(0,0,1),.592);w=glatt(t);h=mix(h0,h1,w)+A3(-.06,0,0)*math.sin(math.pi*w);k.kettlebell(h,down=nrm(mix(A3(-.75,.60,-.28),A3(0,.86,-.45),w)),ax=nrm(mix(A3(.75,.55,-.1),A3(1,0,0),w)))
    a=nrm(mix(A3(.75,.55,-.1),A3(1,0,0),w));l0=arm(K,1,(.9,-.1,-.45),.52);q=MF()['L'];hp=K.hip([.11,0,0]);kn=MAN.ik(hp,A3(*q['at']),.428,.438,A3(*q['pole']))[0];nn=nrm(A3(.1,-1,.35));l1=hp+(kn-hp)*.80+nn*.085;return K.ut({'R':grep(h,a,pole=mix(K.bR@A3(-.6,.1,-1),A3(-1,.4,.1),w),hand=(0,-.05,1)),'L':flat(mix(l0,l1,w),palm=nrm(mix(A3(0,0,-1),-nn,w)),hand=nrm(mix(A3(.9,-.2,-.3),A3(-.1,-.15,-1),w)),pole=(.8,.5,.2))},MF())
def slep(t,a,b): return glatt((t-a)/(b-a))
def kbvei(k,t,vei,pel,pitch,hvile,ut): # én kettlebell fra venstre til høyre hånd langs en vei av punkter
    K=Kr(pel,pitch,[6],-22,);x=np.linspace(0,1,len(vei));from_=[float(np.interp(t,x,[q[i] for q in vei])) for i in range(3)];h=A3(*from_);d=nrm([-h[0]*.15,-.12 if 0 else 0,-1]);k.kettlebell(h,down=d,ax=(1,0,0),r=.095);H={}
    for S,g,w in(('L',1,slep(t,.5,.8)),('R',-1,1-slep(t,.2,.5))):
        r=K.sk(g)+A3(*[g*hvile[0],hvile[1],hvile[2]]);m=mix(h+A3(g*.022,0,0),r,w)+A3(g*.26,.05,.05)*math.sin(math.pi*w);H[S]=grep(m,nrm(mix(A3(-g,0,0),A3(-g*.3,-1,0),w)),pole=ut(g),hand=(0,-.05,-1),curl=mix(1,.45,w))
    return K.ut(H,both(lambda g:dict(at=[g*.33,0,.075],toe=[g*.5,-1,0],pole=[g*.62,-1,0])))
@ex('Kettlebell figure 8',dict(mage=1,skraa=.7,bakside=.5,sete=.4,fdelt=.3),24,10,[1.3,.1,1.3,.1],0)
def _(k,t): return kbvei(k,t,[(.56,.02,.42),(.36,-.44,.46),(.0,.10,.36),(-.36,-.44,.46) if 0 else (-.30,.30,.42),(-.56,.02,.42)],(0,.34,.60),58,(.20,-.02,-.48),lambda g:(g*1,.35,.2))
@ex('Kettlebell pass between the legs',dict(mage=1,skraa=.6,bakside=.5,sete=.45,fdelt=.3),24,10,[1.1,.12,1.1,.12],0)
def _(k,t): return kbvei(k,t,[(.36,-.50,.55),(.20,-.38,.42),(.0,.08,.36),(-.20,-.38,.42),(-.36,-.50,.55)],(0,.32,.66),56,(.22,-.04,-.46),lambda g:(g*1,.35,.2))
# ---------- andre stående ----------
@ex('Landmine 180',dict(skraa=1,mage=.8,fdelt=.45,sete=.3),26,9,[1.0,.12,1.0,.12],.08)
def _(k,t):
    u=math.pi*t;gx=.35*math.cos(u);gz=.97+.52*math.sin(u);L=1.93;y=-1.95+math.sqrt(L*L-gx*gx-(gz-.05)**2);g=A3(gx,y,gz);q=math.cos(u);s=math.sin(u);d=k.landmine(g,foot=(0,-1.95,.05),plate=.15,forb=.10)
    K=Kr([-.03*q,mix(.015,-.03,s),mix(.86,.92,s)],mix(16,2,s),[4,0,32*q],[-4,-12*q],20*q);return K.ut({S:grep(g+d*(.035 if S=='L' else -.045),d,pole=K.bR@A3(X(S)*1,.1,-.6),hand=A3(-X(S)*.4,-.8,.2)+A3(0,0,.5*s)) for S in 'LR'},both(lambda g:dict(at=[g*.27,.02,.075],toe=[g*.25+.25*q,-1,0])))
@ex('One-arm medicine ball slam',dict(mage=1,skraa=.6,lats=.5,fdelt=.4,sete=.3),58,7,[.75,.25,1.4,.3],0)
def _(k,t): # ball over hodet i én hånd -> slås i gulvet
    r=.115;u=min(1,t/.75);v=glatt(u);K=Kr(ipv(u,(0,-.01,.945),(0,.12,.85),(0,.30,.70)),ip(u,-6,18,56),[ip(u,-10,8,22)],ip(u,-8,0,-14));a=ip(u,186,110,28);h=arm(K,-1,D(a)+A3(-.05+.12*u,0,0),mix(.54,.575,v));pd=ip(u,132,62,14);n=D(pd);c=h+n*(r+.004)
    if t>.75: c=mix(c,A3(-.12,-.40,r),(t-.75)/.25)
    k.medball(c,r);l=arm(K,1,D(ip(u,95,40,-28))+A3(.35,0,0),.56);return K.ut({'R':flat(h,palm=n,hand=D(pd+80),pole=(-.8,.5,-.5),curl=.3),'L':flat(l,palm=(-1,0,0),hand=l-K.sk(1),pole=(1,.6,-.4))},both(lambda g:dict(at=[g*.20,0,.075+.05*(1-v)],toe=[g*.25,-1,-.42*(1-v)],sole=[0,.42*(1-v),-1],ball=22*(1-v),pole=[g*.4,-1,0])))
@ex('Spell caster',dict(skraa=1,mage=.6,fdelt=.5,sete=.35),20,8,[1.1,.2,1.3,.15],1)
def _(k,t): # manualene svinges fra venstre hofte til høyre skulderhøyde
    q=1-2*t;K=Kr([-.07*q if 0 else .06*q,.04,.88],mix(12,2,t),[2,0,mix(38,-42,t)],[0,mix(-10,10,t)],mix(22,-24,t));d=K.bR@D(ip(t,26,34,86));H={}
    for S,g in(('L',1),('R',-1)): H[S]=arm(K,g,d,.565);k.dumbbell(H[S],K.bR@A3(1,0,0),.28,.06)
    return K.ut({S:grep(H[S],K.bR@A3(-X(S),0,0),pole=K.bR@A3(X(S)*1,.3,.1),hand=d) for S in 'LR'},both(lambda g:dict(at=[g*.30,0,.075],toe=[g*.35+.45*q,-1,0],pole=[g*.4+.4*q,-1,0])))
