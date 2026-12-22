import sys;sys.path[:0]=['/home/claude/fig','/home/claude/m3']
from figur import *
from fig import *
import json,struct
from mathutils.bvhtree import BVHTree
from mathutils import Vector
M=pickle.load(open('man.pkl','rb')) if 0 else None
from bygg_man import lagman
M=lagman();ix={b:i for i,b in enumerate(BN)}
# ---- hode: radielt avstøp av hodet, glattet -> utstillingsdukke
hd=M.H['head'];c=np.array([0,hd[1]-.030,hd[2]+.055]);bv=BVHTree.FromPolygons([tuple(p) for p in V],[tuple(int(i) for i in f) for f in F]);nu,nv=72,54
U=np.array([[math.sin(math.pi*i/nv)*math.sin(2*math.pi*j/nu),-math.sin(math.pi*i/nv)*math.cos(2*math.pi*j/nu),math.cos(math.pi*i/nv)] for i in range(nv+1) for j in range(nu)])
Rr=np.zeros(len(U))
for k,u in enumerate(U):
    h=bv.ray_cast(Vector(c+u*.4),Vector(-u),.4);Rr[k]=.4-h[3] if h[0] is not None else .1
RR_=Rr.reshape(nv+1,nu)
from scipy.ndimage import gaussian_filter,median_filter
low=np.array([math.cos(math.pi*i/nv) for i in range(nv+1)])
RR_[low<-.62]=np.minimum(RR_[low<-.62],.125)
S1=gaussian_filter(RR_,(1.2,1.2),mode=('nearest','wrap'));S3=gaussian_filter(RR_,(4.2,4.2),mode=('nearest','wrap'))
az=np.array([abs((j/nu*2+1)%2-1) for j in range(nu)]) # 0 foran, 1 bak
earm=np.exp(-((az-.52)/.10)**2)[None]*np.exp(-((low[:,None]+.02)/.26)**2) # ører glattes helt bort
RH=S3*.5+S1*.5;RH=RH*(1-earm)+np.minimum(S3,.083)*earm;RH=gaussian_filter(RH,(1.6,1.6),mode=('nearest','wrap'));RH[0]=RH[0].mean();RH[-1]=RH[-1].mean()
HV=c+U*RH.reshape(-1)[:,None];HF=[]
for i in range(nv):
    for j in range(nu):
        a,b=i*nu+j,i*nu+(j+1)%nu
        HF.append([a+nu,b+nu,b,a])
