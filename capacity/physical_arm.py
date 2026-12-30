"""Check erasure by reapplying the scheduled commands on all physical bits.
Standalone, no generator/checker imports.  The schedule is an external experiment.
It is NOT an autonomous full-path simulation."""
from collections import deque
from functools import lru_cache
import hashlib
def basis(xs):
    d={}
    for x in xs:
        while x:
            j=x.bit_length()
            if j not in d:d[j]=x;break
            x^=d[j]
    return list(d.values())
def mat(A,x):
    v=0
    while x:v^=A[(x&-x).bit_length()-1];x&=x-1
    return v
def go(m,Q,W):
    P=2*m+1
    def arm(n,ends):
        # literal open chain, odd data positions 0,2,...; one physical step twice
        M=(1<<(2*n-ends))-1
        def step(x):return ((x<<1)^(x>>1))&M
        def two(i):
            x=step(step(1<<(2*i)))
            assert all(not x&(1<<(2*j+1)) for j in range(n))
            return sum(((x>>(2*j))&1)<<j for j in range(n))
        return [two(i) for i in range(n)]
    def make(A):
        @lru_cache(None)
        def power(k):
            if not k:return [1<<j for j in range(len(A))]
            if k%2:return [mat(A,x) for x in power(k-1)]
            H=power(k//2)
            return [mat(H,x) for x in H]
        return power
    B=make(arm(m,0))
    assert B(Q)==B(0)
    @lru_cache(None)
    def col(i):
        z=B((-1-i)%Q)[0];A=B(i%Q)
        return [1<<j ^ (z if x&1 else 0) for j,x in enumerate(A)]
    def apply(v,seq):
        for i in seq:v=mat(col(i),v)
        return v
    def path(moves):
        pos=0;cmd=[]
        for x in moves:pos+=x;cmd.append(pos)
        assert pos==0
        return cmd
    loops=[]
    for i in range(m-1):
        for g in [[-1,1],[-1,-1,2,-2,2]]:
            cmd=path([1,-1,1]*i+g+[-1]*i)
            L=[apply(1<<j,cmd) for j in range(m)]
            for x in range(1,m):
                assert mat(L,mat(L,1<<x))==1<<x
            loops.append((cmd,L))
    # Look backwards from a direction killed by the last two commands.
    z=B(2)[0];assert z%2==0 and apply(z,[-3,0])==0
    q=deque([z]);par={z:[]}
    while q:
        x=q.popleft()
        for i,(cmd,L) in enumerate(loops):
            y=mat(L,x)
            if y not in par:q.append(y);par[y]=[i]+par[x]
    assert len(par)==(1<<(m-1))-1
    seq=[0];V=basis(col(0))
    while V:
        a=min((par[v] for v in V),key=len)
        cmds=sum((loops[i][0] for i in a),[])+[-3,0]
        seq+=cmds
        V2=basis(apply(v,cmds) for v in V)
        assert len(V2)==len(V)-1
        V=V2
    # Test on all initial columns of the actual odd positions, without
    # separating or projecting out any residues. Wait so no short echo overlaps.
    n=W*P//2;A=make(arm(n,1))
    t=2*W*Q
    states=basis(A(t))
    ranks=[len(states)];assert ranks==[W*m]
    for j in range(W):
        for i in seq:
            dt=W+1+(W*i+j-t-W-1)%(W*Q)
            advance=A(dt-1)
            H=A(1)
            nxt=[]
            for v in states:
                x=mat(advance,v)
                nxt.append(mat(H,x)^(x&1))
            states=nxt;t+=dt
        states=basis(mat(A(W),v) for v in states);t+=W
        ranks.append(len(states));assert len(states)==m*(W-j-1)
    assert not states
    print('m,Q,W,positions,pulses/phase,slots,ranks',m,Q,W,2*n-1,len(seq),t,ranks)
    print('calendar-class-sha256',hashlib.sha256(str(seq).encode()).hexdigest())
for W in [2,4,8]:go(13,511,W)
