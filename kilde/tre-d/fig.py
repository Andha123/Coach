import bpy,json,math,numpy as np,sys,os,glob
sys.path.insert(0,'/home/claude/fig')
D='/home/claude/fig/mh/makehuman/data/'
def nrm(v): v=np.asarray(v,float);n=np.linalg.norm(v);return v/n if n>1e-9 else v
def rot(ax,deg): # rotasjon om akse
    a=nrm(ax);t=math.radians(deg);K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
def frame(d,n): # d = lengderetning, n = omtrentlig normal
    d=nrm(d);n=np.asarray(n,float);n=nrm(n-d*(n@d));return np.stack([d,n,np.cross(d,n)],1)
def q_of(R):
    t=np.trace(R)
    if t>0: s=math.sqrt(t+1)*2;q=[.25*s,(R[2,1]-R[1,2])/s,(R[0,2]-R[2,0])/s,(R[1,0]-R[0,1])/s]
    else:
        i=int(np.argmax(np.diag(R)));j,k=(i+1)%3,(i+2)%3;s=math.sqrt(max(1e-12,R[i,i]-R[j,j]-R[k,k]+1))*2;q=[0]*4;q[0]=(R[k,j]-R[j,k])/s;q[i+1]=.25*s;q[j+1]=(R[j,i]+R[i,j])/s;q[k+1]=(R[k,i]+R[i,k])/s
    return nrm(q)
def slerpR(A,B,t):
    R=A.T@B;a=math.acos(max(-1,min(1,(np.trace(R)-1)/2)))
    if a<1e-5: return A
    ax=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]);
    return A@rot(ax,math.degrees(a*t)) if np.linalg.norm(ax)>1e-6 else A
# kroppsfasong: andel av den største muskelkroppen, og hvor brede skuldre/smal midje (1 = kroppsbygger)
KM=float(os.environ.get('KM','.25'));KI=float(os.environ.get('KI','.5'));KW=float(os.environ.get('KW','.15'))
def makro(T):
    m=D+'targets/macrodetails/';T(m+'caucasian-male-young.target',1)
    for k,w in(('maxmuscle',KM),('averagemuscle',1-KM)):
        T(m+f'universal-male-young-{k}-averageweight.target',w);T(m+f'proportions/male-young-{k}-averageweight-idealproportions.target',KI*w)