# ---- kroppsnett uten hode og føtter; grove hender beholdes som de er
headw=W[:,[ix[b] for b in BN if any(k in b for k in('head','jaw','eye','tongue','levator','oris','risorius','temporalis','orbicularis','special','oculi'))]].sum(1)
z=V[:,2];ank=M.seg['anL'][2];neckcut=hd[2]+.006;bad=(z>neckcut)|(z<ank-.030)|((np.abs(V[:,0])>.064)&(z>hd[2]-.03)&(z<1.9)&(headw>.3))|((z<ank+.012)&(V[:,1]<M.seg['anL'][1]-.036))
# haka og ansiktet dras inn i hodeformen i stedet for å klippes bort, så halsen blir tett
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
fk=ss((hd[1]-.012-V2[:,1])/.03)*ss((z-(hd[2]-.120))/.03)*(np.abs(V2[:,0])<.14)*(headw>.005)
dv=V2-c;rv=np.linalg.norm(dv,axis=1);uv=dv/np.maximum(rv,1e-9)[:,None];iv=np.arccos(np.clip(uv[:,2],-1,1))/math.pi*nv;ju=(np.arctan2(uv[:,0],-uv[:,1])/(2*math.pi)*nu)%nu
from scipy.ndimage import map_coordinates
RT=np.concatenate([RH,RH[:,:1]],1);lim=map_coordinates(RT,[iv,ju],order=1,mode='nearest')*.93
kutt=hd[2]-.055+.30*(V2[:,1]-hd[1])
bad=(z>kutt)|((z<ank-.030)|((z<ank+.012)&(V[:,1]<M.seg['anL'][1]-.036)));keep=~bad[F].any(1) if 0 else ~bad[F].all(1);Fb=F[keep]
# grovere hender: sub 2 er for tett -> behold (forenkles under)
out=dict()
use=np.unique(Fb);mp=-np.ones(n,int);mp[use]=np.arange(len(use));Fb=mp[Fb]
BV=V2[use];BW=W[use];Bm=gm[use];Bg=groove[use];Bb=buk[use]
# jevnere vekter: sterkt rundt nakke/trapes, lett i skulder og armhule, så huden ikke rives opp når armene løftes
import scipy.sparse as sp
E_=np.concatenate([Fb[:,[a,b]] for a,b in((0,1),(1,2),(2,0))] if Fb.shape[1]==3 else [Fb[:,[a,b]] for a,b in((0,1),(1,2),(2,3),(3,0))]);E_=E_[E_[:,0]!=E_[:,1]];m_=len(BV);Ad=sp.coo_matrix((np.ones(2*len(E_)),(np.r_[E_[:,0],E_[:,1]],np.r_[E_[:,1],E_[:,0]])),(m_,m_)).tocsr();Ad.data[:]=1;Ad=sp.diags(1/np.maximum(Ad.sum(1).A1 if hasattr(Ad.sum(1),'A1') else np.asarray(Ad.sum(1)).ravel(),1))@Ad
ax_=np.abs(BV[:,0]);nk_=ss((BV[:,2]-1.38)/.05)*ss((1.535-BV[:,2])/.05)*ss((.19-ax_)/.05);sk_=.5*ss((BV[:,2]-1.12)/.06)*ss((1.52-BV[:,2])/.05)*ss((.33-ax_)/.05);al_=np.maximum(nk_,sk_)[:,None]
for _ in range(26): BW=BW*(1-al_)+(Ad@BW)*al_
# skulderkula og armhulen: bred overgang, så huden ikke revner når armen er over hodet
_sj=[M.H['upperarm01.'+q] for q in 'LR'];_dj=np.min([np.linalg.norm(BV-j-np.array([-.012*np.sign(j[0]),0,-.005]),axis=1) for j in _sj],0);_ax=np.min([np.linalg.norm((BV-j-np.array([-.02*np.sign(j[0]),.01,-.095]))*[1,.8,.8],axis=1) for j in _sj],0);_al=(.65*np.maximum(ss((.175-_dj)/.08),ss((.115-_ax)/.05)))[:,None]
_gl=(.5*ss((.075-_ax)/.03))[:,None]
for _ in range(14): BV=BV*(1-_gl)+(Ad@BV)*_gl # armhulen glattes, ellers blir furene til tagger når armen løftes
Bg=Bg*(1-_gl[:,0]*1.6)
_q=np.where(_al[:,0]>0)[0];_k=BW[_q].max(0)>0;_Aq=Ad[_q].tocsr();_X=BW[:,_k].copy()
for _ in range(450): _X[_q]=_X[_q]*(1-_al[_q])+(_Aq@_X)*_al[_q]
BW[:,_k]=_X
BW/=BW.sum(1,keepdims=True)
# legghuden trekkes litt inn nederst så den ikke stikker ut av skoen
for S_ in 'LR':
    a_=M.seg['an'+S_];q_=(np.sign(BV[:,0])==(1 if S_=='L' else -1));k_=q_*ss((ank+.062-BV[:,2])/.05)*.30;BV[:,:2]=BV[:,:2]*(1-k_)[:,None]+(a_[:2]+np.array([0,.004]))*k_[:,None]
