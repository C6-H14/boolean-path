from itertools import product
from functools import lru_cache
G=[int(c,16) for c in "E446446664644E2"]
@lru_cache(None)
def half(z,t,y):
    l=[z>>i&1 for i in range(8)]
    v=[t]+[G[2*i+1]>>(l[i]*2+l[i+1])&1 for i in range(7)]+[y]
    return sum((G[2*i]>>(v[i]*2+v[i+1])&1)<<i for i in range(8))
I={0,2,4,6,8,9,10}
A={0,4};B=I-A
P={0,4,8,10};R=I-P
def check(word,at,wait=28):
    for g in (0,1):
        S={0}
        for q in range(wait):
            z0=int(q-1 in word);t=int(q in word)
            for s in S:
                assert s&1==z0 and (s>>6)&1==int(at==q and not g),(word,at,g,q,s)
            V={half(s,t,y) for s in S for y in ((g,) if q==at-1 else (0,1))}
            assert all(z&1==t for z in V)
            S={half(z,0,0) for z in V}
        assert S=={0},(word,S)
def query(word,data):
    z=0;diff=[]
    for q in range(40):
        t=int(q in word);y=int(q in data)
        assert not (y and z&64)
        if z&1!=int(q-1 in word):diff.append(q)
        v=half(z,t,y);assert v&1==t
        z=half(v,0,0)
    assert not z
    return diff
def checkvert(seq):
    for j in set.union(*seq):
        s=''.join(str(int(j in a)) for a in seq)
        assert '00' not in s and '111' not in s,(j,s)
def test():
    for word,at in [(A,-1),(B,12),(P,14),(R,-1),({0},-1),({0,2},6)]:
        check(word,at)
    for word in [A,B,A^{9},B^{9}]:
        assert query(word,set())==[]
    assert query(I,{5})==[]
    assert query(I,set())==[11]
    assert query(I^{11,13,17,25},set())==[11]
    for m in range(64):
        assert not query({i for j,i in enumerate(sorted(I-{9})) if m>>j&1},set())
    checkvert([A,B]*3+[P,R]*4+[P,B,A,B]*1+[A,B]*3)
    for a in range(3,6):
        checkvert([A,B]*a+[I]+[A,B]*a)
if __name__=='__main__':
    test()
    print("physical packet checks passed")
def extra():
    C=I-{4};D=I-{0}
    seq=[B,A,B,A,C,{4},C,A,D,{0},I,{4},C,A,D,{0},D,A,B,A]
    checkvert([B,A]*4+seq+[B,A]*4)
    for v in seq:
        assert not query(v,{5})
        assert query(v,set())==([11] if v==I else [])
    for j in (4,8,16,32): check({0,j},-1,j+20)
    check({0,2},6,12)
    for j in (1,2,4,8):
        assert not query({0,j} if j!=1 else {0},set())
    print('20-row & small relay checks passed')
if __name__=='__main__': extra()
if __name__=='__main__':
    assert query({4,9},set())==[]
    assert query(I-{4,9},set())==[]
    print('first two late alarm rows passed')
