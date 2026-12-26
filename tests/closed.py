"""A true physical right-arm recurrence, with the other controller vertices
replaced by the prescribed incoming parity on the seven monitor stations.
No missing bit is injected. No deletion of station 9 or 10 is programmed.
The first two center rounds are warm history. The disk has already cleared.
"""
def evolve(gates):
    a,b,c=(sum(((code>>s)&1)<<i for i,code in enumerate(gates)) for s in (2,1,3))
    def step(x):
        left=x<<1
        right=x>>1
        return (a&left)^(b&right)^((a^b^c)&left&right)
    return step

def simulate(Q):
    P=8*Q;r=P-4; offset=50
    I={0,2,4,6,8,9,10};A={0,4};B=I-A
    C=I-{4};D=I-{0}
    rows=[B,A,B,A,C,{4},C,A,D,{0},I,{4},C,A,D,{0},D,A,B,A]+[B,A]*4
    mask=1
    for t in range(r):
        mask=((mask<<1)^(mask>>1))&((1<<(P-1))-1)
    gates=[14 if mask>>i&1 else 6 for i in range(r)]
    update=evolve([0]+gates+[int(c,16) for c in 'E446446664644E2']+[6]*20+[12])
    ideal=evolve([0]+[6]*(P-1))
    impulses={1+4*(i*Q+offset+j) for i,row in enumerate(rows) for j in row}
    den=[2**i for i in range(1,(2*Q).bit_length())]
    x=m=0
    sent=set();mismatches=[];deviations=[]
    for t in range(4*Q*len(rows)):
        y=update(x);z=ideal(m)
        if t>=1:
            p,j=divmod(t-1,4*Q)
            j=(j-4*offset)//4 if j%4==0 else -1
            inbound=0
            if j in I:
                inbound=int(t in impulses)^(sum(t-lag in impulses for lag in den)%2)
            left=inbound^(sum(t-lag in sent for lag in den)%2)
            right=inbound^((x>>1)&1)
            if ((x^m)>>1)&1:mismatches.append((p,j))
            g=left&(right^1) if p>=2 else int(t in impulses)
            if g!=int(t in impulses):deviations.append((p,j,g))
            if g:sent.add(t)
            y|=g;z|=g
        x=y;m=z
        assert not (x>>(r+16)),t
    assert mismatches==[(14,9)],mismatches
    expected=[(i,j,0) for i in range(14,len(rows)) for j in (9,10) if j in rows[i]]
    assert deviations==expected,deviations
    print(Q,'right differences',mismatches,'first center changes',deviations[:4])
if __name__=='__main__':
    for q in (128,256,512,1024):simulate(q)
