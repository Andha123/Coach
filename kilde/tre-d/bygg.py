import sys;sys.path[:0]=['/home/claude/fig','/home/claude/m3']
import bpy,math,numpy as np,pickle
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from fig import *
import sk
def imp(p):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=p);return sk.world()
A=imp(sk.R+'anatomy.glb');toA=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1)/1000
GR=[('bryst',['pectoralis major']),('fdelt',['clavicular part of left deltoid','clavicular part of right deltoid']),('sdelt',['acromial part']),('bdelt',['spinal part of left deltoid','spinal part of right deltoid']),
('trapes',['descending part']),('ovrerygg',['transverse part of left trap','transverse part of right trap','ascending part','infraspinatus','teres minor','rhomboid','supraspinatus']),('lats',['latissimus','teres major']),('korsrygg',['posterior layer of thoracolumbar']),
('biceps',['biceps brachii','brachialis','coracobrachialis']),('triceps',['triceps','anconeus']),('underarm',['flexor carpi','palmaris longus','pronator teres','flexor digitorum superf','brachioradialis','extensor carpi','extensor digitorum','extensor digiti minimi','pollicis longus','extensor pollicis','flexor digitorum profundus','extensor indicis']),
('mage',['rectus abdominis']),('skraa',['external oblique','serratus anterior','internal oblique']),('sete',['gluteus maximus']),('sete2',['gluteus medius','tensor fasciae']),('forside',['rectus femoris','vastus']),('innside',['adductor longus','adductor magnus','gracilis','pectineus','adductor brevis']),('sart',['sartorius']),('bakside',['biceps femoris','semitendinosus','semimembranosus']),
('legg',['gastrocnemius','soleus','plantaris']),('skinne',['tibialis anterior','fibularis','extensor digitorum longus','extensor hallucis longus']),('itb',['iliotibial']),('hals',['sternocleidomastoid','splenius','scalenus','sternohyoid','omohyoid','levator scapulae'])]
GN=['']+[g for g,_ in GR]
def gid(n):
    n=n.lower()
    if 'digitorum longus' in n or 'hallucis longus' in n: return GN.index('skinne') if 'extensor' in n else 0
    if 'foot' in n or 'capitis' in n and 'splenius' not in n or 'pectoralis minor' in n: return 0
    for i,(g,k) in enumerate(GR):
        if any(x in n for x in k): return i+1
    return 0
seg={'torso':{1,2,3,4,5,6,7,8,12,13,14,15,23},'overarm':{1,2,3,4,9,10,7},'underarm':{11,9,10},'laar':{14,15,16,17,18,19,22,13},'legg':{20,21,19,18},'hals':{5,23}}
gi={n:gid(n) for n in A};names=[n for n in A if gi[n]];print(len(names))
B={}
for s_,ids in seg.items():
    for S in 'LR':
        V=[];F=[];T=[];k=0
        for n in names:
            if gi[n] not in ids: continue
            v,f=A[n];v=toA(v);cx=np.median(v[:,0])
            if s_ in('overarm','underarm','laar','legg') and cx*(1 if S=='L' else -1)<0: continue
            V.append(v);F+=[[i+k for i in q] for q in f];T+=[n]*len(f);k+=len(v)
        V=np.concatenate(V);B[s_+S]=(BVHTree.FromPolygons([tuple(p) for p in V],F),T)
M=Man(.95,.8)
z=M.V[:,2];tr=1-.075*np.exp(-((z-1.085)/.085)**2);arm=M.W[:,[M.ix[q] for q in M.B if any(k in q for k in('arm','wrist','finger','metac'))]].sum(1);M.V[:,0]*=1-(1-tr)*(1-arm);M.V[:,1]=(M.V[:,1]+.01)*(1-(1-tr)*.8*(1-arm))-.01
from scipy.sparse import coo_matrix
# finmasket kropp: fjern hode, føtter; hender grovt
Wn=lambda ks:M.W[:,[M.ix[b] for b in M.B if any(k in b for k in ks)]].sum(1)
hv=(Wn(['head','jaw','eye','tongue','levator','oris','risorius','temporalis','orbicularis','special','oculi'])>.5)&(M.V[:,2]>1.55)
me=bpy.data.meshes.new('k');me.from_pydata([tuple(v) for v in M.V],[],M.F);o=bpy.data.objects.new('k',me);bpy.context.scene.collection.objects.link(o)
for j in range(len(M.B)): 
    g=o.vertex_groups.new(name=str(j));w=M.W[:,j]
    for i in np.where(w>1e-4)[0]: g.add([int(i)],float(w[i]),'REPLACE')
SUB=int(sys.argv[1]) if len(sys.argv)>1 else 1
m=o.modifiers.new('s','SUBSURF');m.levels=SUB;dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);q=e.to_mesh()
V=np.array([v.co[:] for v in q.vertices]);N=np.array([v.normal[:] for v in q.vertices]);F=np.array([list(p.vertices) for p in q.polygons]);W=np.zeros((len(V),len(M.B)))
for v in q.vertices:
    for g in v.groups: W[v.index,int(o.vertex_groups[g.group].name)]=g.weight
W/=np.maximum(W.sum(1,keepdims=True),1e-9);print('kropp',V.shape,F.shape)
# segmentkart MH -> atlas
def segmap(a0,a1,b0,b1,na,nb,rs): # a = MH, b = atlas
    da,db=np.array(a1)-a0,np.array(b1)-b0;Fa,Fb=frame(da,na),frame(db,nb);sc=np.array([np.linalg.norm(db)/np.linalg.norm(da),rs[0],rs[1]])
    return lambda P,Nn:(((P-a0)@Fa*sc)@Fb.T+b0,(Nn@Fa)@Fb.T)
