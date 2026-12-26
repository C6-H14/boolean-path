"""One-sided true-cold initialization of a reflection-matched four-phase R9 source."""
from itertools import product


def near_loader(stream):
    assert stream and stream[0] == 1
    m = (1 << (2*len(stream)-1).bit_length())-1
    m = max(m,3)
    mask = (1<<m)-1
    x = 0
    observation = 1 << (m-1)
    for s in range((m+1)//2):
        bit = stream[s] if s < len(stream) else 0
        if bit ^ ((observation & x).bit_count() & 1):
            x |= 1 << (m-1-2*s)
        for _ in range(2):
            observation = ((observation<<1) ^ (observation>>1)) & mask
    assert x>>(m-1) == 1
    gates = [0]*(2*m+3)
    for j in range(m):
        gates[2*j+3] = 6
        delta = ((x>>j) ^ (x<<1>>j)) & 1
        gates[2*j+2] = 14 if delta else 6
    gates[-1] = 12
    return gates


def stepper(gates):
    a=b=t=0
    for i,g in enumerate(gates):
        assert not g&1
        a |= ((g>>2)&1)<<i
        b |= ((g>>1)&1)<<i
        t |= (((g>>3)^(g>>2)^(g>>1))&1)<<i
    def step(y):
        left,right=y<<1,y>>1
        return (a&left)^(b&right)^(t&left&right)
    return step


def make_prep(Q, targets, dummies, word0, word1):
    assert all(0<=d<v<Q for v,ds in zip(targets,dummies) for d in ds)
    assert all(len(ds)==2 for ds in dummies)
    powers=[1<<i for i in range(Q.bit_length()-1)]
    vertices=targets+[d for ds in dummies for d in ds]
    for v,ds in zip(targets,dummies):
        for d in ds:
            assert [i for i in vertices if ((d-i)%Q) in powers]==[]
            assert [i for i in vertices if ((i-d)%Q) in powers]==[v]
    # Two completely free past rounds, followed by two target-history rounds.
    # Row t=0 is the fourth-physical-tick index for which the first left impulse arrives.
    # The extra 1 has died after a warmup gap.
    start=3*Q
    end=start+2*Q
    out=[0]*end
    out[0]=1
    raw=[0]*end
    raw[0]=1
    for roundid,row in enumerate([word0,word1]):
        def req(t):
            I=sum(raw[t-d] for d in powers)&1
            prev=raw[t-Q]^raw[t-2*Q]
            return I,prev
        base=start+roundid*Q
        for v,ds,w in sorted(zip(targets,dummies,row)):
            t=base+v
            if w:
                ix=base+ds[roundid]
                assert raw[ix]==0
                I,prev=req(t)
                raw[ix]=I^prev
            raw[t]=w
        for t in range(base,base+Q):
            I,prev=req(t)
            assert not raw[t] or not (I^prev)
            out[t]=(raw[t]^I) if not (I^prev) else 0
    # From here all fields, including every temporary pulse, are left to the true gates.
    for t in range(end,end+8*Q):
        I=sum(raw[t-d] for d in powers)&1
        prev=raw[t-Q]^raw[t-2*Q]
        raw.append(I*prev)
    return out, raw


def real(Q,out,raw,aligned=False):
    L,D=2*Q,8*Q
    loader=near_loader(out)
    if aligned:
        loader+= [6,6,12]
    center=len(loader)+L-1
    r=D-4
    arm=[6]*r
    x=1;mask=(1<<(D-1))-1
    for _ in range(r):
        x=((x<<1)^(x>>1))&mask
    for j in range(1,r+1):
        if (x>>(j-1))&1:
            assert j%2
            arm[j-1]=14
    head=[int(c,16) for c in 'E446446664644E2']
    gates=loader+[6]*(L-1)+[4]+arm+head+[0]
    step=stepper(gates)
    y=(1<<len(gates))-1
    extinct=None
    for t in range(4*len(raw)+L+4):
        origin=4 if aligned else 1
        shift=t-origin
        left_extra=(0,1,3) if aligned else (0,)
        left=int(t in left_extra or (shift%4==0 and 0<=shift//4<len(out) and out[shift//4]))
        assert ((y>>(len(loader)-1))&1)==left,("left",t)
        sc=t-L-origin
        w=int(t==0 or (aligned and t==L+1) or (sc%4==0 and 0<=sc//4<len(raw) and raw[sc//4]))
        assert ((y>>center)&1)==w,("center",t,w)
        st=sc-r
        tapw=int(t==0 or (aligned and t==r+L+1) or (st%4==0 and 0<=st//4<len(raw) and raw[st//4]))
        # The fictitious negative center impulse reaches the near tap at t=0.
        assert (y>>(center+r))&1==tapw,("tap",t,tapw)
        if not y and extinct is None:extinct=t
        y=step(y)
    return len(gates),extinct


def test():
    # Two real circuit vertices, one dyadic forward edge, two distinct bootstrap parents per vertex.
    Q=512
    V=[128,256]
    temp=[[124,112],[248,224]]
    for rows in [( [1,1],[1,1]),( [0,1],[1,1]),([1,0],[1,0]),([0,0],[0,0])]:
        out,w=make_prep(Q,V,temp,*rows)
        a,b=real(Q,out,w)
        assert b is not None
        a2,b2=real(Q,out,w,aligned=True)
        assert b2 is not None
        print("Q",Q,"old history",rows,"true gates/first zero",a,b,"aligned",a2,b2)
    for bits in product(range(2),repeat=5):
        seq=[1,*bits]
        gs=near_loader(seq);step=stepper(gs);x=(1<<len(gs))-1
        for t in range(8*len(seq)+10):
            assert (x>>(len(gs)-1))&1==int(t==0 or(t%4==1 and t//4<len(seq) and seq[t//4]))
            x=step(x)
        assert not x


if __name__=="__main__":
    test()
