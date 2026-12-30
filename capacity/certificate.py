"""No imports from generator or simulator. Check the graph and all phase masks."""
import json
from collections import Counter
with open('examples/base.json') as f:
    data=json.load(f)
assert data['k']==20
H=1<<20
r=data['roots']
assert r['V']==0 and len(set(r.values()))==len(r)
expected=Counter()
def wire(v,*spec):
    for term in spec:
        u,d=term.split(':')
        expected[u,v,int(d)]+=1
wire('K','K:8','V:12','a:36','K:36','K:27')
wire('V','copy0:7')
for i in range(4):wire('copy'+str(i),'K:8')
wire('c','Carry:16')
wire('aRaw','m:8','c:11','c:12','c:13','copy0:8','copy0:11','copy0:12','copy0:13','copy1:14','copy1:15')
wire('a','aRaw:5','m:13','K:8')
wire('w','m:24','c:24','a:8')
wire('b2','b:24')
wire('newcRaw','b2:8','w:11','w:12','w:13','copy1:8','copy1:11','copy1:12','copy2:13','copy2:14','copy2:15')
wire('newc','newcRaw:5','b2:13','K:8')
wire('Bit','b:48','w:24','K:8','V:12','a:36','copy2:28','copy2:19')
wire('Carry','newc:8','V:12','a:36','copy3:28','copy3:19')
wire('Mark','m:48','V:12','a:36','copy3:28','copy3:19')
S=set(r.values());E=set()
for z,v in [('Bit','b'),('Mark','m')]:
    for j in range(6):expected[z+str((j-1)%6),z+str(j),64]+=1
    expected[z,z+'5',8]+=1
    expected[z+'End',v,8]+=1
    assert r[z+'End']==r[z+'2']+1
    E.add((r[z+'2'],r[z+'End']))
assert set(r)=={v for a,b,_ in expected for v in [a,b]}
for a,b,d,path in data['paths']:
    assert path and all(isinstance(x,int) for x in path)
    assert len(path)==len(set(path)) and not S.intersection(path)
    S.update(path)
    expected[a,b,d]-=1
    chain=[r[a]]+path+[r[b]]
    assert sum(u>v for u,v in zip(chain,chain[1:]))==d
    E.update(zip(chain,chain[1:]))
assert not any(expected.values()) and min(S)==0 and max(S)<H-1
actual=set()
for v in S:
    for h in range(20):
        u=(v-(1<<h))%H
        if u in S:actual.add((u,v))
assert actual==E and (len(S),len(E))==(20931,20975)
K=[0,1,1,0,1,1,0,1]
for i in range(8):
    assert (sum(K[(i-j)%8] for j in [8,11,12,13,14,15])%2)==([0,1,1,0,1,1,1,1][i]^K[i]^K[i-3]^K[i-4]^K[i-5])
print('certificate accepted:',len(S),'layers,',len(E),'edges. Clock masks correct.')
