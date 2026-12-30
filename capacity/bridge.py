"""Test of single-exception p-phase protocol. Port-level, not graph-level.
Tiny synthetic periods and compressed reference signals deliberately chosen
so all the joins can be run through without the exponentially long counters."""
from math import lcm
def test(p,g):
    width=4*p+4;q=16*p+20
    C=3
    periods=[1,2,3,4,5,6,8,10,12,15,20,30,60,2,3,5]
    P=periods[:p]
    hit=[C+q*lcm(*P[i::g]) for i in range(g)]
    Kdelay=2+width
    lim=max(hit)+p*(width+Kdelay+12)+10
    Z=[[1]*p for _ in range(lim+4)]
    B=[[1]*p for _ in range(lim+4)]
    latch=[[1]*p for _ in range(lim+Kdelay+2)]
    R=[1]*p;drop=[None]*p
    for t in range(lim):
        for s in range(p):
            R[s]&=latch[t][s]
            if R[s]==0 and drop[s] is None:drop[s]=t
            # phase unchanged for nonwrap; use previous macrotime on wrap
            v=B[t][s]=Z[t-int(s<g)][(s-g)%p] if t or s>=g else 1
            gate=int(t<C+q*P[s] or (t-C)%(q*P[s])>=width)
            Z[t+3][s]=int(R[s] and (gate or (v and s>=g)))
            K=v or (s>=g and (t<width or any(B[t-j][s] for j in range(1,width+1))))
            latch[t+Kdelay+1][s]=int(K)
    for i in range(g):
        assert drop[i]==hit[i]+3*(p//g)+1+Kdelay+1,(p,g,i,drop,hit)
        assert all(t is not None and t>=drop[i] for t in drop[i::g])
    assert sum(Z[-2])==0
if __name__=='__main__':
    total=0
    for p in range(2,17):
        for g in range(1,p+1):
            if not p%g:
                test(p,g);total+=1
    print('phase collisions and full shutdown, number of divisor pairs:',total)
