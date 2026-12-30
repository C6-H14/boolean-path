"""A deterministic set of admissible lags for the old bulk address cover.
Check every binary cell, NOT the doubly exponential physical interval."""
def db(n):
    stack=[0];nextbit=[0]*(1<<(n-1));mask=len(nextbit)-1
    w=[]
    while stack:
        v=stack[-1]
        if nextbit[v]<2:
            u=nextbit[v];nextbit[v]+=1
            stack.append((2*v+u)&mask)
        else:w.append(stack.pop()&1)
    return ''.join(map(str,w[:-1][::-1]))

def alpha(k):
    assert k>=13
    m=k+2;r=1<<(k+6)
    u=db(m);n=len(u);u+=u[:m-1]
    bad=[i for i in range(n) if '0'*(k-4) in u[i:i+m] or '1'*(k-4) in u[i:i+m]]
    parts=[u[i+1:j+m-1] for i,j in zip([-1]+bad,bad+[n]) if j>i+1]
    word='0'*(k-1)+'1010'+('01'.join(parts)+'01')*4
    assert len(word)<r
    return word,r

def check(k):
    a,r=alpha(k)
    w=a+'01'*(r+k)
    n=1<<(k+2);hits=[0]*n
    # j=1 uses alpha itself as difference, remaining j must exceed 3 delta
    for j in range(1,r+1):
        b=int(w[j:j+k+2],2)
        assert b<n-4
        if j>=2:assert b>=12
        hits[b]+=1
    assert 4<=int(w[:k+2],2)<6
    partial={b for b in range(n) if hits[b]<4}
    assert len(partial)<=896
    for b in partial:
        word=format(b,'0%db'%(k+2))
        assert '0'*(k-4) in word or '1'*(k-4) in word
    # All good cells occur at least four times.
    print('k',k,'budget',r,'bits',len(a),'missed',hits.count(0),'cells',n)
if __name__=='__main__':
    for j in range(13,18):check(j)
