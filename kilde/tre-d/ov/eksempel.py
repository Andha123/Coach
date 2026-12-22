from lib import *
@ex('Knebøy',dict(forside=1,sete=.9,innside=.5,korsrygg=.45),38)
def _(k,t):
    pel=mix([0,.03,.935],[0,.30,.50],t);p=4+36*t;c=lok(pel,p,[0,.085,.505]);k.barbell(c)
    return dict(pelvis=pel,pitch=p,spine=[2+2*t],neck=-4-22*t,hands=both(lambda s:dict(at=[s*.36,c[1],c[2]],axis=[-s,0,0],pole=[s*.35,.55,-1],hand=[0,.25,1])),feet={s:dict(at=[X(s)*.21,0,.075],toe=[X(s)*.42,-1,0],pole=[X(s)*.55,-1,0]) for s in 'LR'})
@ex('Benkpress',dict(bryst=1,triceps=.6,fdelt=.6),52,14)
def _(k,t):
    k.bench([0,.02,.46],L=1.25);c=mix([0,.31,1.115],[0,.225,.80],t);c[1]-=.02*math.sin(math.pi*t);k.barbell(c)
    for e in(-1,1): k.box([e*.62,.52,.52],(.06,.07,1.04));k.box([e*.62,.52,.03],(.08,.5,.06))
    k.box([0,.52,.30],(1.24,.05,.06))
    return dict(pelvis=[0,-.18,.575],pitch=-90,spine=[-10],neck=8,hands=both(lambda s:dict(at=[s*.36,c[1],c[2]],axis=[-s,0,0],pole=[s*1,-.45,-.75],hand=[0,0,1])),feet=both(lambda s:dict(at=[s*.27,-.52,.075],toe=[s*.35,-1,0],pole=[s*.35,-.7,1])))
@ex('Markløft',dict(bakside=1,sete=1,korsrygg=.8,trapes=.5,ovrerygg=.4,forside=.4,underarm=.4),48)
def _(k,t):
    q=1-t if 0 else t;pel=mix([0,.03,.935],[0,.36,.62],q);p=1+59*q;z=.815-.585*q;c=[0,-.13+.02*q,z];k.barbell(c)
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-3-25*q,hands=both(lambda s:dict(at=[s*.235,c[1],c[2]],axis=[-s,0,0],pole=[s*.6,.5,0])),feet=both(lambda s:dict(at=[s*.13,0,.075],toe=[s*.18,-1,0],pole=[s*.25,-1,0])))
@ex('Biceps curl',dict(biceps=1,underarm=.4),36)
def _(k,t):
    def h(s):
        a=math.radians(8+130*t);e=np.array([s*.262,-.005-.03*t,1.125]);d=np.array([s*.10*(1-t)-s*.06*t,-math.sin(a),-math.cos(a)]);d=nrm(d);g=e+d*.318;ax=nrm(np.array([s*(.15+.85*min(1,t*2.2)),-(1-min(1,t*2.2)),0]));ax=nrm(ax-d*(ax@d));return g,ax
    for s in(1,-1): g,a=h(s);k.dumbbell(g,a)
    return dict(pelvis=[0,.02,.935],pitch=-1,hands=both(lambda s:dict(at=h(s)[0],axis=-h(s)[1] if 0 else h(s)[1],pole=[s*.35,1,-.6])),feet=stand(.15))
@ex('Pullups',dict(lats=1,biceps=.6,ovrerygg=.6,underarm=.35),215,6,[1.6,.2,1.2,.35])
def _(k,t):
    k.pullup(2.28);pz=mix([0,.05,1.185],[0,.09,1.52],1-t);
    return dict(pelvis=pz,pitch=-4-9*(1-t),spine=[-4],neck=-8,hands=both(lambda s:dict(at=[s*.36,0,2.28],axis=[-s,0,0],pole=[s*1,.25,-.7],hand=[0,-.2,1])),feet=both(lambda s:dict(at=[s*.07,.42,pz[2]-.62],toe=[0,.2,-1],sole=[0,1,.2],pole=[s*.1,-1,-.3])))
@ex('Sidehev',dict(sdelt=1,fdelt=.35,trapes=.35),28)
def _(k,t):
    def h(s):
        a=math.radians(10+78*t);d=np.array([s*math.sin(a),-.18,-math.cos(a)]);d=nrm(d);return np.array([s*.215,-.01,1.40+.02*t])+d*.565,nrm(np.array([0,-1,0])-d*(np.array([0,-1,0])@d))
    for s in(1,-1): g,a=h(s);k.dumbbell(g,a)
    return dict(pelvis=[0,.02,.935],pitch=4,hands=both(lambda s:dict(at=h(s)[0],axis=h(s)[1],pole=[s*.3,1,-.2])),feet=stand(.14))
@ex('Kettlebell swing',dict(sete=1,bakside=.9,korsrygg=.5,fdelt=.3),62,6,[.75,.05,.65,.08])
def _(k,t):
    pel=mix([0,0,.935],[0,.32,.76],t);p=-3+63*t;a=math.radians(80-124*t);sh=lok(pel,p,[0,-.02,.45]);d=np.array([0,-math.sin(a),-math.cos(a)]);g=sh+d*.575;k.kettlebell(g,down=d)
    return dict(pelvis=pel,pitch=p,spine=[2],neck=-20*t,hands=both(lambda s:dict(at=g+np.array([s*.036,0,0]),axis=[-s,0,0],pole=[s*.7,.2,-.4])),feet=stand(.24,0,.35))
@ex('Face pull',dict(bdelt=1,ovrerygg=.8,trapes=.5,biceps=.3),140,8)
def _(k,t):
    p=k.tower(0,-1.35,1.62,lift=.02+.30*(1-t));L=mix([.05,-.53,1.55],[.27,-.14,1.62],1-t);R=L*[-1,1,1];m=(L+R)/2+np.array([0,-.20+.0*t,0])-np.array([0,.04,0])*(1-t);k.cable(p,m);k.ball(m,.02,'s');k.rope(m,L,R)
    d={s:nrm((L if s=='L' else R)-m) for s in 'LR'}
    return dict(pelvis=[0,.05,.93],pitch=-3,hands={s:dict(at=(L if s=='L' else R),axis=d[s],pole=[X(s)*1,.15,.15 if t<.5 else .0],hand=[X(s)*.1,-.3+.3*(1-t),1*(1-t)+.05]) for s in 'LR'},feet={'L':dict(at=[.15,-.16,.075]),'R':dict(at=[-.16,.24,.075],toe=[-.35,-1,0])})
@ex('Hip thrust',dict(sete=1,bakside=.6,forside=.35),72,8)
def _(k,t):
    k.bench([0,.42,.42],L=.42,wid=1.1);q=1-t;pel=mix([0,-.17,.22],[0,-.215,.455],q);a=np.array([0,.30,.50]);p=-math.degrees(math.atan2(a[1]-pel[1],a[2]-pel[2]-.03));c=pel+np.array([0,-.045-.03*t,.135]);k.barbell(c)
    return dict(pelvis=pel,pitch=p,spine=[0],neck=22-4*t,hands=both(lambda s:dict(at=[s*.34,c[1],c[2]],axis=[-s,0,0],pole=[s*1,.4,-.3])),feet=both(lambda s:dict(at=[s*.17,-.66,.075],toe=[s*.2,-1,0],pole=[s*.12,-.3,1])))

