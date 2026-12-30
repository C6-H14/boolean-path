"""Cold replay checks. Extra pulse on the other parity is not ignored."""
from loader import schedule
import random
def direct(s,cut,limit):
    N=len(s);full=(1<<N)-1
    m={g:sum(1<<i for i,c in enumerate(s) if c==g) for g in set(s)}
    c,a,b,f,z=[m.get(g,0) for g in 'CABF9']
    assert b.bit_count()==1
    y=0;R=[]
    for i in range(1,limit+1):
        l=y<<1;r=y>>1
        y=f|(a&r)|(c&l)|(b&(~l|r))|(z&~(l^r))
        if not (b&y):R.append(i)
        if y==full:
            assert (f|(a&(full>>1))|(c&(full<<1))|(b&(~(full<<1)|(full>>1)))|(z&~((full>>1)^(full<<1))))==full
            return i,R
    return None,R
def check(D,w):
    e=12*D+2;t=e-1+D
    s=schedule(D,w)[0]
    assert s[:3]=='FCC'
    x=s[:2]+'F'+s[3:]
    target=schedule(D,w[:-1]+[1])[0]
    T0,A=direct(s,None,e+18*D)
    T1,B=direct(x,None,e+18*D)
    T2,C=direct(target,None,e+18*D)
    assert t not in A and t in C and B==sorted(C+[t+1])
    assert [i for i in A if i<t]==[i for i in B if i<t]
def small():
    rng=random.Random(101)
    for q in [16,32,64,128,256]:
        for j in range(10):
            w=[rng.randint(0,1) if i%16==0 else 0 for i in range(2*q)]
            check(2*q,w)
        print('q',q,'exact third-site flip and off-parity history passed')
if __name__=='__main__':small()
