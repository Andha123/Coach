"""Øvelse -> bevegelsesfil. Hver øvelse er en funksjon f(k,t) der t=0 er start og t=1 er topp/bunn av bevegelsen."""
import sys;sys.path[:0]=['/home/claude/fig','/home/claude/m3']
import json,math,numpy as np,types
from fig import nrm,rot,q_of
from bygg_man import lagman
KB=json.load(open('/home/claude/m3/kb.json'))
MAN=lagman()
r4=lambda v:[round(float(x),4) for x in v]
class Kit:
    """Utstyr. mat: s=stål, g=gummi (svart), p=pute, r=ramme, a=aksentfarge, t=tau/strikk"""
    def __init__(s): s.P=[]
    def _(s,t,m,v): s.P.append([t,m,r4(v)])
    def cyl(s,a,b,r,r2=None,mat='s'): s._('c',mat,[*a,*b,r,r if r2 is None else r2])
    def box(s,c,size,R=np.eye(3),mat='r',bev=.012):
        R=np.array(R,float)
        if np.linalg.det(R)<0: R[:,0]*=-1 # speilvendt aksesett: samme boks, gyldig rotasjon
        s._('b',mat,[*c,*size,*q_of(np.asarray(R)),min(bev,min(size)/2.2)])
    def ball(s,c,r,mat='g'): s._('k',mat,[*c,r])
    def tube(s,pts,r=.006,mat='t'):
        p=np.array(pts,float)
        for a,b in zip(p,p[1:]): s.cyl(a,b,r,mat=mat)
        for q in p[1:-1]: s.ball(q,r,mat=mat)
    def plate(s,c,ax,r=.225,w=.04,mat='g'):
        c=np.array(c,float);a=nrm(ax);s.cyl(c-a*w/2,c+a*w/2,r,mat=mat);s.cyl(c-a*(w/2+.002),c+a*(w/2+.002),r*.78,mat='g2');s.cyl(c-a*(w/2+.006),c+a*(w/2+.006),r*.22,mat='s')
    def barbell(s,c,ax=(1,0,0),L=2.0,plates=(.225,),grip=.0145):
        c=np.array(c,float);a=nrm(ax);s.cyl(c-a*L*.35,c+a*L*.35,grip)
        for e in(-1,1):
            s.cyl(c+a*e*L*.35,c+a*e*L/2,.025);s.cyl(c+a*e*L*.35,c+a*e*(L*.35+.02),.036);x=L*.35+.045
            for r in plates: s.plate(c+a*e*x,a,r);x+=.046
    def ezbar(s,c,ax=(1,0,0),L=1.2,plates=(.15,)): s.barbell(c,ax,L,plates)
    def dumbbell(s,c,ax,L=.32,r=.065):
        c=np.array(c,float);a=nrm(ax);s.cyl(c-a*.075,c+a*.075,.016)
        for e in(-1,1): s.cyl(c+a*e*.070,c+a*e*L/2,r,mat='h');s.cyl(c+a*e*(L/2-.004),c+a*e*(L/2+.004),r*.62,mat='s')
    def kettlebell(s,c,down=(0,0,-1),ax=(1,0,0),r=.10):
        c=np.array(c,float);d=nrm(down);a=nrm(ax);a=nrm(a-d*(a@d));b=c+d*(r+.075);P=[b-d*r*.6+a*.055,c+d*.03+a*.072,c+a*.055,c-a*.055,c+d*.03-a*.072,b-d*r*.6-a*.055];s.tube(P,.0155,mat='s');s.ball(b,r,mat='g');s.cyl(b-d*r*.15,b+d*r*.15,r*1.006,mat='a')
    def bench(s,c,ang=0,L=1.18,wid=.30,head=(0,1,0),seat=0): # c=midt på puta (topp) flat; ved ang: c=hjørnet der sete møter rygg
        c=np.array(c,float);hd=nrm(head);sd=np.cross([0,0,1],hd);R0=np.stack([sd,hd,[0,0,1]],1)
        if not ang: s.box(c-[0,0,.04],(wid,L,.08),R0,'p',.025);ends=[c+hd*L*.38,c-hd*L*.38]
        else:
            u=math.radians(ang);b=hd*math.cos(u)+np.array([0,0,1.])*math.sin(u);n=np.cross(sd,b);n=n if n@(-hd)+n[2]*.01>=0 else -n;s.box(c+b*.42-n*.04,(wid,.82,.08),np.stack([sd,b,np.cross(sd,b)],1),'p',.025);s.box(c-hd*.20-[0,0,.04],(wid+.04,.38,.08),R0,'p',.025);ends=[c+hd*.22,c-hd*.28]
            q=c+b*.45-n*.07;s.cyl(q,[*(c+hd*.10)[:2],c[2]-.12],.022,mat='r')
        zt=c[2]-.08;a,b=ends;s.box([*((a+b)/2)[:2],zt-.03],(.07,np.linalg.norm(a-b)+.1,.06),R0,'r')
        for e in ends: s.box([e[0],e[1],zt/2],(.06,.06,zt),R0,'r');s.box([e[0],e[1],.022],(.48,.07,.045),R0,'r')
    def tower(s,x,y,pul,h=2.2,face=(0,1,0),lift=0): # kabelstativ; returnerer punktet kabelen kommer ut
        f=nrm(face);sd=np.cross([0,0,1],f);c=np.array([x,y,0.]);R=np.stack([sd,f,[0,0,1]],1)
        for e in(-1,1): s.box(c+sd*e*.20+[0,0,h/2],(.06,.08,h),R,'r')
        s.box(c+[0,0,h],(.46,.10,.08),R,'r');s.box(c+[0,0,.03],(.62,.55,.06),R,'r')
        for k in range(10): s.box(c+[0,0,.12+k*.058+(lift if k>4 else 0)],(.29,.11,.050),R,'g',.008)
        s.cyl(c+[0,0,.68+lift],c+[0,0,h],.007);p=c+f*.10+np.array([0,0,pul]);s.box(c+f*.055+[0,0,pul],(.06,.08,.10),R,'a');s.cyl(p-sd*.014,p+sd*.014,.045,mat='g');return p+f*.03
    def cable(s,a,b): s.cyl(a,b,.0045,mat='t')
    def rope(s,m,L_,R_):
        for g in(L_,R_): g=np.array(g,float);d=nrm(g-m);s.cyl(m,g+d*.06,.013,mat='t');s.ball(g+d*.07,.024,mat='g')
    def rack(s,x=.62,y=0,h=2.2,bar=None): # stativ med to stolper
        for e in(-1,1): s.box([e*x,y,h/2],(.07,.07,h),mat='r');s.box([e*x,y,.03],(.08,1.0,.06),mat='r')
        if bar: s.cyl([-x,y,bar],[x,y,bar],.017)
    def pullup(s,z=2.25,x=.70,y=0): s.rack(x,y,z+.08,z)
    def mat_(s,c=(0,0),size=(.7,1.9)): s.box([c[0],c[1],.008],(size[0],size[1],.016),mat='p',bev=.006)
    def step(s,c,size): s.box([c[0],c[1],size[2]/2],size,mat='p',bev=.02)
