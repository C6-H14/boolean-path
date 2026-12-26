"""A small physical disk and true connector, driven for the erasure lemma.
Same commands for both states. No claim of synthesizing the CPU at this scale.
"""
def run(w,k):
    D=w*k; n=D+w//2-1;R=w*(2*k-1);J=D-w+1
    # k=8: 14*(w/2-1) + 15 = J. Nonfinal gaps have no sums <= w/2.
    assert k==8 and w>=128
    cal=[i*(w//2-1) for i in range(15)]+[J]
    assert cal[-1]-cal[-2]==15
    start=20
    def power(x):return x>0 and not x&(x-1)
    for i,t in enumerate(cal):
        for u in cal[:i]:
            if t-u<=w//2:
                assert power(t-u+1) and u==cal[i-1]
    writes={t+start for t in cal}
    commands={i-j for i in writes for j in (6,4)}
    def free(x):return ((x<<1)^(x>>1))&((1<<n)-1)
    def solve(read):
        initial=0;kernel=1
        for i in range(n):
            if ((initial&kernel).bit_count()^read[i%R])&1:
                initial|=1<<i
            kernel=free(kernel)
        x=initial
        for i in range(R):
            assert x&1==read[i];x=free(x)
        assert initial==x
        return initial
    # Use original-variable truth tables including XNOR and final copy.
    gs=[int(c,16) for c in '8DD9DD999D9DD8B']+[9]*(4*n)+[12]
    full=(1<<len(gs))-1
    masks=[int(''.join(str(g>>j&1) for g in gs[::-1]),2) for j in range(4)]
    def step(row,u):
        l=(row<<1)|(1-u);r=row>>1
        a,b,c,d=masks
        return (a&~l&~r)|(b&~l&r)|(c&l&~r)|(d&l&r)
    for clear in (True,False):
        read=[0]*R
        for base in (writes if clear else [start+50-(w-1)]):
            for j in range(k.bit_length()):read[(base+(w<<j)-1)%R]^=1
        x=solve(read)
        row=full^sum(((x>>i)&1)<<(16+4*i) for i in range(n))
        assert x
        did=set()
        for i in range(max(writes)+w+1):
            assert row&1==int(i-1 not in commands)
            pulse=((~row>>12)&1)&(x&1)
            if pulse:did.add(i)
            row=step(step(row,0),int(i in commands))
            assert row&1==int(i not in commands)
            row=step(step(row,0),0)
            x=free(x)^pulse
            if not clear:assert x&1==read[(i+1)%R]
        assert did==(writes if clear else set())
        assert (row==full)==clear and (x==0)==clear
        print('w',w,'k',k,'n',n,'command pairs',len(writes),'writes',len(did),'physical all ones',row==full)
if __name__=='__main__':
    for w in [128,256,512]:run(w,8)
