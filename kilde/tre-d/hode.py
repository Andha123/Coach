"""Menneskelig hode: ansikt (MakeHuman, CC0) med kjevelinje, øyne, bryn, lepper og kort hår. lag(M) -> deler til pakk.py"""
import sys;sys.path[:0]=['/home/claude/fig','/home/claude/m3']
import bpy,numpy as np,math,glob,os,json
from fig import nrm,rot,D
ANS={'chin/chin-width-incr':.1,'chin/chin-prominent-incr':.25,'chin/chin-bones-incr':.35,'head/head-oval':.35,'head/head-scale-vert-decr':.15,'cheek/l-cheek-bones-incr':.2,'cheek/r-cheek-bones-incr':.2,'eyes/l-eye-height2-incr':.08,'eyes/r-eye-height2-incr':.08,'mouth/mouth-angles-up':.55,'mouth/mouth-scale-horiz-incr':.12}
def rå():
    V=[];F=[];G=[];g='';HF={}
    for l in open(D+'3dobjs/base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f '):
            q=[int(p.split('/')[0])-1 for p in l.split()[1:]]
            if g=='body': F.append(q)
            elif 'eye' in g and 'lash' not in g: HF.setdefault(g,[]).append(q)
    V=np.array(V)
    def T(p,w):
        for l in open(p):
            if l[0]=='#' or not l.strip(): continue
            i,x,y,z=l.split();V[int(i)]+=w*np.array([float(x),float(y),float(z)])
    m=D+'targets/macrodetails/';T(m+'caucasian-male-young.target',1);T(m+'universal-male-young-maxmuscle-averageweight.target',1);T(m+'proportions/male-young-maxmuscle-averageweight-idealproportions.target',.8)
    for p in glob.glob(D+'targets/**/*.target',recursive=True):
        b=os.path.basename(p)
        if 'incr' in b and 'muscle' in b and 'macro' not in p: T(p,.95)
        if b.startswith('stomach-tone-incr'): T(p,.8)
    for k,w in ANS.items(): T(D+'targets/'+k+'.target',w)
    return V,F,HF