KVER=lambda R:q_of(R)
def dq(P):
    MAN.pose(P);o=[];
    for b in KB: q=q_of(MAN.RR[b]);o.append((q,MAN.RR[b]@MAN.H[b]+MAN.TT[b])) # leddets egen plassering, så mellomstillingene blir riktige
    return o
GRENSE=112
def _seg(a,b,c,d): # minste avstand mellom to linjestykker
    u=b-a;v=d-c;w=a-c;A=u@u+1e-12;B=u@v;C=v@v+1e-12;D=u@w;E=v@w;N=A*C-B*B;s=min(1,max(0,(B*E-C*D)/N)) if N>1e-10 else 0.;t=min(1,max(0,(B*s+E)/C));s=min(1,max(0,(B*t-D)/A));return float(np.linalg.norm(a+u*s-c-v*t))
def _del(p): # (a,b,radius) for en utstyrsdel
    t,m,v=p;v=np.array(v,float)
    if t=='c': return v[:3],v[3:6],max(v[6],v[7])
    if t=='k': return v[:3],v[:3],v[3]
    R=np.array(rot_q(v[6:10]));k=int(np.argmax(v[3:6]));h=R[:,k]*v[3+k]/2;return v[:3]-h,v[:3]+h,float(np.sort(v[3:6])[1]/2)
