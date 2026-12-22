"""Finner øvelser med ujevnt tempo: største fart (m/s) på en hånd/fot gjennom hele runden."""
import re,json,sys,numpy as np
kb=json.load(open('kb.json'));KI=[kb.index(b) for b in('wrist.L','wrist.R','foot.L','foot.R','head')]
E=lambda x:x*x*x*(x*(6*x-15)+10)
def E2(x,a=.18): v=1/(1-a);return np.where(x<a,v*x*x/(2*a),np.where(x>1-a,1-v*(1-x)**2/(2*a),v*(x-a/2)))
def segm(d):
    S=[]
    for i in KI:
        v=np.array(d['b'][i])
        if v.ndim==2 and len(v)>1: S.append(np.linalg.norm(np.diff(v[:,4:7],axis=0),axis=1))
    return np.max(S,0) if S and len({len(q) for q in S})==1 else None
def fart(d):
    r=d.get('r') or [1.5,.25,1.0,.35];S=segm(d)
    if S is None: return 0,0
    s=np.linspace(0,1,241);u=s if d.get('o') else E2(s) if d.get('l') else E(s);K=len(S)
    if d.get('w'): u=np.interp(u,np.linspace(0,1,len(d['w'])),d['w'])
    f=np.diff(np.interp(u*K,np.arange(K+1),np.r_[0,np.cumsum(S)]))*240;T=min(r[0],1e9 if d.get('o') else r[2]);return f.max()/T,f.max()/max(f.sum()/240,1e-6)
KRAFT=re.compile(r'swing|clean|snatch|jerk|jump|slam|burpee|kipping|rope|plyo|throw|sprint|push press|thruster|speed|muscle up|flip|tire|hop|bound|drag|sled',re.I)
def juster(n,d):
    """Jevner tempoet: like stor bevegelse per tid (w = omkoding av fasen), og roligere runde hvis farten er for høy."""
    if d.get('o'): return d
    d=dict(d);S=segm(d)
    if S is not None: # flere faser etter hverandre: jevn fart med mykt start og stopp i stedet for ett stort rykk i midten
        v=[np.array(d['b'][i])[:,4:7] for i in KI if np.array(d['b'][i]).ndim==2 and len(d['b'][i])>1];spenn=max(np.linalg.norm(np.ptp(x,0)) for x in v)
        if S.sum()>1.55*spenn and spenn>.2: d['l']=1
    a,ujevn=fart(d)
    if ujevn>2.05 or(d.get('l') and ujevn>1.35):
        S=segm(d);c=S/S.sum()*.8+.2/len(S);c=np.r_[0,np.cumsum(c)];c/=c[-1];d['w']=[round(float(x),4) for x in np.interp(np.linspace(0,1,25),c,np.linspace(0,1,len(c)))];a,_=fart(d)
    g=3.3 if KRAFT.search(n) else 1.9
    if a>g: k=min(2.2,a/g);r=d.get('r') or [1.5,.25,1.0,.35];d['r']=[round(float(max(r[0],min(r[0],r[2])*k)),2),r[1],round(float(max(r[2],min(r[0],r[2])*k)),2),r[3]]
    return d
if __name__=='__main__':
    R=[]
    for g in 'bryst triceps skuldre1 skuldre2 rygg biceps forside bakside mage trapeshel'.split():
        for n,d in json.load(open(f'ov/ut_{g}.json')).items(): d=juster(n,d) if '-j' in sys.argv else d;a,b=fart(d);R.append((round(float(a),2),g,n,d.get('r'),round(float(b),2),'w' in d))
    R.sort(reverse=True)
    for x in R[:25]: print(*x)
    print(np.percentile([x[0] for x in R],[50,75,90,95]))
