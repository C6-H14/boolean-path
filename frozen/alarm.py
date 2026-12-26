from one_sided import stepper
from packets import I,A,B,G
def audit(Q):
    D=8*Q;r=D-4
    pos=1
    for _ in range(r):
        pos=((pos<<1)^(pos>>1))&((1<<(D-1))-1)
    head=[14 if pos>>j&1 else 6 for j in range(r)]
    true=stepper([0]+head+G+[0])
    nom=stepper([0]+[6]*(D-1)+[0])
    a=b=0
    C=I-{4};F=I-{0}
    rows=[B,A,B,A,C,{4},C,A,F,{0},I,{4},C,A,F,{0},F,A,B,A]
    row0=10*Q+50
    deleted=row0+4*Q+9
    words={i*Q+50+j for i,row in enumerate(rows) for j in row if i<14 or j!=9}
    hits=[];tap=[]
    for t in range(4*len(rows)*Q+D):
        g=int(t%4==1 and (t-1)//4 in words)
        a|=g;b|=g
        if (a^b)>>1&1:hits.append(t+1)
        if (a^b)>>r&1:tap.append(t)
        assert b>>r&1==int((t-r)%4==1 and (t-r-1)//4 in words)
        a=true(a);b=nom(b)
    assert hits==[4*deleted+1],hits
    assert tap==[4*(row0+9+(1<<j))+1+r for j in range(1,Q.bit_length()+1)],tap
    print(Q,'right-input flip',hits,'tap corrections',len(tap))
if __name__=='__main__':
    for q in [128,256,512,1024]:audit(q)
