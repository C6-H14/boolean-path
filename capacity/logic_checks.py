"""Independent finite checks for local proof steps, not a full simulation at asymptotic sizes."""
import itertools, random
rng=random.Random(742)
K=list(map(int,'01101101'))
def E(p):return [p,1-p]+K[2:]
def bitcheck():
    assert len({tuple(sum((m>>i&1)*K[(j-i)%8] for i in range(8))%2 for j in range(8)) for m in range(256)})==256
    for choices in itertools.product(range(4),repeat=4):
        P=[];Q=[];inp=[];Z=[];A=[]
        for val in choices:
            p,q=divmod(val,2)
            P+=E(p);Q+=E(q);Z+=E(p*q)
            inp+=[p,1-p,1,q,1,1,1-q,1]
            A+=[p,1-p,1,p*q,1-p*q,1,0,1]
        for w in [P,Q,A,Z]:
            for i in range(len(w)):
                assert w[i]==w[i]*(w[i-1]^w[i-2])
        for i in range(len(P)):
            assert A[i]==inp[i]*(A[i-1]^A[i-2])
        mask1=[inp[i]^P[i]^Q[i-3]^Q[i-4]^Q[i-5] for i in range(len(P))]
        mask2=[A[(i+3)%len(A)]^P[(i+3)%len(P)]^Z[i] for i in range(len(P))]
        if not any(choices):base=mask1,mask2
        assert base==(mask1,mask2)
        for j in [0,8,16,24]:
            for flow in [P,Q,Z,K*4]:
                state=flow[j+2:j+4]
                for i in range(j+4,len(flow)):
                    state.append((flow[i]^int(i<j+6))*(state[-1]^state[-2]))
                    assert not state[-1]
    print('clock, mask synthesis, delayed AND, shutdown: 256 sequences passed')
def edges(S,M):
    return {(u,(u+(1<<i))%M) for u in S for i in range(M.bit_length()-1) if (u+(1<<i))%M in S}
def add(S,q,x,y,d):
    # Layer path with winding exactly d.
    T=16*q
    u=16*x;v=16*y+d*T
    m=(5*(v-u)+T-1)//T
    pts=[u]
    for j in range(1,m):
        mid=u+(v-u)*j//m
        for off in range(min(T//1600,10000)):
            p=mid//16*16+6+16*off
            if all(((p-b)%T).bit_count()>1 and ((b-p)%T).bit_count()>1 for b in pts):break
        else:raise ValueError('increase initial q')
        pts.append(p)
    pts.append(v)
    b=3*m+2;B=1<<b
    path=[u*B]
    for j,(l,r) in enumerate(zip(pts,pts[1:])):
        a=3*j
        path.append(l*B+(1<<a))
        assert (r-l-1)&1
        for h in range(T.bit_length()):
            if (r-l-1)>>h&1:path.append(path[-1]+(B<<h))
        for h in [a+1]+list(range(a+3,b))+[a+2,a]:
            path.append(path[-1]+(1<<h))
        assert path[-1]==r*B
    M=B*T
    path=[p%M for p in path]
    assert sum(v<u for u,v in zip(path,path[1:]))==d
    old={16*B*p for p in S}
    full=old|set(path)
    assert len(full)==len(old)+len(path)-2
    assert edges(full,M)==edges(old,M)|set(zip(path,path[1:]))
    return M,full,path
def geometry():
    for d in [2,3,4,7]:
        for a,b in [(0,1),(128,1),(16,201),(255,0)]:
            add(set(range(2048)),2048,a,b,d)
    # actually embed six edges, and check the replicated induced graph
    H=2048
    V=[3*j for j in range(6)]
    S=set(V)
    links=[]
    for j in range(6):
        M,S,path=add(S,H,V[j-1],V[j],2)
        scale=M//H;H=M
        V=[scale*u for u in V]
        links=[[scale*u for u in p] for p in links]+[path]
    for t in [1,2,7,13]:
        U=1<<t.bit_length()
        walk=[z*U+i for i in range(t) for z in links[i%6]]
        assert len(walk)==len(set(walk))
        assert edges(set(walk),H*U)==set(zip(walk,walk[1:]))
        assert sum(v<u for u,v in zip(walk,walk[1:]))==2*t
    print('16 added paths in dense graphs, six-type induced pipeline: passed')
def counter():
    # S sentinel, 0,1 plain, 2,3 carry, 4,5 return, 6 accept
    S=7
    def G(l,c,r):
        if c==S:return S
        if c==3:return 6 if r==S else 0
        if c==2:return 5
        if c in [4,5]:return (2 if l==S else 0)+c%2
        if l==3:return 2+c
        if r in [4,5]:return 4+c
        return c
    for m in range(1,12):
        init=[S,2]+[0]*(m-1)+[S];n=m+2
        cur=init;trail=init*2;adds=0
        while 6 not in cur:
            if cur[1] in (2,3):
                assert adds==sum((x&1)<<i for i,x in enumerate(cur[1:-1]))
                adds+=1
            nxt=[G(cur[i-1],cur[i],cur[(i+1)%n]) for i in range(n)]
            for _ in range(n):
                trail.append(G(trail[-n-1],trail[-n],trail[-n+1]))
            assert nxt==trail[-n:]
            cur=nxt
        assert adds==1<<m
    print('sentinel serialization and binary carry through 11 bits: passed')
if __name__=='__main__':
    bitcheck();geometry();counter()
