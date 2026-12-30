"""Verify autonomous, one nonlinear gate, two affine loaders. Only standard Python."""
import random
def schedule(D,w):
    M=4*D; assert D>=4 and D.bit_count()==1 and len(w)==D
    # relative physical time t=actual-D
    tau=2*M+5
    end=tau+4*D-3
    # P(t) small-side; Q(t) large-side
    q0=M-D
    P={1,2}|{1+(1<<i) for i in range(1,(2*M).bit_length())}|set(range(2*M+2,end+1))
    Q=set(range(q0+1,end+1))-{M+1}
    R={1,2}
    for i,v in enumerate(w):
        t=tau+4*i
        a=sum((t-(2<<h)) in R for h in range(D.bit_length()-1))%2
        b=(t-2*D in R)^(t-4*D in R)
        if v:
            if a:P.remove(t)
            if not a^b:Q.remove(t)
            R.add(t)
        elif b and not a: P.remove(t)
    def affine(size,zeros):
        # produce from output backwards
        s=''; i=1
        while i<=size:
            if i+1 in zeros:s+='C99';i+=3
            else:s+='C';i+=1
        assert len(s)==size and zeros=={j+1 for j,g in enumerate(s) if g=='9' and s[j-1]=='C'}
        return s+'F'
    p='CC'+'C'+'9'*(2*M-2)+affine(end-2*M-1,{i-2*M-1 for i in range(2*M+2,end+1) if i not in P})
    q=affine(end-q0,{i-q0 for i in range(q0+1,end+1) if i not in Q})
    # C in p and q denotes copy away from centre in outward indexing
    s=q[::-1]+'9'*(M-1)+'B'+'9'*(D-1)+p.replace('C','A')
    return s,len(q)+M-1,tau,end,P,Q,R
def check(D,w,tail=500):
    s,m,tau,end,P,Q,R=schedule(D,w)
    mask={g:sum(1<<j for j,x in enumerate(s) if x==g) for g in set(s)}
    x=0
    for t in range(1,end+tail+1):
        a,b=x<<1,x>>1
        x=(mask['9']&~(a^b))|(mask['C']&a)|(mask['A']&b)|(mask['B']&(~a|b))|mask['F']
        if t<=end:
            assert 1^((x>>(m+D))&1)==(t in P)
            assert 1^((x>>(m-4*D))&1)==(t+3*D in Q)
        if t>D:
            j=t-D
            if j>end:
                a=sum((j-(2<<h)) in R for h in range(D.bit_length()-1))%2
                if a and ((j-2*D in R)^(j-4*D in R)):R.add(j)
            assert 1^((x>>m)&1)==(j in R),(D,t,j,w)
    return len(s)
if __name__=='__main__':
    import itertools
    rng=random.Random(17)
    for D in [4,8,16,32,64,128,256]:
        samples=list(itertools.product([0,1],repeat=D)) if D<=8 else [[rng.randrange(2) for i in range(D)] for j in range(20)]
        for w in samples:n=check(D,w,8*D+200)
        print('D',D,'N',n,'tested',len(samples))
