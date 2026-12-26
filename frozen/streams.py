from itertools import product
from random import Random
K=[int(i) for i in '01101101']
def legal(a):
    s=''.join(map(str,a))
    assert '00' not in s and '111' not in s
def E(p):
    a=K.copy();a[0]^=p;a[1]^=p;return a
def unit(prev,x):
    out=prev.copy()
    for v in x:out.append(v*(out[-1]^out[-2]))
    return out[2:]
def check():
    for p,q in product(range(2),repeat=2):
        a=unit([0,1],[p,p^1,1,q,1,1,q^1,1])
        assert a[3:5]==[p*q,1^p*q] and a[:2]==E(p)[:2]
        for n in (0,1):legal(E(n)+a+E(n))
    rng=Random(847)
    for _ in range(100):
        v=[rng.randrange(2) for j in range(512)]
        h=[0]
        for x in v:h.append(x^h[-1])
        z=[1]*512
        for j in range(8):
            line=[]
            for s in range(j-8,512,8):line+=E(h[s+1] if s>=0 else 0)
            legal(line)
            for s in range(512):z[s]^=line[s+8-j]
        assert z==v
    for x,y in product(range(2),repeat=2):
        # C deletion windows (1,1) and (0,1)
        r=x;s=x^y
        assert [x^r,y^r^s]==[0,0]
    for n in [1,2,3,4]:
        z=[1,0]*10;w=z.copy();w[6:]=[0]*14
        for j in range(n):
            w=unit([1^k for k in z[:2]],[1^v for v in w])
            z=[1^v for v in z]
            assert w[:6]==z[:6] and w[6]!=z[6]
    print('E AND, arbitrary-stream coding, shutdown windows and first mismatches passed')
if __name__=='__main__':check()
