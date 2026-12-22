import sys,pickle;sys.path[:0]=['/home/claude/fig','/home/claude/m3']
import numpy as np,math
from scipy.sparse import coo_matrix
import bpy

d=pickle.load(open('kropp.pkl','rb'));V,N,F,W,X,L,marg,gm,GN,E,BN=[d[k] for k in('V','N','F','W','X','L','marg','gm','GN','E','B')];n=len(V)
A=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();deg=np.maximum(np.asarray(A.sum(1)),1)
sm=lambda Y,k,a=.6:[Y:=(1-a)*Y+a*(A@Y)/deg for _ in range(k)][-1]
# avstand til nærmeste muskelgrense (langs flaten, omtrentlig via KD-tre på grensepunkter)
from scipy.spatial import cKDTree
mid=[];
diff=X[E[:,0]]!=X[E[:,1]];lab=np.array(L)
def grp(i): return GN[gm[i].argmax()]
P=(V[E[diff,0]]+V[E[diff,1]])/2;T=cKDTree(P);D,_=T.query(V)
# senestreker på magen + midtlinje
rect=np.array(['rectus abdominis' in s for s in lab])[X]
zl=np.array([1.075,1.135,1.195]);dz=np.min(np.abs(V[:,2:3]-zl-np.abs(V[:,:1])*.10),1);D2=np.where(rect,np.minimum(D,np.minimum(dz,np.abs(V[:,0]))),D)
has=np.array([s!='' for s in lab])[X];D2=np.where(has,D2,.03);D2=np.minimum(D2,.03)
amp=np.where(rect,.0050,.0042)*np.where(V[:,2]>1.49,.35,1)
amp=amp*np.where(gm[:,GN.index('sete2')]>.5,.35,1);b=amp*(1-np.exp(-(D2/.0085)**1.4))-amp*.62 # fure på grensa, buet muskel
fib=0
disp=sm(b[:,None],2)[:,0]*sm(has[:,None].astype(float),12)[:,0]
# store muskelbuker: hver muskelgruppe hvelver seg ut fra grensa, så musklene skilles av formen og ikke av streker
STOR=dict(bryst=.022,fdelt=.014,sdelt=.014,bdelt=.014,trapes=.010,lats=.016,ovrerygg=.009,biceps=.012,triceps=.011,underarm=.006,forside=.014,bakside=.012,legg=.012,sete=.010,mage=.0045,skraa=.003,korsrygg=.005,innside=.004,sete2=.004)
BUE=dict(fdelt=.028,sdelt=.028,bdelt=.028,biceps=.023,triceps=.025,bryst=.024,lats=.026,ovrerygg=.022,forside=.024,bakside=.022,sete=.026,mage=.014)
gi_=gm.argmax(1);hg=gm.max(1)>.35;gi_=np.where(hg,gi_,-1);gd_=np.where(np.isin(gi_,[GN.index(q) for q in('fdelt','sdelt','bdelt')]),GN.index('sdelt'),gi_);kg=gd_*2+(V[:,0]>0);dg_=kg[E[:,0]]!=kg[E[:,1]];PG=(V[E[dg_,0]]+V[E[dg_,1]])/2;DG,_=cKDTree(PG).query(V)
Ag=np.array([STOR.get(GN[i],0) if i>=0 else 0 for i in gi_]);Rg=np.array([BUE.get(GN[i],.019) if i>=0 else .019 for i in gi_])
FASONG=.42 # hvor mye musklene hvelver seg ut (1 = kroppsbygger). Eieren vil ha slank og atletisk
Ag=Ag*FASONG;stor=Ag*(1-np.exp(-(DG/Rg)**1.5))
br_=gi_==GN.index('bryst');stor=np.where(br_,stor*(1.18-.55*np.clip((V[:,2]-1.29)/.12,0,1)),stor) # brystet er fyldigst nede
fure=np.where(hg,.0028*np.exp(-(DG/.0075)**2),0)
hnd=W[:,[i for i,b in enumerate(BN) if any(k in b for k in('wrist','finger','metac'))]].sum(1);dem=np.clip(1-hnd*2,0,1)
disp=disp*.80+(sm(stor[:,None],26)[:,0]-sm(fure[:,None],1)[:,0])*dem
V2=V+N*disp[:,None]
groove=np.exp(-(D2/.0045)**2)*has
# fargefelt: fargen følger hver enkelt muskel, sterkest midt på muskelbuken og svakere mot kant og sene
_ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
Di=np.where(rect,D2,D)
buk=np.where(hg,(1-np.exp(-(DG/(.50*Rg))**1.5))*(.45+.55*(1-np.exp(-(Di/.0065)**1.5))),0)
_h=cKDTree(V[hnd>.5]).query(V)[0]
buk*=np.where(gi_==GN.index('underarm'),.15+.85*_ss((_h-.025)/.10),1)*np.where(gi_==GN.index('legg'),.15+.85*_ss((V[:,2]-.17)/.13),1)
buk=sm(buk[:,None],4)[:,0]
def normals(V,F):
    Nn=np.zeros_like(V);a=V[F];c=np.cross(a[:,2]-a[:,0],a[:,3]-a[:,1]) if F.shape[1]==4 else np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
    for k in range(F.shape[1]): np.add.at(Nn,F[:,k],c)
    return Nn/np.maximum(np.linalg.norm(Nn,axis=1,keepdims=True),1e-12)
if __name__=='__main__':
    from vis import vis
    act={k:1 for k in sys.argv[1].split(',')} if len(sys.argv)>1 else {}
    C=np.tile(np.array([.20,.205,.215]),(n,1));C*=(1-.55*groove)[:,None]
    m=sum(gm[:,GN.index(k)] for k in act) if act else np.zeros(n);m=np.clip(m*1.6-.3,0,1);C=C*(1-m[:,None])+m[:,None]*np.array([.85,.16,.03])*(1-.5*groove[:,None])
    vis(V2,F,C,'/tmp/v.png',scale=1.8)
