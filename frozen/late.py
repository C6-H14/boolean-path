"""Arithmetic tests of the 7M-period variant, no exponential simulation."""
from bisect import bisect_left
def verify(M,w,k):
    U=M*w;G=w//64;D=w*k;R=2*D-w
    assert (k-M)%(7*M)==0
    P=256*M-1; q=32*M-2
    def letters(a,b):
        assert a<=b<=2*a
        return [1]*(2*a-b)+[2]*(b-a)
    wt=letters(q,64*(M-1))+letters(P-q,448*M-64*(M-1))
    e=[0]
    for i in wt:e.append(e[-1]+i*G-1)
    assert e[-1]+P==7*U and e[q]+q+1==U-w+1
    J=D-w+1
    event=set(e)
    def hit(i):
        if i==J:return 1
        if i<0 or i>J:return 0
        return int(i%(7*U) in event)
    def read(t):
        return sum(hit((t+1-(w<<j))%R) for j in range(k.bit_length()))&1
    xs=sorted({i%U for i in e}|{J%U})
    assert len(xs)==len(e)+1
    assert min(b-a for a,b in zip(xs,xs[1:]+[U]))>=32
    s=k//64;N=w*s;T=J+N-1
    # missing translate is at event -P mod 7U
    t0=T-10*U+((N-1-P-(T-10*U))%(7*U))
    assert read(t0)==1 and not read(t0-1)
    ell=1280*M
    r=t0+N//2-1+(ell-1)*(w-1)
    assert T+20*w*w<r<T+N-2*U-20*w*w
    for d in range(-500,501): assert not read(r+d)
    assert r%w==(-P-1-ell)%w
    banks={i%w for i in xs}
    assert all((r+i-j+1)%w not in banks for i in [7,9] for j in [0]+[1<<z for z in range(1,w.bit_length()-1)])
    print(M,w,k,len(e),'late gate and guard checks passed')
if __name__=='__main__':
    for m in [8,64,512]:verify(m,2**40,2**93)
