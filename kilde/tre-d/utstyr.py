"""Hvilket utstyr hver øvelse bruker, lest av fra 3D-scenen. -> /tmp/utstyr.json"""
import sys,json,importlib;sys.path[:0]=['/home/claude/m3','/home/claude/m3/ov']
import lib;from bake import Kit
B=set()
def pakk(o,n):
    f=getattr(o,n)
    def g(*a,**k): B.add(n);return f(*a,**k)
    setattr(o,n,g)
N='kettlebell band cable tower rope latbar vbar smith stabel sete arm rulle slede dumbbell barbell ezbar ez trapbar landmine medball'.split()
for n in N:
    if hasattr(Kit,n): pakk(Kit,n)
    if hasattr(lib,n): pakk(lib,n)
R=[('kettlebell',{'kettlebell'}),('strikk',{'band'}),('kabel',{'cable','tower','rope','latbar','vbar'}),('maskin',{'smith','stabel','sete','arm','rulle','slede'}),('manual',{'dumbbell'}),('stang',{'barbell','ezbar','ez','trapbar','landmine'})]
U={}
for g in 'bryst skuldre1 skuldre2 triceps rygg biceps forside bakside mage trapeshel'.split():
    lib.E.clear();importlib.import_module(g)
    for n,(f,m) in list(lib.E.items()):
        B.clear()
        try: f(Kit(),0)
        except Exception as e: print(n,e);continue
        U[n]=next((k for k,s in R if s&B),'kropp')
json.dump(U,open('/tmp/utstyr.json','w'),ensure_ascii=False);import collections;print(len(U),collections.Counter(U.values()))
