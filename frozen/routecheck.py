"""Small independent checks of routing.md, not a proof by search."""
from itertools import combinations
from random import Random
def bit(n):return n>0 and not n&(n-1)
def test(seed):
    rng=Random(seed)
    M=1<<16
    roots=list(range(15))
    phase={}
    def layer(v,target=None):
        for _ in range(100000):
            k=rng.randrange(M//8)*8 if target is None else int((target+rng.uniform(-.019,.019))*M)//8*8
            if all((k-i)%M and not bit((k-i)%M) and not bit((i-k)%M) for i in phase.values()):
                phase[v]=k;return k
        raise ArithmeticError
    for i in roots:layer(i)
    arcs=[];cuts={}
    for i in roots:
        j=(i+1)%len(roots);d=rng.randrange(2,5)
        src=phase[i];dst=phase[j]+d*M
        k=(dst-src)*5//M+1;last=src
        for r in range(1,k+1):
            end=layer((i,r),(src+(dst-src)*r/k)/M) if r!=k else dst
            arcs.append((last,end));last=end
    colors=[]
    for i,(u,v) in enumerate(arcs):
        used={colors[j] for j,(a,b) in enumerate(arcs[:i]) if {a%M,b%M}&{u%M,v%M}}
        colors.append(next(a for a in range(0,30,4) if a not in used))
    base=max(colors)+6
    slots=len(arcs).bit_length()
    pool=[base+3*i for i in range(8*slots+1)]
    b=pool[-1]+5;B=1<<b;Q=M*B
    vertices=set();edges=set()
    def link(i,u,v):
        a=colors[i];delta=v-u
        assert 1<delta<M//2
        S=[pool[-1]]+[pool[j*8+4*((i>>j)&1)+k] for j in range(slots) for k in range(4)]
        pref=[a,a+1]+S
        suff=[j for j in pool if j not in S]+[j for j in range(a+3,b) if j not in pool]+[a+2,a]
        tmp=pref[2:];rng.shuffle(tmp);pref[2:]=tmp
        moves=pref+[b+j for j in range(M.bit_length()) if ((delta-1)>>j)&1]+suff
        p=u*B
        for j in moves:
            q=p+(1<<j)
            vertices.add(p%Q);edges.add((p%Q,q%Q));p=q
        assert p==v*B
    for i,(u,v) in enumerate(arcs):link(i,u,v)
    assert len(vertices)==len(edges)-len(arcs)+len(phase)
    for j in range(Q.bit_length()-1):
        for x in vertices:
            y=(x+(1<<j))%Q
            assert y not in vertices or (x,y) in edges,(x,y)
    print(seed,len(arcs),len(vertices),'no unintended edges')
if __name__=='__main__':
    for t in range(3):test(t)
