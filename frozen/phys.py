from packets import *
from random import Random
def phys(x,u):
    # Return a complemented row using the raw truth tables
    a=[1-u]+[1-i for i in x]+[0]
    return [1-(g>>(2*a[i]+a[i+2])&1) for i,g in enumerate(table)]
def arm(z,n):
    return sum(z[16+4*j]<<j for j in range(n))
def word(n):
    global table
    table=[sum((1-(g>>(3-i)&1))<<i for i in range(4)) for g in G]+[9]*4*n+[12]
    return ''.join('%X'%a for a in table[:15])
def verify(n):
    word(n)
    rng=Random(293)
    for tt in range(512):
        data=rng.randrange(1<<n);z=rng.randrange(128);t=rng.randrange(2)
        x=[0]*len(table)
        for j in range(n):x[16+4*j]=data>>j&1
        for j in range(7):x[2*j]=z>>j&1
        a=half(z,t,data&1);b=half(a,0,0)
        x=phys(x,0);x=phys(x,t)
        assert x[0]==a&1
        x=phys(x,0);x=phys(x,0)
        out=((((data<<1)^(data>>1))&((1<<n)-1))^((data&1)*(z>>6)))
        assert arm(x,n)==out and b==sum(x[2*j]<<j for j in range(8))
        assert sum(x)==out.bit_count()+b.bit_count()
    x=[1]*len(table)
    for i in range(4):x=phys(x,int(i==0))
    print(n, [j for j,c in enumerate(x) if c],arm(x,n))
if __name__=='__main__':
 for n in [3,7,13,21]:verify(n)
 print(word(1))
