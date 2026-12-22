import sys,importlib,numpy as np
sys.path[:0]=['/home/claude/m3','/home/claude/m3/ov']
import lib;from bake import *;from bake import _del,rot_q,_seg;from strak import strak,dyp
g=sys.argv[1];navn=set(sys.argv[2:]);importlib.import_module(g)
F=[];[F.extend([(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)]) for f in MAN.F];F=np.array(F)
def grp(b):
    s=b[-1] if b[-2]=='.' else ''
    for k,n in (('finger','hånd'),('metac','hånd'),('wrist','hånd'),('lowerarm','underarm'),('upperarm','overarm'),('shoulder','skulder'),('clav','skulder'),('foot','fot'),('toe','fot'),('lowerleg','legg'),('upperleg','lår'),('neck','hals'),('spine','kropp'),('breast','kropp'),('pelvis','kropp'),('root','kropp')):
        if b.startswith(k): return n+s
    return 'hode'
G=np.array([grp(b) for b in MAN.B])[MAN.W.argmax(1)]
def wind(V,P):
    T=V[F];o=[]
    for p in P:
        a,b,c=T[:,0]-p,T[:,1]-p,T[:,2]-p;A,B,C=(np.sqrt((q*q).sum(1)) for q in(a,b,c))
        n=(a*np.cross(b,c)).sum(1);d=A*B*C+(a*b).sum(1)*C+(b*c).sum(1)*A+(c*a).sum(1)*B;o.append(np.arctan2(n,d).sum()/(2*np.pi))
    return np.abs(np.array(o))
for n,(f,m) in lib.E.items():
    if navn and n not in navn: continue
    EQ,PP=strekk(f,9,strak(n))
    if dyp(n): EQ,PP=dybde(EQ,PP)[:2]
    R={}
    for i in range(0,9):
        P=PP[i];V=MAN.pose(P);hd=[np.array(P['hands'][s]['at'],float) for s in P.get('hands',{})]
        lo,hi=V.min(0)-.0,V.max(0)
        for q,p in enumerate(EQ[i]):
            t,mt,v=p;v=np.array(v,float);a,b,r=_del(p)
            L=np.linalg.norm(b-a);key=f'{q}{t}{mt}'
            def add(nm,dep):
                k=(key,nm)
                if dep>R.get(k,(0,0))[0]: R[k]=(dep,i/8)
            if t=='c' and max(v[6],v[7])<.03:
                S=a+(b-a)*np.linspace(0.01,.99,max(3,min(60,int(L/.025))))[:,None];S=S[((S>lo)&(S<hi)).all(1)]
                S=np.array([s for s in S if all(np.linalg.norm(s-h)>.075 for h in hd)])
                if len(S)==0: continue
                S=np.array([s for s in S if ((V-s)**2).sum(1).min()<.13**2 or 1])
                w=wind(V,S)>.5
                if w.any():
                    for s in S[w]: D=((V-s)**2).sum(1);j=D.argmin();add(G[j],float(np.sqrt(D[j])))
                continue
            if t=='k': dd=v[3]-np.linalg.norm(V-v[:3],axis=1)
            elif t=='c':
                u=(b-a)/(L+1e-9);x=(V-a)@u;rr=np.linalg.norm(V-a-np.outer(x,u),axis=1);dd=np.minimum(np.minimum(x,L-x),max(v[6],v[7])-rr)
            else:
                Rm=np.array(rot_q(v[6:10]));y=np.abs((V-v[:3])@Rm);dd=(v[3:6]/2-y).min(1)
            nær=np.array([np.linalg.norm(V-h,axis=1)<.11 for h in hd]).any(0) if hd else np.zeros(len(V),bool)
            dd=np.where(nær&np.char.startswith(G,'hånd'),-1,dd)
            for j in np.where(dd>.012)[0]: add(G[j],float(dd[j]))
    A={}
    for (k,nm),(d,i) in R.items():
        kk=k.lstrip('0123456789')+' '+nm
        if d>A.get(kk,(0,))[0]: A[kk]=(round(d,3),i,k)
    print(n,'|',' ; '.join(f'{k} {v[0]*100:.1f}cm @{v[1]} ({v[2]})' for k,v in sorted(A.items(),key=lambda q:-q[1][0])),flush=True)
