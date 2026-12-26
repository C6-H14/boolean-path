"""Induced-edge and seam checks on fragments of the dense broadcast.
Computes all physical dyadic edges, not just the proposed successive ones.
Only a subset of signal types is present. No general inference from testing.
"""
def run(start):
    G=1<<940; M=2**30; U=64*M*G; L=128; Q=L*U; sigma=G//2
    vs={}; expected=set()
    def put(x,kind):
        x%=Q
        assert x not in vs,(x,kind,vs.get(x))
        vs[x]=kind
        return x
    def link(x,y):
        h=(y-x)%Q
        assert h and h&(h-1)==0
        expected.add((x%Q,y%Q))
    coords=[sigma-6,sigma-4,sigma+G-7,sigma+G-5]
    for h in range(L):
        for d in coords:put(h*U+d,'end')
    def actual(vertices):
        return {(x,y) for x in vertices for e in range(Q.bit_length()-1)
                if (y:=(x+(1<<e))%Q) in vertices}
    expected.update(actual(vs))
    tags=iter(1<<i for i in range(64,900,4))
    for number,d in enumerate(coords):
        a,c,e,f=map(lambda _:next(tags),range(4))
        y=start*U+d-a-c
        put(y,'sample')
        put(y-e,'third')
        put(y-e-f,'fourth')
        link(y-e-f,y-e);link(y-e,y)
        for j in range(5):
            t=(start+14*j)*U+d
            assert y==t-a-c and (t//U-start)%14==0
            assert (y-start*U)//Q in (0,1)
            if (j+number)%3:
                put(t-a,'relay');link(y,t-a);link(t-a,t)
            if j<4:
                for inc in [U//16]*12+[U//4]:
                    for step in (inc,U):
                        put(y+step,'track');link(y,y+step);y+=step
    labels={(h,m,j):next(tags) for h in range(2) for m in range(45) for j in range(2)}
    for x,kind in list(vs.items()):
        if kind=='fourth':continue
        for j in (0,1):
            a=next(tags) if kind=='third' else labels[x//(Q//2),x%45,j]
            assert x>a
            put(x-a,'temporary');link(x-a,x)
    got=actual(vs)
    assert expected==got,(len(got-expected),len(expected-got))
    xs=sorted(vs)
    for x,y in zip(xs,xs[1:]+[Q+xs[0]]):
        if y-x<30:assert vs[x]==vs[y%Q]=='end' and y-x==2
    print('lifted first layer',start,'vertices',len(vs),'edges',len(got),'all induced')
if __name__=='__main__':
    for h in (-18,6,98):run(h)