# shorts: mørkt felt
hz=M.seg['hiL'][2];x=np.abs(BV[:,0]);legz=np.interp(x,[0,.08,.2],[hz-.10,hz-.145,hz-.155]);arm=BW[:,[ix[b] for b in BN if any(k in b for k in('arm','wrist','finger','metac','shoulder'))]].sum(1)
sh=np.minimum(np.clip(.5+(BV[:,2]-legz)/.04,0,1),np.clip(.5+(hz+.075-.02*(BV[:,1]<0)-BV[:,2])/.04,0,1))*(arm<.3)
# shorts dekker furene foran
A2=None
# ---- sko
def sko(S):
    V0=M.V;zz=V0[:,2];sd=(V0[:,0]>0) if S=='L' else (V0[:,0]<0);Q=V0[sd&(zz<ank*.75)];q=Q[:,:2];cc=q.mean(0);u=np.linalg.svd(q-cc)[2][0];u=u if u[1]<0 else -u;nn=np.array([-u[1],u[0]]);l=(q-cc)@u;a,b=l.min()-.010,l.max()+.014;Le=b-a;zb=Q[:,2].min();side=(q-cc)@nn;inn=1 if (nn[0]<0)==(S=='L') else -1
    T=.5-.5*np.cos(np.linspace(0,math.pi,44));hw=np.interp(T,[0,.12,.35,.55,.72,.86,1],[.036,.039,.037,.043,.050,.046,.030]);off=np.interp(T,[0,.3,.6,.8,1],[0,0,.002,.006,.012])*inn;top=np.interp(T,[0,.05,.22,.36,.52,.70,.86,1],[.100,.108,.112,.106,.084,.060,.048,.036]);top=gaussian_filter(top,1.5)
    midl=np.array([np.median(side[abs(l-(a+Le*t))<.03]) if (abs(l-(a+Le*t))<.03).any() else 0 for t in T]);midl=np.convolve(np.pad(midl,4,'edge'),np.ones(9)/9,'valid');rnd=np.minimum(1,np.minimum(np.sqrt(np.clip(1-((.10-T)/.10).clip(0)**2,0,1)),np.sqrt(np.clip(1-((T-.84)/.16).clip(0)**2,0,1))));bl=np.clip((T-.62)/.16,0,1);bl=bl*bl*(3-2*bl);VV=[];FF=[];BB=[];CC=[];K=30
    for nm,wf,z0,z1,sup in(('o',0,.004,top,.80),('s',.0055,-.014,.016,.22)):
        o0=len(VV)
        for k,t in enumerate(T):
            w=max(hw[k]*rnd[k]+wf,.004);m=cc+u*(a+Le*t)+nn*(midl[k]+off[k]);lo,hi=z0,z1 if np.isscalar(z1) else z0+(z1[k]-z0)*(.45+.55*rnd[k])
            for g in range(K):
                th=2*math.pi*g/K;ct,st=math.cos(th),math.sin(th);VV.append([*(m+nn*w*np.sign(ct)*abs(ct)**sup),zb+(lo+hi)/2+(hi-lo)/2*np.sign(st)*abs(st)**(sup if st>0 else .25)]);BB.append(bl[k]);CC.append(2 if nm=='o' else 3)
        FF+=[[o0+k*K+g,o0+k*K+(g+1)%K,o0+(k+1)*K+(g+1)%K,o0+(k+1)*K+g] for k in range(len(T)-1) for g in range(K)]
        for k,rv in((0,1),(len(T)-1,0)):
            r=[o0+k*K+g for g in range(K)];ci=len(VV);VV.append(np.mean([VV[i] for i in r],0).tolist());BB.append(bl[k]);CC.append(CC[-1])
            for g in range(K): a_,b_=r[g],r[(g+1)%K];FF.append([ci,b_,a_,a_] if rv else [ci,a_,b_,b_])
    WW=np.zeros((len(VV),len(BN)));WW[:,ix['foot.'+S]]=1-np.array(BB);WW[:,ix['toe1-1.'+S]]=BB;VV=np.array(VV);FF=np.array(FF);
    # riktig vei på flatene
    c_=VV.mean(0);nr=np.cross(VV[FF[:,1]]-VV[FF[:,0]],VV[FF[:,2]]-VV[FF[:,0]]);s_=np.sign((nr*(VV[FF].mean(1)-c_)).sum(1)).sum()
    return VV,(FF if s_>0 else FF[:,::-1]),WW,np.array(CC)
parts=[(BV,Fb,BW,Bm,Bg,sh,np.zeros(len(BV)))]
# halskjerne under haka
nk0,nk1=M.H['neck02'],M.H['head'];kv=[];kf=[]
for i,t in enumerate(np.linspace(0,1,8)):
    cc_=nk0*(1-t)+(nk1+np.array([0,.0,.035]))*t+np.array([0,-.018,0])
    for j in range(24): q_=2*math.pi*j/24;kv.append(cc_+np.array([.043*math.sin(q_),-(.040+.018*t)*math.cos(q_),0]))
for i in range(7):
    for j in range(24): kf.append([i*24+j,i*24+(j+1)%24,(i+1)*24+(j+1)%24,(i+1)*24+j])
