"""Check the single-class proof without assuming the old dyadic-arm formula.
Integers are columns. B is the actual free two-tick update."""
from functools import lru_cache
from math import gcd
import sys
def rank(a):
    d={}
    for x in a:
        while x:
            i=x.bit_length()
            if i not in d:
                d[i]=x;break
            x^=d[i]
    return len(d)

def graph(m,full=False):
    assert m>=13 and m%8==5
    mask=(1<<m)-1
    def B(x):return ((x<<1)^(x>>1)^(x&1))&mask
    def inverse(x):
        y=0
        for i in range(m-1,0,-1):
            y|=(((x>>i)^(y>>(i+1)))&1)<<(i-1)
        if (B(y)^x)&1:y^=((1<<(m+1))-1)//3
        assert B(y)==x
        return y
    cols=[inverse(1<<i) for i in range(m)]
    def R(x):
        y=0
        while x:y^=cols[(x&-x).bit_length()-1];x&=x-1
        return y
    p=R(1);w=p^1
    def E(x):return x^p*(x&1)
    def f(x):return R(x)&1
    def S(x):return E(R(x))
    def C(x):return E(B(x))
    def S2(x):return E(R(R(x)))
    def C2(x):return E(B(B(x)))
    def back(x):return C(S(C(x)))
    def back2(x):return C2(S2(C2(x)))
    def vstep(x,j):
        for _ in range(abs(j)): x=(S if j>0 else back)(x)
        return x
    d=m-1
    for j in range(1,m):
        x=1<<j
        assert C(S(x))==x^w*f(x)
        assert back(S(x))==x==back2(S2(x))
        assert back2(S(S(x)))==x^back(w)*f(x)
        assert E(B(B(B(E(R(R(R(x))))))))==x^B(B(1))*(R(R(R(x)))&1)
    col=[w]
    for _ in range(d+8):col.append(S(col[-1]))
    left=[w]
    for _ in range(d+8):left.append(back(left[-1]))
    def W(i):return col[i] if i>=0 else left[-i]
    H={i:f(W(i)) for i in range(-d-8,d+9)}
    assert [H[i] for i in [-6,-4,-2,-1,0,1,2]]==[0,1,1,0,0,0,1]
    assert rank(col[:d])==d
    assert rank([sum(H[i-j]<<i for i in range(d)) for j in range(d)])==d
    # Prove every formal coefficient vector of weight 1 or 2 by elementary
    # multiplication/conjugation of certified pairs, mod no arm identities.
    # Coefficients are sets of signed indices.
    def pairing(i,V):return sum(H[j-i] for j in V)&1
    def shift(i,V):return frozenset(j+i for j in V)
    @lru_cache(None)
    def start(i):
        assert i in (-1,0)
        return frozenset([i]),1
    def combine(*args):
        V=frozenset();cost=0
        for X,c in args:V^=X;cost+=c
        assert not pairing(0,V)
        return V,cost
    def send(i,hit,source):
        # T(i,X) T(0,Y) T(i,X) T(0,Y) = T(0,X)
        V,a=hit;X,b=source
        X=shift(i,X)
        assert not pairing(i,X) and not pairing(0,X) and pairing(i,V)
        return X,2*a+2*b
    one=send(1,start(-1),start(0))
    def b1(i):return one if i==1 else start(i)
    @lru_cache(None)
    def side(j):
        if abs(j)<=1:return b1(j)
        sign=1 if j>0 else -1
        if abs(j)==2:return frozenset(),0
        if abs(j)==3:
            return send(2*sign,b1(0),combine(b1(sign),b1(0) if H[j] else (frozenset(),0)))
        i=sign
        local=side(j-i)
        tmp=shift(i,local[0])
        if pairing(0,tmp):local=combine(local,b1(sign))
        ans=send(i,b1(-sign),local)
        if 3*sign in ans[0]:ans=combine(ans,side(3*sign))
        assert ans[0]==frozenset([j]+([sign*2] if H[j] else []))
        return ans
    bridge=combine(send(4,start(0),combine(side(-4),side(-6))),start(0))
    assert bridge[0]==frozenset([-2,2])
    @lru_cache(None)
    def pair(k,I):
        assert len(I)<=2 and all(abs(i)<=k for i in I) and not pairing(0,I)
        if k<=6:
            res=combine(*(side(j) for j in I))
            if I^res[0]:res=combine(res,bridge)
        else:
            prev=max(6,(k+4)//2)
            assert k<=2*prev-3
            def old(J):
                J=set(J);l=[]
                for x in list(J):
                    if not H[x]:
                        l.append(pair(prev,frozenset([x])));J.remove(x)
                while J:l.append(pair(prev,frozenset([J.pop(),J.pop()])))
                return combine(*l)
            rest=set(I);terms=[]
            for sign in [-1,1]:
                far={j for j in rest if j*sign>prev}
                if not far:continue
                chose=None
                for a in [prev-2,prev-3]:
                    i=a*sign
                    for x in [i+2*sign,i+sign,i,i-sign,i-2*sign,sign*2]:
                        for y in [i+2*sign,i+sign,i,i-sign,i-2*sign,sign*2]:
                            if H[x]*H[y-i]^H[y]*H[x-i]:chose=i,x,y;break
                        if chose:break
                    if chose:break
                assert chose
                i,x,y=chose
                pivots=[frozenset(),frozenset([x]),frozenset([y]),frozenset([x,y])]
                V=next(Z for Z in pivots if pairing(i,Z) and not pairing(0,Z))
                J=next(far^Z for Z in pivots if not pairing(0,far^Z) and not pairing(i,far^Z))
                term=send(i,old(V),old(shift(-i,J)))
                terms.append(term);rest^=term[0]
            res=combine(*terms,old(rest))
        assert res[0]==I
        return res
    c=0
    for j in range(-d,d+1):
        I=frozenset([j])^(frozenset([2]) if H[j] else frozenset())
        c=max(c,pair(max(6,d),I)[1])
    if full:
        for i in range(-d,d+1):
            if H[i]:
                for j in range(i+1,d+1):
                    if H[j]:pair(d,frozenset([i,j]))
    return c
def calendar(a,n):
    assert a%16==5 and n>=4
    P=a*(2**n-1);m=(P-1)//2
    # use phi by counting units of the small fixed multiplier
    r=n*a*sum(gcd(k,a)==1 for k in range(1,a))
    assert (2**r-1)%P==0
    def B(x):return ((x<<1)^(x>>1)^(x&1))&((1<<m)-1)
    def mult(A,x):
        y=0
        while x:y^=A[(x&-x).bit_length()-1];x&=x-1
        return y
    A=[B(1<<i) for i in range(m)]
    # B^(2^r)=B iff B^(2^r-1)=I
    for _ in range(r):A=[mult(A,x) for x in A]
    assert A==[B(1<<i) for i in range(m)]
    print('period exponent',a,n,m,r,'OK')
if __name__=='__main__':
    for m in list(range(13,102,8))+[125,253,509]:
        print('arm',m,graph(m,m<=101),'OK')
    calendar(5,4);calendar(5,6)