G=M.seg;R={}
AJ=dict(sh=[.163,-.070,1.315],el=[.222,-.072,1.040],wr=[.252,-.112,.800],hi=[.088,-.075,.812],kn=[.070,-.085,.372],an=[.070,-.080,.012])
for S,sg in(('L',1),('R',-1)):
    J={k:np.array([v[0]*sg,v[1],v[2]]) for k,v in AJ.items()}
    nA=np.array([0,-1.,0]) # framside
    palmA=nrm([-sg*.55,-.85,0])
    nu=np.cross(G['el'+S]-G['sh'+S],G['wr'+S]-G['el'+S]);# albueakse
    fu=nrm(np.cross(nrm(nu),nrm(G['el'+S]-G['sh'+S])));fu=fu if fu@(G['wr'+S]-G['el'+S])>0 else -fu # bøyeside = biceps
    fl=nrm(np.cross(nrm(nu),nrm(G['wr'+S]-G['el'+S])));fl=fl if fl@fu>0 else -fl
    R['overarm'+S]=segmap(G['sh'+S],G['el'+S],J['sh'],J['el'],fu,nrm([sg*.10,-1,0]),(.72,.72))
    R['underarm'+S]=segmap(G['el'+S],G['wr'+S],J['el'],J['wr'],G['pn'+S],palmA,(.80,.80))
    R['laar'+S]=segmap(G['hi'+S],G['kn'+S],J['hi'],J['kn'],nA,nrm([sg*.42,-1,0]),(.84,.84));R['legg'+S]=segmap(G['kn'+S],G['an'+S],J['kn'],J['an'],nA,nA,(.80,.80))
    tz=np.array([[.0,-.10],[.945,.812],[1.0,.90],[1.15,1.05],[1.27,1.185],[1.401,1.315],[1.50,1.395],[1.80,1.65]])
    def torso(P,Nn):
        Q=P.copy();Q[:,2]=np.interp(P[:,2],tz[:,0],tz[:,1]);Q[:,0]=P[:,0]*np.interp(P[:,2],[.9,1.1,1.25,1.4],[.85,.84,.80,.80]);Q[:,1]=(P[:,1]+.02)*.82-.075;return Q,Nn
    R['torso'+S]=torso;R['hals'+S]=torso
sb={}
for b in M.B:
    S=b[-1] if b[-2:] in('.L','.R') else 'L'
    s_='overarm' if 'upperarm' in b else 'underarm' if any(k in b for k in('lowerarm','wrist','finger','metac')) else 'laar' if 'upperleg' in b else 'legg' if any(k in b for k in('lowerleg','foot','toe')) else 'hals' if any(k in b for k in('neck','head','jaw')) else 'torso'
    sb.setdefault(s_+S,[]).append(M.ix[b])
keys=list(sb);SW=np.stack([W[:,sb[k]].sum(1) for k in keys],1)
# stem per hjørne: beste treff vektet med segmentvekt
lab=np.array(['']*len(V),dtype=object);best=np.zeros(len(V))
for c,k in enumerate(keys):
    s_,S=k[:-1],k[-1];ii=np.where(SW[:,c]>.25)[0];P,Nn=R[k](V[ii],N[ii])
    for i,p,n in zip(ii,P,Nn):
        kk=k if s_!='torso' else 'torsoL'
        bvh,T=B[kk];n=nrm(n);h=bvh.ray_cast(Vector(p+n*.05),Vector(-n),.11);w=SW[i,c]
        if h[0] is None: h=bvh.find_nearest(Vector(p),.05);w*=.6
        if h[0] is not None and w>best[i]:
            best[i]=w;t=T[h[2]];x_,y_,z_=V[i]
            if s_=='torso':
                sd='left' if x_>0 else 'right';f=n[1]<-.2
                if y_<0 and f and .96<z_<1.265 and abs(x_)<np.interp(z_,[.96,1.05,1.15,1.265],[.045,.066,.074,.070]): t=sd+' rectus abdominis'
                elif n[1]>.2 and z_<1.21 and abs(x_)<np.interp(z_,[.99,1.04,1.10,1.21],[.03,.075,.065,.02]) and 'gluteus' not in t: t=sd+' posterior layer of thoracolumbar fascia'
                elif 'rectus abd' in t: t=sd+' external oblique'
            lab[i]=t
z=V[:,2];hand=W[:,[M.ix[b] for b in M.B if any(k in b for k in('wrist','finger','metac'))]].sum(1)>.5;lab[hand]='';lab[z<.10]='' 
L=sorted(set(lab));li={n:i for i,n in enumerate(L)};X=np.array([li[a] for a in lab])
# glatting av etiketter: flertall i naboskap
E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]);E=np.unique(np.sort(E,1),axis=0)
O=np.eye(len(L),dtype=np.float32)[X]
A_=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(len(V),len(V))).tocsr();deg=np.asarray(A_.sum(1))
def sm(Y,n,a=.6):
    for _ in range(n):
        Y=(1-a)*Y+a*(A_@Y)/np.maximum(deg,1)
    return Y
nS=SUB**2
for r in range(4): O=np.eye(len(L),dtype=np.float32)[sm(O,7*nS).argmax(1)]
Y=sm(O,4*nS);X=Y.argmax(1);s2=np.sort(Y,1);marg=s2[:,-1]-s2[:,-2] # 0 på grensa
GG=np.array([gi.get(n,0) for n in L]);gm=np.stack([Y[:,GG==g].sum(1) if (GG==g).any() else np.zeros(len(V)) for g in range(len(GN))],1)
print({GN[g]:int((GG[X]==g).sum()) for g in range(len(GN))})
pickle.dump(dict(V=V,N=N,F=F,W=W,X=X,L=L,marg=marg,gm=gm,GN=GN,E=E,B=M.B),open('kropp.pkl','wb'))