kv=np.array(kv);kw=np.zeros((len(kv),len(BN)));tt=np.repeat(np.linspace(0,1,8),24);kw[:,ix['neck03']]=1-tt;kw[:,ix['head']]=tt
0 and parts.append((kv,np.array(kf),kw,np.zeros((len(kv),len(GN))),np.zeros(len(kv)),np.zeros(len(kv)),np.zeros(len(kv))))
for S in 'LR': a,b_,w,c_=sko(S);parts.append((a,b_,w,np.zeros((len(a),len(GN))),np.zeros(len(a)),np.zeros(len(a)),c_))
TV=[];TF=[];k=0
for p in parts: TV.append(p[0]);TF.append(p[1]+k);k+=len(p[0])
TV=np.concatenate(TV);TF=np.concatenate(TF);TW=np.concatenate([p[2] for p in parts]);TG=np.concatenate([p[3] for p in parts]);Tg=np.concatenate([p[4] for p in parts]);Ts=np.concatenate([p[5] for p in parts]);Tk=np.concatenate([p[6] for p in parts])

# ---- forenkling: færre punkter, særlig i hendene
import bmesh
def forenkle(V,F,W,G,extra,ratio,grp=None):
    me=bpy.data.meshes.new('d');me.from_pydata(V.tolist(),[],[[int(i) for i in dict.fromkeys(f)] for f in F]);o=bpy.data.objects.new('d',me);bpy.context.scene.collection.objects.link(o)
    m=o.modifiers.new('d','DECIMATE');m.ratio=ratio;m.use_collapse_triangulate=True
    if grp is not None:
        g=o.vertex_groups.new(name='g')
        for lv in np.unique(grp): g.add([int(i) for i in np.where(grp==lv)[0]],float(lv),'REPLACE')
        m.vertex_group='g';m.vertex_group_factor=8
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();v=np.array([p.co[:] for p in e.vertices]);f=np.array([list(t.vertices) for t in e.loop_triangles]);dd,ii=cKDTree(V).query(v,k=3);w=1/np.maximum(dd,1e-6);w/=w.sum(1,keepdims=True);bpy.data.objects.remove(o)
    av=lambda A:(A[ii]*w.reshape(w.shape+(1,)*(A.ndim-1))).sum(1);return v,f,av(W),av(G),[av(x) for x in extra]
NH=int(len(BV));hand=(BW[:,[ix[b] for b in BN if any(k in b for k in('wrist','finger','metac'))]].sum(1)>.6);nb0=len(BV)
Bg=Bg*(1-.8*ss((BV[:,2]-1.425)/.03)*(np.abs(BV[:,0])<.085));import hode;hd_,_h=hode.deler(M,forenkle,len(GN));parts[1:1]=hd_;print('hode',[len(q[0]) for q in hd_])
# halsen festes til hodet: huden legges helt inntil hodeflaten mot skjøten
_ss=ss;_ht=cKDTree(_h['V']);_ku=lambda P:hd[2]-.055+.30*(P[:,1]-hd[1]);_wk=lambda P:_ss((P[:,2]-_ku(P)+.034)/.026)
_w=_wk(BV)*(BV[:,2]>1.4);_d,_i=_ht.query(BV);BV=BV*(1-_w)[:,None]+_h['V'][_i]*_w[:,None];Bg=Bg*(1-_w);BW=BW*(1-_w)[:,None]+_h['W'][_i]*_w[:,None]
hf=hand[Fb].any(1)
def del_(fm,ratio):
    u=np.unique(Fb[fm]);q=-np.ones(nb0,int);q[u]=np.arange(len(u));return forenkle(BV[u],q[Fb[fm]],BW[u],Bm[u],[Bg[u],sh[u],Bb[u]],ratio)
P1=del_(~hf,.36);P2=del_(hf,.17);v1,f1,w1,g1=[np.concatenate([a,b]) for a,b in zip(P1[:4],(P2[0],P2[1]+len(P1[0]),P2[2],P2[3]))];gr1,s1,b1=[np.concatenate([a,b]) for a,b in zip(P1[4],P2[4])];print('kropp',len(P1[0]),'hender',len(P2[0]))
vv=[v1];ff=[f1];ww=[w1];gg=[g1];grr=[gr1];ss=[s1];kk=[np.zeros(len(v1))];k=len(v1)
for p in parts[1:]:
    q=p[1];t=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]);t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];vv.append(p[0]);ff.append(t+k);ww.append(p[2]);gg.append(p[3]);grr.append(p[4]);ss.append(p[5]);kk.append(p[6]);k+=len(p[0])
