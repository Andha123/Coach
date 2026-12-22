"""Finner tommelstillingen rundt et grep (én gang) -> tommel.json"""
import sys,json,numpy as np
sys.path[:0]=['/home/claude/m3']
from bake import MAN as M;from fig import *
from scipy.optimize import minimize
S='L';wr=M.seg['wrL'];h0=nrm(M.seg['mcL']-wr);pn=M.seg['pnL'];lat=nrm(np.cross(h0,pn));t0=M.H['finger1-1.L']
if (t0-wr)@lat<0: lat=-lat
c=wr+h0*.082+pn*.030;P=[M.H[f'finger1-{k}.L'] for k in(1,2,3)]+[M.T['finger1-3.L']]
print('i håndkoordinater (h,lat,pn) mm',[[round(float((p-wr)@q)*1000) for q in(h0,lat,pn)] for p in P])
rv=lambda v:rot(v,np.degrees(np.linalg.norm(v))) if np.linalg.norm(v)>1e-9 else np.eye(3)
def kj(x):
    R=np.eye(3);o=[P[0]]
    for k in range(3): R=R@rv(x[3*k:3*k+3]);o.append(o[-1]+R@(P[k+1]-P[k]))
    return o
rb=.016
def loss(x):
    o=kj(x);tip=o[3];f=c+pn*(rb+.012)+lat*.036+h0*.004;L=((tip-f)@(tip-f))*4e4
    for a,b in zip(o,o[1:]):
        for u in(.25,.5,.75,1): q=a+(b-a)*u-c;r=np.linalg.norm(q-lat*(q@lat));L+=max(0,rb+.0115-r)**2*3e5
        q=(a+b)/2-c;L+=max(0,.030-q@lat)**2*1e4
    return L+.10*(x[:3]@x[:3])+.12*(x[3:]@x[3:])
best=min((minimize(loss,np.random.default_rng(i).normal(0,.5,9),method='BFGS') for i in range(14)),key=lambda r:r.fun);x=best.x;print(best.fun,np.degrees(x).round());o=kj(x);print([[round(float((p-c)@q)*1000) for q in(h0,lat,pn)] for p in o])
B=np.stack([h0,lat,pn],1);json.dump([[float(v) for v in B.T@x[3*k:3*k+3]] for k in range(3)],open('tommel.json','w'))
