"""Direct cold replay generated from the original hex truth tables of echo_mix.py."""
from echo_mix import gates
from pathlib import Path
import subprocess,tempfile,sys

def test(B,mix,full=False,custom=None):
    rows=gates(B,mix) if not custom else custom[0]
    M=B*(B+1) if not custom else custom[1]
    lag=0 if not custom else custom[2]
    f=M*(1+(1<<M))+lag
    p0=(1<<(M-1))+1;p1=(1<<M)+1
    expect=2*(f+3+M*p0*p1)+3 if mix else 2*(f+3+M*p0)+2
    if custom and len(custom)>3:
        M,p0,p1=custom[1],*(custom[3:])
        f=M*(1+p1)-1
        expect=2*(f+3+M*p0*p1)+3 if mix else 2*(f+3+M*p1)+3
    if custom and len(custom)==3:
        from tower import periods
        A,p0,p1=periods(B,lag)
        f=A-2
        assert p0<p1
        expect=2*(A+1+(p0*p1//2 if mix else p0))+ (3 if mix else 2)
    limit=expect+4*M*p1+50*len(rows) if full else 2*f+24
    assert limit<2**63
    if not custom:
        Path('examples/echo%d%s.txt'%(B,'mix' if mix else 'sep')).write_text(''.join(f'{i} {t} {g:X} {x} {y}\n' for i,t,g,x,y in rows))
    ids={t:i for i,t,*_ in rows}
    s=['#include <cstdio>','#include <cassert>','int main(){','unsigned a[1+'+str(len(rows))+']={}, b[1+'+str(len(rows))+']={};long long cut=0,first=0,last=0,count=0;']
    s+=['for(long long j=0;j<'+str(limit)+'LL;j+=2){']
    for h,(l,r) in enumerate([('a','b'),('b','a')]):
        for i,t,g,x,y in rows:
            a,b=f'{l}[{x}]',f'{l}[{y}]'
            val={15:'1',12:a,9:f'1^{a}^{b}',14:f'{a}|{b}',8:f'{a}&{b}',13:f'{a}|(1^{b})'}[g]
            s+=['%s[%s]=%s;'%(r,i,val)]
        s+=['{long long t=j+'+str(1+h)+';',
          f'if({r}[{ids["run"]}] && !cut)cut=t;',
          f'if({r}[{ids["H"]}] && !cut){{if(!first) first=t;last=t;count++;}}',
          'if('+'&'.join(f'{r}[{i}]' for i,*_ in rows)+'){printf("T=%lld cut=%lld first=%lld count=%lld last=%lld\\n",t,cut,first,count,last);',
          f'assert(cut=={expect}LL && first=={2*(f+3+M*min(p0,p1))+int(p0>p1)}LL); return 0;','}}']
    s+=['}',f'assert(!{int(full)} && cut==0);printf("prefix passed\\n");','}']
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'check.cpp';path.write_text('\n'.join(s))
        subprocess.run(['g++','-O3',str(path),'-o',d+'/check'],check=True)
        print('B',B,'N',len(rows),'M',M,'mix', mix,'full', full,'limit',limit,flush=True)
        subprocess.run([d+'/check'],check=True)
if __name__=='__main__':
    test(3,False,True)
    if 'full' in sys.argv:
        test(3,True,True)
        test(4,True)