def rot_q(q): w,x,y,z=q;return [[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]]
tynn=lambda p:p[0]=='c' and p[1] in('t','a') and max(p[2][6],p[2][7])<=.0125
def held(EQ,PP,j): # hvilke ender av hvilke deler følger hver hånd (EQ[fase][del], bilde j)
    n=len(EQ[0]);fast=np.zeros((n,2),bool);S=[_del(p) for p in EQ[j]]
    for i in range(n):
        a=[_del(e[i]) for e in EQ];fast[i]=[all(np.linalg.norm(q[k]-a[0][k])<1e-3 for q in a) for k in(0,1)]
    ut={}
    for s in 'LR':
        g=np.array(PP[j]['hands'][s]['at'],float) if s in PP[j].get('hands',{}) else None;M=np.zeros((n,2),bool);ut[s]=M
        if g is None: continue
        kø=[i for i in range(n) if not tynn(EQ[j][i]) and not fast[i].all() and _seg(S[i][0],S[i][1],g,g)<S[i][2]+.03];sett=set(kø)
        while kø:
            i=kø.pop();a,b,r=S[i];M[i]=~fast[i]
            for q in range(n):
                if q in sett or fast[q].all(): continue
                c,d,r2=S[q]
                if tynn(EQ[j][q]):
                    for k,e in enumerate((c,d)):
                        if not fast[q][k] and _seg(a,b,e,e)<r+.04: M[q][k]=True
                elif _seg(a,b,c,d)<r+r2+.012: sett.add(q);kø.append(q)
    return ut
def flytt(p,D,m0,m1):
    t,m,v=p;v=list(v)
    if t=='c':
        for k in range(3): v[k]+=D[k]*m0;v[3+k]+=D[k]*m1
    else:
        for k in range(3): v[k]+=D[k]*max(m0,m1)
    return [t,m,r4(v)]