class Man:
    tom=None
    def __init__(s,mw=.55,tone=0):
        V=[];F=[];g=''
        for l in open(D+'3dobjs/base.obj'):
            if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
            elif l.startswith('g '): g=l.split()[1]
            elif l.startswith('f ') and g=='body': F.append([int(q.split('/')[0])-1 for q in l.split()[1:]])
        V=np.array(V)
        def T(p,w):
            for l in open(p):
                if l[0]=='#' or not l.strip(): continue
                i,x,y,z=l.split();V[int(i)]+=w*np.array([float(x),float(y),float(z)])
        makro(T)
        for p in glob.glob(D+'targets/**/*.target',recursive=True):
            b=os.path.basename(p)
            if 'incr' in b and 'muscle' in b and 'macro' not in p: T(p,mw)
            if tone and b.startswith('stomach-tone-incr'): T(p,tone)
        rig=json.load(open(D+'rigs/default.mhskel'));W=json.load(open(D+'rigs/default_weights.mhw'))['weights']
        J={k:V[i].mean(0) for k,i in rig['joints'].items()};used=sorted({i for f in F for i in f});mp={v:i for i,v in enumerate(used)};lo=min(V[i][1] for i in used)
        C=lambda p:np.array([p[0],-p[2],p[1]-lo])*.1
        s.V=np.array([C(V[i]) for i in used]);s.F=[[mp[i] for i in f] for f in F];s.B=list(rig['bones']);s.ix={b:i for i,b in enumerate(s.B)};s.par={b:rig['bones'][b]['parent'] for b in s.B}
        s.H={b:C(J[rig['bones'][b]['head']]) for b in s.B};s.T={b:C(J[rig['bones'][b]['tail']]) for b in s.B}
        s.W=np.zeros((len(used),len(s.B)))
        for n,ws in W.items():
            if n in s.ix:
                for i,w in ws:
                    if i in mp: s.W[mp[i],s.ix[n]]+=w
        s.W/=np.maximum(s.W.sum(1,keepdims=True),1e-9)
        nb=[set() for _ in s.V]
        for f in s.F:
            for a,b in zip(f,f[1:]+f[:1]): nb[a].add(b);nb[b].add(a)
        s.nb=nb
        s.seg={}
        for S in 'LR':
            s.seg['sh'+S]=s.H['upperarm01.'+S];s.seg['el'+S]=s.H['lowerarm01.'+S];s.seg['wr'+S]=s.H['wrist.'+S];s.seg['hi'+S]=s.H['upperleg01.'+S];s.seg['kn'+S]=s.H['lowerleg01.'+S];s.seg['an'+S]=s.H['foot.'+S]
            k=np.mean([s.H[f'finger{q}-1.'+S] for q in(2,3,4,5)],0);s.seg['mc'+S]=k
            lat=nrm(s.H['finger2-1.'+S]-s.H['finger5-1.'+S]);d=nrm(k-s.seg['wr'+S]);pn=nrm(np.cross(d,lat))*(1 if S=='L' else -1) # håndflatens retning
            s.seg['pn'+S]=pn
        s.la=np.linalg.norm(s.seg['elL']-s.seg['shL']);s.lb=np.linalg.norm(s.seg['wrL']-s.seg['elL']);s.lc=np.linalg.norm(s.seg['knL']-s.seg['hiL']);s.ld=np.linalg.norm(s.seg['anL']-s.seg['knL'])
    def ik(s,a,t,l1,l2,pole):
        d=t-a;L=np.linalg.norm(d);L2=min(L,(l1+l2)*.9985);u=nrm(d);p=np.asarray(pole,float);p=nrm(p-u*(p@u));x=(l1*l1-l2*l2+L2*L2)/(2*L2);h=math.sqrt(max(0,l1*l1-x*x));return a+u*x+p*h,a+u*L2,L-L2
    def pose(s,P,skinn=True):
        RR={};TT={}
        def setb(b,R,o_rest,o_new): RR[b]=R;TT[b]=o_new-R@o_rest
        yaw=P.get('yaw',0);base=rot([0,0,1],yaw)@rot([0,1,0],P.get('roll',0))@rot([1,0,0],P.get('pitch',0)) # pitch>0 = framover
        pel=np.array(P['pelvis'],float);o0=(s.seg['hiL']+s.seg['hiR'])/2
        R=base;setb('root',R,o0,pel)
        for S in 'LR': RR['pelvis.'+S]=R;TT['pelvis.'+S]=TT['root']
        fx,lt,tw=(list(P.get('spine',[0,0,0]))+[0,0])[:3];prev='root'
        for b,w in zip(('spine05','spine04','spine03','spine02','spine01'),(.18,.24,.24,.2,.14)):
            R=R@rot([1,0,0],fx*w)@rot([0,1,0],lt*w)@rot([0,0,1],tw*w);setb(b,R,s.H[b],RR[prev]@s.H[b]+TT[prev]);prev=b
        chest=(R,TT['spine01']);nf=(list(np.atleast_1d(P.get('neck',0)))+[0,0])[:3]
        for b,w in zip(('neck01','neck02','neck03','head'),(.25,.25,.2,.3)):
            R=R@rot([1,0,0],nf[0]*w)@rot([0,0,1],nf[1]*w);setb(b,R,s.H[b],RR[prev]@s.H[b]+TT[prev]);prev=b
        s.info={};cR,cT=chest;at=lambda p:cR@p+cT
        for S in 'LR':
            sg=1 if S=='L' else -1;h=P['hands'][S] if S in P.get('hands',{}) else None
            sh0=s.seg['sh'+S];
            if h is None: h=dict(at=at(sh0+np.array([sg*.12,-.02,-.55])).tolist(),pole=(cR@np.array([sg*.4,1,0])).tolist())
            G=np.array(h['at'],float);pole=np.array(h.get('pole',(cR@np.array([sg*.5,.8,-.3])).tolist()),float)
            # kragebein følger armen
            cl0=s.H['clavicle.'+S];Rc=cR;sh=at(sh0)
            def krage(q,G_): # q=0: skulderen ligger rolig på plass, q=1: strekkes så langt den går mot hånda
                sh=at(sh0)
                for _ in range(2):
                    dl=cR.T@nrm(G_-sh);el=math.degrees(math.asin(max(-1,min(1,dl[2]))));up=max(0,el+25)*.33;fw=max(-18,min(26,(-dl[1])*24))
                    up=(up*(.72+.28*q) if el>20 else up*(.5+.5*q))+h.get('shrug',0);fw=(fw*(.22+.78*q) if fw>0 else fw)+h.get('prot',0)
                    Rc=cR@rot([0,1,0],-sg*up)@rot([0,0,1],-sg*fw);sh=Rc@(sh0-cl0)+at(cl0)
                return Rc,sh
            Rc,sh=krage(0,G)
            wr=G.copy();f=nrm(G-sh);hd=f;pn=None
            for _ in range(8):
                e,w2,miss=s.ik(sh,wr,s.la,s.lb,pole);f=nrm(w2-e)
                if 'axis' in h: # rundt grep: aksen peker mot tommelen
                    A=nrm(h['axis']);hd=nrm(f-A*(f@A));
                    if 'hand' in h: hh=np.array(h['hand'],float);hd=nrm(nrm(hh-A*(hh@A))*h.get('hw',.7)+hd*(1-h.get('hw',.7)))
                    pn=np.cross(A,hd)*(-1 if S=='L' else 1);wr=G-hd*.082-pn*.030
                elif 'palm' in h: pn=nrm(h['palm']);hd=nrm(h.get('hand',f));hd=nrm(hd-pn*(hd@pn));wr=G-hd*h.get('off',.085)-pn*.022
                else: hd=f;wr=G-hd*.085
            nå=(s.la+s.lb)*.9985
            if np.linalg.norm(wr-sh)>nå: # strekk skulderen bare så mye som trengs
                lo,hi=0,1
                for _ in range(7):
                    q=(lo+hi)/2;hi,lo=(q,lo) if np.linalg.norm(wr-krage(q,G)[1])<=nå else (hi,q)
                Rc,sh=krage(hi,G)
            # overarmen kan ikke vris bak fram: albuen holdes innenfor det et skulderledd klarer
            ud=nrm(wr-sh);dl=cR.T@ud;ref=np.array([0,1.,0]);v0=np.array([0,0,-1.])
            fl=math.atan2(-dl[1],-dl[2]) if (-dl[1]>0 or dl[2]<0) else math.pi # bøy forover først, så ut til siden
            fl*=1-min(1,max(0,(abs(dl[0])-.45)/.5));Rs=np.array([[1,0,0],[0,math.cos(fl),math.sin(fl)],[0,-math.sin(fl),math.cos(fl)]])
            a0=Rs@v0;kr=np.cross(a0,dl);nk=np.linalg.norm(kr);R2=rot(kr,math.degrees(math.atan2(nk,a0@dl))) if nk>1e-6 else np.eye(3);nøy=cR@(R2@(Rs@ref))
            pp=nrm(pole-ud*(pole@ud));nøy=nrm(nøy-ud*(nøy@ud));vr=math.degrees(math.atan2(np.cross(nøy,pp)@ud,nøy@pp));s.info['vri'+S]=vr*sg
            aa=abs(vr);mv=vr if aa<=100 else math.copysign(100*(180-aa)/80,vr);ww=min(1,max(0,(np.linalg.norm(wr-sh)/(s.la+s.lb)-.70)/.15)) # bak fram -> naturlig side, bare når armen er åpen
            if ww>0 and aa>100 and not h.get('fri'): pole=rot(ud,ww*(mv-vr))@pp
            e,w2,miss=s.ik(sh,wr,s.la,s.lb,pole);s.info['arm'+S]=round(float(miss),3);s.info['rekk'+S]=(sh.copy(),wr.copy(),float(np.linalg.norm(wr-sh)))
            u0=nrm(s.seg['el'+S]-sh0);l0=nrm(s.seg['wr'+S]-s.seg['el'+S]);n0=nrm(np.cross(u0,l0));u1=nrm(e-sh);l1=nrm(w2-e);uu=nrm(w2-sh);n1=nrm(np.cross(nrm(pole-uu*(pole@uu)),uu)) # hengselaksen følger alltid albueretningen, så ledd aldri snur
            Ru=frame(u1,n1)@frame(u0,n0).T;Rl=frame(l1,n1)@frame(l0,n0).T
            if pn is None: pn=Rl@s.seg['pn'+S]
            h0=nrm(s.seg['mc'+S]-s.seg['wr'+S]);Rh=frame(hd,pn)@frame(h0,s.seg['pn'+S]).T
            B0=frame(v0,np.array([-1.,0,0]))@frame(u0,n0).T;an_=math.degrees(math.atan2(nk,a0@dl));Mk=lambda k:(rot(kr,k*an_) if nk>1e-6 else np.eye(3))@np.array([[1,0,0],[0,math.cos(k*fl),math.sin(k*fl)],[0,-math.sin(k*fl),math.cos(k*fl)]])
            Nb=cR@Mk(1)@B0;Kc=slerpR(np.eye(3),Rc@cR.T,.55)
            setb('clavicle.'+S,Rc,cl0,at(cl0));setb('shoulder01.'+S,Kc@cR@Mk(.55)@slerpR(np.eye(3),B0,.55),sh0,sh);
            # mindre vridning øverst i overarmen
            sw=lambda Rfull,d0,d1,Rb,t:(lambda Rs:slerpR(Rs,Rfull,t))((lambda a:rot(np.cross(a,d1),math.degrees(math.acos(max(-1,min(1,a@d1))))) @ Rb if np.linalg.norm(np.cross(a,d1))>1e-6 else Rb)(nrm(Rb@d0)))
            setb('upperarm01.'+S,slerpR(sw(Ru,u0,u1,Nb,0),Ru,.4),sh0,sh);setb('upperarm02.'+S,Ru,sh0,sh)
            Rf=(lambda a:rot(np.cross(a,l1),math.degrees(math.acos(max(-1,min(1,a@l1)))))@Rh if np.linalg.norm(np.cross(a,l1))>1e-6 else Rh)(nrm(Rh@l0))
            setb('lowerarm01.'+S,slerpR(Rl,Rf,.3),s.seg['el'+S],e);setb('lowerarm02.'+S,slerpR(Rl,Rf,.8),s.seg['el'+S],e);setb('wrist.'+S,Rh,s.seg['wr'+S],w2)
            curl=h.get('curl',1 if 'axis' in h else .12);lat=nrm(s.H['finger2-1.'+S]-s.H['finger5-1.'+S])
            ax=np.cross(h0,s.seg['pn'+S]) # bøyeakse: fingre → håndflate
            for q in range(1,6):
                Rp=Rh;pb='wrist.'+S
                for k in range(1,4):
                    b=f'finger{q}-{k}.{S}'
                    if q==1: # tommelen legges rundt grepet (tommel.json, se m3/tommel.py)
                        if s.tom is None: s.tom=json.load(open('/home/claude/m3/tommel.json'))
                        tl=nrm(np.cross(h0,s.seg['pn'+S]))*(1 if S=='L' else -1);tl=tl if (s.H['finger1-1.'+S]-s.seg['wr'+S])@tl>0 else -tl;c3=s.tom[k-1];tv=(h0*c3[0]+tl*c3[1]+s.seg['pn'+S]*c3[2])*(1 if S=='L' else -1)*curl;Rp=Rp@rot(tv,math.degrees(np.linalg.norm(tv)))
                    else: Rp=Rp@rot(ax,(68,88,48)[k-1]*curl)
                    setb(b,Rp,s.H[b],RR[pb]@s.H[b]+TT[pb]);pb=b
            hipR=base;hp=RR['root']@s.seg['hi'+S]+TT['root'];ft=P['feet'][S];A=np.array(ft['at'],float);kp=np.array(ft.get('pole',(base@np.array([sg*.25,-1,0])).tolist()),float)
            kn,an,miss=s.ik(hp,A,s.lc,s.ld,kp);s.info['bein'+S]=round(float(miss),3)
            u0=nrm(s.seg['kn'+S]-s.seg['hi'+S]);l0=nrm(s.seg['an'+S]-s.seg['kn'+S]);u1=nrm(kn-hp);l1=nrm(an-kn);uu=nrm(an-hp);xh=nrm(np.cross(nrm(kp-uu*(kp@uu)),uu));fr=np.array([0,-1.,0]) # kneets hengselakse, snur aldri
            Ru=frame(u1,np.cross(u1,xh))@frame(u0,fr).T;Rl=frame(l1,np.cross(l1,xh))@frame(l0,fr).T
            setb('upperleg01.'+S,slerpR(base,Ru,.75),s.seg['hi'+S],hp);setb('upperleg02.'+S,Ru,s.seg['hi'+S],hp);setb('lowerleg01.'+S,Rl,s.seg['kn'+S],kn);setb('lowerleg02.'+S,Rl,s.seg['kn'+S],kn)
            toe=np.array(ft.get('toe',[sg*.2,-1,0]),float);sole=np.array(ft.get('sole',[0,0,-1]),float);sole=nrm(sole-nrm(toe)*(sole@nrm(toe)));Rf=frame(toe,sole)@frame(np.array([0,-1.,0]),np.array([0,0,-1.])).T
            setb('foot.'+S,Rf,s.seg['an'+S],an);s.info['kne'+S]=kn;s.info['ankel'+S]=an;s.info['hånd'+S]=G;s.info['albue'+S]=e;s.info['skulder'+S]=sh
            bend=ft.get('ball',0)
            for b in s.B:
                if b.startswith('toe') and b.endswith('.'+S): RR[b]=Rf@rot([1,0,0],-bend) if '-1.' in b else None
            for b in s.B:
                if b.startswith('toe') and b.endswith('.'+S):
                    r0=np.mean([s.H[f'toe{q}-1.'+S] for q in range(1,6)],0);R3=Rf@rot([1,0,0],-bend);setb(b,R3,r0,Rf@r0+TT['foot.'+S])
        for b in s.B: # alt som ikke er satt, følger forelderen
            if b not in RR:
                p=s.par[b]
                while p not in RR: p=s.par[p]
                RR[b]=RR[p];TT[b]=TT[p]
        s.RR=RR;s.TT=TT
        if not skinn: return
        # dobbel kvaternion-skinning
        Q=np.array([q_of(RR[b]) for b in s.B]);t=np.array([TT[b] for b in s.B]);Q2=np.zeros_like(Q)
        Q2[:,0]=-.5*(t*Q[:,1:]).sum(1);Q2[:,1:]=.5*(Q[:,:1]*t+np.cross(t,Q[:,1:]))
        dom=s.W.argmax(1);sgn=np.sign(np.einsum('ij,kj->ik',Q[dom],Q)+1e-12);w=s.W*sgn;q=w@Q;d=w@Q2;n=np.linalg.norm(q,axis=1,keepdims=True);q/=n;d/=n
        v=s.V;a=q[:,:1];b=q[:,1:];r=v+2*np.cross(b,np.cross(b,v)+a*v);tr=2*(a*d[:,1:]-d[:,:1]*b+np.cross(b,d[:,1:]));s.info['hode']=RR['head']@(s.H['head']+np.array([0,0,.07]))+TT['head'];return r+tr