def lag(M,zc=None):
    V,F,HF=rå();used=sorted({i for f in F for i in f});lo=min(V[i][1] for i in used);C=lambda p:np.stack([p[...,0],-p[...,2],p[...,1]-lo],-1)*.1;P=C(V);mp={v:i for i,v in enumerate(used)}
    hd=M.H['head'];zc=hd[2]-.055 if zc is None else zc
    Fh=[f for f in F if max(P[i][2] for i in f)>zc-.012+.30*(P[f[0]][1]-hd[1])];ids=sorted({i for f in Fh for i in f});m2={v:i for i,v in enumerate(ids)}
    me=bpy.data.meshes.new('h');me.from_pydata([tuple(P[i]) for i in ids],[],[[m2[i] for i in f] for f in Fh]);o=bpy.data.objects.new('h',me);bpy.context.scene.collection.objects.link(o)
    act=[j for j in range(len(M.B)) if M.W[[mp[i] for i in ids],j].max()>1e-3]
    for j in act:
        g=o.vertex_groups.new(name=str(j))
        for a,i in enumerate(ids):
            w=M.W[mp[i],j]
            if w>1e-4: g.add([a],float(w),'REPLACE')
    s=o.modifiers.new('s','SUBSURF');s.levels=2;e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());q=e.to_mesh()
    HV=np.array([v.co[:] for v in q.vertices]);HN=np.array([v.normal[:] for v in q.vertices]);HF_=np.array([list(p.vertices) for p in q.polygons]);HW=np.zeros((len(HV),len(M.B)))
    for v in q.vertices:
        for g in v.groups: HW[v.index,int(o.vertex_groups[g.group].name)]=g.weight
    HW/=np.maximum(HW.sum(1,keepdims=True),1e-9)
    øyne=[]
    for k,fs in HF.items():
        p=P[sorted({i for f in fs for i in f})];c=(p.max(0)+p.min(0))/2;øyne.append((c,float((p.max(0)-p.min(0))[0]/2)))
    return dict(V=HV,N=HN,F=HF_,W=HW,oyne=øyne,hd=hd,zc=zc)
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def deler(M,forenkle,nG):
    """[(V,F,W,G,fure,shorts,slag)] slag: 0 hud, 4 hår/bryn, 5 øyehvitt, 6 iris, 7 pupill"""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    h=lag(M);V,N,F,W=h['V'],h['N'],h['F'],h['W'];hj=M.ix['head'];nB=W.shape[1];ut=[];W1=lambda n:np.eye(nB)[[hj]*n]
    oy=[o for o in h['oyne'] if o[1]>.01];ez=oy[0][0][2]
    bv=BVHTree.FromPolygons([tuple(p) for p in V],[tuple(int(i) for i in f) for f in F])
    fram=lambda x,z:(lambda r:np.array(r[0]) if r[0] is not None else None)(bv.ray_cast(Vector((x,-.5,z)),Vector((0,1,0)),1.))
    # munnen: dypeste punkt i midtlinja mellom nese og hake
    zs=np.linspace(ez-.085,ez-.052,120);ys=np.array([fram(.004,z)[1] for z in zs]);i0=int(np.argmax(ys-np.interp(zs,[zs[0],zs[-1]],[ys[0],ys[-1]])));zm=zs[i0]
    leppe=ss((1-np.sqrt((V[:,0]/.0265)**2+((V[:,2]-zm+.0005)/.0088)**2))/.35)*(V[:,1]<h['hd'][1]-.075)
    # innsiden av munn og øyehuler er usynlig og fjernes
    c=np.array([0,h['hd'][1]-.03,ez]);
    ku=h['hd'][2]-.055+.30*(V[:,1]-h['hd'][1]);du=ku-V[:,2];Vh=V-N*(.0006*ss((du+.004)/.004)+.006*ss((du-.004)/.010))[:,None]
    a=forenkle(Vh,F,W,np.zeros((len(V),nG)),[leppe*.62],.155);ut.append((a[0],a[1],a[2],a[3],a[4][0],np.zeros(len(a[0])),np.zeros(len(a[0]))))
    # hår
    y0=h['hd'][1]+.047;x,y,z=V.T;dz=ez-1.6402
    zH=np.interp(y,[-.150,-.125,-.105,-.088,-.074,-.066,-.030,.0,.045],np.array([1.702,1.701,1.697,1.682,1.655,1.626,1.600,1.584,1.572]))+dz
    er=(np.abs(x)>.0745)&(z<1.67+dz)&(z>1.58+dz)&(y>-.09)&(y<0);e0,e1=np.array([y[er],z[er]]).min(1),np.array([y[er],z[er]]).max(1);print('øre',e0,e1)
    ec=(e0+e1)/2;er_=(e1-e0)/2+np.array([.004,.005]);ed=(np.sqrt(((y-ec[0])/er_[0])**2+((z-ec[1])/er_[1])**2)-1)*.02
    f_=(z-zH)*.85;f_=np.where(np.abs(x)>.05,np.minimum(f_,ed),f_);topp=ss((z-1.690-dz)/.035);t=(.0022+.0125*topp+.007*topp*ss((-.055-y)/.05))*ss((f_+.0005)/.013)-.0012*(1-ss((f_+.004)/.005))
    str_=np.sin(x*900+np.sin(y*70)*2.2)*.5+np.sin(x*430-y*60)*.5+.35*np.sin(x*1500+y*150)
    S=V+N*(t+.0011*str_*ss(f_/.012)*(.35+.65*topp))[:,None]+np.array([0,.004,.002])*(topp*ss((-.06-y)/.05))[:,None]
    fk=(f_[F].min(1)>-.0045);u=np.unique(F[fk]);q=-np.ones(len(V),int);q[u]=np.arange(len(u));a=forenkle(S[u],q[F[fk]],W[u],np.zeros((len(u),nG)),[str_[u]],.40)
    ut.append((a[0],a[1],a[2],a[3],np.clip(.30-.45*a[4][0],0,1),np.zeros(len(a[0])),np.full(len(a[0]),4.)))
    # øyne
    for c,r in oy:
        r*=.985;c=np.array(c)+[0,.0006,0]
        for slag,g0,g1,rr,n0 in((5,0,115,1.,16),(6,0,29,1.006,5),(7,0,12.5,1.012,3)):
            nu=28;P=[];Q=[]
            for i in range(n0+1):
                th=math.radians(g0+(g1-g0)*i/n0)
                for j in range(nu): ph=2*math.pi*j/nu;P.append(c+r*rr*np.array([math.sin(th)*math.cos(ph),-math.cos(th),math.sin(th)*math.sin(ph)]))
            for i in range(n0):
                for j in range(nu): Q.append([i*nu+j,(i+1)*nu+j,(i+1)*nu+(j+1)%nu,i*nu+(j+1)%nu])
            P=np.array(P);ut.append((P,np.array(Q),W1(len(P)),np.zeros((len(P),nG)),np.zeros(len(P)),np.zeros(len(P)),np.full(len(P),float(slag))))
    # bryn
    for sg in(1,-1):
        P=[];Q=[];n=26;m=5
        for i in range(n):
            k=i/(n-1);bx=.0125+.036*k;bz=ez+.0148+.0048*math.sin(min(1,k*1.25)*math.pi*.62)-.0062*max(0,k-.62)**1.2*2.2;b=.0042*(1-.62*k**1.6)*min(1,.55+k*4)
            for j in range(m):
                v=j/(m-1)*2-1;p=fram(sg*bx,bz+v*b);p=p if p is not None else np.array([sg*bx,-.14,bz]);P.append(p+np.array([0,-.0016*(1-v*v)-.0002,0]))
        for i in range(n-1):
            for j in range(m-1): f=[i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1];Q.append(f if sg>0 else f[::-1])
        P=np.array(P);ut.append((P,np.array(Q),W1(len(P)),np.zeros((len(P),nG)),np.zeros(len(P)),np.zeros(len(P)),np.full(len(P),4.)))
    return [(u[0],u[1] if u[1].shape[1]==4 else np.concatenate([u[1],u[1][:,2:3]],1))+tuple(u[2:]) for u in ut],h
