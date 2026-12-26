"""Symbolic local supports, no random truth assignments or time extrapolation.
Validate the two-factor derivatives, linear elimination, backward bridge and
middle-component reachability, without simulating the generated gate words.
"""
from collections import deque
def run(w):
    k=16*w;D=k*w;R=2*D-w;K=w*(w+1)
    ps=[1<<i for i in range(k.bit_length())]
    def free(j):return j%w not in (7,8,9)
    def dist(j):return w-1 if j%w!=6 else 4*w-4
    def F(i):return {i-w*(p-1) for p in ps if i>=w*(p-1) and i-w*(p-1)<D}
    assert F(R-1)=={D-1}
    active={0}
    for j in range(w,D):
        if not free(j) or j<dist(j):continue
        f=F(j-dist(j))&active
        g=(F(j-w)&active)^{0}
        assert not ((f&g)-{0})
        if f and g:active.add(j)
        if j>=K:assert j in active
        if j-K>=16*w:
            p=1<<(((j-K)//(2*w)).bit_length()-1)
            u=j-dist(j)-w*(p-1);v=j-w*p
            assert u in f and v in g and K<=min(u,v)<=max(u,v)<=K+3*(j-K)//4+1
    low=w-1
    walk=0
    while low<K:
        high=low+dist((low+w-1) if low%w!=10 else 6)+(w if walk<2 else 0)
        assert free(high) and low in F(high-dist(high))
        assert 0 not in F(high-w) and low not in F(high-w)
        walk+=1;low=high
    assert low==K
    assert not (F(K-1)&{0})
    avail={j for j in range(K,D) if free(j)}
    # zero is the constant-one symbol, other variables below K frozen to zero.
    space=avail|{0}
    edges=[(D-1,K)]
    count=0
    for j in sorted(avail):
        delta=dist(j)
        for offset in ([delta,w] if delta==w-1 else [delta]):
            l=j-offset
            if l<K:continue
            if j!=K+w-1:
                assert j-delta in avail and j-w in avail
                assert j-w not in F(j-delta) and j-delta not in F(j-w)
            form=F(l)&space
            for p in ps:
                i=l-w*p
                if i<0:break
                b=j-w*p
                term=F(i)&space
                if i>=K:
                    assert b in avail and b in F(j-w) and dist(b)==delta
                    assert b-offset==i and j not in term and b not in term
                    assert b-delta>=K and (b-w>=K or b==K+w-1)
                    count+=1
                else:assert term<={0}
                form^=term
            assert form=={l},(j,offset,form)
            edges.append((l,j))
    middle={i for i in avail if K+3*w*w<=i<D-3*w*w}
    for reverse in (False,True):
        graph={}
        for i,j in edges:
            if reverse:i,j=j,i
            graph.setdefault(i,[]).append(j)
        seen={K};todo=deque([K])
        while todo:
            for u in graph.get(todo.popleft(),[]):
                if u not in seen:seen.add(u);todo.append(u)
        assert middle<=seen
    print('w',w,'D',D,'variable elimination terms',count,'middle vertices reached both ways',len(middle))
if __name__=='__main__':
    for w in (32,64,128):run(w)
