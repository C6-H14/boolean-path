"""Uniform initial row counts and exact nilpotent layer ranks."""
from itertools import product
from collections import Counter
def transform(v,q):
    return ((v<<1)^(v>>1)^(v&1)^(v&(1<<(q-1))))&((1<<q)-1)
def rank(rows):
    base={}
    for x in rows:
        while x:
            b=x.bit_length()-1
            if b not in base:
                base[b]=x;break
            x^=base[b]
    return len(base)
def projector(q,h):
    w=(1<<q)-1;rows=[w]
    for _ in range(1,h):
        x=0
        for i in range(q-1):
            if ((w^transform(x,q))>>i)&1:x|=1<<(i+1)
        assert transform(x,q)==w
        rows.append(x);w=x
    assert rank(rows)==h
    return rows
def local(q,h,L,R,gin,gout):
    # I starts at 0.  L,R=1 for inside
    l=0 if L else -1;r=2*q-2+(1-R)
    rows=projector(q,h)
    hist=Counter()
    for word in product([0,1],repeat=4*h):
        state={i:0 for i in range(l-2*h-1,r+2*h+2)}
        ctr=iter(word)
        for j in (l,r):
            for dist in range(2 if j%2==0 else 1,2*h+1,2):
                for i in (j-dist,j+dist):state[i]=next(ctr)
        for t in range(2*h):
            new={}
            for j in state:
                a=state.get(j-1,0);b=state.get(j+1,0)
                g=gin if j==l else gout if j==r else 6
                new[j]=(g>>(2*a+b))&1
            state=new
        v=sum(state[2*j]<<j for j in range(q))
        hist[tuple((w&v).bit_count()%2 for w in rows)]+=1
    # support size and sorted mass compare; each input trial has four bits
    assert sorted(hist.values())==sorted(10**m*6**(h-m) for word in product([0,1],repeat=h) for m in [sum(word)])
if __name__=='__main__':
    for q in range(2,513):
        d=q&-q;rows=projector(q,d)
        assert all((w&1)==(w>>(q-1)) for w in rows[:(d+1)//2])
    print('nilpotent and reflection check 2..512 passed')
    for h,q in [(1,4),(2,8)]:
        for l,r in product([0,1],repeat=2):
            for g1,g2 in product([2,4,8,14],repeat=2):local(q,h,l,r,g1,g2)
    print('mixed endpoints, all 16 gate pairs passed')
