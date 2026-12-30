from mark import gates,inspect
from echo_check import test
from pathlib import Path
import sys

def physical(q,d,mix):
    rows=gates(q,d,mix)
    Path('examples/mark%d%s.txt'%(q,'mix' if mix else 'sep')).write_text(''.join(f'{i} {t} {g:X} {x} {y}\n' for i,t,g,x,y in rows))
    M=2*q+d;m=M-M//d
    test(q,mix,True,(rows,M,0,(1<<m)+1,1<<m))

def sample(q,d):
    M=2*q+d;m=M-M//d
    rows=gates(q,d,True)
    assert len(rows)==4*q+6*d+65 and len(inspect(q,d))==37
    ids={t:i for i,t,*_ in rows}; x=[0]*(len(rows)+1)
    for h in range(12*M):
        t=h//2
        r=1-x[ids['read']]
        if 1<=t<=2*q:
            if h%2:
                assert r==int(t in {1,1+q}|{q+(1<<i) for i in range(1,q.bit_length())})
            else:assert r==int(t in {1}|{1+(1<<i) for i in range(q.bit_length())})
        if t>=M:
            j=t%M;data=j-j//d
            expect=int(j==M-1) if j%d==d-1 else ((t//M-1)>>data)&1
            assert r==expect
        x=[0]+[(g>>(2*x[a]+x[b]))&1 for _,_,g,a,b in rows]
if __name__=='__main__':
    for i in range(2,8):
        for j in range(3,i+2):sample(1<<i,1<<j)
    if 'full' in sys.argv:
        physical(4,8,False)
        physical(4,8,True)