TV,TF,TW,TG,Tg,Ts,Tk=[np.concatenate(x) for x in(vv,ff,ww,gg,grr,ss,kk)]
Tb=np.concatenate([b1,np.zeros(len(TV)-len(b1))]);TN=np.concatenate([normals(a,b) for a,b in zip(vv,[f-o for f,o in zip(ff,np.cumsum([0]+[len(x) for x in vv[:-1]]))])])
_q=np.where((Tk==0)&(TV[:,2]>1.44)&(np.abs(TV[:,0])<.1))[0];_d,_i=_ht.query(TV[_q]);_w=(_wk(TV[_q])*(_d<.004))[:,None];_n=TN[_q]*(1-_w)+_h['N'][_i]*_w;TN[_q]=_n/np.maximum(np.linalg.norm(_n,axis=1,keepdims=True),1e-9)
pickle.dump(dict(N=TN,V=TV,F=TF,W=TW,G=TG,groove=Tg,shorts=Ts,kind=Tk,GN=GN,B=BN),open('hel.pkl','wb'));print(TV.shape,TF.shape,len(BV))
if __name__=='__main__':
    from vis import vis
    C=np.tile(np.array([.20,.205,.215]),(len(TV),1))*(1-.55*Tg)[:,None];Tx=np.clip((Ts-.5)*8+.5,0,1);C=C*(1-Tx[:,None])+Tx[:,None]*np.array([.03,.031,.035]);C[Tk==2]=[.05,.05,.055];C[Tk==3]=[.45,.44,.42]
    act=sys.argv[1].split(',');m=np.clip(sum(TG[:,GN.index(k)] for k in act)*1.6-.3,0,1)[:,None];C=C*(1-m)+m*np.array([.85,.16,.03])*(1-.5*Tg[:,None]);vis(TV,TF,C,'/tmp/v.png',az=(25,205,80),scale=1.8,res=(480,900))
# ---- eksport til appen
FB=[b for b in BN if b.startswith('finger')]
KB=['root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head']+[b+'.'+S for S in 'LR' for b in('clavicle','shoulder01','upperarm01','upperarm02','lowerarm01','lowerarm02','wrist','upperleg01','upperleg02','lowerleg01','lowerleg02','foot','toe1-1')]+FB
par=M.par;mpB=[]
for b in BN:
    q=b
    if b.startswith('toe'): q='toe1-1.'+b[-1]
    while q not in KB: q=par[q] if par[q] else 'root'
    mpB.append(KB.index(q))
WK=np.zeros((len(TV),len(KB)));np.add.at(WK.T,np.array(mpB),TW.T)
top=np.argsort(-WK,1)[:,:4];tw=np.take_along_axis(WK,top,1);tw/=tw.sum(1,keepdims=True);tw=np.round(tw*255).astype(int);tw[:,0]+=255-tw.sum(1)
g=TG.copy();g[:,0]=0
for q in('skraa','mage','innside','sart','korsrygg'): g[:,GN.index(q)]*=1-np.clip((Ts-.30)/.2,0,1) # ingen muskelfarge oppå shortsen
t2=np.argsort(-g,1)[:,:2];gv=np.clip(np.take_along_axis(g,t2,1),0,1)
lo,hi=TV.min(0),TV.max(0);q16=np.round((TV-lo)/(hi-lo)*65535).astype('<u2')
nb8=np.round(TN*127).astype('i1');n_=len(TV)
buf=b''.join([q16.tobytes(),nb8.tobytes(),top.astype('u1').tobytes(),tw.astype('u1').tobytes(),t2.astype('u1').tobytes(),np.round(gv*255).astype('u1').tobytes(),(np.round(Tk)+8*np.round(np.clip(Tb,0,1)*31)).astype('u1').tobytes(),np.round(np.clip(Tg,0,1)*255).astype('u1').tobytes(),np.round(np.clip(Ts,0,1)*255).astype('u1').tobytes()])
buf+=b'\0'*(-len(buf)%2)+TF.astype('<u2').tobytes()
hdr=json.dumps(dict(ledd=[[round(float(x),5) for x in M.H[b]] for b in KB],n=n_,t=len(TF),lo=lo.tolist(),hi=hi.tolist(),bones=KB,muskler=GN)).encode();hdr+=b' '*(-(len(hdr)+4)%4)
import gzip;raw=struct.pack('<I',len(hdr))+hdr+buf;os.makedirs('web',exist_ok=True);open('web/figur.bin','wb').write(gzip.compress(raw,9));json.dump(KB,open('kb.json','w'));print('figur.bin',len(raw),os.path.getsize('web/figur.bin'))
