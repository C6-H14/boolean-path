"""From an address history to physical run-length coding and back.
Format one run per line: original hexadecimal gate, then repeat count.
Readback derives initial histories from physical source runs without looking
at the reference bit pattern. No third-party libraries required."""
from itertools import groupby
from pathlib import Path
import sys
def read(name):
    with open(name) as f:
        n,k,v,e,*rest=map(int,next(f).split())
        pts=[tuple(map(int,next(f).split())) for _ in range(v)]
    q=1<<k
    return q,{pos+d*q for pos,a,b in pts for d,v in enumerate((a,b)) if v}
def norm(runs):
    out=[]
    for g,l in runs:
        assert l>=0
        if not l:continue
        if out and out[-1][0]==g:out[-1]=(g,out[-1][1]+l)
        else:out.append((g,l))
    return out
def pure(n,zeros,g):
    c=0;out=[]
    for j in sorted(zeros):
        assert c+2<=j<n
        out.extend([(g,j-1-c),('9',2)])
        c=j+1
    return norm(out+[(g,n-c),('F',1)])
def compile_rle(q,w):
    D=2*q;M=4*D;T=2*M+5;end=3*M+2
    p=set();l={D+1}
    for i in w|{j+q for j in w if j<q}:
        a=sum(i-(1<<j) in w for j in range(q.bit_length()-1))&1
        b=int(i-q in w)
        t=T+4*i
        if i in w:
            if a:p.add(t-2*M-1)
            if a==b:l.add(t-3*D)
        elif b and not a:p.add(t-2*M-1)
    return norm(pure(end-3*D,l,'C')[::-1]+[('9',M-1),('B',1),('9',D-1),
        ('A',3),('9',2*M-2)]+pure(end-2*M-1,p,'A'))
def decode_source(runs,g):
    # positive-time source words as finite support or finite holes
    assert runs[-1]==('F',1)
    u=0;hist=[]
    for gate,l in runs[:-1]:
        if gate==g:
            hist.append((u+1,u+l))
            u+=l
        else:
            assert gate=='9' and ((l+2)&(l+1))==0
            # the preceding last copy is from a block of length l+1
            assert hist and hist[-1][1]==u
            for j in range(2,(l+2).bit_length()):
                hist.append((u+(1<<j)-2,u+(1<<j)-2))
            u+=l
    assert hist[-1][1]==u
    return hist
def decode_rle(runs):
    pos=runs.index(('B',1));M=runs[pos-1][1]+1;D=runs[pos+1][1]+1
    assert M==4*D and D.bit_count()==1 and runs[pos-1][0]==runs[pos+1][0]=='9'
    src=runs[:pos-1][::-1]
    if src[-3:]==[('F',1),('C',1),('F',1)]:src=src[:-2]
    Q=[(a+3*D,b+3*D) for a,b in decode_source(src,'C')]
    P=decode_source(runs[pos+2:],'A')
    e=3*M+2;tau=2*M+5
    assert P[-1][1]==e and Q[-1][1] in (e,e-2)
    def holes(H,start,end):
        pts=set();u=start
        for l,r in H:
            if r<start:continue
            if l>end:break
            assert l-u<=3
            pts.update(range(u,l))
            u=r+1
        pts.update(range(u,end+1))
        return pts
    # Before 2M+1 the early inputs are checked exactly.
    assert P[0]==(1,3)
    assert [v for l,r in P for v in range(l,min(r,2*M)+1)]==[1,2]+[1+(1<<j) for j in range(1,M.bit_length())]
    assert holes(Q,3*D+1,2*M)=={M+1}
    offP=holes(P,2*M+1,e);offQ=holes(Q,2*M+1,e)
    # In the dense part r=(A+1)B unless one source is missing.
    # Necessary event times are just the missing inputs and delayed B returns.
    import heapq
    seen=offP|offQ;Q0=list(seen);heapq.heapify(Q0)
    R=set()
    while Q0:
        t=heapq.heappop(Q0)
        a=sum((t-(1<<j)) in R for j in range(1,D.bit_length()))&1
        b=(t-2*D in R)^(t-4*D in R)
        if (a^(t not in offP))&(1^a^b^(t not in offQ)):
            R.add(t)
            for x in (t+2*D,t+4*D):
                if x<=e and x not in seen:
                    seen.add(x);heapq.heappush(Q0,x)
    extra=e in R;R.discard(e)
    assert all(t>=tau and (t-tau)%4==0 for t in R)
    return {(t-tau)//4 for t in R},extra
def go(name,path):
    q,w=read(name);runs=compile_rle(q,w)
    assert runs[0]==('F',1) and runs[1][0]=='C' and runs[1][1]>=3
    assert sum(l for _,l in runs)==52*q+5
    Path(path).write_text(''.join(f'{g} {l}\n' for g,l in runs))
    runs=[(g,int(n)) for g,n in (s.split() for s in Path(path).read_text().splitlines())]
    assert decode_rle(runs)==(w,False)
    early=norm([('F',1),('C',1),('F',1),('C',runs[1][1]-2)]+runs[2:])
    assert decode_rle(early)==(w|{2*q-1},True)
    print('N',52*q+5,'runs',len(runs),'nonzero stored positions',len(w),'both gate strings decoded correctly')
if __name__=='__main__':go(*sys.argv[1:])
