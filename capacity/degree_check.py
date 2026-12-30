from degree2 import gates,periods,sizes
from echo_check import test
from pathlib import Path
import sys

def run(b,h,mix,full):
    rows=gates(b,h,mix)
    N=2*sum(sizes(b,h)[:-1])+4*b+14*h+37+4*(1<<(h+5).bit_length())
    assert len(rows)==N
    a,g,m=periods(b,h)
    print('tower',b,h,'initial',a,'periods',g,m,'mix',mix,flush=True)
    Path('examples/deg%d%s.txt'%(b,'mix' if mix else 'sep')).write_text(''.join(f'{i} {t} {c:X} {x} {y}\n' for i,t,c,x,y in rows))
    test(b,mix,full,(rows,1,h))

def stream(b,h,steps):
    rows=gates(b,h)
    m=sizes(b,h)
    ids={t:i for i,t,*_ in rows}
    x=[0]*(1+len(rows))
    for j in range(2*steps):
        t=j//2
        for i in range(h):
            u=sum(m[:i+1])+2*(i+1)
            if t>0:
                p=1-x[ids['X0' if not i else 'D'+str(i-1)]]
                assert p==int(t>=u and (t-u)%m[i]==0),(t,i,p)
            if t>u:
                r=1-x[ids['d'+str(i)+'_'+str(m[i]-1)]]
                k,l=divmod(t-u-1,m[i])
                assert r==((k>>l)&1),(t,i,r,k,l)
        x=[0]+[(g>>(2*x[a]+x[b]))&1 for _,_,g,a,b in rows]
    print('prefix',b,h,len(rows),steps,'OK')
if __name__=='__main__':
    for b in [4,8]:
        for mix in [False,True]:run(b,1,mix,True)
    run(16,1,False,True)
    if 'full' in sys.argv:stream(8,2,10500)