def strekk(f,K=9,strak=None,mål=177):
    """Retter bevegelsen: armene strekkes helt ut der øvelsen skal gjøre det, utstyret i hendene følger med. strak='alle' = strake armer hele veien, 'nei' = ikke rør"""
    EQ=[];PP=[]
    for i in range(K): k=Kit();P=f(k,i/(K-1));EQ.append(k.P);PP.append(P)
    if strak=='nei' or any(len(e)!=len(EQ[0]) for e in EQ): return EQ,PP
    la,lb=MAN.la,MAN.lb;vin=lambda d:math.degrees(math.acos(max(-1,min(1,(la*la+lb*lb-d*d)/(2*la*lb)))));lengde=lambda v:math.sqrt(la*la+lb*lb-2*la*lb*math.cos(math.radians(v)))
    V={s:[] for s in 'LR'}
    for P in PP:
        MAN.pose(P,skinn=False)
        for s in 'LR': V[s].append(vin(MAN.info['rekk'+s][2]))
    if strak=='kropp': # hendene står fast: kroppen flyttes til armene er strake
        top=max(max(v) for v in V.values());lav=min(min(v) for v in V.values())
        if top<GRENSE: return EQ,PP
        fot=[np.array(P['feet'][s]['at'],float) for P in PP for s in 'LR'];henger=max(q[2] for q in fot)<9 and np.linalg.norm(fot[0]-fot[-2])>.02
        for i,P in enumerate(PP):
            for _ in range(8):
                MAN.pose(P,skinn=False);D=np.zeros(3);n=0
                for s in 'LR':
                    v=V[s][i]
                    if v<GRENSE-25: continue
                    m=v+(max(mål,top)-top)*max(0,(v-lav)/(top-lav+1e-6))**1.6;sh,wr,d=MAN.info['rekk'+s];x=lengde(min(m,178))-d
                    if abs(x)>1e-4 : D-=nrm(wr-sh)*x;n+=1
                if not n or np.linalg.norm(D)/n<.0008: break
                D/=n;D[0]=0
                if henger:
                    P['pelvis']=list(np.array(P['pelvis'],float)+D);P['feet']={s:dict(f_,at=list(np.array(f_['at'],float)+D)) for s,f_ in P['feet'].items()}
                else:
                    a=(np.array(P['feet']['L']['at'],float)+np.array(P['feet']['R']['at'],float))/2;sk=(MAN.info['skulderL']+MAN.info['skulderR'])/2;r=sk-a;t_=nrm(np.cross([1,0,0],r));u=math.degrees((D@t_)/np.linalg.norm(r[1:]));R_=rot([1,0,0],u);P['pelvis']=list(a+R_@(np.array(P['pelvis'],float)-a));P['pitch']=P.get('pitch',0)+u
        return EQ,PP
    MÅL={}
    for s in 'LR':
        hi,lo=max(V[s]),min(V[s]);g=[np.array(P['hands'][s]['at'],float) if s in P.get('hands',{}) else None for P in PP]
        if g[0] is None or (hi<GRENSE and strak!='alle') or all(np.linalg.norm(q-g[0])<.004 for q in g): MÅL[s]=None;continue
        MÅL[s]=[mål]*K if strak=='alle' or lo>=GRENSE else [v+(max(mål,hi)-hi)*((v-lo)/(hi-lo+1e-6))**1.6 for v in V[s]]
    if not any(MÅL.values()): return EQ,PP
    H=[held(EQ,PP,j) for j in range(K)]
    felles=any((h['L']&h['R']).any() for h in H)
    møtes=strak=='alle' and not felles and all(MÅL.values())
    for i in range(K):
        P=PP[i];tot={'L':np.zeros(3),'R':np.zeros(3)}
        for _ in range(6):
            MAN.pose(P,skinn=False);D={}
            for s in 'LR':
                if not MÅL.get(s): continue
                sh,_w,d=MAN.info['rekk'+s];d=float(d);v=nrm(np.array(P['hands'][s]['at'],float)-sh);D[s]=(v,lengde(min(MÅL[s][i],178.5))-d)
            if not D or (_>1 and max(abs(q[1]) for q in D.values())<.0008): break
            if felles and len(D)==2:
                m=nrm(D['L'][0]+D['R'][0]);x=np.mean([q[1]/max(.35,q[0]@m) for q in D.values()]);D={s:m*x for s in 'LR'}
            else: D={s:q[0]*q[1] for s,q in D.items()}
            for s,q in D.items():
                a=tot[s]+q;L=np.linalg.norm(a);a=a*min(1,.13/L) if L>0 else a;b=np.array(P['hands'][s]['at'],float)+a-tot[s];X_=1 if s=='L' else -1
                if møtes and b[0]*X_<.052: a[0]+=X_*(.052-b[0]*X_)
                P['hands'][s]=dict(P['hands'][s],at=list(np.array(P['hands'][s]['at'],float)+a-tot[s]));tot[s]=a
        L,R=H[i]['L'],H[i]['R'];ny=[]
        for q,p in enumerate(EQ[i]):
            for k in(0,1):
                l,r=L[q][k],R[q][k];d=(tot['L']+tot['R'])/2 if l and r else tot['L'] if l else tot['R'] if r else None
                if d is not None and (k==0 or p[0]=='c'): p=flytt(p,d,k==0,k==1)
            ny.append(p)
        # gulvet er fast: gikk vekta gjennom, løftes kroppen i stedet
        bunn=lambda E_:min([min(b[2] for b in _del(p)[:2])-_del(p)[2]*(1 if p[0]=='k' else abs(1-abs(nrm(np.array(p[2][3:6])-p[2][:3])[2])**2)**.5) for q,p in enumerate(E_) if p[0]!='b' and (L[q]|R[q]).any() and not tynn(p)]+[9.])
        z0,z1=bunn(EQ[i]),bunn(ny);u=min(z0,0.)-z1
        if u>.001:
            u=min(u,.09);ny=[flytt(p,(0,0,u),(L[q]|R[q])[0],(L[q]|R[q])[1]) for q,p in enumerate(ny)];P['pelvis']=list(np.array(P['pelvis'],float)+[0,0,u])
            for s in 'LR': P['hands'][s]=dict(P['hands'][s],at=list(np.array(P['hands'][s]['at'],float)+[0,0,u]))
        EQ[i]=ny
    return EQ,PP
