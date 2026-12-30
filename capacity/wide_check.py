"""A second proof of generation: physical matrix pairings on a half-interval."""
from functools import cache
def verify(m):
    d=m-1; assert m>=5 and m%4==1
    mask=(1<<d)-1
    def J(x):return ((x<<1)^(x>>1))&mask
    def I(x):
        y=0
        for i in range(d-1,0,-1):
            y|=(((x>>i)^(y>>(i+1)))&1)<<(i-1)
        if (J(y)^x)&1:y^=2*(mask//3)
        assert J(y)==x
        return y
    def dy(i):return i>=2 and i&(i-1)==0
    w=I(1)
    K=d&-d
    col=w
    H={}
    for j in range(d+1):
        H[j]=(col&w).bit_count()&1
        assert H[j]==dy(j)
        col=J(col)
    col=w
    for j in range(1,K-1):
        col=I(col);H[-j]=(col&w).bit_count()&1
        assert H[-j]==(j==K-2)
    def fixed(*J):
        return frozenset(J),1
    def send(q,hit,src):
        x,a=hit;y,b=src;z=frozenset(i+q for i in y)
        assert sum(H[i] for i in x)%2==sum(H[i] for i in y)%2==sum(H[i] for i in z)%2==0
        assert sum(H[i-q] for i in x)%2
        return z,2*(a+b)
    def add(x,y):
        return x[0]^y[0],x[1]+y[1]
    u=send(K-2,fixed(0),fixed(1))
    k=K
    while k>4:
        k//=2
        u=send(k-1,u,fixed(0))
    assert u[0]=={3}
    @cache
    def make(j):
        if j<=1:return fixed(j)
        if j==2:return frozenset(),0
        if j==3:return u
        y=None
        if j<8:
            if dy(j):
                y=add(send(1,u,add(make(j-1),make(j//2-1))),make(j//2))
            elif dy(j-1):
                y=send(2,make(4),make(j-2))
            else:y=send(1,u,make(j-1))
        else:
            q=next(q for q in range((j+3)//4,(j-1)//2+1) if not dy(q+2) and not dy(j-q) and (not dy(j) or not dy(j//2-q)))
            x=make(j-q)
            if dy(j):x=add(x,make(j//2-q))
            y=send(q,make(q+2),x)
            if dy(j):y=add(y,make(j//2))
        assert y[0]==({j,2} if dy(j) else {j})
        return y
    return max(make(j)[1] for j in range(d))
if __name__=='__main__':
    for m in list(range(5,518,4))+[769,1025,2049]:
        ans=verify(m)
        if m in [5,9,13,17,257,513,769,1025,2049]:print(m,'max formal word bit length',ans.bit_length())
