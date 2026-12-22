"""Finner kabler/strikk som går gjennom armer eller kropp, og hender som krysser hverandre"""
import sys,importlib,numpy as np
sys.path[:0]=['/home/claude/m3','/home/claude/m3/ov']
import lib;from bake import *;from bake import _del,_seg;from strak import strak,dyp
navn=set(sys.argv[1:])
for g in 'bryst skuldre1 skuldre2 triceps rygg biceps forside bakside mage trapeshel'.split():
    lib.E.clear();importlib.import_module(g);o=[]
    for n,(f,m) in lib.E.items():
        if navn and n not in navn: continue
        EQ,PP=strekk(f,9,strak(n))
        if dyp(n): EQ,PP=dybde(EQ,PP)[:2]
        W={};kr=0
        for i in range(0,9,2):
            P=PP[i];MAN.pose(P,skinn=False);I=MAN.info;h=[np.array(P['hands'][s]['at'],float) if s in P.get('hands',{}) else None for s in 'LR']
            if h[0] is not None and h[1] is not None: kr=min(kr,round(float(h[0][0]-h[1][0]),2))
            for q,p in enumerate(EQ[i]):
                if not(p[0]=='c' and p[1] in('t','a') and max(p[2][6],p[2][7])<=.0125): continue
                a,b,r=_del(p)
                if np.linalg.norm(a-b)<.05: continue
                hc=np.array(P['pelvis'],float);br=(I['skulderL']+I['skulderR'])/2
                d=.125+r-_seg(a,b,hc+(br-hc)*.05,br);d>.02 and W.__setitem__('kropp',max(W.get('kropp',0),round(d,3)))
                for s in 'LR':
                    for nm,(u,v,R) in dict(lår=(hc+(I['kne'+s]-hc)*.3,I['kne'+s],.075),legg=(I['kne'+s],I['ankel'+s],.05)).items():
                        d=R+r-_seg(a,b,u,v)
                        if d>.015: W[nm+s]=max(W.get(nm+s,0),round(d,3))
                    if 'rekk'+s not in I: continue
                    sh,wr,_=I['rekk'+s];e=I['albue'+s]
                    for nm,(u,v,R) in dict(underarm=(e+(wr-e)*.0,wr-(wr-e)*.12,.038),overarm=(sh+(e-sh)*.3,e,.050)).items():
                        d=R+r-_seg(a,b,u,v)
                        if d>.012: W[nm+s]=max(W.get(nm+s,0),round(d,3))
        if W or kr<-.03: o.append(f"{n}: { {k:float(v) for k,v in W.items()} or ''} {'KRYSS '+str(kr) if kr<-.03 else ''}")
    print('##',g);print('\n'.join(o))