TORSO=None
def dybde(EQ,PP,H=None,luft=.022):
    """Senk stang/håndtak helt ned til brystet i bunnen av pressen"""
    global TORSO
    K=len(PP)
    if TORSO is None: TORSO=MAN.W[:,[MAN.ix[b] for b in MAN.B if b.startswith('spine') or b.startswith('clavicle')]].sum(1)>.75
    H=[held(EQ,PP,j) for j in range(K)];G=[(np.array(P['hands']['L']['at'],float)+np.array(P['hands']['R']['at'],float))/2 for P in PP];aktiv=[s for s in 'LR' if np.linalg.norm(np.array(PP[0]['hands'][s]['at'],float)-np.array(PP[-1]['hands'][s]['at'],float))>.1]
    if not aktiv: return EQ,PP
    d=[]
    for P in PP: MAN.pose(P,skinn=False);d.append(MAN.info['rekk'+aktiv[0]][2])
    j=int(np.argmin(d));i0=int(np.argmax(d));v=np.mean([np.array(PP[j]['hands'][s]['at'],float)-np.array(PP[i0]['hands'][s]['at'],float) for s in aktiv],0);v[0]=0;v=nrm(v)
    V=MAN.pose(PP[j])[TORSO];g=np.array(PP[j]['hands'][aktiv[0]]['at'],float);stang=(H[j]['L']&H[j]['R']).any();o=np.array(V@v)
    p0=g+0;p0[0]=0;q=V-p0;til=q-np.outer(q@v,v);nær=(np.linalg.norm(til[:,1:],axis=1)<.03)&(np.abs(V[:,0])<(.16 if stang else .17));
    if not nær.any(): return EQ,PP
    flate=(q[nær]@v).min();x=float(np.clip(flate-(.0145+luft if stang else -.005),-.06,.14))
    for i in range(K):
        w=((d[i0]-d[i])/(d[i0]-d[j]+1e-9))**1.5;D=v*x*w;m={s:H[i][s] if s in aktiv else np.zeros_like(H[i][s]) for s in 'LR'};M=m['L']|m['R'];EQ[i]=[flytt(p,D,M[q][0],M[q][1]) if M[q].any() else p for q,p in enumerate(EQ[i])]
        for s in aktiv: PP[i]['hands'][s]=dict(PP[i]['hands'][s],at=list(np.array(PP[i]['hands'][s]['at'],float)+D))
    return EQ,PP,round(x,3)
def bake(f,K=9,meta=None,strak=None,dyp=False):
    fr=[];eq=[];miss=0;ms={}
    EQ,PP=strekk(f,K,strak)
    if dyp: EQ,PP=dybde(EQ,PP)[:2]
    for i in range(K):
        P=PP[i];fr.append(dq(P));eq.append(EQ[i])
        for a,b in MAN.info.items():
            if a[:3] in('arm','bei') and b>ms.get(a,0): ms[a]=round(b,3)
    for j in range(len(KB)):
        for i in range(1,K):
            if fr[i][j][0]@fr[i-1][j][0]<0: fr[i][j]=(-fr[i][j][0],fr[i][j][1])
    B=[]
    for j in range(len(KB)):
        v=[r4([*fr[i][j][0],*fr[i][j][1]]) for i in range(K)];B.append(v[:1] if all(np.allclose(v[0],w,atol=2e-4) for w in v) else v)
    E=[]
    assert all(len(e)==len(eq[0]) for e in eq),'ulikt antall utstyrsdeler i ulike faser'
    for j in range(len(eq[0])):
        v=[eq[i][j][2] for i in range(K)];E.append([eq[0][j][0],eq[0][j][1],v[:1] if all(np.allclose(v[0],w,atol=1e-4) for w in v) else v])
    return dict(b=B,e=E,**(meta or {})),{a:b for a,b in ms.items() if b>.004}
