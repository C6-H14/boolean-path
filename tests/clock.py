"""Build the induced dyadic graph of two synchronized feedback cycles.
Preload both with real one-shot parents. In the alarm run only, suppress ONE
clock output at round 1, testing the downstream circuit, not its sensor.
"""
from random import Random
from collections import defaultdict
rng=Random(7346)
T=1<<18
phases=[]
def dyad(d):return d>0 and d&(d-1)==0
def place(x):
    for trial in range(100000):
        v=(x+rng.randrange(-T//120,T//120))//8*8
        if all((v-u)%T and not dyad((v-u)%T) and not dyad((u-v)%T) for u in phases):
            phases.append(v%T);return v
    raise ValueError()
C=place(T//4);V=place(3*T//4)
used=defaultdict(set)
segments=[]
routes=[(C,C,8),(V,V,8),(C,V,3),(C,V,11)]
for no,(source,target,cost) in enumerate(routes):
    span=target+T*cost-source
    count=(5*span+T-1)//T
    u=source
    for j in range(1,count+1):
        v=place(source+span*j//count) if j<count else source+span
        a=next(i for i in range(0,64,4) if i not in used[u%T]|used[v%T])
        used[u%T].add(a);used[v%T].add(a)
        assert 1<v-u<T//2
        segments.append((u,v,a,no));u=v
base=max(p[2] for p in segments)+7
pool=[base+3*i for i in range(8*len(segments).bit_length()+1)]
b=pool[-1]+5;B=1<<b;S=B*T
paths=[[s*B] for s,t,d in routes]
for tag,(u,v,a,no) in enumerate(segments):
    pp=paths[no];assert pp[-1]==u*B
    selected=[pool[-1]]+[p for i,p in enumerate(pool[:-1]) if (tag>>(i//8))&1==(i//4)%2]
    rest=[p for p in pool if p not in selected]
    jumps=[a,a+1]+selected+[b+j for j in range(T.bit_length()) if ((v-u-1)>>j)&1]+rest
    jumps+=[p for p in range(a+3,b) if p not in pool]+[a+2,a]
    for j in jumps:pp.append(pp[-1]+(1<<j))
    assert pp[-1]==v*B
K=(0,1,1,0,1,1,0,1)
E=(1,0,1,0,1,1,0,1)
wave={};arcs=set()
for path,(s,t,d) in zip(paths,routes):
    assert path[-1]//S==d
    for x,y in zip(path,path[1:]):
        assert dyad(y-x) and (x%S not in wave or x in (C*B,V*B))
        wave[x%S]=(K if s==C else E,x//S)
        arcs.add((x%S,y%S))
print('High nodes',len(wave),'arcs',len(arcs),'wraps',[p[-1]//S for p in paths],flush=True)
H=1<<744;Q=S*H
point=lambda x:x*H+H//2
edges={(point(x),point(y)) for x,y in arcs}
main=sorted(point(x) for x in wave)
parents={}
vertices=set(main)
for x in main:
    color=45*(x>=Q//2)+x%45
    parents[x]=[x-(1<<(6+4*(color*2+j))) for j in (0,1)]
    for a in parents[x]:
        assert 0<a<x and a not in vertices
        vertices.add(a);edges.add((a,x))
# Independently enumerate dyadic edges. Up to H/2 search within the
# same high layer or the next, using the actual short list of vertices.
by_layer=defaultdict(list)
for a in vertices:by_layer[a//H].append(a)
got=set()
for x in vertices:
    for layer in (x//H,(x//H+1)%S):
        for y in by_layer[layer]:
            if dyad((y-x)%Q):got.add((x,y))
    for j in range(S.bit_length()-1):
        y=(x+(H<<j))%Q
        if y in vertices:got.add((x,y))
assert got==edges,(len(got-edges),len(edges-got))
print('Induced graph',len(vertices),'nodes',len(edges),'edges, address bits',Q.bit_length()-1,flush=True)
# All unselected sites are clamped to zero during preload, and have 00 thereafter.
# Compute incoming signals using the actual edge set, not the high-level delays.
pred=defaultdict(list)
for x,y in got:pred[y].append(x)
def ref(x,t):
    seq,delay=wave[x//H];return seq[(t-delay)%8]
a,b=point(C*B),point(V*B)
order=sorted(vertices)
def parity(x,curr,old):return sum((curr if p<x else old)[p] for p in pred[x])%2
def derive(x,curr,old,older,u):
    i=parity(x,curr,old)
    return (i^u)&(1^i^old[x]^older[x])
old=older=dict.fromkeys(order,0)
for t in (-2,-1):
    curr=dict.fromkeys(order,0)
    for x in main:
        curr[x]=ref(x,t)
        if curr[x]:curr[parents[x][t+2]]=parity(x,curr,old)^old[x]^older[x]
    for x in order:
        assert any(derive(x,curr,old,older,u)==curr[x] for u in [0,1])
    older,old=old,curr
for alarm in (False,True):
    prev,last=older,old
    first={}
    for t in range(28):
        cur={}
        for x in order:
            value=derive(x,cur,last,prev,0)
            if alarm and x==a and t==1:
                assert value==1;value=0
            cur[x]=value
            if x in (a,b) and value!=ref(x,t):first.setdefault(x,t)
            if not alarm:assert value==(ref(x,t) if x in parents else 0)
        prev,last=last,cur
    if alarm:
        assert first=={a:1,b:4} and not any(last.values()) and not any(prev.values())
    print('alarm',alarm,'first clock & register changes',first.get(a),first.get(b),'live at end',sum(last.values()))
