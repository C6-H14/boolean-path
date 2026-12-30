"""Finite physical example, unrelated to the asymptotic wiring sizes."""
from pair_check import direct
from loader import schedule
from random import Random
def evolve(q,w,limit):
    y=w[:]
    ds=[1<<i for i in range(q.bit_length()-1)]
    last=2*q-1
    for j in range(2*q,limit):
        z=y[j-q]^y[j-2*q]
        if z:z=sum(y[j-d] for d in ds)&1
        if z:last=j
        if j-last>=2*q:return last
        y.append(z)
    return -1
def test():
    rng=Random(97);best=(0,None)
    q=64;D=128
    for _ in range(800):
        w=[rng.randint(0,1) for i in range(D)]
        for i in [0,1]+[1<<x for x in range(q.bit_length()-1)]:w[D-1-i]=0
        w[q-1]=0
        x=evolve(q,w,20000);y=evolve(q,w[:-1]+[1],20000)
        if y>0 and x>0 and x/y>best[0]:best=x/y,w
    _,w=best;s=schedule(D,w)[0]
    assert s[:3]=='FCC'
    a=direct(s,None,110000)[0];b=direct(s[:2]+'F'+s[3:],None,110000)[0]
    print('example D, N, C-time, F-time',D,len(s),a,b)
    print('w',''.join(map(str,w)))
    assert 0<b<a
if __name__=='__main__':test()
