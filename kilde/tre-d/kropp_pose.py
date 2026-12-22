from lib import *
import gzip
def f(k,t):
    b=.004*math.sin(math.pi*t)
    return dict(pelvis=[0,.02,.938],pitch=-1,spine=[0],neck=0,hands=both(lambda s:dict(at=[s*.345,-.03,.865+b],palm=[s*.15,-1,0],hand=[s*.10,-.06,-1],pole=[s*.5,1,-.1],curl=.18)),feet=stand(.155,0,.30))
o,ms=bake(f,3,dict(m={},az=0,el=3));print(ms,len(o['e']));open('/home/claude/coach/ex/3d/kropp.bin','wb').write(gzip.compress(json.dumps(o,separators=(',',':')).encode(),9,mtime=0))
