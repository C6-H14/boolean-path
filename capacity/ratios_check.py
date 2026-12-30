"""Direct physical checks from cold state for higher dyadic arm ratios."""
from random import Random
rng=Random(911)
def check(D,H):
    M=H*D
    e=3*M+2
    tau=2*M+5
    A=[2**i for i in range(1,D.bit_length())]
    B=[2**i for i in range(D.bit_length(),M.bit_length())]
    R={1,2}
    P=set()
    Q={D+1}
    for t in range(tau,e,4):
        a=sum(t-h in R for h in A)%2
        b=sum(t-h in R for h in B)%2
        if rng.getrandbits(1):
            R.add(t)
            if a:P.add(t-2*M-1)
            if a==b:Q.add(t-(M-D))
        elif not a and b:P.add(t-2*M-1)
    def src(n,holes,cp):
        w=[cp]*n
        for j in holes:
            assert 2<=j<n and w[j-2:j+1]==[cp]*3
            w[j-1:j+1]=['9','9']
        return ''.join(w)+'F'
    s=src(e-M+D,Q,'C')[::-1]+'9'*(M-1)+'B'+'9'*(D-1)+'AAA'+'9'*(2*M-2)+src(e-2*M-1,P,'A')
    assert len(s)==(6*H+2)*D+5
    masks={g:sum(1<<i for i,x in enumerate(s) if x==g) for g in set(s)}
    x=0
    for i in range(1,D+e+3*M+1):
        l=x<<1;r=x>>1
        x=masks['F']|(l&masks['C'])|(r&masks['A'])|(masks['9']&~(l^r))|(masks['B']&(~l|r))
        t=i-D
        if t>e and not (t-tau)%4:
            j=(t-tau)//4
            lookup=lambda j: tau+4*j in R
            q=D//2
            if sum(lookup(j-2**i) for i in range(q.bit_length()-1))%2 and sum(lookup(j-q*2**i) for i in range(H.bit_length()-1))%2:
                R.add(t)
        assert bool(x&masks['B'])==(t not in R)
for h in (4,8,16,32):
    for d in (4,8,16,32):
        for _ in range(5):check(d,h)
    print('direct original gates, arm ratio',h,'passed')
